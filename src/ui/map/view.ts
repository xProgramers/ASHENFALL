/* Contas do mapa: aproximação, posição da vista, lugar dos sinais, dos nomes e do balão. Sem React nem DOM. */

export interface Size { w: number; h: number }
export interface Point { x: number; y: number }
export interface Box { x: number; y: number; w: number; h: number }
/** O que está no meio da vista (de 0 a 1 no mapa) e a aproximação: em 1, o mapa inteiro cabe na vista. */
export interface Camera extends Point { zoom: number }

export const ZOOM = { min: 1, max: 6, step: 1.25, /** O mapa abre inteiro e parado: quem muda de lugar é o sinal do jogador. */ open: 1, /** A partir daqui, todos os nomes aparecem. */ names: 2.4 } as const;
/** Cenário em volta do mapa (`volta-<mapa>.png`): pontos da miniatura a mais de cada lado, e a largura dela. Iguais a tools/world/volta.py. */
export const VOLTA = { x: 700, y: 330, mini: 1200 } as const;
/** O cursor pode andar isto, em px, e ainda contar como clique. */
export const CLICK_SLACK = 4;
/** Quanto uma seta do teclado anda, em px. */
export const PAN_STEP = 80;

const clamp = (v: number, lo: number, hi: number) => Math.min(hi, Math.max(lo, v));

/** Tamanho do mapa na tela. `ratio` é largura dividida por altura. */
export function worldSize(view: Size, ratio: number, zoom: number): Size {
  const w = Math.min(view.w, view.h * ratio) * zoom;
  return { w: Math.round(w), h: Math.round(w / ratio) };
}

/** Puxa a vista de volta quando ela passaria da beira do mapa. O lado em que o mapa sobra espaço fica centrado. */
export function clampCamera(c: Camera, view: Size, ratio: number): Camera {
  const zoom = clamp(c.zoom, ZOOM.min, ZOOM.max), size = worldSize(view, ratio, zoom);
  const axis = (v: number, seen: number, all: number) => { const half = Math.min(0.5, seen / all / 2); return clamp(v, half, 1 - half); };
  return { zoom, x: axis(c.x, view.w, size.w), y: axis(c.y, view.h, size.h) };
}

/** Canto do mapa em relação ao canto da vista, em px inteiros para o texto não borrar. */
export function offsetOf(c: Camera, view: Size, ratio: number): Point {
  const size = worldSize(view, ratio, c.zoom);
  return { x: Math.round(view.w / 2 - c.x * size.w) + 0, y: Math.round(view.h / 2 - c.y * size.h) + 0 };
}

/** Ponto do mapa (0 a 1) que está embaixo de um ponto da vista. */
export function toMap(c: Camera, view: Size, ratio: number, p: Point): Point {
  const size = worldSize(view, ratio, c.zoom);
  return { x: clamp(c.x + (p.x - view.w / 2) / size.w, 0, 1), y: clamp(c.y + (p.y - view.h / 2) / size.h, 0, 1) };
}

/** Este ponto da vista está sobre o mapa, e não sobre o cenário em volta? */
export function onMap(c: Camera, view: Size, ratio: number, p: Point): boolean {
  const size = worldSize(view, ratio, c.zoom), o = offsetOf(c, view, ratio);
  return p.x >= o.x && p.y >= o.y && p.x <= o.x + size.w && p.y <= o.y + size.h;
}

/** Um passo de aproximação (`dir` 1 ou -1). O que está embaixo de `at` continua embaixo dele, até onde a beira deixa. */
export function zoomBy(c: Camera, view: Size, ratio: number, dir: 1 | -1, at: Point = { x: view.w / 2, y: view.h / 2 }): Camera {
  const zoom = clamp(dir > 0 ? c.zoom * ZOOM.step : c.zoom / ZOOM.step, ZOOM.min, ZOOM.max), under = toMap(c, view, ratio, at), size = worldSize(view, ratio, zoom);
  return clampCamera({ zoom, x: under.x - (at.x - view.w / 2) / size.w, y: under.y - (at.y - view.h / 2) / size.h }, view, ratio);
}

/** Anda com a vista, em px da tela: positivo mostra o que está à direita e embaixo. */
export function panBy(c: Camera, view: Size, ratio: number, dx: number, dy: number): Camera {
  const size = worldSize(view, ratio, c.zoom);
  return clampCamera({ zoom: c.zoom, x: c.x + dx / size.w, y: c.y + dy / size.h }, view, ratio);
}

/** Centro do desenho de um sinal, sempre inteiro dentro do mapa. Os fincados apontam o lugar com a ponta de baixo. */
export function seat(p: Point, size: Size, side: number, stuck: boolean): Point {
  const half = side / 2;
  return { x: Math.round(clamp(p.x * size.w, half, size.w - half)), y: Math.round(clamp(p.y * size.h - (stuck ? half : 0), half, size.h - half)) };
}

export interface Label { /** Centro do sinal. */ at: Point; /** Meio lado do sinal; 0 para nome de lugar, que não tem sinal. */ half: number; w: number; h: number; /** O maior fica quando dois se cobrem. */ rank: number }

const touches = (a: Box, b: Box) => a.x < b.x + b.w && b.x < a.x + a.w && a.y < b.y + b.h && b.y < a.y + a.h;
/** Quanto um nome de lugar sobe ou desce, em alturas, para não ficar atrás de um sinal. */
const NUDGES = [0, -0.7, 0.7, -1.4, 1.4, -2.1, 2.1];

/**
 * Lugar de cada nome, sem passar da beira do mapa. O de um sinal fica embaixo dele, ou em cima quando não cabe;
 * o de um lugar fica em cima do ponto e se afasta um pouco se houver sinal ali (`signs`).
 * Devolve null para o nome que cobriria um mais importante. Empate: fica o primeiro da lista.
 */
export function placeLabels(labels: readonly Label[], size: Size, signs: readonly Box[] = []): (Box | null)[] {
  const out: (Box | null)[] = labels.map(() => null), kept: Box[] = [];
  const order = labels.map((_, i) => i).sort((a, b) => (labels[b]?.rank ?? 0) - (labels[a]?.rank ?? 0) || a - b);
  for (const i of order) {
    const l = labels[i];
    if (!l) continue;
    const at = (y: number): Box => ({ w: l.w, h: l.h, x: Math.round(clamp(l.at.x - l.w / 2, 0, Math.max(0, size.w - l.w))), y: Math.round(clamp(y, 0, Math.max(0, size.h - l.h))) });
    const below = l.at.y + l.half;
    const spots = l.half ? [at(below + l.h <= size.h ? below : l.at.y - l.half - l.h)] : NUDGES.map((n) => at(l.at.y + (n - 0.5) * l.h));
    const free = spots.filter((b) => !kept.some((k) => touches(b, k)));
    const box = l.half ? free[0] : (free.find((b) => !signs.some((s) => touches(b, s))) ?? free[0]);
    if (!box) continue;
    kept.push(box);
    out[i] = box;
  }
  return out;
}

/** Canto de um balão ao lado de um ponto: à direita, ou à esquerda se faltar lugar, sempre dentro da vista. */
export function beside(at: Point, balloon: Size, view: Size, gap: number, margin = 8): Point {
  const right = at.x + gap, left = at.x - gap - balloon.w, fits = right + balloon.w <= view.w - margin || left < margin;
  const inside = (v: number, own: number, all: number) => Math.round(clamp(v, margin, Math.max(margin, all - own - margin)));
  return { x: inside(fits ? right : left, balloon.w, view.w), y: inside(at.y - balloon.h / 3, balloon.h, view.h) };
}

/** Trecho reto entre dois sinais, sem entrar no desenho de nenhum. Null quando estão encostados. */
export function lineBetween(a: Point, b: Point, fromA: number, fromB: number): { a: Point; b: Point } | null {
  const d = Math.hypot(b.x - a.x, b.y - a.y);
  if (d <= fromA + fromB) return null;
  const ux = (b.x - a.x) / d, uy = (b.y - a.y) / d;
  return { a: { x: a.x + ux * fromA, y: a.y + uy * fromA }, b: { x: b.x - ux * fromB, y: b.y - uy * fromB } };
}
