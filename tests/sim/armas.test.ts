import { describe, expect, it } from 'vitest';
import { createGameData } from '../../src/data';
import { PROFICIENCY, UNLOCKS } from '../../src/data/balance/progression';
import type { ActionDef } from '../../src/data/schema';
import { angleDiff, dist } from '../../src/shared/math';
import { WEAPON_IDS, type WeaponId } from '../../src/shared/types';
import { arena, Rig } from './helpers';

const rig = (w: WeaponId, skill?: string, map = arena()) => { const r = new Rig(map, 1, undefined, w); if (skill) r.know(skill); r.world.mana = 60; return r; };
function dummy(r: Rig, dx: number, dy = 0) {
  const g = r.goblin(dx, dy);
  g.update = () => { g.actor.vel = { x: 0, y: 0 }; };
  g.actor.hp = g.actor.maxHp = 1e6;
  return g.actor;
}
const cast = (r: Rig, ms: number, aim = { x: 1300, y: 1000 }) => { r.step({ skillPressed: 0, aim }); r.run(ms, { aim }); };
const all = createGameData();
const skills = WEAPON_IDS.flatMap((w) => all.weapons[w].skills.map((s) => s.action));

describe('dados das armas', () => {
  it('cada arma tem dez habilidades, na ordem de proficiência, e nenhuma repete nome', () => {
    for (const w of WEAPON_IDS) expect(all.weapons[w].skills.map((s) => s.unlock)).toEqual([...UNLOCKS]);
    expect(new Set(skills.map((a) => a.id)).size).toBe(30);
    expect(new Set(skills.map((a) => a.name)).size).toBe(30);
    expect(new Set(skills.map((a) => a.icon)).size).toBeGreaterThan(28);
  });
  it('nenhuma habilidade é outra com números diferentes', () => {
    // Composição: o que ela faz, sem valores de dano, tempo ou custo.
    const shape = (a: ActionDef) => {
      const e = a.effect, on = (k: string) => (k in e && (e as Record<string, unknown>)[k] ? k : '');
      const area = e.kind === 'area' ? `${e.at}${e.trapMs ? 'armadilha' : ''}${e.follows ? 'segue' : ''}${e.ticks > 1 ? 'dura' : 'uma vez'}${e.delayMs >= 500 ? 'aviso' : ''}` : '';
      const reach = e.kind === 'arc' ? (e.angleDeg === 360 ? 'volta' : 'frente') : e.kind === 'projectile' ? `${e.count ? 'leque' : ''}${e.pierce ? 'atravessa' : ''}` : '';
      const push = e.knockback >= 500 ? 'empurra' : '';
      return [a.id.split('.')[0], e.kind, area, reach, push, ...['stunMs', 'slow', 'burn', 'sureCrit', 'execute', 'ignoreDefense', 'homing', 'bounces', 'blast'].map(on), a.strikes ? `x${a.strikes > 2 ? 'muitos' : 2}` : '', a.spin ? 'gira' : '', a.evades ? 'evade' : '', a.blink ? 'some' : '', a.needsBlock ? 'resposta' : '', a.lunge > 100 ? 'avanço' : ''].filter(Boolean).join(' ');
    };
    const seen = new Map<string, string>();
    for (const a of skills) { const s = shape(a); expect(seen.get(s), `${a.name}: ${s}`).toBeUndefined(); seen.set(s, a.name); }
  });
});

describe('arsenal', () => {
  it('troca de arma com 1, 2 e 3, mas não no meio de um golpe', () => {
    const r = rig('sword');
    r.step({ weaponPressed: 'bow' });
    expect(r.world.arsenal.current).toBe('bow');
    r.step({ attackPressed: true });
    r.step({ weaponPressed: 'staff' });
    expect(r.world.arsenal.current).toBe('bow');
    r.run(600);
    expect(r.world.arsenal.current).toBe('staff');
  });
  it('trocar de arma ou de tecla não zera a recarga', () => {
    const r = rig('bow', 'bow.rain');
    cast(r, 400);
    r.world.arsenal.switchTo('sword'); r.step(); r.world.arsenal.switchTo('bow'); r.world.arsenal.equip('bow', 2, 'bow.rain');
    expect(r.world.arsenal.cooldownOf('bow.rain')).toBeGreaterThan(9000);
  });
  it('só equipa o que foi liberado, e trocar duas teclas mantém as duas', () => {
    const a = rig('sword').world.arsenal;
    expect(a.equip('sword', 0, 'sword.execution')).toBe(false);
    expect(a.equip('sword', 0, 'sword.thrust')).toBe(true);
    expect(a.loadouts.sword).toEqual(['sword.thrust', 'sword.quick', null, null]);
  });
  it('a proficiência é de cada arma, na medida do dano que ela causou', () => {
    const r = rig('sword'), g = dummy(r, 60);
    const brain = r.world.enemies.get(g.id);
    brain?.credit('sword', 25); brain?.credit('bow', 75);
    g.hp = 1; r.step({ attackPressed: true }); r.run(400);
    const { sword, bow, staff } = r.world.arsenal.proficiency;
    expect(bow.xp / sword.xp).toBeGreaterThan(2.7);
    expect(staff.xp).toBe(0);
  });
  it('sobe de nível, libera, ocupa a tecla vazia e para no máximo', () => {
    const r = rig('staff'), a = r.world.arsenal;
    a.gainXp('staff', 30); const e = r.step();
    expect(e).toContainEqual({ type: 'proficiency', weapon: 'staff', level: 2, unlocked: ['Raio em Cadeia'] });
    expect(a.loadouts.staff[2]).toBe('staff.chain');
    a.gainXp('staff', 1e7);
    expect(a.proficiency.staff).toEqual({ level: PROFICIENCY.max, xp: 0 });
    expect(a.proficiency.sword.level).toBe(1);
  });
});

describe('habilidades', () => {
  it.each(skills.map((a) => [a.name, a] as const))('%s: executa, gasta mana e recarrega', (_, a) => {
    const w = a.id.split('.')[0] as WeaponId, r = rig(w, a.id), g = dummy(r, w === 'sword' ? 60 : a.effect.kind === 'area' && a.effect.at === 'self' ? 40 : 220);
    if (a.needsBlock) r.world.controller.onBlocked();
    r.step({ skillPressed: 0, aim: g.pos });
    expect(r.p.action?.def.id).toBe(a.id);
    expect(r.world.mana).toBeCloseTo(60 - a.manaCost, 0);
    expect(r.world.arsenal.cooldownOf(a.id)).toBeGreaterThan(a.cooldownMs - 50);
    r.run(3500, { aim: g.pos });
    if (a.effect.kind === 'shield') expect(r.world.shield).not.toBeNull(); else expect(g.hp).toBeLessThan(1e6);
    expect(r.p.action).toBeNull();
  });
  it('sequência de golpes acerta uma vez por golpe', () => {
    const r = rig('sword', 'sword.dance'); dummy(r, 50);
    cast(r, 1200);
    expect(r.count('hit')).toBe(5);
  });
  it('Leque solta cinco flechas, e a Revoada persegue quem está de lado', () => {
    const f = rig('bow', 'bow.fan'); cast(f, 320); expect(f.count('projectileSpawn')).toBe(5);
    const r = rig('bow', 'bow.storm'), g = dummy(r, 200, 200); cast(r, 2500, { ...g.pos }); expect(r.count('hit')).toBeGreaterThan(6);
  });
  it('explosão pega quem está em volta, uma vez cada, e a queimadura continua', () => {
    const r = rig('staff', 'staff.fireball'), a = dummy(r, 200), b = dummy(r, 240, 40), far = dummy(r, 200, 260);
    cast(r, 900);
    expect(r.count('hit')).toBe(2);
    const hp = [a.hp, b.hp]; r.run(1200);
    expect(a.hp).toBeLessThan(hp[0] ?? 0); expect(b.hp).toBeLessThan(hp[1] ?? 0); expect(far.hp).toBe(1e6);
    r.run(4000); const end = a.hp; r.run(1500); expect(a.hp).toBe(end);
  });
  it('Raio em Cadeia salta e nunca volta ao mesmo inimigo', () => {
    const r = rig('staff', 'staff.chain'); for (let i = 0; i < 4; i++) dummy(r, 180 + i * 90, i % 2 ? 60 : 0);
    cast(r, 1500);
    const hit = r.events.filter((e) => e.type === 'hit').map((e) => e.targetId);
    expect(hit).toHaveLength(4); expect(new Set(hit).size).toBe(4);
  });
  it('armadilha espera, prende quem pisa e só vale uma vez', () => {
    const r = rig('bow', 'bow.trap'); cast(r, 1500);
    expect(r.count('hit')).toBe(0); expect(r.world.areas.size).toBe(1);
    const g = dummy(r, 20); r.run(100);
    expect(r.count('hit')).toBe(1); expect(g.stunned).toBe(true); expect(r.world.areas.size).toBe(0);
  });
  it('gelo deixa lento, e o efeito acaba', () => {
    const r = rig('staff', 'staff.frost'), g = r.goblin(300).actor; cast(r, 700);
    expect(g.slow?.scale).toBe(0.5); r.run(3000); expect(g.slow).toBeNull();
  });
  it('Passo Arcano segue as teclas, atravessa inimigos e não entra em parede', () => {
    const r = rig('staff', 'staff.blink'); dummy(r, 100);
    r.step({ skillPressed: 0, move: { x: 1, y: 0 } }); r.run(150, { move: { x: 1, y: 0 } });
    expect(r.p.pos.x).toBeGreaterThan(1220);
    const w = rig('staff', 'staff.blink', arena([{ kind: 'rect', x: 1100, y: 800, w: 40, h: 400, blocksProjectiles: true }]));
    w.step({ skillPressed: 0, move: { x: 1, y: 0 } }); w.run(150, { move: { x: 1, y: 0 } });
    expect(w.p.pos.x).toBeLessThanOrEqual(1100 - w.p.radius + 0.5);
    expect(w.world.collision.overlaps(w.p.pos, w.p.radius - 1)).toBe(false);
  });
  it('Barreira absorve antes da vida e some quando acaba', () => {
    const r = rig('staff', 'staff.barrier'); cast(r, 500);
    const hp = r.p.hp, shield = r.world.shield?.left ?? 0; r.goblin(55); r.run(2500);
    expect(r.world.shield?.left ?? 0).toBeLessThan(shield); expect(r.p.hp).toBe(hp);
    r.run(8000); expect(r.world.shield).toBeNull();
  });
  it('Salto Evasivo recua sem poder ser atingido', () => {
    const r = rig('bow', 'bow.leap'), g = dummy(r, 60), d = dist(r.p.pos, g.pos);
    r.step({ skillPressed: 0, aim: g.pos }); r.run(120, { aim: g.pos });
    expect(r.p.invulnerableMs).toBeGreaterThan(0); r.run(300, { aim: g.pos });
    expect(dist(r.p.pos, g.pos)).toBeGreaterThan(d + 140); expect(Math.abs(angleDiff(r.p.facing, 0))).toBeLessThan(0.1);
  });
  it('Contra-ataque é recusado sem bloqueio antes', () => {
    const r = rig('sword', 'sword.riposte');
    expect(r.step({ skillPressed: 0 })).toContainEqual({ type: 'denied', reason: 'block', slot: 0 });
  });
  it('Execução dói mais em quem está com pouca vida; Perfurante ignora defesa', () => {
    const dmg = (skill: string, set: (g: ReturnType<typeof dummy>) => void) => { const r = rig('sword', skill), g = dummy(r, 60); set(g); const h = g.hp; cast(r, 900); return h - g.hp; };
    expect(dmg('sword.execution', (g) => { g.hp = 1e4; })).toBeGreaterThan(1.8 * dmg('sword.execution', () => {}));
    const armor = (s: string) => dmg(s, (g) => { g.defense = 60; }) / dmg(s, (g) => { g.defense = 0; });
    expect(armor('sword.pierce')).toBeGreaterThan(armor('sword.thrust') + 0.2);
  });
  it('renascer limpa áreas e escudo', () => {
    const r = rig('staff', 'staff.barrier'); cast(r, 400); r.know('staff.flames'); r.world.mana = 60; cast(r, 500);
    expect(r.world.areas.size).toBe(1); r.p.hp = 0; r.p.state = 'dead'; r.world.respawnPlayer();
    expect(r.world.areas.size).toBe(0); expect(r.world.shield).toBeNull();
  });
});
