"""Desenhos do que se acha fora da estrada: baú, objetos de missão e pegadas.
Uso: python3 tools/world/achados.py   (precisa de Pillow). Grava public/assets/world/achados.png e .json."""
import json, math
from pathlib import Path
from PIL import Image

raiz = Path(__file__).resolve().parents[2]
mundo = raiz / 'public/assets/world'
props, quadros = Image.open(mundo / 'props.png').convert('RGBA'), json.loads((mundo / 'props.json').read_text())['frames']
TINTA, ESC, MAD, CLARA, LUZ = '#2b1a24', '#6b4234', '#98643f', '#bb8558', '#d9a873'
FERRO, FCLARO, OURO, OCLARO = '#4d5666', '#8492a0', '#c98a2e', '#f2cf6b'

def pronto(nome):
    f = quadros[nome]['frame']
    return props.crop((f['x'], f['y'], f['x'] + f['w'], f['y'] + f['h']))

def cor(h, a=255): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) + (a,)
def caixa(im, x0, y0, x1, y1, c):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1): im.putpixel((x, y), cor(c))

def bau(aberto):
    im = Image.new('RGBA', (34, 32))
    topo = 2 if aberto else 6
    # corpo
    caixa(im, 2, 16, 31, 30, TINTA); caixa(im, 3, 17, 30, 29, MAD)
    for y, c in ((17, CLARA), (21, ESC), (25, ESC), (29, ESC)): caixa(im, 3, y, 30, y, c)
    for x in (6, 13, 21, 27): im.putpixel((x, 19), cor(CLARA)); im.putpixel((x + 1, 23), cor(CLARA)); im.putpixel((x, 27), cor(CLARA))
    # tampa arredondada
    for y in range(topo, 17):
        r = max(0, 3 - (y - topo)); caixa(im, 2 + r, y, 31 - r, y, TINTA)
    for y in range(topo + 1, 16):
        r = max(0, 3 - (y - topo)); caixa(im, 3 + r, y, 30 - r, y, LUZ if y == topo + 1 else CLARA if y < topo + 4 else MAD)
    if aberto:
        caixa(im, 4, 8, 29, 16, TINTA); caixa(im, 5, 9, 28, 15, '#3d2630')
        for x in range(6, 28):
            h = 13 - (1 if x % 5 in (1, 2) else 0) - (1 if 11 < x < 21 else 0)
            caixa(im, x, h, x, 16, OURO)
            if x % 3 == 0: im.putpixel((x, h), cor(OCLARO))
    else:
        caixa(im, 3, 10, 30, 10, ESC); caixa(im, 2, 15, 31, 16, TINTA)
    # cintas e fecho
    for x in (6, 25):
        caixa(im, x, 17, x + 2, 29, FERRO); caixa(im, x, 17, x, 29, FCLARO)
        if aberto: caixa(im, x, 3, x + 2, 7, FERRO)
        else: caixa(im, x, 7, x + 2, 14, FERRO); caixa(im, x, 7, x, 14, FCLARO)
    caixa(im, 14, 14, 19, 21, TINTA); caixa(im, 15, 15, 18, 20, OURO); caixa(im, 15, 15, 18, 15, OCLARO); caixa(im, 16, 17, 17, 18, TINTA)
    return im

def ferro():
    im = Image.new('RGBA', (30, 42)); im.paste(pronto('caixote1'), (0, 4))
    caixa(im, 2, 4, 27, 9, '#3d2630')
    for x, y in ((3, 4), (11, 2), (19, 4), (7, 0), (15, 0)):
        caixa(im, x, y, x + 8, y + 5, TINTA); caixa(im, x + 1, y + 1, x + 7, y + 4, FERRO); caixa(im, x + 1, y + 1, x + 7, y + 1, FCLARO)
    return im

def filtro():
    im = Image.new('RGBA', (30, 42)); im.paste(pronto('barril'), (0, 4))
    for y in range(6, 13):
        meia = (9, 11, 11, 11, 11, 10, 8)[y - 6]
        for x in range(15 - meia, 15 + meia): im.putpixel((x, y), cor('#2a2a33' if (x * 7 + y * 5) % 4 else '#4b4b58'))
    # pano amarrado na boca e torneira
    caixa(im, 4, 13, 25, 14, '#e6dcc0'); caixa(im, 4, 15, 25, 15, '#b5a888')
    caixa(im, 13, 31, 16, 34, TINTA); caixa(im, 14, 32, 15, 33, FCLARO); caixa(im, 14, 35, 15, 39, '#8cc7d9')
    return im

def flechas():
    im = Image.new('RGBA', (34, 42)); im.paste(pronto('caixote2'), (4, 8))
    for i, x in enumerate((7, 11, 15, 19, 23, 26)):
        t = (3, 0, 2, 1, 0, 3)[i]
        caixa(im, x, t + 5, x, 13, LUZ); caixa(im, x - 1, t, x + 1, t + 5, TINTA); caixa(im, x, t, x, t + 5, '#e6dcc0')
        im.putpixel((x - 1, t + 2), cor('#b8453a')); im.putpixel((x + 1, t + 2), cor('#b8453a'))
    return im

def comida():
    im = Image.new('RGBA', (46, 42)); im.paste(pronto('caixote2'), (18, 8), pronto('caixote2')); saco = pronto('saco'); im.paste(saco, (0, 12), saco)
    for x, y in ((21, 3), (30, 2), (26, 6)):
        caixa(im, x, y, x + 9, y + 6, TINTA); caixa(im, x + 1, y + 1, x + 8, y + 5, '#c9853f'); caixa(im, x + 2, y + 1, x + 7, y + 2, '#eab96d')
        im.putpixel((x + 3, y + 3), cor('#8a5526')); im.putpixel((x + 6, y + 3), cor('#8a5526'))
    return im

def pegada(ang):
    """Sola de bota vista de cima, já girada: girar o desenho pronto estragaria os pontos. Embaixo, a borda clara da terra amassada."""
    L = 24; im = Image.new('RGBA', (L, L)); c, s = math.cos(ang), math.sin(ang)
    def dentro(x, y):
        dx, dy = x + .5 - L / 2, (y + .5 - L / 2) * 1.25; u, v = dx * c + dy * s, dy * c - dx * s
        return (u - 2.4) ** 2 / 27 + v ** 2 / 10 <= 1 or (u + 6) ** 2 / 7 + v ** 2 / 7 <= 1
    for y in range(L):
        for x in range(L):
            if dentro(x, y): im.putpixel((x, y), cor('#1d1720', 225))
            elif dentro(x, y - 1): im.putpixel((x, y), cor('#d9c08a', 120))
    return im

GIROS = 16
folha = {'bau': bau(False), 'bau-aberto': bau(True), 'ferro': ferro(), 'filtro': filtro(), 'flechas': flechas(), 'comida': comida()}
folha |= {f'pegada-{i}': pegada(i / GIROS * 2 * math.pi) for i in range(GIROS)}
x = alto = 0; pos = {}
for n, im in folha.items(): pos[n] = x; x += im.width + 2; alto = max(alto, im.height)
out = Image.new('RGBA', (x, alto)); frames = {}
for n, im in folha.items():
    out.paste(im, (pos[n], 0)); w, h = im.size
    frames[n] = {'frame': {'x': pos[n], 'y': 0, 'w': w, 'h': h}, 'rotated': False, 'trimmed': False, 'spriteSourceSize': {'x': 0, 'y': 0, 'w': w, 'h': h}, 'sourceSize': {'w': w, 'h': h}}
out.save(mundo / 'achados.png'); (mundo / 'achados.json').write_text(json.dumps({'frames': frames, 'meta': {'image': 'achados.png', 'size': {'w': x, 'h': alto}, 'scale': '1'}}, separators=(',', ':')) + '\n')
