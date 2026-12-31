import type { EnemyDef } from '../schema';
import { bossLoot } from '../loot';
import { impact, strike, summon } from './base';

/**
 * Chefe de Mourning. Três fases: vigília (cajado e pragas); pranto (chama os filhos, lágrimas caem do teto);
 * dilúvio (maré em leque e poças por toda parte). Todo golpe perigoso é desenhado no chão antes de cair.
 */
export const morvana: EnemyDef = {
  id: 'morvana', name: 'Morvana, a Mãe do Pranto', sprite: 'morvana', family: 'morvana', rank: 'boss', behavior: 'aggressive', level: 1,
  hp: 4350, power: 14, defense: 9, radius: 26, walkSpeed: 64, runSpeed: 138, detectRange: 440, leashRange: 540,
  attackIntervalMs: 900, staggerImmunityMs: 5000, poise: 0.25, xp: 460, loot: bossLoot('mourning-tear'), resist: { physical: 0, magic: 0.1 },
  attacks: [
    { action: strike({ id: 'morvana.sweep', name: 'Cajado fúnebre', clip: 'staff1', windupMs: 640, activeMs: 180, recoveryMs: 640, lunge: 50, telegraph: true, effect: { kind: 'arc', range: 134, angleDeg: 150, ...impact({ damage: 1.1, knockback: 300, hitstopMs: 70 }) } }), minRange: 0, range: 128, weight: 4, cooldownMs: 0, phase: 0 },
    { action: strike({ id: 'morvana.hexes', name: 'Pragas', clip: 'cast', windupMs: 720, activeMs: 90, recoveryMs: 640, fx: 'hexCast', effect: { kind: 'projectile', visual: 'hex', speed: 240, radius: 15, range: 700, pierce: 0, homing: 45, count: 3, spreadDeg: 80, ...impact({ damage: 0.95, knockback: 160, hitstopMs: 50 }) } }), minRange: 110, range: 560, weight: 3, cooldownMs: 3500, phase: 0 },
    { action: strike({ id: 'morvana.wail', name: 'Lamento', clip: 'staff2', windupMs: 1050, activeMs: 160, recoveryMs: 860, telegraph: true, fx: 'tideCast', effect: { kind: 'arc', range: 196, angleDeg: 360, slow: { scale: 0.6, ms: 1600 }, ...impact({ damage: 1.6, knockback: 560, staggerMs: 340, hitstopMs: 95 }) } }), minRange: 0, range: 180, weight: 2, cooldownMs: 8500, phase: 0 },
    { action: strike({ id: 'morvana.children', name: 'Venham, filhos', clip: 'cast', windupMs: 1100, activeMs: 100, recoveryMs: 800, fx: 'tideCast', effect: summon('mourner', 3, 3) }), minRange: 0, range: 900, weight: 1.5, cooldownMs: 26000, phase: 1 },
    { action: strike({ id: 'morvana.tears', name: 'Lágrimas', clip: 'cast', windupMs: 700, activeMs: 100, recoveryMs: 700, fx: 'tideCast', effect: { kind: 'area', visual: 'tear', at: 'target', reach: 700, radius: 72, delayMs: 950, ticks: 1, everyMs: 0, count: 7, scatter: 260, slow: { scale: 0.65, ms: 1200 }, ...impact({ damage: 1.2, knockback: 160, hitstopMs: 60 }) } }), minRange: 0, range: 640, weight: 3, cooldownMs: 6500, phase: 1 },
    { action: strike({ id: 'morvana.flood', name: 'Dilúvio', clip: 'staff2', windupMs: 760, activeMs: 100, recoveryMs: 640, fx: 'tideCast', effect: { kind: 'projectile', visual: 'tide', speed: 360, radius: 18, range: 640, pierce: 0, count: 8, spreadDeg: 110, slow: { scale: 0.7, ms: 1200 }, ...impact({ damage: 1.05, knockback: 240, hitstopMs: 50 }) } }), minRange: 80, range: 540, weight: 3, cooldownMs: 5000, phase: 2 },
    { action: strike({ id: 'morvana.mire', name: 'Lodo', clip: 'staff1', windupMs: 760, activeMs: 100, recoveryMs: 640, fx: 'venomCast', effect: { kind: 'area', visual: 'venomPool', at: 'target', reach: 700, radius: 82, delayMs: 1000, ticks: 8, everyMs: 600, count: 4, scatter: 230, poison: { damage: 0.26, ms: 3000 }, ...impact({ damage: 0.22, knockback: 0, staggerMs: 0, hitstopMs: 0 }) } }), minRange: 0, range: 600, weight: 2, cooldownMs: 11000, phase: 2 },
  ],
  phases: [
    { below: 0.66, say: 'Acordem, meus pequenos. Temos visita.', pace: 1.1, opening: 'morvana.children' },
    { below: 0.33, say: 'Ninguém mais vai me tirar vocês.', pace: 1.26, opening: 'morvana.tears' },
  ],
};
