import type { SpawnArea, Vec2, WeaponId } from '../../shared/types';
import type { EnemyDef } from '../../data/schema';
import { angleDiff, angleTo, clamp, dist } from '../../shared/math';
import type { Actor } from '../types';
import type { World } from '../world/World';
import { STEP_MS } from '../world/World';
import { setState } from '../combat/states';

type Mode = 'patrol' | 'chase' | 'return';

/** Quantos inimigos corpo a corpo podem atacar ao mesmo tempo; os outros cercam. */
const MAX_ATTACKERS = 2;
const LOSE_SIGHT_MS = 2500;
/** Depois de ferido, persegue por este tempo mesmo sem ver o jogador e fora do próprio território. */
const PROVOKED_MS = 9000;
const REPATH_MS = 200;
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

  constructor(private readonly w: World, readonly actor: Actor, readonly def: EnemyDef, readonly area: SpawnArea) {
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
  canStagger(): boolean { return this.immunityMs <= 0; }
  staggered(): void { this.immunityMs = this.def.staggerImmunityMs; }
  onHurt(): void { this.unseenMs = 0; this.provokedMs = PROVOKED_MS; if (this.mode !== 'chase') this.alert(); }
  forget(): void { this.provokedMs = 0; if (this.mode === 'chase') this.startReturn(); }

  update(): void {
    const a = this.actor, p = this.w.player;
    this.attackCooldownMs = Math.max(0, this.attackCooldownMs - STEP_MS);
    this.immunityMs = Math.max(0, this.immunityMs - STEP_MS);
    this.provokedMs = Math.max(0, this.provokedMs - STEP_MS);
    this.repathMs -= STEP_MS;
    a.vel = { x: 0, y: 0 };
    if (a.state === 'dead') return;
    if (a.state === 'hit') { if (a.stateMs < a.stateDurationMs) return; setState(a, 'idle'); }
    if (a.action) {
      if (this.w.updateAction(a)) { this.driveAttack(); return; }
      setState(a, 'idle');
      this.attackCooldownMs = this.def.attackIntervalMs * this.w.rng.range(0.8, 1.3);
    }

    const d = dist(a.pos, p.pos), alive = p.state !== 'dead';
    const sees = alive && d <= this.def.detectRange && this.w.collision.lineOfSight(a.pos, p.pos);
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

  private alert(): void {
    this.mode = 'chase'; this.unseenMs = 0; this.waypoint = null; this.repathMs = 0;
    this.attackCooldownMs = Math.max(this.attackCooldownMs, 250);
    this.w.emit({ type: 'alert', actorId: this.actor.id });
  }

  private startReturn(): void { this.mode = 'return'; this.returnMs = 0; this.waypoint = null; this.repathMs = 0; }

  private patrol(): void {
    const a = this.actor;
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
    if (dist(a.pos, this.area) < this.area.radius * 0.6 || this.returnMs > 25000) { this.mode = 'patrol'; this.waitMs = 800; return; }
    this.walkTo(this.area, this.def.runSpeed * 0.8, true);
  }

  private chase(d: number): void {
    const a = this.actor, p = this.w.player, reach = this.def.attackRange;
    if (d <= reach && this.attackCooldownMs <= 0 && this.attackers() < MAX_ATTACKERS && this.w.collision.lineOfSight(a.pos, p.pos)) {
      this.w.startAction(a, this.def.attack, angleTo(a.pos, p.pos));
      return;
    }
    if (d > reach * 0.9) { this.walkTo(p.pos, this.def.runSpeed, true); return; }
    // No alcance, mas esperando a vez: circula devagar, sem dar as costas.
    const toP = angleTo(a.pos, p.pos), side = toP + (Math.PI / 2) * this.flank;
    const out = d < reach * 0.65 ? -0.8 : 0;
    this.steer(Math.atan2(Math.sin(side) + Math.sin(toP) * out, Math.cos(side) + Math.cos(toP) * out), this.def.walkSpeed);
    a.facing = toP;
    a.running = false;
    setState(a, 'moving');
  }

  private attackers(): number {
    let n = 0;
    for (const e of this.w.enemies.values()) if (e.actor.action) n++;
    return n;
  }

  private driveAttack(): void {
    const a = this.actor, act = a.action;
    if (!act) return;
    if (act.phase === 'windup' && act.phaseMs < act.def.windupMs * 0.55) {
      // Acompanha o alvo só no começo do aviso; depois a direção fica travada e dá para sair dela.
      const turn = (3.2 * STEP_MS) / 1000;
      act.angle += clamp(angleDiff(act.angle, angleTo(a.pos, this.w.player.pos)), -turn, turn);
      a.facing = act.angle;
    }
    if (act.phase === 'active') {
      const s = act.def.lunge / (act.def.activeMs / 1000);
      a.vel = { x: Math.cos(act.angle) * s, y: Math.sin(act.angle) * s };
    }
  }

  private walkTo(target: Vec2, speed: number, running: boolean): void {
    const a = this.actor;
    a.running = running;
    setState(a, 'moving');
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
