import { z } from 'zod';
import { ITEM_KINDS, RARITIES, WEAPON_IDS } from '../shared/types';

const ms = z.number().min(0).max(5000);

const impact = {
  /** Multiplica o poder do atacante. */
  damage: z.number().positive().max(10),
  knockback: z.number().min(0).max(900),
  staggerMs: ms,
  /** Pausa curta do atacante e do alvo; é o que dá peso ao golpe. */
  hitstopMs: z.number().min(0).max(160),
  /** Fração da defesa ignorada. */
  ignoreDefense: z.number().min(0).max(1).optional(),
  /** Atordoa por este tempo, mesmo quem está imune a tropeços. */
  stunMs: ms.optional(),
  /** Lentidão: fração da velocidade que sobra. */
  slow: z.object({ scale: z.number().min(0.1).max(1), ms }).optional(),
  /** Queimadura: `damage` é o multiplicador total, dividido ao longo do tempo. */
  burn: z.object({ damage: z.number().positive().max(5), ms }).optional(),
  /** Acerto crítico garantido. */
  sureCrit: z.boolean().optional(),
  /** Dano extra quanto menos vida o alvo tem: 1 = o dobro no fim. */
  execute: z.number().min(0).max(3).optional(),
};

export const effectSchema = z.discriminatedUnion('kind', [
  z.object({ kind: z.literal('arc'), range: z.number().positive(), angleDeg: z.number().positive().max(360), ...impact }),
  z.object({ kind: z.literal('line'), length: z.number().positive(), width: z.number().positive(), ...impact }),
  z.object({
    kind: z.literal('projectile'), visual: z.string(), speed: z.number().positive(), radius: z.number().positive(),
    range: z.number().positive(), pierce: z.number().int().min(0),
    /** Quantos saem juntos e o leque que ocupam. */
    count: z.number().int().min(1).max(12).optional(), spreadDeg: z.number().min(0).max(180).optional(),
    /** Curva em direção ao alvo, em graus por segundo. */
    homing: z.number().min(0).max(1080).optional(),
    /** Ao acertar, salta para outro inimigo próximo, até este número de vezes. */
    bounces: z.number().int().min(0).max(8).optional(),
    /** Raio da explosão no fim do trajeto; atinge todos ali. */
    blast: z.number().positive().max(300).optional(),
    ...impact,
  }),
  /** Área no chão. Espera `delayMs`, depois atinge `ticks` vezes, a cada `everyMs`. */
  z.object({
    kind: z.literal('area'), visual: z.string(), at: z.enum(['self', 'target']), reach: z.number().min(0), radius: z.number().positive().max(400),
    delayMs: ms, ticks: z.number().int().min(1).max(30), everyMs: ms,
    /** Armadilha: fica até este tempo no chão e só dispara quando alguém pisa. */
    trapMs: z.number().min(0).max(30000).optional(),
    /** A área acompanha o alvo. */
    follows: z.boolean().optional(),
    /** Quantas áreas abrem juntas, e até onde se espalham em volta do ponto. A primeira cai no ponto. */
    count: z.number().int().min(1).max(12).optional(), scatter: z.number().min(0).max(500).optional(),
    ...impact,
  }),
  /** Escudo que absorve dano: fração da vida máxima. */
  /** Chama aliados em volta. Eles não dão recompensa e somem com quem chamou. */
  z.object({ kind: z.literal('summon'), enemy: z.string(), count: z.number().int().min(1).max(6), max: z.number().int().min(1).max(8), ...impact }),
  z.object({ kind: z.literal('shield'), visual: z.string(), amount: z.number().positive().max(1), ms: z.number().positive().max(20000), ...impact }),
]);

export const actionSchema = z.object({
  id: z.string(),
  name: z.string(),
  description: z.string(),
  icon: z.string(),
  clip: z.enum(['attack1', 'attack2', 'thrust', 'cast', 'shoot', 'staff1', 'staff2']),
  windupMs: ms, activeMs: ms, recoveryMs: ms,
  /** Fração da velocidade de movimento mantida durante a ação. */
  moveScale: z.number().min(0).max(1),
  /** Avanço (unidades) distribuído na fase ativa. */
  lunge: z.number().min(-300).max(720),
  /** Golpes da mesma ação: a fase ativa se repete, e o corpo alterna os cortes. */
  strikes: z.number().int().min(1).max(10).optional(),
  /** Desenha no chão, durante a preparação, onde o golpe vai cair. Obrigatório nos golpes perigosos. */
  telegraph: z.boolean().optional(),
  /** Investida: se bater numa parede, quem investiu fica atordoado por este tempo. */
  crashMs: ms.optional(),
  /** O corpo gira durante a fase ativa. */
  spin: z.boolean().optional(),
  /** Invulnerável na fase ativa. */
  evades: z.boolean().optional(),
  /** Teletransporta na direção das teclas (ou para longe do alvo) ao entrar na fase ativa. */
  blink: z.number().positive().max(400).optional(),
  /** Só funciona logo depois de bloquear um golpe. */
  needsBlock: z.boolean().optional(),
  /** Efeito visual próprio da habilidade; sem ele, usa o padrão do tipo de golpe. */
  fx: z.string().optional(),
  /** Fases que a esquiva e o bloqueio podem cancelar. A fase ativa nunca é cancelável. */
  cancelWindup: z.boolean(), cancelRecovery: z.boolean(),
  /** Tempo de recuperação após o qual o próximo golpe da sequência já pode sair. */
  chainAfterMs: ms.optional(),
  manaCost: z.number().min(0), cooldownMs: z.number().min(0),
  effect: effectSchema,
});

/** Uma linha da tabela de saque. Cada linha é sorteada à parte. */
export const lootSchema = z.object({
  id: z.string(),
  chance: z.number().positive().max(1),
  min: z.number().int().min(1).default(1), max: z.number().int().min(1).default(1),
  /** Só cai de inimigos nesta faixa de nível. */
  minLevel: z.number().int().min(1).optional(), maxLevel: z.number().int().max(100).optional(),
  drop: z.discriminatedUnion('kind', [
    /** A quantidade é multiplicada pelo nível do inimigo. */
    z.object({ kind: z.literal('coins') }),
    /** Poção ou material, pelo identificador em `items/stacks`. */
    z.object({ kind: z.literal('stack'), item: z.string() }),
    /** Equipamento gerado: o que este inimigo costuma carregar, com pesos. */
    z.object({
      kind: z.literal('gear'), pool: z.partialRecord(z.enum(ITEM_KINDS), z.number().positive()),
      /** Raridade mínima garantida. */
      rarity: z.enum(RARITIES).optional(),
    }),
  ]),
}).refine((l) => l.max >= l.min, 'máximo menor que o mínimo');

/** Um golpe do inimigo e quando ele pode usá-lo. */
export const attackSchema = z.object({
  action: actionSchema,
  /** Só começa com o alvo entre estas distâncias. */
  minRange: z.number().min(0).default(0), range: z.number().positive(),
  weight: z.number().positive().default(1),
  /** Descanso próprio deste golpe, além do intervalo geral. */
  cooldownMs: z.number().min(0).max(60000).default(0),
  /** Só a partir desta fase do chefe (0 = desde o começo). */
  phase: z.number().int().min(0).default(0),
});

export const enemySchema = z.object({
  id: z.string(), name: z.string(), sprite: z.string(),
  /** Missões que pedem a família aceitam qualquer um dela. */
  family: z.string(),
  rank: z.enum(['normal', 'elite', 'boss']),
  /** Comum; agressivo persegue mais longe; à distância recua e atira; defensivo se protege de frente. */
  behavior: z.enum(['common', 'aggressive', 'ranged', 'defensive']),
  level: z.number().int().min(1).max(100),
  hp: z.number().positive(), power: z.number().positive(), defense: z.number().min(0),
  radius: z.number().positive(),
  walkSpeed: z.number().positive(), runSpeed: z.number().positive(),
  detectRange: z.number().positive(), leashRange: z.number().positive(),
  attackIntervalMs: ms,
  /** Depois de ser interrompido, o tempo em que golpes leves não interrompem de novo. */
  staggerImmunityMs: ms,
  xp: z.number().min(0),
  loot: z.array(lootSchema),
  attacks: z.array(attackSchema).min(1),
  /** Fração do dano ignorada: físico (espada e arco) e mágico (cajado). Negativo = fraqueza. */
  resist: z.object({ physical: z.number().min(-1).max(0.8), magic: z.number().min(-1).max(0.8) }),
  /** À distância: tenta ficar pelo menos a este tanto do jogador. */
  keepDistance: z.number().positive().optional(),
  /** Defensivo: reduz o dano que vem de frente enquanto não ataca. */
  guard: z.object({ arcDeg: z.number().positive().max(360), reduction: z.number().min(0).max(1) }).optional(),
  /** Fração do controle sofrido (atordoar, lentidão, empurrão). Abaixo de 1, golpes leves não interrompem. */
  poise: z.number().min(0).max(1).default(1),
  /** Aparência sobre o mesmo desenho: tamanho e tom. */
  look: z.object({ scale: z.number().min(0.5).max(3), tint: z.number().int().min(0).max(0xffffff).optional() }).optional(),
  /** Fases do chefe, em ordem. Ao cruzar `below` da vida, abre com o golpe `opening`. */
  phases: z.array(z.object({ below: z.number().min(0).max(1), say: z.string(), pace: z.number().min(0.5).max(2), opening: z.string().optional() })).optional(),
});

export const playerSchema = z.object({
  baseHp: z.number().positive(), hpPerLevel: z.number().min(0),
  /** Cura fora de combate: fração da vida por segundo, após um tempo sem sofrer dano. */
  restDelayMs: ms, restHealPerSec: z.number().min(0).max(1),
  baseMana: z.number().positive(), manaRegenPerSec: z.number().min(0), manaOnHit: z.number().min(0),
  /** Poder de uma arma comum de nível 1, e ganho por nível do personagem (fração). */
  basePower: z.number().positive(), powerPerLevel: z.number().min(0).max(0.1),
  defense: z.number().min(0), critChance: z.number().min(0).max(0.5), critMultiplier: z.number().min(1).max(3),
  damageVariance: z.number().min(0).max(0.3),
  radius: z.number().positive(),
  runSpeed: z.number().positive(), acceleration: z.number().positive(),
  blockMoveScale: z.number().min(0).max(1),
  inputBufferMs: ms,
  /** Depois de bloquear, por quanto tempo valem as habilidades de resposta. */
  afterBlockMs: ms,
  hitStaggerMs: ms, hitGraceMs: ms,
  dodge: z.object({ durationMs: ms, distance: z.number().positive(), invulnerableFromMs: ms, invulnerableToMs: ms, cooldownMs: ms }),
  block: z.object({
    reduction: z.number().min(0).max(1), arcDeg: z.number().min(0).max(360),
    counterWindowMs: ms, counterRearmMs: ms, counterStunMs: ms, counterBuffMs: ms, counterDamage: z.number().min(1),
  }),
});

export const weaponSchema = z.object({
  id: z.enum(WEAPON_IDS), name: z.string(), title: z.string(), icon: z.string(),
  basicCombo: z.array(actionSchema).min(1),
  /** Exatamente dez, com o nível de proficiência que libera cada uma. */
  skills: z.array(z.object({ unlock: z.number().int().min(1), action: actionSchema })).length(10),
});

export type WeaponDef = z.infer<typeof weaponSchema>;
export type EffectDef = z.infer<typeof effectSchema>;
export type ActionDef = z.infer<typeof actionSchema>;
export type EnemyAttack = z.infer<typeof attackSchema>;
export type EnemyDef = z.infer<typeof enemySchema>;
export type LootDef = z.infer<typeof lootSchema>;
export type PlayerDef = z.infer<typeof playerSchema>;
