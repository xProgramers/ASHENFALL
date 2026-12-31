import type { LootDef } from '../schema';

/** Saqueador: anda com lâminas e couro roubados, e às vezes com a joia de alguém. */
export const goblinLoot: LootDef[] = [
  { id: 'goblin.coins', chance: 0.7, min: 2, max: 5, drop: { kind: 'coins' } },
  { id: 'goblin.gear', chance: 0.17, min: 1, max: 1, drop: { kind: 'gear', pool: { sword: 3, bow: 2, staff: 2, helmet: 2, chest: 2, gloves: 2, pants: 2, boots: 2, ring: 1, amulet: 0.7 } } },
  { id: 'goblin.ear', chance: 0.25, min: 1, max: 1, drop: { kind: 'stack', item: 'goblin-ear' } },
  { id: 'goblin.leather', chance: 0.16, min: 1, max: 2, drop: { kind: 'stack', item: 'leather' } },
  { id: 'goblin.health', chance: 0.09, min: 1, max: 1, drop: { kind: 'stack', item: 'potion-health' } },
  { id: 'goblin.mana', chance: 0.06, min: 1, max: 1, drop: { kind: 'stack', item: 'potion-mana' } },
];
