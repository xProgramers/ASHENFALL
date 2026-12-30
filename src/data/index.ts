import { actionSchema, enemySchema, playerSchema, type ActionDef, type EnemyDef, type PlayerDef } from './schema';
import { demoBolt, swordBasic1, swordBasic2, swordThrust } from './skills/sword';
import { goblin } from './enemies/goblin';
import { playerDef } from './balance/player';

export interface GameData {
  player: PlayerDef;
  /** Sequência do ataque básico. */
  basicCombo: ActionDef[];
  /** Q, E, R, F. */
  skills: [ActionDef | null, ActionDef | null, ActionDef | null, ActionDef | null];
  enemies: Record<string, EnemyDef>;
}

/** Valida e devolve uma cópia independente: o painel de ajuste altera a cópia, não os originais. */
export function createGameData(): GameData {
  const skill = (a: ActionDef) => actionSchema.parse(a);
  return {
    player: playerSchema.parse(playerDef),
    basicCombo: [skill(swordBasic1), skill(swordBasic2)],
    skills: [skill(swordThrust), skill(demoBolt), null, null],
    enemies: Object.fromEntries([goblin].map((e) => [e.id, enemySchema.parse(e)])),
  };
}
