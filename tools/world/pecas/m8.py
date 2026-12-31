"""Peças só da Cripta do Segundo Santuário: nichos nas paredes, montes de ossos, berços de pedra e a oficina do coveiro."""
import math

import numpy as np

from props import _bloco, _tabua
from props3 import _oval
from util import Tela, rng, ruido


def _cranio(t, x, y, r, q=5):
    """Crânio visto de frente; `q` é a meia largura."""
    for j in range(-q, q + 1):
        l = q * math.sqrt(max(0, 1 - (j / (q + 0.5)) ** 2)) if j < q * 0.4 else q * 0.62
        for k in range(int(-l), int(l) + 1):
            t.ponto(x + k, y + j, "reboco", 5.4 - k * 0.32 - j * 0.26)
    v = max(1, q // 3)
    t.ret(x - q * 0.62, y - 1, v + 1, v + 1, "rocha", 0)
    t.ret(x + q * 0.28, y - 1, v + 1, v + 1, "rocha", 0)
    t.ponto(x, y + v + 1, "rocha", 1)


def _femur(t, x, y, comp, r):
    t.ret(x, y, comp, 2, "reboco", 4.4 + r.uniform(-0.8, 0.8))
    t.ret(x, y + 2, comp, 1, "reboco", 2)
    for k in (x - 1, x + comp - 1):
        t.ret(k, y - 1, 2, 2, "reboco", 5)
        t.ret(k, y + 2, 2, 1, "reboco", 3)


def nichos(semente=1, n=3, larg=126):
    """Covas abertas na face da parede, com quem ficou nelas. Encosta no pé da parede de cima de uma sala."""
    r = rng(semente)
    H = 52
    t = Tela(larg, H + 2)
    passo = larg / n
    for i in range(n):
        for j in range(2):
            x0, y0, w, h = int(i * passo + 4), 5 + j * 23, int(passo - 8), 18
            t.ret(x0 - 2, y0 - 2, w + 4, h + 4, "pedra", 4.4)
            t.ret(x0 - 2, y0 + h, w + 4, 2, "pedra", 5.6)
            t.ret(x0, y0, w, h, "rocha", 0)
            t.ret(x0, y0, w, 3, "rocha", 1)
            q = r.uniform()
            if q < 0.42:
                _cranio(t, x0 + w / 2 + r.uniform(-4, 4), y0 + h - 6, r, 5)
                _femur(t, x0 + 3, y0 + h - 3, int(w * 0.4), r)
            elif q < 0.72:
                for k in range(3):
                    _femur(t, x0 + 4 + r.integers(0, 4), y0 + h - 4 - k * 4, int(w * 0.62), r)
            elif q < 0.86:
                t.ret(x0 + w / 2 - 2, y0 + h - 9, 4, 9, "reboco", 5)
                t.ret(x0 + w / 2 - 1, y0 + h - 14, 2, 5, "runa", 3)
    return {"camadas": [t], "pe": H, "cx": larg / 2, "tipo": "fixo", "sombra": None}


def relevo(semente=1):
    """Baixo-relevo do Santuário: o olho aberto, com a pupila acesa."""
    r = rng(semente)
    W, H = 118, 52
    t = Tela(W, H + 2)
    n = ruido(H + 2, W, 5, r, 2)
    for y in range(2, H):
        for x in range(2, W - 2):
            t.ponto(x, y, "pedra", 3.6 + (n[y, x] - 0.5) * 1.6)
    t.ret(2, 2, W - 4, 3, "pedra", 6)
    t.ret(2, H - 4, W - 4, 3, "pedra", 1.6)
    for a in np.linspace(0, 2 * math.pi, 400):
        c = math.sin(a)
        t.ret(W / 2 + math.cos(a) * 44, 27 + c * abs(c) ** 0.3 * 16 * (1 - 0.35 * abs(math.cos(a))), 2, 2, "pedra", 6 if c < 0 else 1)
    for a in np.linspace(0, 2 * math.pi, 120):
        t.ret(W / 2 + math.cos(a) * 11, 27 + math.sin(a) * 11, 2, 2, "runa", 2)
    _oval(t, W / 2 + 1, 27, 5, 7, "runa", r, 3.4, False)
    for k in range(7):
        x = 16 + k * 14
        t.linha(x, 45, x + 4, 39, "runa", 1 + k % 2)
    return {"camadas": [t], "pe": H, "cx": W / 2, "tipo": "fixo", "sombra": None, "brilho": ("#6fe0c8", 78, 0.32, 24)}


def ossario(semente=1, larg=132, filas=6):
    """Muro de ossos empilhados: fêmures em camadas e uma fiada de crânios."""
    r = rng(semente)
    W, H = larg + 16, filas * 9 + 38
    t = Tela(W, H)
    pe = H - 9
    t.ret(10, pe - filas * 9, larg - 4, filas * 9, "reboco", 0)
    for f in range(filas):
        y = pe - 6 - f * 9
        if f in (2, 5):
            for x in range(15, larg + 4, 12):
                if r.uniform() < 0.94:
                    _cranio(t, x + (f % 2) * 3, y, r, 5)
        else:
            for x in range(9, larg + 2, 9):  # pontas de fêmur viradas para fora
                for d in (0, 4):
                    u = x + d + (f % 2) * 4
                    _oval(t, u, y + 2 - d, 3.4, 3, "reboco", r, 4.2, False)
                    t.ponto(u, y + 2 - d, "reboco", 1)
    for x in range(12, larg, 13):  # o alto, desarrumado
        y = pe - filas * 9 - r.uniform(2, 9)
        if r.uniform() < 0.45:
            _cranio(t, x + 4, y, r, 5)
        else:
            _femur(t, x, y + 5, int(r.integers(12, 20)), r)
    t.contorno("rocha", 0)
    return {"camadas": [t], "pe": pe, "cx": W / 2, "tipo": "fixo", "ret": (larg, 24), "baixo": True, "sombra": (larg * 0.52, 10)}


def coluna(semente=1, alt=150):
    """Coluna da nave: fuste grosso com um anel de crânios de pedra."""
    r = rng(semente)
    W, H = 70, alt + 22
    t = Tela(W, H)
    pe, cx, n = H - 10, W / 2, ruido(H, W, 6, r, 2)
    _bloco(t, cx - 27, pe - 18, 54, 18, r, tom=3.6, topo=5)
    for y in range(20, pe - 18):
        l = 19 + 3 * (y > pe - 26) + 4 * max(0, 1 - (y - 20) / 12)
        for x in range(int(cx - l), int(cx + l) + 1):
            u = (x - cx) / l
            t.ponto(x, y, "pedra", 4.6 - u * 1.9 - (math.sin(u * 13) > 0.72) * 1.3 + (n[y, x] - 0.5) * 1.8 - (y % 38 < 2) * 1.4)
    meio = int(alt * 0.52)
    t.ret(cx - 23, meio - 9, 47, 20, "pedra", 2)
    t.ret(cx - 24, meio - 11, 49, 3, "pedra", 5.6)
    t.ret(cx - 24, meio + 10, 49, 3, "pedra", 4)
    for k in (-15, -1, 13):
        _cranio(t, cx + k, meio, r, 6)
    _bloco(t, cx - 28, 8, 56, 14, r, tom=4.2, topo=6)
    for _ in range(26):
        x, y = int(r.integers(10, W - 10)), int(r.integers(pe - 50, pe))
        if t.a[y, x]:
            t.ret(x, y, 2, 1, "musgo", r.integers(1, 4))
    t.contorno("pedra", 0)
    return {"camadas": [t], "pe": pe - 5, "cx": cx, "tipo": "fixo", "colisao": 24, "sombra": (34, 11)}


def berco(semente=1, aceso=False):
    """Berço de pedra. Nenhum está vazio."""
    r = rng(semente)
    W, H = 66, 58
    t = Tela(W, H)
    pe, n = H - 9, ruido(H, W, 5, r, 2)
    for y in range(16, pe):
        k = (y - 16) / (pe - 16)
        l = 25 - 5 * k
        for x in range(int(33 - l), int(33 + l) + 1):
            t.ponto(x, y, "pedra", 4.2 - (x - 33) / 22 - k * 1.4 + (n[y, x] - 0.5) * 1.6)
    for y in range(9, 25):  # boca, com as mantas
        for x in range(8, 59):
            d = ((x - 33) / 25) ** 2 + ((y - 17) / 8) ** 2
            if d < 1:
                t.ponto(x, y, "pedra" if d > 0.70 else "teia", 6 - (y > 19) if d > 0.70 else 2.4 - (x - 33) / 30 + math.sin(x * 0.5 + y) * 0.7)
    _oval(t, 24, 16, 5, 4.6, "teia", r, 3.6, False)
    t.linha(33, 33, 33, 42, "runa", 2 + aceso, 2)
    t.linha(29, 36, 37, 36, "runa", 2 + aceso, 2)
    for x in (12, 48):
        t.linha(x, pe, x + 7, pe - 3, "pedra", 3, 5)
    if aceso:
        t.ret(50, 4, 4, 11, "reboco", 5)
        t.ret(51, -1 + 1, 2, 5, "runa", 4)
    t.contorno("pedra", 0)
    p = {"camadas": [t], "pe": pe - 2, "cx": 33, "tipo": "fixo", "ret": (42, 20), "baixo": True, "sombra": (27, 7)}
    return {**p, "brilho": ("#7fe8c8", 62, 0.30, 30)} if aceso else p


def escada(larg=196, n=9, passo=19):
    """Degraus que descem para dentro da cripta: cada vez mais escuros."""
    r = rng(12)
    H = n * passo + 6
    t = Tela(larg, H)
    m = ruido(H, larg, 7, r, 2)
    for i in range(n):  # 0 = o mais fundo, no alto da peça
        y0, claro = i * passo, 2.0 + i * 0.36
        gasto = r.uniform(-1, 1, larg // 34 + 6)
        for y in range(y0, y0 + passo):
            for x in range(larg):
                espelho = y - y0 >= passo - 6
                tom = (claro - 1.5 if espelho else claro + 0.5) + (m[y, x] - 0.5) * 1.8 + gasto[(x + i * 11) // 34] * 0.35
                if y == y0 + passo - 7:
                    tom = claro + 1.6
                if (x + i * 11) % 34 == 0:
                    tom -= 1.2
                t.ponto(x, y, "pedra", tom)
    return {"camadas": [t], "pe": H / 2, "cx": larg / 2, "tipo": "plano", "sombra": None}


def tapete(semente=1, larg=104, alt=200):
    """Passadeira de luto, roída nas beiras."""
    r = rng(semente)
    t = Tela(larg, alt)
    n = ruido(alt, larg, 14, r, 3)
    for y in range(alt):
        for x in range(larg):
            b = min(x, larg - 1 - x)
            if b < 3 + n[y, x] * 7 - 4 or n[y, x] > 0.79:
                continue
            tom = 1.5 + (n[y, x] - 0.5) * 1.6 + ((x + y) % 4 == 0) * 0.4
            if 9 < b < 13:
                tom = 4
            elif abs(abs(x - larg / 2) + abs((y % 50) - 25) - 15) < 1.4:
                tom = 3.2
            t.ponto(x, y, "pano", tom)
    return {"camadas": [t], "pe": alt / 2, "cx": larg / 2, "tipo": "plano", "sombra": None}


def estante(semente=1, larg=116):
    """Estante do arquivo: os nomes dos mortos, gravados em osso e pendurados."""
    r = rng(semente)
    W, H = larg + 10, 104
    t = Tela(W, H)
    pe = H - 9
    t.ret(5, 10, larg, pe - 10, "madeira", 0)
    for f in range(3):
        y = 16 + f * 25
        x = 10
        while x < larg - 2:
            q = r.uniform()
            if q < 0.6:
                h = int(r.integers(10, 18))
                t.ret(x, y + 19 - h, 5, h, "reboco", 3 + r.uniform(0, 2))
                t.ret(x + 1, y + 21 - h + 2, 3, 1, "rocha", 1)
                t.ret(x + 1, y + 21 - h + 5, 3, 1, "rocha", 1)
                x += 7
            elif q < 0.78:
                w = int(r.integers(6, 10))
                t.ret(x, y + 5, w, 14, ("pano", "couro", "musgo")[int(r.integers(3))], 2.6)
                t.ret(x, y + 5, 1, 14, "couro", 5)
                x += w + 1
            else:
                x += int(r.integers(6, 13))
    for f in range(4):
        t.ret(4, 10 + f * 25, larg + 2, 5, "madeira", 4.4)
        t.ret(4, 14 + f * 25, larg + 2, 1, "madeira", 1)
    for x in (4, larg - 1):
        _tabua(t, x, 6, 7, pe - 6, r, 3.4, True)
    t.contorno("madeira", 0)
    return {"camadas": [t], "pe": pe - 2, "cx": W / 2, "tipo": "fixo", "ret": (larg, 18), "sombra": (larg * 0.5, 8)}


def _forma_caixao(t, x0, y0, comp, meia, rampa, tom, r, vert=True):
    for k in range(comp):
        s = k / comp
        l = meia * (0.62 + 0.38 * min(1, s / 0.28)) if s < 0.28 else meia * (1 - 0.42 * (s - 0.28) / 0.72)
        for j in range(int(-l), int(l) + 1):
            x, y = (x0 + j, y0 + k) if vert else (x0 + k, y0 + j)
            beira = abs(j) > l - 3 or k < 3 or k > comp - 4
            t.ponto(x, y, rampa, tom + (1.3 if beira else 0) - j / meia * 0.7 - (abs(j) % 9 == 4) * 0.9 + r.uniform(-0.3, 0.3))


def caixao(semente=1, em_pe=True):
    r = rng(semente)
    if em_pe:  # encostado, com a tampa
        t = Tela(60, 112)
        _forma_caixao(t, 30, 8, 92, 20, "madeira", 3, r)
        t.linha(30, 24, 30, 56, "pedra", 5, 4)
        t.linha(20, 34, 40, 34, "pedra", 5, 4)
        t.contorno("madeira", 0)
        return {"camadas": [t], "pe": 99, "cx": 30, "tipo": "fixo", "ret": (30, 14), "baixo": True, "sombra": (19, 6)}
    t = Tela(116, 58)
    _forma_caixao(t, 8, 28, 98, 19, "madeira", 2, r, False)
    for x in range(8, 106):  # lado
        t.ret(x, 43 - 6 * (x > 78) * (x - 78) / 28, 1, 8, "madeira", 1.6)
    _forma_caixao(t, 13, 27, 88, 13, "rocha", 0, r, False)
    _cranio(t, 28, 26, r, 6)
    for k in range(4):
        _femur(t, 42 + k * 12, 22 + k % 2 * 5, 10, r)
    t.contorno("madeira", 0)
    return {"camadas": [t], "pe": 48, "cx": 57, "tipo": "fixo", "ret": (92, 22), "baixo": True, "sombra": (48, 8)}


def cova(semente=1):
    """Cova aberta, com a terra ao lado e a pá fincada."""
    r = rng(semente)
    W, H = 134, 96
    t = Tela(W, H)
    n = ruido(H, W, 7, r, 3)
    for y in range(14, 58):  # monte
        for x in range(76, 130):
            d = ((x - 103) / 26) ** 2 + ((y - 40) / 18) ** 2
            if d < 0.8 + n[y, x] * 0.4:
                t.ponto(x, y, "terra", 4.6 - (x - 103) / 17 - (y - 40) / 15 + (n[y, x] - 0.5) * 3)
    for y in range(12, 86):
        for x in range(6, 74):
            d = max(abs(x - 40) / 33, abs(y - 49) / 36) + (n[y, x] - 0.5) * 0.12
            if d < 0.80:
                t.ponto(x, y, "terra", 1.6 if y < 32 else 0)
            elif d < 1:
                t.ponto(x, y, "terra", 3.6 + (n[y, x] - 0.5) * 2.4)
    _femur(t, 30, 60, 16, r)
    _cranio(t, 48, 52, r, 5)
    t.linha(100, 4, 106, 40, "madeira", 5, 3)
    t.ret(96, 2, 10, 3, "madeira", 4)
    t.contorno("terra", 0)
    return {"camadas": [t], "pe": 84, "cx": 66, "tipo": "fixo", "ret": (108, 56), "baixo": True, "sombra": None}


def bancada(semente=1):
    """Bancada do coveiro: serra, martelo, tábuas de caixão e a lanterna dele."""
    r = rng(semente)
    W, H = 150, 92
    t = Tela(W, H)
    pe = H - 10
    for x in (12, 128):
        _tabua(t, x, 40, 9, pe - 40, r, 2.8, True)
    _tabua(t, 20, 64, 110, 6, r, 2.6)
    for i in range(3):
        _tabua(t, 6, 28 + i * 6, 138, 6, r, 4.6 - i * 0.5)
    t.linha(22, 22, 58, 32, "pedra", 6, 5)  # serra
    for k in range(8):
        t.ponto(24 + k * 4, 27 + k, "pedra", 2)
    t.ret(16, 18, 9, 9, "madeira", 5)
    t.linha(74, 34, 90, 26, "madeira", 5, 3)  # martelo
    t.ret(87, 20, 7, 11, "pedra", 4)
    _cranio(t, 106, 25, r, 6)
    t.ret(120, 12, 13, 18, "rocha", 3)
    t.ret(122, 15, 9, 12, "runa", 3)
    t.ret(124, 17, 4, 7, "runa", 4)
    t.linha(121, 12, 132, 12, "rocha", 5)
    t.contorno("madeira", 0)
    return {"camadas": [t], "pe": pe - 2, "cx": W / 2, "tipo": "fixo", "ret": (128, 22), "baixo": True, "sombra": (70, 9), "brilho": ("#7fe8c0", 90, 0.42, 58)}


def santuario(semente=1):
    """O coração do Segundo Santuário: anel de pedra partido, com a Ruptura acesa dentro."""
    r = rng(semente)
    W, H = 220, 214
    t = Tela(W, H)
    pe, cx, cy = H - 14, W / 2, 96
    n = ruido(H, W, 7, r, 2)
    for i in range(3):  # degraus da base
        _bloco(t, 18 + i * 16, pe - 16 - i * 13, W - 36 - i * 32, 16, r, tom=3.4 + i * 0.4, topo=5.4)
    for y in range(6, 170):
        for x in range(12, W - 12):
            d = math.hypot((x - cx), (y - cy) * 0.98)
            a = math.degrees(math.atan2(y - cy, x - cx))
            if 58 < d < 84 and y < pe - 36:
                if -74 < a < -46 and d > 58 + (a + 74) * 0.5:  # pedaço que caiu
                    continue
                junta = abs((a + 180) % 22.5 - 11.2) < 0.9
                t.ponto(x, y, "pedra", 4.4 - (x - cx) / 80 - (y - cy) / 90 + (n[y, x] - 0.5) * 2 - junta * 2 + (d > 81) * 0.8 - (d < 61) * 1.4)
                if 68 < d < 73 and (int(a + 180) // 9) % 2:
                    t.ponto(x, y, "runa", 2 + (d > 70))
    for y in range(int(cy - 54), int(cy + 55)):  # a Ruptura
        k = (y - cy) / 54
        l = 15 * (1 - abs(k) ** 1.6) + 2
        eixo = cx + math.sin(k * 5.2) * 9 + math.sin(k * 13) * 3
        for x in range(int(eixo - l - 7), int(eixo + l + 8)):
            u = abs(x - eixo) / (l + 0.01)
            if u < 1:
                t.ponto(x, y, "runa", 4.6 - u * 2.6)
            elif (x * 3 + y * 5) % 7 == 0:
                t.ponto(x, y, "runa", 1)
    t.contorno("pedra", 0)
    return {"camadas": [t], "pe": pe - 3, "cx": cx, "tipo": "fixo", "ret": (180, 40), "sombra": (100, 16), "brilho": ("#6ff0d4", 230, 0.62, 104)}


def pecas():
    c = {"m8_relevo": relevo(2), "m8_escada": escada(), "m8_tapete": tapete(4), "m8_bancada": bancada(7), "m8_santuario": santuario(9),
         "m8_berco1": berco(3), "m8_berco2": berco(5, True), "m8_coluna1": coluna(11), "m8_coluna2": coluna(15), "m8_cova": cova(6), "m8_caixao1": caixao(8), "m8_caixao2": caixao(10, False)}
    for i in range(3):
        c[f"m8_nichos{i + 1}"] = nichos(30 + i)
    for i, (larg, filas) in enumerate(((132, 6), (96, 5))):
        c[f"m8_ossario{i + 1}"] = ossario(40 + i, larg, filas)
    for i in range(2):
        c[f"m8_estante{i + 1}"] = estante(50 + i)
    return c
