import { ATTRIBUTES, SLOTS, WEAPON_IDS, type Attributes, type AttributeId, type ClassId, type Guide, type MapMarker, type QuickSlots, type Vec2, type WeaponId } from '../../shared/types';
import { CLASS_QUICK } from '../../data';
import type { PlayerDef } from '../../data/schema';
import { ASCENSION } from '../../data/balance/ascension';
import { ATTRIBUTE, CAPS, CLASS_ATTRIBUTES, PER_POINT, WEAPON_SCALING } from '../../data/balance/attributes';
import { MAIN, type AffixId } from '../../data/balance/items';
import { CLASS_GEAR, STARTING_POTIONS } from '../../data/items/bases';
import type { UniqueEffect } from '../../data/items/uniques';
import type { Gear, InventoryState } from '../items/Inventory';
import { affixValue, cappedTo, clothMana, mainOf, uniqueOf, type Item } from '../items/item';
import type { Loadout, Proficiency } from '../weapons/Arsenal';
import type { QuestState } from '../quests/QuestLog';
import type { ShopState } from '../items/shop';
import { FIRST_MAP } from '../../data/world/maps';

/** Tudo o que se salva de um personagem e a simulação precisa para recriá-lo. */
export interface HeroState {
  level: number; xp: number; ascension: number;
  /** Pontos gastos, sem contar o valor inicial. */
  spent: Attributes;
  bonus: Attributes;
  hp: number | null; mana: number | null;
  map: string;
  /** null = ponto inicial do mapa, ou a passagem `door` se houver. */
  pos: Vec2 | null;
  door: string | null;
  kills: number;
  weapon: WeaponId;
  /** Armas das teclas 1, 2 e 3. A que está na mão é sempre uma delas. */
  quick: QuickSlots;
  proficiency: Record<WeaponId, Proficiency>;
  loadouts: Record<WeaponId, Loadout>;
  inventory: InventoryState;
  /** Tempo de mundo vivido por este personagem, em ms. */
  clock: number;
  quests: QuestState;
  documents: string[];
  /** Lugares já visitados, como "mapa/lugar". */
  places: string[];
  /** Baús já abertos, como "mapa/baú". */
  opened: string[];
  /** Hora do relógio em que cada chefe ou elite volta, por "mapa/área". */
  returns: Record<string, number>;
  shop: ShopState | null;
  /** Pontos marcados no mapa pelo jogador, e o destino que ele segue. */
  markers: MapMarker[];
  guide: Guide | null;
}

/** Números finais do personagem, já com tetos. */
export interface HeroStats {
  maxHp: number; maxMana: number; manaRegen: number; power: number; defense: number;
  crit: number; critDamage: number; haste: number; speed: number; dodge: number; cooldown: number; find: number;
  /** Elementos da arma na mão, e quanto do veneno e do fogo a roupa segura. */
  flame: number; frost: number; venom: number; storm: number; ward: number;
  attributes: Attributes;
  effects: ReadonlySet<UniqueEffect>;
}

export const zeroAttributes = (): Attributes => ({ str: 0, dex: 0, int: 0, vit: 0, agi: 0, luk: 0 });
export const totalPoints = (level: number): number => (level - 1) * ATTRIBUTE.pointsPerLevel;
export const freePoints = (level: number, spent: Attributes): number => totalPoints(level) - ATTRIBUTES.reduce((s, a) => s + spent[a], 0);

/** Pontos além do valor inicial: gastos, da classe e das ascensões. */
export function heroPoints(h: Pick<HeroState, 'spent' | 'bonus' | 'ascension'>): Attributes {
  return Object.fromEntries(ATTRIBUTES.map((a) => [a, h.spent[a] + h.bonus[a] + h.ascension * ASCENSION.attributes])) as Attributes;
}

/** Pontos que contam de verdade: cheios até o limite do nível, metade depois. */
export function effective(value: number, level: number): number {
  const over = value - ATTRIBUTE.start, soft = ATTRIBUTE.softBase + ATTRIBUTE.softPerLevel * level;
  return over <= soft ? over : soft + (over - soft) * ATTRIBUTE.beyond;
}

export function derive(pd: PlayerDef, level: number, points: Attributes, gear: Gear, weapon: WeaponId): HeroStats {
  const sum: Partial<Record<AffixId, number>> = {}, main = { power: 0, defense: 0, hp: 0, mana: 0 }, effects = new Set<UniqueEffect>();
  for (const slot of SLOTS) {
    const worn = gear[slot], item = worn && cappedTo(worn, level);
    // Das armas, só a que está na mão conta.
    if (!item || ((WEAPON_IDS as readonly string[]).includes(slot) && slot !== weapon)) continue;
    const m = mainOf(item), u = uniqueOf(item);
    main[m.stat] += m.value; main.mana += clothMana(item);
    if (u) effects.add(u.effect);
    for (const a of item.affixes) sum[a.id] = (sum[a.id] ?? 0) + affixValue(a.id, item.level, a.roll);
  }
  const got = (id: AffixId) => sum[id] ?? 0;
  const attributes = Object.fromEntries(ATTRIBUTES.map((a) => [a, ATTRIBUTE.start + points[a] + got(a)])) as Attributes;
  const e = (a: AttributeId) => effective(attributes[a], level);
  let scaling = 1;
  for (const [a, k] of Object.entries(WEAPON_SCALING[weapon])) scaling += e(a as AttributeId) * k;
  // Sem arma no lugar (só em ferramentas de teste), vale a arma mais simples. O painel de ajuste mexe em `basePower`.
  const arm = (main.power || MAIN[weapon].base) * (pd.basePower / MAIN[weapon].base);
  return {
    maxHp: Math.round((pd.baseHp + pd.hpPerLevel * (level - 1) + main.hp) * (1 + e('vit') * PER_POINT.vit.hpPct + got('hpPct'))),
    maxMana: Math.round((pd.baseMana + main.mana) * (1 + e('int') * PER_POINT.int.manaPct + got('manaPct'))),
    manaRegen: pd.manaRegenPerSec * (1 + e('int') * PER_POINT.int.manaRegenPct + got('manaRegenPct')),
    power: arm * (1 + pd.powerPerLevel * (level - 1)) * scaling * (1 + got('damage')),
    defense: (pd.defense + main.defense) * (1 + e('vit') * PER_POINT.vit.defensePct + e('str') * PER_POINT.str.defensePct + got('defensePct')),
    crit: Math.min(CAPS.crit, pd.critChance + e('dex') * PER_POINT.dex.crit + e('luk') * PER_POINT.luk.crit + got('crit')),
    critDamage: pd.critMultiplier + got('critDamage'),
    haste: Math.min(CAPS.haste, e('dex') * PER_POINT.dex.haste + got('haste')),
    speed: Math.min(CAPS.speed, e('agi') * PER_POINT.agi.speed + got('speed')),
    dodge: Math.min(CAPS.dodge, e('agi') * PER_POINT.agi.dodge + got('dodge')),
    cooldown: Math.min(CAPS.cooldown, got('cooldown')),
    find: Math.min(CAPS.find, e('luk') * PER_POINT.luk.find + got('find')),
    flame: got('flame'), frost: got('frost'), venom: got('venom'), storm: got('storm'), ward: Math.min(CAPS.ward, got('ward')),
    attributes, effects,
  };
}

const byWeapon = <T>(f: (w: WeaponId, i: number) => T) => Object.fromEntries(WEAPON_IDS.map((w, i) => [w, f(w, i)])) as Record<WeaponId, T>;

/** Personagem novo, com uma peça gasta de cada família. Sem classe (testes), os atributos ficam todos iguais. */
export function newHero(weapon: WeaponId, classId?: ClassId): HeroState {
  const quick: QuickSlots = classId ? [...CLASS_QUICK[classId]] : ['sword', 'bow', 'staff'];
  if (!quick.includes(weapon)) quick[0] = weapon;
  const worn = (uid: number, base: string): Item => ({ uid, base, rarity: 'common', level: 1, main: 1, affixes: [] }), dress = (classId && CLASS_GEAR[classId]) ?? [];
  return {
    level: 1, xp: 0, ascension: 0, spent: zeroAttributes(), bonus: { ...zeroAttributes(), ...(classId ? CLASS_ATTRIBUTES[classId] : {}) },
    hp: null, mana: null, map: FIRST_MAP, pos: null, door: null, kills: 0, weapon, quick,
    proficiency: byWeapon(() => ({ level: 1, xp: 0 })), loadouts: byWeapon((): Loadout => [null, null, null, null]),
    inventory: {
      gear: { ...byWeapon((w, i) => worn(i + 1, `${w}-1`)), ...Object.fromEntries(dress.map(([slot, base], i) => [slot, worn(WEAPON_IDS.length + i + 1, base)])) },
      bag: [], stacks: { ...STARTING_POTIONS }, coins: 0, nextUid: WEAPON_IDS.length + dress.length + 1, drought: 0,
    },
    clock: 0, quests: { active: {}, done: [] }, documents: [], places: [], opened: [], returns: {}, shop: null, markers: [], guide: null,
  };
}
