import type { ActionDef, WeaponDef } from '../schema';
import { action, heavy, light, medium, tree } from './base';

export const staffBasic: ActionDef = action({
  id: 'staff.basic', name: 'Centelha', description: 'Disparo básico de cajado.', icon: 'staff', clip: 'staff1',
  windupMs: 190, activeMs: 60, recoveryMs: 220, chainAfterMs: 150, moveScale: 0.75,
  effect: { kind: 'projectile', visual: 'spark', speed: 640, radius: 12, range: 620, pierce: 0, homing: 90, damage: 1.02, knockback: 130, staggerMs: 170, hitstopMs: 25 },
});

/** Magia elemental: áreas, controle e grandes explosões; frágil enquanto conjura. */
export const staff: WeaponDef = {
  id: 'staff', name: 'Cajado', title: 'Cajado de brasa', icon: 'staff',
  basicCombo: [staffBasic],
  skills: tree([
    action({
      id: 'staff.fireball', name: 'Bola de Fogo', icon: 'bolt', clip: 'staff1', fx: 'fireCast',
      description: 'Explode ao acertar e deixa os inimigos queimando.',
      windupMs: 230, activeMs: 70, recoveryMs: 210, moveScale: 0.6, manaCost: 9, cooldownMs: 3200,
      effect: { kind: 'projectile', visual: 'fireball', speed: 560, radius: 18, range: 720, pierce: 0, blast: 86, burn: { damage: 0.5, ms: 3000 }, damage: 1.7, ...medium },
    }),
    action({
      id: 'staff.frost', name: 'Lança de Gelo', icon: 'iceLance', clip: 'staff1', fx: 'iceCast',
      description: 'Estilhaço que atravessa dois inimigos e os deixa lentos.',
      windupMs: 180, activeMs: 60, recoveryMs: 180, moveScale: 0.7, manaCost: 8, cooldownMs: 3600,
      effect: { kind: 'projectile', visual: 'iceLance', speed: 880, radius: 13, range: 720, pierce: 1, slow: { scale: 0.5, ms: 2500 }, damage: 1.9, ...light },
    }),
    action({
      id: 'staff.chain', name: 'Raio em Cadeia', icon: 'chain', clip: 'staff1', fx: 'stormCast',
      description: 'O raio salta de um inimigo para outro.',
      windupMs: 220, activeMs: 60, recoveryMs: 200, moveScale: 0.6, manaCost: 12, cooldownMs: 5000,
      effect: { kind: 'projectile', visual: 'lightning', speed: 1500, radius: 12, range: 620, pierce: 0, bounces: 4, homing: 600, damage: 2, ...light },
    }),
    action({
      id: 'staff.nova', name: 'Nova Gélida', icon: 'nova', clip: 'staff2', fx: 'iceCast',
      description: 'Um anel de gelo congela todos em volta.',
      windupMs: 260, activeMs: 80, recoveryMs: 220, moveScale: 0, manaCost: 15, cooldownMs: 8500,
      effect: { kind: 'area', visual: 'nova', at: 'self', reach: 0, radius: 150, delayMs: 0, ticks: 1, everyMs: 0, stunMs: 1400, slow: { scale: 0.5, ms: 3500 }, damage: 1.9, ...light },
    }),
    action({
      id: 'staff.flames', name: 'Círculo de Chamas', icon: 'flames', clip: 'staff2', fx: 'fireCast',
      description: 'Runas de fogo queimam o chão sob o alvo.',
      windupMs: 260, activeMs: 80, recoveryMs: 220, moveScale: 0.3, manaCost: 16, cooldownMs: 8500,
      effect: { kind: 'area', visual: 'flames', at: 'target', reach: 560, radius: 110, delayMs: 350, ticks: 10, everyMs: 400, damage: 0.47, knockback: 0, staggerMs: 90, hitstopMs: 0 },
    }),
    action({
      id: 'staff.blink', name: 'Passo Arcano', icon: 'blink', clip: 'cast', fx: 'arcaneCast', blink: 240,
      description: 'Some e reaparece adiante. Onde você estava, a magia explode.',
      windupMs: 60, activeMs: 60, recoveryMs: 90, moveScale: 0, manaCost: 13, cooldownMs: 6500,
      effect: { kind: 'area', visual: 'blink', at: 'self', reach: 0, radius: 100, delayMs: 0, ticks: 1, everyMs: 0, damage: 1.5, ...medium },
    }),
    action({
      id: 'staff.gale', name: 'Vendaval', icon: 'gale', clip: 'staff1', fx: 'galeCast',
      description: 'Rajada que arremessa para longe todos à frente.',
      windupMs: 180, activeMs: 90, recoveryMs: 220, moveScale: 0.4, manaCost: 13, cooldownMs: 7500,
      effect: { kind: 'arc', range: 210, angleDeg: 90, damage: 1.8, knockback: 900, staggerMs: 700, hitstopMs: 40 },
    }),
    action({
      id: 'staff.barrier', name: 'Barreira Arcana', icon: 'barrier', clip: 'staff2', fx: 'arcaneCast',
      description: 'Um escudo mágico absorve o dano por alguns segundos.',
      windupMs: 180, activeMs: 60, recoveryMs: 160, moveScale: 0.5, manaCost: 20, cooldownMs: 14000,
      effect: { kind: 'shield', visual: 'barrier', amount: 0.4, ms: 8000, damage: 1, knockback: 0, staggerMs: 0, hitstopMs: 0 },
    }),
    action({
      id: 'staff.storm', name: 'Tempestade', icon: 'storm', clip: 'staff2', fx: 'stormCast',
      description: 'Uma nuvem persegue o alvo e descarrega raios.',
      windupMs: 360, activeMs: 80, recoveryMs: 260, moveScale: 0, manaCost: 24, cooldownMs: 13000,
      effect: { kind: 'area', visual: 'storm', at: 'target', reach: 620, radius: 105, delayMs: 400, ticks: 9, everyMs: 420, follows: true, damage: 0.75, knockback: 20, staggerMs: 180, hitstopMs: 0 },
    }),
    action({
      id: 'staff.meteor', name: 'Meteoro', icon: 'meteor', clip: 'staff2', fx: 'meteorCast',
      description: 'Um círculo de runas marca o chão antes de o meteoro cair.',
      windupMs: 500, activeMs: 100, recoveryMs: 320, moveScale: 0, cancelWindup: false, manaCost: 34, cooldownMs: 26000,
      effect: { kind: 'area', visual: 'meteor', at: 'target', reach: 640, radius: 175, delayMs: 1000, ticks: 1, everyMs: 0, stunMs: 1200, burn: { damage: 2, ms: 4000 }, damage: 7.5, ...heavy },
    }),
  ]),
};
