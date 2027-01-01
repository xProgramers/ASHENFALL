import { Tailor, type Order, type Part } from './tailor';

/** Conversa com quem pede. Vale igual no worker e, na falta dele, na linha principal. */
export type ToWorkshop = { id: number; order: Order } | { cancel: number };
export type FromWorkshop = { id: number; part: Part } | { id: number; done: true } | { id: number; error: string };

const CANCELLED = new Error('pedido trocado por outro');

/** Atende um pedido por vez. Um pedido cancelado para no meio. */
export class Workshop {
  private readonly queue: { id: number; order: Order }[] = [];
  private working: number | null = null;
  private since = 0;

  /** `slice`: por quantos ms trabalha antes de devolver a vez. */
  constructor(private readonly tailor: Tailor, private readonly send: (m: FromWorkshop) => void, private readonly slice: number) {}

  receive(m: ToWorkshop): void {
    if ('order' in m) { this.queue.push(m); if (this.working === null) void this.work(); return; }
    const i = this.queue.findIndex((q) => q.id === m.cancel);
    if (i >= 0) this.queue.splice(i, 1);
    else if (this.working === m.cancel) this.working = -1;
  }

  private async work(): Promise<void> {
    for (let job = this.queue.shift(); job; job = this.queue.shift()) {
      const { id, order } = job;
      this.working = id; this.since = performance.now();
      const breathe = async () => {
        if (performance.now() - this.since >= this.slice) { await new Promise((next) => { setTimeout(next, 0); }); this.since = performance.now(); }
        if (this.working !== id) throw CANCELLED;
      };
      try {
        await this.tailor.dress(order, (part) => this.send({ id, part }), breathe);
        this.send({ id, done: true });
      } catch (e) { if (e !== CANCELLED) this.send({ id, error: e instanceof Error ? e.message : String(e) }); }
    }
    this.working = null;
  }
}
