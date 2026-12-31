import type { ActionDef, WeaponDef } from '../schema';
import { action, light, tree } from './base';

const none = { knockback: 0, staggerMs: 0, hitstopMs: 0 };

export const bookBasic: ActionDef = action({
  id: 'book.basic', name: 'Glifos', description: 'Ataque básico de livro.', icon: 'book', clip: 'book1',
  windupMs: 160, activeMs: 60, recoveryMs: 180, chainAfterMs: 130, moveScale: 0.85,
  effect: { kind: 'projectile', visual: 'glyph', speed: 520, radius: 11, range: 560, pierce: 0, count: 2, spreadDeg: 44, homing: 300, damage: 0.5, knockback: 60, staggerMs: 130, hitstopMs: 15 },
});

/** Magia arcana: quase nada explode; tudo prende, enfraquece, puxa ou rouba. */
export const book: WeaponDef = {
  id: 'book', name: 'Livro mágico', title: 'Livro de glifos', icon: 'book',
  basicCombo: [bookBasic],
  skills: tree([
    action({
      id: 'book.missiles', name: 'Escrita Viva', icon: 'missiles', clip: 'book1', fx: 'inkCast',
      description: 'Cinco glifos saem do livro e perseguem o alvo.',
      windupMs: 140, activeMs: 70, recoveryMs: 170, strikes: 5, moveScale: 0.9, manaCost: 8, cooldownMs: 3400,
      effect: { kind: 'projectile', visual: 'glyph', speed: 560, radius: 11, range: 700, pierce: 0, spreadDeg: 90, homing: 420, damage: 0.42, knockback: 40, staggerMs: 130, hitstopMs: 10 },
    }),
    action({
      id: 'book.grasp', name: 'Mãos do Abismo', icon: 'grasp', clip: 'book2', fx: 'abyssCast',
      description: 'Mãos de sombra seguram pelos pés quem estiver na área.',
      windupMs: 220, activeMs: 60, recoveryMs: 180, moveScale: 0.5, manaCost: 11, cooldownMs: 7500,
      effect: { kind: 'area', visual: 'grasp', at: 'target', reach: 560, radius: 105, delayMs: 250, ticks: 1, everyMs: 0, slow: { scale: 0, ms: 2200 }, damage: 1.9, ...none },
    }),
    action({
      id: 'book.drain', name: 'Dreno Vital', icon: 'drain', clip: 'book1', fx: 'bloodCast',
      description: 'Arranca vida do alvo: metade do dano volta para você.',
      windupMs: 180, activeMs: 60, recoveryMs: 180, moveScale: 0.7, manaCost: 11, cooldownMs: 6000,
      effect: { kind: 'projectile', visual: 'drain', speed: 760, radius: 13, range: 620, pierce: 0, homing: 260, leech: 0.5, damage: 2, ...light },
    }),
    action({
      id: 'book.vortex', name: 'Vórtice', icon: 'vortex', clip: 'book2', fx: 'arcaneCast',
      description: 'Um redemoinho arrasta os inimigos para o centro.',
      windupMs: 230, activeMs: 70, recoveryMs: 200, moveScale: 0.6, manaCost: 15, cooldownMs: 9500,
      effect: { kind: 'area', visual: 'vortex', at: 'target', reach: 580, radius: 160, delayMs: 200, ticks: 8, everyMs: 350, pull: 330, damage: 0.52, knockback: 0, staggerMs: 120, hitstopMs: 0 },
    }),
    action({
      id: 'book.curse', name: 'Palavra de Fraqueza', icon: 'curse', clip: 'book2', fx: 'abyssCast',
      description: 'Os amaldiçoados causam 35% menos dano por 6 segundos.',
      windupMs: 170, activeMs: 60, recoveryMs: 160, moveScale: 0.7, manaCost: 12, cooldownMs: 10000,
      effect: { kind: 'area', visual: 'curse', at: 'target', reach: 600, radius: 130, delayMs: 100, ticks: 1, everyMs: 0, weaken: { damage: 0.35, ms: 6000 }, damage: 1.9, ...light },
    }),
    action({
      id: 'book.wisp', name: 'Orbe Guardião', icon: 'orb', clip: 'book2', fx: 'arcaneCast',
      description: 'Um orbe acompanha você e fulmina o inimigo mais próximo por 9 segundos.',
      windupMs: 180, activeMs: 60, recoveryMs: 160, moveScale: 0.7, manaCost: 18, cooldownMs: 14000,
      effect: { kind: 'area', visual: 'wisp', at: 'self', reach: 0, radius: 290, delayMs: 300, ticks: 12, everyMs: 720, single: true, attached: true, damage: 0.48, knockback: 20, staggerMs: 130, hitstopMs: 0 },
    }),
    action({
      id: 'book.rift', name: 'Esfera Devoradora', icon: 'devour', clip: 'book1', fx: 'arcaneCast',
      description: 'Uma esfera lenta atravessa o campo, ferindo sem parar quem ela engole.',
      windupMs: 260, activeMs: 70, recoveryMs: 220, moveScale: 0.4, manaCost: 16, cooldownMs: 9000,
      effect: { kind: 'projectile', visual: 'devourer', speed: 150, radius: 44, range: 420, pierce: 200, rehitMs: 280, damage: 0.8, slow: { scale: 0.6, ms: 500 }, knockback: 0, staggerMs: 120, hitstopMs: 0 },
    }),
    action({
      id: 'book.forbidden', name: 'Leitura Proibida', icon: 'forbidden', clip: 'book2', fx: 'bloodCast',
      description: 'Por 8 segundos, a mana jorra e suas magias ferem 15% mais.',
      windupMs: 160, activeMs: 50, recoveryMs: 130, moveScale: 0.8, manaCost: 6, cooldownMs: 18000,
      effect: { kind: 'buff', visual: 'forbidden', ms: 8000, power: 0.15, mana: 4, damage: 1, ...none },
    }),
    action({
      id: 'book.time', name: 'Selo do Tempo', icon: 'timeSeal', clip: 'book2', fx: 'timeCast',
      description: 'Dentro do selo, os inimigos quase param, e sofrem 15% mais dano.',
      windupMs: 260, activeMs: 70, recoveryMs: 210, moveScale: 0.6, manaCost: 20, cooldownMs: 13000,
      effect: { kind: 'area', visual: 'timeSeal', at: 'target', reach: 580, radius: 150, delayMs: 250, ticks: 10, everyMs: 500, slow: { scale: 0.2, ms: 700 }, expose: { damage: 0.15, ms: 700 }, damage: 0.42, ...none },
    }),
    action({
      id: 'book.eclipse', name: 'Eclipse', icon: 'eclipse', clip: 'book2', fx: 'eclipseCast',
      description: 'A escuridão anda com você por 5 segundos e bebe a vida de todos em volta.',
      windupMs: 420, activeMs: 90, recoveryMs: 280, moveScale: 0, cancelWindup: false, manaCost: 32, cooldownMs: 26000,
      effect: { kind: 'area', visual: 'eclipse', at: 'self', reach: 0, radius: 230, delayMs: 0, ticks: 12, everyMs: 420, attached: true, leech: 0.12, damage: 0.85, knockback: 0, staggerMs: 150, hitstopMs: 0 },
    }),
  ]),
};
