import type { ItemKind } from '../../shared/types';

/** Lendários: nome próprio e um efeito que nenhum outro item tem. O mesmo efeito não se acumula. */
export type UniqueEffect = 'bloodCrit' | 'stunPower' | 'crowdHeart' | 'opener' | 'freeCast' | 'emberHits' | 'farShot' | 'killMana' | 'swiftDodge' | 'lastFlame' | 'vigil' | 'thickSkin' | 'secondWind' | 'openHand' | 'steadyStep' | 'venomHits' | 'critFreeze' | 'antivenom' | 'predator' | 'lastLink';
export interface UniqueDef { id: string; kind: ItemKind; name: string; effect: UniqueEffect; text: string; /** Nível de item a partir do qual cai. */ from?: number; /** Só como prêmio de missão: nunca cai. */ prize?: true }

export const UNIQUE = {
  bloodCrit: { damage: 0.5, ms: 5000 },
  stunPower: { damage: 0.2 },
  crowdHeart: { range: 220, perFoe: 0.05, max: 0.2 },
  opener: { above: 0.9, damage: 0.35 },
  freeCast: { every: 5 },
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
  venomHits: { damage: 0.25, ms: 4000 },
  critFreeze: { ms: 700 },
  predator: { damage: 0.12 },
  lastLink: { below: 0.5, reduction: 0.15 },
} as const;

export const UNIQUES: Record<string, UniqueDef> = Object.fromEntries(([
  { id: 'brasa-faminta', kind: 'sword', name: 'Brasa Faminta', effect: 'emberHits', text: 'Os ataques básicos incendeiam o alvo.' },
  { id: 'ultimo-suspiro', kind: 'dagger', name: 'Último Suspiro', effect: 'bloodCrit', text: 'Todo acerto crítico abre uma ferida que sangra.' },
  { id: 'sino-de-cinzas', kind: 'hammer', name: 'Sino de Cinzas', effect: 'stunPower', text: 'Causa 20% a mais de dano em alvos atordoados.' },
  { id: 'ultimo-da-fileira', kind: 'spear', name: 'Último da Fileira', effect: 'crowdHeart', text: 'Causa 5% a mais de dano por inimigo próximo, até 20%.' },
  { id: 'ultimo-horizonte', kind: 'bow', name: 'Último Horizonte', effect: 'farShot', text: 'Causa 18% a mais de dano em alvos distantes.' },
  { id: 'portao-partido', kind: 'crossbow', name: 'Portão Partido', effect: 'opener', text: 'Causa 35% a mais de dano em alvos quase intactos.' },
  { id: 'sede-do-santuario', kind: 'staff', name: 'Sede do Santuário', effect: 'killMana', text: 'Cada inimigo derrotado devolve 12% da mana.' },
  { id: 'livro-sem-nome', kind: 'book', name: 'Livro sem Nome', effect: 'freeCast', text: 'A cada cinco habilidades, a seguinte não gasta mana.' },
  { id: 'olhos-da-ruina', kind: 'helmet', name: 'Olhos da Ruína', effect: 'thickSkin', text: 'Com mais de 80% da vida, sofre 20% menos dano.' },
  { id: 'casca-do-rei', kind: 'chest', name: 'Casca do Rei Morto', effect: 'secondWind', text: 'Cada inimigo derrotado recupera 5% da vida.' },
  { id: 'maos-do-oleiro', kind: 'gloves', name: 'Mãos do Oleiro', effect: 'openHand', text: 'A cada cinco acertos de ataque básico, o seguinte é crítico.' },
  { id: 'marcha-longa', kind: 'pants', name: 'Marcha Longa', effect: 'steadyStep', text: 'Fora de combate, a vida se recupera três vezes mais rápido.' },
  { id: 'passos-do-andarilho', kind: 'boots', name: 'Passos do Andarilho', effect: 'swiftDodge', text: 'A esquiva recarrega 25% mais rápido.' },
  { id: 'ultima-chama', kind: 'ring', name: 'Última Chama', effect: 'lastFlame', text: 'Com menos de 35% da vida, causa 20% a mais de dano.' },
  { id: 'vigilia', kind: 'amulet', name: 'Vigília', effect: 'vigil', text: 'Impede um golpe mortal e recupera 30% da vida. Uma vez a cada 2 minutos.' },
  { id: 'presa-da-viuva', kind: 'dagger', from: 24, name: 'Presa da Viúva', effect: 'venomHits', text: 'Os ataques básicos envenenam. Cada dose se soma, até cinco.' },
  { id: 'lagrima-de-morvana', kind: 'staff', from: 24, name: 'Lágrima de Morvana', effect: 'critFreeze', text: 'Acertos críticos prendem o alvo no lugar por um instante.' },
  { id: 'manto-da-carpideira', kind: 'chest', from: 24, name: 'Manto da Carpideira', effect: 'antivenom', text: 'Nenhum veneno faz efeito em quem o veste.' },
  { id: 'alianca-do-afogado', kind: 'ring', from: 24, name: 'Aliança do Afogado', effect: 'predator', text: 'Causa 12% a mais de dano em alvos envenenados, em chamas, lentos ou sangrando.' },
  { id: 'elo-de-grukk', kind: 'ring', prize: true, name: 'Elo de Grukk', effect: 'lastLink', text: 'Com menos da metade da vida, sofre 15% menos dano.' },
] satisfies UniqueDef[]).map((u) => [u.id, u]));
