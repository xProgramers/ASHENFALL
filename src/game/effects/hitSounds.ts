import type { WeaponId } from '../../shared/types';

/** Grupos de variações em `golpes.json`, montado por tools/audio/golpes.py. */
export type HitSound = 'ar-leve' | 'ar-medio' | 'ar-pesado' | 'espada' | 'adaga' | 'lanca' | 'martelo' | 'flecha' | 'armadura' | 'osso' | 'bloqueio' | 'objeto' | 'critico' | 'corda'
  | 'centelha' | 'centelha-acerto' | 'fogo' | 'fogo-acerto' | 'gelo' | 'gelo-acerto' | 'raio' | 'arcano' | 'arcano-acerto' | 'sombra' | 'sombra-acerto' | 'vento' | 'meteoro';

export const IMPACT: Record<WeaponId, HitSound> = { sword: 'espada', dagger: 'adaga', spear: 'lanca', hammer: 'martelo', bow: 'flecha', crossbow: 'flecha', staff: 'centelha-acerto', book: 'arcano-acerto' };
export const SWING: Record<WeaponId, HitSound> = { sword: 'ar-medio', dagger: 'ar-leve', spear: 'ar-leve', hammer: 'ar-pesado', bow: 'ar-leve', crossbow: 'ar-medio', staff: 'ar-medio', book: 'ar-leve' };

const ARMORED = new Set(['aldric', 'oathbound', 'bandit-shield', 'bandit-marshal', 'bone-captain']);

/** De que o inimigo é feito, para a camada que entra por cima do golpe. Carne não acrescenta nada. */
export function coating(enemy: { id: string; family: string }): HitSound | null {
  return ARMORED.has(enemy.id) ? 'armadura' : enemy.family === 'bone' ? 'osso' : null;
}

/** 'sword.basic1' é da espada; ações de inimigos não têm arma. */
export function weaponOf(actionId: string): WeaponId | null {
  const id = actionId.split('.')[0] ?? '';
  return id in IMPACT ? id as WeaponId : null;
}

/** Golpes seguidos vão baixando até 35% e recuperam o volume num respiro. */
export class Fatigue {
  private heat = 0;
  private at = 0;
  /** Volume do golpe dado no instante `t`, em segundos. */
  hit(t: number): number {
    this.heat = Math.max(0, this.heat - (t - this.at) * 3);
    this.at = t;
    const gain = 1 - Math.min(0.35, this.heat * 0.03);
    this.heat = Math.min(14, this.heat + 1);
    return gain;
  }
}

/** Sorteia sem repetir a última variação. */
export function pickOther(count: number, last: number | undefined, random: number): number {
  if (count < 2 || last === undefined) return Math.floor(random * count);
  const i = Math.floor(random * (count - 1));
  return i >= last ? i + 1 : i;
}
