import type { ItemKind, WeaponId } from '../../shared/types';
import { OWN_ARM_CHANCE } from '../../data/balance/items';
import type { EnemyDef } from '../../data/schema';
import type { Rng } from '../../shared/rng';
import type { DropContent } from '../types';
import type { Inventory } from './Inventory';
import { isWeapon, rollItem, rollRarity } from './item';

/** Sorteia cada linha da tabela do inimigo. O nível dele é o nível do que cai. `arms`: as armas das teclas, que caem mais. */
export function rollLoot(rng: Rng, def: Pick<EnemyDef, 'level' | 'loot'>, find: number, inv: Inventory, cloth = 0, arms: readonly WeaponId[] = []): DropContent[] {
  const out: DropContent[] = [];
  for (const row of def.loot) {
    if (def.level < (row.minLevel ?? 1) || def.level > (row.maxLevel ?? 100) || rng.next() >= row.chance) continue;
    const n = row.min + Math.floor(rng.next() * (row.max - row.min + 1)), d = row.drop;
    if (d.kind === 'coins') out.push({ kind: 'coins', amount: Math.round(n * (1 + (def.level - 1) * 0.25)) });
    else if (d.kind === 'stack') out.push({ kind: 'stack', id: d.item, amount: n });
    else for (let i = 0; i < n; i++) {
      const pool = Object.entries(d.pool) as [ItemKind, number][];
      let r = rng.next() * pool.reduce((s, [, w]) => s + w, 0), kind = pool[0]?.[0] ?? 'ring';
      for (const [k, w] of pool) { kind = k; if ((r -= w) < 0) break; }
      const mine = isWeapon(kind) ? arms.filter((a) => (d.pool[a] ?? 0) > 0) : [];
      if (mine.length && rng.next() < OWN_ARM_CHANCE) kind = mine[Math.floor(rng.next() * mine.length)] ?? kind;
      const rarity = rollRarity(rng, find, inv.drought, d.rarity);
      inv.drought = rarity === 'epic' || rarity === 'legendary' ? 0 : inv.drought + 1;
      out.push({ kind: 'item', item: rollItem(rng, inv.newUid(), kind, def.level, rarity, cloth) });
    }
  }
  return out;
}
