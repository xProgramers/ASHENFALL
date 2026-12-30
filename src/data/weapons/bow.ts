import type { ActionDef, WeaponDef } from '../schema';
import { action, heavy, light, medium, tree } from './base';

const arrow = { kind: 'projectile', visual: 'arrow', speed: 1050, radius: 9, range: 780, pierce: 0 } as const;

export const bowBasic: ActionDef = action({
  id: 'bow.basic', name: 'Flecha', description: 'Disparo básico de arco.', icon: 'bow', clip: 'shoot',
  windupMs: 190, activeMs: 50, recoveryMs: 190, chainAfterMs: 130, moveScale: 0.85,
  effect: { ...arrow, damage: 1, knockback: 110, staggerMs: 160, hitstopMs: 25 },
});

/** À distância: mobilidade, precisão e controle do espaço. */
export const bow: WeaponDef = {
  id: 'bow', name: 'Arco', title: 'Arco de caça', icon: 'bow',
  basicCombo: [bowBasic],
  skills: tree([
    action({
      id: 'bow.double', name: 'Disparo Duplo', icon: 'double', clip: 'shoot', fx: 'draw',
      description: 'Duas flechas em sequência, sem perder o passo.',
      windupMs: 130, activeMs: 110, recoveryMs: 150, strikes: 2, moveScale: 1, manaCost: 6, cooldownMs: 2600,
      effect: { ...arrow, damage: 1, ...light },
    }),
    action({
      id: 'bow.leap', name: 'Salto Evasivo', icon: 'leap', clip: 'shoot', fx: 'leap', evades: true,
      description: 'Salta para longe do alvo e atira no ar, sem poder ser atingido.',
      windupMs: 40, activeMs: 220, recoveryMs: 130, moveScale: 0, lunge: -190, manaCost: 9, cooldownMs: 5000,
      effect: { ...arrow, damage: 1.6, ...medium },
    }),
    action({
      id: 'bow.fan', name: 'Leque de Flechas', icon: 'fan', clip: 'shoot', fx: 'draw',
      description: 'Cinco flechas abertas em leque.',
      windupMs: 220, activeMs: 60, recoveryMs: 200, manaCost: 12, cooldownMs: 5000,
      effect: { ...arrow, range: 520, count: 5, spreadDeg: 56, damage: 1.25, ...medium },
    }),
    action({
      id: 'bow.pierce', name: 'Flecha Perfurante', icon: 'pierce', clip: 'shoot', fx: 'draw',
      description: 'Atravessa todos os inimigos em linha.',
      windupMs: 260, activeMs: 60, recoveryMs: 190, manaCost: 12, cooldownMs: 5000,
      effect: { ...arrow, visual: 'pierceArrow', speed: 1300, radius: 14, range: 900, pierce: 30, ignoreDefense: 0.4, damage: 2.4, ...medium },
    }),
    action({
      id: 'bow.fire', name: 'Flecha Incendiária', icon: 'fireArrow', clip: 'shoot', fx: 'fireDraw',
      description: 'Explode em chamas e deixa os inimigos queimando.',
      windupMs: 250, activeMs: 60, recoveryMs: 200, manaCost: 14, cooldownMs: 6500,
      effect: { ...arrow, visual: 'fireArrow', blast: 80, burn: { damage: 1.4, ms: 4000 }, damage: 1.7, ...medium },
    }),
    action({
      id: 'bow.frost', name: 'Flecha Congelante', icon: 'frostArrow', clip: 'shoot', fx: 'frostDraw',
      description: 'O alvo e quem estiver perto ficam muito mais lentos.',
      windupMs: 230, activeMs: 60, recoveryMs: 190, manaCost: 12, cooldownMs: 7000,
      effect: { ...arrow, visual: 'frostArrow', blast: 96, slow: { scale: 0.4, ms: 3500 }, damage: 2, ...light },
    }),
    action({
      id: 'bow.trap', name: 'Armadilha Rúnica', icon: 'trap', clip: 'cast', fx: 'plant',
      description: 'Deixa uma runa no chão. Quem pisar fica preso por um instante.',
      windupMs: 180, activeMs: 50, recoveryMs: 180, manaCost: 14, cooldownMs: 10000,
      effect: { kind: 'area', visual: 'trap', at: 'self', reach: 0, radius: 82, delayMs: 350, ticks: 1, everyMs: 0, trapMs: 20000, damage: 2.6, stunMs: 2200, knockback: 0, staggerMs: 500, hitstopMs: 60 },
    }),
    action({
      id: 'bow.rain', name: 'Chuva de Flechas', icon: 'rain', clip: 'shoot', fx: 'draw',
      description: 'Flechas caem sobre a área do alvo por alguns segundos.',
      windupMs: 300, activeMs: 60, recoveryMs: 240, moveScale: 0.4, manaCost: 20, cooldownMs: 11000,
      effect: { kind: 'area', visual: 'arrowRain', at: 'target', reach: 620, radius: 130, delayMs: 450, ticks: 8, everyMs: 280, damage: 0.68, knockback: 30, staggerMs: 140, hitstopMs: 0 },
    }),
    action({
      id: 'bow.snipe', name: 'Tiro Certeiro', icon: 'snipe', clip: 'shoot', fx: 'snipe',
      description: 'Mira demorada. O acerto é sempre crítico.',
      windupMs: 700, activeMs: 70, recoveryMs: 260, moveScale: 0.15, cancelWindup: true, manaCost: 22, cooldownMs: 12000,
      effect: { ...arrow, visual: 'snipeArrow', speed: 1700, radius: 12, range: 1000, sureCrit: true, damage: 4.4, ...heavy },
    }),
    action({
      id: 'bow.storm', name: 'Revoada do Falcão', icon: 'falcon', clip: 'shoot', fx: 'falcon',
      description: 'Uma revoada de flechas de luz que perseguem o alvo.',
      windupMs: 380, activeMs: 95, recoveryMs: 300, strikes: 8, moveScale: 0.5, cancelWindup: false, manaCost: 32, cooldownMs: 26000,
      effect: { ...arrow, visual: 'falconArrow', speed: 700, homing: 420, spreadDeg: 70, damage: 1.45, knockback: 60, staggerMs: 200, hitstopMs: 15 },
    }),
  ]),
};
