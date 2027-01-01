# História do Vale de Greenfall

Só o primeiro mapa (`greenfall-01`, níveis 1 a 10). Textos em `src/data/world/quests.ts` e `documents.ts`; falas soltas dos moradores em `npcs.ts`.

## Em poucas linhas

O vale está enchendo de coisas que fogem do norte. A água já chega doente, por baixo da serra, e traz geleias. Os goblins foram empurrados pelos lobos e pagos por um homem de capuz para ficar na estrada. Ele também oferece prata pelas terras, tira ferro da pedreira para uma corrente e pôs gente na torre de vigia, com o fogo apagado. Ao fim do mapa se entende que alguém quer o vale fechado, e que as ordens vêm do norte.

Nuno, o moleiro, é o fio que liga os lugares: some do moinho, sobe até a nascente, vai à torre avisar a guarda e não passa dela.

## Ordem das missões

| Nível | Missão | Quem dá | Onde | Objetivos | O que se descobre | Recompensa |
|---|---|---|---|---|---|---|
| 2 | Água turva (`q-slimes`) | Maeve | Santuário | 6 geleias, ler o marco | Doze nomes, onze riscados | 30 moedas, 2 poções, peito comum |
| 3 | Maçãs azedas (`q-orchard`) | Tobin | Pomar | 6 javalis, ler a proposta | Alguém compra terras com prata velha | 40 moedas, botas comuns |
| 4 | A roda parada (`q-mill`) | Ilda | Moinho | 8 geleias, ler o caderno | A água já chega doente; Nuno subiu | 55 moedas, 4 poções, luvas incomuns |
| 5 | Fogueiras do outro lado (`q-goblins`) | Maeve | Acampamento | 10 goblins, ler o bilhete | Lobos empurram, um homem de capuz paga | 70 moedas, 1 poção, arma incomum |
| 6 | Ferro de outro dono (`q-quarry`) | Bram | Pedreira | 10 goblins, ler as contas | O ferro vira corrente; a pedra sobe para a torre | 75 moedas, elmo incomum |
| 7 | Água com inquilino (`q-spring`) | Ilda | Nascente | 8 geleias, 3 delas da gruta, ler a folha | A água vem do norte; Nuno foi à torre | 80 moedas, 3 poções, amuleto incomum |
| 8 | Casco-Rachado (`q-casco`) | Tobin, entrega a Bram | Lamaçal | O elite, ler o recado | Prenderam o bicho para puxar pedra, com o ferro de Bram | 90 moedas, calças raras |
| 10 | A torre sem fumaça (`q-tower`) | Maeve | Torre Caída | Chegar lá, 8 bandidos, ler o livro | O fim de Nuno; a corrente fecha a estrada na lua nova | 125 moedas, 3 poções, arma rara |

- Dependências: `q-mill` e `q-goblins` pedem `q-slimes`; `q-quarry` pede `q-goblins`; `q-spring` pede `q-mill`; `q-casco` pede `q-orchard`; `q-tower` pede `q-goblins` e `q-quarry`.
- Contratos: `c-goblins` (Rowan, depois de `q-goblins`) e `c-slimes`, "Água coada" (Ilda, depois de `q-mill`).
- Não há elite na nascente. Grukk, no Bosque da Lenha, continua fora das missões: as contas da pedreira dizem onde ele está.
- Objetivos de conversa (`talk`) funcionam no jogo, mas abrir a conversa já os cumpre e o morador não diz nada sobre o assunto. Por isso a variação é entregar a outra pessoa (`receiver`), que tem fala própria.

## Quem sabe o quê

| Quem | Sabe | Não sabe, ou não diz |
|---|---|---|
| Maeve | Quem eram os doze; que a torre era da Ordem; do fim de Nuno, depois de `q-tower` | Cala sobre o nome que não foi riscado. Ainda não contou a Ilda |
| Ilda | Que a água já chega doente ao vale; que Nuno foi à torre | O que houve com ele |
| Bram | Que o ferro dele virou corrente, para a estrada e para o javali | Quem encomendou |
| Tobin | Que os bichos fogem de alguma coisa; que alguém quer o pomar | De quê, e para quê |
| O jogador, no fim | Que um homem de capuz, com prata velha e lacre vermelho, fecha o vale por ordem de "C." | Quem é C., quem paga a prata, o que há ao norte |

## Conta da experiência

O prêmio de cada missão é uma fração de `xpToNext(nível da missão)`: 0,5 nas duas antigas, como já era, e 0,4 ou 0,45 nas novas, a faixa das outras missões do jogo. A caça usa a experiência de cada inimigo no nível médio das áreas perto do lugar.

| Missão | Caça | Prêmio | Nível ao entregar | Com 50% a mais de caça |
|---|---|---|---|---|
| `q-slimes` | 52 | 76 | 1,9 | 2,1 |
| `q-orchard` | 108 | 68 | 3,1 | 3,6 |
| `q-mill` | 97 | 77 | 4,1 | 4,8 |
| `q-goblins` | 141 | 110 | 5,4 | 6,2 |
| `q-quarry` | 148 | 113 | 6,5 | 7,5 |
| `q-spring` | 149 | 128 | 7,5 | 8,6 |
| `q-casco` | 117 | 130 | 8,3 | 9,5 |
| `q-tower` | 177 | 189 | 9,4 | 10,7 |
| **Total** | **989** | **891** | | |

- São 57 abates pedidos. Do nível 1 ao 9 faltam 1.728 de experiência; ao 11, 2.518. Quem mata só o pedido termina no 9,4; quem mata 65% a mais chega ao 11. Contratos e caça livre, além disso, passam dele.
- Moedas: as novas seguem a reta entre as que já existiam (30 no nível 2, 70 no 5, 90 no 8, 140 no 11). No vale são 565 ao todo, 465 delas novas.
- Para refazer: `CONTA=1 npx vitest run tests/sim/vale.test.ts`. O teste reprova se o resultado sair de 9 a 10 com a caça mínima, ou de 10 a 12 com metade a mais.

## Papéis

Oito no vale: dois antigos e seis novos (`d-pomar`, `d-moinho`, `d-pedreira`, `d-nascente`, `d-casco`, `d-torre`). Os novos estão em `PAPEIS_DEPOIS`, em `tools/world/mapas/m1.py`: entram depois de o cenário estar pronto e não mudam mais nada no mapa.

## Ganchos para o norte

- **Rowan.** Maeve manda procurá-lo; ele já está na entrada do mapa seguinte e pede "O homem de capuz" (`q-bandits`).
- **"C." e o lacre vermelho.** A mesma assinatura e o mesmo selo das ordens do covil (`d-ordens`).
- **Prata velha.** Com ela se oferece pelo pomar; é a moeda de que as ordens falam.
- **A água.** Vem do norte, por baixo da pedra: leva à Gruta da Nascente (`q-mother`).
- **O que empurra os lobos.** Segue no diário do caçador (`d-cacador`) e em Presa-Cinza.
- **Os doze nomes.** "Doze de guarda", no livro da torre, responde ao marco. O resto fica para `q-aldric`.
- **Em aberto.** Ilda ainda não sabe do fim de Nuno, e ninguém mostra a corrente da estrada. Cabem numa fala ou missão futura.
