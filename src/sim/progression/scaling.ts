import type { EnemyDef, PlayerDef } from '../../data/schema';
import { REFERENCE_XP } from '../../data/balance/progression';
import type { SlotId } from '../../shared/types';
import type { Gear } from '../items/Inventory';
import type { Item } from '../items/item';
import { ITEM_BASES } from '../../data/items/bases';
import { derive, totalPoints, zeroAttributes, type HeroStats } from './hero';

/** A partir deste nível se espera que o jogador esteja todo equipado. */
const GEARED_AT = 7;
const armorK = (level: number) => 50 + 10 * level;

/** Jogador de referência: metade dos pontos no dano, o resto em vida e sorte, peças incomuns do próprio nível. */
export function referenceHero(pd: PlayerDef, level: number, geared: boolean): HeroStats {
  const n = totalPoints(level), points = { ...zeroAttributes(), str: Math.round(n * 0.5), vit: Math.round(n * 0.3), luk: Math.round(n * 0.2) };
  const piece = (base: string, affix: Item['affixes'][number]['id'] | null): Item => ({ uid: 0, base, rarity: affix ? 'uncommon' : 'common', level, main: 1, affixes: affix ? [{ id: affix, roll: 1 }] : [] });
  const id = (icon: string) => Object.values(ITEM_BASES).filter((b) => b.icon === icon && !b.cloth && b.from <= level).at(-1)?.id ?? `${icon}-1`;
  const gear: Gear = { sword: piece(id('sword'), geared ? 'str' : null) };
  if (geared) for (const [slot, icon, affix] of [['helmet', 'helmet', 'vit'], ['chest', 'chest', 'hpPct'], ['gloves', 'gloves', 'str'], ['pants', 'pants', 'defensePct'], ['boots', 'boots', 'agi'], ['ring1', 'ring', 'damage'], ['ring2', 'ring', 'crit'], ['amulet', 'amulet', 'str']] as const) gear[slot as SlotId] = piece(id(icon), affix);
  return derive(pd, level, points, gear, 'sword');
}

const offense = (h: HeroStats) => h.power * (1 + h.crit * (h.critDamage - 1)) * (1 + h.haste);
const toughness = (h: HeroStats, level: number) => (h.maxHp * (armorK(level) + h.defense)) / armorK(level);

/** Quanto o jogador esperado bate e aguenta neste nível, em relação ao nível 1. */
export function expected(pd: PlayerDef, level: number): { offense: number; toughness: number } {
  const first = referenceHero(pd, 1, false), bare = referenceHero(pd, level, false), full = referenceHero(pd, level, true), t = Math.min(1, (level - 1) / (GEARED_AT - 1));
  const mix = (f: (h: HeroStats) => number) => (f(bare) * (1 - t) + f(full) * t) / f(first);
  return { offense: mix(offense), toughness: mix((h) => toughness(h, h === first ? 1 : level)) };
}

/** Mesmo inimigo em outro nível: a luta contra um jogador do mesmo nível dura e machuca o mesmo que no nível original. */
export function scaleEnemy(def: EnemyDef, level: number, pd: PlayerDef): EnemyDef {
  if (level === def.level) return def;
  const now = expected(pd, level), then = expected(pd, def.level);
  return {
    ...def, level,
    hp: Math.round(def.hp * (now.offense / then.offense)), power: def.power * (now.toughness / then.toughness),
    defense: def.defense * (armorK(level) / armorK(def.level)), xp: def.xp * REFERENCE_XP.growth ** (level - def.level),
  };
}
