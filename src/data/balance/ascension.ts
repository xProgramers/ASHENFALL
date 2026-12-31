import type { ItemKind } from '../../shared/types';

/** Ascensão: no nível 100 o personagem pode voltar ao nível 1. Nada aqui multiplica o dano. */
export const ASCENSION = {
  max: 5,
  /** Experiência a mais por ascensão, e pontos a mais em cada atributo inicial. */
  xp: 0.1, attributes: 2,
} as const;

export type AscensionPerk = 'echoes' | 'satchel' | 'doubleDodge' | 'greatEchoes' | 'weaponMaster';
/** Cada ascensão traz também uma novidade, para os ciclos não se repetirem. */
export const PERKS: readonly { id: AscensionPerk; name: string; text: string }[] = [
  { id: 'echoes', name: 'Ecos', text: 'Alguns inimigos comuns surgem como Ecos: mais fortes, com o triplo de experiência e uma peça garantida.' },
  { id: 'satchel', name: 'Alforje', text: 'A mochila ganha 20 lugares.' },
  { id: 'doubleDodge', name: 'Fôlego de Veterano', text: 'Duas esquivas seguidas antes de precisar recarregar.' },
  { id: 'greatEchoes', name: 'Grandes Ecos', text: 'Elites também podem voltar como Ecos, e deixam ao menos uma peça rara a mais.' },
  { id: 'weaponMaster', name: 'Mestre de Armas', text: 'Ao trocar de arma, o próximo golpe causa 40% a mais de dano. Uma vez a cada 6 segundos.' },
];
export const hasPerk = (ascension: number, id: AscensionPerk): boolean => PERKS.findIndex((p) => p.id === id) < ascension;

/** Chance de um inimigo surgir como Eco, e o que muda nele. */
export const ECHO = { chance: 0.08, eliteChance: 0.25, hp: 2.2, power: 1.2, xp: 3, scale: 1.12, tint: 0x9fb4ff } as const;
export const WEAPON_MASTER = { damage: 0.4, windowMs: 4000, everyMs: 6000 } as const;
export const EXTRA_BAG = 20;

/** O que um Eco deixa além do normal. */
export const ECHO_POOL: Partial<Record<ItemKind, number>> = {
  sword: 1, dagger: 1, hammer: 1, spear: 1, bow: 1, crossbow: 1, staff: 1, book: 1, helmet: 2, chest: 2, gloves: 2, pants: 2, boots: 2, ring: 1.5, amulet: 1,
};
