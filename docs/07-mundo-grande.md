# Mundo grande (0.7.0)

Pedido: mapas em que se anda bastante, com inimigos, níveis e saques diferentes no mesmo lugar, e um só mapa carregado por vez. Os oito mapas das duas primeiras regiões foram refeitos. As próximas regiões já nascem neste tamanho.

## Os oito mapas

| Mapa | Inimigos | Marcos | Como reconhecer |
|---|---|---|---|
| Vale de Greenfall | 248 | 5 | Pasto aberto cortado por um riacho com três pontes |
| Campos e Mata do Norte | 241 | 5 | Lavouras em grade, labirinto de trigo, mata de outono e serra |
| Gruta da Nascente | 185 | 4 | Rio subterrâneo, trilhos de mina, cristais e cogumelos acesos |
| Forte da Ordem da Brasa | 220 | 3 | Campo de cerco embaixo, castelo por dentro em cima; portão e quatro brechas |
| Cais do Pranto | 219 | 5 | Lagoas por toda parte; travessia de tábuas com uma ilha no meio |
| Vila Submersa | 263 | 4 | Quarteirões de casas, canal com cinco pontes, porto e cemitério |
| Ninho da Viúva | 260 | 5 | Mata fechada cujas trilhas desenham uma teia |
| Cripta do Segundo Santuário | 142 | 3 | Catedral enterrada: nave, alas laterais e altar redondo |

Correndo sem parar e sem lutar, o ponto mais distante de cada entrada fica de 40 a 50 segundos.

## Um mapa por vez

- Atravessar uma passagem abre a tela de carregamento, com o nome, os níveis e uma frase do lugar. O mapa anterior sai da memória antes de o novo entrar.
- O jogo salva já do outro lado.
- A tela do mapa (**M**) usa só um resumo de cada lugar (`<id>.lugares.json`), sem abrir o mapa.

## Marcos de viagem

- Cada mapa tem ao menos três marcos. Passar perto acende o marco.
- Junto de um marco aceso, **G** abre o mapa e permite viajar para qualquer outro marco aceso, de qualquer mapa. Longe deles não há viagem: a ida é sempre a pé.
- Quem cai em luta volta ao marco aceso mais próximo; sem nenhum, à entrada do mapa. Não se perde nada.

## O que muda dentro de um mapa

- A faixa de níveis de cada mapa cresce da entrada para o fundo. Longe da estrada vivem os parentes mais fortes de cada família.
- Cada mapa tem, além dos inimigos da história, um segundo elite escondido. Ele guarda um tipo de peça rara: vale voltar a ele por isso.

| Mapa | Níveis | Elite escondido | Peças raras que ele guarda |
|---|---|---|---|
| Vale de Greenfall | 1 a 10 | Casco-Rachado | Martelo, lança, elmo, peitoral, calças |
| Campos e Mata do Norte | 7 a 16 | Vesna, a Caçadora | Arco, besta, adagas, botas, luvas |
| Gruta da Nascente | 10 a 18 | Coração de Cristal | Anel, amuleto, cajado, livro |
| Forte da Ordem da Brasa | 14 a 22 | O Marechal do Selo Rubro | Espada, lança, elmo, peitoral, luvas |
| Cais do Pranto | 20 a 30 | A Fiandeira Pálida | Luvas, botas, calças, adagas, amuleto |
| Vila Submersa | 25 a 35 | O Sineiro | Martelo, elmo, peitoral, anel |
| Ninho da Viúva | 28 a 38 | A Noiva do Charco | Anel, amuleto, cajado, livro, luvas |
| Cripta do Segundo Santuário | 34 a 40 | O Coveiro sem Rosto | Lança, espada, martelo, calças, botas, peitoral |

O elite sempre dá uma peça, ao menos incomum; a rara da tabela sai em 35% das vezes.

| Parente mais forte | O que muda |
|---|---|
| Lobo negro | Morde duas vezes e emenda o bote |
| Goblin brutamontes | Varre a frente inteira; pisada em volta |
| Sapo inchado | Cospe veneno em leque e estoura de perto |
| Afogado colosso | Quase nada o interrompe |
| Ossada saqueadora | Vem correndo e já chega estocando |
| Jurado de guarda | Escudeiro mais duro, sozinho ou em par nas salas do Forte |
| Aranha negra | Veneno mais longo e um bote atrás do outro |

Eles deixam peças com chance 35% maior e o resto com chance 20% maior. As metas de duração de luta são as mesmas: 3 a 5 s para os comuns, 15 a 25 s para os elites. Medidas em [lutas-greenfall.md](lutas-greenfall.md) e [lutas-mourning.md](lutas-mourning.md).

## Quando os inimigos voltam

Desde a 0.9.3, a pedido do usuário: antes, cada um voltava sozinho em 12 a 28 s, às vezes à vista do jogador.

- **Tempo.** Comuns: 60 a 140 s, a maioria 90 s. Elites, chefes e guardas de sala: 4 a 10 min, como antes.
- **Em grupo.** A contagem da área recomeça a cada morte. O grupo volta junto, esse tempo depois da última.
- **Fora da vista.** Ninguém volta enquanto o jogador estiver a menos de 1.250 unidades da beira da área; o canto da tela fica a 1.142. Quem fica parado no lugar não vê ninguém renascer.
- Ao trocar de mapa, os comuns já estão de volta. Elites, chefes e guardas são lembrados.

Os tempos estão em `tools/world/gerar.py` (`tempo_de_volta`) e nos `.tmj` (`respawnMs`); as outras regras, em `World.updateSpawns`.

## Desempenho

- Inimigos a mais de 2.400 unidades (cerca de duas telas) dormem. Quem já persegue o jogador não dorme: termina a perseguição e volta para casa.
- Só se desenham inimigos perto da tela, e os objetos do cenário entram em blocos, conforme se anda.
- A busca de caminho cobre a vizinhança do alvo e só avança até quem pergunta.
- Medido em teste: 400 inimigos num mapa custam cerca de 1 ms por passo; a folga é de 16 ms.

## Como os mapas são conferidos

`tests/sim/caminhada.test.ts` percorre cada mapa a pé, com a física do jogo, por todos os lugares, papéis, moradores e passagens; enroscar em qualquer canto reprova. `tools/world/verifica.py` e `tests/unit/map.test.ts` reprovam um mapa que tenha bolso sem saída, área de inimigo, marco, papel ou passagem fora de alcance, ou inimigo colado a um marco. Como desenhar um mapa novo: [GUIA.md](../tools/world/mapas/GUIA.md).

## Salvamento

O formato passou a 4. Personagens da 0.3.0 à 0.6.0 abrem com tudo o que tinham, na entrada do mapa em que estavam: a posição antiga não existe mais no mapa novo.
