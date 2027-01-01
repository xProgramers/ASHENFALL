import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { ART, artCell } from '../../src/data/items/art';
import { ITEM_BASES } from '../../src/data/items/bases';
import { UNIQUES } from '../../src/data/items/uniques';
import { DROP_SHOW } from '../../src/game/views/dropShow';
import { RARITIES } from '../../src/shared/types';

describe('arte dos equipamentos', () => {
  const png = readFileSync('public/assets/ui/itens.png'), width = png.readUInt32BE(16), height = png.readUInt32BE(20), cells = (width / ART.cell) * (height / ART.cell);
  it('todo modelo tem um desenho diferente em cada raridade, e todo lendário tem o seu', () => {
    const seen = new Set<number>();
    for (const b of Object.values(ITEM_BASES)) for (const rarity of RARITIES.slice(0, 4)) seen.add(artCell({ base: b.id, rarity }, b.kind));
    for (const u of Object.values(UNIQUES)) seen.add(artCell({ base: `${u.kind}-1`, rarity: 'legendary', unique: u.id }, u.kind));
    expect(seen.size).toBe(Object.keys(ITEM_BASES).length * 4 + Object.keys(UNIQUES).length);
    expect(Math.min(...seen)).toBe(0);
    expect(Math.max(...seen)).toBeLessThan(cells);
  });
  it('a folha tem a largura que o estilo e o jogo esperam', () => {
    expect(ART.columns).toBe(20); // theme.css e pecas.tsx
    expect(width).toBe(ART.cell * ART.columns); expect(height % ART.cell).toBe(0);
  });
  it('o espetáculo ao cair cresce com a raridade', () => {
    const all = RARITIES.map((r) => DROP_SHOW[r]);
    for (let i = 1; i < all.length; i++) for (const size of [(s: typeof all[0]) => s!.beam[1], (s: typeof all[0]) => s!.pool, (s: typeof all[0]) => s!.burst, (s: typeof all[0]) => s!.leap]) expect(size(all[i]!)).toBeGreaterThan(size(all[i - 1]!));
  });
});
