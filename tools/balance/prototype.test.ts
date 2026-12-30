/**
 * Simulador do protótipo: um "jogador" automático luta com regras simples e mede o resultado.
 * Rodar: npm run balance
 */
import { describe, expect, it } from 'vitest';
import { STEP_MS } from '../../src/sim/world/World';
import type { PlayerCommand } from '../../src/sim/types';
import { Rig } from '../../tests/sim/helpers';

interface Bot { name: string; skills: boolean; /** chance de reagir a um aviso de golpe */ react: number }
const BOTS: Bot[] = [
  { name: 'iniciante (só ataca)', skills: false, react: 0 },
  { name: 'mediano (esquiva 60%)', skills: true, react: 0.6 },
  { name: 'atento (esquiva 95%)', skills: true, react: 0.95 },
];

function fight(bot: Bot, seed: number, enemies: number) {
  const r = new Rig(undefined, seed, undefined, 'sword');
  const list = Array.from({ length: enemies }, (_, i) => r.goblin(260, (i - (enemies - 1) / 2) * 70));
  const decided = new Map<object, boolean>();
  let engagedAt = -1, t = 0;
  for (; t < 60000 && r.p.state !== 'dead'; t += STEP_MS) {
    const alive = list.filter((g) => g.actor.state !== 'dead').sort((a, b) => d(a) - d(b));
    const near = alive[0];
    if (!near) break;
    function d(g: (typeof list)[number]) { return Math.hypot(g.actor.pos.x - r.p.pos.x, g.actor.pos.y - r.p.pos.y); }
    const cmd: Partial<PlayerCommand> = { aim: near.actor.pos };
    const threat = alive.find((g) => g.actor.action?.phase === 'windup' && g.actor.action.phaseMs > 320 && d(g) < 130);
    if (threat?.actor.action) {
      const act = threat.actor.action;
      if (!decided.has(act)) decided.set(act, r.world.rng.next() < bot.react);
      if (decided.get(act)) { cmd.dodgePressed = true; cmd.move = { x: -Math.sin(act.angle), y: Math.cos(act.angle) }; }
    }
    if (!cmd.dodgePressed) {
      if (d(near) < 95) { cmd.attack = true; if (bot.skills) for (const s of [1, 0] as const) { const k = r.world.arsenal.equipped(s); if (k && r.world.mana >= k.manaCost && r.world.arsenal.cooldownOf(k.id) === 0) { cmd.skillPressed = s; break; } } }
      else cmd.move = { x: near.actor.pos.x - r.p.pos.x, y: near.actor.pos.y - r.p.pos.y };
    }
    if (engagedAt < 0 && r.count('hit')) engagedAt = t;
    r.step(cmd);
  }
  return { win: r.p.state !== 'dead', ttk: (t - Math.max(0, engagedAt)) / 1000 / enemies, hpLost: (r.p.maxHp - r.p.hp) / r.p.maxHp };
}

describe('balanceamento do protótipo', () => {
  it('relatório de duelos', () => {
    const rows: Record<string, unknown>[] = [];
    for (const n of [1, 3]) for (const bot of BOTS) {
      const res = Array.from({ length: 60 }, (_, i) => fight(bot, i + 1, n));
      const avg = (f: (x: (typeof res)[number]) => number) => res.reduce((s, x) => s + f(x), 0) / res.length;
      rows.push({ inimigos: n, jogador: bot.name, vitorias: `${Math.round(avg((x) => +x.win) * 100)}%`, 's por inimigo': avg((x) => x.ttk).toFixed(1), 'vida perdida': `${Math.round(avg((x) => x.hpLost) * 100)}%` });
      if (n === 1) {
        // Meta do plano: inimigo comum do mesmo nível em 3 a 5 s.
        expect(avg((x) => x.ttk), bot.name).toBeGreaterThan(2.9);
        expect(avg((x) => x.ttk), bot.name).toBeLessThan(5.1);
      }
    }
    console.table(rows);
  });
});
