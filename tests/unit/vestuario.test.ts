import { existsSync, readdirSync, readFileSync } from 'node:fs';
import { deflateSync } from 'node:zlib';
import { describe, expect, it } from 'vitest';
import { ITEM_BASES } from '../../src/data/items/bases';
import { UNIQUES } from '../../src/data/items/uniques';
import { RARITIES, WEAPON_IDS, type CharacterManifest, type SlotId, type WeaponId } from '../../src/shared/types';
import { Easel, type Drawn } from '../../src/shared/wardrobe/compose';
import { frameNames, inflate, parseIndex, parseSheet, type Sheet } from '../../src/shared/wardrobe/format';
import { FACE, LEGENDS, lookKey, lookOf, PLACE_IDS, PLACES, plain, sheetOf, TRAVELLER, type Place } from '../../src/shared/wardrobe/names';
import { packAtlas } from '../../src/shared/wardrobe/pack';
import { Tailor, WHOLE, type Order, type Part } from '../../src/shared/wardrobe/tailor';
import { Workshop, type FromWorkshop } from '../../src/shared/wardrobe/workshop';

type Rgb = [number, number, number];
/** Desenho de teste: canto e linhas de [cor (0 = vazio), profundidade par]. */
interface Design { x: number; y: number; rows: [number, number][][] }
/** O que o preditor MED espera: a mediana entre a esquerda, acima e esquerda + acima - diagonal; com um vizinho vazio, o outro. */
function guess(d: Design, x: number, y: number): number {
  const v = (i: number, j: number) => (d.rows[j]?.[i]?.[1] ?? 0) / 2, e = v(x - 1, y), c = v(x, y - 1);
  return e && c ? ([e, c, e + c - v(x - 1, y - 1)].sort((a, b) => a - b)[1] ?? 0) : Math.max(e, c);
}
function ves(colors: Rgb[], flat: number[], frames: number[], designs: (Design | null)[]): Uint8Array<ArrayBuffer> {
  const u16 = (n: number) => [n & 255, n >> 8], size = (d: Design | null) => (d ? [d.x, d.y, d.rows[0]?.length ?? 0, d.rows.length] : [0, 0, 0, 0]);
  return new Uint8Array([
    2, 1, colors.length, 0, ...u16(frames.length), ...u16(designs.length), ...colors.flat(), ...flat, ...frames.flatMap(u16), ...designs.flatMap(size),
    ...designs.flatMap((d) => d?.rows.flat().map(([c]) => c) ?? []),
    ...designs.flatMap((d) => d?.rows.flatMap((r, y) => r.map(([c, z], x) => (c ? (z / 2 - guess(d, x, y) + 256) & 255 : 0))) ?? []),
  ]);
}
const RED: Rgb = [200, 0, 0], BLUE: Rgb = [0, 0, 200];
const one = (color: Rgb, rows: [number, number][][], x = 10, y = 10, flat = 0): Sheet => ({
  frames: new Uint16Array(1), boxes: new Uint8Array([x, y, rows[0]?.length ?? 0, rows.length]), starts: new Uint32Array(1),
  pixels: new Uint8Array(rows.flat().map(([c]) => c)), depths: new Uint8Array(rows.flat().map(([, z]) => z)), palette: new Uint8Array(color), flat: new Uint8Array([flat]),
});
const draw = (sheets: Sheet[], behind?: (Drawn | null)[]) => new Easel().draw(sheets.map((sheet) => ({ sheet, design: 0 })), behind);
const at = (d: Drawn | null, x: number, y: number) => {
  const v = d && x >= d.x && y >= d.y && x < d.x + d.w && y < d.y + d.h ? (d.rgba[(y - d.y) * d.w + x - d.x] ?? 0) : 0;
  return v ? [v & 255, (v >> 8) & 255, (v >> 16) & 255] : null;
};

describe('folha .ves', () => {
  it('lê cores, quadros, caixas e a profundidade guardada como erro de previsão', async () => {
    const raw = ves([RED, BLUE], [0, 1], [1, 0, 1], [null, { x: 3, y: 4, rows: [[[1, 200], [2, 90]], [[0, 0], [1, 8]]] }]);
    const s = parseSheet(await inflate(new Uint8Array(deflateSync(raw))));
    expect([...s.frames]).toEqual([1, 0, 1]);
    expect([...s.boxes]).toEqual([0, 0, 0, 0, 3, 4, 2, 2]);
    expect([...s.pixels]).toEqual([1, 2, 0, 1]);
    expect([...s.depths]).toEqual([200, 90, 0, 8]);
    expect([...s.palette]).toEqual([...RED, ...BLUE]); expect([...s.flat]).toEqual([0, 1]);
  });
  it('desfaz a previsão em cada caso: um vizinho só, diagonal alta, diagonal baixa, entre os dois e com volta', () => {
    const head = [2, 1, 1, 0, 1, 0, 1, 0, ...RED, 0, 0, 0, 0, 0, 3, 3], bytes = [10, 2, 1, 254, 3, 0, 0, 5, 250];
    // Metades: 10, 10+2, 12+1 | 10-2, (8+12-10)+3, vazio | vazio, 13+5, 18-6.
    const s = parseSheet(new Uint8Array([...head, 1, 1, 1, 1, 1, 0, 0, 1, 1, ...bytes]));
    expect([...s.depths]).toEqual([10, 12, 13, 8, 13, 0, 0, 18, 12].map((v) => v * 2));
    // Diagonal acima das duas (20; 10 e 12) usa a menor; abaixo das duas (5; 10 e 12), a maior.
    const corner = (x: number, c: number, e: number) => [...parseSheet(new Uint8Array([...head.slice(0, -2), 2, 2, 1, 1, 1, 1, x, (c - x) & 255, (e - x) & 255, 0])).depths].at(-1);
    expect(corner(20, 12, 10)).toBe(20); expect(corner(5, 12, 10)).toBe(24);
  });
  it('recusa folha cortada, com sobra, de outra versão ou incoerente', () => {
    const raw = ves([RED], [0], [0], [{ x: 0, y: 0, rows: [[[1, 6]]] }]);
    expect(() => parseSheet(raw.slice(0, -1))).toThrow(); expect(() => parseSheet(new Uint8Array([...raw, 0]))).toThrow();
    expect(() => parseSheet(new Uint8Array([1, ...raw.slice(1)]))).toThrow();
    expect(() => parseSheet(ves([RED], [0], [1], [null]))).toThrow();
    expect(() => parseSheet(ves([RED], [0], [0], [{ x: 95, y: 0, rows: [[[1, 6], [1, 6]]] }]))).toThrow();
    expect(() => parseSheet(ves([RED], [0], [0], [{ x: 0, y: 0, rows: [[[2, 6]]] }]))).toThrow();
  });
  it('a arma só traz os clipes dela, na ordem geral', () => {
    const i = parseIndex({ quadro: 96, dirs: ['S', 'E'], clipes: { idle: 1, walk: 1, shoot: 2 }, armas: { bow: ['shoot', 'idle'] } });
    expect(frameNames(i)).toEqual(['idle/S/00', 'idle/E/00', 'walk/S/00', 'walk/E/00', 'shoot/S/00', 'shoot/S/01', 'shoot/E/00', 'shoot/E/01']);
    expect(frameNames(i, 'bow')).toEqual(['idle/S/00', 'idle/E/00', 'shoot/S/00', 'shoot/S/01', 'shoot/E/00', 'shoot/E/01']);
  });
});

describe('composição', () => {
  // (200/255 × .16 + .105) × 255 = 58,775; .065 × 255 = 16,575; .1 × 255 = 25,5, que vai para o par.
  const RED_LINE = [59, 17, 26];
  it('fica o pixel mais perto; no empate, a primeira camada', () => {
    const near = one(BLUE, [[[1, 20]]]), far = one(RED, [[[1, 25], [1, 25]]]);
    expect(at(draw([far, near]), 10, 10)).toEqual(BLUE);
    expect(at(draw([far, near]), 11, 10)).toEqual(RED);
    expect(at(draw([one(RED, [[[1, 20]]]), near]), 10, 10)).toEqual(RED);
  });
  it('contorna por fora, sem as quinas, com a média dos vizinhos', () => {
    const d = draw([one(RED, [[[1, 20]]])]);
    expect([d?.x, d?.y, d?.w, d?.h]).toEqual([9, 9, 3, 3]);
    expect(at(d, 10, 9)).toEqual(RED_LINE); expect(at(d, 9, 10)).toEqual(RED_LINE);
    expect(at(d, 9, 9)).toBeNull();
    // Entre um vermelho e um azul: (100/255 × .16 + tinta) × 255 = 42,775; 16,575; 41,5, que vai para o par.
    expect(at(draw([one(RED, [[[1, 20]]]), one(BLUE, [[[1, 20]]], 12)]), 11, 10)).toEqual([43, 17, 42]);
  });
  it('escurece quem está mais de 9 atrás do vizinho, menos as cores lisas', () => {
    const step = (z: number, flat = 0) => at(draw([one(RED, [[[1, 20], [1, z]]], 10, 10, flat)]), 11, 10);
    expect(step(29)).toEqual(RED);
    // 200 × .42 + .105 × .35 × 255 = 93,37; .065 × .35 × 255 = 5,80; .1 × .35 × 255 = 8,925
    expect(step(30)).toEqual([93, 6, 9]);
    expect(step(30, 1)).toEqual(RED);
  });
  it('na borda do quadro o contorno não sai', () => {
    const d = draw([one(RED, [[[1, 20]]], 0, 95)]);
    expect([d?.x, d?.y, d?.w, d?.h]).toEqual([0, 94, 2, 2]);
  });
  it('a arma some atrás do corpo, inclusive do contorno dele, com folga de 1', () => {
    const body = draw([one(RED, [[[1, 50]]])]), arm = (z: number) => draw([one(BLUE, [[[1, z], [1, z], [1, z]]])], [body]);
    expect(at(arm(51), 10, 10)).toEqual(BLUE);
    const cut = arm(52);
    expect([at(cut, 10, 10), at(cut, 11, 10), at(cut, 12, 10)]).toEqual([null, null, BLUE]); // 11 é contorno do corpo
    expect(at(cut, 10, 9)).toBeNull(); expect(at(cut, 11, 9)).not.toBeNull();
    expect(cut?.x).toBe(11);
    expect(draw([one(BLUE, [[[1, 99]]])], [draw([one(RED, [[[0, 0], [1, 9], [0, 0]], [[1, 9], [1, 9], [1, 9]], [[0, 0], [1, 9], [0, 0]]], 9, 9)])])).toBeNull();
  });
  it('um quadro não deixa resto no seguinte', () => {
    const e = new Easel(), a = one(RED, [[[1, 20], [1, 40]]]), b = one(BLUE, [[[1, 60]]]), cloth = (sheet: Sheet) => [{ sheet, design: 0 }];
    const clean = new Easel().draw(cloth(b));
    e.draw(cloth(b), [e.draw(cloth(a))]);
    expect(e.draw(cloth(b))).toEqual(clean);
  });
});

it('empacota sem sobrepor, com desenhos iguais no mesmo lugar e quadro vazio sem nome', () => {
  const block = (w: number, h: number, v: number): Drawn => ({ x: 1, y: 2, w, h, rgba: new Uint32Array(w * h).fill(v), depth: new Uint8Array(w * h) });
  const drawn = [...Array.from({ length: 60 }, (_, i) => block(5 + (i * 7) % 40, 9 + (i * 13) % 50, i + 1)), block(5, 9, 1), null];
  const a = packAtlas(drawn.map((_, i) => `q${i}`), drawn), px = new Uint32Array(a.rgba.buffer);
  expect(a.frames.q60).toEqual(a.frames.q0); expect(a.frames.q61).toBeUndefined();
  expect(px).toHaveLength(a.width * a.height);
  for (const [i, d] of drawn.entries()) {
    const f = a.frames[`q${i}`];
    if (!d || !f) continue;
    expect([f.w, f.h, f.dx, f.dy]).toEqual([d.w, d.h, 1, 2]);
    for (let y = 0; y < f.h; y++) for (let x = 0; x < f.w; x++) expect(px[(f.y + y) * a.width + f.x + x]).toBe(d.rgba[0]);
  }
});

const WORN = [...Object.entries(PLACES), ...WEAPON_IDS.map((w) => [w, w])] as [Place | WeaponId, SlotId][];
const sheetsOf = (at: [Place | WeaponId, SlotId][]) => at.flatMap(([place, slot]) => [
  ...Object.values(ITEM_BASES).filter((b) => b.kind === slot).flatMap((b) => RARITIES.slice(0, 4).map((rarity) => sheetOf(place, { base: b.id, rarity }))),
  ...Object.values(UNIQUES).filter((u) => u.kind === slot).map((u) => sheetOf(place, { base: `${slot}-1`, rarity: 'legendary', unique: u.id })),
]);
const wearable = sheetsOf(WORN.filter(([at]) => at in PLACES));

describe('nomes das folhas', () => {
  it('cada modelo em cada raridade, e cada lendário que aparece no corpo ou na mão, tem a sua', () => {
    const expected = [...[...PLACE_IDS, ...WEAPON_IDS.map((w) => `arma-${w}`)].flatMap((p) => (p === 'elmo' || p === 'torso' ? [1, 2, 3, 4, 5, 6, 7, 8, 9, 10] : [1, 2, 3, 4, 5]).flatMap((t) => [...'abcd'].map((r) => `${p}-${t}${r}`))), ...Object.keys(LEGENDS)];
    expect(sheetsOf(WORN).sort()).toEqual(expected.sort());
    for (const [id, place] of Object.entries(LEGENDS)) expect(UNIQUES[id]?.kind, id).toBe(place in PLACES ? PLACES[place as Place] : place);
  });
  it('lugar vazio é roupa de viajante; lendário desconhecido usa o épico do modelo', () => {
    expect(lookOf({})).toEqual(TRAVELLER);
    expect(lookOf({ helmet: { base: 'helmet-3', rarity: 'rare' }, pants: { base: 'pants-5', rarity: 'legendary', unique: 'de-outra-versao' } })).toEqual({ ...TRAVELLER, elmo: 'elmo-3c', pernas: 'pernas-5d' });
    expect(lookOf({ sword: { base: 'sword-4', rarity: 'legendary', unique: 'brasa-faminta' }, bow: { base: 'bow-2', rarity: 'uncommon' } })).toEqual({ ...TRAVELLER, sword: 'brasa-faminta', bow: 'arma-bow-2b' });
    expect(lookKey('hero-f', TRAVELLER)).toBe(['hero-f/elmo-0/torso-0/maos-0/pernas-0/pes-0', ...WEAPON_IDS.map((w) => `arma-${w}-1a`)].join('/'));
  });
  it('os clipes com as pernas no corpo são os do manifesto', () => {
    for (const h of ['hero-m', 'hero-f']) expect((JSON.parse(readFileSync(`public/assets/characters/${h}.json`, 'utf8')) as CharacterManifest).whole).toEqual(WHOLE);
  });
});

describe('alfaiate', () => {
  const pixel = (color: Rgb, x: number, y: number, z: number, frames = 2) => new Uint8Array(deflateSync(ves([color], [0], Array<number>(frames).fill(0), [{ x, y, rows: [[[1, z]]] }])));
  const files = (extra: Record<string, Uint8Array<ArrayBuffer>> = {}): Record<string, Uint8Array<ArrayBuffer>> => ({
    'indice.json': new TextEncoder().encode(JSON.stringify({ quadro: 96, dirs: ['S'], clipes: { idle: 1, death: 1 }, armas: { sword: ['idle'] } })),
    ...Object.fromEntries([FACE, ...PLACE_IDS.map(plain)].map((n, i) => [`hero-m/${n}.ves`, pixel(RED, 20, 20 + i * 4, 50)])),
    'hero-m/arma-sword-1a.ves': pixel(BLUE, 30, 20, 50, 1), ...extra,
  });
  const order = (look: Partial<Order['look']> = {}): Order => ({ hero: 'hero-m', look: { ...TRAVELLER, ...look }, first: ['bow', 'sword'] });
  const shop = (fs: Record<string, Uint8Array<ArrayBuffer>>) => {
    const warned: string[] = [], read: string[] = [];
    const tailor = new Tailor((p) => { read.push(p); const f = fs[p]; return f ? Promise.resolve(f) : Promise.reject(new Error('arquivo ausente')); }, (t) => warned.push(t));
    return { tailor, warned, read };
  };
  const dress = async (t: Tailor, o: Order) => { const parts: Part[] = []; await t.dress(o, (p) => parts.push(p), () => Promise.resolve()); return Object.fromEntries(parts.map((p) => [p.layer, p])) as Partial<Record<Part['layer'], Part>>; };

  it('separa as pernas, menos nos clipes inteiros, e a arma só tem os quadros dela', async () => {
    const p = await dress(shop(files()).tailor, order());
    expect(Object.keys(p.legs?.frames ?? {})).toEqual(['idle/S/00']);
    expect(Object.keys(p.body?.frames ?? {})).toEqual(['idle/S/00', 'death/S/00']);
    expect(p.body?.frames['death/S/00']?.h).toBeGreaterThan(p.body?.frames['idle/S/00']?.h ?? 99);
    expect(Object.keys(p.sword?.frames ?? {})).toEqual(['idle/S/00']);
  });
  it('folha ausente, estragada ou com outro número de quadros vira a de viajante, com aviso', async () => {
    const good = await dress(shop(files()).tailor, order());
    for (const bad of [undefined, new Uint8Array([1, 2, 3]), pixel(BLUE, 5, 5, 6, 7)]) {
      const s = shop(files(bad && { 'hero-m/torso-3c.ves': bad })), p = await dress(s.tailor, order({ torso: 'torso-3c' }));
      expect(p.body).toEqual(good.body);
      expect(s.warned.filter((w) => w.includes('torso-3c'))).toHaveLength(1);
    }
  });
  it('sem nem a de viajante, o resto aparece; sem o índice, é erro', async () => {
    const fs = files(); delete fs['hero-m/torso-0.ves'];
    expect(Object.keys((await dress(shop(fs).tailor, order())).body?.frames ?? {})).toHaveLength(2);
    delete fs['indice.json'];
    await expect(dress(shop(fs).tailor, order())).rejects.toThrow();
  });
  it('não relê folha já aberta', async () => {
    const s = shop(files({ 'hero-m/elmo-1a.ves': pixel(BLUE, 20, 24, 50) }));
    await dress(s.tailor, order()); const before = s.read.filter((r) => !r.includes('arma-')).length;
    await dress(s.tailor, order({ elmo: 'elmo-1a' }));
    expect(s.read.filter((r) => !r.includes('arma-')).slice(before)).toEqual(['hero-m/elmo-1a.ves']);
  });
  it('trocar de arma muda só a arma; sem a folha dela, aparece a gasta', async () => {
    const s = shop(files({ 'hero-m/arma-sword-3c.ves': pixel(RED, 31, 20, 50, 1) })), a = await dress(s.tailor, order()), b = await dress(s.tailor, order({ sword: 'arma-sword-3c' }));
    expect(b.sword).not.toEqual(a.sword); expect(b.body).toEqual(a.body); expect(b.legs).toEqual(a.legs);
    expect((await dress(s.tailor, order({ sword: 'arma-sword-5d' }))).sword).toEqual(a.sword);
    expect(s.warned.filter((w) => w.includes('arma-sword-5d'))).toHaveLength(1);
  });
  it('pedido cancelado não entrega nada, e o último sai inteiro', async () => {
    const got: FromWorkshop[] = [];
    await new Promise<void>((end) => {
      const w = new Workshop(shop(files()).tailor, (m) => { got.push(m); if ('done' in m) end(); }, 0);
      w.receive({ id: 1, order: order() }); w.receive({ id: 2, order: order() }); w.receive({ id: 3, order: order() });
      w.receive({ cancel: 1 }); w.receive({ cancel: 2 });
    });
    expect(new Set(got.map((m) => m.id))).toEqual(new Set([3]));
    expect(got.flatMap((m) => ('part' in m ? [m.part.layer] : []))).toEqual(['legs', 'body', 'sword']);
  });
});

/* As folhas de verdade saem de tools/art/roupa; enquanto não existem, não há o que conferir. */
const DIR = 'public/assets/wardrobe', HEROES = ['hero-m', 'hero-f'] as const;
const has = (test: (f: string) => boolean) => HEROES.some((h) => existsSync(`${DIR}/${h}`) && readdirSync(`${DIR}/${h}`).some(test));
describe.each(HEROES)('arte do vestuário de %s', (hero) => {
  const check = async (names: [string, number][]) => {
    const wrong: string[] = [];
    for (const [n, frames] of names) {
      const file = `${DIR}/${hero}/${n}.ves`;
      if (!existsSync(file)) { wrong.push(`${n}: ausente`); continue; }
      try { const got = parseSheet(await inflate(new Uint8Array(readFileSync(file)))).frames.length; if (got !== frames) wrong.push(`${n}: ${got} quadros, não ${frames}`); } catch (e) { wrong.push(`${n}: ${String(e)}`); }
    }
    expect(wrong).toEqual([]);
  };
  const index = () => parseIndex(JSON.parse(readFileSync(`${DIR}/indice.json`, 'utf8')));
  it.skipIf(!existsSync(`${DIR}/indice.json`))('o índice conta os mesmos quadros do manifesto', () => {
    const m = JSON.parse(readFileSync(`public/assets/characters/${hero}.json`, 'utf8')) as CharacterManifest, i = index();
    expect(i.dirs).toEqual(m.dirs);
    expect(i.clipes).toEqual(Object.fromEntries(Object.entries(m.clips).map(([c, k]) => [c, k.frames])));
    expect(Object.keys(i.armas).sort()).toEqual([...WEAPON_IDS].sort());
  });
  it.skipIf(!existsSync(`${DIR}/indice.json`))('rosto e roupa de viajante estão inteiros', async () => {
    const i = index(), all = frameNames(i).length;
    await check([FACE, ...PLACE_IDS.map(plain)].map((n) => [n, all]));
  }, 60_000);
  it.skipIf(!existsSync(`${DIR}/indice.json`) || !has((f) => /-[1-5][a-d]\.ves$/.test(f)))('toda peça do jogo tem folha, com todos os quadros', async () => {
    const all = frameNames(index()).length;
    await check(wearable.map((n) => [n, all]));
  }, 120_000);
  it.skipIf(!existsSync(`${DIR}/indice.json`))('toda arma do jogo tem folha, com todos os quadros dela', async () => {
    const i = index();
    await check(WEAPON_IDS.flatMap((w) => sheetsOf([[w, w]]).map((n): [string, number] => [n, frameNames(i, w).length])));
  }, 120_000);
});
