import type { Rng } from '../../shared/rng';

export interface DamageInput {
  power: number; attackerLevel: number; multiplier: number; defense: number;
  critChance: number; critMultiplier: number; variance: number;
}

/** poder × multiplicador × K/(K+defesa). K cresce com o nível, então a defesa nunca chega a 100%. */
export function rollDamage(i: DamageInput, rng: Rng): { amount: number; crit: boolean } {
  const k = 50 + 10 * i.attackerLevel;
  const base = i.power * i.multiplier * (k / (k + i.defense));
  const varied = base * rng.range(1 - i.variance, 1 + i.variance);
  const crit = rng.next() < i.critChance;
  return { amount: Math.max(1, Math.round(varied * (crit ? i.critMultiplier : 1))), crit };
}
