import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import type { CharacterManifest } from '../../src/shared/types';
import { choosePose } from '../../src/game/views/pose';
import { Rig } from '../sim/helpers';

const m = JSON.parse(readFileSync('public/assets/characters/hero-m.json', 'utf8')) as CharacterManifest;
const clocks = { idleMs: 0, travelled: 10 };
/** Jogador já correndo na direção dada, com um goblin imóvel à direita como alvo. */
function fighting(x: number, y: number) {
  const r = new Rig(), g = r.goblin(120);
  g.update = () => {}; g.actor.hp = g.actor.maxHp = 1e6;
  r.step({ skillPressed: 1, aim: g.actor.pos }); r.run(700);
  r.run(250, { move: { x, y } });
  return r;
}

describe('tronco e pernas', () => {
  it('andando para o lado, o tronco olha para o alvo e as pernas seguem o movimento', () => {
    const p = choosePose(fighting(0, 1).p, m, clocks);
    expect(p.body.name).toMatch(/^walk\/(E|NE)\//);
    expect(p.legs?.name).toMatch(/^run\/S\//);
  });
  it('recuando, as pernas correm de frente para o alvo, ao contrário', () => {
    const r = fighting(-1, 0), at = (travelled: number) => choosePose(r.p, m, { idleMs: 0, travelled }).legs?.name ?? '';
    expect(at(10)).toMatch(/^run\/E\//);
    expect(at(10) > at(40)).toBe(true);
  });
  it('golpeando em movimento, o tronco golpeia e as pernas continuam correndo', () => {
    const r = fighting(0, 1);
    r.step({ attackPressed: true, move: { x: 0, y: 1 } }); r.step({ move: { x: 0, y: 1 } });
    const p = choosePose(r.p, m, clocks);
    expect(p.body.name).toMatch(/^attack1\//);
    expect(p.legs?.name).toMatch(/^run\/S\//);
  });
  it('o tronco encaixa no quadril das pernas, inclusive espelhado', () => {
    const r = fighting(-1, 1), p = choosePose(r.p, m, clocks);
    if (!p.legs) throw new Error('sem pernas');
    const hip = (n: string, flip: boolean) => { const i = n.lastIndexOf('/'), h = m.hips?.[n.slice(0, i)]?.[Number(n.slice(i + 1))]; if (!h) throw new Error(n); return [flip ? m.frameSize - h[0] : h[0], h[1]] as const; };
    const b = hip(p.body.name, p.body.flip), l = hip(p.legs.name, p.legs.flip);
    expect([b[0] + p.shift.x, b[1] + p.shift.y]).toEqual([l[0], l[1]]);
    expect(Math.hypot(p.shift.x, p.shift.y)).toBeLessThan(14);
  });
  it('na esquiva e na morte as pernas vêm no corpo', () => {
    const r = new Rig();
    r.step({ dodgePressed: true, move: { x: 1, y: 0 } });
    expect(choosePose(r.p, m, clocks).legs).toBeNull();
  });
});
