import type { EnemyDef } from '../schema';
import { eliteLoot } from '../loot';
import { banditArcher, banditShield, cut, stab } from './bandits';
import { impact, strike, summon } from './base';
import { boar } from './beasts';
import { slimeMother } from './slime';
import { bite, bogSpider, pounce, web } from './spiders';
import { bonewalker, claw, cleave, drowned, grab, lunge, slash } from './undead';

/*
 * O segundo elite de cada mapa, longe da estrada. Cada um guarda um tipo de peça rara,
 * para que valha a pena voltar a ele. Números do nível 1, como os demais.
 */

/** Vale de Greenfall. Cego de um olho e de muito mau humor. Errar a investida na parede o derruba. */
export const boarOld: EnemyDef = {
  ...boar, id: 'boar-old', name: 'Casco-Rachado', rank: 'elite', behavior: 'aggressive', hp: 600, power: 18, defense: 12, radius: 36, runSpeed: 150, detectRange: 420, leashRange: 900,
  attackIntervalMs: 900, staggerImmunityMs: 3000, poise: 0.3, xp: 78, loot: eliteLoot('boar-tusk', { hammer: 3, spear: 1, chest: 3, helmet: 3, pants: 2 }), look: { scale: 1.6, tint: 0xc9b09a },
  attacks: [
    { action: strike({ id: 'boar.toss', name: 'Cabeçada', clip: 'attack1', windupMs: 560, activeMs: 140, recoveryMs: 560, lunge: 50, effect: { kind: 'arc', range: 98, angleDeg: 120, ...impact({ damage: 1.1, knockback: 380, hitstopMs: 70 }) } }), minRange: 0, range: 104, weight: 3, cooldownMs: 0, phase: 0 },
    { action: strike({ id: 'boar.rampage', name: 'Desembesto', clip: 'thrust', windupMs: 900, activeMs: 950, recoveryMs: 700, lunge: 600, telegraph: true, crashMs: 2200, effect: { kind: 'line', length: 74, width: 78, ...impact({ damage: 1.7, knockback: 520, staggerMs: 380, hitstopMs: 90 }) } }), minRange: 140, range: 480, weight: 3, cooldownMs: 4500, phase: 0 },
    { action: strike({ id: 'boar.stamp', name: 'Tremor', clip: 'attack1', windupMs: 900, activeMs: 120, recoveryMs: 700, telegraph: true, effect: { kind: 'arc', range: 150, angleDeg: 360, ...impact({ damage: 1.3, knockback: 360, hitstopMs: 75 }) } }), minRange: 0, range: 130, weight: 2, cooldownMs: 6500, phase: 0 },
  ],
};

/** Campos do Norte. Nunca deixa chegar perto; quando deixa, é armadilha. */
export const banditHuntress: EnemyDef = {
  ...banditArcher, id: 'bandit-huntress', name: 'Vesna, a Caçadora', rank: 'elite', hp: 520, power: 17, defense: 7, radius: 21, runSpeed: 184, keepDistance: 270, detectRange: 560,
  attackIntervalMs: 850, staggerImmunityMs: 2600, poise: 0.5, xp: 80, loot: eliteLoot('bandit-seal', { bow: 3, crossbow: 3, dagger: 1.5, boots: 3, gloves: 3 }), look: { scale: 1.18, tint: 0xb8e0a0 },
  attacks: [
    { action: strike({ id: 'huntress.pair', name: 'Par de flechas', clip: 'shoot', windupMs: 560, activeMs: 60, recoveryMs: 420, effect: { kind: 'projectile', visual: 'arrow', speed: 680, radius: 9, range: 660, pierce: 0, count: 2, spreadDeg: 9, ...impact({ damage: 0.75, knockback: 130, staggerMs: 200, hitstopMs: 40 }) } }), minRange: 0, range: 520, weight: 3, cooldownMs: 0, phase: 0 },
    { action: strike({ id: 'huntress.fan', name: 'Leque', clip: 'shoot', windupMs: 860, activeMs: 60, recoveryMs: 560, effect: { kind: 'projectile', visual: 'arrow', speed: 560, radius: 9, range: 580, pierce: 0, count: 7, spreadDeg: 96, ...impact({ damage: 0.9, knockback: 160, hitstopMs: 40 }) } }), minRange: 0, range: 380, weight: 2, cooldownMs: 5000, phase: 0 },
    { action: strike({ id: 'huntress.rain', name: 'Chuva de flechas', clip: 'shoot', windupMs: 760, activeMs: 60, recoveryMs: 560, effect: { kind: 'area', visual: 'arrowRain', at: 'target', reach: 600, radius: 82, delayMs: 800, ticks: 3, everyMs: 260, ...impact({ damage: 0.6, knockback: 60, staggerMs: 160, hitstopMs: 30 }) } }), minRange: 120, range: 560, weight: 2, cooldownMs: 7500, phase: 0 },
    { action: strike({ id: 'huntress.pack', name: 'Assobio de caça', clip: 'shoot', windupMs: 900, activeMs: 80, recoveryMs: 500, effect: summon('wolf', 2, 2) }), minRange: 0, range: 560, weight: 2, cooldownMs: 18000, phase: 0 },
  ],
};

/** Gruta da Nascente. Uma geleia que engoliu a pedra azul, ou o contrário. */
export const crystalHeart: EnemyDef = {
  ...slimeMother, id: 'crystal-heart', name: 'Coração de Cristal', hp: 600, power: 17, defense: 8, radius: 34, runSpeed: 92, xp: 85, resist: { physical: 0.2, magic: -0.1 },
  loot: eliteLoot('slime-gel', { ring: 3, amulet: 3, staff: 3, book: 3 }), look: { scale: 1.9, tint: 0x8fd8ff },
  attacks: [
    { action: strike({ id: 'crystal.crush', name: 'Queda', clip: 'attack1', windupMs: 860, activeMs: 200, recoveryMs: 680, lunge: 130, telegraph: true, effect: { kind: 'arc', range: 98, angleDeg: 360, ...impact({ damage: 1.35, knockback: 360, hitstopMs: 80 }) } }), minRange: 0, range: 200, weight: 3, cooldownMs: 0, phase: 0 },
    { action: strike({ id: 'crystal.shards', name: 'Estilhaços', clip: 'cast', windupMs: 820, activeMs: 90, recoveryMs: 620, effect: { kind: 'projectile', visual: 'spit', speed: 360, radius: 13, range: 520, pierce: 0, count: 12, spreadDeg: 330, slow: { scale: 0.6, ms: 1500 }, ...impact({ damage: 0.75, knockback: 120, hitstopMs: 35 }) } }), minRange: 0, range: 380, weight: 2.5, cooldownMs: 5500, phase: 0 },
    { action: strike({ id: 'crystal.tears', name: 'Pingos da nascente', clip: 'cast', windupMs: 760, activeMs: 80, recoveryMs: 560, effect: { kind: 'area', visual: 'tear', at: 'target', reach: 520, radius: 64, delayMs: 850, ticks: 1, everyMs: 0, count: 4, scatter: 130, ...impact({ damage: 1, knockback: 90, hitstopMs: 45 }) } }), minRange: 90, range: 460, weight: 2, cooldownMs: 6500, phase: 0 },
  ],
};

/** Forte da Ordem. Quem manda nos escudos: só abre a guarda depois de golpear. */
export const banditMarshal: EnemyDef = {
  ...banditShield, id: 'bandit-marshal', name: 'O Marechal do Selo Rubro', rank: 'elite', hp: 430, power: 18, defense: 13, radius: 24, runSpeed: 142, detectRange: 460,
  attackIntervalMs: 1000, staggerImmunityMs: 2800, poise: 0.35, xp: 88, loot: eliteLoot('bandit-seal', { sword: 3, spear: 3, helmet: 3, chest: 3, gloves: 1 }), look: { scale: 1.28, tint: 0xffb0a0 },
  attacks: [
    { action: { ...cut, id: 'marshal.hew', clip: 'thrust', strikes: 1, windupMs: 560, activeMs: 130, recoveryMs: 820, lunge: 50, effect: { kind: 'arc', range: 104, angleDeg: 120, ...impact({ damage: 1.15, knockback: 260, hitstopMs: 60 }) } }, minRange: 0, range: 102, weight: 3, cooldownMs: 0, phase: 0 },
    { action: { ...stab, id: 'marshal.bash', clip: 'thrust', name: 'Carga de escudo', windupMs: 800, activeMs: 300, recoveryMs: 900, lunge: 330, crashMs: 1600, effect: { kind: 'line', length: 86, width: 62, ...impact({ damage: 1.5, knockback: 460, staggerMs: 340, hitstopMs: 80 }) } }, minRange: 120, range: 390, weight: 3, cooldownMs: 4500, phase: 0 },
    { action: strike({ id: 'marshal.orders', name: 'Formação', clip: 'thrust', windupMs: 900, activeMs: 80, recoveryMs: 700, effect: summon('bandit-archer', 2, 2) }), minRange: 0, range: 520, weight: 2, cooldownMs: 19000, phase: 0 },
  ],
};

/** Cais do Pranto. Tece com o que os barcos trazem. */
export const paleWeaver: EnemyDef = {
  ...bogSpider, id: 'pale-weaver', name: 'A Fiandeira Pálida', rank: 'elite', hp: 650, power: 16.5, defense: 7, radius: 32, runSpeed: 196, detectRange: 460,
  attackIntervalMs: 800, staggerImmunityMs: 2700, poise: 0.4, xp: 88, loot: eliteLoot('spider-silk', { gloves: 3, boots: 3, pants: 2, dagger: 2, amulet: 2 }), look: { scale: 1.65, tint: 0xf4f0ff },
  attacks: [
    { action: { ...bite, id: 'weaver.needle', windupMs: 440, strikes: 2, activeMs: 150, lunge: 46, effect: { kind: 'arc', range: 88, angleDeg: 90, poison: { damage: 0.35, ms: 4000 }, ...impact({ damage: 0.55, knockback: 110, hitstopMs: 45 }) } }, minRange: 0, range: 92, weight: 3, cooldownMs: 0, phase: 0 },
    { action: { ...web, id: 'weaver.shroud', name: 'Mortalha', windupMs: 700, effect: { kind: 'projectile', visual: 'web', speed: 320, radius: 18, range: 540, pierce: 0, count: 8, spreadDeg: 200, slow: { scale: 0.4, ms: 2400 }, ...impact({ damage: 0.6, knockback: 40, staggerMs: 140, hitstopMs: 30 }) } }, minRange: 0, range: 420, weight: 2, cooldownMs: 6000, phase: 0 },
    { action: { ...pounce, id: 'weaver.drop', windupMs: 760, lunge: 300, effect: { kind: 'line', length: 80, width: 72, poison: { damage: 0.45, ms: 4000 }, ...impact({ damage: 1.25, knockback: 300, hitstopMs: 70 }) } }, minRange: 120, range: 380, weight: 3, cooldownMs: 3600, phase: 0 },
  ],
};

/** Vila Submersa. Toca o sino que ninguém mais puxa. */
export const bellRinger: EnemyDef = {
  ...bonewalker, id: 'bell-ringer', name: 'O Sineiro', rank: 'elite', hp: 600, power: 18, defense: 10, radius: 25, runSpeed: 160, detectRange: 450,
  attackIntervalMs: 900, staggerImmunityMs: 2800, poise: 0.35, xp: 95, loot: eliteLoot('old-bone', { hammer: 3, helmet: 3, chest: 2, ring: 2 }), look: { scale: 1.34, tint: 0xd8b070 },
  attacks: [
    { action: { ...cleave, id: 'ringer.swing', windupMs: 660, lunge: 60, effect: { kind: 'arc', range: 116, angleDeg: 170, ...impact({ damage: 1.15, knockback: 300, hitstopMs: 65 }) } }, minRange: 0, range: 114, weight: 3, cooldownMs: 0, phase: 0 },
    { action: { ...cleave, id: 'ringer.toll', name: 'Badalada', clip: 'attack2', windupMs: 1050, recoveryMs: 760, effect: { kind: 'arc', range: 190, angleDeg: 360, slow: { scale: 0.6, ms: 1600 }, ...impact({ damage: 1.45, knockback: 400, staggerMs: 360, hitstopMs: 85 }) } }, minRange: 0, range: 160, weight: 2, cooldownMs: 6500, phase: 0 },
    { action: { ...lunge, id: 'ringer.rope', windupMs: 720, activeMs: 220, lunge: 280, effect: { kind: 'line', length: 100, width: 44, ...impact({ damage: 1.3, knockback: 280, hitstopMs: 65 }) } }, minRange: 120, range: 360, weight: 2.5, cooldownMs: 4000, phase: 0 },
    { action: strike({ id: 'ringer.mass', name: 'Chamar para a missa', clip: 'thrust', windupMs: 950, activeMs: 80, recoveryMs: 600, effect: summon('mourner', 3, 3) }), minRange: 0, range: 520, weight: 2, cooldownMs: 19000, phase: 0 },
  ],
};

/** Ninho da Viúva. Esperou no altar, depois no charco. */
export const drownedBride: EnemyDef = {
  ...drowned, id: 'drowned-bride', name: 'A Noiva do Charco', rank: 'elite', hp: 680, power: 17.5, defense: 8, radius: 23, runSpeed: 148, detectRange: 460,
  attackIntervalMs: 850, staggerImmunityMs: 2700, poise: 0.4, xp: 96, loot: eliteLoot('drowned-coin', { ring: 4, amulet: 4, staff: 1.5, book: 1.5, gloves: 1 }), look: { scale: 1.2, tint: 0xf0e4ff },
  attacks: [
    { action: { ...claw, id: 'bride.nails', strikes: 2, windupMs: 500, activeMs: 170, lunge: 56, effect: { kind: 'arc', range: 98, angleDeg: 120, ...impact({ damage: 0.75, knockback: 130, hitstopMs: 50 }) } }, minRange: 0, range: 98, weight: 3, cooldownMs: 0, phase: 0 },
    { action: { ...grab, id: 'bride.embrace', name: 'Abraço da noiva', windupMs: 820, lunge: 260, activeMs: 240, effect: { kind: 'line', length: 92, width: 62, slow: { scale: 0.4, ms: 2200 }, ...impact({ damage: 1.35, knockback: 70, hitstopMs: 75 }) } }, minRange: 100, range: 340, weight: 3, cooldownMs: 4000, phase: 0 },
    { action: strike({ id: 'bride.tears', name: 'Pranto', clip: 'cast', windupMs: 780, activeMs: 80, recoveryMs: 580, fx: 'tideCast', effect: { kind: 'area', visual: 'tear', at: 'target', reach: 560, radius: 66, delayMs: 850, ticks: 1, everyMs: 0, count: 5, scatter: 150, ...impact({ damage: 1.05, knockback: 90, hitstopMs: 45 }) } }), minRange: 80, range: 480, weight: 2, cooldownMs: 6000, phase: 0 },
  ],
};

/** Cripta do Segundo Santuário. Enterrou todos; esqueceu de si. */
export const graveWarden: EnemyDef = {
  ...bonewalker, id: 'grave-warden', name: 'O Coveiro sem Rosto', rank: 'elite', hp: 620, power: 18, defense: 11, radius: 26, runSpeed: 168, detectRange: 450,
  attackIntervalMs: 850, staggerImmunityMs: 2800, poise: 0.35, xp: 100, loot: eliteLoot('old-bone', { spear: 2.5, hammer: 1.5, sword: 2, pants: 3, boots: 2, chest: 2 }), look: { scale: 1.36, tint: 0x9ad8c8 },
  attacks: [
    { action: { ...slash, id: 'warden.spade', strikes: 2, activeMs: 180, windupMs: 540, lunge: 54, effect: { kind: 'arc', range: 108, angleDeg: 120, ...impact({ damage: 0.8, knockback: 170, hitstopMs: 50 }) } }, minRange: 0, range: 106, weight: 3, cooldownMs: 0, phase: 0 },
    { action: strike({ id: 'warden.graves', name: 'Sete palmos', clip: 'attack2', windupMs: 820, activeMs: 80, recoveryMs: 640, effect: { kind: 'area', visual: 'boneRain', at: 'target', reach: 560, radius: 66, delayMs: 900, ticks: 1, everyMs: 0, count: 5, scatter: 150, ...impact({ damage: 1.15, knockback: 110, hitstopMs: 50 }) } }), minRange: 90, range: 480, weight: 2, cooldownMs: 6000, phase: 0 },
    { action: { ...lunge, id: 'warden.drive', windupMs: 760, activeMs: 240, lunge: 310, effect: { kind: 'line', length: 108, width: 50, ...impact({ damage: 1.45, knockback: 320, hitstopMs: 70 }) } }, minRange: 120, range: 390, weight: 3, cooldownMs: 3800, phase: 0 },
    { action: strike({ id: 'warden.exhume', name: 'Desenterrar', clip: 'thrust', windupMs: 950, activeMs: 80, recoveryMs: 600, effect: summon('bonewalker', 2, 2) }), minRange: 0, range: 520, weight: 2, cooldownMs: 20000, phase: 0 },
  ],
};
