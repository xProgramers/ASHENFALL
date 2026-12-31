import type { MapDef, Vec2 } from '../../shared/types';
import { clamp, dist } from '../../shared/math';
import type { CollisionWorld } from './collision';

/** Fina o bastante para as passagens estreitas do mapa. */
const CELL = 16;
/** Destinos no mesmo bloco dividem o campo; de perto, vale a linha reta até o alvo exato. */
const TARGET_BLOCK = 64;
const STRAIGHT = 10, DIAGONAL = 14;
const UNREACHED = 1e9;
/** Campos guardados: um por destino. O do jogador muda sempre; os das áreas de inimigos, nunca. */
const MAX_FIELDS = 8;
/** O campo cobre só a vizinhança do destino, em células: mais do que a distância a que alguém persegue ou volta para casa. */
const REACH = 140;
const FREE = 1, BLOCKED = 2;

interface Field {
  x: number; y: number; w: number; h: number; cost: Int32Array;
  /** Onde a onda parou: ela só avança até quem pergunta, e continua dali na próxima vez. */
  wave: number; pending: number; buckets: number[][]; radius: number;
}

/** Encontra caminho em volta de obstáculos (a ponte do riacho, por exemplo) com um campo de distâncias por destino. */
export class Navigator {
  private readonly cols: number;
  private readonly rows: number;
  private readonly walkable = new Map<number, Uint8Array>();
  private readonly fields = new Map<string, Field>();

  constructor(map: MapDef, private readonly collision: CollisionWorld) {
    this.cols = Math.ceil(map.width / CELL);
    this.rows = Math.ceil(map.height / CELL);
  }

  /** Dá para ir em linha reta, sem encostar em nada? */
  clear(a: Vec2, b: Vec2, radius: number): boolean {
    const n = Math.ceil(dist(a, b) / (radius * 0.8));
    for (let i = 1; i < n; i++) if (this.collision.overlaps({ x: a.x + ((b.x - a.x) * i) / n, y: a.y + ((b.y - a.y) * i) / n }, radius)) return false;
    return true;
  }

  /** Próximo ponto em direção ao destino: o próprio destino, uma curva do caminho, ou null se não há como chegar. */
  next(from: Vec2, target: Vec2, radius: number): Vec2 | null {
    if (this.clear(from, target, radius)) return target;
    const field = this.field(target, radius);
    this.reach(field, from);
    let cell = this.nearest(from, field);
    if (cell < 0) return null;
    let best: Vec2 = this.center(cell);
    // Segue o campo e fica com o ponto mais adiante que ainda se alcança em linha reta.
    for (let i = 0; i < 24; i++) {
      const down = this.descend(cell, field);
      if (down === cell) break;
      cell = down;
      const c = this.center(cell);
      if (!this.clear(from, c, radius)) break;
      best = c;
    }
    return best;
  }

  private center(cell: number): Vec2 { return { x: ((cell % this.cols) + 0.5) * CELL, y: (Math.floor(cell / this.cols) + 0.5) * CELL }; }
  private cellOf(p: Vec2): number {
    return clamp(Math.floor(p.y / CELL), 0, this.rows - 1) * this.cols + clamp(Math.floor(p.x / CELL), 0, this.cols - 1);
  }

  private around(cell: number, reach: number, fn: (cell: number) => void): void {
    const cx = cell % this.cols, cy = Math.floor(cell / this.cols);
    for (let y = Math.max(0, cy - reach); y <= Math.min(this.rows - 1, cy + reach); y++)
      for (let x = Math.max(0, cx - reach); x <= Math.min(this.cols - 1, cx + reach); x++) fn(y * this.cols + x);
  }

  private nearest(p: Vec2, field: Field): number {
    let best = -1, bestD = Infinity;
    this.around(this.cellOf(p), 3, (c) => {
      if (this.cost(field, c) >= UNREACHED) return;
      const d = dist(p, this.center(c));
      if (d < bestD) { bestD = d; best = c; }
    });
    return best;
  }

  private descend(cell: number, field: Field): number {
    let best = cell;
    this.around(cell, 1, (c) => { if (this.cost(field, c) < this.cost(field, best) && this.open(cell, c, field)) best = c; });
    return best;
  }

  /** Na diagonal, os dois lados precisam estar livres para não cortar quina. */
  private open(a: number, b: number, field: Field): boolean {
    const ax = a % this.cols, bx = b % this.cols, ay = a - ax, by = b - bx;
    return ax === bx || ay === by || (this.cost(field, ay + bx) < UNREACHED && this.cost(field, by + ax) < UNREACHED);
  }

  private cost(f: Field, cell: number): number {
    const x = (cell % this.cols) - f.x, y = Math.floor(cell / this.cols) - f.y;
    return x < 0 || y < 0 || x >= f.w || y >= f.h ? UNREACHED : f.cost[y * f.w + x] as number;
  }

  /** Cada célula é testada uma vez, na primeira vez em que alguém passa por perto. */
  private free(cell: number, radius: number): boolean {
    let g = this.walkable.get(radius);
    if (!g) this.walkable.set(radius, g = new Uint8Array(this.cols * this.rows));
    return (g[cell] ||= this.collision.overlaps(this.center(cell), radius) ? BLOCKED : FREE) === FREE;
  }

  private field(target: Vec2, radius: number): Field {
    const start = this.cellOf(target), key = `${radius}:${Math.floor(target.x / TARGET_BLOCK)}:${Math.floor(target.y / TARGET_BLOCK)}`;
    const known = this.fields.get(key);
    if (known) { this.fields.delete(key); this.fields.set(key, known); return known; }
    const cx = start % this.cols, cy = Math.floor(start / this.cols), x = Math.max(0, cx - REACH), y = Math.max(0, cy - REACH);
    const w = Math.min(this.cols, cx + REACH + 1) - x, h = Math.min(this.rows, cy + REACH + 1) - y;
    // Fila por faixas de custo: os passos custam 10 ou 14, então 15 faixas em roda bastam.
    const f: Field = { x, y, w, h, cost: new Int32Array(w * h).fill(UNREACHED), wave: 0, pending: 0, buckets: Array.from({ length: DIAGONAL + 1 }, () => []), radius };
    this.around(start, this.free(start, radius) ? 0 : 3, (c) => {
      if (this.free(c, radius)) this.push(f, (Math.floor(c / this.cols) - y) * w + (c % this.cols) - x, 0);
    });
    this.fields.set(key, f);
    if (this.fields.size > MAX_FIELDS) this.fields.delete(this.fields.keys().next().value as string);
    return f;
  }

  private push(f: Field, c: number, v: number): void { f.cost[c] = v; (f.buckets[v % f.buckets.length] as number[]).push(c); f.pending++; }

  /** Espalha a onda até o lugar de quem pergunta, com folga para as células em volta dele. */
  private reach(f: Field, from: Vec2): void {
    const { w, h, cost, buckets } = f, near: number[] = [];
    this.around(this.cellOf(from), 2, (c) => {
      const lx = (c % this.cols) - f.x, ly = Math.floor(c / this.cols) - f.y;
      if (lx >= 0 && ly >= 0 && lx < w && ly < h && this.free(c, f.radius)) near.push(ly * w + lx);
    });
    if (!near.length) return;
    const free = (lx: number, ly: number) => lx >= 0 && ly >= 0 && lx < w && ly < h && this.free((ly + f.y) * this.cols + lx + f.x, f.radius);
    let stop = Infinity;
    for (; f.pending > 0 && f.wave <= stop; f.wave++) {
      if (stop === Infinity) { const low = Math.min(...near.map((c) => cost[c] as number)); if (low < UNREACHED) stop = Math.max(low, f.wave) + DIAGONAL * 6; }
      const v = f.wave, bucket = buckets[v % buckets.length] as number[];
      while (bucket.length) {
        const c = bucket.pop() as number;
        f.pending--;
        if (cost[c] !== v) continue;
        const lx = c % w, ly = (c - lx) / w;
        for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) {
          const diagonal = dx !== 0 && dy !== 0, to = v + (diagonal ? DIAGONAL : STRAIGHT);
          if (!free(lx + dx, ly + dy) || to >= (cost[c + dy * w + dx] as number)) continue;
          if (diagonal && (!free(lx + dx, ly) || !free(lx, ly + dy))) continue;
          this.push(f, c + dy * w + dx, to);
        }
      }
    }
  }
}
