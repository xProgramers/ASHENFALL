import type { EnemyDef } from '../schema';
import { banditLoot, boneLoot, drownedLoot, goblinLoot, richer, spiderLoot, toadLoot, wolfLoot } from '../loot';
import { banditShield } from './bandits';
import { impact } from './base';
import { bite as wolfBite, leap, wolf } from './beasts';
import { goblin, smash } from './goblin';
import { bite as fangs, bogSpider, pounce } from './spiders';
import { bogToad, flop, spit } from './toads';
import { bonewalker, claw, drowned, grab, lunge, slash } from './undead';

/*
 * Os parentes mais perigosos de cada família, no fundo dos mapas. Mesma vida útil em luta (3 a 5 segundos),
 * mas pedem outra resposta: um avança demais, outro não para, outro envenena quem fica perto.
 */

/** Morde e já emenda o bote: recuar em linha reta não basta. */
export const wolfBlack: EnemyDef = {
  ...wolf, id: 'wolf-black', name: 'Lobo negro', hp: 158, power: 15, radius: 21, runSpeed: 238, xp: 15, loot: richer(wolfLoot), look: { scale: 1.14, tint: 0x6d6a86 },
  attacks: [
    { action: { ...wolfBite, id: 'wolf.snap', strikes: 2, activeMs: 140, effect: { kind: 'arc', range: 66, angleDeg: 90, ...impact({ damage: 0.55, knockback: 110, staggerMs: 200, hitstopMs: 40 }) } }, minRange: 0, range: 78, weight: 3, cooldownMs: 0, phase: 0 },
    { action: { ...leap, id: 'wolf.ambush', windupMs: 560, lunge: 270 }, minRange: 120, range: 300, weight: 3, cooldownMs: 3200, phase: 0 },
  ],
};

/** Lento e largo: a pancada varre a frente inteira. */
export const goblinBrute: EnemyDef = {
  ...goblin, id: 'goblin-brute', name: 'Goblin brutamontes', hp: 162, power: 17, defense: 8, radius: 21, runSpeed: 128, staggerImmunityMs: 1500, poise: 0.7, xp: 15, loot: richer(goblinLoot), look: { scale: 1.24, tint: 0xd9c48c },
  attacks: [
    { action: { ...smash, id: 'goblin.sweep', windupMs: 620, recoveryMs: 520, effect: { kind: 'arc', range: 96, angleDeg: 150, ...impact({ damage: 1.2, knockback: 340, hitstopMs: 65 }) } }, minRange: 0, range: 84, weight: 3, cooldownMs: 0, phase: 0 },
    { action: { ...smash, id: 'goblin.stomp', name: 'Pisada', windupMs: 860, telegraph: true, effect: { kind: 'arc', range: 118, angleDeg: 360, ...impact({ damage: 1.35, knockback: 300, hitstopMs: 70 }) } }, minRange: 0, range: 96, weight: 1.5, cooldownMs: 6000, phase: 0 },
  ],
};

/** Cospe em leque e estoura por perto: melhor de longe, e de lado. */
export const toadBloated: EnemyDef = {
  ...bogToad, id: 'toad-bloated', name: 'Sapo inchado', hp: 160, power: 14.5, radius: 25, walkSpeed: 36, runSpeed: 100, xp: 16, loot: richer(toadLoot), look: { scale: 1.26, tint: 0xd7a6c8 },
  attacks: [
    { action: { ...spit, id: 'toad.spatter', effect: { kind: 'projectile', visual: 'venom', speed: 300, radius: 14, range: 420, pierce: 0, count: 3, spreadDeg: 44, poison: { damage: 0.5, ms: 5000 }, ...impact({ damage: 0.45, knockback: 80, staggerMs: 160, hitstopMs: 30 }) } }, minRange: 90, range: 360, weight: 3, cooldownMs: 3200, phase: 0 },
    { action: { ...flop, id: 'toad.burst', windupMs: 800, effect: { kind: 'arc', range: 92, angleDeg: 360, poison: { damage: 0.6, ms: 4000 }, ...impact({ damage: 0.9, knockback: 300, hitstopMs: 60 }) } }, minRange: 0, range: 160, weight: 3, cooldownMs: 1600, phase: 0 },
  ],
};

/** Não corre e não recua. Quem luta parado perde. */
export const drownedHulk: EnemyDef = {
  ...drowned, id: 'drowned-hulk', name: 'Afogado colosso', hp: 176, power: 19, defense: 9, radius: 25, walkSpeed: 34, runSpeed: 88, poise: 0.35, xp: 20, loot: richer(drownedLoot), look: { scale: 1.3, tint: 0x9fc4a8 },
  attacks: [
    { action: { ...claw, id: 'hulk.maul', windupMs: 700, recoveryMs: 640, effect: { kind: 'arc', range: 100, angleDeg: 140, ...impact({ damage: 1.25, knockback: 300, hitstopMs: 65 }) } }, minRange: 0, range: 96, weight: 3, cooldownMs: 0, phase: 0 },
    { action: { ...grab, id: 'hulk.fall', name: 'Peso morto', windupMs: 940, lunge: 160, effect: { kind: 'line', length: 90, width: 80, slow: { scale: 0.5, ms: 2000 }, ...impact({ damage: 1.6, knockback: 120, hitstopMs: 75 }) } }, minRange: 60, range: 230, weight: 2, cooldownMs: 4500, phase: 0 },
  ],
};

/** Vem correndo e já chega estocando. */
export const boneRaider: EnemyDef = {
  ...bonewalker, id: 'bone-raider', name: 'Ossada saqueadora', hp: 134, power: 15, defense: 5, runSpeed: 214, attackIntervalMs: 800, xp: 17, loot: richer(boneLoot), look: { scale: 0.96, tint: 0xe8b98a },
  attacks: [
    { action: { ...slash, id: 'bone.raid', windupMs: 400, lunge: 52 }, minRange: 0, range: 86, weight: 3, cooldownMs: 0, phase: 0 },
    { action: { ...lunge, id: 'bone.rush', windupMs: 520, activeMs: 200, lunge: 210 }, minRange: 100, range: 280, weight: 3, cooldownMs: 2800, phase: 0 },
  ],
};

/** Veneno que arde mais tempo e um bote atrás do outro. */
export const spiderBlack: EnemyDef = {
  ...bogSpider, id: 'spider-black', name: 'Aranha negra', hp: 142, power: 14.5, defense: 6, radius: 22, runSpeed: 226, xp: 17, loot: richer(spiderLoot), look: { scale: 1.16, tint: 0x7a6f9a },
  attacks: [
    { action: { ...fangs, id: 'spider.venom', effect: { kind: 'arc', range: 66, angleDeg: 90, poison: { damage: 0.85, ms: 5000 }, ...impact({ damage: 0.55, knockback: 110, staggerMs: 200, hitstopMs: 40 }) } }, minRange: 0, range: 78, weight: 3, cooldownMs: 0, phase: 0 },
    { action: { ...pounce, id: 'spider.hunt', windupMs: 580, lunge: 260 }, minRange: 120, range: 300, weight: 3, cooldownMs: 3000, phase: 0 },
  ],
};

/** Ainda guarda a sala que mandaram guardar. Mais duro que os renegados; os que Aldric chama são só sombras dele. */
export const oathGuard: EnemyDef = {
  ...banditShield, id: 'oath-guard', name: 'Jurado de guarda', family: 'oathbound', hp: 112, power: 17, xp: 20, loot: richer(banditLoot), look: { scale: 1.08, tint: 0x8f9cff },
};
