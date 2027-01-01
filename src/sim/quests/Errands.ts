import { CARGO, HOLD } from '../../data/balance/finds';
import { SPOTS, TRAILS, type SpotDef } from '../../data/world/finds';
import { QUESTS, type Objective, type QuestDef } from '../../data/world/quests';
import { dist } from '../../shared/math';
import type { Vec2 } from '../../shared/types';
import type { World } from '../world/World';
import { STEP_MS } from '../world/World';
import { goal } from './QuestLog';

type Kind = Objective['kind'];
interface Open<K extends Kind> { q: QuestDef; i: number; n: number; o: Extract<Objective, { kind: K }> }
/** Chegar a esta distância de um ponto do rastro revela o seguinte. */
const STEP_RANGE = 90, HAND_RANGE = 130;
/** Quem veio por uma emboscada e ficou para trás some. */
const FORGOTTEN = 1800;

/** O que as missões pedem além de caçar, ler e visitar: seguir rastro, mexer em objetos, carregar peso e defender um lugar. */
export class Errands {
  /** Defesa em andamento. */
  hold: { quest: string; i: number; spot: SpotDef; hp: number; restMs: number; foes: Set<number> } | null = null;
  private walked = 0;
  private ambushes: number = CARGO.ambushes;
  private readonly chasers = new Set<number>();

  constructor(private readonly w: World) {
    // Defesa interrompida por fechar o jogo ou mudar de mapa recomeça do zero.
    for (const t of this.open('hold')) w.quests.set(t.q.id, t.i, 0);
  }

  private open<K extends Kind>(kind: K): Open<K>[] {
    return [...this.w.quests.active].flatMap(([id, have]) => {
      const q = QUESTS[id];
      return q ? q.objectives.flatMap((o, i) => (o.kind === kind && (have[i] ?? 0) < goal(o) ? [{ q, i, n: have[i] ?? 0, o: o as Open<K>['o'] }] : [])) : [];
    });
  }

  /** Entrega de algo que já foi pego e está nas costas. */
  private get load(): Open<'deliver'> | undefined {
    return this.open('deliver').find((t) => t.q.objectives.every((o, i) => o.kind !== 'use' || i > t.i || (this.w.quests.active.get(t.q.id)?.[i] ?? 0) > 0));
  }
  get carrying(): boolean { return !!this.load; }

  /** Objetos que as missões em andamento pedem neste mapa. O filtro fica à vista enquanto é defendido. */
  spots(): SpotDef[] {
    const ids = [...this.open('use').map((t) => t.o.spot), ...this.open('hold').map((t) => t.o.spot)];
    return ids.flatMap((id) => { const s = SPOTS[id]; return s && s.map === this.w.map.id ? [s] : []; });
  }
  /** O que já dá para pegar. */
  usable(): SpotDef[] { return this.spots().filter((s) => this.hold?.spot.id !== s.id); }

  use(id: string): boolean {
    const { w } = this, spot = this.usable().find((s) => s.id === id);
    if (!spot) return false;
    const h = this.open('hold').find((t) => t.o.spot === id);
    if (h) {
      this.hold = { quest: h.q.id, i: h.i, spot, hp: HOLD.hp, restMs: 1500, foes: new Set() };
      w.quests.set(h.q.id, h.i, 0);
    } else w.quests.onUse(id);
    w.emit({ type: 'errand', kind: h ? 'hold' : 'use', spot: id, pos: { x: spot.x, y: spot.y } });
    if (this.carrying) { this.walked = 0; this.ambushes = CARGO.ambushes; }
    return true;
  }

  /** O próximo trecho de cada rastro seguido: do último ponto achado até o seguinte. */
  trails(): { from: Vec2; to: Vec2; id: string; n: number }[] {
    return this.open('trail').flatMap(({ o, n }) => {
      const t = TRAILS[o.trail], to = t?.points[n], from = t?.points[Math.max(0, n - 1)];
      return t && to && from && t.map === this.w.map.id ? [{ id: o.trail, n, from, to }] : [];
    });
  }

  step(): void {
    const { w } = this, p = w.player;
    for (const t of this.trails()) if (p.state !== 'dead' && dist(p.pos, t.to) <= STEP_RANGE) { w.quests.onTrail(t.id); w.emit({ type: 'errand', kind: 'step', spot: t.id, pos: { ...t.to } }); }
    this.carry();
    this.defend();
    for (const id of this.chasers) { const e = w.enemies.get(id); if (!e) this.chasers.delete(id); else if (dist(e.actor.pos, p.pos) > FORGOTTEN) { w.banish(id); this.chasers.delete(id); } }
  }

  private carry(): void {
    const { w } = this, p = w.player, t = this.load;
    if (!t) return;
    if (p.state === 'dead') {
      // O peso fica para trás: volta ao lugar de onde saiu.
      t.q.objectives.forEach((o, i) => { if (o.kind === 'use' && i < t.i) w.quests.set(t.q.id, i, 0); });
      w.emit({ type: 'errand', kind: 'dropped', spot: t.q.id, pos: { ...p.pos } });
      return;
    }
    const to = w.map.npcs.find((n) => n.id === t.o.npc);
    if (to && dist(to, p.pos) <= HAND_RANGE) { w.quests.onDeliver(t.o.npc); return; }
    this.walked += dist(p.pos, p.prev);
    if (this.ambushes <= 0 || this.walked < CARGO.every) return;
    const foes = Array.from({ length: CARGO.foes }, () => w.raider(CARGO.enemy, t.q.level, p.pos, [420, 540])).flatMap((e) => e ?? []);
    if (!foes.length) return;
    this.walked = 0; this.ambushes--;
    for (const e of foes) { this.chasers.add(e.actor.id); e.onHurt(); }
    w.emit({ type: 'errand', kind: 'ambush', spot: t.q.id, pos: { ...p.pos } });
  }

  private defend(): void {
    const h = this.hold, { w } = this, o = h && QUESTS[h.quest]?.objectives[h.i];
    if (!h || o?.kind !== 'hold') return;
    if (w.player.state === 'dead' || h.hp <= 0 || dist(w.player.pos, h.spot) > HOLD.leave) { this.end(false); return; }
    for (const id of h.foes) { const e = w.enemies.get(id); if (!e || e.actor.state === 'dead') h.foes.delete(id); }
    if (h.foes.size || (h.restMs -= STEP_MS) > 0) return;
    const wave = w.quests.active.get(h.quest)?.[h.i] ?? 0;
    // `restMs` negativo com a onda já solta: ela acabou de ser vencida.
    if (this.loose) { this.loose = false; h.restMs = HOLD.restMs; w.quests.set(h.quest, h.i, wave + 1); if (wave + 1 >= o.waves.length) this.end(true); return; }
    for (const g of o.waves[wave] ?? []) for (let i = 0; i < g.count; i++) {
      const e = w.raider(g.enemy, QUESTS[h.quest]?.level ?? 1, h.spot, HOLD.from);
      if (!e) continue;
      e.raid = { x: h.spot.x, y: h.spot.y, bite: () => { h.hp = Math.max(0, h.hp - (HOLD.bite * STEP_MS) / 1000); } };
      h.foes.add(e.actor.id);
    }
    if (!h.foes.size) { h.restMs = 500; return; }
    this.loose = true;
    w.emit({ type: 'errand', kind: 'wave', spot: h.spot.id, pos: { x: h.spot.x, y: h.spot.y }, n: wave + 1, of: o.waves.length });
  }
  /** A onda atual já foi solta. */
  private loose = false;

  private end(won: boolean): void {
    const h = this.hold;
    if (!h) return;
    for (const id of h.foes) this.w.banish(id);
    this.hold = null; this.loose = false;
    if (!won) this.w.quests.set(h.quest, h.i, 0);
    this.w.emit({ type: 'errand', kind: won ? 'held' : 'lost', spot: h.spot.id, pos: { x: h.spot.x, y: h.spot.y } });
  }
}
