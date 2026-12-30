import Phaser from 'phaser';
import type { Vec2 } from '../../shared/types';
import type { ActionDef } from '../../data/schema';
import type { Actor, Projectile } from '../../sim/types';
import { lerp } from '../../shared/math';

/** Altura visual do tronco: a simulação é no chão, os golpes acontecem na altura do peito. */
const CHEST = 38;
const TOP = 80000;

interface Slash { g: Phaser.GameObjects.Graphics; age: number; life: number; actor: Actor; def: ActionDef; angle: number; dirSign: number; color: number }
interface Label { t: Phaser.GameObjects.Text; age: number; vx: number; x: number; y: number; big: boolean }

export function createEffectTextures(scene: Phaser.Scene): void {
  if (scene.textures.exists('fx-dot')) return;
  const radial = (key: string, size: number, stops: [number, string][]) => {
    const c = scene.textures.createCanvas(key, size, size);
    if (!c) return;
    const r = c.context.createRadialGradient(size / 2, size / 2, 0, size / 2, size / 2, size / 2);
    for (const [at, color] of stops) r.addColorStop(at, color);
    c.context.fillStyle = r;
    c.context.fillRect(0, 0, size, size);
    c.refresh();
  };
  radial('fx-dot', 16, [[0, '#fff'], [0.45, 'rgba(255,255,255,.9)'], [1, 'rgba(255,255,255,0)']]);
  radial('fx-glow', 128, [[0, 'rgba(255,255,255,.95)'], [0.25, 'rgba(255,255,255,.45)'], [1, 'rgba(255,255,255,0)']]);
  radial('fx-shadow', 64, [[0, 'rgba(24,22,38,1)'], [0.55, 'rgba(24,22,38,.75)'], [1, 'rgba(24,22,38,0)']]);
  const s = scene.textures.createCanvas('fx-spark', 32, 6);
  if (s) {
    const l = s.context.createLinearGradient(0, 0, 32, 0);
    l.addColorStop(0, 'rgba(255,255,255,0)'); l.addColorStop(0.8, '#fff'); l.addColorStop(1, '#fff');
    s.context.fillStyle = l;
    s.context.beginPath(); s.context.moveTo(0, 3); s.context.lineTo(28, 0); s.context.lineTo(32, 3); s.context.lineTo(28, 6); s.context.fill();
    s.refresh();
  }
}

export class Effects {
  private readonly sparks: Phaser.GameObjects.Particles.ParticleEmitter;
  private readonly dust: Phaser.GameObjects.Particles.ParticleEmitter;
  private readonly embers: Phaser.GameObjects.Particles.ParticleEmitter;
  private readonly slashes: Slash[] = [];
  private readonly slashPool: Phaser.GameObjects.Graphics[] = [];
  private readonly labels: Label[] = [];
  private readonly labelPool: Phaser.GameObjects.Text[] = [];
  private readonly bolts = new Map<number, { p: Projectile; glow: Phaser.GameObjects.Image; core: Phaser.GameObjects.Image; shadow: Phaser.GameObjects.Image }>();
  private readonly telegraph: Phaser.GameObjects.Graphics;
  private readonly rings: { g: Phaser.GameObjects.Image; age: number; life: number; size: number }[] = [];
  private sparkAngle = 0;

  constructor(private readonly scene: Phaser.Scene) {
    this.sparks = scene.add.particles(0, 0, 'fx-spark', {
      emitting: false, maxAliveParticles: 160, lifespan: { min: 120, max: 300 }, speed: { min: 160, max: 620 },
      angle: { onEmit: () => Phaser.Math.RadToDeg(this.sparkAngle) + Phaser.Math.Between(-38, 38) },
      rotate: { onEmit: (p) => (p ? Phaser.Math.RadToDeg(Math.atan2(p.velocityY, p.velocityX)) : 0) },
      scaleX: { start: 1, end: 0.1 }, scaleY: { start: 0.9, end: 0.2 }, tint: [0xfff3cf, 0xffd37a, 0xff9d4d], blendMode: 'ADD',
    }).setDepth(TOP);
    this.dust = scene.add.particles(0, 0, 'fx-dot', {
      emitting: false, maxAliveParticles: 80, lifespan: { min: 260, max: 520 }, speed: { min: 14, max: 70 }, angle: { min: 180, max: 360 },
      scale: { start: 0.7, end: 1.7 }, alpha: { start: 0.32, end: 0 }, tint: [0xb9a684, 0xa39372, 0xc9bb98],
    });
    this.embers = scene.add.particles(0, 0, 'fx-dot', {
      emitting: false, maxAliveParticles: 180, lifespan: { min: 180, max: 460 }, speed: { min: 20, max: 170 }, angle: { min: 0, max: 360 },
      scale: { start: 0.75, end: 0 }, tint: [0xffe0a0, 0xff9a3c, 0xe2552a], blendMode: 'ADD',
    }).setDepth(TOP);
    this.telegraph = scene.add.graphics().setDepth(-0.5);
  }

  slash(actor: Actor, def: ActionDef, angle: number): void {
    if (def.effect.kind === 'projectile') return;
    const g = this.slashPool.pop() ?? this.scene.add.graphics();
    g.setVisible(true).setBlendMode(Phaser.BlendModes.ADD);
    const enemy = actor.kind === 'enemy';
    this.slashes.push({ g, age: 0, life: enemy ? 170 : 150, actor, def, angle, dirSign: def.clip === 'attack2' ? -1 : 1, color: enemy ? 0xd98a5a : 0xeaf2ff });
  }

  impact(at: Vec2, angle: number, crit: boolean, blocked: boolean): void {
    this.sparkAngle = blocked ? angle + Math.PI : angle;
    this.sparks.explode(blocked ? 14 : crit ? 20 : 9, at.x, at.y - CHEST);
    this.ring(at.x, at.y - CHEST, crit ? 120 : 74, crit ? 170 : 110);
  }

  propHit(at: Vec2, angle: number): void {
    this.sparkAngle = angle + Math.PI;
    this.sparks.explode(7, at.x, at.y - CHEST * 0.6);
    this.puff(at.x, at.y, 4);
  }

  counter(at: Vec2, angle: number): void {
    this.sparkAngle = angle;
    const x = at.x + Math.cos(angle) * 26, y = at.y + Math.sin(angle) * 26 - CHEST;
    this.sparks.explode(28, x, y);
    this.ring(x, y, 220, 260);
  }

  private ring(x: number, y: number, size: number, life: number): void {
    const g = this.scene.add.image(x, y, 'fx-glow').setBlendMode(Phaser.BlendModes.ADD).setDepth(TOP + 1).setTint(0xfff0c8);
    this.rings.push({ g, age: 0, life, size });
  }

  puff(x: number, y: number, count: number): void { this.dust.setDepth(y - 1); this.dust.explode(count, x, y); }

  boltSpawn(p: Projectile): void {
    const glow = this.scene.add.image(p.pos.x, p.pos.y, 'fx-glow').setBlendMode(Phaser.BlendModes.ADD).setTint(0xff8a35).setDisplaySize(92, 92);
    const core = this.scene.add.image(p.pos.x, p.pos.y, 'fx-spark').setBlendMode(Phaser.BlendModes.ADD).setTint(0xfff0b8).setScale(1.7, 2.4);
    const shadow = this.scene.add.image(p.pos.x, p.pos.y, 'fx-shadow').setDisplaySize(26, 12).setAlpha(0.3).setDepth(-1);
    core.setRotation(Math.atan2(p.vel.y, p.vel.x));
    this.bolts.set(p.id, { p, glow, core, shadow });
    this.embers.explode(8, p.pos.x, p.pos.y - CHEST);
  }

  boltEnd(id: number, at: Vec2, reason: string): void {
    const b = this.bolts.get(id);
    if (!b) return;
    this.bolts.delete(id);
    b.glow.destroy(); b.core.destroy(); b.shadow.destroy();
    if (reason === 'cleared') return;
    this.embers.explode(reason === 'range' ? 7 : 26, at.x, at.y - CHEST);
    if (reason !== 'range') this.ring(at.x, at.y - CHEST, 150, 200);
  }

  text(at: Vec2, value: string, color: string, big = false): void {
    const t = this.labelPool.pop() ?? this.scene.add.text(0, 0, '', { fontFamily: 'Grenze, Georgia, serif', fontStyle: '600', stroke: '#221a18', strokeThickness: 5 }).setOrigin(0.5);
    t.setText(value).setColor(color).setFontSize(big ? 34 : 25).setVisible(true).setDepth(TOP + 10);
    this.labels.push({ t, age: 0, vx: Phaser.Math.Between(-26, 26), x: at.x + Phaser.Math.Between(-8, 8), y: at.y - 92, big });
  }

  update(alpha: number, dtMs: number, enemies: Iterable<{ actor: Actor }>, target: Actor | null): void {
    for (let i = this.slashes.length - 1; i >= 0; i--) {
      const s = this.slashes[i] as Slash;
      if (s.actor.hitstopMs <= 0) s.age += dtMs;
      if (s.age >= s.life) { s.g.clear().setVisible(false); this.slashPool.push(s.g); this.slashes.splice(i, 1); }
      else this.drawSlash(s, alpha);
    }
    for (let i = this.labels.length - 1; i >= 0; i--) {
      const l = this.labels[i] as Label;
      l.age += dtMs;
      const k = l.age / 750;
      if (k >= 1) { l.t.setVisible(false); this.labelPool.push(l.t); this.labels.splice(i, 1); continue; }
      l.t.setPosition(l.x + l.vx * k, l.y - 46 * (1 - (1 - k) ** 3)).setAlpha(k > 0.65 ? (1 - k) / 0.35 : 1).setScale(1 + (l.big ? 0.8 : 0.35) * Math.max(0, 1 - l.age / 110));
    }
    for (let i = this.rings.length - 1; i >= 0; i--) {
      const r = this.rings[i];
      if (!r) continue;
      r.age += dtMs;
      const k = r.age / r.life;
      if (k >= 1) { r.g.destroy(); this.rings.splice(i, 1); continue; }
      r.g.setDisplaySize(r.size * (0.5 + 0.6 * k), r.size * (0.5 + 0.6 * k)).setAlpha((1 - k) ** 1.5);
    }
    for (const b of this.bolts.values()) {
      const x = lerp(b.p.prev.x, b.p.pos.x, alpha), y = lerp(b.p.prev.y, b.p.pos.y, alpha);
      b.glow.setPosition(x, y - CHEST).setDepth(y); b.core.setPosition(x, y - CHEST).setDepth(y + 1); b.shadow.setPosition(x, y);
      this.embers.emitParticleAt(x, y - CHEST, 1);
    }
    this.drawTelegraphs(enemies);
    if (target) this.drawTarget(target, alpha);
  }

  /** Quatro cantos em volta dos pés de quem está na mira. */
  private drawTarget(a: Actor, alpha: number): void {
    const g = this.telegraph, x = lerp(a.prev.x, a.pos.x, alpha), y = lerp(a.prev.y, a.pos.y, alpha);
    const w = a.radius + 12, h = w * 0.62, s = 10;
    for (const [grow, color] of [[2, 0x2a1512], [0, 0xffc65c]] as const) {
      g.fillStyle(color, 1);
      for (const sx of [-1, 1]) for (const sy of [-1, 1]) {
        const cx = x + sx * w, cy = y + sy * h;
        g.fillRect(Math.min(cx, cx - sx * s) - grow, cy - 2 - grow, s + grow * 2, 4 + grow * 2);
        g.fillRect(cx - 2 - grow, Math.min(cy, cy - sy * s * 0.7) - grow, 4 + grow * 2, s * 0.7 + grow * 2);
      }
    }
  }

  /** Marca no chão a área exata do golpe inimigo, enchendo até o momento do impacto. */
  private drawTelegraphs(enemies: Iterable<{ actor: Actor }>): void {
    const g = this.telegraph.clear();
    for (const { actor: a } of enemies) {
      const act = a.action;
      if (!act || act.phase !== 'windup' || act.def.effect.kind !== 'arc') continue;
      const e = act.def.effect, t = act.phaseMs / act.def.windupMs, half = (e.angleDeg * Math.PI) / 360, reach = e.range + act.def.lunge;
      g.fillStyle(0xc2432c, 0.22 + 0.08 * t).slice(a.pos.x, a.pos.y, reach, act.angle - half, act.angle + half).fillPath();
      g.lineStyle(2.5, 0xffd9b0, 0.55 + 0.35 * t).slice(a.pos.x, a.pos.y, reach, act.angle - half, act.angle + half).strokePath();
      g.fillStyle(0xe0603a, 0.2 + 0.18 * t).slice(a.pos.x, a.pos.y, reach * t, act.angle - half, act.angle + half).fillPath();
    }
  }

  private drawSlash(s: Slash, alpha: number): void {
    const { g, def, angle } = s, e = def.effect, k = s.age / s.life;
    const x = lerp(s.actor.prev.x, s.actor.pos.x, alpha), y = lerp(s.actor.prev.y, s.actor.pos.y, alpha) - CHEST;
    // Para trás (norte), o rastro passa por trás do corpo.
    g.clear().setDepth(s.actor.pos.y + (Math.sin(angle) < -0.35 ? -2 : 2));
    const fade = (1 - k) ** 1.4;
    if (e.kind === 'line') {
      const tip = e.length * Math.min(1, 0.55 + k * 1.6), tail = e.length * k * 0.7, w = (e.width / 3) * (1 - k);
      const at = (d: number, side: number) => new Phaser.Math.Vector2(x + Math.cos(angle) * d - Math.sin(angle) * side, y + Math.sin(angle) * d + Math.cos(angle) * side);
      g.fillStyle(s.color, 0.32 * fade).fillPoints([at(tail, 0), at(tip * 0.75, w), at(tip + 14, 0), at(tip * 0.75, -w)], true);
      g.fillStyle(0xffffff, 0.85 * fade).fillPoints([at(tail, 0), at(tip * 0.8, w * 0.35), at(tip + 10, 0), at(tip * 0.8, -w * 0.35)], true);
      return;
    }
    if (e.kind !== 'arc') return;
    const half = (e.angleDeg * Math.PI) / 360, sweep = Math.min(1, k * 2.4), back = Math.max(0, k * 1.5 - 0.5);
    const from = angle + s.dirSign * lerp(-half, half, back), to = angle + s.dirSign * lerp(-half, half, sweep);
    const crescent = (outer: number, thick: number) => {
      const N = 16, pts: Phaser.Math.Vector2[] = [];
      for (let i = 0; i <= N; i++) { const a = lerp(from, to, i / N); pts.push(new Phaser.Math.Vector2(x + Math.cos(a) * outer, y + Math.sin(a) * outer)); }
      for (let i = N; i >= 0; i--) { const u = i / N, a = lerp(from, to, u), r = outer - thick * Math.sin(Math.PI * Math.min(1, u * 0.85 + 0.05)); pts.push(new Phaser.Math.Vector2(x + Math.cos(a) * r, y + Math.sin(a) * r)); }
      return pts;
    };
    g.fillStyle(s.color, 0.3 * fade).fillPoints(crescent(e.range, 40), true);
    g.fillStyle(0xffffff, 0.75 * fade).fillPoints(crescent(e.range - 2, 13), true);
  }

  get activeCount(): number {
    return this.slashes.length + this.labels.length + this.rings.length + this.bolts.size + this.sparks.getAliveParticleCount() + this.embers.getAliveParticleCount() + this.dust.getAliveParticleCount();
  }
}
