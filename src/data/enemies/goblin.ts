import type { EnemyDef } from '../schema';
import { eliteLoot, goblinLoot } from '../loot';
import { impact, strike, summon } from './base';

/** Todos os números são do nível 1; `scaleEnemy` leva cada um ao nível da área. */
export const smash = strike({
  id: 'goblin.smash', name: 'Pancada', clip: 'attack1', windupMs: 500, activeMs: 100, recoveryMs: 400, lunge: 34,
  effect: { kind: 'arc', range: 80, angleDeg: 90, ...impact({ damage: 1, knockback: 240, hitstopMs: 55 }) },
});

export const goblin: EnemyDef = {
  id: 'goblin', name: 'Goblin saqueador', sprite: 'goblin', family: 'goblin', rank: 'normal', behavior: 'common', level: 1,
  hp: 138, power: 15, defense: 6, radius: 17, walkSpeed: 60, runSpeed: 150, detectRange: 380, leashRange: 760,
  attackIntervalMs: 1100, staggerImmunityMs: 900, poise: 1, xp: 11, loot: goblinLoot, resist: { physical: 0, magic: 0 },
  attacks: [{ action: smash, minRange: 0, range: 66, weight: 1, cooldownMs: 0, phase: 0 }],
};

/** Capitão: pancada que varre o chão em volta e um grito que traz reforço. Na metade da vida passa a investir de cabeça baixa, e a pedra ou a árvore atrás do jogador o atordoa. */
export const goblinCaptain: EnemyDef = {
  ...goblin, id: 'goblin-captain', name: 'Grukk, o capitão', rank: 'elite', behavior: 'aggressive',
  hp: 520, power: 19, defense: 9, radius: 23, runSpeed: 142, detectRange: 440, leashRange: 900, attackIntervalMs: 900, staggerImmunityMs: 2600, poise: 0.5,
  xp: 70, loot: eliteLoot('goblin-ear'), look: { scale: 1.42, tint: 0xffc9a0 },
  attacks: [
    { action: { ...smash, id: 'goblin.heavy', windupMs: 560, lunge: 60, effect: { kind: 'arc', range: 104, angleDeg: 110, ...impact({ damage: 1.1, knockback: 340, hitstopMs: 70 }) } }, minRange: 0, range: 96, weight: 3, cooldownMs: 0, phase: 0 },
    { action: strike({ id: 'goblin.quake', name: 'Racha-chão', clip: 'attack1', fx: 'quake', windupMs: 1000, activeMs: 120, recoveryMs: 700, telegraph: true, effect: { kind: 'arc', range: 165, angleDeg: 360, ...impact({ damage: 1.6, knockback: 420, hitstopMs: 80 }) } }), minRange: 0, range: 130, weight: 2, cooldownMs: 7000, phase: 0 },
    { action: strike({ id: 'goblin.call', name: 'Grito de guerra', clip: 'attack1', windupMs: 900, activeMs: 80, recoveryMs: 600, effect: summon('goblin', 2, 3) }), minRange: 0, range: 420, weight: 2, cooldownMs: 16000, phase: 0 },
    { action: strike({ id: 'goblin.charge', name: 'Cabeçada', clip: 'attack1', windupMs: 900, activeMs: 420, recoveryMs: 700, lunge: 330, telegraph: true, crashMs: 1900, effect: { kind: 'line', length: 62, width: 56, ...impact({ damage: 1.3, knockback: 420, hitstopMs: 80 }) } }), minRange: 90, range: 360, weight: 3, cooldownMs: 5500, phase: 1 },
  ],
  phases: [{ below: 0.5, say: 'GRUKK CONTOU ATÉ DEZ. ACABOU O DEZ.', pace: 1.15, opening: 'goblin.charge', breatheMs: 800 }],
};
