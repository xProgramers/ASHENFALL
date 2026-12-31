"""Peças da Gruta da Nascente: mina, vila goblin no escuro, cogumelos gigantes, cristais e o visco da Mãe Musgo."""
import math

import numpy as np

from props import _bloco, _tabua, pedra
from util import Tela, poliedro, rng, ruido


# ------------------------------------------------------------------ mina
def trilho(graus, comp=54):
    """Pedaço de trilho deitado no chão, no ângulo pedido. Emendados, fazem qualquer curva."""
    r = rng(400 + graus)
    L = 96
    t = Tela(L, L)
    a = math.radians(graus)
    ux, uy, c = math.cos(a), math.sin(a), L / 2
    vx, vy = -uy, ux
    for s in (-20, -5, 10, 25):  # dormentes
        if r.uniform() < 0.10:
            continue
        x, y, m = c + ux * s, c + uy * s, 19 + r.uniform(-1, 2)
        t.linha(x - vx * m, y - vy * m + 1, x + vx * m, y + vy * m + 1, "madeira", 0, 6)
        t.linha(x - vx * m, y - vy * m, x + vx * m, y + vy * m, "madeira", 2.6, 5)
        t.linha(x - vx * m, y - vy * m - 1, x + vx * m, y + vy * m - 1, "madeira", 4, 1)
    for d in (-12, 12):
        x, y, m = c + vx * d, c + vy * d, comp / 2
        t.linha(x - ux * m, y - uy * m + 2, x + ux * m, y + uy * m + 2, "rocha", 0, 3)
        t.linha(x - ux * m, y - uy * m, x + ux * m, y + uy * m, "ardosia", 3, 3)
        t.linha(x - ux * m, y - uy * m - 1, x + ux * m, y + uy * m - 1, "ardosia", 6, 1)
    return {"camadas": [t], "pe": c, "cx": c, "tipo": "plano", "sombra": None}


def vagonete(semente=1, carga=None, tombado=False):
    r = rng(semente)
    W, H = 112, 92
    t = Tela(W, H)
    cx, pe = 56, 80
    if tombado:
        for y in range(28, 74):
            k = (y - 28) / 46
            for x in range(int(18 + k * 6), int(74 - k * 2)):
                t.ponto(x, y, "ardosia", 3.6 - k * 1.8 + ((x + y) % 17 == 0) * 0.8)
        for y in range(-23, 24):  # boca virada para a direita
            for x in range(-9, 10):
                d = math.hypot(x / 9, y / 23)
                if d <= 1:
                    t.ponto(74 + x, 51 + y, "ardosia" if d > 0.8 else "rocha", 5 if d > 0.8 else 0.6)
        for x, y in ((24, 30), (56, 28)):
            for k in range(60):
                a = k / 60 * 6.283
                t.ret(x + math.cos(a) * 9, y - 4 + math.sin(a) * 9, 2, 2, "rocha", 4 - math.sin(a) * 1.5)
        for _ in range(16):
            x, y, q = 88 + r.normal(0, 8), pe - r.uniform(0, 14), int(r.integers(3, 7))
            t.ret(x, y - q, q, q, carga or "rocha", 3)
            t.ret(x, y - q, q - 1, 2, carga or "rocha", 5)
        ret = (76, 26)
    else:
        if carga:
            for _ in range(70):
                x = cx + r.normal(0, 17)
                h = max(0, 1 - ((x - cx) / 36) ** 2)
                if h <= 0:
                    continue
                y, q = 34 - r.uniform(0, 1) * h * 22, int(r.integers(5, 10))
                t.ret(x - q / 2, y, q, q, carga, 2.4)
                t.ret(x - q / 2, y, q - 1, q - 3, carga, 4)
                t.ret(x - q / 2, y, 3, 2, carga, 6)
        for y in range(32, 68):  # caçamba que afunila
            k = (y - 32) / 36
            m = 41 - k * 10
            for x in range(int(cx - m), int(cx + m) + 1):
                u = (x - cx) / m
                t.ponto(x, y, "ardosia", 3.9 - u * 1.3 - k * 1.0 - (y < 37) * -1.6 - (abs(abs(u) - 0.55) < 0.04) * 1.4)
        for x in range(cx - 36, cx + 37, 12):
            t.ret(x, 40, 2, 2, "ardosia", 6)
        for _ in range(26):  # ferrugem
            x, y = cx + r.uniform(-30, 30), r.uniform(42, 64)
            t.ret(x, y, r.integers(2, 6), 1, "telha", r.uniform(2, 4))
        for x in (cx - 20, cx + 20):
            for y in range(-10, 11):
                for q in range(-10, 11):
                    d = math.hypot(q, y)
                    if d < 10:
                        t.ponto(x + q, pe - 9 + y, "rocha", 1.4 if d > 8 else 4.6 - (q + y) * 0.12 - (d < 3) * 3)
        ret = (74, 24)
    t.contorno("rocha", 0)
    return {"camadas": [t], "pe": pe - 2, "cx": cx, "tipo": "fixo", "ret": ret, "sombra": (42, 9)}


def elevador(semente=5):
    """Torre do elevador: a roda parou, o cabo partiu, a gaiola ficou torta sobre o poço."""
    r = rng(semente)
    W, H = 260, 290
    t = Tela(W, H)
    cx, pe = 130, 270
    for y in range(-34, 35):  # boca do poço
        for x in range(-86, 87):
            d = math.hypot(x / 86, y / 34)
            if d <= 1:
                t.ponto(cx + x, pe - 44 + y, "rocha", 4.4 + (y > 0) if d > 0.88 else 0.3 + max(0, (0.88 - d) < 0.1) * 1.2)
    for lado in (-1, 1):  # pernas de trás
        t.linha(cx + lado * 58, pe - 74, cx + lado * 34, 62, "madeira", 2, 9)
    t.linha(cx - 54, pe - 100, cx + 40, 110, "madeira", 2, 5)
    t.linha(cx + 54, pe - 100, cx - 40, 110, "madeira", 2, 5)
    for y in (108, 160):
        _tabua(t, cx - 52, y, 104, 8, r, 2.8)
    t.linha(cx + 4, 48, cx - 2, 128, "bruma", 4, 2)  # cabo
    g = Tela(W, H)  # gaiola torta
    for i in range(72):
        for x in range(-30, 31):
            borda = abs(x) > 26 or i < 6 or i > 64 or (x + 30) % 14 < 2 or abs(i - 34) < 2
            if borda:
                X, Y = cx - 6 + x + i * 0.16, 130 + i + x * 0.22
                g.ponto(X, Y, "ardosia", 4.4 - x / 30 - (i > 64) * 1)
                g.ponto(X + 1, Y, "ardosia", 3)
    g.contorno("rocha", 0)
    t.colar(g, 0, 0)
    for lado in (-1, 1):
        t.linha(cx + lado * 98, pe - 6, cx + lado * 44, 58, "madeira", 2, 13)
        t.linha(cx + lado * 98 - 3, pe - 6, cx + lado * 44 - 3, 58, "madeira", 5, 5)
        _bloco(t, cx + lado * 98 - 16, pe - 12, 32, 14, r)
    _tabua(t, cx - 62, 52, 124, 13, r, 4.2)
    for q, tom in ((38, 2), (35, 5), (32, 3)):  # roda
        for k in range(300):
            a = k / 300 * 6.283
            t.ret(cx + math.cos(a) * q, 44 + math.sin(a) * q, 3, 3, "madeira", tom - math.sin(a) * 0.8)
    for k in range(4):
        a = k * math.pi / 4 + 0.2
        t.linha(cx - math.cos(a) * 33, 44 - math.sin(a) * 33, cx + math.cos(a) * 33, 44 + math.sin(a) * 33, "madeira", 4, 4)
    for y in range(-6, 7):
        for x in range(-6, 7):
            if math.hypot(x, y) < 6.5:
                t.ponto(cx + x, 44 + y, "ardosia", 5 - (x + y) * 0.2)
    t.contorno("rocha", 0)
    return {"camadas": [t], "pe": pe - 4, "cx": cx, "tipo": "casa", "ret": (212, 74), "sombra": (100, 20)}


def entulho(semente=1, larg=190, alt=104):
    """Teto que veio abaixo: lajes, poeira e escoras partidas."""
    r = rng(semente)
    W, H = larg + 40, alt + 44
    t = Tela(W, H)
    pe = H - 14
    itens = []
    for i in range(26):
        u, k = r.uniform(-1, 1), r.uniform(0, 1)
        itens.append((k * (1 - u * u) * (alt - 34), W / 2 + u * larg * 0.44 * (1 - k * 0.35), int(r.integers(26, 58)), i))
    vigas = [(W / 2 - larg * 0.34, pe - 8, W / 2 - 6, pe - alt + 4), (W / 2 + larg * 0.40, pe - 14, W / 2 + 26, pe - alt * 0.86), (W / 2 - larg * 0.1, pe - 20, W / 2 + larg * 0.32, pe - alt * 0.5)]
    for n, (h, x, q, i) in enumerate(sorted(itens, reverse=True)):
        p = pedra(semente * 50 + i, q, int(q * 0.72), 0, 1.0, "rocha")["camadas"][0]
        t.colar(p, x - p.w / 2, pe - h - p.h + 8)
        if n in (9, 14, 19):
            x0, y0, x1, y1 = vigas[(n - 9) // 5]
            t.linha(x0, y0 + 2, x1, y1 + 2, "madeira", 1, 10)
            t.linha(x0, y0, x1, y1, "madeira", 3, 8)
            t.linha(x0 - 2, y0 - 2, x1 - 2, y1 - 2, "madeira", 5, 2)
    t.contorno("rocha", 0)
    return {"camadas": [t], "pe": pe - 4, "cx": W / 2, "tipo": "fixo", "ret": (larg * 0.86, alt * 0.46), "sombra": (larg * 0.5, 16)}


def minerio(semente=1, rampa="rocha"):
    """Monte de carvão ou de cascalho com cristal, e uma pá cravada."""
    r = rng(semente)
    t = Tela(116, 78)
    for _ in range(330):
        u = np.clip(r.normal(0, 0.42), -1, 1)
        k = r.uniform(0, 1)
        x, y, q = 58 + u * 46, 66 - k * 42 * (1 - abs(u)), int(r.integers(4, 9))
        t.ret(x - q / 2, y - q / 2, q, q, rampa, 1.6 + k)
        t.ret(x - q / 2, y - q / 2, q - 1, max(1, q - 4), rampa, 3.6 + k * 1.4)
    t.linha(78, 12, 70, 44, "madeira", 4, 3)
    t.linha(74, 11, 83, 13, "madeira", 5, 3)
    t.contorno("rocha", 0)
    return {"camadas": [t], "pe": 66, "cx": 58, "tipo": "fixo", "ret": (80, 24), "baixo": True, "sombra": (46, 9)}


def ferramentas(semente=1):
    """Picaretas encostadas num cavalete, capacete e corda."""
    r = rng(semente)
    t = Tela(92, 78)
    pe = 68
    for x in (12, 74):
        _tabua(t, x, 34, 6, pe - 34, r, 3.4, True)
    _tabua(t, 8, 36, 76, 6, r, 4.2)
    for x, d in ((26, -5), (44, 3), (62, 6)):
        t.linha(x, pe - 2, x + d, 20, "madeira", 4, 3)
        for k in range(-13, 14):
            t.ret(x + d + k, 17 + (k / 13) ** 2 * 7, 2, 4 - abs(k) // 5, "pedra", 5 - k * 0.08)
    for y in range(-6, 2):
        l = 9 * math.sqrt(max(0, 1 - ((y - 1) / 8) ** 2))
        t.ret(40 - l, pe - 1 + y, l * 2, 1, "flor_amarela", 1 if y > -4 else 2)
    t.contorno("madeira", 0)
    return {"camadas": [t], "pe": pe - 2, "cx": 46, "tipo": "fixo", "ret": (68, 12), "baixo": True, "sombra": (38, 6)}


def tabuado(semente=1, larg=132, alt=84):
    """Piso de tábuas gastas, posto sobre a rocha."""
    r = rng(semente)
    t = Tela(larg, alt)
    for y in range(3, alt - 10, 11):
        x0, x1 = r.integers(0, 14), larg - r.integers(1, 14)
        if r.uniform() < 0.92:
            _tabua(t, x0, y, x1 - x0, 10, r, r.uniform(2.2, 3.6))
        for x in (x0 + 5, x1 - 7):
            t.ret(x, y + 4, 2, 2, "rocha", 1)
    t.contorno("madeira", 0)
    return {"camadas": [t], "pe": alt / 2, "cx": larg / 2, "tipo": "plano", "sombra": None}


# ------------------------------------------------------------------ pedra viva
def coluna(semente=1, alt=190, larg=54):
    """Coluna natural: o que pingou do teto encontrou o que subia do chão."""
    r = rng(semente)
    W, H = larg + 60, alt + 26
    t = Tela(W, H)
    cx, pe = W / 2, alt + 14
    n, fina = ruido(H, W, 16, r, 3), ruido(H, W, 5, r, 2)
    for y in range(10, pe + 1):
        k = (y - 10) / (pe - 10)
        cint = 0.42 + 0.58 * abs(k - 0.46) ** 1.3 * 2.1 + 0.05 * math.sin(y * 0.23) + (k > 0.93) * (k - 0.93) * 3
        m = larg / 2 * min(1.35, cint) * min(1, 0.3 + (k * 14) ** 0.5)
        c = cx + math.sin(y * 0.03 + semente) * 3
        for x in range(int(c - m), int(c + m) + 1):
            u = (x - c) / m
            if y > pe - 5 * u * u:
                continue
            sulco = math.sin(x * 0.75 + math.sin(y * 0.05 + semente) * 2.2)
            t.ponto(x, y, "rocha", 4.9 - (u + 0.35) * 2.2 + sulco * 0.7 + (n[y, x] - 0.5) * 2 + (fina[y, x] - 0.5) - (k < 0.12) * (0.12 - k) * 22 - (y % 23 < 2) * 0.7)
    t.contorno("rocha", 0)
    return {"camadas": [t], "pe": pe - 4, "cx": cx, "tipo": "casa", "ret": (larg * 1.05, 26), "sombra": (larg * 0.7, 12)}


def cristalao(semente, n=9, alt=128, larg=126):
    """Feixe de cristais mais alto que um homem."""
    r = rng(semente)
    W, H = larg + 40, alt + 34
    t = Tela(W, H)
    pe = H - 14
    for i in sorted(range(n), key=lambda k: -abs(k - (n - 1) / 2) * 0 + (k * 7) % n):
        u = (i - (n - 1) / 2) / ((n - 1) / 2)
        h, lg = alt * (1 - 0.52 * abs(u) ** 1.2) * r.uniform(0.78, 1), r.uniform(9, 14) * (1 - 0.25 * abs(u))
        x0, x1 = W / 2 + u * larg * 0.27, W / 2 + u * larg * 0.52
        base = pe - 8 * (1 - abs(u)) * r.uniform(0, 1)
        for y in range(int(h)):
            s = y / h
            cx, l = x0 + (x1 - x0) * s, lg * (1 if s < 0.78 else (1 - s) / 0.22)
            for x in range(int(cx - l), int(cx + l) + 1):
                f = (x - cx) / max(1, l)
                tom = (4.4 if f < -0.25 else 3.0 if f < 0.45 else 1.6) + s * 1.3 - (s < 0.08) * 1.4
                t.ponto(x, base - y, "cristal", 6 if abs(f + 0.25) < 0.08 else tom)
            if y % 3 == 0:
                t.ponto(cx + l + 1, base - y, "cristal", 0)
    for x in range(int(W / 2 - larg * 0.36), int(W / 2 + larg * 0.36), 13):
        p = pedra(semente * 9 + x, int(r.integers(20, 32)), 20, 0, 1.0, "rocha")["camadas"][0]
        t.colar(p, x - p.w / 2, pe - p.h + 7)
    t.contorno("cristal", 0)
    return {"camadas": [t], "pe": pe - 2, "cx": W / 2, "tipo": "casa", "ret": (larg * 0.74, 28), "sombra": (larg * 0.44, 12), "brilho": ("#6fd8ff", 170, 0.46, alt * 0.42)}


def lascas(semente=1):
    """Pontas miúdas de cristal que nascem do chão. Não barram."""
    r = rng(semente)
    t = Tela(80, 44)
    for _ in range(9):
        x, y, h = r.uniform(12, 68), r.uniform(22, 38), r.uniform(6, 16)
        for j in range(int(h)):
            l = 2.6 * (1 - j / h) + 0.5
            t.ret(x - l + j * 0.15, y - j, l, 1, "cristal", 5)
            t.ret(x + j * 0.15, y - j, l, 1, "cristal", 2.6)
    t.contorno("cristal", 0)
    return {"camadas": [t], "pe": 34, "cx": 40, "tipo": "plano", "sombra": None, "brilho": ("#6fd8ff", 54, 0.26, 4)}


def cogumelao(semente, larg=128, alt=150, rampa="fungo"):
    """Cogumelo do tamanho de uma árvore, com o chapéu aceso por baixo."""
    r = rng(semente)
    W, H = larg + 30, alt + 40
    cx, pe = W / 2, alt + 26
    pec, cha = Tela(W, H), Tela(W, H)
    topo = 14 + larg * 0.36
    curva = r.uniform(-9, 9)
    for y in range(int(topo), int(pe) + 1):
        k = (y - topo) / (pe - topo)
        m = larg * (0.066 + 0.05 * k ** 2 + 0.05 * max(0, k - 0.85) * 6)
        c = cx + math.sin(k * 2.6) * curva
        for x in range(int(c - m), int(c + m) + 1):
            u = (x - c) / m
            if y > pe - 5 * u * u:
                continue
            pec.ponto(x, y, "bruma", 4.7 - (u + 0.3) * 1.8 + (math.sin(x * 1.6 + math.sin(y * 0.08) * 2) > 0.6) * 0.7 - (k < 0.3) * (0.3 - k) * 5)
    for j in range(7):  # saia
        l = larg * 0.13 + j * 1.2
        pec.ret(cx - l, topo + (pe - topo) * 0.34 + j, l * 2, 1, "bruma", 5 - j * 0.4)
    pec.contorno("bruma", 0)
    meio, rx, ry = 12 + larg * 0.36, larg / 2, larg * 0.36
    n = ruido(H, W, 13, r, 2)
    for y in range(int(meio - ry), int(meio + larg * 0.13)):
        v = (y - meio) / ry
        l = rx * math.sqrt(max(0, 1 - v * v)) if v < 0 else rx * math.sqrt(max(0, 1 - (v * ry / (larg * 0.13)) ** 2))
        for x in range(int(cx - l), int(cx + l) + 1):
            u = (x - cx) / rx
            aba = meio + larg * 0.035 * (1 - u * u)
            if y < aba:
                cha.ponto(x, y, rampa, 3.5 - u * 1.4 - v * 1.7 + (n[y, x] - 0.5) * 1.4)
            else:  # lâminas acesas
                cha.ponto(x, y, "fungo", 5.4 - (abs(x - cx) % 5 < 2) * 1.8 - (y - aba) / 9)
    for _ in range(int(larg / 6)):  # pintas
        a, d, q = r.uniform(3.2, 6.2), r.uniform(0.1, 0.85), r.uniform(2.5, larg / 17)
        x, y = cx + math.cos(a) * d * rx, meio + math.sin(a) * d * ry
        for j in range(int(-q * 0.7), int(q * 0.7) + 1):
            m = q * math.sqrt(max(0, 1 - (j / (q * 0.7 + 0.1)) ** 2))
            cha.ret(x - m, y + j, m * 2, 1, "fungo", 6 if j < 0 else 5)
    cha.contorno("rocha", 0)
    return {"camadas": [pec, cha], "pe": pe - 3, "cx": cx, "tipo": "arvore", "colisao": larg * 0.13, "sombra": (larg * 0.42, larg * 0.16), "brilho": ("#7dffb0", larg * 1.15, 0.40, (pe - meio) * 0.72)}


def mancha(semente, rampa="musgo", larg=136, alt=84, tom=2.6, brilha=False):
    """Tapete rasteiro de musgo ou de visco."""
    r = rng(semente)
    t = Tela(larg, alt)
    n, fina = ruido(alt, larg, 17, r, 3), ruido(alt, larg, 4, r, 2)
    yy, xx = np.mgrid[0:alt, 0:larg]
    m = np.hypot((xx - larg / 2) / (larg * 0.42), (yy - alt / 2) / (alt * 0.42)) + (n - 0.5) * 1.6 < 0.86
    m &= fina > 0.26
    t.campo(0, 0, m, rampa, tom + (n - 0.5) * 2 + (fina - 0.5) * 3)
    t.campo(0, 0, m & ~np.roll(m, -1, 0), rampa, tom - 1.8)
    t.campo(0, 0, m & ~np.roll(m, 1, 0), rampa, tom + 1.4)
    p = {"camadas": [t], "pe": alt / 2, "cx": larg / 2, "tipo": "plano", "sombra": None}
    if brilha:
        p["brilho"] = ("#9dff7a", 74, 0.24, 2)
    return p


def visco(semente, n=5):
    """Bolhas de visco com um caroço claro dentro: ninhada da Mãe Musgo."""
    r = rng(semente)
    t = Tela(96, 72)
    pe = 60
    for x, y, q in sorted(((48 + r.uniform(-28, 28), pe - r.uniform(2, 12), r.uniform(9, 19)) for _ in range(n)), key=lambda p: p[1]):
        for j in range(int(-q * 1.5), 4):
            m = q * math.sqrt(max(0, 1 - ((j + q * 0.55) / (q * 0.98)) ** 2))
            for i in range(int(-m), int(m) + 1):
                d = math.hypot(i / q, (j + q * 0.5) / q)
                t.ponto(x + i, y + j, "veneno", 2.2 + (d > 0.8) * -0.9 + (math.hypot(i + q * 0.35, j + q * 0.95) < q * 0.3) * 2.6 + (d < 0.34) * 1.3)
    t.contorno("rocha", 0)
    return {"camadas": [t], "pe": pe - 1, "cx": 48, "tipo": "fixo", "ret": (58, 20), "baixo": True, "sombra": (36, 8), "brilho": ("#a8ff6a", 82, 0.32, 14)}


def cascata(quadros=8, larg=120, alt=118):
    """Água que cai da parede no lago."""
    saida = []
    for q in range(quadros):
        r = rng(77)
        t = Tela(larg + 20, alt + 24)
        cx = larg / 2 + 10
        n = ruido(alt + 24, larg + 20, 9, r, 2)
        for y in range(4, alt):
            m = larg * (0.30 + 0.10 * (y / alt)) + math.sin(y * 0.2) * 2
            for x in range(int(cx - m), int(cx + m) + 1):
                veio = math.sin(x * 0.55 + n[min(y, alt), x] * 6) + math.sin((y * 1.0 - q * alt / quadros * 1.0) * 2 * math.pi / (alt / 4) + x * 1.9) * 0.9
                borda = min(x - cx + m, cx + m - x)
                if borda < 4 and veio < 0:
                    continue
                t.ponto(x, y, "agua", 4.4 + veio * 1.25 - (borda < 5) * 0.8 + (y < 10) * 0.6)
        for k in range(150):  # espuma
            a = r.uniform(0, 1)
            x, y = cx + r.normal(0, larg * 0.24), alt + 2 + r.uniform(-9, 11) + 2 * math.sin(q / quadros * 6.283 + k)
            t.ret(x, y, int(r.integers(2, 7)), 2, "agua", 6 + (a > 0.5))
        saida.append(t)
    return {"quadros": saida, "pe": alt, "cx": larg / 2 + 10, "tipo": "fogo", "sombra": None, "brilho": ("#8fe0ff", 130, 0.30, 24)}


# ------------------------------------------------------------------ goblins e lobos
def choca(semente, larg=136, alt=96, rampa="couro"):
    """Choça goblin: couros e tábuas roubadas sobre costelas, com um cogumelo aceso na porta."""
    r = rng(semente)
    W, H = larg + 44, alt + 54
    t = Tela(W, H)
    cx, pe = W / 2, H - 16
    n = ruido(H, W, 18, r, 3)
    for y in range(int(pe - alt), int(pe) + 1):
        k = (y - pe + alt) / alt
        m = larg / 2 * math.sin(min(1, 0.12 + k * 0.95) * math.pi / 2) ** 0.7
        for x in range(int(cx - m), int(cx + m) + 1):
            u = (x - cx) / m
            if y > pe - 5 * u * u:
                continue
            t.ponto(x, y, rampa, 4.3 - (u + 0.3) * 1.9 + (n[y, x] - 0.5) * 2.6 - k * 0.5 - (abs(math.sin(u * 5.2 + 0.5)) < 0.08) * 1.7)
    for _ in range(7):  # remendos de tábua e pano
        x, y = cx + r.uniform(-0.62, 0.40) * larg / 2, pe - r.uniform(0.35, 0.8) * alt
        if r.uniform() < 0.5:
            _tabua(t, x, y, r.integers(16, 30), 7, r, 3.8)
        else:
            t.ret(x, y, 14, 11, "pano", r.uniform(1.5, 3.4))
            t.ret(x, y, 14, 1, "pano", 4)
    for s in (-1, 1):  # presas cruzadas no alto
        for j in range(34):
            t.ret(cx + s * (4 + j * 0.62 - (j / 34) ** 2 * 6), pe - alt + 8 - j, max(1, 5 - j * 0.13), 2, "bruma", 5.4 if s < 0 else 3.8)
    for y in range(int(pe - 46), int(pe) + 1):  # entrada
        m = 19 * math.sqrt(max(0, 1 - ((pe - 14 - y) / 33) ** 2)) if y < pe - 14 else 19
        t.ret(cx - m - 4, y, m * 2 + 8, 1, "bruma", 4)
        t.ret(cx - m, y, m * 2, 1, "rocha", 0.5)
    for s in (-1, 1):
        t.ret(cx + s * 11 - 1, pe - 26, 3, 3, "fogo", 3)
    x = cx + larg * 0.40
    t.ret(x - 2, pe - 13, 5, 13, "bruma", 5)
    for j in range(9):
        m = 11 * math.sqrt(1 - (1 - (j + 1) / 9) ** 2)
        t.ret(x - m, pe - 23 + j, m * 2, 1, "fungo", 5 - j * 0.3)
    t.contorno("rocha", 0)
    return {"camadas": [t], "pe": pe - 3, "cx": cx, "tipo": "casa", "ret": (larg - 6, 50), "sombra": (larg * 0.54, 15), "brilho": ("#ffb060", 96, 0.36, 18)}


def ossada(semente=1):
    """Costelas de um bicho muito maior que os lobos que dormem nele."""
    t = Tela(196, 104)
    pe = 90
    for x in range(20, 176):
        t.ret(x, pe - 12 + math.sin(x * 0.05) * 4 - (x % 11 < 5) * 2, 1, 8, "bruma", 5 - (x % 11 > 8) * 2.4)
    for i in range(7):
        x0, h = 50 + i * 17, 64 - abs(i - 2.5) * 8
        for j in range(int(h)):
            k = j / h
            x = x0 + math.sin(k * 2.7) * 20
            t.ret(x, pe - 10 - j, max(2, 6 - k * 4), 2, "bruma", 5.6 - k * 1.2)
            t.ret(x + max(2, 6 - k * 4) - 1, pe - 10 - j, 1, 2, "bruma", 2.4)
    yy, xx = np.mgrid[0:44, 0:50]  # crânio
    m = ((xx - 28) / 20) ** 2 + ((yy - 18) / 16) ** 2 < 1
    m |= (xx < 28) & (abs(yy - 26 - xx * 0.05) < 8)
    t.campo(0, pe - 40, m, "bruma", 5.4 - (yy - 8) / 26 * 1.8)
    for x, y, q in ((26, 14, 6), (8, 24, 3)):
        for j in range(-q, q + 1):
            t.ret(x - math.sqrt(q * q - j * j), pe - 40 + y + j, 2 * math.sqrt(q * q - j * j), 1, "rocha", 0)
    for x in range(4, 26, 5):
        t.ret(x, pe - 8, 3, 6, "bruma", 6)
    t.contorno("rocha", 0)
    return {"camadas": [t], "pe": pe - 2, "cx": 98, "tipo": "fixo", "ret": (150, 24), "sombra": (84, 10)}


def pilar(semente=1):
    """Lanterna de mineiro pendurada num mourão."""
    r = rng(semente)
    t = Tela(50, 96)
    _tabua(t, 12, 14, 8, 70, r, 3.4, True)
    t.linha(13, 18, 36, 14, "madeira", 4, 4)
    t.linha(35, 15, 35, 24, "ardosia", 4, 1)
    t.ret(29, 24, 13, 18, "ardosia", 2)
    t.ret(31, 27, 9, 12, "fogo", 3)
    t.ret(33, 29, 5, 7, "fogo", 5)
    t.ret(30, 22, 11, 3, "ardosia", 5)
    t.contorno("rocha", 0)
    return {"camadas": [t], "pe": 82, "cx": 16, "tipo": "fixo", "colisao": 6, "baixo": True, "sombra": (10, 4), "brilho": ("#ffc070", 118, 0.50, 52)}


def geodo(semente=8):
    """Pedra partida ao meio, oca, forrada de cristal."""
    r = rng(semente)
    larg, alt = 210, 150
    m, luz, _, _ = poliedro(larg, alt, r, planos=30)
    t = Tela(larg + 20, alt + 22)
    n = ruido(alt, larg, 9, r, 2)
    t.campo(10, 8, m, "rocha", 3.0 + luz * 3.4 + (n - 0.5) * 1.5)
    yy, xx = np.mgrid[0:alt, 0:larg]
    d = np.hypot((xx - larg * 0.5) / (larg * 0.36), (yy - alt * 0.52) / (alt * 0.36)) + (n - 0.5) * 0.35
    a = np.arctan2(yy - alt * 0.52, xx - larg * 0.5)
    dentes = np.abs(((a * 7 / math.pi + d * 0.8) % 1) - 0.5)
    t.campo(10, 8, m & (d < 1.10), "pedra", 5.4 - (d - 0.9) * 6)
    t.campo(10, 8, m & (d < 1.0), "cristal", 5.6 - (1 - d) * 4.6 + (dentes - 0.25) * 4.5)
    t.campo(10, 8, m & (d < 0.42), "cristal", 0.6 + (dentes - 0.25) * 2)
    t.contorno("rocha", 0)
    pe = alt + 2
    return {"camadas": [t], "pe": pe - 4, "cx": larg / 2 + 10, "tipo": "casa", "ret": (174, 58), "sombra": (96, 20), "brilho": ("#7fe4ff", 230, 0.5, 70)}


def claridade():
    """Mancha de luz do dia no chão da boca da gruta."""
    t = Tela(150, 60)
    r = rng(3)
    for _ in range(60):
        a, d = r.uniform(0, 6.283), math.sqrt(r.uniform(0, 1))
        t.ret(75 + math.cos(a) * d * 66, 32 + math.sin(a) * d * 24, r.integers(2, 6), 1, "bruma", 5)
    return {"camadas": [t], "pe": 30, "cx": 75, "tipo": "plano", "sombra": None, "brilho": ("#fff2cc", 210, 0.55, 0)}


def pecas():
    c = {f"m3_trilho{i}": trilho(i * 15) for i in range(12)}
    c |= {"m3_vagonete1": vagonete(1), "m3_vagonete2": vagonete(2, "rocha"), "m3_vagonete3": vagonete(3, "cristal"), "m3_vagonete4": vagonete(4, None, True), "m3_vagonete5": vagonete(5, "cristal", True),
          "m3_elevador": elevador(), "m3_entulho1": entulho(1), "m3_entulho2": entulho(2, 140, 84), "m3_carvao": minerio(1), "m3_minerio": minerio(2, "cristal"), "m3_ferramentas": ferramentas(),
          "m3_coluna1": coluna(1), "m3_coluna2": coluna(2, 150, 44), "m3_coluna3": coluna(3, 220, 66), "m3_cristalao1": cristalao(3), "m3_cristalao2": cristalao(5, 7, 100, 100), "m3_geodo": geodo(),
          "m3_cogumelao1": cogumelao(1), "m3_cogumelao2": cogumelao(2, 98, 118), "m3_cogumelao3": cogumelao(3, 156, 178), "m3_cogumelao4": cogumelao(4, 108, 104, "runa"),
          "m3_choca1": choca(1), "m3_choca2": choca(2, 112, 82, "pano"), "m3_choca3": choca(3, 170, 120), "m3_ossada": ossada(), "m3_pilar": pilar(), "m3_cascata": cascata(), "m3_claridade": claridade()}
    for i in range(2):
        c[f"m3_tabuado{i + 1}"], c[f"m3_lascas{i + 1}"], c[f"m3_visco{i + 1}"] = tabuado(10 + i), lascas(20 + i), visco(30 + i, 6 - i * 2)
        c[f"m3_musgo{i + 1}"], c[f"m3_limo{i + 1}"] = mancha(40 + i), mancha(50 + i, "veneno", 120, 76, 1.8, True)
        c[f"m3_esporo{i + 1}"] = mancha(60 + i, "fungo", 128, 80, 1.6)
    return c
