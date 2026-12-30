import type { CharacterManifest, ClipId, ClipMeta, Dir8 } from '../../shared/types';
import type { Actor } from '../../sim/types';
import { clamp } from '../../shared/math';

export interface FrameChoice { clip: ClipId; index: number }

const MIRROR: Partial<Record<Dir8, string>> = { SW: 'SE', W: 'E', NW: 'NE' };

export function frameName(c: FrameChoice, dir: Dir8): { name: string; flip: boolean } {
  const src = MIRROR[dir];
  return { name: `${c.clip}/${src ?? dir}/${String(c.index).padStart(2, '0')}`, flip: src !== undefined };
}

const within = (from: number, to: number, t: number) => from + Math.min(to - from - 1, Math.floor(clamp(t, 0, 1) * (to - from)));

/** Estado da simulação → quadro. A animação se ajusta à duração dos dados, nunca o contrário. */
export function chooseFrame(a: Actor, m: CharacterManifest, clocks: { idleMs: number; travelled: number }): FrameChoice {
  const has = (id: ClipId): ClipMeta | undefined => m.clips[id];
  const pick = (id: ClipId, index: (c: ClipMeta) => number): FrameChoice => {
    const c = has(id);
    return c ? { clip: id, index: clamp(index(c), 0, c.frames - 1) } : { clip: 'idle', index: 0 };
  };
  const act = a.action;
  if (act) {
    // Sequência de golpes de espada: vai e volta.
    const swing: ClipId = act.strike % 2 === 0 ? act.def.clip : act.def.clip === 'attack1' ? 'attack2' : act.def.clip === 'attack2' ? 'attack1' : act.def.clip;
    return pick(swing, (c) => {
      const on = c.activeFrame ?? Math.floor(c.frames * 0.4), off = c.recoveryFrame ?? Math.floor(c.frames * 0.65);
      if (act.phase === 'windup') return within(0, on, act.phaseMs / act.def.windupMs);
      if (act.phase === 'active') return within(on, off, act.phaseMs / act.def.activeMs);
      return within(off, c.frames, act.phaseMs / act.def.recoveryMs);
    });
  }
  switch (a.state) {
    case 'dead': return pick('death', (c) => Math.floor((a.stateMs / 1000) * c.fps));
    case 'dodging': return pick('dodge', (c) => within(0, c.frames, a.stateMs / a.stateDurationMs));
    // Atordoado: segura a pose de dor em vez de esticá-la em câmera lenta.
    case 'hit': return pick('hit', (c) => (a.stunned ? Math.min(Math.floor(a.stateMs / 60), Math.floor(c.frames / 2)) : within(0, c.frames, a.stateMs / a.stateDurationMs)));
    case 'blocking': return pick('block', (c) => {
      const i = Math.floor((a.stateMs / 1000) * c.fps);
      return c.loop ? i % c.frames : i;
    });
    case 'moving': return pick(a.running && has('run') ? 'run' : 'walk', (c) => Math.floor((clocks.travelled / (c.strideLength ?? 120)) * c.frames) % c.frames);
    default: return pick('idle', (c) => Math.floor((clocks.idleMs / 1000) * c.fps) % c.frames);
  }
}
