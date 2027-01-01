import Phaser from 'phaser';
import { Ambience } from './ambience';
import type { Ambience as AmbienceKind } from '../../shared/types';
import { ART_SCALE, readTmj, type TmjObject } from './tmj';

/** Cada bioma tem o próprio atlas de objetos e de detalhes; o de Greenfall não leva sufixo. */
const BIOMES: Record<string, string> = { greenfall: '', mourning: '-pantano' };
const biomeOf = (map: string) => BIOMES[map.split('-')[0] ?? ''] ?? '';
export const texOf = (map: string) => ({ details: `world-details${biomeOf(map)}`, props: `world-props${biomeOf(map)}` });
/** O chão vem em pedaços: uma imagem só passaria do tamanho que as placas de vídeo aceitam. */
const CHUNK = 1024;
const groundKey = (map: string, i: number, j: number) => `world-ground-${map}-${i}-${j}`, waterKey = (map: string) => `world-water-${map}`;
/** Os objetos são guardados por quadras: só as da tela são olhadas. */
const BLOCK = 512;
export const mapKey = (id: string): string => `map-${id}`;
const DEPTH = { ground: -30, details: -29, water: -20, flat: -10 } as const;
/** Folga ao redor da câmera, para nada surgir na borda da tela. */
const CULL_MARGIN = 64;
const HERO_HEIGHT = 112;
const FADED_ALPHA = 0.36;
const WATER_FPS = 8, FIRE_FPS = 11;
/** O Tiled guarda espelhamento e giro nos bits altos do número do tile. */
const GID_MASK = 0x1fffffff, GID_FLIP_X = 0x80000000;

interface Prop {
  kind: string; x: number; y: number;
  /** Só existem depois que o objeto aparece pela primeira vez. */
  images: Phaser.GameObjects.Image[];
  parts: string[]; tex: string; ox: number; oy: number; depth: number;
  /** Área ocupada na tela, para o recorte da câmera. */
  left: number; right: number; top: number; bottom: number;
  /** Qual das imagens fica transparente quando o jogador passa atrás. */
  crown: number | null;
  frames: string[]; frame: number;
  alpha: number; shown: boolean; seed: number;
}

const blockKey = (q: number, r: number) => r * 4096 + q;

function eachChunk(map: { cols: number; rows: number; tile: number }, fn: (i: number, j: number) => void): void {
  for (let j = 0; j * CHUNK < map.rows * map.tile; j++) for (let i = 0; i * CHUNK < map.cols * map.tile; i++) fn(i, j);
}

/** Pixels grandes nítidos e sem tremer com a câmera em posição fracionada. */
export function crispTexture(scene: Pick<Phaser.Scene, 'renderer' | 'textures'>, key: string): void {
  const r = scene.renderer, t = scene.textures.get(key);
  if (r instanceof Phaser.Renderer.WebGL.WebGLRenderer && r.standardDerivativesExtension !== null) t.setSmoothPixelArt(true);
  else t.setFilter(Phaser.Textures.FilterMode.NEAREST);
}

/** Desenha o cenário. Só lê a posição do jogador; não conhece as regras do jogo. */
export class WorldView {
  /** Carrega um mapa só: o desenho dele, a água e os objetos do bioma. */
  static preload(scene: Phaser.Scene, map: string): void {
    const file = `filecomplete-json-${mapKey(map)}`, b = biomeOf(map);
    const pieces = () => {
      const t = readTmj(scene.cache.json.get(mapKey(map)));
      eachChunk(t, (i, j) => scene.load.image(groundKey(map, i, j), `assets/world/ground-${map}-${i}-${j}.png`));
      if (t.props.get('seco') !== true) scene.load.atlas(waterKey(map), `assets/world/agua-${map}.png`, `assets/world/agua-${map}.json`);
    };
    if (scene.cache.json.exists(mapKey(map))) pieces();
    else { scene.load.once(file, pieces); scene.load.json(mapKey(map), `assets/world/${map}.tmj`); }
    const { details, props } = texOf(map);
    if (!scene.textures.exists(details)) scene.load.image(details, `assets/world/details${b}.png`);
    if (!scene.textures.exists(props)) scene.load.atlas(props, `assets/world/props${b}.png`, `assets/world/props${b}.json`);
  }

  /** Devolve a memória dos outros mapas. */
  static forget(scene: Phaser.Scene, keep: string): void {
    const stay = texOf(keep);
    for (const k of scene.textures.getTextureKeys()) {
      const mine = k.startsWith(`world-ground-${keep}-`) || k === waterKey(keep) || k === stay.details || k === stay.props;
      if (/^world-(ground|water|details|props)/.test(k) && !mine) scene.textures.remove(k);
    }
    for (const k of scene.cache.json.getKeys()) if (k.startsWith('map-') && k !== mapKey(keep)) scene.cache.json.remove(k);
  }

  private readonly maps: Phaser.Tilemaps.Tilemap[] = [];
  private readonly ground: Phaser.GameObjects.Image[] = [];
  private readonly blocks = new Map<number, Prop[]>();
  private readonly shown = new Set<Prop>();
  private readonly ambience: Ambience;
  private readonly tex: ReturnType<typeof texOf>;
  private readonly view = new Phaser.Geom.Rectangle();
  private culledAt: { x: number; y: number; w: number } | null = null;
  private time = 0;

  constructor(private readonly scene: Phaser.Scene, tmj: unknown, private readonly mapId: string, kind: AmbienceKind) {
    const map = readTmj(tmj);
    this.tex = texOf(mapId);
    for (const k of [this.tex.details, this.tex.props, waterKey(mapId)]) if (scene.textures.exists(k)) crispTexture(scene, k);
    const first = (name: string) => map.tilesets.find((t) => t.name === name)?.firstgid ?? 1;
    eachChunk(map, (i, j) => {
      const k = groundKey(mapId, i, j);
      crispTexture(scene, k);
      const img = scene.add.image(i * CHUNK * ART_SCALE, j * CHUNK * ART_SCALE, k).setOrigin(0).setDepth(DEPTH.ground);
      // Um fio por baixo do pedaço seguinte, para a emenda nunca aparecer.
      this.ground.push(img.setDisplaySize(img.width * ART_SCALE + 1, img.height * ART_SCALE + 1));
    });
    this.addTiles(map.tileLayers.get('details'), map.cols, map.tile, this.tex.details, first('details'), DEPTH.details);

    const set = map.tilesets.find((t) => t.name === 'props');
    for (const o of map.objectLayers.get('props') ?? []) {
      const tile = o.gid === null ? undefined : set?.tiles.get((o.gid & GID_MASK) - set.firstgid);
      if (tile) this.addProp(o, tile.type, tile.props);
    }
    const effects = map.objectLayers.get('effects') ?? [];
    for (const o of effects) if (o.type === 'agua') this.addWater(o);
    this.ambience = new Ambience(scene, effects, kind);
  }

  private addTiles(data: readonly number[] | undefined, cols: number, size: number, key: string, firstgid: number, depth: number): void {
    if (!data) return;
    const rows: number[][] = [];
    for (let i = 0; i < data.length; i += cols) rows.push(data.slice(i, i + cols).map((g) => (g ? (g & GID_MASK) - firstgid : -1)));
    const map = this.scene.make.tilemap({ data: rows, tileWidth: size, tileHeight: size });
    const tiles = map.addTilesetImage(key, key, size, size, 0, 0);
    if (!tiles) return;
    const layer = map.createLayer(0, tiles, 0, 0)?.setScale(ART_SCALE).setDepth(depth);
    this.maps.push(map);
    data.forEach((g, i) => {
      const tile = g & GID_FLIP_X ? layer?.getTileAt(i % cols, Math.floor(i / cols)) : null;
      if (tile) tile.flipX = true;
    });
  }

  private addProp(o: TmjObject, kind: string, meta: ReadonlyMap<string, unknown>): void {
    const name = String(meta.get('nome') ?? ''), ax = Number(meta.get('ancoraX') ?? 0.5), ay = Number(meta.get('ancoraY') ?? 1), count = Number(meta.get('quadros') ?? 0);
    const left = o.x * ART_SCALE, bottom = o.y * ART_SCALE, w = o.width * ART_SCALE, h = o.height * ART_SCALE;
    const x = left + ax * w, y = bottom - (1 - ay) * h;
    const frames = count > 0 ? Array.from({ length: count }, (_, i) => `${name}_${i}`) : [];
    const parts = kind === 'arvore' ? [`${name}_tronco`, `${name}_copa`] : [frames[0] ?? name];
    const depth = kind === 'plano' ? DEPTH.flat : y;
    this.keep({
      kind, x, y, images: [], parts, tex: this.tex.props, ox: ax, oy: ay, depth, left, right: left + w, top: bottom - h, bottom,
      crown: kind === 'arvore' ? 1 : kind === 'casa' || name === 'boca_gruta' ? 0 : null, frames, frame: 0, alpha: 1, shown: false, seed: (x * 0.37 + y * 0.73) % 97,
    });
  }

  /** Um objeto grande entra em todas as quadras que toca. */
  private keep(p: Prop): void {
    for (let r = Math.floor(p.top / BLOCK); r <= Math.floor(p.bottom / BLOCK); r++)
      for (let q = Math.floor(p.left / BLOCK); q <= Math.floor(p.right / BLOCK); q++) {
        const k = blockKey(q, r), list = this.blocks.get(k);
        if (list) list.push(p); else this.blocks.set(k, [p]);
      }
  }

  private show(p: Prop): void {
    p.shown = true;
    this.shown.add(p);
    if (p.images.length) { for (const img of p.images) img.addToDisplayList(); return; }
    p.images = p.parts.map((frame, i) => this.scene.add.image(p.x, p.y, p.tex, frame).setOrigin(p.ox, p.oy).setScale(ART_SCALE).setDepth(p.depth + i * 0.01));
  }

  /** Fora da câmera o objeto sai da lista de desenho: não custa ordenação nem varredura. */
  private hide(p: Prop): void {
    p.shown = false;
    this.shown.delete(p);
    for (const img of p.images) img.removeFromDisplayList();
  }

  private addWater(o: TmjObject): void {
    const frames = Array.from({ length: Number(o.props.get('quadros') ?? 0) }, (_, i) => `${o.name}_${i}`);
    if (!frames[0]) return;
    const x = o.x * ART_SCALE, y = o.y * ART_SCALE, w = o.width * ART_SCALE, h = o.height * ART_SCALE;
    this.keep({ kind: 'agua', x, y, images: [], parts: [frames[0]], tex: waterKey(this.mapId), ox: 0, oy: 0, depth: DEPTH.water, left: x, right: x + w, top: y, bottom: y + h, crown: null, frames, frame: 0, alpha: 1, shown: false, seed: 0 });
  }

  /** Rajadas que atravessam o mapa, de -1 a 1. */
  private readonly wind = (x: number, y: number): number => {
    const t = this.time * 0.001;
    return 0.62 * Math.sin(t * 1.15 - x * 0.0042 - y * 0.0017) + 0.38 * Math.sin(t * 2.3 - x * 0.0093 + y * 0.004);
  };

  update(timeMs: number, dtMs: number, playerX: number, playerY: number): void {
    this.time = timeMs;
    const c = this.scene.cameras.main, w = c.width / c.zoom, h = c.height / c.zoom;
    this.view.setTo(c.scrollX + c.width / 2 - w / 2, c.scrollY + c.height / 2 - h / 2, w, h);
    this.cull();
    const ease = 1 - Math.exp(-dtMs / 140);
    for (const p of this.shown) this.animate(p, timeMs, ease, playerX, playerY);
    this.ambience.update(timeMs, dtMs, this.view, this.wind);
  }

  private cull(): void {
    const v = this.view, last = this.culledAt;
    if (last && Math.abs(last.x - v.x) < CULL_MARGIN / 2 && Math.abs(last.y - v.y) < CULL_MARGIN / 2 && last.w === v.width) return;
    this.culledAt = { x: v.x, y: v.y, w: v.width };
    const l = v.x - CULL_MARGIN, r = v.right + CULL_MARGIN, t = v.y - CULL_MARGIN, b = v.bottom + CULL_MARGIN;
    const inside = (p: Prop) => p.right > l && p.left < r && p.bottom > t && p.top < b;
    for (const p of this.shown) if (!inside(p)) this.hide(p);
    for (let row = Math.floor(t / BLOCK); row <= Math.floor(b / BLOCK); row++)
      for (let q = Math.floor(l / BLOCK); q <= Math.floor(r / BLOCK); q++)
        for (const p of this.blocks.get(blockKey(q, row)) ?? []) if (!p.shown && inside(p)) this.show(p);
  }

  private animate(p: Prop, t: number, ease: number, px: number, py: number): void {
    if (p.kind === 'capim') {
      const dx = p.x - px, near = Math.abs(dx) < 34 && Math.abs(p.y - py) < 22;
      // O mato abre passagem para o jogador.
      const lean = near ? (dx >= 0 ? 1 : -1) * 1.2 : this.wind(p.x, p.y) + 0.12 * Math.sin(t * 0.004 + p.seed);
      this.setFrame(p, Math.round(Phaser.Math.Clamp(lean * 0.5 + 0.5, 0, 1) * (p.frames.length - 1)));
    } else if (p.kind === 'fogo') this.setFrame(p, Math.floor(t * 0.001 * FIRE_FPS) % p.frames.length);
    else if (p.kind === 'agua') this.setFrame(p, Math.floor(t * 0.001 * WATER_FPS) % p.frames.length);

    const crown = p.crown === null ? undefined : p.images[p.crown];
    if (!crown) return;
    if (p.kind === 'arvore') crown.setRotation(this.wind(p.x, p.y) * 0.0065 + Math.sin(t * 0.0017 + p.seed) * 0.0018);
    const target = this.hides(p, px, py) ? FADED_ALPHA : 1;
    if (p.alpha === target) return;
    p.alpha += (target - p.alpha) * ease;
    if (Math.abs(p.alpha - target) < 0.01) p.alpha = target;
    crown.setAlpha(p.alpha);
  }

  private setFrame(p: Prop, i: number): void {
    const name = p.frames[i];
    if (i === p.frame || !name) return;
    p.frame = i;
    p.images[0]?.setFrame(name, false, false);
  }

  /** O jogador está atrás do objeto e o corpo dele cruza a copa? */
  private hides(p: Prop, px: number, py: number): boolean {
    if (py >= p.y || py - HERO_HEIGHT > p.y) return false;
    const w = p.right - p.left, h = p.bottom - p.top, tree = p.kind === 'arvore';
    const cx = (p.left + p.right) / 2, cy = p.top + h * (tree ? 0.4 : 0.5);
    const rx = w * 0.5 + 14, ry = h * (tree ? 0.42 : 0.5) + HERO_HEIGHT * 0.35;
    return ((px - cx) / rx) ** 2 + ((py - HERO_HEIGHT * 0.5 - cy) / ry) ** 2 < 1;
  }

  destroy(): void {
    this.ambience.destroy();
    for (const list of this.blocks.values()) for (const p of list) { for (const i of p.images) i.destroy(); p.images = []; }
    this.blocks.clear(); this.shown.clear();
    for (const g of this.ground) g.destroy();
    this.ground.length = 0;
    for (const m of this.maps) m.destroy();
    this.maps.length = 0;
  }
}
