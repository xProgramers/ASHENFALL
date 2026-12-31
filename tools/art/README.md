# Personagens: modelo 3D por script → sprites 2D

Tudo é gerado por código: não há arquivo `.blend` nem material de terceiros.

| Arquivo | O que faz |
|---|---|
| `heroi.py` | Forma, cores e panos de `hero-m` e `hero-f`, e a espada |
| `armas.py` | As outras sete armas, e quais clipes cada uma usa |
| `efeitos.py` | Efeitos das habilidades (`public/assets/effects`), sem Blender: `efeitos.py public/assets/effects previa.png` |
| `modelos.py` | Forma, cores e panos do `goblin`; `constroi(id)` escolhe o personagem |
| `tipos.py`, `bichos.py`, `gente.py` | Geleia, lobo e javali; bandidos, cavaleiro e moradores; clipes de cada um |
| `mourning.py` | Aranha e sapo, com esqueleto próprio; roupas e jeito da gente de Mourning |
| `clipes.py` | Animações (poses-chave, tempos, passada) |
| `esqueleto.py` / `pano.py` | Ossos e cinemática inversa / simulação de capa, saia e trança |
| `escultura.py` | Volumes esculpidos e pintura por vértice |
| `render3d.py` | Blender/Cycles: câmera, sol, passes com 6×6 amostras por pixel de arte |
| `pixel.py` | Pixel art: tons por votação, contorno de um pixel, paleta única por personagem |
| `gera.py` / `atlas.py` | Quadros soltos / atlas e manifesto |
| `folha.py` / `valida.py` | Folha de contato / conferência final |

## Preparar (uma vez, fora do repositório)

```sh
python3.13 -m venv ~/venv-arte
~/venv-arte/bin/pip install bpy==5.3.1 scipy scikit-image pillow OpenEXR
```

Se o `pip` não achar o `bpy`, baixe o wheel em <https://download.blender.org/pypi/bpy/> e instale o arquivo. Não precisa de placa de vídeo.

## Refazer

```sh
PY=~/venv-arte/bin/python; Q=/tmp/quadros        # Q fica fora do git
for i in 0 1 2; do $PY tools/art/gera.py hero-m $Q --parte $i/3 & done; wait
# arco e cajado: nos clipes comuns, só a camada da arma
for a in arco cajado; do $PY tools/art/gera.py hero-m $Q --arma $a; done
$PY tools/art/atlas.py $Q hero-m public/assets/characters
$PY tools/art/valida.py
```

Cada herói leva cerca de 10 minutos com 3 processos; o goblin, cerca de 4.

Para testar só um pedaço: `gera.py hero-m $Q --clipes attack1 --dirs E,S`, depois
`folha.py $Q hero-m attack1 E,S 2 folha.png`. O `atlas.py` exige todos os clipes e direções.

O `cavaleiro` e a `morvana` usam um quadro maior: rode `gera.py`, `atlas.py` e `valida.py` com `QUADRO=160`. No cavaleiro, a ponta da espada encosta na borda em 9 quadros, e o `valida.py` os acusa.

## Mudar uma animação

Em `clipes.py`, cada chave é `(tempo em ms, {canal: valor})`; o cabeçalho do arquivo explica os canais.
Nos golpes, `[(100, 3), (80, 4), (180, 5)]` significa preparo, fase ativa e recuperação, com duração e número de quadros.
Em `passo(...)`, `S` é a passada em px de tela e vira `strideLength`: o pé fica cravado se o jogo andar essa distância por laço.

## Nova arma na camada `weapon`

1. Em `heroi.py`, copie `espada()` com outro nome. Ela trabalha no espaço da mão direita:
   punho em `(0, 0, 0)`, lâmina para `-Y`, fio em `±Z`. Devolva uma lista de peças presas a `'maoR'`.
2. Troque `arma=espada(sk, c)` no fim de `heroi()` pela nova função.
3. Rode `gera.py` para os dois heróis. O corpo não muda; a arma já sai recortada pelo que está na frente dela.
4. Em `atlas.py`, o nome da camada (`sword`) define o arquivo. Para manter as duas armas, gere em outra
   pasta de quadros, renomeie `sword` para o nome novo e chame `camada(...)` com ele.
   Os nomes dos quadros são iguais, então o jogo só precisa trocar a textura.

Mantenha a ponta a no máximo ~66 unidades do punho; acima disso a estocada sai do quadro (o `valida.py` avisa).

## Camadas

`legs` (só heróis), `body` e `sword`. Pernas e tronco são separados para o personagem correr numa direção e golpear em outra;
`hips`, no manifesto, guarda o quadril de cada quadro e o jogo encaixa um no outro. Em `dodge` e `death` (`INTEIROS`, em `gera.py`)
as pernas vão desenhadas no corpo.

## Medidas

Cada personagem tem sua câmera em `CAMERAS` (`render3d.py`): inclinação, px por unidade e quanto a vertical é esticada
para o corpo não parecer achatado. Heróis: 40°, 0,80 px, 2%. Goblin: 45°, 0,83 px, 10%.
SE/NE não giram exatos 45°/135°: o ângulo sai da inclinação, para coincidir com a diagonal na tela.
O passo é corrigido por direção (`chao` em `clipes.py`), então o pé continua cravado se a câmera mudar.

O quadro tem 96 px de arte e cada pixel cobre 2 unidades do mundo, a mesma grade do cenário (`ART_SCALE`). As poses e passadas
continuam escritas na escala antiga, de um quadro de 256 (`VQ`); `MUNDO` converte. `VOLUME`, em `personagem.py`, aumenta cabeça,
mãos e botas para lerem em poucos pixels. De frente e de costas a passada de corrida é encurtada, senão a perna estica na tela:
por isso o `valida.py` acusa ali um deslize pequeno do pé.
