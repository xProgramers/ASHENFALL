import type { ItemKind, RarityId } from '../../shared/types';

export type Objective =
  /** `target`: identificador ou família do inimigo. */
  | { kind: 'kill'; target: string; count: number; text: string }
  | { kind: 'read'; document: string; text: string }
  | { kind: 'visit'; place: string; text: string }
  | { kind: 'talk'; npc: string; text: string }
  /** Mexer num objeto de missão (`SPOTS`) com a tecla G. */
  | { kind: 'use'; spot: string; text: string }
  /** Levar até o morador o que foi pego no objetivo `use` anterior, sem correr e sob ataque. */
  | { kind: 'deliver'; npc: string; text: string }
  /** Seguir um rastro (`TRAILS`), ponto a ponto. */
  | { kind: 'trail'; trail: string; count: number; text: string }
  /** Defender um objeto de tantas ondas. */
  | { kind: 'hold'; spot: string; waves: { enemy: string; count: number }[][]; text: string };

export interface QuestDef {
  id: string; title: string;
  /** Nível indicado; também define a recompensa. */
  level: number;
  giver: string; /** Quem recebe; sem ele, é o próprio `giver`. */ receiver?: string;
  requires?: string[];
  /** Contrato: pode ser aceito de novo. */
  repeat?: boolean;
  /** Missão que esta fecha: só se faz uma das duas. */
  rival?: string;
  /** Enquanto ela corre, quem nasce nesta área vem com este nível, mesmo que tenha sido vencido há pouco. */
  duel?: { area: string; level: number; /** Multiplica a vida. */ hp: number };
  /** Depois de concluída, esta área do mapa da missão fica com tantos a menos. */
  eases?: { area: string; less: number; text: string };
  objectives: Objective[];
  offer: string; during: string; done: string;
  /** `xp`: fração do que falta para subir no nível indicado. */
  reward: { coins: number; xp: number; potions?: number; gear?: { kinds: ItemKind[] | 'weapon'; rarity: RarityId; /** Peça com nome e efeito próprios (`UNIQUES`). */ unique?: string } };
  /** Onde procurar, para o mapa e o rastreador. */
  where: { map: string; place?: string };
}

export const QUESTS: Record<string, QuestDef> = Object.fromEntries(([
  /* ---------- Vale de Greenfall: a história está em docs/12-historia-do-vale.md ---------- */
  {
    id: 'q-slimes', title: 'Água turva', level: 2, giver: 'maeve', where: { map: 'greenfall-01', place: 'santuario' },
    objectives: [{ kind: 'kill', target: 'slime', count: 6, text: 'Geleias de musgo derrotadas' }, { kind: 'read', document: 'd-marco', text: 'Ler o marco do santuário' }],
    offer: 'As geleias desceram com a água e pararam no santuário. Limpe o lugar antes que cheguem ao poço. E leia o marco, já que vai estar lá. Quase ninguém lê.',
    during: 'Siga o caminho que sobe da vila para o norte, até as pedras antigas. O marco fica no meio delas.',
    done: 'Onze riscados, sim. Conto toda vez que passo por lá, e dá sempre onze. Hoje me preocupa mais saber de onde vêm as geleias. Fique com isto.',
    reward: { coins: 30, xp: 0.5, potions: 2, gear: { kinds: ['chest'], rarity: 'common' } },
  },
  {
    id: 'q-orchard', title: 'Maçãs azedas', level: 3, giver: 'tobin', where: { map: 'greenfall-01', place: 'pomar' },
    objectives: [{ kind: 'kill', target: 'boar', count: 6, text: 'Javalis derrotados' }, { kind: 'read', document: 'd-pomar', text: 'Ver o que há de errado no pomar' }],
    offer: 'Os javalis tomaram o meu pomar. Não tocam nas maçãs, e nisso dou razão a eles. Mas javali que não come está fugindo de alguma coisa. Tire-os de lá e olhe em volta.',
    during: 'Passe o santuário e siga a trilha para o norte, sem cruzar o riacho. Procure a cerca e as árvores em fila.',
    done: 'Prata por este pomar? Nem eu pagaria, e fui eu que plantei. Quem oferece tanto por maçã azeda não quer a maçã. Tome, isto serve nos pés.',
    reward: { coins: 40, xp: 0.4, gear: { kinds: ['boots'], rarity: 'common' } },
  },
  {
    id: 'q-mill', title: 'A roda parada', level: 4, giver: 'ilda', requires: ['q-slimes'], where: { map: 'greenfall-01', place: 'moinho' },
    objectives: [{ kind: 'read', document: 'd-moinho', text: 'Descobrir o que houve com o moleiro' }, { kind: 'kill', target: 'slime', count: 8, text: 'Geleias derrotadas' }],
    offer: 'Há nove dias não chega farinha do moinho, e a água que desce de lá mancha os meus panos. Nuno é teimoso, mas não é de sumir. Vá ver. Se ele estiver verde, não encoste.',
    during: 'O moinho fica ao norte, depois do pomar de Tobin. Nuno anota tudo o que vende. Procure o caderno ao lado da casa.',
    done: 'Vendeu metade da farinha verde. Preciso saber quem comeu pão. E se ele subiu atrás da água, a doença vem de mais acima. Use luvas da próxima vez.',
    reward: { coins: 55, xp: 0.4, potions: 4, gear: { kinds: ['gloves'], rarity: 'uncommon' } },
  },
  {
    id: 'q-goblins', title: 'Fogueiras do outro lado', level: 5, giver: 'maeve', requires: ['q-slimes'], where: { map: 'greenfall-01', place: 'acampamento' },
    objectives: [{ kind: 'kill', target: 'goblin', count: 10, text: 'Goblins derrotados' }, { kind: 'read', document: 'd-goblin', text: 'Descobrir por que vieram' }],
    offer: 'Goblins nunca acamparam tão perto. Passe a ponte, espante-os e procure entender o que os tirou da mata.',
    during: 'Siga a estrada para nordeste, atravesse a ponte e continue para leste. Eles escrevem, sabia? Mal, mas escrevem.', done: 'Um homem de capuz pagando goblins… Isso é pior do que goblins.',
    reward: { coins: 70, xp: 0.5, potions: 1, gear: { kinds: 'weapon', rarity: 'uncommon' } },
  },
  {
    id: 'q-trail', title: 'Passo de gente', level: 6, giver: 'tobin', requires: ['q-orchard', 'q-goblins'], where: { map: 'greenfall-01', place: 'pomar' },
    objectives: [{ kind: 'trail', trail: 'capuz', count: 12, text: 'Seguir as pegadas' }, { kind: 'read', document: 'd-rastro', text: 'Ver o que havia no fim delas' }],
    offer: 'Tem pegada de bota no meu pomar. Sola nova, passo curto, uma mão sempre na cerca. Não é caçador, e daqui ninguém compra bota nova. Siga. Eu olho rastro de bicho. De gente, prefiro que seja você.',
    during: 'Começa na beira do pomar, do lado de baixo. Olhe o chão e não corra: quem corre perde a próxima. Onde uma acaba, a outra já aparece.',
    done: 'Duas remessas por noite, e a gente dormindo. Ele contou as casas, contou as portas e errou na conta do Bram. Fique com o anel. Achei numa armadilha. O dono não voltou.',
    reward: { coins: 60, xp: 0.2, gear: { kinds: ['ring'], rarity: 'uncommon' } },
  },
  {
    id: 'q-quarry', title: 'Ferro de outro dono', level: 6, giver: 'bram', requires: ['q-goblins'], where: { map: 'greenfall-01', place: 'pedreira' },
    objectives: [{ kind: 'kill', target: 'goblin', count: 10, text: 'Goblins derrotados' }, { kind: 'read', document: 'd-pedreira', text: 'Saber para quem eles cavam' }],
    offer: 'Os goblins tomaram a pedreira, com o meu ferro dentro. Goblin não forja, não constrói e não paga. Alguém está usando esse ferro. Tire-os de lá e me diga quem.',
    during: 'Passe o acampamento e siga a estrada para leste, até as rochas. Eles deixam tudo perto da fogueira, até as contas.',
    done: 'Corrente para fechar estrada. Com o meu ferro, e batida por gente que não sabe bater. Não decidi o que me ofende mais. Leve este elmo. É trabalho honesto.',
    reward: { coins: 75, xp: 0.45, gear: { kinds: ['helmet'], rarity: 'uncommon' } },
  },
  {
    id: 'q-iron', title: 'Peso de volta', level: 7, giver: 'bram', requires: ['q-quarry'], where: { map: 'greenfall-01', place: 'pedreira' },
    objectives: [{ kind: 'use', spot: 'ferro', text: 'Pegar o ferro na pedreira' }, { kind: 'deliver', npc: 'bram', text: 'Levar o ferro até Bram' }],
    offer: 'Sobrou uma carga do meu ferro na pedreira, já amarrada. Traga. Com ela nas costas você não corre nem passa pelos marcos, e goblin sente cheiro de ferro de longe. Não vou fingir que é passeio.',
    during: 'Fica perto da fogueira da pedreira. Se cair pelo caminho, eles levam a carga de volta para lá. Então não caia.',
    done: 'Pesei. Está tudo aqui, e você também. Com isto dá para mexer no que você já usa: traga a peça, o material e as moedas. Peça boa não se troca, se melhora.',
    reward: { coins: 70, xp: 0.2, gear: { kinds: ['boots'], rarity: 'uncommon' } },
  },
  {
    id: 'q-spring', title: 'Água com inquilino', level: 7, giver: 'ilda', requires: ['q-mill'], where: { map: 'greenfall-01', place: 'nascente' },
    objectives: [{ kind: 'read', document: 'd-nascente', text: 'Seguir o rastro do moleiro' }, { kind: 'kill', target: 'slime-spitter', count: 3, text: 'Geleias da gruta derrotadas' }, { kind: 'kill', target: 'slime', count: 8, text: 'Geleias derrotadas, ao todo' }],
    offer: "Fervi a água três vezes e ela ainda se mexe. Isso já não é sujeira, é inquilino. Suba até o Olho d'Água e veja onde começa. Nuno foi para lá e não voltou.",
    during: 'Do moinho, continue para o norte até o círculo de pedras. As que cospem são de gruta: vivem no escuro. Não deviam estar ao sol.',
    done: 'Então a água só passa por aqui. Já vem doente do norte, por baixo da pedra. E Nuno foi à torre avisar a guarda. Que guarda? Ponha isto no pescoço e não perca.',
    reward: { coins: 80, xp: 0.45, potions: 3, gear: { kinds: ['amulet'], rarity: 'uncommon' } },
  },
  {
    id: 'q-hold', title: 'Uma noite de farinha', level: 8, giver: 'ilda', requires: ['q-spring'], where: { map: 'greenfall-01', place: 'moinho' },
    objectives: [{ kind: 'hold', spot: 'filtro', waves: [[{ enemy: 'slime', count: 3 }], [{ enemy: 'slime', count: 3 }, { enemy: 'slime-spitter', count: 1 }], [{ enemy: 'slime', count: 4 }, { enemy: 'slime-spitter', count: 2 }]], text: 'Ondas de geleias detidas no moinho' }],
    offer: 'Não curo a água, mas posso coar o que chega ao moinho. Carvão, areia e um barril. Falta alguém que fique ao lado enquanto assenta. As geleias vão odiar, e vão dizer isso de perto.',
    during: 'Monte o filtro junto à casa do moinho e não saia de perto. Elas vão nele, não em você. Se quebrar, há barril de sobra: comece de novo.',
    done: 'Saiu branca. Farinha branca, depois de três semanas. Fiz um pão e não deixei ninguém agradecer. Leve esta veste. Aguenta respingo, e agora eu sei que você precisa.',
    reward: { coins: 80, xp: 0.2, potions: 4, gear: { kinds: ['chest'], rarity: 'uncommon' } },
  },
  {
    id: 'q-casco', title: 'Casco-Rachado', level: 8, giver: 'tobin', receiver: 'bram', requires: ['q-orchard'], where: { map: 'greenfall-01', place: 'casco' },
    objectives: [{ kind: 'kill', target: 'boar-old', count: 1, text: 'Casco-Rachado derrotado' }, { kind: 'read', document: 'd-casco', text: 'Descobrir por que ele tilinta' }],
    offer: 'Tem um javali do tamanho de uma carroça no canto sudeste do vale. Quando anda, tilinta. Bicho não tilinta. Derrube-o e leve a Bram o que ele arrasta.',
    // Enquanto a missão corre, quem fala dela é quem recebe.
    during: 'Tobin me contou. Cruze o pasto e a lagoa, sempre para leste, até a terra virar lama. Ele corre em linha reta: fique com uma pedra às costas e saia da frente.',
    done: 'Este elo saiu do meu ferro. Torto, mas saiu. Prenderam um bicho desses para puxar pedra? Mereceram. O couro dá umas calças. Diga a Tobin que ele não exagerou.',
    reward: { coins: 90, xp: 0.4, gear: { kinds: ['pants'], rarity: 'rare' } },
  },
  /* Duas missões, uma escolha: aceitar uma fecha a outra, e a torre muda conforme a que foi feita. */
  {
    id: 'q-arrows', title: 'Cortar as flechas', level: 9, giver: 'tobin', requires: ['q-trail', 'q-quarry'], rival: 'q-food', where: { map: 'greenfall-01', place: 'arvoredo' },
    eases: { area: 'torre-arco', less: 1, text: 'Um arqueiro a menos na Torre Caída' },
    objectives: [{ kind: 'use', spot: 'flechas', text: 'Queimar a remessa de flechas' }, { kind: 'kill', target: 'goblin', count: 5, text: 'Goblins da escolta derrotados' }],
    offer: 'Duas remessas para a torre, na mesma noite. Só dá tempo de uma. Pelo arvoredo vão as flechas, com goblins em volta. Queime, e sobra um arqueiro só lá em cima.',
    during: 'Arvoredo Partido, perto da barraca. Siga a estrada do norte e vire para leste. Fogo primeiro, conversa depois.',
    done: 'Vi a fumaça daqui. A comida passou, então eles comem bem e atiram mal. Tome esta arma. Era do meu irmão, e ele atirava pior.',
    reward: { coins: 90, xp: 0.2, gear: { kinds: 'weapon', rarity: 'rare' } },
  },
  {
    id: 'q-food', title: 'Cortar a comida', level: 9, giver: 'tobin', requires: ['q-trail', 'q-quarry'], rival: 'q-arrows', where: { map: 'greenfall-01', place: 'serra' },
    eases: { area: 'torre', less: 2, text: 'Dois bandidos a menos na Torre Caída' },
    objectives: [{ kind: 'use', spot: 'comida', text: 'Espalhar a remessa de comida' }, { kind: 'kill', target: 'wolf', count: 5, text: 'Lobos atraídos pelo cheiro derrotados' }],
    offer: 'A outra remessa vai pelo pé da serra: carne e pão, com lobo atrás do cheiro. Sem comida, metade do bando desce e não volta. Mas aí as flechas passam. Escolha você.',
    during: 'Pé da Serra, no alto da estrada do leste. Espalhe tudo e saia de perto. Os lobos não vão esperar você terminar.',
    done: 'Dois desceram a estrada hoje cedo, de mãos vazias e barriga também. Flecha eles têm de sobra. Leve estas calças. São de couro grosso, e você vai querer couro grosso.',
    reward: { coins: 90, xp: 0.2, gear: { kinds: ['pants'], rarity: 'rare' } },
  },
  {
    id: 'q-tower', title: 'A torre sem fumaça', level: 10, giver: 'maeve', requires: ['q-goblins', 'q-quarry'], where: { map: 'greenfall-01', place: 'torre' },
    objectives: [{ kind: 'visit', place: 'torre', text: 'Chegar à Torre Caída' }, { kind: 'kill', target: 'bandit', count: 8, text: 'Bandidos derrotados' }, { kind: 'read', document: 'd-torre', text: 'Achar o livro da guarda' }],
    offer: 'A torre de vigia está vazia desde que a Ordem se foi. Agora sobe pedra para lá, e não sai fumaça nenhuma. Quem conserta uma torre e esconde o fogo? Traga o que estiver escrito.',
    during: 'Fica no canto nordeste do vale, depois da Colina das Lanças. Há arqueiros no fundo das ruínas. Não deixe que eles escolham a distância.',
    done: 'Nuno, o moleiro. Hoje não conto a Ilda. Alguém quer o vale fechado, e as ordens descem do norte. Vá antes da lua nova e procure Rowan, na estrada. Ele ainda responde quando escrevo.',
    reward: { coins: 125, xp: 0.45, potions: 3, gear: { kinds: 'weapon', rarity: 'rare' } },
  },
  {
    id: 'q-grukk', title: 'O dono da ponte', level: 12, giver: 'bram', receiver: 'maeve', requires: ['q-tower'], where: { map: 'greenfall-01', place: 'bosque' }, duel: { area: 'bosque-chefe', level: 12, hp: 1.5 },
    objectives: [{ kind: 'kill', target: 'goblin-captain', count: 1, text: 'Grukk, o capitão, derrotado' }, { kind: 'visit', place: 'bosque', text: 'Entrar no Bosque da Lenha' }],
    offer: 'Você vai para o norte, e Grukk sabe. Ficou com o resto da corrente e fechou o Bosque da Lenha. No dia em que você sair, ele passa a ponte. Derrube-o antes, ou não haverá vila para onde voltar.',
    // Quem fala dela enquanto corre é quem recebe.
    during: 'Bosque da Lenha, depois da ponte, no fim da estrada que desce. Ele gasta metade da força e então muda: corre de cabeça baixa. Fique com uma árvore às costas e saia da frente.',
    done: 'Hoje atravessei a ponte sozinha, só para ver se dava. Dava. Bram fez um anel do elo que Grukk usava. O vale está de pé. Agora vá para o norte, e volte para contar.',
    reward: { coins: 150, xp: 0.3, potions: 4, gear: { kinds: ['ring'], rarity: 'epic', unique: 'elo-de-grukk' } },
  },
  {
    id: 'q-boars', title: 'Lavoura revirada', level: 8, giver: 'tobin', requires: ['q-goblins'], where: { map: 'greenfall-02', place: 'campos' },
    objectives: [{ kind: 'kill', target: 'boar', count: 8, text: 'Javalis derrotados' }],
    offer: 'Os javalis desceram para os campos e não deixam ninguém colher. Quando um deles raspar o chão, saia da frente. Se houver uma pedra atrás de você, melhor ainda.',
    during: 'Os campos ficam ao norte da vila.', done: 'Ouvi um bater na cerca daqui. Bom trabalho.',
    reward: { coins: 90, xp: 0.45, gear: { kinds: ['boots', 'gloves'], rarity: 'uncommon' } },
  },
  {
    id: 'q-alpha', title: 'Presa-Cinza', level: 11, giver: 'tobin', requires: ['q-boars'], where: { map: 'greenfall-02', place: 'toca' },
    objectives: [{ kind: 'kill', target: 'wolf', count: 10, text: 'Lobos derrotados' }, { kind: 'kill', target: 'wolf-alpha', count: 1, text: 'Presa-Cinza derrotado' }],
    offer: 'Tem um lobo grande demais na mata. Os outros obedecem a ele. Quando ele uivar, já é tarde: acabe com os que chegarem primeiro.',
    during: 'A toca fica no fundo da mata, a oeste dos campos.', done: 'Então ele sangrava. Eu já começava a duvidar.',
    reward: { coins: 140, xp: 0.5, gear: { kinds: ['pants', 'chest'], rarity: 'rare' } },
  },
  {
    id: 'q-bandits', title: 'O homem de capuz', level: 13, giver: 'rowan', requires: ['q-goblins'], where: { map: 'greenfall-02', place: 'covil' },
    objectives: [{ kind: 'kill', target: 'bandit', count: 12, text: 'Bandidos derrotados' }, { kind: 'read', document: 'd-ordens', text: 'Encontrar as ordens do bando' }],
    offer: 'Bandidos com o mesmo selo, na mesma estrada, há um mês. Alguém paga por isso. Quero saber quem.',
    during: 'O covil fica a leste dos campos, no pé da serra. Os arqueiros fogem se você chegar perto; aproveite as árvores.', done: 'Um cavaleiro que não tira o elmo, no forte velho. Eu esperava que fosse outra coisa.',
    reward: { coins: 160, xp: 0.5, gear: { kinds: ['helmet', 'ring'], rarity: 'rare' } },
  },
  {
    id: 'q-mother', title: 'O que cresceu no escuro', level: 15, giver: 'ilda', requires: ['q-slimes', 'q-boars'], where: { map: 'greenfall-03', place: 'lago' },
    objectives: [{ kind: 'read', document: 'd-mineiro', text: 'Saber o que houve com os mineiros' }, { kind: 'kill', target: 'slime-mother', count: 1, text: 'Mãe Musgo derrotada' }],
    offer: 'A água do poço vem da gruta, e a água da gruta está viva. Alguém precisa descer até a nascente. Leve luz e leve poções.',
    during: 'A entrada da gruta fica a nordeste dos campos. A nascente é lá no fundo.', done: 'Guardei um frasco dela. Não me olhe assim.',
    reward: { coins: 190, xp: 0.5, potions: 5, gear: { kinds: ['amulet'], rarity: 'rare' } },
  },
  {
    id: 'q-shields', title: 'O portão do norte', level: 17, giver: 'rowan', requires: ['q-bandits'], where: { map: 'greenfall-04', place: 'portao' },
    objectives: [{ kind: 'visit', place: 'portao', text: 'Alcançar o portão do forte' }, { kind: 'kill', target: 'bandit-shield', count: 8, text: 'Escudeiros derrotados' }, { kind: 'read', document: 'd-cronica', text: 'Encontrar a crônica da Ordem' }],
    offer: 'Se há um cavaleiro no forte, ele tem escudeiros. De frente não adianta: dê a volta, ou espere o golpe deles.',
    during: 'O forte fica no fim da estrada, ao norte dos campos.', done: 'Aldric. Meu pai serviu com ele. Dizem que morreu guardando este vale… e parece que ainda guarda.',
    reward: { coins: 230, xp: 0.45, gear: { kinds: 'weapon', rarity: 'rare' } },
  },
  {
    id: 'q-aldric', title: 'O Juramento Partido', level: 20, giver: 'maeve', requires: ['q-shields'], where: { map: 'greenfall-04', place: 'salao' },
    objectives: [{ kind: 'kill', target: 'aldric', count: 1, text: 'Sir Aldric derrotado' }],
    offer: 'Ele jurou proteger o vale e jurou obedecer ao rei. Quando os dois juramentos se chocaram, algo nele se partiu e continuou de pé. Dê a ele o fim que ninguém lhe deu.',
    during: 'Vá descansado, com poções e com a melhor arma que tiver. Olhe para o chão: ele avisa antes de bater.', done: 'Acabou, então. A Ordem da Brasa tem onze nomes riscados e um que merece ficar.',
    reward: { coins: 500, xp: 0.6, gear: { kinds: 'weapon', rarity: 'epic' } },
  },
  {
    id: 'c-goblins', title: 'Contrato: goblins', level: 6, giver: 'bram', requires: ['q-goblins'], repeat: true, where: { map: 'greenfall-01', place: 'acampamento' },
    objectives: [{ kind: 'kill', target: 'goblin', count: 12, text: 'Goblins derrotados' }],
    offer: 'Eles sempre voltam. O pagamento também.', during: 'Do outro lado da ponte, como sempre.', done: 'Contei doze. Aqui está.', reward: { coins: 60, xp: 0.2, potions: 1 },
  },
  {
    id: 'c-slimes', title: 'Contrato: água coada', level: 5, giver: 'ilda', requires: ['q-mill'], repeat: true, where: { map: 'greenfall-01', place: 'moinho' },
    objectives: [{ kind: 'kill', target: 'slime', count: 12, text: 'Geleias derrotadas' }],
    offer: 'Preciso de gelatina fresca e de menos geleias. Por sorte, é o mesmo serviço.', during: 'No moinho, ao norte do pomar. Ou onde a água estiver olhando para você.', done: 'Doze, e nenhuma grudou em você. Está aprendendo.', reward: { coins: 50, xp: 0.2, potions: 3 },
  },
  {
    id: 'c-wolves', title: 'Contrato: lobos', level: 11, giver: 'tobin', requires: ['q-alpha'], repeat: true, where: { map: 'greenfall-02', place: 'toca' },
    objectives: [{ kind: 'kill', target: 'wolf', count: 12, text: 'Lobos derrotados' }],
    offer: 'A mata aguenta alguns lobos. Não tantos assim.', during: 'Na mata, a oeste dos campos.', done: 'Assim está melhor.', reward: { coins: 95, xp: 0.2, potions: 1 },
  },
  {
    id: 'c-bandits', title: 'Contrato: estrada segura', level: 16, giver: 'rowan', requires: ['q-bandits'], repeat: true, where: { map: 'greenfall-04', place: 'portao' },
    objectives: [{ kind: 'kill', target: 'bandit', count: 14, text: 'Bandidos derrotados' }],
    offer: 'Enquanto houver selo rubro na estrada, há prata para quem trouxer.', during: 'No covil ou no forte, tanto faz.', done: 'A estrada agradece.', reward: { coins: 140, xp: 0.2, potions: 2 },
  },
  {
    id: 'c-gel', title: 'Contrato: nascente limpa', level: 14, giver: 'ilda', requires: ['q-mother'], repeat: true, where: { map: 'greenfall-03', place: 'lago' },
    objectives: [{ kind: 'kill', target: 'slime', count: 14, text: 'Geleias derrotadas' }],
    offer: 'Elas brotam de novo a cada chuva. Pago em poções, se preferir. Não, não é para escolher.', during: 'Na gruta. Leve um pano para o rosto.', done: 'Obrigada. O poço também agradece.', reward: { coins: 80, xp: 0.2, potions: 4 },
  },
  /* ---------- Mourning ---------- */
  {
    id: 'q-rift', title: 'A fenda no salão', level: 20, giver: 'maeve', receiver: 'nessa', requires: ['q-aldric'], where: { map: 'mourning-01', place: 'cais' },
    objectives: [{ kind: 'visit', place: 'cais', text: 'Atravessar a fenda e achar gente viva' }],
    offer: 'Atrás do obelisco do salão a parede se abriu, e do outro lado cheira a água parada. Aldric não guardava só o vale: guardava essa porta. Veja aonde ela dá, e se alguém aí precisa de ajuda.',
    during: 'A fenda fica no salão do forte, à esquerda do obelisco. Siga a estrada até ver luz.', done: 'Do vale? Pela fenda? Então ela abre para os dois lados. Sente-se longe da água e coma alguma coisa.',
    reward: { coins: 260, xp: 0.35, potions: 4 },
  },
  {
    id: 'q-toads', title: 'O que coaxa à noite', level: 22, giver: 'nessa', requires: ['q-rift'], where: { map: 'mourning-01', place: 'brejo' },
    objectives: [{ kind: 'kill', target: 'toad', count: 10, text: 'Sapos bexiguentos derrotados' }],
    offer: 'Os sapos incharam depois que a água subiu. Pegam barco pela corda, com a língua. Se um deles abrir a boca na sua direção, saia da linha.',
    during: 'O brejo fica a sudoeste do cais, saindo da estrada.', done: 'Contei dez a menos no coro. Obrigada.',
    reward: { coins: 300, xp: 0.45, potions: 2, gear: { kinds: ['boots', 'gloves'], rarity: 'rare' } },
  },
  {
    id: 'q-king', title: 'Papo-Velho', level: 24, giver: 'dalva', requires: ['q-toads'], where: { map: 'mourning-01', place: 'brejo' },
    objectives: [{ kind: 'kill', target: 'toad-king', count: 1, text: 'Papo-Velho derrotado' }],
    offer: 'Tem um sapo que engoliu minha bigorna. Não estou brincando. Traga a paz de volta ao meu ofício e eu faço por merecer.',
    during: 'No fundo do brejo, a oeste da estrada. Quando ele inchar, afaste-se.', done: 'A bigorna está inteira. Fede, mas está inteira.',
    reward: { coins: 340, xp: 0.4, gear: { kinds: 'weapon', rarity: 'rare' } },
  },
  {
    id: 'q-silk', title: 'Fio que não quebra', level: 25, giver: 'dalva', requires: ['q-rift'], where: { map: 'mourning-01', place: 'fios' },
    objectives: [{ kind: 'kill', target: 'spider', count: 12, text: 'Aranhas derrotadas' }],
    offer: 'Seda de aranha segura lâmina melhor que couro. O problema é a dona da seda. As pálidas prendem seus pés de longe: comece por elas.',
    during: 'Pegue a estrada do leste, até a mata cheia de fios.', done: 'Olhe esse brilho. Dá para pendurar um boi.',
    reward: { coins: 360, xp: 0.45, gear: { kinds: ['chest', 'pants'], rarity: 'rare' } },
  },
  {
    id: 'q-village', title: 'Casas com água até a porta', level: 27, giver: 'osmar', requires: ['q-toads'], where: { map: 'mourning-02', place: 'praca' },
    objectives: [{ kind: 'kill', target: 'drowned', count: 10, text: 'Afogados postos para descansar' }, { kind: 'read', document: 'd-diario', text: 'Achar notícia das crianças da vila' }],
    offer: 'Morei naquela vila. Uma febre levou as crianças, e depois a água levou o resto. Mas eles andam. Dê descanso a quem encontrar e procure saber o que houve com os pequenos.',
    during: 'A vila fica ao norte do cais. Eles são lentos, mas não param quando você bate.', done: 'Morvana… Ela curava os meus doentes. Eu achei que ela tinha fugido.',
    reward: { coins: 420, xp: 0.5, potions: 4, gear: { kinds: ['helmet', 'amulet'], rarity: 'rare' } },
  },
  {
    id: 'q-graves', title: 'Quarenta e uma covas', level: 29, giver: 'osmar', requires: ['q-village'], where: { map: 'mourning-02', place: 'covas' },
    objectives: [{ kind: 'kill', target: 'bone', count: 12, text: 'Ossadas derrotadas' }, { kind: 'read', document: 'd-registro', text: 'Encontrar o registro do coveiro' }],
    offer: 'O cemitério foi aberto por dentro. Se o coveiro anotou alguma coisa, preciso ler. Os guerreiros antigos levantaram primeiro: cuidado com quem ainda lembra como se usa uma espada.',
    during: 'O cemitério fica a oeste da praça.', done: 'Quarenta e uma. Eu benzi todas. Não serviu de nada.',
    reward: { coins: 460, xp: 0.45, gear: { kinds: 'weapon', rarity: 'rare' } },
  },
  {
    id: 'q-ferryman', title: 'O remo do meu pai', level: 30, giver: 'nessa', requires: ['q-village'], where: { map: 'mourning-02', place: 'moinho' },
    objectives: [{ kind: 'kill', target: 'ferryman', count: 1, text: 'O Barqueiro Afogado derrotado' }],
    offer: 'Meu pai atravessava os mortos. Um dia voltou no barco sem ninguém remando. Ainda cobra passagem de quem chega perto da nossa casa. Não consigo fazer isso eu mesma.',
    during: 'A casa fica a nordeste da vila, depois da rua leste.', done: 'Ele sorriu? Não, não responda. Deixe eu achar que sim.',
    reward: { coins: 520, xp: 0.45, gear: { kinds: ['ring'], rarity: 'epic' } },
  },
  {
    id: 'q-urda', title: 'O caldo de Urda', level: 32, giver: 'osmar', requires: ['q-graves'], where: { map: 'mourning-03', place: 'cabana' },
    objectives: [{ kind: 'read', document: 'd-receita', text: 'Encontrar a receita de Urda' }, { kind: 'kill', target: 'urda', count: 1, text: 'Anciã Urda derrotada' }],
    offer: 'Urda vende veneno a quem pede remédio, e Morvana é a melhor freguesa. Se soubermos o que ela prepara, saberemos o que há na cripta. A poça no chão ferve antes de queimar: olhe onde pisa.',
    during: 'A cabana fica no sul da mata das teias, depois do poço.', done: 'Algo que faça os filhos dormirem. Ela não quer um exército. Quer silêncio.',
    reward: { coins: 560, xp: 0.45, potions: 5, gear: { kinds: ['amulet', 'helmet'], rarity: 'epic' } },
  },
  {
    id: 'q-widow', title: 'A teia do tamanho de uma porta', level: 34, giver: 'dalva', requires: ['q-silk', 'q-ferryman'], where: { map: 'mourning-03', place: 'ninho' },
    objectives: [{ kind: 'kill', target: 'widow', count: 1, text: 'A Viúva de Mourning derrotada' }],
    offer: 'Meu marido foi buscar lenha no outono. A lenha voltou, trazida pela enchente. Chamam aquela coisa de Viúva. Acho o nome uma falta de respeito com as outras.',
    during: 'No fundo da mata, a nordeste. Mate os filhotes antes que cerquem você.', done: 'Então acabou. Vou acender a forja mais cedo amanhã.',
    reward: { coins: 620, xp: 0.45, gear: { kinds: 'weapon', rarity: 'epic' } },
  },
  {
    id: 'q-crypt', title: 'Degraus para baixo', level: 37, giver: 'osmar', requires: ['q-urda'], where: { map: 'mourning-04', place: 'nave' },
    objectives: [{ kind: 'visit', place: 'nave', text: 'Entrar na cripta' }, { kind: 'kill', target: 'bone-captain', count: 1, text: 'O Capitão sem Nome derrotado' }, { kind: 'read', document: 'd-ordem', text: 'Descobrir a quem Morvana servia' }],
    offer: 'O Segundo Santuário fica debaixo da vila, e a cripta foi construída em volta dele. Um capitão guarda a descida. Traga qualquer papel com o selo da Ordem dos Magos.',
    during: 'A entrada fica ao norte da vila, entre as estátuas. Leve poções: lá embaixo ninguém enxerga longe.', done: 'Cinco Santuários. Aldric no primeiro, ela no segundo. Então há mais três portas como aquela.',
    reward: { coins: 700, xp: 0.45, gear: { kinds: ['chest', 'pants'], rarity: 'epic' } },
  },
  {
    id: 'q-morvana', title: 'A Mãe do Pranto', level: 40, giver: 'osmar', requires: ['q-crypt', 'q-widow'], where: { map: 'mourning-04', place: 'altar' },
    objectives: [{ kind: 'kill', target: 'morvana', count: 1, text: 'Morvana derrotada' }],
    offer: 'Ela perdeu todos os que tentou salvar e não aceitou a conta. Não vá com raiva. Vá com pressa: cada noite dela é mais uma noite deles acordados.',
    during: 'No altar, no fundo da cripta. Quando ela chorar, saia de baixo. Quando ela gritar, saia de perto.', done: 'O cemitério amanheceu fechado. Quarenta e uma covas, todas quietas. Obrigado.',
    reward: { coins: 1200, xp: 0.55, gear: { kinds: 'weapon', rarity: 'epic' } },
  },
  {
    id: 'c-toads', title: 'Contrato: corda limpa', level: 23, giver: 'nessa', requires: ['q-toads'], repeat: true, where: { map: 'mourning-01', place: 'brejo' },
    objectives: [{ kind: 'kill', target: 'toad', count: 12, text: 'Sapos derrotados' }],
    offer: 'Perdi mais dois barcos esta semana. Pago por língua cortada.', during: 'No brejo, ou onde houver lama.', done: 'Agora a corda dura até a lua cheia.', reward: { coins: 200, xp: 0.2, potions: 2 },
  },
  {
    id: 'c-spiders', title: 'Contrato: carretel de seda', level: 30, giver: 'dalva', requires: ['q-silk'], repeat: true, where: { map: 'mourning-03', place: 'teias' },
    objectives: [{ kind: 'kill', target: 'spider', count: 14, text: 'Aranhas derrotadas' }],
    offer: 'Uso mais seda do que devia. A culpa é sua, que me acostumou.', during: 'Na mata dos fios ou no ninho.', done: 'Isto dá uns três cabos.', reward: { coins: 280, xp: 0.2, potions: 2 },
  },
  {
    id: 'c-bones', title: 'Contrato: de volta à terra', level: 35, giver: 'osmar', requires: ['q-graves'], repeat: true, where: { map: 'mourning-04', place: 'nave' },
    objectives: [{ kind: 'kill', target: 'bone', count: 14, text: 'Ossadas derrotadas' }],
    offer: 'Enquanto houver osso de pé, há trabalho para nós dois.', during: 'No cemitério ou na cripta.', done: 'Quatorze orações, então. Vou começar.', reward: { coins: 340, xp: 0.2, potions: 3 },
  },
  {
    id: 'c-witches', title: 'Contrato: fogo apagado', level: 32, giver: 'osmar', requires: ['q-urda'], repeat: true, where: { map: 'mourning-03', place: 'cabana' },
    objectives: [{ kind: 'kill', target: 'witch', count: 6, text: 'Bruxas derrotadas' }],
    offer: 'Urda tinha aprendizes. Alguma já acendeu o caldeirão de novo.', during: 'Na mata das teias e na cripta.', done: 'O cheiro já melhorou.', reward: { coins: 300, xp: 0.2, potions: 4 },
  },
] satisfies QuestDef[]).map((q) => [q.id, q]));

export const familyOf = (target: string, enemy: { id: string; family: string }): boolean => enemy.id === target || enemy.family === target;
