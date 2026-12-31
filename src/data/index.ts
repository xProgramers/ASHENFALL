import { WEAPON_IDS, type ClassId, type QuickSlots, type WeaponId } from '../shared/types';
import { enemySchema, playerSchema, weaponSchema, type EnemyDef, type PlayerDef, type WeaponDef } from './schema';
import { aldric, oathbound } from './enemies/aldric';
import { banditHuntress, banditMarshal, bellRinger, boarOld, crystalHeart, drownedBride, graveWarden, paleWeaver } from './enemies/champions';
import { boneRaider, drownedHulk, goblinBrute, oathGuard, spiderBlack, toadBloated, wolfBlack } from './enemies/variants';
import { bandit, banditArcher, banditCollector, banditShield } from './enemies/bandits';
import { boar, wolf, wolfAlpha } from './enemies/beasts';
import { goblin, goblinCaptain } from './enemies/goblin';
import { slime, slimeMother, slimeSpitter } from './enemies/slime';
import { bogSpider, broodling, webSpinner, widow } from './enemies/spiders';
import { bogToad, toadKing } from './enemies/toads';
import { boneArcher, boneCaptain, boneGuard, bonewalker, drowned, ferryman, mourner } from './enemies/undead';
import { bogWitch, urda } from './enemies/witches';
import { morvana } from './enemies/morvana';
import { playerDef } from './balance/player';
import { book } from './weapons/book';
import { bow } from './weapons/bow';
import { crossbow } from './weapons/crossbow';
import { dagger } from './weapons/dagger';
import { hammer } from './weapons/hammer';
import { spear } from './weapons/spear';
import { staff } from './weapons/staff';
import { sword } from './weapons/sword';

export interface GameData {
  player: PlayerDef;
  weapons: Record<WeaponId, WeaponDef>;
  enemies: Record<string, EnemyDef>;
}

const WEAPONS: Record<WeaponId, WeaponDef> = { sword, dagger, hammer, spear, bow, crossbow, staff, book };

/** Arma de cada classe. */
export const CLASS_WEAPON: Record<ClassId, WeaponId> = { warrior: 'sword', rogue: 'dagger', archer: 'bow', mage: 'staff' };
/** O que cada classe leva nas teclas 1, 2 e 3 ao começar: a própria arma, uma de outro alcance e uma de outro peso. */
export const CLASS_QUICK: Record<ClassId, QuickSlots> = { warrior: ['sword', 'hammer', 'bow'], rogue: ['dagger', 'crossbow', 'sword'], archer: ['bow', 'spear', 'crossbow'], mage: ['staff', 'book', 'spear'] };

export const ENEMIES: readonly EnemyDef[] = [slime, slimeSpitter, slimeMother, goblin, goblinCaptain, wolf, wolfAlpha, boar, bandit, banditArcher, banditShield, banditCollector, oathbound, aldric,
  bogToad, toadKing, bogSpider, webSpinner, broodling, widow, drowned, ferryman, bonewalker, boneArcher, boneGuard, boneCaptain, bogWitch, urda, mourner, morvana,
  goblinBrute, wolfBlack, toadBloated, drownedHulk, boneRaider, spiderBlack, oathGuard, boarOld, banditHuntress, crystalHeart, banditMarshal, paleWeaver, bellRinger, drownedBride, graveWarden];

/** Valida e devolve uma cópia independente: o painel de ajuste altera a cópia, não os originais. */
export function createGameData(): GameData {
  return {
    player: playerSchema.parse(playerDef),
    weapons: Object.fromEntries(WEAPON_IDS.map((w) => [w, weaponSchema.parse(WEAPONS[w])])) as Record<WeaponId, WeaponDef>,
    enemies: Object.fromEntries(ENEMIES.map((e) => [e.id, enemySchema.parse(e)])),
  };
}
