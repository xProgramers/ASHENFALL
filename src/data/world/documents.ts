/** Papéis achados pelo caminho. Contam o que aconteceu com o vale; ler é opcional, salvo onde a missão pede. */
export interface DocumentDef { id: string; title: string; author: string; text: string[] }

export const DOCUMENTS: Record<string, DocumentDef> = Object.fromEntries(([
  { id: 'd-marco', title: 'Inscrição do marco', author: 'Entalhada na pedra', text: ['Aqui a Ordem da Brasa jurou guardar o vale.', 'Doze nomes foram gravados abaixo. Onze estão riscados.'] },
  { id: 'd-goblin', title: 'Bilhete amassado', author: 'Letra de criança, ou de goblin', text: ['LOBO COME GOBLIN. GOBLIN SAI DA MATA.', 'HOMEM DE CAPUZ DÁ MOEDA SE GOBLIN FICA NA ESTRADA.', 'GOBLIN FICA NA ESTRADA.'] },
  { id: 'd-cacador', title: 'Diário de um caçador', author: 'Sem assinatura', text: ['Terceira noite. Os lobos não caçam por fome: deixam a carne no chão.', 'Alguma coisa ao norte os empurra para cá. Eles têm mais medo dela do que de mim.'] },
  { id: 'd-ordens', title: 'Ordens com selo rubro', author: 'C.', text: ['Ninguém passa para o norte. Quem insistir, some.', 'O cavaleiro paga em prata velha e não faz perguntas. Também não come, não dorme e não tira o elmo.', 'Melhor assim. Não perguntem vocês também.'] },
  { id: 'd-mineiro', title: 'Conta de mineiro', author: 'Riscada numa tábua', text: ['Dia 1: água verde na galeria de baixo.', 'Dia 4: a água se mexe.', 'Dia 5: perdemos o Otto. A água ficou maior.'] },
  { id: 'd-cronica', title: 'Crônica da Ordem, última folha', author: 'Irmã Edda, escriba', text: ['O rei mandou queimar as vilas para deter a peste. Sir Aldric jurou obedecer ao rei e jurou proteger o vale. Não havia como cumprir os dois.', 'Mandou-nos embora à noite e fechou o portão por dentro.', 'Vimos o clarão da estrada. O vale não queimou. O forte, sim.'] },
  { id: 'd-carta', title: 'Carta nunca enviada', author: 'Aldric', text: ['Maeve,', 'Guardei o vale. É só isso que ainda sei. Já não lembro do quê, nem de quem.', 'Se alguém chegar até aqui, que seja mais forte do que eu.'] },
] satisfies DocumentDef[]).map((d) => [d.id, d]));
