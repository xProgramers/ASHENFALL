import { MusicMix, TRACKS, type Fight, type Track } from './musicMix';

const AT = 'assets/audio/';
const RETRY_MS = 1000;

/** Toca as músicas do jogo. É uma só para o jogo inteiro: trocar de mapa não interrompe a faixa. */
class Music {
  private mix = new MusicMix();
  private readonly tracks = new Map<Track, HTMLAudioElement>();
  private loading: Promise<void> | null = null;
  private running = false;
  private retryMs = 0;

  constructor() { document.addEventListener('visibilitychange', () => { if (document.hidden) this.silence(); }); }

  start(): void { this.running = true; this.loading ??= this.load(); }

  /** Volta ao título: para tudo e recomeça do zero no próximo jogo. */
  stop(): void {
    this.running = false;
    this.mix = new MusicMix();
    for (const a of this.tracks.values()) { a.pause(); a.currentTime = 0; }
  }

  update(dt: number, fight: Fight, volume: number): void {
    if (!this.running) return;
    this.mix.update(dt, fight);
    this.retryMs -= dt;
    for (const [id, a] of this.tracks) {
      const level = this.mix.levels[id];
      // Ao quadrado, o fade soa constante ao ouvido.
      a.volume = level * level * volume;
      if (level <= 0 || volume <= 0) {
        if (!a.paused) a.pause();
        // O ambiente continua de onde parou; cada luta começa a sua música do início.
        if (level <= 0 && id !== 'ambiente') a.currentTime = 0;
      } else if (a.paused && this.retryMs <= 0) void a.play().catch((e: unknown) => {
        // Antes do primeiro clique o navegador recusa; tenta de novo em seguida.
        this.retryMs = RETRY_MS;
        if (!(e instanceof DOMException && (e.name === 'NotAllowedError' || e.name === 'AbortError'))) console.error('Música não tocou', id, e);
      });
    }
  }

  private silence(): void { for (const a of this.tracks.values()) a.pause(); }

  private async load(): Promise<void> {
    try {
      const ready = await (await get('musicas.json')).json() as string[];
      await Promise.all(TRACKS.filter((t) => ready.includes(t)).map(async (t) => {
        const a = new Audio(URL.createObjectURL(await (await get(`${t}.ogg`)).blob()));
        a.loop = true; a.volume = 0; a.dataset.track = t;
        this.tracks.set(t, a);
      }));
    } catch (e) { console.error('Músicas não carregaram', e); }
  }
}

async function get(file: string): Promise<Response> {
  const r = await fetch(AT + file);
  if (!r.ok) throw new Error(`${file}: ${r.status}`);
  return r;
}

export const music = new Music();
