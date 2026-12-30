import type { Actor, ActorState } from '../types';

/** Quem pode suceder quem. Morte só sai por renascimento, que recria o estado. */
const NEXT: Record<ActorState, readonly ActorState[]> = {
  idle: ['moving', 'attacking', 'casting', 'dodging', 'blocking', 'hit', 'dead'],
  moving: ['idle', 'attacking', 'casting', 'dodging', 'blocking', 'hit', 'dead'],
  attacking: ['idle', 'moving', 'attacking', 'casting', 'dodging', 'blocking', 'hit', 'dead'],
  casting: ['idle', 'moving', 'attacking', 'casting', 'dodging', 'blocking', 'hit', 'dead'],
  dodging: ['idle', 'moving', 'dead'],
  blocking: ['idle', 'moving', 'attacking', 'casting', 'dodging', 'hit', 'dead'],
  hit: ['idle', 'moving', 'hit', 'dead'],
  dead: [],
};

export function setState(a: Actor, next: ActorState, durationMs = 0): boolean {
  if (a.state === next && next !== 'hit' && next !== 'attacking' && next !== 'casting') return true;
  if (!NEXT[a.state].includes(next)) return false;
  a.state = next;
  a.stateMs = 0;
  a.stateDurationMs = durationMs;
  if (next !== 'attacking' && next !== 'casting') a.action = null;
  if (next !== 'hit') a.stunned = false;
  return true;
}

/** A esquiva e o bloqueio podem interromper a ação atual? */
export function canCancel(a: Actor): boolean {
  if (a.state === 'idle' || a.state === 'moving' || a.state === 'blocking') return true;
  if (!a.action) return false;
  if (a.action.phase === 'windup') return a.action.def.cancelWindup;
  return a.action.phase === 'recovery' && a.action.def.cancelRecovery;
}
