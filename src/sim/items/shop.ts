import { BUY_FACTOR, STOCK } from '../../data/balance/shop';
import { ITEM_KINDS, type ItemKind, type WeaponId } from '../../shared/types';
import type { Rng } from '../../shared/rng';
import type { Inventory } from './Inventory';
import { isWeapon, rollItem, worth, type Item } from './item';

/** Vitrine do ferreiro. `until`: hora do relógio do personagem em que ela troca. */
export interface ShopState { level: number; until: number; items: Item[] }

export const priceOf = (i: Item): number => worth(i) * BUY_FACTOR;
export const isStale = (s: ShopState | null, level: number, clock: number): boolean => !s || clock >= s.until || level - s.level >= STOCK.levelGap;

/** Sempre as armas que o personagem leva nas teclas, e peças variadas, no nível dele. */
export function rollStock(rng: Rng, inv: Inventory, level: number, clock: number, arms: readonly WeaponId[], cloth = 0): ShopState {
  const rest: ItemKind[] = ITEM_KINDS.filter((k) => !isWeapon(k)), kinds: ItemKind[] = [...arms];
  while (kinds.length < STOCK.size && rest.length) kinds.push(rest.splice(Math.floor(rng.next() * rest.length), 1)[0] as ItemKind);
  return {
    level, until: clock + STOCK.everyMs,
    items: kinds.map((k) => { const r = rng.next() * 100; return rollItem(rng, inv.newUid(), k, level, r < STOCK.rarity.rare ? 'rare' : r < STOCK.rarity.rare + STOCK.rarity.uncommon ? 'uncommon' : 'common', cloth); }),
  };
}
