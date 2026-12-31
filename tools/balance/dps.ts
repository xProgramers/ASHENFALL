/** Dano por segundo "perfeito" num alvo parado: a melhor escolha de quatro habilidades, com mana e recarga reais. */
import { createGameData } from '../../src/data';
import type { ActionDef } from '../../src/data/schema';
import type { WeaponId } from '../../src/shared/types';
import { STEP_MS } from '../../src/sim/world/World';
import type { Slot } from '../../src/sim/weapons/Arsenal';
import { arena, Rig } from '../../tests/sim/helpers';

/** Distância de luta de cada arma: parada, no máximo de aproximação e a que começa a bater. */
export const STANCE: Record<WeaponId, { at: number; near: number; /** Abaixo disto, recua batendo. */ keep: number; reach: number; ranged: boolean }> = {
  sword: { at: 62, near: 70, keep: 0, reach: 92, ranged: false }, dagger: { at: 58, near: 60, keep: 0, reach: 80, ranged: false }, hammer: { at: 66, near: 72, keep: 0, reach: 98, ranged: false }, spear: { at: 105, near: 112, keep: 92, reach: 142, ranged: false },
  bow: { at: 240, near: 330, keep: 170, reach: 420, ranged: true }, crossbow: { at: 240, near: 330, keep: 170, reach: 420, ranged: true }, staff: { at: 240, near: 330, keep: 170, reach: 420, ranged: true }, book: { at: 220, near: 330, keep: 170, reach: 420, ranged: true },
};

const hits = (a: ActionDef): number => {
  // Um reforço vale o dano a mais que rende enquanto dura (um lutador típico causa 4,5 de dano por segundo, em vezes o poder).
  if (a.effect.kind === 'buff') return ((a.effect.power ?? 0) + (a.effect.haste ?? 0) + (a.effect.mana ?? 0) * 0.04 + (a.effect.guard ?? 0) * 0.2) * a.effect.ms * 0.0045;
  const e = a.effect, burn = e.burn?.damage ?? 0;
  return (e.damage * (e.sureCrit ? 1.6 : 1) + burn + (e.bleed?.damage ?? 0) + (e.rend ? 1.5 : 0)) * (e.kind === 'projectile' ? (e.returns ? 2 : e.rehitMs ? 5 : 1) : 1) * (a.strikes ?? 1) * (e.kind === 'area' ? e.ticks : 1);
};
export const busyMs = (a: ActionDef): number => a.windupMs + a.activeMs * (a.strikes ?? 1) + a.recoveryMs;
/** Dano por segundo de conjuração: quem vale mais entra primeiro. */
export const worth = (a: ActionDef): number => (a.effect.kind === 'shield' ? 0 : hits(a) / busyMs(a));

export function measure(weapon: WeaponId, skills: string[], seconds: number, enemies = 1): number {
  const data = createGameData(), gob = data.enemies.goblin;
  if (!gob) throw new Error('sem goblin');
  Object.assign(gob, { hp: 1e9, defense: 0, runSpeed: 0, power: 0 });
  const r = new Rig(arena(), 1, data, weapon), w = r.world, far = STANCE[weapon].at;
  w.arsenal.unlockAll();
  skills.forEach((id, i) => w.arsenal.equip(weapon, i as Slot, id));
  // Crítico entra pela média, sem sorteio.
  const start = { ...w.player.pos };
  const foes = Array.from({ length: enemies }, (_, i) => r.goblin(far + (i % 2) * 26, (i === 0 ? 0 : i % 2 ? 34 : -34) * Math.ceil(i / 2)).actor), at = foes.map((f) => ({ ...f.pos }));
  const order = ([0, 1, 2, 3] as const).filter((i) => i < skills.length).sort((a, b) => worth(w.arsenal.equipped(b) as ActionDef) - worth(w.arsenal.equipped(a) as ActionDef));
  for (let t = 0; t < seconds * 1000; t += STEP_MS) {
    const use = order.find((i) => { const d = w.arsenal.equipped(i); return d && w.arsenal.cooldownOf(d.id) === 0 && w.mana >= d.manaCost; });
    r.step({ aim: at[0] ?? start, attack: true, skillPressed: use ?? null });
    // Alvo e jogador ficam no lugar: mede dano, não perseguição.
    if (!w.player.action?.def.shadow) w.player.pos = { ...start };
    w.player.hp = w.player.maxHp;
    foes.forEach((f, i) => { f.pos = { ...(at[i] ?? f.pos) }; f.knock = { x: 0, y: 0 }; });
  }
  return foes.reduce((s, f) => s + f.maxHp - f.hp, 0) / seconds;
}

/** Testa todas as combinações de quatro. As que dependem de bloquear ficam de fora: o alvo não ataca. */
export function best(weapon: WeaponId): { dps: number; skills: string[] } {
  const pool = createGameData().weapons[weapon].skills.map((s) => s.action).filter((a) => !a.needsBlock && worth(a) > 0).map((a) => a.id);
  const all: { dps: number; skills: string[] }[] = [];
  for (let a = 0; a < pool.length; a++) for (let b = a + 1; b < pool.length; b++) for (let c = b + 1; c < pool.length; c++) for (let d = c + 1; d < pool.length; d++) {
    const skills = [pool[a], pool[b], pool[c], pool[d]] as string[];
    all.push({ skills, dps: measure(weapon, skills, 20) });
  }
  // Triagem curta; os melhores passam pela luta longa.
  return all.sort((x, y) => y.dps - x.dps).slice(0, 8).map((x) => ({ skills: x.skills, dps: measure(weapon, x.skills, 60) })).reduce((x, y) => (y.dps > x.dps ? y : x));
}
