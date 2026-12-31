import type { EnemyDef } from '../schema';
import { eliteLoot, spiderLoot } from '../loot';
import { impact, strike, summon } from './base';

export const bite = strike({
  id: 'spider.bite', name: 'Ferroada', clip: 'attack1', windupMs: 380, activeMs: 100, recoveryMs: 380, lunge: 40,
  effect: { kind: 'arc', range: 62, angleDeg: 80, poison: { damage: 0.55, ms: 4000 }, ...impact({ damage: 0.6, knockback: 110, staggerMs: 200, hitstopMs: 40 }) },
});
export const pounce = strike({
  id: 'spider.pounce', name: 'Bote', clip: 'attack2', windupMs: 640, activeMs: 240, recoveryMs: 500, lunge: 210, telegraph: true,
  effect: { kind: 'line', length: 56, width: 50, poison: { damage: 0.55, ms: 4000 }, ...impact({ damage: 0.95, knockback: 220, hitstopMs: 55 }) },
});
/** Não fere quase nada, mas quem fica preso vira presa das outras. */
export const web = strike({
  id: 'spider.web', name: 'Jato de teia', clip: 'cast', windupMs: 620, activeMs: 80, recoveryMs: 460,
  effect: { kind: 'projectile', visual: 'web', speed: 380, radius: 16, range: 500, pierce: 0, slow: { scale: 0.45, ms: 2000 }, ...impact({ damage: 0.6, knockback: 40, staggerMs: 140, hitstopMs: 30 }) },
});

export const bogSpider: EnemyDef = {
  id: 'bog-spider', name: 'Aranha do charco', sprite: 'aranha', family: 'spider', rank: 'normal', behavior: 'aggressive', level: 1,
  hp: 138, power: 14, defense: 4, radius: 20, walkSpeed: 66, runSpeed: 206, detectRange: 440, leashRange: 1100,
  attackIntervalMs: 950, staggerImmunityMs: 850, poise: 1, xp: 13, loot: spiderLoot, resist: { physical: 0, magic: -0.05 },
  attacks: [
    { action: bite, minRange: 0, range: 74, weight: 3, cooldownMs: 0, phase: 0 },
    { action: pounce, minRange: 120, range: 250, weight: 2, cooldownMs: 5000, phase: 0 },
  ],
};

export const webSpinner: EnemyDef = {
  ...bogSpider, id: 'web-spinner', name: 'Tecelã pálida', behavior: 'ranged', hp: 126, power: 13, runSpeed: 164, keepDistance: 230, detectRange: 500,
  attackIntervalMs: 1200, xp: 14, look: { scale: 1.08, tint: 0xd6d2ff },
  attacks: [
    { action: web, minRange: 0, range: 420, weight: 3, cooldownMs: 0, phase: 0 },
    { action: strike({ id: 'spider.venomshot', name: 'Fio envenenado', clip: 'cast', windupMs: 760, activeMs: 80, recoveryMs: 520, effect: { kind: 'projectile', visual: 'venom', speed: 420, radius: 12, range: 500, pierce: 0, count: 3, spreadDeg: 30, poison: { damage: 0.45, ms: 4000 }, ...impact({ damage: 0.55, knockback: 80, staggerMs: 160, hitstopMs: 35 }) } }), minRange: 90, range: 400, weight: 2, cooldownMs: 5000, phase: 0 },
    { action: bite, minRange: 0, range: 70, weight: 1, cooldownMs: 0, phase: 0 },
  ],
};

/** Filhote: só existe durante a luta com a Viúva. */
export const broodling: EnemyDef = { ...bogSpider, id: 'broodling', name: 'Filhote da Viúva', hp: 48, power: 8, radius: 13, xp: 0, loot: [], look: { scale: 0.6, tint: 0xffc9c9 }, attacks: [{ action: bite, minRange: 0, range: 66, weight: 1, cooldownMs: 0, phase: 0 }] };

export const widow: EnemyDef = {
  ...bogSpider, id: 'widow', name: 'A Viúva de Mourning', rank: 'elite', hp: 620, power: 17, defense: 8, radius: 40, runSpeed: 186, detectRange: 460,
  attackIntervalMs: 750, staggerImmunityMs: 2800, poise: 0.35, xp: 95, loot: eliteLoot('spider-silk'), look: { scale: 2.05, tint: 0xffb3b3 },
  attacks: [
    { action: { ...bite, id: 'widow.fangs', windupMs: 480, strikes: 2, activeMs: 150, lunge: 50, effect: { kind: 'arc', range: 104, angleDeg: 100, poison: { damage: 0.4, ms: 5000 }, ...impact({ damage: 0.55, knockback: 120, hitstopMs: 50 }) } }, minRange: 0, range: 108, weight: 3, cooldownMs: 0, phase: 0 },
    { action: { ...pounce, id: 'widow.leap', windupMs: 820, lunge: 340, effect: { kind: 'line', length: 90, width: 88, poison: { damage: 0.5, ms: 5000 }, ...impact({ damage: 1.3, knockback: 340, hitstopMs: 75 }) } }, minRange: 130, range: 400, weight: 3, cooldownMs: 4000, phase: 0 },
    { action: { ...web, id: 'widow.webs', windupMs: 720, effect: { kind: 'projectile', visual: 'web', speed: 340, radius: 18, range: 520, pierce: 0, count: 5, spreadDeg: 80, slow: { scale: 0.4, ms: 2200 }, ...impact({ damage: 0.6, knockback: 40, staggerMs: 140, hitstopMs: 30 }) } }, minRange: 90, range: 440, weight: 2, cooldownMs: 7000, phase: 0 },
    { action: strike({ id: 'widow.brood', name: 'Ninhada', clip: 'cast', windupMs: 900, activeMs: 80, recoveryMs: 600, fx: 'venomCast', effect: summon('broodling', 3, 4) }), minRange: 0, range: 520, weight: 2, cooldownMs: 16000, phase: 0 },
  ],
};
