# Personagens: modelo 3D por script → sprites 2D

Tudo é gerado por código: não há arquivo `.blend` nem material de terceiros.

| Arquivo | O que faz |
|---|---|
| `heroi.py` | Forma, cores e panos de `hero-m` e `hero-f`, e a espada |
| `modelos.py` | Forma, cores e panos do `goblin`; `constroi(id)` escolhe o personagem |
| `clipes.py` | Animações (poses-chave, tempos, passada) |
| `esqueleto.py` / `pano.py` | Ossos e cinemática inversa / simulação de capa, saia e trança |
| `escultura.py` | Volumes esculpidos e pintura por vértice |
| `render3d.py` | Blender/Cycles: câmera, sol, passes a 1024 px |
| `pintura.py` | Acabamento 2D: três tons, luz de contorno, traço colorido, redução para 256 px |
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
$PY tools/art/atlas.py $Q hero-m public/assets/characters
$PY tools/art/valida.py
```

Cada herói leva cerca de 10 minutos com 3 processos; o goblin, cerca de 4.

Para testar só um pedaço: `gera.py hero-m $Q --clipes attack1 --dirs E,S`, depois
`folha.py $Q hero-m attack1 E,S 2 folha.png`. O `atlas.py` exige todos os clipes e direções.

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

Mantenha a ponta a no máximo ~66 unidades do punho; acima disso a estocada sai do quadro de 256 px (o `valida.py` avisa).

## Medidas

Cada personagem tem sua câmera em `CAMERAS` (`render3d.py`): inclinação, px por unidade e quanto a vertical é esticada
para o corpo não parecer achatado. Heróis: 40°, 0,80 px, 12%. Goblin: 45°, 0,83 px, 10%.
SE/NE não giram exatos 45°/135°: o ângulo sai da inclinação, para coincidir com a diagonal na tela.
O passo é corrigido por direção (`chao` em `clipes.py`), então o pé continua cravado se a câmera mudar.
