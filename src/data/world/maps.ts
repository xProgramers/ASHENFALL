/** Mapas do jogo, na ordem do caminho. Cada um é um arquivo `assets/world/<id>.tmj`. */
export const MAPS = {
  'greenfall-01': { name: 'Vale de Greenfall', levels: [1, 8] },
  'greenfall-02': { name: 'Campos e Mata do Norte', levels: [7, 14] },
  'greenfall-03': { name: 'Gruta da Nascente', levels: [10, 16] },
  'greenfall-04': { name: 'Forte da Ordem da Brasa', levels: [14, 20] },
} as const satisfies Record<string, { name: string; levels: readonly [number, number] }>;
export type MapId = keyof typeof MAPS;
export const FIRST_MAP: MapId = 'greenfall-01';
export const isMap = (id: string): id is MapId => Object.hasOwn(MAPS, id);
