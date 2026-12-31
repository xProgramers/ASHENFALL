import { MARKER_KINDS, type Guide, type MapIndex, type MapMarker, type Vec2 } from '../../shared/types';
import { dist } from '../../shared/math';

export const MARKERS = { max: 60, name: 24 } as const;
/** Chegar a esta distância do destino encerra o caminho. */
export const ARRIVE_RANGE = 90;

/** Pontos marcados pelo jogador e o destino que ele segue. Não mexe em nada do combate. */
export class Compass {
  readonly markers: MapMarker[];
  guide: Guide | null;
  constructor(h: { markers: MapMarker[]; guide: Guide | null }) { this.markers = structuredClone(h.markers); this.guide = structuredClone(h.guide); }

  add(m: Omit<MapMarker, 'id'>): MapMarker | null {
    if (this.markers.length >= MARKERS.max || !MARKER_KINDS.includes(m.kind) || !Number.isFinite(m.x) || !Number.isFinite(m.y)) return null;
    const made = { ...m, name: m.name.trim().slice(0, MARKERS.name), id: Math.max(0, ...this.markers.map((k) => k.id)) + 1 };
    this.markers.push(made);
    return made;
  }

  edit(id: number, change: Partial<Pick<MapMarker, 'name' | 'kind'>>): void {
    const m = this.markers.find((k) => k.id === id);
    if (!m) return;
    if (change.name !== undefined) m.name = change.name.trim().slice(0, MARKERS.name);
    if (change.kind && MARKER_KINDS.includes(change.kind)) m.kind = change.kind;
    if (this.guide?.marker === id) this.guide.name = m.name;
  }

  remove(id: number): void {
    const i = this.markers.findIndex((k) => k.id === id);
    if (i >= 0) this.markers.splice(i, 1);
    if (this.guide?.marker === id) this.guide = null;
  }

  /** Encerra o caminho ao chegar; devolve o destino alcançado. */
  arrive(map: string, pos: Vec2): Guide | null {
    const g = this.guide;
    if (!g || g.map !== map || dist(g, pos) > ARRIVE_RANGE) return null;
    this.guide = null;
    return g;
  }
}

/** Para onde andar neste mapa: o próprio destino, ou a passagem que começa o caminho mais curto até o mapa dele. */
export function heading(g: Guide, here: string, load: (id: string) => Pick<MapIndex, 'portals' | 'height' | 'width'>): { x: number; y: number; via: string | null } | null {
  if (g.map === here) return { x: g.x, y: g.y, via: null };
  const seen = new Set([here]), queue: { map: string; first: MapIndex['portals'][number] | null }[] = [{ map: here, first: null }];
  for (let at = queue.shift(); at; at = queue.shift()) {
    for (const d of load(at.map).portals) {
      if (seen.has(d.to)) continue;
      const first = at.first ?? d;
      if (d.to === g.map) return { x: first.x + first.w / 2, y: first.y + first.h / 2, via: first.to };
      seen.add(d.to);
      queue.push({ map: d.to, first });
    }
  }
  return null;
}
