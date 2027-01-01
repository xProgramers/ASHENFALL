import type { NpcLine } from '../../data/world/npcs';

interface Progress { done: { has(id: string): boolean }; active: { has(id: string): boolean } }
const textsOf = (l: NpcLine): string[] => (typeof l.text === 'string' ? [l.text] : l.text);

/** O que um morador pode dizer agora: primeiro as missões em andamento, da última da lista para a primeira, depois a última etapa (`after`) alcançada. */
export function linesNow(lines: readonly NpcLine[], q: Progress): string[] {
  const reached = lines.filter((l) => !l.after || q.done.has(l.after));
  const during = reached.filter((l) => l.during && q.active.has(l.during)).reverse(), stage = reached.filter((l) => !l.during).at(-1);
  return [...during, ...(stage ? [stage] : [])].flatMap(textsOf);
}

/** A primeira fala ainda não ouvida; ouvidas todas, a que foi dita há mais tempo. `heard` vai da mais antiga à mais recente. */
export function pickLine(pool: readonly string[], heard: readonly string[]): string {
  return [...pool].sort((a, b) => heard.lastIndexOf(a) - heard.lastIndexOf(b))[0] ?? '';
}

/** A fala desta conversa e as já ouvidas. Vale só enquanto o jogo está aberto: não entra no salvamento. */
export class SmallTalk {
  private readonly heard = new Map<string, string[]>();
  private said: string | null = null;
  private hero: string | undefined;

  /** Começa uma conversa: a próxima `line` escolhe outra fala. Outro personagem não herda o que este ouviu. */
  start(hero?: string): void {
    if (hero !== this.hero) this.heard.clear();
    this.hero = hero;
    this.said = null;
  }

  /** Pode ser chamada a cada quadro: a fala só muda no meio da conversa se deixou de valer, como ao entregar a missão de que falava. */
  line(npc: string, pool: readonly string[]): string {
    if (this.said !== null && pool.includes(this.said)) return this.said;
    const heard = this.heard.get(npc) ?? [];
    this.said = pickLine(pool, heard);
    this.heard.set(npc, [...heard.filter((t) => t !== this.said), this.said]);
    return this.said;
  }
}
