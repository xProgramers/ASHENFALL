import { describe, expect, it } from 'vitest';
import { readFileSync, readdirSync } from 'node:fs';
import { ITEM_BASES, STACKS } from '../../src/data/items/bases';
import { createGameData } from '../../src/data';

const css = readFileSync('src/ui/theme-icones.css', 'utf8'), drawn = new Set([...css.matchAll(/data-ico="([^"]+)"/g)].map((m) => m[1]));

describe('desenhos da interface', () => {
  it('toda peça, material, arma e habilidade tem o seu', () => {
    const weapons = Object.values(createGameData().weapons);
    const used = [...Object.values(ITEM_BASES).map((b) => b.icon), ...Object.values(STACKS).map((s) => s.icon), ...weapons.flatMap((w) => [w.icon, ...w.skills.map((s) => s.action.icon)])];
    expect([...new Set(used)].filter((id) => !drawn.has(id))).toEqual([]);
  });
  it('as texturas citadas no estilo existem', () => {
    const files = new Set(readdirSync('public/assets/ui'));
    const cited = ['theme.css', ...readdirSync('src/ui/css').map((f) => `css/${f}`)].flatMap((f) => [...readFileSync(`src/ui/${f}`, 'utf8').matchAll(/url\('\/assets\/ui\/([^']+)'\)/g)].map((m) => m[1] ?? ''));
    expect(cited.length).toBeGreaterThan(10);
    expect(cited.filter((f) => !files.has(f))).toEqual([]);
  });
});
