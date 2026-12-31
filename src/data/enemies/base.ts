import type { ActionDef, EffectDef } from '../schema';

type Strike = Pick<ActionDef, 'id' | 'name' | 'clip' | 'windupMs' | 'activeMs' | 'recoveryMs' | 'effect'> & Partial<ActionDef>;

/** Golpe de inimigo: sempre anunciado pela preparação, sem custo e sem cancelamento. */
export const strike = (s: Strike): ActionDef => ({
  description: '', icon: 'sword', moveScale: 0, lunge: 0, cancelWindup: false, cancelRecovery: false, manaCost: 0, cooldownMs: 0, ...s,
});

type Impact = { damage: number; knockback?: number; staggerMs?: number; hitstopMs?: number };
/** Preenche o impacto comum dos golpes de inimigo. */
export const impact = ({ damage, knockback = 220, staggerMs = 260, hitstopMs = 50 }: Impact) => ({ damage, knockback, staggerMs, hitstopMs });

/** Chamado: não fere, só traz aliados. */
export const summon = (enemy: string, count: number, max: number): EffectDef => ({ kind: 'summon', enemy, count, max, ...impact({ damage: 1, knockback: 0, staggerMs: 0, hitstopMs: 0 }) });
