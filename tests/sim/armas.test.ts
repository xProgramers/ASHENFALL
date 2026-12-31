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
    expect(new Set(skills.map((a) => a.id)).size).toBe(80);
    expect(new Set(skills.map((a) => a.name)).size).toBe(80);
    expect(new Set(skills.map((a) => a.icon)).size).toBeGreaterThan(78);
  });
  it('nenhuma habilidade é outra com números diferentes', () => {
    // Composição: o que ela faz, sem valores de dano, tempo ou custo.
    const shape = (a: ActionDef) => {
      const e = a.effect, on = (k: string) => (k in e && (e as Record<string, unknown>)[k] ? k : '');
      const area = e.kind === 'area' ? `${e.at}${e.trapMs ? 'armadilha' : ''}${e.follows ? 'segue' : ''}${e.ticks > 1 ? 'dura' : 'uma vez'}${e.delayMs >= 500 ? 'aviso' : ''}` : '';
      const reach = e.kind === 'arc' ? (e.angleDeg === 360 ? 'volta' : 'frente') : e.kind === 'projectile' ? `${e.count ? 'leque' : ''}${e.pierce ? 'atravessa' : ''}` : '';
      const push = e.knockback >= 500 ? 'empurra' : '';
      return [a.id.split('.')[0], e.kind, area, reach, push, ...['stunMs', 'slow', 'burn', 'sureCrit', 'execute', 'ignoreDefense', 'homing', 'bounces', 'blast', 'bleed', 'rend', 'behind', 'tip', 'pull', 'expose', 'weaken', 'leech', 'ricochets', 'returns', 'rehitMs', 'row', 'single', 'attached', 'lands', 'power', 'haste', 'guard', 'thorns', 'mana'].map(on), a.shadow ? 'sombra' : '', a.strikes ? `x${a.strikes > 2 ? 'muitos' : 2}` : '', a.spin ? 'gira' : '', a.evades ? 'evade' : '', a.blink ? 'some' : '', a.needsBlock ? 'resposta' : '', a.lunge > 100 ? 'avanço' : ''].filter(Boolean).join(' ');
    };
    const seen = new Map<string, string>();
    for (const a of skills) { const s = shape(a); expect(seen.get(s), `${a.name}: ${s}`).toBeUndefined(); seen.set(s, a.name); }
  });
});

describe('arsenal', () => {
  it('troca de arma com 1, 2 e 3, mas não no meio de um golpe', () => {
    const r = rig('sword');
    r.step({ weaponPressed: 1 });
    expect(r.world.arsenal.current).toBe('bow');
    r.step({ attackPressed: true });
    r.step({ weaponPressed: 2 });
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
  it('as três teclas guardam as armas escolhidas, sem repetir, e a mão acompanha', () => {
    const a = rig('sword').world.arsenal;
    a.setQuick(1, 'hammer'); expect(a.quick).toEqual(['sword', 'hammer', 'staff']); expect(a.current).toBe('sword');
    a.setQuick(2, 'sword'); expect(a.quick).toEqual(['staff', 'hammer', 'sword']);
    a.setQuick(2, 'book'); expect(a.current).toBe('book');
  });
  it('trocar a arma da tecla no meio da sequência recomeça os golpes do primeiro', () => {
    for (const next of WEAPON_IDS) {
      const r = rig('spear'), acting = (): string | undefined => r.p.action?.def.id;
      dummy(r, 60);
      // Para com a sequência aberta: o próximo golpe seria o segundo.
      for (let i = 0; i < 200 && acting() !== all.weapons.spear.basicCombo[0]?.id; i++) r.step({ attack: true, attackPressed: i === 0 });
      for (let i = 0; i < 100 && r.p.action; i++) r.step({});
      r.world.setQuick(0, next);
      if (r.world.arsenal.current !== next) continue;
      r.step({ attackPressed: true });
      if (next !== 'spear') expect(acting()).toBe(all.weapons[next].basicCombo[0]?.id);
    }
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
    const w = a.id.split('.')[0] as WeaponId, r = rig(w, a.id), e = a.effect, close = e.kind === 'arc' || e.kind === 'line' || (e.kind === 'area' && e.at === 'self'), g = dummy(r, close ? 60 : 180);
    if (a.needsBlock) r.world.controller.onBlocked();
    r.step({ skillPressed: 0, aim: g.pos });
    expect(r.p.action?.def.id).toBe(a.id);
    expect(r.world.mana).toBeCloseTo(60 - a.manaCost, 0);
    expect(r.world.arsenal.cooldownOf(a.id)).toBeGreaterThan(a.cooldownMs - 50);
    r.run(3500, { aim: g.pos });
    if (e.kind === 'buff') expect(r.world.buffs.has(a.id)).toBe(true);
    else if (a.effect.kind === 'shield') expect(r.world.shield).not.toBeNull(); else expect(g.hp).toBeLessThan(1e6);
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
  it('Presas Gêmeas abre feridas que somam até cinco, e Dilacerar cobra o que falta de uma vez', () => {
    const r = rig('dagger', 'dagger.twin'), g = dummy(r, 60);
    cast(r, 500); expect(g.bleed?.wounds.length).toBe(2);
    for (let i = 0; i < 3; i++) { r.run(2600); r.world.mana = 60; cast(r, 400); }
    expect(g.bleed?.wounds.length).toBeLessThanOrEqual(5);
    r.world.arsenal.equip('dagger', 1, 'dagger.rend'); r.events = [];
    r.step({ skillPressed: 1, aim: g.pos }); r.run(400, { aim: g.pos });
    expect(g.bleed).toBeNull();
    expect(r.events).toContainEqual(expect.objectContaining({ type: 'bite', kind: 'rend' }));
    const hp = g.hp; r.run(3000); expect(g.hp).toBe(hp);
  });
  it('Passo Sombrio surge às costas e bate mais forte ali, sem entrar em parede', () => {
    const r = rig('dagger', 'dagger.step'), g = dummy(r, 250); g.facing = Math.PI;
    cast(r, 400);
    expect(r.p.pos.x).toBeGreaterThan(g.pos.x); expect(r.count('hit')).toBe(1);
    const w = rig('dagger', 'dagger.step', arena([{ kind: 'rect', x: 1268, y: 800, w: 40, h: 400, blocksProjectiles: true }])), t = dummy(w, 240); t.facing = Math.PI;
    cast(w, 400);
    expect(w.world.collision.overlaps(w.p.pos, w.p.radius - 1)).toBe(false); expect(w.p.pos.x).toBeLessThan(1268);
  });
  it('Dança das Sombras divide os golpes entre os inimigos por perto', () => {
    const r = rig('dagger', 'dagger.shadows'), foes = [dummy(r, 80), dummy(r, -120, 90), dummy(r, 60, -160)];
    cast(r, 1600);
    for (const f of foes) expect(f.hp).toBeLessThan(1e6);
  });
  it('o martelo volta para a mão e atinge na ida e na volta, mesmo contra a parede', () => {
    for (const map of [arena(), arena([{ kind: 'rect', x: 1200, y: 800, w: 40, h: 400, blocksProjectiles: true }])]) {
      const r = rig('hammer', 'hammer.throw', map); dummy(r, 140); cast(r, 2200);
      expect(r.count('hit')).toBe(2); expect(r.world.projectiles.size).toBe(0);
    }
  });
  it('Salto Esmagador atinge onde cai, não de onde sai', () => {
    const r = rig('hammer', 'hammer.leap'), near = dummy(r, -100), far = dummy(r, 230); cast(r, 900);
    expect(near.hp).toBe(1e6); expect(far.hp).toBeLessThan(1e6);
  });
  it('Quebra-armadura faz o alvo sofrer mais dano, e acaba', () => {
    const r = rig('hammer', 'hammer.breaker'), g = dummy(r, 60); cast(r, 700);
    expect(g.exposed?.damage).toBe(0.2); r.run(6200); expect(g.exposed).toBeNull();
  });
  it('a ponta da lança fere mais que o cabo', () => {
    const dmg = (dx: number) => { const r = rig('spear'), g = dummy(r, dx); r.step({ attackPressed: true, aim: g.pos }); r.run(400, { aim: g.pos }); return 1e6 - g.hp; };
    expect(dmg(125)).toBeGreaterThan(dmg(60) * 1.15);
  });
  it('Fisgada traz o inimigo até perto, sem jogá-lo para trás do jogador', () => {
    const r = rig('spear', 'spear.hook'), g = r.goblin(260).actor; g.maxHp = g.hp = 1e6; g.stunned = true; cast(r, 900);
    expect(dist(r.p.pos, g.pos)).toBeLessThan(120); expect(g.pos.x).toBeGreaterThan(r.p.pos.x);
  });
  it('Fileira de Lanças vale um só golpe para cada inimigo e não atravessa parede', () => {
    const r = rig('spear', 'spear.rows'), g = dummy(r, 200); cast(r, 2000); expect(r.count('hit')).toBe(1); expect(g.hp).toBeLessThan(1e6);
    const w = rig('spear', 'spear.rows', arena([{ kind: 'rect', x: 1150, y: 800, w: 40, h: 400, blocksProjectiles: true }])), b = dummy(w, 280); cast(w, 2000); expect(b.hp).toBe(1e6);
  });
  it('prender segura o inimigo no lugar', () => {
    const r = rig('crossbow', 'crossbow.net'), g = r.goblin(300).actor; g.maxHp = g.hp = 1e6; cast(r, 900);
    expect(g.slow?.scale).toBe(0); const x = g.pos.x; r.run(800); expect(Math.abs(g.pos.x - x)).toBeLessThan(6);
  });
  it('Ricochete rebate na parede e fere de novo na volta', () => {
    const r = rig('crossbow', 'crossbow.ricochet', arena([{ kind: 'rect', x: 1300, y: 800, w: 40, h: 400, blocksProjectiles: true }])); dummy(r, 150); cast(r, 1500);
    expect(r.count('hit')).toBeGreaterThanOrEqual(2);
  });
  it('a Sentinela atira só no mais próximo; o Orbe Guardião anda junto', () => {
    const r = rig('crossbow', 'crossbow.turret'), a = dummy(r, 120), b = dummy(r, 260); cast(r, 3000);
    expect(a.hp).toBeLessThan(1e6); expect(b.hp).toBe(1e6);
    const w = rig('book', 'book.wisp'); cast(w, 500); w.run(1000, { move: { x: 0, y: 1 } });
    const orb = [...w.world.areas.values()][0]; expect(orb && dist(orb.pos, w.p.pos)).toBeLessThan(8);
  });
  it('Vórtice junta os inimigos no centro', () => {
    const r = rig('book', 'book.vortex'), g = dummy(r, 200), far = dummy(r, 300, 80);
    const before = dist(far.pos, g.pos); cast(r, 2500, { ...g.pos }); expect(dist(far.pos, g.pos)).toBeLessThan(before * 0.6);
  });
  it('Dreno devolve vida, e Palavra de Fraqueza reduz o dano do inimigo', () => {
    const r = rig('book', 'book.drain'); dummy(r, 200); r.p.hp = 20; cast(r, 900); expect(r.p.hp).toBeGreaterThan(22);
    const hurt = (weak: boolean) => { const w = rig('book'), g = w.goblin(50).actor; if (weak) g.weak = { damage: 0.35, leftMs: 9000 }; const hp = w.p.hp; w.run(3000); return (hp - w.p.hp) / Math.max(1, w.events.filter((e) => e.type === 'hit' && e.targetId === w.p.id).length); };
    expect(hurt(true)).toBeLessThan(hurt(false) * 0.75);
  });
  it('reforços valem enquanto duram e somem sozinhos', () => {
    const r = rig('hammer', 'hammer.roar'); cast(r, 400); expect(r.world.boost('guard')).toBe(0.3); r.run(8000); expect(r.world.boost('guard')).toBe(0);
    const s = rig('spear', 'spear.phalanx'), g = s.goblin(50).actor; g.maxHp = g.hp = 1e6; cast(s, 4000); expect(s.events).toContainEqual(expect.objectContaining({ type: 'bite', kind: 'thorns' }));
  });
  it('renascer limpa áreas e escudo', () => {
    const r = rig('staff', 'staff.barrier'); cast(r, 400); r.know('staff.flames'); r.world.mana = 60; cast(r, 500);
    expect(r.world.areas.size).toBe(1); r.p.hp = 0; r.p.state = 'dead'; r.world.respawnPlayer();
    expect(r.world.areas.size).toBe(0); expect(r.world.shield).toBeNull();
  });
});
