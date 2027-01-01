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

## Ao cair

`src/game/views/dropShow.ts` guarda o espetáculo de cada raridade: altura do salto, facho, poça de luz, fagulhas, anéis, brasas, raios e tremor. Comum não tem nada, para os outros valerem. Com movimento reduzido no sistema ficam só a luz parada e o nome.
