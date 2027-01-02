# Greenfall completo (Etapa 5)

Dados em `src/data/world` (mapas, moradores, missões, papéis) e `src/data/enemies`. Lutas medidas em [lutas-greenfall.md](lutas-greenfall.md), refeito por `npm run balance`.

## Mapas

| Mapa | Níveis | O que tem |
|---|---|---|
| Vale de Greenfall | 1 a 10 | Vila com ferreiro e boticária, santuário, pomar, moinho, nascente, acampamento goblin, pedreira, torre caída |
| Campos e Mata do Norte | 7 a 16 | Lavouras, toca dos lobos, covil dos bandidos, posto da estrada |
| Gruta da Nascente | 10 a 18 | Caverna escura, lago, mineração abandonada |
| Forte da Ordem da Brasa | 14 a 22 | Acampamento do cerco, pátio, alas, antessala e salão do chefe |

Na 0.7.0 estes mapas foram refeitos muito maiores. Passagens, marcos de viagem, retorno depois da queda e elites escondidos: [07-mundo-grande.md](07-mundo-grande.md).

- **M** mostra os mapas visitados, com moradores, passagens, missões e lugares descobertos.
- Elites voltam em alguns minutos e o chefe em dez, contados em tempo de jogo, mesmo que se saia do mapa.

## Inimigos

| Tipo | Quem | Como luta |
|---|---|---|
| Comum | Geleia, goblin, javali | Um golpe avisado. O javali investe em linha reta; se bater numa parede, fica tonto |
| Agressivo | Lobo, bandido | Percebe de mais longe, salta ou estoca |
| À distância | Geleia da gruta, arqueiro | Recua para manter distância; o visco deixa lento |
| Defensivo | Escudeiro | De frente, o escudo corta metade do dano. Contorne, atordoe ou espere o golpe dele |
| Elite | Grukk, Presa-Cinza, Corvo, Mãe Musgo | Golpes próprios e chamado de reforço; golpes leves não o interrompem |
| Chefe | Sir Aldric | Três fases: duelo, companheiros e brasas que caem, fúria com fogo em leque |

- Todo golpe perigoso é desenhado no chão antes de sair. O aviso nunca encurta, nem na última fase.
- Até dois inimigos corpo a corpo e três atiradores atacam ao mesmo tempo; os outros cercam. Elites e chefe não esperam a vez.
- Quem é chamado não dá experiência nem saque e some com quem chamou.
- Se o jogador cai ou foge, o chefe volta ao lugar e se refaz.
- Metas de duração: comum 3 a 5 s, elite 15 a 25 s, chefe 2 a 4 min. O simulador joga com poucos erros; uma pessoa tende a levar mais.

## Moradores, missões e papéis

- **G** fala e lê. "!" é missão nova; "?" amarelo, missão cumprida.
- **Recompensa sem voltar à vila** (0.14.1): cumprida a missão, um quadro abre sozinho com a mensagem de quem pediu e o botão Recolher (ou G). Ele espera 0,9 s sem golpes nem inimigos atrás do jogador, para não cobrir uma luta. Esc deixa para depois, e a recompensa fica no diário e com o morador. As missões que são de levar algo a alguém (o ferro, falar com uma pessoa) ainda pedem a visita.
- Vinte missões contam a história até Sir Aldric: quatorze no vale, das quais se fazem treze (flechas ou comida), e seis nos três mapas seguintes. Cinco contratos podem ser repetidos.
- A história do vale, a ordem das missões e a conta da experiência: [12-historia-do-vale.md](12-historia-do-vale.md).
- Um papel lido antes de aceitar a missão já conta. Se a recompensa é uma peça e a mochila está cheia, o aviso diz isso e o quadro abre quando houver espaço.
- Arma de recompensa é sempre do tipo que está na mão.
- A história aparece só em falas curtas, missões e quatorze papéis. Nada interrompe a caça.
- **J** abre o diário. Nele também se aceitam missões novas (0.14.2), sem ir ao morador, desde que ele more num mapa onde o jogador já esteve.

### Formas de missão (0.14.0)

Números em `src/data/balance/finds.ts`; regras em `src/sim/quests/Errands.ts`.

| Forma | Como funciona |
|---|---|
| Seguir pegadas | 12 pontos. Chegar a um mostra o seguinte; a ordem não se pula. A seta só leva ao primeiro |
| Carregar | Com o ferro não se corre nem se usam os marcos. A cada 1.300 unidades andadas, 3 goblins, até 3 vezes. Quem cai perde a carga, que volta à pedreira |
| Defender | O filtro tem 100 de vida; cada geleia encostada tira 5 por segundo. 3 ondas, 5 s entre elas. Quebrou, ou ficou a mais de 1.000 unidades: recomeça |
| Escolher | Flechas: um arqueiro a menos na torre. Comida: dois bandidos a menos. Uma fecha a outra |

### Grukk

- Com a missão aberta, aparece no Bosque da Lenha no nível 12, com 1,5 vez a vida, mesmo que tenha sido vencido há pouco. Fora dela segue como antes.
- Na metade da vida fala, muda e passa a investir. A barra marca esse ponto, e a música de chefe toca (por enquanto, a de combate).
- Duração medida: 18 a 30 s conforme a arma, com vitória em todas (linha "Grukk, na missão" em [lutas-greenfall.md](lutas-greenfall.md)). É luta de elite longa, não de chefe: o chefe da região continua a ser Sir Aldric.
- Prêmio: **Elo de Grukk**, anel épico que só ele dá. Com menos da metade da vida, 15% menos dano.

## Fora da estrada

- **12 baús**, um por canto do vale. Abrem uma vez por personagem com G: 12 moedas + 3 por nível, 2 poções e uma peça no nível de quem abre, entre o nível do baú e 4 acima. Um é comum, sete incomuns e quatro raros. Não aparecem no mapa.
- **21 barris, caixotes e sacos** que quebram com um golpe: 55% de chance de 1 a 4 moedas, 12% de uma poção. Voltam depois de 15 minutos de jogo.
- Lugares em `src/data/world/finds.ts`. Um teste confere que cada um está livre e que se chega nele a pé.

## Lojas

- Bram vende oito peças do nível do personagem, sempre com as três armas, e renova a vitrine de tempos em tempos. Compra materiais.
- **Bram melhora o que se veste**, até 3 vezes por peça. Cada vez soma 6% do valor principal (poder, defesa, vida ou mana), e o nome ganha +1, +2, +3.
  - Preço: (20 + 10 × nível da peça) × 1, 2 e 3,5 moedas, mais 3, 5 e 8 de um material.
  - Armas pedem presa de javali ou osso velho; armaduras, couro ou seda de aranha; anéis e amuletos, lacre de bandido ou moeda afogada.
- Ilda vende poções e compra gelatina e orelhas de goblin.
- Peças se desmontam na mochila (**I**), que já paga o valor delas. Comprar e desmontar nunca dá lucro.

## Salvamento

Ver [07-mundo-grande.md](07-mundo-grande.md).

## A virada de Grukk (0.15)

Na metade da vida ele interrompe o que fazia, fala e fica 0,8 s sem atacar (`breatheMs`), antes da cabeçada. A explosão tem metade do tamanho e fica atrás dos corpos; isso vale também para os chefes de Mourning. O racha-chão agora racha o chão em toda a área que acerta. A morte dele para o tempo por 0,25 s, com tremor forte.
