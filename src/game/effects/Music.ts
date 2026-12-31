import { levelOf, MusicMix, TRACKS, type Fight, type Track } from './musicMix';

const AT = 'assets/audio/';
/** Um engasgo maior que isto não faz o fade pular. */
const MAX_STEP_MS = 1000;

interface Player { buffer: AudioBuffer; gain: GainNode; source: AudioBufferSourceNode | null; offset: number; since: number }

/**
 * Toca as músicas do jogo. É uma só para o jogo inteiro: trocar de mapa não interrompe a faixa.
 * As faixas ficam abertas na memória porque só assim a volta emenda sem pausa.
 */
class Music {
  private ctx: AudioContext | null = null;
  private mix = new MusicMix();
  private readonly tracks = new Map<Track, Player>();
  private running = false;
  private last = 0;

  constructor() { document.addEventListener('visibilitychange', () => { if (document.hidden) void this.ctx?.suspend(); }); }

  /** Faixas soando agora. */
  get heard(): Track[] { return [...this.tracks].filter(([, p]) => p.source && p.gain.gain.value > 0.0005).map(([id]) => id); }

  start(): void {
    this.running = true;
    if (this.ctx) return;
    this.ctx = new AudioContext();
    void this.load(this.ctx);
  }

  /** Volta ao título: para tudo e recomeça do zero no próximo jogo. */
  stop(): void {
    this.running = false;
    this.mix = new MusicMix();
    for (const p of this.tracks.values()) { this.halt(p); p.offset = 0; }
  }

  update(fight: Fight, volume: number): void {
    // Relógio próprio: o do motor é suavizado e atrasa quando o jogo engasga.
    const now = performance.now(), dt = Math.min(now - this.last, MAX_STEP_MS), { ctx } = this;
    this.last = now;
    if (!this.running || !ctx || !this.tracks.size) return;
    if (ctx.state === 'suspended' && !document.hidden) void ctx.resume();
    this.mix.update(dt, fight);
    for (const [id, p] of this.tracks) {
      const level = levelOf(id, this.mix.levels, (t) => this.tracks.has(t));
      if (level <= 0 || volume <= 0) {
        this.halt(p);
        // O ambiente continua de onde parou; cada luta começa a sua música do início.
        if (level <= 0 && id !== 'ambiente') p.offset = 0;
        continue;
      }
      if (!p.source) this.begin(ctx, p);
      // Ao quadrado, o fade soa constante ao ouvido.
      p.gain.gain.setTargetAtTime(level * level * volume, ctx.currentTime, 0.02);
    }
  }

  private begin(ctx: AudioContext, p: Player): void {
    const s = ctx.createBufferSource();
    s.buffer = p.buffer; s.loop = true;
    p.gain.gain.cancelScheduledValues(ctx.currentTime);
    p.gain.gain.value = 0;
    s.connect(p.gain);
    s.start(0, p.offset);
    p.source = s; p.since = ctx.currentTime;
  }

  private halt(p: Player): void {
    if (!p.source) return;
    p.offset = (p.offset + p.source.context.currentTime - p.since) % p.buffer.duration;
    p.source.stop(); p.source.disconnect(); p.source = null;
  }

  private async load(ctx: AudioContext): Promise<void> {
    try {
      const ready = await (await get('musicas.json')).json() as string[];
      await Promise.all(TRACKS.filter((t) => ready.includes(t)).map(async (t) => {
        const buffer = await ctx.decodeAudioData(await (await get(`${t}.ogg`)).arrayBuffer()), gain = ctx.createGain();
        gain.gain.value = 0;
        gain.connect(ctx.destination);
        this.tracks.set(t, { buffer, gain, source: null, offset: 0, since: 0 });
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
