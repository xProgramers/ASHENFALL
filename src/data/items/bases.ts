import type { ItemKind } from '../../shared/types';

/** Modelos de equipamento. O nível só decide quando o modelo começa a cair; a força vem do nível do item. */
export interface ItemBase { id: string; kind: ItemKind; name: string; icon: string; from: number }

const tiers = (kind: ItemKind, icon: string, names: readonly [string, string, string]): ItemBase[] =>
  names.map((name, i) => ({ id: `${icon}-${i + 1}`, kind, name, icon, from: [1, 6, 16][i] ?? 1 }));

export const ITEM_BASES: Record<string, ItemBase> = Object.fromEntries([
  ...tiers('sword', 'sword', ['Espada Gasta', 'Espada de Ferro', 'Espada de Cavaleiro']),
  ...tiers('dagger', 'dagger', ['Adagas Gastas', 'Adagas de Ferro', 'Adagas de Duelista']),
  ...tiers('hammer', 'hammer', ['Martelo Gasto', 'Martelo de Ferro', 'Martelo de Cerco']),
  ...tiers('spear', 'spear', ['Lança Gasta', 'Lança de Ferro', 'Lança de Torneio']),
  ...tiers('bow', 'bow', ['Arco Gasto', 'Arco de Caça', 'Arco Longo']),
  ...tiers('crossbow', 'crossbow', ['Besta Gasta', 'Besta de Caça', 'Besta de Muralha']),
  ...tiers('staff', 'staff', ['Cajado Gasto', 'Cajado de Carvalho', 'Cajado de Âmbar']),
  ...tiers('book', 'book', ['Livro Gasto', 'Livro de Glifos', 'Livro Selado']),
  ...tiers('helmet', 'helmet', ['Gorro de Couro', 'Elmo de Ferro', 'Elmo de Cavaleiro']),
  ...tiers('chest', 'chest', ['Gibão de Couro', 'Cota de Malha', 'Peitoral de Aço']),
  ...tiers('gloves', 'gloves', ['Luvas de Couro', 'Manoplas de Ferro', 'Manoplas de Aço']),
  ...tiers('pants', 'pants', ['Calças de Couro', 'Perneiras de Malha', 'Grevas de Aço']),
  ...tiers('boots', 'boots', ['Botas de Couro', 'Botas Reforçadas', 'Botas de Aço']),
  ...tiers('ring', 'ring', ['Anel de Cobre', 'Anel de Prata', 'Anel de Ouro']),
  ...tiers('amulet', 'amulet', ['Amuleto de Osso', 'Amuleto de Prata', 'Amuleto de Âmbar']),
].map((b) => [b.id, b]));

/** O que empilha: poções e materiais. Os materiais servirão para fabricar, com a chegada dos artesãos. */
export interface StackDef { id: string; name: string; icon: string; text: string; /** Quanto a loja paga por um. */ value: number; /** Preço na loja, para o que se vende. */ price?: number; potion?: { restores: 'hp' | 'mana'; share: number; ms: number; cooldownMs: number } }
export const STACKS: Record<string, StackDef> = {
  'potion-health': { id: 'potion-health', name: 'Poção de vida', icon: 'potion-health', text: 'Recupera 40% da vida em 3 segundos.', value: 4, price: 14, potion: { restores: 'hp', share: 0.4, ms: 3000, cooldownMs: 15000 } },
  'potion-mana': { id: 'potion-mana', name: 'Poção de mana', icon: 'potion-mana', text: 'Recupera 60% da mana em 3 segundos.', value: 4, price: 12, potion: { restores: 'mana', share: 0.6, ms: 3000, cooldownMs: 15000 } },
  'goblin-ear': { id: 'goblin-ear', name: 'Orelha de goblin', icon: 'goblin-ear', text: 'Prova de caça. Na vila pagam por isto.', value: 5 },
  leather: { id: 'leather', name: 'Retalho de couro', icon: 'leather', text: 'Material para armaduras leves. Bram compra.', value: 3 },
  'slime-gel': { id: 'slime-gel', name: 'Gelatina de musgo', icon: 'slime-gel', text: 'Base de quase todo remédio de Ilda.', value: 3 },
  'wolf-pelt': { id: 'wolf-pelt', name: 'Pele de lobo', icon: 'leather', text: 'Grossa, cinzenta e valiosa antes do inverno.', value: 7 },
  'boar-tusk': { id: 'boar-tusk', name: 'Presa de javali', icon: 'boar-tusk', text: 'Bram usa como cabo de faca.', value: 7 },
  'bandit-seal': { id: 'bandit-seal', name: 'Selo de cera rubro', icon: 'bandit-seal', text: 'A mesma marca em todos os bandidos da estrada.', value: 9 },
  'oath-shard': { id: 'oath-shard', name: 'Estilhaço do juramento', icon: 'oath-shard', text: 'Um pedaço da espada de Sir Aldric. Ainda morno.', value: 120 },
};
export const POTIONS = ['potion-health', 'potion-mana'] as const;
export type PotionId = (typeof POTIONS)[number];
export const STARTING_POTIONS: Record<PotionId, number> = { 'potion-health': 3, 'potion-mana': 2 };
