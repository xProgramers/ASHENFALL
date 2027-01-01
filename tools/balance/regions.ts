/** Relatório das lutas de cada região, cada inimigo no nível em que aparece. */
import { writeFileSync } from 'node:fs';
import { expect } from 'vitest';
import { createGameData } from '../../src/data';
import { QUESTS } from '../../src/data/world/quests';
import { WEAPON_IDS } from '../../src/shared/types';
import { duel, type Fight } from './bot';

const REGIONS: Record<string, { name: string; levels: Record<string, number> }> = {
  greenfall: { name: 'Greenfall', levels: { 'boar-old': 8, 'goblin-brute': 11, 'wolf-black': 14, 'bandit-huntress': 16, 'crystal-heart': 17, 'oath-guard': 20, 'bandit-marshal': 21, slime: 2, goblin: 5, 'goblin-captain': 7, 'goblin-captain/duelo': 12, boar: 8, wolf: 10, 'wolf-alpha': 12, 'slime-spitter': 12, bandit: 12, 'bandit-archer': 13, 'bandit-shield': 16, 'bandit-collector': 14, 'slime-mother': 15, aldric: 20 } },
  mourning: { name: 'Mourning', levels: { 'toad-bloated': 26, 'drowned-hulk': 28, 'pale-weaver': 28, 'bone-raider': 31, 'bell-ringer': 33, 'spider-black': 34, 'drowned-bride': 37, 'grave-warden': 38, 'bog-toad': 22, 'bog-spider': 24, 'web-spinner': 25, 'toad-king': 24, drowned: 27, bonewalker: 29, 'bone-archer': 29, 'bog-witch': 31, ferryman: 30, urda: 32, widow: 34, 'bone-guard': 38, 'bone-captain': 37, morvana: 40 } },
};
/** Metas do documento de visão, em segundos. */
const GOAL = { normal: [3, 5], elite: [15, 25], boss: [120, 240] } as const;
const data = createGameData(), fmt = (n: number, d = 1) => n.toFixed(d).replace('.', ',');

/** Cada região roda no próprio arquivo de teste, para que as duas corram ao mesmo tempo. */
export function fights(region: string): void {
  const { name, levels } = REGIONS[region] ?? { name: '', levels: {} };
  const out = [`# Lutas de ${name}`, '', 'Gerado por `npm run balance`. Um jogador automático do mesmo nível, com peças incomuns, que desvia de 70% dos golpes avisados. Os inimigos comuns são medidos em sequências de seis, sem descanso. A duração é a média das vitórias.', '', '| Inimigo | Nível | Arma | Segundos | Vitórias | Vida perdida | Poções |', '| --- | --- | --- | --- | --- | --- | --- |'];
  const wrong: string[] = [];
  // Só as vitórias têm duração: uma derrota contada como zero segundo puxava a média para baixo.
  const secs = (f: Fight[]) => { const won = f.filter((x) => x.win); return won.length ? fmt(won.reduce((s, x) => s + x.seconds, 0) / won.length) : 'sem vitória'; };
  for (const [id, level] of Object.entries(levels)) {
    // O duelo do fim do vale: o mesmo Grukk, no nível e com a vida da missão.
    const [enemy = id, extra] = id.split('/'), hp = extra ? (QUESTS['q-grukk']?.duel?.hp ?? 1) : 1, base = data.enemies[enemy], e = base && (extra ? { ...base, name: 'Grukk, na missão' } : base);
    if (!e) throw new Error(id);
    const runs = e.rank === 'normal' ? 10 : 12, all: Fight[] = [];
    for (const weapon of WEAPON_IDS) {
      const f = Array.from({ length: runs }, (_, i) => duel({ enemy, level, weapon, tweak: (d) => { const x = d.enemies[enemy]; if (x) x.hp *= hp; }, react: 0.7, rounds: e.rank === 'normal' ? 6 : 1, seed: i + 1, maxSeconds: 400 })), avg = (g: (x: Fight) => number) => f.reduce((s, x) => s + g(x), 0) / runs;
      all.push(...f);
      out.push(`| ${e.name} | ${level} | ${data.weapons[weapon].name} | ${secs(f)} | ${fmt(avg((x) => +x.win) * 100, 0)}% | ${fmt(avg((x) => x.lost) * 100, 0)}% | ${fmt(avg((x) => x.potions))} |`);
    }
    const won = all.filter((x) => x.win), mean = won.reduce((s, x) => s + x.seconds, 0) / Math.max(1, won.length), [lo, hi] = GOAL[e.rank];
    if (!won.length || mean < lo * 0.85 || mean > hi * 1.15) wrong.push(`${e.name}: ${mean.toFixed(1)} s, meta ${lo} a ${hi}`);
  }
  console.log(out.join('\n'));
  expect(wrong).toEqual([]);
  writeFileSync(`docs/lutas-${region}.md`, `${out.join('\n')}\n`);
}
