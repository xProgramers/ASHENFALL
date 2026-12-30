# Cenário de Greenfall

Scripts que desenham, por código, toda a arte do primeiro mapa e montam o arquivo do Tiled. O resultado é sempre idêntico (sementes fixas).

```bash
python3 -m venv .venv && .venv/bin/pip install numpy pillow scipy
.venv/bin/python tools/world/gerar.py     # ~20 s; grava em public/assets/world
npx vitest run tests/unit/map.test.ts     # confere alcance, áreas de inimigos e erros
```

| Arquivo | Papel |
|---|---|
| `paleta.py` | Paleta-mestre. Nenhuma cor é usada fora dela |
| `tracado.py` | Caminhos, riacho e clareiras (px de arte) |
| `arvores.py`, `props.py` | Objetos: árvores, mato, ruínas, casas, acampamento |
| `chao.py` | Chão contínuo, folha de detalhes e reflexos da água |
| `gerar.py` | Posição de cada objeto, colisões e exportação |

## O que sai

- `greenfall-01.tmj`: abre no Tiled 1.9 ou mais novo. 60×44 tiles de 32 px; o jogo exibe tudo em 2×.
- `ground.png` (chão pintado, cada tile é único), `details.png` (flores, folhas, seixos reutilizáveis).
- `props.png` + `props.json`: atlas do jogo. `props-tiled.png`: mesma arte montada, usada só pelo editor.

## Editar no Tiled

Pode mover objetos em `props`, formas em `collision` (só retângulos e círculos, com `blocksProjectiles` e, no que é baixo, `blocksSight` falso), pontos em `spawns` e `player`.

- **`gerar.py` sobrescreve o mapa.** Para manter uma mudança, faça-a no script.
- As sombras no chão são pintadas em `ground.png`; mover um objeto no Tiled não move a sombra dele.
- A colisão não acompanha o objeto: mova também a forma correspondente.
