import type { ItemKind, RarityId } from '../../shared/types';

/** Cada nível de item vale 2,5% a mais que o anterior. */
export const ITEM_GROWTH = 1.025;
/** Variação do valor principal e das propriedades. */
export const MAIN_ROLL = 0.05, AFFIX_ROLL = 0.15;
export const BAG_SIZE = 40;
export const DROP_LIFE_MS = 180000;
/** De cada arma que cai, a chance de ela ser trocada por uma das três famílias que o personagem leva nas teclas, se o inimigo puder deixá-la. Somada à sorte normal, mais da metade serve. */
export const OWN_ARM_CHANCE = 0.5;

/** Quantas propriedades cada raridade tem, e o peso no sorteio. */
export const RARITY: Record<RarityId, { name: string; affixes: number; weight: number; /** Multiplica o valor principal. */ main: number; value: number }> = {
  common: { name: 'Comum', affixes: 0, weight: 60, main: 1, value: 1 },
  uncommon: { name: 'Incomum', affixes: 1, weight: 28, main: 1.01, value: 2 },
  rare: { name: 'Raro', affixes: 2, weight: 9.5, main: 1.02, value: 5 },
  epic: { name: 'Épico', affixes: 3, weight: 2.2, main: 1.03, value: 14 },
  legendary: { name: 'Lendário', affixes: 3, weight: 0.3, main: 1.08, value: 40 },
};

/** Proteção contra azar: depois de tantos equipamentos sem um épico, a chance dele (e do lendário) cresce a cada novo. */
export const PITY = { after: 30, perDrop: 0.15 };

/** Valor principal de um item comum de nível 1. */
const arm = { stat: 'power', base: 12 } as const;
export const MAIN: Record<ItemKind, { stat: 'power' | 'defense' | 'hp' | 'mana'; base: number }> = {
  sword: arm, dagger: arm, hammer: arm, spear: arm, bow: arm, crossbow: arm, staff: arm, book: arm,
  helmet: { stat: 'defense', base: 3 }, chest: { stat: 'defense', base: 5 }, gloves: { stat: 'defense', base: 2 },
  pants: { stat: 'defense', base: 4 }, boots: { stat: 'defense', base: 2 },
  ring: { stat: 'hp', base: 8 }, amulet: { stat: 'mana', base: 6 },
};

/** Roupa de mago (chapéu e túnica). `defense`: parte da defesa da peça comum que ela mantém. `mana`: mana de uma peça comum de nível 1, que cresce como o resto.
 *  `share`: chance de a peça sorteada para cabeça ou peito ser de pano, para quem leva ou não cajado ou livro nas teclas. */
export const CLOTH = { defense: 0.6, mana: { helmet: 5, chest: 8 }, share: { caster: 0.6, other: 0.15 } } as const;

/** Propriedades. `value` é uma fração, exceto nos atributos, que valem pontos e crescem com o nível. */
export const AFFIXES = {
  str: { name: 'Força', suffix: 'do Urso', value: 3, perLevel: 0.12 },
  dex: { name: 'Destreza', suffix: 'do Falcão', value: 3, perLevel: 0.12 },
  int: { name: 'Inteligência', suffix: 'da Coruja', value: 3, perLevel: 0.12 },
  vit: { name: 'Vitalidade', suffix: 'do Carvalho', value: 3, perLevel: 0.12 },
  agi: { name: 'Agilidade', suffix: 'da Lebre', value: 3, perLevel: 0.12 },
  luk: { name: 'Sorte', suffix: 'do Corvo', value: 3, perLevel: 0.12 },
  damage: { name: 'Dano', suffix: 'da Fúria', value: 0.04, perLevel: 0 },
  crit: { name: 'Chance de crítico', suffix: 'da Precisão', value: 0.02, perLevel: 0 },
  critDamage: { name: 'Dano crítico', suffix: 'da Ruína', value: 0.1, perLevel: 0 },
  haste: { name: 'Velocidade de ataque', suffix: 'do Vento', value: 0.03, perLevel: 0 },
  hpPct: { name: 'Vida máxima', suffix: 'da Muralha', value: 0.05, perLevel: 0 },
  defensePct: { name: 'Defesa', suffix: 'do Ferro', value: 0.06, perLevel: 0 },
  manaPct: { name: 'Mana máxima', suffix: 'da Fonte', value: 0.08, perLevel: 0 },
  manaRegenPct: { name: 'Regeneração de mana', suffix: 'da Maré', value: 0.1, perLevel: 0 },
  cooldown: { name: 'Redução de recarga', suffix: 'do Eco', value: 0.03, perLevel: 0 },
  speed: { name: 'Velocidade de movimento', suffix: 'do Viajante', value: 0.03, perLevel: 0 },
  dodge: { name: 'Recarga da esquiva', suffix: 'da Sombra', value: 0.08, perLevel: 0 },
  find: { name: 'Sorte no saque', suffix: 'do Saqueador', value: 0.08, perLevel: 0 },
  // Elementos: só em armas, no máximo um por arma, e só a partir de Mourning. Valem para os ataques básicos.
  flame: { name: 'Fogo', suffix: 'das Cinzas', value: 0.16, perLevel: 0, from: 21 },
  frost: { name: 'Gelo', suffix: 'da Geada', value: 0.2, perLevel: 0, from: 21 },
  venom: { name: 'Veneno', suffix: 'da Víbora', value: 0.07, perLevel: 0, from: 21 },
  storm: { name: 'Raio', suffix: 'da Tempestade', value: 0.3, perLevel: 0, from: 21 },
  ward: { name: 'Resistência a veneno e fogo', suffix: 'do Exorcista', value: 0.15, perLevel: 0, from: 21 },
} as const;
export const ELEMENTS = ['flame', 'frost', 'venom', 'storm'] as const;
/** Quanto dura cada elemento, e a chance do raio. */
export const ELEMENT = { flame: { ms: 2000 }, frost: { ms: 1500 }, venom: { ms: 4000 }, storm: { chance: 0.15 } } as const;
export type AffixId = keyof typeof AFFIXES;

const ATTR = ['str', 'dex', 'int', 'vit', 'agi', 'luk'] as const;
const PHYSICAL = [...ATTR, 'damage', 'crit', 'critDamage', 'haste', ...ELEMENTS] as const, MAGIC = [...ATTR, 'damage', 'crit', 'manaRegenPct', 'cooldown', ...ELEMENTS] as const;
/** O que cada peça pode ter. Os bônus fortes ficam em poucas peças, para não se somarem em todas. */
export const AFFIX_POOL: Record<ItemKind, readonly AffixId[]> = {
  sword: PHYSICAL, dagger: PHYSICAL, hammer: PHYSICAL, spear: PHYSICAL, bow: PHYSICAL, crossbow: PHYSICAL, staff: MAGIC, book: MAGIC,
  helmet: [...ATTR, 'hpPct', 'defensePct', 'cooldown', 'manaPct'], chest: [...ATTR, 'hpPct', 'defensePct', 'manaPct', 'ward'],
  gloves: [...ATTR, 'damage', 'crit', 'haste', 'defensePct'], pants: [...ATTR, 'hpPct', 'defensePct', 'dodge'], boots: [...ATTR, 'speed', 'dodge', 'defensePct', 'ward'],
  ring: [...ATTR, 'damage', 'crit', 'critDamage', 'find', 'manaRegenPct'], amulet: [...ATTR, 'damage', 'hpPct', 'cooldown', 'find', 'manaPct', 'ward'],
};
/** O que chapéu e túnica podem ter no lugar da lista de elmo e peitoral. */
export const CLOTH_POOL: Partial<Record<ItemKind, readonly AffixId[]>> = {
  helmet: ['int', 'vit', 'agi', 'luk', 'hpPct', 'cooldown', 'manaPct', 'manaRegenPct'], chest: ['int', 'vit', 'agi', 'luk', 'hpPct', 'manaPct', 'manaRegenPct', 'ward'],
};
