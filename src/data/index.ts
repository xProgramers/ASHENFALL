import type { ClassId, WeaponId } from '../shared/types';
import { enemySchema, playerSchema, weaponSchema, type EnemyDef, type PlayerDef, type WeaponDef } from './schema';
import { aldric, oathbound } from './enemies/aldric';
import { bandit, banditArcher, banditCollector, banditShield } from './enemies/bandits';
import { boar, wolf, wolfAlpha } from './enemies/beasts';
import { goblin, goblinCaptain } from './enemies/goblin';
import { slime, slimeMother, slimeSpitter } from './enemies/slime';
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

export const ENEMIES: readonly EnemyDef[] = [slime, slimeSpitter, slimeMother, goblin, goblinCaptain, wolf, wolfAlpha, boar, bandit, banditArcher, banditShield, banditCollector, oathbound, aldric];

/** Valida e devolve uma cópia independente: o painel de ajuste altera a cópia, não os originais. */
export function createGameData(): GameData {
  return {
    player: playerSchema.parse(playerDef),
    weapons: { sword: weaponSchema.parse(sword), bow: weaponSchema.parse(bow), staff: weaponSchema.parse(staff) },
    enemies: Object.fromEntries(ENEMIES.map((e) => [e.id, enemySchema.parse(e)])),
  };
}
