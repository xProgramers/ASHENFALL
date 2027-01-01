import { WEAPON_IDS, type WeaponId } from '../types';
import { Easel, type Cloth, type Drawn } from './compose';
import { frameNames, inflate, parseIndex, parseSheet, type Sheet, type SheetIndex } from './format';
import { FACE, plain, weaponSheet, type HeroId, type Look, type Place } from './names';
import { packAtlas, type Atlas } from './pack';

export type LayerId = 'body' | 'legs' | WeaponId;
export interface Part extends Atlas { layer: LayerId }
/** `first`: armas que vêm antes das outras (a da mão e as do cinto). */
export interface Order { hero: HeroId; look: Look; first: readonly WeaponId[] }

/** Clipes em que as pernas vão no corpo; iguais ao `whole` dos manifestos. */
export const WHOLE: readonly string[] = ['dodge', 'death'];
/** Folhas abertas que ficam na memória (cerca de 2 MB cada). */
const KEPT = 24;
/** Quadros entre uma respiração e outra. */
const BATCH = 12;

/** Veste o herói: lê as folhas, junta quadro a quadro e entrega corpo, pernas e cada arma conforme ficam prontos. */
export class Tailor {
  private index: Promise<SheetIndex> | null = null;
  private readonly sheets = new Map<string, Promise<Sheet>>();
  private upper: { sheets: (Sheet | null)[]; drawn: (Drawn | null)[]; atlas: Atlas } | null = null;
  private lower: { legs: Sheet | null; feet: Sheet | null; drawn: (Drawn | null)[]; atlas: Atlas } | null = null;
  private readonly easel = new Easel();

  /** `load` lê um arquivo da pasta do vestuário. */
  constructor(private readonly load: (path: string) => Promise<Uint8Array<ArrayBuffer>>, private readonly warn: (text: string) => void) {}

  /** `breathe` é chamado a cada poucos quadros: devolve a vez a quem chama e, se ele lançar um erro, o trabalho para ali. */
  async dress(o: Order, emit: (p: Part) => void, breathe: () => Promise<void>): Promise<void> {
    const index = await (this.index ??= this.readIndex()), names = frameNames(index), total = names.length;
    const at = (place: Place) => this.worn(o.hero, o.look[place], plain(place), total);
    const weaponIds = [...new Set([...o.first, ...WEAPON_IDS])], arms = weaponIds.map((w) => this.worn(o.hero, o.look[w], weaponSheet(w), frameNames(index, w).length));
    const [face, head, torso, hands, legs, feet] = await Promise.all([this.worn(o.hero, FACE, null, total), at('elmo'), at('torso'), at('maos'), at('pernas'), at('pes')]);
    await breathe();

    const upper = [face, head, torso, hands], lower = [legs, feet], whole = names.map((n) => WHOLE.includes(n.slice(0, n.indexOf('/'))));
    // Trocar elmo, torso ou mãos não mexe nas pernas: as últimas servem de novo.
    if (!this.lower || this.lower.legs !== legs || this.lower.feet !== feet) {
      const drawn = await this.layer(names, (k) => (whole[k] ? [] : cloths(lower, k)), null, breathe);
      this.lower = { legs, feet, drawn, atlas: packAtlas(names, drawn) };
    }
    const { drawn: low, atlas } = this.lower;
    // Uma cópia: quem recebe leva os pixels embora.
    emit({ layer: 'legs', ...atlas, rgba: atlas.rgba.slice() });
    // Trocar só de arma não mexe no corpo.
    const all = [...upper, ...lower];
    if (!this.upper || all.some((s, i) => s !== this.upper?.sheets[i])) {
      const drawn = await this.layer(names, (k) => cloths(whole[k] ? all : upper, k), null, breathe);
      this.upper = { sheets: all, drawn, atlas: packAtlas(names, drawn) };
    }
    const body = this.upper.drawn, worn = this.upper.atlas;
    emit({ layer: 'body', ...worn, rgba: worn.rgba.slice() });
    await breathe();

    const order = new Map(names.map((n, k) => [n, k]));
    for (const [i, weapon] of weaponIds.entries()) {
      const sheet = await arms[i];
      if (!sheet) continue;
      const own = frameNames(index, weapon), behind = own.map((n) => { const k = order.get(n) as number; return [body[k] ?? null, low[k] ?? null]; });
      emit({ layer: weapon, ...packAtlas(own, await this.layer(own, (k) => cloths([sheet], k), behind, breathe)) });
      await breathe();
    }
  }

  /** Desenha uma camada. A mesma combinação de desenhos é feita uma vez só. */
  private async layer(names: readonly string[], stack: (k: number) => Cloth[], behind: (Drawn | null)[][] | null, breathe: () => Promise<void>): Promise<(Drawn | null)[]> {
    const done = new Map<string, Drawn | null>(), ids = new Map<Drawn | null, number>(), out: (Drawn | null)[] = [];
    const idOf = (d: Drawn | null) => { let i = ids.get(d); if (i === undefined) ids.set(d, (i = ids.size)); return i; };
    for (let k = 0; k < names.length; k++) {
      if (k % BATCH === 0) await breathe();
      const s = stack(k), under = behind?.[k] ?? [], key = [...s.map((c) => c.design), ...under.map(idOf)].join();
      let d = done.get(key);
      if (d === undefined) done.set(key, (d = this.easel.draw(s, under)));
      out.push(d);
    }
    return out;
  }

  private async readIndex(): Promise<SheetIndex> {
    try { return parseIndex(JSON.parse(new TextDecoder().decode(await this.load('indice.json')))); } catch (e) { this.index = null; throw e; }
  }

  /** Folha pelo nome; se faltar ou estiver estragada, a de viajante (`spare`); se nem ela, nada naquele lugar. */
  private async worn(hero: HeroId, name: string, spare: string | null, frames: number): Promise<Sheet | null> {
    try { return await this.open(`${hero}/${name}.ves`, frames); } catch (e) {
      this.warn(`Vestuário: ${hero}/${name} não abriu (${e instanceof Error ? e.message : String(e)})`);
      return spare !== null && spare !== name ? this.worn(hero, spare, null, frames) : null;
    }
  }

  private open(path: string, frames: number): Promise<Sheet> {
    let s = this.sheets.get(path);
    this.sheets.delete(path);
    s ??= this.load(path).then(inflate).then((b) => {
      const sheet = parseSheet(b);
      if (sheet.frames.length !== frames) throw new Error(`${sheet.frames.length} quadros, esperava ${frames}`);
      return sheet;
    });
    this.sheets.set(path, s);
    s.catch(() => { if (this.sheets.get(path) === s) this.sheets.delete(path); });
    for (const old of this.sheets.keys()) { if (this.sheets.size <= KEPT) break; this.sheets.delete(old); }
    return s;
  }
}

const cloths = (sheets: readonly (Sheet | null)[], k: number): Cloth[] => sheets.flatMap((sheet) => (sheet ? [{ sheet, design: sheet.frames[k] as number }] : []));
