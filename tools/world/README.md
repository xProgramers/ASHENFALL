# Cenário

Scripts que desenham, por código, toda a arte dos oito mapas e montam os arquivos do Tiled. O resultado é sempre idêntico (sementes fixas).

```bash
python3 -m venv .venv && .venv/bin/pip install numpy pillow scipy
for n in $(seq 8); do echo $n; done | MAPA= xargs -P 4 -I{} env MAPA={} .venv/bin/python tools/world/gerar.py   # ~2 min; grava em public/assets/world
npx vitest run tests/unit/map.test.ts     # confere alcance, áreas de inimigos e erros
```

| Arquivo | Papel |
|---|---|
| `paleta.py` | Paleta-mestre. Nenhuma cor é usada fora dela |
| `tracado.py` | Caminhos, riacho e clareiras (px de arte) |
| `arvores.py`, `props.py` | Objetos: árvores, mato, ruínas, casas, acampamento |
| `chao.py` | Chão contínuo, folha de detalhes e reflexos da água |
| `props2.py` | Objetos da gruta, das lavouras e do forte |
| `props3.py` | Objetos do pântano e da cripta |
| `mapas/m1.py` a `m8.py` | O que há em cada mapa: caminhos, inimigos, moradores, papéis, passagens e lugares |
| `gerar.py` | Posição de cada objeto, colisões e exportação |

## O que sai

- `greenfall-01.tmj` a `greenfall-04.tmj` e `mourning-01.tmj` a `mourning-04.tmj`: abrem no Tiled 1.9 ou mais novo. Tiles de 32 px; o jogo exibe tudo em 2×.
- `ground-<mapa>.png` (chão pintado, cada tile é único), `agua-<mapa>.png`, `mini-<mapa>.png` (tela do mapa), `details.png` (flores, folhas, seixos reutilizáveis).
- `props.png` + `props.json`: atlas de todos os mapas, gravado com `MAPA=1`. Os mapas 5 a 8 usam o bioma `pantano`, com paleta trocada em `paleta.py` e arquivos próprios terminados em `-pantano`, gravados com `MAPA=5`. `props-tiled.png`: mesma arte montada, usada só pelo editor.

## Editar no Tiled

Pode mover objetos em `props`, formas em `collision` (só retângulos e círculos, com `blocksProjectiles` e, no que é baixo, `blocksSight` falso), pontos em `spawns`, `player`, `npcs`, `documents` e `places`, e retângulos em `portals`.

- **`gerar.py` sobrescreve o mapa.** Para manter uma mudança, faça-a no script.
- As sombras no chão são pintadas em `ground-<mapa>.png`; mover um objeto no Tiled não move a sombra dele.
- A colisão não acompanha o objeto: mova também a forma correspondente.
