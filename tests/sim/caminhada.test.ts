import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { createGameData } from '../../src/data';
import { MAPS } from '../../src/data/world/maps';
import { parseMap } from '../../src/game/world/loadMap';
import type { MapDef, Vec2 } from '../../src/shared/types';
import { NO_COMMAND } from '../../src/sim/types';
import { World } from '../../src/sim/world/World';

const CELL = 16, BODY = 20;

/** Lugares onde o corpo cabe, com 2 unidades de folga. */
function openCells(m: MapDef) {
  const cols = Math.floor(m.width / CELL), rows = Math.floor(m.height / CELL), open = new Uint8Array(cols * rows).fill(1);
  const clamp = (v: number, n: number) => Math.max(0, Math.min(n - 1, Math.floor(v / CELL)));
  for (let j = 0; j < rows; j++) for (let i = 0; i < cols; i++) if (i < 2 || j < 2 || i > cols - 3 || j > rows - 3) open[j * cols + i] = 0;
  for (const o of m.obstacles) {
    const [x0, y0, x1, y1] = o.kind === 'circle' ? [o.x - o.r, o.y - o.r, o.x + o.r, o.y + o.r] : [o.x, o.y, o.x + o.w, o.y + o.h];
    for (let j = clamp(y0 - BODY, rows); j <= clamp(y1 + BODY, rows); j++) for (let i = clamp(x0 - BODY, cols); i <= clamp(x1 + BODY, cols); i++) {
      const x = (i + 0.5) * CELL, y = (j + 0.5) * CELL;
      const d = o.kind === 'circle' ? Math.hypot(x - o.x, y - o.y) - o.r : Math.hypot(Math.max(0, o.x - x, x - o.x - o.w), Math.max(0, o.y - y, y - o.y - o.h));
      if (d < BODY) open[j * cols + i] = 0;
    }
  }
  return { cols, rows, open };
}

/** Distância em passos até o destino, a partir de qualquer célula. */
function field(g: ReturnType<typeof openCells>, to: Vec2): Int32Array {
  const { cols, open } = g, cost = new Int32Array(open.length).fill(-1), queue: number[] = [];
  const ci = Math.floor(to.x / CELL), cj = Math.floor(to.y / CELL);
  for (let r = 0; r < 40 && !queue.length; r++) for (let j = -r; j <= r; j++) for (let i = -r; i <= r; i++) { const c = (cj + j) * cols + ci + i; if (open[c] && cost[c] === -1) { cost[c] = 0; queue.push(c); } }
  for (let h = 0; h < queue.length; h++) {
    const c = queue[h] as number;
    for (const d of [1, -1, cols, -cols]) if (open[c + d] && cost[c + d] === -1) { cost[c + d] = (cost[c] as number) + 1; queue.push(c + d); }
  }
  return cost;
}

describe.each(Object.keys(MAPS))('a pé por %s', (id) => {
  it('visita todos os lugares, papéis e passagens sem enroscar em canto nenhum', () => {
    const map = parseMap(JSON.parse(readFileSync(`public/assets/world/${id}.tmj`, 'utf8')));
    // Sem inimigos: aqui só se testa o chão. As passagens são visitadas pela saída, para não trocar de mapa.
    const w = new World({ map: { ...map, spawnAreas: [], portals: [] }, data: createGameData(), seed: 1 });
    const g = openCells(map), p = w.player, stuck: string[] = [];
    // Só conta o chão ligado à chegada: o centro de um lugar pode cair dentro de um chafariz.
    field(g, map.playerSpawn).forEach((v, c) => { if (v < 0) g.open[c] = 0; });
    const goals = [...map.places, ...map.documents, ...map.npcs, ...map.portals.map((d) => ({ id: `porta ${d.id}`, ...d.exit }))].map(({ id, x, y }) => ({ id, x, y }));
    for (const goal of goals) {
      const cost = field(g, goal), at = () => Math.floor(p.pos.y / CELL) * g.cols + Math.floor(p.pos.x / CELL);
      let best = Infinity, since = 0;
      for (let step = 0; step < 6000; step++) {
        // Olha o melhor lugar em volta e anda para ele, como quem segura as teclas.
        const here = at();
        let to = here, low = (cost[here] ?? -1) >= 0 ? (cost[here] as number) : Infinity;
        for (let j = -3; j <= 3; j++) for (let i = -3; i <= 3; i++) { const c = here + j * g.cols + i, v = cost[c] ?? -1; if (v >= 0 && v < low && w.collision.lineOfSight(p.pos, { x: ((c % g.cols) + 0.5) * CELL, y: (Math.floor(c / g.cols) + 0.5) * CELL })) { low = v; to = c; } }
        if (low <= 2) break;
        const dx = ((to % g.cols) + 0.5) * CELL - p.pos.x, dy = (Math.floor(to / g.cols) + 0.5) * CELL - p.pos.y, l = Math.hypot(dx, dy) || 1;
        w.step({ ...NO_COMMAND, move: { x: dx / l, y: dy / l }, aim: { x: p.pos.x + dx, y: p.pos.y + dy } });
        if (low < best) { best = low; since = step; }
        if (step - since > 150) { stuck.push(`${goal.id}: parou em ${Math.round(p.pos.x)}, ${Math.round(p.pos.y)}`); p.pos = { x: goal.x, y: goal.y }; break; }
      }
    }
    expect(goals.length).toBeGreaterThan(5);
    expect(stuck).toEqual([]);
  }, 30_000);
});
