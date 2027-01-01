import { existsSync, mkdtempSync, readdirSync, readFileSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { beforeEach, describe, expect, it } from 'vitest';
import { SaveService } from '../../src/services/save';
import type { SaveBackend } from '../../src/services/save/backend';
import { FORMAT, migrate, NewerSaveError, parseSave, writeSave, type SaveFile } from '../../src/services/save/format';
import { newHero } from '../../src/sim/progression/hero';

interface Files { list(d: string): string[]; read(d: string, id: string): string[]; write(d: string, id: string, t: string): void; remove(d: string, id: string): void }
const files = createRequire(import.meta.url)('../../electron/saves.cjs') as Files;

// Cada teste usa uma pasta temporária nova; o sistema operacional cuida de limpá-las.
let dir = '';
beforeEach(() => { dir = join(mkdtempSync(join(tmpdir(), 'ashenfall-teste-')), 'personagens'); });

const ID = 'aaaa1111-teste';
const file = (over: Partial<SaveFile> = {}): SaveFile => ({ app: 'ashenfall', format: FORMAT, id: ID, createdAt: 1, savedAt: 2, playMs: 3, character: { name: 'Íris do Vale', gender: 'female', classId: 'rogue' }, hero: newHero('dagger', 'rogue'), ...over });
const backend = (): SaveBackend => ({
  list: async () => files.list(dir), read: async (id) => files.read(dir, id), write: async (id, t) => files.write(dir, id, t), remove: async (id) => files.remove(dir, id), writeNow: (id, t) => files.write(dir, id, t),
});
const current = () => join(dir, `${ID}.json`);

describe('arquivos de personagem', () => {
  it('guarda a atual e as quatro anteriores, da mais nova para a mais velha', () => {
    expect(files.list(dir)).toEqual([]);
    expect(files.read(dir, ID)).toEqual([]);
    for (let i = 1; i <= 8; i++) files.write(dir, ID, `v${i}`);
    expect(files.read(dir, ID)).toEqual(['v8', 'v7', 'v6', 'v5', 'v4']);
    expect(files.list(dir)).toEqual([ID]);
    expect(readdirSync(dir)).toHaveLength(5);
  });

  it('apagar um personagem não toca nos outros', () => {
    files.write(dir, ID, 'a'); files.write(dir, 'bbbb2222-teste', 'b');
    files.remove(dir, ID);
    expect(readdirSync(dir)).toEqual(['bbbb2222-teste.json']);
  });

  it('uma gravação interrompida não estraga a versão atual', () => {
    files.write(dir, ID, 'boa');
    writeFileSync(`${current()}.tmp`, 'pela met');
    expect(files.read(dir, ID)).toEqual(['boa']);
    expect(files.list(dir)).toEqual([ID]);
    files.write(dir, ID, 'nova');
    expect(files.read(dir, ID)).toEqual(['nova', 'boa']);
    expect(existsSync(`${current()}.tmp`)).toBe(false);
  });

  it('recusa nomes que escapem da pasta', () => {
    for (const id of ['../../fora', 'a/b/c/d/e/f', '', 'C:\\x\\yyyyyy', '..........']) {
      expect(() => files.write(dir, id, 'x'), id).toThrow();
      expect(() => files.read(dir, id), id).toThrow();
    }
  });
});

describe('formato', () => {
  it('ida e volta sem perdas', () => expect(parseSave(writeSave(file()))).toEqual(file()));

  it('converte formatos antigos em ordem', () => {
    const steps = { 1: (r: Record<string, unknown>) => ({ ...r, a: 1 }), 2: (r: Record<string, unknown>) => ({ ...r, b: (r.a as number) + 1 }) };
    expect(migrate({ app: 'ashenfall', format: 1 }, steps, 3)).toEqual({ app: 'ashenfall', format: 3, a: 1, b: 2 });
    expect(() => migrate({ app: 'ashenfall', format: 1 }, {}, 2)).toThrow('conversão');
  });

  it('personagem da versão 0.3.0 abre no vale, com tudo o que tinha', () => {
    const now = file({ hero: { ...newHero('bow', 'rogue'), level: 7, kills: 90 } });
    const old: Record<string, unknown> = { ...now.hero };
    for (const k of ['map', 'door', 'clock', 'quests', 'documents', 'places', 'returns', 'shop']) delete old[k];
    const back = parseSave(JSON.stringify({ ...now, format: 1, hero: old }));
    expect(back.hero).toMatchObject({ level: 7, kills: 90, weapon: 'bow', map: now.hero.map, quests: now.hero.quests });
  });

  /** Como a versão 0.4.0 gravava: três armas, e as adagas no lugar da espada. */
  const old040 = (base: string, weapon: string) => {
    const f = file(), h = structuredClone(f.hero) as unknown as Record<string, unknown> & { inventory: { gear: Record<string, unknown>; nextUid: number } };
    delete h.quick;
    Object.assign(h, { weapon, level: 9, proficiency: { sword: { level: 12, xp: 5 }, bow: { level: 3, xp: 1 }, staff: { level: 1, xp: 0 } }, loadouts: { sword: ['sword.quick', null, null, null], bow: [null, null, null, null], staff: [null, null, null, null] } });
    const piece = (uid: number, b: string) => ({ uid, base: b, rarity: 'rare', level: 9, main: 1, affixes: [] });
    h.inventory = { ...h.inventory, gear: { sword: piece(1, base), bow: piece(2, 'bow-1'), staff: piece(3, 'staff-1') }, nextUid: 40 };
    return parseSave(JSON.stringify({ ...f, format: 2, hero: h })).hero;
  };
  it('da 0.4.0: quem usava adagas segue com elas, com o que aprendeu, e ganha as outras armas', () => {
    const h = old040('dagger-2', 'sword');
    expect(h).toMatchObject({ weapon: 'dagger', quick: ['dagger', 'bow', 'staff'], level: 9 });
    expect(h.inventory.gear.dagger).toMatchObject({ uid: 1, base: 'dagger-2', rarity: 'rare' });
    expect(h.inventory.gear.sword).toMatchObject({ base: 'sword-1' });
    expect([h.proficiency.dagger.level, h.proficiency.sword.level, h.proficiency.book.level]).toEqual([12, 12, 1]);
    const uids = Object.values(h.inventory.gear).map((i) => i.uid);
    expect(new Set(uids).size).toBe(8); expect(h.inventory.nextUid).toBeGreaterThan(Math.max(...uids));
  });
  it('da 0.4.0: quem usava espada não muda de arma', () => {
    const h = old040('sword-2', 'bow');
    expect(h).toMatchObject({ weapon: 'bow', quick: ['sword', 'bow', 'staff'], loadouts: { sword: ['sword.quick', null, null, null] } });
    expect(h.inventory.gear.sword).toMatchObject({ uid: 1, base: 'sword-2' });
    expect(h.proficiency.dagger.level).toBe(1);
  });
  it('recusa teclas repetidas ou uma arma na mão que não está nelas', () => {
    const f = file();
    f.hero.quick = ['sword', 'sword', 'bow']; expect(() => parseSave(writeSave(f))).toThrow();
    f.hero.quick = ['dagger', 'staff', 'bow']; f.hero.weapon = 'book'; expect(() => parseSave(writeSave(f))).toThrow();
  });

  it('da 0.6.0: volta na entrada do mesmo mapa, porque o desenho dele mudou', () => {
    const f = file(), h = { ...f.hero, map: 'mourning-02', pos: { x: 900, y: 900 }, door: 'sul', level: 28 };
    expect(parseSave(JSON.stringify({ ...f, format: 3, hero: h })).hero).toMatchObject({ map: 'mourning-02', pos: null, door: null, level: 28 });
  });

  it('0.8 para 0.9: ganha os pontos do mapa, vazios, e guarda os que o jogador marcar', () => {
    const f = file(), old = { ...f.hero, markers: undefined, guide: undefined };
    expect(parseSave(JSON.stringify({ ...f, format: 4, hero: old })).hero).toMatchObject({ markers: [], guide: null });
    const marked = { ...f.hero, markers: [{ id: 1, map: 'mourning-01', x: 10, y: 20, kind: 'treasure' as const, name: 'Baú' }], guide: { map: 'mourning-01', x: 10, y: 20, name: 'Baú', marker: 1 } };
    expect(parseSave(writeSave({ ...f, hero: marked })).hero).toMatchObject({ markers: marked.markers, guide: marked.guide });
  });

  it('0.13 para 0.14: ganha a lista de baús, vazia, e as peças que já tinha seguem sem melhoria', () => {
    const old = JSON.parse(writeSave(file())) as { format: number; hero: Record<string, unknown> };
    old.format = 5; delete old.hero.opened;
    const hero = parseSave(JSON.stringify(old)).hero;
    expect(hero.opened).toEqual([]);
    expect(hero.inventory).toEqual(file().hero.inventory);
  });
  it('guarda missões, papéis, lugares e a vitrine', () => {
    const f = file();
    Object.assign(f.hero, { map: 'greenfall-02', clock: 5000, quests: { active: { 'q-boars': [3] }, done: ['q-slimes', 'q-goblins'] }, documents: ['d-goblin'], places: ['greenfall-02/campos'], returns: { 'greenfall-02/alfa': 9000 } });
    expect(parseSave(writeSave(f))).toEqual(f);
    f.hero.map = 'lugar-nenhum' as never;
    expect(() => parseSave(writeSave(f))).toThrow();
  });

  it('recusa o que não é personagem ou é mais novo', () => {
    for (const bad of ['', '{', 'null', '[]', '{"app":"outro","format":1}']) expect(() => parseSave(bad), bad).toThrow();
    expect(() => parseSave(JSON.stringify({ ...file(), format: FORMAT + 1 }))).toThrow(NewerSaveError);
  });

  it('recusa itens duplicados, desconhecidos ou no lugar errado', () => {
    const edit = (f: (s: SaveFile) => void) => { const s = structuredClone(file()); f(s); return () => parseSave(writeSave(s)); };
    expect(edit(() => {})).not.toThrow();
    expect(edit((s) => { const w = s.hero.inventory.gear.sword; if (w) s.hero.inventory.bag.push(w); })).toThrow('duplicado');
    expect(edit((s) => { const w = s.hero.inventory.gear.sword; if (w) w.base = 'espada-magica'; })).toThrow();
    expect(edit((s) => { const w = s.hero.inventory.gear.sword; delete s.hero.inventory.gear.sword; if (w) s.hero.inventory.gear.helmet = w; })).toThrow('lugar errado');
    expect(edit((s) => { s.hero.level = 101; })).toThrow();
    expect(edit((s) => { s.hero.inventory.coins = -1; })).toThrow();
  });
});

describe('serviço', () => {
  const svc = () => new SaveService(backend(), () => 1000);

  it('salva, lista e abre', async () => {
    const s = svc();
    await s.save(file());
    await s.save({ ...file(), id: 'bbbb2222-teste', character: { name: 'Bron', gender: 'male', classId: 'mage' }, hero: newHero('staff', 'mage') });
    expect((await s.list()).map((c) => [c.name, c.look, c.status, c.level]).sort()).toEqual([['Bron', 'staff', 'ok', 1], ['Íris do Vale', 'dagger', 'ok', 1]]);
    expect((await s.load(ID))?.savedAt).toBe(1000);
  });

  it('arquivo danificado: oferece a versão anterior', async () => {
    const s = svc();
    await s.save({ ...file(), playMs: 10 });
    await s.save({ ...file(), playMs: 20 });
    writeFileSync(current(), readFileSync(current(), 'utf8').slice(0, 200));
    expect((await s.list())[0]).toMatchObject({ status: 'recoverable', name: 'Íris do Vale', playMs: 10 });
    expect((await s.load(ID))?.playMs).toBe(10);
  });

  it('sem cópia legível, aparece como ilegível em vez de sumir', async () => {
    const s = svc();
    await s.save(file());
    writeFileSync(current(), 'lixo');
    expect((await s.list())[0]?.status).toBe('broken');
    expect(await s.load(ID)).toBeNull();
  });

  it('gravações pedidas juntas saem em ordem', async () => {
    const s = svc();
    await Promise.all([1, 2, 3].map((n) => s.save({ ...file(), playMs: n })));
    expect(files.read(dir, ID).map((t) => parseSave(t).playMs)).toEqual([3, 2, 1]);
  });

  it('exporta e importa; quem já existe entra como cópia', async () => {
    const s = svc();
    await s.save(file());
    const out = await s.export(ID);
    expect(out?.name).toMatch(/nivel-1\.ashenfall\.json$/);
    const copy = await s.import(out?.text ?? '', () => 'cccc3333-teste');
    expect(copy.id).toBe('cccc3333-teste');
    expect(await s.list()).toHaveLength(2);
    await expect(s.import('{}')).rejects.toThrow();
  });
});
