/** Uma etapa da conversa. Com várias falas em `text`, elas se alternam a cada visita. */
export interface NpcLine {
  /** Missão que já precisa estar concluída. Entre as etapas alcançadas, vale a última da lista. */
  after?: string;
  /** Só enquanto esta missão está aceita e ainda não foi entregue. Junta-se à etapa, e é dita antes dela. */
  during?: string;
  text: string | string[];
}
/** Moradores. O que dizem quando não há missão a tratar, e a loja que têm. Os do primeiro mapa: docs/13-moradores-do-vale.md. */
export interface NpcDef { id: string; name: string; title: string; sprite: string; shop?: 'smith' | 'apothecary'; lines: NpcLine[] }

export const NPCS: Record<string, NpcDef> = Object.fromEntries(([
  {
    id: 'maeve', name: 'Maeve', title: 'Anciã de Greenfall', sprite: 'npc-maeve',
    lines: [
      {
        text: [
          'A fogueira da vila não se apaga há quarenta anos. Enquanto ela arder, você tem para onde voltar.',
          'São poucas casas e quatro teimosos. Bram cobra, Ilda cura, Tobin some. Eu conto quem voltou.',
          'Passe perto dos marcos de pedra, de todos. De um aceso se vai a outro, e é junto deles que se acorda depois de uma surra.',
        ],
      },
      { during: 'q-orchard', text: 'Tobin pediu ajuda? Conheço esse homem há muitos invernos e nunca ouvi isso dele. Vá antes que ele diga que não pediu.' },
      { during: 'q-mill', text: 'Passei anos reclamando do barulho do moinho. Agora que ele se calou, quem não dorme sou eu.' },
      { during: 'q-quarry', text: 'Bram vai dizer que é só pelo ferro. Deixe que diga. Ferreiro sem ferro fica olhando para as próprias mãos.' },
      {
        after: 'q-slimes', text: [
          'No marco do santuário há doze nomes, onze riscados. O que ficou inteiro é o mais gasto. Alguém passa a mão nele há anos.',
          'Geleia desce pela água, goblin desce da serra. Quando eu era nova, as coisas ruins tinham o trabalho de subir.',
        ],
      },
      {
        after: 'q-goblins', text: [
          'As noites andam mais quietas. Não confio em noites quietas.',
          'Quem paga goblin para ficar na estrada não quer a estrada. Quer que ninguém passe por ela. Não é a mesma coisa.',
        ],
      },
      {
        after: 'q-tower', text: [
          'Achei que o vale estava com azar. Azar não escolhe a estrada, a água e a torre. Alguém quer a gente fechada aqui dentro.',
          'Ilda perguntou do Nuno. Eu disse que ainda não sabia. Ela agradeceu. Quando Ilda agradece, é porque não acreditou.',
        ],
      },
      {
        after: 'q-aldric', text: [
          'Conheci Aldric menino. Obrigada por deixá-lo descansar.',
          'Onze nomes eu chorei na frente de todos. O décimo segundo, só agora, e de porta fechada.',
        ],
      },
    ],
  },
  {
    id: 'bram', name: 'Bram', title: 'Ferreiro', sprite: 'npc-bram', shop: 'smith',
    lines: [
      {
        text: [
          'Vendo o que presta. Compro couro, presa e orelha de goblin. Desconto está em falta.',
          'Peça velha eu não compro. Desmonte na mochila: sai moeda do mesmo jeito e me poupa o desgosto.',
          'Leve três armas, não uma. Enquanto o braço se refaz de uma, a outra já bate. E sim, eu vendo as três.',
        ],
      },
      { during: 'q-slimes', text: 'Geleia? Limpe o aço depois. Se aparecer aqui com lâmina melada, cobro a limpeza.' },
      { during: 'q-orchard', text: 'O Tobin passa a vida atrás de bicho, e os bichos foram parar no pomar dele. Não ria na frente do homem. Eu já ri.' },
      { during: 'q-quarry', text: 'Pressa? Nenhuma. Olho para a estrada do leste porque gosto da vista.' },
      { during: 'q-mill', text: 'Se vir o Nuno, diga que eixo de roda se engraxa. Ele vai dizer que engraxou. Não engraxou.' },
      {
        after: 'q-goblins', text: [
          'Um sujeito de capuz pagando goblin para ficar parado. Eu malho desde cedo e ninguém nunca me fez essa oferta.',
          'Mais orelha de goblin? Compro. Não pergunto de onde veio, e você não pergunta para onde vai.',
        ],
      },
      {
        after: 'q-quarry', text: [
          'Não vou dizer obrigado. Vou dizer que aquela sua fivela estava torta e já não está. Não cobrei. Não se acostume.',
          'Ilda veio reclamar do barulho da forja. Fazia tempo que não reclamava. Bati mais forte.',
        ],
      },
      {
        after: 'q-tower', text: [
          'Querem trancar o vale com corrente do meu ferro. Escolheram mal. O que sai do meu ferro eu sei abrir.',
          'Vai para o norte? Olhe a vitrine antes. Não é conversa de vendedor. Prefiro cobrar de quem volta.',
        ],
      },
      {
        after: 'q-aldric', text: [
          'Aquela espada… quem a forjou sabia mais do que eu. Isso me tira o sono.',
          'Se tiver estilhaço daquela espada, compro. Não é para revender. É para olhar até entender.',
        ],
      },
    ],
  },
  {
    id: 'ilda', name: 'Ilda', title: 'Boticária', sprite: 'npc-ilda', shop: 'apothecary',
    lines: [
      {
        text: [
          'Vermelho para o sangue, azul para a cabeça. Não misture.',
          'Beba no meio da briga, não no fim. A poção age aos poucos, e outra da mesma cor só depois de contar até quinze.',
          'Traga gelatina de musgo. Quase todo remédio meu começa nela. Não pense nisso enquanto bebe.',
        ],
      },
      { during: 'q-slimes', text: 'Sobre geleias: pancada elas absorvem, feitiço elas sentem. Testei os dois. Anote.' },
      { during: 'q-orchard', text: 'Se Tobin estiver mancando, vai dizer que não é nada. É sempre alguma coisa. Mande-o aqui.' },
      { during: 'q-quarry', text: 'Bram não dorme por causa da pedreira. Receitei camomila. Ele quis saber se servia para temperar aço.' },
      { during: 'q-spring', text: "No Olho d'Água, não beba, não lave o rosto, não prove. Sei que dá curiosidade. Em mim também dá." },
      {
        after: 'q-mill', text: [
          'Estou pedindo para ver a língua de quem comeu do pão do Nuno. Já ninguém me dá bom-dia.',
          'Fervo a água, apago o fogo e conto as voltas que ela ainda dá. Não devia dar nenhuma. Anotei sete.',
        ],
      },
      {
        after: 'q-spring', text: [
          'A água está só de passagem pelo vale. Mancha tudo, não pede licença e segue. Já tive parentes assim.',
          'Separei um par de luvas para o Nuno. Ele vai voltar dizendo que não precisa. Teimoso calça o mesmo número que os outros.',
        ],
      },
      {
        after: 'q-tower', text: [
          'Fechar um vale é como apertar um garrote. Funciona por pouco tempo. Depois, a parte presa morre.',
          'Maeve muda de assunto quando chego, desde que você voltou da torre. Conheço o sintoma. Ainda não perguntei a causa.',
        ],
      },
      {
        after: 'q-mother', text: [
          'A água voltou a ficar clara. Já posso ferver ervas sem medo.',
          'Guardei o frasco da Mãe Musgo na prateleira de baixo. Hoje estava na do meio. Anotei.',
        ],
      },
    ],
  },
  {
    id: 'tobin', name: 'Tobin', title: 'Caçador', sprite: 'npc-tobin',
    lines: [
      {
        text: [
          'Bicho grande avisa antes de atacar. Olhe o chão, não os dentes.',
          'Três coisas espantam caça: vento, fogo e o Bram cantando.',
          'Apanhou? Saia de perto e espere. O corpo se ajeita. Bicho sabe disso. Gente esquece.',
        ],
      },
      { during: 'q-mill', text: 'Passei pelo moinho. Nem rato. Rato não larga farinha à toa.' },
      { during: 'q-goblins', text: 'Goblin que foge pisa torto. Esses vieram pisando torto da mata até aqui. Tinha coisa atrás.' },
      {
        after: 'q-orchard', text: [
          'Javali corre reto. Fique na frente de uma pedra e saia na hora. Ele bate, fica tonto. Aí é a sua vez.',
          'Levei maçã azeda para Maeve. Fez careta. Comeu duas antes de eu sair.',
        ],
      },
      {
        after: 'q-casco', text: [
          'Bicho nenhum se acorrenta sozinho. Penso mais nisso do que no tamanho dele.',
          'Bram quer as presas para cabo de faca. Ilda quer coisa pior. Não perguntei.',
        ],
      },
      {
        after: 'q-tower', text: [
          'Lobo não desce por gosto. Desceu, é porque lá em cima está pior. Os goblins só correram primeiro.',
          'Norte, então. Ande contra o vento. E volte. Não gosto de seguir rastro de gente.',
        ],
      },
      {
        after: 'q-alpha', text: [
          'Ainda ouço o uivo dele quando venta do norte. Deve ser só o vento.',
          'A mata voltou a fazer barulho. Barulho miúdo, do bom. Dormi sentado. Ilda diz que ronquei.',
        ],
      },
      {
        after: 'q-aldric', text: [
          'Não conheci esse Aldric. Conheci um cachorro que guardava casa vazia. Ninguém conseguia chamar de volta.',
          'Vi rastro de lobo indo para o norte. Passo largo, sem pressa. Foi aí que acreditei.',
        ],
      },
    ],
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
