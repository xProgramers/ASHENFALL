import type { MinimapZoom } from '../store';

/** Contas do minimapa, sem desenho. Posições na vista em pontos do canvas. */

/** Pontos de `--px` por ponto da imagem do mapa. */
export const ZOOMS = [0.2, 0.31, 0.5] as const;
export const stepZoom = (z: MinimapZoom, by: number): MinimapZoom => Math.min(2, Math.max(0, z + Math.sign(by))) as MinimapZoom;

/** Onde começa a imagem num eixo, para o jogador ficar no meio. Na beira do mundo ela para e quem anda é a seta. */
export const viewOffset = (at: number, size: number, view: number): number =>
  size <= view ? (view - size) / 2 : Math.max(view - size, Math.min(0, view / 2 - at));

/** Leva um ponto de fora da vista até a borda, na direção em que ele está visto do jogador. */
export function pinToEdge(from: { x: number; y: number }, to: { x: number; y: number }, view: number, inset: number): { x: number; y: number; stuck: boolean } {
  const lo = inset, hi = view - inset, dx = to.x - from.x, dy = to.y - from.y;
  if (to.x >= lo && to.x <= hi && to.y >= lo && to.y <= hi) return { x: to.x, y: to.y, stuck: false };
  const fit = (a: number, d: number) => (d > 0 ? (hi - a) / d : d < 0 ? (lo - a) / d : 1);
  // Perto da beira do mundo o jogador pode estar além da margem: nunca anda para trás.
  const t = Math.max(0, Math.min(1, fit(from.x, dx), fit(from.y, dy))), keep = (v: number) => Math.min(hi, Math.max(lo, v));
  return { x: keep(from.x + dx * t), y: keep(from.y + dy * t), stuck: true };
}

/** Entre dois ângulos, pelo lado mais curto. */
export const turnTo = (a: number, b: number, t: number): number => a + Math.atan2(Math.sin(b - a), Math.cos(b - a)) * t;

const STEP = 32;
const passos = new Intl.NumberFormat('pt-BR', { maximumFractionDigits: 0 });
/** Um passo são 32 px do mundo. */
export function formatSteps(px: number): string {
  const n = Math.max(1, Math.round(px / STEP));
  return `${passos.format(n)} ${n === 1 ? 'passo' : 'passos'}`;
}
