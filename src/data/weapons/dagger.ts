import type { WeaponDef } from '../schema';
import { action, light, medium, tree } from './base';

const cut = { knockback: 60, staggerMs: 150, hitstopMs: 25 };

export const daggerBasic1 = action({
  id: 'dagger.basic1', name: 'Talho', description: 'Golpe básico de adaga.', icon: 'dagger', clip: 'dagger1',
  windupMs: 50, activeMs: 50, recoveryMs: 110, chainAfterMs: 45, lunge: 16, moveScale: 0.95,
  effect: { kind: 'arc', range: 74, angleDeg: 100, damage: 0.52, behind: 0.3, ...cut },
});
export const daggerBasic2 = action({ ...daggerBasic1, id: 'dagger.basic2', name: 'Talho de volta', clip: 'dagger2' });
export const daggerBasic3 = action({
  ...daggerBasic1, id: 'dagger.basic3', name: 'Ponta dupla', clip: 'thrust', windupMs: 65, activeMs: 60, recoveryMs: 130, chainAfterMs: 60, lunge: 26,
  effect: { kind: 'line', length: 86, width: 40, damage: 0.88, behind: 0.3, ...light },
});

/** Passa pelo alvo e termina nas costas dele. */
const daggerDodge = action({
  ...daggerBasic1, id: 'dagger.dodge', name: 'Corte de passagem', clip: 'dagger2', windupMs: 40, activeMs: 100, lunge: 105,
  effect: { kind: 'arc', range: 82, angleDeg: 160, damage: 0.57, behind: 0.3, ...cut },
});

/** Velocidade: golpes curtos que se encadeiam, feridas que se somam e prêmio para quem ataca pelas costas. */
export const dagger: WeaponDef = {
  id: 'dagger', name: 'Adagas', title: 'Par de adagas', icon: 'dagger',
  // Sem escudo, a defesa é não estar lá.
  dodge: { cooldownMs: 200, distance: 215 },
  basicCombo: [daggerBasic1, daggerBasic2, daggerBasic3], dodgeStrike: daggerDodge,
  skills: tree([
    action({
      id: 'dagger.twin', name: 'Presas Gêmeas', icon: 'twin', clip: 'dagger1', fx: 'twin',
      description: 'Dois cortes que abrem feridas. O alvo sangra, e as feridas se somam até cinco.',
      windupMs: 50, activeMs: 70, recoveryMs: 120, strikes: 2, lunge: 14, moveScale: 1, manaCost: 6, cooldownMs: 2600,
      effect: { kind: 'arc', range: 78, angleDeg: 110, damage: 0.75, bleed: { damage: 0.7, ms: 5000 }, ...cut },
    }),
    action({
      id: 'dagger.step', name: 'Passo Sombrio', icon: 'shadowStep', clip: 'dagger2', fx: 'shadow', shadow: 340,
      description: 'Some e reaparece às costas do alvo, já golpeando.',
      windupMs: 70, activeMs: 70, recoveryMs: 130, moveScale: 0, cancelWindup: false, manaCost: 10, cooldownMs: 5500,
      effect: { kind: 'arc', range: 84, angleDeg: 120, damage: 1.7, behind: 0.6, ...medium },
    }),
    action({
      id: 'dagger.wheel', name: 'Roda de Punhais', icon: 'knifeWheel', clip: 'cast', fx: 'knives',
      description: 'Nove punhais voam em todas as direções.',
      windupMs: 130, activeMs: 60, recoveryMs: 170, moveScale: 0.9, manaCost: 11, cooldownMs: 6000,
      effect: { kind: 'projectile', visual: 'knife', speed: 820, radius: 10, range: 330, pierce: 1, count: 9, spreadDeg: 320, damage: 1.7, ...light },
    }),
    action({
      id: 'dagger.roll', name: 'Deslize Cortante', icon: 'slide', clip: 'thrust', fx: 'slide', evades: true,
      description: 'Desliza por entre os inimigos sem poder ser atingido e corta todos no caminho.',
      windupMs: 40, activeMs: 200, recoveryMs: 110, moveScale: 0, lunge: 240, cancelWindup: false, manaCost: 10, cooldownMs: 6000,
      effect: { kind: 'line', length: 46, width: 78, damage: 1.9, ...cut },
    }),
    action({
      id: 'dagger.rend', name: 'Dilacerar', icon: 'rend', clip: 'dagger2', fx: 'rend',
      description: 'Rasga as feridas abertas: todo o sangramento que faltava vira dano na hora, e mais um pouco.',
      windupMs: 90, activeMs: 70, recoveryMs: 160, lunge: 24, manaCost: 12, cooldownMs: 6500,
      effect: { kind: 'arc', range: 82, angleDeg: 100, damage: 1.7, rend: 1.5, ...medium },
    }),
    action({
      id: 'dagger.smoke', name: 'Cortina de Fumaça', icon: 'smoke', clip: 'cast', fx: 'smokeCast',
      description: 'A fumaça engole quem está perto: lentos e às cegas, os inimigos causam menos dano.',
      windupMs: 90, activeMs: 50, recoveryMs: 120, moveScale: 1, manaCost: 14, cooldownMs: 12000,
      effect: { kind: 'area', visual: 'smoke', at: 'self', reach: 0, radius: 135, delayMs: 0, ticks: 9, everyMs: 450, damage: 0.22, slow: { scale: 0.5, ms: 700 }, weaken: { damage: 0.4, ms: 900 }, knockback: 0, staggerMs: 0, hitstopMs: 0 },
    }),
    action({
      id: 'dagger.frenzy', name: 'Frenesi', icon: 'frenzy', clip: 'cast', fx: 'frenzyCast',
      description: 'Por 7 segundos, ataca e anda muito mais rápido.',
      windupMs: 80, activeMs: 40, recoveryMs: 90, moveScale: 1, manaCost: 16, cooldownMs: 16000,
      effect: { kind: 'buff', visual: 'frenzy', ms: 7000, haste: 0.4, speed: 0.2, damage: 1, knockback: 0, staggerMs: 0, hitstopMs: 0 },
    }),
    action({
      id: 'dagger.throat', name: 'Corte Certeiro', icon: 'throat', clip: 'dagger1', fx: 'throat',
      description: 'Um só corte, sempre crítico, que deixa uma ferida funda.',
      windupMs: 170, activeMs: 70, recoveryMs: 180, moveScale: 0.6, lunge: 30, manaCost: 16, cooldownMs: 9000,
      effect: { kind: 'arc', range: 80, angleDeg: 80, damage: 2.9, sureCrit: true, bleed: { damage: 1.4, ms: 5000 }, ...medium },
    }),
    action({
      id: 'dagger.ambush', name: 'Emboscada', icon: 'ambush', clip: 'thrust', fx: 'ambush',
      description: 'Quase dobra o dano em quem está de costas, atordoado ou distraído.',
      windupMs: 220, activeMs: 70, recoveryMs: 220, moveScale: 0.6, lunge: 60, manaCost: 18, cooldownMs: 10000,
      effect: { kind: 'line', length: 92, width: 44, damage: 4.3, behind: 0.9, ...medium },
    }),
    action({
      id: 'dagger.shadows', name: 'Dança das Sombras', icon: 'shadows', clip: 'dagger2', fx: 'shadow', shadow: 380, evades: true,
      description: 'Salta de sombra em sombra: sete golpes, cada um às costas de um inimigo, sem poder ser atingido.',
      windupMs: 160, activeMs: 130, recoveryMs: 220, strikes: 7, moveScale: 0, cancelWindup: false, manaCost: 32, cooldownMs: 26000,
      effect: { kind: 'arc', range: 88, angleDeg: 130, damage: 1.35, behind: 0.3, ...cut },
    }),
  ]),
};
