import type { ClassId, WeaponId } from '../shared/types';
import { enemySchema, playerSchema, weaponSchema, type EnemyDef, type PlayerDef, type WeaponDef } from './schema';
import { goblin } from './enemies/goblin';
import { playerDef } from './balance/player';
import { bow } from './weapons/bow';
import { staff } from './weapons/staff';
import { sword } from './weapons/sword';

export interface GameData {
  player: PlayerDef;
  weapons: Record<WeaponId, WeaponDef>;
  enemies: Record<string, EnemyDef>;
}

/** Arma de cada classe. As adagas do ladino chegam com as outras cinco armas; até lá, ele usa a espada. */
export const CLASS_WEAPON: Record<ClassId, WeaponId> = { warrior: 'sword', rogue: 'sword', archer: 'bow', mage: 'staff' };

/** Valida e devolve uma cópia independente: o painel de ajuste altera a cópia, não os originais. */
export function createGameData(): GameData {
  return {
    player: playerSchema.parse(playerDef),
    weapons: { sword: weaponSchema.parse(sword), bow: weaponSchema.parse(bow), staff: weaponSchema.parse(staff) },
    enemies: Object.fromEntries([goblin].map((e) => [e.id, enemySchema.parse(e)])),
  };
}
