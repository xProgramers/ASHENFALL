import { familyOf, QUESTS, type Objective, type QuestDef } from '../../data/world/quests';
import type { SimEvent } from '../types';

export interface QuestState { active: Record<string, number[]>; done: string[] }
export type QuestStage = 'locked' | 'open' | 'active' | 'ready' | 'done';

export const goal = (o: Objective): number => (o.kind === 'kill' || o.kind === 'trail' ? o.count : o.kind === 'hold' ? o.waves.length : 1);
/** Ler e visitar valem mesmo se feitos antes de a missão ser aceita. */
const past = (o: Objective): boolean => o.kind === 'read' || o.kind === 'visit';

/** Missões aceitas, o andamento de cada objetivo e as concluídas. */
export class QuestLog {
  readonly active: Map<string, number[]>;
  readonly done: Set<string>;

  constructor(s: QuestState, private readonly emit: (e: SimEvent) => void, private readonly known: (o: Objective) => boolean) {
    this.active = new Map(Object.entries(s.active).flatMap(([id, n]) => {
      const q = QUESTS[id];
      // Objetivo que a missão ganhou depois de aceita: o que já foi lido ou visitado conta, ou o papel não estaria mais no chão para ler.
      return q ? [[id, q.objectives.map((o, i) => Math.min(goal(o), n[i] ?? (past(o) && known(o) ? 1 : 0)))]] : [];
    }));
    this.done = new Set(s.done.filter((id) => QUESTS[id]));
  }

  snapshot(): QuestState { return { active: Object.fromEntries([...this.active].map(([id, n]) => [id, [...n]])), done: [...this.done] }; }

  stage(q: QuestDef): QuestStage {
    const n = this.active.get(q.id);
    if (n) return q.objectives.every((o, i) => (n[i] ?? 0) >= goal(o)) ? 'ready' : 'active';
    if (this.done.has(q.id) && !q.repeat) return 'done';
    // Escolher um caminho fecha o outro.
    if (q.rival && (this.active.has(q.rival) || this.done.has(q.rival))) return 'locked';
    return (q.requires ?? []).every((r) => this.done.has(r)) ? 'open' : 'locked';
  }

  /** O que este morador tem a tratar: primeiro o que está pronto, depois ofertas, depois o que está em andamento. */
  of(npc: string): { quest: QuestDef; stage: 'ready' | 'open' | 'active' }[] {
    const order = { ready: 0, open: 1, active: 2 } as const;
    return Object.values(QUESTS).flatMap((quest) => {
      const stage = this.stage(quest), who = stage === 'open' ? quest.giver : (quest.receiver ?? quest.giver);
      return who === npc && (stage === 'ready' || stage === 'open' || stage === 'active') ? [{ quest, stage }] : [];
    }).sort((a, b) => order[a.stage] - order[b.stage]);
  }

  accept(id: string): boolean {
    const q = QUESTS[id];
    if (!q || this.stage(q) !== 'open') return false;
    // O que já foi lido ou visitado antes conta: ninguém precisa voltar ao mesmo papel.
    this.active.set(id, q.objectives.map((o) => (past(o) && this.known(o) ? 1 : 0)));
    this.emit({ type: 'quest', id, change: this.stage(q) === 'ready' ? 'ready' : 'accepted' });
    return true;
  }

  /** Marca como entregue. Quem chama dá a recompensa. */
  finish(id: string): QuestDef | null {
    const q = QUESTS[id];
    if (!q || this.stage(q) !== 'ready') return null;
    this.active.delete(id);
    this.done.add(id);
    this.emit({ type: 'quest', id, change: 'done' });
    return q;
  }

  onKill(enemy: { id: string; family: string }): void { this.advance((o) => o.kind === 'kill' && familyOf(o.target, enemy)); }
  onRead(document: string): void { this.advance((o) => o.kind === 'read' && o.document === document); }
  onVisit(place: string): void { this.advance((o) => o.kind === 'visit' && o.place === place); }
  onUse(spot: string): void { this.advance((o) => o.kind === 'use' && o.spot === spot); }
  onTrail(trail: string): void { this.advance((o) => o.kind === 'trail' && o.trail === trail); }
  onDeliver(npc: string): void { this.advance((o) => o.kind === 'deliver' && o.npc === npc); }
  /** Acerta um objetivo à mão: ondas vencidas, ou o que se perdeu e precisa ser refeito. */
  set(id: string, i: number, value: number): void {
    const q = QUESTS[id], n = this.active.get(id), o = q?.objectives[i];
    if (!q || !n || !o || n[i] === value) return;
    n[i] = Math.min(goal(o), value);
    this.emit({ type: 'quest', id, change: this.stage(q) === 'ready' ? 'ready' : 'progress' });
  }
  onTalk(npc: string): void { this.advance((o) => o.kind === 'talk' && o.npc === npc); }

  private advance(match: (o: Objective) => boolean): void {
    for (const [id, n] of this.active) {
      const q = QUESTS[id];
      if (!q) continue;
      let moved = false;
      q.objectives.forEach((o, i) => { if (match(o) && (n[i] ?? 0) < goal(o)) { n[i] = (n[i] ?? 0) + 1; moved = true; } });
      if (moved) this.emit({ type: 'quest', id, change: this.stage(q) === 'ready' ? 'ready' : 'progress' });
    }
  }
}
