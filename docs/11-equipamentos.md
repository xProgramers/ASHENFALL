# Arte dos equipamentos

`public/assets/ui/itens.png` tem 319 desenhos de 48 pontos: 75 modelos em 4 acabamentos e 19 lendários. É a mesma folha na mochila, na loja, na ficha, na barra de armas e no chão. Sai de `python tools/itens/gera.py` (numpy, scipy e Pillow).

| Arquivo em `tools/itens` | O que tem |
|---|---|
| `forja.py` | Materiais (rampas de 7 tons), relevo, luz do alto à esquerda, contorno e brilho. `Tema` cruza modelo e raridade. |
| `armas.py`, `armaduras.py` | Uma função por tipo: `(modelo 1 a 5, acabamento 0 a 3)`. |
| `lendarios.py` | Uma função por lendário, com o mesmo id de `uniques.ts`. |
| `prova.py` | Folha de prova para olhar um tipo de uma vez. |

O **modelo** decide matéria e silhueta (couro, ferro, aço, azinhavre do pântano, osso de Mourning). A **raridade** decide o acabamento: comum gasto e liso; incomum com latão, verde e uma pedra; raro em prata, ouro e azul, com runas; épico com pontas, ouro e energia roxa.

Para acrescentar um lendário, faça a função, ponha em `LENDARIOS` e rode o `gera.py`. O teste `arte.test.ts` acusa peça sem desenho.

Chapéus e túnicas de mago são os modelos 6 a 10 de cabeça e peito. Têm uma linha própria na folha (`tools/itens/magia.py`) e, no corpo, `tools/art/roupa/magia.py`.

## Ao cair

`src/game/views/dropShow.ts` guarda o espetáculo de cada raridade: altura do salto, facho, poça de luz, fagulhas, anéis, brasas, raios e tremor. Comum não tem nada, para os outros valerem. Com movimento reduzido no sistema ficam só a luz parada e o nome.

## No corpo

Elmo, peito, luvas, calças e botas mudam o personagem no jogo, na mochila e na ficha: 5 modelos em 4 acabamentos por lugar e os 6 lendários de armadura, no herói e na heroína. Lugar vazio mostra a roupa de viajante. Anéis e amuletos não aparecem.

**Arte** (`tools/art/roupa`, guia em `LEIA.md`): cada peça é esculpida sobre os ossos do herói e desenhada em todos os clipes e direções. Sai uma folha por peça, `public/assets/wardrobe/<herói>/<lugar>-<modelo><a|b|c|d>.ves`, com a cor e a **profundidade** de cada pixel. O formato está descrito em `grava`, no `motor.py`.

| Comando (Python de `tools/art`) | Para quê |
|---|---|
| `roupa/veste.py prova x.png --so "conjunto 3c" --clipes idle:0,attack1:3` | Olhar peças juntas antes de gravar |
| `roupa/veste.py gera --so torso-3c` | Gravar uma peça; sem `--so`, todas; `--falta`, só as que não existem |

O movimento dos ossos e dos panos é calculado uma vez por herói e guardado em `.cache` (uns 5 minutos cada). Mudou pose, clipe ou esqueleto: apague a pasta e gere tudo.

**No jogo:** ao vestir, `src/shared/wardrobe` abre as folhas do que está no corpo e, para cada quadro, fica com o pixel mais perto; depois aplica o vinco e o contorno. Por isso qualquer combinação encaixa sem desenho próprio. O trabalho corre fora da linha principal (`src/services/wardrobe.worker.ts`), e o visual antigo fica na tela até o novo estar inteiro. `HeroSkin` cuida das texturas no jogo; a mochila usa a mesma composição.

**Armas na mão:** as 160 combinações de tipo, modelo e acabamento e os 10 lendários usam o mesmo desenho da mochila. `tools/art/roupa/arsenal.py` lê as formas de `tools/itens`, dá espessura a cada uma conforme a borda e o material, e as encaixa no punho. Mudou o desenho na mochila, `gera --so arma-sword-3c` atualiza a mão. Exceções: o livro, fechado na mochila, é esculpido aberto com os mesmos materiais; corda, flecha e virote são peças próprias, porque se mexem. Lugar de arma vazio mostra a arma gasta. Trocar de arma não refaz o corpo. O escudo vem com a espada e não muda.

Para acrescentar uma arma lendária: o desenho em `tools/itens/lendarios.py`, o id em `LENDARIO` (`arsenal.py`) e em `LEGENDS` (`names.ts`), e `gera --so <id>`.

Para acrescentar um lendário de armadura: a função em `LENDARIOS` do módulo do lugar, o id em `LENDARIO` (`veste.py`) e em `LEGENDS` (`names.ts`), e `gera --so <id>`. O teste `vestuario.test.ts` acusa peça sem folha.
