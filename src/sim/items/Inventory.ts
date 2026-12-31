import type { SlotId } from '../../shared/types';
import { BAG_SIZE } from '../../data/balance/items';
import { isWeapon, kindOf, slotsFor, worth, type Item } from './item';

export type Gear = Partial<Record<SlotId, Item>>;
export interface InventoryState { gear: Gear; bag: Item[]; stacks: Record<string, number>; coins: number; nextUid: number; drought: number }

/** Equipamento vestido, mochila, pilhas e moedas. Cada operação se aplica por inteiro ou não se aplica. */
export class Inventory {
  readonly gear: Gear;
  readonly bag: Item[];
  readonly stacks: Record<string, number>;
  coins: number;
  /** Equipamentos seguidos sem épico: alimenta a proteção contra azar. */
  drought: number;
  private nextUid: number;

  constructor(s: InventoryState, /** Lugares na mochila. */ public size = BAG_SIZE) {
    this.gear = { ...s.gear }; this.bag = [...s.bag]; this.stacks = { ...s.stacks };
    this.coins = s.coins; this.drought = s.drought; this.nextUid = s.nextUid;
  }

  snapshot(): InventoryState {
    return structuredClone({ gear: this.gear, bag: this.bag, stacks: this.stacks, coins: this.coins, nextUid: this.nextUid, drought: this.drought });
  }

  newUid(): number { return this.nextUid++; }
  get full(): boolean { return this.bag.length >= this.size; }

  add(item: Item): boolean {
    if (this.full) return false;
    this.bag.push(item);
    return true;
  }

  addStack(id: string, n: number): void { this.stacks[id] = (this.stacks[id] ?? 0) + n; }
  takeStack(id: string): boolean {
    const n = this.stacks[id] ?? 0;
    if (n < 1) return false;
    if (n === 1) delete this.stacks[id]; else this.stacks[id] = n - 1;
    return true;
  }

  /** Onde a peça entraria: no anel, prefere o dedo livre. */
  slotFor(item: Item): SlotId {
    const slots = slotsFor(kindOf(item));
    return slots.find((s) => !this.gear[s]) ?? (slots[0] as SlotId);
  }

  /** Veste a peça da mochila; a que estava no lugar volta para a mesma posição. */
  /** `level`: até que nível de peça se pode vestir. */
  equip(uid: number, level: number, slot?: SlotId): boolean {
    const i = this.bag.findIndex((x) => x.uid === uid), item = this.bag[i];
    if (!item || item.level > level) return false;
    const to = slot ?? this.slotFor(item);
    if (!slotsFor(kindOf(item)).includes(to)) return false;
    const old = this.gear[to];
    this.bag.splice(i, 1, ...(old ? [old] : []));
    this.gear[to] = item;
    return true;
  }

  /** Armas não são tiradas, só trocadas: cada tecla tem sempre uma. */
  unequip(slot: SlotId): boolean {
    const item = this.gear[slot];
    if (!item || this.full || isWeapon(kindOf(item))) return false;
    delete this.gear[slot];
    this.bag.push(item);
    return true;
  }

  dismantle(uid: number): number {
    const i = this.bag.findIndex((x) => x.uid === uid), item = this.bag[i];
    if (!item) return 0;
    this.bag.splice(i, 1);
    this.coins += worth(item);
    return worth(item);
  }
}
