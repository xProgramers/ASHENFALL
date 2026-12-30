import { existsSync, readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import type { CharacterManifest, ClipId } from '../../src/shared/types';
import { chooseFrame, frameName } from '../../src/game/views/frame';
import { Rig } from '../sim/helpers';

const DIR = 'public/assets/characters';
const NEEDS: Record<string, ClipId[]> = {
  'hero-m': ['idle', 'walk', 'run', 'attack1', 'attack2', 'thrust', 'cast', 'dodge', 'block', 'hit', 'death'],
  'hero-f': ['idle', 'walk', 'run', 'attack1', 'attack2', 'thrust', 'cast', 'dodge', 'block', 'hit', 'death'],
  goblin: ['idle', 'walk', 'run', 'attack1', 'hit', 'death'],
};
const json = (f: string) => JSON.parse(readFileSync(`${DIR}/${f}`, 'utf8')) as unknown;

describe.each(Object.entries(NEEDS))('arte de %s', (id, clips) => {
  const m = json(`${id}.json`) as CharacterManifest;
  it('tem todos os quadros que o manifesto promete, em todas as camadas', () => {
    for (const layer of [m.body, m.legs, m.weapon]) {
      if (!layer) continue;
      expect(existsSync(`${DIR}/${layer.image}`)).toBe(true);
      const { frames } = json(layer.atlas) as { frames: Record<string, unknown> };
      for (const c of clips) for (const d of m.dirs) for (let i = 0; i < (m.clips[c]?.frames ?? 0); i++)
        expect(frames, `${c}/${d}/${i}`).toHaveProperty([`${c}/${d}/${String(i).padStart(2, '0')}`]);
    }
    for (const c of clips) expect(m.clips[c]?.frames ?? 0, c).toBeGreaterThan(0);
  });
});

it('a animação do golpe começa no início e termina na recuperação', () => {
  const m = json('hero-m.json') as CharacterManifest, c = m.clips.attack1;
  if (!c) throw new Error('sem attack1');
  const r = new Rig();
  r.step({ attackPressed: true });
  const seen = [];
  while (r.p.action) { seen.push(chooseFrame(r.p, m, { idleMs: 0, travelled: 0 }).index); r.step(); }
  expect(seen[0]).toBe(0);
  expect(seen.at(-1)).toBe(c.frames - 1);
  expect(seen).toEqual([...seen].sort((a, b) => a - b));
});

it('direções do oeste usam o quadro espelhado do leste', () => {
  expect(frameName({ clip: 'walk', index: 3 }, 'SW')).toEqual({ name: 'walk/SE/03', flip: true });
  expect(frameName({ clip: 'walk', index: 3 }, 'N')).toEqual({ name: 'walk/N/03', flip: false });
});
