import { WEAPON_IDS, type ItemKind } from '../../shared/types';
import type { LootDef } from '../schema';

/** As oito armas dividem um só peso: nenhuma família torna as outras mais raras. */
const arms = (total: number): Partial<Record<ItemKind, number>> => Object.fromEntries(WEAPON_IDS.map((w) => [w, total / WEAPON_IDS.length]));
const ANY: Partial<Record<ItemKind, number>> = { ...arms(6), helmet: 2, chest: 2, gloves: 2, pants: 2, boots: 2, ring: 1, amulet: 0.8 };
const coins = (id: string, chance: number, min: number, max: number): LootDef => ({ id: `${id}.coins`, chance, min, max, drop: { kind: 'coins' } });
const gear = (id: string, chance: number, pool: Partial<Record<ItemKind, number>>): LootDef => ({ id: `${id}.gear`, chance, min: 1, max: 1, drop: { kind: 'gear', pool } });
const stack = (id: string, item: string, chance: number, max = 1): LootDef => ({ id: `${id}.${item}`, chance, min: 1, max, drop: { kind: 'stack', item } });
const potions = (id: string): LootDef[] => [stack(id, 'potion-health', 0.09), stack(id, 'potion-mana', 0.06)];

/** Saqueador: anda com lâminas e couro roubados, e às vezes com a joia de alguém. */
export const goblinLoot: LootDef[] = [
  coins('goblin', 0.7, 2, 5), gear('goblin', 0.17, { sword: 1.5, dagger: 1.5, hammer: 0.8, spear: 1, bow: 0.8, crossbow: 0.6, staff: 0.4, book: 0.4, helmet: 2, chest: 2, gloves: 2, pants: 2, boots: 2, ring: 1, amulet: 0.7 }),
  stack('goblin', 'goblin-ear', 0.25), stack('goblin', 'leather', 0.16, 2), ...potions('goblin'),
];
/** Engole o que acha pelo caminho: pouca moeda, um anel de vez em quando. */
export const slimeLoot: LootDef[] = [coins('slime', 0.45, 1, 3), gear('slime', 0.11, { ring: 3, amulet: 2, gloves: 1, boots: 1, staff: 0.5, book: 0.5 }), stack('slime', 'slime-gel', 0.45, 2), ...potions('slime')];
/** Bichos não carregam moeda; rendem pele e presa, e o que sobrou da última vítima. */
export const wolfLoot: LootDef[] = [gear('wolf', 0.15, { gloves: 2, boots: 3, pants: 2, chest: 1, bow: 0.8, crossbow: 0.6, spear: 0.6, amulet: 1 }), stack('wolf', 'wolf-pelt', 0.5), stack('wolf', 'leather', 0.2), ...potions('wolf')];
export const boarLoot: LootDef[] = [gear('boar', 0.16, { chest: 2, helmet: 2, pants: 2, hammer: 1, spear: 1 }), stack('boar', 'boar-tusk', 0.5), stack('boar', 'leather', 0.35, 2), ...potions('boar')];
export const banditLoot: LootDef[] = [coins('bandit', 0.8, 3, 7), gear('bandit', 0.19, ANY), stack('bandit', 'bandit-seal', 0.35), stack('bandit', 'leather', 0.12), ...potions('bandit')];

/* Mourning: moeda molhada, seda e ossos. Quem foi gente ainda carrega o que tinha. */
export const toadLoot: LootDef[] = [gear('toad', 0.15, { gloves: 2, boots: 3, pants: 1, ring: 1.5, amulet: 1 }), stack('toad', 'toad-gland', 0.5), ...potions('toad')];
export const spiderLoot: LootDef[] = [gear('spider', 0.16, { gloves: 2, boots: 2, chest: 1, dagger: 1, bow: 1, crossbow: 0.8, amulet: 1.2 }), stack('spider', 'spider-silk', 0.5), ...potions('spider')];
export const drownedLoot: LootDef[] = [coins('drowned', 0.8, 2, 6), gear('drowned', 0.18, ANY), stack('drowned', 'drowned-coin', 0.45), ...potions('drowned')];
export const boneLoot: LootDef[] = [coins('bone', 0.6, 2, 5), gear('bone', 0.19, { ...arms(8), helmet: 2, chest: 2, gloves: 1, pants: 1, ring: 1 }), stack('bone', 'old-bone', 0.45, 2), ...potions('bone')];
export const witchLoot: LootDef[] = [coins('witch', 0.7, 3, 7), gear('witch', 0.2, { staff: 2.5, book: 2.5, dagger: 1, ring: 2, amulet: 2, helmet: 1 }), stack('witch', 'witch-herb', 0.55), stack('witch', 'potion-mana', 0.14), stack('witch', 'potion-health', 0.09)];

/** Parentes mais fortes, no fundo dos mapas: o mesmo que os comuns, com mais peças e um pouco mais do que vale vender. */
export const richer = (loot: readonly LootDef[]): LootDef[] => loot.map((l) => ({ ...l, chance: Math.min(1, l.chance * (l.drop.kind === 'gear' ? 1.35 : 1.2)) }));

/** Elite: uma peça garantida, ao menos incomum, e uma chance boa de rara. `rare`: o tipo de peça rara que só vale a pena buscar nele. */
export const eliteLoot = (trophy: string, rare: Partial<Record<ItemKind, number>> = ANY): LootDef[] => [
  coins(trophy, 1, 18, 30),
  { id: `${trophy}.sure`, chance: 1, min: 1, max: 1, drop: { kind: 'gear', pool: ANY, rarity: 'uncommon' } },
  { id: `${trophy}.rare`, chance: 0.35, min: 1, max: 1, drop: { kind: 'gear', pool: rare, rarity: 'rare' } },
  stack(trophy, trophy, 1, 3), stack(trophy, 'potion-health', 0.6, 2), stack(trophy, 'potion-mana', 0.4),
];

/** Chefe: duas raras garantidas, chance alta de épica e uma pequena de lendária. */
export const bossLoot = (trophy: string): LootDef[] => [
  coins('boss', 1, 60, 90),
  { id: 'boss.rare', chance: 1, min: 2, max: 2, drop: { kind: 'gear', pool: ANY, rarity: 'rare' } },
  { id: 'boss.epic', chance: 0.4, min: 1, max: 1, drop: { kind: 'gear', pool: ANY, rarity: 'epic' } },
  { id: 'boss.legendary', chance: 0.06, min: 1, max: 1, drop: { kind: 'gear', pool: ANY, rarity: 'legendary' } },
  stack('boss', trophy, 1), stack('boss', 'potion-health', 1, 3), stack('boss', 'potion-mana', 1, 2),
];
