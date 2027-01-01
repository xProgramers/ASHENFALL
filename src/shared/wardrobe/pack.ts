import type { Drawn } from './compose';

/** Lugar na folha (x, y, w, h) e no quadro (dx, dy). */
export interface Cut { x: number; y: number; w: number; h: number; dx: number; dy: number }
export interface Atlas { width: number; height: number; rgba: Uint8ClampedArray<ArrayBuffer>; frames: Record<string, Cut> }

export const MAX_SIDE = 4096;
/** Um pixel vazio entre vizinhos, para um não vazar no outro ao ampliar. */
const GAP = 1;

/** Prateleiras: do mais alto para o mais baixo, enchendo cada fileira. */
function shelves(list: readonly Drawn[], width: number): { at: [number, number][]; height: number } {
  const at: [number, number][] = [];
  let x = 0, y = 0, tall = 0;
  for (const d of list) {
    if (x + d.w > width) { x = 0; y += tall + GAP; tall = 0; }
    at.push([x, y]); x += d.w + GAP; tall = Math.max(tall, d.h);
  }
  return { at, height: y + tall };
}

const same = (a: Uint32Array, b: Uint32Array) => a.every((v, i) => v === b[i]);

/** Junta os quadros numa folha só. Desenhos iguais dividem o lugar; quadro vazio fica sem nome. */
export function packAtlas(names: readonly string[], drawn: readonly (Drawn | null)[]): Atlas {
  const byHash = new Map<number, Drawn[]>(), first = new Map<Drawn, Drawn>();
  for (const d of drawn) {
    if (!d || first.has(d)) continue;
    let hash = d.w * 97 + d.h;
    for (let i = 0; i < d.rgba.length; i++) hash = Math.imul(hash ^ (d.rgba[i] as number), 0x01000193);
    const list = byHash.get(hash), twin = list?.find((o) => o.w === d.w && o.h === d.h && same(o.rgba, d.rgba));
    first.set(d, twin ?? d);
    if (!twin) { if (list) list.push(d); else byHash.set(hash, [d]); }
  }
  const unique = [...byHash.values()].flat().sort((a, b) => b.h - a.h || b.w - a.w);
  let width = 128, fit = shelves(unique, width);
  while (fit.height > width && width < MAX_SIDE) fit = shelves(unique, (width *= 2));
  if (fit.height > MAX_SIDE) throw new Error('folha composta grande demais');
  const height = Math.max(1, fit.height), px = new Uint32Array(width * height), place = new Map<Drawn, [number, number]>();
  for (const [i, d] of unique.entries()) {
    const at = fit.at[i] as [number, number];
    place.set(d, at);
    for (let y = 0; y < d.h; y++) px.set(d.rgba.subarray(y * d.w, (y + 1) * d.w), (at[1] + y) * width + at[0]);
  }
  const frames: Atlas['frames'] = {};
  for (const [i, d] of drawn.entries()) {
    if (!d) continue;
    const [x, y] = place.get(first.get(d) as Drawn) as [number, number];
    frames[names[i] as string] = { x, y, w: d.w, h: d.h, dx: d.x, dy: d.y };
  }
  return { width, height, rgba: new Uint8ClampedArray(px.buffer), frames };
}
