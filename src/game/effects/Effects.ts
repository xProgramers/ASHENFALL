import Phaser from 'phaser';
import type { Vec2 } from '../../shared/types';
import type { ActionDef } from '../../data/schema';
import type { Actor, Area, Projectile } from '../../sim/types';
import { angleTo, GROUND_FLAT, lerp } from '../../shared/math';
import { ART_SCALE } from '../world/tmj';
import { FX, Sprites, type Fx } from './Sprites';

/** Altura visual do tronco: a simulação é no chão, os golpes acontecem na altura do peito. */
const CHEST = 38;
const TOP = 80000;
/** Círculos de runas: acima do chão, abaixo de sombras e corpos. */
const FLOOR = -1.5;
/** Lentidão que vem do frio ou do tempo parado mostra gelo nos pés. */
export const COLD = /^staff|^bow\.frost|^book\.time/;
/** Lentidão que vem de teia mostra a teia nos pés. */
const WEB = /^(spider|widow)\.web/;
/** O que cai do alto ou ferve no chão e precisa de aviso: cor de dentro e da borda. */
const WARN: Record<string, { fill: number; edge: number; core: number }> = {
  ember: { fill: 0xc2432c, edge: 0xffd9b0, core: 0xe0603a }, venomPool: { fill: 0x3f8a2a, edge: 0xe6ffb0, core: 0x9bd63f },
  tear: { fill: 0x1d6a7a, edge: 0xd8fff4, core: 0x55c4c8 }, boneRain: { fill: 0xc2432c, edge: 0xffe9c8, core: 0xe0603a },
};
const rand = Phaser.Math.FloatBetween;

/** Preparação de cada habilidade: círculo sob os pés e energia que se junta na arma. */
const CASTS: Record<string, { circle?: string; gather?: string }> = {
  fireCast: { circle: 'cast-fire', gather: 'gather-fire' }, meteorCast: { circle: 'cast-fire', gather: 'gather-fire' },
  iceCast: { circle: 'cast-ice', gather: 'gather-ice' }, stormCast: { circle: 'cast-storm', gather: 'gather-storm' },
  arcaneCast: { circle: 'cast-arcane', gather: 'gather-arcane' }, galeCast: { circle: 'cast-wind', gather: 'gather-wind' },
  draw: { gather: 'gather-wind' }, fireDraw: { gather: 'gather-fire' }, frostDraw: { gather: 'gather-ice' },
  snipe: { circle: 'cast-gold', gather: 'gather-gold' }, falcon: { circle: 'cast-gold', gather: 'gather-gold' }, plant: { circle: 'cast-gold' },
  execution: { circle: 'cast-gold' }, rupture: { gather: 'gather-fire' },
  shadow: { circle: 'cast-shadow' }, smokeCast: { circle: 'cast-shadow' }, frenzyCast: { circle: 'cast-blood', gather: 'gather-fire' }, ambush: { circle: 'cast-shadow' }, throat: { circle: 'cast-blood' },
  roarCast: { circle: 'cast-gold', gather: 'gather-gold' }, colossus: { circle: 'cast-gold', gather: 'gather-gold' }, mountain: { circle: 'cast-gold', gather: 'gather-gold' },
  phalanxCast: { circle: 'cast-gold' }, plantSpear: { circle: 'cast-gold' }, dragon: { circle: 'cast-fire', gather: 'gather-fire' }, hurl: { gather: 'gather-wind' },
  crank: { gather: 'gather-wind' }, fuse: { gather: 'gather-fire' }, ballista: { circle: 'cast-gold', gather: 'gather-fire' },
  inkCast: { circle: 'cast-arcane' }, abyssCast: { circle: 'cast-shadow', gather: 'gather-arcane' }, bloodCast: { circle: 'cast-blood', gather: 'gather-fire' }, timeCast: { circle: 'cast-ice', gather: 'gather-ice' }, eclipseCast: { circle: 'cast-shadow', gather: 'gather-arcane' },
  venomCast: { circle: 'cast-venom', gather: 'gather-venom' }, hexCast: { circle: 'cast-shadow', gather: 'gather-shadow' }, tideCast: { circle: 'cast-tide', gather: 'gather-tide' },
};
/** Projéteis: animação, luz em volta, faíscas do rastro e o que aparece ao acertar. */
const BOLTS: Record<string, { sprite?: string; tint?: number; light?: number; size?: number; embers?: boolean; pop: string; /** Gira sozinho, sem apontar para onde vai. */ free?: boolean; /** Rente ao chão. */ low?: boolean; ms?: number }> = {
  arrow: { pop: 'hit' }, pierceArrow: { light: 0x83cdb2, size: 90, pop: 'pop-wind' }, fireArrow: { light: 0xff8a35, size: 110, embers: true, pop: 'pop-fire' },
  frostArrow: { light: 0x57b2e2, size: 100, pop: 'pop-frost' }, snipeArrow: { light: 0xffce55, size: 140, pop: 'crit' }, falconArrow: { light: 0xffce55, size: 90, pop: 'pop-gold' },
  spark: { light: 0xffb04a, size: 80, pop: 'pop-gold' }, fireball: { light: 0xff7a25, size: 170, embers: true, pop: 'pop-fire' },
  spit: { sprite: 'spark', tint: 0x9be86a, light: 0x7fd04a, size: 90, pop: 'pop-wind' }, emberWave: { sprite: 'fireball', light: 0xff6a25, size: 130, embers: true, pop: 'pop-fire' },
  iceLance: { light: 0x57b2e2, size: 110, pop: 'pop-frost' }, lightning: { light: 0x5b9cf5, size: 130, pop: 'pop-storm' },
  knife: { pop: 'hit' }, hammer: { free: true, light: 0xffce55, size: 120, pop: 'crit' }, shockwave: { low: true, pop: 'rocks', ms: 360 }, javelin: { light: 0xa3b9d9, size: 110, pop: 'crit' },
  quarrel: { pop: 'hit' }, heavyQuarrel: { light: 0xa3b9d9, size: 110, pop: 'crit' }, shard: { pop: 'hit' }, net: { free: true, pop: 'hit' }, ricochet: { light: 0x5b9cf5, size: 90, pop: 'pop-storm' }, ballista: { light: 0xff8a35, size: 260, embers: true, pop: 'pop-fire' },
  glyph: { free: true, light: 0xa04be0, size: 80, pop: 'pop-arcane', ms: 700 }, drain: { light: 0xd8353a, size: 110, pop: 'pop-blood' }, devourer: { free: true, light: 0xa04be0, size: 260, pop: 'blast-arcane', ms: 600 },
  venom: { light: 0x9bd63f, size: 100, pop: 'pop-venom' }, web: { sprite: 'net', tint: 0xffffff, free: true, pop: 'webbed' }, hex: { light: 0x8a5fd0, size: 130, pop: 'pop-shadow' }, tide: { light: 0x3a938f, size: 120, pop: 'pop-tide' },
};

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
  private readonly sprites: Sprites;
  /** Pontas soltas de cada área, para encerrar junto com ela. */
  private readonly areas = new Map<number, { area: Area; fx: Fx[] }>();
  private readonly status = new Map<string, Fx>();
  private readonly ghosts: { g: Phaser.GameObjects.Image; age: number }[] = [];
  private readonly ghostPool: Phaser.GameObjects.Image[] = [];
  private readonly auras = new Map<string, Fx[]>();
  private bubble: Fx | null = null;
  private readonly labels: Label[] = [];
  private readonly labelPool: Phaser.GameObjects.Text[] = [];
  private readonly bolts = new Map<number, { p: Projectile; glow: Phaser.GameObjects.Image | null; core: Fx; shadow: Phaser.GameObjects.Image; embers: boolean }>();
  private readonly telegraph: Phaser.GameObjects.Graphics;
  private readonly rings: { g: Phaser.GameObjects.Image; age: number; life: number; size: number }[] = [];
  private sparkAngle = 0;

  constructor(private readonly scene: Phaser.Scene) {
    this.sprites = new Sprites(scene);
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
    // O mesmo desenho, de leve, por cima de trigo e copas: nenhum golpe chega sem aviso visível.
    scene.add.graphics().setDepth(70000).setAlpha(0.4).commandBuffer = this.telegraph.commandBuffer;
  }

  /** Começo da preparação: runas sob os pés e energia na arma. */
  windup(a: Actor, def: ActionDef): void {
    const c = CASTS[def.fx ?? ''], ms = def.windupMs;
    if (!c) return;
    const still = () => a.action?.def === def;
    if (c.circle) {
      const fx = this.sprites.play(c.circle, a.pos.x, a.pos.y, { ms: 1100, loop: true, life: ms + 260, fadeIn: 70, fadeOut: 180, depth: FLOOR, at: () => { if (!still()) fx.stop(); return a.pos; } });
    }
    if (c.gather && this.sprites.has(c.gather)) {
      const staff = def.clip === 'staff2', reach = staff ? 14 : 34, up = staff ? 96 : def.clip === 'hammer1' ? 104 : CHEST;
      const fx = this.sprites.play(c.gather, a.pos.x, a.pos.y, {
        ms, sort: 60, scale: def.fx === 'draw' ? 0.55 : 0.9,
        at: () => { if (!still()) fx.stop(); const f = a.action?.angle ?? a.facing; return { x: a.pos.x + Math.cos(f) * reach, y: a.pos.y + Math.sin(f) * reach * 0.7 - up }; },
      });
    }
    if (def.fx === 'execution') this.sprites.play('gather-gold', a.pos.x, a.pos.y, { ms, sort: 60, scale: 1.4, at: () => ({ x: a.pos.x, y: a.pos.y - 100 }) });
  }

  slash(a: Actor, def: ActionDef, angle: number, strike: number, target: Actor | null): void {
    const e = def.effect, s = this.sprites, up = Math.sin(angle) < -0.35 ? -2 : 40;
    if (e.kind !== 'arc' && e.kind !== 'line') return;
    const chest = () => ({ x: a.pos.x, y: a.pos.y - CHEST });
    const arc = (name: string, o: { rot?: number; delay?: number; scale?: number; ms?: number } = {}) => s.play(name, a.pos.x, a.pos.y, {
      ms: o.ms ?? 210, delay: o.delay ?? 0, rot: angle + (o.rot ?? 0), scale: (o.scale ?? 1) * (e.kind === 'arc' ? e.range / 92 : 1), flipY: (def.clip === 'attack2' || def.clip === 'dagger2') !== (strike % 2 === 1), at: chest, sort: up + CHEST,
    });
    const line = (name: string, width: number, scale = 1) => s.play(name, a.pos.x, a.pos.y, { ms: 240, rot: angle, originX: 0, scale: ((e.kind === 'line' ? e.length : 100) / (width * ART_SCALE)) * 1.15 * scale, at: chest, sort: up + CHEST });
    if (a.kind === 'enemy') {
      if (def.fx === 'quake') {
        const r = e.kind === 'arc' ? e.range : 100;
        for (let i = 0; i < 6; i++) s.play('crack', a.pos.x, a.pos.y, { ms: 1100, rot: angle + (i * Math.PI) / 3, originX: 0, depth: FLOOR, scale: r / 230 });
        for (let i = 0; i < 9; i++) { const t = i * 0.7, x = a.pos.x + Math.cos(t) * r * 0.7, y = a.pos.y + Math.sin(t) * r * 0.7; s.play('rocks', x, y - 34, { ms: 560, delay: i * 14, depth: y + 10 }); this.puff(x, y, 4); }
        this.ring(a.pos.x, a.pos.y - 10, r * 2.6, 300, 0xffb27a);
      } else if (e.kind === 'line') line('thrust-red', 76);
      else arc('slash-red');
      return;
    }
    const front = (d: number) => ({ x: a.pos.x + Math.cos(angle) * d, y: a.pos.y + Math.sin(angle) * d });
    // Golpe básico de cada família: o rastro muda com o peso da arma.
    const plain = () => {
      if (e.kind === 'line') { line(def.id.startsWith('spear') ? 'thrust-long' : 'thrust', def.id.startsWith('spear') ? 120 : 74); return; }
      if (def.id.startsWith('hammer')) { arc('slash-earth', { scale: 1.05, ms: 260 }); const p = front(e.range * 0.7); this.puff(p.x, p.y, 7); if (def.clip === 'hammer1') s.play('rocks', p.x, p.y - 30, { ms: 420, scale: 0.7, depth: p.y + 10 }); return; }
      arc('slash', def.id.startsWith('dagger') ? { ms: 150, scale: 0.95 } : {});
    };
    switch (def.fx) {
      case 'twin': arc('slash-red2', { rot: strike ? -0.3 : 0.3, ms: 170 }); break;
      case 'shadow': arc('slash-shadow', { scale: 1.1, ms: 190 }); s.play('pop-shadow', a.pos.x, a.pos.y - 26, { ms: 300, depth: a.pos.y - 2 }); break;
      case 'rend': arc('slash-red', { scale: 1.1 }); arc('slash-red2', { rot: 0.5, delay: 40 }); arc('slash-red2', { rot: -0.5, delay: 70 }); break;
      case 'throat': arc('slash-red', { scale: 1.2, ms: 170 }); s.play('pop-blood', front(52).x, front(52).y - CHEST - 14, { ms: 300, delay: 40, scale: 1.3, depth: TOP }); break;
      case 'slide': line('thrust', 74, 1.7); this.puff(a.pos.x, a.pos.y, 12); break;
      case 'ambush': line('thrust', 74, 1.25); s.play('pop-shadow', front(60).x, front(60).y - CHEST, { ms: 320, delay: 30, scale: 1.2, depth: TOP }); break;
      case 'smash': case 'mountain': {
        const p = front(e.kind === 'arc' ? 62 : 40);
        arc('slash-earth', { scale: 1.1 });
        for (let i = 0; i < 5; i++) s.play('crack', p.x, p.y, { ms: 900, rot: angle + i * 1.257, originX: 0, depth: FLOOR, scale: 0.36 });
        s.play('rocks', p.x, p.y - 34, { ms: 520, depth: p.y + 10 }); this.puff(p.x, p.y, 10);
        break;
      }
      case 'breaker': arc('slash-gold', { scale: 1.1 }); s.play('exposed', front(66).x, front(66).y - 60, { life: 420, fadeOut: 260, scale: 1.4, depth: TOP }); break;
      case 'ironSpin': s.play('whirl', a.pos.x, a.pos.y, { ms: 330, rot: angle + strike, scale: 1.12, at: chest, sort: CHEST + 30 }); s.play('whirl-gold', a.pos.x, a.pos.y, { ms: 330, rot: angle + strike + 0.5, scale: 1.04, at: chest, sort: CHEST + 31 }); this.puff(a.pos.x, a.pos.y, 10); break;
      case 'colossus': {
        arc('slash-gold', { scale: 1.35, ms: 300 }); arc('slash-earth', { scale: 1.2, delay: 40, ms: 320 });
        const p = front(76);
        for (let i = 0; i < 3; i++) s.play('crack', a.pos.x, a.pos.y, { ms: 1200, rot: angle + (i - 1) * 0.6, originX: 0, depth: FLOOR, scale: 0.8 });
        s.play('blast-earth', p.x, p.y - 26, { ms: 560, depth: p.y + 30 }); this.ring(p.x, p.y - 20, 420, 320, 0xffd98a);
        break;
      }
      case 'longThrust': line('thrust-long', 120, 1.05); break;
      case 'trip': arc('slash-gold', { scale: 1.02 }); this.puff(front(80).x, front(80).y, 10); break;
      case 'hook': {
        const len = e.kind === 'line' ? e.length : 200, far = target && target.state !== 'dead' ? Math.min(len, Math.hypot(target.pos.x - a.pos.x, target.pos.y - a.pos.y)) : len;
        line('thrust-long', 120, 1);
        const f = s.play('chain', a.pos.x, a.pos.y, { life: 230, fadeOut: 120, rot: angle, originX: 0, at: chest, sort: CHEST + 20 });
        f.img.setScale(far / 64, ART_SCALE);
        break;
      }
      case 'vault': arc('slash', { scale: 1 }); this.puff(a.pos.x, a.pos.y, 12); break;
      case 'flurry': s.play('thrust-long', a.pos.x, a.pos.y, { ms: 170, rot: angle + rand(-0.16, 0.16), originX: 0, scale: ((e.kind === 'line' ? e.length : 100) / (120 * ART_SCALE)) * 1.15, at: () => ({ x: a.pos.x, y: a.pos.y - CHEST + ((strike * 7) % 19) - 9 }), sort: up + CHEST }); break;
      case 'spearWheel': s.play('whirl-gold', a.pos.x, a.pos.y, { ms: 420, rot: angle, scale: 1.42, at: chest, sort: CHEST + 30 }); this.ring(a.pos.x, a.pos.y - 20, 380, 260, 0xffe2a0); this.puff(a.pos.x, a.pos.y, 14); break;
      case 'dragon': line('thrust-dragon', 150, 2.4); this.embers.explode(50, a.pos.x, a.pos.y - CHEST); this.puff(a.pos.x, a.pos.y, 16); break;
      case 'butt': arc('slash', { scale: 0.9 }); s.play('crit', front(48).x, front(48).y - CHEST, { ms: 240, depth: TOP }); break;
      case 'quick': arc('slash'); arc('slash-cyan', { delay: 35, rot: 0.18, scale: 0.82 }); break;
      case 'cross': arc(strike ? 'slash-gold' : 'slash', { rot: strike ? -0.35 : 0.35, scale: 1.08 }); break;
      case 'whirl': s.play('whirl', a.pos.x, a.pos.y, { ms: 380, rot: angle, scale: 1, at: chest, sort: CHEST + 30 }); this.puff(a.pos.x, a.pos.y, 12); break;
      case 'dance': arc((['slash', 'slash-cyan', 'slash', 'slash-gold', 'slash-cyan'] as const)[strike % 5] ?? 'slash', { rot: rand(-0.5, 0.5), scale: 1.05, ms: 170 }); break;
      case 'riposte': arc('slash-cyan', { scale: 1.12 }); arc('slash', { delay: 60, scale: 0.9 }); this.ring(a.pos.x, a.pos.y - CHEST, 190, 200, 0x8fe0ff); break;
      case 'thrust': line('thrust', 74); break;
      case 'pierce': line('thrust-gold', 82, 1.1); s.play('pop-gold', front(110).x, front(110).y - CHEST, { ms: 220, delay: 60, depth: a.pos.y + 60 }); break;
      case 'charge': line('thrust-red', 76, 2); this.puff(a.pos.x, a.pos.y, 14); break;
      case 'galeCast':
        s.play('gale', a.pos.x, a.pos.y, { ms: 420, rot: angle, originX: 0, at: chest, depth: a.pos.y + 60, alpha: 0.95 });
        for (let d = 50; d < 200; d += 50) this.puff(front(d).x, front(d).y, 4);
        break;
      case 'rupture': {
        arc('slash-red', { scale: 1.25 });
        s.play('crack', a.pos.x + Math.cos(angle) * 14, a.pos.y + Math.sin(angle) * 14, { ms: 1300, rot: angle, originX: 0, depth: FLOOR });
        for (let i = 0; i < 4; i++) { const p = front(50 + i * 48); s.play('rocks', p.x, p.y - 34, { ms: 520, delay: i * 45, depth: p.y + 10 }); this.puff(p.x, p.y, 5); }
        break;
      }
      case 'execution': {
        arc('slash-gold', { scale: 1.3, ms: 260 });
        const p = target && target.state !== 'dead' ? { ...target.pos } : front(80);
        s.play('cast-gold', p.x, p.y, { ms: 900, loop: true, life: 650, fadeOut: 250, scale: 1.3, depth: FLOOR });
        s.play('judge', p.x, p.y, { life: 480, fadeOut: 180, originY: 1, sort: 30, at: (k) => ({ x: p.x, y: p.y - 420 * Math.max(0, 1 - k * 4.5) ** 2 }) });
        s.play('pillar-gold', p.x, p.y, { ms: 480, delay: 90, originY: 1, depth: p.y + 20, alpha: 0.9 });
        s.play('crit', p.x, p.y - CHEST, { ms: 260, delay: 90, scale: 1.4, depth: TOP });
        break;
      }
      default: plain();
    }
  }

  ghost(from: Phaser.GameObjects.Sprite, tint: number): void {
    const g = this.ghostPool.pop() ?? this.scene.add.image(0, 0, FX);
    g.setTexture(from.texture.key, from.frame.name).setOrigin(from.originX, from.originY).setScale(from.scaleX, from.scaleY).setFlipX(from.flipX).setPosition(from.x, from.y).setDepth(from.depth - 1)
      .setTint(tint).setTintMode(Phaser.TintModes.FILL).setVisible(true);
    this.ghosts.push({ g, age: 0 });
  }

  /** Desfaz os vultos que usam texturas prestes a sumir. */
  forget(textures: readonly string[]): void {
    for (let i = this.ghosts.length - 1; i >= 0; i--) { const h = this.ghosts[i]; if (h && textures.includes(h.g.texture.key)) { h.g.setVisible(false); this.ghostPool.push(h.g); this.ghosts.splice(i, 1); } }
    for (const g of this.ghostPool) if (textures.includes(g.texture.key)) g.setTexture(FX);
  }

  /* ---------- Áreas no chão ---------- */

  areaStart(a: Area): void {
    const s = this.sprites, fx: Fx[] = [], { x, y } = a.pos, follow = () => a.pos;
    const rune = (name: string, base: number, alpha = 0.95) => fx.push(s.play(name, x, y, { ms: 2400, loop: true, fadeIn: 160, fadeOut: 300, depth: FLOOR, alpha, scale: a.radius / (base * ART_SCALE), at: follow }));
    switch (a.visual) {
      case 'trap': rune('rune-trap', 41, 0.8); s.play('pop-gold', x, y, { ms: 260, depth: y + 4 }); break;
      case 'arrowRain': rune('rune-rain', 65); break;
      case 'flames': {
        rune('rune-flames', 55);
        for (let i = 0; i < 16; i++) {
          const ang = i * 2.4, r = Math.sqrt((i + 0.5) / 16) * a.radius * 0.88, fxy = { x: x + Math.cos(ang) * r, y: y + Math.sin(ang) * r * GROUND_FLAT };
          fx.push(s.play(i % 3 === 0 ? 'flame-big' : 'flame', fxy.x, fxy.y, { ms: 520, loop: true, phase: rand(0, 1), originY: 0.95, delay: 330 + i * 12, fadeIn: 120, fadeOut: 260, depth: fxy.y }));
        }
        break;
      }
      case 'storm':
        rune('rune-storm', 52);
        fx.push(s.play('cloud', x, y, { ms: 900, loop: true, fadeIn: 300, fadeOut: 350, depth: TOP - 2, alpha: 0.95, at: () => ({ x: a.pos.x, y: a.pos.y - 330 }) }));
        break;
      case 'meteor': {
        rune('rune-meteor', 88);
        const e = a.def.effect, wait = e.kind === 'area' ? e.delayMs : 0, fall = 480, rot = Math.atan2(640, -300);
        const at = (k: number) => ({ x: x + 300 * (1 - k), y: y - 640 * (1 - k) });
        s.play('meteor', x, y, { ms: 260, loop: true, life: fall, delay: Math.max(0, wait - fall), rot, originX: 0.72, scale: 1.2, depth: TOP - 1, at });
        break;
      }
      case 'venomPool': {
        rune('rune-venom', 62, 0.6);
        const e = a.def.effect, wait = e.kind === 'area' ? e.delayMs : 0;
        fx.push(s.play('pool', x, y, { ms: 1500, loop: true, delay: wait, fadeIn: 200, fadeOut: 450, depth: FLOOR + 0.1, scale: a.radius / 124 }));
        break;
      }
      case 'tear': case 'boneRain': {
        if (a.visual === 'tear') rune('rune-tide', 60, 0.55);
        const e = a.def.effect, wait = e.kind === 'area' ? e.delayMs : 0, fall = 300;
        for (let i = 0; i < (a.visual === 'tear' ? 1 : 5); i++) {
          const ox = i ? rand(-0.6, 0.6) * a.radius : 0, oy = i ? rand(-0.6, 0.6) * a.radius * GROUND_FLAT : 0;
          s.play(a.visual === 'tear' ? 'tear' : 'bone', x, y, { ms: 260, loop: true, life: fall, delay: Math.max(0, wait - fall) + i * 14, scale: a.visual === 'tear' ? 1.6 : 1, depth: TOP - 1, at: (k) => ({ x: x + ox, y: y + oy - 12 - 520 * (1 - k) }) });
        }
        break;
      }
      case 'nova': s.play('rune-nova', x, y, { ms: 1600, loop: true, life: 900, fadeOut: 500, depth: FLOOR }); break;
      case 'smoke': fx.push(s.play('smoke', x, y - 12, { ms: 1500, loop: true, fadeIn: 180, fadeOut: 500, depth: y + a.radius * 0.4, alpha: 0.8, scale: a.radius / 130 })); break;
      case 'tremor': for (let i = 0; i < 6; i++) fx.push(s.play('crack', x, y, { ms: 1000, loop: true, phase: i / 6, rot: i * 1.047, originX: 0, depth: FLOOR, scale: a.radius / 215, fadeOut: 400 })); break;
      case 'spire': case 'spikes': rune('rune-trap', 41, a.visual === 'spire' ? 0.75 : 0.35); break;
      case 'bomb': fx.push(s.play('bomb', x, y, { ms: 200, loop: true, sort: 50, at: () => ({ x: a.pos.x, y: a.pos.y - 78 }) })); rune('rune-meteor', 88, 0.55); break;
      case 'caltrops': fx.push(s.play('caltrops', x, y, { life: 1e6, fadeIn: 120, fadeOut: 300, depth: FLOOR + 0.1, scale: a.radius / 88 })); break;
      case 'turret': fx.push(s.play('turret', x, y, { ms: 1e7, loop: true, originY: 0.95, fadeIn: 120, fadeOut: 260, depth: y })); this.puff(x, y, 8); break;
      case 'grasp': rune('rune-abyss', 48); break;
      case 'vortex': fx.push(s.play('vortex', x, y, { ms: 620, loop: true, fadeIn: 200, fadeOut: 300, depth: FLOOR, scale: a.radius / 152, at: follow })); break;
      case 'curse': rune('rune-curse', 58); break;
      case 'wisp': fx.push(s.play('wisp', x, y, { ms: 640, loop: true, fadeIn: 160, fadeOut: 260, sort: 90, at: () => ({ x: a.pos.x + Math.cos(a.ageMs / 420) * 34, y: a.pos.y - 74 + Math.sin(a.ageMs / 420) * 12 }) })); break;
      case 'timeSeal': rune('rune-time', 72); fx.push(s.play('clock', x, y, { ms: 5000, loop: true, fadeIn: 200, fadeOut: 300, depth: FLOOR + 0.1, scale: a.radius / 100 })); break;
      case 'eclipse': fx.push(s.play('eclipse', x, y, { ms: 900, loop: true, fadeIn: 260, fadeOut: 400, depth: FLOOR, scale: a.radius / 206, at: follow })); break;
    }
    this.areas.set(a.id, { area: a, fx });
  }

  areaTick(id: number, at: Vec2, first: boolean): void {
    const rec = this.areas.get(id), s = this.sprites;
    if (!rec) return;
    const { visual, radius, def } = rec.area, spot = (k = 0.85) => { const a = rand(0, Math.PI * 2), r = Math.sqrt(rand(0, 1)) * radius * k; return { x: at.x + Math.cos(a) * r, y: at.y + Math.sin(a) * r * GROUND_FLAT }; };
    switch (visual) {
      case 'trap':
        s.play('pillar-gold', at.x, at.y, { ms: 460, originY: 1, depth: at.y + 10 }); s.play('crit', at.x, at.y - 20, { ms: 280, scale: 1.3, depth: at.y + 40 });
        this.ring(at.x, at.y, radius * 2.4, 260, 0xffce55);
        break;
      case 'arrowRain': {
        const every = def.effect.kind === 'area' ? def.effect.everyMs : 280;
        for (let i = 0; i < 7; i++) {
          const p = spot(), delay = rand(0, every);
          s.play('arrow', p.x, p.y, { life: 170, delay, rot: Math.PI / 2 + 0.12, originX: 1, depth: p.y, at: (k) => ({ x: p.x + 40 * (1 - k), y: p.y - 340 * (1 - k) }), onEnd: () => { s.play('stuck', p.x, p.y, { life: 620, fadeOut: 220, originY: 0.95, rot: 0.12, depth: p.y }); this.puff(p.x, p.y, 1); } });
        }
        break;
      }
      case 'slam':
        for (let i = 0; i < 7; i++) { s.play('crack', at.x, at.y, { ms: 1000, rot: i * 0.898, originX: 0, depth: FLOOR, scale: radius / 220 }); const p = spot(0.8); s.play('rocks', p.x, p.y - 34, { ms: 520, delay: i * 12, depth: p.y + 10 }); }
        s.play('blast-earth', at.x, at.y - 20, { ms: 520, depth: at.y + 40, scale: radius / 120 }); this.ring(at.x, at.y - 16, radius * 2.8, 300, 0xffd98a);
        break;
      case 'tremor': for (let i = 0; i < 4; i++) { const p = spot(); s.play('rocks', p.x, p.y - 34, { ms: 480, delay: i * 25, scale: 0.8, depth: p.y + 10 }); this.puff(p.x, p.y, 3); } break;
      case 'spire': if (first) { for (let i = 0; i < 3; i++) { const p = i ? spot(0.6) : at; s.play('spire', p.x, p.y + 8, { ms: 900, delay: i * 60, originY: 0.95, scale: i ? 0.8 : 1.15, depth: p.y }); } } this.puff(at.x, at.y, 8); break;
      case 'spikes': for (let i = 0; i < 4; i++) { const p = i ? spot(0.7) : at; s.play('spear-up', p.x, p.y + 6, { ms: 720, delay: i * 25, originY: 0.95, depth: p.y }); } this.puff(at.x, at.y, 5); break;
      case 'bomb': s.play('scorch', at.x, at.y, { life: 2200, fadeOut: 900, depth: FLOOR - 0.1, scale: radius / 175 }); s.play('blast-fire', at.x, at.y - 26, { ms: 560, depth: at.y + 60, scale: radius / 84 }); this.embers.explode(40, at.x, at.y - 20); this.ring(at.x, at.y - 20, radius * 3, 300, 0xff9a3c); break;
      case 'grasp': for (let i = 0; i < 9; i++) { const p = spot(); s.play('grasp', p.x, p.y + 4, { ms: 1500, delay: i * 30, originY: 0.94, depth: p.y }); } break;
      case 'curse': for (let i = 0; i < 6; i++) { const p = spot(); s.play('pop-shadow', p.x, p.y - 24, { ms: 420, delay: i * 40, depth: p.y + 20 }); } this.ring(at.x, at.y - 12, radius * 2.2, 320, 0x8a5fd0); break;
      case 'vortex': s.play('pop-arcane', at.x, at.y - 10, { ms: 300, depth: at.y }); break;
      case 'eclipse': for (let i = 0; i < 3; i++) { const p = spot(); s.play('pop-shadow', p.x, p.y - 20, { ms: 420, delay: i * 60, depth: p.y + 10 }); } break;
      case 'ember':
        s.play('blast-fire', at.x, at.y - 22, { ms: 520, depth: at.y + 60, scale: radius / 88 }); s.play('scorch', at.x, at.y, { life: 2200, fadeOut: 900, depth: FLOOR - 0.1, scale: radius / 175 });
        this.embers.explode(16, at.x, at.y - 16);
        break;
      case 'venomPool':
        if (first) { s.play('blast-venom', at.x, at.y - 18, { ms: 420, depth: at.y + 40, scale: radius / 125, alpha: 0.8 }); this.ring(at.x, at.y - 10, radius * 2.2, 260, 0x9bd63f); }
        else { const p = spot(0.7); s.play('pop-venom', p.x, p.y - 8, { ms: 360, scale: 0.7, depth: p.y }); }
        break;
      case 'tear':
        s.play('puddle', at.x, at.y, { ms: 1200, loop: true, life: 900, fadeOut: 600, depth: FLOOR + 0.1, scale: radius / 110 });
        s.play('blast-tide', at.x, at.y - 24, { ms: 420, depth: at.y + 50, scale: radius / 125, alpha: 0.85 }); this.ring(at.x, at.y - 14, radius * 2.4, 280, 0xbfeedd);
        break;
      case 'boneRain': for (let i = 0; i < 4; i++) { const p = spot(0.7); s.play('bone', p.x, p.y - 4, { ms: 1e6, phase: rand(0, 1), loop: true, life: 700, fadeOut: 400, depth: p.y }); this.puff(p.x, p.y, 3); } break;
      case 'nova': s.play('nova', at.x, at.y - 28, { ms: 900, depth: at.y - 40, scale: radius / 150 }); this.ring(at.x, at.y - 20, radius * 2.2, 300, 0x9be0f5); break;
      case 'storm': {
        const p = first ? at : spot(0.7);
        s.play(Math.random() < 0.5 ? 'strike' : 'strike2', p.x, p.y, { ms: 260, originY: 0.927, depth: p.y + 6 });
        s.play('pop-storm', p.x, p.y - 8, { ms: 260, depth: p.y + 7 }); this.ring(p.x, p.y - 20, 200, 160, 0x9fd6ff);
        break;
      }
      case 'meteor':
        s.play('scorch', at.x, at.y, { life: 4200, fadeOut: 1500, depth: FLOOR - 0.1, scale: radius / 175 });
        s.play('blast-meteor', at.x, at.y - 30, { ms: 780, depth: at.y + 60, scale: radius / 184 });
        for (let i = 0; i < 7; i++) { const a = i * 0.9, p = { x: at.x + Math.cos(a) * radius * 0.7, y: at.y + Math.sin(a) * radius * 0.5 }; s.play('rocks', p.x, p.y - 34, { ms: 620, delay: 40 + i * 15, depth: p.y + 70 }); this.puff(p.x, p.y, 4); }
        this.embers.explode(60, at.x, at.y - 20); this.ring(at.x, at.y - 20, radius * 4, 420, 0xff9a3c);
        break;
    }
  }

  areaEnd(id: number): void { const r = this.areas.get(id); this.areas.delete(id); r?.fx.forEach((f) => f.stop()); }

  /** `behind`: atrás dos corpos, para não cobrir a luta. */
  blast(visual: string, at: Vec2, radius: number, behind = false): void {
    const s = this.sprites, y = at.y - CHEST * 0.6;
    if (visual === 'net') { s.play('net-open', at.x, at.y, { ms: 260, life: 2300, fadeOut: 300, depth: FLOOR + 0.2, scale: radius / 100 }); this.puff(at.x, at.y, 8); return; }
    if (visual === 'frostArrow') { s.play('blast-frost', at.x, y, { ms: 420, depth: at.y + 60, scale: radius / 100 }); this.ring(at.x, y, radius * 2.6, 260, 0x9be0f5); return; }
    s.play('blast-fire', at.x, y, { ms: 520, depth: at.y + (behind ? -90 : 60), scale: radius / 88 });
    s.play('scorch', at.x, at.y, { life: 1800, fadeOut: 900, depth: FLOOR - 0.1, scale: 0.4 });
    this.embers.explode(24, at.x, y); this.ring(at.x, y, radius * 3.4, 280, 0xff9a3c);
  }

  /** Tiro da Sentinela ou raio do orbe. */
  beam(visual: string, from: Vec2, to: Vec2): void {
    if (visual === 'wisp') { this.chain({ x: from.x, y: from.y - 34 }, to); return; }
    const rot = angleTo(from, to);
    this.sprites.play('quarrel', from.x, from.y - 56, { life: 90, rot, depth: TOP - 3, at: (k) => ({ x: lerp(from.x, to.x, k), y: lerp(from.y - 56, to.y - CHEST, k) }) });
  }

  /** Dano que vem de dentro: sangue ou espinhos. */
  bite(kind: string, at: Vec2): void { this.sprites.play(kind === 'thorns' ? 'hit' : 'pop-blood', at.x + rand(-6, 6), at.y - CHEST, { ms: 260, scale: kind === 'rend' ? 1.7 : 0.8, depth: at.y + 20 }); }

  /** Reforços: enquanto duram, algo gira sob os pés de quem usa. */
  aura(id: string, visual: string, on: boolean, p: Actor): void {
    this.auras.get(id)?.forEach((f) => f.stop()); this.auras.delete(id);
    if (!on) return;
    const s = this.sprites, look = ({ frenzy: ['cast-blood', 'pillar-gold'], roar: ['cast-gold', 'pillar-gold'], phalanx: ['rune-trap', 'pillar-gold'], forbidden: ['cast-shadow', 'pillar-arcane'] } as Record<string, [string, string]>)[visual] ?? ['cast-gold', 'pillar-gold'];
    s.play(look[1], p.pos.x, p.pos.y, { ms: 560, originY: 1, depth: p.pos.y + 4, at: () => p.pos }); this.ring(p.pos.x, p.pos.y - 30, 260, 280, visual === 'forbidden' ? 0x8a5fd0 : 0xffc070);
    this.auras.set(id, [s.play(look[0], p.pos.x, p.pos.y, { ms: 1600, loop: true, fadeIn: 120, fadeOut: 260, alpha: 0.75, scale: visual === 'phalanx' ? 0.8 : 1.05, depth: FLOOR, at: () => p.pos })]);
  }

  chain(from: Vec2, to: Vec2): void {
    const d = Math.hypot(to.x - from.x, to.y - from.y);
    const f = this.sprites.play('arc', from.x, from.y - CHEST, { ms: 180, originX: 0, rot: angleTo(from, to), depth: TOP - 3 });
    f.img.setScale(d / 64, ART_SCALE);
  }

  blink(from: Vec2, to: Vec2): void {
    const s = this.sprites;
    s.play('blast-arcane', from.x, from.y - 24, { ms: 440, depth: from.y + 30, scale: 0.96 });
    for (const p of [from, to]) s.play('pillar-arcane', p.x, p.y + 6, { ms: 380, originY: 1, depth: p.y + 5 });
    s.play('cast-arcane', to.x, to.y, { ms: 900, loop: true, life: 420, fadeOut: 250, depth: FLOOR });
  }

  burn(at: Vec2): void { this.sprites.play('pop-fire', at.x + rand(-8, 8), at.y - CHEST - rand(0, 14), { ms: 260, scale: 0.7, depth: at.y + 20 }); }

  levelUp(p: Actor): void {
    this.sprites.play('cast-gold', p.pos.x, p.pos.y, { ms: 1200, loop: true, life: 1100, fadeIn: 80, fadeOut: 400, scale: 1.4, depth: FLOOR, at: () => p.pos });
    this.sprites.play('pillar-gold', p.pos.x, p.pos.y, { ms: 720, originY: 1, depth: p.pos.y - 2, at: () => p.pos });
  }

  impact(at: Vec2, angle: number, crit: boolean, blocked: boolean): void {
    this.sparkAngle = blocked ? angle + Math.PI : angle;
    this.sprites.play(crit ? 'crit' : 'hit', at.x, at.y - CHEST, { ms: crit ? 260 : 190, rot: rand(0, 6), depth: TOP });
    this.sparks.explode(blocked ? 14 : crit ? 20 : 7, at.x, at.y - CHEST);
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

  private ring(x: number, y: number, size: number, life: number, tint = 0xfff0c8): void {
    const g = this.scene.add.image(x, y, 'fx-glow').setBlendMode(Phaser.BlendModes.ADD).setDepth(TOP + 1).setTint(tint);
    this.rings.push({ g, age: 0, life, size });
  }

  puff(x: number, y: number, count: number): void { this.dust.setDepth(y - 1); this.dust.explode(count, x, y); }

  boltSpawn(p: Projectile): void {
    const b = BOLTS[p.visual], name = b?.sprite ?? (this.sprites.has(p.visual) ? p.visual : 'spark'), { x, y } = p.pos;
    const glow = b?.light ? this.scene.add.image(x, y, 'fx-glow').setBlendMode(Phaser.BlendModes.ADD).setTint(b.light).setDisplaySize(b.size ?? 90, b.size ?? 90).setAlpha(0.6) : null;
    const shadow = this.scene.add.image(x, y, 'fx-shadow').setDisplaySize(30, 12).setAlpha(0.3).setDepth(-1);
    // A ponta fica no ponto que a simulação testa; a cauda vem atrás.
    const core = this.sprites.play(name, x, y, { ms: b?.ms ?? 300, loop: true, rot: b?.free ? 0 : Math.atan2(p.vel.y, p.vel.x), originX: b?.free ? 0.5 : 0.74, depth: y + 1, ...(b?.tint === undefined ? {} : { tint: b.tint }) });
    this.bolts.set(p.id, { p, glow, core, shadow, embers: b?.embers ?? false });
    if (b?.light) this.sprites.play(b.pop === 'hit' || b.pop === 'crit' ? 'pop-gold' : b.pop, x, y - CHEST, { ms: 180, scale: 0.75, depth: y + 2 });
    if (b?.embers) this.embers.explode(12, x, y - CHEST);
  }

  boltEnd(id: number, at: Vec2, reason: string): void {
    const b = this.bolts.get(id);
    if (!b) return;
    this.bolts.delete(id);
    b.core.stop(); b.glow?.destroy(); b.shadow.destroy();
    if (reason === 'cleared') return;
    const def = b.p.def.effect, pop = BOLTS[b.p.visual]?.pop ?? 'hit';
    if (def.kind === 'projectile' && def.blast) return;
    if (reason !== 'range' || pop !== 'hit') this.sprites.play(pop, at.x, at.y - CHEST, { ms: 280, depth: at.y + 40 });
    else this.puff(at.x, at.y, 2);
  }

  text(at: Vec2, value: string, color: string, big = false): void {
    const t = this.labelPool.pop() ?? this.scene.add.text(0, 0, '', { fontFamily: 'Grenze, Georgia, serif', fontStyle: '600', stroke: '#221a18', strokeThickness: 5 }).setOrigin(0.5);
    t.setText(value).setColor(color).setFontSize(big ? 34 : 25).setVisible(true).setDepth(TOP + 10);
    this.labels.push({ t, age: 0, vx: Phaser.Math.Between(-26, 26), x: at.x + Phaser.Math.Between(-8, 8), y: at.y - 92, big });
  }

  update(alpha: number, dtMs: number, enemies: Iterable<{ actor: Actor }>, target: Actor | null, shielded: Actor | null, player: Actor): void {
    this.sprites.update(dtMs);
    if (shielded && !this.bubble) this.bubble = this.sprites.play('barrier', shielded.pos.x, shielded.pos.y, { ms: 900, loop: true, fadeIn: 120, fadeOut: 200, sort: 70, at: () => ({ x: shielded.pos.x, y: shielded.pos.y - 36 }) });
    if (!shielded && this.bubble) { this.bubble.stop(); this.bubble = null; }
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
      b.glow?.setPosition(x, y - CHEST).setDepth(y); b.shadow.setPosition(x, y);
      const look = BOLTS[b.p.visual];
      b.core.img.setPosition(x, y - (look?.low ? 14 : CHEST)).setDepth(y + 1);
      if (!look?.free) b.core.img.setRotation(Math.atan2(b.p.vel.y, b.p.vel.x));
      if (b.embers) this.embers.emitParticleAt(x, y - CHEST, 1);
    }
    for (let i = this.ghosts.length - 1; i >= 0; i--) {
      const h = this.ghosts[i];
      if (!h) continue;
      h.age += dtMs;
      if (h.age >= 240) { h.g.setVisible(false); this.ghostPool.push(h.g); this.ghosts.splice(i, 1); } else h.g.setAlpha(0.42 * (1 - h.age / 240));
    }
    this.drawTelegraphs(enemies);
    this.drawMeteorFill();
    this.syncStatus(enemies, player);
    if (target) this.drawTarget(target, alpha);
  }

  /** Chama, gelo e estrelas em quem está queimando, lento ou atordoado. */
  private syncStatus(enemies: Iterable<{ actor: Actor }>, player: Actor): void {
    const wanted = new Set<string>();
    const keep = (a: Actor, name: string, dy: number, sort: number, scale = 1) => {
      const key = `${a.id}:${name}`;
      wanted.add(key);
      if (!this.status.has(key)) this.status.set(key, this.sprites.play(name, a.pos.x, a.pos.y, { ms: 640, loop: true, fadeIn: 80, fadeOut: 160, originY: name === 'flame' || name === 'frost-feet' ? 0.95 : 0.5, scale, sort: sort - dy, at: () => ({ x: a.pos.x, y: a.pos.y + dy }) }));
    };
    for (const { actor: a } of [...enemies, { actor: player }]) {
      if (a.state === 'dead') continue;
      if (a.burn) keep(a, 'flame', -6, 8, 1.15);
      if (a.slow && COLD.test(a.slow.by)) keep(a, 'frost-feet', 6, 7);
      else if (a.slow && WEB.test(a.slow.by)) keep(a, 'webbed', 2, 4, Math.max(1, a.radius / 18));
      else if (a.slow?.scale === 0) keep(a, 'chain', 0, 7, 0.45);
      if (a.bleed) keep(a, 'bleed', -26, 60);
      if (a.poison) keep(a, 'poisoned', -40, 62);
      if (a.exposed) keep(a, 'exposed', -92, 95);
      else if (a.weak) keep(a, 'weak', -92, 95);
      if (a.stunned) keep(a, 'stun', -78, 90);
    }
    for (const [key, f] of this.status) if (!wanted.has(key)) { f.stop(); this.status.delete(key); }
  }

  /** O círculo do que vai cair enche até a hora da queda. */
  private drawMeteorFill(): void {
    for (const { area: a } of this.areas.values()) {
      const look = WARN[a.visual];
      if ((a.visual !== 'meteor' && !look) || a.def.effect.kind !== 'area' || a.ticksDone > 0) continue;
      if (look) this.telegraph.fillStyle(look.fill, 0.24).fillEllipse(a.pos.x, a.pos.y, a.radius * 2, a.radius * 2 * GROUND_FLAT).lineStyle(2.5, look.edge, 0.8).strokeEllipse(a.pos.x, a.pos.y, a.radius * 2, a.radius * 2 * GROUND_FLAT);
      const d = a.radius * 2 * Math.min(1, a.ageMs / a.def.effect.delayMs);
      this.telegraph.fillStyle(look?.core ?? 0xe0603a, 0.28).fillEllipse(a.pos.x, a.pos.y, d, d * GROUND_FLAT);
    }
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
      if (!act || act.phase !== 'windup') continue;
      const e = act.def.effect, t = act.phaseMs / act.def.windupMs;
      if (e.kind === 'line') { this.strip(a.pos, act.angle, e.length + act.def.lunge, e.width + 6, t); continue; }
      if (e.kind === 'projectile') {
        // Um traço por disparo: mostra para onde sair.
        const n = e.count ?? 1;
        for (let i = 0; i < n; i++) {
          const ang = act.angle + (n > 1 ? ((i / (n - 1) - 0.5) * (e.spreadDeg ?? 0) * Math.PI) / 180 : 0);
          g.lineStyle(2, 0xffb08a, 0.15 + 0.4 * t).lineBetween(a.pos.x + Math.cos(ang) * 24, a.pos.y + Math.sin(ang) * 24, a.pos.x + Math.cos(ang) * Math.min(260, e.range) * (0.4 + 0.6 * t), a.pos.y + Math.sin(ang) * Math.min(260, e.range) * (0.4 + 0.6 * t));
        }
        continue;
      }
      if (e.kind !== 'arc') continue;
      if (e.angleDeg >= 360) {
        g.fillStyle(0xc2432c, 0.22 + 0.08 * t).fillCircle(a.pos.x, a.pos.y, e.range).lineStyle(3, 0xffd9b0, 0.55 + 0.35 * t).strokeCircle(a.pos.x, a.pos.y, e.range).fillStyle(0xe0603a, 0.2 + 0.18 * t).fillCircle(a.pos.x, a.pos.y, e.range * t);
        continue;
      }
      const half = (e.angleDeg * Math.PI) / 360, reach = e.range + act.def.lunge;
      g.fillStyle(0xc2432c, 0.22 + 0.08 * t).slice(a.pos.x, a.pos.y, reach, act.angle - half, act.angle + half).fillPath();
      g.lineStyle(2.5, 0xffd9b0, 0.55 + 0.35 * t).slice(a.pos.x, a.pos.y, reach, act.angle - half, act.angle + half).strokePath();
      g.fillStyle(0xe0603a, 0.2 + 0.18 * t).slice(a.pos.x, a.pos.y, reach * t, act.angle - half, act.angle + half).fillPath();
    }
  }

  /** Corredor de uma investida, com a parte já "carregada" mais forte. */
  private strip(from: Vec2, angle: number, length: number, width: number, t: number): void {
    const g = this.telegraph, c = Math.cos(angle), s = Math.sin(angle), h = width / 2;
    const box = (l: number) => [[-s * h, c * h], [c * l - s * h, s * l + c * h], [c * l + s * h, s * l - c * h], [s * h, -c * h]].map(([x = 0, y = 0]) => new Phaser.Math.Vector2(from.x + x, from.y + y));
    g.fillStyle(0xc2432c, 0.22 + 0.08 * t).fillPoints(box(length), true).lineStyle(2.5, 0xffd9b0, 0.55 + 0.35 * t).strokePoints(box(length), true).fillStyle(0xe0603a, 0.2 + 0.18 * t).fillPoints(box(length * t), true);
  }

  get activeCount(): number {
    return this.sprites.count + this.ghosts.length + this.labels.length + this.rings.length + this.bolts.size + this.sparks.getAliveParticleCount() + this.embers.getAliveParticleCount() + this.dust.getAliveParticleCount();
  }
}
