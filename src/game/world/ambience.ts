import Phaser from 'phaser';
import type { Ambience as Kind } from '../../shared/types';
import { ART_SCALE, type TmjObject } from './tmj';

/** Luz e vida do cenário. As texturas são desenhadas aqui: gradientes suaves não precisam de arquivo. */
const KEYS = { glow: 'world-fx-glow', beam: 'world-fx-beam', cloud: 'world-fx-cloud', vignette: 'world-fx-vignette', sun: 'world-fx-sun', mote: 'world-fx-mote', leaf: 'world-fx-leaf' } as const;
const DEPTH = { dark: 99999, cloud: 100000, glow: 100001, beam: 100002, mote: 100003, vignette: 100010 } as const;
const MOTES = 34, LEAVES = 9;
const CLOUD_SIZE = 256, CLOUD_SCALE = 9;
/** O que muda no ar de cada lugar. `dark`: escuridão em volta do jogador, de 0 a 1. */
const MOOD: Record<Kind, { leaves: number; mote: number; sun: boolean; dark: number; tint: [number, number, number]; /** Névoa que passa no lugar da sombra das nuvens: cor e força. */ fog?: [number, number, number, number] }> = {
  vale: { leaves: LEAVES, mote: 0xffeeb0, sun: true, dark: 0, tint: [18, 24, 44] },
  mata: { leaves: LEAVES + 6, mote: 0xffeeb0, sun: true, dark: 0, tint: [18, 24, 44] },
  gruta: { leaves: 0, mote: 0x8fe8ff, sun: false, dark: 0.8, tint: [8, 8, 24] },
  ruinas: { leaves: 5, mote: 0xffb070, sun: false, dark: 0.36, tint: [26, 14, 34] },
  pantano: { leaves: 4, mote: 0xb8ff9a, sun: false, dark: 0.22, tint: [14, 26, 34], fog: [176, 200, 182, 70] },
  brenha: { leaves: 3, mote: 0xc9ff8a, sun: false, dark: 0.46, tint: [12, 20, 32], fog: [150, 178, 170, 66] },
  cripta: { leaves: 0, mote: 0x8ff0d8, sun: false, dark: 0.62, tint: [6, 16, 24], fog: [120, 176, 172, 54] },
};
const LEAF_TINTS = [0xcb7640, 0xe4a052, 0xc2b952, 0x98b354];

interface Light { image: Phaser.GameObjects.Image; force: number; pulse: string; seed: number; scale: number }
interface Beam { image: Phaser.GameObjects.Image; seed: number }
interface Drifter { image: Phaser.GameObjects.Image; seed: number; vx: number; vy: number; leaf: boolean }

/** Sequência fixa: o cenário é igual em toda partida. */
function sequence(seed: number): () => number {
  let s = seed;
  return () => { s = (s * 16807) % 2147483647; return s / 2147483647; };
}

export class Ambience {
  private readonly lights: Light[] = [];
  private readonly beams: Beam[] = [];
  private readonly drifters: Drifter[] = [];
  private readonly emitters: Phaser.GameObjects.Particles.ParticleEmitter[] = [];
  private readonly cloud: Phaser.GameObjects.TileSprite;
  private readonly vignette: Phaser.GameObjects.Image;
  private readonly sun: Phaser.GameObjects.Image;

  constructor(private readonly scene: Phaser.Scene, effects: readonly TmjObject[], kind: Kind) {
    const mood = MOOD[kind];
    makeTextures(scene, mood);
    const rnd = sequence(4242);
    for (const o of effects) {
      const x = o.x * ART_SCALE, y = o.y * ART_SCALE;
      if (o.type === 'luz') this.addLight(o, x, y, rnd() * 1000);
      else if (o.type === 'feixe') {
        const scale = Number(o.props.get('escala') ?? 1);
        const image = scene.add.image(x, y, KEYS.beam).setBlendMode(Phaser.BlendModes.ADD).setDepth(DEPTH.beam).setScale(2.6 * scale, 2.4 * scale).setTint(0xffe2a4);
        this.beams.push({ image, seed: rnd() * 1000 });
      } else if (o.type === 'fumaca') this.addSmoke(x, y);
      else if (o.type === 'faiscas') this.addSparks(x, y);
    }
    for (let i = 0; i < MOTES + mood.leaves; i++) {
      const leaf = i >= MOTES;
      const image = scene.add.image(rnd() * 4000, rnd() * 4000, leaf ? KEYS.leaf : KEYS.mote).setDepth(DEPTH.mote);
      if (leaf) image.setTint(LEAF_TINTS[i % LEAF_TINTS.length] ?? 0xffffff).setScale(ART_SCALE);
      else image.setBlendMode(Phaser.BlendModes.ADD).setTint(mood.mote).setScale(0.35 + rnd() * 0.4);
      this.drifters.push({ image, seed: rnd() * 1000, vx: leaf ? 26 + rnd() * 20 : 6 + rnd() * 12, vy: leaf ? 30 + rnd() * 16 : -3 - rnd() * 7, leaf });
    }
    this.cloud = scene.add.tileSprite(0, 0, 64, 64, KEYS.cloud).setScrollFactor(0).setDepth(DEPTH.cloud).setTileScale(CLOUD_SCALE).setVisible(kind !== 'gruta');
    this.sun = scene.add.image(0, 0, KEYS.sun).setScrollFactor(0).setDepth(DEPTH.vignette).setBlendMode(Phaser.BlendModes.ADD).setVisible(mood.sun);
    this.vignette = scene.add.image(0, 0, KEYS.vignette).setScrollFactor(0).setDepth(mood.dark > 0.5 ? DEPTH.dark : DEPTH.vignette);
  }

  private addLight(o: TmjObject, x: number, y: number, seed: number): void {
    const radius = Number(o.props.get('raio') ?? 40) * ART_SCALE, force = Number(o.props.get('forca') ?? 0.3);
    const color = Phaser.Display.Color.HexStringToColor(String(o.props.get('cor') ?? '#ffffff')).color;
    const scale = radius / 64;
    const image = this.scene.add.image(x, y, KEYS.glow).setBlendMode(Phaser.BlendModes.ADD).setDepth(DEPTH.glow).setTint(color).setAlpha(force).setScale(scale);
    this.lights.push({ image, force, pulse: String(o.props.get('pulso') ?? ''), seed, scale });
  }

  private addSmoke(x: number, y: number): void {
    this.emitters.push(this.scene.add.particles(x, y, KEYS.glow, {
      frequency: 420, lifespan: 4600, advance: 4600, speedX: { min: 9, max: 18 }, speedY: { min: -30, max: -22 },
      scale: { start: 0.10, end: 0.55 }, alpha: { start: 0.30, end: 0 }, tint: 0xcfcabc,
    }).setDepth(DEPTH.cloud - 10));
  }

  private addSparks(x: number, y: number): void {
    this.emitters.push(this.scene.add.particles(x, y, KEYS.mote, {
      frequency: 190, lifespan: { min: 900, max: 1700 }, x: { min: -14, max: 14 }, speedX: { min: -14, max: 20 }, speedY: { min: -72, max: -36 },
      scale: { start: 0.5, end: 0.1 }, alpha: { start: 0.95, end: 0 }, tint: 0xffa64a, blendMode: 'ADD',
    }).setDepth(DEPTH.mote));
  }

  update(t: number, dtMs: number, view: Phaser.Geom.Rectangle, wind: (x: number, y: number) => number): void {
    const seen = (x: number, y: number, r: number) => x + r > view.x && x - r < view.right && y + r > view.y && y - r < view.bottom;
    for (const l of this.lights) {
      if (!l.image.setVisible(seen(l.image.x, l.image.y, l.scale * 64)).visible) continue;
      const k = t * 0.001 + l.seed;
      const flick = l.pulse === 'fogo' ? 0.84 + 0.10 * Math.sin(k * 9.1) + 0.06 * Math.sin(k * 23.7)
        : l.pulse === 'runa' ? 0.72 + 0.28 * Math.sin(k * 1.3) : 0.93 + 0.07 * Math.sin(k * 5.3) * Math.sin(k * 2.1);
      l.image.setAlpha(l.force * flick).setScale(l.scale * (0.96 + 0.04 * flick));
    }
    for (const b of this.beams) {
      if (!b.image.setVisible(seen(b.image.x, b.image.y, 420)).visible) continue;
      const k = t * 0.00022 + b.seed;
      b.image.setAlpha(0.15 + 0.06 * Math.sin(k * 3) + 0.04 * Math.sin(k * 7.3));
    }
    for (const e of this.emitters) {
      const on = seen(e.x, e.y, 260);
      e.setVisible(on);
      e.active = on;
    }
    const s = dtMs / 1000, m = 40, w = view.width + m * 2, h = view.height + m * 2;
    for (const d of this.drifters) {
      const { image } = d, k = t * 0.001 + d.seed, g = wind(image.x, image.y);
      image.x += (d.vx * (0.7 + g * 0.6) + Math.sin(k * 1.4) * (d.leaf ? 26 : 5)) * s;
      image.y += (d.vy + Math.cos(k * 1.1) * (d.leaf ? 16 : 5)) * s;
      // Recicla ao redor da câmera: a quantidade na tela é sempre a mesma.
      image.x = Phaser.Math.Wrap(image.x, view.x - m, view.x - m + w);
      image.y = Phaser.Math.Wrap(image.y, view.y - m, view.y - m + h);
      if (d.leaf) image.setRotation(Math.sin(k * 1.9) * 1.1).setAlpha(0.9);
      else image.setAlpha(0.10 + 0.55 * Math.max(0, Math.sin(k * 0.9)) ** 2);
    }
    this.fitScreen(t);
  }

  /** Camadas de tela inteira: compensam o zoom para cobrir exatamente a janela. */
  private fitScreen(t: number): void {
    const c = this.scene.cameras.main, w = c.width / c.zoom + 4, h = c.height / c.zoom + 4, x = c.width / 2, y = c.height / 2;
    this.vignette.setPosition(x, y).setDisplaySize(w, h);
    this.sun.setPosition(x, y).setDisplaySize(w, h);
    this.cloud.setPosition(x, y).setSize(w, h)
      .setTilePosition((c.scrollX + x - w / 2 - t * 0.016) / CLOUD_SCALE, (c.scrollY + y - h / 2 - t * 0.006) / CLOUD_SCALE);
  }

  destroy(): void {
    for (const l of [...this.lights, ...this.beams, ...this.drifters]) l.image.destroy();
    for (const e of this.emitters) e.destroy();
    this.cloud.destroy(); this.vignette.destroy(); this.sun.destroy();
    for (const k of Object.values(KEYS)) if (this.scene.textures.exists(k)) this.scene.textures.remove(k);
  }
}

function paint(scene: Phaser.Scene, key: string, w: number, h: number, draw: (g: CanvasRenderingContext2D) => void): void {
  if (scene.textures.exists(key)) return;
  const tex = scene.textures.createCanvas(key, w, h);
  if (!tex) return;
  draw(tex.getContext());
  tex.refresh();
}

function radial(g: CanvasRenderingContext2D, r: number, stops: readonly (readonly [number, string])[]): void {
  const grad = g.createRadialGradient(r, r, 0, r, r, r);
  for (const [at, color] of stops) grad.addColorStop(at, color);
  g.fillStyle = grad;
  g.fillRect(0, 0, r * 2, r * 2);
}

function makeTextures(scene: Phaser.Scene, mood: (typeof MOOD)[Kind]): void {
  paint(scene, KEYS.glow, 128, 128, (g) => radial(g, 64, [[0, 'rgba(255,255,255,1)'], [0.25, 'rgba(255,255,255,0.55)'], [0.6, 'rgba(255,255,255,0.14)'], [1, 'rgba(255,255,255,0)']]));
  paint(scene, KEYS.mote, 16, 16, (g) => radial(g, 8, [[0, 'rgba(255,255,255,1)'], [0.35, 'rgba(255,255,255,0.7)'], [1, 'rgba(255,255,255,0)']]));
  paint(scene, KEYS.leaf, 6, 4, (g) => {
    g.fillStyle = '#fff'; g.fillRect(1, 0, 4, 2); g.fillRect(0, 1, 5, 2);
    g.fillStyle = '#b9b0b4'; g.fillRect(1, 2, 3, 1); g.fillRect(5, 0, 1, 1);
  });
  paint(scene, KEYS.beam, 256, 256, (g) => {
    // Feixes paralelos que descem da esquerda para a direita, some nas pontas.
    const img = g.createImageData(256, 256);
    for (let y = 0; y < 256; y++) for (let x = 0; x < 256; x++) {
      const across = (x - y * 0.62 - 48) / 100, along = y / 255;
      let v = 0;
      for (const [c, w, f] of [[-0.32, 0.13, 0.7], [0.02, 0.19, 1], [0.37, 0.10, 0.6]] as const) v += f * Math.exp(-(((across - c) / (w * (0.7 + along * 0.6))) ** 2));
      v *= Math.sin(Math.PI * along) ** 1.3 * Math.min(1, x / 40) * Math.min(1, (255 - x) / 40);
      img.data.set([255, 255, 255, Math.min(255, v * 235)], (y * 256 + x) * 4);
    }
    g.putImageData(img, 0, 0);
  });
  paint(scene, KEYS.cloud, CLOUD_SIZE, CLOUD_SIZE, (g) => {
    // Senos com períodos inteiros: a textura repete sem emenda.
    const img = g.createImageData(CLOUD_SIZE, CLOUD_SIZE), u = (Math.PI * 2) / CLOUD_SIZE;
    for (let y = 0; y < CLOUD_SIZE; y++) for (let x = 0; x < CLOUD_SIZE; x++) {
      const a = x * u, b = y * u;
      const v = Math.sin(a + 1.7 * Math.sin(b + 0.6)) + Math.sin(b * 2 + 1.3 * Math.sin(a * 2 + 2.1)) * 0.7 + Math.sin(a * 3 - b * 2 + Math.sin(b * 3)) * 0.4;
      const k = Phaser.Math.SmoothStep(v, 0.1, 1.5);
      img.data.set(mood.fog ? [mood.fog[0], mood.fog[1], mood.fog[2], k * mood.fog[3]] : [22, 36, 58, k * 74], (y * CLOUD_SIZE + x) * 4);
    }
    g.putImageData(img, 0, 0);
  });
  const screen = (key: string, draw: (nx: number, ny: number) => [number, number, number, number]) => paint(scene, key, 320, 180, (g) => {
    const img = g.createImageData(320, 180);
    for (let y = 0; y < 180; y++) for (let x = 0; x < 320; x++) {
      const [r, gr, b, a] = draw(x / 319, y / 179);
      // Ruído mínimo contra faixas visíveis no gradiente.
      const dither = (((x * 12.9898 + y * 78.233) * 43.7585) % 1) - 0.5;
      img.data.set([r, gr, b, Math.max(0, a + dither)], (y * 320 + x) * 4);
    }
    g.putImageData(img, 0, 0);
  });
  screen(KEYS.vignette, (x, y) => {
    const d = Math.hypot((x - 0.48) / 0.72, (y - 0.46) / 0.74);
    // No escuro, um clarão acompanha o jogador, que está sempre perto do centro.
    return [...mood.tint, Math.max(Phaser.Math.SmoothStep(d, 0.55, 1.2) * 104, mood.dark * 255 * Phaser.Math.SmoothStep(d, 0.12, 0.95))];
  });
  screen(KEYS.sun, (x, y) => [255, 206, 128, Math.max(0, 1 - Math.hypot(x * 1.05, y * 1.15) / 1.15) ** 1.6 * 38]);
}
