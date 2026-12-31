"""Peças só do Ninho da Viúva: árvores amortalhadas, a teia-mãe, raízes, fogo frio e o arco da Noiva."""
import math

import numpy as np

from arvores import _limpar_base, _tronco, grama_no_pe
from props import _tabua
from props3 import _barba, _galho, _oval
from util import Tela, rng, ruido


def _pano_de_teia(t, a, b, c, r, quantos=7):
    """Véu de fios entre três pontos: a trama cede no meio."""
    for v in np.linspace(0, 1, quantos):
        x0, y0 = a[0] + (b[0] - a[0]) * v, a[1] + (b[1] - a[1]) * v
        t.linha(x0, y0, c[0], c[1], "teia", 1 if r.uniform() < 0.5 else 2)
    for v in (0.22, 0.42, 0.62, 0.82):
        p = (c[0] + (a[0] - c[0]) * v, c[1] + (a[1] - c[1]) * v)
        q = (c[0] + (b[0] - c[0]) * v, c[1] + (b[1] - c[1]) * v)
        m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2 + 5 * v)
        t.linha(*p, *m, "teia", 3)
        t.linha(*m, *q, "teia", 3)


def arvore_teia(semente, alt=140, larg=24, casulos=3):
    """Árvore morta tomada por teias, com casulos pendurados."""
    r = rng(semente)
    W, H = 260, alt + 100
    cx, pe = W / 2, H - 14
    tr, co = Tela(W, H), Tela(W, H)
    topo = pe - alt * 0.52
    c = _tronco(tr, cx, topo, pe, larg, r, curva=r.uniform(-6, 6))
    for k in range(4):  # voltas de fio no tronco
        y = topo + (pe - topo) * (0.25 + k * 0.16)
        x, meia = c[int(y - topo)][1:]
        tr.linha(x - meia, y + 3, x + meia, y - 4, "teia", 2 + k % 2)
    _limpar_base(tr, pe)
    tr.contorno("madeira", 0)
    grama_no_pe(tr, cx, pe, larg * 0.9, r)
    x0 = c[0][1]
    pontas = []
    for a, k in ((-2.75, 0.50), (-2.15, 0.52), (-1.57, 0.60), (-0.98, 0.52), (-0.40, 0.50)):
        pontas.append(_galho(co, x0, topo + r.uniform(2, 12), a, alt * k, larg * 0.36, r))
    co.contorno("madeira", 0)
    for p, q in zip(pontas, pontas[1:]):
        meio = (x0 + ((p[0] + q[0]) / 2 - x0) * 0.25, topo + ((p[1] + q[1]) / 2 - topo) * 0.25)
        _pano_de_teia(co, p, q, meio, r)
    fim = [pontas[0], pontas[-1], pontas[1], pontas[3]]
    for i in range(casulos):
        x, y = fim[i % 4]
        x += (x0 - x) * 0.22
        cai = 16 + 10 * i
        g = Tela(W, H)
        _oval(g, x, y + cai + 15, 8, 14, "teia", r, 2.8)
        g.contorno("teia", 0)
        co.linha(x, y, x, y + cai + 2, "teia", 3)
        co.colar(g, 0, 0)
    for x, y in pontas:
        _barba(co, x, y, r.uniform(10, 20), r)
    return {"camadas": [tr, co], "pe": pe, "cx": cx, "tipo": "arvore", "colisao": larg * 0.5, "sombra": (alt * 0.30, alt * 0.12)}


def teia_mae(semente=1, larg=520, alt=330):
    """A teia-mãe: cobre o chão do ninho inteiro. Dá para pisar."""
    r = rng(semente)
    t = Tela(larg, alt)
    cx, cy, n = larg / 2, alt / 2, 17
    pts = [(i / n * 2 * math.pi + r.uniform(-0.08, 0.08), r.uniform(0.84, 1)) for i in range(n)]

    def p(a, c, v):
        return cx + math.cos(a) * c * v * larg * 0.49, cy + math.sin(a) * c * v * alt * 0.49
    for a, c in pts:
        x, y = p(a, c, 1)
        t.linha(cx, cy, x, y, "teia", 1)
        t.linha(cx, cy + 1, x, y + 1, "teia", 0)
    for i, v in enumerate((0.07, 0.13, 0.20, 0.29, 0.39, 0.50, 0.62, 0.75, 0.89)):
        for (a, c), (b, d) in zip(pts, pts[1:] + pts[:1]):
            if r.uniform() < 0.9 - 0.02 * i:
                x0, y0 = p(a, c, v)
                x1, y1 = p(b, d, v)
                mx, my = (x0 + x1) / 2 + (cx - (x0 + x1) / 2) * 0.09, (y0 + y1) / 2 + (cy - (y0 + y1) / 2) * 0.09
                tom = 3 if i < 3 else 2
                t.linha(x0, y0, mx, my, "teia", tom)
                t.linha(mx, my, x1, y1, "teia", tom)
    for _ in range(46):  # orvalho
        a, c = pts[int(r.integers(n))]
        t.ret(*p(a, c, r.uniform(0.1, 0.95)), 2, 2, "teia", 4)
    return {"camadas": [t], "pe": alt / 2, "cx": cx, "tipo": "plano", "sombra": None}


def funil(semente=1):
    """Toca em funil: monte de seda com a boca escura."""
    r = rng(semente)
    W, H = 190, 150
    t = Tela(W, H)
    cx, pe = W / 2, H - 16
    n = ruido(H, W, 9, r, 2)
    for y in range(14, pe + 1):
        k = (y - 14) / (pe - 14)
        l = 80 * math.sqrt(1 - (1 - k) ** 2.3) + 4 * math.sin(y * 0.35)
        for x in range(int(cx - l), int(cx + l) + 1):
            u = (x - cx) / max(1, l)
            fio = 1.0 if (x + int(24 * math.sin(y * 0.05))) % 11 == 0 or (y + int(u * u * 22)) % 13 == 0 else 0
            t.ponto(x, y, "teia", 2.2 - u * 1.1 - k * 1.1 + (n[y, x] - 0.5) * 2 + fio)
    for y in range(52, pe + 1):  # boca
        for x in range(int(cx - 40), int(cx + 41)):
            d = math.hypot((x - cx + 2) / 33, (y - pe + 24) / 40)
            if d < 1:
                t.ponto(x, y, "rocha", 0 if d < 0.72 else 1 + ((x * 3 + y) % 7 == 0) * 3)
            elif d < 1.10:
                t.ponto(x, y, "teia", 3 - (x + y) % 3 * 0.8)
    for dx, dy in ((-9, 0), (-3, -4), (4, -4), (10, 0)):  # olhos lá dentro
        t.ret(cx + dx - 2, pe - 30 + dy, 3, 2, "veneno", 4)
    for i in range(15):  # fios que descem do alto e abrem no chão
        a = -1 + i / 7
        if abs(a) > 0.44:
            t.linha(cx + a * 20, 17, cx + a * 82, pe, "teia", 3 if i % 2 else 1)
    t.contorno("teia", 0)
    for x0, y0, x1, y1 in ((cx - 58, 44, 4, pe - 2), (cx - 34, 26, 18, pe - 18), (cx + 58, 44, W - 5, pe - 2), (cx + 36, 26, W - 20, pe - 16)):
        t.linha(x0, y0, x1, y1, "teia", 3)
    return {"camadas": [t], "pe": pe - 4, "cx": cx, "tipo": "fixo", "ret": (150, 44), "sombra": (86, 16), "brilho": ("#b8f05a", 74, 0.22, 34)}


def raiz(semente=1, larg=170, alt=58):
    """Raiz que salta da terra em arco e volta a entrar."""
    r = rng(semente)
    W, H = larg + 30, alt + 34
    t = Tela(W, H)
    pe = H - 10
    for g, (a, b, h, esp) in enumerate(((0.10, 0.74, 1.0, 15), (0.42, 0.97, 0.66, 12), (0.02, 0.36, 0.42, 9))):
        x0, x1 = 15 + larg * a, 15 + larg * b
        for i in range(161):
            k = i / 160
            x = x0 + (x1 - x0) * k + math.sin(k * 9 + g) * 2
            y = pe - 4 - g * 2 - math.sin(k * math.pi) ** 0.7 * alt * h
            e = esp * (1.25 - 0.55 * math.sin(k * math.pi)) * (0.86 + 0.14 * math.sin(k * 23 + g))
            for j in range(int(-e / 2), int(e / 2) + 1):
                u = j / (e / 2)
                xx, yy = x + j * 0.35 * (1 if k < 0.5 else -1), y + j
                if yy < pe:
                    t.ponto(xx, yy, "musgo" if u < -0.62 and math.sin(k * 31) > -0.2 else "madeira", 4.4 - u * 1.8 - (math.sin(i * 0.9 + j) > 0.86) * 1.4)
        t.contorno("madeira", 0)
    grama_no_pe(t, 15 + larg * 0.14, pe, 16, r)
    grama_no_pe(t, 15 + larg * 0.84, pe, 20, r)
    return {"camadas": [t], "pe": pe - 2, "cx": W / 2, "tipo": "fixo", "ret": (larg * 0.86, 18), "baixo": True, "sombra": (larg * 0.44, 9)}


def fogo_frio(quadros=8):
    """Fogueira de bruxa: chama verde-azulada entre crânios e pedras, sem lenha."""
    saida = []
    for q in range(quadros):
        r = rng(70)
        t = Tela(72, 88)
        cx, pe = 36, 74
        pedras = [(cx + math.cos(i / 14 * 2 * math.pi) * 24, pe - 6 + math.sin(i / 14 * 2 * math.pi) * 10) for i in range(14)]
        for x, y in pedras:
            if y < pe - 6:
                _oval(t, x, y, 5, 4, "rocha", r, 4.4, False)
        fase = q / quadros * 2 * math.pi
        for y in range(8, pe - 3):
            k = (pe - 3 - y) / (pe - 11)
            for x in range(cx - 20, cx + 21):
                u = (x - cx - 4 * k * math.sin(fase + k * 5)) / 16
                calor = 1.08 - k * 1.02 - abs(u) * (1.0 + 0.7 * k)
                calor += 0.20 * math.sin(x * 0.5 + 2 * fase) * k + 0.17 * math.sin(y * 0.42 + 3 * fase + x * 0.9)
                if calor > 0.10:
                    t.ponto(x, y, "runa", 0.4 + min(4.0, calor * 4.6))
        for i, (x, y) in enumerate(pedras):
            if y >= pe - 6:
                _oval(t, x, y, 5, 4.4, "reboco" if i % 3 == 0 else "rocha", r, 4.6, False)
                if i % 3 == 0:  # crânio
                    t.ret(x - 3, y - 1, 2, 2, "rocha", 0)
                    t.ret(x + 1, y - 1, 2, 2, "rocha", 0)
        saida.append(t)
    return {"quadros": saida, "pe": 74, "cx": 36, "tipo": "fogo", "colisao": 22, "baixo": True, "sombra": (28, 10), "brilho": ("#5fe6cc", 130, 0.52, 22)}


def boneca(semente=1):
    """Vara com uma boneca de palha pendurada: aviso das bruxas."""
    r = rng(semente)
    t = Tela(54, 96)
    pe = 84
    for y in range(10, pe):
        t.ret(12 + math.sin(y * 0.06) * 3, y, 4, 1, "madeira", 3)
        t.ponto(12 + math.sin(y * 0.06) * 3, y, "madeira", 5)
    t.linha(8, 16, 40, 11, "madeira", 4, 3)
    t.linha(36, 13, 36, 26, "couro", 4)
    t.linha(25, 39, 47, 37, "couro", 4, 3)
    t.linha(36, 34, 36, 50, "couro", 5, 6)
    t.linha(35, 50, 30, 63, "couro", 4, 3)
    t.linha(37, 50, 43, 62, "couro", 3, 3)
    _oval(t, 36, 29, 6, 6, "couro", r, 5, False)
    t.ret(33, 28, 2, 2, "pano", 0)
    t.ret(38, 28, 2, 2, "pano", 0)
    t.ret(31, 40, 11, 3, "pano", 3)
    t.contorno("madeira", 0)
    grama_no_pe(t, 14, pe, 8, r)
    return {"camadas": [t], "pe": pe - 1, "cx": 14, "tipo": "fixo", "colisao": 5, "baixo": True, "sombra": (10, 4)}


def arco_noiva(semente=1):
    """Arco de casamento apodrecido, com o véu ainda preso."""
    r = rng(semente)
    W, H = 160, 160
    t = Tela(W, H)
    pe, cx = H - 14, W / 2
    for x0, inc in ((28, 1), (W - 34, -1)):
        for y in range(44, pe):
            x = x0 + inc * math.sin(y * 0.045) * 4
            t.ret(x, y, 8, 1, "madeira", 3 + (math.sin(y * 0.8) > 0.6))
            t.ponto(x, y, "madeira", 5)
            t.ponto(x + 7, y, "madeira", 1)
    for i in range(181):
        a = math.pi + i / 180 * math.pi
        t.ret(cx + math.cos(a) * 48 - 3, 50 + math.sin(a) * 34 - 3, 7, 7, "madeira", 3 + (i % 9 == 0) - (i > 120))
    t.contorno("madeira", 0)
    n = ruido(H, W, 8, r, 2)
    for y in range(20, pe - 6):  # véu: cai dos lados, rasgado embaixo
        k = (y - 20) / (pe - 26)
        for x in range(26, W - 26):
            u = (x - cx) / 46
            corpo = abs(u) > 0.34 + 0.40 * k ** 0.6 and abs(u) < 0.96 and y > 18 + (abs(u) ** 2.2) * 26
            if corpo and y < pe - 14 - 26 * (math.sin(x * 0.55) * 0.5 + 0.5) and n[y, x] < 0.80:
                t.ponto(x, y, "teia", 3.4 + math.sin(x * 0.7 + y * 0.03) * 1.0 - u * 0.5)
    for i in range(9):  # flores murchas no alto
        a = math.pi * (1.12 + i * 0.095)
        x, y = cx + math.cos(a) * 48, 48 + math.sin(a) * 36
        _oval(t, x, y, 5, 4, "flor_rosa" if i % 2 else "flor_branca", r, 1.4, False)
    for x in (32, W - 30):
        _barba(t, x, 60, 34, r)
    grama_no_pe(t, 32, pe, 12, r)
    grama_no_pe(t, W - 30, pe, 12, r)
    return {"camadas": [t], "pe": pe - 2, "cx": cx, "tipo": "fixo", "ret": (118, 14), "baixo": True, "sombra": (62, 7), "brilho": ("#7fe8d8", 96, 0.30, 60)}


def carroca(semente=1):
    """Carroça tombada, já embrulhada em fios."""
    r = rng(semente)
    W, H = 170, 112
    t = Tela(W, H)
    pe = H - 12
    for i in range(6):  # tampo inclinado
        y = pe - 70 + i * 11
        for x in range(30, 136):
            t.ret(x, y - (x - 30) * 0.10 + 6, 1, 10, "madeira", 4.2 - i * 0.35 + (math.sin(x * 0.37 + i * 2) > 0.7) * 0.8 - (x % 34 < 2) * 2)
        t.linha(30, y + 15, 136, y + 4, "madeira", 1)
    t.linha(126, pe - 40, 164, pe - 12, "madeira", 3, 5)
    for cx, cy, q in ((44, pe - 20, 20), (112, pe - 66, 18)):  # rodas
        for a in np.linspace(0, 2 * math.pi, 140):
            t.ret(cx + math.cos(a) * q - 2, cy + math.sin(a) * q - 2, 5, 5, "madeira", 3 - math.sin(a + 0.8) * 1.4)
        for i in range(4):
            a = i * math.pi / 4 + 0.3
            t.linha(cx - math.cos(a) * q, cy - math.sin(a) * q, cx + math.cos(a) * q, cy + math.sin(a) * q, "madeira", 4, 2)
        _oval(t, cx, cy, 5, 5, "madeira", r, 5, False)
    t.contorno("madeira", 0)
    _pano_de_teia(t, (112, pe - 84), (154, pe - 20), (76, pe - 40), r, 8)
    _pano_de_teia(t, (22, pe - 6), (30, pe - 62), (80, pe - 30), r, 7)
    grama_no_pe(t, 60, pe, 30, r)
    return {"camadas": [t], "pe": pe - 2, "cx": 84, "tipo": "fixo", "ret": (124, 34), "baixo": True, "sombra": (72, 11)}


def pecas():
    c = {"m7_teia_mae": teia_mae(3), "m7_teia_media": teia_mae(8, 300, 190), "m7_funil": funil(5), "m7_fogo_frio": fogo_frio(), "m7_boneca": boneca(6), "m7_arco_noiva": arco_noiva(4), "m7_carroca": carroca(7)}
    for i, (sem, alt, larg, n) in enumerate(((21, 148, 24, 3), (25, 130, 20, 2), (28, 164, 28, 4))):
        c[f"m7_arvore_teia{i + 1}"] = arvore_teia(sem, alt, larg, n)
    c["m7_raiz1"], c["m7_raiz2"] = raiz(11), raiz(14, 126, 40)
    return c
