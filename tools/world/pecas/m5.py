"""Peças do Cais do Pranto: o que a água trouxe e o que ela levou. Mesma convenção de `props.py`."""
import math

import numpy as np

from arvores import grama_no_pe
from props import _bloco, _musgo, _tabua
from props3 import _barba, _oval, teia
from util import Tela, rng, ruido


def _casco(t, x0, x1, borda, quilha, r, tom=3.6, vao=None):
    """Costado de tábuas entre a linha da borda e a da quilha. `vao(x, y)`: onde a madeira já se foi e aparecem as cavernas."""
    n = ruido(t.h, t.w, 7, r, 2)
    for x in range(int(x0), int(x1)):
        a, b = borda(x), quilha(x)
        for y in range(int(a), int(b) + 1):
            k = (y - a) / max(1, b - a)
            if vao and vao(x, y):
                if x % 17 < 5:
                    t.ponto(x, y, "madeira", 3.4 - (x % 17) * 0.4 - k)
                elif k > 0.12:
                    t.ponto(x, y, "madeira", 0.4)
                continue
            fiada = int((y - a) / 8)
            junta = (y - a) % 8 < 1 or (x + fiada * 23) % 46 == 0
            t.ponto(x, y, "madeira", tom + 1 - k * 1.8 - junta * 1.7 + (n[y, x] - 0.5) * 1.8 + ((y - a) % 8 < 2) * 0.5)
        t.ret(x, a - 3, 1, 4, "madeira", 5.4)
        t.ponto(x, a + 1, "madeira", 1)


def naufragio():
    """Meio barco de carga, tombado na lama: proa inteira, popa aberta com as cavernas à mostra."""
    r = rng(501)
    W, H = 300, 190
    t = Tela(W, H)
    pe = 172
    borda = lambda x: 92 + 34 * ((x - 150) / 140) ** 2 * (-1 if x < 150 else 0.5) - (x < 60) * (60 - x) * 0.35
    quilha = lambda x: pe - 3 - 26 * max(0, (70 - x) / 60) ** 1.6 - 10 * max(0, (x - 230) / 60)
    buracos = [(214, 128, 44, 26), (118, 146, 18, 12)]
    vao = lambda x, y: any(math.hypot((x - a) / c, (y - b) / d) + 0.16 * math.sin(x * 0.7 + y * 0.4) < 1 for a, b, c, d in buracos)
    # mastro quebrado, atrás do casco
    t.linha(150, 100, 126, 8, "madeira", 3, 9)
    t.linha(147, 100, 123, 8, "madeira", 5, 2)
    t.linha(92, 40, 172, 24, "madeira", 4, 5)
    for x in range(96, 168):  # vela em trapos
        topo, fim = 40 - (x - 92) * 0.2, 74 - (x - 92) * 0.12 + 9 * math.sin(x * 0.5) - (x % 13 < 3) * 16
        for y in range(int(topo) + 2, int(fim)):
            t.ponto(x, y, "reboco", 3.8 + math.sin(x * 0.28) * 0.9 - (y - topo) * 0.03)
    t.linha(126, 12, 40, 72, "bruma", 1)
    t.linha(126, 12, 230, 100, "bruma", 1)
    _casco(t, 14, 278, borda, quilha, r, vao=vao)
    for x in range(228, 292, 15):  # cavernas da popa, sem tábuas
        for j in range(62):
            k = j / 62
            t.ret(x + 10 * math.sin(k * 2.2), pe - 4 - j, 5 - k * 2, 1, "madeira", 4.4 - k)
    t.linha(6, 60, 34, 78, "madeira", 4, 5)  # gurupés
    m = np.zeros((H, W), bool)
    m[84:112] = True
    _musgo(t, m, r, 0.42)
    for _ in range(12):
        _barba(t, r.uniform(30, 270), borda(150) + r.uniform(8, 20), r.uniform(12, 26), r)
    t.contorno("madeira", 0)
    for _ in range(70):  # espuma na linha d'água, sem relva: ele nunca fica todo em seco
        x, q = r.uniform(26, 268), r.uniform(4, 13)
        t.linha(x, pe - 1 + r.uniform(-1, 3), x + q, pe - 1 + r.uniform(-1, 3), "agua", r.integers(3, 6))
    return {"camadas": [t], "pe": pe - 3, "cx": 150, "tipo": "fixo", "ret": (252, 42), "sombra": (138, 15)}


def mastro():
    """Mastro partido que ainda segura um resto de vela."""
    r = rng(507)
    t = Tela(120, 168)
    pe = 156
    t.linha(52, pe, 66, 10, "madeira", 3, 8)
    t.linha(49, pe, 63, 10, "madeira", 5, 2)
    t.linha(18, 44, 108, 30, "madeira", 4, 5)
    for x in range(24, 104):
        a = 43 - (x - 18) * 0.155
        b = a + 46 * (1 - abs(x - 58) / 62) + 7 * math.sin(x * 0.42) - (x % 19 < 4) * 20
        for y in range(int(a) + 2, int(b)):
            t.ponto(x, y, "reboco", 3.6 + math.sin(x * 0.25) * 1.0 - (y - a) * 0.035)
    t.linha(65, 14, 20, 118, "bruma", 1)
    t.linha(65, 14, 100, 104, "bruma", 1)
    for _ in range(4):
        _barba(t, r.uniform(26, 100), 40, r.uniform(16, 30), r)
    t.contorno("madeira", 0)
    grama_no_pe(t, 53, pe, 12, r)
    return {"camadas": [t], "pe": pe - 2, "cx": 53, "tipo": "fixo", "colisao": 8, "baixo": True, "sombra": (18, 5)}


def farol():
    """O toco do farol: a base ainda de pé, partida em dentes."""
    r = rng(511)
    W, H = 150, 196
    t = Tela(W, H)
    cx, pe, fi = 75, 178, 11
    for i in range(12, -1, -1):  # de cima para baixo, para a fiada de baixo cobrir
        y = pe - (i + 1) * fi
        l = 54 - i * 1.4
        for k in range(9):
            a0, a1 = math.pi * k / 9, math.pi * (k + 1) / 9
            xa, xb = cx - math.cos(a0) * l, cx - math.cos(a1) * l
            u = (xa + xb) / 2 - cx
            if i > 8.5 + 3.2 * math.sin(k * 1.1 + 2.2) or xb - xa < 3:
                continue
            curva = 7 * (1 - (u / l) ** 2)
            rampa = "pano" if i in (4, 5, 9, 10) else "pedra"
            _bloco(t, xa + (i % 2) * 2, y + curva, xb - xa + 1, fi, r, rampa, (2.6 if rampa == "pano" else 4.2) - u / l * 1.5, topo=0)
    for y in range(44):  # porta escura
        l = 13 * math.sqrt(max(0, 1 - (max(0, y - 28) / 16) ** 2))
        t.ret(cx - l - 3, pe + 5 - y, l * 2 + 6, 1, "pedra", 5.5)
        t.ret(cx - l, pe + 5 - y, l * 2, 1, "rocha", 0.6)
    m = np.zeros((H, W), bool)
    m[30:150] = True
    _musgo(t, m, r, 0.34)
    t.contorno("pedra", 0)
    grama_no_pe(t, cx, pe + 6, 56, r)
    return {"camadas": [t], "pe": pe + 2, "cx": cx, "tipo": "fixo", "ret": (104, 44), "sombra": (64, 15)}


def farol_caido():
    """O corpo do farol deitado, com a lanterna apagada na ponta."""
    r = rng(513)
    W, H = 270, 118
    t = Tela(W, H)
    pe = 100
    x = 10
    while x < 196:  # anéis de pedra vistos de lado
        w = int(r.integers(13, 18))
        meio, alt = 60 + (x - 100) * 0.03, 37 - x * 0.055
        rampa = "pano" if 50 < x < 86 or 130 < x < 164 else "pedra"
        for k in range(7):
            a0, a1 = -math.pi / 2 + math.pi * k / 7, -math.pi / 2 + math.pi * (k + 1) / 7
            y0, y1 = meio + math.sin(a0) * alt, meio + math.sin(a1) * alt
            if x < 26 and k in (1, 2, 5):
                continue
            _bloco(t, x + (k % 2) * 2, y0, w, y1 - y0 + 1, r, rampa, (3.4 if rampa == "pano" else 5.2) - k * 0.55)
        x += w
    t.ret(196, 30, 8, 66, "rocha", 4)
    t.ret(196, 30, 2, 66, "rocha", 6)
    for y in range(38, 90):  # gaiola da lanterna
        for x in range(204, 238):
            v = (y - 64) / 26
            if abs(v) < 1:
                t.ponto(x, y, "runa" if (x - 204) % 11 > 2 else "rocha", (0.4 + (x + y) % 9 / 9) if (x - 204) % 11 > 2 else 4 - v)
    for y in range(36, 93):
        l = 24 * (1 - abs((y - 64) / 28))
        t.ret(238, y, l, 1, "telha", 3.6 - (y - 64) / 22)
    m = np.zeros((H, W), bool)
    m[20:60] = True
    _musgo(t, m, r, 0.40)
    t.contorno("pedra", 0)
    grama_no_pe(t, 118, pe - 2, 100, r, 0.8)
    return {"camadas": [t], "pe": pe - 4, "cx": 130, "tipo": "fixo", "ret": (232, 40), "baixo": True, "sombra": (124, 13)}


def forca():
    """Forca de dois postes, com a gaiola e o laço."""
    r = rng(517)
    t = Tela(132, 172)
    pe = 158
    _tabua(t, 20, 16, 11, pe - 16, r, 3.6, True)
    _tabua(t, 100, 20, 11, pe - 20, r, 3.4, True)
    _tabua(t, 10, 14, 112, 10, r, 4.4)
    t.linha(31, 46, 50, 24, "madeira", 3, 5)
    t.linha(100, 48, 82, 24, "madeira", 2, 5)
    t.linha(48, 24, 48, 58, "bruma", 4, 2)  # laço
    for a in range(24):
        q = a / 24 * 2 * math.pi
        t.ret(48 + math.cos(q) * 6, 68 + math.sin(q) * 9, 2, 2, "bruma", 4)
    t.linha(78, 24, 78, 46, "rocha", 5, 2)  # gaiola com o que sobrou
    for x in range(66, 92):
        for y in range(46, 104):
            if (x - 66) % 6 < 2 or y < 50 or y > 99 or 73 < y < 76:
                t.ponto(x, y, "rocha", 5 - (x - 66) * 0.1)
    t.ret(74, 82, 9, 8, "bruma", 5)
    t.ret(76, 85, 2, 2, "bruma", 0)
    t.ret(80, 85, 2, 2, "bruma", 0)
    t.ret(73, 92, 11, 7, "bruma", 3)
    for x in (24, 60, 106):
        _barba(t, x, 23, 24, r)
    t.contorno("madeira", 0)
    grama_no_pe(t, 26, pe, 10, r)
    grama_no_pe(t, 106, pe, 10, r)
    return {"camadas": [t], "pe": pe - 3, "cx": 66, "tipo": "fixo", "ret": (96, 12), "baixo": True, "sombra": (52, 7)}


def ermida():
    """Ermida afundada até as janelas, com o sino torto."""
    r = rng(521)
    W, H = 214, 236
    t = Tela(W, H)
    cx, pe, fi = 107, 214, 12
    for i in range(10):  # paredes do corpo
        y = pe - (i + 1) * fi
        x, dx = 24, (i % 2) * 9
        while x < 190:
            w = min(int(r.integers(17, 28)) - (dx if x == 24 else 0), 190 - x)
            if not (x > 150 and (i == 9 or i > 6 and r.uniform() < 0.6)):  # canto caído
                _bloco(t, x, y, w, fi, r, tom=4.2 - (x - 107) / 110)
            x += w
    for y in range(64, 104):  # telhado de ardósia, com rombos
        a = (y - 64) / 40
        for x in range(int(62 - a * 46), int(152 + a * 26)):
            furo = math.hypot((x - 140) / 26, (y - 86) / 14) + 0.2 * math.sin(x * 0.8 + y) < 1
            if furo:
                t.ponto(x, y, "madeira", 4 if x % 14 < 3 else 0)
            else:
                t.ponto(x, y, "ardosia", 3.6 - a * 0.8 + ((y - 64) % 8 == 0) * -1.6 + ((x + (y // 8) * 9) % 15 == 0) * -1.2 + ((y - 64) % 8 == 1) * 0.8)
    for i in range(4):  # torre do sino
        for x in (78, 122):
            _bloco(t, x, 66 - i * 12 - 12, 14, 12, r, tom=4.4)
    for y in range(24):
        l = 32 * (1 - abs(23 - y) / 24)
        t.ret(107 - l, y + 2, l * 2, 1, "ardosia", 4.2 - y * 0.08)
    for y in range(18):
        l = 3 + (y / 18) ** 1.6 * 9
        t.ret(105 - l + y * 0.2, 30 + y, l * 2, 1, "couro", 4.4 - abs(y - 5) * 0.12)
    t.ret(107, 47, 4, 4, "rocha", 4)
    for y in range(66):  # portal
        l = 21 * (1 if y < 40 else math.sqrt(max(0, 1 - ((y - 40) / 26) ** 2)))
        t.ret(cx - l - 5, pe - y, l * 2 + 10, 1, "pedra", 5.6)
        t.ret(cx - l, pe - y, l * 2, 1, "rocha", 0.5 + (y < 8) * 0.8)
    for x in (52, 162):  # frestas acesas de fogo-fátuo
        for y in range(34):
            l = 6 if y < 24 else 6 * math.sqrt(max(0, 1 - ((y - 24) / 10) ** 2))
            t.ret(x - l - 2, pe - 40 - y, l * 2 + 4, 1, "pedra", 5.4)
            t.ret(x - l, pe - 40 - y, l * 2, 1, "runa", 1 + (y < 14) * 0.9)
    m = np.zeros((H, W), bool)
    m[60:200] = True
    _musgo(t, m, r, 0.36)
    for _ in range(10):
        _barba(t, r.uniform(30, 180), 104, r.uniform(16, 34), r)
    t.contorno("pedra", 0)
    grama_no_pe(t, cx, pe, 84, r)
    return {"camadas": [t], "pe": pe - 2, "cx": cx, "tipo": "casa", "ret": (168, 66), "sombra": (96, 16), "brilho": ("#6fe0c8", 104, 0.30, 58)}


def moinho():
    """Moinho de turfa: torre de tábuas e duas pás que restam."""
    r = rng(523)
    W, H = 210, 262
    t = Tela(W, H)
    cx, pe = 105, 244
    n = ruido(H, W, 7, r, 2)
    for y in range(70, pe + 1):
        k = (y - 70) / (pe - 70)
        l = 30 + k * 30
        for x in range(int(cx - l), int(cx + l) + 1):
            u = (x - cx) / l
            tab = int((u + 1) * 5.5)
            fresta = abs((u + 1) * 5.5 - tab) < 0.10
            t.ponto(x, y, "madeira", 4.6 - u * 1.6 - k * 0.6 - fresta * 2 + (n[y, x] - 0.5) * 1.8 - ((y - 70) % 58 < 5) * 1.0)
    for y in range(34, 74):  # chapéu
        l = 40 * math.sqrt(max(0, 1 - ((74 - y) / 41) ** 2))
        t.ret(cx - l, y, l * 2, 1, "ardosia", 4.4 - (y % 8 == 0) * 1.6 - (y - 34) * 0.03)
        t.ret(cx + l * 0.4, y, l * 0.6, 1, "ardosia", 2.4 - (y % 8 == 0))
    for y in range(52):
        l = 15
        t.ret(cx - l - 4, pe - y, l * 2 + 8, 1, "madeira", 5)
        t.ret(cx - l, pe - y, l * 2, 1, "madeira", 0.4)
    t.ret(cx - 9, 128, 20, 22, "madeira", 5)
    t.ret(cx - 6, 131, 14, 16, "rocha", 0)
    ex, ey = cx + 2, 66
    for ang, comp, inteira in ((-0.55, 92, True), (2.55, 96, True), (1.05, 40, False), (-2.15, 34, False)):
        dx, dy = math.cos(ang), math.sin(ang)
        for lado in range(4, 19) if inteira else ():
            for s in range(18, comp):  # pano rasgado sobre a grade
                if (s % 14 < 2 or lado in (4, 18)) or math.sin(s * 0.21 + lado * 0.3 + ang) > 0.1:
                    grade = s % 14 < 2 or lado in (4, 18)
                    t.ponto(ex + dx * s - dy * lado, ey + dy * s + dx * lado, "madeira" if grade else "reboco", 3 if grade else 3.8 - lado * 0.08)
        t.linha(ex, ey, ex + dx * comp, ey + dy * comp, "madeira", 4, 5)
    t.ret(ex - 5, ey - 5, 11, 11, "rocha", 4)
    m = np.zeros((H, W), bool)
    m[120:pe] = True
    _musgo(t, m, r, 0.30)
    t.contorno("madeira", 0)
    grama_no_pe(t, cx, pe, 60, r)
    return {"camadas": [t], "pe": pe - 2, "cx": cx, "tipo": "casa", "ret": (116, 54), "sombra": (72, 16)}


def turfa(semente, n=5):
    """Turfa cortada em tijolos, empilhada para secar."""
    r = rng(semente)
    W, H = 30 + n * 15, 70
    t = Tela(W, H)
    pe = 58
    for i in range(4):
        q = n - i
        for k in range(q):
            x, y = W / 2 - q * 7.5 + k * 15 + r.uniform(-1, 1), pe - (i + 1) * 10
            _bloco(t, x, y, 14, 10, r, "terra", 3.2 + r.uniform(-0.6, 0.6), topo=3)
    m = np.zeros((H, W), bool)
    m[:34] = True
    _musgo(t, m, r, 0.3)
    t.contorno("terra", 0)
    grama_no_pe(t, W / 2, pe, n * 7, r)
    return {"camadas": [t], "pe": pe - 2, "cx": W / 2, "tipo": "fixo", "ret": (n * 14, 18), "baixo": True, "sombra": (n * 8, 7)}


def estacas(semente, n=6):
    """Pilares de um píer que já não existe."""
    r = rng(semente)
    t = Tela(96, 82)
    for i in sorted(range(n), key=lambda k: k % 2):
        x, pe, h = 10 + i * 76 / max(1, n - 1), 58 + (i % 2) * 14, r.uniform(26, 48)
        inc = r.uniform(-0.12, 0.12)
        for j in range(int(h)):
            t.ret(x + j * inc - 4, pe - j, 8, 1, "madeira", 3.4 - (j % 11 == 0) + (j > h - 3) * 1.6 - (j < 8) * 1.2)
            t.ponto(x + j * inc - 4, pe - j, "madeira", 5)
            t.ponto(x + j * inc + 3, pe - j, "madeira", 1.6)
        if i % 3 == 0:
            for j in range(3):
                t.ret(x + h * 0.5 * inc - 5, pe - h * 0.5 + j * 2, 10, 1, "bruma", 4 - j)
    t.contorno("madeira", 0)
    return {"camadas": [t], "pe": 68, "cx": 48, "tipo": "fixo", "ret": (76, 16), "baixo": True, "sombra": (44, 6)}


def barco_virado(semente=1, larg=118):
    """Casco de borco, com o limo tomando a quilha."""
    r = rng(semente)
    H = 66
    t = Tela(larg + 14, H)
    cx, pe = (larg + 14) / 2, 54
    borda = lambda x: pe - 34 * math.sqrt(max(0, 1 - abs((x - cx) / (larg / 2)) ** 2.3)) - 1
    furo = cx + r.uniform(-24, 24)
    _casco(t, 8, larg + 6, borda, lambda x: pe, r, 3.8, vao=lambda x, y: math.hypot((x - furo) / 15, (y - 38) / 8) + 0.2 * math.sin(x + y * 0.6) < 1)
    t.linha(16, 38, cx, 18, "madeira", 6, 2)
    t.linha(cx, 18, larg - 2, 38, "madeira", 5, 2)
    m = np.zeros((H, larg + 14), bool)
    m[:36] = True
    _musgo(t, m, r, 0.44)
    t.contorno("madeira", 0)
    grama_no_pe(t, cx, pe, larg * 0.44, r, 0.9)
    return {"camadas": [t], "pe": pe - 3, "cx": cx, "tipo": "fixo", "ret": (larg - 14, 22), "baixo": True, "sombra": (larg * 0.5, 8)}


def jangada():
    """Troncos amarrados, com a vara e o cesto."""
    r = rng(541)
    t = Tela(136, 84)
    for i in range(6):
        x0, y = 8 + r.uniform(0, 7), 24 + i * 8
        for x in range(int(x0), int(126 - r.uniform(0, 7))):
            for j in range(8):
                t.ponto(x, y + j, "madeira", 5.2 - j * 0.55 + math.sin(x * 0.3 + i * 2) * 0.4 - (j == 7))
        t.ret(x0, y + 1, 3, 6, "madeira", 6)
    for x in (30, 100):
        t.ret(x, 22, 5, 52, "bruma", 4)
        t.ret(x + 4, 22, 1, 52, "bruma", 2)
    for y in range(16):  # cesto
        l = 11 - y * 0.16
        t.ret(66 - l, 26 + y, l * 2, 1, "couro", 5 if y < 3 else 3.6 - (y % 4 == 0) * 1.4)
    t.linha(12, 66, 122, 14, "madeira", 5, 2)
    t.contorno("madeira", 0)
    return {"camadas": [t], "pe": 66, "cx": 68, "tipo": "fixo", "ret": (112, 40), "baixo": True, "sombra": (60, 8)}


def rede():
    """Rede posta a secar entre três varas."""
    r = rng(547)
    t = Tela(150, 96)
    pe = 84
    for x in (14, 74, 134):
        _tabua(t, x - 3, 12, 6, pe - 12, r, 3.6, True)
    topo = lambda x: 20 + 9 * math.sin((x % 60) / 60 * math.pi)
    for x in range(16, 134):
        u = x - 14
        for y in range(int(topo(u)), int(66 + 7 * math.sin(x * 0.13))):
            if (u + y) % 9 == 0 or (u - y) % 9 == 0:
                t.ponto(x, y, "bruma", 4.4 - (y - 20) * 0.03)
        t.ret(x, topo(u), 1, 2, "bruma", 5)
    for x in range(22, 132, 16):
        t.ret(x, topo(x - 14) - 2, 5, 6, "couro", 5)
    for x, y in ((44, 48), (98, 40)):  # peixe esquecido
        t.ret(x, y, 11, 5, "ardosia", 5)
        t.ret(x + 11, y - 1, 3, 7, "ardosia", 3)
        t.ponto(x + 1, y + 1, "rocha", 0)
    t.contorno("madeira", 0)
    grama_no_pe(t, 75, pe, 64, r, 0.6)
    return {"camadas": [t], "pe": pe - 2, "cx": 75, "tipo": "fixo", "ret": (126, 8), "baixo": True, "sombra": (66, 4)}


def juncal(semente, larg=74, alt=70, hastes=46, quadros=5):
    """Junco alto e cerrado: passa-se por dentro, mas não se vê o que há nele."""
    saida = []
    for q in range(quadros):
        r = rng(semente)
        t = Tela(larg + 26, alt + 26)
        cx, pe = (larg + 26) / 2, alt + 16
        v = [-3.6, -1.2, 1.4, 4.0, 6.4][q]
        for i in range(hastes):
            fundo = i / hastes
            x0 = cx + r.uniform(-1, 1) * larg / 2
            y0 = pe - (1 - fundo) * 11
            comp = r.uniform(0.62, 1) * alt * (0.86 + 0.14 * fundo) * (1 - 0.32 * abs((x0 - cx) / (larg / 2)) ** 2)
            cur, tom = r.normal(0, 4), 1.8 + fundo * 2 + r.uniform(0, 1.2)
            for j in range(int(comp)):
                s = j / comp
                x = round(x0 + (cur + v) * s * s)
                t.ponto(x, y0 - j, "samambaia", tom + s * 1.5)
                if s < 0.62:
                    t.ponto(x + 1, y0 - j, "samambaia", tom - 1)
            if i % 5 == 0:
                x = round(x0 + cur + v)
                t.ret(x - 1, y0 - comp - 7, 3, 9, "couro", 2)
                t.ret(x - 1, y0 - comp - 7, 1, 8, "couro", 4)
        t.contorno("samambaia", 0)
        saida.append(t)
    return {"quadros": saida, "pe": pe - 3, "cx": cx, "tipo": "capim", "sombra": (larg * 0.46, 7)}


def fogueira_fria(semente=1):
    """Cinza molhada num círculo de pedras; no meio, uma brasa da cor errada."""
    r = rng(semente)
    t = Tela(74, 50)
    cx, cy = 37, 26
    n = ruido(50, 74, 4, r, 2)
    for y in range(50):
        for x in range(74):
            if ((x - cx) / 25) ** 2 + ((y - cy) / 13) ** 2 < 1:
                t.ponto(x, y, "rocha", 3.4 + (n[y, x] - 0.5) * 5)
    for a, c in ((0.3, 20), (2.2, 18), (3.9, 19)):
        t.linha(cx, cy - 1, cx + math.cos(a) * c, cy + math.sin(a) * c * 0.5, "madeira", 1, 5)
        t.linha(cx, cy - 3, cx + math.cos(a) * c, cy - 2 + math.sin(a) * c * 0.5, "madeira", 3)
    for x, y in ((35, 24), (39, 25), (37, 22), (31, 27), (43, 23)):
        t.ret(x, y, 2, 2, "runa", 3)
    for i in range(11):
        a = i / 11 * 2 * math.pi
        x, y = cx + math.cos(a) * 27, cy + math.sin(a) * 15
        _bloco(t, x - 5, y - 4, 10, 8, r, "pedra", 4.2 - math.cos(a) * 0.8)
    t.contorno("rocha", 0)
    return {"camadas": [t], "pe": 40, "cx": cx, "tipo": "fixo", "colisao": 20, "baixo": True, "sombra": (30, 8), "brilho": ("#6fe0c8", 78, 0.32, 14)}


def ovas(semente=1, n=16):
    """Desova: bolhas de geleia com o girino dentro."""
    r = rng(semente)
    t = Tela(116, 66)
    pts = sorted(((58 + r.normal(0, 21), 34 + r.normal(0, 8.5), r.uniform(6, 11)) for _ in range(n)), key=lambda p: p[1])
    for x, y, q in pts:
        x, y = min(100, max(14, x)), min(50, max(14, y))
        _oval(t, x, y, q, q * 0.86, "veneno", r, 2.6, False)
        t.ret(x - 2, y - 1, 4, 3, "veneno", 0)
        t.ret(x + 2, y, 3, 1, "veneno", 0)
        t.ret(x - q * 0.45, y - q * 0.45, 2, 2, "veneno", 5)
    t.contorno("veneno", 0)
    return {"camadas": [t], "pe": 52, "cx": 58, "tipo": "fixo", "ret": (74, 20), "baixo": True, "sombra": (44, 9), "brilho": ("#b8f05a", 84, 0.34, 20)}


def ninho():
    """Morro de seda da Fiandeira, com a boca escura e casulos presos."""
    r = rng(563)
    W, H = 220, 176
    t = Tela(W, H)
    cx, pe = 110, 158
    n = ruido(H, W, 9, r, 3)
    for y in range(16, pe + 1):
        k = (pe - y) / (pe - 16)
        l = 98 * (1 - k ** 1.7) ** 0.62 * (0.95 + 0.05 * math.sin(y * 0.3))
        for x in range(int(cx - l), int(cx + l) + 1):
            u = (x - cx) / max(1, l)
            fio = (int(x * 0.9 + y * 1.7 + 6 * math.sin(x * 0.07)) % 13 == 0) or (int(x * 1.1 - y * 1.5) % 17 == 0)
            t.ponto(x, y, "teia", 2.1 - u * 1.1 + k * 0.9 + (n[y, x] - 0.5) * 2.2 + fio * 1.1)
    for y in range(54):
        l = 26 * math.sqrt(max(0, 1 - ((y - 20) / 35) ** 2)) if y > 20 else 26
        for x in range(int(cx - l), int(cx + l) + 1):
            t.ponto(x, pe - y, "rocha", 0.4 + (abs(x - cx) > l - 4) * 1.4)
    for x, y, q in ((62, 118, 13), (152, 112, 15), (88, 72, 10), (134, 66, 9)):
        _oval(t, x, y, q * 0.72, q * 1.5, "teia", r, 2.8)
    for x, y in ((100, 134), (108, 128), (117, 133), (112, 138)):
        t.ret(x, y, 2, 2, "pano", 5)
    for a in range(12):
        x = cx + (a - 5.5) * 17
        t.linha(x, pe - 40 + abs(a - 5.5) * 6, x + (a - 5.5) * 3, pe + 10, "teia", 2)
    t.contorno("teia", 0)
    return {"camadas": [t], "pe": pe - 3, "cx": cx, "tipo": "fixo", "ret": (178, 50), "sombra": (104, 14)}


def estrado(semente=1, larg=128, prof=92):
    """Tablado de pontão, para andar de um lado a outro: tábuas de través sobre duas longarinas."""
    r = rng(semente)
    t = Tela(larg + 6, prof + 16)
    for y in (10, prof - 8):
        _tabua(t, 0, y, larg + 6, 7, r, 2.4)
    for x in range(2, larg + 1, 10):
        if r.uniform() < 0.05:
            continue
        _tabua(t, x, 4 + r.uniform(-3, 3), 9, prof - 4 + r.uniform(-4, 3), r, r.uniform(3.0, 4.8), True)
    for x in (4, larg - 6):  # cabeças de estaca
        for y in (2, prof - 6):
            t.ret(x, y, 8, 12, "madeira", 2)
            t.ret(x, y, 8, 5, "madeira", 6)
    t.contorno("madeira", 0)
    return {"camadas": [t], "pe": prof / 2 + 4, "cx": larg / 2 + 3, "tipo": "plano", "sombra": None}


def estrado_v(semente=1, larg=96, prof=128):
    """O mesmo tablado, para andar de cima a baixo."""
    r = rng(semente)
    t = Tela(larg + 12, prof + 6)
    for x in (12, larg - 8):
        _tabua(t, x, 0, 7, prof + 6, r, 2.4, True)
    for y in range(2, prof + 1, 10):
        if r.uniform() < 0.05:
            continue
        _tabua(t, 5 + r.uniform(-3, 3), y, larg + r.uniform(-4, 3), 9, r, r.uniform(3.0, 4.8))
    for y in (2, prof - 10):
        for x in (1, larg + 2):
            t.ret(x, y, 8, 12, "madeira", 2)
            t.ret(x, y, 8, 5, "madeira", 6)
    t.contorno("madeira", 0)
    return {"camadas": [t], "pe": prof / 2 + 3, "cx": larg / 2 + 6, "tipo": "plano", "sombra": None}


def pecas():
    return {
        "m5_naufragio": naufragio(), "m5_mastro": mastro(), "m5_farol": farol(), "m5_farol_caido": farol_caido(), "m5_forca": forca(),
        "m5_ermida": ermida(), "m5_moinho": moinho(), "m5_turfa1": turfa(531), "m5_turfa2": turfa(532, 4),
        "m5_estacas1": estacas(533), "m5_estacas2": estacas(534, 4), "m5_barco_virado1": barco_virado(537), "m5_barco_virado2": barco_virado(538, 100),
        "m5_jangada": jangada(), "m5_rede": rede(), "m5_juncal1": juncal(551), "m5_juncal2": juncal(552, 58, 60, 36),
        "m5_fogueira_fria": fogueira_fria(557), "m5_ovas": ovas(561), "m5_ninho": ninho(), "m5_teia_grande": teia(567, 168, 128),
        "m5_estrado": estrado(571), "m5_estrado_v": estrado_v(572),
    }
