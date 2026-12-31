import { describe, expect, it } from 'vitest';
import { createGameData } from '../../src/data';
import { ASCENSION, PERKS } from '../../src/data/balance/ascension';
import { BAG_SIZE } from '../../src/data/balance/items';
import { MAX_LEVEL } from '../../src/data/balance/progression';
import { newHero, type HeroState } from '../../src/sim/progression/hero';
import { NO_COMMAND } from '../../src/sim/types';
import { STEP_MS, World } from '../../src/sim/world/World';
import { arena } from './helpers';

function world(over: Partial<HeroState> = {}, map = arena()) {
  const hero = Object.assign(newHero('sword', 'warrior'), { level: MAX_LEVEL }, over);
  return new World({ map, data: createGameData(), seed: 3, hero });
}
const step = (w: World, cmd = {}) => { w.step({ ...NO_COMMAND, ...cmd }); return w.drainEvents(); };

describe('ascensão', () => {
  it('só no nível 100, e no máximo cinco vezes', () => {
    expect(world({ level: 99 }).ascend()).toBe(false);
    expect(world({ ascension: ASCENSION.max }).ascend()).toBe(false);
    const w = world(); expect(w.ascend()).toBe(true); expect(w.ascend()).toBe(false);
    expect(PERKS).toHaveLength(ASCENSION.max);
  });
  it('volta ao nível 1 e devolve os pontos; peças, materiais, proficiência e missões ficam', () => {
    const w = world();
    w.spend('str', 40); w.inventory.coins = 900; w.arsenal.gainXp('sword', 1e7);
    const before = w.snapshot();
    expect(w.ascend()).toBe(true);
    const now = w.snapshot();
    expect(now).toMatchObject({ level: 1, xp: 0, ascension: 1 });
    expect(Object.values(now.spent).every((v) => v === 0)).toBe(true);
    for (const k of ['inventory', 'proficiency', 'loadouts', 'quests', 'documents', 'places', 'quick'] as const) expect(now[k], k).toEqual(before[k]);
  });
  it('dá atributos iniciais e experiência a mais', () => {
    const a = world({ level: 1 }), b = world({ level: 1, ascension: 2 });
    expect(b.stats.maxHp).toBeGreaterThan(a.stats.maxHp); expect(b.stats.power).toBeGreaterThan(a.stats.power);
    const xp = (w: World) => { const d = w.data.enemies.goblin; if (!d) throw new Error('goblin'); const g = w.spawnEnemy({ ...d, loot: [], hp: 1 }, { x: w.player.pos.x + 60, y: w.player.pos.y }); g.update = () => {}; step(w, { attackPressed: true, aim: g.actor.pos }); for (let t = 0; t < 500; t += STEP_MS) step(w, { aim: g.actor.pos }); return w.snapshot().xp; };
    expect(xp(b) / xp(a)).toBeCloseTo(1.2, 1);
  });
  it('peças acima do nível valem como se fossem do nível, e só quem ascendeu as veste', () => {
    const w = world(), piece = { uid: 500, base: 'sword-3', rarity: 'epic' as const, level: 100, main: 1, affixes: [] };
    w.inventory.gear.sword = piece; w.refreshStats(); const high = w.stats.power;
    w.ascend(); expect(w.stats.power).toBeLessThan(high / 5);
    const same = world({ level: 1, ascension: 1 }); same.inventory.gear.sword = { ...piece, level: 1 }; same.refreshStats();
    expect(w.stats.power).toBeCloseTo(same.stats.power, 5);
    for (const [ascension, ok] of [[0, false], [1, true]] as const) {
      const h = world({ level: 5, ascension }); h.inventory.bag.push(piece); h.equipItem(500);
      expect(h.inventory.gear.sword?.uid === 500).toBe(ok);
    }
  });
  it('cada ascensão traz uma novidade: alforje, duas esquivas, mestre de armas', () => {
    expect(world({ ascension: 1 }).inventory.size).toBe(BAG_SIZE); expect(world({ ascension: 2 }).inventory.size).toBe(BAG_SIZE + 20);
    const dodges = (ascension: number) => { const w = world({ ascension }); let n = 0; for (let t = 0; t < 700; t += STEP_MS) n += step(w, { dodgePressed: true, move: { x: 1, y: 0 } }).filter((e) => e.type === 'dodge').length; return n; };
    expect(dodges(2)).toBe(1); expect(dodges(3)).toBe(2);
    const w = world({ ascension: 5 }); step(w, { weaponPressed: 1 }); expect(w.masterMs).toBeGreaterThan(0);
    const c = world({ ascension: 4 }); step(c, { weaponPressed: 1 }); expect(c.masterMs).toBe(0);
  });
  it('Ecos só aparecem depois da primeira ascensão, com mais experiência e uma peça garantida', () => {
    const map = arena([], { spawnAreas: [{ id: 'a', enemyId: 'goblin', x: 2000, y: 2000, radius: 300, maxAlive: 8, respawnMs: 0 }] });
    const echoes = (ascension: number) => { let n = 0; for (let i = 0; i < 30; i++) { const hero = Object.assign(newHero('sword'), { ascension }); const w = new World({ map, data: createGameData(), seed: i + 1, hero }); step(w); for (const e of w.enemies.values()) if (e.def.name.startsWith('Eco')) { n++; expect(e.def.loot.some((l) => l.id.endsWith('.eco') && l.chance === 1)).toBe(true); } } return n; };
    expect(echoes(0)).toBe(0); expect(echoes(1)).toBeGreaterThan(5);
  });
});
