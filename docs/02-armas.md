# Armas

Oito tipos, cada um com ataque básico, animações, dez habilidades e proficiência próprios. Os números ficam em `src/data/weapons`.

## O que cada uma tem de próprio

| Arma | Como se joga | Mecânica que só ela tem |
|---|---|---|
| Espada e escudo | Aguentar cercado, bloquear na hora certa e responder | Contra-ataque; o escudo corta 90% do dano |
| Adagas | Golpes rápidos, entrar e sair, ir para as costas | Sangramento que acumula até cinco e pode ser arrancado de uma vez; dano extra pelas costas |
| Martelo | Poucos golpes, lentos e pesados | Racha a proteção (o alvo sofre mais dano), faz o chão tremer e lança os inimigos longe |
| Lança | Manter a distância certa | A ponta fere mais que o cabo; puxa, derruba e devolve dano a quem ataca de perto |
| Arco | Mirar de longe e andar atirando | Flechas que perfuram, armadilha, chuva |
| Besta | Tiros fortes e engenhocas no chão | Ricochete, rede, bomba, estrepes e torreta |
| Cajado | Escolher o elemento para cada situação | Fogo que queima, gelo que freia, raio que salta |
| Livro mágico | Controlar o campo e gastar vida ou mana | Puxa para um vórtice, amaldiçoa, rouba vida, para o tempo |

## Defesa e esquiva por arma

O bloqueio e a esquiva são do personagem (`src/data/balance/player.ts`), mas cada arma pode mudar os seus (`block` e `dodge` em `src/data/weapons`).

| | Comum | Espada e escudo | Adagas |
|---|---|---|---|
| Dano cortado no bloqueio | 70% | 90% | 70% |
| Cobertura | 150° à frente | 270°, só as costas abertas | 150° |
| Andar defendendo | não | 45% da corrida | não |
| Janela do contra-ataque | 150 ms | 220 ms | 150 ms |
| Espera entre esquivas | 450 ms | 450 ms | 200 ms |
| Distância da esquiva | 195 | 195 | 215 |

- **Escudo:** faz parte da espada, não é um item separado; some ao trocar de arma. Só protege enquanto o jogador defende. Quanto ajuda contra três inimigos: [defesa.md](defesa.md).
- **Adagas:** o golpe básico ficou cerca de 20% mais rápido, com 7% menos dano em cada golpe.

## Correr

`sprint` em `src/data/balance/player.ts`. **X** liga e desliga (parar de andar também desliga); segurar Shift depois da esquiva faz o mesmo.

- 40% mais rápido que o passo normal: 343 contra 245 por segundo, antes dos bônus de Agilidade e das botas. O inimigo comum mais veloz (lobo negro) faz 238.
- Atacar, bloquear ou levar um golpe tira a corrida por 1 segundo. Assim ela serve para viajar e para fugir de vez, não para atirar e recuar mais depressa no meio da luta.
- Não gasta nada: é para atravessar o mapa. Correndo, o personagem olha para onde vai, mesmo com um alvo marcado.

## Habilidade guardada

Apertar uma habilidade no meio de um golpe não a perde: ela sai assim que o golpe acaba, se isso for em até 0,6 s (`skillBufferMs`). O ataque segue com 0,12 s. Sem mana ou em recarga, nada fica guardado.

## Livro guardado

O livro só aparece na mão durante a luta: abre no primeiro golpe, habilidade ou bloqueio e some quando passam 3 segundos (`calmMs`) sem golpe dado nem levado e ninguém mais persegue o personagem. As outras armas continuam sempre à mostra. Na mochila e na criação de personagem, a arma escolhida aparece sempre.

## Decisões

- **Teclas 1, 2 e 3:** todo personagem tem um lugar para cada um dos oito tipos, mas leva três para a luta. A escolha é feita na mochila e vale fora de combate ou dentro dele.
- **Classe:** define só a arma inicial e as três teclas. O Ladino começa com adagas de verdade.
- **Proficiência:** vai de 1 a 20 por arma. A XP do inimigo é dividida conforme o dano que cada arma causou, e não por quem deu o golpe final. Cada nível soma 1% de dano.
- **Liberação:** as dez habilidades abrem nos níveis 1, 1, 2, 3, 5, 7, 9, 12, 15 e 18. Uma recém-liberada ocupa sozinha uma tecla vazia.
- **Recarga:** pertence à habilidade. Trocar de arma ou de tecla não a zera.
- **Mana:** só o ataque básico devolve.
- **Áreas no chão:** são ovais, como o chão é visto, e atingem exatamente o que o desenho mostra.

## Garantias automáticas

- Nenhuma habilidade é outra com números diferentes (`tests/sim/armas.test.ts`, 80 habilidades).
- O melhor dano possível de cada arma num alvo único fica a até 15% da média (`npm run balance`; resultado em [balanceamento.md](balanceamento.md)).
- As oito armas vencem cada tipo de inimigo de Greenfall, e Sir Aldric entre dois e quatro minutos ([lutas-greenfall.md](lutas-greenfall.md)).
- As 80 habilidades são usadas em sequência, sem acumular objetos nem memória (`npm run test:e2e`).

## Esquiva que responde e peso do golpe (0.15)

Números em `src/data/balance/player.ts`; os golpes, em `dodgeStrike` de cada arma.

**A esquiva pedida não se perde.** O pedido vale 0,35 s (`dodgeBufferMs`; eram 0,12 s), não corre durante a pausa de impacto e não é apagado por um clique de ataque. Numa habilidade de vários golpes, a esquiva pedida corta os que ainda não saíram. O golpe em curso e a preparação das habilidades pesadas continuam comprometidos. Toques perdidos durante habilidades, apertando em todos os momentos de todas elas:

| | Espada | Adagas | Martelo | Lança | Arco | Besta | Cajado | Livro |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Antes | 40% | 32% | 36% | 28% | 19% | 23% | 9% | 12% |
| 0.15 | 7% | 0% | 11% | 6% | 2% | 9% | 5% | 3% |

O que resta são as habilidades finais, de preparação longa.

**Golpe de esquiva.** Atacar durante a esquiva (a partir de 0,24 s) ou até 0,15 s depois dela solta um golpe próprio, com 1,1 vez o dano do básico. Espada: estocada que avança. Adagas: corte que passa pelo alvo. Martelo: pancada rápida que empurra. As outras armas soltam o básico.

**Na hora certa.** Com essas três armas, se um golpe atravessa a esquiva, o próximo acerto em até 1,2 s vale 1,5 vez e interrompe inimigos comuns. Um prêmio por esquiva; não soma com o contra-ataque. Poças e nuvens não contam.

**Peso.** O tremor do acerto depende da arma (`WEIGHT` em `GameScene.ts`): adagas nenhum, espada e lança leve, martelo forte. Quem aguenta o golpe dá um sobressalto sem parar o que faz. O abate para o tempo de quem bateu de perto por mais 0,04 s, 0,12 s no último de um grupo e 0,25 s num chefe.
