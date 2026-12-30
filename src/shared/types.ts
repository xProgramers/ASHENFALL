/** Contratos compartilhados. Unidade de mundo: 1 = 1 px de tela com zoom 1. 1 tile = 64 unidades. */
export const TILE = 64;

export interface Vec2 { x: number; y: number }

/** Direções em sentido horário a partir do sul (de frente para a câmera). */
export const DIRS = ['S', 'SW', 'W', 'NW', 'N', 'NE', 'E', 'SE'] as const;
export type Dir8 = (typeof DIRS)[number];

export type Gender = 'male' | 'female';
export type ClassId = 'warrior' | 'rogue' | 'archer' | 'mage';
export const WEAPON_IDS = ['sword', 'bow', 'staff'] as const;
export type WeaponId = (typeof WEAPON_IDS)[number];

/* ---------- Mapa ---------- */
/** `blocksSight`: falso no que é baixo (barril, cerca), por cima do qual se enxerga e se golpeia. Ausente = igual a `blocksProjectiles`. */
export type Obstacle =
  | { kind: 'circle'; x: number; y: number; r: number; blocksProjectiles: boolean; blocksSight?: boolean }
  | { kind: 'rect'; x: number; y: number; w: number; h: number; blocksProjectiles: boolean; blocksSight?: boolean };

export interface SpawnArea {
  id: string;
  enemyId: string;
  x: number; y: number; radius: number;
  maxAlive: number;
  respawnMs: number;
}

export interface MapDef {
  id: string;
  name: string;
  width: number; height: number;
  playerSpawn: Vec2;
  obstacles: Obstacle[];
  spawnAreas: SpawnArea[];
}

/* ---------- Animação: contrato entre arte e jogo ---------- */
export type ClipId =
  | 'idle' | 'walk' | 'run'
  | 'attack1' | 'attack2' | 'thrust' | 'cast'
  | 'shoot' | 'staff1' | 'staff2'
  | 'dodge' | 'block' | 'hit' | 'death';

/**
 * Cada clipe de ação informa onde começa a fase ativa e a recuperação, em índice de quadro.
 * O jogo estica cada trecho para caber na duração que vem dos dados de combate.
 */
export interface ClipMeta {
  frames: number;
  loop: boolean;
  /** Velocidade de reprodução dos clipes em laço e dos sem fases. */
  fps: number;
  activeFrame?: number;
  recoveryFrame?: number;
  /** Só walk/run: distância (unidades de mundo) percorrida num laço, para o pé não deslizar. */
  strideLength?: number;
}

/** public/assets/characters/<id>.json */
export interface CharacterManifest {
  id: string;
  /** Lado do quadro quadrado, em px. */
  frameSize: number;
  /** Ponto dos pés dentro do quadro, de 0 a 1. */
  anchor: Vec2;
  /** Direções presentes no atlas; SW, W e NW são SE, E e NE espelhadas. */
  dirs: ['S', 'SE', 'E', 'NE', 'N'];
  clips: Partial<Record<ClipId, ClipMeta>>;
  /** Atlas Phaser (JSON hash). Quadros: "<clip>/<dir>/<indice 2 dígitos>". */
  body: { image: string; atlas: string };
  /** Mesmos nomes e enquadramento de `body`, já recortados pela oclusão do corpo; cada arma só traz os clipes que usa. */
  weapons?: Partial<Record<WeaponId, { image: string; atlas: string }>>;
  /** Pernas em camada própria, desenhadas sob o corpo: correm para um lado enquanto o tronco golpeia para outro. */
  legs?: { image: string; atlas: string };
  /** Clipes em que as pernas já vêm no corpo (rolamento, morte). */
  whole?: ClipId[];
  /** Quadril no quadro, em px, por "<clip>/<dir>": encaixa o tronco de um clipe nas pernas de outro. */
  hips?: Record<string, [number, number][]>;
}
