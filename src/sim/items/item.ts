import type { ItemKind, RarityId, SlotId, WeaponId } from '../../shared/types';
import { AFFIX_POOL, AFFIXES, CLOTH, CLOTH_POOL, ELEMENTS, AFFIX_ROLL, ITEM_GROWTH, MAIN, MAIN_ROLL, PITY, RARITY, type AffixId } from '../../data/balance/items';
import { UPGRADE } from '../../data/balance/upgrade';
import { ITEM_BASES, type ItemBase } from '../../data/items/bases';
import { UNIQUES, type UniqueDef } from '../../data/items/uniques';
import { RARITIES, WEAPON_IDS } from '../../shared/types';
import type { Rng } from '../../shared/rng';

/** Um equipamento. Guarda sorteios (perto de 1), não valores: ajustar o balanceamento corrige também os itens já obtidos. */
export interface Item {
  uid: number; base: string; rarity: RarityId; level: number;
  main: number;
  affixes: { id: AffixId; roll: number }[];
  unique?: string;
  /** Melhorias feitas no ferreiro. */
  plus?: number;
}

export const baseOf = (i: Item): ItemBase => {
  const b = ITEM_BASES[i.base];
  if (!b) throw new Error(`Item desconhecido: ${i.base}`);
  return b;
};
export const kindOf = (i: Item): ItemKind => baseOf(i).kind;
export const uniqueOf = (i: Item): UniqueDef | null => (i.unique ? (UNIQUES[i.unique] ?? null) : null);
export const isWeapon = (k: ItemKind): k is WeaponId => (WEAPON_IDS as readonly string[]).includes(k);

/** Quem ascendeu veste peças acima do próprio nível, mas elas valem como se fossem dele. */
export const cappedTo = (i: Item, level: number): Item => (i.level > level ? { ...i, level } : i);

export const growth = (level: number): number => ITEM_GROWTH ** (level - 1);
export const slotsFor = (k: ItemKind): readonly SlotId[] => (k === 'ring' ? ['ring1', 'ring2'] : [k]);

const better = (i: Item): number => 1 + UPGRADE.gain * (i.plus ?? 0);
export function mainOf(i: Item): { stat: 'power' | 'defense' | 'hp' | 'mana'; value: number } {
  const b = baseOf(i), m = MAIN[b.kind];
  return { stat: m.stat, value: m.base * (b.cloth ? CLOTH.defense : 1) * growth(i.level) * RARITY[i.rarity].main * i.main * better(i) };
}
/** A mana que só chapéu e túnica dão, além da defesa. */
export function clothMana(i: Item): number {
  const b = baseOf(i);
  return b.cloth && (b.kind === 'helmet' || b.kind === 'chest') ? CLOTH.mana[b.kind] * growth(i.level) * RARITY[i.rarity].main * i.main * better(i) : 0;
}

export function affixValue(id: AffixId, level: number, roll: number): number {
  const a = AFFIXES[id], v = (a.value + a.perLevel * level) * roll;
  return a.perLevel > 0 ? Math.max(1, Math.round(v)) : Math.round(v * 1000) / 1000;
}

export function itemName(i: Item): string {
  const u = uniqueOf(i), first = i.affixes[0], plus = i.plus ? ` +${i.plus}` : '';
  return `${u ? u.name : first ? `${baseOf(i).name} ${AFFIXES[first.id].suffix}` : baseOf(i).name}${plus}`;
}

/** Moedas ao desmontar. */
export const worth = (i: Item): number => Math.max(1, Math.round((2 + i.level * 0.8) * RARITY[i.rarity].value));

/* ---------- Geração ---------- */

const pick = <T>(rng: Rng, list: readonly (readonly [T, number])[]): T => {
  let r = rng.next() * list.reduce((s, [, w]) => s + w, 0);
  for (const [v, w] of list) if ((r -= w) < 0) return v;
  return (list[list.length - 1] as readonly [T, number])[0];
};

/** `find` aumenta tudo acima de comum; `drought` conta equipamentos seguidos sem épico. */
export function rollRarity(rng: Rng, find: number, drought: number, min: RarityId = 'common'): RarityId {
  const luck = 1 + Math.max(0, drought - PITY.after) * PITY.perDrop;
  const from = RARITIES.indexOf(min);
  return pick(rng, RARITIES.slice(from).map((r) => [r, RARITY[r].weight * (r === 'common' ? 1 : 1 + find) * (r === 'epic' || r === 'legendary' ? luck : 1)] as const));
}

const affixFrom = (id: AffixId): number => { const a = AFFIXES[id]; return 'from' in a ? a.from : 1; };
export const isElement = (id: AffixId): boolean => (ELEMENTS as readonly string[]).includes(id);

/** Entre os lendários da peça que já podem cair neste nível, um qualquer. */
function pickUnique(rng: Rng, kind: ItemKind, level: number): UniqueDef | undefined {
  const all = Object.values(UNIQUES).filter((u) => u.kind === kind && !u.prize && (u.from ?? 1) <= level);
  return all.length > 1 ? all[Math.floor(rng.next() * all.length)] : all[0];
}

/** `cloth`: chance de sair roupa de mago, onde ela existe. */
export function rollItem(rng: Rng, uid: number, kind: ItemKind, level: number, rarity: RarityId, cloth = 0): Item {
  const around = (v: number) => Math.round(rng.range(1 - v, 1 + v) * 1000) / 1000;
  const unique = rarity === 'legendary' ? pickUnique(rng, kind, level) : undefined;
  const all = Object.values(ITEM_BASES).filter((b) => b.kind === kind && b.from <= level);
  // Lendário tem desenho e efeito próprios, e é sempre da peça comum.
  const best = Math.max(...all.map((b) => b.from)), base = pick(rng, all.filter((b) => b.from === best).map((b) => [b, b.cloth ? (unique ? 0 : cloth) : 1 - (unique ? 0 : all.some((o) => o.cloth) ? cloth : 0)] as const));
  let pool = ((base.cloth && CLOTH_POOL[kind]) || AFFIX_POOL[kind]).filter((a) => affixFrom(a) <= level);
  const affixes: Item['affixes'] = [];
  for (let n = RARITY[rarity].affixes; n > 0 && pool.length; n--) {
    const id = pool.splice(Math.floor(rng.next() * pool.length), 1)[0] as AffixId;
    if (isElement(id)) pool = pool.filter((a) => !isElement(a));
    affixes.push({ id, roll: around(AFFIX_ROLL) });
  }
  return { uid, base: base.id, rarity, level, main: around(MAIN_ROLL), affixes, ...(unique ? { unique: unique.id } : {}) };
}
