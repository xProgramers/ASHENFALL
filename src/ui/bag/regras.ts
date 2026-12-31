import type { ItemKind, SlotId } from '../../shared/types';
import { RARITIES, WEAPON_IDS } from '../../shared/types';
import type { HeroView, ItemView } from '../store';

/** O que está sob o cursor, em foco ou fixado. */
export type Picked = { from: 'bag'; uid: number } | { from: 'gear'; slot: SlotId } | { from: 'stack'; id: string };
export const same = (a: Picked | null, b: Picked | null): boolean => JSON.stringify(a) === JSON.stringify(b);
export const exists = (p: Picked | null, v: HeroView): p is Picked => p !== null && (p.from === 'bag' ? v.bag.some((i) => i.uid === p.uid) : p.from === 'gear' ? !!v.gear[p.slot] : v.stacks.some((s) => s.id === p.id));

export const isWeapon = (id: string): boolean => (WEAPON_IDS as readonly string[]).includes(id);
const JEWELS: readonly ItemKind[] = ['ring', 'amulet'];
export type Filter = 'all' | 'weapon' | 'armor' | 'jewel';
export const FILTERS: { id: Filter; label: string }[] = [{ id: 'all', label: 'Tudo' }, { id: 'weapon', label: 'Armas' }, { id: 'armor', label: 'Armaduras' }, { id: 'jewel', label: 'Joias' }];
export type Sort = 'recent' | 'gain' | 'rarity' | 'level';
export const SORTS: { id: Sort; label: string }[] = [{ id: 'recent', label: 'Recentes' }, { id: 'gain', label: 'Melhores' }, { id: 'rarity', label: 'Raridade' }, { id: 'level', label: 'Nível' }];

/** Diferença menor que isto não conta como melhora. */
const GAIN = 0.002;
const best = (i: ItemView) => Math.max(...i.compare.map((c) => c.gain), -Infinity);
export const upgrade = (i: ItemView): boolean => !i.locked && best(i) > GAIN;
const rank = (i: ItemView) => RARITIES.indexOf(i.rarity);
const fits = (i: ItemView, f: Filter) => f === 'all' || f === (isWeapon(i.kind) ? 'weapon' : JEWELS.includes(i.kind) ? 'jewel' : 'armor');

const ORDER: Record<Sort, (a: ItemView, b: ItemView) => number> = {
  recent: (a, b) => b.uid - a.uid,
  gain: (a, b) => Number(a.locked) - Number(b.locked) || best(b) - best(a),
  rarity: (a, b) => rank(b) - rank(a) || b.level - a.level,
  level: (a, b) => b.level - a.level || rank(b) - rank(a),
};
export const listed = (bag: ItemView[], filter: Filter, sort: Sort): ItemView[] => bag.filter((i) => fits(i, filter)).sort((a, b) => ORDER[sort](a, b) || b.uid - a.uid);
/** Comuns e incomuns que não melhoram nada: o que se desmonta em grupo. */
export const junkOf = (bag: ItemView[]): ItemView[] => bag.filter((i) => rank(i) <= 1 && !i.locked && !upgrade(i));
