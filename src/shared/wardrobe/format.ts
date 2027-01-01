/** Lado do quadro das folhas. */
export const FRAME = 96;

/** Folha `.ves` já aberta: cada quadro aponta para um desenho; cada desenho tem cor (índice) e profundidade por pixel. */
export interface Sheet {
  /** Quadro → desenho. */
  frames: Uint16Array;
  /** x, y, largura e altura de cada desenho no quadro; tudo zero = vazio. */
  boxes: Uint8Array;
  /** Onde cada desenho começa em `pixels` e `depths`. */
  starts: Uint32Array;
  /** 0 = transparente; i = cor i-1. */
  pixels: Uint8Array;
  /** 0 = vazio; maior = mais longe. */
  depths: Uint8Array;
  /** RGB, três bytes por cor. */
  palette: Uint8Array;
  /** 1 = cor sem vinco (traço do rosto, olhos). */
  flat: Uint8Array;
}

/** `indice.json`: a ordem dos quadros em toda folha. */
export interface SheetIndex { quadro: number; dirs: string[]; clipes: Record<string, number>; armas: Record<string, string[]> }

export async function inflate(data: Uint8Array<ArrayBuffer>): Promise<Uint8Array> {
  return new Uint8Array(await new Response(new Blob([data]).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer());
}

/** A profundidade vem pela metade e como erro de previsão (MED: olha a esquerda, acima e a diagonal das duas). Troca pelo valor, no lugar. */
function undoDepths(pixels: Uint8Array, depths: Uint8Array, start: number, w: number, h: number): void {
  for (let y = 0, p = start; y < h; y++) for (let x = 0; x < w; x++, p++) {
    if (!pixels[p]) { depths[p] = 0; continue; }
    const left = x ? (depths[p - 1] as number) : 0, up = y ? (depths[p - w] as number) : 0, diagonal = x && y ? (depths[p - w - 1] as number) : 0;
    const low = Math.min(left, up), high = Math.max(left, up);
    const guess = low > 0 ? (diagonal >= high ? low : diagonal <= low ? high : left + up - diagonal) : high;
    depths[p] = ((depths[p] as number) + guess) & 255;
  }
  for (let p = start; p < start + w * h; p++) depths[p] = (depths[p] as number) * 2;
}

/** Lê o conteúdo já descomprimido. Qualquer incoerência é erro: quem chama troca a folha pela de viajante. */
export function parseSheet(b: Uint8Array): Sheet {
  const u16 = (at: number) => (b[at] ?? 0) | ((b[at + 1] ?? 0) << 8);
  if (b.length < 8 || b[0] !== 2) throw new Error('folha de outra versão ou vazia');
  const finishes = b[1] ?? 0, colors = b[2] ?? 0, count = u16(4), designs = u16(6);
  let at = 8;
  const take = (n: number) => { if (at + n > b.length) throw new Error('folha cortada'); return b.slice(at, (at += n)); };
  const palette = take(finishes * colors * 3).slice(0, colors * 3), flat = take(colors);
  const frames = new Uint16Array(count);
  for (let i = 0; i < count; i++, at += 2) if ((frames[i] = u16(at)) >= designs) throw new Error('quadro sem desenho');
  const boxes = take(designs * 4), starts = new Uint32Array(designs);
  let total = 0;
  for (let d = 0; d < designs; d++) {
    const [x = 0, y = 0, w = 0, h = 0] = boxes.subarray(d * 4, d * 4 + 4);
    if (x + w > FRAME || y + h > FRAME) throw new Error('desenho fora do quadro');
    starts[d] = total; total += w * h;
  }
  const pixels = take(total), depths = take(total);
  if (at !== b.length) throw new Error('folha com sobra');
  for (const p of pixels) if (p > colors) throw new Error('cor fora da paleta');
  for (let d = 0; d < designs; d++) undoDepths(pixels, depths, starts[d] as number, boxes[d * 4 + 2] as number, boxes[d * 4 + 3] as number);
  return { frames, boxes, starts, pixels, depths, palette, flat };
}

export function parseIndex(raw: unknown): SheetIndex {
  const i = raw as Partial<SheetIndex> | null;
  if (i?.quadro !== FRAME || !Array.isArray(i.dirs) || !i.clipes || !i.armas) throw new Error('índice do vestuário inválido');
  return i as SheetIndex;
}

/** Nomes dos quadros de uma folha, na ordem em que ela os guarda. Com `weapon`, só os clipes dela. */
export function frameNames(index: SheetIndex, weapon?: string): string[] {
  const own = weapon === undefined ? null : new Set(index.armas[weapon] ?? []), names: string[] = [];
  for (const [clip, n] of Object.entries(index.clipes)) {
    if (own && !own.has(clip)) continue;
    for (const dir of index.dirs) for (let i = 0; i < n; i++) names.push(`${clip}/${dir}/${String(i).padStart(2, '0')}`);
  }
  return names;
}
