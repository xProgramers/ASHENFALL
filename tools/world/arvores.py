"""Árvores, arbustos e mato. Cada função devolve um dicionário de prop (ver props.py)."""
import math

import numpy as np

from util import FOLHAS, FOLHINHAS, Tela, folhagem, rng


def _tronco(t, cx, topo, pe, larg, r, rampa="madeira", raizes=True, curva=0.0):
    """Tronco cônico com casca em estrias, luz da esquerda e raízes abertas."""
    alt = pe - topo
    centros = []
    for y in range(int(topo), int(pe) + 1):
        k = (y - topo) / alt
        meia = larg * (0.36 + 0.14 * k + (0.42 * max(0, (k - 0.78) / 0.22) ** 2 if raizes else 0))
        c = cx + math.sin(k * 2.4 + 0.5) * curva
        centros.append((y, c, meia))
        for x in range(int(round(c - meia)), int(round(c + meia)) + 1):
            u = (x - c) / meia
            tom = 3.9 - (u + 0.35) * 2.0 - (1.5 if k < 0.35 else 0) * (1 - k / 0.35)
            est = math.sin(x * 1.7 + math.sin(y * 0.16 + x) * 1.5) + math.sin(y * 0.31 + x * 2.3)
            tom += 0.8 if est > 1.15 else (-1.0 if est < -0.9 else 0)
            t.ponto(x, y, rampa, tom)
    if raizes:
        for lado in (-1, 1, -0.4, 0.55):
            x, y = cx + lado * larg * 0.6, pe - 3
            for i in range(int(larg * r.uniform(0.35, 0.65))):
                g = max(1, 4 - i * 0.35)
                t.ret(x - 1, y, 2, g, rampa, 3 if lado < 0 else 1)
                if lado < 0:
                    t.ponto(x, y, rampa, 5)
                x += lado / max(abs(lado), 0.7)
                y += 0.45
    return centros


def _limpar_base(t, pe, folga=3):
    """Arredonda o pé: o corte é uma curva, não uma linha reta."""
    xs = np.where(t.a[int(pe) - 2])[0]
    if len(xs) == 0:
        return
    c, meia = (xs.min() + xs.max()) / 2, (xs.max() - xs.min()) / 2 + 1
    yy, xx = np.mgrid[0:t.h, 0:t.w]
    lim = pe + folga - 5 * np.clip(np.abs(xx - c) / meia, 0, 1.3) ** 2
    t.a &= yy <= lim


def grama_no_pe(t, cx, pe, meia, r, dens=1.3):
    """Lâminas de relva na frente da base, para o objeto nascer do chão."""
    for _ in range(int(meia * 2 * dens)):
        u = r.uniform(-1, 1)
        x, y = cx + u * meia, pe + 4 - 5 * u * u + r.uniform(-1, 1)
        comp = r.uniform(3, 8)
        inc = r.uniform(-0.35, 0.35)
        tom = r.integers(3, 6)
        for j in range(int(comp)):
            t.ponto(round(x + inc * j), round(y - j), "relva", tom + (j > comp * 0.6))


def carvalho(semente, larg=150, alt=118, tronco=54, rampa="carvalho"):
    r = rng(semente)
    W, H = larg + 50, alt + tronco + 60
    cx, cy = W / 2, 14 + alt / 2 + 4
    pe = cy + alt / 2 + tronco - 14
    tr = Tela(W, H)
    _tronco(tr, cx, cy + alt * 0.10, pe, larg * 0.17, r, curva=r.uniform(-4, 4))
    for lado in (-1, 1):
        x0, y0 = cx + lado * 3, cy + alt * 0.42
        tr.linha(x0, y0, cx + lado * larg * 0.22, cy + alt * 0.2, "madeira", 2 if lado < 0 else 1, 6)
        tr.linha(x0 - 2, y0 - 2, cx + lado * larg * 0.22 - 2, cy + alt * 0.2 - 2, "madeira", 4 if lado < 0 else 2, 2)
    _limpar_base(tr, pe)
    tr.contorno("madeira", 0)
    grama_no_pe(tr, cx, pe, larg * 0.2, r)

    co = Tela(W, H)
    tufos = []
    rx, ry = larg / 2, alt / 2
    n = 0
    while len(tufos) < int(45 * alt / larg) and n < 4000:
        n += 1
        a, d = r.uniform(0, 2 * math.pi), math.sqrt(r.uniform(0, 1))
        raio = r.uniform(13, 20) * larg / 150
        x, y = cx + math.cos(a) * d * (rx - raio * 0.7), cy + math.sin(a) * d * (ry - raio * 0.7)
        if y > cy + ry * 0.55 and abs(x - cx) < larg * 0.13:
            continue
        if all((x - q[0]) ** 2 + ((y - q[1]) * 1.25) ** 2 > (raio * 0.78) ** 2 for q in tufos):
            tufos.append((x, y, raio))
    folhagem(co, tufos, rampa, r, (cx, cy, rx, ry), contraste=0.6)
    co.contorno(rampa, 0, 1)
    return {"camadas": [tr, co], "pe": pe, "cx": cx, "tipo": "arvore", "colisao": larg * 0.085, "sombra": (larg * 0.46, larg * 0.2)}


def betula(semente, larg=96, alt=120, tronco=58):
    r = rng(semente)
    W, H = larg + 50, alt + tronco + 60
    cx, cy = W / 2, 14 + alt / 2
    pe = cy + alt / 2 + tronco - 10
    tr = Tela(W, H)
    curva = r.uniform(2, 5) * r.choice([-1, 1])
    topo = cy - alt * 0.25
    for y in range(int(topo), int(pe) + 1):
        k = (y - topo) / (pe - topo)
        meia = 2.6 + 3.4 * k + (3.5 * ((k - 0.93) / 0.07) ** 2 if k > 0.93 else 0)
        c = cx + math.sin(k * 3) * curva
        for x in range(int(round(c - meia)), int(round(c + meia)) + 1):
            u = (x - c) / meia
            tom = 5.6 - (u + 0.5) * 2.0 - (1.6 if k < 0.5 else 0)
            tr.ponto(x, y, "bruma", max(1, tom))
        if r.uniform() < 0.24 + 0.3 * k * k:
            w = r.integers(2, int(meia) + 3)
            x0 = c - meia + (0 if r.uniform() < 0.5 else 2 * meia - w + 1)
            tr.ret(x0, y, w, 1 if r.uniform() < 0.7 else 2, "bruma", r.integers(0, 2))
    for i in range(4):
        y0 = cy + alt * (0.1 + 0.1 * i)
        lado = -1 if i % 2 else 1
        tr.linha(cx, y0 + 12, cx + lado * larg * 0.28, y0 - 14, "bruma", 3 if lado < 0 else 1, 2)
    _limpar_base(tr, pe)
    tr.contorno("bruma", 0)
    grama_no_pe(tr, cx, pe, 11, r)
    co = Tela(W, H)
    tufos = []
    n = 0
    while len(tufos) < 24 and n < 5000:
        n += 1
        k = r.uniform(0, 1)
        meia = larg * 0.5 * math.sin(math.pi * min(1, 0.18 + k * 0.80)) ** 0.75
        raio = r.uniform(9, 14)
        x, y = cx + r.uniform(-1, 1) * (meia - raio * 0.5), cy - alt / 2 + raio + k * (alt - 2 * raio)
        if all((x - q[0]) ** 2 + ((y - q[1]) * 1.2) ** 2 > (raio * 0.95) ** 2 for q in tufos):
            tufos.append((x, y, raio))
    folhagem(co, tufos, "betula", r, (cx, cy, larg / 2, alt / 2), FOLHINHAS + FOLHAS[:3], dens=0.34)
    co.contorno("betula", 0, 1)
    return {"camadas": [tr, co], "pe": pe, "cx": cx, "tipo": "arvore", "colisao": 9, "sombra": (larg * 0.44, larg * 0.2)}


def pinheiro(semente, larg=104, alt=196, camadas=7):
    r = rng(semente)
    W, H = larg + 40, alt + 50
    cx = W / 2
    pe = alt + 18
    tr = Tela(W, H)
    _tronco(tr, cx, pe - 46, pe, larg * 0.15, r)
    _limpar_base(tr, pe)
    tr.contorno("madeira", 0)
    grama_no_pe(tr, cx, pe, larg * 0.2, r)
    co = Tela(W, H)
    topo = 10
    base = pe - 26
    for i in range(camadas):  # de baixo para cima: a de cima cobre a de baixo
        k = 1 - i / (camadas - 1)  # 1 embaixo, 0 no topo
        meia = larg * (0.13 + 0.37 * k ** 0.85) * r.uniform(0.93, 1.05)
        y0 = topo + (base - topo) * (k * 0.80)
        hh = (base - topo) * (0.17 + 0.09 * k)
        # sombra que esta camada joga na de baixo
        galhos = int(24 + 40 * k)
        ts = np.linspace(-1, 1, galhos) + r.normal(0, 0.03, galhos)
        ordem = sorted(ts, key=lambda q: -abs(q))
        for passo, desl in (("sombra", 5), ("cor", 0)):
            for q in ordem:
                q = float(np.clip(q, -1.05, 1.05))
                c = r.uniform(0.86, 1.08)
                x1 = cx + q * meia * c
                y1 = y0 + hh * (1.02 - 0.42 * q * q) * c + desl
                xa, ya = cx + q * meia * 0.10, y0 - hh * 0.12
                n = int(max(abs(x1 - xa), abs(y1 - ya)))
                luz = 0.5 - q * 0.36
                for j in range(n + 1):
                    s = j / max(1, n)
                    x = xa + (x1 - xa) * s
                    y = ya + (y1 - ya) * (s ** 1.25)
                    g = 3.0 * (1 - s * 0.72) + 0.6
                    if passo == "sombra":
                        co.ret(x - g / 2, y, g, g, "pinheiro", 0 if s > 0.3 else 1)
                    else:
                        faixa = 0.7 + luz * 5.4 + 1.8 * math.sin(s * math.pi * 0.95) - 1.5 * (1 - s) ** 2
                        faixa += -1.1 if (j + int(q * 40)) % 7 < 2 else 0
                        faixa += (1 - k) * 0.5
                        co.ret(x - g / 2, y, max(1, g), max(1, g * 0.8), "pinheiro", faixa)
                        if j % 4 == 1 and s > 0.35:
                            lado = 1 if q > 0 else -1
                            co.ponto(x + lado * 2, y + 2, "pinheiro", faixa - 0.6)
    co.linha(cx, topo - 6, cx, topo + 12, "pinheiro", 4, 2)
    co.contorno("pinheiro", 0, 1)
    return {"camadas": [tr, co], "pe": pe, "cx": cx, "tipo": "arvore", "colisao": 11, "sombra": (larg * 0.42, larg * 0.19)}


def arbusto(semente, larg=46, alt=32, rampa="carvalho", flores=None):
    r = rng(semente)
    W, H = larg + 24, alt + 24
    cx, cy = W / 2, 10 + alt / 2
    t = Tela(W, H)
    tufos = []
    n = 0
    while len(tufos) < max(5, int(larg * alt / 130)) and n < 3000:
        n += 1
        raio = r.uniform(7, 11) * (larg / 46) ** 0.5
        x = cx + r.uniform(-1, 1) * (larg / 2 - raio)
        meia = (alt / 2 - raio * 0.7) * math.sqrt(max(0.05, 1 - ((x - cx) / (larg / 2)) ** 2))
        y = cy + r.uniform(-1, 1) * meia + abs(x - cx) * 0.12
        if all((x - q[0]) ** 2 + ((y - q[1]) * 1.3) ** 2 > (raio * 0.72) ** 2 for q in tufos):
            tufos.append((x, y, raio))
    folhagem(t, tufos, rampa, r, (cx, cy, larg / 2, alt / 2), FOLHAS + FOLHINHAS, dens=0.36, base=0.4)
    if flores:
        ys, xs = np.where(t.a)
        for _ in range(int(larg * 0.35)):
            i = r.integers(len(ys))
            x, y = xs[i], ys[i]
            if y < cy + alt * 0.25:
                t.ret(x, y, 2, 2, flores, 1)
                t.ponto(x, y, flores, 2)
    t.contorno(rampa, 0, 1)
    pe = cy + alt / 2 - 1
    return {"camadas": [t], "pe": pe, "cx": cx, "tipo": "arbusto", "colisao": larg * 0.34, "sombra": (larg * 0.5, alt * 0.3)}


def samambaia(semente, larg=44):
    r = rng(semente)
    W, H = larg + 20, 46
    cx, pe = W / 2, 36
    t = Tela(W, H)
    n = 13
    angs = np.linspace(-1.25, 1.25, n) + r.normal(0, 0.07, n)
    for q in sorted(angs, key=lambda v: abs(v) + r.normal(0, 0.15)):
        comp = larg * r.uniform(0.44, 0.58)
        x, y = cx + q * 2, pe - 3.0
        ang = q
        tom = 3.4 - q * 1.1 + r.uniform(-0.4, 0.4)
        for i in range(int(comp)):
            s = i / comp
            ang += 0.060 * q * (0.3 + s * 1.3)
            vx, vy = math.sin(ang), -math.cos(ang)
            x, y = x + vx, y + vy * 0.85
            g = (1 - s) ** 0.8 * 6.0 * min(1, s * 5 + 0.2)
            if i % 3 != 2:
                for j in range(1, int(g) + 1):
                    t.ponto(round(x - vy * j + vx * j * 0.6), round(y + vx * j + vy * j * 0.4), "samambaia", tom + (0.8 if vx < 0 else -0.5))
                    t.ponto(round(x + vy * j + vx * j * 0.6), round(y - vx * j + vy * j * 0.4), "samambaia", tom - (0.9 if vx < 0 else -0.6))
            t.ponto(round(x), round(y), "samambaia", tom + 1.5)
    t.contorno("samambaia", 0)
    return {"camadas": [t], "pe": pe, "cx": cx, "tipo": "mato", "sombra": (larg * 0.42, 6)}


def capim(semente, larg=22, alt=20, laminas=11, rampa="relva", flor=None, quadros=5):
    """Tufo de capim com quadros de vento: massa escura atrás, lâminas longas e curvas na frente."""
    saida = []
    for q in range(quadros):
        r = rng(semente)
        W, H = larg + 30, alt + 14
        cx, pe = W / 2, alt + 8
        t = Tela(W, H)
        vento = [-3.2, -1.3, 0.8, 2.9, 5.0][q]
        for fundo in (True, False):
            n = laminas + 5 if fundo else laminas
            for u in sorted(np.linspace(-1, 1, n) + r.normal(0, 0.12, n), key=lambda v: -abs(v)):
                x0 = cx + u * larg * 0.28 + r.uniform(-1, 1)
                y0 = pe - (1 - min(1, abs(u))) * 1.5
                comp = alt * r.uniform(0.62, 1.0) * (1 - 0.34 * abs(u)) * (0.62 if fundo else 1)
                cur = u * larg * 0.36 + r.normal(0, 1.6)
                tom = (1.6 if fundo else 3.5) - u * 0.5 + r.uniform(-0.4, 0.4)
                fim = None
                for j in range(int(comp) + 1):
                    s = j / comp
                    x = x0 + (cur + vento * comp / alt) * s ** 1.8
                    y = y0 - j + (abs(cur) * 0.32) * s ** 3
                    cor = tom if fundo else tom + s * 2.6
                    t.ponto(round(x), round(y), rampa, cor)
                    if s < (0.75 if fundo else 0.42):
                        t.ponto(round(x) + 1, round(y), rampa, cor - 0.9)
                    fim = (round(x), round(y))
                if flor and not fundo and fim and r.uniform() < 0.62:
                    x, y = fim
                    for dx, dy, k in ((0, -1, 2), (-1, 0, 2), (1, 0, 1), (0, 1, 0), (-1, -1, 1)):
                        t.ponto(x + dx, y + dy, flor, k)
                    t.ponto(x, y, "flor_amarela" if flor != "flor_amarela" else "outono", 2 if flor != "flor_amarela" else 4)
        saida.append(t)
    return {"quadros": saida, "pe": pe, "cx": cx, "tipo": "capim", "sombra": (larg * 0.42, 4)}
