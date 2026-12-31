import type { ItemKind, WeaponLook } from '../../shared/types';

/** Lendários: nome próprio e um efeito que nenhum outro item tem. O mesmo efeito não se acumula. */
export type UniqueEffect = 'emberHits' | 'farShot' | 'killMana' | 'swiftDodge' | 'lastFlame' | 'vigil' | 'thickSkin' | 'secondWind' | 'openHand' | 'steadyStep';
export interface UniqueDef { id: string; kind: ItemKind; look?: WeaponLook; name: string; effect: UniqueEffect; text: string }

export const UNIQUE = {
  emberHits: { damage: 0.35, ms: 2000 },
  farShot: { distance: 240, damage: 0.18 },
  killMana: { mana: 0.12 },
  swiftDodge: { cooldown: 0.25 },
  lastFlame: { below: 0.35, damage: 0.2 },
  vigil: { heal: 0.3, cooldownMs: 120000 },
  thickSkin: { above: 0.8, reduction: 0.2 },
  secondWind: { hp: 0.05 },
  openHand: { every: 5 },
  steadyStep: { rest: 2 },
} as const;

export const UNIQUES: Record<string, UniqueDef> = Object.fromEntries(([
  { id: 'brasa-faminta', kind: 'sword', look: 'sword', name: 'Brasa Faminta', effect: 'emberHits', text: 'Os ataques básicos incendeiam o alvo.' },
  { id: 'ultimo-horizonte', kind: 'bow', look: 'bow', name: 'Último Horizonte', effect: 'farShot', text: 'Causa 18% a mais de dano em alvos distantes.' },
  { id: 'sede-do-santuario', kind: 'staff', look: 'staff', name: 'Sede do Santuário', effect: 'killMana', text: 'Cada inimigo derrotado devolve 12% da mana.' },
  { id: 'olhos-da-ruina', kind: 'helmet', name: 'Olhos da Ruína', effect: 'thickSkin', text: 'Com mais de 80% da vida, sofre 20% menos dano.' },
  { id: 'casca-do-rei', kind: 'chest', name: 'Casca do Rei Morto', effect: 'secondWind', text: 'Cada inimigo derrotado recupera 5% da vida.' },
  { id: 'maos-do-oleiro', kind: 'gloves', name: 'Mãos do Oleiro', effect: 'openHand', text: 'A cada cinco acertos de ataque básico, o seguinte é crítico.' },
  { id: 'marcha-longa', kind: 'pants', name: 'Marcha Longa', effect: 'steadyStep', text: 'Fora de combate, a vida se recupera três vezes mais rápido.' },
  { id: 'passos-do-andarilho', kind: 'boots', name: 'Passos do Andarilho', effect: 'swiftDodge', text: 'A esquiva recarrega 25% mais rápido.' },
  { id: 'ultima-chama', kind: 'ring', name: 'Última Chama', effect: 'lastFlame', text: 'Com menos de 35% da vida, causa 20% a mais de dano.' },
  { id: 'vigilia', kind: 'amulet', name: 'Vigília', effect: 'vigil', text: 'Impede um golpe mortal e recupera 30% da vida. Uma vez a cada 2 minutos.' },
] satisfies UniqueDef[]).map((u) => [u.id, u]));
