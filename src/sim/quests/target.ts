import { SPOTS, TRAILS } from '../../data/world/finds';
import { NPCS } from '../../data/world/npcs';
import type { QuestDef } from '../../data/world/quests';
import type { MapIndex } from '../../shared/types';
import { goal, type QuestLog } from './QuestLog';

/** Para onde a missão manda ir agora: o objeto pedido, o começo do rastro ou o lugar da caça. Nulo quando está cumprida ou o caminho é para ser achado. */
export function targetOf(log: QuestLog, q: QuestDef, load: (id: string) => MapIndex, maps: readonly string[]): { map: string; x: number; y: number; name: string } | null {
  const person = (id: string) => { for (const map of [q.where.map, ...maps]) { const n = load(map).npcs.find((x) => x.id === id); if (n) return { map, x: n.x, y: n.y, name: NPCS[id]?.name ?? q.title }; } return null; };
  // Cumprida, a recompensa vem até o jogador: não há para onde ir.
  if (log.stage(q) === 'ready') return null;
  const have = log.active.get(q.id);
  for (const [i, o] of q.objectives.entries()) {
    if ((have?.[i] ?? 0) >= goal(o)) continue;
    if (o.kind === 'use' || o.kind === 'hold') { const s = SPOTS[o.spot]; if (s) return { map: s.map, x: s.x, y: s.y, name: s.name }; }
    if (o.kind === 'deliver') return person(o.npc);
    if (o.kind === 'trail') { const t = TRAILS[o.trail], p = (have?.[i] ?? 0) === 0 ? t?.points[0] : undefined; return t && p ? { map: t.map, x: p.x, y: p.y, name: q.title } : null; }
    break;
  }
  const l = load(q.where.map).places.find((p) => p.id === q.where.place);
  return l ? { map: q.where.map, x: l.x, y: l.y, name: l.name } : null;
}
