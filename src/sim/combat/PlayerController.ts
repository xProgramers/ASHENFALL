import type { Vec2, WeaponId } from '../../shared/types';
import type { ActionDef } from '../../data/schema';
import { angleTo, dist } from '../../shared/math';
import type { PlayerCommand } from '../types';
import type { Slot } from '../weapons/Arsenal';
import type { World } from '../world/World';
import { STEP_MS } from '../world/World';
import { canCancel, setState } from './states';
import { Targeting } from './Targeting';

/** Com o alvo até esta distância, o personagem não tira os olhos dele, ande para onde andar. */
const FACE_RANGE = 480;

type Buffered = { kind: 'attack' } | { kind: 'dodge' } | { kind: 'skill'; slot: Slot } | { kind: 'weapon'; id: WeaponId };

/** Traduz comandos em ações, respeitando estados, cancelamentos, memória de comandos e recargas. */
export class PlayerController {
  private buffer: { cmd: Buffered; leftMs: number } | null = null;
  private comboIndex = 0;
  private comboLeftMs = 0;
  private dodgeCooldownMs = 0;
  /** Segunda esquiva, para quem ascendeu três vezes. */
  private spareDodge = true;
  private dodgeAngle = 0;
  /** Depois da esquiva, por quanto tempo o ataque ainda sai como golpe de esquiva. */
  private afterDodgeMs = 0;
  private evadeBuffMs = 0;
  /** A esquiva atual já rendeu o prêmio? Um só por esquiva. */
  private evaded = false;
  private sinceBlockMs = 9999;
  /** O bloqueio atual foi erguido com a janela de contra-ataque armada? */
  private counterArmed = false;
  counterBuffMs = 0;
  /** Tempo restante para as habilidades de resposta ao bloqueio. */
  afterBlockMs = 0;
  /** Último cursor e última direção pedidos: decidem onde caem áreas e teletransportes. */
  private aim: Vec2 = { x: 0, y: 0 };
  private move: Vec2 = { x: 0, y: 0 };
  private blockHeld = false;
  /** O bloqueio foi apertado depois que a ação atual começou? Só então ele a interrompe na preparação. */
  private blockFresh = false;
  /** Até o fim disto, nada de correr: acabou de lutar. */
  private sprintRestMs = 0;

  readonly targeting: Targeting;

  constructor(private readonly w: World) { this.targeting = new Targeting(w); }

  reset(): void {
    this.buffer = null; this.comboIndex = 0; this.dodgeCooldownMs = 0; this.counterBuffMs = 0; this.evadeBuffMs = 0; this.afterDodgeMs = 0; this.afterBlockMs = 0; this.counterArmed = false; this.sinceBlockMs = 9999;
    this.targeting.clear();
  }

  canCounter(): boolean { return this.counterArmed && this.w.player.stateMs <= this.w.block.counterWindowMs; }
  gainCounter(): void { this.counterBuffMs = this.w.block.counterBuffMs; this.counterArmed = false; }
  /** Quanto o próximo golpe ganha por um contra-ataque ou por uma esquiva na hora certa; não se somam. */
  consumeOpening(): number {
    const k = Math.max(this.counterBuffMs > 0 ? this.w.block.counterDamage : 1, this.evadeBuffMs > 0 ? this.w.data.player.dodgeStrike.perfectDamage : 1);
    this.counterBuffMs = this.evadeBuffMs = 0;
    return k;
  }
  /** Um golpe atravessou a esquiva. Devolve se foi o primeiro, que vale o prêmio. */
  gainEvade(): boolean {
    if (this.evaded || !this.w.arsenal.weapon.dodgeStrike) return false;
    this.evaded = true; this.evadeBuffMs = this.w.data.player.dodgeStrike.perfectMs;
    return true;
  }
  private dodgeReady(): boolean { return this.dodgeCooldownMs <= 0 || (this.spareDodge && this.w.perk('doubleDodge')); }
  /** Há uma esquiva pronta à espera: a sequência de golpes para no que já saiu. */
  wantsOut(): boolean { return this.buffer?.cmd.kind === 'dodge' && this.dodgeReady(); }

  /** Levar um golpe também corta a corrida. */
  breakSprint(): void { this.sprintRestMs = this.w.data.player.sprint.breakMs; }

  onBlocked(): void { this.afterBlockMs = this.w.data.player.afterBlockMs; }

  /** Ponto do chão onde uma área deve cair: os pés do alvo ou o cursor, até o alcance. */
  castPoint(reach: number): Vec2 {
    const p = this.w.player.pos, to = this.targeting.current?.pos ?? this.aim, d = dist(p, to), k = d > reach ? reach / d : 1;
    return { x: p.x + (to.x - p.x) * k, y: p.y + (to.y - p.y) * k };
  }

  /** Para onde some o teletransporte: as teclas mandam; parado, foge do alvo. */
  blinkAngle(): number {
    const p = this.w.player, t = this.targeting.current;
    if (this.move.x || this.move.y) return Math.atan2(this.move.y, this.move.x);
    return t ? angleTo(t.pos, p.pos) : p.facing;
  }

  /** Roda em todo passo, inclusive durante a pausa de impacto, para não perder teclas. */
  readInput(cmd: PlayerCommand): void {
    this.w.arsenal.tick(STEP_MS);
    this.aim = cmd.aim; this.move = cmd.move;
    this.afterBlockMs = Math.max(0, this.afterBlockMs - STEP_MS);
    this.dodgeCooldownMs = Math.max(0, this.dodgeCooldownMs - STEP_MS);
    if (this.dodgeCooldownMs === 0) this.spareDodge = true;
    this.comboLeftMs = Math.max(0, this.comboLeftMs - STEP_MS);
    this.counterBuffMs = Math.max(0, this.counterBuffMs - STEP_MS);
    this.evadeBuffMs = Math.max(0, this.evadeBuffMs - STEP_MS);
    this.afterDodgeMs = Math.max(0, this.afterDodgeMs - STEP_MS);
    this.sinceBlockMs += STEP_MS;
    this.sprintRestMs = Math.max(0, this.sprintRestMs - STEP_MS);
    if (cmd.potionPressed) this.w.drink(cmd.potionPressed);
    if (cmd.targetPressed) this.targeting.cycle();
    this.targeting.update();
    if (!cmd.block) this.blockFresh = false;
    else if (!this.blockHeld) this.blockFresh = true;
    this.blockHeld = cmd.block;
    const skillWaits = this.buffer?.cmd.kind === 'skill';
    // Habilidade pedida no meio de um golpe não se perde: o tempo dela só corre quando o golpe acaba.
    // O ataque pedido na esquiva espera a hora de sair dela, e a pausa de impacto não gasta a memória.
    const held = this.w.player.hitstopMs > 0 || (skillWaits && this.w.player.action) || (this.buffer?.cmd.kind === 'attack' && this.w.player.state === 'dodging');
    if (this.buffer && !held && (this.buffer.leftMs -= STEP_MS) <= 0) this.buffer = null;
    const { inputBufferMs: leftMs, skillBufferMs, dodgeBufferMs } = this.w.data.player;
    if (cmd.dodgePressed) this.buffer = { cmd: { kind: 'dodge' }, leftMs: dodgeBufferMs };
    else if (cmd.skillPressed !== null) { if (this.checkSkill(cmd.skillPressed)) this.buffer = { cmd: { kind: 'skill', slot: cmd.skillPressed }, leftMs: skillBufferMs }; }
    else if (cmd.weaponPressed !== null) { const id = this.w.arsenal.quick[cmd.weaponPressed]; if (id !== this.w.arsenal.current) this.buffer = { cmd: { kind: 'weapon', id }, leftMs: 600 }; }
    // Clicar de novo para atacar não toma o lugar da habilidade nem da esquiva que já está na fila.
    else if (cmd.attackPressed && this.buffer?.cmd.kind !== 'skill' && this.buffer?.cmd.kind !== 'dodge') this.buffer = { cmd: { kind: 'attack' }, leftMs };
  }

  update(cmd: PlayerCommand): void {
    const p = this.w.player, d = this.w.data.player;
    p.sprinting = false;
    if (p.state === 'dead') { p.vel = { x: 0, y: 0 }; this.buffer = null; return; }
    const move = normalize(cmd.move);
    const target = this.targeting.current, watch = target && dist(p.pos, target.pos) <= FACE_RANGE ? angleTo(p.pos, target.pos) : null;

    if (p.state === 'hit') {
      p.vel = { x: 0, y: 0 };
      if (p.stateMs >= p.stateDurationMs) setState(p, 'idle');
      else return;
    }
    if (p.state === 'dodging') {
      const striking = this.w.arsenal.weapon.dodgeStrike && p.stateMs >= d.dodgeStrike.fromMs && (this.buffer ? this.buffer.cmd.kind === 'attack' : cmd.attack && !cmd.block);
      if (p.stateMs < this.w.dodge.durationMs && !striking) { this.driveDodge(); return; }
      this.afterDodgeMs = d.dodgeStrike.afterMs;
      setState(p, 'idle');
    }
    if (p.action) {
      const over = !this.w.updateAction(p), { def, phase, phaseMs } = p.action;
      const chains = def.chainAfterMs !== undefined && phase === 'recovery' && phaseMs >= def.chainAfterMs
        && (this.buffer ? this.buffer.cmd.kind === 'attack' : cmd.attack && !cmd.block);
      if (over || chains) {
        const combo = this.w.arsenal.weapon.basicCombo;
        if (def.id === combo[this.comboIndex]?.id) {
          this.comboIndex = (this.comboIndex + 1) % combo.length;
          this.comboLeftMs = 350;
        }
        setState(p, 'idle');
      }
    }

    if (this.tryStart(move, cmd)) return;

    if (p.action) { this.breakSprint(); this.driveAction(move); return; }

    if (cmd.block) {
      if (p.state !== 'blocking') {
        this.counterArmed = this.sinceBlockMs >= this.w.block.counterRearmMs;
        setState(p, 'blocking');
        this.w.emit({ type: 'blockStart', actorId: p.id });
      }
      this.sinceBlockMs = 0;
      this.breakSprint();
      p.facing = watch ?? angleTo(p.pos, cmd.aim);
      this.accelerate(move, d.runSpeed * this.w.block.moveScale);
      return;
    }
    const moving = move.x !== 0 || move.y !== 0;
    const sprint = p.sprinting = cmd.sprint && moving && this.sprintRestMs <= 0 && !this.w.errands.carrying;
    this.accelerate(move, d.runSpeed * (1 + this.w.speedBonus) * (sprint ? d.sprint.scale : 1));
    p.running = moving;
    setState(p, moving ? 'moving' : 'idle');
    // Correndo, olha para onde vai, mesmo com um alvo por perto.
    if (watch !== null && !sprint) p.facing = watch;
    else if (moving) p.facing = Math.atan2(move.y, move.x);
  }

  private tryStart(move: Vec2, cmd: PlayerCommand): boolean {
    const p = this.w.player, want = this.buffer?.cmd;
    if (want?.kind === 'dodge' && this.dodgeReady() && canCancel(p)) {
      if (this.dodgeCooldownMs > 0) this.spareDodge = false;
      this.buffer = null;
      this.dodgeAngle = move.x || move.y ? Math.atan2(move.y, move.x) : p.facing + (this.targeting.current ? Math.PI : 0); // parado diante do alvo, recua
      this.dodgeCooldownMs = this.w.dodge.durationMs + this.w.dodge.cooldownMs * this.w.dodgeCooldownScale;
      this.comboIndex = 0;
      this.evaded = false;
      setState(p, 'dodging', this.w.dodge.durationMs);
      this.w.emit({ type: 'dodge', actorId: p.id, angle: this.dodgeAngle });
      this.driveDodge();
      return true;
    }
    if (want?.kind === 'weapon' && canCancel(p) && p.action?.phase !== 'windup') {
      this.buffer = null;
      if (p.action) setState(p, 'idle');
      this.comboIndex = 0;
      if (this.w.arsenal.switchTo(want.id)) this.w.onSwitch();
      return false;
    }
    if (cmd.block && p.action && (this.blockFresh || p.action.phase === 'recovery') && canCancel(p)) { setState(p, 'idle'); return false; }
    if (p.action) return false;
    if (want?.kind === 'skill') {
      const def = this.w.arsenal.equipped(want.slot);
      this.buffer = null;
      if (def && this.checkSkill(want.slot) && this.begin(def, cmd.aim)) {
        this.w.pay(def);
        this.w.arsenal.startCooldown(def, 1 - this.w.stats.cooldown);
        if (def.needsBlock) this.afterBlockMs = 0;
        this.comboIndex = 0;
        this.blockFresh = false;
        return true;
      }
    }
    if (want?.kind === 'attack' || (cmd.attack && !cmd.block)) {
      this.buffer = null;
      if (this.comboLeftMs <= 0) this.comboIndex = 0;
      const { basicCombo, dodgeStrike } = this.w.arsenal.weapon;
      const def = this.afterDodgeMs > 0 && dodgeStrike ? dodgeStrike : basicCombo[this.comboIndex] as ActionDef;
      this.afterDodgeMs = 0;
      this.blockFresh = false;
      return this.begin(def, cmd.aim);
    }
    return false;
  }

  /** Todo golpe nasce apontado para o alvo; sem ninguém por perto, vai para o cursor. */
  private begin(def: ActionDef, aim: Vec2): boolean {
    const p = this.w.player, t = this.targeting.choose(aim, def);
    return this.w.startAction(p, def, angleTo(p.pos, t?.pos ?? aim));
  }

  /** A sequência de golpes é da arma: outra na mão recomeça do primeiro. */
  endCombo(): void { this.comboIndex = 0; this.comboLeftMs = 0; }

  private checkSkill(slot: Slot): boolean {
    const def = this.w.arsenal.equipped(slot);
    const deny = (reason: 'mana' | 'cooldown' | 'locked' | 'block') => { this.w.emit({ type: 'denied', reason, slot }); return false; };
    if (!def) return deny('locked');
    // Uma recarga que termina dentro da memória de comandos ainda vale.
    if (this.w.arsenal.cooldownOf(def.id) > this.w.data.player.inputBufferMs) return deny('cooldown');
    if (def.needsBlock && this.afterBlockMs <= 0) return deny('block');
    return this.w.mana >= this.w.costOf(def) || deny('mana');
  }

  private driveDodge(): void {
    const p = this.w.player, g = this.w.dodge;
    const t = p.stateMs / g.durationMs;
    // Rápida no começo e suave no fim; a média do perfil é 1, então a distância total é exata.
    const speed = (g.distance / (g.durationMs / 1000)) * (1.6 - 1.2 * t);
    p.vel = { x: Math.cos(this.dodgeAngle) * speed, y: Math.sin(this.dodgeAngle) * speed };
    p.facing = this.dodgeAngle;
    const safe = p.stateMs >= g.invulnerableFromMs && p.stateMs < g.invulnerableToMs;
    // Só acrescenta: a proteção que já existia (após um golpe ou ao renascer) continua valendo.
    if (safe) p.invulnerableMs = Math.max(p.invulnerableMs, STEP_MS);
  }

  private driveAction(move: Vec2): void {
    const p = this.w.player, a = p.action;
    if (!a) return;
    const t = this.targeting.current;
    // Na preparação o golpe acompanha o alvo; depois que sai, a direção não muda mais.
    if (a.phase === 'windup' && t) p.facing = a.angle = angleTo(p.pos, t.pos);
    if (a.phase === 'active' && a.def.evades) p.invulnerableMs = Math.max(p.invulnerableMs, STEP_MS);
    const speed = this.w.data.player.runSpeed * (1 + this.w.speedBonus) * a.def.moveScale;
    // Recuando, o avanço do golpe não briga com as teclas.
    const away = move.x * Math.cos(a.angle) + move.y * Math.sin(a.angle) < -0.1 && a.def.moveScale > 0;
    // O salto para em cima do alvo, em vez de passar por ele.
    const there = a.def.effect.kind === 'area' && !!t && dist(p.pos, t.pos) < 44;
    const lunge = a.phase === 'active' && !away && !there ? (a.def.lunge / (a.def.activeMs / 1000)) * this.w.paceOf(p) : 0;
    p.running = move.x !== 0 || move.y !== 0;
    p.vel = { x: move.x * speed + Math.cos(a.angle) * lunge, y: move.y * speed + Math.sin(a.angle) * lunge };
  }

  private accelerate(dir: Vec2, speed: number): void {
    const p = this.w.player, max = (this.w.data.player.acceleration * STEP_MS) / 1000;
    const dx = dir.x * speed - p.vel.x, dy = dir.y * speed - p.vel.y, d = Math.hypot(dx, dy);
    p.vel = d <= max ? { x: dir.x * speed, y: dir.y * speed } : { x: p.vel.x + (dx / d) * max, y: p.vel.y + (dy / d) * max };
  }
}

function normalize(v: Vec2): Vec2 {
  const d = Math.hypot(v.x, v.y);
  return d > 1 ? { x: v.x / d, y: v.y / d } : v;
}
