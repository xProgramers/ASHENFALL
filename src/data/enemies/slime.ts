import type { EnemyDef } from '../schema';
import { eliteLoot, slimeLoot } from '../loot';
import { impact, strike, summon } from './base';

const slam = strike({
  id: 'slime.slam', name: 'Salto', clip: 'attack1', windupMs: 520, activeMs: 160, recoveryMs: 480, lunge: 58,
  effect: { kind: 'arc', range: 46, angleDeg: 360, ...impact({ damage: 1, knockback: 180, staggerMs: 220, hitstopMs: 40 }) },
});

export const slime: EnemyDef = {
  id: 'slime', name: 'Geleia de musgo', sprite: 'slime', family: 'slime', rank: 'normal', behavior: 'common', level: 1,
  hp: 122, power: 11, defense: 2, radius: 17, walkSpeed: 42, runSpeed: 96, detectRange: 270, leashRange: 520,
  attackIntervalMs: 1300, staggerImmunityMs: 700, poise: 1, xp: 8, loot: slimeLoot, resist: { physical: 0.15, magic: -0.15 },
  attacks: [{ action: slam, minRange: 0, range: 78, weight: 1, cooldownMs: 0, phase: 0 }],
};

/** Geleia da gruta: cospe de longe um visco que prende os pés. */
export const slimeSpitter: EnemyDef = {
  ...slime, id: 'slime-spitter', name: 'Geleia da gruta', behavior: 'ranged', hp: 122, power: 12, keepDistance: 200, detectRange: 400, xp: 11,
  look: { scale: 0.95, tint: 0xa9b4ff },
  attacks: [
    { action: strike({ id: 'slime.spit', name: 'Cusparada', clip: 'cast', windupMs: 560, activeMs: 80, recoveryMs: 460, effect: { kind: 'projectile', visual: 'spit', speed: 330, radius: 14, range: 480, pierce: 0, slow: { scale: 0.6, ms: 1500 }, ...impact({ damage: 0.9, knockback: 80, staggerMs: 160, hitstopMs: 30 }) } }), minRange: 90, range: 360, weight: 3, cooldownMs: 0, phase: 0 },
    { action: slam, minRange: 0, range: 78, weight: 1, cooldownMs: 0, phase: 0 },
  ],
};

/** Mãe Musgo: enorme, lenta, e se divide. */
export const slimeMother: EnemyDef = {
  ...slime, id: 'slime-mother', name: 'Mãe Musgo', rank: 'elite', hp: 640, power: 18, radius: 40, walkSpeed: 38, runSpeed: 104, detectRange: 420, leashRange: 700,
  attackIntervalMs: 900, staggerImmunityMs: 3000, poise: 0.3, xp: 80, loot: eliteLoot('slime-gel'), look: { scale: 2.3, tint: 0xc9b6ff },
  attacks: [
    { action: strike({ id: 'slime.crush', name: 'Queda', clip: 'attack1', windupMs: 900, activeMs: 200, recoveryMs: 700, lunge: 110, telegraph: true, effect: { kind: 'arc', range: 105, angleDeg: 360, ...impact({ damage: 1.4, knockback: 380, hitstopMs: 80 }) } }), minRange: 0, range: 190, weight: 3, cooldownMs: 0, phase: 0 },
    { action: strike({ id: 'slime.volley', name: 'Chuva de visco', clip: 'cast', windupMs: 750, activeMs: 100, recoveryMs: 600, effect: { kind: 'projectile', visual: 'spit', speed: 300, radius: 14, range: 480, pierce: 0, count: 7, spreadDeg: 110, slow: { scale: 0.6, ms: 1500 }, ...impact({ damage: 0.8, knockback: 90, staggerMs: 160, hitstopMs: 30 }) } }), minRange: 100, range: 420, weight: 3, cooldownMs: 4500, phase: 0 },
    { action: strike({ id: 'slime.split', name: 'Divisão', clip: 'cast', windupMs: 900, activeMs: 80, recoveryMs: 600, effect: summon('slime', 3, 4) }), minRange: 0, range: 420, weight: 2, cooldownMs: 15000, phase: 0 },
  ],
};
