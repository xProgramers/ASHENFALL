import { describe, expect, it } from 'vitest';
import { createGameData } from '../../src/data';
import { CAPS } from '../../src/data/balance/attributes';
import { BAG_SIZE, CLOTH, CLOTH_POOL, PITY } from '../../src/data/balance/items';
import { ITEM_BASES } from '../../src/data/items/bases';
import { ITEM_KINDS, RARITIES, type ItemKind, type RarityId } from '../../src/shared/types';
import { Rng } from '../../src/shared/rng';
import { clothMana, mainOf, rollItem, rollRarity, kindOf, type Item } from '../../src/sim/items/item';
import { derive, newHero, zeroAttributes } from '../../src/sim/progression/hero';
import { scaleEnemy } from '../../src/sim/progression/scaling';
import { STEP_MS, World } from '../../src/sim/world/World';
import { arena, Rig } from './helpers';

const rng = new Rng(9);
const make = (r: Rig, kind: ItemKind, rarity: RarityId = 'common', level = 1): Item => rollItem(rng, r.world.inventory.newUid(), kind, level, rarity);
const give = (r: Rig, kind: ItemKind, rarity: RarityId = 'common', level = 1) => { const i = make(r, kind, rarity, level); r.world.inventory.add(i); return i; };
const wear = (r: Rig, kind: ItemKind, rarity: RarityId = 'legendary') => { const i = give(r, kind, rarity); expect(r.world.equipItem(i.uid)).toBe(true); return i; };
const uids = (r: Rig) => [...Object.values(r.world.inventory.gear), ...r.world.inventory.bag].map((i) => i.uid);
const basic = (r: Rig) => { const a = r.world.arsenal.weapon.basicCombo[0]; if (!a) throw new Error('sem golpe'); return a; };
const goblin = createGameData().enemies.goblin;
if (!goblin) throw new Error('sem goblin');

describe('atributos', () => {
  it('três pontos por nível, e nunca mais do que há', () => {
    const r = new Rig();
    expect(r.world.freePoints).toBe(0);
    expect(r.world.spend('str')).toBe(false);
    r.p.level = 4;
    expect(r.world.freePoints).toBe(9);
    expect(r.world.spend('str', 10)).toBe(false);
    expect(r.world.spend('str', -1)).toBe(false);
    const power = r.p.power;
    expect(r.world.spend('str', 9)).toBe(true);
    expect(r.world.freePoints).toBe(0);
    expect(r.p.power).toBeGreaterThan(power * 1.06);
    r.world.resetPoints();
    expect(r.world.freePoints).toBe(9);
  });

  it('cada atributo ajuda a arma certa, na mesma medida', () => {
    const pd = createGameData().player, at = (a: 'str' | 'dex' | 'int', w: 'sword' | 'bow' | 'staff') => derive(pd, 10, { ...zeroAttributes(), [a]: 20 }, {}, w).power;
    expect(at('str', 'sword')).toBeGreaterThan(at('dex', 'sword'));
    expect(at('dex', 'bow')).toBeGreaterThan(at('str', 'bow'));
    expect(at('int', 'staff')).toBeGreaterThan(at('str', 'staff'));
    expect(at('str', 'sword')).toBeCloseTo(at('dex', 'bow'), 5);
    expect(at('int', 'staff')).toBeCloseTo(at('dex', 'bow'), 5);
  });

  it('rendem cada vez menos, e os tetos valem mesmo com tudo num só', () => {
    const pd = createGameData().player, crit = (n: number) => derive(pd, 5, { ...zeroAttributes(), luk: n }, {}, 'sword').crit;
    expect(crit(20) - crit(0)).toBeGreaterThan((crit(80) - crit(60)) * 1.9);
    const all = { str: 9999, dex: 9999, int: 9999, vit: 9999, agi: 9999, luk: 9999 }, s = derive(pd, 100, all, {}, 'sword');
    expect(s.crit).toBe(CAPS.crit);
    expect(s.speed).toBe(CAPS.speed);
    expect([CAPS.crit, CAPS.speed]).toEqual([0.5, 0.25]);
  });

  it('a classe só muda o começo: nenhuma peça é proibida', () => {
    for (const c of ['warrior', 'rogue', 'archer', 'mage'] as const) {
      const w = new World({ map: arena(), data: createGameData(), seed: 1, hero: newHero('sword', c) });
      for (const k of ITEM_KINDS) { const i = rollItem(rng, w.inventory.newUid(), k, 1, 'rare'); w.inventory.add(i); expect(w.equipItem(i.uid), `${c} ${k}`).toBe(true); }
    }
  });
});

describe('mochila', () => {
  it('vestir troca as peças sem criar nem perder nenhuma', () => {
    const r = new Rig(), a = give(r, 'helmet'), b = give(r, 'helmet', 'epic'), before = uids(r).sort();
    r.world.equipItem(a.uid);
    r.world.equipItem(b.uid);
    expect(uids(r).sort()).toEqual(before);
    expect(r.world.inventory.gear.helmet?.uid).toBe(b.uid);
    expect(r.world.equipItem(b.uid)).toBe(false);
    expect(r.world.equipItem(12345)).toBe(false);
    expect(r.world.unequipItem('helmet')).toBe(true);
    expect(r.world.unequipItem('helmet')).toBe(false);
    expect(uids(r).sort()).toEqual(before);
  });

  it('recusa nível alto, lugar errado e tirar a arma', () => {
    const r = new Rig(), high = give(r, 'chest', 'common', 2), boots = give(r, 'boots');
    expect(r.world.equipItem(high.uid)).toBe(false);
    expect(r.world.equipItem(boots.uid, 'helmet')).toBe(false);
    expect(r.world.unequipItem('sword')).toBe(false);
    expect(r.world.inventory.bag).toHaveLength(2);
  });

  it('o segundo anel vai para o outro dedo', () => {
    const r = new Rig(), a = wear(r, 'ring', 'rare'), b = wear(r, 'ring', 'rare');
    expect(r.world.inventory.gear.ring1?.uid).toBe(a.uid);
    expect(r.world.inventory.gear.ring2?.uid).toBe(b.uid);
  });

  it('mochila cheia: nada se perde, e trocar continua possível', () => {
    const r = new Rig(), inv = r.world.inventory;
    wear(r, 'boots', 'common');
    while (!inv.full) give(r, 'boots');
    expect(r.world.unequipItem('boots')).toBe(false);
    expect(r.world.equipItem(inv.bag[0]?.uid ?? -1)).toBe(true);
    expect(inv.bag).toHaveLength(BAG_SIZE);
    r.world.dropAt(r.p.pos, { kind: 'item', item: make(r, 'ring') });
    r.world.dropAt(r.p.pos, { kind: 'coins', amount: 7 });
    r.run(2000);
    expect(r.world.drops.size).toBe(1);
    expect(r.count('bagFull')).toBe(1);
    expect(inv.coins).toBe(7);
    expect(inv.dismantle(inv.bag[3]?.uid ?? -1)).toBeGreaterThan(0);
    r.run(1000);
    expect(r.world.drops.size).toBe(0);
    expect(inv.bag).toHaveLength(BAG_SIZE);
  });

  it('só a arma na mão conta', () => {
    const r = new Rig(), bow = give(r, 'bow', 'epic'), power = r.p.power;
    r.world.equipItem(bow.uid);
    expect(r.p.power).toBe(power);
    r.step({ weaponPressed: 1 }); r.run(50);
    expect(r.world.arsenal.current).toBe('bow');
    expect(r.p.power).not.toBe(power);
  });
});

describe('saque', () => {
  it('goblins deixam coisas, que vêm até quem passa perto', () => {
    const r = new Rig();
    for (let i = 0; i < 40; i++) { const e = r.goblin(500); e.actor.hp = 1; r.world.applyHit(r.p, e.actor, basic(r), 0, null); }
    const dropped = r.world.drops.size;
    expect(dropped).toBeGreaterThan(20);
    r.run(600);
    expect(r.world.drops.size).toBe(dropped);
    r.p.pos = { x: 1500, y: 1000 }; r.run(1500);
    expect(r.world.drops.size).toBe(0);
    expect(r.world.inventory.coins).toBeGreaterThan(20);
    expect(r.count('pickup')).toBe(dropped);
    expect(new Set(uids(r)).size).toBe(uids(r).length);
  });

  it('o que ninguém pega some depois de três minutos', () => {
    const r = new Rig();
    r.world.dropAt({ x: 2000, y: 2000 }, { kind: 'coins', amount: 1 });
    r.run(179000); expect(r.world.drops.size).toBe(1);
    r.run(2000); expect(r.world.drops.size).toBe(0);
  });

  it('raridade segue os pesos, a sorte ajuda e o azar tem limite', () => {
    const g = new Rng(4), share = (find: number, drought: number) => { let n = 0; for (let i = 0; i < 20000; i++) if (RARITIES.indexOf(rollRarity(g, find, drought)) >= 3) n++; return n / 20000; };
    const base = share(0, 0);
    expect(base).toBeGreaterThan(0.018); expect(base).toBeLessThan(0.032);
    expect(share(1, 0)).toBeGreaterThan(base * 1.3);
    expect(share(0, PITY.after + 60)).toBeGreaterThan(base * 6);
    for (let i = 0; i < 500; i++) expect(RARITIES.indexOf(rollRarity(g, 0, 0, 'rare'))).toBeGreaterThanOrEqual(2);
  });

  it('todo lendário tem efeito próprio', () => {
    for (const k of ITEM_KINDS) for (const l of [1, 30]) for (let i = 0; i < 20; i++) { const it = rollItem(rng, 1, k, l, 'legendary'); expect(it.unique, k).toBeTruthy(); expect(kindOf(it)).toBe(k); }
  });
});

describe('inimigos por nível', () => {
  it('ficam mais fortes, e o nível original não muda', () => {
    const pd = createGameData().player;
    let last = scaleEnemy(goblin, 1, pd);
    expect(last).toBe(goblin);
    for (const l of [2, 5, 10, 30, 100]) { const e = scaleEnemy(goblin, l, pd); expect(e.hp).toBeGreaterThan(last.hp); expect(e.power).toBeGreaterThan(last.power); expect(e.xp).toBeGreaterThan(last.xp); last = e; }
  });

  it('a área acompanha o jogador só dentro da própria faixa', () => {
    const area = { id: 'a', enemyId: 'goblin', x: 2400, y: 2400, radius: 100, maxAlive: 1, respawnMs: 1000, levels: { min: 3, max: 10 } };
    const at = (level: number) => new World({ map: arena([], { spawnAreas: [area] }), data: createGameData(), seed: 1, hero: { ...newHero('sword'), level } }).enemies.values().next().value?.actor.level;
    expect([at(1), at(6), at(40)]).toEqual([3, 6, 10]);
  });
});

describe('poções', () => {
  it('recuperam aos poucos, gastam uma e têm recarga', () => {
    const r = new Rig(), left = () => r.world.inventory.stacks['potion-health'];
    r.step({ potionPressed: 'potion-health' });
    expect(r.count('potionDenied')).toBe(1); expect(left()).toBe(3);
    r.p.hp = 20; r.step({ potionPressed: 'potion-health' }); r.run(3100);
    expect(Math.abs(r.p.hp - (20 + r.p.maxHp * 0.4))).toBeLessThan(1.5); expect(left()).toBe(2);
    r.step({ potionPressed: 'potion-health' });
    expect(left()).toBe(2); expect(r.events.at(-1)).toMatchObject({ type: 'potionDenied', reason: 'cooldown' });
  });

  it('não ressuscitam', () => { const r = new Rig(); r.p.hp = 0; r.p.state = 'dead'; r.step({ potionPressed: 'potion-health' }); r.run(500); expect(r.p.hp).toBe(0); });
});

describe('lendários', () => {
  it('Brasa Faminta incendeia', () => {
    const r = new Rig(); wear(r, 'sword');
    r.world.applyHit(r.p, r.goblin(400).actor, basic(r), 0, null); r.run(700);
    expect(r.count('burn')).toBeGreaterThan(0);
  });

  it('Vigília salva uma vez', () => {
    const r = new Rig(); wear(r, 'amulet');
    const g = r.goblin(400); g.actor.power = 99999;
    r.world.applyHit(g.actor, r.p, g.def.attacks[0]!.action, 0, null);
    r.step();
    expect(r.count('saved')).toBe(1); expect(r.p.hp).toBeCloseTo(r.p.maxHp * 0.3, 0);
    r.p.invulnerableMs = 0; r.world.applyHit(g.actor, r.p, g.def.attacks[0]!.action, 0, null);
    expect(r.p.state).toBe('dead');
  });

  it('Mãos do Oleiro: o golpe depois do quinto é crítico', () => {
    const r = new Rig(); wear(r, 'gloves'); r.world.stats.crit = 0;
    const g = r.goblin(400); g.actor.hp = g.actor.maxHp = 1e6;
    for (let i = 0; i < 12; i++) r.world.applyHit(r.p, g.actor, basic(r), 0, null);
    r.step();
    expect(r.events.flatMap((e) => (e.type === 'hit' ? [e.crit] : [])).flatMap((c, i) => (c ? [i + 1] : []))).toEqual([6, 12]);
  });
});

describe('retrato para salvar', () => {
  it('recria o mesmo personagem', () => {
    const r = new Rig(); r.p.level = 5; r.world.spend('vit', 4); wear(r, 'helmet', 'rare'); give(r, 'ring', 'epic');
    r.world.arsenal.gainXp('sword', 200); r.p.pos = { x: 1300, y: 900 }; r.p.hp = 55; r.world.inventory.coins = 42;
    const h = r.world.snapshot(), w = new World({ map: arena(), data: r.world.data, seed: 5, hero: JSON.parse(JSON.stringify(h)) as typeof h });
    expect(w.snapshot()).toEqual(h);
    expect(w.player.pos).toEqual({ x: 1300, y: 900 });
    expect([w.player.maxHp, w.player.power]).toEqual([r.p.maxHp, r.p.power]);
  });

  it('quem salva caído volta de pé no início; posição inválida também', () => {
    const r = new Rig(); r.p.pos = { x: 1500, y: 1500 }; r.p.hp = 0; r.p.state = 'dead';
    const w = new World({ map: arena(), data: createGameData(), seed: 5, hero: r.world.snapshot() });
    expect(w.player.hp).toBe(w.player.maxHp); expect(w.player.pos).toEqual({ x: 1000, y: 1000 });
    const wall = arena([{ kind: 'rect', x: 500, y: 500, w: 100, h: 100, blocksProjectiles: true, blocksSight: true }]);
    expect(new World({ map: wall, data: createGameData(), seed: 5, hero: { ...newHero('sword'), pos: { x: 550, y: 550 } } }).player.pos).toEqual({ x: 1000, y: 1000 });
  });
});

it('velocidade de ataque encurta o golpe básico', () => {
  const time = (haste: number) => { const r = new Rig(); r.world.stats.haste = haste; r.step({ attackPressed: true }); let t = 0; while (r.p.action && t < 3000) { r.step(); t += STEP_MS; } return t; };
  expect(time(0.3)).toBeLessThan(time(0) * 0.85);
});

describe('roupa de mago', () => {
  const piece = (base: string): Item => ({ uid: 1, base, rarity: 'common', level: 10, main: 1, affixes: [] });
  it('troca parte da defesa por mana', () => {
    for (const kind of ['helmet', 'chest'] as const) {
      const metal = mainOf(piece(`${kind}-2`)), cloth = mainOf(piece(`${kind}-7`));
      expect(cloth.stat).toBe('defense'); expect(cloth.value / metal.value).toBeCloseTo(CLOTH.defense, 5);
      expect(clothMana(piece(`${kind}-2`))).toBe(0); expect(clothMana(piece(`${kind}-7`))).toBeGreaterThan(CLOTH.mana[kind]);
    }
    const r = new Rig(), before = r.world.maxMana; r.world.inventory.gear.chest = { ...piece('chest-6'), level: 1 }; r.world.refreshStats(); expect(r.world.maxMana).toBeGreaterThan(before);
  });
  it('só sai quando pedida, na chance pedida, com propriedades de mago, e nunca lendária', () => {
    const rng = new Rng(5), cloth = (share: number, rarity: RarityId = 'epic') => Array.from({ length: 400 }, () => rollItem(rng, 1, 'chest', 20, rarity, share)).filter((i) => ITEM_BASES[i.base]?.cloth);
    expect(cloth(0)).toHaveLength(0); expect(cloth(1, 'legendary')).toHaveLength(0);
    const some = cloth(0.6); expect(some.length / 400).toBeCloseTo(0.6, 1);
    for (const i of some) { expect(i.base).toBe('chest-8'); for (const a of i.affixes) expect(CLOTH_POOL.chest).toContain(a.id); }
    for (let n = 0; n < 50; n++) expect(ITEM_BASES[rollItem(rng, 1, 'boots', 20, 'rare', 1).base]?.cloth).toBeUndefined();
  });
  it('quem começa como mago já veste chapéu e túnica; as outras classes, não', () => {
    expect(newHero('staff', 'mage').inventory.gear).toMatchObject({ helmet: { base: 'helmet-6' }, chest: { base: 'chest-6' } });
    const h = newHero('staff', 'mage').inventory, uids = Object.values(h.gear).map((i) => i.uid); expect(new Set(uids).size).toBe(uids.length); expect(Math.max(...uids)).toBeLessThan(h.nextUid);
    for (const c of ['warrior', 'rogue', 'archer'] as const) expect(newHero('sword', c).inventory.gear.chest).toBeUndefined();
  });
});
