import type { ItemKind } from '../../shared/types';

/** Melhorar uma peça no ferreiro. Cada melhoria aumenta só o valor principal (poder, defesa, vida ou mana). */
export const UPGRADE = {
  max: 3, gain: 0.06,
  /** Preço = (`base` + `perLevel` × nível da peça) × `steps`. */
  coins: { base: 20, perLevel: 10, steps: [1, 2, 3.5] }, material: [3, 5, 8],
} as const;
/** Serve um material ou o outro: o primeiro é do vale; o segundo, de Mourning. */
export const MATERIAL = { arm: ['boar-tusk', 'old-bone'], armor: ['leather', 'spider-silk'], jewel: ['bandit-seal', 'drowned-coin'] } as const;
export const materialOf = (k: ItemKind): readonly string[] =>
  k === 'ring' || k === 'amulet' ? MATERIAL.jewel : k === 'helmet' || k === 'chest' || k === 'gloves' || k === 'pants' || k === 'boots' ? MATERIAL.armor : MATERIAL.arm;
