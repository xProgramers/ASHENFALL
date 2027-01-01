import type { ClassId, ItemKind } from '../../shared/types';

/** Modelos de equipamento. O nível só decide quando o modelo começa a cair; a força vem do nível do item. */
export interface ItemBase { id: string; kind: ItemKind; name: string; icon: string; from: number; /** Roupa de mago: menos defesa, mana a mais e propriedades próprias (`CLOTH`). */ cloth?: true }

type Five = readonly [string, string, string, string, string];
const FROM = [1, 6, 16, 24, 34] as const;
const tiers = (kind: ItemKind, icon: string, names: Five): ItemBase[] => names.map((name, i) => ({ id: `${icon}-${i + 1}`, kind, name, icon, from: FROM[i] ?? 1 }));
/** Modelos 6 a 10 do mesmo lugar, nos mesmos níveis. */
const cloth = (kind: ItemKind, names: Five): ItemBase[] => names.map((name, i) => ({ id: `${kind}-${i + 6}`, kind, name, icon: kind, from: FROM[i] ?? 1, cloth: true }));

export const ITEM_BASES: Record<string, ItemBase> = Object.fromEntries([
  ...tiers('sword', 'sword', ['Espada Gasta', 'Espada de Ferro', 'Espada de Cavaleiro', 'Espada de Barqueiro', 'Espada Carpideira']),
  ...tiers('dagger', 'dagger', ['Adagas Gastas', 'Adagas de Ferro', 'Adagas de Duelista', 'Adagas de Junco', 'Adagas de Sepultura']),
  ...tiers('hammer', 'hammer', ['Martelo Gasto', 'Martelo de Ferro', 'Martelo de Cerco', 'Martelo de Âncora', 'Martelo de Lápide']),
  ...tiers('spear', 'spear', ['Lança Gasta', 'Lança de Ferro', 'Lança de Torneio', 'Arpão de Mourning', 'Lança de Ossário']),
  ...tiers('bow', 'bow', ['Arco Gasto', 'Arco de Caça', 'Arco Longo', 'Arco de Teixo Negro', 'Arco de Costelas']),
  ...tiers('crossbow', 'crossbow', ['Besta Gasta', 'Besta de Caça', 'Besta de Muralha', 'Besta de Arpão', 'Besta de Cripta']),
  ...tiers('staff', 'staff', ['Cajado Gasto', 'Cajado de Carvalho', 'Cajado de Âmbar', 'Cajado de Cipreste', 'Cajado Pranteador']),
  ...tiers('book', 'book', ['Livro Gasto', 'Livro de Glifos', 'Livro Selado', 'Livro Encharcado', 'Livro dos Afogados']),
  ...tiers('helmet', 'helmet', ['Gorro de Couro', 'Elmo de Ferro', 'Elmo de Cavaleiro', 'Capuz de Barqueiro', 'Elmo Fúnebre']),
  ...tiers('chest', 'chest', ['Gibão de Couro', 'Cota de Malha', 'Peitoral de Aço', 'Casaco Encerado', 'Couraça Fúnebre']),
  ...cloth('helmet', ['Chapéu de Aprendiz', 'Chapéu de Feltro', 'Chapéu de Mago', 'Chapéu de Vigília', 'Chapéu do Pranto']),
  ...cloth('chest', ['Túnica de Aprendiz', 'Túnica de Lã', 'Túnica de Mago', 'Túnica de Vigília', 'Túnica do Pranto']),
  ...tiers('gloves', 'gloves', ['Luvas de Couro', 'Manoplas de Ferro', 'Manoplas de Aço', 'Luvas Enceradas', 'Manoplas Fúnebres']),
  ...tiers('pants', 'pants', ['Calças de Couro', 'Perneiras de Malha', 'Grevas de Aço', 'Calças Enceradas', 'Grevas Fúnebres']),
  ...tiers('boots', 'boots', ['Botas de Couro', 'Botas Reforçadas', 'Botas de Aço', 'Botas de Charco', 'Botas Fúnebres']),
  ...tiers('ring', 'ring', ['Anel de Cobre', 'Anel de Prata', 'Anel de Ouro', 'Anel de Azinhavre', 'Anel de Luto']),
  ...tiers('amulet', 'amulet', ['Amuleto de Osso', 'Amuleto de Prata', 'Amuleto de Âmbar', 'Amuleto de Teia', 'Amuleto de Lágrima']),
].map((b) => [b.id, b]));

/** O que empilha: poções e materiais. Os materiais servirão para fabricar, com a chegada dos artesãos. */
export interface StackDef { id: string; name: string; icon: string; text: string; /** Quanto a loja paga por um. */ value: number; /** Preço na loja, para o que se vende. */ price?: number; potion?: { restores: 'hp' | 'mana'; share: number; ms: number; cooldownMs: number } }
export const STACKS: Record<string, StackDef> = {
  'potion-health': { id: 'potion-health', name: 'Poção de vida', icon: 'potion-health', text: 'Recupera 40% da vida em 3 segundos e corta o veneno.', value: 4, price: 14, potion: { restores: 'hp', share: 0.4, ms: 3000, cooldownMs: 15000 } },
  'potion-mana': { id: 'potion-mana', name: 'Poção de mana', icon: 'potion-mana', text: 'Recupera 60% da mana em 3 segundos.', value: 4, price: 12, potion: { restores: 'mana', share: 0.6, ms: 3000, cooldownMs: 15000 } },
  'goblin-ear': { id: 'goblin-ear', name: 'Orelha de goblin', icon: 'goblin-ear', text: 'Prova de caça. Na vila pagam por isto.', value: 5 },
  leather: { id: 'leather', name: 'Retalho de couro', icon: 'leather', text: 'Material para armaduras leves. Bram compra.', value: 3 },
  'slime-gel': { id: 'slime-gel', name: 'Gelatina de musgo', icon: 'slime-gel', text: 'Base de quase todo remédio de Ilda.', value: 3 },
  'wolf-pelt': { id: 'wolf-pelt', name: 'Pele de lobo', icon: 'leather', text: 'Grossa, cinzenta e valiosa antes do inverno.', value: 7 },
  'boar-tusk': { id: 'boar-tusk', name: 'Presa de javali', icon: 'boar-tusk', text: 'Bram usa como cabo de faca.', value: 7 },
  'bandit-seal': { id: 'bandit-seal', name: 'Selo de cera rubro', icon: 'bandit-seal', text: 'A mesma marca em todos os bandidos da estrada.', value: 9 },
  'oath-shard': { id: 'oath-shard', name: 'Estilhaço do juramento', icon: 'oath-shard', text: 'Um pedaço da espada de Sir Aldric. Ainda morno.', value: 120 },
  'toad-gland': { id: 'toad-gland', name: 'Glândula de sapo', icon: 'toad-gland', text: 'Arde na mão. Osmar tira dela o próprio antídoto.', value: 11 },
  'spider-silk': { id: 'spider-silk', name: 'Seda de aranha', icon: 'spider-silk', text: 'Mais forte que corda. Dalva costura couro com ela.', value: 12 },
  'drowned-coin': { id: 'drowned-coin', name: 'Moeda de afogado', icon: 'drowned-coin', text: 'Posta na boca dos mortos para pagar a travessia. Alguém não aceitou o pagamento.', value: 14 },
  'old-bone': { id: 'old-bone', name: 'Osso entalhado', icon: 'old-bone', text: 'Tem um nome riscado. Em Mourning, todos tinham.', value: 13 },
  'witch-herb': { id: 'witch-herb', name: 'Erva de velório', icon: 'witch-herb', text: 'Só cresce onde alguém chorou. É o que dizem.', value: 15 },
  'mourning-tear': { id: 'mourning-tear', name: 'Lágrima petrificada', icon: 'mourning-tear', text: 'Caiu de Morvana e não chegou a secar.', value: 260 },
};
export const POTIONS = ['potion-health', 'potion-mana'] as const;
export type PotionId = (typeof POTIONS)[number];
export const STARTING_POTIONS: Record<PotionId, number> = { 'potion-health': 3, 'potion-mana': 2 };
/** O que cada classe já veste ao começar, além das armas gastas. */
export const CLASS_GEAR: Partial<Record<ClassId, readonly (readonly ['helmet' | 'chest', string])[]>> = { mage: [['helmet', 'helmet-6'], ['chest', 'chest-6']] };
