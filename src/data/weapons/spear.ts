import type { WeaponDef } from '../schema';
import { action, heavy, light, medium, tree } from './base';

const tip = { from: 90, damage: 0.25 };

export const spearBasic1 = action({
  id: 'spear.basic1', name: 'Estocada curta', description: 'Golpe básico de lança.', icon: 'spear', clip: 'spear1',
  windupMs: 110, activeMs: 90, recoveryMs: 160, chainAfterMs: 90, lunge: 8, moveScale: 0.85,
  effect: { kind: 'line', length: 146, width: 38, damage: 0.95, tip, ...light },
});
export const spearBasic2 = action({
  ...spearBasic1, id: 'spear.basic2', name: 'Varredura', clip: 'spear2', windupMs: 140, activeMs: 110, recoveryMs: 190, chainAfterMs: 110,
  effect: { kind: 'arc', range: 130, angleDeg: 130, damage: 0.95, tip, ...light },
});

/** Alcance: a ponta fere mais que o cabo, e quase tudo aqui serve para decidir a que distância o inimigo fica. */
export const spear: WeaponDef = {
  id: 'spear', name: 'Lança', title: 'Lança de freixo', icon: 'spear',
  basicCombo: [spearBasic1, spearBasic1, spearBasic2],
  skills: tree([
    action({
      id: 'spear.long', name: 'Estocada Longa', icon: 'longThrust', clip: 'spear1', fx: 'longThrust',
      description: 'Alcança longe e fere mais ainda na ponta.',
      windupMs: 130, activeMs: 90, recoveryMs: 170, moveScale: 0.7, lunge: 20, manaCost: 7, cooldownMs: 3000,
      effect: { kind: 'line', length: 230, width: 40, damage: 1.9, tip: { from: 130, damage: 0.4 }, ...light },
    }),
    action({
      id: 'spear.trip', name: 'Rasteira', icon: 'trip', clip: 'spear2', fx: 'trip',
      description: 'Varre as pernas e derruba quem estiver à frente.',
      windupMs: 140, activeMs: 100, recoveryMs: 190, moveScale: 0.7, manaCost: 9, cooldownMs: 5500,
      effect: { kind: 'arc', range: 145, angleDeg: 150, damage: 1.8, stunMs: 900, knockback: 60, staggerMs: 500, hitstopMs: 60 },
    }),
    action({
      id: 'spear.hook', name: 'Fisgada', icon: 'hook', clip: 'spear1', fx: 'hook',
      description: 'Prende o inimigo ao longe e o arrasta até você.',
      windupMs: 150, activeMs: 90, recoveryMs: 180, moveScale: 0.5, manaCost: 9, cooldownMs: 6500,
      effect: { kind: 'line', length: 290, width: 44, damage: 1.7, pull: 1400, knockback: 0, staggerMs: 450, hitstopMs: 50 },
    }),
    action({
      id: 'spear.vault', name: 'Salto com Vara', icon: 'vault', clip: 'spear2', fx: 'vault', evades: true,
      description: 'Varre quem está perto e salta para trás, sem poder ser atingido.',
      windupMs: 50, activeMs: 230, recoveryMs: 120, moveScale: 0, lunge: -220, manaCost: 9, cooldownMs: 6000,
      effect: { kind: 'arc', range: 135, angleDeg: 180, damage: 1.8, ...medium },
    }),
    action({
      id: 'spear.throw', name: 'Lança Cravada', icon: 'javelin', clip: 'spear1', fx: 'hurl',
      description: 'Arremessa a lança e prende o alvo no chão por 2 segundos.',
      windupMs: 210, activeMs: 60, recoveryMs: 210, moveScale: 0.6, manaCost: 12, cooldownMs: 8000,
      effect: { kind: 'projectile', visual: 'javelin', speed: 1150, radius: 13, range: 620, pierce: 0, damage: 2.7, slow: { scale: 0, ms: 2000 }, ...light },
    }),
    action({
      id: 'spear.flurry', name: 'Cem Estocadas', icon: 'flurry', clip: 'spear1', fx: 'flurry',
      description: 'Seis estocadas seguidas, avançando sobre o alvo.',
      windupMs: 130, activeMs: 95, recoveryMs: 220, strikes: 6, moveScale: 0.5, lunge: 12, manaCost: 18, cooldownMs: 9500,
      effect: { kind: 'line', length: 165, width: 46, damage: 0.95, tip, knockback: 40, staggerMs: 190, hitstopMs: 20 },
    }),
    action({
      id: 'spear.zone', name: 'Roda de Freixo', icon: 'spearWheel', clip: 'spear2', fx: 'spearWheel', spin: true,
      description: 'Gira a lança pelo corpo todo e arremessa para longe quem cercou você.',
      windupMs: 160, activeMs: 200, recoveryMs: 230, moveScale: 0.4, manaCost: 14, cooldownMs: 9000,
      effect: { kind: 'arc', range: 160, angleDeg: 360, damage: 2.5, knockback: 760, staggerMs: 500, hitstopMs: 60 },
    }),
    action({
      id: 'spear.phalanx', name: 'Guarda da Falange', icon: 'phalanx', clip: 'cast', fx: 'phalanxCast',
      description: 'Por 6 segundos, sofre 25% menos dano, e quem golpeia de perto se fere na lança.',
      windupMs: 110, activeMs: 50, recoveryMs: 110, moveScale: 0.8, manaCost: 16, cooldownMs: 15000,
      effect: { kind: 'buff', visual: 'phalanx', ms: 6000, guard: 0.25, thorns: 1.6, damage: 1, knockback: 0, staggerMs: 0, hitstopMs: 0 },
    }),
    action({
      id: 'spear.rows', name: 'Fileira de Lanças', icon: 'spearRow', clip: 'spear1', fx: 'plantSpear',
      description: 'Lanças brotam do chão, uma após a outra, na direção do golpe.',
      windupMs: 260, activeMs: 80, recoveryMs: 240, moveScale: 0.2, manaCost: 20, cooldownMs: 11000,
      effect: { kind: 'area', visual: 'spikes', at: 'self', reach: 0, radius: 62, delayMs: 60, ticks: 1, everyMs: 0, count: 6, row: { gap: 66, everyMs: 80 }, damage: 2.7, ...medium },
    }),
    action({
      id: 'spear.dragon', name: 'Voo do Dragão', icon: 'dragon', clip: 'spear1', fx: 'dragon', evades: true,
      description: 'Atravessa o campo como um dragão, varando e atordoando todos no caminho.',
      windupMs: 420, activeMs: 280, recoveryMs: 320, moveScale: 0, lunge: 430, cancelWindup: false, manaCost: 32, cooldownMs: 26000,
      effect: { kind: 'line', length: 120, width: 90, damage: 9.5, ignoreDefense: 0.3, stunMs: 1300, ...heavy },
    }),
  ]),
};
