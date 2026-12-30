import type { ActionDef } from '../schema';

/** Tempos: hipóteses do §4.1 do plano técnico, a validar jogando. */
export const swordBasic1: ActionDef = {
  id: 'sword.basic1', name: 'Corte', description: 'Golpe básico de espada.', icon: 'sword', clip: 'attack1',
  windupMs: 100, activeMs: 80, recoveryMs: 180, chainAfterMs: 100, moveScale: 0.25, lunge: 22,
  cancelWindup: true, cancelRecovery: true, manaCost: 0, cooldownMs: 0,
  effect: { kind: 'arc', range: 98, angleDeg: 120, damage: 1, knockback: 190, staggerMs: 220, hitstopMs: 50 },
};

export const swordBasic2: ActionDef = {
  ...swordBasic1, id: 'sword.basic2', name: 'Corte de volta', clip: 'attack2',
  effect: { kind: 'arc', range: 98, angleDeg: 130, damage: 1.15, knockback: 260, staggerMs: 240, hitstopMs: 60 },
};

export const swordThrust: ActionDef = {
  id: 'sword.thrust', name: 'Estocada', icon: 'thrust', clip: 'thrust',
  description: 'Avanço curto que perfura todos os inimigos à frente.',
  windupMs: 120, activeMs: 110, recoveryMs: 230, moveScale: 0, lunge: 120,
  cancelWindup: false, cancelRecovery: true, manaCost: 12, cooldownMs: 3500,
  effect: { kind: 'line', length: 118, width: 48, damage: 2.4, knockback: 380, staggerMs: 420, hitstopMs: 90 },
};

/** Existe só para demonstrar combate à distância; sai quando arco e cajado entrarem. */
export const demoBolt: ActionDef = {
  id: 'demo.bolt', name: 'Dardo de Brasa', icon: 'bolt', clip: 'cast',
  description: 'Projétil de demonstração do combate à distância.',
  windupMs: 220, activeMs: 60, recoveryMs: 220, moveScale: 0.2, lunge: 0,
  cancelWindup: true, cancelRecovery: true, manaCost: 9, cooldownMs: 1200,
  effect: { kind: 'projectile', visual: 'ember', speed: 760, radius: 12, range: 760, pierce: 0, damage: 1.5, knockback: 220, staggerMs: 260, hitstopMs: 40 },
};
