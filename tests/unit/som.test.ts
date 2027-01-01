import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { createGameData, ENEMIES } from '../../src/data';
import { BASIC, basicSound, coating, Fatigue, IMPACT, pickOther, SWING, weaponOf } from '../../src/game/effects/hitSounds';
import { CAST, elementOf, LAND, spellOf } from '../../src/game/effects/spellSounds';
import { levelOf, MusicMix, TRACKS, type Fight } from '../../src/game/effects/musicMix';
import { WEAPON_IDS } from '../../src/shared/types';

const run = (m: MusicMix, fight: Fight, ms: number) => { for (let t = 0; t < ms; t += 16) m.update(16, fight); };

describe('troca de música', () => {
  it('toca o ambiente até começar uma luta, e a luta entra depressa', () => {
    const m = new MusicMix();
    run(m, 'none', 4000);
    expect(m.levels).toEqual({ ambiente: 1, combate: 0, chefe: 0 });
    run(m, 'elite', 1000);
    expect(m.levels).toEqual({ ambiente: 0, combate: 1, chefe: 0 });
  });
  it('vencida a luta, a música some aos poucos e o ambiente volta', () => {
    for (const fight of ['elite', 'boss'] as const) {
      const m = new MusicMix(), t = fight === 'boss' ? 'chefe' : 'combate';
      run(m, fight, 2000);
      run(m, 'none', 1200 + 1000);
      expect(m.levels[t]).toBeGreaterThan(0.4);
      expect(m.levels[t]).toBeLessThan(0.9);
      expect(m.levels.ambiente).toBe(0);
      run(m, 'none', 7000);
      expect(m.levels).toEqual({ ambiente: 1, combate: 0, chefe: 0 });
    }
  });
  it('não pula se o inimigo some da vista por um instante', () => {
    const m = new MusicMix();
    run(m, 'elite', 2000);
    for (let i = 0; i < 5; i++) { run(m, 'none', 1000); expect(m.levels.combate).toBe(1); run(m, 'elite', 500); }
  });
  it('o chefe toma a música na hora e não a perde de imediato para um mini boss', () => {
    const m = new MusicMix();
    run(m, 'elite', 2000); run(m, 'boss', 1000);
    expect(m.levels).toEqual({ ambiente: 0, combate: 0, chefe: 1 });
    run(m, 'elite', 500); expect(m.playing).toBe('chefe');
    run(m, 'elite', 2000); expect(m.playing).toBe('combate');
  });
});

describe('músicas do jogo', () => {
  const ready = JSON.parse(readFileSync('public/assets/audio/musicas.json', 'utf8')) as string[];
  it('as faixas listadas existem, e há ao menos ambiente e combate', () => {
    expect(ready).toEqual(expect.arrayContaining(['ambiente', 'combate']));
    for (const t of ready) { expect(TRACKS).toContain(t); expect(readFileSync(`public/assets/audio/${t}.ogg`).length).toBeGreaterThan(100_000); }
  });
  it('sem a faixa do chefe, a de combate toca no lugar', () => {
    const m = new MusicMix(); run(m, 'boss', 1000);
    expect(levelOf('combate', m.levels, (t) => t !== 'chefe')).toBe(1);
    expect(levelOf('combate', m.levels, () => true)).toBe(0);
    expect(levelOf('ambiente', m.levels, (t) => t !== 'chefe')).toBe(0);
  });
});

describe('sons de golpe', () => {
  const index = JSON.parse(readFileSync('public/assets/audio/golpes.json', 'utf8')) as Record<string, unknown[]>;
  it('toda arma tem golpe e balanço, com variações suficientes', () => {
    for (const w of WEAPON_IDS) { expect(index[IMPACT[w]]?.length, w).toBeGreaterThanOrEqual(4); expect(index[SWING[w]]?.length, w).toBeGreaterThanOrEqual(3); }
  });
  it('o som escolhido toca só no ataque básico da arma', () => {
    for (const s of Object.values(BASIC).flatMap((b) => Object.values(b))) expect(index[s]?.length, s).toBeGreaterThanOrEqual(4);
    const { weapons } = createGameData();
    for (const w of WEAPON_IDS) {
      for (const a of weapons[w].basicCombo) expect(basicSound(a.id, 'attack') ?? basicSound(a.id, 'hit'), a.id).toBe(Object.values(BASIC[w])[0]);
      for (const s of weapons[w].skills) expect(basicSound(s.action.id, 'attack') ?? basicSound(s.action.id, 'hit'), s.action.id).toBeNull();
    }
    expect(basicSound('goblin.basic', 'hit')).toBeNull();
  });
  it('toda magia do cajado e do livro tem som do seu elemento', () => {
    const { staff, book } = createGameData().weapons, el = (id: string) => { const a = [...staff.basicCombo, ...book.basicCombo, ...staff.skills.map((s) => s.action), ...book.skills.map((s) => s.action)].find((x) => x.id === id); return a && spellOf(a.effect); };
    for (const w of [staff, book]) for (const a of [...w.basicCombo, ...w.skills.map((s) => s.action)]) {
      if ('visual' in a.effect) expect(elementOf(a.effect.visual), a.id).not.toBeNull();
      const e = spellOf(a.effect);
      for (const id of [CAST[e], LAND[e]]) if (id) expect(index[id]?.length, `${a.id}: ${id}`).toBeGreaterThanOrEqual(e === 'meteoro' ? 2 : 3);
    }
    expect([el('staff.fireball'), el('staff.frost'), el('staff.chain'), el('staff.gale'), el('book.curse')]).toEqual(['fogo', 'gelo', 'raio', 'vento', 'sombra']);
    expect(Object.entries(LAND).filter(([, id]) => !id).map(([e]) => e)).toEqual(['centelha', 'arcano', 'sombra', 'vento', 'meteoro']);
    expect(index.meteoro?.length).toBeGreaterThanOrEqual(2);
    expect(elementOf('arrow')).toBeNull();
  });
  it('armadura e osso soam por cima do golpe', () => {
    const of = (id: string) => coating(ENEMIES.find((e) => e.id === id)!);
    expect(of('aldric')).toBe('armadura'); expect(of('bandit-shield')).toBe('armadura'); expect(of('bonewalker')).toBe('osso'); expect(of('goblin')).toBeNull();
    expect(weaponOf('sword.basic1')).toBe('sword'); expect(weaponOf('goblin.smash')).toBeNull();
  });
  it('nunca repete a mesma variação em seguida', () => {
    for (let last = 0; last < 6; last++) for (let r = 0; r < 1; r += 0.01) { const i = pickOther(6, last, r); expect(i).not.toBe(last); expect(i).toBeGreaterThanOrEqual(0); expect(i).toBeLessThan(6); }
  });
  it('golpes seguidos baixam o volume até um piso, e um respiro o devolve', () => {
    const f = new Fatigue(); let g = 1;
    for (let i = 0; i < 40; i++) g = f.hit(i * 0.2);
    expect(g).toBeGreaterThanOrEqual(0.65); expect(g).toBeLessThan(0.9);
    expect(f.hit(8 + 6)).toBe(1);
  });
});
