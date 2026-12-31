import { describe, expect, it } from 'vitest';
import { createGameData } from '../../src/data';
import type { SpawnArea } from '../../src/shared/types';
import { newHero } from '../../src/sim/progression/hero';
import { NO_COMMAND } from '../../src/sim/types';
import { World } from '../../src/sim/world/World';
import { arena, Rig } from './helpers';

const area = (id: string, x: number, y: number, maxAlive = 4): SpawnArea => ({ id, enemyId: 'goblin', x, y, radius: 200, maxAlive, respawnMs: 5000 });
const stone = (id: string, x: number, y: number) => ({ id, name: id, x, y, radius: 90, stone: true });
const big = (over: Parameters<typeof arena>[1] = {}) => arena([], { width: 12000, height: 9000, ...over });

describe('mapa grande', () => {
  it('quem está longe não anda nem pesa; ao chegar perto, acorda', () => {
    const r = new Rig(big({ spawnAreas: [area('perto', 1900, 1000), area('longe', 9000, 7000)] }));
    const far = [...r.world.enemies.values()].filter((e) => e.area.id === 'longe'), was = far.map((e) => ({ ...e.actor.pos }));
    expect(far.length).toBe(4);
    r.run(9000);
    expect(far.map((e) => e.actor.pos)).toEqual(was);
    expect(r.world.awake.some((e) => e.area.id === 'longe')).toBe(false);
    r.p.pos = { x: 8000, y: 7000 };
    r.run(9000);
    expect(far.map((e) => e.actor.pos)).not.toEqual(was);
  });
  it('fugir para longe não congela quem persegue: ele volta para casa', () => {
    const r = new Rig(big());
    const g = r.goblin(200);
    r.run(600);
    expect(g.mode).toBe('chase');
    r.p.pos = { x: 11000, y: 8000 };
    r.run(20000);
    expect(g.mode).toBe('patrol');
    expect(g.actor.hp).toBe(g.actor.maxHp);
  });
  it('quatrocentos inimigos num mapa só cabem folgados no passo', () => {
    const areas = Array.from({ length: 100 }, (_, i) => area(`a${i}`, 700 + (i % 10) * 1150, 700 + Math.floor(i / 10) * 830));
    const r = new Rig(big({ spawnAreas: areas, playerSpawn: { x: 6000, y: 4400 } })), t = performance.now();
    for (let i = 0; i < 600; i++) { r.p.hp = r.p.maxHp; r.step({ move: { x: Math.cos(i / 80), y: Math.sin(i / 80) } }); }
    const each = (performance.now() - t) / 600;
    console.log(`passo com ${r.world.enemies.size} inimigos: ${each.toFixed(2)} ms`);
    expect(each).toBeLessThan(5);
  });
});

describe('marcos', () => {
  const map = big({ places: [stone('a', 1040, 1000), stone('b', 9000, 8000), stone('c', 5000, 5000), { id: 'vila', name: 'Vila', x: 1000, y: 1000, radius: 600 }] });
  it('acende ao passar, uma vez só, mesmo dentro de outro lugar', () => {
    const r = new Rig(map);
    r.run(500);
    expect(r.events.filter((e) => e.type === 'place').map((e) => (e.type === 'place' ? e.id : ''))).toEqual(['a', 'vila']);
    expect(r.world.nearby).toMatchObject({ kind: 'stone', spot: { id: 'a' } });
  });
  it('só viaja junto de um marco e para outro já aceso', () => {
    const r = new Rig(map);
    r.run(100);
    expect(r.world.warp('b')).toBe(false);
    r.world.places.add('teste/b');
    expect(r.world.warp('b')).toBe(true);
    expect(r.p.pos).toEqual({ x: 9000, y: 8000 });
    r.p.pos = { x: 7000, y: 8000 };
    expect(r.world.warp('a')).toBe(false);
  });
  it('morrer longe leva ao marco aceso mais próximo; sem nenhum, ao começo', () => {
    const r = new Rig(map);
    const die = () => { r.p.hp = 0; r.p.state = 'dead'; r.world.respawnPlayer(); };
    r.p.pos = { x: 8000, y: 7800 }; die();
    expect(r.p.pos).toEqual(map.playerSpawn);
    r.world.places.add('teste/b').add('teste/a');
    r.p.pos = { x: 8000, y: 7800 }; die();
    expect(r.p.pos).toEqual({ x: 9000, y: 8000 });
    expect(r.p.hp).toBe(r.p.maxHp);
  });
  it('quem viaja entre mapas chega no marco escolhido', () => {
    const w = new World({ map, data: createGameData(), seed: 1, hero: { ...newHero('sword'), door: 'c' } });
    w.step(NO_COMMAND);
    expect(w.player.pos).toEqual({ x: 5000, y: 5000 });
  });
});
