import type { RarityId } from '../../shared/types';

/** O espetáculo de cada raridade ao cair. Comum não tem nenhum, para os outros valerem. */
export interface DropShow {
  /** Duração e altura do salto. */
  leapMs: number; leap: number;
  /** Facho de luz: largura e altura; e a poça de luz no chão. */
  beam: [width: number, height: number]; pool: number;
  /** Fagulhas ao tocar o chão, anéis de luz e brasas por segundo depois. */
  burst: number; rings: number; motes: number;
  /** Raios girando atrás da peça. */
  rays: number; shake: number;
}
export const DROP_SHOW: Record<RarityId, DropShow> = {
  common: { leapMs: 380, leap: 34, beam: [0, 0], pool: 0, burst: 0, rings: 0, motes: 0, rays: 0, shake: 0 },
  uncommon: { leapMs: 420, leap: 42, beam: [46, 140], pool: 100, burst: 14, rings: 1, motes: 0, rays: 0, shake: 0 },
  rare: { leapMs: 480, leap: 56, beam: [60, 230], pool: 126, burst: 26, rings: 2, motes: 4, rays: 84, shake: 0 },
  epic: { leapMs: 560, leap: 74, beam: [74, 320], pool: 150, burst: 34, rings: 2, motes: 6, rays: 110, shake: 0.25 },
  legendary: { leapMs: 680, leap: 96, beam: [100, 460], pool: 190, burst: 56, rings: 3, motes: 11, rays: 180, shake: 0.5 },
};
