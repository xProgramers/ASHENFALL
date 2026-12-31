import type { ItemKind, RarityId } from '../../shared/types';

export type Objective =
  /** `target`: identificador ou família do inimigo. */
  | { kind: 'kill'; target: string; count: number; text: string }
  | { kind: 'read'; document: string; text: string }
  | { kind: 'visit'; place: string; text: string }
  | { kind: 'talk'; npc: string; text: string };

export interface QuestDef {
  id: string; title: string;
  /** Nível indicado; também define a recompensa. */
  level: number;
  giver: string; /** Quem recebe; sem ele, é o próprio `giver`. */ receiver?: string;
  requires?: string[];
  /** Contrato: pode ser aceito de novo. */
  repeat?: boolean;
  objectives: Objective[];
  offer: string; during: string; done: string;
  /** `xp`: fração do que falta para subir no nível indicado. */
  reward: { coins: number; xp: number; potions?: number; gear?: { kinds: ItemKind[] | 'weapon'; rarity: RarityId } };
  /** Onde procurar, para o mapa e o rastreador. */
  where: { map: string; place?: string };
}

export const QUESTS: Record<string, QuestDef> = Object.fromEntries(([
  {
    id: 'q-slimes', title: 'Água turva', level: 2, giver: 'maeve', where: { map: 'greenfall-01', place: 'santuario' },
    objectives: [{ kind: 'kill', target: 'slime', count: 6, text: 'Geleias de musgo derrotadas' }],
    offer: 'As geleias subiram o riacho e estão no santuário. Limpe o lugar antes que cheguem ao poço. É um bom começo para quem acabou de chegar.',
    during: 'Siga o caminho a oeste, até as pedras antigas.', done: 'Sem um arranhão? Quase. Fique com isto.',
    reward: { coins: 30, xp: 0.5, potions: 2, gear: { kinds: ['chest'], rarity: 'common' } },
  },
  {
    id: 'q-goblins', title: 'Fogueiras do outro lado', level: 5, giver: 'maeve', requires: ['q-slimes'], where: { map: 'greenfall-01', place: 'acampamento' },
    objectives: [{ kind: 'kill', target: 'goblin', count: 10, text: 'Goblins derrotados' }, { kind: 'read', document: 'd-goblin', text: 'Descobrir por que vieram' }],
    offer: 'Goblins nunca acamparam tão perto. Passe a ponte, espante-os e procure entender o que os tirou da mata.',
    during: 'Atravesse a ponte a leste. Eles escrevem, sabia? Mal, mas escrevem.', done: 'Um homem de capuz pagando goblins… Isso é pior do que goblins.',
    reward: { coins: 70, xp: 0.5, potions: 1, gear: { kinds: 'weapon', rarity: 'uncommon' } },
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
    during: 'O covil fica a leste dos campos. Os arqueiros fogem se você chegar perto; aproveite as árvores.', done: 'Um cavaleiro que não tira o elmo, no forte velho. Eu esperava que fosse outra coisa.',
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
    id: 'c-goblins', title: 'Contrato: goblins', level: 6, giver: 'rowan', requires: ['q-goblins'], repeat: true, where: { map: 'greenfall-01', place: 'acampamento' },
    objectives: [{ kind: 'kill', target: 'goblin', count: 12, text: 'Goblins derrotados' }],
    offer: 'Eles sempre voltam. O pagamento também.', during: 'Do outro lado da ponte, como sempre.', done: 'Contei doze. Aqui está.', reward: { coins: 60, xp: 0.2, potions: 1 },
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
] satisfies QuestDef[]).map((q) => [q.id, q]));

export const familyOf = (target: string, enemy: { id: string; family: string }): boolean => enemy.id === target || enemy.family === target;
