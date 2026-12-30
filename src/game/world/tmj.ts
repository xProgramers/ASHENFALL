/** Leitura segura de arquivos do Tiled (.tmj). Sem Phaser: também roda nos testes. */

/** Os tiles têm 32 px de arte e são exibidos em 2×. */
export const ART_SCALE = 2;

export class MapError extends Error {
  constructor(message: string) { super(`Mapa inválido: ${message}`); this.name = 'MapError'; }
}

type Json = Record<string, unknown>;

export interface TmjObject {
  id: number; name: string; type: string;
  x: number; y: number; width: number; height: number;
  ellipse: boolean; gid: number | null;
  props: ReadonlyMap<string, unknown>;
}

export interface TmjTile { type: string; props: ReadonlyMap<string, unknown> }
export interface TmjTileset { name: string; firstgid: number; tiles: ReadonlyMap<number, TmjTile> }

export interface Tmj {
  cols: number; rows: number; tile: number;
  props: ReadonlyMap<string, unknown>;
  tileLayers: ReadonlyMap<string, readonly number[]>;
  objectLayers: ReadonlyMap<string, readonly TmjObject[]>;
  tilesets: readonly TmjTileset[];
}

const isObject = (v: unknown): v is Json => typeof v === 'object' && v !== null && !Array.isArray(v);
const text = (v: unknown): string => (typeof v === 'string' ? v : '');

function finite(v: unknown, what: string): number {
  if (typeof v !== 'number' || !Number.isFinite(v)) throw new MapError(`${what} deveria ser um número.`);
  return v;
}

function positiveInt(v: unknown, what: string): number {
  const n = finite(v, what);
  if (!Number.isInteger(n) || n <= 0) throw new MapError(`${what} deveria ser um inteiro maior que zero (veio ${n}).`);
  return n;
}

function readProps(v: unknown): Map<string, unknown> {
  const out = new Map<string, unknown>();
  if (Array.isArray(v)) for (const p of v as unknown[]) if (isObject(p) && typeof p.name === 'string') out.set(p.name, p.value);
  return out;
}

function readObject(v: unknown, layer: string): TmjObject {
  if (!isObject(v)) throw new MapError(`a camada "${layer}" tem um objeto ilegível.`);
  const id = typeof v.id === 'number' ? v.id : 0;
  const at = `objeto ${id} da camada "${layer}"`;
  return {
    id, name: text(v.name), type: text(v.type),
    x: finite(v.x, `x do ${at}`), y: finite(v.y, `y do ${at}`),
    width: v.width === undefined ? 0 : finite(v.width, `largura do ${at}`),
    height: v.height === undefined ? 0 : finite(v.height, `altura do ${at}`),
    ellipse: v.ellipse === true,
    gid: typeof v.gid === 'number' ? v.gid : null,
    props: readProps(v.properties),
  };
}

export function readTmj(raw: unknown): Tmj {
  if (!isObject(raw)) throw new MapError('o conteúdo não é um mapa do Tiled (.tmj).');
  if (raw.type !== 'map' || !Array.isArray(raw.layers)) throw new MapError('faltam o tipo "map" ou a lista de camadas.');
  if (raw.orientation !== 'orthogonal') throw new MapError('a orientação precisa ser ortogonal.');
  if (raw.infinite === true) throw new MapError('mapas infinitos não são aceitos; defina um tamanho fixo no Tiled.');
  const cols = positiveInt(raw.width, 'a largura do mapa'), rows = positiveInt(raw.height, 'a altura do mapa');
  const tile = positiveInt(raw.tilewidth, 'a largura do tile');
  if (raw.tileheight !== tile) throw new MapError('os tiles precisam ser quadrados.');

  const tileLayers = new Map<string, number[]>();
  const objectLayers = new Map<string, TmjObject[]>();
  for (const l of raw.layers as unknown[]) {
    if (!isObject(l)) throw new MapError('há uma camada ilegível.');
    const name = text(l.name);
    if (l.type === 'tilelayer') {
      if (!Array.isArray(l.data)) throw new MapError(`a camada "${name}" está comprimida; salve em CSV no Tiled.`);
      if (l.data.length !== cols * rows) throw new MapError(`a camada "${name}" tem ${l.data.length} tiles; o esperado é ${cols * rows}.`);
      tileLayers.set(name, (l.data as unknown[]).map((n) => finite(n, `um tile da camada "${name}"`)));
    } else if (l.type === 'objectgroup') {
      if (!Array.isArray(l.objects)) throw new MapError(`a camada "${name}" não tem lista de objetos.`);
      objectLayers.set(name, (l.objects as unknown[]).map((o) => readObject(o, name)));
    }
  }

  const tilesets = (Array.isArray(raw.tilesets) ? raw.tilesets as unknown[] : []).map((t): TmjTileset => {
    if (!isObject(t)) throw new MapError('há um conjunto de tiles ilegível.');
    const tiles = new Map<number, TmjTile>();
    if (Array.isArray(t.tiles)) {
      for (const k of t.tiles as unknown[]) if (isObject(k) && typeof k.id === 'number') tiles.set(k.id, { type: text(k.type), props: readProps(k.properties) });
    }
    return { name: text(t.name), firstgid: positiveInt(t.firstgid, 'o firstgid de um conjunto de tiles'), tiles };
  });
  return { cols, rows, tile, props: readProps(raw.properties), tileLayers, objectLayers, tilesets };
}
