export const MAX_LEVEL = 100;

/** Curva do §7 do plano: ~40 h até o nível 100. */
export const LEVEL_MINUTES = { base: 2, factor: 0.055745, exponent: 1.5 };

/** Premissa provisória até haver medição por região: abates por minuto e XP de um inimigo do mesmo nível. */
export const REFERENCE_KILLS_PER_MINUTE = 6;
export const REFERENCE_XP = { base: 10.4, growth: 1.06 };
