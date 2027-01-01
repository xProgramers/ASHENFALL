import { WEAPON_IDS, type Gender, type RarityId, type SlotId, type WeaponId } from '../types';

export type HeroId = 'hero-m' | 'hero-f';
export const heroOf = (gender: Gender | undefined): HeroId => (gender === 'female' ? 'hero-f' : 'hero-m');

/** Lugares do corpo que mudam de desenho, e o lugar do equipamento que manda em cada um. */
export const PLACES = { elmo: 'helmet', torso: 'chest', maos: 'gloves', pernas: 'pants', pes: 'boots' } as const satisfies Record<string, SlotId>;
export type Place = keyof typeof PLACES;
export const PLACE_IDS = Object.keys(PLACES) as Place[];
/** Nome da folha vestida em cada lugar e da que cada arma usa na mão. */
export type Look = Record<Place | WeaponId, string>;

/** Lendários com folha própria. */
export const LEGENDS: Readonly<Record<string, Place | WeaponId>> = {
  'olhos-da-ruina': 'elmo', 'casca-do-rei': 'torso', 'manto-da-carpideira': 'torso', 'maos-do-oleiro': 'maos', 'marcha-longa': 'pernas', 'passos-do-andarilho': 'pes',
  'brasa-faminta': 'sword', 'ultimo-suspiro': 'dagger', 'sino-de-cinzas': 'hammer', 'ultimo-da-fileira': 'spear', 'ultimo-horizonte': 'bow', 'portao-partido': 'crossbow', 'sede-do-santuario': 'staff', 'livro-sem-nome': 'book',
  'presa-da-viuva': 'dagger', 'lagrima-de-morvana': 'staff',
};
const FINISH: Record<RarityId, string> = { common: 'a', uncommon: 'b', rare: 'c', epic: 'd', legendary: 'd' };

export const FACE = 'cabeca';
/** Arma gasta: a do começo do jogo, que também aparece num lugar de arma vazio. */
export const weaponSheet = (w: WeaponId): string => `arma-${w}-1a`;
/** Roupa de viajante: o que aparece num lugar vazio. */
export const plain = (place: Place): string => `${place}-0`;
export const TRAVELLER: Look = Object.fromEntries([...PLACE_IDS.map((p) => [p, plain(p)]), ...WEAPON_IDS.map((w) => [w, weaponSheet(w)])]) as Look;

interface Worn { base: string; rarity: RarityId; unique?: string }

const isPlace = (at: Place | WeaponId): at is Place => at in PLACES;
/** Folha de uma peça ou arma. O modelo vem no fim do id da base: `helmet-3`. */
export function sheetOf(at: Place | WeaponId, i: Worn | undefined): string {
  if (!i) return TRAVELLER[at];
  if (i.unique && LEGENDS[i.unique] === at) return i.unique;
  return `${isPlace(at) ? at : `arma-${at}`}-${i.base.slice(i.base.lastIndexOf('-') + 1)}${FINISH[i.rarity]}`;
}
export const lookOf = (gear: Partial<Record<SlotId, Worn>>): Look => Object.fromEntries([...PLACE_IDS.map((p) => [p, sheetOf(p, gear[PLACES[p]])]), ...WEAPON_IDS.map((w) => [w, sheetOf(w, gear[w])])]) as Look;
export const lookKey = (hero: HeroId, look: Look): string => [hero, ...PLACE_IDS.map((p) => look[p]), ...WEAPON_IDS.map((w) => look[w])].join('/');
