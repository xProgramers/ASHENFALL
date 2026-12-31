"""Objetos da gruta, da lavoura e do forte. Mesma convenção de `props.py`."""
import math

import numpy as np

from props import _bloco, _tabua, rochedo
from util import Tela, rng, ruido


def cristal(semente, n=5, alt=62):
    r = rng(semente)
    W, H = 74, alt + 26
    t = Tela(W, H)
    pe = H - 10
    for i in sorted(range(n), key=lambda k: -abs(k - n / 2)):
        u = (i - (n - 1) / 2) / max(1, (n - 1) / 2)
        h, lg = alt * (1 - 0.45 * abs(u)) * r.uniform(0.8, 1), r.uniform(5, 8)
        x0, x1 = W / 2 + u * 17, W / 2 + u * 30
        for y in range(int(h)):
            s = y / h
            cx, l = x0 + (x1 - x0) * s, lg * (1 if s < 0.72 else (1 - s) / 0.28)
            for x in range(int(cx - l), int(cx + l) + 1):
                f = (x - cx) / max(1, l)
                tom = (4.6 if f < -0.2 else 3.1 if f < 0.45 else 1.7) + s * 1.2
                t.ponto(x, pe - y, "cristal", 6 if abs(f + 0.2) < 0.12 else tom)
    t.contorno("cristal", 0)
    return {"camadas": [t], "pe": pe - 3, "cx": W / 2, "tipo": "fixo", "colisao": 17, "baixo": True, "sombra": (24, 7), "brilho": ("#6fd8ff", 78, 0.42, alt * 0.45)}


def estalagmite(semente, alt=54, raio=13):
    r = rng(semente)
    W, H = raio * 2 + 22, alt + 18
    t = Tela(W, H)
    pe, n = H - 8, ruido(H, W, 7, r, 2)
    for k, (dx, a, q) in enumerate(((raio * 0.7, 0.55, 0.6), (-raio * 0.6, 0.42, 0.55), (0, 1, 1))):
        for y in range(int(alt * a)):
            s = y / (alt * a)
            l, cx = raio * q * (1 - s) ** 0.8, W / 2 + dx
            for x in range(int(cx - l), int(cx + l) + 1):
                u = (x - cx) / max(1, l)
                t.ponto(x, pe - y + int(2 * (1 - u * u) * (1 - s)), "rocha", 4.4 - u * 1.9 + s * 0.8 + (n[pe - y, x] - 0.5) * 2.4 - (y % 9 == 0) * 0.9)
    t.contorno("rocha", 0)
    return {"camadas": [t], "pe": pe - 2, "cx": W / 2, "tipo": "fixo", "colisao": raio, "baixo": alt < 48, "sombra": (raio + 7, 6)}


def cogumelo(semente, n=3):
    r = rng(semente)
    t = Tela(56, 50)
    pe = 42
    for i in range(n):
        x, h, l = 28 + (i - (n - 1) / 2) * 15 + r.uniform(-2, 2), r.uniform(13, 27), r.uniform(7, 12)
        base = pe - (i % 2) * 4
        t.ret(x - 2, base - h, 4, h, "bruma", 4)
        t.ret(x + 1, base - h, 1, h, "bruma", 2)
        for y in range(int(l * 0.9)):
            w = l * math.sqrt(max(0, 1 - (1 - (y + 1) / (l * 0.9)) ** 2))
            for xx in range(int(x - w), int(x + w) + 1):
                t.ponto(xx, base - h - l * 0.7 + y, "fungo", 4.6 - (xx - x) / l * 1.6 - y / l * 2)
        for _ in range(4):
            t.ret(x + r.uniform(-l * 0.6, l * 0.5), base - h - r.uniform(0, l * 0.5), 2, 1, "fungo", 6)
    t.contorno("rocha", 0)
    return {"camadas": [t], "pe": pe - 1, "cx": 28, "tipo": "fixo", "sombra": (18, 5), "brilho": ("#7dffb0", 52, 0.30, 16)}


def escora(semente=1):
    """Pórtico de madeira da mina, encostado na parede."""
    r = rng(semente)
    t = Tela(104, 88)
    for x in (12, 82):
        _tabua(t, x, 16, 10, 62, r, 3.6, True)
    _tabua(t, 4, 8, 96, 11, r, 4.3)
    t.linha(22, 34, 36, 19, "madeira", 3, 4)
    t.linha(82, 34, 68, 19, "madeira", 2, 4)
    t.contorno("madeira", 0)
    return {"camadas": [t], "pe": 77, "cx": 52, "tipo": "fixo", "sombra": None}


def feno(semente=1):
    r = rng(semente)
    t = Tela(58, 48)
    n = ruido(48, 58, 4, r, 2)
    for y in range(8, 40):
        for x in range(6, 52):
            k = ((x - 29) / 23) ** 2 + ((y - 24) / 16) ** 2
            if k < 1:
                t.ponto(x, y, "betula", 4.6 - (x - 29) / 23 * 1.2 - (y - 24) / 16 * 1.5 + (n[y, x] - 0.5) * 3.2)
    for k in (18, 38):
        t.linha(k, 10, k, 38, "madeira", 2)
    t.contorno("betula", 0)
    return {"camadas": [t], "pe": 36, "cx": 29, "tipo": "fixo", "ret": (42, 18), "baixo": True, "sombra": (25, 7)}


def espantalho(semente=1):
    r = rng(semente)
    t = Tela(64, 88)
    _tabua(t, 30, 22, 4, 56, r, 3.6, True)
    _tabua(t, 8, 34, 48, 4, r, 3.8)
    for y in range(34, 58):  # casaco rasgado
        l = 9 + (y - 34) * 0.16
        for x in range(int(32 - l), int(32 + l)):
            if y < 54 or (x * 7) % 5 > 1:
                t.ponto(x, y, "pano", 3.2 - (x - 32) / 9 - (y - 34) * 0.03)
    for lado in (-1, 1):
        t.ret(32 + lado * 16 - 7, 32, 14, 8, "pano", 2 if lado > 0 else 3)
        for i in range(5):
            t.linha(32 + lado * 23, 34 + i, 32 + lado * 28, 31 + i * 2, "betula", 5)
    for y in range(14, 32):
        for x in range(23, 42):
            if ((x - 32) / 9) ** 2 + ((y - 23) / 8.5) ** 2 < 1:
                t.ponto(x, y, "bruma", 5 - (x - 32) / 7)
    t.ret(28, 21, 2, 3, "bruma", 0)
    t.ret(34, 21, 2, 3, "bruma", 0)
    t.linha(28, 27, 36, 28, "bruma", 1)
    for y in range(6, 18):
        l = 15 if y > 14 else 3 + (y - 6) * 0.8
        t.ret(32 - l, y, l * 2, 1, "couro", 4 if y < 15 else 3)
    t.contorno("madeira", 0)
    return {"camadas": [t], "pe": 76, "cx": 32, "tipo": "fixo", "colisao": 7, "baixo": True, "sombra": (14, 5)}


def estandarte(semente=1):
    """Pano rubro da Ordem, com a brasa bordada."""
    r = rng(semente)
    t = Tela(48, 112)
    _tabua(t, 6, 10, 5, 92, r, 3.4, True)
    _tabua(t, 6, 12, 36, 4, r, 4)
    for x in range(13, 41):
        fim = 70 + (6 if (x // 5) % 2 else 0) + int(abs(x - 27) * 0.35) - r.integers(0, 4)
        for y in range(16, fim):
            t.ponto(x, y, "pano", 2.6 + math.sin(x * 0.55 + y * 0.05) * 0.9 - (y > fim - 5) * 0.8)
    for y in range(28, 50):
        l = 7 * math.sin((y - 28) / 22 * math.pi) ** 0.7
        for x in range(int(27 - l), int(27 + l) + 1):
            t.ponto(x, y, "fogo", 3 if abs(x - 27) < l * 0.5 and y > 36 else 2)
    t.contorno("pano", 0)
    return {"camadas": [t], "pe": 100, "cx": 9, "tipo": "fixo", "colisao": 6, "baixo": True, "sombra": (10, 4)}


def braseiro(quadros=8):
    saida = []
    for q in range(quadros):
        r = rng(9)
        t = Tela(48, 84)
        cx, pe = 24, 74
        for dx in (-9, 0, 9):
            t.linha(cx + dx * 0.4, pe - 22, cx + dx, pe, "rocha", 2, 3)
        fase = q / quadros * 2 * math.pi
        for y in range(12, pe - 26):
            k = (pe - 26 - y) / (pe - 38)
            for x in range(cx - 14, cx + 15):
                calor = 1.05 - k * 1.05 - abs((x - cx - 3 * k * math.sin(fase + k * 5)) / 11) * (1 + 0.7 * k) + 0.2 * math.sin(x * 0.6 + 2 * fase) * k + 0.17 * math.sin(y * 0.5 + 3 * fase + x)
                if calor > 0.1:
                    t.ponto(x, y, "fogo", 0.6 + min(4.6, calor * 5.6))
        for y in range(10):
            l = 15 - y * 0.8
            for x in range(int(cx - l), int(cx + l) + 1):
                t.ponto(x, pe - 30 + y, "rocha", (5 if y == 0 else 3.4) - (x - cx) / 9)
        t.contorno("rocha", 0)
        saida.append(t)
    return {"quadros": saida, "pe": 72, "cx": 24, "tipo": "fogo", "colisao": 11, "baixo": True, "sombra": (15, 6), "brilho": ("#ff9a4a", 96, 0.46, 46)}


def boca_gruta():
    """Rochedo largo com a entrada escura da gruta."""
    p = rochedo(12, 210, 128)
    t = p["camadas"][0]
    cx, pe = int(p["cx"]), int(p["pe"])
    for y in range(66):
        l = 31 * math.sqrt(max(0, 1 - (max(0, y - 34) / 32) ** 2))
        for x in range(int(cx - l - 5), int(cx + l + 5)):
            if abs(x - cx) > l or y > 62:
                t.ponto(x, pe - y, "pedra", 5 - (x - cx) / 18)
            else:
                t.ponto(x, pe - y, "rocha", 1.4 - y * 0.05 - (abs(x - cx) < l - 6) * 0.8)
    for x in (cx - 33, cx + 27):
        _tabua(t, x, pe - 58, 7, 58, rng(3), 3.4, True)
    _tabua(t, cx - 38, pe - 64, 77, 9, rng(4), 4.2)
    p["ret"] = (190, 44)
    return p


def fenda():
    """Rasgo aberto pela Ruptura na parede do salão: a passagem para Mourning."""
    r = rng(77)
    t = Tela(104, 104)
    cx, pe = 52, 92
    for y in range(80):
        k = y / 80
        l = 25 * (1 - k ** 2.2) * (0.86 + 0.14 * math.sin(y * 0.5)) + 1
        d = math.sin(y * 0.16) * 4
        for x in range(int(cx + d - l - 4), int(cx + d + l + 5)):
            f = abs(x - cx - d) - l
            t.ponto(x, pe - y, "runa" if f > -2.5 else "rocha", (3 if f > 0 else 2) if f > -2.5 else 0.6 + max(0, 1 - k * 2) * 0.8)
    for _ in range(14):
        a, c = r.uniform(3.3, 6.1), r.uniform(26, 44)
        t.linha(cx + math.cos(a) * 20, pe - 36 + math.sin(a) * 30, cx + math.cos(a) * c, pe - 36 + math.sin(a) * (c + 8), "runa", r.integers(1, 4))
    for x in range(12, 92, 9):
        if abs(x - cx) > 26:
            _bloco(t, x - 5, pe - r.integers(6, 13), 10, 10, r)
    t.contorno("rocha", 0)
    return {"camadas": [t], "pe": pe - 4, "cx": cx, "tipo": "fixo", "sombra": None, "brilho": ("#6fe0c8", 96, 0.42, 36)}


def marco():
    """Arco de pedra com a passagem acesa: liga os marcos já descobertos."""
    r = rng(91)
    t = Tela(116, 128)
    cx, pe = 58, 116
    for i, (lw, lh) in enumerate([(100, 9), (84, 8)]):
        y, x = pe - 8 * (i + 1), cx - lw / 2
        while x < cx + lw / 2 - 2:
            w = min(int(r.integers(13, 22)), int(cx + lw / 2 - x))
            _bloco(t, x, y, w, lh, r)
            x += w
    base = pe - 16
    for y in range(base - 72, base + 1):  # a passagem: anéis que giram para dentro
        for x in range(cx - 26, cx + 27):
            u, v = (x - cx) / 25, (y - (base - 34)) / 38
            d = math.hypot(u, v)
            if d < 1 or (y > base - 34 and abs(u) < 1):
                giro = math.sin(d * 9 + math.atan2(v, u) * 2)
                t.ponto(x, y, "runa", 1.2 + giro * 0.9 + max(0, 1 - d) * 2.4)
    for lado in (-1, 1):
        for k in range(5):
            _bloco(t, cx + lado * 33 - 9 + int(r.integers(-1, 2)), base - 13 * (k + 1) + 2, 18, 13, r)
        t.ret(cx + lado * 33 - 1, base - 50, 2, 8, "runa", 4)
        t.ret(cx + lado * 33 - 4, base - 47, 8, 2, "runa", 3)
    for k in range(7):  # aduelas do arco
        a0 = math.pi * (k + 0.5) / 7
        _bloco(t, cx - math.cos(a0) * 33 - 9, base - 64 - math.sin(a0) * 26 - 7, 18, 15, r)
    t.ret(cx - 3, base - 95, 6, 7, "runa", 4)
    t.contorno("pedra", 0)
    return {"camadas": [t], "pe": pe - 6, "cx": cx, "tipo": "fixo", "ret": (92, 24), "sombra": (54, 12), "brilho": ("#6fe0c8", 120, 0.45, 44)}


def papel():
    """Folha solta: marca um documento no chão."""
    t = Tela(26, 24)
    for y in range(12):
        t.ret(5 + y * 0.25, 5 + y, 13, 1, "bruma", 6 - (y > 9))
    for y in (7, 9, 11, 13):
        t.ret(8, y, 8, 1, "madeira", 2)
    t.ret(15, 14, 3, 3, "pano", 3)
    t.contorno("madeira", 0)
    return {"camadas": [t], "pe": 17, "cx": 12, "tipo": "fixo", "sombra": (9, 3)}


__all__ = ["np", "_bloco"]
