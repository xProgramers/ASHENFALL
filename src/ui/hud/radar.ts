import type { MinimapZoom } from '../store';

/** Contas do minimapa, sem desenho. Posições na vista em pontos do canvas. */

/** Pontos de `--px` por ponto da imagem do mapa. */
export const ZOOMS = [0.2, 0.31, 0.5] as const;
export const stepZoom = (z: MinimapZoom, by: number): MinimapZoom => Math.min(2, Math.max(0, z + Math.sign(by))) as MinimapZoom;

/** Leva um ponto de fora da vista redonda até a beira dela, na direção em que ele está visto do jogador, que fica no centro. */
export function pinToEdge(from: { x: number; y: number }, to: { x: number; y: number }, radius: number): { x: number; y: number; stuck: boolean } {
  const dx = to.x - from.x, dy = to.y - from.y, far = Math.hypot(dx, dy);
  if (far <= radius) return { x: to.x, y: to.y, stuck: false };
  return { x: from.x + (dx / far) * radius, y: from.y + (dy / far) * radius, stuck: true };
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
