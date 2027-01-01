import { readFileSync } from 'node:fs';
import { beforeEach, describe, expect, it } from 'vitest';
import { createGameData } from '../../src/data';
import { BARREL, CARGO, HOLD } from '../../src/data/balance/finds';
import { UPGRADE } from '../../src/data/balance/upgrade';
import { OWN_ARM_CHANCE } from '../../src/data/balance/items';
import { BARRELS, CHESTS, SPOTS, TRAILS } from '../../src/data/world/finds';
import { Lessons, type Lesson } from '../../src/game/Lessons';
import { warnOf, bodyOf } from '../../src/game/effects/foeSounds';
import { parseMap } from '../../src/game/world/loadMap';
import { QUESTS } from '../../src/data/world/quests';
import { targetOf } from '../../src/sim/quests/target';
import { Rng } from '../../src/shared/rng';
import type { Vec2, WeaponId } from '../../src/shared/types';
import { isWeapon, itemName, mainOf, rollItem } from '../../src/sim/items/item';
import { rollLoot } from '../../src/sim/items/loot';
import { NO_COMMAND, type PlayerCommand, type SimEvent } from '../../src/sim/types';
import { CollisionWorld } from '../../src/sim/world/collision';
import { STEP_MS, World } from '../../src/sim/world/World';

const mapa = () => parseMap(JSON.parse(readFileSync('public/assets/world/greenfall-01.tmj', 'utf8')));
const dados = createGameData();
let w: World;
const novo = (hero?: World['hero']) => new World({ map: mapa(), data: dados, seed: 5, ...(hero ? { hero } : {}) });
const passo = (c: Partial<PlayerCommand> = {}) => w.step({ ...NO_COMMAND, aim: w.player.pos, ...c });
const ir = (p: Vec2, hp = 1e6) => { w.player.pos = { ...p }; w.player.prev = { ...p }; w.player.maxHp = w.player.hp = hp; };
/** Abre uma missão sem passar pelas que ela pede. */
const abrir = (id: string, done: string[]) => { const h = w.snapshot(); w = novo({ ...h, quests: { active: {}, done } }); expect(w.acceptQuest(id)).toBe(true); };
const eventos = (tipo: SimEvent['type']) => w.drainEvents().filter((e) => e.type === tipo);
beforeEach(() => { w = novo(); });

describe('o que há fora da estrada', () => {
  it('cada ponto está livre, e se chega nele a pé', () => {
    const m = mapa(), c = new CollisionWorld(m);
    const G = 32, W = m.width / G, H = m.height / G, visto = new Uint8Array(W * H), at = (i: number) => ({ x: ((i % W) + 0.5) * G, y: (Math.floor(i / W) + 0.5) * G });
    const casa = (p: Vec2) => Math.floor(p.y / G) * W + Math.floor(p.x / G), fila = [casa(m.playerSpawn)];
    visto[fila[0]!] = 1;
    for (let k = 0; k < fila.length; k++) for (const d of [1, -1, W, -W]) { const j = fila[k]! + d; if (j >= 0 && j < W * H && !visto[j] && !c.overlaps(at(j), 18)) { visto[j] = 1; fila.push(j); } }
    const todos = [...CHESTS, ...BARRELS, ...Object.values(SPOTS), ...Object.values(TRAILS).flatMap((t) => t.points.map((p, i) => ({ id: `rastro-${i}`, ...p })))];
    for (const p of todos) {
      expect(c.overlaps(p, 16), p.id).toBe(false);
      expect([0, 1, -1, W, -W, W + 1, W - 1, -W + 1, -W - 1].some((d) => visto[casa(p) + d]), p.id).toBe(true);
    }
    expect(CHESTS.length).toBe(12);
    expect(new Set([...CHESTS, ...BARRELS].map((x) => x.id)).size).toBe(CHESTS.length + BARRELS.length);
  });

  it('o baú dá moedas, poções e uma peça da raridade dele, uma vez só, e continua aberto depois de salvar', () => {
    const c = CHESTS[9]!;
    ir({ x: c.x, y: c.y + 50 });
    expect(w.nearby).toMatchObject({ kind: 'chest', spot: { id: c.id } });
    expect(w.openChest(c.id)).toBe(true); expect(w.openChest(c.id)).toBe(false);
    const caiu = [...w.drops.values()].map((d) => d.content), peca = caiu.find((d) => d.kind === 'item');
    expect(caiu.map((d) => d.kind).sort()).toEqual(['coins', 'item', 'stack']);
    expect(peca?.kind === 'item' && [peca.item.rarity, peca.item.level]).toEqual([c.rarity, c.level]);
    w = novo(w.snapshot());
    expect(w.openChest(c.id)).toBe(false);
  });

  it('o barril fecha o caminho, quebra com um golpe e volta depois do tempo dele', () => {
    const b = BARRELS[0]!;
    expect(w.collision.overlaps(b, 10)).toBe(true);
    ir({ x: b.x, y: b.y + 50 });
    for (let i = 0; i < 60 && w.barrels.has(b); i++) passo({ attack: true, attackPressed: i === 0, aim: b });
    expect(w.barrels.has(b)).toBe(false); expect(w.collision.overlaps(b, 10)).toBe(false);
    const h = w.snapshot();
    expect(novo(h).barrels.has(b)).toBe(false);
    expect(novo({ ...h, clock: h.clock + BARREL.everyMs + 1000 }).barrels.has(b)).toBe(true);
  });
});

describe('missões de outra forma', () => {
  it('pegadas: uma leva à outra, e a ordem não se pula', () => {
    abrir('q-trail', ['q-slimes', 'q-orchard', 'q-goblins']);
    const p = TRAILS.capuz!.points;
    ir(p[5]!); passo(); expect(w.quests.active.get('q-trail')?.[0]).toBe(0);
    p.forEach((at, i) => { ir(at); passo(); expect(w.quests.active.get('q-trail')?.[0]).toBe(i + 1); });
  });

  it('ferro: quem carrega não corre nem viaja, é emboscado, e perde a carga se cair', () => {
    abrir('q-iron', ['q-slimes', 'q-goblins', 'q-quarry']);
    const s = SPOTS.ferro!;
    ir({ x: s.x, y: s.y + 46 }); w.errands.use('ferro');
    expect(w.errands.carrying).toBe(true);
    for (let i = 0; i < 20; i++) passo({ move: { x: 0, y: 1 }, sprint: true });
    expect(w.player.sprinting).toBe(false);
    w.drainEvents();
    // Anda em linha larga, longe de quem já mora ali.
    let emboscadas = 0;
    for (let i = 0; i < CARGO.ambushes + 3; i++) { w.errands['walked'] = CARGO.every; for (let k = 0; k < 30; k++) { ir({ x: 4700, y: 4900 }); passo(); } emboscadas += eventos('errand').filter((e) => e.type === 'errand' && e.kind === 'ambush').length; }
    expect(emboscadas).toBe(CARGO.ambushes);
    w.player.state = 'dead'; w.errands.step();
    expect(w.errands.carrying).toBe(false); expect(w.quests.active.get('q-iron')).toEqual([0, 0]);
  });

  it('moinho: as geleias vão no filtro; sem ninguém para defender ele quebra, e dá para tentar de novo', () => {
    abrir('q-hold', ['q-slimes', 'q-mill', 'q-spring']);
    const s = SPOTS.filtro!;
    ir({ x: s.x, y: s.y + 46 }); w.errands.use('filtro');
    for (let i = 0; i < 120 * 90 && w.errands.hold; i++) { ir({ x: s.x + 700, y: s.y }); passo(); }
    expect(w.errands.hold).toBeNull();
    expect(w.quests.active.get('q-hold')).toEqual([0]);
    ir({ x: s.x, y: s.y + 46 });
    expect(w.errands.use('filtro')).toBe(true); expect(w.errands.hold?.hp).toBe(HOLD.hp);
    // Ir embora também encerra.
    ir({ x: s.x, y: s.y + HOLD.leave + 50 }); passo();
    expect(w.errands.hold).toBeNull();
  });

  it('escolha: aceitar uma remessa fecha a outra, e a torre fica mais vazia conforme a escolhida', () => {
    const antes = ['q-slimes', 'q-orchard', 'q-goblins', 'q-trail', 'q-quarry'], vagas = (id: string) => w.map.spawnAreas.find((a) => a.id === id)?.maxAlive ?? 0;
    const torre = vagas('torre'), arco = vagas('torre-arco');
    abrir('q-arrows', antes);
    expect(w.acceptQuest('q-food')).toBe(false);
    w = novo({ ...w.snapshot(), quests: { active: {}, done: [...antes, 'q-arrows'] } });
    expect([vagas('torre'), vagas('torre-arco')]).toEqual([torre, arco - 1]);
    w = novo({ ...w.snapshot(), quests: { active: {}, done: [...antes, 'q-food'] } });
    expect([vagas('torre'), vagas('torre-arco')]).toEqual([torre - 2, arco]);
  });
});

describe('Grukk', () => {
  it('aceita a missão, ele está no bosque, no nível do duelo, mesmo vencido há pouco; na metade da vida muda e investe', () => {
    const h = w.snapshot();
    w = novo({ ...h, returns: { 'greenfall-01/bosque-chefe': h.clock + 200000 }, quests: { active: {}, done: ['q-slimes', 'q-goblins', 'q-quarry', 'q-tower'] } });
    expect(w.acceptQuest('q-grukk')).toBe(true);
    for (let i = 0; i < 200; i++) { ir({ x: 5000, y: 6000 }); passo(); }
    const g = [...w.enemies.values()].find((e) => e.def.id === 'goblin-captain')!;
    expect(g.actor.level).toBe(12);
    ir({ x: g.actor.pos.x + 90, y: g.actor.pos.y });
    for (let i = 0; i < 60; i++) passo();
    g.actor.hp = g.actor.maxHp * 0.49;
    const visto = new Set<string>();
    for (let i = 0; i < 120 * 12; i++) { w.player.hp = 1e6; passo(); if (g.actor.action) visto.add(g.actor.action.def.id); }
    expect(eventos('phase').length).toBe(1);
    expect(visto.has('goblin.charge')).toBe(true);
  });

  it('o anel é dele: só vem da missão, e protege na segunda metade da vida', () => {
    const rng = new Rng(9);
    for (let i = 0; i < 4000; i++) expect(rollItem(rng, i, 'ring', 12, 'legendary').unique).not.toBe('elo-de-grukk');
    w = novo({ ...w.snapshot(), quests: { active: { 'q-grukk': [1, 1] }, done: ['q-tower'] } });
    const anel = w.finishQuest('q-grukk')?.item;
    expect(anel).toMatchObject({ rarity: 'epic', unique: 'elo-de-grukk' });
    w.player.level = 12; w.refreshStats(); expect(w.equipItem(anel!.uid)).toBe(true);
    const e = w.spawnEnemy(dados.enemies.goblin!, { x: w.player.pos.x + 60, y: w.player.pos.y }), dano = (parte: number) => { let t = 0; for (let i = 0; i < 200; i++) { w.player.maxHp = 1e6; w.player.hp = 1e6 * parte; w.player.invulnerableMs = 0; w.player.state = 'idle'; const a = w.player.hp; w.applyHit(e.actor, w.player, e.def.attacks[0]!.action, 0, null); t += a - w.player.hp; } return t; };
    expect(dano(0.4) / dano(0.9)).toBeCloseTo(0.85, 1);
  });
});

describe('melhorar no ferreiro', () => {
  it('cobra moedas e material, aumenta só o valor principal, aparece no nome e para na terceira', () => {
    const i = rollItem(new Rng(2), 900, 'sword', 5, 'rare'), inv = w.inventory;
    inv.gear.sword = i;
    const antes = mainOf(i).value, outras = JSON.stringify(i.affixes), nome = itemName(i);
    expect(w.upgradeItem(900)).toBe(false);
    inv.coins = 10000; inv.addStack('boar-tusk', 50);
    const gastos: number[] = [];
    for (let n = 1; n <= UPGRADE.max; n++) { const c = inv.coins; expect(w.upgradeItem(900)).toBe(true); gastos.push(c - inv.coins); expect(itemName(i)).toBe(`${nome} +${n}`); }
    expect(w.upgradeItem(900)).toBe(false);
    expect(gastos).toEqual([70, 140, 245]); expect(inv.stacks['boar-tusk']).toBe(50 - 16);
    expect(mainOf(i).value / antes).toBeCloseTo(1.18, 1); expect(JSON.stringify(i.affixes)).toBe(outras);
  });
});

describe('o resto das propostas', () => {
  it('habilidade apertada no meio de um golpe sai quando ele acaba', () => {
    w.player.level = 10; w.refreshStats(); w.mana = w.maxMana;
    for (const p of Object.values(w.arsenal.proficiency)) p.level = 10;
    const id = w.arsenal.equipped(0)?.id;
    expect(id).toBeDefined();
    passo({ attack: true, attackPressed: true, aim: { x: w.player.pos.x + 90, y: w.player.pos.y } });
    passo({ attack: true, skillPressed: 0, aim: { x: w.player.pos.x + 90, y: w.player.pos.y } });
    let saiu = false;
    for (let i = 0; i < 1500 / STEP_MS && !saiu; i++) { passo({ attack: true, aim: { x: w.player.pos.x + 90, y: w.player.pos.y } }); saiu = w.player.action?.def.id === id; }
    expect(saiu).toBe(true);
  });

  it('mais da metade das armas que caem são das três que se leva', () => {
    const rng = new Rng(4), levo: WeaponId[] = ['staff', 'book', 'dagger'];
    let armas = 0, minhas = 0;
    for (let i = 0; i < 30000; i++) for (const c of rollLoot(rng, dados.enemies.goblin!, 0, w.inventory, 0, levo)) if (c.kind === 'item') { const k = c.item.base.split('-')[0]!; if (isWeapon(k as WeaponId)) { armas++; if (levo.includes(k as WeaponId)) minhas++; } }
    expect(armas).toBeGreaterThan(200);
    expect(minhas / armas).toBeGreaterThan(OWN_ARM_CHANCE);
  });

  it('a seta: vai ao que falta fazer, some no meio do rastro e, com tudo pronto, aponta quem recebe', () => {
    const alvo = (id: string) => targetOf(w.quests, QUESTS[id]!, () => mapa(), ['greenfall-01']);
    abrir('q-trail', ['q-slimes', 'q-orchard', 'q-goblins']);
    expect(alvo('q-trail')).toMatchObject(TRAILS.capuz!.points[0]!);
    ir(TRAILS.capuz!.points[0]!); passo();
    expect(alvo('q-trail')).toBeNull();
    abrir('q-iron', ['q-slimes', 'q-goblins', 'q-quarry']);
    expect(alvo('q-iron')).toMatchObject({ x: SPOTS.ferro!.x, y: SPOTS.ferro!.y });
    abrir('q-casco', ['q-slimes', 'q-orchard']);
    w.quests.active.set('q-casco', [1, 1]);
    expect(alvo('q-casco')?.name).toBe('Bram');
  });
  it('dicas: uma de cada vez, na hora, e nunca a mesma depois de aprendida', () => {
    const sabe: string[] = [], l = new Lessons(new Set(), (id) => sabe.push(id)), calmo: Lesson = { moving: false, attacked: false, dodged: false, drank: false, foe: false, threat: false, hp: 1, potions: 3, dtMs: 100 };
    expect(l.update(calmo)).toBe('move');
    for (let i = 0; i < 14; i++) l.update({ ...calmo, moving: true });
    expect(l.update(calmo)).toBeNull();
    expect(l.update({ ...calmo, foe: true })).toBe('attack');
    expect(l.update({ ...calmo, foe: true, threat: true })).toBe('dodge');
    l.update({ ...calmo, dodged: true, attacked: true });
    expect(l.update({ ...calmo, foe: true, threat: true })).toBeNull();
    expect(l.update({ ...calmo, hp: 0.4 })).toBe('potion');
    l.update({ ...calmo, hp: 0.4, drank: true });
    expect(l.update({ ...calmo, hp: 0.2 })).toBeNull();
    expect(sabe.sort()).toEqual(['attack', 'dodge', 'move', 'potion']);
  });

  it('todo inimigo do vale tem aviso do seu tipo, e a morte separa geleia, bicho e gente', () => {
    const e = dados.enemies;
    expect(['slime', 'boar', 'wolf', 'goblin', 'bandit'].map((id) => warnOf(e[id]!, false))).toEqual(['slime', 'boar', 'wolf', 'goblin', 'bandit']);
    expect(warnOf(e['goblin-captain']!, true)).toBe('heavy');
    expect(['slime', 'wolf', 'goblin'].map((id) => bodyOf(e[id]!))).toEqual(['goo', 'beast', 'folk']);
  });
});
