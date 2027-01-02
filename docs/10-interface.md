# Interface

Como a interface do Ashenfall deve ser e por quê. As imagens ficam em [`docs/interface`](interface); as peças, em `src/ui/theme.css`; as texturas, em `public/assets/ui`, geradas por `tools/ui/kit.py`.

A interface é feita do mesmo mundo do jogo: tábuas de carvalho escuro, ferro com cravos e, só no mapa e nos papéis, pergaminho. A cor de brasa aparece apenas no que está aceso: aba aberta, arma na mão, foco, ação principal e destino.

## O que a pesquisa mostrou

As páginas foram lidas pelos trechos que a busca devolve, não inteiras, porque a rede deste ambiente bloqueia a maioria desses endereços. São relatos de jogadores e artigos, não medições.

### Mapa e minimapa

| Funciona | Não funciona |
|---|---|
| Pontos que o próprio jogador marca, com sinais diferentes. É dos recursos mais elogiados do [mapa de Zelda: Breath of the Wild](https://stamen.com/cartographers-play-video-games-a-review-of-the-map-in-the-legend-of-zelda-breath-of-the-wild/). | Não ter isso. Jogadores de [Grim Dawn](https://forums.crateentertainment.com/t/tool-map-custom-marker-tool-for-grim-dawn/149962) criaram um programa à parte só para marcar o mapa. |
| Mostrar a distância só do ponto seguido, pedido atendido por um [mod de The Witcher 3](https://www.nexusmods.com/witcher3/mods/8241). | Sinais demais ao mesmo tempo, e [limite baixo de pontos próprios](https://forums.nexusmods.com/topic/4575465-mod-requesthelp-more-custom-map-markers). |
| Norte sempre para cima, que [ajuda a decorar o lugar](https://significant-bits.com/?p=4015). | Minimapa aproximado demais. Em [Diablo IV](https://us.forums.blizzard.com/en/d4/t/lets-talk-about-the-mapmini-map/10035) ele mostrava menos de duas telas em volta. |
| | Mapa transparente por cima do jogo divide opiniões: parte acha [difícil de ler](https://www.gamespot.com/articles/diablo-4-devs-have-no-plans-for-key-map-feature-and-fans-are-divided-on-it/1100-6513321/). |

### Mochila

| Funciona | Não funciona |
|---|---|
| Ver o que muda na troca sem fazer conta, e também [o que já está vestido](https://forum.norestforthewicked.com/t/better-way-to-compare-weapon-and-armor-stats/7763). | Dica que [cobre a mochila ou some embaixo do cursor](https://forum.lastepoch.com/t/tooltip-observations/27400). |
| Filtro e ordem à mão, o que fez a fama do [SkyUI](https://pcgamer.com/if-you-love-the-skyui-mod-for-skyrim-you-should-check-out-fallui-for-fallout-4). | Precisar de [tecla escondida para comparar o segundo anel](https://steamcommunity.com/app/899770/discussions/0/3106892150603298174). |

### Barra de baixo e leitura

- Jogadores de Diablo IV pediram [vida e habilidades juntas, no centro](https://us.forums.blizzard.com/en/d4/t/constructive-feedback-uiux-changes-id-like-to-see/5124), perto de onde o olho já está.
- Informação [só pela cor](https://gameaccessibilityguidelines.com/basic/) exclui quem não distingue cores. Em Diablo IV, isso confundiu [até a raridade dos itens](https://us.forums.blizzard.com/en/d4/t/colorblind-person-here-please-change-the-text-colour-of-uniques-on-the-ground/174380).
- Contraste de [4,5 para 1 em texto comum](https://unity.com/blog/video-game-accessibility-basics).
- Em pixel art, tudo na [mesma densidade e em escala inteira](https://gamedev.net/forums/topic/719580-ui-scaling-problem/5472779/). O texto fica em fonte vetorial.

## Regras gerais

### Escala

- `--px` é um ponto da arte: 2 px em 1080p e 720p, 3 px a partir de 2200x1300, 4 px em 4K. O cenário usa cerca de 1,9 px por ponto em 1080p, então as densidades combinam.
- Com o Windows em 125% ou 150%, `--px` muda para continuar valendo um número inteiro de pontos físicos.
- Texto e espaços usam `rem`, que já acompanha a janela: 18 px em 1080p, 15 px em 720p e 24 px em 1440p. Nenhum texto fica abaixo de 0,95rem.
- Toda medida abaixo em "pontos" é multiplicada por `--px`.
- Conferido em 1280x720, 1366x768, 1920x1080, 2560x1440 e 1536x864 a 125%.

### Texturas no CSS

Escreva `url('/assets/ui/nome.png')`. No desenvolvimento, o Vite serve direto de `public`. No build com `base: './'`, ele troca por `url(../assets/ui/nome.png)`, relativo ao CSS em `dist/assets`. Isso funciona em `ashenfall://jogo/`. Conferido num build separado, servido a partir de uma subpasta; falta abrir no Electron. Não use `url('assets/...')` nem `url('./assets/...')`, que não apontam para `public`.

### Peças

![Folha de peças](interface/pecas-1080.webp)

| Classe | Onde usar |
|---|---|
| `.painel` | Telas inteiras e a placa de pausa. |
| `.quadro` | Quadros pequenos dentro de uma tela. Não se usa no HUD. |
| `.recuo` | Listas e textos longos dentro de um painel. Nunca um dentro do outro. |
| `.dica` | O que flutua: dica de item, avisos do HUD, balão do mapa. |
| `.papel` | Mapa e documentos. Texto em `--tinta`. |
| `.casa` | Item, arma, habilidade ou poção. |
| `.botao` | Ações. `.principal` só uma vez por tela. |
| `.opcoes` | Escolhas lado a lado: filtro e ordem. |
| `.linha` | Escolher numa lista. |
| `.ico`, `.miudo`, `.pino`, `.joia` | Desenhos de 24 (ou 16), 11, 19 e 9 pontos. |

### Estados

| Estado | Como aparece |
|---|---|
| Normal | Aro de ferro. |
| Cursor | Aro de ferro claro, fundo mais claro. |
| Foco do teclado | Casa com aro de brasa; nos outros, contorno de brasa clara. |
| Escolhido | Casa com aro de brasa; botão apertado, 2 pontos mais baixo; linha com risco de brasa à esquerda. |
| Desligado | Madeira apagada, texto em `--apagado`, sem reação ao cursor. |
| Vazio | Sombra do ícone que cabe ali. |
| Bloqueado | Aro de madeira escura e cadeado. |
| Recarga | Sombra que gira e segundos no meio (`2,4`; a partir de 10, sem decimal). |
| Sem mana | Ícone apagado e o custo em placa azul clara. |
| Acabou | Ícone cinza e `0`. |

Raridade usa cor, forma e palavra: quadrado (comum), losango vazado (incomum), losango cheio (raro), estrela (épico) e coroa (lendário). Melhor e pior usam cor, seta e sinal.

Com movimento reduzido, nada pulsa nem desliza; a vida baixa ganha um contorno parado.

## HUD

![HUD em 1080p](interface/hud-1080.webp)

> A imagem é a da maquete, com a barra no centro. Na 0.9.1, a pedido do usuário, ela foi dividida entre os dois cantos, e o meio de baixo ficou livre para a luta. Vale o texto.

**Sem caixas.** Também a pedido do usuário, nada no HUD tem moldura. Vida, armas, habilidades, missões, moedas e efeitos ficam direto sobre o cenário. O texto usa `.solto`: letra cheia com contorno escuro. Caixa só em avisos passageiros (`.dica`) e na lista de controles do começo.

**Embaixo, à esquerda.**

1. Medalhão do nível. Os cinco engastes acendem a cada ascensão. Ao lado, vida, mana e uma barra fina de experiência. Passar o cursor na barra fina mostra `Experiência 1.240 / 2.250`.
2. As duas poções, `4` e `5`, com a quantidade.

**Embaixo, à direita.** Duas fileiras empilhadas:

1. As três armas rápidas, teclas `1`, `2` e `3`. A da mão fica grande, acesa e com a proficiência numa barra fina na base. As guardadas usam o desenho de 16 pontos, menores, sem muita cor e meio transparentes. Cada uma ocupa sempre o mesmo lugar.
2. As quatro habilidades, `Q`, `E`, `R` e `F`, com o custo de mana no canto.

A trilha clara na vida mostra o que acabou de ser perdido. Abaixo de 25% de vida, a moldura pulsa.

**Efeitos.** Acima das moedas: ícone, nome, tempo e uma barra que esvazia. Efeito nocivo tem o tempo e a barra em `--pior` e fica embaixo dos bons.

**Moedas e pontos.** Logo acima da vida: as moedas e, só quando houver, `3 pontos de atributo` com a tecla `C`.

**Aviso de ação.** No centro, embaixo: `G` e o texto (`Falar com Maeve`).

**Chefe.** No alto, ao centro: nome, nível e barra com ponteiras de ferro. Os traços claros marcam onde cada fase começa. Elite usa a mesma barra, sem traços.

**Abates.** Saem do HUD e vão para a ficha, em Atributos. O número não ajuda durante a luta.

### Dicas

Uma de cada vez, embaixo, entre as poções e as habilidades, só quando serve: andar, atacar (com inimigo à vista), esquivar (com um golpe sendo preparado) e poção (abaixo de metade da vida). Some quando a pessoa faz o que ela diz e não volta. Vale só para o primeiro personagem; **H** dispensa todas, e Configurações as liga de novo.

### Seta

Ao aceitar uma missão, a seta já aponta para ela. Cumprida, some; recolhida a recompensa, passa para a próxima missão em andamento. Um ponto marcado pelo jogador no mapa nunca é trocado. Nas pegadas ela some depois da primeira. Desliga em Configurações.

### Minimapa

- Redondo, no alto à direita, com uma linha marrom grossa em volta e sem moldura: 128 pontos de diâmetro, ou 98 em janela com menos de 900 px de altura. Norte sempre para cima.
- Três aproximações: 0,2, 0,31 e 0,5 `--px` por ponto da imagem do mapa. A do meio é a inicial. Mudam com `+` e `-`, ou com a roda do mouse sobre ele. A escolha fica guardada.
- O jogador fica sempre no centro, e o mapa anda por baixo. Além da beira do mundo aparece o cenário em volta (`volta-<mapa>.png`), feito por `tools/world/volta.py`: a mata que já existe naquela beira, os rios que continuam, ou rocha nas grutas. Ninguém chega lá.
- Clicar abre o mapa.
- Inimigo comum é um quadrado vermelho; elite, um losango laranja maior; chefe, a caveira. Pessoas, marcos, passagens e pontos usam os `.pino`, na versão `.p`.
- O que está fora da vista não aparece, menos o destino, que fica preso na borda.
- Embaixo, sem caixa e alinhado à direita, o nome do lugar e, se houver destino, `Cogumelos raros` e `240 passos`. Um passo são 32 unidades do mundo. Se o destino fica em outro mapa, a segunda linha é `Por Campos e Mata do Norte`.
- Abaixo dela, as missões. Objetivo completo mostra um visto; missão cumprida diz em brasa `Missão cumprida`, `Recompensa no diário (J)` ou `Mochila cheia: abra espaço`.

## Mapa

![Mapa em 1080p](interface/mapa-1080.webp)

Quase a tela toda. À esquerda, uma coluna de 17,5rem com `Lugares` e `Seus pontos`; à direita, o mapa num pergaminho.

### Andar pelo mapa

| Ação | Mouse | Teclado |
|---|---|---|
| Aproximar e afastar | Roda, em volta do cursor; botões `+` e `-` | `+` e `-`, em volta do centro |
| Mover | Arrastar | Setas, 80 px por toque |
| Voltar para você | Botão da mira, `Centrar em mim` | `Home` |

- De 100% (o mapa inteiro cabe na vista) a 600%, em passos de 1,25 vez. Abre em 100%: o mapa fica parado, e quem muda de lugar é o sinal do jogador. Dos lados aparece o mesmo cenário do minimapa, que escurece aos poucos; clicar nele não marca nada.
- O mapa não sai da vista. Clicar só conta se o cursor andou menos de 4 px.
- Os sinais têm tamanho fixo. Ordem, de baixo para cima: marcos, passagens, pessoas, missões, seus pontos, destino, você.
- Nomes de lugares e dos seus pontos ficam sempre visíveis; os de pessoas e marcos, ao passar o cursor ou a partir de 240%. Se dois nomes se cobrem, some o do sinal que está mais embaixo na ordem.
- As setas precisam parar no mapa (`stopPropagation`); hoje `menuKeys.ts` as usa para trocar o foco.

### Pontos

**Marcar.** Clique num lugar vazio, ou `Enter` com o mapa em foco para marcar no centro. Um sinal provisório aparece e o balão abre ao lado, dentro da vista, já com o cursor no nome.

- `Nome do ponto`: até 24 letras. Vazio, usa o nome do sinal.
- Sinais: `Bandeira`, `Tesouro`, `Perigo`, `Erva`, `Acampamento`, `Estrela`.
- `Marcar` (também `Enter`) e `Marcar e seguir`. `Esc` ou clicar fora desiste; esse `Esc` não fecha o mapa.

**Mudar.** Clique num ponto seu, no mapa ou na lista. O mesmo balão abre com nome e sinal, que valem na hora, e os botões `Seguir` (ou `Parar de seguir`) e `Remover`. Escolher na lista também centra o mapa.

**Ir sem marcar.** Botão direito em qualquer lugar segue aquele local. De novo no destino, para.

**Seguir.** Só um destino por vez. No mapa, aro tracejado e linha até você. No minimapa, linha e o sinal, preso à borda se estiver longe. No mundo, uma seta de brasa a 60 unidades do personagem aponta a direção, e o destino ganha um aro no chão quando entra na tela. Chegando a 90 unidades, a seta some e aparece `Você chegou: Cogumelos raros`. A linha é reta: mostra direção, não caminho.

**Limites.** O título mostra `4 de 60`. Em 60, o balão dá lugar a `Você já tem 60 pontos. Remova um para marcar outro.` Sem nenhum: `Clique no mapa para marcar um ponto.`

**Marcos e passagens.** Marco aceso viaja ao clicar, e o nome acessível continua `Viajar: Marco da Vila`. Marco apagado mostra `Ainda não encontrado`. Clicar numa passagem ou pessoa abre só `Seguir`.

**Lugares.** O escolhido troca o mapa à vista. Lugar não visitado fica desligado, com os níveis à mostra, para ajudar a decidir aonde ir.

**Mostrar no mapa.** Embaixo, quatro caixas: `Moradores`, `Marcos`, `Passagens`, `Seus pontos`. Desligada, fica riscada. Existem porque 60 pontos podem cobrir o resto. Missões, destino e você aparecem sempre.

## Mochila

![Mochila com a comparação](interface/mochila-comparar-1080.webp)

![Mochila sem o cursor em cima de um item](interface/mochila-1080.webp)

Estas duas são do jogo. A maquete `inventario.html` mostra a ideia anterior, em que as fichas cobriam o personagem.

**À esquerda, o personagem.** No centro, o desenho do jogo, respirando (parado, com movimento reduzido), 3 vezes ampliado, ou 2 em janela com menos de 980 px de altura, com a arma da mão. Arrastar na horizontal gira; com o foco nele, as setas para os lados também. De um lado: Cabeça, Pescoço, Peito, Mãos. Do outro: Anel 1, Anel 2, Pernas, Pés. Embaixo, as oito armas em duas linhas de quatro, com a etiqueta `1`, `2` ou `3` nas que estão nas teclas, e ao lado Poder, Vida e Defesa.

O desenho do personagem muda com o gênero e a arma, não com a armadura. Por isso as peças ficam em casas próprias em volta dele, e nenhuma parece desenhada no corpo. A tela não precisa explicar isso.

**À direita, a mochila.** Oito casas por linha. Cinco linhas; com o Alforje são oito, e a grade rola a partir da quinta. Acima, `Tudo`, `Armas`, `Armaduras`, `Joias` e a ordem `Recentes`, `Melhores`, `Raridade`, `Nível`. Abaixo, poções e materiais, o botão de desmontar e as moedas. Com mais de nove materiais eles ocupam duas linhas, e a grade cede uma: o painel não muda de tamanho.

Cada casa mostra o ícone, o nível, a joia da raridade, uma seta verde se melhora algo, ou um cadeado se o nível é alto demais.

### Comparar

- Passar o cursor ou o foco do teclado abre duas fichas: a peça e, ao lado, `Vestido agora`. A casa correspondente no personagem acende.
- **As fichas nunca cobrem o personagem nem a mochila.** Elas têm um lugar reservado à direita do painel, sobre o cenário. Por isso o painel fica deslocado para a esquerda e não se mexe quando elas abrem ou fecham. As de itens vestidos abrem no mesmo lugar.
- Em janela larga (1920x1080, 2560x1440), as duas ficam lado a lado, a peça encostada na mochila. Nas outras, uma embaixo da outra, com a peça em cima, numa coluna de 19rem.
- Começam na altura do painel e sobem se faltar espaço. Se ainda não couberem, encolhem nesta ordem: a vestida mais justa; só nome e valor dela; um anel só; a segunda troca resumida (`E mais 5 diferenças.`); e só a peça.
- Sem item escolhido, o lugar mostra uma ajuda curta: como comparar e como vestir.
- Em `Trocando pelo que você veste`, só o que muda, com Poder primeiro, depois o que melhora e o que piora: seta, nome e valor com sinal.
- Casa vazia: `Você não veste nada aqui.` e todos os valores como ganho.
- Anel compara com os dois. A melhor troca vem primeiro, com o título `Melhor troca: no lugar do Anel 2`; a outra vem abaixo, menor. Dedo livre: `Melhor troca: no Anel 2, que está vazio`. `Vestir` faz a melhor; o segundo botão é `Pôr no Anel 1`.
- Nível alto demais: `Precisa do nível 15. Você está no 12.` e `Vestir` desligado.
- As fichas aparecem 80 ms depois de o cursor parar e trocam na hora entre casas vizinhas. Ao sair, esperam 140 ms, para dar tempo de levar o cursor até elas.

### Vestir

| Ação | Mouse | Teclado |
|---|---|---|
| Fixar a ficha, para usar os botões | Clique | `Enter` |
| Vestir | Clique duplo, botão direito, `Vestir`, ou arrastar até a casa | `Enter` de novo |
| Tirar | Clique duplo ou botão direito na casa, ou arrastar até a mochila | `Enter` duas vezes |
| Desmontar | Botão na ficha; o segundo clique confirma | `Delete` duas vezes |
| Andar pelas casas | | Setas, para a casa ou o botão mais próximo; `Tab` segue a ordem da tela |
| Pôr arma numa tecla | Botões `1`, `2` e `3` na ficha da arma | `1`, `2` ou `3` com a arma em foco |

- Arrastando, as casas onde a peça serve pulsam em brasa. Soltar fora não faz nada. O arrasto começa depois de 6 px.
- Mochila cheia ao tirar: a peça fica no lugar e a ficha dela mostra `A mochila está cheia.`
- Armas não são tiradas, só trocadas.
- Peça de nível alto demais não pode ser arrastada.
- Os botões de tecla vêm sob o título `Levar para a luta na tecla`.
- Filtro sem resultado: `Nada deste tipo na mochila.`
- Desmontar em grupo pergunta antes, no lugar do botão: `Desmontar 7 itens por 96 moedas?`, com `Desmontar` e `Manter`.
- Só pode haver um botão chamado `Vestir` na tela.

## Atributos

![Atributos](interface/atributos-1080.webp)

À esquerda, os seis atributos, cada um com total, quanto vem do equipamento, o que faz e os botões `+1` e `+5`. À direita, a ficha, com `Abates` no fim. Embaixo, a ascensão: cinco engastes com o que cada uma traz.

Passar o cursor em `+1` ou `+5` mostra na ficha o que mudaria, se o dado já existir na tela; não vale criar um cálculo novo só para isso. Sem pontos: `Você ganha 3 pontos por nível.` (o número vem de `ATTRIBUTE.pointsPerLevel`) e botões desligados. No nível 100, `Ascender` entra ao lado do título da ascensão, como ação principal. Confirmações abrem no lugar do botão, como hoje.

## Habilidades

![Habilidades](interface/habilidades-1080.webp)

À esquerda, as oito armas em lista vertical, com proficiência e progresso. É aqui que as abas de hoje quebravam em duas linhas. À direita, as dez habilidades em duas colunas. As que estão numa tecla têm o aro aceso e a tecla ao lado do nome. As bloqueadas mostram cadeado e `Proficiência 16`.

Escolher uma habilidade acende as quatro teclas no rodapé e pergunta `Em qual tecla fica Círculo de Chamas?`. Clicar numa tecla, ou apertar `Q`, `E`, `R` ou `F`, define. Também dá para arrastar. Sem nada escolhido: `Escolha uma habilidade e depois a tecla.`

## Pausa

![Pausa](interface/pausa-1080.webp)

Uma placa pendurada por correntes, a 24% do alto. Desce em 180 ms; com movimento reduzido, só aparece. Configurações, Controles e `Voltar ao título?` usam a mesma placa, mais larga (34rem) quando preciso.

## As outras telas

**Abas e fechar.** As cinco telas do personagem dividem o mesmo cabeçalho: abas encostadas no alto do painel, a aberta com risco de brasa, e `Fechar` à direita. O título da tela continua no código, só para leitor de tela.

**Missões.** Três grupos: em andamento, novas e concluídas. Numa nova, a fala é a do pedido e o botão é `Aceitar missão`, que fecha o diário. `.painel` com a lista à esquerda em `.recuo` (20rem, `.linha`) e a missão à direita sobre as tábuas. Objetivos com visto ou contagem, recompensas em `.casa`. `Seguir no mapa` usa o destino do mapa, se a missão tiver um local conhecido.

**Conversa e loja.** `.painel` baixo, na parte de baixo da tela, para a pessoa continuar visível: nome em título, fala em texto corrido e respostas em `.linha`. A loja usa duas colunas como a mochila, com a mercadoria à esquerda e o que é seu à direita, e as mesmas fichas de comparação. Preço que não dá para pagar fica em `--pior` com `Faltam 40 moedas`.

**Melhorar.** Mesma grade da loja: peças vestidas à esquerda, com as três armas primeiro; o cartão no meio; preço, material e o valor antes e depois à direita. Na loja, cada linha reserva o lugar do desenho, e nomes longos quebram em duas linhas.

**Missão cumprida.** `.painel` no centro, 38rem: título, a fala de quem pediu, as recompensas em `.casa` e dois botões, `Recolher recompensa` e `Depois`. Depois de recolher, o aviso diz o que veio e quem tem missão nova.

**Documento.** `.papel` sozinho, 38rem no máximo, texto em `--tinta` a 1,15rem. Sem madeira em volta: é o objeto que está na mão. `Fechar` fica abaixo, fora do papel.

**Título.** O cenário já existente, o nome em Grenze Gotisch e os botões empilhados, 20rem de largura. `Continuar` é a ação principal; sem personagem salvo, é `Novo personagem`.

**Criar personagem.** `.painel` com o personagem num `.recuo` à esquerda, como na mochila, e as escolhas à direita: nome, gênero em `.opcoes` e as classes em casas com nome e uma linha de texto. `Começar` é a principal.

**Personagens.** `.painel` com uma `.linha` por personagem: desenho pequeno, nome, nível e lugar. As ações ficam à direita da linha escolhida. `Apagar` confirma no lugar.

**Configurações.** `.painel` com grupos separados por `.sulco`. O controle deslizante usa `.barra` com um cravo de ferro como puxador; caixas usam `.casa` de 16 pontos com o visto.

**Carregando.** Fundo escuro, nome do lugar em Grenze e uma `.barra.fina.brasa` de 20rem. Nada se move além da barra.

**Morte.** `Você caiu` em Grenze Gotisch sobre o jogo escurecido, sem painel, e o botão principal embaixo.

**Chegada a um lugar.** O nome em Grenze Gotisch, no terço de cima, por 2,5 s, com sombra e sem moldura.

## O que não mudar

Os testes em `tests/e2e/game.spec.ts` acham as coisas por estes nomes.

**Botões:** `Novo personagem`, `Começar`, `Continuar` (e `Continuar… Aldren, nível 4`), `Personagens`, `Configurações`, `Jogar`, `Exportar`, `Apagar`, `Manter`, `Voltar ao título`, `Salvar e voltar`, `Vestir`, `Mais 5 de Agilidade`, `Aceitar missão`, `Receber recompensa`, `Comprar e vender`, `Comprar` seguido de número, um que começa com `5` (comprar cinco poções), `Tecla R: Meteoro`, os que começam com `Meteoro` e `Chuva de Flechas`, `Vale de Greenfall`, `Lugar desconhecido` (seis), e os que contêm `Pele de lobo`, `Água turva` (com `Concluída`), `20 goblins` e `Inscrição do marco`. Na morte, um com `renascer`, `levantar` ou `voltar`.

**Outros:** títulos `Habilidades` e `Fogueiras do outro lado`; aba com `Arco`; lista `Missões`; imagem `Mapa: Vale de Greenfall`; janela `Inscrição do marco`; campos `Nome` e `Música`; opções `Masculino`, `Feminino` e os nomes das classes.

**Textos:** `Falar com Maeve`, `Falar com Ilda`, `Falar com Bram`, `Ler: Inscrição do marco`, `Aldren foi trazido.`, `Nenhum personagem salvo neste computador.`

**Seletores:** `.overlay` (só enquanto há tela aberta), `.vitals`, `.cells button.cell` (itens da mochila), `#game canvas`, `input[type=file]`.

Três cuidados:

- As casas da mochila precisam manter a classe `cell` junto de `casa`.
- No mapa, passagens e pontos seus não podem ser botões com o nome de um lugar, senão `Vale de Greenfall` acha dois. Trate o clique na área do mapa e dê a cada sinal um texto comum. Na lista `Seus pontos`, use `aria-label` com `Seu ponto:` antes do nome.
- `Marcar`, `Seguir` e `Remover` são nomes novos e não batem com nenhum existente.

## Refazer as imagens

```
python tools/ui/kit.py
npx vite --port 5201
node docs/interface/fotografa.mjs
```

O primeiro comando precisa de `numpy` e `Pillow` e gera sempre os mesmos arquivos. As maquetes usam o `theme.css` de verdade; `docs/interface/telas.css` tem só a disposição e foi o ponto de partida dos arquivos em `src/ui/css/`, que são os que valem no jogo.

## Medição (0.9.0)

O minimapa custa cerca de 0,12 ms por quadro. Em três rodadas com ele e três sem ele, a média ficou igual: 17,1 ms por quadro, 60 quadros por segundo (tela de 480x270, desenhada pelo processador, sem placa de vídeo).
