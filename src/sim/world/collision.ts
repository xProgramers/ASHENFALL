import type { MapDef, Obstacle, Vec2 } from '../../shared/types';
import { angleDiff, angleTo, clamp, dist } from '../../shared/math';

const CELL = 192;

/** Obstáculos estáticos em grade: cada consulta olha só as células vizinhas. */
export class CollisionWorld {
  private readonly cells = new Map<number, Obstacle[]>();
  private readonly cols: number;

  constructor(private readonly map: MapDef) {
    this.cols = Math.ceil(map.width / CELL) + 1;
    for (const o of map.obstacles) {
      const [x0, y0, x1, y1] = o.kind === 'circle'
        ? [o.x - o.r, o.y - o.r, o.x + o.r, o.y + o.r] : [o.x, o.y, o.x + o.w, o.y + o.h];
      this.eachCell(x0, y0, x1, y1, (k) => {
        const list = this.cells.get(k);
        if (list) list.push(o); else this.cells.set(k, [o]);
      });
    }
  }

  /** Tira um obstáculo que foi quebrado. */
  remove(o: Obstacle): void { for (const [k, list] of this.cells) if (list.includes(o)) this.cells.set(k, list.filter((x) => x !== o)); }

  private eachCell(x0: number, y0: number, x1: number, y1: number, fn: (key: number) => void): void {
    const maxC = this.cols - 1, maxR = Math.ceil(this.map.height / CELL);
    const c = (v: number, m: number) => clamp(Math.floor(v / CELL), 0, m);
    for (let r = c(y0, maxR); r <= c(y1, maxR); r++)
      for (let q = c(x0, maxC); q <= c(x1, maxC); q++) fn(r * this.cols + q);
  }

  private near(x0: number, y0: number, x1: number, y1: number): Set<Obstacle> {
    const out = new Set<Obstacle>();
    this.eachCell(x0, y0, x1, y1, (k) => { for (const o of this.cells.get(k) ?? []) out.add(o); });
    return out;
  }

  /** Empurra o círculo para fora do que ele tocar; o que sobra é o deslizar ao longo da parede. */
  resolve(p: Vec2, r: number): Vec2 {
    let { x, y } = p;
    for (let pass = 0; pass < 3; pass++) {
      let moved = false;
      for (const o of this.near(x - r, y - r, x + r, y + r)) {
        const out = pushOut(x, y, r, o);
        if (out) { x = out.x; y = out.y; moved = true; }
      }
      if (!moved) break;
    }
    return { x: clamp(x, r, this.map.width - r), y: clamp(y, r, this.map.height - r) };
  }

  /** Move em passos menores que o raio, para nunca atravessar nada. */
  move(p: Vec2, dx: number, dy: number, r: number): Vec2 {
    const steps = Math.max(1, Math.ceil(Math.hypot(dx, dy) / (r * 0.5)));
    let q = p;
    for (let i = 0; i < steps; i++) q = this.resolve({ x: q.x + dx / steps, y: q.y + dy / steps }, r);
    return q;
  }

  overlaps(p: Vec2, r: number): boolean {
    if (p.x < r || p.y < r || p.x > this.map.width - r || p.y > this.map.height - r) return true;
    for (const o of this.near(p.x - r, p.y - r, p.x + r, p.y + r)) if (pushOut(p.x, p.y, r, o)) return true;
    return false;
  }

  /** Primeiro ponto do trajeto (0..1) em que um projétil de raio r bate; null se livre. */
  sweep(a: Vec2, b: Vec2, r: number, sight = false): number | null {
    let best: number | null = null;
    for (const o of this.near(Math.min(a.x, b.x) - r, Math.min(a.y, b.y) - r, Math.max(a.x, b.x) + r, Math.max(a.y, b.y) + r)) {
      if (!(sight ? o.blocksSight ?? o.blocksProjectiles : o.blocksProjectiles)) continue;
      const t = o.kind === 'circle' ? segmentCircle(a, b, o, o.r + r)
        : segmentRect(a, b, o.x - r, o.y - r, o.x + o.w + r, o.y + o.h + r);
      if (t !== null && (best === null || t < best)) best = t;
    }
    return best;
  }

  lineOfSight(a: Vec2, b: Vec2): boolean { return this.sweep(a, b, 2, true) === null; }

  /** Ponto de contato do objeto sólido mais próximo dentro de um golpe; null se nada foi tocado. */
  struck(p: Vec2, angle: number, reach: number, halfAngle: number): Vec2 | null {
    let best: Vec2 | null = null, bestD = reach;
    for (const o of this.near(p.x - reach, p.y - reach, p.x + reach, p.y + reach)) {
      if (!o.blocksProjectiles) continue;
      let at: Vec2;
      if (o.kind === 'circle') {
        const d = Math.hypot(p.x - o.x, p.y - o.y) || 1;
        at = { x: o.x + ((p.x - o.x) / d) * o.r, y: o.y + ((p.y - o.y) / d) * o.r };
      } else at = { x: clamp(p.x, o.x, o.x + o.w), y: clamp(p.y, o.y, o.y + o.h) };
      const d = dist(p, at);
      if (d < bestD && Math.abs(angleDiff(angle, angleTo(p, at))) <= halfAngle) { best = at; bestD = d; }
    }
    return best;
  }
}

function pushOut(x: number, y: number, r: number, o: Obstacle): Vec2 | null {
  const EPS = 0.001;
  if (o.kind === 'circle') {
    const dx = x - o.x, dy = y - o.y, d = Math.hypot(dx, dy), min = o.r + r;
    if (d >= min - EPS) return null;
    return d < EPS ? { x: x + min, y } : { x: o.x + (dx / d) * min, y: o.y + (dy / d) * min };
  }
  const cx = clamp(x, o.x, o.x + o.w), cy = clamp(y, o.y, o.y + o.h);
  const dx = x - cx, dy = y - cy, d = Math.hypot(dx, dy);
  if (d >= r - EPS) return null;
  if (d > EPS) return { x: cx + (dx / d) * r, y: cy + (dy / d) * r };
  // Centro dentro do retângulo: sai pelo lado mais próximo.
  const l = x - o.x, rt = o.x + o.w - x, t = y - o.y, b = o.y + o.h - y, m = Math.min(l, rt, t, b);
  if (m === l) return { x: o.x - r, y };
  if (m === rt) return { x: o.x + o.w + r, y };
  return m === t ? { x, y: o.y - r } : { x, y: o.y + o.h + r };
}

export function segmentCircle(a: Vec2, b: Vec2, c: Vec2, r: number): number | null {
  const dx = b.x - a.x, dy = b.y - a.y, fx = a.x - c.x, fy = a.y - c.y;
  const cc = fx * fx + fy * fy - r * r;
  if (cc <= 0) return 0;
  const aa = dx * dx + dy * dy;
  if (aa === 0) return null;
  const bb = 2 * (fx * dx + fy * dy), disc = bb * bb - 4 * aa * cc;
  if (disc < 0) return null;
  const t = (-bb - Math.sqrt(disc)) / (2 * aa);
  return t >= 0 && t <= 1 ? t : null;
}

function segmentRect(a: Vec2, b: Vec2, x0: number, y0: number, x1: number, y1: number): number | null {
  let t0 = 0, t1 = 1;
  for (const [p, d, lo, hi] of [[a.x, b.x - a.x, x0, x1], [a.y, b.y - a.y, y0, y1]] as const) {
    if (d === 0) { if (p < lo || p > hi) return null; continue; }
    const u = (lo - p) / d, v = (hi - p) / d;
    t0 = Math.max(t0, Math.min(u, v)); t1 = Math.min(t1, Math.max(u, v));
    if (t0 > t1) return null;
  }
  return t0;
}
