import { RARITY } from '../data/balance/items';
import { STACKS } from '../data/items/bases';
import { DOCUMENTS } from '../data/world/documents';
import { MAPS, type MapId } from '../data/world/maps';
import { NPCS } from '../data/world/npcs';
import { QUESTS, type QuestDef } from '../data/world/quests';
import type { MapIndex } from '../shared/types';
import { priceOf } from '../sim/items/shop';
import { linesNow, type SmallTalk } from '../sim/quests/SmallTalk';
import { BURN_TICK_MS, POISON_TICK_MS, type World } from '../sim/world/World';
import type { Actor } from '../sim/types';
import { heading } from '../sim/world/Compass';
import type { DocumentView, JournalView, MapPin, MapView, QuestView, RadarView, ShopView, StatusEffect, TalkView } from '../ui/store';
import { itemViewer, MAIN_NAME, stackView } from './heroView';
import { UNIQUES } from '../data/items/uniques';
import { UPGRADE } from '../data/balance/upgrade';
import { SLOTS, WEAPON_IDS } from '../shared/types';
import { mainOf } from '../sim/items/item';
import { goal } from '../sim/quests/QuestLog';
import { targetOf } from '../sim/quests/target';

const n1 = new Intl.NumberFormat('pt-BR', { maximumFractionDigits: 1 });

const KIND: Record<string, string> = { sword: 'uma espada', dagger: 'um par de adagas', hammer: 'um martelo', spear: 'uma lança', bow: 'um arco', crossbow: 'uma besta', staff: 'um cajado', book: 'um livro mágico', helmet: 'um elmo', chest: 'uma peça de peito', gloves: 'luvas', pants: 'calças', boots: 'botas', ring: 'um anel', amulet: 'um amuleto' };
const SMITH_BUYS = ['leather', 'wolf-pelt', 'boar-tusk', 'bandit-seal', 'goblin-ear', 'oath-shard', 'spider-silk', 'drowned-coin', 'old-bone', 'mourning-tear'], APOTHECARY_BUYS = ['slime-gel', 'goblin-ear', 'toad-gland', 'witch-herb'];
const npcName = (id: string) => NPCS[id]?.name ?? id;

function rewards(q: QuestDef): string[] {
  const r = q.reward, out = [`${r.coins} moedas`, 'experiência'];
  if (r.potions) out.push(`${r.potions} ${r.potions === 1 ? 'poção' : 'poções'}`);
  if (r.gear?.unique) out.push(`${UNIQUES[r.gear.unique]?.name ?? 'uma peça'} (${RARITY[r.gear.rarity].name.toLowerCase()})`);
  else if (r.gear) out.push(`${r.gear.kinds === 'weapon' ? 'uma arma' : r.gear.kinds.map((k) => KIND[k] ?? k).join(' ou ')} (${RARITY[r.gear.rarity].name.toLowerCase()})`);
  return out;
}

export function questView(w: World, q: QuestDef): QuestView {
  const stage = w.quests.stage(q), have = w.quests.active.get(q.id), place = w.map.id === q.where.map ? w.map.places.find((p) => p.id === q.where.place)?.name : undefined;
  return {
    id: q.id, title: q.title, level: q.level, contract: !!q.repeat, stage: stage === 'locked' ? 'open' : stage, giver: npcName(q.giver), receiver: npcName(q.receiver ?? q.giver),
    where: [place, MAPS[q.where.map as MapId]?.name].filter(Boolean).join(', '), text: stage === 'ready' ? q.done : stage === 'active' ? q.during : stage === 'done' ? q.done : q.offer,
    goals: q.objectives.map((o, i) => { const need = goal(o), n = stage === 'done' ? need : (have?.[i] ?? 0); return { text: o.text, have: n, need, done: n >= need }; }),
    rewards: rewards(q), gear: !!q.reward.gear, closes: (stage === 'open' && q.rival && QUESTS[q.rival]?.title) || null, effect: q.eases?.text ?? null,
  };
}

function shopView(w: World, kind: ShopView['kind']): ShopView {
  const view = itemViewer(w), inv = w.inventory, buys = kind === 'smith' ? SMITH_BUYS : APOTHECARY_BUYS;
  return {
    kind, coins: inv.coins, bagFull: inv.full,
    items: kind === 'smith' ? w.stock.items.map((i) => ({ ...view(i, false), price: priceOf(i) })) : [],
    goods: kind === 'apothecary' ? Object.values(STACKS).flatMap((s) => (s.price ? stackView(s.id, inv.stacks[s.id] ?? 0).map((v) => ({ ...v, price: s.price ?? 0 })) : [])) : [],
    upgrades: kind === 'smith' ? [...new Set([...w.arsenal.quick, ...SLOTS.filter((s) => !(WEAPON_IDS as readonly string[]).includes(s)), ...SLOTS])].flatMap((s) => {
      const i = inv.gear[s];
      if (!i) return [];
      const c = w.upgradeCost(i), now = mainOf(i), next = mainOf({ ...i, plus: (i.plus ?? 0) + 1 }), m = c && STACKS[c.material];
      return [{ item: view(i, true), plus: i.plus ?? 0, max: UPGRADE.max, cost: c && m ? { coins: c.coins, material: m.name, icon: m.icon, amount: c.amount, have: c.have, from: n1.format(now.value), to: n1.format(next.value), what: MAIN_NAME[now.stat].replace(/^de /, '') } : null }];
    }) : [],
    buys: buys.flatMap((id) => (inv.stacks[id] ? stackView(id, inv.stacks[id]).map((v) => ({ ...v, value: STACKS[id]?.value ?? 0 })) : [])),
  };
}

export function talkView(w: World, id: string, chat: SmallTalk): TalkView | null {
  const n = NPCS[id];
  if (!n) return null;
  const quests = w.quests.of(id).map(({ quest }) => questView(w, quest)), [q] = quests;
  // Uma recompensa a receber, ou a única missão do morador ainda por aceitar, toma o lugar da fala, que fica para a próxima visita.
  const first = q && (q.stage === 'ready' || (q.stage === 'open' && quests.length === 1)) ? q.id : null;
  return { id, name: n.name, title: n.title, first, line: first ? '' : chat.line(id, linesNow(n.lines, w.quests)), quests, shop: n.shop ? shopView(w, n.shop) : null, bagFull: w.inventory.full };
}

export const documentView = (id: string): DocumentView | null => { const d = DOCUMENTS[id]; return d ? { id: d.id, title: d.title, author: d.author, text: d.text } : null; };

const visited = (w: World, map: string): boolean => w.map.id === map || [...w.places].some((p) => p.startsWith(`${map}/`));
/** Missões que dá para aceitar de longe: as abertas de quem mora num mapa onde o jogador já esteve. */
export const offered = (w: World, load: Load): QuestDef[] => {
  const near = new Set(Object.keys(MAPS).filter((m) => visited(w, m)).flatMap((m) => load(m).npcs.map((n) => n.id)));
  return Object.values(QUESTS).filter((q) => near.has(q.giver) && w.quests.stage(q) === 'open');
};

export function journalView(w: World, load: Load): JournalView {
  const order = { ready: 0, active: 1, open: 2, done: 3 };
  const open = offered(w, load), quests = Object.values(QUESTS).filter((q) => open.includes(q) || w.quests.active.has(q.id) || (w.quests.done.has(q.id) && !q.repeat)).map((q) => questView(w, q)).sort((a, b) => order[a.stage] - order[b.stage] || a.level - b.level);
  return { bagFull: w.inventory.full, quests, documents: [...w.documents].flatMap((id) => documentView(id) ?? []), documentsTotal: Object.keys(DOCUMENTS).length };
}

type Load = (id: string) => MapIndex;
/** Em volta do jogador, o que o minimapa mostra de inimigos. */
const RADAR_RANGE = 1400;

/** Tudo o que está marcado num mapa, menos o próprio jogador. Junto de um marco, os outros marcos acesos viram destinos. */
function pinsOf(w: World, id: string, def: MapIndex, load: Load): MapPin[] {
  const from = w.nearby, here = w.map.id === id, pins: MapPin[] = [];
  const at = (kind: MapPin['kind'], name: string, p: { x: number; y: number }): MapPin => ({ kind, name, x: p.x / def.width, y: p.y / def.height });
  for (const l of def.places) {
    if (!w.places.has(`${id}/${l.id}`)) continue;
    const pin = at(l.stone ? 'stone' : 'place', l.name, l);
    pins.push(l.stone && from?.kind === 'stone' && !(here && from.spot.id === l.id) ? { ...pin, warp: { map: id, stone: l.id } } : pin);
  }
  for (const d of def.portals) pins.push(at('portal', MAPS[d.to as MapId]?.name ?? '', { x: d.x + d.w / 2, y: Math.max(24, Math.min(def.height - 24, d.y + d.h / 2)) }));
  for (const n of def.npcs) pins.push(at('npc', npcName(n.id), n));
  for (const q of [...w.quests.active.keys()].flatMap((k) => QUESTS[k] ?? [])) {
    const spot = targetOf(w.quests, q, load, [id]);
    if (spot?.map === id) pins.push(at('quest', q.title, spot));
  }
  for (const m of w.compass.markers) if (m.map === id) pins.push({ ...at('marker', m.name, m), marker: { id: m.id, kind: m.kind } });
  return pins;
}

/** `load` lê o resumo de qualquer mapa; só os já visitados mostram o desenho. */
export function mapViews(w: World, load: Load): MapView[] {
  const g = w.compass.guide;
  return Object.entries(MAPS).map(([id, info]) => {
    const here = w.map.id === id, known = visited(w, id), def: MapIndex = here ? w.map : load(id);
    const pins = known ? pinsOf(w, id, def, load) : [], p = w.player.pos;
    if (known) for (const l of def.places) if (l.stone && !w.places.has(`${id}/${l.id}`)) pins.unshift({ kind: 'stone', name: '', x: l.x / def.width, y: l.y / def.height, unlit: true });
    if (here) pins.push({ kind: 'player', name: 'Você', x: p.x / def.width, y: p.y / def.height });
    return {
      id, name: info.name, levels: `Níveis ${info.levels[0]} a ${info.levels[1]}`, known, here, ratio: def.width / def.height, width: def.width, height: def.height, pins,
      guide: known && g?.map === id ? { x: g.x / def.width, y: g.y / def.height, name: g.name, marker: g.marker } : null,
    };
  });
}

export function radarView(w: World, load: Load): RadarView {
  const { width, height, id } = w.map, p = w.player, g = w.compass.guide, to = g && heading(g, id, load);
  // O menor lugar em volta: um pode ficar dentro de outro.
  const place = w.map.places.filter((l) => !l.stone && Math.hypot(l.x - p.pos.x, l.y - p.pos.y) <= l.radius).sort((a, b) => a.radius - b.radius)[0];
  return {
    map: id, name: place?.name ?? w.map.name, width, height, x: p.pos.x / width, y: p.pos.y / height, facing: p.facing, pins: pinsOf(w, id, w.map, load),
    foes: w.awake.filter((e) => e.actor.state !== 'dead' && w.enemies.has(e.actor.id) && Math.hypot(e.actor.pos.x - p.pos.x, e.actor.pos.y - p.pos.y) < RADAR_RANGE).map((e) => ({ x: e.actor.pos.x / width, y: e.actor.pos.y / height, rank: e.def.rank })),
    guide: g && to ? { name: g.name, x: to.x / width, y: to.y / height, distance: Math.hypot(to.x - p.pos.x, to.y - p.pos.y), via: to.via && (MAPS[to.via as MapId]?.name ?? to.via) } : null,
  };
}

/** O que está ferindo ou atrasando o personagem. `totals` guarda com quanto cada efeito começou, para a barra. */
export function harmView(p: Actor, totals: Map<string, number>): StatusEffect[] {
  const now = [
    { id: 'poison', name: 'Veneno', icon: 'poison', leftMs: p.poison ? (Math.max(0, ...p.poison.doses.map((d) => d.ticksLeft)) - 1) * POISON_TICK_MS + p.poison.nextMs : 0 },
    { id: 'burn', name: 'Queimadura', icon: 'flames', leftMs: p.burn ? (p.burn.ticksLeft - 1) * BURN_TICK_MS + p.burn.nextMs : 0 },
    { id: 'slow', name: 'Lentidão', icon: 'frostArrow', leftMs: p.slow?.leftMs ?? 0 },
  ];
  return now.flatMap((e) => {
    if (e.leftMs <= 0 || p.state === 'dead') { totals.delete(e.id); return []; }
    const totalMs = Math.max(e.leftMs, totals.get(e.id) ?? 0);
    totals.set(e.id, totalMs);
    return [{ ...e, totalMs, harmful: true }];
  });
}
