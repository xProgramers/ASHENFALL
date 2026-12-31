/** Quanto o escudo ajuda quem luta cercado. Rodar: npm run balance */
import { writeFileSync } from 'node:fs';
import { expect, it } from 'vitest';
import { duel } from './bot';

const FOES = [['goblin', 5], ['wolf', 10], ['bandit', 14], ['bonewalker', 27]] as const;
const RUNS = 24;

it('escudo do guerreiro', () => {
  const out = ['# Defesa com escudo', '', 'Gerado por `npm run balance`. Espada contra três inimigos ao mesmo tempo, do nível do personagem, com peças incomuns. O jogador automático bloqueia 70% dos golpes avisados e não esquiva. "Sem escudo" usa a defesa comum às outras armas: 70% de corte, 150° de cobertura.', '', '| Três inimigos | Vida perdida sem escudo | Com escudo | Vitórias sem escudo | Com escudo |', '| --- | --- | --- | --- | --- |'];
  const gain: number[] = [];
  for (const [enemy, level] of FOES) {
    const run = (shield: boolean) => {
      const f = Array.from({ length: RUNS }, (_, i) => duel({ enemy, level, weapon: 'sword', react: 0.7, guard: true, count: 3, seed: i + 1, maxSeconds: 120, tweak: (d) => { if (!shield) delete d.weapons.sword.block; } }));
      return { lost: f.reduce((s, x) => s + x.lost, 0) / RUNS, win: f.filter((x) => x.win).length / RUNS };
    };
    const a = run(false), b = run(true), pct = (v: number) => `${Math.round(v * 100)}%`;
    out.push(`| ${enemy === 'goblin' ? 'Goblin' : enemy === 'wolf' ? 'Lobo cinzento' : enemy === 'bandit' ? 'Bandido da estrada' : 'Ossada'} (${level}) | ${pct(a.lost)} | ${pct(b.lost)} | ${pct(a.win)} | ${pct(b.win)} |`);
    gain.push(1 - b.lost / a.lost);
  }
  console.log(out.join('\n'), gain.map((g) => g.toFixed(2)).join(' '));
  writeFileSync('docs/defesa.md', `${out.join('\n')}\n`);
  expect(gain.reduce((s, x) => s + x, 0) / gain.length).toBeGreaterThan(0.15);
}, 60000);
