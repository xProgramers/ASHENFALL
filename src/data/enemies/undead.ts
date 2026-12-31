import type { EnemyDef } from '../schema';
import { boneLoot, drownedLoot, eliteLoot } from '../loot';
import { impact, strike, summon } from './base';

export const claw = strike({
  id: 'drowned.claw', name: 'Garras frias', clip: 'dagger1', windupMs: 540, activeMs: 140, recoveryMs: 480, lunge: 40,
  effect: { kind: 'arc', range: 80, angleDeg: 110, ...impact({ damage: 1.05, knockback: 160, hitstopMs: 50 }) },
});
/** Agarra: quem não sai da frente fica pesado de lama. */
export const grab = strike({
  id: 'drowned.grab', name: 'Abraço do charco', clip: 'dagger2', windupMs: 780, activeMs: 200, recoveryMs: 640, lunge: 130, telegraph: true,
  effect: { kind: 'line', length: 74, width: 56, slow: { scale: 0.5, ms: 1800 }, ...impact({ damage: 1.4, knockback: 60, hitstopMs: 65 }) },
});

/** Lento e pesado: golpes leves não o interrompem. */
export const drowned: EnemyDef = {
  id: 'drowned', name: 'Afogado', sprite: 'afogado', family: 'drowned', rank: 'normal', behavior: 'common', level: 1,
  hp: 158, power: 17, defense: 6, radius: 19, walkSpeed: 38, runSpeed: 104, detectRange: 330, leashRange: 700,
  attackIntervalMs: 1250, staggerImmunityMs: 1200, poise: 0.6, xp: 15, loot: drownedLoot, resist: { physical: 0.05, magic: -0.1 },
  attacks: [
    { action: claw, minRange: 0, range: 80, weight: 3, cooldownMs: 0, phase: 0 },
    { action: grab, minRange: 60, range: 180, weight: 2, cooldownMs: 4000, phase: 0 },
  ],
};

export const ferryman: EnemyDef = {
  ...drowned, id: 'ferryman', name: 'O Barqueiro Afogado', rank: 'elite', hp: 640, power: 18, defense: 9, radius: 25, runSpeed: 132, detectRange: 440,
  attackIntervalMs: 850, staggerImmunityMs: 2800, poise: 0.3, xp: 90, loot: eliteLoot('drowned-coin'), look: { scale: 1.32, tint: 0xbfe8e0 },
  attacks: [
    { action: { ...claw, id: 'ferryman.rend', strikes: 2, windupMs: 560, activeMs: 180, lunge: 54, effect: { kind: 'arc', range: 104, angleDeg: 130, ...impact({ damage: 0.8, knockback: 150, hitstopMs: 55 }) } }, minRange: 0, range: 104, weight: 3, cooldownMs: 0, phase: 0 },
    { action: { ...grab, id: 'ferryman.drag', windupMs: 860, lunge: 300, activeMs: 260, effect: { kind: 'line', length: 100, width: 66, slow: { scale: 0.45, ms: 2000 }, ...impact({ damage: 1.45, knockback: 90, hitstopMs: 75 }) } }, minRange: 110, range: 370, weight: 3, cooldownMs: 4000, phase: 0 },
    { action: strike({ id: 'ferryman.tide', name: 'Maré baixa', clip: 'cast', windupMs: 800, activeMs: 90, recoveryMs: 620, fx: 'tideCast', effect: { kind: 'projectile', visual: 'tide', speed: 300, radius: 17, range: 520, pierce: 0, count: 5, spreadDeg: 90, slow: { scale: 0.6, ms: 1500 }, ...impact({ damage: 0.85, knockback: 260, hitstopMs: 45 }) } }), minRange: 90, range: 420, weight: 2, cooldownMs: 6500, phase: 0 },
    { action: strike({ id: 'ferryman.toll', name: 'Cobrar a passagem', clip: 'cast', windupMs: 950, activeMs: 80, recoveryMs: 600, fx: 'tideCast', effect: summon('mourner', 2, 2) }), minRange: 0, range: 520, weight: 2, cooldownMs: 18000, phase: 0 },
  ],
};

export const slash = strike({
  id: 'bone.slash', name: 'Corte seco', clip: 'attack1', windupMs: 440, activeMs: 150, recoveryMs: 420, strikes: 2, lunge: 36,
  effect: { kind: 'arc', range: 86, angleDeg: 100, ...impact({ damage: 0.7, knockback: 130, staggerMs: 200, hitstopMs: 45 }) },
});
export const cleave = strike({
  id: 'bone.cleave', name: 'Meia-lua', clip: 'attack2', windupMs: 700, activeMs: 160, recoveryMs: 560, lunge: 40, telegraph: true,
  effect: { kind: 'arc', range: 104, angleDeg: 200, ...impact({ damage: 1.3, knockback: 280, hitstopMs: 60 }) },
});
export const lunge = strike({
  id: 'bone.lunge', name: 'Estocada', clip: 'thrust', windupMs: 580, activeMs: 150, recoveryMs: 480, lunge: 120, telegraph: true,
  effect: { kind: 'line', length: 96, width: 34, ...impact({ damage: 1.25, knockback: 240, hitstopMs: 60 }) },
});

/** Luta como soldado: fecha a distância, gira e estoca. Osso não sangra nem teme lâmina, mas teme magia. */
export const bonewalker: EnemyDef = {
  id: 'bonewalker', name: 'Ossada', sprite: 'ossada', family: 'bone', rank: 'normal', behavior: 'aggressive', level: 1,
  hp: 142, power: 15.5, defense: 7, radius: 18, walkSpeed: 58, runSpeed: 172, detectRange: 420, leashRange: 1000,
  attackIntervalMs: 950, staggerImmunityMs: 1000, poise: 1, xp: 15, loot: boneLoot, resist: { physical: 0.08, magic: -0.12 },
  attacks: [
    { action: slash, minRange: 0, range: 82, weight: 3, cooldownMs: 0, phase: 0 },
    { action: cleave, minRange: 0, range: 110, weight: 2, cooldownMs: 4000, phase: 0 },
    { action: lunge, minRange: 90, range: 190, weight: 2, cooldownMs: 3500, phase: 0 },
  ],
};

export const boneArcher: EnemyDef = {
  ...bonewalker, id: 'bone-archer', name: 'Ossada arqueira', sprite: 'ossada-arco', behavior: 'ranged', hp: 122, power: 14, defense: 4, runSpeed: 150, keepDistance: 250, detectRange: 520, attackIntervalMs: 1300, xp: 14,
  attacks: [
    { action: strike({ id: 'bone.shot', name: 'Flecha', clip: 'shoot', windupMs: 620, activeMs: 60, recoveryMs: 420, effect: { kind: 'projectile', visual: 'arrow', speed: 640, radius: 9, range: 620, pierce: 0, ...impact({ damage: 1, knockback: 120, staggerMs: 200, hitstopMs: 40 }) } }), minRange: 0, range: 460, weight: 3, cooldownMs: 0, phase: 0 },
    /** Para o alto: cai onde o alvo estava. */
    { action: strike({ id: 'bone.rain', name: 'Chuva de ossos', clip: 'shoot', windupMs: 720, activeMs: 60, recoveryMs: 620, effect: { kind: 'area', visual: 'boneRain', at: 'target', reach: 560, radius: 58, delayMs: 850, ticks: 1, everyMs: 0, count: 3, scatter: 110, ...impact({ damage: 1.1, knockback: 90, hitstopMs: 45 }) } }), minRange: 120, range: 460, weight: 1.5, cooldownMs: 7000, phase: 0 },
  ],
};

/** Vigia da antecâmara: a mesma escola, com mais ofício. */
export const boneGuard: EnemyDef = { ...bonewalker, id: 'bone-guard', name: 'Vigia da cripta', hp: 176, power: 16.5, defense: 10, staggerImmunityMs: 1700, xp: 22, look: { scale: 1.1, tint: 0xa9e8d8 } };

export const boneCaptain: EnemyDef = {
  ...bonewalker, id: 'bone-captain', name: 'O Capitão sem Nome', rank: 'elite', hp: 600, power: 18, defense: 11, radius: 23, runSpeed: 188, detectRange: 460,
  attackIntervalMs: 720, staggerImmunityMs: 2600, poise: 0.4, xp: 95, loot: eliteLoot('old-bone'), look: { scale: 1.25, tint: 0xffe2a0 },
  attacks: [
    { action: { ...slash, id: 'captain.flurry', strikes: 3, activeMs: 170, lunge: 50, windupMs: 500, recoveryMs: 620, effect: { kind: 'arc', range: 98, angleDeg: 110, ...impact({ damage: 0.62, knockback: 110, staggerMs: 200, hitstopMs: 45 }) } }, minRange: 0, range: 96, weight: 3, cooldownMs: 0, phase: 0 },
    { action: { ...cleave, id: 'captain.circle', windupMs: 820, effect: { kind: 'arc', range: 138, angleDeg: 360, ...impact({ damage: 1.4, knockback: 340, hitstopMs: 75 }) } }, minRange: 0, range: 140, weight: 2, cooldownMs: 5500, phase: 0 },
    { action: { ...lunge, id: 'captain.charge', windupMs: 760, activeMs: 240, lunge: 300, effect: { kind: 'line', length: 104, width: 46, ...impact({ damage: 1.45, knockback: 320, hitstopMs: 70 }) } }, minRange: 120, range: 380, weight: 3, cooldownMs: 3800, phase: 0 },
    { action: strike({ id: 'captain.muster', name: 'Chamada', clip: 'thrust', windupMs: 900, activeMs: 80, recoveryMs: 600, effect: summon('bone-archer', 2, 2) }), minRange: 0, range: 520, weight: 2, cooldownMs: 19000, phase: 0 },
  ],
};

/** Quem Morvana e o Barqueiro chamam: some com eles e não deixa nada. */
export const mourner: EnemyDef = { ...drowned, id: 'mourner', name: 'Filho da maré', hp: 82, power: 12, poise: 1, runSpeed: 126, xp: 0, loot: [], look: { scale: 0.86, tint: 0x9fd8ff } };
