import { FRAME, type Sheet } from './format';

/** Um quadro pronto, cortado no retângulo mínimo. */
export interface Drawn { x: number; y: number; w: number; h: number; /** RGBA, um inteiro por pixel. */ rgba: Uint32Array; /** 0 = vazio. */ depth: Uint8Array }
export interface Cloth { sheet: Sheet; design: number }

/** Diferença de profundidade a partir da qual uma parte passa na frente de outra. */
const CREASE = 9;
const FAR = 10000;
/** Cor do traço e escurecimento do vinco: os mesmos de `tools/art/pixel.py`. */
const INK = [0.105, 0.065, 0.1] as const, DARK = [0.42, 0.36, 0.46] as const;
/** O quadro com uma volta vazia, para olhar os vizinhos sem testar a borda. */
const S = FRAME + 2;
const AROUND = [-S, S, -1, 1] as const;

/** Arredonda como o numpy: metade vai para o par. */
function rint(v: number): number {
  const f = Math.floor(v), d = v - f;
  return d < 0.5 || (d === 0.5 && f % 2 === 0) ? f : f + 1;
}
const byte = (v: number) => rint(Math.min(1, Math.max(0, v)) * 255);
const pack = (r: number, g: number, b: number) => ((255 << 24) | (byte(b) << 16) | (byte(g) << 8) | byte(r)) >>> 0;

/** Cores de uma folha, de 0 a 1: as 256 primeiras como são, as outras já vincadas. */
interface Inks { value: Float64Array; rgba: Uint32Array }
const inks = new WeakMap<Sheet, Inks>();
function inksOf(s: Sheet): Inks {
  let k = inks.get(s);
  if (k) return k;
  k = { value: new Float64Array(512 * 3), rgba: new Uint32Array(512) };
  for (let c = 0; c < s.flat.length; c++) for (const dark of [0, 256]) {
    const [r, g, b] = [0, 1, 2].map((ch) => {
      const v = (s.palette[c * 3 + ch] ?? 0) / 255;
      return dark ? v * (DARK[ch] ?? 0) + (INK[ch] ?? 0) * 0.35 : v;
    }) as [number, number, number];
    k.value.set([r, g, b], (dark + c) * 3); k.rgba[dark + c] = pack(r, g, b);
  }
  inks.set(s, k);
  return k;
}

/** Junta as folhas de um quadro: fica o pixel mais perto; depois vêm o vinco e o contorno. Guarda os rascunhos entre um quadro e outro. */
export class Easel {
  private readonly z = new Uint16Array(S * S).fill(FAR);
  /** Camada (×512), vinco (×256) e cor do pixel que ficou. */
  private readonly ink = new Uint16Array(S * S);
  private readonly under = new Uint16Array(S * S).fill(FAR);

  /** `behind`: o que já foi desenhado e cobre este (a arma some onde o corpo passa na frente). */
  draw(stack: readonly Cloth[], behind: readonly (Drawn | null)[] = []): Drawn | null {
    const { z, ink, under } = this;
    let x0 = FRAME, y0 = FRAME, x1 = 0, y1 = 0;
    for (let layer = 0; layer < stack.length; layer++) {
      const { sheet, design } = stack[layer] as Cloth;
      const at = design * 4, bx = sheet.boxes[at] as number, by = sheet.boxes[at + 1] as number, w = sheet.boxes[at + 2] as number, h = sheet.boxes[at + 3] as number;
      if (!w || !h) continue;
      let p = sheet.starts[design] as number;
      for (let y = by; y < by + h; y++) for (let x = bx, o = (y + 1) * S + bx + 1; x < bx + w; x++, o++, p++) {
        const d = sheet.depths[p] as number, c = sheet.pixels[p] as number;
        if (d && c && d < (z[o] as number)) { z[o] = d; ink[o] = layer * 512 + c - 1; }
      }
      x0 = Math.min(x0, bx); y0 = Math.min(y0, by); x1 = Math.max(x1, bx + w); y1 = Math.max(y1, by + h);
    }
    if (x1 <= x0) return null;
    const tables = stack.map((c) => inksOf(c.sheet)), flats = stack.map((c) => c.sheet.flat);
    for (let y = y0; y < y1; y++) for (let x = x0, o = (y + 1) * S + x0 + 1; x < x1; x++, o++) {
      const d = z[o] as number;
      if (d === FAR) continue;
      const near = Math.min(z[o - S] as number, z[o + S] as number, z[o - 1] as number, z[o + 1] as number), i = ink[o] as number;
      if (d - near > CREASE && !flats[i >> 9]?.[i & 255]) ink[o] = i + 256;
    }
    // O contorno fica um pixel para fora, sem sair do quadro.
    const fx = Math.max(0, x0 - 1), fy = Math.max(0, y0 - 1), w = Math.min(FRAME, x1 + 1) - fx, h = Math.min(FRAME, y1 + 1) - fy;
    const out: Drawn = { x: fx, y: fy, w, h, rgba: new Uint32Array(w * h), depth: new Uint8Array(w * h) };
    for (const b of behind) if (b) this.cover(b, true);
    for (let y = fy, q = 0; y < fy + h; y++) for (let x = fx, o = (y + 1) * S + fx + 1; x < fx + w; x++, o++, q++) {
      let d = z[o] as number, color = 0;
      if (d !== FAR) { const i = ink[o] as number; color = (tables[i >> 9] as Inks).rgba[i & 511] as number; }
      else {
        d = Math.min(z[o - S] as number, z[o + S] as number, z[o - 1] as number, z[o + 1] as number);
        if (d === FAR) continue;
        let r = 0, g = 0, b = 0, n = 0;
        // Cima, baixo, esquerda, direita: a ordem da soma é a do gerador.
        for (let k = 0; k < 4; k++) {
          const v = o + (AROUND[k] as number);
          if (z[v] === FAR) continue;
          const i = ink[v] as number, t = (tables[i >> 9] as Inks).value, c = (i & 511) * 3;
          r += t[c] as number; g += t[c + 1] as number; b += t[c + 2] as number; n++;
        }
        color = pack((r / n) * 0.16 + INK[0], (g / n) * 0.16 + INK[1], (b / n) * 0.16 + INK[2]);
      }
      if (color && d <= (under[o] as number) + 1) { out.rgba[q] = color; out.depth[q] = d; }
    }
    for (const b of behind) if (b) this.cover(b, false);
    for (let y = y0 + 1; y <= y1; y++) z.fill(FAR, y * S + x0 + 1, y * S + x1 + 1);
    return behind.length ? trim(out) : out;
  }

  private cover(b: Drawn, on: boolean): void {
    for (let y = 0, q = 0; y < b.h; y++) for (let x = 0, o = (b.y + y + 1) * S + b.x + 1; x < b.w; x++, o++, q++) {
      const d = b.depth[q] as number;
      if (!on) this.under[o] = FAR;
      else if (d && d < (this.under[o] as number)) this.under[o] = d;
    }
  }
}

/** Corta de novo depois do recorte: a mão pode ter coberto uma ponta inteira. */
function trim(d: Drawn): Drawn | null {
  let x0 = d.w, y0 = d.h, x1 = 0, y1 = 0;
  for (let y = 0, q = 0; y < d.h; y++) for (let x = 0; x < d.w; x++, q++) if (d.rgba[q]) { if (x < x0) x0 = x; if (x >= x1) x1 = x + 1; if (y < y0) y0 = y; y1 = y + 1; }
  if (x1 <= x0) return null;
  if (x1 - x0 === d.w && y1 - y0 === d.h) return d;
  const w = x1 - x0, h = y1 - y0, out: Drawn = { x: d.x + x0, y: d.y + y0, w, h, rgba: new Uint32Array(w * h), depth: new Uint8Array(w * h) };
  for (let y = 0; y < h; y++) { const from = (y + y0) * d.w + x0; out.rgba.set(d.rgba.subarray(from, from + w), y * w); out.depth.set(d.depth.subarray(from, from + w), y * w); }
  return out;
}
