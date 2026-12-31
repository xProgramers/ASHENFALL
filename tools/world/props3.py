"""Objetos de Mourning: árvores mortas, teias, ruínas do vilarejo e da cripta. Mesma convenção de `props.py`."""
import math

import numpy as np

from arvores import _limpar_base, _tronco, grama_no_pe
from props import _bloco, _tabua, casa
from util import FOLHINHAS, Tela, folhagem, poliedro, rng, ruido


def _galho(t, x, y, ang, comp, esp, r, nivel=0):
    """Galho torto que se divide e afina."""
    passos = max(3, int(comp / 4))
    for i in range(passos):
        ang += r.uniform(-0.24, 0.24)
        x1, y1 = x + math.cos(ang) * 4, y + math.sin(ang) * 4
        e = max(1, round(esp * (1 - 0.65 * i / passos)))
        t.linha(x, y, x1, y1, "madeira", 2, e)
        if e > 1:
            t.linha(x - e / 3, y - e / 3, x1 - e / 3, y1 - e / 3, "madeira", 4)
        x, y = x1, y1
        if nivel < 3 and i > 1 and r.uniform() < 0.34:
            _galho(t, x, y, ang + r.choice([-1, 1]) * r.uniform(0.5, 1.0), comp * 0.55, max(1, esp * 0.55), r, nivel + 1)
    return x, y


def _barba(t, x, y, comp, r):
    """Musgo pendurado."""
    for k in range(int(r.integers(2, 5))):
        dx, c = r.uniform(-4, 4), comp * r.uniform(0.5, 1)
        for j in range(int(c)):
            t.ponto(x + dx + math.sin(j * 0.35 + k) * 0.8, y + j, "musgo", 4.5 - j / c * 3 - (k % 2))


def seca(semente, alt=130, larg=22, musgo=True):
    """Árvore morta: tronco torto e galhos nus."""
    r = rng(semente)
    W, H = 250, alt + 100
    cx, pe = W / 2, H - 14
    tr, co = Tela(W, H), Tela(W, H)
    topo = pe - alt * 0.52
    c = _tronco(tr, cx, topo, pe, larg, r, curva=r.uniform(-7, 7))
    _limpar_base(tr, pe)
    tr.contorno("madeira", 0)
    grama_no_pe(tr, cx, pe, larg * 0.9, r)
    x0 = c[0][1]
    pontas = []
    for a, k in ((-1.57 + r.uniform(-0.3, 0.3), 0.62), (-2.5, 0.52), (-0.62, 0.52), (-2.0, 0.42), (-1.1, 0.42)):
        pontas.append(_galho(co, x0, topo + r.uniform(2, 14), a, alt * k, larg * 0.36, r))
    if musgo:
        for x, y in pontas + [(x0 + r.uniform(-40, 40), topo - r.uniform(0, 26)) for _ in range(4)]:
            if co.a[int(np.clip(y, 0, H - 1)), int(np.clip(x, 0, W - 1))]:
                _barba(co, x, y, r.uniform(14, 28), r)
    co.contorno("madeira", 0)
    return {"camadas": [tr, co], "pe": pe, "cx": cx, "tipo": "arvore", "colisao": larg * 0.5, "sombra": (alt * 0.30, alt * 0.12)}


def cipreste(semente, larg=120, alt=84, tronco=92):
    """Cipreste do brejo: base larga em gomos, copa rala de onde pende musgo."""
    r = rng(semente)
    W, H = larg + 50, alt + tronco + 40
    cx, cy = W / 2, 14 + alt / 2
    pe = H - 14
    tr, co = Tela(W, H), Tela(W, H)
    _tronco(tr, cx, cy, pe, larg * 0.16, r, curva=r.uniform(-4, 4))
    for lado in (-1, -0.55, 0.5, 1):  # contrafortes
        for j in range(34):
            l = (j / 34) ** 2 * larg * 0.19
            x = cx + lado * (larg * 0.06 + l)
            tr.ret(x - 2, pe - 34 + j, 5, 1, "madeira", 4 if lado < 0 else 2)
            tr.ponto(x - 2, pe - 34 + j, "madeira", 5 if lado < 0 else 3)
    _limpar_base(tr, pe)
    tr.contorno("madeira", 0)
    grama_no_pe(tr, cx, pe, larg * 0.26, r)
    tufos = []
    rx, ry = larg / 2, alt / 2
    for _ in range(3000):
        a, d, q = r.uniform(0, 2 * math.pi), math.sqrt(r.uniform()), r.uniform(10, 16)
        x, y = cx + math.cos(a) * d * (rx - q * 0.6), cy + math.sin(a) * d * (ry - q * 0.6)
        if all((x - u) ** 2 + ((y - v) * 1.4) ** 2 > (q * 1.05) ** 2 for u, v, _q in tufos):
            tufos.append((x, y, q))
    for x, y, q in tufos:
        if y > cy - 6:
            _barba(co, x, y + q * 0.5, r.uniform(20, 40), r)
            _barba(co, x + q * 0.6, y + q * 0.4, r.uniform(16, 32), r)
    folhagem(co, tufos, "pinheiro", r, (cx, cy, rx, ry), folhas=FOLHINHAS, contraste=0.55)
    co.contorno("pinheiro", 0, 1)
    return {"camadas": [tr, co], "pe": pe, "cx": cx, "tipo": "arvore", "colisao": larg * 0.13, "sombra": (larg * 0.44, larg * 0.18)}


def teia(semente=1, larg=96, alt=78):
    """Teia armada entre duas estacas naturais."""
    r = rng(semente)
    W, H = larg + 20, alt + 22
    t = Tela(W, H)
    pe, cx, cy = H - 8, W / 2, 10 + alt * 0.46
    for x, inc in ((8, 0.10), (W - 9, -0.08)):
        for y in range(int(pe - alt), int(pe) + 1):
            k = (pe - y) / alt
            t.ret(x + math.sin(k * 5 + inc * 20) * 3 - 3 * (1 - k * 0.6), y, 6 * (1 - k * 0.6), 1, "madeira", 3)
            t.ponto(x + math.sin(k * 5 + inc * 20) * 3 - 3 * (1 - k * 0.6), y, "madeira", 5)
    t.contorno("madeira", 0)
    n = 10
    raios = [(a := i / n * 2 * math.pi + r.uniform(-0.1, 0.1), min((larg / 2 - 2) / max(abs(math.cos(a)), 0.01), alt * 0.46 / max(abs(math.sin(a)), 0.01))) for i in range(n)]
    for a, c in raios:
        t.linha(cx, cy, cx + math.cos(a) * c, cy + math.sin(a) * c, "teia", 2)
    for v in (0.2, 0.38, 0.57, 0.76, 0.94):
        for (a, c), (b, d) in zip(raios, raios[1:] + raios[:1]):
            x0, y0, x1, y1 = cx + math.cos(a) * c * v, cy + math.sin(a) * c * v, cx + math.cos(b) * d * v, cy + math.sin(b) * d * v
            mx, my = (x0 + x1) / 2 + (cx - (x0 + x1) / 2) * 0.10, (y0 + y1) / 2 + 2
            t.linha(x0, y0, mx, my, "teia", 3)
            t.linha(mx, my, x1, y1, "teia", 3)
    for _ in range(7):
        a, c = raios[int(r.integers(n))]
        k = r.uniform(0.2, 0.9)
        t.ret(cx + math.cos(a) * c * k, cy + math.sin(a) * c * k, 2, 2, "teia", 4)
    return {"camadas": [t], "pe": pe - 2, "cx": cx, "tipo": "fixo", "ret": (larg, 10), "baixo": True, "sombra": (larg * 0.5, 4)}


def teia_chao(semente=1, larg=120):
    """Fios estendidos no chão: dá para pisar."""
    r = rng(semente)
    W, H = larg, int(larg * 0.62)
    t = Tela(W, H)
    cx, cy, n = W / 2, H / 2, 11
    pts = [(i / n * 2 * math.pi + r.uniform(-0.2, 0.2), r.uniform(0.7, 1)) for i in range(n)]
    p = lambda a, c, v: (cx + math.cos(a) * c * v * W * 0.48, cy + math.sin(a) * c * v * H * 0.48)
    for a, c in pts:
        t.linha(cx, cy, *p(a, c, 1), "teia", 1)
    for v in (0.25, 0.48, 0.72):
        for (a, c), (b, d) in zip(pts, pts[1:] + pts[:1]):
            if r.uniform() < 0.86:
                t.linha(*p(a, c, v), *p(b, d, v), "teia", 2)
    return {"camadas": [t], "pe": H / 2, "cx": cx, "tipo": "plano", "sombra": None}


def _oval(t, cx, cy, rx, ry, rampa, r, base=2.4, fios=True):
    n = ruido(t.h, t.w, 4, r, 2)
    for y in range(int(cy - ry), int(cy + ry) + 1):
        for x in range(int(cx - rx), int(cx + rx) + 1):
            u, v = (x - cx) / rx, (y - cy) / ry
            if u * u + v * v < 1:
                t.ponto(x, y, rampa, base - u * 1.0 - v * 0.9 + (n[y, x] - 0.5) * 1.6 + (0.9 if fios and (x + y * 2) % 7 == 0 else 0))


def casulo(semente=1, alt=54):
    r = rng(semente)
    t = Tela(46, alt + 18)
    _oval(t, 23, alt / 2 + 6, 14, alt / 2, "teia", r, 2.6)
    for i in range(4):
        t.linha(23, alt * 0.7, 23 + (-19, -9, 10, 19)[i], alt + 9, "teia", 2)
    t.contorno("teia", 0)
    return {"camadas": [t], "pe": alt + 6, "cx": 23, "tipo": "fixo", "colisao": 13, "baixo": True, "sombra": (18, 6)}


def ovos(semente=1, n=6):
    r = rng(semente)
    t = Tela(74, 50)
    for i in range(n):
        x, y = 16 + (i * 19) % 46 + r.uniform(-3, 3), 18 + (i % 3) * 8
        _oval(t, x, y, 8, 9.5, "veneno", r, 3.0, False)
        t.ret(x - 4, y - 5, 2, 3, "veneno", 5)
    for _ in range(10):
        x = r.uniform(6, 62)
        t.linha(x, r.uniform(12, 30), x + r.uniform(-9, 9), 42, "teia", 2)
    t.contorno("veneno", 0)
    return {"camadas": [t], "pe": 40, "cx": 37, "tipo": "fixo", "colisao": 20, "baixo": True, "sombra": (28, 7), "brilho": ("#b8f05a", 60, 0.30, 16)}


def lapide(semente=1, tipo=0):
    """0: arredondada; 1: cruz; 2: tombada."""
    r = rng(semente)
    t = Tela(46, 58)
    n, pe = ruido(58, 46, 5, r, 2), 48
    for y in range(8, pe + 1):
        for x in range(4, 42):
            u = x - 23 + (0.16 * (pe - y) if tipo == 2 else 0)
            if tipo == 1:
                dentro = (abs(u) < 5 and y > 8) or (abs(u) < 14 and 17 < y < 27)
            else:
                topo = 14 + tipo * 4
                dentro = abs(u) < 13 and (y > topo + 12 or u * u + (y - topo - 12) ** 2 < 170)
            if dentro:
                t.ponto(x, y, "pedra", 4.6 - u * 0.12 - (y - 8) * 0.03 + (n[y, x] - 0.5) * 2.4 - 2.6 * (tipo != 1 and y in (29, 33, 37) and abs(u) < 7))
    for _ in range(26):
        x, y = int(r.integers(8, 38)), int(r.integers(12, pe))
        if t.a[y, x]:
            t.ret(x, y, 2, 1, "musgo", r.integers(2, 5))
    t.contorno("pedra", 0)
    grama_no_pe(t, 23, pe, 15, r)
    return {"camadas": [t], "pe": pe - 2, "cx": 23, "tipo": "fixo", "colisao": 11, "baixo": True, "sombra": (16, 5)}


def barco(semente=1, larg=108):
    r = rng(semente)
    t = Tela(larg + 12, 56)
    cx, n = (larg + 12) / 2, ruido(56, larg + 12, 6, r, 2)
    for x in range(6, larg + 6):
        u = (x - cx) / (larg / 2)
        a = math.sqrt(max(0, 1 - abs(u) ** 2.4))
        y0, y1 = 24 - 11 * a - 7 * u * u, 24 + 11 * a - 7 * u * u
        for y in range(int(y0), int(y1) + 12):
            if y <= y1:
                fundo = 1.0 if (y - y0) > 3 and (y1 - y) > 3 else 5
                t.ponto(x, y, "madeira", fundo + (n[y, x] - 0.5))
            else:
                t.ponto(x, y, "madeira", 3.4 - ((y - int(y1)) % 5 == 0) * 1.6 - u * 0.8 + (n[y, x] - 0.5) * 1.6)
    for x in (cx - 22, cx + 14):
        t.ret(x, 14, 7, 21, "madeira", 4)
        t.ret(x + 6, 14, 1, 21, "madeira", 2)
    t.linha(cx - 34, 8, cx + 36, 30, "madeira", 5, 2)
    t.contorno("madeira", 0)
    return {"camadas": [t], "pe": 42, "cx": cx, "tipo": "fixo", "ret": (larg - 14, 22), "baixo": True, "sombra": (larg * 0.48, 8)}


def passarela(semente=1, larg=118, prof=58):
    """Tábuas sobre a lama: chão, não barra ninguém."""
    r = rng(semente)
    t = Tela(larg + 8, prof + 8)
    for x in range(4, larg + 2, 9):
        dy = r.uniform(-3, 3)
        if r.uniform() < 0.07:
            continue
        _tabua(t, x, 4 + dy, 8, prof - 6 + r.uniform(-3, 3), r, r.uniform(3.2, 4.8), True)
    t.contorno("madeira", 0)
    return {"camadas": [t], "pe": prof / 2 + 4, "cx": larg / 2 + 4, "tipo": "plano", "sombra": None}


def vitoria(semente=1, n=5):
    """Folhas boiando."""
    r = rng(semente)
    t = Tela(74, 46)
    for i in range(n):
        x, y, q = r.uniform(14, 60), r.uniform(10, 36), r.uniform(6, 11)
        corte = r.uniform(0, 6.2)
        for j in range(int(-q * 0.65), int(q * 0.65) + 1):
            for k in range(int(-q), int(q) + 1):
                a = math.atan2(j / 0.65, k)
                if k * k + (j / 0.65) ** 2 < q * q and abs((a - corte + math.pi) % (2 * math.pi) - math.pi) > 0.25:
                    t.ponto(x + k, y + j, "musgo", 4 - k / q - j / q + (abs(k) < 1) * 0.8)
        if i == 0:
            for k in range(-3, 4):
                t.ret(x + k, y - 4 + abs(k), 1, 4 - abs(k), "flor_rosa", 2 if k < 1 else 1)
    t.contorno("agua", 0)
    return {"camadas": [t], "pe": 23, "cx": 37, "tipo": "plano", "sombra": None}


def caldeirao(semente=1):
    r = rng(semente)
    t = Tela(64, 72)
    for x, y in ((14, 58), (30, 62), (46, 58)):
        t.linha(x - 6, y + 3, x + 7, y - 1, "madeira", 3, 4)
        t.linha(x - 4, y - 2, x + 3, y - 5, "fogo", 2, 3)
    for y in range(24, 58):
        l = 21 * math.sqrt(max(0, 1 - ((y - 36) / 22) ** 2))
        for x in range(int(32 - l), int(32 + l) + 1):
            t.ponto(x, y, "rocha", 3.6 - (x - 32) / 9 - (y - 34) * 0.05)
    for y in range(18, 31):
        for x in range(10, 55):
            k = ((x - 32) / 22) ** 2 + ((y - 24) / 6) ** 2
            if k < 1:
                t.ponto(x, y, "rocha" if k > 0.72 else "veneno", 5 if k > 0.72 else 3 + (r.uniform() < 0.15) * 1.6)
    for x, y, q in ((24, 20, 3), (38, 17, 4), (31, 11, 2.4), (42, 8, 1.8)):
        _oval(t, x, y, q, q, "veneno", r, 4, False)
    t.contorno("rocha", 0)
    return {"camadas": [t], "pe": 60, "cx": 32, "tipo": "fixo", "colisao": 20, "baixo": True, "sombra": (25, 8), "brilho": ("#a8ee4a", 92, 0.42, 34)}


def velas(semente=1, n=5):
    r = rng(semente)
    t = Tela(44, 42)
    for i in range(n):
        x, h = 7 + i * 7 + r.uniform(-1, 1), r.uniform(7, 17)
        pe = 34 - (i % 2) * 4
        t.ret(x, pe - h, 5, h, "reboco", 5)
        t.ret(x + 3, pe - h, 2, h, "reboco", 3)
        t.ret(x + 1, pe - h - 6, 3, 5, "runa", 3)
        t.ret(x + 2, pe - h - 7, 1, 5, "runa", 4)
    t.contorno("rocha", 0)
    return {"camadas": [t], "pe": 33, "cx": 22, "tipo": "fixo", "sombra": (18, 5), "brilho": ("#7fe8c8", 66, 0.34, 20)}


def sarcofago(semente=1, aberto=False):
    r = rng(semente)
    t = Tela(74, 112)
    x0, y0, w, h = 10, 12, 52, 72
    n = ruido(112, 74, 6, r, 2)
    for y in range(y0, y0 + h + 18):
        for x in range(x0, x0 + w):
            if y < y0 + h:
                b = x < x0 + 5 or x >= x0 + w - 5 or y < y0 + 5 or y >= y0 + h - 5
                tom = 5 if b else (0.6 if aberto and x < x0 + w * 0.62 else 4)
            else:
                tom = 2.6 - ((y - y0 - h) % 9 == 0)
            t.ponto(x, y, "pedra", tom + (n[y, x] - 0.5) * 1.6)
    if not aberto:  # figura deitada
        _oval(t, 36, 28, 7, 8, "pedra", r, 5.4, False)
        _oval(t, 36, 52, 10, 17, "pedra", r, 5.2, False)
        t.linha(30, 46, 42, 50, "pedra", 2)
        t.linha(42, 46, 30, 50, "pedra", 2)
    t.contorno("pedra", 0)
    return {"camadas": [t], "pe": 98, "cx": 36, "tipo": "fixo", "ret": (54, 74), "baixo": True, "sombra": (32, 9)}


def carpideira(semente=1):
    """Estátua de mulher velada, com as mãos no rosto."""
    r = rng(semente)
    W, H = 72, 134
    t = Tela(W, H)
    n, cx, pe = ruido(H, W, 6, r, 2), 36, 118
    _bloco(t, cx - 25, pe - 20, 50, 20, r, tom=3.6, topo=5)
    for y in range(12, pe - 18):
        k = (y - 12) / (pe - 30)
        l = 9 * math.sqrt(max(0, min(1, k * 9))) if k < 0.2 else 9 + 9 * ss01((k - 0.2) / 0.22) - 3 * ss01((k - 0.42) / 0.2) + 7 * ss01((k - 0.62) / 0.38)
        for x in range(int(cx - l), int(cx + l) + 1):
            u = (x - cx) / max(1, l)
            dobra = math.sin(u * 7 + k * 3) * 0.8 * (k > 0.18)
            t.ponto(x, y, "pedra", 5 - u * 1.4 + dobra - k + (n[y, x] - 0.5) * 1.8)
    t.ret(cx - 4, 20, 9, 9, "pedra", 1)  # rosto na sombra
    for lado in (-1, 1):
        t.linha(cx + lado * 13, 48, cx + lado * 4, 29, "pedra", 5 if lado < 0 else 3, 5)
    for x in (cx - 2, cx + 3):  # lágrima de runa
        t.linha(x, 28, x, 44 + (x % 3) * 5, "runa", 3)
    for _ in range(40):
        x, y = int(r.integers(12, 60)), int(r.integers(50, pe))
        if t.a[y, x]:
            t.ret(x, y, 2, 1, "musgo", r.integers(2, 5))
    t.contorno("pedra", 0)
    grama_no_pe(t, cx, pe, 26, r)
    return {"camadas": [t], "pe": pe - 4, "cx": cx, "tipo": "fixo", "ret": (50, 20), "sombra": (32, 9), "brilho": ("#6fe0c8", 60, 0.22, 86)}


def ss01(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def casa_ruina(semente, larg=150, telha="telha"):
    """Casa abandonada: telhado aberto, janelas escuras, limo escorrendo."""
    p = casa(semente, larg, telha, 0.4, (0.78,), 0.78, True)
    r = rng(semente + 50)
    t = p["camadas"][0]
    ys = np.where(t.a.any(1))[0]
    topo, pe = ys[0], int(p["pe"])
    meio = topo + (pe - topo) * 0.45
    for _ in range(3):  # rombos no telhado, com os caibros à mostra
        cx, cy, q = p["cx"] + r.uniform(-0.34, 0.34) * larg, r.uniform(topo + 22, meio), r.uniform(10, 18)
        for y in range(int(cy - q), int(cy + q)):
            for x in range(int(cx - q * 1.3), int(cx + q * 1.3)):
                d = math.hypot((x - cx) / 1.3, y - cy) / q + math.sin(x * 1.1 + y) * 0.12
                if d < 1 and 0 <= y < t.h and 0 <= x < t.w and t.a[y, x]:
                    t.ponto(x, y, "madeira", 5 if (x + int(cx)) % 13 < 3 and d < 0.86 else 0)
    quente = np.isin(t.rgb.reshape(-1, 3).view(np.uint8).reshape(-1, 3).astype(int).dot([65536, 256, 1]), [int(a) * 65536 + int(b) * 256 + int(c) for a, b, c in _fogo()]).reshape(t.a.shape)
    t.rgb[quente] = (24, 26, 34)  # ninguém acende essas janelas
    for _ in range(26):
        x, y = int(p["cx"] + r.uniform(-0.5, 0.5) * larg), int(r.uniform(topo + 10, pe - 20))
        for j in range(int(r.uniform(6, 26))):
            if y + j < pe and 0 <= x < t.w and t.a[y + j, x]:
                t.ponto(x, y + j, "musgo", 4 - j * 0.12)
    return {k: v for k, v in p.items() if k not in ("luzes", "fumaca")}


def _fogo():
    from paleta import RAMPAS
    return RAMPAS["fogo"]


def lanterna(semente=1):
    """Poste torto com lanterna de fogo-fátuo."""
    t = Tela(46, 92)
    for y in range(16, 80):
        x = 14 + math.sin(y * 0.07) * 3
        t.ret(x, y, 5, 1, "madeira", 3)
        t.ponto(x, y, "madeira", 5)
    t.linha(15, 17, 33, 13, "madeira", 4, 3)
    t.linha(32, 14, 32, 22, "rocha", 4)
    t.ret(26, 22, 13, 17, "rocha", 3)
    t.ret(28, 25, 9, 11, "runa", 3)
    t.ret(30, 27, 4, 7, "runa", 4)
    t.contorno("madeira", 0)
    grama_no_pe(t, 16, 79, 8, rng(semente))
    return {"camadas": [t], "pe": 78, "cx": 16, "tipo": "fixo", "colisao": 6, "baixo": True, "sombra": (10, 4), "brilho": ("#7fe8c0", 84, 0.40, 48)}


__all__ = ["poliedro"]
