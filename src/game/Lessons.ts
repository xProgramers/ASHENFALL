import type { LessonId } from '../ui/store';

export interface Lesson { moving: boolean; attacked: boolean; dodged: boolean; drank: boolean; /** Inimigo à vista. */ foe: boolean; /** Um golpe está sendo preparado contra o personagem, ou acabou de acertá-lo. */ threat: boolean; /** De 0 a 1. */ hp: number; potions: number; dtMs: number }
const WALK_MS = 1200, THREAT_MS = 7000;

/** Ensina fazendo: uma dica de cada vez, só quando ela serve, até a pessoa fazer o que ela diz. */
export class Lessons {
  private walkedMs = 0;
  private threatMs = 0;
  constructor(private readonly done: Set<LessonId>, private readonly learn: (id: LessonId) => void) {}

  update(l: Lesson): LessonId | null {
    if (l.moving) this.walkedMs += l.dtMs;
    if (this.walkedMs > WALK_MS) this.pass('move');
    if (l.attacked) this.pass('attack');
    if (l.dodged) this.pass('dodge');
    if (l.drank) this.pass('potion');
    this.threatMs = l.threat ? THREAT_MS : Math.max(0, this.threatMs - l.dtMs);
    const due: [LessonId, boolean][] = [['potion', l.hp > 0 && l.hp < 0.5 && l.potions > 0], ['dodge', this.threatMs > 0], ['move', true], ['attack', l.foe]];
    return due.find(([id, now]) => now && !this.done.has(id))?.[0] ?? null;
  }
  private pass(id: LessonId): void { if (!this.done.has(id)) { this.done.add(id); this.learn(id); } }
}
