import Phaser from 'phaser';
import type { Guide, MapIndex } from '../../shared/types';
import { heading } from '../../sim/world/Compass';
import type { World } from '../../sim/world/World';
import { ART_SCALE } from '../world/tmj';
import { crispTexture } from '../world/WorldView';

const ARROW = 'guide-arrow', RING = 'guide-ring';
/** Um desenho por direção: girar o mesmo desenho estragaria os pontos. */
const TURNS = 32, CELL = 24;
const REACH = 60;
/** Por cima de tudo, até da sombra das grutas (100010); o aro, no chão, sob os pés de todos. */
const TOP = 100020, FLOOR = -1.2, OVER = 70000;
/** A seta gira em volta do corpo, não dos pés. */
const CHEST = 30;
const INK = '#14100f', LIGHT = '#ffd07a', EMBER = '#f2ab4e', DEEP = '#d97a2b';

function createTextures(scene: Phaser.Scene): void {
  if (scene.textures.exists(ARROW)) return;
  const arrow = scene.textures.createCanvas(ARROW, CELL * TURNS, CELL), ring = scene.textures.createCanvas(RING, 60, 32);
  if (!arrow || !ring) return;
  const dot = (c: CanvasRenderingContext2D, x: number, y: number, color: string) => { c.fillStyle = color; c.fillRect(x, y, 1, 1); };
  for (let i = 0; i < TURNS; i++) {
    const a = (i / TURNS) * Math.PI * 2, cos = Math.cos(a), sin = Math.sin(a), color = new Map<string, string>();
    for (let y = 0; y < CELL; y++) for (let x = 0; x < CELL; x++) {
      const dx = x + 0.5 - CELL / 2, dy = y + 0.5 - CELL / 2, u = dx * cos + dy * sin, v = dy * cos - dx * sin;
      // Ponta em 9,5; asas em -6; entalhe atrás.
      if (Math.abs(v) <= (9.5 - u) * 0.42 && u >= -6 + (6.5 - Math.abs(v)) * 0.4) color.set(`${x},${y}`, Math.abs(v) < 1 ? EMBER : dy * Math.abs(cos) < dx * sin * Math.sign(cos || 1) ? LIGHT : DEEP);
    }
    for (let y = 0; y < CELL; y++) for (let x = 0; x < CELL; x++) {
      const own = color.get(`${x},${y}`);
      if (own) dot(arrow.context, i * CELL + x, y, own);
      else if ([[1, 0], [-1, 0], [0, 1], [0, -1]].some(([dx = 0, dy = 0]) => color.has(`${x + dx},${y + dy}`))) dot(arrow.context, i * CELL + x, y, INK);
    }
    arrow.add(i, 0, i * CELL, 0, CELL, CELL);
  }
  // Aro achatado, como tudo o que fica no chão, partido em oito.
  for (let y = 0; y < 32; y++) for (let x = 0; x < 60; x++) {
    const dx = x + 0.5 - 30, dy = (y + 0.5 - 16) * 2, r = Math.hypot(dx, dy), k = ((Math.atan2(dy, dx) / (Math.PI * 2)) * 8 + 8.5) % 1;
    if (k > 0.13 && k < 0.87 && r > 20.5 && r < 28) dot(ring.context, x, y, r < 22 || r > 26.6 || k < 0.17 || k > 0.83 ? INK : dy < 0 ? LIGHT : EMBER);
  }
  arrow.refresh(); ring.refresh();
  crispTexture(scene, ARROW); crispTexture(scene, RING);
}

/** O destino seguido, dentro do mundo: a seta perto do personagem e o aro no lugar de chegada. */
export class GuideView {
  private readonly arrow: Phaser.GameObjects.Image;
  private readonly ring: Phaser.GameObjects.Image;
  /** O mesmo aro, fraco, por cima de árvores e casas que o cubram. */
  private readonly ghost: Phaser.GameObjects.Image;
  private guide: Guide | null = null;
  private to: ReturnType<typeof heading> = null;
  private readonly still = matchMedia('(prefers-reduced-motion: reduce)');

  constructor(scene: Phaser.Scene, private readonly world: World, private readonly load: (id: string) => MapIndex) {
    createTextures(scene);
    this.arrow = scene.add.image(0, 0, ARROW, 0).setScale(ART_SCALE).setDepth(TOP).setVisible(false);
    this.ring = scene.add.image(0, 0, RING).setScale(ART_SCALE).setDepth(FLOOR).setVisible(false);
    this.ghost = scene.add.image(0, 0, RING).setScale(ART_SCALE).setDepth(OVER).setVisible(false);
  }

  /** `x` e `y`: onde o personagem está desenhado. */
  update(timeMs: number, x: number, y: number): void {
    const g = this.world.compass.guide;
    // Trocar o destino troca o objeto; o caminho só é procurado de novo aí.
    if (g !== this.guide) { this.guide = g; this.to = g && heading(g, this.world.map.id, this.load); }
    const { to } = this, far = to ? Math.hypot(to.x - x, to.y - y) : 0;
    this.arrow.setVisible(!!to && far > REACH && this.world.player.state !== 'dead');
    this.ring.setVisible(!!to && !to.via);
    this.ghost.setVisible(this.ring.visible);
    if (!to) return;
    const a = Math.atan2(to.y - y, to.x - x), wave = this.still.matches ? 0 : Math.sin(timeMs * 0.005), reach = REACH + wave * 3;
    this.arrow.setFrame((Math.round((a / (Math.PI * 2)) * TURNS) + TURNS) % TURNS).setPosition(x + Math.cos(a) * reach, y - CHEST + Math.sin(a) * reach);
    if (to.via) return;
    this.ring.setPosition(to.x, to.y).setAlpha(0.85 + wave * 0.15);
    this.ghost.setPosition(to.x, to.y).setAlpha(0.35 + wave * 0.05);
  }
}
