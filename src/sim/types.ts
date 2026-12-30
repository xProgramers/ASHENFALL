import type { ClipId, Vec2 } from '../shared/types';
import type { ActionDef } from '../data/schema';

export type ActorState = 'idle' | 'moving' | 'attacking' | 'casting' | 'dodging' | 'blocking' | 'hit' | 'dead';
export type ActionPhase = 'windup' | 'active' | 'recovery';

export interface PlayerCommand {
  /** Direção desejada; é normalizada pela simulação. */
  move: Vec2;
  /** Ponto do mundo sob o cursor. */
  aim: Vec2;
  /** Botões segurados. */
  attack: boolean; block: boolean;
  /** Verdadeiros só no passo em que a tecla desceu. */
  attackPressed: boolean; dodgePressed: boolean; targetPressed: boolean;
  skillPressed: 0 | 1 | 2 | 3 | null;
}

export const NO_COMMAND: PlayerCommand = {
  move: { x: 0, y: 0 }, aim: { x: 0, y: 0 }, attack: false, block: false,
  attackPressed: false, dodgePressed: false, targetPressed: false, skillPressed: null,
};

export interface RunningAction { def: ActionDef; phase: ActionPhase; phaseMs: number; angle: number; hitIds: Set<number>; fired: boolean }

export interface Actor {
  id: number;
  kind: 'player' | 'enemy';
  sprite: string;
  name: string;
  level: number;
  pos: Vec2; prev: Vec2;
  /** Velocidade de deslocamento próprio e de empurrão, em unidades/s. */
  vel: Vec2; knock: Vec2;
  radius: number;
  /** Ângulo de tela, em radianos. */
  facing: number;
  state: ActorState;
  stateMs: number;
  /** Duração do estado quando é fixa (hit, dodging). */
  stateDurationMs: number;
  action: RunningAction | null;
  hp: number; maxHp: number; power: number; defense: number;
  invulnerableMs: number;
  hitstopMs: number;
  stunned: boolean;
  running: boolean;
}

export interface Projectile {
  id: number; ownerId: number; visual: string;
  pos: Vec2; prev: Vec2; vel: Vec2; radius: number; travelled: number;
  def: ActionDef; hitIds: Set<number>;
}

export type SimEvent =
  | { type: 'actionStart'; actorId: number; actionId: string; clip: ClipId }
  | { type: 'actionActive'; actorId: number; actionId: string; angle: number }
  | { type: 'hit'; sourceId: number; targetId: number; amount: number; crit: boolean; blocked: boolean; countered: boolean; angle: number; pos: Vec2; hitstopMs: number; actionId: string }
  | { type: 'propHit'; pos: Vec2; angle: number }
  | { type: 'counter'; actorId: number; sourceId: number; pos: Vec2; angle: number }
  | { type: 'evade'; actorId: number; pos: Vec2 }
  | { type: 'dodge'; actorId: number; angle: number }
  | { type: 'blockStart'; actorId: number }
  | { type: 'projectileSpawn'; id: number; visual: string; pos: Vec2; angle: number }
  | { type: 'projectileEnd'; id: number; visual: string; pos: Vec2; angle: number; reason: 'hit' | 'wall' | 'range' | 'cleared' }
  | { type: 'death'; actorId: number; pos: Vec2; angle: number }
  | { type: 'spawn'; actorId: number }
  | { type: 'despawn'; actorId: number }
  | { type: 'alert'; actorId: number }
  | { type: 'xp'; amount: number }
  | { type: 'levelUp'; level: number }
  | { type: 'denied'; reason: 'mana' | 'cooldown' | 'locked'; slot: number }
  | { type: 'respawn'; actorId: number };
