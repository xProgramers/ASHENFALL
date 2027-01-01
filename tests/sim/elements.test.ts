import { describe, expect, it } from 'vitest';
import { createGameData } from '../../src/data';
import { AFFIXES, ELEMENT, ELEMENTS, type AffixId } from '../../src/data/balance/items';
import { UNIQUES } from '../../src/data/items/uniques';
import type { ActionDef } from '../../src/data/schema';
import { ITEM_KINDS, type ItemKind } from '../../src/shared/types';
import { Rng } from '../../src/shared/rng';
import { isElement, isWeapon, rollItem } from '../../src/sim/items/item';
import { Rig } from './helpers';

const venom: ActionDef = {
  id: 'teste.veneno', name: 'Veneno', clip: 'cast', windupMs: 1, activeMs: 1, recoveryMs: 1, strikes: 1, lunge: 0, moveScale: 0, manaCost: 0, cooldownMs: 0, telegraph: false,
  effect: { kind: 'arc', range: 60, angleDeg: 90, damage: 0.1, knockback: 0, staggerMs: 0, hitstopMs: 0, poison: { damage: 1, ms: 5000 } },
} as ActionDef;
const sting = (r: Rig) => { const g = r.goblin(60); g.def.attacks.length = 0; r.world.applyHit(g.actor, r.p, venom, 0, null); return g; };
/** Peça feita à mão, com as propriedades pedidas. */
const wear = (r: Rig, kind: ItemKind, affixes: AffixId[], unique?: string) => {
  const it = rollItem(new Rng(1), r.world.inventory.newUid(), kind, 1, 'common');
  it.affixes = affixes.map((id) => ({ id, roll: 1 }));
  if (unique) it.unique = unique;
  r.world.inventory.add(it); expect(r.world.equipItem(it.uid)).toBe(true);
};
const strike = (r: Rig) => { const g = r.goblin(60), a = r.world.arsenal.weapon.basicCombo[0]; if (!a) throw new Error('sem golpe'); g.def.attacks.length = 0; r.world.applyHit(r.p, g.actor, a, 0, null); return g.actor; };

describe('veneno no jogador', () => {
  it('fere aos poucos, soma até cinco doses e acaba', () => {
    const r = new Rig();
    for (let i = 0; i < 8; i++) sting(r);
    expect(r.p.poison?.doses).toHaveLength(5);
    const hp = r.p.hp; r.p.maxHp = r.p.hp = 9999; expect(hp).toBeGreaterThan(0);
    r.run(6000);
    expect(r.count('poison')).toBe(5);
    expect(r.p.poison).toBeNull();
  });
  it('poção de vida corta', () => {
    const r = new Rig(); sting(r); r.p.hp = r.p.maxHp / 2;
    r.world.inventory.addStack('potion-health', 1);
    expect(r.world.drink('potion-health')).toBe(true);
    expect(r.p.poison).toBeNull();
  });
  it('resistência diminui, e o Manto da Carpideira anula', () => {
    const plain = new Rig(), warded = new Rig(), immune = new Rig();
    wear(warded, 'boots', ['ward']); wear(immune, 'chest', [], 'manto-da-carpideira');
    for (const r of [plain, warded, immune]) sting(r);
    expect(warded.p.poison?.doses[0]?.perTick).toBeCloseTo((plain.p.poison?.doses[0]?.perTick ?? 0) * (1 - AFFIXES.ward.value));
    expect(immune.p.poison).toBeNull();
  });
  it('golpe sem tranco não interrompe nem dá respiro', () => {
    const r = new Rig(); sting(r);
    expect(r.p.invulnerableMs).toBe(0); expect(r.p.state).not.toBe('stagger');
  });
});

describe('elementos nas armas', () => {
  it('só caem a partir do nível 21, só em armas, e no máximo um por peça', () => {
    const rng = new Rng(5); let seen = 0;
    for (const kind of ITEM_KINDS) for (const level of [1, 20, 21, 40]) for (let i = 0; i < 150; i++) {
      const n = rollItem(rng, i, kind, level, 'epic').affixes.filter((a) => isElement(a.id)).length;
      expect(n, `${kind} ${level}`).toBeLessThanOrEqual(level < 21 || !isWeapon(kind) ? 0 : 1); seen += n;
    }
    expect(seen).toBeGreaterThan(300);
  });
  it('cada um deixa a própria marca', () => {
    const hit = (id: (typeof ELEMENTS)[number]) => { const r = new Rig(); wear(r, 'sword', [id]); return strike(r); };
    expect(hit('flame').burn).not.toBeNull();
    expect(hit('venom').poison?.doses).toHaveLength(1);
    expect(hit('frost').slow?.scale).toBeCloseTo(1 - AFFIXES.frost.value);
    const r = new Rig(); wear(r, 'sword', ['storm']); for (let i = 0; i < 200; i++) strike(r);
    const share = r.world.drainEvents().filter((e) => e.type === 'bite' && e.kind === 'shock').length / 200;
    expect(Math.abs(share - ELEMENT.storm.chance)).toBeLessThan(0.08);
  });
  it('lendários de Mourning só caem na faixa deles', () => {
    const rng = new Rng(8), found = new Set<string>();
    for (const kind of ITEM_KINDS) for (const level of [20, 30]) for (let i = 0; i < 60; i++) { const u = rollItem(rng, i, kind, level, 'legendary').unique; if (!u) throw new Error(kind); expect((UNIQUES[u]?.from ?? 1) <= level).toBe(true); found.add(u); }
    expect(found.size).toBe(Object.values(UNIQUES).filter((u) => !u.prize).length);
  });
  it('Lágrima de Morvana prende no crítico; Presa da Viúva envenena', () => {
    const data = createGameData(), r = new Rig(undefined, 1, data);
    wear(r, 'dagger', [], 'presa-da-viuva'); r.world.arsenal.unlockAll();
    const a = data.weapons.dagger.basicCombo[0], g = r.goblin(60); if (!a) throw new Error('sem golpe');
    r.world.applyHit(r.p, g.actor, a, 0, null);
    expect(g.actor.poison?.doses).toHaveLength(1);
    wear(r, 'staff', [], 'lagrima-de-morvana');
    const s = data.weapons.staff.skills.find((k) => k.action.effect.kind === 'projectile'); if (!s) throw new Error('sem feitiço');
    const e = s.action.effect; const sure = { ...s.action, effect: { ...e, sureCrit: true } } as ActionDef, h = r.goblin(80);
    r.world.applyHit(r.p, h.actor, sure, 0, null);
    expect(h.actor.slow?.scale).toBe(0);
  });
});
