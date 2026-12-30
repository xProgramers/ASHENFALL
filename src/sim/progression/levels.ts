import { LEVEL_MINUTES, MAX_LEVEL, REFERENCE_KILLS_PER_MINUTE, REFERENCE_XP } from '../../data/balance/progression';

export function minutesForLevel(level: number): number {
  return LEVEL_MINUTES.base + LEVEL_MINUTES.factor * level ** LEVEL_MINUTES.exponent;
}

export function xpToNext(level: number): number {
  if (level >= MAX_LEVEL) return Infinity;
  return Math.round(minutesForLevel(level) * REFERENCE_KILLS_PER_MINUTE * REFERENCE_XP.base * REFERENCE_XP.growth ** level);
}
