import type { RarityId, WeaponId } from '../../shared/types';
import { LAND, type Element } from './spellSounds';
import { Fatigue, IMPACT, pickOther, SWING, type HitSound } from './hitSounds';

type Bank = { audio: ArrayBuffer; index: Record<HitSound, [start: number, seconds: number][]> };
/** Baixado uma vez por jogo; cada cena decodifica a sua cópia. */
let bank: Promise<Bank | null> | null = null;
const loadBank = (): Promise<Bank | null> => bank ??= Promise.all(['golpes.ogg', 'golpes.json'].map(async (f) => {
  const r = await fetch(`assets/audio/${f}`);
  if (!r.ok) throw new Error(`${f}: ${r.status}`);
  return r;
})).then(async ([audio, index]) => ({ audio: await audio!.arrayBuffer(), index: await index!.json() as Bank['index'] }))
  .catch((e: unknown) => { console.error('Sons de golpe não carregaram', e); return null; });

/** No máximo tantos golpes juntos: acertar dez inimigos de uma vez não vira barulho. */
const CROWD = { count: 3, seconds: 0.09 } as const;

/** Golpes de arma vêm de `golpes.ogg`; o resto é sintetizado na hora. */
export type SfxId = 'swing' | 'heavySwing' | 'hit' | 'crit' | 'hurt' | 'block' | 'counter' | 'dodge' | 'cast' | 'impact' | 'death' | 'alert' | 'denied' | 'levelUp' | 'bow' | 'ice' | 'thunder' | 'blink' | 'meteor' | 'coin' | 'pickup' | 'potion' | 'thud';

const FROM_BANK: Partial<Record<SfxId, [HitSound, number]>> = { swing: ['ar-medio', 0.22], heavySwing: ['ar-pesado', 0.32], block: ['bloqueio', 0.7], bow: ['corda', 0.45], thud: ['objeto', 0.5],
  cast: ['arcano', 0.5], blink: ['arcano', 0.55], ice: ['gelo-acerto', 0.6], thunder: ['raio', 0.55] };

/** Notas do sino de cada raridade. */
const CHIME: Record<RarityId, readonly number[]> = { common: [], uncommon: [659], rare: [587, 880], epic: [440, 659, 880, 1109], legendary: [294, 440, 587, 740, 880, 1175] };

export class Sfx {
  private ctx: AudioContext | null = null;
  private master: GainNode | null = null;
  private noise: AudioBuffer | null = null;
  private volume = 0.6;
  private readonly last = new Map<SfxId, number>();
  private hits: AudioBuffer | null = null;
  private index: Bank['index'] | null = null;
  private readonly variation = new Map<HitSound, number>();
  private readonly fatigue = new Fatigue();
  private recent: number[] = [];
  private readonly spells = new Map<HitSound, number>();

  constructor() { void loadBank(); }

  setVolume(v: number): void { this.volume = v; if (this.master && this.ctx) this.master.gain.setTargetAtTime(v * 0.5, this.ctx.currentTime, 0.02); }

  private ensure(): AudioContext | null {
    if (this.ctx) return this.ctx;
    if (typeof AudioContext === 'undefined') return null;
    const ctx = new AudioContext();
    const comp = ctx.createDynamicsCompressor();
    this.master = ctx.createGain();
    this.master.gain.value = this.volume * 0.5;
    this.master.connect(comp).connect(ctx.destination);
    this.noise = ctx.createBuffer(1, ctx.sampleRate, ctx.sampleRate);
    const d = this.noise.getChannelData(0);
    for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
    this.ctx = ctx;
    void loadBank().then(async (b) => {
      if (!b || this.ctx !== ctx) return;
      this.hits = await ctx.decodeAudioData(b.audio.slice(0));
      this.index = b.index;
    }).catch((e: unknown) => { if (this.ctx === ctx) console.error('Sons de golpe não abriram', e); });
    return ctx;
  }

  private hiss(from: number, to: number, ms: number, gain: number, delay = 0, q = 1): void {
    const { ctx, master, noise } = this;
    if (!ctx || !master || !noise) return;
    const t = ctx.currentTime + delay / 1000, end = t + ms / 1000;
    const src = ctx.createBufferSource(), f = ctx.createBiquadFilter(), g = ctx.createGain();
    src.buffer = noise;
    f.type = 'bandpass'; f.Q.value = q;
    f.frequency.setValueAtTime(from, t); f.frequency.exponentialRampToValueAtTime(to, end);
    g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(gain, t + Math.min(0.012, ms / 4000)); g.gain.exponentialRampToValueAtTime(0.0001, end);
    src.connect(f).connect(g).connect(master);
    src.start(t, Math.random() * 0.4); src.stop(end);
  }

  private tone(type: OscillatorType, from: number, to: number, ms: number, gain: number, delay = 0): void {
    const { ctx, master } = this;
    if (!ctx || !master) return;
    const t = ctx.currentTime + delay / 1000, end = t + ms / 1000;
    const o = ctx.createOscillator(), g = ctx.createGain();
    o.type = type;
    o.frequency.setValueAtTime(from, t); o.frequency.exponentialRampToValueAtTime(to, end);
    g.gain.setValueAtTime(gain, t); g.gain.exponentialRampToValueAtTime(0.0001, end);
    o.connect(g).connect(master);
    o.start(t); o.stop(end);
  }

  private wake(): AudioContext | null {
    if (this.volume <= 0) return null;
    const ctx = this.ensure();
    if (ctx?.state === 'suspended') void ctx.resume();
    return ctx;
  }

  /** Toca uma variação do banco; falso se ele ainda não carregou. */
  private sample(id: HitSound, gain: number): boolean {
    const { ctx, master, hits } = this, all = this.index?.[id];
    if (!ctx || !master || !hits || !all) return false;
    const i = pickOther(all.length, this.variation.get(id), Math.random()), cut = all[i];
    if (!cut) return false;
    this.variation.set(id, i);
    const src = ctx.createBufferSource(), g = ctx.createGain();
    src.buffer = hits;
    src.playbackRate.value = 0.95 + Math.random() * 0.1;
    g.gain.value = gain;
    src.connect(g).connect(master);
    src.start(0, cut[0], cut[1]);
    return true;
  }

  /** `own`: som do próprio ataque, no lugar do balanço comum. */
  swing(weapon: WeaponId, own: HitSound | null = null): void { if (this.wake() && !this.sample(own ?? SWING[weapon], own ? 0.7 : 0.22)) this.play('swing'); }

  /** Golpe do jogador que acertou: som da arma, mais o do que ela encontrou. */
  strike(weapon: WeaponId, coating: HitSound | null, blocked: boolean, strong: boolean, own: HitSound | null = null): void {
    const ctx = this.wake();
    if (!ctx) return;
    const t = ctx.currentTime;
    this.recent = this.recent.filter((x) => t - x < CROWD.seconds);
    if (this.recent.length >= CROWD.count) return;
    this.recent.push(t);
    const gain = strong ? 1 : this.fatigue.hit(t);
    if (!this.sample(blocked ? 'bloqueio' : own ?? IMPACT[weapon], 0.85 * gain)) { this.play(blocked ? 'block' : strong ? 'crit' : 'hit'); return; }
    if (coating && !blocked) this.sample(coating, 0.42 * gain);
    if (strong) this.sample('critico', 0.8);
  }

  /** Magia do jogador que acertou. `tick`: efeito que fere sem parar, bem mais baixo para não virar batucada. */
  spellHit(element: Element, tick: boolean, strong: boolean): void {
    const ctx = this.wake();
    if (ctx) this.spell(LAND[element], (tick ? 0.25 : strong ? 0.9 : 0.7) * this.fatigue.hit(ctx.currentTime));
  }

  /** Som de magia. O mesmo, várias vezes no mesmo instante, toca uma só; nulo é silêncio de propósito. `apart`: segundos até poder repetir. */
  spell(id: HitSound | null, gain: number, apart = 0.07): void {
    const ctx = this.wake();
    if (!id || !ctx || ctx.currentTime - (this.spells.get(id) ?? -1) < apart) return;
    if (this.sample(id, gain)) this.spells.set(id, ctx.currentTime); else this.play('cast');
  }

  play(id: SfxId): void {
    const ctx = this.wake();
    if (!ctx) return;
    // Vários alvos no mesmo golpe não somam volume.
    if (ctx.currentTime - (this.last.get(id) ?? -1) < 0.035) return;
    this.last.set(id, ctx.currentTime);
    const file = FROM_BANK[id];
    if (file && this.sample(...file)) return;
    const v = 0.93 + Math.random() * 0.14;
    switch (id) {
      case 'swing': this.hiss(900 * v, 2600 * v, 130, 0.35, 0, 1.4); break;
      case 'heavySwing': this.hiss(500 * v, 1800 * v, 190, 0.5, 0, 1.2); break;
      case 'hit': this.hiss(1900 * v, 300, 90, 0.8); this.tone('triangle', 170 * v, 60, 110, 0.5); break;
      case 'crit': this.hiss(2800 * v, 300, 130, 1); this.tone('triangle', 220 * v, 50, 180, 0.7); this.tone('square', 1300, 700, 60, 0.08); break;
      case 'hurt': this.hiss(700, 200, 140, 0.7); this.tone('sawtooth', 190 * v, 80, 170, 0.22); break;
      case 'block': this.tone('square', 620 * v, 340, 90, 0.12); this.hiss(3200, 1400, 90, 0.5, 0, 3); break;
      case 'counter': this.tone('triangle', 1250, 1180, 480, 0.3); this.tone('triangle', 1890, 1800, 360, 0.18); this.hiss(4200, 1800, 120, 0.6, 0, 3); break;
      case 'dodge': this.hiss(420 * v, 1100 * v, 170, 0.35); break;
      case 'cast': this.tone('sine', 300, 760, 210, 0.2); this.hiss(700, 2100, 220, 0.2); break;
      case 'impact': this.hiss(1300 * v, 180, 200, 0.7); this.tone('sine', 150, 48, 190, 0.5); break;
      case 'death': this.tone('sawtooth', 210 * v, 52, 320, 0.2); this.hiss(500, 140, 260, 0.5, 60); break;
      case 'alert': this.tone('square', 330 * v, 520 * v, 90, 0.07); break;
      case 'bow': this.tone('triangle', 420 * v, 150, 70, 0.22); this.hiss(1800 * v, 3600, 110, 0.3, 10, 1.4); break;
      case 'ice': [1900, 2500, 3100].forEach((f, i) => this.tone('triangle', f * v, f * 0.8, 170, 0.1, i * 28)); this.hiss(5200, 1600, 220, 0.4, 0, 2); break;
      case 'thunder': this.hiss(3800 * v, 260, 190, 0.75); this.tone('sawtooth', 140 * v, 42, 170, 0.18); break;
      case 'blink': this.tone('sine', 420, 1500, 160, 0.2); this.tone('sine', 1500, 600, 200, 0.12, 120); this.hiss(900, 3200, 220, 0.2); break;
      case 'meteor': this.tone('sine', 110, 26, 760, 0.95); this.hiss(900, 70, 820, 1); this.hiss(2600, 300, 240, 0.7); break;
      case 'coin': this.tone('square', 988 * v, 988 * v, 60, 0.05); this.tone('square', 1319 * v, 1319 * v, 170, 0.06, 55); break;
      case 'pickup': this.tone('triangle', 520 * v, 780 * v, 110, 0.22); this.hiss(1400, 2600, 80, 0.2); break;
      case 'potion': [300, 380, 470].forEach((f, i) => this.tone('sine', f, f * 1.5, 90, 0.22, i * 85)); break;
      case 'thud': this.tone('triangle', 200 * v, 110, 80, 0.4); break;
      case 'denied': this.tone('square', 150, 120, 80, 0.08); break;
      case 'levelUp': [523, 659, 784, 1047].forEach((f, i) => this.tone('triangle', f, f, 380, 0.22, i * 90)); break;
    }
  }

  /** Peça rara tocando o chão: sinos, mais altos e mais numerosos quanto melhor ela for. */
  treasure(rarity: RarityId): void {
    const notes = CHIME[rarity];
    if (!notes.length || !this.wake()) return;
    const grand = rarity === 'legendary', gain = grand ? 0.2 : 0.16;
    notes.forEach((f, i) => { const at = i * (grand ? 105 : 75), long = 420 + i * (grand ? 260 : 130); this.tone('sine', f, f, long, gain, at); this.tone('sine', f * 2.76, f * 2.74, long * 0.4, gain * 0.28, at); });
    if (rarity === 'epic' || grand) { this.tone('sine', 98, 46, grand ? 900 : 480, grand ? 0.6 : 0.4); this.hiss(1800, 6400, grand ? 900 : 480, 0.09, 60, 2); }
  }

  destroy(): void { void this.ctx?.close(); this.ctx = null; }
}
