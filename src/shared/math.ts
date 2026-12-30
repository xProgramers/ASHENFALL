import { DIRS, type Dir8, type Vec2 } from './types';

export const clamp = (v: number, lo: number, hi: number) => Math.min(hi, Math.max(lo, v));
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
export const dist = (a: Vec2, b: Vec2) => Math.hypot(a.x - b.x, a.y - b.y);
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
