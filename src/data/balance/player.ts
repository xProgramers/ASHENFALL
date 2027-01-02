import type { PlayerDef } from '../schema';

export const playerDef: PlayerDef = {
  baseHp: 120, hpPerLevel: 9, restDelayMs: 5000, restHealPerSec: 0.04, baseMana: 60, manaRegenPerSec: 3, manaOnHit: 2,
  basePower: 12, powerPerLevel: 0.01, defense: 6, critChance: 0.08, critMultiplier: 1.6, damageVariance: 0.08,
  radius: 18, runSpeed: 245, acceleration: 3800, sprint: { scale: 1.4, breakMs: 1000 }, calmMs: 3000,
  inputBufferMs: 120, skillBufferMs: 600, dodgeBufferMs: 350, afterBlockMs: 2500, hitStaggerMs: 200, hitGraceMs: 350,
  dodge: { durationMs: 320, distance: 195, invulnerableFromMs: 40, invulnerableToMs: 240, cooldownMs: 450 },
  dodgeStrike: { fromMs: 240, afterMs: 150, perfectMs: 1200, perfectDamage: 1.5 }, killPause: { each: 40, last: 120, boss: 250 },
  block: { reduction: 0.7, arcDeg: 150, counterWindowMs: 150, counterRearmMs: 400, counterStunMs: 950, counterBuffMs: 1200, counterDamage: 1.8, moveScale: 0 },
};
