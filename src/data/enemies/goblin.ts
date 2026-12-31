import type { EnemyDef } from '../schema';
import { goblinLoot } from '../loot/goblin';

export const goblin: EnemyDef = {
  id: 'goblin', name: 'Goblin saqueador', sprite: 'goblin', level: 1,
  hp: 108, power: 15, defense: 6, radius: 17,
  walkSpeed: 60, runSpeed: 150, detectRange: 380, leashRange: 760,
  attackRange: 66, attackIntervalMs: 1100, staggerImmunityMs: 900, xp: 11,
  loot: goblinLoot,
  attack: {
    id: 'goblin.smash', name: 'Pancada', description: 'Golpe anunciado de clava.', icon: 'sword', clip: 'attack1',
    windupMs: 500, activeMs: 100, recoveryMs: 400, moveScale: 0, lunge: 34,
    cancelWindup: false, cancelRecovery: false, manaCost: 0, cooldownMs: 0,
    effect: { kind: 'arc', range: 80, angleDeg: 90, damage: 1, knockback: 240, staggerMs: 260, hitstopMs: 55 },
  },
};
