import type { EnemyDef } from '../schema';
import { banditLoot, eliteLoot } from '../loot';
import { impact, strike, summon } from './base';

export const cut = strike({
  id: 'bandit.cut', name: 'Corte duplo', clip: 'attack1', windupMs: 460, activeMs: 170, recoveryMs: 420, strikes: 2, lunge: 34,
  effect: { kind: 'arc', range: 84, angleDeg: 100, ...impact({ damage: 0.7, knockback: 130, staggerMs: 200, hitstopMs: 45 }) },
});
export const stab = strike({
  id: 'bandit.stab', name: 'Estocada', clip: 'attack2', windupMs: 560, activeMs: 120, recoveryMs: 460, lunge: 90, telegraph: true,
  effect: { kind: 'line', length: 96, width: 34, ...impact({ damage: 1.25, knockback: 260, hitstopMs: 60 }) },
});

export const bandit: EnemyDef = {
  id: 'bandit', name: 'Bandido da estrada', sprite: 'bandido', family: 'bandit', rank: 'normal', behavior: 'aggressive', level: 1,
  hp: 152, power: 15, defense: 7, radius: 18, walkSpeed: 62, runSpeed: 176, detectRange: 430, leashRange: 1000,
  attackIntervalMs: 950, staggerImmunityMs: 1000, poise: 1, xp: 14, loot: banditLoot, resist: { physical: 0, magic: 0 },
  attacks: [
    { action: cut, minRange: 0, range: 80, weight: 3, cooldownMs: 0, phase: 0 },
    { action: stab, minRange: 70, range: 160, weight: 2, cooldownMs: 3500, phase: 0 },
  ],
};

/** Recua para manter distância. De perto, só foge. */
export const banditArcher: EnemyDef = {
  ...bandit, id: 'bandit-archer', name: 'Arqueiro renegado', sprite: 'bandido-arco', behavior: 'ranged', hp: 132, power: 14, defense: 4, runSpeed: 158, keepDistance: 250, detectRange: 520,
  attackIntervalMs: 1300, xp: 13,
  attacks: [
    { action: strike({ id: 'bandit.shot', name: 'Flecha', clip: 'shoot', windupMs: 620, activeMs: 60, recoveryMs: 420, effect: { kind: 'projectile', visual: 'arrow', speed: 620, radius: 9, range: 620, pierce: 0, ...impact({ damage: 1, knockback: 120, staggerMs: 200, hitstopMs: 40 }) } }), minRange: 0, range: 460, weight: 3, cooldownMs: 0, phase: 0 },
    { action: strike({ id: 'bandit.volley', name: 'Rajada', clip: 'shoot', windupMs: 900, activeMs: 60, recoveryMs: 600, effect: { kind: 'projectile', visual: 'arrow', speed: 540, radius: 9, range: 560, pierce: 0, count: 3, spreadDeg: 34, ...impact({ damage: 0.9, knockback: 120, staggerMs: 200, hitstopMs: 40 }) } }), minRange: 120, range: 400, weight: 1, cooldownMs: 7000, phase: 0 },
  ],
};

/** De frente quase não sofre: contorne, espere o golpe dele ou atordoe. */
export const banditShield: EnemyDef = {
  ...bandit, id: 'bandit-shield', name: 'Escudeiro renegado', sprite: 'bandido-escudo', behavior: 'defensive', hp: 104, power: 16, defense: 12, runSpeed: 128, staggerImmunityMs: 1600,
  attackIntervalMs: 1500, xp: 17, resist: { physical: 0.1, magic: 0 }, guard: { arcDeg: 150, reduction: 0.5 },
  attacks: [
    { action: { ...stab, id: 'bandit.push', clip: 'thrust', windupMs: 520, recoveryMs: 700, telegraph: false, lunge: 60, effect: { kind: 'line', length: 90, width: 40, ...impact({ damage: 1.1, knockback: 340, hitstopMs: 60 }) } }, minRange: 0, range: 92, weight: 2, cooldownMs: 0, phase: 0 },
    { action: { ...cut, id: 'bandit.hew', clip: 'thrust', strikes: 1, windupMs: 500, activeMs: 110, recoveryMs: 760, effect: { kind: 'arc', range: 86, angleDeg: 110, ...impact({ damage: 1.1, knockback: 220, hitstopMs: 55 }) } }, minRange: 0, range: 82, weight: 2, cooldownMs: 0, phase: 0 },
  ],
};

export const banditCollector: EnemyDef = {
  ...bandit, id: 'bandit-collector', name: 'Corvo, o Cobrador', rank: 'elite', hp: 600, power: 18, defense: 10, radius: 22, runSpeed: 196, detectRange: 480,
  attackIntervalMs: 700, staggerImmunityMs: 2600, poise: 0.5, xp: 80, loot: eliteLoot('bandit-seal'), look: { scale: 1.22, tint: 0xd8c8ff },
  attacks: [
    { action: { ...cut, id: 'bandit.flurry', strikes: 3, activeMs: 170, lunge: 52, windupMs: 480, recoveryMs: 640, effect: { kind: 'arc', range: 96, angleDeg: 110, ...impact({ damage: 0.65, knockback: 110, staggerMs: 200, hitstopMs: 45 }) } }, minRange: 0, range: 92, weight: 3, cooldownMs: 0, phase: 0 },
    { action: { ...stab, id: 'bandit.dash', lunge: 260, activeMs: 200, windupMs: 700, effect: { kind: 'line', length: 100, width: 44, ...impact({ damage: 1.5, knockback: 320, hitstopMs: 70 }) } }, minRange: 110, range: 340, weight: 3, cooldownMs: 3500, phase: 0 },
    { action: strike({ id: 'bandit.whistle', name: 'Assobio', clip: 'attack2', windupMs: 800, activeMs: 80, recoveryMs: 500, effect: summon('bandit-archer', 2, 2) }), minRange: 0, range: 520, weight: 2, cooldownMs: 18000, phase: 0 },
  ],
};
