/** Relatórios da progressão: força das raridades, duração das lutas por nível e tempo para conseguir itens. Rodar: npm run balance */
import { writeFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { createGameData } from '../../src/data';
import { ASCENSION } from '../../src/data/balance/ascension';
import { ITEM_GROWTH, RARITY } from '../../src/data/balance/items';
import { ATTRIBUTES, ITEM_KINDS, RARITIES, SLOTS, type RarityId, type SlotId } from '../../src/shared/types';
import { Rng } from '../../src/shared/rng';
import { Inventory, type Gear } from '../../src/sim/items/Inventory';
import { baseOf, isWeapon, mainOf, rollItem } from '../../src/sim/items/item';
import { rollLoot } from '../../src/sim/items/loot';
import { derive, freePoints, newHero, zeroAttributes, type HeroStats } from '../../src/sim/progression/hero';
import { REFERENCE_KILLS_PER_MINUTE } from '../../src/data/balance/progression';
import { minutesForLevel, xpToNext } from '../../src/sim/progression/levels';
import { scaleEnemy } from '../../src/sim/progression/scaling';

const data = createGameData(), pd = data.player, goblin = data.enemies.goblin;
if (!goblin) throw new Error('sem goblin');
const k = (l: number) => 50 + 10 * l;
/** Quanto o elemento da arma soma ao dano de quem ataca sem parar: os mesmos pesos da seta de "melhor" na mochila. */
const element = (h: HeroStats) => 1 + h.flame * 0.25 + h.venom * 0.55 + h.storm * 0.13 + h.frost * 0.15;
const offense = (h: HeroStats) => h.power * (1 + h.crit * (h.critDamage - 1)) * (1 + h.haste) * element(h);
const tough = (h: HeroStats, l: number) => ((h.maxHp * (k(l) + h.defense)) / k(l)) * (1 + h.ward * 0.15);
const strength = (h: HeroStats, l: number) => Math.sqrt(offense(h) * tough(h, l));
const kindOfSlot = (s: SlotId) => (s === 'ring1' || s === 'ring2' ? 'ring' : s);
const points = (l: number) => { const n = (l - 1) * 3, a = zeroAttributes(); a.str = Math.round(n * 0.5); a.vit = n - a.str; return a; };
const pct = (v: number) => `${(v * 100).toFixed(0)}%`, pt = (v: number, d = 1) => v.toFixed(d).replace('.', ',');
const out: string[] = ['# Progressão', '', 'Gerado por `npm run balance`.', ''];

function setOf(r: RarityId, l: number, rng: Rng): Gear {
  return Object.fromEntries(SLOTS.map((s, i) => [s, rollItem(rng, i, kindOfSlot(s), l, r)]));
}

describe('progressão', () => {
  it('força das raridades', () => {
    const goal: Record<RarityId, number> = { common: 1, uncommon: 1.08, rare: 1.16, epic: 1.24, legendary: 1.3 };
    out.push('## Força de um conjunto completo do mesmo nível', '', 'Média entre dano e resistência; comum = 1,00. O efeito próprio dos lendários não entra na conta.', '', `| Nível | ${RARITIES.map((r) => RARITY[r].name).join(' | ')} |`, '| --- | --- | --- | --- | --- | --- |');
    for (const l of [5, 20, 60, 100]) {
      const rng = new Rng(7), mean = (r: RarityId) => { let s = 0; for (let i = 0; i < 400; i++) s += strength(derive(pd, l, points(l), setOf(r, l, rng), 'sword'), l); return s / 400; };
      const base = mean('common'), rel = RARITIES.map((r) => mean(r) / base);
      out.push(`| ${l} | ${rel.map((v) => pt(v, 2)).join(' | ')} |`);
      RARITIES.forEach((r, i) => { expect(rel[i], `${r} nível ${l}`).toBeGreaterThan(goal[r] - 0.05); expect(rel[i], `${r} nível ${l}`).toBeLessThan(goal[r] + 0.07); });
    }
    out.push('');
  });

  it('ascensão ajuda sem dispensar o começo', () => {
    out.push('## Força por ascensão', '', 'Mesmo nível, mesmas peças comuns daquele nível; sem ascensão = 1,00. A experiência a mais encurta o caminho até o 100.', '', '| Ascensão | Nível 1 | Nível 20 | Nível 60 | Nível 100 | Horas até o 100 |', '| --- | --- | --- | --- | --- | --- |');
    let hours = 0; for (let l = 1; l < 100; l++) hours += minutesForLevel(l) / 60;
    const at = (asc: number, l: number) => { const p = points(l); for (const a of ATTRIBUTES) p[a] += asc * ASCENSION.attributes; return strength(derive(pd, l, p, setOf('common', l, new Rng(7)), 'sword'), l); };
    for (let asc = 0; asc <= ASCENSION.max; asc++) {
      const row = [1, 20, 60, 100].map((l) => at(asc, l) / at(0, l));
      out.push(`| ${asc} | ${row.map((v) => pt(v, 2)).join(' | ')} | ${pt(hours / (1 + ASCENSION.xp * asc), 0)} |`);
      for (const v of row) { expect(v).toBeLessThan(1.25); if (asc) expect(v).toBeGreaterThan(1); }
    }
    out.push('');
  });

  it('item fraco não supera um muito mais alto', () => {
    const rng = new Rng(3);
    for (const kind of ITEM_KINDS) for (const l of [1, 20, 50, 80]) {
      let best = 0; for (let i = 0; i < 300; i++) best = Math.max(best, mainOf(rollItem(rng, 0, kind, l, 'legendary')).value);
      let worst = Infinity; for (let i = 0; i < 300; i++) worst = Math.min(worst, mainOf(rollItem(rng, 0, kind, l + 8, 'common')).value);
      expect(worst, `${kind} ${l}`).toBeGreaterThan(best);
    }
    const slots = SLOTS.filter((s) => s === 'sword' || !isWeapon(kindOfSlot(s)));
    for (const l of [5, 20, 60]) for (let i = 0; i < 50; i++) {
      const old = derive(pd, l + 20, points(l + 20), setOf('legendary', l, rng), 'sword'), now = derive(pd, l + 20, points(l + 20), setOf('common', l + 20, rng), 'sword');
      expect(strength(now, l + 20), `conjunto ${l} (${slots.length} peças)`).toBeGreaterThan(strength(old, l + 20));
    }
    expect(ITEM_GROWTH).toBe(1.025);
  });

  /** Uma jornada inteira: mata, recolhe, veste o melhor, distribui pontos; registra o que esperava encontrar em cada nível. */
  it('jornada até o nível 20', () => {
    const marks = [1, 2, 3, 5, 7, 10, 15, 20], runs = 60;
    const acc = new Map(marks.map((m) => [m, { ttk: 0, hits: 0, min: 0, kills: 0 }]));
    const first: Record<string, number[]> = { uncommon: [], rare: [], epic: [], legendary: [] };
    for (let run = 0; run < runs; run++) {
      const rng = new Rng(run + 1), inv = new Inventory(newHero('sword').inventory), spent = zeroAttributes();
      let level = 1, xp = 0, kills = 0, minutes = 0, noted = 0;
      while (level <= 20) {
        if (level > noted) {
          noted = level;
          for (let n = freePoints(level, spent), i = 0; n > 0; n--, i++) spent[i % 2 ? 'vit' : 'str']++;
          const m = acc.get(level);
          if (m) {
            const h = derive(pd, level, spent, inv.gear, 'sword'), g = scaleEnemy(goblin, level, pd), h1 = derive(pd, 1, zeroAttributes(), newHero('sword').inventory.gear, 'sword');
            m.ttk += (g.hp * (k(level) + g.defense)) / k(level) / offense(h) / ((goblin.hp * (k(1) + goblin.defense)) / k(1) / offense(h1));
            m.hits += tough(h, level) / g.power; m.min += minutes; m.kills += kills;
          }
        }
        const g = scaleEnemy(goblin, level, pd), h = derive(pd, level, spent, inv.gear, 'sword');
        kills++; minutes += 1 / REFERENCE_KILLS_PER_MINUTE; xp += g.xp;
        for (const c of rollLoot(rng, g, h.find, inv)) {
          if (c.kind === 'coins') inv.coins += c.amount;
          if (c.kind !== 'item') continue;
          const f = first[c.item.rarity];
          if (f && f.length <= run && !f[run]) f[run] = minutes;
          for (const slot of SLOTS) if (kindOfSlot(slot) === baseOf(c.item).kind) {
            const with_ = derive(pd, level, spent, { ...inv.gear, [slot]: c.item }, 'sword');
            if (strength(with_, level) > strength(derive(pd, level, spent, inv.gear, 'sword'), level)) { inv.gear[slot] = c.item; break; }
          }
        }
        while (xp >= xpToNext(level)) { xp -= xpToNext(level); level++; }
      }
      for (const f of Object.values(first)) if (f.length <= run) f[run] = Infinity;
    }
    out.push('## Jornada simulada', '', `${runs} personagens que caçam sem parar inimigos do próprio nível, a ${REFERENCE_KILLS_PER_MINUTE} abates por minuto, e vestem o que melhora.`, '',
      '| Nível | Minutos até chegar | Abates | Duração de uma luta (nível 1 = 1,00) | Golpes que aguenta |', '| --- | --- | --- | --- | --- |');
    for (const m of marks) {
      const a = acc.get(m); if (!a) continue;
      out.push(`| ${m} | ${pt(a.min / runs, 0)} | ${pt(a.kills / runs, 0)} | ${pt(a.ttk / runs, 2)} | ${pt(a.hits / runs)} |`);
      expect(a.ttk / runs, `luta no nível ${m}`).toBeGreaterThan(0.75); expect(a.ttk / runs, `luta no nível ${m}`).toBeLessThan(1.25);
      expect(a.hits / runs / (tough(derive(pd, 1, zeroAttributes(), newHero('sword').inventory.gear, 'sword'), 1) / goblin.power), `resistência no nível ${m}`).toBeGreaterThan(0.75);
      expect(a.hits / runs / (tough(derive(pd, 1, zeroAttributes(), newHero('sword').inventory.gear, 'sword'), 1) / goblin.power), `resistência no nível ${m}`).toBeLessThan(1.35);
    }
    out.push('', '| Primeiro item | Metade dos jogadores até | 90% até |', '| --- | --- | --- |');
    for (const [r, f] of Object.entries(first)) {
      const s = [...f].sort((a, b) => a - b), at = (q: number) => { const v = s[Math.floor(q * runs)] ?? Infinity; return Number.isFinite(v) ? `${pt(v, 0)} min` : 'depois do nível 20'; };
      out.push(`| ${RARITY[r as RarityId].name} | ${at(0.5)} | ${at(0.9)} |`);
    }
    out.push('');
    let total = 0; const at: number[] = []; for (let l = 1; l < 100; l++) { total += minutesForLevel(l); if ([10, 20, 50, 99].includes(l)) at.push(total / 60); }
    out.push('## Tempo total previsto', '', `Nível 11: ${pt(at[0] ?? 0)} h. Nível 21: ${pt(at[1] ?? 0)} h. Nível 51: ${pt(at[2] ?? 0)} h. Nível 100: ${pt(at[3] ?? 0)} h.`);
    expect(total / 60).toBeGreaterThan(35); expect(total / 60).toBeLessThan(45);
    expect(ATTRIBUTES.length).toBe(6); expect(pct(1)).toBe('100%');
    writeFileSync('docs/progressao.md', `${out.join('\n')}\n`);
    console.log(out.join('\n'));
  });
});
