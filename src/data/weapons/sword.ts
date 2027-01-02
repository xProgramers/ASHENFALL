import type { WeaponDef } from '../schema';
import { action, heavy, light, medium, tree } from './base';

export const swordBasic1 = action({
  id: 'sword.basic1', name: 'Corte', description: 'Golpe básico de espada.', icon: 'sword', clip: 'attack1',
  windupMs: 100, activeMs: 80, recoveryMs: 180, chainAfterMs: 100, lunge: 22,
  effect: { kind: 'arc', range: 90, angleDeg: 120, damage: 1, knockback: 190, staggerMs: 220, hitstopMs: 50 },
});
export const swordBasic2 = action({
  ...swordBasic1, id: 'sword.basic2', name: 'Corte de volta', clip: 'attack2',
  effect: { kind: 'arc', range: 90, angleDeg: 130, damage: 1.15, knockback: 260, staggerMs: 240, hitstopMs: 60 },
});

const swordDodge = action({
  ...swordBasic1, id: 'sword.dodge', name: 'Estocada de passagem', clip: 'thrust', windupMs: 60, activeMs: 90, recoveryMs: 180, chainAfterMs: 100, lunge: 70,
  effect: { kind: 'line', length: 112, width: 46, damage: 1.1, ...medium },
});

/** Corpo a corpo: equilíbrio entre golpes rápidos, área e resposta ao bloqueio. */
export const sword: WeaponDef = {
  id: 'sword', name: 'Espada e escudo', title: 'Espada e escudo de recruta', icon: 'sword',
  // Cercado, o que falta é cobertura: o escudo segura quase tudo que não venha das costas e deixa andar na defesa.
  block: { reduction: 0.9, arcDeg: 270, counterWindowMs: 220, moveScale: 0.45 },
  basicCombo: [swordBasic1, swordBasic2], dodgeStrike: swordDodge,
  skills: tree([
    action({
      id: 'sword.quick', name: 'Corte Rápido', icon: 'quick', clip: 'attack1', fx: 'quick',
      description: 'Corte frontal quase sem preparação.',
      windupMs: 50, activeMs: 70, recoveryMs: 130, lunge: 34, manaCost: 5, cooldownMs: 2200,
      effect: { kind: 'arc', range: 96, angleDeg: 110, damage: 1.7, ...light },
    }),
    action({
      id: 'sword.thrust', name: 'Estocada', icon: 'thrust', clip: 'thrust', fx: 'thrust',
      description: 'Avanço curto que perfura todos os inimigos à frente.',
      windupMs: 120, activeMs: 110, recoveryMs: 230, moveScale: 0, lunge: 120, cancelWindup: false, manaCost: 12, cooldownMs: 3500,
      effect: { kind: 'line', length: 112, width: 48, damage: 2.4, knockback: 380, staggerMs: 420, hitstopMs: 90 },
    }),
    action({
      id: 'sword.cross', name: 'Golpe Cruzado', icon: 'cross', clip: 'attack1', fx: 'cross',
      description: 'Dois cortes consecutivos em cruz.',
      windupMs: 90, activeMs: 110, recoveryMs: 180, strikes: 2, lunge: 20, manaCost: 10, cooldownMs: 4000,
      effect: { kind: 'arc', range: 96, angleDeg: 130, damage: 1.5, ...medium },
    }),
    action({
      id: 'sword.whirl', name: 'Corte Circular', icon: 'whirl', clip: 'attack1', fx: 'whirl', spin: true,
      description: 'Gira a lâmina e atinge todos em volta.',
      windupMs: 130, activeMs: 200, recoveryMs: 200, manaCost: 14, cooldownMs: 5500,
      effect: { kind: 'arc', range: 112, angleDeg: 360, damage: 2.4, ...medium },
    }),
    action({
      id: 'sword.charge', name: 'Investida do Guerreiro', icon: 'charge', clip: 'thrust', fx: 'charge',
      description: 'Atravessa o campo contra o alvo e empurra quem estiver no caminho.',
      windupMs: 160, activeMs: 230, recoveryMs: 200, moveScale: 0, lunge: 300, cancelWindup: false, manaCost: 14, cooldownMs: 7000,
      effect: { kind: 'line', length: 60, width: 64, damage: 2.6, knockback: 560, staggerMs: 600, hitstopMs: 70 },
    }),
    action({
      id: 'sword.pierce', name: 'Lâmina Perfurante', icon: 'pierce', clip: 'thrust', fx: 'pierce',
      description: 'Estocada precisa que ignora a maior parte da defesa.',
      windupMs: 200, activeMs: 90, recoveryMs: 220, moveScale: 0.3, lunge: 30, manaCost: 14, cooldownMs: 6000,
      effect: { kind: 'line', length: 128, width: 36, damage: 3.2, ignoreDefense: 0.8, ...light },
    }),
    action({
      id: 'sword.riposte', name: 'Contra-ataque', icon: 'counter', clip: 'attack2', fx: 'riposte', needsBlock: true,
      description: 'Só logo após bloquear um golpe: resposta fulminante que atordoa.',
      windupMs: 40, activeMs: 90, recoveryMs: 180, lunge: 40, manaCost: 0, cooldownMs: 2500,
      effect: { kind: 'arc', range: 104, angleDeg: 150, damage: 3.6, stunMs: 1200, ...heavy },
    }),
    action({
      id: 'sword.dance', name: 'Dança das Lâminas', icon: 'dance', clip: 'attack1', fx: 'dance',
      description: 'Cinco cortes velozes, sem parar de andar.',
      windupMs: 100, activeMs: 90, recoveryMs: 200, strikes: 5, moveScale: 1, manaCost: 20, cooldownMs: 9000,
      effect: { kind: 'arc', range: 98, angleDeg: 140, damage: 1.1, knockback: 60, staggerMs: 200, hitstopMs: 25 },
    }),
    action({
      id: 'sword.rupture', name: 'Ruptura', icon: 'rupture', clip: 'attack2', fx: 'rupture',
      description: 'Golpe pesado que racha o chão e atordoa todos à frente.',
      windupMs: 380, activeMs: 100, recoveryMs: 320, moveScale: 0, lunge: 30, cancelWindup: false, manaCost: 22, cooldownMs: 11000,
      effect: { kind: 'line', length: 200, width: 90, damage: 5.4, stunMs: 1500, ...heavy },
    }),
    action({
      id: 'sword.execution', name: 'Execução Final', icon: 'execution', clip: 'attack2', fx: 'execution',
      description: 'Golpe supremo. Quanto menos vida o alvo tem, maior o dano.',
      windupMs: 450, activeMs: 110, recoveryMs: 380, moveScale: 0, lunge: 70, cancelWindup: false, manaCost: 32, cooldownMs: 26000,
      effect: { kind: 'arc', range: 124, angleDeg: 100, damage: 8, execute: 1, ...heavy },
    }),
  ]),
};
