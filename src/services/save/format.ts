import { z } from 'zod';
import { ATTRIBUTES, RARITIES, SLOTS, WEAPON_IDS, type SlotId, type WeaponId } from '../../shared/types';
import { AFFIXES, BAG_SIZE, type AffixId } from '../../data/balance/items';
import { MAX_LEVEL, PROFICIENCY } from '../../data/balance/progression';
import { ITEM_BASES, STACKS } from '../../data/items/bases';
import { UNIQUES } from '../../data/items/uniques';
import { slotsFor } from '../../sim/items/item';
import { isMap } from '../../data/world/maps';
import { DOCUMENTS } from '../../data/world/documents';
import { QUESTS } from '../../data/world/quests';
import type { HeroState } from '../../sim/progression/hero';

export const FORMAT = 2;

const count = z.number().int().min(0).max(Number.MAX_SAFE_INTEGER), amount = z.number().min(0).finite();
const byWeapon = <T extends z.ZodType>(t: T) => z.object({ sword: t, bow: t, staff: t } satisfies Record<WeaponId, T>);
const attributes = z.object({ str: count, dex: count, int: count, vit: count, agi: count, luk: count } satisfies Record<(typeof ATTRIBUTES)[number], typeof count>);
const point = z.object({ x: z.number().finite(), y: z.number().finite() });

const item = z.object({
  uid: count, base: z.string().refine((b) => Object.hasOwn(ITEM_BASES, b), 'item desconhecido'), rarity: z.enum(RARITIES), level: z.number().int().min(1).max(MAX_LEVEL),
  main: z.number().min(0.5).max(1.5), affixes: z.array(z.object({ id: z.enum(Object.keys(AFFIXES) as [AffixId, ...AffixId[]]), roll: z.number().min(0.5).max(1.5) })).max(6),
  unique: z.string().refine((u) => Object.hasOwn(UNIQUES, u), 'lendário desconhecido').optional(),
});

const hero = z.object({
  level: z.number().int().min(1).max(MAX_LEVEL), xp: amount, ascension: z.number().int().min(0).max(5),
  spent: attributes, bonus: attributes, hp: amount.nullable(), mana: amount.nullable(), map: z.string().refine(isMap, 'mapa desconhecido'), pos: point.nullable(), door: z.string().nullable(), kills: count,
  weapon: z.enum(WEAPON_IDS),
  proficiency: byWeapon(z.object({ level: z.number().int().min(1).max(PROFICIENCY.max), xp: amount })),
  loadouts: byWeapon(z.tuple([z.string().nullable(), z.string().nullable(), z.string().nullable(), z.string().nullable()])),
  inventory: z.object({
    gear: z.partialRecord(z.enum(SLOTS), item), bag: z.array(item).max(BAG_SIZE),
    stacks: z.record(z.string().refine((s) => Object.hasOwn(STACKS, s), 'pilha desconhecida'), z.number().int().min(1)), coins: count, nextUid: count, drought: count,
  }),
  clock: amount,
  quests: z.object({ active: z.record(z.string().refine((q) => Object.hasOwn(QUESTS, q), 'missão desconhecida'), z.array(count).max(8)), done: z.array(z.string()).max(500) }),
  documents: z.array(z.string().refine((d) => Object.hasOwn(DOCUMENTS, d), 'documento desconhecido')).max(200), places: z.array(z.string().max(80)).max(500),
  returns: z.record(z.string().max(80), amount),
  shop: z.object({ level: z.number().int().min(1).max(MAX_LEVEL), until: amount, items: z.array(item).max(20) }).nullable(),
}).superRefine((h, ctx) => {
  const { gear, bag, nextUid } = h.inventory, all = [...Object.values(gear), ...bag], ids = new Set(all.map((i) => i.uid));
  if (ids.size !== all.length) ctx.addIssue({ code: 'custom', message: 'item duplicado' });
  if (all.some((i) => i.uid >= nextUid)) ctx.addIssue({ code: 'custom', message: 'numeração de itens inconsistente' });
  for (const [slot, i] of Object.entries(gear)) { const b = ITEM_BASES[i.base]; if (!b || !slotsFor(b.kind).includes(slot as SlotId)) ctx.addIssue({ code: 'custom', message: `peça no lugar errado: ${slot}` }); }
});

const saveFile = z.object({
  app: z.literal('ashenfall'), format: z.literal(FORMAT), id: z.string().regex(/^[a-z0-9-]{8,64}$/),
  createdAt: count, savedAt: count, playMs: amount,
  character: z.object({ name: z.string().min(1).max(40), gender: z.enum(['male', 'female']), classId: z.enum(['warrior', 'rogue', 'archer', 'mage']) }),
  hero,
});
export type SaveFile = Omit<z.infer<typeof saveFile>, 'hero'> & { hero: HeroState };

/** Chave n: leva um arquivo do formato n para o n+1. Nunca apagar uma já publicada. */
export type Migrations = Record<number, (raw: Record<string, unknown>) => Record<string, unknown>>;
export const MIGRATIONS: Migrations = {
  // 0.4.0: mapas, missões, documentos e loja. Quem vem da versão anterior está no vale.
  1: (raw) => ({
    ...raw,
    hero: { ...(raw.hero as Record<string, unknown>), map: 'greenfall-01', door: null, clock: 0, quests: { active: {}, done: [] }, documents: [], places: [], returns: {}, shop: null },
  }),
};

export class NewerSaveError extends Error { constructor() { super('Este personagem foi salvo por uma versão mais nova do jogo.'); } }

export function migrate(raw: unknown, steps: Migrations = MIGRATIONS, target = FORMAT): Record<string, unknown> {
  if (!raw || typeof raw !== 'object') throw new Error('Não é um arquivo de personagem.');
  let r = raw as Record<string, unknown>;
  if (r.app !== 'ashenfall' || typeof r.format !== 'number' || !Number.isInteger(r.format)) throw new Error('Não é um arquivo de personagem.');
  if (r.format > target) throw new NewerSaveError();
  for (let f = r.format; f < target; f++) {
    const step = steps[f];
    if (!step) throw new Error(`Falta a conversão do formato ${f}.`);
    r = { ...step(r), format: f + 1 };
  }
  return r;
}

export function parseSave(text: string): SaveFile { return saveFile.parse(migrate(JSON.parse(text))) as SaveFile; }
export const writeSave = (s: SaveFile): string => JSON.stringify(s);
