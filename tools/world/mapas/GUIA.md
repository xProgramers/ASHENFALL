# Como fazer um mapa grande

Cada mapa é um arquivo `mapas/mN.py`. O gerador lê as constantes, traça o terreno, planta a mata, calcula a colisão e grava o `.tmj`.
Todas as medidas são em **px de arte** (1 px de arte = 2 unidades do jogo). A tela do jogador mostra cerca de **995 × 560 px**; ele corre 122 px por segundo; o corpo tem raio 9.

`mapas/m1.py` é o exemplo completo de mapa aberto. Leia-o inteiro antes de começar.

## O que o jogador precisa encontrar

O jogo é de caçar, subir de nível e explorar. O dono do jogo pediu, com estas palavras: "caminhar bastante por todos os cantos do mapa, encontrando inimigos diferentes, de níveis diferentes dentro desse mesmo mapa, e com loots diferentes", "não deixem pontos cegos no mapa onde o jogador fica preso ou que não consegue passar", "cada mapa vai ser diferente do outro, com suas características".

1. **Personalidade.** Olhando só a miniatura deve dar para dizer qual mapa é. O que o torna diferente é o traçado (lagoa enorme, ilhas ligadas por passarelas, ruas e quarteirões, leque de galerias), não só os enfeites.
2. **Dez a dezesseis lugares com nome**, cada um reconhecível de longe por uma composição própria de peças, com um motivo para ir até lá: grupo forte, elite, papel, vista.
3. **Dificuldade em gradiente.** Fraco perto da entrada, forte nos cantos distantes. Quem chega vê sempre um caminho do nível dele.
4. **Circulação em anéis.** Todo lugar importante tem pelo menos duas saídas. Beco sem saída só se for curto e com recompensa.
5. **Espaço para lutar.** Peças nas bordas da clareira, miolo livre com pelo menos 200 px de lado a lado. Corredor de estrada com 90 px livres ou mais.
6. **Sem vazio e sem multidão.** Algo para fazer a cada tela, com respiro entre grupos. Alvo: 200 a 280 inimigos em mapa aberto, 120 a 180 em masmorra.

## Constantes

| Nome | Forma | Para que serve |
| --- | --- | --- |
| `COLS, LINS` | tiles de 32 px | tamanho do mapa |
| `INICIO` | (x, y) | onde se começa sem passagem; fica em chão livre |
| `CAMINHOS` | {nome: ([pontos], meia largura)} | trilhas de terra; abrem sozinhas a mata em volta |
| `ABERTOS` | [(x, y, raio x, raio y)] | clareiras garantidas |
| `CAMPO`, `BOSQUES` | fração, px | terreno aberto por ruído: que parte do mapa fica livre e o tamanho das manchas de mata |
| `FECHADOS` | [(x, y, rx, ry)] | mata garantida por cima do campo; trilhas e clareiras vencem |
| `LAGOS` | [(x, y, rx, ry)] | água, que bloqueia o passo mas não o tiro |
| `RIACHO`, `PONTES` | [pontos], [(x, y)] | rio vertical e onde ele tem ponte; a ponte cruza na horizontal, no x do rio naquele y |
| `SALAS`, `ZONA`, `ZONA_MAIS` | (x0, y0, x1, y1) | salas de parede reta; a zona (`"rocha"` ou `"tijolo"`) é a parte fechada. Dentro dela só o que está em `SALAS` abre, ou, na gruta (sem `SALAS`), `CAMINHOS` e `ABERTOS` |
| `LAJES` | (x, y, raio) | círculo de lajes no chão |
| `INIMIGOS` | (id, inimigo, x, y, raio, quantos, (nível mín, máx), segundos para voltar) | grupos fixos dos lugares |
| `REGIOES` | (x, y, [(inimigo, quantos, (mín, máx))]) | grupos soltos: enchem o campo aberto; vale a região de centro mais próximo; lista vazia = sossego |
| `MARCOS` | (id, nome, x, y) | arcos de viagem rápida e de renascimento. O id começa com `marco-` |
| `PASSAGENS` | (id, x, y, w, h, mapa, porta, (saída x, y)) | portas para outros mapas |
| `LUGARES` | (id, nome, x, y, raio) | lugares com nome |
| `MORADORES`, `PAPEIS`, `SOIS`, `SAIDAS`, `BORDO` | como em `m1.py` | gente, documentos, feixes de sol, furos na borda, tom de outono |
| `PAPEIS_DEPOIS` | [(id, x, y)] | papéis acrescentados a um mapa já pronto. Não reservam chão e não mudam o sorteio do cenário; por isso o ponto tem de estar livre no mapa como ele é |

`povoar(s)` coloca as peças: `s.por(nome, x, y)`. Os nomes estão em `catalogo()`, em `gerar.py`. `comum.py` tem `desloca`, `Afastada`, `trilha` e `anel`.
Peça nova só deste mapa: crie `pecas/mN.py` com `def pecas(): return {"nome": peca}`, no molde de `props2.py` e `props3.py` (mesma paleta, mesma luz do alto à esquerda, contorno, pé no chão). O nome da peça começa com `mN_`.

## Regras fixas

- **Mantenha os ids** de lugares, papéis, moradores, passagens e elites que já existem: missões e salvamentos dependem deles. `PASSAGENS` conserva id, mapa e porta de destino; só a posição muda. A numeração dos inimigos comuns é livre.
- Os níveis ficam dentro da faixa do mapa. Elite e chefe: 1 por área, nível único, volta em 300 s ou mais (chefe, 600 s). Comum: volta em até 30 s, a não ser que o id termine em `-guarda`.
- Marcos: 3 a 5 em mapa aberto, 2 ou 3 em masmorra. Um perto de cada passagem principal, nenhum colado ao chefe: a sala do chefe fica a 10 s ou mais do marco.
- Nenhum grupo a menos de 200 px (além do raio dele) de início, morador, marco ou saída de passagem.
- Não edite os outros mapas nem os arquivos comuns. Se precisar de algo neles, diga no relatório.

## Como trabalhar

Use sempre a sua própria pasta em `SAIDA`; nunca grave em `public/`.

```bash
RASCUNHO=1 SAIDA=$PASTA MAPA=N python gerar.py && SAIDA=$PASTA MAPA=N python verifica.py $PASTA/vista.png
```

O rascunho leva menos de um minuto (chão em cores lisas). `verifica.py` diz o que está errado e desenha a vista com contorno do chão andável, grupos, lugares e coordenadas. **Olhe a imagem a cada rodada**, inteira e em recortes. Sem `RASCUNHO`, o chão sai pintado (alguns minutos): faça isso no fim e olhe recortes de 1000 × 560 px dos lugares.

Está pronto quando: `verifica.py` diz "sem erros" e não há aviso de vazio nem de beco sem explicação; cada item da lista "O que o jogador precisa encontrar" foi conferido na imagem; e o chão pintado foi visto de perto em cada lugar com nome.
