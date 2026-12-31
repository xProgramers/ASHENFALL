import type { HitSound } from './hitSounds';

export type Element = 'centelha' | 'fogo' | 'gelo' | 'raio' | 'arcano' | 'sombra' | 'vento' | 'meteoro';
/** O que se ouve ao lançar e ao acertar. Nulo: acerto mudo, como o usuário aprovou; o impacto do Meteoro toca quando ele cai. Nenhum tem batida grave: magia repetida não pode soar como tambor. */
export const CAST: Record<Element, HitSound> = { centelha: 'centelha', fogo: 'fogo', gelo: 'gelo', raio: 'raio', arcano: 'arcano', sombra: 'sombra', vento: 'vento', meteoro: 'meteoro-queda' };
export const LAND: Record<Element, HitSound | null> = { centelha: null, fogo: 'fogo-acerto', gelo: 'gelo-acerto', raio: 'raio', arcano: null, sombra: null, vento: null, meteoro: null };

const VISUAL: Record<string, Element> = {
  spark: 'centelha', fireball: 'fogo', flames: 'fogo', meteor: 'meteoro', ember: 'fogo', emberWave: 'fogo',
  iceLance: 'gelo', nova: 'gelo', frostArrow: 'gelo', tear: 'gelo', tide: 'gelo', shard: 'gelo', lightning: 'raio', storm: 'raio',
  blink: 'arcano', barrier: 'arcano', glyph: 'arcano', vortex: 'arcano', wisp: 'arcano', timeSeal: 'arcano',
  drain: 'sombra', grasp: 'sombra', curse: 'sombra', devourer: 'sombra', forbidden: 'sombra', eclipse: 'sombra', hex: 'sombra', venom: 'sombra', venomPool: 'sombra',
};
/** Elemento do efeito desenhado; nulo se não for magia. */
export function elementOf(visual: string): Element | null { return VISUAL[visual] ?? null; }

/** Elemento de uma ação do cajado ou do livro. Vendaval é a única sem efeito com nome. */
export function spellOf(effect: { kind: string; visual?: string }): Element { return effect.visual ? elementOf(effect.visual) ?? 'arcano' : 'vento'; }
