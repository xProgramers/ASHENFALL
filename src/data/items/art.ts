import type { ItemKind, RarityId } from '../../shared/types';
import sheet from './arte.json';

/** Folha de desenhos de `tools/itens/gera.py`. Cada tipo é uma linha (chapéus e túnicas têm a sua): os 5 modelos, cada um em 4 acabamentos; no fim, os lendários. */
export const ART = { cell: sheet.casa, columns: sheet.colunas } as const;
const FINISH: Record<RarityId, number> = { common: 0, uncommon: 1, rare: 2, epic: 3, legendary: 3 };

/** Posição na folha do desenho de uma peça. O modelo vem no fim do id da base: `sword-3`. */
export function artCell(i: { base: string; rarity: RarityId; unique?: string }, kind: ItemKind): number {
  const own = i.unique ? sheet.lendarios.indexOf(i.unique) : -1;
  if (own >= 0) return sheet.tipos.length * sheet.colunas + own;
  const tier = Number(i.base.slice(i.base.lastIndexOf('-') + 1));
  // Os modelos 6 a 10 são a roupa de mago, numa linha só dela.
  return sheet.tipos.indexOf(tier > 5 ? `${kind}-pano` : kind) * sheet.colunas + ((tier - 1) % 5) * 4 + FINISH[i.rarity];
}
