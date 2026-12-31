import { RARITY } from '../data/balance/items';
import { STACKS } from '../data/items/bases';
import { DOCUMENTS } from '../data/world/documents';
import { MAPS, type MapId } from '../data/world/maps';
import { NPCS } from '../data/world/npcs';
import { QUESTS, type QuestDef } from '../data/world/quests';
import type { MapIndex } from '../shared/types';
import { priceOf } from '../sim/items/shop';
import type { World } from '../sim/world/World';
import type { DocumentView, JournalView, MapPin, MapView, QuestView, ShopView, TalkView } from '../ui/store';
import { itemViewer, stackView } from './heroView';

const KIND: Record<string, string> = { sword: 'uma espada', dagger: 'um par de adagas', hammer: 'um martelo', spear: 'uma lança', bow: 'um arco', crossbow: 'uma besta', staff: 'um cajado', book: 'um livro mágico', helmet: 'um elmo', chest: 'uma peça de peito', gloves: 'luvas', pants: 'calças', boots: 'botas', ring: 'um anel', amulet: 'um amuleto' };
const SMITH_BUYS = ['leather', 'wolf-pelt', 'boar-tusk', 'bandit-seal', 'goblin-ear', 'oath-shard', 'spider-silk', 'drowned-coin', 'old-bone', 'mourning-tear'], APOTHECARY_BUYS = ['slime-gel', 'goblin-ear', 'toad-gland', 'witch-herb'];
const npcName = (id: string) => NPCS[id]?.name ?? id;

function rewards(q: QuestDef): string[] {
  const r = q.reward, out = [`${r.coins} moedas`, 'experiência'];
  if (r.potions) out.push(`${r.potions} ${r.potions === 1 ? 'poção' : 'poções'}`);
  if (r.gear) out.push(`${r.gear.kinds === 'weapon' ? 'uma arma' : r.gear.kinds.map((k) => KIND[k] ?? k).join(' ou ')} (${RARITY[r.gear.rarity].name.toLowerCase()})`);
  return out;
}

export function questView(w: World, q: QuestDef): QuestView {
  const stage = w.quests.stage(q), have = w.quests.active.get(q.id), place = w.map.id === q.where.map ? w.map.places.find((p) => p.id === q.where.place)?.name : undefined;
  return {
    id: q.id, title: q.title, level: q.level, contract: !!q.repeat, stage: stage === 'locked' ? 'open' : stage, giver: npcName(q.giver), receiver: npcName(q.receiver ?? q.giver),
    where: [place, MAPS[q.where.map as MapId]?.name].filter(Boolean).join(', '), text: stage === 'ready' ? q.done : stage === 'active' ? q.during : stage === 'done' ? q.done : q.offer,
    goals: q.objectives.map((o, i) => { const need = o.kind === 'kill' ? o.count : 1, n = stage === 'done' ? need : (have?.[i] ?? 0); return { text: o.text, have: n, need, done: n >= need }; }),
    rewards: rewards(q),
  };
}

function shopView(w: World, kind: ShopView['kind']): ShopView {
  const view = itemViewer(w), inv = w.inventory, buys = kind === 'smith' ? SMITH_BUYS : APOTHECARY_BUYS;
  return {
    kind, coins: inv.coins, bagFull: inv.full,
    items: kind === 'smith' ? w.stock.items.map((i) => ({ ...view(i, false), price: priceOf(i) })) : [],
    goods: kind === 'apothecary' ? Object.values(STACKS).flatMap((s) => (s.price ? stackView(s.id, inv.stacks[s.id] ?? 0).map((v) => ({ ...v, price: s.price ?? 0 })) : [])) : [],
    buys: buys.flatMap((id) => (inv.stacks[id] ? stackView(id, inv.stacks[id]).map((v) => ({ ...v, value: STACKS[id]?.value ?? 0 })) : [])),
  };
}

export function talkView(w: World, id: string): TalkView | null {
  const n = NPCS[id];
  if (!n) return null;
  const line = n.lines.filter((l) => !l.after || w.quests.done.has(l.after)).at(-1)?.text ?? '';
  return { id, name: n.name, title: n.title, line, quests: w.quests.of(id).map(({ quest }) => questView(w, quest)), shop: n.shop ? shopView(w, n.shop) : null, bagFull: w.inventory.full };
}

export const documentView = (id: string): DocumentView | null => { const d = DOCUMENTS[id]; return d ? { id: d.id, title: d.title, author: d.author, text: d.text } : null; };

export function journalView(w: World): JournalView {
  const order = { ready: 0, active: 1, open: 2, done: 3 };
  const quests = Object.values(QUESTS).filter((q) => w.quests.active.has(q.id) || (w.quests.done.has(q.id) && !q.repeat)).map((q) => questView(w, q)).sort((a, b) => order[a.stage] - order[b.stage] || a.level - b.level);
  return { quests, documents: [...w.documents].flatMap((id) => documentView(id) ?? []), documentsTotal: Object.keys(DOCUMENTS).length };
}

/** `load` lê o resumo de qualquer mapa; só os já visitados mostram o desenho. Junto de um marco, os outros marcos acesos viram destinos. */
export function mapViews(w: World, load: (id: string) => MapIndex): MapView[] {
  const from = w.nearby;
  const active = [...w.quests.active.keys()].flatMap((id) => QUESTS[id] ?? []);
  return Object.entries(MAPS).map(([id, info]) => {
    const here = w.map.id === id, known = here || [...w.places].some((p) => p.startsWith(`${id}/`)), def: MapIndex = here ? w.map : load(id);
    const at = (kind: MapPin['kind'], name: string, p: { x: number; y: number }): MapPin => ({ kind, name, x: p.x / def.width, y: p.y / def.height });
    const pins: MapPin[] = [];
    if (known) {
      for (const l of def.places) {
        if (!w.places.has(`${id}/${l.id}`)) continue;
        const pin = at(l.stone ? 'stone' : 'place', l.name, l);
        pins.push(l.stone && from?.kind === 'stone' && !(here && from.spot.id === l.id) ? { ...pin, warp: { map: id, stone: l.id } } : pin);
      }
      for (const d of def.portals) pins.push(at('portal', MAPS[d.to as MapId]?.name ?? '', { x: d.x + d.w / 2, y: Math.max(24, Math.min(def.height - 24, d.y + d.h / 2)) }));
      for (const n of def.npcs) pins.push(at('npc', npcName(n.id), n));
      for (const q of active) {
        const ready = w.quests.stage(q) === 'ready', spot = ready ? def.npcs.find((n) => n.id === (q.receiver ?? q.giver)) : q.where.map === id ? def.places.find((l) => l.id === q.where.place) : undefined;
        if (spot) pins.push(at('quest', q.title, spot));
      }
      if (here) pins.push(at('player', 'Você', w.player.pos));
    }
    return { id, name: info.name, levels: `Níveis ${info.levels[0]} a ${info.levels[1]}`, known, here, ratio: def.width / def.height, pins };
  });
}
