"""Peças só do Forte da Ordem da Brasa: engenhos do cerco, casas queimadas e a mobília das alas."""
import math

import numpy as np

from props import _bloco, _musgo, _tabua
from props3 import casa_ruina
from util import ARR, FOLHINHAS, Tela, folhagem, rng, ruido


def _roda(t, cx, cy, raio):
    """Roda de carro de guerra, vista de lado."""
    for a in range(0, 360, 3):
        x, y = math.cos(math.radians(a)), math.sin(math.radians(a))
        for q in range(4):
            t.ponto(cx + x * (raio - q), cy + y * (raio - q), "madeira", (5 if q == 0 else 3.6) - x - y * 0.8)
    for a in range(0, 180, 45):
        x, y = math.cos(math.radians(a)) * (raio - 3), math.sin(math.radians(a)) * (raio - 3)
        t.linha(cx - x, cy - y, cx + x, cy + y, "madeira", 4, 2)
    t.ret(cx - 3, cy - 3, 6, 6, "pedra", 3)
    t.ret(cx - 3, cy - 3, 4, 3, "pedra", 5)


def catapulta(semente=1, partida=False):
    """Trabuco do cerco: chassi sobre rodas, dois cavaletes e a haste no alto. Partida, a haste jaz no chão."""
    r = rng(semente)
    t = Tela(190, 176)
    pe = 160
    if not partida:  # haste com o contrapeso, atrás dos cavaletes
        t.linha(36, 92, 160, 22, "madeira", 2, 9)
        t.linha(35, 90, 159, 20, "madeira", 4, 6)
        t.linha(35, 88, 159, 18, "madeira", 6, 1)
        t.linha(158, 20, 170, 50, "couro", 4, 2)
        t.linha(162, 20, 176, 48, "couro", 3, 1)
        for y in range(12):
            t.ret(165 + abs(y - 6) * 0.5, 46 + y, 14 - abs(y - 6), 1, "couro", 5 - y * 0.25)
        _bloco(t, 20, 86, 34, 34, r, "madeira", 3.0, 5)
        for y in (92, 110):
            t.ret(20, y, 34, 3, "pedra", 4)
    for x in (12, 100):  # longarinas
        _tabua(t, x, 128, 80, 13, r, 3.8)
    _tabua(t, 18, 118, 156, 8, r, 4.6)
    for lado in (0, 1):
        x = 66 + lado * 46
        topo = 46 if not (partida and lado) else 88
        t.linha(x - 15, 130, x, topo, "madeira", 3, 8)
        t.linha(x - 16, 130, x - 1, topo, "madeira", 5, 4)
        t.linha(x + 17, 130, x + 1, topo, "madeira", 2, 7)
        t.linha(x + 16, 130, x, topo, "madeira", 4, 3)
    if not partida:
        t.linha(62, 50, 116, 50, "madeira", 3, 8)
        t.linha(62, 48, 116, 48, "madeira", 6, 2)
        t.ret(84, 46, 7, 9, "pedra", 4)
    else:
        t.linha(82, 122, 178, 152, "madeira", 2, 9)
        t.linha(82, 120, 178, 150, "madeira", 4, 6)
        t.linha(82, 118, 178, 148, "madeira", 6, 1)
        for i in range(5):
            t.linha(80, 116 + i * 2, 74 - r.integers(0, 6), 110 + i * 3, "madeira", 6)
    for x in (34, 150) if not partida else (34,):
        _roda(t, x, 142, 17)
    if partida:
        _roda(t, 120, 142, 13)
    t.contorno("madeira", 0)
    return {"camadas": [t], "pe": pe - 3, "cx": 94, "tipo": "fixo", "ret": (150, 26), "sombra": (84, 12)}


def ariete(semente=1):
    """Aríete largado: tronco com cabeça de ferro sob um telheiro de couro."""
    r = rng(semente)
    t = Tela(176, 108)
    pe = 96
    for x in (34, 122):
        _tabua(t, x, 34, 7, 48, r, 3.4, True)
    for y in range(30):  # telheiro
        for x in range(int(22 + y * 0.25), int(142 - y * 0.12)):
            t.ponto(x, 10 + y, "couro", 4.8 - y * 0.08 - (x % 24 < 2) * 1.6 + math.sin(x * 0.3 + y) * 0.4 - (x > 118) * 0.8)
    for x, y, w in ((44, 18, 14), (92, 24, 16), (118, 14, 10)):
        t.ret(x, y, w, 9, "madeira", 0)
    for y in range(15):
        v = (y - 7) / 7.5
        t.ret(12, 54 + y, 130, 1, "madeira", 4.6 - v * 1.8)
        l = 24 * math.sqrt(max(0, 1 - v * v))
        t.ret(140, 54 + y, 8 + l, 1, "pedra", 5 - v * 2)
    for x in (56, 104):
        t.ret(x, 40, 3, 30, "couro", 5)
    t.ret(140, 53, 5, 17, "pedra", 2)
    _tabua(t, 18, 76, 122, 8, r, 4.2)
    for x in (36, 122):
        _roda(t, x, 82, 13)
    t.contorno("madeira", 0)
    return {"camadas": [t], "pe": pe - 3, "cx": 84, "tipo": "fixo", "ret": (130, 20), "sombra": (76, 9)}


def estacas(semente=1, larg=92):
    """Cavalo de frisa: estacas aguçadas cruzadas num tronco."""
    r = rng(semente)
    t = Tela(larg + 24, 70)
    pe = 60
    n = larg // 15
    for passo in (0, 1):  # primeiro as que apontam para trás
        for i in range(n):
            x = 18 + i * 15 + r.integers(-1, 2)
            d = -13 if passo == 0 else 13
            t.linha(x - d, pe - 1, x + d, 12 + r.integers(0, 6), "madeira", 3 if passo == 0 else 4, 4)
            t.linha(x - d - 1, pe - 1, x + d - 1, 13, "madeira", 4 if passo == 0 else 6, 1)
        if passo == 0:
            _tabua(t, 10, 33, larg + 2, 8, r, 4.0)
    for i in range(1, n, 2):
        t.ret(12 + i * 15, 32, 5, 10, "couro", 5)
    t.contorno("madeira", 0)
    return {"camadas": [t], "pe": pe - 3, "cx": (larg + 24) / 2, "tipo": "fixo", "ret": (larg - 6, 14), "baixo": True, "sombra": (larg * 0.5, 7)}


def parapeito(semente=1, larg=104):
    """Parapeito da trincheira: sacos de terra sobre pranchas fincadas."""
    r = rng(semente)
    t = Tela(larg + 20, 62)
    pe = 50
    for x in range(10, larg + 6, 13):
        _tabua(t, x, pe - 22 - r.integers(0, 3), 11, 22, r, 3.3, True)
    for f in range(3):
        x = 8 + (f % 2) * 8
        while x < larg + 6 - (f % 2) * 8 - (r.integers(0, 24) if f == 2 else 0):
            w = int(r.integers(17, 22))
            for y in range(11):
                l = math.sin((y + 1.5) / 13 * math.pi) ** 0.35
                for k in range(int(w * (1 - l) / 2), int(w * (1 + l) / 2)):
                    t.ponto(x + k, pe - 25 - f * 8 + y, "bruma", 4.7 - y * 0.24 - (k > w * 0.75) * 0.9 + (f == 2) * 0.4)
            t.ponto(x + w // 2, pe - 21 - f * 8, "bruma", 1)
            x += w - 1
    t.contorno("madeira", 0)
    return {"camadas": [t], "pe": pe - 2, "cx": (larg + 20) / 2, "tipo": "fixo", "ret": (larg, 16), "baixo": True, "sombra": (larg * 0.5, 7)}


def casa_queimada(semente, larg=150, telha="telha"):
    """Casa que o fogo levou: telhado ruído até os caibros, paredes tisnadas, nada mais verde nem florido."""
    p = casa_ruina(semente, larg, telha)
    t = p["camadas"][0]
    r = rng(semente + 9)
    n = ruido(t.h, t.w, 30, r, 3)
    ys = np.where(t.a.any(1))[0]
    topo, base = ys[0], ys[-1]
    yy, xx = np.mgrid[0:t.h, 0:t.w]
    alto = 1 - (yy - topo) / (base - topo)
    v, g, b = (t.rgb[..., i].astype(int) for i in range(3))
    verde = t.a & (((g > v - 4) & (g > b + 24)) | ((b > g + 14) & (v > g + 40)))  # hera, musgo e flores
    t.campo(0, 0, verde, "rocha", 1.5 + n * 2)
    lado = 1 if semente % 2 else -1
    corte = topo + (base - topo) * (0.20 + 0.20 * np.sin((xx - p["cx"]) / larg * 3 * lado)) + (n - 0.5) * 46
    cume = int(np.argmax(t.a.sum(1) > larg * 0.6))  # acima dele só há a chaminé, que ficou de pé
    aberto = t.a & (yy < corte) & (yy >= cume)  # por cima da linha do fogo só sobram caibros e a cumeeira
    caibro = aberto & (((xx - int(p["cx"])) % 17 < 4) | ((yy - topo) % 26 < 3))
    t.campo(0, 0, caibro, "madeira", 1.6 + n * 1.6 - ((xx - int(p["cx"])) % 17 == 3))
    fundo = aberto & ~caibro
    t.campo(0, 0, fundo & (yy > cume + 14), "rocha", 0.6 + n)
    t.a[fundo & (yy <= cume + 14)] = False
    q = np.clip((n - 0.46 + alto * 0.34) * 3.4, 0, 1)[..., None] * 0.7
    cor = t.rgb * (1 - q) + np.array([33, 31, 49]) * q
    paleta = np.concatenate([ARR[k] for k in ("rocha", "madeira", "pano", "telha", "ardosia", "pedra", "reboco", "bruma")]).astype(float)
    sel = t.a & (q[..., 0] > 0.04)  # volta à paleta: a arte não inventa cor
    t.rgb[sel] = paleta[np.argmin(((cor[sel][:, None] - paleta[None]) ** 2).sum(2), 1)].astype(np.uint8)
    t.contorno("rocha", 0)
    return p


def escombro(semente, larg=110, alt=44):
    """Monte de cantaria caída da muralha."""
    r = rng(semente)
    t = Tela(larg + 24, alt + 34)
    cx, pe = (larg + 24) / 2, alt + 22
    pedras = []
    for _ in range(int(larg * alt / 95)):
        u = r.uniform(-1, 1)
        h = r.uniform(0, 1) * alt * (1 - abs(u) ** 1.6)
        pedras.append((h, cx + u * larg * 0.46))
    for h, x in sorted(pedras, key=lambda p: p[0]):
        w, a = int(r.integers(13, 23)), int(r.integers(9, 14))
        _bloco(t, x - w / 2, pe - h - a, w, a, r, tom=3.0 + r.uniform(-0.5, 1.1), topo=5)
    _musgo(t, t.a & ~np.roll(t.a, 5, 0), r, 0.45)
    t.contorno("pedra", 0)
    return {"camadas": [t], "pe": pe - 4, "cx": cx, "tipo": "fixo", "ret": (larg * 0.86, 20), "baixo": alt < 40, "sombra": (larg * 0.5, 9)}


def estante(semente=1, larg=88, caida=False):
    """Estante de livros da Ordem, encostada na parede."""
    r = rng(semente)
    t = Tela(larg + 12, 104)
    pe = 94
    t.ret(6, 10, larg, pe - 10, "madeira", 1)
    for f in range(4):
        y = 14 + f * 19
        x = 11
        while x < larg:
            w, h = int(r.integers(3, 7)), int(r.integers(10, 15))
            if r.uniform() < (0.72 if not caida else 0.4):
                cor = ["pano", "couro", "ardosia", "carvalho", "bruma"][int(r.integers(5))]
                t.ret(x, y + 15 - h, w, h, cor, 3)
                t.ret(x, y + 15 - h, 1, h, cor, 4)
                t.ret(x, y + 15 - h + 3, w, 1, cor, 5)
            x += w
        _tabua(t, 6, y + 15, larg, 4, r, 4.2)
    _tabua(t, 6, 8, larg, 6, r, 5)
    for x in (6, larg + 1):
        _tabua(t, x, 8, 5, pe - 8, r, 4, True)
    t.contorno("madeira", 0)
    return {"camadas": [t], "pe": pe - 2, "cx": (larg + 12) / 2, "tipo": "fixo", "ret": (larg, 16), "sombra": (larg * 0.5, 6)}


def mesa(semente=1, larg=130, posta="comida"):
    """Mesa comprida, vista de cima e de frente. `posta`: comida, mapa ou papéis."""
    r = rng(semente)
    t = Tela(larg + 12, 66)
    pe = 58
    for x in (12, larg - 6):
        _tabua(t, x, 36, 7, pe - 36, r, 3, True)
    for f in range(3):
        _tabua(t, 6, 10 + f * 9, larg, 9, r, 4.6 - f * 0.2)
    t.ret(6, 37, larg, 4, "madeira", 2)
    if posta == "comida":
        for i in range(larg // 26):
            x, y = 18 + i * 26 + r.integers(-3, 4), 14 + r.integers(0, 12)
            t.ret(x, y, 9, 5, "pedra", 5)
            t.ret(x + 1, y + 1, 7, 2, "pedra", 3)
            if r.uniform() < 0.6:
                t.ret(x + 12, y - 4, 4, 8, "couro", 5)
                t.ret(x + 12, y - 4, 4, 2, "couro", 2)
    else:
        t.ret(24, 13, larg - 46, 21, "bruma", 5)
        t.ret(24, 32, larg - 46, 2, "bruma", 3)
        if posta == "mapa":
            for x, y, c in ((40, 18, "pano"), (62, 26, "pano"), (80, 17, "pano"), (54, 15, "relva")):
                t.ret(x, y, 4, 4, c, 3)
            for x in range(36, larg - 30, 3):
                t.ponto(x, 24 + math.sin(x * 0.2) * 5, "agua", 3)
        else:
            for y in range(16, 31, 3):
                t.ret(30, y, larg - 62, 1, "madeira", 3)
        t.ret(larg - 18, 14, 4, 10, "reboco", 5)
        t.ret(larg - 17, 10, 2, 4, "fogo", 4)
    t.contorno("madeira", 0)
    return {"camadas": [t], "pe": pe - 2, "cx": (larg + 12) / 2, "tipo": "fixo", "ret": (larg, 30), "baixo": True, "sombra": (larg * 0.5, 9)}


def banco(semente=1, larg=78):
    r = rng(semente)
    t = Tela(larg + 12, 44)
    _tabua(t, 6, 8, larg, 9, r, 3.6)
    _tabua(t, 6, 20, larg, 9, r, 4.8)
    for x in (10, larg - 4):
        _tabua(t, x, 28, 6, 9, r, 2.8, True)
    t.contorno("madeira", 0)
    return {"camadas": [t], "pe": 35, "cx": (larg + 12) / 2, "tipo": "fixo", "ret": (larg, 14), "baixo": True, "sombra": (larg * 0.5, 6)}


def catre(semente=1, revirado=False):
    """Cama de campanha do quartel, com a cabeceira na parede."""
    r = rng(semente)
    t = Tela(56, 84)
    _tabua(t, 7, 8, 42, 14, r, 4.2)
    t.ret(10, 20, 36, 48, "bruma", 4)
    t.ret(10, 20, 2, 48, "bruma", 5)
    t.ret(15, 22, 26, 11, "bruma", 6)
    t.ret(15, 31, 26, 2, "bruma", 3)
    topo = 37 if not revirado else 48
    for y in range(topo, 69):
        for x in range(9, 48):
            if not revirado or x + (y % 7) < 40:
                t.ponto(x, y, "pano" if semente % 2 else "ardosia", 3 - (x > 40) + ((x + y) % 11 == 0) + (y == topo) * 2)
    _tabua(t, 7, 68, 42, 8, r, 3.6)
    t.contorno("madeira", 0)
    return {"camadas": [t], "pe": 74, "cx": 28, "tipo": "fixo", "ret": (40, 56), "baixo": True, "sombra": (24, 7)}


def forja(quadros=8, semente=1, cozinha=False):
    """Fornalha de pedra com o fogo aceso; na cozinha, um fogão com o tacho por cima."""
    saida = []
    for q in range(quadros):
        r = rng(semente)
        t = Tela(136, 128)
        pe, cx, fase = 116, 68, q / quadros * 2 * math.pi
        for f in range(4):  # coifa e chaminé
            l = 30 + max(0, f - 1) * 9
            x = cx - l
            while x < cx + l - 2:
                w = min(int(r.integers(13, 20)), int(cx + l - x))
                _bloco(t, x, 8 + f * 12, w, 12, r, tom=3.4)
                x += w
        for f in range(5):
            x = cx - 58
            while x < cx + 56:
                w = min(int(r.integers(14, 22)), int(cx + 58 - x))
                _bloco(t, x, 56 + f * 12, w, 12, r, tom=3.9, topo=6 if f == 0 else 0)
                x += w
        for y in range(44):
            l = 31 * math.sqrt(max(0, 1 - (max(0, 24 - y) / 24) ** 2))
            for x in range(int(cx - l), int(cx + l) + 1):
                k = (43 - y) / 44
                calor = 1.15 - k * 1.25 - abs((x - cx - 4 * k * math.sin(fase + k * 5)) / 34) * 0.9 + 0.2 * math.sin(x * 0.42 + 2 * fase) * k + 0.15 * math.sin(y * 0.4 + 3 * fase + x * 0.7)
                t.ponto(x, pe - 46 + y, "fogo" if calor > 0.14 else "rocha", 0.4 + min(4.4, calor * 5) if calor > 0.14 else 0.6)
        if cozinha:
            for y in range(18):
                l = 15 * math.sin((y + 5) / 24 * math.pi) ** 0.5
                t.ret(cx - l, pe - 42 + y, l * 2, 1, "rocha", 4 - y * 0.12)
                t.ret(cx + l * 0.3, pe - 42 + y, l * 0.7, 1, "rocha", 2)
            t.ret(cx - 14, pe - 43, 28, 3, "bruma", 4)
        t.contorno("rocha", 0)
        saida.append(t)
    return {"quadros": saida, "pe": 114, "cx": 68, "tipo": "fogo", "ret": (118, 26), "sombra": (62, 9), "brilho": ("#ff9a4a", 150, 0.50, 26)}


def bigorna():
    r = rng(5)
    t = Tela(58, 48)
    for y in range(16):  # cepo
        t.ret(18 - y * 0.15, 24 + y, 22 + y * 0.3, 1, "madeira", 4 - (y > 11))
        t.ret(33, 24 + y, 7 + y * 0.15, 1, "madeira", 2)
    t.ret(16, 10, 30, 7, "rocha", 5)
    t.ret(16, 10, 30, 2, "pedra", 6)
    for i in range(10):
        t.ret(6 + i, 10 + i * 0.35, 1, 7 - i * 0.2, "rocha", 5)
    t.ret(22, 17, 16, 3, "rocha", 3)
    t.ret(19, 20, 22, 4, "rocha", 4)
    t.linha(30, 9, 46, 5, "madeira", 5, 2)
    t.ret(26, 5, 8, 6, "pedra", 4 + int(r.integers(0, 1)))
    t.contorno("rocha", 0)
    return {"camadas": [t], "pe": 38, "cx": 29, "tipo": "fixo", "ret": (30, 14), "baixo": True, "sombra": (18, 6)}


def altar():
    """Altar da Brasa: laje, pano rubro e círios."""
    r = rng(8)
    t = Tela(142, 92)
    pe = 80
    for f in range(3):
        x = 14
        while x < 126:
            w = min(int(r.integers(16, 24)), 128 - x)
            _bloco(t, x, 42 + f * 12, w, 12, r, tom=4.1)
            x += w
    t.ret(8, 28, 126, 14, "pedra", 6)
    t.ret(8, 40, 126, 3, "pedra", 3)
    t.ret(50, 28, 42, 44, "pano", 3)
    t.ret(50, 28, 42, 12, "pano", 4)
    for x in (50, 90):
        t.ret(x, 28, 2, 44, "fogo", 3)
    for y in range(18):
        l = 7 * math.sin((y + 1) / 19 * math.pi) ** 0.7
        t.ret(71 - l, 48 + y, l * 2, 1, "fogo", 3 if y > 8 else 2)
    for x, h in ((18, 14), (28, 9), (37, 16), (102, 15), (112, 10), (122, 13)):
        t.ret(x, 32 - h, 5, h, "reboco", 5)
        t.ret(x + 3, 32 - h, 2, h, "reboco", 3)
        t.ret(x + 1, 32 - h - 6, 3, 5, "fogo", 3)
        t.ret(x + 2, 32 - h - 7, 1, 5, "fogo", 5)
    t.contorno("pedra", 0)
    return {"camadas": [t], "pe": pe - 2, "cx": 71, "tipo": "fixo", "ret": (118, 28), "baixo": True, "sombra": (66, 9), "brilho": ("#ffb860", 130, 0.46, 46)}


def estatua(semente=1, quebrada=False):
    """Cavaleiro da Ordem em pedra, com a espada fincada. Quebrada, perdeu a cabeça e um ombro."""
    r = rng(semente)
    t = Tela(68, 134)
    pe, cx = 122, 34
    n = ruido(134, 68, 6, r, 2)
    for x in (cx - 25, cx):
        _bloco(t, x, pe - 14, 25, 14, r, tom=3.6)
        _bloco(t, x + (1 if x > cx - 9 else 3), pe - 25, 21, 12, r, tom=4.0, topo=6)

    def massa(y0, y1, meia, dx=0.0):
        for y in range(y0, y1):
            k = (y - y0) / max(1, y1 - y0)
            m = meia(k)
            for x in range(int(cx + dx - m), int(cx + dx + m) + 1):
                u = (x - cx - dx) / max(1, m)
                t.ponto(x, y, "pedra", 4.6 - (u + 0.3) * 1.7 + (n[y, x] - 0.5) * 1.6)
    massa(52, pe - 24, lambda k: 14 + k * 5)          # manto
    massa(36, 62, lambda k: 17 - k * 4)               # peito
    if quebrada:
        t.a[30:48, cx + 6:cx + 20] = False
    else:
        massa(16, 36, lambda k: 9 * math.sin((k * 0.75 + 0.25) * math.pi) ** 0.4 if k < 0.95 else 7)
        t.ret(cx - 7, 25, 14, 3, "pedra", 1)
        t.ret(cx - 1, 25, 2, 9, "pedra", 1)
        for lado in (-1, 1):
            t.ret(cx + lado * 16 - 5, 37, 10, 9, "pedra", 5 if lado < 0 else 3)
    t.ret(cx - 2, 58, 5, 40, "pedra", 6)
    t.ret(cx + 1, 58, 2, 40, "pedra", 3)
    t.ret(cx - 9, 55, 19, 4, "pedra", 5)
    t.ret(cx - 6, 50, 13, 6, "pedra", 4)
    _musgo(t, t.a & ~np.roll(t.a, 6, 0), r, 0.5)
    t.contorno("pedra", 0)
    return {"camadas": [t], "pe": pe - 3, "cx": cx, "tipo": "fixo", "ret": (48, 18), "sombra": (30, 8)}


def tapete(semente=1, larg=78, alt=150, deitado=False):
    """Passadeira rubra gasta: fica no chão e se pisa."""
    r = rng(semente)
    if deitado:
        larg, alt = alt, larg
    t = Tela(larg, alt)
    n = ruido(alt, larg, 15, r, 3)
    for y in range(3, alt - 3):
        for x in range(3, larg - 3):
            b = min(x - 3, larg - 4 - x) if not deitado else min(y - 3, alt - 4 - y)
            fim = min(y, alt - 1 - y) if not deitado else min(x, larg - 1 - x)
            if n[y, x] > 0.79 or (fim < 9 and n[y, x] > 0.55) or (b < 3 and n[y, x] > 0.66):
                continue
            ouro = 5 <= b <= 7
            losango = (abs((x - larg / 2)) + abs((y - alt / 2))) % 37 < 2 and b > 11
            t.ponto(x, y, "couro" if ouro else "pano", 4 if ouro else (3.6 if losango else 2.2) + (n[y, x] - 0.5) * 1.6)
    return {"camadas": [t], "pe": alt / 2, "cx": larg / 2, "tipo": "plano", "sombra": None}


def sebe(semente=1, larg=100):
    """Sebe do jardim, crescida sem quem a pode."""
    r = rng(semente)
    t = Tela(larg + 24, 66)
    cx, tufos = (larg + 24) / 2, []
    for i in range(int(larg / 5)):
        tufos.append((16 + (larg - 8) * r.uniform(), r.uniform(20, 42), r.uniform(9, 13)))
    folhagem(t, tufos, "carvalho", r, (cx, 32, larg / 2, 24), folhas=FOLHINHAS, contraste=0.5, faixa=5.4)
    for _ in range(larg // 9):
        x, y = r.uniform(14, larg + 8), r.uniform(14, 40)
        if t.a[int(y), int(x)]:
            t.ret(x, y, 3, 2, "flor_rosa", 1)
            t.ponto(x, y, "flor_rosa", 2)
    t.contorno("carvalho", 0)
    return {"camadas": [t], "pe": 52, "cx": cx, "tipo": "fixo", "ret": (larg - 4, 18), "baixo": True, "sombra": (larg * 0.52, 9)}


def fonte():
    """Tanque redondo do jardim, com a taça da Ordem no meio."""
    r = rng(12)
    t = Tela(156, 128)
    cx, cy = 78, 74
    n = ruido(128, 156, 6, r, 2)
    for y in range(128):
        for x in range(156):
            d = math.hypot((x - cx) / 70, (y - cy) / 40)
            baixo = math.hypot((x - cx) / 70, (y - cy - 13) / 40)
            a = math.degrees(math.atan2((y - cy) / 40, (x - cx) / 70)) % 360
            if d < 0.80:
                t.ponto(x, y, "agua", 2.6 + math.sin(d * 24) * 0.7 + (n[y, x] - 0.5) * 2 - (y < cy - 18) * 1.2)
            elif d < 1:
                t.ponto(x, y, "pedra", 1.8 if a % 24 < 2 else 5 + (n[y, x] - 0.5) * 1.8)
            elif baixo < 1:
                t.ponto(x, y, "pedra", 1.4 if (a % 24 < 2 or d < 1.03) else 3 - (x - cx) / 60 + (n[y, x] - 0.5) * 1.4)
    for y in range(26, 78):  # pé da taça
        l = 7 if y > 40 else 7 + (40 - y) * 1.1
        for x in range(int(cx - l), int(cx + l) + 1):
            t.ponto(x, y, "pedra", 4.4 - (x - cx) / max(1, l) * 1.6 + (n[y, x] - 0.5))
    for y in range(18, 30):
        l = 25 * math.sqrt(max(0, 1 - ((y - 24) / 6.5) ** 2))
        t.ret(cx - l, y, l * 2, 1, "pedra", 6 if y < 25 else 4)
    t.ret(cx - 16, 21, 32, 4, "agua", 3)
    for dx in (-18, 17):
        t.ret(cx + dx, 28, 2, 42, "agua", 6)
    _musgo(t, t.a & (np.arange(128)[:, None] > 84), r, 0.45)
    t.contorno("pedra", 0)
    return {"camadas": [t], "pe": 120, "cx": cx, "tipo": "fixo", "ret": (138, 70), "baixo": True, "sombra": (74, 12)}


def grade():
    """Grade do portão, erguida só até a metade e torta: jaz encostada no muro."""
    t = Tela(96, 84)
    for i in range(7):
        x = 10 + i * 12
        t.ret(x, 10 + i, 4, 62 - i, "rocha", 4)
        t.ret(x, 10 + i, 1, 62 - i, "rocha", 6)
        t.ret(x + 1, 70, 2, 5, "rocha", 5)
    for y in (18, 34, 50):
        for x in range(8, 90):
            t.ret(x, y + x * 0.07, 1, 4, "rocha", 5 if x % 12 > 2 else 6)
    t.contorno("rocha", 0)
    return {"camadas": [t], "pe": 74, "cx": 48, "tipo": "fixo", "ret": (80, 12), "sombra": (42, 6)}


def cova(semente=1):
    """Cova aberta às pressas, com o monte de terra e o que ficou à mostra."""
    r = rng(semente)
    t = Tela(136, 84)
    n, fino = ruido(84, 136, 12, r, 2), ruido(84, 136, 4, r, 2)
    for y in range(84):
        for x in range(136):
            monte = math.hypot((x - 70) / 56, (y - 26) / 17) + (n[y, x] - 0.5) * 0.35
            buraco = math.hypot((x - 66) / 52, (y - 54) / 19) + (n[y, x] - 0.5) * 0.22
            if buraco < 0.86:
                t.ponto(x, y, "terra", 1.2 if y < 46 else 0.3 + (fino[y, x] > 0.6))
            elif buraco < 1.06:
                t.ponto(x, y, "terra", 4.6 + (fino[y, x] - 0.5) * 2 - (y > 56))
            elif monte < 1:
                t.ponto(x, y, "terra", 4.4 - (x - 70) / 40 - (y - 20) / 16 + (fino[y, x] - 0.5) * 2.4)
    for _ in range(4):
        x, y = r.uniform(34, 92), r.uniform(50, 62)
        t.linha(x, y, x + r.uniform(6, 12), y + r.uniform(-3, 3), "bruma", 5, 2)
    x = int(r.integers(40, 88))
    t.ret(x, 50, 8, 7, "bruma", 6)
    t.ret(x + 1, 53, 2, 2, "bruma", 0)
    t.ret(x + 5, 53, 2, 2, "bruma", 0)
    t.contorno("terra", 0)
    return {"camadas": [t], "pe": 72, "cx": 66, "tipo": "fixo", "ret": (100, 40), "baixo": True, "sombra": (52, 6)}


def cruz(semente=1, elmo=True):
    """Marca de sepultura: duas tábuas e o elmo do morto."""
    r = rng(semente)
    t = Tela(44, 66)
    _tabua(t, 19, 12, 6, 46, r, 4.0, True)
    _tabua(t, 8, 24, 28, 6, r, 4.6)
    if elmo:
        for y in range(12):
            l = 8 * math.sqrt(max(0, 1 - ((10 - y) / 11) ** 2)) if y < 10 else 8
            for x in range(int(22 - l), int(22 + l) + 1):
                t.ponto(x, 6 + y, "pedra", 5.4 - (x - 18) / 5)
        t.ret(17, 13, 10, 2, "pedra", 0)
    else:
        for i in range(10):
            t.ret(30 - (i % 3), 28 + i * 2, 4, 2, "pano", 3 - (i % 2))
    t.contorno("madeira", 0)
    return {"camadas": [t], "pe": 56, "cx": 22, "tipo": "fixo", "colisao": 7, "baixo": True, "sombra": (11, 4)}


def carroca(semente=1):
    """Carroça de mantimentos tombada, com a lona rasgada e as rodas para o ar."""
    r = rng(semente)
    t = Tela(158, 100)
    pe = 88
    for y in range(44):  # a lona, caída para a frente
        k = y / 44
        for x in range(int(20 + 6 * (1 - k)), int(118 - 4 * (1 - k))):
            topo = 9 * abs(math.sin((x - 20) / 98 * math.pi * 3.0)) * (1 - k)
            if y > 7 - topo * 0.8 and not (62 < x < 62 + (y - 20) * 0.9 and y > 20):
                t.ponto(x, pe - 46 + y, "bruma", 5.2 - k * 2.2 - (x % 33 < 2) * 1.6 + math.sin(x * 0.23 + y * 0.12) * 0.6)
    for y in range(24):
        for x in range(62, 62 + int(max(0, y * 0.9))):
            t.ponto(x, pe - 26 + y, "madeira", 0)
    for i in range(3):  # o fundo do carro, em pé
        _tabua(t, 24, pe - 72 + i * 9, 96, 9, r, 4.2 - i * 0.3)
    _roda(t, 42, 26, 16)
    _roda(t, 104, 26, 16)
    t.linha(118, pe - 60, 150, pe - 10, "madeira", 4, 5)
    t.linha(118, pe - 62, 150, pe - 12, "madeira", 6, 1)
    t.contorno("madeira", 0)
    return {"camadas": [t], "pe": pe - 2, "cx": 74, "tipo": "fixo", "ret": (108, 24), "sombra": (62, 9)}


def estrado(semente=1):
    """Tábuas deitadas no barro do fundo da trincheira: pisa-se."""
    r = rng(semente)
    t = Tela(96, 44)
    for i in range(8):
        if r.uniform() < 0.86:
            _tabua(t, 4 + i * 11, 6 + r.integers(-3, 4), 9, 30 + r.integers(-3, 4), r, 3.2 + r.uniform(-0.5, 0.5), True)
    t.contorno("terra", 0)
    return {"camadas": [t], "pe": 22, "cx": 48, "tipo": "plano", "sombra": None}


def pecas():
    return {
        "m4_catapulta": catapulta(1), "m4_catapulta_partida": catapulta(2, True), "m4_ariete": ariete(),
        "m4_estacas1": estacas(1), "m4_estacas2": estacas(2, 62), "m4_parapeito1": parapeito(1), "m4_parapeito2": parapeito(2, 72),
        "m4_casa_queimada1": casa_queimada(61), "m4_casa_queimada2": casa_queimada(62, 176, "ardosia"), "m4_casa_queimada3": casa_queimada(63, 142),
        "m4_escombro1": escombro(1), "m4_escombro2": escombro(2, 72, 30), "m4_escombro3": escombro(3, 146, 56),
        "m4_estante1": estante(1), "m4_estante2": estante(2, 88, True), "m4_estante3": estante(3, 62),
        "m4_mesa": mesa(1), "m4_mesa_mapa": mesa(2, 122, "mapa"), "m4_mesa_papeis": mesa(3, 92, "papeis"), "m4_banco": banco(), "m4_banco2": banco(2, 104),
        "m4_catre1": catre(1), "m4_catre2": catre(2), "m4_catre3": catre(3, True),
        "m4_forja": forja(), "m4_fogao": forja(semente=2, cozinha=True), "m4_bigorna": bigorna(), "m4_altar": altar(),
        "m4_estatua1": estatua(1), "m4_estatua2": estatua(2, True), "m4_tapete": tapete(), "m4_tapete_h": tapete(2, 78, 150, True),
        "m4_sebe1": sebe(1), "m4_sebe2": sebe(2, 66), "m4_fonte": fonte(), "m4_grade": grade(),
        "m4_cova1": cova(1), "m4_cova2": cova(2), "m4_cruz1": cruz(1), "m4_cruz2": cruz(2, False), "m4_carroca": carroca(), "m4_estrado1": estrado(1), "m4_estrado2": estrado(4),
    }
