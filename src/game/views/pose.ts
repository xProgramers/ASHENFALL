import type { CharacterManifest, ClipId } from '../../shared/types';
import type { Actor } from '../../sim/types';
import { angleDiff, angleToDir, clamp } from '../../shared/math';
import { chooseFrame, frameName } from './frame';

export interface Part { name: string; flip: boolean }
/** `shift`: quanto o tronco se desloca, em px do quadro, para encaixar no quadril das pernas. */
export interface Pose { body: Part; legs: Part | null; shift: { x: number; y: number } }

/** Acima disto, correr de frente para as pernas daria um nó na cintura: elas correm ao contrário. */
const BACKPEDAL = (125 * Math.PI) / 180;
/** Tronco inclinado de corrida só quando se corre para onde se olha. */
const ASIDE = (50 * Math.PI) / 180;
/** Abaixo desta velocidade (unidades/s) os pés ficam plantados no golpe. */
const STEPPING = 60;

/** Junta tronco e pernas. O tronco segue o olhar e o golpe; as pernas, o deslocamento. */
export function choosePose(a: Actor, m: CharacterManifest, clocks: { idleMs: number; travelled: number }): Pose {
  let top = chooseFrame(a, m, clocks);
  const look = angleToDir(a.facing), still = { x: 0, y: 0 };
  if (!m.legs || m.whole?.includes(top.clip)) return { body: frameName(top, look), legs: null, shift: still };
  const run = m.clips.run, going = Math.hypot(a.vel.x, a.vel.y) > STEPPING && (a.state === 'moving' || a.state === 'blocking' || (a.action !== null && a.running));
  if (!going || !run) return { body: frameName(top, look), legs: frameName(top, look), shift: still };

  const heading = Math.atan2(a.vel.y, a.vel.x), off = Math.abs(angleDiff(a.facing, heading)), back = off > BACKPEDAL;
  const turn = clocks.travelled / (run.strideLength ?? 120), phase = back ? 1 - (turn % 1) : turn % 1;
  const at = (clip: ClipId) => { const n = m.clips[clip]?.frames ?? 1; return { clip, index: clamp(Math.floor(phase * n), 0, n - 1) }; };
  const low = at(a.state === 'blocking' && m.clips.walk ? 'walk' : 'run');
  if (a.state === 'moving') top = off > ASIDE && m.clips.walk ? at('walk') : low;
  const body = frameName(top, look), legs = frameName(low, angleToDir(back ? heading + Math.PI : heading));
  return { body, legs, shift: hipShift(m, body, legs) };
}

function hipShift(m: CharacterManifest, body: Part, legs: Part): { x: number; y: number } {
  const hip = (p: Part) => {
    const i = p.name.lastIndexOf('/'), h = m.hips?.[p.name.slice(0, i)]?.[Number(p.name.slice(i + 1))];
    return h ? { x: p.flip ? m.frameSize - h[0] : h[0], y: h[1] } : null;
  };
  const b = hip(body), l = hip(legs);
  return b && l ? { x: l.x - b.x, y: l.y - b.y } : { x: 0, y: 0 };
}
