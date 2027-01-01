import type { EnemyDef } from '../../data/schema';
import type { Body, WarnId } from './Sfx';

const WARNS: Record<string, WarnId> = { slime: 'slime', boar: 'boar', wolf: 'wolf', goblin: 'goblin', bandit: 'bandit', oathbound: 'bandit', aldric: 'bandit', spider: 'spider', toad: 'toad', drowned: 'toad', bone: 'bone', witch: 'bone', morvana: 'bone' };
const BODIES: Record<string, Body> = { slime: 'goo', boar: 'beast', wolf: 'beast', spider: 'beast', toad: 'beast', bone: 'bone' };

/** Som do golpe que se prepara. Os golpes marcados no chão, de elites e chefes, têm um só deles. */
export const warnOf = (def: Pick<EnemyDef, 'family' | 'rank'>, marked: boolean): WarnId => (marked && def.rank !== 'normal' ? 'heavy' : WARNS[def.family] ?? 'bandit');
export const bodyOf = (def: Pick<EnemyDef, 'family'>): Body => BODIES[def.family] ?? 'folk';
