import { ATTRIBUTES, SLOTS, type AttributeId, type SlotId, type WeaponId } from '../shared/types';
import { ATTRIBUTE, CAPS } from '../data/balance/attributes';
import { AFFIXES, BAG_SIZE, RARITY } from '../data/balance/items';
import { STACKS } from '../data/items/bases';
import type { HeroView, ItemView, StackView, StatChange } from '../ui/store';
import { affixValue, isWeapon, itemName, kindOf, baseOf, mainOf, slotsFor, uniqueOf, worth, type Item } from '../sim/items/item';
import type { Gear } from '../sim/items/Inventory';
import { derive, type HeroStats } from '../sim/progression/hero';
import type { World } from '../sim/world/World';

const n1 = new Intl.NumberFormat('pt-BR', { maximumFractionDigits: 1 }), n0 = new Intl.NumberFormat('pt-BR', { maximumFractionDigits: 0 });
const pct = (v: number) => `${n1.format(v * 100)}%`;
const MAIN_NAME = { power: 'de poder', defense: 'de defesa', hp: 'de vida', mana: 'de mana' } as const;

/** Linhas da ficha, na ordem em que aparecem. */
const STATS: { label: string; get: (s: HeroStats) => number; show: (v: number) => string; step: number }[] = [
  { label: 'Poder', get: (s) => s.power, show: (v) => n1.format(v), step: 0.05 },
  { label: 'Vida', get: (s) => s.maxHp, show: (v) => n0.format(v), step: 0.5 },
  { label: 'Defesa', get: (s) => s.defense, show: (v) => n1.format(v), step: 0.05 },
  { label: 'Mana', get: (s) => s.maxMana, show: (v) => n0.format(v), step: 0.5 },
  { label: 'Mana por segundo', get: (s) => s.manaRegen, show: (v) => n1.format(v), step: 0.05 },
  { label: 'Chance de crítico', get: (s) => s.crit, show: pct, step: 0.0005 },
  { label: 'Dano crítico', get: (s) => s.critDamage, show: pct, step: 0.0005 },
  { label: 'Velocidade de ataque', get: (s) => s.haste, show: (v) => `+${pct(v)}`, step: 0.0005 },
  { label: 'Velocidade de movimento', get: (s) => s.speed, show: (v) => `+${pct(v)}`, step: 0.0005 },
  { label: 'Recarga das habilidades', get: (s) => -s.cooldown, show: (v) => `${v < 0 ? '−' : ''}${pct(Math.abs(v))}`, step: 0.0005 },
  { label: 'Recarga da esquiva', get: (s) => -s.dodge, show: (v) => `${v < 0 ? '−' : ''}${pct(Math.abs(v))}`, step: 0.0005 },
  { label: 'Sorte no saque', get: (s) => s.find, show: (v) => `+${pct(v)}`, step: 0.0005 },
];
/** Nestas, menos é melhor. */
const LOWER = new Set(['Recarga das habilidades', 'Recarga da esquiva']);

const ATTRIBUTE_TEXT: Record<AttributeId, { name: string; text: string }> = {
  str: { name: 'Força', text: 'Dano da espada, um pouco do arco, e defesa.' },
  dex: { name: 'Destreza', text: 'Dano do arco, um pouco da espada, crítico e velocidade de ataque.' },
  int: { name: 'Inteligência', text: 'Dano do cajado, mana e regeneração de mana.' },
  vit: { name: 'Vitalidade', text: 'Vida e defesa.' },
  agi: { name: 'Agilidade', text: `Velocidade de movimento, até ${pct(CAPS.speed)}, e esquiva mais frequente.` },
  luk: { name: 'Sorte', text: 'Crítico, itens melhores e um pouco do dano do cajado.' },
};

/** Nota geral, só para a seta de "melhor" e "pior". */
const score = (s: HeroStats, level: number) => Math.log(s.power * (1 + s.crit * (s.critDamage - 1)) * (1 + s.haste)) + Math.log(s.maxHp * (50 + 10 * level + s.defense)) + s.cooldown * 0.6 + s.speed * 0.5 + Math.log(s.maxMana) * 0.15 + s.find * 0.1 + s.effects.size * 0.08;

function affixLine(i: Item, a: Item['affixes'][number]): string {
  const v = affixValue(a.id, i.level, a.roll), d = AFFIXES[a.id];
  if ((ATTRIBUTES as readonly string[]).includes(a.id)) return `+${v} de ${d.name}`;
  return a.id === 'dodge' ? `−${pct(v)} na ${d.name.toLowerCase()}` : a.id === 'cooldown' ? `−${pct(v)} na recarga das habilidades` : `+${pct(v)} de ${d.name.toLowerCase()}`;
}

/** Retrato de itens para as telas, com comparação ao que está vestido. */
export function itemViewer(w: World): (i: Item, worn: boolean) => ItemView {
  const p = w.player, h = w.hero, gear = w.inventory.gear, current = w.arsenal.current;
  const points = Object.fromEntries(ATTRIBUTES.map((a) => [a, h.spent[a] + h.bonus[a]])) as Record<AttributeId, number>;
  const figure = (g: Gear, weapon: WeaponId) => derive(w.data.player, p.level, points, g, weapon);

  const compare = (i: Item, slot: SlotId): ItemView['compare'][number] => {
    const kind = kindOf(i), weapon = isWeapon(kind) ? kind : current;
    const now = figure(gear, weapon), then = figure({ ...gear, [slot]: i }, weapon), changes: StatChange[] = [];
    for (const s of STATS) {
      const d = s.get(then) - s.get(now);
      if (Math.abs(d) < s.step) continue;
      const size = s.show(Math.abs(d)).replace(/^\+/, '');
      changes.push({ label: s.label, text: `${d > 0 ? '+' : '−'}${size}`, better: d > 0 !== LOWER.has(s.label) });
    }
    const old = gear[slot];
    return { slot, against: old ? itemName(old) : null, changes, gain: score(then, p.level) - score(now, p.level) };
  };
  return (i, worn) => {
    const m = mainOf(i), b = baseOf(i);
    return {
      uid: i.uid, name: itemName(i), base: b.name, icon: b.icon, kind: b.kind, rarity: i.rarity, rarityName: RARITY[i.rarity].name, level: i.level,
      main: `${n1.format(m.value)} ${MAIN_NAME[m.stat]}`, lines: i.affixes.map((a) => affixLine(i, a)), unique: uniqueOf(i)?.text ?? null, worth: worth(i),
      locked: i.level > p.level, compare: worn ? [] : slotsFor(b.kind).map((s) => compare(i, s)),
    };
  };
}

export const stackView = (id: string, amount: number): StackView[] => { const d = STACKS[id]; return d ? [{ id, name: d.name, icon: d.icon, text: d.text, amount }] : []; };

export function buildHeroView(w: World): HeroView {
  const p = w.player, h = w.hero, gear = w.inventory.gear, current = w.arsenal.current, stats = w.stats, view = itemViewer(w);
  const points = Object.fromEntries(ATTRIBUTES.map((a) => [a, h.spent[a] + h.bonus[a]])) as Record<AttributeId, number>;
  return {
    level: p.level, freePoints: w.freePoints, spent: ATTRIBUTES.reduce((s, a) => s + h.spent[a], 0), current, coins: w.inventory.coins, bagSize: BAG_SIZE,
    attributes: ATTRIBUTES.map((id) => { const base = ATTRIBUTE.start + points[id]; return { id, ...ATTRIBUTE_TEXT[id], total: stats.attributes[id], base, gear: stats.attributes[id] - base }; }),
    stats: STATS.map((s) => ({ label: s.label, value: s.show(s.get(stats)) })),
    gear: Object.fromEntries(SLOTS.flatMap((s) => { const i = gear[s]; return i ? [[s, view(i, true)]] : []; })),
    bag: w.inventory.bag.map((i) => view(i, false)),
    stacks: Object.entries(w.inventory.stacks).flatMap(([id, amount]) => stackView(id, amount)),
  };
}
