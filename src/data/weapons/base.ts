import type { ActionDef } from '../schema';
import { UNLOCKS } from '../balance/progression';

type Extra = Partial<ActionDef> & Pick<ActionDef, 'id' | 'name' | 'description' | 'icon' | 'clip' | 'windupMs' | 'activeMs' | 'recoveryMs' | 'effect'>;

/** Valores que a maioria das ações repete. */
export const action = (a: Extra): ActionDef => ({ moveScale: 0.8, lunge: 0, cancelWindup: true, cancelRecovery: true, manaCost: 0, cooldownMs: 0, ...a });

export const tree = (skills: ActionDef[]) => skills.map((a, i) => ({ unlock: UNLOCKS[i] ?? 1, action: a }));

/** Números de impacto por peso do golpe. */
export const light = { knockback: 160, staggerMs: 200, hitstopMs: 40 };
export const medium = { knockback: 260, staggerMs: 280, hitstopMs: 60 };
export const heavy = { knockback: 420, staggerMs: 480, hitstopMs: 100 };
