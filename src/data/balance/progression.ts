export const MAX_LEVEL = 100;

/** Curva do §7 do plano: ~40 h até o nível 100. */
export const LEVEL_MINUTES = { base: 2, factor: 0.055745, exponent: 1.5 };

/** Premissa provisória até haver medição por região: abates por minuto e XP de um inimigo do mesmo nível. */
export const REFERENCE_KILLS_PER_MINUTE = 6;
export const REFERENCE_XP = { base: 10.4, growth: 1.06 };

/** Proficiência de cada arma. A XP vem do dano causado com ela, não do golpe final. */
export const PROFICIENCY = { max: 20, base: 26, exponent: 1.2, powerPerLevel: 0.01 };
/** Nível de proficiência que libera a 1ª, a 2ª, ... a 10ª habilidade. */
export const UNLOCKS = [1, 1, 2, 3, 5, 7, 9, 12, 15, 18] as const;
