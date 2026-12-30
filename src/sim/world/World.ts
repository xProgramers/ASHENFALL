import type { MapDef, Vec2, WeaponId } from '../../shared/types';
import type { GameData } from '../../data';
import type { ActionDef, EffectDef, EnemyDef } from '../../data/schema';
import { Rng } from '../../shared/rng';
import { angleDiff, angleTo, dist, groundDist } from '../../shared/math';
import type { Actor, Area, PlayerCommand, Projectile, SimEvent } from '../types';
import { CollisionWorld, segmentCircle } from './collision';
import { Navigator } from './Navigator';
import { setState } from '../combat/states';
import { rollDamage } from '../combat/damage';
import { PlayerController } from '../combat/PlayerController';
import { EnemyBrain } from '../ai/EnemyBrain';
import { Arsenal, weaponOf } from '../weapons/Arsenal';
import { xpToNext } from '../progression/levels';

export const STEP_MS = 1000 / 60;
const CORPSE_MS = 2600;
/** Distância mínima do jogador para um inimigo surgir: fora da tela na maioria dos casos. */
const SPAWN_CLEARANCE = 600;
/** Folga visual entre corpos: os sprites são mais largos que o raio de colisão. */
const ENEMY_SPACING = 1.7;
const PLAYER_SPACING = 1.3;
/**
 * O corpo desenhado sobe a partir dos pés, e o projétil voa à altura do peito. Para acertar onde se vê o corpo,
 * o alvo do projétil é uma coluna em volta do peito: estes são os centros dela, em relação aos pés.
 */
const BODY_OFFSETS = [-22, -4, 14] as const;
/** Fração do empurrão perdida por segundo (decaimento exponencial). */
const KNOCK_DECAY = 9;
const BURN_TICK_MS = 500;
/** Alcance do salto do raio, e velocidade da nuvem que persegue o alvo (unidades/s). */
const BOUNCE_RANGE = 250;
const FOLLOW_SPEED = 170;
/** Quem pisa nesta fração do raio aciona a armadilha. */
const TRAP_TRIGGER = 0.55;

export interface WorldOptions { map: MapDef; data: GameData; seed: number; weapon?: WeaponId }

export class World {
  readonly map: MapDef;
  readonly data: GameData;
  readonly rng: Rng;
  readonly collision: CollisionWorld;
  readonly nav: Navigator;
  readonly player: Actor;
  readonly controller: PlayerController;
  readonly enemies = new Map<number, EnemyBrain>();
  readonly projectiles = new Map<number, Projectile>();
  readonly areas = new Map<number, Area>();
  readonly arsenal: Arsenal;
  shield: { left: number; max: number; leftMs: number; totalMs: number } | null = null;
  timeMs = 0;
  xp = 0;
  mana: number;
  kills = 0;
  private sinceHurtMs = 0;
  private events: SimEvent[] = [];
  private nextId = 1;
  private readonly spawnTimers: Map<string, number[]>;

  constructor(o: WorldOptions) {
    this.map = o.map;
    this.data = o.data;
    this.rng = new Rng(o.seed);
    this.collision = new CollisionWorld(o.map);
    this.nav = new Navigator(o.map, this.collision);
    this.player = this.createPlayer();
    this.mana = this.maxMana;
    this.arsenal = new Arsenal(o.data, o.weapon ?? 'sword', (e) => this.emit(e));
    this.controller = new PlayerController(this);
    this.spawnTimers = new Map(o.map.spawnAreas.map((a) => [a.id, Array.from({ length: a.maxAlive }, () => 0)]));
    this.updateSpawns();
  }

  get maxMana(): number { return this.data.player.baseMana; }
  get xpToNext(): number { return xpToNext(this.player.level); }

  emit(e: SimEvent): void { this.events.push(e); }
  drainEvents(): SimEvent[] { const e = this.events; this.events = []; return e; }

  /** Avança exatamente um passo de 1/60 s. */
  step(cmd: PlayerCommand): void {
    this.timeMs += STEP_MS;
    this.mana = Math.min(this.maxMana, this.mana + (this.data.player.manaRegenPerSec * STEP_MS) / 1000);
    this.rest();
    if (this.shield && (this.shield.leftMs -= STEP_MS) <= 0) this.dropShield();
    this.controller.readInput(cmd);
    if (this.tickActor(this.player)) this.controller.update(cmd);
    for (const e of this.enemies.values()) {
      this.tickStatus(e.actor);
      if (this.tickActor(e.actor)) e.update();
      if (e.actor.state === 'dead' && e.actor.stateMs > CORPSE_MS) {
        this.enemies.delete(e.actor.id);
        this.emit({ type: 'despawn', actorId: e.actor.id });
      }
    }
    this.moveActor(this.player);
    for (const e of this.enemies.values()) this.moveActor(e.actor);
    this.separateEnemies();
    this.updateProjectiles();
    this.updateAreas();
    this.updateSpawns();
  }

  private rest(): void {
    const p = this.player, d = this.data.player;
    this.sinceHurtMs += STEP_MS;
    if (p.state === 'dead' || this.sinceHurtMs < d.restDelayMs) return;
    p.hp = Math.min(p.maxHp, p.hp + (p.maxHp * d.restHealPerSec * STEP_MS) / 1000);
  }

  /** Renasce no ponto inicial, com o mundo sem ameaças pendentes. */
  respawnPlayer(): void {
    const p = this.player;
    if (p.state !== 'dead') return;
    for (const q of [...this.projectiles.values()]) this.endProjectile(q, 'cleared');
    for (const id of [...this.areas.keys()]) this.endArea(id);
    this.shield = null;
    Object.assign(p, { ...this.createPlayer(p.level), id: p.id });
    this.mana = this.maxMana;
    p.invulnerableMs = 1500;
    this.controller.reset();
    for (const e of this.enemies.values()) e.forget();
    this.emit({ type: 'respawn', actorId: p.id });
  }

  /* ---------- Ações e dano ---------- */

  startAction(a: Actor, def: ActionDef, angle: number): boolean {
    if (!setState(a, isMelee(def.effect) ? 'attacking' : 'casting')) return false;
    a.action = { def, phase: 'windup', phaseMs: 0, angle, hitIds: new Set(), fired: false, strike: 0 };
    a.facing = angle;
    this.emit({ type: 'actionStart', actorId: a.id, actionId: def.id, clip: def.clip });
    return true;
  }

  /** Avança as fases. Retorna false quando a ação terminou. */
  updateAction(a: Actor): boolean {
    const act = a.action;
    if (!act) return false;
    act.phaseMs += STEP_MS;
    if (act.phase === 'windup' && act.phaseMs >= act.def.windupMs) {
      act.phase = 'active'; act.phaseMs -= act.def.windupMs;
      this.beginStrike(a);
    }
    if (act.phase === 'active') {
      if (isMelee(act.def.effect)) this.meleeSweep(a);
      else if (!act.fired) { act.fired = true; this.release(a, act.def, act.angle); }
      if (act.phaseMs >= act.def.activeMs) {
        act.phaseMs -= act.def.activeMs;
        if (act.strike + 1 < (act.def.strikes ?? 1)) {
          act.strike++; act.fired = false; act.hitIds.clear();
          // Cada golpe da sequência volta a procurar o alvo.
          const t = a.kind === 'player' ? this.controller.targeting.current : null;
          if (t) a.facing = act.angle = angleTo(a.pos, t.pos);
          this.beginStrike(a);
        } else act.phase = 'recovery';
      }
    }
    return !(act.phase === 'recovery' && act.phaseMs >= act.def.recoveryMs);
  }

  private beginStrike(a: Actor): void {
    const act = a.action;
    if (!act) return;
    this.emit({ type: 'actionActive', actorId: a.id, actionId: act.def.id, angle: act.angle, strike: act.strike });
    if (a.kind === 'player') this.strikeProps(a, act.def, act.angle);
  }

  /** O que não é golpe corpo a corpo: projéteis, áreas no chão e escudo. */
  private release(a: Actor, def: ActionDef, angle: number): void {
    const e = def.effect;
    if (e.kind === 'projectile') {
      const n = e.count ?? 1, spread = ((e.spreadDeg ?? 0) * Math.PI) / 180;
      for (let i = 0; i < n; i++) this.fire(a, def, angle + (n > 1 ? (i / (n - 1) - 0.5) * spread : spread ? this.rng.range(-0.5, 0.5) * spread : 0));
    } else if (e.kind === 'area') this.openArea(a, def);
    else if (e.kind === 'shield') {
      const max = Math.round(a.maxHp * e.amount);
      this.shield = { left: max, max, leftMs: e.ms, totalMs: e.ms };
      this.emit({ type: 'shield', on: true });
    }
    if (def.blink) this.blink(a, def.blink);
  }

  private blink(a: Actor, distance: number): void {
    const from = { ...a.pos }, ang = this.controller.blinkAngle();
    const at = (d: number) => ({ x: from.x + Math.cos(ang) * d, y: from.y + Math.sin(ang) * d });
    const free = this.collision.sweep(from, at(distance), a.radius);
    let d = free === null ? distance : Math.max(0, distance * free - 2);
    while (d > 0 && (this.collision.overlaps(at(d), a.radius))) d -= 8;
    a.pos = at(Math.max(0, d)); a.prev = { ...a.pos };
    this.emit({ type: 'blink', actorId: a.id, from, to: { ...a.pos } });
  }

  private dropShield(): void { this.shield = null; this.emit({ type: 'shield', on: false }); }

  private targetsOf(a: Actor): Actor[] {
    if (a.kind === 'enemy') return this.player.state === 'dead' ? [] : [this.player];
    return [...this.enemies.values()].map((e) => e.actor).filter((e) => e.state !== 'dead');
  }

  /** Golpe que encosta em pedra, árvore ou barril: só efeito, sem gastar o golpe. */
  private strikeProps(a: Actor, def: ActionDef, angle: number): void {
    const e = def.effect;
    if (!isMelee(e)) return;
    const at = e.kind === 'arc' ? this.collision.struck(a.pos, angle, e.range, (e.angleDeg * Math.PI) / 360) : this.collision.struck(a.pos, angle, e.length, 0.25);
    if (at) this.emit({ type: 'propHit', pos: at, angle: angleTo(a.pos, at) });
  }

  private meleeSweep(a: Actor): void {
    const act = a.action;
    if (!act) return;
    const e = act.def.effect;
    if (!isMelee(e)) return;
    for (const t of this.targetsOf(a)) {
      if (act.hitIds.has(t.id)) continue;
      const d = dist(a.pos, t.pos);
      let inside: boolean;
      if (e.kind === 'arc') {
        // Alvo colado conta mesmo de lado: a folga angular cresce com a proximidade.
        const slack = Math.asin(Math.min(1, t.radius / Math.max(d, t.radius)));
        inside = d <= e.range + t.radius && Math.abs(angleDiff(act.angle, angleTo(a.pos, t.pos))) <= (e.angleDeg * Math.PI) / 360 + slack;
      } else {
        const end = { x: a.pos.x + Math.cos(act.angle) * e.length, y: a.pos.y + Math.sin(act.angle) * e.length };
        inside = segmentCircle(a.pos, end, t.pos, e.width / 2 + t.radius) !== null;
      }
      if (!inside || !this.collision.lineOfSight(a.pos, t.pos)) continue;
      act.hitIds.add(t.id);
      this.applyHit(a, t, act.def, d > 1 ? angleTo(a.pos, t.pos) : act.angle, a);
    }
  }

  private fire(a: Actor, def: ActionDef, angle: number): void {
    const e = def.effect;
    if (e.kind !== 'projectile') return;
    // Nasce na borda do atirador; se houver parede ali, nasce no próprio corpo e colide em seguida.
    const tip = { x: a.pos.x + Math.cos(angle) * (a.radius + 14), y: a.pos.y + Math.sin(angle) * (a.radius + 14) };
    const pos = this.collision.sweep(a.pos, tip, e.radius * 0.5) === null ? tip : { ...a.pos };
    const p: Projectile = {
      id: this.nextId++, ownerId: a.id, visual: e.visual, pos, prev: { ...pos },
      vel: { x: Math.cos(angle) * e.speed, y: Math.sin(angle) * e.speed }, radius: e.radius, travelled: 0, def, hitIds: new Set(),
      targetId: a.kind === 'player' ? (this.controller.targeting.current?.id ?? null) : this.player.id, bouncesLeft: e.bounces ?? 0,
    };
    this.projectiles.set(p.id, p);
    this.emit({ type: 'projectileSpawn', id: p.id, visual: p.visual, pos: { ...pos }, angle });
  }

  applyHit(source: Actor, t: Actor, def: ActionDef, angle: number, melee: Actor | null): void {
    const e = def.effect, pd = this.data.player;
    const targetIsPlayer = t.kind === 'player';
    if (t.state === 'dead') return;
    if (t.invulnerableMs > 0) { if (t.state === 'dodging') this.emit({ type: 'evade', actorId: t.id, pos: { ...t.pos } }); return; }

    let blocked = false;
    if (targetIsPlayer && t.state === 'blocking') {
      const from = angleTo(t.pos, source.pos);
      blocked = Math.abs(angleDiff(t.facing, from)) <= (pd.block.arcDeg * Math.PI) / 360;
      if (blocked) this.controller.onBlocked();
      if (blocked && this.controller.canCounter()) {
        this.controller.gainCounter();
        this.emit({ type: 'counter', actorId: t.id, sourceId: source.id, pos: { ...t.pos }, angle: from });
        t.hitstopMs = Math.max(t.hitstopMs, 90);
        if (melee) { this.stagger(melee, pd.block.counterStunMs, from, 260, true); melee.hitstopMs = 90; }
        return;
      }
    }

    const boosted = source.kind === 'player' && this.controller.consumeCounter(), weapon = source.kind === 'player' ? weaponOf(def) : null;
    const { amount: raw, crit } = rollDamage({
      power: source.power, attackerLevel: source.level, defense: t.defense * (1 - (e.ignoreDefense ?? 0)),
      multiplier: e.damage * (boosted ? pd.block.counterDamage : 1) * (weapon ? this.arsenal.bonus(weapon) : 1) * (1 + (e.execute ?? 0) * (1 - t.hp / t.maxHp)),
      critChance: source.kind !== 'player' ? 0 : e.sureCrit ? 1 : pd.critChance, critMultiplier: pd.critMultiplier, variance: pd.damageVariance,
    }, this.rng);
    const amount = blocked ? Math.max(1, Math.round(raw * (1 - pd.block.reduction))) : raw;
    const soaked = targetIsPlayer && this.shield ? Math.min(this.shield.left, amount) : 0, absorbed = soaked === amount;
    if (this.shield && soaked > 0 && (this.shield.left -= soaked) <= 0) this.dropShield();
    this.hurt(t, amount - soaked, weapon);
    if (targetIsPlayer) { this.sinceHurtMs = 0; if (source.kind === 'enemy') this.controller.targeting.onHurtBy(source); }
    t.hitstopMs = Math.max(t.hitstopMs, e.hitstopMs);
    if (melee) melee.hitstopMs = Math.max(melee.hitstopMs, e.hitstopMs);
    this.emit({
      type: 'hit', sourceId: source.id, targetId: t.id, amount, crit, blocked, countered: boosted, absorbed, angle,
      pos: { ...t.pos }, hitstopMs: e.hitstopMs, actionId: def.id,
    });
    // Só os golpes sem custo devolvem mana.
    if (source.kind === 'player' && def.manaCost === 0) this.mana = Math.min(this.maxMana, this.mana + pd.manaOnHit);

    if (t.hp === 0) { this.kill(t, angle, e.knockback); return; }
    if (targetIsPlayer) {
      if (absorbed) return;
      if (blocked) this.push(t, angle, e.knockback * 0.35);
      else { this.stagger(t, pd.hitStaggerMs, angle, e.knockback, false); t.invulnerableMs = pd.hitGraceMs; }
    } else {
      const brain = this.enemies.get(t.id);
      brain?.onHurt();
      if (e.slow) t.slow = { scale: e.slow.scale, leftMs: e.slow.ms };
      if (e.burn) this.ignite(t, source.power * e.burn.damage * (weapon ? this.arsenal.bonus(weapon) : 1), e.burn.ms, weapon);
      if (e.stunMs) { this.stagger(t, e.stunMs, angle, e.knockback, true); brain?.staggered(); }
      else if (boosted || !brain || brain.canStagger()) { this.stagger(t, e.staggerMs, angle, e.knockback, false); brain?.staggered(); }
      else this.push(t, angle, e.knockback * 0.3);
    }
  }

  private hurt(t: Actor, amount: number, weapon: WeaponId | null): void {
    const dealt = Math.min(t.hp, amount);
    t.hp -= dealt;
    if (weapon) this.enemies.get(t.id)?.credit(weapon, dealt);
  }

  private ignite(t: Actor, total: number, ms: number, weapon: WeaponId | null): void {
    const ticks = Math.max(1, Math.round(ms / BURN_TICK_MS)), perTick = total / ticks;
    // Reacender renova o tempo, sem somar: fica a queimadura mais forte.
    t.burn = { perTick: Math.max(perTick, t.burn?.perTick ?? 0), ticksLeft: ticks, nextMs: BURN_TICK_MS, weapon };
  }

  private tickStatus(a: Actor): void {
    if (a.slow && (a.slow.leftMs -= STEP_MS) <= 0) a.slow = null;
    const b = a.burn;
    if (!b) return;
    if (a.state === 'dead') { a.burn = null; return; }
    if ((b.nextMs -= STEP_MS) > 0) return;
    b.nextMs += BURN_TICK_MS;
    if (--b.ticksLeft <= 0) a.burn = null;
    const k = 50 + 10 * this.player.level, amount = Math.max(1, Math.round(b.perTick * (k / (k + a.defense))));
    this.hurt(a, amount, b.weapon);
    this.enemies.get(a.id)?.onHurt();
    this.emit({ type: 'burn', targetId: a.id, amount, pos: { ...a.pos } });
    if (a.hp === 0) this.kill(a, a.facing + Math.PI, 0);
  }

  private push(a: Actor, angle: number, speed: number): void {
    a.knock = { x: Math.cos(angle) * speed, y: Math.sin(angle) * speed };
  }

  private stagger(a: Actor, ms: number, angle: number, speed: number, stunned: boolean): void {
    // Um golpe leve não encurta um atordoamento em curso.
    if (a.state === 'hit' && a.stunned) { this.push(a, angle, speed); return; }
    if (!setState(a, 'hit', ms)) return;
    a.stunned = stunned;
    this.push(a, angle, speed);
  }

  private kill(a: Actor, angle: number, knockback: number): void {
    setState(a, 'dead');
    this.push(a, angle, knockback * 1.2);
    this.emit({ type: 'death', actorId: a.id, pos: { ...a.pos }, angle });
    if (a.kind === 'player') return;
    const brain = this.enemies.get(a.id);
    if (!brain) return;
    this.kills++;
    this.spawnTimers.get(brain.area.id)?.push(brain.area.respawnMs);
    // Cada arma aprende na medida do dano que causou.
    for (const [id, share] of brain.shares()) this.arsenal.gainXp(id, brain.def.xp * share);
    this.gainXp(brain.def.xp);
  }

  private gainXp(amount: number): void {
    this.xp += amount;
    this.emit({ type: 'xp', amount });
    while (this.xp >= this.xpToNext) {
      this.xp -= this.xpToNext;
      const p = this.player, pd = this.data.player;
      p.level++;
      p.maxHp += pd.hpPerLevel; if (p.state !== 'dead') p.hp = p.maxHp;
      p.power += pd.powerPerLevel;
      this.mana = this.maxMana;
      this.emit({ type: 'levelUp', level: p.level });
    }
  }

  /* ---------- Movimento ---------- */

  /** Relógios do ator. Retorna false enquanto ele está congelado pelo impacto. */
  private tickActor(a: Actor): boolean {
    a.prev = { ...a.pos };
    if (a.hitstopMs > 0) { a.hitstopMs = Math.max(0, a.hitstopMs - STEP_MS); return false; }
    a.stateMs += STEP_MS;
    a.invulnerableMs = Math.max(0, a.invulnerableMs - STEP_MS);
    return true;
  }

  private moveActor(a: Actor): void {
    if (a.hitstopMs > 0) return;
    const dt = STEP_MS / 1000;
    const k0 = a.slow?.scale ?? 1, vx = a.vel.x * k0 + a.knock.x, vy = a.vel.y * k0 + a.knock.y;
    if (vx || vy) a.pos = this.collision.move(a.pos, vx * dt, vy * dt, a.radius);
    const k = Math.exp(-KNOCK_DECAY * dt);
    a.knock = Math.hypot(a.knock.x, a.knock.y) < 4 ? { x: 0, y: 0 } : { x: a.knock.x * k, y: a.knock.y * k };
  }

  private separateEnemies(): void {
    const list = [...this.enemies.values()].map((e) => e.actor).filter((a) => a.state !== 'dead');
    const p = this.player;
    const apart = (a: Actor, b: Actor, spacing: number, share: number) => {
      const d = dist(a.pos, b.pos), min = (a.radius + b.radius) * spacing;
      if (d >= min) return;
      const ang = d > 0.01 ? angleTo(b.pos, a.pos) : 0, push = Math.min(3, (min - d) * share);
      a.pos = this.collision.move(a.pos, Math.cos(ang) * push, Math.sin(ang) * push, a.radius);
    };
    for (let i = 0; i < list.length; i++) {
      const a = list[i] as Actor;
      for (let j = i + 1; j < list.length; j++) { const b = list[j] as Actor; apart(a, b, ENEMY_SPACING, 0.25); apart(b, a, ENEMY_SPACING, 0.25); }
      // A esquiva atravessa inimigos; fora dela, eles cedem o espaço ao jogador.
      if (p.state !== 'dead' && p.state !== 'dodging') apart(a, p, PLAYER_SPACING, 0.6);
    }
  }

  private updateProjectiles(): void {
    const dt = STEP_MS / 1000;
    for (const p of [...this.projectiles.values()]) {
      const e = p.def.effect;
      if (e.kind !== 'projectile') continue;
      p.prev = { ...p.pos };
      if (e.homing) this.steer(p, (e.homing * Math.PI * dt) / 180);
      const next = { x: p.pos.x + p.vel.x * dt, y: p.pos.y + p.vel.y * dt };
      const wall = this.collision.sweep(p.pos, next, p.radius * 0.5);
      const owner = p.ownerId === this.player.id ? this.player : this.enemies.get(p.ownerId)?.actor;
      const hits: { t: number; target: Actor }[] = [];
      if (owner) for (const t of this.targetsOf(owner)) {
        if (p.hitIds.has(t.id)) continue;
        const at = this.bodyHit(p, next, t);
        if (at !== null && (wall === null || at <= wall)) hits.push({ t: at, target: t });
      }
      hits.sort((a, b) => a.t - b.t);
      let ended = false;
      for (const h of hits) {
        p.hitIds.add(h.target.id);
        const angle = Math.atan2(p.vel.y, p.vel.x);
        if (owner && !e.blast) this.applyHit(owner, h.target, p.def, angle, null);
        if (p.bouncesLeft > 0 && this.bounce(p, h.target)) { ended = true; break; }
        if (p.hitIds.size > e.pierce) {
          p.pos = along(p.pos, next, h.t);
          this.endProjectile(p, 'hit');
          ended = true;
          break;
        }
      }
      if (ended) continue;
      if (wall !== null) { p.pos = along(p.pos, next, wall); this.endProjectile(p, 'wall'); continue; }
      p.pos = next;
      p.travelled += e.speed * dt;
      if (p.travelled >= e.range || next.x < 0 || next.y < 0 || next.x > this.map.width || next.y > this.map.height) this.endProjectile(p, 'range');
    }
  }

  private steer(p: Projectile, max: number): void {
    const t = p.targetId === null ? null : p.targetId === this.player.id ? this.player : this.enemies.get(p.targetId)?.actor;
    if (!t || t.state === 'dead' || p.hitIds.has(t.id)) return;
    const now = Math.atan2(p.vel.y, p.vel.x), d = angleDiff(now, angleTo(p.pos, t.pos)), to = now + Math.max(-max, Math.min(max, d)), s = Math.hypot(p.vel.x, p.vel.y);
    p.vel = { x: Math.cos(to) * s, y: Math.sin(to) * s };
  }

  /** Salta do alvo atingido para o mais próximo ainda não atingido. */
  private bounce(p: Projectile, hit: Actor): boolean {
    let next: Actor | null = null, best = BOUNCE_RANGE;
    for (const t of this.targetsOf(this.player)) {
      const d = dist(hit.pos, t.pos);
      if (!p.hitIds.has(t.id) && d < best && this.collision.lineOfSight(hit.pos, t.pos)) { best = d; next = t; }
    }
    if (!next) return false;
    const ang = angleTo(hit.pos, next.pos), s = Math.hypot(p.vel.x, p.vel.y);
    p.bouncesLeft--; p.travelled = 0; p.targetId = next.id;
    p.pos = { ...hit.pos }; p.vel = { x: Math.cos(ang) * s, y: Math.sin(ang) * s };
    this.emit({ type: 'bounce', id: p.id, from: { ...hit.pos }, to: { ...next.pos } });
    return true;
  }

  private bodyHit(p: Projectile, next: Vec2, t: Actor): number | null {
    let first: number | null = null;
    for (const off of BODY_OFFSETS) {
      const at = segmentCircle(p.pos, next, { x: t.pos.x, y: t.pos.y + off }, t.radius + p.radius);
      if (at !== null && (first === null || at < first)) first = at;
    }
    return first;
  }

  private endProjectile(p: Projectile, reason: 'hit' | 'wall' | 'range' | 'cleared'): void {
    this.projectiles.delete(p.id);
    const e = p.def.effect;
    if (e.kind === 'projectile' && e.blast && reason !== 'cleared') {
      this.emit({ type: 'blast', visual: p.visual, pos: { ...p.pos }, radius: e.blast });
      this.strikeCircle(p.pos, e.blast, p.def, p.hitIds);
    }
    this.emit({ type: 'projectileEnd', id: p.id, visual: p.visual, pos: { ...p.pos }, angle: Math.atan2(p.vel.y, p.vel.x), reason });
  }

  /* ---------- Áreas no chão ---------- */

  /** Atinge todos no círculo. `sure`: quem já foi tocado em cheio não depende de linha de visão. */
  private strikeCircle(at: Vec2, radius: number, def: ActionDef, sure?: Set<number>): void {
    const far = def.effect.kind === 'area' ? groundDist : dist;
    for (const t of this.targetsOf(this.player)) {
      if (far(at, t.pos) > radius + t.radius && !sure?.has(t.id)) continue;
      if (!sure?.has(t.id) && !this.collision.lineOfSight(at, t.pos)) continue;
      this.applyHit(this.player, t, def, dist(at, t.pos) > 1 ? angleTo(at, t.pos) : 0, null);
    }
  }

  private openArea(a: Actor, def: ActionDef): void {
    const e = def.effect;
    if (e.kind !== 'area') return;
    const area: Area = {
      id: this.nextId++, ownerId: a.id, def, visual: e.visual, pos: e.at === 'self' ? { ...a.pos } : this.controller.castPoint(e.reach), radius: e.radius,
      ageMs: 0, ticksDone: 0, nextMs: e.delayMs, waiting: e.trapMs !== undefined, targetId: this.controller.targeting.current?.id ?? null,
    };
    this.areas.set(area.id, area);
    this.emit({ type: 'areaStart', area });
    if (e.delayMs === 0) this.tickArea(area);
  }

  private updateAreas(): void {
    for (const a of [...this.areas.values()]) {
      const e = a.def.effect;
      if (e.kind !== 'area') continue;
      a.ageMs += STEP_MS;
      const t = e.follows && a.targetId !== null ? this.enemies.get(a.targetId)?.actor : null;
      if (t && t.state !== 'dead') {
        const d = dist(a.pos, t.pos), k = d > 1 ? Math.min(1, (FOLLOW_SPEED * STEP_MS) / 1000 / d) : 0;
        a.pos = { x: a.pos.x + (t.pos.x - a.pos.x) * k, y: a.pos.y + (t.pos.y - a.pos.y) * k };
      }
      if (a.waiting) {
        if (a.ageMs >= (e.trapMs ?? 0)) { this.endArea(a.id); continue; }
        if (a.ageMs < e.delayMs || !this.targetsOf(this.player).some((q) => groundDist(a.pos, q.pos) <= a.radius * TRAP_TRIGGER + q.radius)) continue;
        a.waiting = false; a.nextMs = 0;
      }
      if ((a.nextMs -= STEP_MS) <= 0) this.tickArea(a);
    }
  }

  private tickArea(a: Area): void {
    const e = a.def.effect;
    if (e.kind !== 'area') return;
    a.nextMs += e.everyMs;
    this.emit({ type: 'areaTick', id: a.id, visual: a.visual, pos: { ...a.pos }, first: a.ticksDone === 0 });
    this.strikeCircle(a.pos, a.radius, a.def);
    if (++a.ticksDone >= e.ticks) this.endArea(a.id);
  }

  private endArea(id: number): void { if (this.areas.delete(id)) this.emit({ type: 'areaEnd', id }); }

  /* ---------- Criação ---------- */

  private createPlayer(level = 1): Actor {
    const d = this.data.player, hp = d.baseHp + d.hpPerLevel * (level - 1);
    return {
      ...blankActor(this.map.playerSpawn), id: 0, kind: 'player', sprite: 'hero', name: 'Jogador', level, radius: d.radius,
      hp, maxHp: hp, power: d.basePower + d.powerPerLevel * (level - 1), defense: d.defense,
    };
  }

  spawnEnemy(def: EnemyDef, pos: Vec2, area = this.map.spawnAreas[0]): EnemyBrain {
    const actor: Actor = {
      ...blankActor(pos), id: this.nextId++, kind: 'enemy', sprite: def.sprite, name: def.name, level: def.level, radius: def.radius,
      hp: def.hp, maxHp: def.hp, power: def.power, defense: def.defense, facing: this.rng.range(-Math.PI, Math.PI),
    };
    const home = area ?? { id: '', enemyId: def.id, x: pos.x, y: pos.y, radius: 100, maxAlive: 0, respawnMs: 0 };
    const brain = new EnemyBrain(this, actor, def, home);
    this.enemies.set(actor.id, brain);
    this.emit({ type: 'spawn', actorId: actor.id });
    return brain;
  }

  private updateSpawns(): void {
    for (const area of this.map.spawnAreas) {
      const timers = this.spawnTimers.get(area.id);
      if (!timers) continue;
      for (let i = timers.length - 1; i >= 0; i--) {
        timers[i] = (timers[i] ?? 0) - STEP_MS;
        if ((timers[i] ?? 0) > 0) continue;
        const pos = this.findSpawnPoint(area.x, area.y, area.radius, area.enemyId);
        if (pos) { timers.splice(i, 1); this.spawnEnemy(this.enemyDef(area.enemyId), pos, area); }
        else timers[i] = 500; // Jogador perto demais ou sem espaço: tenta de novo em meio segundo.
      }
    }
  }

  private enemyDef(id: string): EnemyDef {
    const d = this.data.enemies[id];
    if (!d) throw new Error(`O mapa "${this.map.id}" usa o inimigo desconhecido "${id}".`);
    return d;
  }

  private findSpawnPoint(x: number, y: number, radius: number, enemyId: string): Vec2 | null {
    const r = this.enemyDef(enemyId).radius;
    for (let i = 0; i < 12; i++) {
      const a = this.rng.range(0, Math.PI * 2), d = Math.sqrt(this.rng.next()) * radius;
      const p = { x: x + Math.cos(a) * d, y: y + Math.sin(a) * d };
      if (dist(p, this.player.pos) < SPAWN_CLEARANCE || this.collision.overlaps(p, r)) continue;
      if ([...this.enemies.values()].some((e) => dist(e.actor.pos, p) < 60)) continue;
      return p;
    }
    return null;
  }
}

function isMelee(e: EffectDef): e is Extract<EffectDef, { kind: 'arc' | 'line' }> { return e.kind === 'arc' || e.kind === 'line'; }

function along(a: Vec2, b: Vec2, t: number): Vec2 { return { x: a.x + (b.x - a.x) * t, y: a.y + (b.y - a.y) * t }; }

function blankActor(pos: Vec2) {
  return {
    pos: { ...pos }, prev: { ...pos }, vel: { x: 0, y: 0 }, knock: { x: 0, y: 0 }, facing: Math.PI / 2,
    state: 'idle' as const, stateMs: 0, stateDurationMs: 0, action: null, invulnerableMs: 0, hitstopMs: 0, stunned: false, running: false,
    slow: null, burn: null,
  };
}
