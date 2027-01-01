import Phaser from 'phaser';
import { RARITY_COLOR } from '../../shared/rarity';
import { lerp } from '../../shared/math';
import type { Drop } from '../../sim/types';
import type { World } from '../../sim/world/World';
import { itemName, kindOf } from '../../sim/items/item';
import { ART, artCell } from '../../data/items/art';
import type { RarityId } from '../../shared/types';
import { DROP_SHOW, type DropShow } from './dropShow';
import { ART_SCALE } from '../world/tmj';
import { crispTexture } from '../world/WorldView';

const PALETTE: Record<string, string> = {
  k: '#2b1f1c', y: '#f7d368', o: '#c9862e', w: '#fff4cf', r: '#d64b3f', d: '#8c2430', b: '#58a6dd', n: '#2c5a92', g: '#dff0f2', c: '#a9744a', t: '#7a4b31', l: '#cf9a66', s: '#c3d2de', m: '#7d8fa3', e: '#8fae57', f: '#5c7a3a', p: '#9b7fc4',
};
const TOP = 79000;
/** Moedas, poções e materiais, um caractere por ponto. */
const ART_OF: Record<string, string[]> = {
  coins: ['....kkk.....', '...kywyk....', '...kyyok....', '.kkkkkk.kk..', 'kywyk.kkywyk', 'kyyokkykyyok', '.kkkkyyokkk.', '....kkkk....'],
  'potion-health': ['...kk...', '..kllk..', '...kk...', '..kggk..', '.kgwrgk.', 'kgwrrrgk', 'krwrrrdk', 'krrrrddk', '.kddddk.', '..kkkk..'],
  'potion-mana': ['...kk...', '..kllk..', '...kk...', '..kggk..', '.kgwbgk.', 'kgwbbbgk', 'kbwbbbnk', 'kbbbbnnk', '.knnnnk.', '..kkkk..'],
  'goblin-ear': ['..kkk.....', '.keeekk...', 'keefeeekk.', 'kefffeeeek', '.kefeeekk.', '..kkkkk...'],
  'slime-gel': ['...kkk...', '..keeek..', '.kewweek.', 'keweeeefk', 'keeeeeffk', 'keeeefffk', '.kkkkkkk.'],
  'boar-tusk': ['.......kk.', '......kwwk', '.....kwwlk', '..kkkwwlk.', '.kwwwwlk..', 'klwwllk...', '.kkkkk....'],
  'bandit-seal': ['..kkkkk..', '.krrrrrk.', 'krrwwrrdk', 'krwrrwrdk', 'krrwwrrdk', '.krrrddk.', '..kkkkk..'],
  'oath-shard': ['....kk...', '...kwsk..', '..kwwsk..', '..kwsmk..', '.kwsoomk.', '.ksoyomk.', '..kmomk..', '...kkk...'],
  'toad-gland': ['....kk...', '...keek..', '..keeek..', '.kewwefk.', 'kewweeefk', 'keeeewfek', 'kfeeeeffk', '.kffeffk.', '..kkkkk..'],
  'spider-silk': ['.kkkkkkk.', 'kctccctck', '.kwswsk..', '.kswswk.k', '.kwswskkk', '.kswswk..', 'kctccctck', '.kkkkkkk.'],
  'drowned-coin': ['..kkkk..', '.keyyok.', 'keyffyok', 'kyfyyfok', 'kyyffook', '.kooofk.', '..kkkk..'],
  'old-bone': ['......kk.', '.....kwwk', '....kwwwk', '...kwwlk.', '.kkwwlk..', 'kwwwlk...', 'kwwlk....', '.kkk.....'],
  'witch-herb': ['.kk...kk.', 'keek.keek', 'kefekeefk', '.kefefek.', '..kfefk..', '...kfk...', '...ktk...', '...ktk...', '....k....'],
  'mourning-tear': ['....kk...', '...kgsk..', '..kggbk..', '..kgwbk..', '.kgwbbnk.', '.kgbbbnk.', '.ksbbnnk.', '..knnnk..', '...kkk...'],
  leather: ['.kkkkkkk..', 'klcccccck.', 'kclccccctk', '.kccclccck', 'kccccccttk', '.kkkkkkkk.'],
};

export function createDropTextures(scene: Phaser.Scene): void {
  if (scene.textures.exists('drop-coins')) return;
  crispTexture(scene, ITEMS);
  createLights(scene);
  for (const [id, rows] of Object.entries(ART_OF)) {
    const w = Math.max(...rows.map((r) => r.length)), c = scene.textures.createCanvas(`drop-${id}`, w + 2, rows.length + 2);
    if (!c) continue;
    rows.forEach((row, y) => [...row].forEach((ch, x) => { const color = PALETTE[ch]; if (color) { c.context.fillStyle = color; c.context.fillRect(x + 1, y + 1, 1, 1); } }));
    c.refresh();
    crispTexture(scene, `drop-${id}`);
  }
}

const LEAP_MS = 380, ITEMS = 'itens', LIGHT = 'drop-light', RAYS = 'drop-rays';

/** A folha de equipamentos, a mesma da interface. */
export const loadItemArt = (scene: Phaser.Scene): unknown => scene.load.spritesheet(ITEMS, 'assets/ui/itens.png', { frameWidth: ART.cell, frameHeight: ART.cell });

/** Facho que nasce no chão e some no alto, e a roda de raios dos mais raros. */
function createLights(scene: Phaser.Scene): void {
  const beam = scene.textures.createCanvas(LIGHT, 64, 256), rays = scene.textures.createCanvas(RAYS, 256, 256);
  if (!beam || !rays) return;
  const b = beam.context, img = b.createImageData(64, 256);
  for (let y = 0; y < 256; y++) for (let x = 0; x < 64; x++) {
    const side = Math.abs(x - 31.5) / 32, up = y / 255, k = ((1 - side) ** 2.4 * 0.55 + Math.max(0, 1 - side * 4.5) * 0.6) * up ** 1.3 * Math.min(1, (255 - y) / 14);
    img.data.fill(255, (y * 64 + x) * 4, (y * 64 + x) * 4 + 3); img.data[(y * 64 + x) * 4 + 3] = Math.min(255, k * 255);
  }
  b.putImageData(img, 0, 0); beam.refresh();
  const r = rays.context, g = r.createRadialGradient(128, 128, 0, 128, 128, 126);
  g.addColorStop(0, 'rgba(255,255,255,.7)'); g.addColorStop(0.45, 'rgba(255,255,255,.22)'); g.addColorStop(1, 'rgba(255,255,255,0)');
  r.fillStyle = g;
  for (let n = 0; n < 12; n++) { const a = (n / 12) * Math.PI * 2, w = n % 2 ? 0.07 : 0.13; r.beginPath(); r.moveTo(128, 128); r.arc(128, 128, n % 2 ? 96 : 126, a - w, a + w); r.fill(); }
  rays.refresh();
}

const hex = (c: string): number => Phaser.Display.Color.HexStringToColor(c).color;
type Image = Phaser.GameObjects.Image;
interface Piece { drop: Drop; rarity: RarityId; show: DropShow; image: Image; shadow: Image; lights: { beam: Image; pool: Image; rays: Image | null } | null; label: Phaser.GameObjects.Text | null; ageMs: number; landed: boolean; owed: number }

/** O que caiu no chão. Equipamentos mostram a própria peça, o nome e, acima de comum, luz na cor da raridade. */
export class DropsView {
  private readonly pieces = new Map<number, Piece>();
  private readonly sparks: Phaser.GameObjects.Particles.ParticleEmitter;
  private readonly motes: Phaser.GameObjects.Particles.ParticleEmitter;
  private tint = 0xffffff;
  private readonly still = matchMedia('(prefers-reduced-motion: reduce)');

  /** `onLand` avisa quando uma peça toca o chão. */
  constructor(private readonly scene: Phaser.Scene, private readonly world: World, private readonly onLand: (rarity: RarityId, show: DropShow) => void) {
    const tint = { onEmit: () => this.tint };
    this.sparks = scene.add.particles(0, 0, 'fx-glow', { lifespan: { min: 380, max: 820 }, speed: { min: 60, max: 260 }, angle: { min: 200, max: 340 }, gravityY: 420, scale: { start: 0.085, end: 0 }, blendMode: 'ADD', tint, emitting: false }).setDepth(TOP);
    this.motes = scene.add.particles(0, 0, 'fx-glow', { lifespan: { min: 900, max: 1700 }, speedY: { min: -70, max: -28 }, speedX: { min: -9, max: 9 }, scale: { start: 0.06, end: 0 }, alpha: { start: 1, end: 0 }, blendMode: 'ADD', tint, emitting: false }).setDepth(TOP);
  }

  add(id: number): void {
    const drop = this.world.drops.get(id);
    if (!drop || this.pieces.has(id)) return;
    const { scene } = this, { x, y } = drop.from, c = drop.content, item = c.kind === 'item' ? c.item : null;
    const rarity = item?.rarity ?? 'common', show = DROP_SHOW[rarity], color = RARITY_COLOR[rarity], tint = hex(color);
    const shadow = scene.add.image(x, y, 'fx-shadow').setDepth(-1).setAlpha(0.4).setDisplaySize(item ? 38 : 26, item ? 16 : 12);
    const image = item ? scene.add.image(x, y, ITEMS, artCell(item, kindOf(item))).setOrigin(0.5, 0.94) : scene.add.image(x, y, `drop-${c.kind === 'stack' ? (ART_OF[c.id] ? c.id : 'leather') : 'coins'}`).setOrigin(0.5, 1).setScale(ART_SCALE);
    const light = (key: string) => scene.add.image(x, y, key).setTint(tint).setBlendMode(Phaser.BlendModes.ADD).setVisible(false);
    const lights = show.pool ? {
      beam: light(LIGHT).setOrigin(0.5, 0.97).setDisplaySize(...show.beam), pool: light('fx-glow').setDisplaySize(show.pool, show.pool * 0.5).setDepth(-0.5),
      rays: show.rays ? light(RAYS).setDisplaySize(show.rays, show.rays) : null,
    } : null;
    const label = item ? scene.add.text(x, y, itemName(item), { fontFamily: 'Alegreya Sans, sans-serif', fontStyle: '700', fontSize: 16, color, stroke: '#1b1714', strokeThickness: 5, resolution: 2 }).setOrigin(0.5, 1) : null;
    this.pieces.set(id, { drop, rarity, show, image, shadow, lights, label, ageMs: 0, landed: false, owed: 0 });
  }

  remove(id: number): void {
    const p = this.pieces.get(id);
    if (!p) return;
    for (const o of [p.image, p.shadow, p.lights?.beam, p.lights?.pool, p.lights?.rays, p.label]) o?.destroy();
    this.pieces.delete(id);
  }

  private land(p: Piece, x: number, y: number): void {
    p.landed = true;
    if (!p.lights) return;
    this.onLand(p.rarity, p.show);
    this.tint = hex(RARITY_COLOR[p.rarity]);
    if (this.still.matches) return;
    this.sparks.explode(p.show.burst, x, y - 8);
    for (let n = 0; n < p.show.rings; n++) {
      const ring = this.scene.add.image(x, y, 'fx-glow').setTint(this.tint).setBlendMode(Phaser.BlendModes.ADD).setDepth(y - 2).setDisplaySize(20, 10), wide = p.show.pool * (1.7 + n * 0.7);
      this.scene.tweens.add({ targets: ring, displayWidth: wide, displayHeight: wide * 0.5, alpha: { from: 1, to: 0 }, delay: n * 110, duration: 420 + n * 120, ease: 'Cubic.out', onComplete: () => ring.destroy() });
    }
  }

  update(alpha: number, dtMs: number): void {
    const still = this.still.matches;
    for (const p of this.pieces.values()) {
      p.ageMs += dtMs;
      const { from, pos, prev } = p.drop, { show, lights } = p, t = Math.min(1, p.ageMs / (show.leapMs || LEAP_MS));
      // Salta de onde o inimigo caiu até o lugar e depois só balança de leve.
      const a = t < 1 ? from : prev, k = t < 1 ? t : alpha, x = lerp(a.x, pos.x, k), y = lerp(a.y, pos.y, k);
      if (t >= 1 && !p.landed) this.land(p, x, y);
      const since = p.ageMs - show.leapMs, up = t < 1 ? Math.sin(t * Math.PI) * show.leap : (still ? 4 : 4 + Math.sin(since / 420) * 2.5);
      p.shadow.setPosition(x, y);
      p.image.setPosition(x, y - up).setDepth(y).setAngle(t < 1 && !still && p.label ? (1 - t) * -200 : 0);
      if (lights) {
        // O facho sobe de uma vez ao cair, passa do ponto e assenta.
        const rise = still ? 1 : Phaser.Math.Easing.Back.Out(Math.min(1, since / 320)), breath = still ? 0 : Math.sin(p.ageMs / 340) * 0.1, flash = still ? 0 : Math.max(0, 1 - since / 420) * 0.5;
        for (const o of [lights.beam, lights.pool, lights.rays]) o?.setVisible(t >= 1);
        if (t >= 1) {
          lights.beam.setPosition(x, y + 3).setDepth(y - 1).setDisplaySize(show.beam[0] * (1 + flash), Math.max(1, show.beam[1] * rise)).setAlpha(Math.min(1, 0.9 + breath + flash));
          lights.pool.setPosition(x, y).setAlpha(0.6 + breath + flash);
          lights.rays?.setPosition(x, y - 24).setDepth(y - 1.5).setAlpha(0.42 + breath + flash).setRotation(still ? 0 : p.ageMs / 2600);
          if (!still && (p.owed += (show.motes * dtMs) / 1000) >= 1) { p.owed -= 1; this.tint = hex(RARITY_COLOR[p.rarity]); this.motes.emitParticleAt(x + (Math.random() - 0.5) * show.pool * 0.5, y - Math.random() * 14, 1); }
        }
      }
      p.label?.setPosition(x, y - 54).setDepth(80000).setVisible(t >= 1);
    }
  }
}
