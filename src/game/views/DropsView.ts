import Phaser from 'phaser';
import { RARITY_COLOR } from '../../shared/rarity';
import { lerp } from '../../shared/math';
import type { Drop } from '../../sim/types';
import type { World } from '../../sim/world/World';
import { itemName, baseOf, isWeapon } from '../../sim/items/item';
import { ART_SCALE } from '../world/tmj';
import { crispTexture } from '../world/WorldView';

const PALETTE: Record<string, string> = {
  k: '#2b1f1c', y: '#f7d368', o: '#c9862e', w: '#fff4cf', r: '#d64b3f', d: '#8c2430', b: '#58a6dd', n: '#2c5a92', g: '#dff0f2', c: '#a9744a', t: '#7a4b31', l: '#cf9a66', s: '#c3d2de', m: '#7d8fa3', e: '#8fae57', f: '#5c7a3a', p: '#9b7fc4',
};
/** Desenhos em pixels, um caractere por ponto. */
const ART: Record<string, string[]> = {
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
  weapon: ['.........kk', '........ksk', '.......kswk', '......kswk.', '.....kswk..', '....kswk...', '.kkkswk....', '.kykmk.....', '..kyk......', '.ktkyk.....', 'ktk.kk.....', '.k.........'],
  armor: ['.kk....kk.', 'ksskkkkssk', 'kswssssmsk', 'kkswssmskk', '.kswssmsk.', '.kyyyyyyk.', '.kswssmsk.', '.kssssmmk.', '..kkkkkk..'],
  jewel: ['...kkk...', '..kpwpk..', '...kpk...', '..kyyyk..', '.kyk.kyk.', '.kyk.kok.', '.kyk.kok.', '..kyook..', '...kkk...'],
};

export function createDropTextures(scene: Phaser.Scene): void {
  if (scene.textures.exists('drop-coins')) return;
  for (const [id, rows] of Object.entries(ART)) {
    const w = Math.max(...rows.map((r) => r.length)), c = scene.textures.createCanvas(`drop-${id}`, w + 2, rows.length + 2);
    if (!c) continue;
    rows.forEach((row, y) => [...row].forEach((ch, x) => { const color = PALETTE[ch]; if (color) { c.context.fillStyle = color; c.context.fillRect(x + 1, y + 1, 1, 1); } }));
    c.refresh();
    crispTexture(scene, `drop-${id}`);
  }
}

function artOf(d: Drop): string {
  const c = d.content;
  if (c.kind === 'coins') return 'coins';
  if (c.kind === 'stack') return ART[c.id] ? c.id : 'leather';
  const { kind } = baseOf(c.item);
  return isWeapon(kind) ? 'weapon' : kind === 'ring' || kind === 'amulet' ? 'jewel' : 'armor';
}

const LEAP_MS = 380;

interface Piece { drop: Drop; image: Phaser.GameObjects.Image; shadow: Phaser.GameObjects.Image; beam: Phaser.GameObjects.Image | null; label: Phaser.GameObjects.Text | null; ageMs: number }

/** O que caiu no chão. Equipamentos têm nome e um facho na cor da raridade. */
export class DropsView {
  private readonly pieces = new Map<number, Piece>();
  constructor(private readonly scene: Phaser.Scene, private readonly world: World) {}

  add(id: number): void {
    const drop = this.world.drops.get(id);
    if (!drop || this.pieces.has(id)) return;
    const { x, y } = drop.from, item = drop.content.kind === 'item' ? drop.content.item : null;
    const shadow = this.scene.add.image(x, y, 'fx-shadow').setDepth(-1).setAlpha(0.4).setDisplaySize(26, 12);
    const image = this.scene.add.image(x, y, `drop-${artOf(drop)}`).setOrigin(0.5, 1).setScale(ART_SCALE);
    let beam: Piece['beam'] = null, label: Piece['label'] = null;
    if (item) {
      const color = RARITY_COLOR[item.rarity], tall = { common: 0, uncommon: 60, rare: 90, epic: 130, legendary: 180 }[item.rarity];
      if (tall) beam = this.scene.add.image(x, y, 'fx-glow').setTint(Phaser.Display.Color.HexStringToColor(color).color).setBlendMode(Phaser.BlendModes.ADD).setDisplaySize(34, tall).setOrigin(0.5, 0.82).setAlpha(0.55);
      label = this.scene.add.text(x, y, itemName(item), { fontFamily: 'Alegreya Sans, sans-serif', fontStyle: '700', fontSize: 16, color, stroke: '#1b1714', strokeThickness: 5, resolution: 2 }).setOrigin(0.5, 1);
    }
    this.pieces.set(id, { drop, image, shadow, beam, label, ageMs: 0 });
  }

  remove(id: number): void {
    const p = this.pieces.get(id);
    if (!p) return;
    for (const o of [p.image, p.shadow, p.beam, p.label]) o?.destroy();
    this.pieces.delete(id);
  }

  update(alpha: number, dtMs: number): void {
    for (const p of this.pieces.values()) {
      p.ageMs += dtMs;
      const { from, pos, prev } = p.drop, t = Math.min(1, p.ageMs / LEAP_MS);
      // Salta de onde o inimigo caiu até o lugar e depois só balança de leve.
      const a = t < 1 ? from : prev, k = t < 1 ? t : alpha, x = lerp(a.x, pos.x, k), y = lerp(a.y, pos.y, k);
      const up = t < 1 ? Math.sin(t * Math.PI) * 34 : 3 + Math.sin(p.ageMs / 420) * 2;
      p.shadow.setPosition(x, y);
      p.image.setPosition(x, y - up).setDepth(y);
      p.beam?.setPosition(x, y).setDepth(y - 1).setAlpha(t < 1 ? 0 : 0.5 + Math.sin(p.ageMs / 300) * 0.12);
      p.label?.setPosition(x, y - 34).setDepth(80000).setVisible(t >= 1);
    }
  }
}
