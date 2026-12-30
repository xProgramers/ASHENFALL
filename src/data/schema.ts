import { z } from 'zod';

const ms = z.number().min(0).max(5000);

const impact = {
  /** Multiplica o poder do atacante. */
  damage: z.number().positive().max(10),
  knockback: z.number().min(0).max(900),
  staggerMs: ms,
  /** Pausa curta do atacante e do alvo; é o que dá peso ao golpe. */
  hitstopMs: z.number().min(0).max(160),
};

export const effectSchema = z.discriminatedUnion('kind', [
  z.object({ kind: z.literal('arc'), range: z.number().positive(), angleDeg: z.number().positive().max(360), ...impact }),
  z.object({ kind: z.literal('line'), length: z.number().positive(), width: z.number().positive(), ...impact }),
  z.object({
    kind: z.literal('projectile'), visual: z.string(), speed: z.number().positive(), radius: z.number().positive(),
    range: z.number().positive(), pierce: z.number().int().min(0), ...impact,
  }),
]);

export const actionSchema = z.object({
  id: z.string(),
  name: z.string(),
  description: z.string(),
  icon: z.string(),
  clip: z.enum(['attack1', 'attack2', 'thrust', 'cast']),
  windupMs: ms, activeMs: ms, recoveryMs: ms,
  /** Fração da velocidade de movimento mantida durante a ação. */
  moveScale: z.number().min(0).max(1),
  /** Avanço (unidades) distribuído na fase ativa. */
  lunge: z.number().min(0).max(300),
  /** Fases que a esquiva e o bloqueio podem cancelar. A fase ativa nunca é cancelável. */
  cancelWindup: z.boolean(), cancelRecovery: z.boolean(),
  /** Tempo de recuperação após o qual o próximo golpe da sequência já pode sair. */
  chainAfterMs: ms.optional(),
  manaCost: z.number().min(0), cooldownMs: z.number().min(0),
  effect: effectSchema,
});

export const enemySchema = z.object({
  id: z.string(), name: z.string(), sprite: z.string(),
  level: z.number().int().min(1).max(100),
  hp: z.number().positive(), power: z.number().positive(), defense: z.number().min(0),
  radius: z.number().positive(),
  walkSpeed: z.number().positive(), runSpeed: z.number().positive(),
  detectRange: z.number().positive(), leashRange: z.number().positive(),
  attackRange: z.number().positive(), attackIntervalMs: ms,
  /** Depois de ser interrompido, o tempo em que golpes leves não interrompem de novo. */
  staggerImmunityMs: ms,
  xp: z.number().min(0),
  attack: actionSchema,
});

export const playerSchema = z.object({
  baseHp: z.number().positive(), hpPerLevel: z.number().min(0),
  /** Cura fora de combate: fração da vida por segundo, após um tempo sem sofrer dano. */
  restDelayMs: ms, restHealPerSec: z.number().min(0).max(1),
  baseMana: z.number().positive(), manaRegenPerSec: z.number().min(0), manaOnHit: z.number().min(0),
  basePower: z.number().positive(), powerPerLevel: z.number().min(0),
  defense: z.number().min(0), critChance: z.number().min(0).max(0.5), critMultiplier: z.number().min(1).max(3),
  damageVariance: z.number().min(0).max(0.3),
  radius: z.number().positive(),
  runSpeed: z.number().positive(), acceleration: z.number().positive(),
  blockMoveScale: z.number().min(0).max(1),
  inputBufferMs: ms,
  hitStaggerMs: ms, hitGraceMs: ms,
  dodge: z.object({ durationMs: ms, distance: z.number().positive(), invulnerableFromMs: ms, invulnerableToMs: ms, cooldownMs: ms }),
  block: z.object({
    reduction: z.number().min(0).max(1), arcDeg: z.number().min(0).max(360),
    counterWindowMs: ms, counterRearmMs: ms, counterStunMs: ms, counterBuffMs: ms, counterDamage: z.number().min(1),
  }),
});

export type EffectDef = z.infer<typeof effectSchema>;
export type ActionDef = z.infer<typeof actionSchema>;
export type EnemyDef = z.infer<typeof enemySchema>;
export type PlayerDef = z.infer<typeof playerSchema>;
