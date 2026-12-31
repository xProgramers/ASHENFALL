import type { EnemyDef } from '../schema';
import { eliteLoot, toadLoot } from '../loot';
import { impact, strike } from './base';

/** Língua: alcança longe e puxa quem ficou parado. */
export const tongue = strike({
  id: 'toad.tongue', name: 'Língua', clip: 'attack1', windupMs: 560, activeMs: 120, recoveryMs: 520, telegraph: true,
  effect: { kind: 'line', length: 190, width: 30, pull: 900, ...impact({ damage: 0.85, knockback: 0, hitstopMs: 45 }) },
});
export const spit = strike({
  id: 'toad.spit', name: 'Cusparada venenosa', clip: 'cast', windupMs: 620, activeMs: 80, recoveryMs: 480, fx: 'venomCast',
  effect: { kind: 'projectile', visual: 'venom', speed: 320, radius: 14, range: 460, pierce: 0, poison: { damage: 0.7, ms: 5000 }, ...impact({ damage: 0.55, knockback: 80, staggerMs: 160, hitstopMs: 30 }) },
});
export const flop = strike({
  id: 'toad.flop', name: 'Barrigada', clip: 'attack2', windupMs: 720, activeMs: 240, recoveryMs: 560, lunge: 130, telegraph: true,
  effect: { kind: 'arc', range: 66, angleDeg: 360, ...impact({ damage: 1.25, knockback: 280, hitstopMs: 60 }) },
});

export const bogToad: EnemyDef = {
  id: 'bog-toad', name: 'Sapo bexiguento', sprite: 'sapo', family: 'toad', rank: 'normal', behavior: 'common', level: 1,
  hp: 150, power: 14, defense: 6, radius: 21, walkSpeed: 44, runSpeed: 118, detectRange: 320, leashRange: 700,
  attackIntervalMs: 1250, staggerImmunityMs: 900, poise: 1, xp: 13, loot: toadLoot, resist: { physical: 0.05, magic: 0 },
  attacks: [
    { action: tongue, minRange: 0, range: 180, weight: 3, cooldownMs: 1500, phase: 0 },
    { action: spit, minRange: 130, range: 360, weight: 2, cooldownMs: 4500, phase: 0 },
    { action: flop, minRange: 0, range: 150, weight: 2, cooldownMs: 3500, phase: 0 },
  ],
};

export const toadKing: EnemyDef = {
  ...bogToad, id: 'toad-king', name: 'Papo-Velho', rank: 'elite', hp: 610, power: 17, defense: 8, radius: 36, runSpeed: 126, detectRange: 420,
  attackIntervalMs: 850, staggerImmunityMs: 2800, poise: 0.35, xp: 82, loot: eliteLoot('toad-gland'), look: { scale: 1.75, tint: 0xd9e6a8 },
  attacks: [
    { action: { ...flop, id: 'toad.crush', windupMs: 900, lunge: 210, effect: { kind: 'arc', range: 112, angleDeg: 360, ...impact({ damage: 1.5, knockback: 380, hitstopMs: 80 }) } }, minRange: 0, range: 260, weight: 3, cooldownMs: 2500, phase: 0 },
    { action: { ...tongue, id: 'toad.lash', windupMs: 620, effect: { kind: 'line', length: 290, width: 44, pull: 1200, ...impact({ damage: 0.9, knockback: 0, hitstopMs: 55 }) } }, minRange: 60, range: 280, weight: 3, cooldownMs: 3500, phase: 0 },
    { action: { ...spit, id: 'toad.spray', windupMs: 780, effect: { kind: 'projectile', visual: 'venom', speed: 300, radius: 14, range: 480, pierce: 0, count: 7, spreadDeg: 120, poison: { damage: 0.5, ms: 5000 }, ...impact({ damage: 0.5, knockback: 80, staggerMs: 160, hitstopMs: 30 }) } }, minRange: 0, range: 420, weight: 2, cooldownMs: 6000, phase: 0 },
  ],
};
