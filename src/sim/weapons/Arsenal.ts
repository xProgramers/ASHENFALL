import { WEAPON_IDS, type QuickSlots, type WeaponId } from '../../shared/types';
import type { ActionDef, WeaponDef } from '../../data/schema';
import type { GameData } from '../../data';
import { PROFICIENCY } from '../../data/balance/progression';
import { proficiencyToNext } from '../progression/levels';
import type { SimEvent } from '../types';
import type { HeroState } from '../progression/hero';

export type Slot = 0 | 1 | 2 | 3;
export type Loadout = [string | null, string | null, string | null, string | null];
export interface Proficiency { level: number; xp: number }

/** Armas do jogador: qual está na mão, a proficiência de cada uma e as quatro habilidades escolhidas por arma. */
export class Arsenal {
  current: WeaponId;
  readonly quick: QuickSlots;
  readonly proficiency: Record<WeaponId, Proficiency>;
  readonly loadouts: Record<WeaponId, Loadout>;
  /** Por habilidade, e não por tecla: trocar de arma ou de lugar não zera a recarga. */
  private readonly cooldowns = new Map<string, number>();

  constructor(private readonly data: GameData, start: Pick<HeroState, 'weapon' | 'quick' | 'proficiency' | 'loadouts'>, private readonly emit: (e: SimEvent) => void) {
    this.current = start.weapon;
    this.quick = [...start.quick];
    this.proficiency = structuredClone(start.proficiency);
    this.loadouts = structuredClone(start.loadouts);
    for (const id of WEAPON_IDS) this.fill(id);
  }

  get weapon(): WeaponDef { return this.data.weapons[this.current]; }
  /** Bônus de dano da proficiência. */
  bonus(id: WeaponId): number { return 1 + (this.proficiency[id].level - 1) * PROFICIENCY.powerPerLevel; }

  equipped(slot: Slot): ActionDef | null { return this.find(this.current, this.loadouts[this.current][slot]); }

  isUnlocked(id: WeaponId, skillId: string): boolean {
    const s = this.data.weapons[id].skills.find((k) => k.action.id === skillId);
    return !!s && s.unlock <= this.proficiency[id].level;
  }

  /** Coloca a habilidade na tecla. Se ela já estava em outra, as duas trocam de lugar. */
  equip(id: WeaponId, slot: Slot, skillId: string): boolean {
    if (!this.isUnlocked(id, skillId)) return false;
    const l = this.loadouts[id], from = l.indexOf(skillId);
    if (from >= 0) l[from] = l[slot];
    l[slot] = skillId;
    return true;
  }

  /** Põe a arma numa das três teclas. Se ela já estava em outra, as duas trocam. A mão nunca fica com uma arma fora das teclas. */
  setQuick(key: 0 | 1 | 2, id: WeaponId): void {
    const from = this.quick.indexOf(id);
    if (from >= 0) this.quick[from] = this.quick[key];
    this.quick[key] = id;
    if (!this.quick.includes(this.current)) this.switchTo(id);
  }

  switchTo(id: WeaponId): boolean {
    if (id === this.current) return false;
    this.current = id;
    this.emit({ type: 'weapon', weapon: id });
    return true;
  }

  cooldownOf(skillId: string): number { return this.cooldowns.get(skillId) ?? 0; }
  startCooldown(def: ActionDef, scale = 1): void { this.cooldowns.set(def.id, def.cooldownMs * scale); }
  tick(ms: number): void { for (const [k, v] of this.cooldowns) { if (v <= ms) this.cooldowns.delete(k); else this.cooldowns.set(k, v - ms); } }

  gainXp(id: WeaponId, amount: number): void {
    const p = this.proficiency[id];
    if (p.level >= PROFICIENCY.max) return;
    p.xp += amount;
    while (p.xp >= proficiencyToNext(p.level)) {
      p.xp -= proficiencyToNext(p.level);
      this.raise(id, p.level + 1);
    }
    if (p.level >= PROFICIENCY.max) p.xp = 0;
  }

  /** Ferramenta de teste: leva todas as armas ao nível máximo. */
  unlockAll(): void { for (const id of WEAPON_IDS) { this.proficiency[id] = { level: PROFICIENCY.max, xp: 0 }; this.fill(id); } }

  private raise(id: WeaponId, level: number): void {
    this.proficiency[id].level = level;
    this.fill(id);
    this.emit({ type: 'proficiency', weapon: id, level, unlocked: this.data.weapons[id].skills.filter((s) => s.unlock === level).map((s) => s.action.name) });
  }

  /** Habilidade recém-liberada ocupa sozinha uma tecla vazia. */
  private fill(id: WeaponId): void {
    const l = this.loadouts[id];
    for (const s of this.data.weapons[id].skills) {
      const free = l.indexOf(null);
      if (free < 0) return;
      if (s.unlock <= this.proficiency[id].level && !l.includes(s.action.id)) l[free] = s.action.id;
    }
  }

  private find(id: WeaponId, skillId: string | null): ActionDef | null {
    return this.data.weapons[id].skills.find((s) => s.action.id === skillId)?.action ?? null;
  }
}

/** Arma dona de uma ação, pelo identificador ("bow.rain"). */
export function weaponOf(def: ActionDef): WeaponId | null {
  const id = def.id.split('.')[0];
  return WEAPON_IDS.find((w) => w === id) ?? null;
}
