/** Moradores. O que dizem quando não há missão a tratar, e a loja que têm. */
export interface NpcDef { id: string; name: string; title: string; sprite: string; shop?: 'smith' | 'apothecary'; /** Falas soltas; vale a última cuja missão exigida já foi concluída. */ lines: { after?: string; text: string }[] }

export const NPCS: Record<string, NpcDef> = Object.fromEntries(([
  {
    id: 'maeve', name: 'Maeve', title: 'Anciã de Greenfall', sprite: 'npc-maeve',
    lines: [
      { text: 'A fogueira da vila não se apaga há quarenta anos. Enquanto ela arder, você tem para onde voltar.' },
      { after: 'q-goblins', text: 'As noites andam mais quietas. Não confio em noites quietas.' },
      { after: 'q-aldric', text: 'Conheci Aldric menino. Obrigada por deixá-lo descansar.' },
    ],
  },
  {
    id: 'bram', name: 'Bram', title: 'Ferreiro', sprite: 'npc-bram', shop: 'smith',
    lines: [{ text: 'Compro o que você não usa e vendo o que presta. Não me peça desconto.' }, { after: 'q-aldric', text: 'Aquela espada… quem a forjou sabia mais do que eu. Isso me tira o sono.' }],
  },
  {
    id: 'ilda', name: 'Ilda', title: 'Boticária', sprite: 'npc-ilda', shop: 'apothecary',
    lines: [{ text: 'Vermelho para o sangue, azul para a cabeça. Não misture.' }, { after: 'q-mother', text: 'A água voltou a ficar clara. Já posso ferver ervas sem medo.' }],
  },
  {
    id: 'tobin', name: 'Tobin', title: 'Caçador', sprite: 'npc-tobin',
    lines: [{ text: 'Bicho grande avisa antes de atacar. Olhe o chão, não os dentes.' }, { after: 'q-alpha', text: 'Ainda ouço o uivo dele quando venta do norte. Deve ser só o vento.' }],
  },
  {
    id: 'rowan', name: 'Rowan', title: 'Guarda da estrada', sprite: 'npc-rowan',
    lines: [{ text: 'A estrada para o norte é da Ordem. Ou era, quando havia Ordem.' }, { after: 'q-aldric', text: 'Mandei recado às outras vilas. A estrada do norte está aberta de novo.' }],
  },
  {
    id: 'nessa', name: 'Nessa', title: 'Barqueira do Cais', sprite: 'npc-nessa',
    lines: [
      { text: 'Aqui a gente fala baixo. A água escuta, e às vezes responde.' },
      { after: 'q-ferryman', text: 'O remo dele era mais pesado do que eu lembrava. Fico com ele mesmo assim.' },
      { after: 'q-morvana', text: 'Ontem ouvi sapos. Só sapos. Dormi como pedra.' },
    ],
  },
  {
    id: 'osmar', name: 'Osmar', title: 'Curandeiro', sprite: 'npc-osmar', shop: 'apothecary',
    lines: [
      { text: 'Veneno não espera você ficar valente. Beba a poção de vida: ela corta o que estiver correndo no sangue.' },
      { after: 'q-graves', text: 'Rezo por nomes que não consigo mais ler. Espero que baste.' },
      { after: 'q-morvana', text: 'Ela me ensinou a costurar feridas. Queria que alguém tivesse costurado a dela.' },
    ],
  },
  {
    id: 'dalva', name: 'Dalva', title: 'Ferreira', sprite: 'npc-dalva', shop: 'smith',
    lines: [
      { text: 'Neste brejo o ferro enferruja antes de esfriar. Por isso cobro adiantado.' },
      { after: 'q-silk', text: 'Seda de aranha no cabo, óleo na lâmina. Escreva isso em algum lugar.' },
      { after: 'q-widow', text: 'Já posso ir buscar lenha sem contar os passos de volta.' },
    ],
  },
] satisfies NpcDef[]).map((n) => [n.id, n]));
