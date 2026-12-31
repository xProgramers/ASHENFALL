import type { EnemyDef } from '../schema';
import { eliteLoot, witchLoot } from '../loot';
import { impact, strike, summon } from './base';

/** Vai atrás do alvo, devagar: dá para despistar com a esquiva ou com uma árvore. */
const hex = strike({
  id: 'witch.hex', name: 'Praga', clip: 'cast', windupMs: 680, activeMs: 80, recoveryMs: 500, fx: 'hexCast',
  effect: { kind: 'projectile', visual: 'hex', speed: 250, radius: 14, range: 640, pierce: 0, homing: 50, ...impact({ damage: 1.1, knockback: 140, staggerMs: 220, hitstopMs: 45 }) },
});
/** Poça que ferve depois do aviso e continua ali. */
const brew = strike({
  id: 'witch.brew', name: 'Caldo venenoso', clip: 'staff1', windupMs: 760, activeMs: 80, recoveryMs: 560, fx: 'venomCast',
  effect: { kind: 'area', visual: 'venomPool', at: 'target', reach: 520, radius: 78, delayMs: 900, ticks: 7, everyMs: 600, poison: { damage: 0.28, ms: 3000 }, ...impact({ damage: 0.22, knockback: 0, staggerMs: 0, hitstopMs: 0 }) },
});
const shove = strike({
  id: 'witch.shove', name: 'Cajadada', clip: 'staff2', windupMs: 480, activeMs: 120, recoveryMs: 520,
  effect: { kind: 'arc', range: 82, angleDeg: 120, ...impact({ damage: 0.7, knockback: 420, hitstopMs: 50 }) },
});

export const bogWitch: EnemyDef = {
  id: 'bog-witch', name: 'Bruxa do charco', sprite: 'bruxa', family: 'witch', rank: 'normal', behavior: 'ranged', level: 1,
  hp: 134, power: 15, defense: 4, radius: 18, walkSpeed: 52, runSpeed: 142, detectRange: 500, leashRange: 1000, keepDistance: 240,
  attackIntervalMs: 1250, staggerImmunityMs: 900, poise: 1, xp: 18, loot: witchLoot, resist: { physical: 0, magic: 0.15 },
  attacks: [
    { action: hex, minRange: 0, range: 460, weight: 3, cooldownMs: 0, phase: 0 },
    { action: brew, minRange: 0, range: 440, weight: 2, cooldownMs: 7000, phase: 0 },
    { action: shove, minRange: 0, range: 76, weight: 3, cooldownMs: 2500, phase: 0 },
  ],
};

export const urda: EnemyDef = {
  ...bogWitch, id: 'urda', name: 'Anciã Urda', rank: 'elite', hp: 560, power: 17.5, defense: 7, radius: 21, runSpeed: 150, detectRange: 480, keepDistance: 190,
  attackIntervalMs: 800, staggerImmunityMs: 2600, poise: 0.5, xp: 95, loot: eliteLoot('witch-herb'), look: { scale: 1.16, tint: 0xc9ffb0 },
  attacks: [
    { action: { ...hex, id: 'urda.hexes', windupMs: 760, effect: { kind: 'projectile', visual: 'hex', speed: 250, radius: 14, range: 640, pierce: 0, homing: 45, count: 3, spreadDeg: 70, ...impact({ damage: 0.85, knockback: 130, staggerMs: 220, hitstopMs: 45 }) } }, minRange: 0, range: 480, weight: 3, cooldownMs: 0, phase: 0 },
    { action: { ...brew, id: 'urda.brews', windupMs: 820, effect: { kind: 'area', visual: 'venomPool', at: 'target', reach: 560, radius: 74, delayMs: 950, ticks: 8, everyMs: 600, count: 3, scatter: 170, poison: { damage: 0.28, ms: 3000 }, ...impact({ damage: 0.22, knockback: 0, staggerMs: 0, hitstopMs: 0 }) } }, minRange: 0, range: 480, weight: 2, cooldownMs: 8000, phase: 0 },
    { action: { ...shove, id: 'urda.shove', telegraph: true, windupMs: 620, effect: { kind: 'arc', range: 116, angleDeg: 360, ...impact({ damage: 0.95, knockback: 520, hitstopMs: 60 }) } }, minRange: 0, range: 104, weight: 4, cooldownMs: 4000, phase: 0 },
    { action: strike({ id: 'urda.call', name: 'Assobio do brejo', clip: 'cast', windupMs: 900, activeMs: 80, recoveryMs: 600, fx: 'venomCast', effect: summon('bog-toad', 2, 2) }), minRange: 0, range: 560, weight: 2, cooldownMs: 18000, phase: 0 },
  ],
};
