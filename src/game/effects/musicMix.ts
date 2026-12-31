/** Quem manda na música agora: nada, uma luta comum ou um chefe. */
export type Fight = 'none' | 'combat' | 'boss';
export type Track = 'ambiente' | 'combate' | 'chefe';
export const TRACKS: readonly Track[] = ['ambiente', 'combate', 'chefe'];

const TRACK: Record<Fight, Track> = { none: 'ambiente', combat: 'combate', boss: 'chefe' };
/** Tempo sem inimigos até a luta contar como vencida. Evita que a música vá e volte entre um grupo e outro. */
const HOLD_MS: Record<Fight, number> = { none: 0, combat: 4000, boss: 1200 };
/** A luta entra depressa; a volta ao ambiente é um fade longo. */
const FADE = { attackIn: 600, attackOut: 700, calmIn: 3500, calmOut: 2800 } as const;

/** Decide o volume de cada faixa, de 0 a 1. Não toca nada: só faz a conta. */
export class MusicMix {
  readonly levels: Record<Track, number> = { ambiente: 0, combate: 0, chefe: 0 };
  private mood: Fight = 'none';
  private quietMs = 0;

  get playing(): Track { return TRACK[this.mood]; }

  update(dt: number, fight: Fight): void {
    if (fight === this.mood) this.quietMs = 0;
    else if (fight === 'boss' || (fight === 'combat' && this.mood === 'none')) { this.mood = fight; this.quietMs = 0; }
    else if ((this.quietMs += dt) >= HOLD_MS[this.mood]) { this.mood = fight; this.quietMs = 0; }

    const now = this.playing, calm = this.mood === 'none';
    for (const t of TRACKS) if (t !== now) this.levels[t] = Math.max(0, this.levels[t] - dt / (calm ? FADE.calmOut : FADE.attackOut));
    // O ambiente espera a música da luta quase sumir, para as duas não brigarem.
    if (!calm || Math.max(this.levels.combate, this.levels.chefe) < 0.35) this.levels[now] = Math.min(1, this.levels[now] + dt / (calm ? FADE.calmIn : FADE.attackIn));
  }
}
