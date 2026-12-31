"""Peças só da Vila Submersa: sobrados, torre e sino, mercado, cemitério e cais."""
import math

import numpy as np

from arvores import grama_no_pe
from props import _bloco, _janela, _musgo, _tabua, _telhado
from props3 import casa_ruina
from util import Tela, rng, ruido


def _limo(t, r, quantos, x0, x1, y0, y1, comp=22):
    """Escorridos de limo onde já há pintura."""
    for _ in range(quantos):
        x, y = int(r.uniform(x0, x1)), int(r.uniform(y0, y1))
        for j in range(int(r.uniform(6, comp))):
            if 0 <= y + j < min(t.h, y1) and 0 <= x < t.w and t.a[y + j, x]:
                t.ponto(x, y + j, "musgo", 4 - j * 0.14)


def _marca_dagua(t, x0, x1, pe, alto, r):
    """Mancha escura da enchente, com a linha de limo no alto."""
    n = ruido(1, max(8, int(x1 - x0)), 20, r, 2)[0]
    for x in range(int(x0), int(x1)):
        y0 = int(pe - alto + (n[x - int(x0)] - 0.5) * 8)
        for y in range(y0, int(pe)):
            if 0 <= y < t.h and 0 <= x < t.w and t.a[y, x]:
                t.rgb[y, x] = (t.rgb[y, x] * np.array([0.66, 0.74, 0.76])).astype(np.uint8)
        if 0 <= y0 < t.h and t.a[y0, x] and r.uniform() < 0.8:
            t.ponto(x, y0, "musgo", 3)


def _rombos(t, r, x0, x1, y0, y1, quantos):
    """Buracos no telhado, com os caibros à mostra."""
    for _ in range(quantos):
        cx, cy, q = r.uniform(x0, x1), r.uniform(y0, y1), r.uniform(10, 17)
        for y in range(int(cy - q), int(cy + q)):
            for x in range(int(cx - q * 1.3), int(cx + q * 1.3)):
                d = math.hypot((x - cx) / 1.3, y - cy) / q + math.sin(x * 1.1 + y) * 0.12
                if d < 1 and 0 <= y < t.h and 0 <= x < t.w and t.a[y, x]:
                    t.ponto(x, y, "madeira", 5 if (x + int(cx)) % 13 < 3 and d < 0.86 else 0)


def _porta(t, px, pe, pw, ph, r, aberta):
    _tabua(t, px - 6, pe - ph - 6, pw + 12, 7, r, 3.6)
    _tabua(t, px - 6, pe - ph, 6, ph, r, 3.8, True)
    _tabua(t, px + pw, pe - ph, 6, ph, r, 3.0, True)
    if aberta:
        t.ret(px, pe - ph, pw, ph, "rocha", 0)
        t.ret(px + 2, pe - 9, pw - 4, 9, "agua", 1)
        t.linha(px + 5, pe - 7, px + pw - 8, pe - 7, "agua", 4)
    else:
        for i in range(4):
            _tabua(t, px + i * pw / 4, pe - ph, pw / 4, ph, r, 4 - i * 0.25, True, "madeira")
        t.linha(px, pe - ph + 16, px + pw, pe - ph + 34, "madeira", 5, 6)  # pregada por fora
        t.linha(px, pe - ph + 46, px + pw, pe - ph + 34, "madeira", 4, 6)
    _bloco(t, px - 7, pe - 1, pw + 14, 6, r, tom=4.2, topo=4)


def sobrado(semente, larg=168, telha="telha", aberta=False, pedra=False):
    """Casa de dois andares, vazia: o térreo ainda guarda a marca da água."""
    r = rng(semente)
    tel, an = 78, 62
    W, H = larg + 44, 24 + tel + an * 2 + 26
    t = Tela(W, H)
    x0, ytel = 22, 24
    ypar = ytel + tel - 8
    pe = ypar + an * 2 + 6
    g, yy = ruido(pe - ypar, larg, 18, r, 3), np.mgrid[0:pe - ypar, 0:larg][0]
    tom = 4.1 + (g - 0.5) * 1.9 - np.where(yy < 14, 1.6, 0) - np.where((yy > an + 4) & (yy < an + 14), 1.3, 0)
    t.campo(x0, ypar, np.ones((pe - ypar, larg), bool), "reboco", tom)
    if pedra:
        for f in range(8):
            x = x0 - (f % 2) * 7
            while x < x0 + larg:
                w = int(r.integers(13, 24))
                a, b = max(x, x0), min(x + w, x0 + larg)
                if b - a > 3:
                    _bloco(t, a, pe - 8 * (f + 1), b - a, 8, r, tom=3.6 + r.uniform(-0.6, 0.6))
                x += w
    for k in (0, 0.34, 0.66, 1):
        _tabua(t, x0 + k * (larg - 8), ypar, 8, an + 4 if pedra else pe - ypar, r, 2.7, True)
    _tabua(t, x0 - 5, ypar + an, larg + 10, 8, r, 3.4)
    for k in range(9):  # pontas das vigas do andar de cima
        t.ret(x0 + 4 + k * (larg - 14) / 8, ypar + an + 8, 6, 5, "madeira", 2)
    meio = x0 + larg / 2
    for k in (0.17, 0.5, 0.83):
        _janela(t, int(x0 + k * larg - 11), ypar + 22, r, 22, 26, False, False)
    _porta(t, int(meio - 17), pe, 34, 50, r, aberta)
    for k in (0.17, 0.83):
        x = int(x0 + k * larg - 11)
        _janela(t, x, pe - 48, r, 22, 22, False, False)
        if r.uniform() < 0.6:
            t.linha(x - 5, pe - 44, x + 27, pe - 30, "madeira", 5, 5)
    for f in range(2):
        x = x0 - 2 - f * 4
        while x < x0 + larg + 2:
            w = int(min(r.integers(11, 20), x0 + larg + 2 - max(x, x0 - 2)))
            if not (meio - 26 < x < meio + 20):
                _bloco(t, max(x, x0 - 2), pe - 7 * (f + 1), w, 7, r, tom=3.4 + r.uniform(-0.7, 0.7))
            x = max(x, x0 - 2) + w
    _marca_dagua(t, x0, x0 + larg, pe, 34, r)
    _telhado(t, x0 - 12, ytel, larg + 24, tel, r, telha)
    _tabua(t, x0 - 12, ytel + tel - 1, larg + 24, 5, r, 3)
    _tabua(t, x0 - 4, ytel - 4, larg + 8, 7, r, 4.4)
    _rombos(t, r, x0 + 20, x0 + larg - 20, ytel + 18, ytel + tel - 18, 2)
    n = ruido(H, W, 22, r, 3)
    yy, xx = np.mgrid[0:H, 0:W]
    _musgo(t, t.a & (yy > ytel + 24) & (yy < ytel + tel - 4) & (n > 0.74), r, 0.9)
    _limo(t, r, 22, x0, x0 + larg, ypar + 6, pe - 6)
    ch = int(x0 + larg * (0.2 if semente % 2 else 0.8))
    for f in range(5):
        for x, w in ((ch, 11), (ch + 11, 12)):
            _bloco(t, x - (f % 2) * 2, 6 + f * 8, w, 8, r, tom=3.7 + r.uniform(-.6, .6), topo=4 if f == 0 else 0)
    t.contorno(telha, 0)
    grama_no_pe(t, x0 + larg * 0.2, pe, larg * 0.2, r, 0.9)
    grama_no_pe(t, x0 + larg * 0.8, pe, larg * 0.2, r, 0.9)
    return {"camadas": [t], "pe": pe - 1, "cx": meio, "tipo": "casa", "ret": (larg + 4, 104), "sombra": (larg * 0.56, 16)}


def terrea(semente, larg, telha):
    """Casa térrea da vila: a parede barra até o meio do telhado, para ninguém sumir atrás dela."""
    p = casa_ruina(semente, larg, telha)
    r = rng(semente + 9)
    t = p["camadas"][0]
    _marca_dagua(t, p["cx"] - larg / 2, p["cx"] + larg / 2, p["pe"] - 2, 30, r)
    p["ret"] = (larg + 4, 104)
    return p


def escombro(semente=1, larg=150):
    """Casa que não aguentou: sobraram paredes, caibros e telha no chão."""
    r = rng(semente)
    W, H = larg + 30, 120
    t = Tela(W, H)
    x0, pe = 15, 106
    n = ruido(1, larg, 26, r, 2)[0]
    for x in range(larg):  # parede do fundo, quebrada
        a = int(18 + 46 * abs(x / larg - 0.45) * 1.7 + (n[x] - 0.5) * 34)
        for y in range(max(6, a), 74):
            t.ponto(x0 + x, y, "reboco", 3.0 - (y - a < 3) * -2 + (n[(x * 3 + y) % larg] - 0.5) * 2)
    for k in (0.02, 0.36, 0.7, 0.95):
        _tabua(t, x0 + k * (larg - 8), int(r.uniform(10, 34)), 8, 66, r, 3, True)
    t.ret(x0, 70, larg, 32, "madeira", 0)
    for _ in range(90):
        x, y = r.uniform(x0, x0 + larg - 10), r.uniform(66, 100)
        t.ret(x, y, r.integers(5, 10), 4, "telha", r.integers(2, 6))
        t.ret(x, y + 3, 7, 1, "telha", 1)
    for _ in range(7):
        x, y = r.uniform(x0 + 8, x0 + larg - 40), r.uniform(52, 92)
        t.linha(x, y, x + r.uniform(24, 52), y + r.uniform(-34, 14), "madeira", 4, 6)
    x = x0 - 4
    while x < x0 + larg:  # o que ficou do alicerce
        w = int(r.integers(12, 22))
        for f in range(int(r.integers(1, 4))):
            _bloco(t, x, pe - 9 * (f + 1), w, 9, r, tom=3.7 + r.uniform(-.6, .6), topo=5)
        x += w
    _limo(t, r, 26, x0, x0 + larg, 20, pe - 4)
    t.contorno("madeira", 0)
    grama_no_pe(t, W / 2, pe, larg * 0.5, r, 0.9)
    return {"camadas": [t], "pe": pe - 2, "cx": W / 2, "tipo": "casa", "ret": (larg + 4, 62), "sombra": (larg * 0.55, 12)}


def torre():
    """Campanário rachado: o vão do sino ficou vazio."""
    r = rng(311)
    larg, alt = 112, 250
    W, H = larg + 50, alt + 84
    t = Tela(W, H)
    x0, pe = 25, H - 14
    topo, cx = pe - alt, W / 2
    for f in range(alt // 10):
        y, fora = pe - 10 * (f + 1), 5 if f < 3 else 0
        x = x0 - fora - (f % 2) * 8
        while x < x0 + larg + fora:
            w = int(r.integers(15, 26))
            a, b = max(x, x0 - fora), min(x + w, x0 + larg + fora)
            if b - a > 3:
                _bloco(t, a, y, b - a, 10, r, tom=4.3 - (a - x0) / larg * 1.5 + r.uniform(-0.5, 0.5), topo=4 if f == 2 else 0)
            x += w
    for y in (pe - 120, topo + 86):  # cornijas
        _bloco(t, x0 - 5, y, larg + 10, 7, r, tom=4.8, topo=4)
    for y in range(66):  # vão do sino, em arco, com a corda solta
        l = 30 * math.sqrt(max(0, 1 - (max(0, 30 - y) / 30) ** 2))
        for x in range(int(cx - l - 5), int(cx + l + 6)):
            dentro = abs(x - cx) <= l
            t.ponto(x, topo + 14 + y, "rocha" if dentro else "pedra", 0.6 if dentro else 6 - (x > cx) * 2)
    _tabua(t, int(cx - 30), topo + 34, 60, 6, r, 3)
    t.linha(cx + 4, topo + 40, cx - 2, topo + 92, "couro", 4, 2)
    for y in range(52):  # porta
        l = 17 * math.sqrt(max(0, 1 - (max(0, 17 - y) / 17) ** 2))
        for x in range(int(cx - l - 4), int(cx + l + 5)):
            dentro = abs(x - cx) <= l
            t.ponto(x, pe - 52 + y, "rocha" if dentro else "pedra", 0.8 if dentro else 5.6 - (x > cx) * 2)
    for y in (pe - 98, pe - 152):
        t.ret(cx - 4, y, 8, 22, "rocha", 0)
        t.ret(cx - 5, y - 2, 10, 2, "pedra", 6)
    for i in range(46):  # telhado em pico, comido de um lado
        meia = 8 + i * 1.28
        for x in range(int(cx - meia), int(cx + meia) + 1):
            if x > cx + 16 + 10 * math.sin(i * 0.5) and i < 40:
                continue
            t.ponto(x, topo - 40 + i, "ardosia", 4.2 - (i % 7 == 6) * 2 - ((x + i // 7 * 4) % 9 == 0) * 1.3 - (x - cx) / meia)
    t.linha(cx, topo - 62, cx, topo - 38, "rocha", 3, 3)
    t.linha(cx - 8, topo - 54, cx + 8, topo - 54, "rocha", 3, 3)
    x, y = cx + 26, topo + 84  # rachadura
    while y < pe - 60:
        t.ret(x, y, 3, 3, "rocha", 0)
        x, y = x + r.integers(-3, 4), y + 3
    n = ruido(H, W, 20, r, 3)
    yy = np.mgrid[0:H, 0:W][0]
    _musgo(t, t.a & (yy > topo + 20) & (n > 0.70), r, 0.7)
    _limo(t, r, 26, x0, x0 + larg, topo + 90, pe - 8, 34)
    t.contorno("pedra", 0)
    grama_no_pe(t, cx, pe, larg * 0.55, r, 0.9)
    return {"camadas": [t], "pe": pe - 2, "cx": cx, "tipo": "casa", "ret": (larg + 10, 78), "sombra": (larg * 0.62, 18)}


def sino():
    """O sino caído, meio enterrado e rachado."""
    r = rng(312)
    t = Tela(116, 104)
    cx, pe = 58, 92
    n = ruido(104, 116, 9, r, 2)
    for y in range(74):
        k = y / 74
        l = 13 + 22 * math.sin(min(1, k * 1.5) * math.pi / 2) + 12 * max(0, k - 0.66) * 3
        incl = (1 - k) * 12
        for x in range(int(cx + incl - l), int(cx + incl + l) + 1):
            u = (x - cx - incl) / l
            tom = 4.2 - (u + 0.4) * 2.4 + (abs(u + 0.45) < 0.08) * 1.6 + (n[y, x] - 0.5) * 1.8 - (y in (20, 23, 54, 57)) * 1.6
            t.ponto(x, pe - 74 + y, "musgo" if n[y, x] > 0.66 else "couro", tom)
    t.ret(cx + 7, pe - 84, 12, 11, "couro", 2)
    t.ret(cx + 10, pe - 81, 6, 5, "rocha", 0)
    x, y = cx - 14, pe - 1
    while y > pe - 46:
        t.ret(x, y, 3, 2, "rocha", 0)
        x, y = x + r.integers(-1, 3), y - 2
    for _ in range(16):
        x = r.uniform(12, 100)
        _bloco(t, x, pe - r.uniform(0, 6), r.integers(7, 14), 7, r, tom=3.6, topo=3)
    t.contorno("couro", 0)
    return {"camadas": [t], "pe": pe - 2, "cx": cx, "tipo": "fixo", "ret": (92, 34), "sombra": (54, 13), "brilho": ("#6fe0c8", 80, 0.22, 30)}


def fonte():
    """Chafariz da praça, afogado na água que ele mesmo servia."""
    r = rng(313)
    t = Tela(150, 150)
    cx, cy = 75, 104
    for y in range(-30, 31):
        for x in range(-66, 67):
            d = math.hypot(x / 66, y / 28)
            if d <= 1:
                borda = d > 0.80
                t.ponto(cx + x, cy + y, "pedra" if borda else "agua", (5.6 - (int((math.atan2(y, x) + 4) * 7) % 4 == 0) * 2 - x / 66) if borda else 2.4 + (abs(math.sin(d * 22)) > 0.93) * 2)
    for x in range(-66, 67):
        yb = cy + 28 * math.sqrt(1 - (x / 66) ** 2)
        for j in range(15):
            t.ponto(cx + x, yb + j, "pedra", 3.8 - x / 40 - (j == 14) * 1.5 - (j == 7) * 1.4 - ((x + (j > 7) * 8) % 17 == 0) * 1.5)
    for y in range(48, cy):  # coluna
        l = 8 + 3 * math.sin((y - 48) / 9)
        for x in range(int(-l), int(l) + 1):
            t.ponto(cx + x, y, "pedra", 4.8 - (x / l + 0.3) * 2)
    for y in range(-9, 10):
        for x in range(-32, 33):
            d = math.hypot(x / 32, y / 9)
            if d <= 1:
                t.ponto(cx + x, 54 + y, "pedra" if d > 0.76 else "agua", 5.6 - x / 30 if d > 0.76 else 2)
    for x in range(-32, 33):
        for j in range(int(13 * (1 - (x / 32) ** 2)) + 2):
            t.ponto(cx + x, 54 + 9 * math.sqrt(1 - (x / 32) ** 2) + j, "pedra", 3.4 - x / 22)
    for y in range(12, 50):  # ânfora partida
        l = 3 + 9 * math.sin(max(0.05, (y - 12) / 38) * math.pi)
        for x in range(int(-l), int(l) + 1):
            if not (x > 1 and y < 20):
                t.ponto(cx + x, y, "pedra", 5.2 - (x / l + 0.3) * 1.8)
    n = ruido(150, 150, 12, r, 2)
    _musgo(t, t.a & (n > 0.6), r, 0.6)
    _limo(t, r, 24, 12, 138, 50, 140, 16)
    t.contorno("pedra", 0)
    return {"camadas": [t], "pe": 140, "cx": cx, "tipo": "fixo", "ret": (126, 52), "sombra": None}


def mausoleu(semente, larg=128, alt=118, cruz=True):
    """Jazigo de família: frontão, colunas e porta selada."""
    r = rng(semente)
    W, H = larg + 40, alt + 56
    t = Tela(W, H)
    x0, pe, cx = 20, H - 14, W / 2
    topo = pe - alt
    for f in range(7):
        x = x0 + 5 - (f % 2) * 9
        while x < x0 + larg - 5:
            w = int(r.integers(16, 28))
            a, b = max(x, x0 + 5), min(x + w, x0 + larg - 5)
            if b - a > 3:
                _bloco(t, a, pe - 10 - 11 * (f + 1), b - a, 11, r, tom=3.5 + r.uniform(-0.5, 0.5))
            x += w
    for i, l in enumerate((larg + 14, larg + 4)):
        _bloco(t, cx - l / 2, pe - 6 * (i + 1), l, 6, r, tom=4.2, topo=4)
    for u in (-0.42, -0.24, 0.24, 0.42):
        x = cx + u * larg
        for y in range(pe - 88, pe - 12):
            for k in range(-6, 7):
                t.ponto(x + k, y, "pedra", 4.9 - (k + 3) * 0.32 - (k % 4 == 0) * 0.7)
        _bloco(t, x - 8, pe - 92, 16, 6, r, tom=5)
        _bloco(t, x - 8, pe - 18, 16, 6, r, tom=4.6)
    t.ret(cx - 17, pe - 74, 34, 62, "rocha", 2)
    t.ret(cx - 14, pe - 71, 28, 59, "ardosia", 2)
    t.ret(cx - 1, pe - 71, 2, 59, "rocha", 0)
    for x in (cx - 8, cx + 7):
        t.linha(x, pe - 62, x, pe - 24, "runa", 1)
        t.linha(x - 4, pe - 52, x + 4, pe - 52, "runa", 2)
    _bloco(t, cx - larg / 2 - 6, pe - 102, larg + 12, 10, r, tom=4.6, topo=4)
    for i in range(alt - 102 + 14):  # frontão
        meia = (larg / 2 + 4) * (i + 1) / (alt - 88)
        for x in range(int(cx - meia), int(cx + meia) + 1):
            b = meia - abs(x - cx) < 6
            t.ponto(x, topo - 14 + i, "pedra", (6 if x < cx else 4) if b else 3)
    if cruz:
        t.linha(cx, topo - 36, cx, topo - 12, "pedra", 5, 5)
        t.linha(cx - 8, topo - 28, cx + 8, topo - 28, "pedra", 5, 5)
    n = ruido(H, W, 16, r, 3)
    _musgo(t, t.a & (n > 0.66), r, 0.7)
    _limo(t, r, 18, x0, x0 + larg, topo, pe - 6)
    t.contorno("pedra", 0)
    grama_no_pe(t, cx, pe, larg * 0.55, r, 0.9)
    return {"camadas": [t], "pe": pe - 2, "cx": cx, "tipo": "casa", "ret": (larg + 10, 66), "sombra": (larg * 0.58, 14), "brilho": ("#6fe0c8", 60, 0.16, 46)}


def banca(semente, rampa="pano", caida=False):
    """Banca de feira: toldo rasgado e o que ninguém voltou para buscar."""
    r = rng(semente)
    t = Tela(124, 104)
    pe = 92
    for x in (10, 106):
        _tabua(t, x, 34 if not caida or x < 50 else 58, 7, pe - (34 if not caida or x < 50 else 58), r, 3.6, True)
    _tabua(t, 8, pe - 34, 108, 8, r, 4.6)
    for k in range(9):
        _tabua(t, 10 + k * 12, pe - 26, 11, 24, r, 3 + (k % 2) * 0.6, True)
    for k in range(6):
        x = 18 + k * 15
        if r.uniform() < 0.75:
            q = r.integers(4, 7)
            t.ret(x, pe - 34 - q, q + 5, q, ("couro", "terra", "musgo")[int(r.integers(3))], 4)
            t.ret(x, pe - 34 - q, q + 5, 1, "couro", 6)
    for x in range(3, 121):
        cai = (x - 3) * 0.26 if caida else 0
        fim = 26 + (5 if (x // 8) % 2 else 1) + (r.integers(0, 3))
        if (x // 5) % 9 == 4 + semente % 3:
            fim -= 13
        for y in range(8, 8 + int(fim)):
            f = (x - 3) // 15 % 2
            t.ponto(x, y + cai + 4 * math.sin(x * 0.09), rampa if f else "reboco", (3.4 if f else 4) - (y > 24) * 1.4 + (y < 11) * 0.8)
    _limo(t, r, 12, 4, 118, 10, 40, 14)
    t.contorno("madeira", 0)
    grama_no_pe(t, 62, pe, 50, r, 0.6)
    return {"camadas": [t], "pe": pe - 2, "cx": 62, "tipo": "fixo", "ret": (108, 30), "baixo": True, "sombra": (58, 9)}


def carroca():
    """Carroça tombada, com uma roda só."""
    r = rng(331)
    t = Tela(124, 82)
    pe = 70
    for k in range(4):
        _tabua(t, 16, 26 + k * 8, 78, 9, r, 4 - k * 0.3)
    for x in (16, 52, 88):
        _tabua(t, x, 20, 6, 40, r, 3.4, True)
    t.linha(92, 50, 118, 66, "madeira", 4, 5)
    for a in range(0, 360, 3):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        for q in (17, 18, 19, 20):
            t.ponto(40 + c * q, 50 + s * q, "madeira", 5 if q > 18 else 2)
        if a % 45 == 0:
            t.linha(40, 50, 40 + c * 17, 50 + s * 17, "madeira", 5, 2)
    t.ret(37, 47, 7, 7, "rocha", 3)
    t.contorno("madeira", 0)
    grama_no_pe(t, 56, pe, 40, r, 0.9)
    return {"camadas": [t], "pe": pe - 2, "cx": 58, "tipo": "fixo", "ret": (88, 26), "baixo": True, "sombra": (50, 9)}


def banco_igreja(semente=1, larg=92, torto=False):
    r = rng(semente)
    t = Tela(larg + 12, 46)
    for x in range(larg):
        d = int(x * 0.10) if torto else 0
        for y in range(5, 32):
            t.ponto(6 + x, y + d, "madeira", (5.4 if y < 8 else 3.8 if y < 19 else 4.8 if y < 26 else 2.2) - (x % 23 == 0) * 1.4 + r.normal(0, 0.25))
    for x in (6, larg):
        t.ret(x, 4 + (int(x * 0.10) if torto else 0), 6, 32, "madeira", 3)
    t.contorno("madeira", 0)
    return {"camadas": [t], "pe": 36, "cx": larg / 2 + 6, "tipo": "fixo", "ret": (larg, 18), "baixo": True, "sombra": (larg * 0.5, 6)}


def altar():
    r = rng(341)
    t = Tela(150, 92)
    pe = 80
    for i, l in enumerate((136, 116)):
        _bloco(t, 75 - l / 2, pe - 8 * (i + 1), l, 8, r, tom=4.2, topo=6)
    for x in range(30, 121):
        for y in range(28, pe - 14):
            t.ponto(x, y, "pano", 3.4 + math.sin(x * 0.4) * 0.8 - (y > 58) * 0.8)
    _bloco(t, 26, 26, 99, 8, r, tom=5, topo=9)
    t.linha(75, 34, 75, 58, "runa", 3, 3)
    t.linha(66, 42, 84, 42, "runa", 3, 3)
    for x, h in ((36, 13), (46, 9), (104, 9), (113, 14)):
        t.ret(x, 22 - h, 4, h, "reboco", 5)
        t.ret(x + 1, 17 - h, 2, 5, "runa", 4)
    t.contorno("pedra", 0)
    return {"camadas": [t], "pe": pe - 2, "cx": 75, "tipo": "fixo", "ret": (130, 34), "baixo": True, "sombra": (70, 10), "brilho": ("#7fe8c8", 100, 0.36, 58)}


def grade(semente=1, larg=96, torta=False):
    """Grade de ferro do cemitério."""
    r = rng(semente)
    t = Tela(larg + 14, 66)
    pe = 58
    for x in range(12, larg + 2, 8):
        dy = r.integers(-1, 2) + (abs(x - larg / 2) < 20) * 12 * torta
        dx = 5 * torta * math.sin(x * 0.2)
        t.linha(x + dx, 12 + dy, x, pe - 3, "rocha", 4, 2)
        t.ret(x + dx - 1, 8 + dy, 3, 4, "rocha", 6)
    for y in (20, 44):
        t.ret(6, y, larg + 2, 3, "rocha", 3)
        t.ret(6, y, larg + 2, 1, "rocha", 6)
    for x in (4, larg + 2):
        for f in range(4):
            _bloco(t, x - 3, pe - 11 * (f + 1), 12, 11, r, tom=3.9, topo=4 if f == 3 else 0)
    t.contorno("rocha", 0)
    grama_no_pe(t, larg / 2 + 7, pe, larg * 0.5, r, 0.9)
    return {"camadas": [t], "pe": pe - 2, "cx": larg / 2 + 7, "tipo": "fixo", "ret": (larg + 6, 9), "baixo": True, "sombra": (larg * 0.5, 4)}


def grade_v(semente=1, comp=96):
    r = rng(semente)
    t = Tela(24, comp + 58)
    cx, pe = 12, comp + 50
    t.ret(cx - 2, pe - comp - 24, 5, comp + 22, "rocha", 2)
    for y in range(pe - comp, pe - 4, 8):  # vista de topo: uma lança atrás da outra
        t.ret(cx - 1, y - 38, 3, 16, "rocha", 4)
        t.ret(cx - 1, y - 38, 1, 16, "rocha", 6)
        t.ret(cx - 2, y - 41, 5, 3, "rocha", 7)
    for f in range(4):
        _bloco(t, cx - 6, pe - 11 * (f + 1), 12, 11, r, tom=3.9, topo=4 if f == 3 else 0)
    t.contorno("rocha", 0)
    grama_no_pe(t, cx, pe, 8, r, 0.9)
    return {"camadas": [t], "pe": pe - 2, "cx": cx, "tipo": "fixo", "ret": (12, comp + 2), "baixo": True, "sombra": (7, 4)}


def pilar(semente=1, alt=78):
    """Pilar de portão, com o fogo-fátuo em cima."""
    r = rng(semente)
    t = Tela(56, alt + 46)
    cx, pe = 28, alt + 34
    for f in range(alt // 11):
        for x, w in ((cx - 15, 14 + f % 2 * 4), (cx - 1 + f % 2 * 4, 16 - f % 2 * 4)):
            _bloco(t, x, pe - 11 * (f + 1), w, 11, r, tom=4.1 - (x > cx - 8) * 0.8 + r.uniform(-.4, .4))
    y = pe - 11 * (alt // 11)
    _bloco(t, cx - 19, y - 7, 38, 8, r, tom=4.8, topo=6)
    for k in range(13):
        l = 7 * math.sin((k + 1) / 14 * math.pi)
        t.ret(cx - l, y - 26 + k, 2 * l, 1, "runa", 2 + (k > 4) + (k > 8))
    _limo(t, r, 12, cx - 15, cx + 15, y, pe - 4)
    t.contorno("pedra", 0)
    grama_no_pe(t, cx, pe, 18, r, 0.9)
    return {"camadas": [t], "pe": pe - 2, "cx": cx, "tipo": "fixo", "ret": (32, 22), "sombra": (22, 7), "brilho": ("#7fe8c0", 90, 0.36, alt + 8)}


def mureta(semente=1, larg=112):
    """Muro baixo de quintal."""
    r = rng(semente)
    t = Tela(larg + 16, 50)
    pe = 40
    for f in range(2):
        x = 8 - (f % 2) * 6
        while x < 8 + larg:
            w = int(r.integers(12, 22))
            a, b = max(8, x), min(8 + larg, x + w)
            if b - a > 3 and not (f == 1 and r.uniform() < 0.22):
                _bloco(t, a, pe - 11 * (f + 1), b - a, 11, r, tom=3.7 + r.uniform(-.6, .6), topo=7)
            x += w
    _limo(t, r, 12, 8, 8 + larg, 8, pe - 2, 12)
    t.contorno("pedra", 0)
    grama_no_pe(t, larg / 2 + 8, pe, larg * 0.48, r, 0.9)
    return {"camadas": [t], "pe": pe - 2, "cx": larg / 2 + 8, "tipo": "fixo", "ret": (larg, 15), "baixo": True, "sombra": (larg * 0.5, 6)}


def mureta_v(semente=1, comp=112):
    r = rng(semente)
    t = Tela(34, comp + 44)
    cx, pe = 17, comp + 34
    y = pe - comp
    while y < pe:
        h = int(min(r.integers(11, 20), pe - y))
        _bloco(t, cx - 9, y - 18, 18, h, r, tom=5 + r.uniform(-.5, .5))
        y += h
    for x, w in ((cx - 9, 10), (cx + 1, 8)):
        for f in range(2):
            _bloco(t, x, pe - 9 * (f + 1), w, 9, r, tom=3.4)
    _musgo(t, t.a & (ruido(t.h, t.w, 10, r, 2) > 0.62), r, 0.6)
    t.contorno("pedra", 0)
    grama_no_pe(t, cx, pe, 10, r, 0.9)
    return {"camadas": [t], "pe": pe - 2, "cx": cx, "tipo": "fixo", "ret": (18, comp + 2), "baixo": True, "sombra": (10, 5)}


def canteiro(semente=1, larg=112, alt=74, planta="musgo"):
    """Leiras de horta: a terra ainda guarda o desenho do plantio."""
    r = rng(semente)
    t = Tela(larg, alt)
    n = ruido(alt, larg, 8, r, 2)
    for y in range(2, alt - 2):
        for x in range(2, larg - 2):
            if min(x, larg - x, y, alt - y) + (n[y, x] - 0.5) * 9 < 4:
                continue
            t.ponto(x, y, "terra", 2.6 + 1.7 * math.sin(y / 14 * 2 * math.pi) + (n[y, x] - 0.5) * 2)
    for j in range(alt // 14):
        for x in range(10, larg - 8, 13):
            if r.uniform() < 0.62:
                a, b = x + r.uniform(-2, 2), 9 + j * 14
                for k in range(7):
                    g = r.uniform(3.4, 6)
                    t.linha(a, b, a + math.cos(g) * r.uniform(3, 7), b + math.sin(g) * r.uniform(4, 8), planta, 3 + k % 3)
    return {"camadas": [t], "pe": alt / 2, "cx": larg / 2, "tipo": "plano", "sombra": None}


def cova(semente=1):
    """Cova aberta por dentro: a terra foi empurrada para fora."""
    r = rng(semente)
    t = Tela(78, 62)
    n = ruido(62, 78, 7, r, 2)
    for y in range(62):
        for x in range(78):
            if math.hypot((x - 39) / 36, (y - 33) / 26) + (n[y, x] - 0.5) * 0.5 < 1:
                t.ponto(x, y, "terra", 3.4 + (n[y, x] - 0.5) * 3 - (y - 33) / 40)
    for y in range(18, 47):
        for x in range(20, 59):
            if (x - 39) ** 2 / 361 + (y - 32) ** 2 / 200 < 1.25 + (n[y, x] - 0.5) * 0.4:
                t.ponto(x, y, "rocha", 2 if y < 25 else 0)
    for x in (26, 47):
        t.linha(x, 40, x + 7, 28, "madeira", 3, 4)
    return {"camadas": [t], "pe": 31, "cx": 39, "tipo": "plano", "sombra": None}


def degraus():
    """Escadaria que desce para a cripta: cada degrau mais escuro."""
    r = rng(361)
    t = Tela(196, 134)
    for k in range(8):
        y = 134 - 16 * (k + 1)
        l = 180 - k * 8
        x = 98 - l / 2
        while x < 98 + l / 2 - 1:
            w = int(min(r.integers(18, 32), 98 + l / 2 - x))
            _bloco(t, x, y, w, 16, r, tom=5.1 - k * 0.55)
            x += w
        t.ret(98 - l / 2, y + 13, l, 3, "pedra", max(0, 2 - k * 0.3))
    for y in range(10):
        t.ret(38, y, 120, 1, "rocha", 1)
    t.contorno("rocha", 0)
    return {"camadas": [t], "pe": 67, "cx": 98, "tipo": "plano", "sombra": None}


def guindaste():
    """Grua do cais, com o gancho sobre a água."""
    r = rng(371)
    t = Tela(150, 178)
    pe = 164
    for x in (24, 62):
        _tabua(t, x, pe - 26, 9, 26, r, 3, True)
    _tabua(t, 14, pe - 30, 70, 10, r, 4)
    _tabua(t, 42, 34, 13, pe - 60, r, 4, True)
    t.linha(48, 104, 98, 40, "madeira", 3, 6)
    t.linha(34, 44, 132, 20, "madeira", 4, 9)
    t.linha(34, 40, 132, 16, "madeira", 6, 2)
    t.linha(128, 22, 128, 92, "couro", 4, 2)
    t.linha(124, 92, 128, 101, "rocha", 5, 3)
    t.linha(128, 101, 134, 94, "rocha", 5, 3)
    for y in range(-9, 10):
        for x in range(-9, 10):
            if x * x + y * y < 82:
                t.ponto(48 + x, 118 + y, "madeira", 5 - (x + y) * 0.13 - (x * x + y * y < 12) * 3)
    t.contorno("madeira", 0)
    grama_no_pe(t, 49, pe, 34, r, 0.7)
    return {"camadas": [t], "pe": pe - 2, "cx": 49, "tipo": "fixo", "ret": (62, 24), "sombra": (42, 9)}


def casco():
    """Barco grande no estaleiro: só as costelas ficaram de pé."""
    r = rng(381)
    t = Tela(264, 132)
    cx, pe = 132, 118
    for x in range(10, 254):
        u = (x - cx) / 122
        y = pe - 12 - 26 * abs(u) ** 2.6
        t.ret(x, y, 1, 10, "madeira", 4 - u)
        t.ret(x, y, 1, 2, "madeira", 6)
        if abs(u) > 0.18 and int(x) % 41 > 6:
            for k in range(3 + int(3 * (u < -0.2))):
                t.ret(x, y - 9 * (k + 1), 1, 8, "madeira", 3.6 - k * 0.3 - u * 0.8 + math.sin(x * 0.3 + k) * 0.5)
                t.ret(x, y - 9 * (k + 1), 1, 1, "madeira", 5)
    for k in range(9):
        u = (k - 4) / 4.6
        x, y = cx + u * 116, pe - 8 - 26 * abs(u) ** 2.6
        for j in range(int(56 + 12 * abs(u) - (k % 3 == 1) * 22)):
            t.ret(x + math.sin(j / 30) * 9 * (1 if u > 0 else -1), y - j, 6, 1, "madeira", 5 - (j % 9 == 0) - u)
    for x in (60, 124, 190):
        _tabua(t, x, pe - 14, 14, 16, r, 3, True)
    _limo(t, r, 26, 14, 250, 50, pe, 16)
    t.contorno("madeira", 0)
    grama_no_pe(t, cx, pe, 100, r, 0.8)
    return {"camadas": [t], "pe": pe - 2, "cx": cx, "tipo": "fixo", "ret": (216, 40), "sombra": (118, 14)}


def varal():
    """Roupa que ficou no varal desde a enchente."""
    r = rng(391)
    t = Tela(126, 80)
    for x in (8, 112):
        _tabua(t, x, 8, 6, 62, r, 3.8, True)
    for x in range(12, 114):
        t.ponto(x, 14 + 6 * math.sin((x - 12) / 101 * math.pi), "couro", 4)
    for x0, w, h, rampa in ((20, 22, 32, "reboco"), (48, 15, 24, "pano"), (69, 30, 38, "reboco"), (102, 8, 14, "couro")):
        for x in range(w):
            y0 = 15 + 6 * math.sin((x0 + x - 12) / 101 * math.pi)
            for y in range(int(h - r.integers(0, 6) * (x % 5 == 0))):
                t.ponto(x0 + x, y0 + y, rampa, 3.6 + math.sin(x * 0.7) * 0.8 - y / h)
    t.contorno("madeira", 0)
    return {"camadas": [t], "pe": 68, "cx": 62, "tipo": "fixo", "ret": (108, 7), "baixo": True, "sombra": (52, 4)}


def pecas():
    c = {}
    for i, (sem, l, tel, ab, pd) in enumerate([(301, 168, "telha", False, False), (302, 150, "ardosia", True, True), (303, 190, "telha", True, True)]):
        c[f"m6_sobrado{i + 1}"] = sobrado(sem, l, tel, ab, pd)
    for i, (sem, l, tel) in enumerate([(305, 146, "ardosia"), (306, 172, "telha"), (308, 126, "telha")]):
        c[f"m6_casa{i + 1}"] = terrea(sem, l, tel)
    c["m6_escombro1"], c["m6_escombro2"] = escombro(309, 150), escombro(310, 120)
    c["m6_torre"], c["m6_sino"], c["m6_fonte"] = torre(), sino(), fonte()
    c["m6_mausoleu1"], c["m6_mausoleu2"] = mausoleu(315), mausoleu(316, 104, 108, False)
    c["m6_banca1"], c["m6_banca2"], c["m6_banca3"] = banca(321), banca(322, "couro"), banca(323, "pano", True)
    c["m6_carroca"], c["m6_varal"] = carroca(), varal()
    c["m6_banco1"], c["m6_banco2"], c["m6_altar"] = banco_igreja(335), banco_igreja(336, 92, True), altar()
    c["m6_grade1"], c["m6_grade2"], c["m6_grade_v"] = grade(351), grade(352, 96, True), grade_v(353)
    c["m6_pilar"], c["m6_mureta1"], c["m6_mureta2"], c["m6_mureta_v"] = pilar(354), mureta(355), mureta(356), mureta_v(357)
    c["m6_canteiro1"], c["m6_canteiro2"] = canteiro(358), canteiro(359, 112, 74, "betula")
    c["m6_cova1"], c["m6_cova2"], c["m6_degraus"] = cova(364), cova(365), degraus()
    c["m6_guindaste"], c["m6_casco"] = guindaste(), casco()
    return c
