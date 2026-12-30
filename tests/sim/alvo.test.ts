import { describe, expect, it } from 'vitest';
import { angleDiff, angleTo } from '../../src/shared/math';
import { Rig, arena } from './helpers';

/** Goblin que não anda nem bate, para medir só o jogador. */
function dummy(r: Rig, dx: number, dy = 0) {
  const g = r.goblin(dx, dy);
  g.update = () => { g.actor.vel = { x: 0, y: 0 }; };
  g.actor.hp = g.actor.maxHp = 1e6;
  return g.actor;
}
const target = (r: Rig) => r.world.controller.targeting.current;
const offTarget = (r: Rig, a: { pos: { x: number; y: number } }) => Math.abs(angleDiff(r.p.facing, angleTo(r.p.pos, a.pos)));

describe('foco no alvo', () => {
  it.each([['para trás', -1, 0], ['para o lado', 0, 1], ['na diagonal', -1, -1]])('andando %s, a bola de fogo vai no alvo mesmo com o cursor longe dele', (_, x, y) => {
    const r = new Rig(), g = dummy(r, 200), away = { x: 0, y: 0 };
    r.step({ skillPressed: 1, aim: g.pos });
    r.run(1500, { move: { x, y }, aim: away });
    const before = g.hp;
    r.step({ skillPressed: 1, move: { x, y }, aim: away });
    r.run(1200, { move: { x, y }, aim: away });
    expect(g.hp).toBeLessThan(before);
  });
  it('recua atacando: continua andando, olhando para o alvo e acertando', () => {
    const r = new Rig(), g = dummy(r, 60);
    r.step({ attackPressed: true, aim: g.pos });
    const x0 = r.p.pos.x;
    for (let i = 0; i < 30; i++) { r.step({ attack: true, move: { x: -1, y: 0 }, aim: { x: 0, y: 0 } }); expect(offTarget(r, g)).toBeLessThan(0.05); }
    expect(r.p.pos.x).toBeLessThan(x0 - 50);
    expect(r.count('hit')).toBeGreaterThan(0);
  });
  it('sem inimigo por perto, olha para onde anda e golpeia para o cursor', () => {
    const r = new Rig();
    r.run(200, { move: { x: 0, y: -1 } });
    expect(r.p.facing).toBeCloseTo(-Math.PI / 2);
    r.step({ attackPressed: true, aim: { x: 0, y: r.p.pos.y } });
    expect(Math.abs(r.p.facing)).toBeCloseTo(Math.PI);
  });
  it('o cursor sobre outro inimigo troca o alvo, e Tab percorre todos', () => {
    const r = new Rig(), a = dummy(r, 150), b = dummy(r, 0, 220);
    r.step({ skillPressed: 1, aim: a.pos });
    expect(target(r)).toBe(a);
    r.run(1500, { aim: a.pos });
    r.step({ skillPressed: 1, aim: b.pos });
    expect(target(r)).toBe(b);
    r.step({ targetPressed: true }); expect(target(r)).toBe(a);
    r.step({ targetPressed: true }); expect(target(r)).toBe(b);
  });
  it('com o alvo fora do alcance da espada, o corte vai em quem está colado', () => {
    const r = new Rig(), far = dummy(r, 400), near = dummy(r, 0, 60), far0 = far.hp;
    r.step({ skillPressed: 1, aim: far.pos }); r.run(900);
    const n0 = near.hp;
    r.step({ attackPressed: true, aim: { x: 5000, y: 0 } }); r.run(250);
    expect(near.hp).toBeLessThan(n0);
    expect(far.hp).toBeLessThan(far0);
  });
  it('esquece o alvo que morreu ou ficou longe, e não mira através de parede', () => {
    const r = new Rig(), g = dummy(r, 100);
    r.step({ attackPressed: true }); expect(target(r)).toBe(g);
    g.pos = { x: 2600, y: 1000 }; r.step(); expect(target(r)).toBeNull();
    const w = new Rig(arena([{ kind: 'rect', x: 1050, y: 800, w: 10, h: 400, blocksProjectiles: true }]));
    dummy(w, 120); w.step({ attackPressed: true });
    expect(target(w)).toBeNull();
  });
  it('quem fere o jogador vira o alvo', () => {
    const r = new Rig(), g = r.goblin(60);
    for (let i = 0; i < 300 && !r.count('hit'); i++) r.step();
    expect(target(r)).toBe(g.actor);
  });
  it('esquiva sem direção, diante do alvo, recua dele', () => {
    const r = new Rig(), g = dummy(r, 60);
    r.step({ attackPressed: true, aim: g.pos }); r.run(600);
    const x = r.p.pos.x;
    r.step({ dodgePressed: true }); r.run(400);
    expect(r.p.pos.x).toBeLessThan(x - 150);
  });
});
