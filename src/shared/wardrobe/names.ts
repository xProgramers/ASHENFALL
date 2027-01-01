import type { Gender, RarityId, SlotId, WeaponId } from '../types';

export type HeroId = 'hero-m' | 'hero-f';
export const heroOf = (gender: Gender | undefined): HeroId => (gender === 'female' ? 'hero-f' : 'hero-m');

/** Lugares do corpo que mudam de desenho, e o lugar do equipamento que manda em cada um. */
export const PLACES = { elmo: 'helmet', torso: 'chest', maos: 'gloves', pernas: 'pants', pes: 'boots' } as const satisfies Record<string, SlotId>;
export type Place = keyof typeof PLACES;
export const PLACE_IDS = Object.keys(PLACES) as Place[];
/** Nome da folha vestida em cada lugar. */
export type Look = Record<Place, string>;

/** Lendários com folha própria. */
export const LEGENDS: Readonly<Record<string, Place>> = {
  'olhos-da-ruina': 'elmo', 'casca-do-rei': 'torso', 'manto-da-carpideira': 'torso', 'maos-do-oleiro': 'maos', 'marcha-longa': 'pernas', 'passos-do-andarilho': 'pes',
};
const FINISH: Record<RarityId, string> = { common: 'a', uncommon: 'b', rare: 'c', epic: 'd', legendary: 'd' };

export const FACE = 'cabeca';
export const weaponSheet = (w: WeaponId): string => `arma-${w}`;
/** Roupa de viajante: o que aparece num lugar vazio. */
export const plain = (place: Place): string => `${place}-0`;
export const TRAVELLER: Look = Object.fromEntries(PLACE_IDS.map((p) => [p, plain(p)])) as Look;

interface Worn { base: string; rarity: RarityId; unique?: string }

/** Folha de uma peça. O modelo vem no fim do id da base: `helmet-3`. */
export function sheetOf(place: Place, i: Worn | undefined): string {
  if (!i) return plain(place);
  if (i.unique && LEGENDS[i.unique] === place) return i.unique;
  return `${place}-${i.base.slice(i.base.lastIndexOf('-') + 1)}${FINISH[i.rarity]}`;
}
export const lookOf = (gear: Partial<Record<SlotId, Worn>>): Look => Object.fromEntries(PLACE_IDS.map((p) => [p, sheetOf(p, gear[PLACES[p]])])) as Look;
export const lookKey = (hero: HeroId, look: Look): string => [hero, ...PLACE_IDS.map((p) => look[p])].join('/');
