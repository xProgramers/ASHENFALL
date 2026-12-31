import type { Attributes, ClassId, WeaponId } from '../../shared/types';

/** Atributos: ganho cheio até um limite que cresce com o nível, metade dele depois. */
export const ATTRIBUTE = { start: 5, pointsPerLevel: 3, softBase: 18, softPerLevel: 1.2, beyond: 0.5 };

/** Dano por ponto, em cada arma. A soma é igual em todas: nenhuma rende mais só por causa dos atributos. */
export const WEAPON_SCALING: Record<WeaponId, Partial<Attributes>> = {
  sword: { str: 0.008, dex: 0.002 },
  dagger: { dex: 0.005, agi: 0.005 },
  hammer: { str: 0.007, vit: 0.003 },
  spear: { str: 0.005, dex: 0.005 },
  bow: { dex: 0.008, str: 0.002 },
  crossbow: { dex: 0.006, str: 0.004 },
  staff: { int: 0.008, luk: 0.002 },
  book: { int: 0.007, vit: 0.003 },
};

/** O resto que cada ponto dá, em fração. */
export const PER_POINT = {
  vit: { hpPct: 0.009, defensePct: 0.004 },
  int: { manaPct: 0.006, manaRegenPct: 0.006 },
  dex: { crit: 0.0004, haste: 0.001 },
  agi: { speed: 0.0015, dodge: 0.003 },
  luk: { crit: 0.0008, find: 0.004 },
  str: { defensePct: 0.002 },
} as const;

/** Tetos finais, somando atributos e equipamento. */
export const CAPS = { crit: 0.5, speed: 0.25, haste: 0.3, dodge: 0.5, cooldown: 0.3, find: 2, ward: 0.6 };

/** Pontos extras de cada classe inicial; depois disso, todas crescem do mesmo jeito. */
export const CLASS_ATTRIBUTES: Record<ClassId, Partial<Attributes>> = {
  warrior: { str: 3, vit: 2 },
  rogue: { agi: 2, luk: 2, str: 1 },
  archer: { dex: 3, agi: 2 },
  mage: { int: 4, luk: 1 },
};
