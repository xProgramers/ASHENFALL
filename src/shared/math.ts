import { DIRS, type Dir8, type Vec2 } from './types';

export const clamp = (v: number, lo: number, hi: number) => Math.min(hi, Math.max(lo, v));
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
export const dist = (a: Vec2, b: Vec2) => Math.sqrt((a.x - b.x) ** 2 + (a.y - b.y) ** 2);
export const angleTo = (a: Vec2, b: Vec2) => Math.atan2(b.y - a.y, b.x - a.x);

/** Menor diferença entre dois ângulos, em (-π, π]. */
export function angleDiff(a: number, b: number): number {
  const d = (((b - a) % (2 * Math.PI)) + 2 * Math.PI) % (2 * Math.PI);
  return d > Math.PI ? d - 2 * Math.PI : d;
}

/** Ângulo de tela (x para a direita, y para baixo) → uma das 8 direções. */
export function angleToDir(angle: number): Dir8 {
  const i = Math.round((angle - Math.PI / 2) / (Math.PI / 4));
  return DIRS[((i % 8) + 8) % 8] as Dir8;
}

/** O chão é visto de lado: círculos no chão aparecem achatados, e a área que atinge acompanha o desenho. */
export const GROUND_FLAT = 0.72;
export const groundDist = (a: { x: number; y: number }, b: { x: number; y: number }): number => Math.hypot(a.x - b.x, (a.y - b.y) / GROUND_FLAT);
