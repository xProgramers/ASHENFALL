/** Baús: moedas por nível, poções e quanto a peça acompanha o nível de quem abre. */
export const CHEST = { coins: { base: 12, perLevel: 3 }, potions: 2, span: 4 } as const;
/** Barris: quase sempre vazios ou com trocados. Voltam depois de `everyMs` de jogo. */
export const BARREL = { coins: { chance: 0.55, min: 1, max: 4 }, potion: 0.12, everyMs: 15 * 60000 } as const;
/** Carregar peso: sem correr, e com emboscadas pelo caminho, uma a cada tanto andado. */
export const CARGO = { ambushes: 3, every: 1300, foes: 3, enemy: 'goblin' } as const;
/** Defesa do moinho: `bite` é a vida do filtro que cada geleia tira por segundo quando encosta. */
export const HOLD = { hp: 100, bite: 5, restMs: 5000, leave: 1000, from: [460, 620] } as const;
