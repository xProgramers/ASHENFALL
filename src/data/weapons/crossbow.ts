import type { ActionDef, WeaponDef } from '../schema';
import { action, heavy, light, medium, tree } from './base';

const bolt = { kind: 'projectile', visual: 'quarrel', speed: 1400, radius: 10, range: 720, pierce: 0 } as const;

export const crossbowBasic: ActionDef = action({
  id: 'crossbow.basic', name: 'Virote', description: 'Disparo básico de besta.', icon: 'crossbow', clip: 'aim',
  windupMs: 190, activeMs: 50, recoveryMs: 380, chainAfterMs: 330, moveScale: 0.55,
  effect: { ...bolt, pierce: 1, ignoreDefense: 0.25, damage: 1.4, knockback: 260, staggerMs: 260, hitstopMs: 60 },
});

/** Disparos pesados: cada virote atravessa e pesa, mas é preciso escolher a hora, porque recarregar custa. */
export const crossbow: WeaponDef = {
  id: 'crossbow', name: 'Besta', title: 'Besta de caça', icon: 'crossbow',
  basicCombo: [crossbowBasic],
  skills: tree([
    action({
      id: 'crossbow.heavy', name: 'Virote Pesado', icon: 'heavyBolt', clip: 'aim', fx: 'crank',
      description: 'Um só alvo, arremessado para longe pelo impacto.',
      windupMs: 180, activeMs: 50, recoveryMs: 230, moveScale: 0.5, manaCost: 9, cooldownMs: 3800,
      effect: { ...bolt, visual: 'heavyQuarrel', radius: 14, damage: 2.5, knockback: 760, staggerMs: 500, hitstopMs: 100 },
    }),
    action({
      id: 'crossbow.scatter', name: 'Estilhaços', icon: 'scatter', clip: 'aim', fx: 'scatter',
      description: 'Uma carga de lascas à queima-roupa. O coice joga você para trás.',
      windupMs: 130, activeMs: 110, recoveryMs: 200, moveScale: 0, lunge: -110, manaCost: 10, cooldownMs: 5000,
      effect: { ...bolt, visual: 'shard', radius: 9, range: 230, count: 7, spreadDeg: 58, damage: 1.6, ...medium },
    }),
    action({
      id: 'crossbow.butt', name: 'Coronhada', icon: 'butt', clip: 'cast', fx: 'butt',
      description: 'Para quem chegou perto demais: atordoa e abre espaço.',
      windupMs: 70, activeMs: 80, recoveryMs: 130, moveScale: 0.6, lunge: 20, manaCost: 6, cooldownMs: 5500,
      effect: { kind: 'arc', range: 86, angleDeg: 120, damage: 1.5, stunMs: 1100, knockback: 460, staggerMs: 400, hitstopMs: 80 },
    }),
    action({
      id: 'crossbow.net', name: 'Rede', icon: 'net', clip: 'aim', fx: 'crank',
      description: 'Abre-se no alvo e prende todos ali por 2 segundos e meio.',
      windupMs: 180, activeMs: 50, recoveryMs: 210, manaCost: 11, cooldownMs: 9000,
      effect: { ...bolt, visual: 'net', speed: 760, radius: 14, range: 600, blast: 100, slow: { scale: 0, ms: 2500 }, damage: 1.6, knockback: 0, staggerMs: 150, hitstopMs: 20 },
    }),
    action({
      id: 'crossbow.ricochet', name: 'Ricochete', icon: 'ricochet', clip: 'aim', fx: 'crank',
      description: 'O virote atravessa todos e rebate nas paredes até quatro vezes.',
      windupMs: 200, activeMs: 50, recoveryMs: 230, moveScale: 0.5, manaCost: 12, cooldownMs: 6000,
      effect: { ...bolt, visual: 'ricochet', speed: 1100, range: 1100, pierce: 30, ricochets: 4, damage: 2.5, ...medium },
    }),
    action({
      id: 'crossbow.bomb', name: 'Virote-bomba', icon: 'bomb', clip: 'aim', fx: 'fuse',
      description: 'Gruda no alvo, acompanha-o por um segundo e explode.',
      windupMs: 210, activeMs: 50, recoveryMs: 230, moveScale: 0.5, manaCost: 14, cooldownMs: 8000,
      effect: { kind: 'area', visual: 'bomb', at: 'target', reach: 620, radius: 120, delayMs: 1000, ticks: 1, everyMs: 0, follows: true, damage: 3.4, ...heavy },
    }),
    action({
      id: 'crossbow.caltrops', name: 'Estrepes', icon: 'caltrops', clip: 'cast', fx: 'plantIron',
      description: 'Espalha pontas de ferro que ferem e atrasam quem passar por cima.',
      windupMs: 130, activeMs: 50, recoveryMs: 150, moveScale: 0.9, manaCost: 14, cooldownMs: 11000,
      effect: { kind: 'area', visual: 'caltrops', at: 'target', reach: 260, radius: 82, delayMs: 200, ticks: 12, everyMs: 500, count: 3, scatter: 130, slow: { scale: 0.5, ms: 700 }, damage: 0.3, knockback: 0, staggerMs: 0, hitstopMs: 0 },
    }),
    action({
      id: 'crossbow.turret', name: 'Sentinela', icon: 'turret', clip: 'cast', fx: 'plantIron',
      description: 'Monta uma besta no chão, que atira sozinha no inimigo mais próximo por 9 segundos.',
      windupMs: 220, activeMs: 50, recoveryMs: 180, moveScale: 0.4, manaCost: 20, cooldownMs: 15000,
      effect: { kind: 'area', visual: 'turret', at: 'self', reach: 52, radius: 390, delayMs: 400, ticks: 14, everyMs: 620, single: true, damage: 0.46, ...light },
    }),
    action({
      id: 'crossbow.repeater', name: 'Repetição', icon: 'repeater', clip: 'aim', fx: 'crank',
      description: 'Descarrega oito virotes em rajada, quase sem sair do lugar.',
      windupMs: 260, activeMs: 100, recoveryMs: 340, strikes: 8, moveScale: 0.25, manaCost: 22, cooldownMs: 12000,
      effect: { ...bolt, spreadDeg: 9, damage: 0.95, knockback: 50, staggerMs: 170, hitstopMs: 15 },
    }),
    action({
      id: 'crossbow.ballista', name: 'Tiro de Balista', icon: 'ballista', clip: 'aim', fx: 'ballista',
      description: 'Um virote do tamanho de uma lança vara tudo em linha e atordoa.',
      windupMs: 780, activeMs: 70, recoveryMs: 420, moveScale: 0.1, lunge: -40, cancelWindup: false, manaCost: 32, cooldownMs: 26000,
      effect: { ...bolt, visual: 'ballista', speed: 1900, radius: 30, range: 1100, pierce: 30, ignoreDefense: 0.6, stunMs: 1200, damage: 9, ...heavy },
    }),
  ]),
};
