import type { RarityId, Vec2 } from '../../shared/types';

/*
 * O que há para achar fora da estrada, em unidades do mundo. Não fica no arquivo do mapa: o gerador do cenário não mexe aqui.
 * Um teste confere que cada ponto está livre e que se chega nele a pé (tests/sim/achados.test.ts).
 */
interface Find extends Vec2 { id: string; map: string }
/** Baú: abre uma vez por personagem. A peça sai no nível de quem abre, entre `level` e `level` + `CHEST.span`. */
export interface ChestDef extends Find { level: number; rarity: RarityId }
/** Barril ou caixote que se quebra com um golpe. */
export interface BarrelDef extends Find { look: 'barril' | 'caixote1' | 'caixote2' | 'saco' }
/** Objeto de missão: só aparece, e só responde à tecla G, enquanto a missão o pede. */
export interface SpotDef extends Find { name: string; /** O que a tecla G faz. */ verb: string; look: 'ferro' | 'filtro' | 'flechas' | 'comida' }

const G = 'greenfall-01';
const at = <T extends object>(map: string, prefix: string, list: readonly (readonly [number, number, T])[]) => list.map(([x, y, more], i) => ({ id: `${prefix}-${i + 1}`, map, x, y, ...more }));

export const CHESTS: readonly ChestDef[] = at<{ level: number; rarity: RarityId }>(G, 'bau', [
  [1008, 6768, { level: 2, rarity: 'common' }], // atrás das cercas da vila
  [3344, 7408, { level: 3, rarity: 'uncommon' }], // clareira ao sul, do outro lado do riacho
  [496, 3664, { level: 4, rarity: 'uncommon' }], // beira oeste, longe de tudo
  [3152, 5552, { level: 4, rarity: 'uncommon' }], // entre as pedras depois da ponte
  [5360, 4240, { level: 5, rarity: 'uncommon' }], // campo do meio, encostado na mata
  [816, 1168, { level: 7, rarity: 'uncommon' }], // ruína a oeste do Olho d'Água
  [2640, 336, { level: 7, rarity: 'uncommon' }], // canto norte, antes do riacho
  [7696, 7728, { level: 7, rarity: 'uncommon' }], // sul da lagoa
  [3312, 2576, { level: 6, rarity: 'rare' }], // fim das pegadas
  [9424, 3408, { level: 8, rarity: 'rare' }], // leste do arvoredo
  [10000, 6448, { level: 8, rarity: 'rare' }], // atrás do lamaçal
  [7952, 336, { level: 9, rarity: 'rare' }], // norte da colina
]);

export const BARRELS: readonly BarrelDef[] = at<{ look: BarrelDef['look'] }>(G, 'barril', [
  [3568, 4784, { look: 'barril' }], [3632, 4784, { look: 'caixote2' }], [4144, 4816, { look: 'barril' }],
  [3888, 6096, { look: 'caixote1' }], [3952, 6096, { look: 'barril' }],
  [6448, 4720, { look: 'barril' }], [6416, 4912, { look: 'caixote1' }], [7280, 4784, { look: 'barril' }], [6704, 5872, { look: 'saco' }],
  [5840, 6544, { look: 'barril' }], [6064, 6544, { look: 'saco' }], [6272, 6416, { look: 'barril' }],
  [6736, 1392, { look: 'caixote2' }], [6672, 1424, { look: 'barril' }], [7440, 1456, { look: 'barril' }],
  [7888, 3376, { look: 'barril' }], [8592, 1104, { look: 'caixote1' }], [8656, 1168, { look: 'barril' }], [9136, 1488, { look: 'barril' }],
  [1936, 2064, { look: 'saco' }], [1040, 2384, { look: 'barril' }],
]);

export const SPOTS: Record<string, SpotDef> = Object.fromEntries(([
  { id: 'ferro', map: G, x: 6832, y: 4720, name: 'Ferro de Bram', verb: 'Carregar o ferro', look: 'ferro' },
  { id: 'filtro', map: G, x: 1488, y: 2224, name: 'Filtro do moinho', verb: 'Montar o filtro', look: 'filtro' },
  { id: 'flechas', map: G, x: 7792, y: 3408, name: 'Flechas da torre', verb: 'Queimar as flechas', look: 'flechas' },
  { id: 'comida', map: G, x: 8976, y: 4240, name: 'Comida da torre', verb: 'Espalhar a comida', look: 'comida' },
] satisfies SpotDef[]).map((s) => [s.id, s]));

/** Rastro no chão, ponto a ponto. De um ponto se enxerga o seguinte. */
export const TRAILS: Record<string, { map: string; points: readonly Vec2[] }> = {
  capuz: {
    map: G, points: [
      { x: 1712, y: 3344 }, { x: 2032, y: 3344 }, { x: 2352, y: 3344 }, { x: 2512, y: 3056 }, { x: 2672, y: 2768 }, { x: 2832, y: 2480 }, { x: 2928, y: 2160 },
      { x: 2928, y: 1840 }, { x: 3248, y: 1744 }, { x: 3344, y: 1776 }, { x: 3312, y: 2096 }, { x: 3312, y: 2416 }],
  },
};
