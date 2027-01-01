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
| 6 | Passo de gente (`q-trail`) | Tobin | Pomar | Seguir 12 pegadas, ver o que havia no fim | Um homem de capuz contou as casas; duas remessas por noite | 60 moedas, anel incomum |
| 7 | Peso de volta (`q-iron`) | Bram | Pedreira | Pegar o ferro, levar até Bram | Bram passa a falar em melhorar peças | 70 moedas, botas incomuns |
| 7 | Água com inquilino (`q-spring`) | Ilda | Nascente | 8 geleias, 3 delas da gruta, ler a folha | A água vem do norte; Nuno foi à torre | 80 moedas, 3 poções, amuleto incomum |
| 8 | Uma noite de farinha (`q-hold`) | Ilda | Moinho | Defender o filtro em 3 ondas | A água do moinho volta a servir | 80 moedas, 4 poções, peito incomum |
| 8 | Casco-Rachado (`q-casco`) | Tobin, entrega a Bram | Lamaçal | O elite, ler o recado | Prenderam o bicho para puxar pedra, com o ferro de Bram | 90 moedas, calças raras |
| 9 | Cortar as flechas (`q-arrows`) | Tobin | Arvoredo Partido | Queimar a remessa, 5 goblins | Um arqueiro a menos na torre | 90 moedas, arma rara |
| 9 | Cortar a comida (`q-food`) | Tobin | Pé da Serra | Espalhar a remessa, 5 lobos | Dois bandidos a menos na torre | 90 moedas, calças raras |
| 10 | A torre sem fumaça (`q-tower`) | Maeve | Torre Caída | Chegar lá, 8 bandidos, ler o livro | O fim de Nuno; a corrente fecha a estrada na lua nova | 125 moedas, 3 poções, arma rara |
| 12 | O dono da ponte (`q-grukk`) | Bram, entrega a Maeve | Bosque da Lenha | Entrar no bosque, derrotar Grukk | O vale fica aberto; quem o fechou está no norte | 150 moedas, 4 poções, Elo de Grukk |

- **Flechas ou comida:** aceitar uma fecha a outra para sempre. A conversa avisa antes.
- Dependências: `q-mill` e `q-goblins` pedem `q-slimes`; `q-quarry` pede `q-goblins`; `q-spring` pede `q-mill`; `q-casco` pede `q-orchard`; `q-tower` pede `q-goblins` e `q-quarry`; `q-trail` pede `q-orchard` e `q-goblins`; `q-iron` pede `q-quarry`; `q-hold` pede `q-spring`; `q-arrows` e `q-food` pedem `q-trail` e `q-quarry`; `q-grukk` pede `q-tower`.
- Contratos: `c-goblins` (Bram, depois de `q-goblins`) e `c-slimes`, "Água coada" (Ilda, depois de `q-mill`).
- Não há elite na nascente. Grukk anda pelo Bosque da Lenha desde o começo, no nível 7 a 9; na missão dele volta mais forte (ver [04-greenfall.md](04-greenfall.md)). Quem não passou da torre não recebe a missão.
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

O prêmio de cada missão é uma fração de `xpToNext(nível da missão)`: 0,5 nas duas antigas, como já era, e 0,4 ou 0,45 nas da 0.13.0, a faixa das outras missões do jogo. As da 0.14.0 pedem pouca caça e dão 0,2; Grukk dá 0,3. A caça usa a experiência de cada inimigo no nível médio das áreas perto do lugar.

| Missão | Caça | Prêmio | Nível ao entregar | Com 50% a mais de caça |
|---|---|---|---|---|
| `q-slimes` | 52 | 76 | 1,9 | 2,1 |
| `q-orchard` | 108 | 68 | 3,1 | 3,6 |
| `q-mill` | 97 | 77 | 4,1 | 4,8 |
| `q-goblins` | 141 | 110 | 5,4 | 6,2 |
| `q-trail` | 0 | 50 | 5,6 | 6,4 |
| `q-quarry` | 148 | 113 | 6,7 | 7,7 |
| `q-iron` | 0 | 57 | 6,9 | 7,9 |
| `q-spring` | 149 | 128 | 7,9 | 9,0 |
| `q-hold` | 0 | 65 | 8,1 | 9,2 |
| `q-casco` | 117 | 130 | 8,9 | 10,0 |
| `q-arrows` ou `q-food` | 83 | 74 | 9,3 | 10,5 |
| `q-tower` | 177 | 189 | 10,3 | 11,5 |
| `q-grukk` | 105 | 163 | 10,9 | 12,1 |
| **Total** | **1.177** | **1.300** | | |

- Quem mata só o pedido termina perto do 11; quem mata metade a mais passa do 12, o nível do duelo com Grukk. Contratos e caça livre, além disso, sobem mais. A conta não inclui a caça das emboscadas do ferro nem das ondas do moinho.
- Moedas: as novas seguem a reta entre as que já existiam (30 no nível 2, 70 no 5, 90 no 8, 140 no 11). Somando a escolha entre flechas e comida, são 1.015 no vale.
- Para refazer: `CONTA=1 npx vitest run tests/sim/vale.test.ts`. O teste reprova se o resultado sair de 10 a 11,5 com a caça mínima, ou de 11 a 14 com metade a mais. Antes da 0.14.0 as faixas eram 9 a 10 e 10 a 12; subiram porque o vale ganhou cinco missões por jogador e um fim no nível 12.

## Papéis

Nove no vale: dois antigos e sete novos (`d-rastro`, da 0.14.0, e `d-pomar`, `d-moinho`, `d-pedreira`, `d-nascente`, `d-casco`, `d-torre`). Os novos estão em `PAPEIS_DEPOIS`, em `tools/world/mapas/m1.py`: entram depois de o cenário estar pronto e não mudam mais nada no mapa.

## Ganchos para o norte

- **Rowan.** Maeve manda procurá-lo; ele já está na entrada do mapa seguinte e pede "O homem de capuz" (`q-bandits`).
- **"C." e o lacre vermelho.** A mesma assinatura e o mesmo selo das ordens do covil (`d-ordens`).
- **Prata velha.** Com ela se oferece pelo pomar; é a moeda de que as ordens falam.
- **A água.** Vem do norte, por baixo da pedra: leva à Gruta da Nascente (`q-mother`).
- **O que empurra os lobos.** Segue no diário do caçador (`d-cacador`) e em Presa-Cinza.
- **Os doze nomes.** "Doze de guarda", no livro da torre, responde ao marco. O resto fica para `q-aldric`.
- **Em aberto.** Ilda ainda não sabe do fim de Nuno, e ninguém mostra a corrente da estrada. Cabem numa fala ou missão futura.
