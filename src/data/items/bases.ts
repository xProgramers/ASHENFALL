import type { ItemKind, WeaponLook } from '../../shared/types';

/** Modelos de equipamento. O nível só decide quando o modelo começa a cair; a força vem do nível do item. */
export interface ItemBase { id: string; kind: ItemKind; name: string; icon: string; from: number; look?: WeaponLook }

const tiers = (kind: ItemKind, icon: string, names: readonly [string, string, string], look?: WeaponLook): ItemBase[] =>
  names.map((name, i) => ({ id: `${icon}-${i + 1}`, kind, name, icon, from: [1, 6, 16][i] ?? 1, ...(look ? { look } : {}) }));

export const ITEM_BASES: Record<string, ItemBase> = Object.fromEntries([
  ...tiers('sword', 'sword', ['Espada Gasta', 'Espada de Ferro', 'Espada de Cavaleiro'], 'sword'),
  ...tiers('sword', 'dagger', ['Adagas Gastas', 'Adagas de Ferro', 'Presas Gêmeas'], 'dagger'),
  ...tiers('bow', 'bow', ['Arco Gasto', 'Arco de Caça', 'Arco Longo'], 'bow'),
  ...tiers('staff', 'staff', ['Cajado Gasto', 'Cajado de Carvalho', 'Cajado de Âmbar'], 'staff'),
  ...tiers('helmet', 'helmet', ['Gorro de Couro', 'Elmo de Ferro', 'Elmo de Cavaleiro']),
  ...tiers('chest', 'chest', ['Gibão de Couro', 'Cota de Malha', 'Peitoral de Aço']),
  ...tiers('gloves', 'gloves', ['Luvas de Couro', 'Manoplas de Ferro', 'Manoplas de Aço']),
  ...tiers('pants', 'pants', ['Calças de Couro', 'Perneiras de Malha', 'Grevas de Aço']),
  ...tiers('boots', 'boots', ['Botas de Couro', 'Botas Reforçadas', 'Botas de Aço']),
  ...tiers('ring', 'ring', ['Anel de Cobre', 'Anel de Prata', 'Anel de Ouro']),
  ...tiers('amulet', 'amulet', ['Amuleto de Osso', 'Amuleto de Prata', 'Amuleto de Âmbar']),
].map((b) => [b.id, b]));

/** O que empilha: poções e materiais. Os materiais servirão para fabricar, com a chegada dos artesãos. */
export interface StackDef { id: string; name: string; icon: string; text: string; potion?: { restores: 'hp' | 'mana'; share: number; ms: number; cooldownMs: number } }
export const STACKS: Record<string, StackDef> = {
  'potion-health': { id: 'potion-health', name: 'Poção de vida', icon: 'potion-health', text: 'Recupera 40% da vida em 3 segundos.', potion: { restores: 'hp', share: 0.4, ms: 3000, cooldownMs: 15000 } },
  'potion-mana': { id: 'potion-mana', name: 'Poção de mana', icon: 'potion-mana', text: 'Recupera 60% da mana em 3 segundos.', potion: { restores: 'mana', share: 0.6, ms: 3000, cooldownMs: 15000 } },
  'goblin-ear': { id: 'goblin-ear', name: 'Orelha de goblin', icon: 'goblin-ear', text: 'Prova de caça. Alguém na vila deve pagar por isto.' },
  leather: { id: 'leather', name: 'Retalho de couro', icon: 'leather', text: 'Material para fabricar armaduras leves.' },
};
export const POTIONS = ['potion-health', 'potion-mana'] as const;
export type PotionId = (typeof POTIONS)[number];
export const STARTING_POTIONS: Record<PotionId, number> = { 'potion-health': 3, 'potion-mana': 2 };
