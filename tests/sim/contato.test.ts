import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { parseMap } from '../../src/game/world/loadMap';
import type { Vec2 } from '../../src/shared/types';
import { Rig, arena } from './helpers';

const real = () => parseMap(JSON.parse(readFileSync('public/assets/world/greenfall-01.tmj', 'utf8')));
const territory = (x: number, y: number) => ({ id: 'a', enemyId: 'goblin', x, y, radius: 100, maxAlive: 0, respawnMs: 0 });
/** Goblin que não percebe o jogador sozinho: só o contato pode puxá-lo para a luta. */
function unaware(r: Rig, at: Vec2, home: Vec2 = at) {
  const def = r.world.data.enemies.goblin;
  if (!def) throw new Error('sem goblin');
  return r.world.spawnEnemy({ ...def, detectRange: 1 }, at, territory(home.x, home.y));
}
function shoot(r: Rig, aim: Vec2, ms = 1200) { r.step({ skillPressed: 1, aim }); r.run(ms, { aim }); }

describe('projétil contra inimigo fora de combate', () => {
  for (const [dx, dy] of [[300, 0], [-600, 0], [0, 300], [0, -300], [210, 210]] as const) {
    for (const height of [10, 30, 50, 70]) {
      it(`acerta mirando a ${height} px dos pés, alvo em (${dx}, ${dy})`, () => {
        const r = new Rig(), g = unaware(r, { x: 1000 + dx, y: 1000 + dy });
        // O jogo soma 32 ao cursor: mirar no peito é mirar nos pés.
        shoot(r, { x: 1000 + dx, y: 1000 + dy - height + 32 }, 1000);
        expect(r.count('hit')).toBe(1);
        expect(g.mode).toBe('chase');
      });
    }
  }
  it('não acerta quem está claramente fora da trajetória', () => {
    const r = new Rig();
    const near = unaware(r, { x: 1300, y: 1110 });
    unaware(r, { x: 1600, y: 1000 });
    shoot(r, { x: 1600, y: 1000 }, 1000);
    expect(r.count('hit')).toBe(1);
    expect(near.actor.hp).toBe(near.actor.maxHp);
  });
  it('ferido fora do território, persegue em vez de voltar e se curar', () => {
    const r = new Rig(), g = unaware(r, { x: 1650, y: 1000 }, { x: 2900, y: 1000 });
    shoot(r, { x: 2000, y: 1000 }, 3000);
    expect(g.mode).toBe('chase');
    expect(g.actor.hp).toBeLessThan(g.actor.maxHp);
    expect(Math.hypot(g.actor.pos.x - r.p.pos.x, g.actor.pos.y - r.p.pos.y)).toBeLessThan(500);
  });
  it('a espada também puxa para a luta quem não tinha percebido', () => {
    const r = new Rig(), g = unaware(r, { x: 1070, y: 1000 });
    r.step({ attackPressed: true });
    r.run(300);
    expect(g.actor.hp).toBeLessThan(g.actor.maxHp);
    expect(g.mode).toBe('chase');
  });
});

describe('contato com o cenário', () => {
  const barrel = { kind: 'circle', x: 1080, y: 1000, r: 16, blocksProjectiles: true, blocksSight: false } as const;
  it('o projétil para no barril, mas a visão passa', () => {
    const r = new Rig(arena([barrel]));
    unaware(r, { x: 1300, y: 1000 });
    shoot(r, { x: 2000, y: 1000 });
    expect(r.count('hit')).toBe(0);
    expect(r.events.some((e) => e.type === 'projectileEnd' && e.reason === 'wall')).toBe(true);
    expect(r.world.collision.lineOfSight(r.p.pos, { x: 1300, y: 1000 })).toBe(true);
  });
  it('a espada encosta no barril à frente, e não no de trás', () => {
    const r = new Rig(arena([barrel]));
    r.step({ attackPressed: true }); r.run(400);
    expect(r.count('propHit')).toBe(1);
    const back = new Rig(arena([{ ...barrel, x: 920 }]));
    back.step({ attackPressed: true }); back.run(400);
    expect(back.count('propHit')).toBe(0);
  });
});

describe('caminho no mapa real', () => {
  it('goblin ferido do outro lado do riacho dá a volta pela ponte e alcança o jogador', () => {
    const map = real();
    for (const spawn of map.spawnAreas) spawn.maxAlive = 0;
    const r = new Rig(map), w = r.world;
    // Um ponto livre a oeste e outro a leste do riacho, longe da ponte.
    const free = (x: number, y: number) => { for (let i = 0; i < 200; i++) { const p = { x: x + (i % 14) * 24, y: y + Math.floor(i / 14) * 24 }; if (!w.collision.overlaps(p, 24) && w.nav.next(p, { x: 1700, y: 6300 }, 17)) return p; } throw new Error('sem ponto livre'); };
    w.player.pos = free(2200, 5600);
    const g = unaware(r, free(3000, 5600));
    expect(w.nav.clear(g.actor.pos, w.player.pos, 17)).toBe(false);
    g.onHurt();
    let near = Infinity;
    for (let i = 0; i < 60 * 40 && near > 80; i++) {
      if (i % 240 === 0) g.onHurt();
      r.step();
      near = Math.hypot(g.actor.pos.x - w.player.pos.x, g.actor.pos.y - w.player.pos.y);
    }
    expect(near).toBeLessThanOrEqual(80);
  });
  it('de todo lugar que o jogador alcança existe caminho', () => {
    const map = real(), w = new Rig(map).world;
    // Inundação fina a partir do início, com o tamanho do jogador.
    const C = 8, cols = map.width / C, seen = new Uint8Array(cols * (map.height / C));
    const at = (c: number) => ({ x: ((c % cols) + 0.5) * C, y: (Math.floor(c / cols) + 0.5) * C });
    const queue = [Math.floor(map.playerSpawn.y / C) * cols + Math.floor(map.playerSpawn.x / C)];
    seen[queue[0] as number] = 1;
    while (queue.length) {
      const c = queue.pop() as number;
      for (const n of [c + 1, c - 1, c + cols, c - cols]) {
        if (n < 0 || n >= seen.length || seen[n] || w.collision.overlaps(at(n), 18)) continue;
        seen[n] = 1; queue.push(n);
      }
    }
    let tested = 0;
    const lost: Vec2[] = [];
    // O campo cobre só a vizinhança do destino: cada ponto procura o caminho até um destino da própria quadra.
    const goals = new Map<string, Vec2>(), B = 1100;
    const block = (p: Vec2) => `${Math.floor(p.x / B)}:${Math.floor(p.y / B)}`;
    const picked: number[] = [];
    seen.forEach((ok, c) => { if (ok && c % 193 === 0) picked.push(c); });
    for (const c of picked) if (!goals.has(block(at(c)))) goals.set(block(at(c)), at(c));
    picked.sort((a, b) => block(at(a)).localeCompare(block(at(b))));
    for (const c of picked) { tested++; if (!w.nav.next(at(c), goals.get(block(at(c))) as Vec2, 17)) lost.push(at(c)); }
    expect(tested).toBeGreaterThan(1000);
    expect(lost).toEqual([]);
  });
  it('calcular caminhos não pesa no quadro', () => {
    const map = real(), w = new Rig(map).world;
    const t = performance.now();
    // O pior caso comum: o alvo muda de quadra o tempo todo, do outro lado do riacho.
    for (let i = 0; i < 40; i++) w.nav.next({ x: 3300, y: 5600 }, { x: 2200, y: 4900 + i * 33 }, 17);
    const each = (performance.now() - t) / 40;
    console.log(`campo de caminho: ${each.toFixed(2)} ms`);
    expect(each).toBeLessThan(8);
  });
});
