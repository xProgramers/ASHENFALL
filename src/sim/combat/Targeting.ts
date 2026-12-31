import type { Vec2 } from '../../shared/types';
import type { ActionDef } from '../../data/schema';
import { angleDiff, angleTo, dist } from '../../shared/math';
import type { Actor } from '../types';
import type { World } from '../world/World';

/** Cursor a esta distância do inimigo conta como apontar para ele. */
const PICK_RADIUS = 58;
/** Além disto o alvo é esquecido. */
const KEEP_RANGE = 720;
/** Até aqui um golpe sem alvo procura um inimigo por conta própria. */
const ASSIST_RANGE = 460;
/** Um inimigo colado tem preferência sobre um alvo que a arma não alcança. */
const REACH_SLACK = 40;

/** Quem o jogador está enfrentando. Golpes e olhar seguem o alvo; os pés seguem as teclas. */
export class Targeting {
  private id: number | null = null;

  constructor(private readonly w: World) {}

  get current(): Actor | null {
    const a = this.id === null ? undefined : this.w.enemies.get(this.id)?.actor;
    return a && a.state !== 'dead' ? a : null;
  }

  clear(): void { this.id = null; }

  /** Quem feriu o jogador vira o alvo, se ele ainda não tiver um. */
  onHurtBy(a: Actor): void { if (!this.current) this.id = a.id; }

  update(): void {
    if (this.id === null) return;
    const a = this.current;
    if (a) { if (dist(a.pos, this.w.player.pos) > KEEP_RANGE) this.id = null; return; }
    // O alvo caiu: passa para o próximo que já está na briga, sem puxar quem está quieto.
    this.id = this.nearest(ASSIST_RANGE, (e) => this.w.enemies.get(e.id)?.fighting ?? false)?.id ?? null;
  }

  /** Escolhe em quem a ação vai: o inimigo sob o cursor, senão o alvo atual, senão o mais próximo da mira. */
  choose(aim: Vec2, def: ActionDef): Actor | null {
    const p = this.w.player, e = def.effect;
    const pointed = this.nearest(KEEP_RANGE, (a) => dist(a.pos, aim) <= PICK_RADIUS, (a) => dist(a.pos, aim));
    let pick = pointed ?? this.current;
    // Escudo, reforços e magias em volta do corpo não escolhem ninguém.
    if (e.kind === 'shield' || e.kind === 'buff' || (e.kind === 'area' && e.at === 'self' && !e.lands && !e.row)) return this.current;
    if (!pointed && !def.shadow && (e.kind === 'arc' || e.kind === 'line')) {
      const reach = (e.kind === 'arc' ? e.range : e.length + Math.max(0, def.lunge)) + REACH_SLACK;
      if (!pick || dist(pick.pos, p.pos) > reach) pick = this.nearest(reach) ?? pick;
    }
    pick ??= this.nearest(ASSIST_RANGE, () => true, (a) => dist(a.pos, p.pos) + 160 * Math.abs(angleDiff(angleTo(p.pos, aim), angleTo(p.pos, a.pos))));
    this.id = pick?.id ?? null;
    return pick;
  }

  /** Tecla de trocar: percorre os inimigos à vista, do mais próximo ao mais distante. */
  cycle(): void {
    const p = this.w.player;
    const all = this.visible(KEEP_RANGE).sort((a, b) => dist(a.pos, p.pos) - dist(b.pos, p.pos));
    const i = all.findIndex((a) => a.id === this.id);
    this.id = all[(i + 1) % Math.max(1, all.length)]?.id ?? null;
  }

  private visible(range: number): Actor[] {
    const p = this.w.player;
    return [...this.w.enemies.values()].map((e) => e.actor)
      .filter((a) => a.state !== 'dead' && dist(a.pos, p.pos) <= range && this.w.collision.lineOfSight(p.pos, a.pos));
  }

  private nearest(range: number, ok: (a: Actor) => boolean = () => true, score = (a: Actor) => dist(a.pos, this.w.player.pos)): Actor | null {
    let best: Actor | null = null, low = Infinity;
    for (const a of this.visible(range)) { if (!ok(a)) continue; const s = score(a); if (s < low) { low = s; best = a; } }
    return best;
  }
}
