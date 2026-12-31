import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { ENEMIES } from '../../src/data';
import { coating, Fatigue, IMPACT, pickOther, SWING, weaponOf } from '../../src/game/effects/hitSounds';
import { MusicMix, type Fight } from '../../src/game/effects/musicMix';
import { WEAPON_IDS } from '../../src/shared/types';

const run = (m: MusicMix, fight: Fight, ms: number) => { for (let t = 0; t < ms; t += 16) m.update(16, fight); };

describe('troca de música', () => {
  it('toca o ambiente até começar uma luta, e a luta entra depressa', () => {
    const m = new MusicMix();
    run(m, 'none', 4000);
    expect(m.levels).toEqual({ ambiente: 1, combate: 0, chefe: 0 });
    run(m, 'combat', 1000);
    expect(m.levels).toEqual({ ambiente: 0, combate: 1, chefe: 0 });
  });
  it('vencida a luta, a música some aos poucos e o ambiente volta', () => {
    for (const fight of ['combat', 'boss'] as const) {
      const m = new MusicMix(), t = fight === 'boss' ? 'chefe' : 'combate';
      run(m, fight, 2000);
      run(m, 'none', (fight === 'boss' ? 1200 : 4000) + 1000);
      expect(m.levels[t]).toBeGreaterThan(0.4);
      expect(m.levels[t]).toBeLessThan(0.9);
      expect(m.levels.ambiente).toBe(0);
      run(m, 'none', 7000);
      expect(m.levels).toEqual({ ambiente: 1, combate: 0, chefe: 0 });
    }
  });
  it('não vai e volta entre um grupo e outro', () => {
    const m = new MusicMix();
    run(m, 'combat', 2000);
    for (let i = 0; i < 5; i++) { run(m, 'none', 3000); expect(m.levels.combate).toBe(1); run(m, 'combat', 500); }
  });
  it('o chefe toma a música na hora e não a perde para os capangas de imediato', () => {
    const m = new MusicMix();
    run(m, 'combat', 2000); run(m, 'boss', 1000);
    expect(m.levels).toEqual({ ambiente: 0, combate: 0, chefe: 1 });
    run(m, 'combat', 500); expect(m.playing).toBe('chefe');
    run(m, 'combat', 2000); expect(m.playing).toBe('combate');
  });
});

describe('sons de golpe', () => {
  const index = JSON.parse(readFileSync('public/assets/audio/golpes.json', 'utf8')) as Record<string, unknown[]>;
  it('toda arma tem golpe e balanço, com variações suficientes', () => {
    for (const w of WEAPON_IDS) { expect(index[IMPACT[w]]?.length, w).toBeGreaterThanOrEqual(4); expect(index[SWING[w]]?.length, w).toBeGreaterThanOrEqual(3); }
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
