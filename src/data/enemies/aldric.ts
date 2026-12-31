import type { EnemyDef } from '../schema';
import { bossLoot } from '../loot';
import { banditShield } from './bandits';
import { impact, strike, summon } from './base';

/** Sombra de quem jurou com ele. Só existe durante a luta. */
export const oathbound: EnemyDef = {
  ...banditShield, id: 'oathbound', name: 'Jurado sem nome', family: 'oathbound', hp: 86, power: 12, xp: 0, loot: [], look: { scale: 1.02, tint: 0x8f9cff },
};

/**
 * Chefe de Greenfall. Três fases: duelo; juramento (chama os antigos companheiros e parte o chão);
 * brasa (mais rápido, fogo por toda parte). Todo golpe perigoso é desenhado no chão antes de cair.
 */
export const aldric: EnemyDef = {
  id: 'aldric', name: 'Sir Aldric, o Juramento Partido', sprite: 'cavaleiro', family: 'aldric', rank: 'boss', behavior: 'aggressive', level: 1,
  hp: 4100, power: 13.5, defense: 12, radius: 27, walkSpeed: 74, runSpeed: 168, detectRange: 430, leashRange: 520,
  attackIntervalMs: 900, staggerImmunityMs: 5000, poise: 0.25, xp: 420, loot: bossLoot('oath-shard'), resist: { physical: 0.05, magic: 0.05 },
  attacks: [
    { action: strike({ id: 'aldric.cleave', name: 'Talho', clip: 'attack1', windupMs: 620, activeMs: 200, recoveryMs: 620, strikes: 2, lunge: 56, telegraph: true, effect: { kind: 'arc', range: 128, angleDeg: 120, ...impact({ damage: 0.95, knockback: 260, hitstopMs: 70 }) } }), minRange: 0, range: 122, weight: 4, cooldownMs: 0, phase: 0 },
    { action: strike({ id: 'aldric.lance', name: 'Arremetida', clip: 'thrust', windupMs: 860, activeMs: 300, recoveryMs: 760, lunge: 330, telegraph: true, crashMs: 1800, effect: { kind: 'line', length: 130, width: 54, ...impact({ damage: 1.6, knockback: 420, hitstopMs: 90 }) } }), minRange: 150, range: 420, weight: 3, cooldownMs: 4500, phase: 0 },
    { action: strike({ id: 'aldric.quake', name: 'Sentença', clip: 'staff2', windupMs: 1150, activeMs: 120, recoveryMs: 900, telegraph: true, fx: 'quake', effect: { kind: 'arc', range: 205, angleDeg: 360, ...impact({ damage: 1.9, knockback: 460, staggerMs: 340, hitstopMs: 100 }) } }), minRange: 0, range: 170, weight: 2, cooldownMs: 8000, phase: 0 },
    { action: strike({ id: 'aldric.oath', name: 'Juramento', clip: 'cast', windupMs: 1100, activeMs: 100, recoveryMs: 800, effect: summon('oathbound', 2, 2) }), minRange: 0, range: 900, weight: 1.5, cooldownMs: 26000, phase: 1 },
    { action: strike({ id: 'aldric.embers', name: 'Chuva de brasas', clip: 'cast', windupMs: 700, activeMs: 100, recoveryMs: 700, effect: { kind: 'area', visual: 'ember', at: 'target', reach: 700, radius: 74, delayMs: 950, ticks: 1, everyMs: 0, count: 6, scatter: 250, burn: { damage: 0.6, ms: 2000 }, ...impact({ damage: 1.2, knockback: 160, hitstopMs: 60 }) } }), minRange: 0, range: 640, weight: 3, cooldownMs: 6500, phase: 1 },
    { action: strike({ id: 'aldric.wave', name: 'Lâmina de brasa', clip: 'attack2', windupMs: 720, activeMs: 100, recoveryMs: 620, effect: { kind: 'projectile', visual: 'emberWave', speed: 380, radius: 18, range: 620, pierce: 0, count: 7, spreadDeg: 96, burn: { damage: 0.4, ms: 1500 }, ...impact({ damage: 1.05, knockback: 180, hitstopMs: 50 }) } }), minRange: 90, range: 520, weight: 3, cooldownMs: 5000, phase: 2 },
  ],
  phases: [
    { below: 0.66, say: 'Levantem-se. O juramento ainda vale.', pace: 1.1, opening: 'aldric.oath' },
    { below: 0.33, say: 'Então que queime comigo.', pace: 1.28, opening: 'aldric.embers' },
  ],
};
