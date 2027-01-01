import { ATTRIBUTES, SLOTS, type AttributeId, type SlotId, type WeaponId } from '../shared/types';
import { ATTRIBUTE, CAPS } from '../data/balance/attributes';
import { ASCENSION, PERKS } from '../data/balance/ascension';
import { AFFIXES, ELEMENT, RARITY } from '../data/balance/items';
import { STACKS } from '../data/items/bases';
import type { HeroView, ItemView, StackView, StatChange } from '../ui/store';
import { lookOf } from '../shared/wardrobe/names';
import { artCell } from '../data/items/art';
import { affixValue, cappedTo, clothMana, isWeapon, itemName, kindOf, baseOf, mainOf, slotsFor, uniqueOf, worth, type Item } from '../sim/items/item';
import type { Gear } from '../sim/items/Inventory';
import { derive, heroPoints, type HeroStats } from '../sim/progression/hero';
import type { World } from '../sim/world/World';

const n1 = new Intl.NumberFormat('pt-BR', { maximumFractionDigits: 1 }), n0 = new Intl.NumberFormat('pt-BR', { maximumFractionDigits: 0 });
const pct = (v: number) => `${n1.format(v * 100)}%`;
export const MAIN_NAME = { power: 'de poder', defense: 'de defesa', hp: 'de vida', mana: 'de mana' } as const;

/** Linhas da ficha, na ordem em que aparecem. */
const STATS: { label: string; get: (s: HeroStats) => number; show: (v: number) => string; step: number; /** Só aparece na ficha quando não é zero. */ rare?: boolean }[] = [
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
  { label: 'Fogo nos golpes', get: (s) => s.flame, show: pct, step: 0.0005, rare: true },
  { label: 'Gelo nos golpes', get: (s) => s.frost, show: pct, step: 0.0005, rare: true },
  { label: 'Veneno nos golpes', get: (s) => s.venom, show: pct, step: 0.0005, rare: true },
  { label: 'Raio nos golpes', get: (s) => s.storm, show: pct, step: 0.0005, rare: true },
  { label: 'Resistência a veneno e fogo', get: (s) => s.ward, show: pct, step: 0.0005, rare: true },
];
/** Nestas, menos é melhor. */
const LOWER = new Set(['Recarga das habilidades', 'Recarga da esquiva']);

const ATTRIBUTE_TEXT: Record<AttributeId, { name: string; text: string }> = {
  str: { name: 'Força', text: 'Dano de espada e martelo, metade do dano da lança, um pouco de besta e arco. Também dá defesa.' },
  dex: { name: 'Destreza', text: 'Dano de arco e besta, metade do dano de adagas e lança. Também dá crítico e velocidade de ataque.' },
  int: { name: 'Inteligência', text: 'Dano de cajado e livro, mana e regeneração de mana.' },
  vit: { name: 'Vitalidade', text: 'Vida e defesa. Um pouco do dano de martelo e livro.' },
  agi: { name: 'Agilidade', text: `Metade do dano das adagas, velocidade de movimento, até ${pct(CAPS.speed)}, e esquiva mais frequente.` },
  luk: { name: 'Sorte', text: 'Crítico, itens melhores e um pouco do dano do cajado.' },
};

/** Nota geral, só para a seta de "melhor" e "pior". */
const score = (s: HeroStats, level: number) => Math.log(s.power * (1 + s.crit * (s.critDamage - 1)) * (1 + s.haste)) + Math.log(s.maxHp * (50 + 10 * level + s.defense)) + s.cooldown * 0.6 + s.speed * 0.5 + Math.log(s.maxMana) * 0.15 + s.find * 0.1 + s.effects.size * 0.08 + s.flame * 0.25 + s.frost * 0.15 + s.venom * 0.55 + s.storm * 0.13 + s.ward * 0.15;

function affixLine(i: Item, a: Item['affixes'][number]): string {
  const v = affixValue(a.id, i.level, a.roll), d = AFFIXES[a.id];
  if ((ATTRIBUTES as readonly string[]).includes(a.id)) return `+${v} de ${d.name}`;
  if (a.id === 'flame') return `Ataques básicos incendeiam: ${pct(v)} do poder em 2 s`;
  if (a.id === 'venom') return `Ataques básicos envenenam: ${pct(v)} do poder por dose, até 5`;
  if (a.id === 'frost') return `Ataques básicos deixam o alvo ${pct(v)} mais lento`;
  if (a.id === 'storm') return `Ataques básicos têm ${pct(ELEMENT.storm.chance)} de chance de soltar um raio: ${pct(v)} do poder`;
  if (a.id === 'ward') return `−${pct(v)} de dano de veneno e fogo`;
  return a.id === 'dodge' ? `−${pct(v)} na ${d.name.toLowerCase()}` : a.id === 'cooldown' ? `−${pct(v)} na recarga das habilidades` : `+${pct(v)} de ${d.name.toLowerCase()}`;
}

/** Desenho de uma peça na folha de equipamentos. */
export const artOf = (i: Item | undefined): number | null => (i ? artCell(i, kindOf(i)) : null);

/** Retrato de itens para as telas, com comparação ao que está vestido. */
export function itemViewer(w: World): (i: Item, worn: boolean) => ItemView {
  const p = w.player, h = w.hero, gear = w.inventory.gear, current = w.arsenal.current, points = heroPoints(h);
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
    const real = cappedTo(i, h.ascension > 0 ? p.level : i.level), m = mainOf(real), b = baseOf(i);
    return {
      uid: i.uid, name: itemName(i), base: b.name, art: artCell(i, b.kind), kind: b.kind, rarity: i.rarity, rarityName: RARITY[i.rarity].name, level: i.level,
      main: `${n1.format(m.value)} ${MAIN_NAME[m.stat]}`, lines: [...(b.cloth ? [`+${n1.format(clothMana(real))} de mana`] : []), ...i.affixes.map((a) => affixLine(real, a))], unique: uniqueOf(i)?.text ?? null, worth: worth(i),
      locked: h.ascension === 0 && i.level > p.level, capped: real.level < i.level ? real.level : null, compare: worn ? [] : slotsFor(b.kind).map((s) => compare(i, s)),
    };
  };
}

export const stackView = (id: string, amount: number): StackView[] => { const d = STACKS[id]; return d ? [{ id, name: d.name, icon: d.icon, text: d.text, amount }] : []; };

export function buildHeroView(w: World): HeroView {
  const p = w.player, h = w.hero, gear = w.inventory.gear, current = w.arsenal.current, stats = w.stats, view = itemViewer(w);
  const points = heroPoints(h);
  return {
    level: p.level, freePoints: w.freePoints, spent: ATTRIBUTES.reduce((s, a) => s + h.spent[a], 0), current, quick: [...w.arsenal.quick], coins: w.inventory.coins, bagSize: w.inventory.size,
    ascension: { count: h.ascension, max: ASCENSION.max, ready: w.canAscend, attributes: ASCENSION.attributes, xp: ASCENSION.xp, perks: PERKS.map(({ name, text }) => ({ name, text })) },
    attributes: ATTRIBUTES.map((id) => { const base = ATTRIBUTE.start + points[id]; return { id, ...ATTRIBUTE_TEXT[id], total: stats.attributes[id], base, gear: stats.attributes[id] - base }; }),
    stats: STATS.filter((s) => !s.rare || s.get(stats) > 0).map((s) => ({ label: s.label, value: s.show(s.get(stats)) })).concat({ label: 'Abates', value: n0.format(w.kills) }),
    gear: Object.fromEntries(SLOTS.flatMap((s) => { const i = gear[s]; return i ? [[s, view(i, true)]] : []; })),
    look: lookOf(gear),
    bag: w.inventory.bag.map((i) => view(i, false)),
    stacks: Object.entries(w.inventory.stacks).flatMap(([id, amount]) => stackView(id, amount)),
  };
}
