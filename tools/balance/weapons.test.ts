/** Relatório de dano das armas. Falha se alguma sair de 15% da média. Rodar: npm run balance */
import { writeFileSync } from 'node:fs';
import { expect, it } from 'vitest';
import { createGameData } from '../../src/data';
import { WEAPON_IDS } from '../../src/shared/types';
import { best, busyMs, measure } from './dps';

it('dano por segundo em alvo único fica a até 15% da média', () => {
  const data = createGameData(), name = (id: string) => WEAPON_IDS.flatMap((w) => data.weapons[w].skills).find((s) => s.action.id === id)?.action.name ?? id;
  const rows = WEAPON_IDS.map((w) => { const b = best(w); return { w, ...b, basic: measure(w, [], 60), three: measure(w, b.skills, 60, 3) }; });
  const mean = rows.reduce((s, r) => s + r.dps, 0) / rows.length, pct = (v: number) => `${v >= 0 ? '+' : ''}${(v * 100).toFixed(1).replace('.', ',')}%`;
  const md = ['# Dano das armas', '', 'Gerado por `npm run balance`. Alvo parado, sem defesa, 60 s, nível 1, proficiência máxima, sem crítico sorteado, com mana e recarga reais.', '',
    '| Arma | Só ataque básico | Melhores quatro | Diferença da média | Três alvos | Quatro escolhidas |', '| --- | --- | --- | --- | --- | --- |',
    ...rows.map((r) => `| ${data.weapons[r.w].name} | ${r.basic.toFixed(1)} | ${r.dps.toFixed(1)} | ${pct(r.dps / mean - 1)} | ${r.three.toFixed(1)} | ${r.skills.map(name).join(', ')} |`), '',
    '## Cada habilidade sozinha, junto do ataque básico', '',
    ...WEAPON_IDS.flatMap((w) => [`**${data.weapons[w].name}**`, '', '| Habilidade | Alvo único | Três alvos | Duração | Mana |', '| --- | --- | --- | --- | --- |',
      ...data.weapons[w].skills.map(({ action: a }) => (a.needsBlock || a.effect.kind === 'shield') ? `| ${a.name} | depende da defesa | | ${busyMs(a)} ms | ${a.manaCost} |` : `| ${a.name} | ${measure(w, [a.id], 60).toFixed(1)} | ${measure(w, [a.id], 60, 3).toFixed(1)} | ${busyMs(a)} ms | ${a.manaCost} |`), '']), ''].join('\n');
  writeFileSync('docs/balanceamento.md', md.replace(/\n+$/, '\n'));
  console.log(md);
  for (const r of rows) expect(Math.abs(r.dps / mean - 1), data.weapons[r.w].name).toBeLessThan(0.15);
}, 120000);
