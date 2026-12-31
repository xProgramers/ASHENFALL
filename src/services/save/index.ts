import type { ClassId, Gender, WeaponLook } from '../../shared/types';
import { ITEM_BASES } from '../../data/items/bases';
import { defaultBackend, type SaveBackend } from './backend';
import { FORMAT, NewerSaveError, parseSave, writeSave, type SaveFile } from './format';

export type { SaveFile } from './format';

/** `recoverable`: a versão atual está danificada, mas uma anterior abre. */
export type SaveStatus = 'ok' | 'recoverable' | 'broken' | 'newer';
export interface CharacterSummary { id: string; status: SaveStatus; name: string; gender: Gender; classId: ClassId; look: WeaponLook; level: number; playMs: number; savedAt: number }

export class SaveService {
  /** Uma operação por vez, na ordem em que foram pedidas. */
  private queue: Promise<unknown> = Promise.resolve();
  constructor(private readonly backend: SaveBackend, private readonly now: () => number = Date.now) {}

  private enqueue<T>(work: () => Promise<T>): Promise<T> {
    const next = this.queue.then(work, work);
    this.queue = next.catch(() => {});
    return next;
  }

  private async best(id: string): Promise<{ file: SaveFile | null; status: SaveStatus }> {
    const texts = await this.backend.read(id);
    for (const [i, text] of texts.entries()) {
      try { return { file: parseSave(text), status: i === 0 ? 'ok' : 'recoverable' }; }
      catch (e) { if (e instanceof NewerSaveError) return { file: null, status: 'newer' }; }
    }
    return { file: null, status: 'broken' };
  }

  list(): Promise<CharacterSummary[]> {
    return this.enqueue(async () => {
      const ids = await this.backend.list();
      const all = await Promise.all(ids.map(async (id): Promise<CharacterSummary> => {
        const { file: f, status } = await this.best(id);
        if (!f) return { id, status, name: 'Personagem ilegível', gender: 'male', classId: 'warrior', look: 'sword', level: 0, playMs: 0, savedAt: 0 };
        const base = f.hero.inventory.gear[f.hero.weapon]?.base;
        return { id, status, ...f.character, look: (base && ITEM_BASES[base]?.look) || f.hero.weapon, level: f.hero.level, playMs: f.playMs, savedAt: f.savedAt };
      }));
      return all.sort((a, b) => b.savedAt - a.savedAt);
    });
  }

  /** A versão mais nova que abre. */
  load(id: string): Promise<SaveFile | null> { return this.enqueue(async () => (await this.best(id)).file); }

  private stamp(f: Omit<SaveFile, 'app' | 'format' | 'savedAt'>): string { return writeSave({ ...f, app: 'ashenfall', format: FORMAT, savedAt: this.now() }); }
  save(f: Omit<SaveFile, 'app' | 'format' | 'savedAt'>): Promise<void> { const text = this.stamp(f); return this.enqueue(() => this.backend.write(f.id, text)); }
  saveNow(f: Omit<SaveFile, 'app' | 'format' | 'savedAt'>): void { this.backend.writeNow(f.id, this.stamp(f)); }
  remove(id: string): Promise<void> { return this.enqueue(() => this.backend.remove(id)); }

  async export(id: string): Promise<{ name: string; text: string } | null> {
    const f = await this.load(id);
    return f && { name: `${f.character.name.normalize('NFD').replace(/[^a-zA-Z0-9]+/g, '-').replace(/^-|-$/g, '') || 'personagem'}-nivel-${f.hero.level}.ashenfall.json`, text: JSON.stringify(f, null, 1) };
  }

  /** Traz um arquivo de outro computador. Se o personagem já existe aqui, entra como cópia, sem sobrescrever nada. */
  async import(text: string, newId: () => string = () => crypto.randomUUID()): Promise<SaveFile> {
    const f = parseSave(text), ids = await this.enqueue(() => this.backend.list());
    const file = { ...f, id: ids.includes(f.id) ? newId() : f.id };
    await this.save(file);
    return file;
  }
}

export const saves = new SaveService(defaultBackend());
