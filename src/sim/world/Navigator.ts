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

/** Encontra caminho em volta de obstáculos (a ponte do riacho, por exemplo) com um campo de distâncias por destino. */
export class Navigator {
  private readonly cols: number;
  private readonly rows: number;
  private readonly walkable = new Map<number, Uint8Array>();
  private readonly fields = new Map<string, Int32Array>();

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

  private nearest(p: Vec2, field: Int32Array): number {
    let best = -1, bestD = Infinity;
    this.around(this.cellOf(p), 3, (c) => {
      if ((field[c] ?? UNREACHED) >= UNREACHED) return;
      const d = dist(p, this.center(c));
      if (d < bestD) { bestD = d; best = c; }
    });
    return best;
  }

  private descend(cell: number, field: Int32Array): number {
    let best = cell;
    this.around(cell, 1, (c) => { if ((field[c] ?? UNREACHED) < (field[best] ?? UNREACHED) && this.open(cell, c, field)) best = c; });
    return best;
  }

  /** Na diagonal, os dois lados precisam estar livres para não cortar quina. */
  private open(a: number, b: number, field: Int32Array): boolean {
    const ax = a % this.cols, bx = b % this.cols, ay = a - ax, by = b - bx;
    return ax === bx || ay === by || ((field[ay + bx] ?? UNREACHED) < UNREACHED && (field[by + ax] ?? UNREACHED) < UNREACHED);
  }

  private grid(radius: number): Uint8Array {
    let g = this.walkable.get(radius);
    if (!g) {
      g = new Uint8Array(this.cols * this.rows);
      for (let i = 0; i < g.length; i++) g[i] = this.collision.overlaps(this.center(i), radius) ? 0 : 1;
      this.walkable.set(radius, g);
    }
    return g;
  }

  private field(target: Vec2, radius: number): Int32Array {
    const start = this.cellOf(target), key = `${radius}:${Math.floor(target.x / TARGET_BLOCK)}:${Math.floor(target.y / TARGET_BLOCK)}`;
    const known = this.fields.get(key);
    if (known) { this.fields.delete(key); this.fields.set(key, known); return known; }
    const grid = this.grid(radius), cost = new Int32Array(grid.length).fill(UNREACHED);
    // Fila por faixas de custo: os passos custam 10 ou 14, então 15 faixas em roda bastam.
    const buckets: number[][] = Array.from({ length: DIAGONAL + 1 }, () => []);
    let pending = 0;
    const push = (c: number, v: number) => { cost[c] = v; (buckets[v % buckets.length] as number[]).push(c); pending++; };
    this.around(start, grid[start] ? 0 : 3, (c) => { if (grid[c]) push(c, 0); });
    for (let v = 0; pending > 0; v++) {
      const bucket = buckets[v % buckets.length] as number[];
      while (bucket.length) {
        const c = bucket.pop() as number;
        pending--;
        if (cost[c] !== v) continue;
        const cx = c % this.cols, cy = c - cx;
        this.around(c, 1, (n) => {
          if (n === c || !grid[n]) return;
          const nx = n % this.cols, ny = n - nx, diagonal = nx !== cx && ny !== cy;
          if (diagonal && (!grid[cy + nx] || !grid[ny + cx])) return;
          const to = v + (diagonal ? DIAGONAL : STRAIGHT);
          if (to < (cost[n] as number)) push(n, to);
        });
      }
    }
    this.fields.set(key, cost);
    if (this.fields.size > MAX_FIELDS) this.fields.delete(this.fields.keys().next().value as string);
    return cost;
  }
}
