import type { WeaponDef } from '../schema';
import { action, heavy, medium, tree } from './base';

const crush = { knockback: 480, staggerMs: 520, hitstopMs: 110 };

export const hammerBasic1 = action({
  id: 'hammer.basic1', name: 'Marretada', description: 'Golpe básico de martelo.', icon: 'hammer', clip: 'hammer1',
  windupMs: 250, activeMs: 90, recoveryMs: 240, chainAfterMs: 150, lunge: 20, moveScale: 0.6,
  effect: { kind: 'arc', range: 96, angleDeg: 90, damage: 2.05, ...heavy },
});
export const hammerBasic2 = action({
  ...hammerBasic1, id: 'hammer.basic2', name: 'Volta pesada', clip: 'hammer2', windupMs: 230, activeMs: 110, recoveryMs: 260, chainAfterMs: 170,
  effect: { kind: 'arc', range: 106, angleDeg: 190, damage: 2.05, ...heavy },
});

const hammerDodge = action({
  ...hammerBasic1, id: 'hammer.dodge', name: 'Encontrão', clip: 'hammer2', windupMs: 150, lunge: 34,
  effect: { kind: 'arc', range: 100, angleDeg: 120, damage: 2.25, ...heavy, knockback: 560 },
});

/** Alto impacto: lento, mas cada golpe interrompe, empurra ou atordoa. */
export const hammer: WeaponDef = {
  id: 'hammer', name: 'Martelo', title: 'Martelo de guerra', icon: 'hammer',
  basicCombo: [hammerBasic1, hammerBasic2], dodgeStrike: hammerDodge,
  skills: tree([
    action({
      id: 'hammer.smash', name: 'Esmagar', icon: 'smash', clip: 'hammer1', fx: 'smash',
      description: 'Pancada curta que deixa o alvo atordoado.',
      windupMs: 230, activeMs: 80, recoveryMs: 220, moveScale: 0.4, lunge: 24, manaCost: 9, cooldownMs: 4500,
      effect: { kind: 'arc', range: 100, angleDeg: 80, damage: 2.7, stunMs: 900, ...heavy },
    }),
    action({
      id: 'hammer.wave', name: 'Onda de Choque', icon: 'shockwave', clip: 'hammer1', fx: 'smash',
      description: 'O impacto corre pelo chão e atravessa todos à frente.',
      windupMs: 260, activeMs: 70, recoveryMs: 230, moveScale: 0.3, manaCost: 10, cooldownMs: 5000,
      effect: { kind: 'projectile', visual: 'shockwave', speed: 520, radius: 30, range: 380, pierce: 30, damage: 2.9, ...medium },
    }),
    action({
      id: 'hammer.throw', name: 'Martelo Retornante', icon: 'boomerang', clip: 'hammer2', fx: 'hurl',
      description: 'Arremessa o martelo, que atinge na ida e na volta à mão.',
      windupMs: 210, activeMs: 70, recoveryMs: 220, moveScale: 0.6, manaCost: 11, cooldownMs: 6000,
      effect: { kind: 'projectile', visual: 'hammer', speed: 620, radius: 20, range: 330, pierce: 30, returns: true, damage: 1.75, ...medium },
    }),
    action({
      id: 'hammer.leap', name: 'Salto Esmagador', icon: 'slam', clip: 'hammer1', fx: 'slamLeap', evades: true,
      description: 'Salta sobre o alvo e derruba todos onde cair.',
      windupMs: 120, activeMs: 300, recoveryMs: 260, moveScale: 0, lunge: 210, cancelWindup: false, manaCost: 14, cooldownMs: 8000,
      effect: { kind: 'area', visual: 'slam', at: 'self', reach: 0, radius: 120, delayMs: 0, ticks: 1, everyMs: 0, lands: true, damage: 4, stunMs: 600, ...crush },
    }),
    action({
      id: 'hammer.breaker', name: 'Quebra-armadura', icon: 'breaker', clip: 'hammer2', fx: 'breaker',
      description: 'Racha a proteção do alvo: por 6 segundos, ele sofre 20% mais dano de tudo.',
      windupMs: 240, activeMs: 90, recoveryMs: 230, moveScale: 0.5, lunge: 24, manaCost: 13, cooldownMs: 10000,
      effect: { kind: 'arc', range: 104, angleDeg: 110, damage: 2.8, expose: { damage: 0.2, ms: 6000 }, ...medium },
    }),
    action({
      id: 'hammer.spin', name: 'Redemoinho de Ferro', icon: 'ironSpin', clip: 'hammer2', fx: 'ironSpin', spin: true,
      description: 'Gira quatro vezes andando devagar, puxando os inimigos para dentro do golpe.',
      windupMs: 220, activeMs: 240, recoveryMs: 280, strikes: 4, moveScale: 0.55, cancelWindup: false, manaCost: 18, cooldownMs: 10000,
      effect: { kind: 'arc', range: 124, angleDeg: 360, damage: 1.6, pull: 420, knockback: 0, staggerMs: 260, hitstopMs: 40 },
    }),
    action({
      id: 'hammer.roar', name: 'Brado de Guerra', icon: 'roar', clip: 'cast', fx: 'roarCast',
      description: 'Por 8 segundos, sofre 30% menos dano e bate 15% mais forte.',
      windupMs: 160, activeMs: 60, recoveryMs: 140, moveScale: 0.6, manaCost: 16, cooldownMs: 18000,
      effect: { kind: 'buff', visual: 'roar', ms: 8000, guard: 0.3, power: 0.15, damage: 1, knockback: 0, staggerMs: 0, hitstopMs: 0 },
    }),
    action({
      id: 'hammer.quake', name: 'Terremoto', icon: 'quake', clip: 'hammer1', fx: 'smash',
      description: 'O chão treme por 3 segundos e mal deixa os inimigos andarem.',
      windupMs: 330, activeMs: 80, recoveryMs: 260, moveScale: 0, manaCost: 20, cooldownMs: 12000,
      effect: { kind: 'area', visual: 'tremor', at: 'self', reach: 0, radius: 175, delayMs: 0, ticks: 6, everyMs: 500, slow: { scale: 0.35, ms: 900 }, damage: 1.05, knockback: 0, staggerMs: 220, hitstopMs: 0 },
    }),
    action({
      id: 'hammer.colossus', name: 'Golpe do Colosso', icon: 'colossus', clip: 'hammer2', fx: 'colossus',
      description: 'Demora a sair, atravessa metade da defesa e lança todos para longe.',
      windupMs: 620, activeMs: 110, recoveryMs: 320, moveScale: 0.25, lunge: 40, cancelWindup: false, manaCost: 22, cooldownMs: 13000,
      effect: { kind: 'arc', range: 126, angleDeg: 150, damage: 7.8, ignoreDefense: 0.5, knockback: 900, staggerMs: 800, hitstopMs: 130 },
    }),
    action({
      id: 'hammer.mountain', name: 'Ira da Montanha', icon: 'mountain', clip: 'hammer1', fx: 'mountain',
      description: 'Colunas de pedra irrompem do chão por toda a volta.',
      windupMs: 480, activeMs: 100, recoveryMs: 340, moveScale: 0, cancelWindup: false, manaCost: 32, cooldownMs: 26000,
      effect: { kind: 'area', visual: 'spire', at: 'target', reach: 200, radius: 100, delayMs: 250, ticks: 2, everyMs: 450, count: 8, scatter: 270, stunMs: 1300, damage: 3.6, ...heavy },
    }),
  ]),
};
