import type { ClipId, RarityId, Vec2, WeaponId } from '../shared/types';
import type { ActionDef } from '../data/schema';
import type { PotionId } from '../data/items/bases';
import type { Item } from './items/item';

export type ActorState = 'idle' | 'moving' | 'attacking' | 'casting' | 'dodging' | 'blocking' | 'hit' | 'dead';
export type ActionPhase = 'windup' | 'active' | 'recovery';

export interface PlayerCommand {
  /** Direção desejada; é normalizada pela simulação. */
  move: Vec2;
  /** Ponto do mundo sob o cursor. */
  aim: Vec2;
  /** Botões segurados. */
  attack: boolean; block: boolean;
  /** Corrida ligada, ou a esquiva segurada. */
  sprint: boolean;
  /** Verdadeiros só no passo em que a tecla desceu. */
  attackPressed: boolean; dodgePressed: boolean; targetPressed: boolean;
  skillPressed: 0 | 1 | 2 | 3 | null;
  /** Tecla 1, 2 ou 3. */
  weaponPressed: 0 | 1 | 2 | null;
  potionPressed: PotionId | null;
}

export const NO_COMMAND: PlayerCommand = {
  move: { x: 0, y: 0 }, aim: { x: 0, y: 0 }, attack: false, block: false, sprint: false,
  attackPressed: false, dodgePressed: false, targetPressed: false, skillPressed: null, weaponPressed: null, potionPressed: null,
};

export interface RunningAction { def: ActionDef; phase: ActionPhase; phaseMs: number; angle: number; hitIds: Set<number>; fired: boolean; /** Qual golpe da sequência, a partir de 0. */ strike: number }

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
  /** Correndo de verdade, mais rápido que o passo normal; só o jogador. */
  sprinting?: boolean;
  slow: { scale: number; leftMs: number; /** Habilidade que causou, para o desenho. */ by: string } | null;
  /** Feridas abertas; cada uma dói por conta própria. */
  bleed: { wounds: { perTick: number; ticksLeft: number }[]; nextMs: number; weapon: WeaponId | null } | null;
  /** Causa menos dano; sofre mais dano. */
  weak: { damage: number; leftMs: number } | null;
  exposed: { damage: number; leftMs: number } | null;
  burn: { perTick: number; ticksLeft: number; nextMs: number; weapon: WeaponId | null } | null;
  /** Doses de veneno; cada uma corre por conta própria. */
  poison: { doses: { perTick: number; ticksLeft: number }[]; nextMs: number; weapon: WeaponId | null } | null;
}

export interface Projectile {
  id: number; ownerId: number; visual: string;
  pos: Vec2; prev: Vec2; vel: Vec2; radius: number; travelled: number;
  def: ActionDef; hitIds: Set<number>;
  /** Alvo da curva, e saltos que ainda restam. */
  targetId: number | null; bouncesLeft: number;
  ricochetsLeft: number; rehitMs: number;
  /** Voltando para a mão. */
  back: boolean;
}

/** Efeito preso ao chão: círculo de chamas, chuva, armadilha, meteoro. */
export interface Area {
  id: number; ownerId: number; def: ActionDef; visual: string;
  pos: Vec2; radius: number;
  ageMs: number; ticksDone: number; nextMs: number;
  /** Só na armadilha: esperando alguém pisar. */
  waiting: boolean;
  targetId: number | null;
  /** Já atingidos, quando várias áreas valem por um só golpe. */
  hit?: Set<number>;
}

/** Algo no chão, esperando ser pego. */
export type DropContent = { kind: 'coins'; amount: number } | { kind: 'stack'; id: string; amount: number } | { kind: 'item'; item: Item };
export interface Drop { id: number; /** De onde caiu. */ from: Vec2; pos: Vec2; prev: Vec2; ageMs: number; content: DropContent; /** Já avisou que a mochila está cheia; só tenta de novo quando o jogador se afasta. */ refused: boolean }

export type BiteKind = 'bleed' | 'rend' | 'thorns' | 'shock';

export type SimEvent =
  | { type: 'actionStart'; actorId: number; actionId: string; clip: ClipId }
  | { type: 'actionActive'; actorId: number; actionId: string; angle: number; strike: number }
  | { type: 'hit'; sourceId: number; targetId: number; amount: number; crit: boolean; blocked: boolean; countered: boolean; absorbed: boolean; angle: number; pos: Vec2; hitstopMs: number; actionId: string }
  | { type: 'propHit'; pos: Vec2; angle: number }
  | { type: 'counter'; actorId: number; sourceId: number; pos: Vec2; angle: number }
  /** `perfect`: rendeu o prêmio da esquiva na hora certa. */
  | { type: 'evade'; actorId: number; pos: Vec2; perfect: boolean }
  /** Caiu o último de um grupo, ou um chefe. */
  | { type: 'finish'; boss: boolean }
  | { type: 'dodge'; actorId: number; angle: number }
  | { type: 'blockStart'; actorId: number }
  | { type: 'projectileSpawn'; id: number; visual: string; pos: Vec2; angle: number }
  | { type: 'projectileEnd'; id: number; visual: string; pos: Vec2; angle: number; reason: 'hit' | 'wall' | 'range' | 'cleared' }
  | { type: 'blast'; visual: string; pos: Vec2; radius: number }
  | { type: 'bounce'; id: number; from: Vec2; to: Vec2 }
  | { type: 'areaStart'; area: Area }
  | { type: 'areaTick'; id: number; visual: string; pos: Vec2; first: boolean }
  | { type: 'areaEnd'; id: number }
  | { type: 'burn' | 'poison'; targetId: number; amount: number; pos: Vec2 }
  /** Sangue, espinhos, faísca: dano que não vem de um golpe. */
  | { type: 'bite'; kind: BiteKind; targetId: number; amount: number; pos: Vec2 }
  | { type: 'beam'; visual: string; from: Vec2; to: Vec2 }
  | { type: 'buff'; id: string; on: boolean }
  | { type: 'ascend'; ascension: number }
  | { type: 'blink'; actorId: number; from: Vec2; to: Vec2 }
  /** Viagem entre marcos do mesmo mapa. */
  | { type: 'warp'; from: Vec2; to: Vec2 }
  /** Chegou ao destino que seguia. */
  | { type: 'arrived'; name: string }
  | { type: 'shield'; on: boolean }
  | { type: 'weapon'; weapon: WeaponId }
  | { type: 'proficiency'; weapon: WeaponId; level: number; unlocked: string[] }
  | { type: 'death'; actorId: number; pos: Vec2; angle: number }
  | { type: 'spawn'; actorId: number }
  | { type: 'despawn'; actorId: number }
  | { type: 'alert'; actorId: number }
  | { type: 'xp'; amount: number }
  | { type: 'levelUp'; level: number }
  | { type: 'denied'; reason: 'mana' | 'cooldown' | 'locked' | 'block'; slot: number }
  | { type: 'drop'; id: number }
  | { type: 'dropEnd'; id: number; taken: boolean }
  | { type: 'pickup'; content: DropContent; pos: Vec2 }
  | { type: 'bagFull' }
  | { type: 'potion'; id: PotionId }
  | { type: 'potionDenied'; id: PotionId; reason: 'empty' | 'cooldown' | 'full' }
  | { type: 'saved'; pos: Vec2 }
  /** O chefe mudou de fase. */
  | { type: 'phase'; actorId: number; phase: number; say: string }
  | { type: 'summon'; actorId: number; pos: Vec2 }
  /** A investida terminou na parede. */
  | { type: 'crash'; actorId: number; pos: Vec2 }
  | { type: 'place'; id: string; name: string; first: boolean }
  | { type: 'portal'; to: string; door: string }
  | { type: 'quest'; id: string; change: 'accepted' | 'progress' | 'ready' | 'done' }
  | { type: 'chest'; id: string; rarity: RarityId; pos: Vec2 }
  | { type: 'barrel'; id: string; pos: Vec2 }
  /** Missões de outra forma. `hold`: começou a defesa; `held` e `lost`: como ela acabou; `dropped`: a carga ficou para trás. */
  | { type: 'errand'; kind: 'use' | 'step' | 'hold' | 'wave' | 'held' | 'lost' | 'ambush' | 'dropped'; spot: string; pos: Vec2; n?: number; of?: number }
  | { type: 'respawn'; actorId: number };
