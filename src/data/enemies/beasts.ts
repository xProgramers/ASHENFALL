import type { EnemyDef } from '../schema';
import { boarLoot, eliteLoot, wolfLoot } from '../loot';
import { impact, strike, summon } from './base';

export const bite = strike({
  id: 'wolf.bite', name: 'Mordida', clip: 'attack1', windupMs: 360, activeMs: 100, recoveryMs: 340, lunge: 46,
  effect: { kind: 'arc', range: 62, angleDeg: 80, ...impact({ damage: 0.9, knockback: 150, staggerMs: 220, hitstopMs: 45 }) },
});
export const leap = strike({
  id: 'wolf.leap', name: 'Bote', clip: 'attack2', windupMs: 620, activeMs: 260, recoveryMs: 480, lunge: 230, telegraph: true,
  effect: { kind: 'line', length: 56, width: 46, ...impact({ damage: 1.35, knockback: 280, hitstopMs: 60 }) },
});

export const wolf: EnemyDef = {
  id: 'wolf', name: 'Lobo cinzento', sprite: 'lobo', family: 'wolf', rank: 'normal', behavior: 'aggressive', level: 1,
  hp: 150, power: 14, defense: 4, radius: 19, walkSpeed: 70, runSpeed: 218, detectRange: 460, leashRange: 1200,
  attackIntervalMs: 950, staggerImmunityMs: 900, poise: 1, xp: 12, loot: wolfLoot, resist: { physical: 0, magic: 0 },
  attacks: [
    { action: bite, minRange: 0, range: 74, weight: 3, cooldownMs: 0, phase: 0 },
    { action: leap, minRange: 130, range: 250, weight: 2, cooldownMs: 5000, phase: 0 },
  ],
};

export const wolfAlpha: EnemyDef = {
  ...wolf, id: 'wolf-alpha', name: 'Presa-Cinza, o alfa', rank: 'elite', hp: 560, power: 18, defense: 7, radius: 26, runSpeed: 226, detectRange: 520,
  attackIntervalMs: 750, staggerImmunityMs: 2600, poise: 0.5, xp: 75, loot: eliteLoot('wolf-pelt'), look: { scale: 1.4, tint: 0xffe0c0 },
  attacks: [
    { action: { ...bite, id: 'wolf.rend', strikes: 2, activeMs: 150, windupMs: 420, lunge: 52, effect: { kind: 'arc', range: 84, angleDeg: 100, ...impact({ damage: 0.8, knockback: 130, hitstopMs: 50 }) } }, minRange: 0, range: 92, weight: 3, cooldownMs: 0, phase: 0 },
    { action: { ...leap, id: 'wolf.pounce', lunge: 320, effect: { kind: 'line', length: 72, width: 62, ...impact({ damage: 1.5, knockback: 340, hitstopMs: 70 }) } }, minRange: 110, range: 350, weight: 3, cooldownMs: 3500, phase: 0 },
    { action: strike({ id: 'wolf.howl', name: 'Uivo', clip: 'cast', windupMs: 900, activeMs: 100, recoveryMs: 500, effect: summon('wolf', 2, 3) }), minRange: 0, range: 520, weight: 3, cooldownMs: 15000, phase: 0 },
  ],
};

export const boar: EnemyDef = {
  id: 'boar', name: 'Javali do brejo', sprite: 'javali', family: 'boar', rank: 'normal', behavior: 'common', level: 1,
  hp: 148, power: 16, defense: 10, radius: 23, walkSpeed: 50, runSpeed: 138, detectRange: 330, leashRange: 760,
  attackIntervalMs: 1200, staggerImmunityMs: 1400, poise: 1, xp: 14, loot: boarLoot, resist: { physical: 0.1, magic: 0 },
  attacks: [
    { action: strike({ id: 'boar.gore', name: 'Presas', clip: 'attack1', windupMs: 440, activeMs: 100, recoveryMs: 380, lunge: 30, effect: { kind: 'arc', range: 66, angleDeg: 90, ...impact({ damage: 1, knockback: 260, hitstopMs: 55 }) } }), minRange: 0, range: 78, weight: 2, cooldownMs: 0, phase: 0 },
    /** Corre em linha reta; se errar e bater numa parede, fica tonto. */
    { action: strike({ id: 'boar.charge', name: 'Investida', clip: 'thrust', windupMs: 850, activeMs: 900, recoveryMs: 600, lunge: 470, telegraph: true, crashMs: 1600, effect: { kind: 'line', length: 48, width: 50, ...impact({ damage: 1.7, knockback: 460, staggerMs: 360, hitstopMs: 80 }) } }), minRange: 150, range: 380, weight: 3, cooldownMs: 6000, phase: 0 },
  ],
};
