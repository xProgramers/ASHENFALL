import { describe, expect, it } from 'vitest';
import type { EnemyAttack } from '../../src/data/schema';
import { dist } from '../../src/shared/math';
import { Rig } from './helpers';

/** Um inimigo que só sabe um golpe, a certa distância, contra um jogador que não morre. */
const only = (id: string, attack: string, dx: number) => {
  const r = new Rig(), def = r.world.data.enemies[id];
  if (!def) throw new Error(`sem ${id}`);
  r.p.maxHp = r.p.hp = 1e6;
  const foe = r.world.spawnEnemy({ ...def, attacks: [def.attacks.find((k) => k.action.id === attack) as EnemyAttack] }, { x: r.p.pos.x + dx, y: r.p.pos.y });
  return { r, foe };
};
const until = (r: Rig, done: () => boolean, ms = 6000) => { for (let t = 0; t < ms && !done(); t += 50) r.run(50); expect(done()).toBe(true); };
const hurt = (r: Rig) => r.events.filter((e) => e.type === 'hit' && e.targetId === r.p.id).length;

describe('criaturas de Mourning', () => {
  it('a língua do sapo puxa para perto dele', () => {
    const { r, foe } = only('bog-toad', 'toad.tongue', 170), before = dist(r.p.pos, foe.actor.pos);
    until(r, () => hurt(r) > 0); r.run(250);
    expect(dist(r.p.pos, foe.actor.pos)).toBeLessThan(before - 40);
  });
  it('aranha envenena; tecelã prende os pés', () => {
    const a = only('bog-spider', 'spider.bite', 70); until(a.r, () => a.r.p.poison !== null);
    const b = only('web-spinner', 'spider.web', 220); until(b.r, () => (b.r.p.slow?.scale ?? 1) < 0.5);
  });
  it('a poça da bruxa avisa antes, fere quem fica e não interrompe', () => {
    const { r } = only('bog-witch', 'witch.brew', 220);
    until(r, () => r.world.areas.size > 0);
    r.run(700); expect(hurt(r)).toBe(0);
    r.run(2500); expect(hurt(r)).toBeGreaterThan(2); expect(r.p.poison).not.toBeNull(); expect(r.p.state).not.toBe('stagger');
  });
  it('quem sai da poça não é ferido', () => {
    const { r } = only('bog-witch', 'witch.brew', 260);
    until(r, () => r.world.areas.size > 0);
    const from = { ...r.p.pos }; r.run(700, { move: { x: 0, y: 1 } });
    expect(dist(from, r.p.pos)).toBeGreaterThan(78 + r.p.radius);
    expect(hurt(r)).toBe(0);
  });
  it('a praga persegue, mas a corrida lateral com esquiva escapa', () => {
    const { r } = only('bog-witch', 'witch.hex', 260);
    until(r, () => r.world.projectiles.size > 0);
    const id = [...r.world.projectiles.keys()][0] as number;
    for (let t = 0; t < 4000 && r.world.projectiles.has(id); t += 16) { const b = r.world.projectiles.get(id); r.step({ move: { x: 0, y: 1 }, dodgePressed: !!b && dist(b.pos, r.p.pos) < 90 }); }
    expect(r.events.some((e) => e.type === 'projectileEnd' && e.id === id && e.reason === 'hit')).toBe(false);
  });
  it('os chamados de Morvana e do Barqueiro não rendem nada', () => {
    const { mourner, broodling } = new Rig().world.data.enemies;
    for (const e of [mourner, broodling]) { expect(e?.xp).toBe(0); expect(e?.loot).toEqual([]); }
  });
});
