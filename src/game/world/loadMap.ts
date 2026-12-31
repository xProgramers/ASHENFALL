import type { Ambience, MapDef, Obstacle, SpawnArea, Vec2 } from '../../shared/types';
import { ART_SCALE, MapError, readTmj, type TmjObject } from './tmj';

const AMBIENCES: readonly Ambience[] = ['vale', 'mata', 'gruta', 'ruinas', 'pantano', 'brenha', 'cripta'];

/** Converte o mapa do Tiled (px de arte) para a definição usada pela simulação (unidades de mundo). */
export function parseMap(tmj: unknown): MapDef {
  const map = readTmj(tmj);
  const id = map.props.get('id'), name = map.props.get('nome');
  if (typeof id !== 'string' || !id) throw new MapError('falta a propriedade "id" do mapa.');
  if (typeof name !== 'string' || !name) throw new MapError('falta a propriedade "nome" do mapa.');
  const width = map.cols * map.tile * ART_SCALE, height = map.rows * map.tile * ART_SCALE;

  const layer = (layerName: string): readonly TmjObject[] => {
    const l = map.objectLayers.get(layerName);
    if (!l) throw new MapError(`falta a camada de objetos "${layerName}".`);
    return l;
  };
  const inside = (p: Vec2) => p.x >= 0 && p.y >= 0 && p.x <= width && p.y <= height;

  const obstacles = layer('collision').map(toObstacle);
  const spawnAreas = layer('spawns').map(toSpawnArea);
  const seen = new Set<string>();
  for (const s of spawnAreas) {
    if (seen.has(s.id)) throw new MapError(`há duas áreas de inimigos chamadas "${s.id}".`);
    seen.add(s.id);
    if (!inside(s)) throw new MapError(`a área de inimigos "${s.id}" está fora do mapa.`);
  }

  const starts = layer('player');
  const start = starts[0];
  if (!start || starts.length !== 1) throw new MapError(`a camada "player" precisa ter exatamente um ponto (tem ${starts.length}).`);
  const playerSpawn = { x: start.x * ART_SCALE, y: start.y * ART_SCALE };
  if (!inside(playerSpawn)) throw new MapError('o ponto inicial do jogador está fora do mapa.');
  if (obstacles.some((o) => contains(o, playerSpawn))) throw new MapError('o ponto inicial do jogador está dentro de um obstáculo.');

  const ambience = AMBIENCES.find((a) => a === map.props.get('ambiente'));
  if (!ambience) throw new MapError(`a propriedade "ambiente" precisa ser uma destas: ${AMBIENCES.join(', ')}.`);
  const at = (o: TmjObject) => ({ id: o.name, x: o.x * ART_SCALE, y: o.y * ART_SCALE });
  const num = (o: TmjObject, key: string) => {
    const v = o.props.get(key);
    if (typeof v !== 'number' || !Number.isFinite(v)) throw new MapError(`"${o.name}" precisa do número "${key}".`);
    return v;
  };
  const str = (o: TmjObject, key: string) => {
    const v = o.props.get(key);
    if (typeof v !== 'string' || !v) throw new MapError(`"${o.name}" precisa do texto "${key}".`);
    return v;
  };
  const npcs = layer('npcs').map((o) => ({ ...at(o), facing: (num(o, 'graus') * Math.PI) / 180 }));
  const documents = layer('documents').map(at);
  const portals = layer('portals').map((o) => ({
    ...at(o), w: o.width * ART_SCALE, h: o.height * ART_SCALE, to: str(o, 'mapa'), door: str(o, 'porta'), exit: { x: num(o, 'saidaX') * ART_SCALE, y: num(o, 'saidaY') * ART_SCALE },
  }));
  for (const p of portals) {
    if (!inside(p.exit) || obstacles.some((o) => contains(o, p.exit))) throw new MapError(`a saída da passagem "${p.id}" está fora do mapa ou dentro de um obstáculo.`);
    if (p.exit.x >= p.x && p.exit.x <= p.x + p.w && p.exit.y >= p.y && p.exit.y <= p.y + p.h) throw new MapError(`a saída da passagem "${p.id}" fica dentro dela mesma.`);
  }
  const places = layer('places').map((o) => ({ ...at(o), name: str(o, 'nome'), radius: num(o, 'radius') * ART_SCALE, ...(o.props.get('marco') === true ? { stone: true } : {}) }));
  return { id, name, width, height, playerSpawn, obstacles, spawnAreas, ambience, npcs, documents, portals, places };
}

function toObstacle(o: TmjObject): Obstacle {
  const at = `o obstáculo ${o.id}${o.name ? ` ("${o.name}")` : ''}`;
  const blocksProjectiles = o.props.get('blocksProjectiles');
  if (typeof blocksProjectiles !== 'boolean') throw new MapError(`${at} precisa da propriedade booleana "blocksProjectiles".`);
  const sight = o.props.get('blocksSight') ?? blocksProjectiles;
  if (typeof sight !== 'boolean') throw new MapError(`${at} tem "blocksSight" que não é booleano.`);
  if (o.width <= 0 || o.height <= 0) throw new MapError(`${at} precisa ter largura e altura maiores que zero.`);
  const x = o.x * ART_SCALE, y = o.y * ART_SCALE, w = o.width * ART_SCALE, h = o.height * ART_SCALE;
  if (!o.ellipse) return { kind: 'rect', x, y, w, h, blocksProjectiles, blocksSight: sight };
  if (Math.abs(w - h) > 1) throw new MapError(`${at} é uma elipse achatada; só círculos são aceitos.`);
  return { kind: 'circle', x: x + w / 2, y: y + h / 2, r: w / 2, blocksProjectiles, blocksSight: sight };
}

function toSpawnArea(o: TmjObject): SpawnArea {
  if (!o.name) throw new MapError(`a área de inimigos ${o.id} está sem nome.`);
  const enemyId = o.props.get('enemyId');
  if (typeof enemyId !== 'string' || !enemyId) throw new MapError(`a área "${o.name}" precisa da propriedade "enemyId".`);
  const positive = (key: string, integer: boolean): number => {
    const v = o.props.get(key);
    if (typeof v !== 'number' || !Number.isFinite(v) || v <= 0 || (integer && !Number.isInteger(v))) {
      throw new MapError(`a área "${o.name}" precisa de "${key}" como número${integer ? ' inteiro' : ''} maior que zero.`);
    }
    return v;
  };
  let levels: SpawnArea['levels'];
  if (o.props.has('levelMin') || o.props.has('levelMax')) {
    levels = { min: positive('levelMin', true), max: positive('levelMax', true) };
    if (levels.max < levels.min) throw new MapError(`a área "${o.name}" tem "levelMax" menor que "levelMin".`);
  }
  return {
    ...(levels ? { levels } : {}), id: o.name, enemyId, x: o.x * ART_SCALE, y: o.y * ART_SCALE,
    radius: positive('radius', false) * ART_SCALE, maxAlive: positive('maxAlive', true), respawnMs: positive('respawnMs', false),
  };
}

function contains(o: Obstacle, p: Vec2): boolean {
  return o.kind === 'circle'
    ? (p.x - o.x) ** 2 + (p.y - o.y) ** 2 < o.r ** 2
    : p.x > o.x && p.x < o.x + o.w && p.y > o.y && p.y < o.y + o.h;
}
