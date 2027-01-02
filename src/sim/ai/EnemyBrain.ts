import type { SpawnArea, Vec2, WeaponId } from '../../shared/types';
import type { EnemyAttack, EnemyDef } from '../../data/schema';
import { angleDiff, angleTo, clamp, dist } from '../../shared/math';
import type { Actor } from '../types';
import type { World } from '../world/World';
import { STEP_MS } from '../world/World';
import { setState } from '../combat/states';

type Mode = 'patrol' | 'chase' | 'return';

/** Quantos inimigos corpo a corpo podem atacar ao mesmo tempo; os outros cercam. */
const MAX_ATTACKERS = 2;
/** Atiradores têm a própria vez, sem disputar a dos que lutam de perto. */
const MAX_SHOOTERS = 3;
const LOSE_SIGHT_MS = 2500;
/** Depois de ferido, persegue por este tempo mesmo sem ver o jogador e fora do próprio território. */
const PROVOKED_MS = 9000;
const REPATH_MS = 200;
const RAID_SIGHT = 170, RAID_REACH = 48;
const PROBE_ANGLES = [0, 0.5, -0.5, 1, -1, 1.6, -1.6, 2.3, -2.3];

export class EnemyBrain {
  mode: Mode = 'patrol';
  private waypoint: Vec2 | null = null;
  private waitMs: number;
  private attackCooldownMs = 0;
  private immunityMs = 0;
  private unseenMs = 0;
  /** Lado preferido ao cercar o jogador, para não formarem fila. */
  private readonly flank: number;
  private returnMs = 0;
  private provokedMs = 0;
  private repathMs = 0;
  private via: Vec2 | null = null;
  /** Fase do chefe: 0 no começo. */
  phase = 0;
  /** Ao virar de fase, para e encara. */
  private breatheMs = 0;
  /** Golpe obrigatório ao trocar de fase. */
  private opening: string | null = null;
  private readonly resting = new Map<string, number>();
  private readonly melee: boolean;
  /** Alvo que não é o jogador: vai até ele e o desgasta, e só larga quem o atrapalhar de perto. */
  raid: (Vec2 & { bite(): void }) | null = null;

  /** `summoner`: quem chamou este inimigo. Some com ele. */
  constructor(private readonly w: World, readonly actor: Actor, readonly def: EnemyDef, readonly area: SpawnArea, readonly summoner: number | null = null) {
    this.melee = def.behavior !== 'ranged';
    this.waitMs = w.rng.range(300, 2500);
    this.flank = w.rng.next() < 0.5 ? -1 : 1;
  }

  private readonly damageBy = new Map<WeaponId, number>();

  credit(weapon: WeaponId, amount: number): void { this.damageBy.set(weapon, (this.damageBy.get(weapon) ?? 0) + amount); }
  /** Parte do dano que coube a cada arma. */
  shares(): [WeaponId, number][] {
    let total = 0;
    for (const v of this.damageBy.values()) total += v;
    return total > 0 ? [...this.damageBy].map(([id, v]) => [id, v / total]) : [];
  }

  get fighting(): boolean { return this.mode === 'chase'; }
  /** Golpes leves interrompem? Elites e chefes só cedem a atordoamentos. */
  canStagger(): boolean { return this.immunityMs <= 0 && this.def.poise >= 1; }
  staggered(): void { this.immunityMs = this.def.staggerImmunityMs; }
  canStun(): boolean { return this.immunityMs <= 0 || this.def.poise >= 1; }
  /** Está com o escudo erguido na direção de onde vem o golpe? */
  guards(from: Vec2): boolean {
    const a = this.actor, g = this.def.guard;
    return !!g && this.mode === 'chase' && (a.state === 'blocking' || a.state === 'moving' || a.state === 'idle') && Math.abs(angleDiff(a.facing, angleTo(a.pos, from))) <= (g.arcDeg * Math.PI) / 360;
  }
  private get pace(): number { return this.phase > 0 ? (this.def.phases?.[this.phase - 1]?.pace ?? 1) : 1; }
  /** Ritmo da recuperação e do intervalo; o aviso dos golpes nunca encurta. */
  get recoveryPace(): number { return this.pace; }
  onHurt(): void { this.unseenMs = 0; this.provokedMs = PROVOKED_MS; if (this.mode !== 'chase') this.alert(); }
  forget(): void { this.provokedMs = 0; if (this.mode === 'chase') this.startReturn(); }

  update(): void {
    const a = this.actor, p = this.w.player;
    this.attackCooldownMs = Math.max(0, this.attackCooldownMs - STEP_MS);
    this.immunityMs = Math.max(0, this.immunityMs - STEP_MS);
    this.provokedMs = Math.max(0, this.provokedMs - STEP_MS);
    this.repathMs -= STEP_MS;
    for (const [id, ms] of this.resting) if (ms <= STEP_MS) this.resting.delete(id); else this.resting.set(id, ms - STEP_MS);
    a.vel = { x: 0, y: 0 };
    if (a.state === 'dead') return;
    this.checkPhase();
    if (a.state === 'hit') { if (a.stateMs < a.stateDurationMs) return; setState(a, 'idle'); }
    if (a.action) {
      if (this.w.updateAction(a)) { this.driveAttack(); return; }
      setState(a, 'idle');
      this.attackCooldownMs = (this.def.attackIntervalMs * this.w.rng.range(0.8, 1.3)) / this.pace;
    }

    if (this.breatheMs > 0) { this.breatheMs -= STEP_MS; setState(a, 'idle'); a.facing = angleTo(a.pos, p.pos); return; }

    const d = dist(a.pos, p.pos), alive = p.state !== 'dead';
    const sees = alive && d <= (this.raid ? RAID_SIGHT : this.def.detectRange) && this.w.collision.lineOfSight(a.pos, p.pos);
    if (this.mode === 'patrol' && sees) this.alert();
    if (this.mode === 'chase') {
      this.unseenMs = sees ? 0 : this.unseenMs + STEP_MS;
      const lost = this.unseenMs > LOSE_SIGHT_MS || dist(p.pos, this.area) > this.area.radius + this.def.leashRange;
      if (!alive || (lost && this.provokedMs <= 0)) this.startReturn();
    }
    if (this.mode === 'chase') this.chase(d);
    else if (this.mode === 'return') this.goHome();
    else this.patrol();
  }

  private checkPhase(): void {
    const next = this.def.phases?.[this.phase], a = this.actor;
    if (!next || a.hp > a.maxHp * next.below) return;
    this.phase++;
    this.opening = next.opening ?? null;
    this.attackCooldownMs = Math.min(this.attackCooldownMs, 300);
    if (next.breatheMs) { this.breatheMs = next.breatheMs; if (a.action) setState(a, 'idle'); }
    this.w.emit({ type: 'phase', actorId: a.id, phase: this.phase, say: next.say });
  }

  private alert(): void {
    this.mode = 'chase'; this.unseenMs = 0; this.waypoint = null; this.repathMs = 0;
    this.attackCooldownMs = Math.max(this.attackCooldownMs, 250);
    this.w.emit({ type: 'alert', actorId: this.actor.id });
  }

  private startReturn(): void { this.mode = 'return'; this.returnMs = 0; this.waypoint = null; this.repathMs = 0; }

  private patrol(): void {
    const a = this.actor;
    if (this.raid) {
      if (dist(a.pos, this.raid) > RAID_REACH + a.radius) { this.walkTo(this.raid, this.def.runSpeed * 0.7, true); return; }
      a.facing = angleTo(a.pos, this.raid); setState(a, 'idle'); this.raid.bite();
      return;
    }
    if (!this.waypoint) {
      setState(a, 'idle');
      if ((this.waitMs -= STEP_MS) > 0) return;
      const ang = this.w.rng.range(0, Math.PI * 2), r = Math.sqrt(this.w.rng.next()) * this.area.radius;
      const q = { x: this.area.x + Math.cos(ang) * r, y: this.area.y + Math.sin(ang) * r };
      if (this.w.collision.overlaps(q, a.radius + 6)) { this.waitMs = 200; return; }
      this.waypoint = q;
      this.returnMs = 0;
      this.repathMs = 0;
    }
    this.returnMs += STEP_MS;
    // Desiste de um ponto inalcançável em vez de empurrar a parede para sempre.
    if (dist(a.pos, this.waypoint) < 10 || this.returnMs > 6000) { this.waypoint = null; this.waitMs = this.w.rng.range(900, 3200); return; }
    this.walkTo(this.waypoint, this.def.walkSpeed, false);
  }

  private goHome(): void {
    const a = this.actor;
    this.returnMs += STEP_MS;
    a.hp = Math.min(a.maxHp, a.hp + (a.maxHp * 0.25 * STEP_MS) / 1000);
    if (dist(a.pos, this.area) < this.area.radius * 0.6 || this.returnMs > 25000) {
      if (a.hp < a.maxHp && this.def.rank === 'boss') a.hp = a.maxHp;
      if (a.hp >= a.maxHp) { this.phase = 0; this.opening = null; }
      this.mode = 'patrol'; this.waitMs = 800;
      return;
    }
    this.walkTo(this.area, this.def.runSpeed * 0.8, true);
  }

  private chase(d: number): void {
    const a = this.actor, p = this.w.player, sight = this.w.collision.lineOfSight(a.pos, p.pos);
    if (this.attackCooldownMs <= 0 && sight && this.mayAttack()) {
      const pick = this.choose(d);
      if (pick) {
        if (pick.cooldownMs > 0) this.resting.set(pick.action.id, pick.cooldownMs);
        if (pick.action.id === this.opening) this.opening = null;
        this.w.startAction(a, pick.action, angleTo(a.pos, p.pos));
        return;
      }
    }
    const keep = this.def.keepDistance;
    if (keep && sight) {
      if (d < keep * 0.75 && this.retreat()) return;
      if (d <= keep * 1.35) { this.circle(d, keep); return; }
    }
    // Aproxima-se até o golpe mais curto que tem.
    const reach = Math.min(...this.def.attacks.filter((k) => k.phase <= this.phase).map((k) => k.range));
    if (d > reach * 0.9) {
      // Quem tem escudo chega andando de guarda erguida.
      const wary = this.def.guard && sight && d < 230;
      this.walkTo(p.pos, wary ? this.def.walkSpeed * 1.25 : this.def.runSpeed * (this.phase > 0 ? Math.min(1.2, this.pace) : 1), !wary, wary ? 'blocking' : 'moving');
      if (wary) a.facing = angleTo(a.pos, p.pos);
      return;
    }
    this.circle(d, reach, this.def.guard ? 'blocking' : 'moving');
  }

  /** No alcance, mas esperando a vez: circula devagar, sem dar as costas. */
  private circle(d: number, reach: number, state: 'moving' | 'blocking' = 'moving'): void {
    const a = this.actor, toP = angleTo(a.pos, this.w.player.pos), side = toP + (Math.PI / 2) * this.flank;
    const out = d < reach * 0.65 ? -0.8 : 0;
    this.steer(Math.atan2(Math.sin(side) + Math.sin(toP) * out, Math.cos(side) + Math.cos(toP) * out), this.def.walkSpeed);
    a.facing = toP;
    a.running = false;
    setState(a, state);
  }

  /** Foge para longe do jogador. Encurralado, devolve falso e luta. */
  private retreat(): boolean {
    const a = this.actor, away = angleTo(this.w.player.pos, a.pos);
    for (const off of [0, 0.7, -0.7, 1.2, -1.2]) {
      const t = away + off * this.flank;
      if (this.w.collision.overlaps({ x: a.pos.x + Math.cos(t) * 54, y: a.pos.y + Math.sin(t) * 54 }, a.radius)) continue;
      a.vel = { x: Math.cos(t) * this.def.runSpeed * 0.85, y: Math.sin(t) * this.def.runSpeed * 0.85 };
      a.facing += clamp(angleDiff(a.facing, t), -0.25, 0.25);
      a.running = true;
      setState(a, 'moving');
      return true;
    }
    return false;
  }

  /** Sorteia entre os golpes que alcançam o jogador agora. */
  private choose(d: number): EnemyAttack | null {
    const free = this.def.attacks.filter((k) => k.phase <= this.phase && !this.resting.has(k.action.id) && this.useful(k));
    const forced = this.opening ? this.def.attacks.find((k) => k.action.id === this.opening) : undefined;
    if (forced) return forced;
    const can = free.filter((k) => d >= k.minRange && d <= k.range);
    let r = this.w.rng.next() * can.reduce((s, k) => s + k.weight, 0);
    for (const k of can) if ((r -= k.weight) < 0) return k;
    return can.at(-1) ?? null;
  }

  private useful(k: EnemyAttack): boolean {
    const e = k.action.effect;
    return e.kind !== 'summon' || this.w.summonedBy(this.actor.id) < e.max;
  }

  /** Elites e chefes não esperam a vez. */
  private mayAttack(): boolean {
    if (this.def.rank !== 'normal') return true;
    let n = 0;
    for (const e of this.w.awake) if (e.actor.action && e.melee === this.melee && e.def.rank === 'normal') n++;
    return n < (this.melee ? MAX_ATTACKERS : MAX_SHOOTERS);
  }

  private driveAttack(): void {
    const a = this.actor, act = a.action;
    if (!act) return;
    if (act.phase === 'windup' && act.phaseMs < act.def.windupMs * (act.def.effect.kind === 'projectile' ? 0.8 : 0.55)) {
      // Acompanha o alvo só no começo do aviso; depois a direção fica travada e dá para sair dela.
      const turn = (3.2 * STEP_MS) / 1000;
      act.angle += clamp(angleDiff(act.angle, angleTo(a.pos, this.w.player.pos)), -turn, turn);
      a.facing = act.angle;
    }
    if (act.phase === 'active') {
      const s = act.def.lunge / (act.def.activeMs / 1000);
      a.vel = { x: Math.cos(act.angle) * s, y: Math.sin(act.angle) * s };
      const { crashMs } = act.def;
      if (crashMs && this.w.collision.overlaps({ x: a.pos.x + Math.cos(act.angle) * 14, y: a.pos.y + Math.sin(act.angle) * 14 }, a.radius)) this.w.crash(a, crashMs);
    }
  }

  private walkTo(target: Vec2, speed: number, running: boolean, state: 'moving' | 'blocking' = 'moving'): void {
    const a = this.actor;
    a.running = running;
    setState(a, state);
    if (this.repathMs <= 0) { this.repathMs = REPATH_MS; const n = this.w.nav.next(a.pos, target, a.radius); this.via = n === target ? null : n; }
    // Sem curva no caminho, segue o próprio alvo, que se move entre um cálculo e outro.
    const to = this.via ?? target;
    const went = this.steer(angleTo(a.pos, to), speed, Math.min(46, dist(a.pos, to)));
    a.facing += clamp(angleDiff(a.facing, went), -0.2, 0.2);
  }

  /** Escolhe o desvio mais próximo do rumo desejado que esteja livre logo à frente. */
  private steer(angle: number, speed: number, look = 46): number {
    const a = this.actor;
    let best = angle;
    for (const off of PROBE_ANGLES) {
      const t = angle + off * this.flank;
      const probe = { x: a.pos.x + Math.cos(t) * look, y: a.pos.y + Math.sin(t) * look };
      if (!this.w.collision.overlaps(probe, a.radius)) { best = t; break; }
    }
    a.vel = { x: Math.cos(best) * speed, y: Math.sin(best) * speed };
    return best;
  }
}
