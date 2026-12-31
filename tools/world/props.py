"""Pedras, ruínas, construções e objetos de acampamento.

Cada função devolve um dicionário:
  camadas/quadros  telas (mesmo tamanho); em árvores: [tronco, copa]
  pe               linha de contato com o chão (y dentro da tela), usada no Y-sort
  cx               centro da base
  tipo             comportamento no jogo
  sombra           (rx, ry) da sombra de contato
"""
import math

import numpy as np
from scipy import ndimage as ndi

from arvores import grama_no_pe
from util import FOLHINHAS, Tela, folhagem, poliedro, rng, ruido


def _musgo(t, m_topo, r, quant=0.5):
    """Musgo em tufinhos sobre as partes altas da máscara dada."""
    n = ruido(t.h, t.w, 16, r, 2)
    fino = r.uniform(0, 1, (t.h, t.w))
    lim = 1 - quant + (fino - 0.5) * 0.16
    m = m_topo & t.a & (n > lim)
    m &= ndi.uniform_filter(m.astype(float), 3) > 0.4
    t.campo(0, 0, m, "musgo", 2.0 + (n - lim) * 5)
    ys, xs = np.where(m)
    for i in range(len(ys) // 7):
        k = r.integers(len(ys))
        x, y = xs[k], ys[k]
        tom = 2.9 + (n[y, x] - 1 + quant) * 6 + r.uniform(-0.8, 1.2)
        t.ponto(x, y, "musgo", tom)
        t.ponto(x + 1, y, "musgo", tom)
        t.ponto(x + r.integers(0, 2), y - 1, "musgo", tom + 0.8)
    borda = m & ~np.roll(m, -1, 0)
    t.campo(0, 0, borda, "musgo", 0.6)


def pedra(semente, larg=44, alt=34, musgo=0.35, base=1.0, rampa="pedra"):
    r = rng(semente)
    W, H = larg + 16, alt + 16
    m, luz, ident, _ = poliedro(larg, alt, r, planos=int(13 + larg / 10))
    # assenta: corta o fundo e arredonda
    yy, xx = np.mgrid[0:alt, 0:larg]
    m &= yy < alt * 0.90 + 2 * np.cos((xx - larg / 2) / larg * 3)
    t = Tela(W, H)
    gr = ruido(alt, larg, 7, r, 2)
    tons = base + 2.3 + luz * 3.6 + (gr - 0.5) * 1.3 - (yy / alt) ** 3 * 1.4
    t.campo(8, 6, m, rampa, tons)
    aresta = m & (ident != np.roll(ident, 1, 0)) & (np.roll(luz, 1, 0) - luz < 0.9)
    clar = m & (ident != np.roll(ident, -1, 1)) & (luz > np.roll(luz, -1, 1) + 0.08)
    t.campo(8, 6, clar, rampa, tons + 1.2)
    t.campo(8, 6, aresta & (luz < 0.2), rampa, tons - 0.8)
    for _ in range(1 + int(larg > 60)):  # fendas
        x, y = r.uniform(0.25, 0.75) * larg, r.uniform(0.25, 0.4) * alt
        queda = r.uniform(-0.7, 0.7)
        for _ in range(int(alt * 0.45)):
            if 0 <= int(y) < alt and 0 <= int(x) < larg and m[int(y), int(x)]:
                t.ponto(8 + x, 6 + y, rampa, 1)
                t.ponto(9 + x, 6 + y, rampa, 5)
            x += queda + r.uniform(-0.5, 0.5)
            y += r.uniform(0.5, 1)
    topo = np.zeros((H, W), bool)
    topo[6:6 + alt, 8:8 + larg] = m & (luz > 0.35) & (yy < alt * 0.62)
    if musgo:
        _musgo(t, topo, r, musgo)
    t.contorno(rampa, 0, 1)
    pe = 6 + alt * 0.90 - 2
    if musgo:
        grama_no_pe(t, W / 2, pe - 1, larg * 0.40, r, 0.8)
    return {"camadas": [t], "pe": pe, "cx": W / 2, "tipo": "fixo", "colisao": larg * 0.42, "sombra": (larg * 0.5, alt * 0.26)}


def rochedo(semente, larg=150, alt=96):
    """Afloramento: várias pedras empilhadas."""
    r = rng(semente)
    W, H = larg + 30, alt + 34
    t = Tela(W, H)
    partes = [(0.50, 0.30, 0.55, 0.62), (0.26, 0.48, 0.44, 0.56), (0.75, 0.50, 0.46, 0.52),
              (0.50, 0.62, 0.50, 0.50), (0.14, 0.72, 0.26, 0.34), (0.88, 0.74, 0.26, 0.32), (0.36, 0.80, 0.24, 0.26)]
    for i, (px, py, pw, ph) in enumerate(partes):
        p = pedra(semente * 31 + i, int(larg * pw), int(alt * ph), 0.42)["camadas"][0]
        t.colar(p, 15 + px * larg - p.w / 2 + r.uniform(-3, 3), 14 + py * alt - p.h / 2)
    pe = int(np.where(t.a.any(1))[0].max())
    return {"camadas": [t], "pe": pe - 7, "cx": W / 2, "tipo": "fixo", "ret": (larg * 0.84, alt * 0.52), "sombra": (larg * 0.50, alt * 0.16)}


def _bloco(t, x, y, w, h, r, rampa="pedra", tom=4.0, topo=0):
    """Bloco de cantaria: chanfro claro em cima/esquerda, escuro embaixo/direita."""
    x, y, w, h = int(x), int(y), int(w), int(h)
    if w < 2 or h < 2:
        return
    if topo:
        t.ret(x, y - topo, w, topo, rampa, tom + 1.6)
        t.ret(x, y - topo, w, 1, rampa, tom + 2.6)
        for _ in range(int(w * topo / 28)):
            t.ponto(x + r.integers(0, w), y - r.integers(1, topo + 1), rampa, tom + r.choice([0.6, 2.4]))
    g = ruido(h, w, 6, r, 2)
    t.campo(x, y, np.ones((h, w), bool), rampa, tom + (g - 0.5) * 2.2)
    t.ret(x, y, w, 1, rampa, tom + 1.3)
    t.ret(x, y, 1, h, rampa, tom + 0.9)
    t.ret(x, y + h - 1, w, 1, rampa, tom - 1.8)
    t.ret(x + w - 1, y, 1, h, rampa, tom - 1.3)
    if r.uniform() < 0.3:
        t.ponto(x, y, rampa, tom - 2)
        t.ponto(x + w - 1, y + h - 1, rampa, 0)
    if r.uniform() < 0.25 and w > 9:
        cx, cy = x + r.integers(3, w - 3), y + 1
        for _ in range(h - 2):
            t.ponto(cx, cy, rampa, tom - 2)
            cx += r.integers(-1, 2)
            cy += 1


def muro(semente, larg=128, fiadas=5, perfil="cai", altb=11):
    """Muro arruinado, visto de frente, com face superior aparente."""
    r = rng(semente)
    W, H = larg + 24, fiadas * altb + 40
    t = Tela(W, H)
    pe = H - 12
    x0 = 12
    n = ruido(1, larg, 34, r, 2)[0]
    for f in range(fiadas):
        y = pe - (f + 1) * altb
        x = x0 - (r.integers(2, 9) if f % 2 else 0)
        while x < x0 + larg:
            w = int(r.integers(14, 25))
            xa, xb = max(x, x0), min(x + w, x0 + larg)
            meio = np.clip((xa + xb) / 2 - x0, 0, larg - 1) / larg
            alvo = {"cai": 1.25 - meio * 1.15, "vale": 0.45 + abs(meio - 0.5) * 1.5, "reto": 0.8}[perfil]
            alvo = (alvo + (n[int(meio * (larg - 1))] - 0.5) * 0.9) * fiadas
            if xb - xa > 4 and (f == 0 or f + 0.5 < alvo):
                _bloco(t, xa, y, xb - xa, altb, r, tom=3.7 + r.uniform(-0.6, 0.6) - (0.5 if f == 0 else 0), topo=6)
            x += w
    topo = t.a & ~np.roll(t.a, 5, 0)
    escorre = topo | np.roll(topo, 4, 0) | np.roll(topo, 7, 0)
    _musgo(t, escorre, r, 0.5)
    t.contorno("pedra", 0)
    # hera
    ys, xs = np.where(t.a)
    for _ in range(int(larg / 40)):
        i = r.integers(len(ys))
        hx, hy = xs[i], ys[i]
        tufos = [(hx + r.normal(0, 5), min(pe - 6, hy + k * 5), 6.5 - k * 0.6) for k in range(5)]
        folhagem(t, tufos, "carvalho", r, (hx, hy + 8, 20, 24), FOLHINHAS, dens=0.4, base=0.6, faixa=5)
    grama_no_pe(t, W / 2, pe - 1, larg * 0.48, r, 0.9)
    return {"camadas": [t], "pe": pe - 2, "cx": W / 2, "tipo": "fixo", "ret": (larg, 16), "sombra": (larg * 0.5, 9)}


def coluna(semente, alt=92, raio=13, quebrada=True):
    r = rng(semente)
    W, H = raio * 2 + 34, alt + 40
    t = Tela(W, H)
    cx, pe = W / 2, H - 12
    topo = pe - alt
    # base
    _bloco(t, cx - raio - 6, pe - 9, raio * 2 + 12, 10, r, tom=3.6, topo=5)
    _bloco(t, cx - raio - 3, pe - 17, raio * 2 + 6, 6, r, tom=4.2, topo=3)
    n = ruido(H, W, 9, r, 2)
    for x in range(int(cx - raio), int(cx + raio) + 1):
        u = (x - cx) / raio
        corte = topo + (9 + 9 * u * (1 if semente % 2 else -1) + (n[5, x] - 0.5) * 14 + (int(x) // 4 % 2) * 2 if quebrada else 0)
        for y in range(int(corte), int(pe - 16)):
            can = math.cos(math.asin(max(-1, min(1, u))) * 9)
            tom = 4.6 - (u + 0.38) * 2.6 + can * 0.55 + (n[y, x] - 0.5) * 2
            if (y - topo) % 26 == 0:
                tom -= 2
            elif (y - topo) % 26 == 1:
                tom += 0.8
            t.ponto(x, y, "pedra", tom)
        if quebrada:
            for y in range(int(corte) - 4, int(corte)):
                t.ponto(x, y, "pedra", 6.3 - (u > 0.5))
    if not quebrada:
        _bloco(t, cx - raio - 4, topo - 2, raio * 2 + 8, 8, r, tom=4.4, topo=0)
        _bloco(t, cx - raio - 7, topo - 11, raio * 2 + 14, 10, r, tom=4.6, topo=6)
    m = t.a & (n > 0.5)
    yy = np.mgrid[0:H, 0:W][0]
    _musgo(t, m & ((yy < topo + 22) | (yy > pe - 22)), r, 0.62)
    t.contorno("pedra", 0)
    grama_no_pe(t, cx, pe, raio + 6, r, 0.9)
    return {"camadas": [t], "pe": pe - 3, "cx": cx, "tipo": "fixo", "colisao": raio + 6, "sombra": (raio + 9, 8)}


def coluna_caida(semente, larg=92):
    r = rng(semente)
    raio = 12
    W, H = larg + 24, raio * 2 + 28
    t = Tela(W, H)
    cy = 10 + raio
    x = 12
    while x < 12 + larg - 10:
        w = int(r.integers(20, 30))
        d = r.uniform(-1.5, 1.5)
        for yy in range(-raio, raio + 1):
            v = yy / raio
            can = math.cos(math.asin(max(-1, min(1, v))) * 9)
            for xx in range(w - 2):
                tom = 4.8 - (v + 0.35) * 2.7 + can * 0.5 + r.normal(0, 0.25)
                if xx == 0:
                    tom += 1
                if xx >= w - 4:
                    tom -= 1.2
                t.ponto(x + xx, cy + d + yy, "pedra", tom)
        x += w
    yy = np.mgrid[0:H, 0:W][0]
    _musgo(t, t.a & (yy < cy), r, 0.45)
    t.contorno("pedra", 0)
    pe = cy + raio
    grama_no_pe(t, W / 2, pe, larg * 0.48, r, 0.8)
    return {"camadas": [t], "pe": pe - 3, "cx": W / 2, "tipo": "fixo", "ret": (larg, 18), "sombra": (larg * 0.5, 9)}


def obelisco(semente=1, alt=150):
    """Pedra-guardiã do Santuário: monólito rachado com runas ainda acesas."""
    r = rng(semente)
    W, H = 104, alt + 50
    t = Tela(W, H)
    cx, pe = W / 2, H - 14
    for i, (lw, lh) in enumerate([(84, 11), (66, 10), (52, 8)]):
        y = pe - 11 * (i + 1) + (0 if i < 2 else 1)
        x = cx - lw / 2
        while x < cx + lw / 2 - 2:
            w = min(int(r.integers(14, 24)), int(cx + lw / 2 - x))
            _bloco(t, x, y, w, lh, r, tom=3.8 + r.uniform(-0.4, 0.4), topo=7)
            x += w
    base = pe - 33
    topo = base - (alt - 34)
    n = ruido(H, W, 11, r, 3)
    for y in range(int(topo), int(base) + 1):
        k = (y - topo) / (base - topo)
        meia = 13 + 8 * k
        if k < 0.13:
            meia *= 0.25 + k / 0.13 * 0.75
        aresta = cx + 4 + 2 * k
        for x in range(int(cx - meia), int(cx + meia) + 1):
            esq = x < aresta
            tom = (4.9 if esq else 2.5) + (n[y, x] - 0.5) * 2.4 - k * 0.7
            if abs(x - aresta) < 1:
                tom = 6.4
            t.ponto(x, y, "pedra", tom)
    # lasca quebrada no alto direito
    for y in range(int(topo) - 2, int(topo) + 30):
        for x in range(W):
            if x - cx > 13 - (30 - (y - topo)) * 0.45 + 1.8 * math.sin(y * 0.9):
                t.a[y, x] = t.a[y, x] and y > topo + 30
    x, y = cx + 9, topo + 32
    while y < base - 12:
        t.ponto(x, y, "pedra", 0)
        t.ponto(x + 1, y, "pedra", 4.5)
        x += r.integers(-1, 2)
        y += 1
    # runas
    glifos = [["#..#", "#..#", ".##.", "..#.", "..#."], ["###.", "#...", "####", "...#", ".###"],
              [".#..", "###.", "#.#.", "###.", ".#.."], ["#...", "##..", "#.#.", "#..#", "#..#"], [".##.", "#..#", "#..#", ".##.", "#..#"]]
    for i, g in enumerate(glifos):
        gx, gy = int(cx - 9), int(topo + 30 + i * 15)
        for a, ln in enumerate(g):
            for b, c in enumerate(ln):
                if c == "#":
                    t.ret(gx + b * 2, gy + a * 2, 2, 2, "runa", 3 if (a + b) % 3 else 4)
                    t.ponto(gx + b * 2 + 2, gy + a * 2 + 2, "runa", 0)
    yy = np.mgrid[0:H, 0:W][0]
    _musgo(t, t.a & (yy > base - 20), r, 0.42)
    t.contorno("pedra", 0)
    grama_no_pe(t, cx, pe, 42, r, 0.7)
    return {"camadas": [t], "pe": pe - 6, "cx": cx, "tipo": "fixo", "ret": (84, 26), "sombra": (48, 13)}


def toco(semente=1, larg=30):
    r = rng(semente)
    W, H = larg + 26, 44
    t = Tela(W, H)
    cx, pe = W / 2, 34
    topo = 14
    for y in range(topo, pe + 1):
        k = (y - topo) / (pe - topo)
        meia = larg / 2 * (0.92 + 0.36 * k ** 3)
        for x in range(int(cx - meia), int(cx + meia) + 1):
            u = (x - cx) / meia
            curva = 4 * (1 - u * u)
            if y > pe - 4 + curva:
                continue
            tom = 3.8 - (u + 0.35) * 2 + (0.9 if math.sin(x * 1.9 + math.sin(y * .3)) > 0.7 else -0.4)
            t.ponto(x, y, "madeira", tom)
    ry = 6.5
    for y in range(int(topo - ry), int(topo + ry) + 1):
        for x in range(int(cx - larg / 2), int(cx + larg / 2) + 1):
            d = math.hypot((x - cx) / (larg / 2), (y - topo) / ry)
            if d <= 1:
                t.ponto(x, y, "madeira", 2 if d > 0.88 else (6.4 if int(d * 9 + .4) % 2 else 5.3))
    t.linha(cx, topo, cx + larg * 0.3, topo + 3, "madeira", 3)
    _musgo(t, t.a & (np.mgrid[0:H, 0:W][1] < cx), r, 0.4)
    t.contorno("madeira", 0)
    grama_no_pe(t, cx, pe - 1, larg * 0.6, r, 1)
    return {"camadas": [t], "pe": pe - 2, "cx": cx, "tipo": "fixo", "colisao": larg * 0.5, "sombra": (larg * 0.6, 7)}


def tronco_caido(semente=1, larg=96):
    r = rng(semente)
    raio = 11
    W, H = larg + 30, 48
    t = Tela(W, H)
    x0, cy = 12, 22
    for x in range(larg):
        for v in range(-raio, raio + 1):
            u = v / raio
            est = math.sin(v * 2.1 + math.sin(x * 0.13) * 1.6) + 0.5 * math.sin(x * 0.5 + v)
            t.ponto(x0 + x, cy + v + math.sin(x * 0.04) * 1.5, "madeira", 4.0 - (u + 0.35) * 2.2 + (0.9 if est > 0.9 else -0.9 if est < -0.9 else 0))
    ex = x0 + larg
    for y in range(-raio, raio + 1):
        for x in range(-5, 6):
            d = math.hypot(x / 5, y / raio)
            if d <= 1:
                t.ponto(ex + x, cy + y - 0.5, "madeira", 2 if d > 0.86 else (6.2 if int(d * 8) % 2 else 5))
    t.ret(x0 + 26, cy - raio - 7, 6, 10, "madeira", 3)
    t.ret(x0 + 26, cy - raio - 8, 6, 2, "madeira", 6)
    yy = np.mgrid[0:H, 0:W][0]
    _musgo(t, t.a & (yy < cy - 3), r, 0.42)
    for i in range(4):  # cogumelos
        x, y = x0 + 44 + i * 6 + r.integers(-1, 2), cy + 3 + r.integers(-3, 4)
        t.ret(x, y, 5, 2, "telha", 5)
        t.ret(x + 1, y - 1, 3, 1, "telha", 6)
        t.ret(x + 1, y + 2, 2, 2, "bruma", 5)
    t.contorno("madeira", 0)
    pe = cy + raio + 1
    grama_no_pe(t, W / 2, pe, larg * 0.5, r, 0.9)
    return {"camadas": [t], "pe": pe - 2, "cx": W / 2, "tipo": "fixo", "ret": (larg, 16), "sombra": (larg * 0.52, 8)}


# ------------------------------------------------------------------ madeira
def _tabua(t, x, y, w, h, r, tom=4.0, vertical=False, rampa="madeira"):
    x, y, w, h = int(x), int(y), int(w), int(h)
    yy, xx = np.mgrid[0:h, 0:w]
    ao, tr = (yy, xx) if vertical else (xx, yy)
    fase = r.uniform(0, 9)
    veio = np.sin(tr * 2.4 + np.sin(ao * 0.17 + fase) * 1.4 + fase)
    t.campo(x, y, np.ones((h, w), bool), rampa, tom + np.where(veio > 0.75, -0.9, np.where(veio < -0.85, 0.6, 0)))
    t.ret(x, y, w, 1, rampa, tom + 1.2)
    t.ret(x, y, 1, h, rampa, tom + 0.8)
    t.ret(x, y + h - 1, w, 1, rampa, tom - 1.7)
    t.ret(x + w - 1, y, 1, h, rampa, tom - 1.4)


def cerca(semente=1, larg=64, quebrada=False):
    r = rng(semente)
    W, H = larg + 12, 50
    t = Tela(W, H)
    pe = 42
    for y in (15, 26):
        if quebrada and y == 15:
            _tabua(t, 6, y, larg * 0.45, 5, r, 4.4)
            t.linha(6 + larg * 0.45, y + 2, 6 + larg * 0.62, y + 14, "madeira", 4, 4)
        else:
            _tabua(t, 4, y + r.integers(-1, 2), larg + 4, 5, r, 4.4)
    for x in (8, 8 + larg // 2, larg + 1 - 6):
        a = int(r.integers(0, 4))
        _tabua(t, x, 9 + a, 7, pe - 8 - a, r, 4.6, True)
        t.ret(x + 1, 7 + a, 5, 2, "madeira", 6)
        t.ret(x, pe - 7, 7, 7, "madeira", 2)
    t.contorno("madeira", 0)
    grama_no_pe(t, W / 2, pe - 3, larg * 0.5, r, 0.9)
    return {"camadas": [t], "pe": pe - 2, "cx": W / 2, "tipo": "fixo", "ret": (larg, 7), "baixo": True, "sombra": (larg * 0.5, 4)}


def cerca_vertical(semente=1, comp=64):
    r = rng(semente)
    W, H = 24, comp + 46
    t = Tela(W, H)
    cx = 12
    pe = H - 6
    n = max(2, comp // 32 + 1)
    for k in range(n):
        y = pe - comp + k * comp // (n - 1)
        if k:
            t.ret(cx - 2, y - comp // (n - 1) - 24, 5, comp // (n - 1), "madeira", 3)
            t.ret(cx - 2, y - comp // (n - 1) - 24, 1, comp // (n - 1), "madeira", 5)
            t.ret(cx + 2, y - comp // (n - 1) - 24, 1, comp // (n - 1), "madeira", 1)
        _tabua(t, cx - 5, y - 32, 9, 32, r, 4.6, True)
        t.ret(cx - 4, y - 35, 7, 4, "madeira", 6)
        t.ret(cx - 5, y - 31, 9, 1, "madeira", 2)
        t.ret(cx - 5, y - 6, 9, 6, "madeira", 2)
    t.contorno("madeira", 0)
    grama_no_pe(t, cx, pe - 3, 8, r, 0.9)
    return {"camadas": [t], "pe": pe - 2, "cx": cx, "tipo": "fixo", "ret": (9, comp + 4), "baixo": True, "sombra": (7, 4)}


def placa(semente=1):
    r = rng(semente)
    t = Tela(64, 72)
    pe = 62
    _tabua(t, 28, 12, 7, 50, r, 4.2, True)
    t.ret(29, 10, 5, 2, "madeira", 6)
    for y, d in ((16, 1), (31, -1)):
        x0 = 12 if d > 0 else 8
        _tabua(t, x0, y, 40, 11, r, 5.0)
        for i in range(6):
            x = x0 + 40 + i if d > 0 else x0 - 1 - i
            t.ret(x, y + i, 1, 11 - 2 * i, "madeira", 5 if d > 0 else 6)
        for i in range(5):
            if i != 2:
                t.ret(x0 + 8 + i * 5, y + 4, 3, 3, "madeira", 1)
        t.ponto(30, y + 2, "pedra", 6)
        t.ponto(30, y + 8, "pedra", 6)
    t.contorno("madeira", 0)
    grama_no_pe(t, 31.5, pe - 1, 9, r, 1.6)
    return {"camadas": [t], "pe": pe - 2, "cx": 31.5, "tipo": "fixo", "colisao": 7, "baixo": True, "sombra": (14, 5)}


def lampiao(semente=1):
    r = rng(semente)
    t = Tela(44, 88)
    pe = 78
    _tabua(t, 14, 14, 6, 64, r, 3.9, True)
    _tabua(t, 12, 14, 24, 4, r, 4.2)
    t.linha(18, 27, 27, 17, "madeira", 2, 3)
    t.ret(31, 18, 1, 5, "pedra", 1)
    t.ret(27, 23, 9, 2, "pedra", 2)
    t.ret(28, 25, 7, 9, "fogo", 3)
    t.ret(30, 27, 3, 5, "fogo", 5)
    t.ret(28, 25, 1, 9, "pedra", 1)
    t.ret(34, 25, 1, 9, "pedra", 1)
    t.ret(27, 34, 9, 2, "pedra", 1)
    t.contorno("madeira", 0)
    grama_no_pe(t, 17, pe - 1, 8, r, 1.5)
    return {"camadas": [t], "pe": pe - 2, "cx": 17, "tipo": "fixo", "colisao": 6, "baixo": True, "sombra": (9, 4)}


def caixote(semente=1, lado=28):
    r = rng(semente)
    W = lado + 12
    t = Tela(W, lado + 26)
    x, topo = 6, 14
    h = lado - 5
    _tabua(t, x, topo - 9, lado, 10, r, 5.3)
    t.ret(x + 3, topo - 6, lado - 6, 1, "madeira", 3)
    t.ret(x + 3, topo - 3, lado - 6, 1, "madeira", 3)
    for i in range(4):
        _tabua(t, x, topo + i * h / 4, lado, math.ceil(h / 4), r, 3.7 + r.uniform(-.3, .3))
    t.linha(x + 4, topo + h - 5, x + lado - 5, topo + 4, "madeira", 5, 4)
    t.linha(x + 5, topo + h - 3, x + lado - 3, topo + 5, "madeira", 2, 1)
    for a in (x, x + lado - 5):
        _tabua(t, a, topo, 5, h, r, 4.7, True)
    _tabua(t, x, topo, lado, 4, r, 4.9)
    _tabua(t, x, topo + h - 4, lado, 4, r, 4.1)
    for a in (x + 2, x + lado - 3):
        for b in (topo + 2, topo + h - 3):
            t.ponto(a, b, "pedra", 6)
    t.contorno("madeira", 0)
    pe = topo + h
    grama_no_pe(t, W / 2, pe - 1, lado * 0.5, r, 0.6)
    return {"camadas": [t], "pe": pe - 2, "cx": W / 2, "tipo": "fixo", "ret": (lado, 14), "baixo": True, "sombra": (lado * 0.6, 6)}


def barril(semente=1):
    r = rng(semente)
    t = Tela(38, 48)
    cx, topo, pe = 19, 11, 40
    for y in range(topo, pe + 1):
        k = (y - topo) / (pe - topo)
        meia = 11 + 2.6 * math.sin(k * math.pi)
        for x in range(int(cx - meia), int(cx + meia) + 1):
            u = (x - cx) / meia
            if y > pe - 3 + 3 * (1 - u * u):
                continue
            aro = 0.14 < k < 0.24 or 0.72 < k < 0.82
            if aro:
                t.ponto(x, y, "pedra", 3.6 - (u + 0.35) * 2.6)
            else:
                t.ponto(x, y, "madeira", 4.6 - (u + 0.35) * 2.2 - (1.3 if (x * 10) % 50 == 0 else 0))
    for y in range(-5, 6):
        for x in range(-11, 12):
            d = math.hypot(x / 11, y / 4.6)
            if d <= 1:
                t.ponto(cx + x, topo + y, "madeira", 2.5 if d > 0.84 else (5.8 if (x + 20) % 5 else 4.3))
    t.contorno("madeira", 0)
    grama_no_pe(t, cx, pe - 2, 12, r, 0.8)
    return {"camadas": [t], "pe": pe - 3, "cx": cx, "tipo": "fixo", "colisao": 13, "baixo": True, "sombra": (15, 6)}


def saco(semente=1):
    r = rng(semente)
    t = Tela(36, 36)
    yy, xx = np.mgrid[0:36, 0:36]
    m = ((xx - 17) / 12.5) ** 2 + ((yy - 20) / 10.5) ** 2 < 1
    m &= yy < 29
    g = ruido(36, 36, 8, r, 2)
    t.campo(0, 0, m, "couro", 4.6 - (xx - 13) / 12 * 1.9 - (yy - 18) / 11 * 1.3 + (g - .5) * 2)
    t.ret(13, 6, 8, 5, "couro", 5)
    t.ret(17, 6, 4, 5, "couro", 3)
    t.ret(13, 10, 8, 2, "pano", 3)
    t.contorno("couro", 0)
    grama_no_pe(t, 17, 28, 11, r, 0.8)
    return {"camadas": [t], "pe": 27, "cx": 17, "tipo": "fixo", "colisao": 11, "baixo": True, "sombra": (13, 5)}


def poco(semente=1):
    r = rng(semente)
    t = Tela(84, 104)
    cx, pe = 42, 92
    for y in range(-12, 13):  # borda de cima
        for x in range(-27, 28):
            d = math.hypot(x / 27, y / 11)
            if d <= 1:
                if d < 0.72:
                    t.ponto(cx + x, 64 + y, "agua", 0 if y < 1 else 2)
                else:
                    a = math.atan2(y / 11, x / 27)
                    t.ponto(cx + x, 64 + y, "pedra", 3 if int((a + 4) * 3.2 * 2) % 5 == 0 else 6 - (d > 0.93))
    for f in range(3):
        for x in range(-27, 28):
            u = x / 27
            yb = 64 + 11 * math.sqrt(1 - u * u) + f * 7
            jun = int((math.asin(u) * 9 + (f % 2) * 0.8 + 20) * 1.0 * 1.6) % 3 == 0
            for j in range(7):
                tom = 4.5 - (u + 0.35) * 2.2 + r.normal(0, 0.35) - (1.8 if j == 6 else 0) + (0.9 if j == 0 else 0) - (0.9 if jun and j < 6 else 0)
                t.ponto(cx + x, yb + j, "pedra", tom)
    tr = Tela(84, 104)
    for x in (17, 61):
        _tabua(tr, x, 28, 6, 40, r, 4.3, True)
    _tabua(tr, 20, 34, 44, 5, r, 3.6)
    t.linha(42, 38, 42, 60, "couro", 5)
    t.colar(tr, 0, 0)
    t.ret(38, 50, 9, 8, "madeira", 4)
    t.ret(38, 52, 9, 1, "pedra", 4)
    for i in range(22):  # telhadinho
        meia = 17 + i * 0.82
        for x in range(int(cx - meia), int(cx + meia) + 1):
            f = i // 6
            tom = 4.3 - (i % 6 == 5) * 2 + (i % 6 == 0) * 1 - ((x + f * 4) % 8 == 0) * 1.4 - (x - cx) / meia * 0.7
            t.ponto(x, 8 + i, "telha", tom)
    t.contorno("pedra", 0)
    grama_no_pe(t, cx, pe + 2, 26, r, 0.9)
    return {"camadas": [t], "pe": pe - 4, "cx": cx, "tipo": "fixo", "colisao": 27, "sombra": (32, 11)}


def _telhado(t, x0, y0, larg, alt, r, rampa, inclin=0.10, fiada=8, quebra=0.0):
    """Água do telhado voltada para a câmera, em fiadas de telhas de madeira."""
    n = ruido(alt, larg + 40, 26, r, 2)
    for i in range(alt):
        k = i / alt
        meia = larg / 2 * (1 - inclin * (1 - k))
        f = i // fiada
        s = i % fiada
        for x in range(int(x0 + larg / 2 - meia), int(x0 + larg / 2 + meia) + 1):
            tw = 9
            col = (x + (f % 2) * 4 + f * 3)
            c = col // tw
            var = ((c * 7919 + f * 104729) % 17) / 17 - 0.5
            tom = 4.0 + var * 1.5 - k * 0.7 + (n[i, min(x - int(x0) + 10, larg + 39)] - 0.5) * 1.8 - (x - x0) / larg * 0.8
            dente = ((c * 31 + f * 17) % 3)
            if s >= fiada - 1 - (dente == 0):
                tom -= 2.1
            elif s == 0:
                tom += 0.2
            elif s == fiada - 3 - (dente == 0):
                tom += 0.9
            if col % tw == 0:
                tom -= 1.5
            t.ponto(x, y0 + i, rampa, max(0.6, tom))


def _janela(t, x, y, r, w=22, h=22, acesa=True, floreira=True):
    _tabua(t, x - 8, y, 7, h, r, 3.6, True, "runa" if False else "madeira")
    _tabua(t, x + w + 1, y, 7, h, r, 3.2, True)
    _tabua(t, x - 2, y - 2, w + 4, h + 4, r, 3.0)
    for j in range(h - 2):
        for i in range(w - 2):
            if acesa:
                tom = 3.4 - abs(i - w / 2 + 1) / w * 1.7 - j / h * 0.9
                t.ponto(x + 1 + i, y + 1 + j, "fogo", tom)
            else:
                t.ponto(x + 1 + i, y + 1 + j, "agua", 1 + ((i + j) % 9 < 2) * 2)
    t.ret(x + w / 2 - 1, y, 2, h, "madeira", 2)
    t.ret(x, y + h / 2 - 1, w, 2, "madeira", 2)
    t.ret(x + 1, y + 1, w - 2, 1, "madeira", 1)
    if floreira:
        _tabua(t, x - 3, y + h + 1, w + 6, 6, r, 4.0)
        tufos = [(x + i * 5 + 1, y + h, 4.5) for i in range(int(w / 5) + 1)]
        folhagem(t, tufos, "carvalho", r, (x + w / 2, y + h, w, 8), FOLHINHAS, dens=0.4, base=1, faixa=5)
        for i in range(7):
            c = ["flor_rosa", "flor_branca", "flor_amarela"][i % 3]
            fx, fy = x + r.integers(-2, w + 2), y + h - r.integers(-1, 5)
            t.ret(fx, fy, 2, 2, c, 1)
            t.ponto(fx, fy, c, 2)


def casa(semente=1, larg=176, telha="telha", porta=0.5, janelas=(0.2, 0.82), chamine=0.78, empena=True):
    """Cabana enxaimel. A porta (abertura de 34x66) comporta um herói de 64 px de arte."""
    r = rng(semente)
    beiral = 12
    W = larg + 2 * beiral + 20
    par, tel = 78, 92
    H = 26 + tel + par + 24
    t = Tela(W, H)
    x0 = 10 + beiral
    ytel = 26
    ypar = ytel + tel - 8
    pe = ypar + par
    # parede
    g = ruido(par, larg, 18, r, 3)
    yy = np.mgrid[0:par, 0:larg][0]
    xx = np.mgrid[0:par, 0:larg][1]
    tom = 4.2 + (g - 0.5) * 1.9 - xx / larg * 0.7
    tom = tom - np.where(yy < 15, 1.7, np.where(yy < 21, 0.9, 0))  # sombra do beiral
    t.campo(x0, ypar, np.ones((par, larg), bool), "reboco", tom)
    for _ in range(5):  # reboco caído mostrando pedra
        cx, cy = r.integers(8, larg - 20), r.integers(34, par - 22)
        for a in range(3):
            _bloco(t, x0 + cx + a * 7 - (a % 2) * 2, ypar + cy + (a % 2) * 5, 8, 5, r, "couro", 4.2)
    # vigas
    for k in (0, 0.33, 0.66, 1):
        _tabua(t, x0 + k * (larg - 8), ypar, 8, par, r, 2.6 if k else 3.2, True)
    _tabua(t, x0, ypar + 8, larg, 6, r, 2.2)
    _tabua(t, x0, ypar + 44, larg, 5, r, 2.9)
    for k0, k1, d in ((0.04, 0.32, 1), (0.70, 0.98, -1)):
        xa, xb = x0 + k0 * larg, x0 + k1 * larg
        t.linha(xa if d > 0 else xb, ypar + 48, xb - 2 if d > 0 else xa + 6, ypar + par - 14, "madeira", 2, 5)
        t.linha(xa if d > 0 else xb, ypar + 46, xb - 2 if d > 0 else xa + 6, ypar + par - 16, "madeira", 4, 1)
    # alicerce de pedra
    for f in range(2):
        x = x0 - 2 - f * 4
        while x < x0 + larg + 2:
            w = int(min(r.integers(11, 20), x0 + larg + 2 - max(x, x0 - 2)))
            _bloco(t, max(x, x0 - 2), pe - 7 * (f + 1), w, 7, r, tom=3.5 + r.uniform(-0.7, 0.7))
            x = max(x, x0 - 2) + w
    # janelas
    for k in janelas:
        _janela(t, x0 + k * larg - 11, ypar + 21, r)
    # porta
    pw, ph = 36, 67
    px, py = int(x0 + porta * larg - pw / 2), int(pe - ph + 2)
    _tabua(t, px - 6, py - 6, pw + 12, 7, r, 3.6)
    _tabua(t, px - 6, py, 6, ph - 1, r, 3.8, True)
    _tabua(t, px + pw, py, 6, ph - 1, r, 3.0, True)
    for i in range(4):
        _tabua(t, px + i * pw / 4, py, pw / 4, ph - 3, r, 4.2 - i * 0.25, True, "couro")
    t.ret(px, py, pw, 5, "couro", 1)
    for b in (py + 13, py + ph - 18):
        t.ret(px, b, pw - 8, 4, "pedra", 1)
        t.ret(px, b, pw - 8, 1, "pedra", 4)
    t.ret(px + pw - 9, py + 34, 4, 4, "fogo", 3)
    t.ret(px + pw - 9, py + 34, 2, 2, "fogo", 4)
    _bloco(t, px - 5, pe - 1, pw + 10, 6, r, tom=4.4, topo=5)
    _bloco(t, px - 9, pe + 5, pw + 18, 5, r, tom=4.0, topo=4)
    # telhado
    _telhado(t, x0 - beiral, ytel, larg + 2 * beiral, tel, r, telha)
    _tabua(t, x0 - beiral, ytel + tel - 1, larg + 2 * beiral, 5, r, 3.0)
    _tabua(t, x0 - beiral + 8, ytel - 4, larg + 2 * beiral - 17, 7, r, 4.6)
    if empena:  # frontão sobre a porta
        mx = px + pw / 2
        ga = 50
        yb = ytel + tel + 6
        for i in range(ga):
            m2 = (i + 1) * 0.92
            y = yb - ga + i
            for x in range(int(mx - m2), int(mx + m2) + 1):
                dd = m2 - abs(x - mx)
                if dd < 7:
                    e = x < mx
                    t.ponto(x, y, telha, (5.4 if e else 2.8) - (2 if 5 < dd else 0) - ((i // 2) % 4 == 0) * 0.9)
                else:
                    t.ponto(x, y, "reboco", 4.0 - (dd < 11) * 1.4 - (x > mx) * 0.4)
        _tabua(t, mx - 34, yb - 7, 68, 6, r, 3.2)
        _tabua(t, mx - 3, yb - ga + 12, 6, ga - 18, r, 3.0, True)
        for y in range(-7, 8):
            for x in range(-7, 8):
                if math.hypot(x, y) < 7.4:
                    t.ponto(mx + x, yb - 20 + y, "madeira" if math.hypot(x, y) > 5 or x == 0 or y == 0 else "fogo", 2 if math.hypot(x, y) > 5 or x == 0 or y == 0 else 3)
        # vão da porta volta a aparecer sob o frontão
    # chaminé
    cx = int(x0 + chamine * larg)
    for f in range(6):
        x = cx - (f % 2) * 3
        for w in (12, 14):
            xa, xb = max(cx, x), min(cx + 24, x + w)
            _bloco(t, xa, 6 + f * 8, xb - xa, 8, r, tom=3.8 + r.uniform(-.6, .6), topo=5 if f == 0 else 0)
            x += w
    t.ret(cx + 5, 2, 14, 4, "pedra", 0)
    # musgo no telhado
    mm = np.zeros((H, W), bool)
    mm[ytel + 30:ytel + tel - 4, :] = True
    n = ruido(H, W, 22, r, 3)
    m = mm & t.a & (n > 0.76) & (np.mgrid[0:H, 0:W][1] < x0 + larg * 0.35)
    _musgo(t, m, r, 0.9)
    t.contorno(telha, 0)
    # trepadeira no canto
    tuf = [(x0 + larg - 6 + r.normal(0, 5), pe - 6 - k * 7, 9 - k * 0.45) for k in range(12)]
    folhagem(t, tuf, "carvalho", r, (x0 + larg - 6, pe - 40, 26, 50), FOLHINHAS, dens=0.4, base=0.8, faixa=5.4)
    grama_no_pe(t, x0 + larg * porta / 2 - 8, pe, larg * porta * 0.42, r, 0.9)
    grama_no_pe(t, x0 + larg * (1 + porta) / 2 + 8, pe, larg * (1 - porta) * 0.42, r, 0.9)
    return {"camadas": [t], "pe": pe - 1, "cx": x0 + larg / 2, "tipo": "casa", "ret": (larg + 4, 74), "sombra": (larg * 0.56, 16),
            "fumaca": (cx + 12, 2), "porta": (px + pw / 2, pe), "luzes": [(x0 + k * larg, ypar + 32) for k in janelas]}


# ------------------------------------------------------------------ acampamento goblin
def tenda(semente=1, larg=118, rampa="couro"):
    r = rng(semente)
    W, H = larg + 30, 112
    t = Tela(W, H)
    cx, pe, topo = W / 2, 98, 22
    for s in (-1, 1):
        t.linha(cx + s * 3, topo + 4, cx - s * 8, topo - 13, "madeira", 4 if s > 0 else 3, 3)
    n = ruido(H, W, 20, r, 3)
    for y in range(topo, pe + 1):
        k = (y - topo) / (pe - topo)
        meia = larg / 2 * (0.06 + 0.94 * k ** 0.88)
        for x in range(int(cx - meia), int(cx + meia) + 1):
            u = (x - cx) / meia
            if y > pe - 6 * abs(u) ** 2 + 1:
                continue
            tom = 4.8 - (u + 0.5) * 2.4 + (n[y, x] - 0.5) * 2.6 - k * 0.4
            tom -= 1.2 if abs(math.sin(u * 7.5)) < 0.09 else 0
            t.ponto(x, y, rampa, tom)
    # remendos
    for _ in range(5):
        x, y = cx + r.uniform(-0.6, 0.6) * larg / 2, r.uniform(0.5, 0.8) * (pe - topo) + topo
        w, h = r.integers(9, 16), r.integers(8, 13)
        t.ret(x, y, w, h, "pano", r.integers(2, 4))
        for i in range(0, w, 3):
            t.ponto(x + i, y, "bruma", 5)
            t.ponto(x + i, y + h - 1, "bruma", 4)
    # abertura
    for y in range(topo + 26, pe + 1):
        k = (y - topo - 26) / (pe - topo - 26)
        m = 17 * k ** 0.8
        t.ret(cx - m, y, 2 * m, 1, "couro", 0)
        t.ret(cx - m - 4, y, 4, 1, rampa, 6)
        t.ret(cx + m, y, 4, 1, rampa, 2)
    # crânio pendurado
    t.ret(cx - 5, topo + 10, 10, 8, "bruma", 5)
    t.ret(cx - 3, topo + 18, 6, 3, "bruma", 4)
    t.ret(cx - 5, topo + 10, 7, 2, "bruma", 6)
    t.ret(cx - 3, topo + 13, 2, 3, "bruma", 0)
    t.ret(cx + 1, topo + 13, 2, 3, "bruma", 0)
    t.linha(cx - 5, topo + 11, cx - 12, topo + 4, "bruma", 5, 2)
    t.linha(cx + 5, topo + 11, cx + 12, topo + 4, "bruma", 3, 2)
    t.contorno("couro", 0)
    grama_no_pe(t, cx - larg * 0.3, pe - 4, larg * 0.18, r, 1)
    grama_no_pe(t, cx + larg * 0.3, pe - 4, larg * 0.18, r, 1)
    return {"camadas": [t], "pe": pe - 4, "cx": cx, "tipo": "fixo", "ret": (larg - 10, 42), "sombra": (larg * 0.52, 12)}


def palicada(semente=1, larg=84):
    r = rng(semente)
    W, H = larg + 20, 82
    t = Tela(W, H)
    pe = 70
    n = larg // 11
    for i in range(n):
        x = 10 + i * 11
        a = int(r.integers(0, 12))
        inc = r.integers(-1, 2)
        for y in range(10 + a, pe + 1):
            k = (y - 10 - a)
            meia = min(5, 0.5 + k * 0.45)
            dx = inc * (pe - y) / 22
            for q in range(int(-meia), int(meia) + 1):
                u = q / 5
                t.ponto(x + 5 + q + dx, y, "madeira", (6 if k < 11 else 4.1) - (u + 0.3) * 2 + (0.8 if math.sin(q * 2 + y * 0.1 + i) > .8 else 0))
    for y in (34, 52):
        t.ret(9, y, larg - 4, 4, "couro", 4)
        t.ret(9, y, larg - 4, 1, "couro", 6)
        t.ret(9, y + 3, larg - 4, 1, "couro", 2)
        for x in range(12, larg, 11):
            t.linha(x, y - 1, x + 4, y + 4, "couro", 6)
    t.contorno("madeira", 0)
    grama_no_pe(t, W / 2, pe, larg * 0.46, r, 0.9)
    return {"camadas": [t], "pe": pe - 2, "cx": W / 2, "tipo": "fixo", "ret": (larg - 4, 10), "sombra": (larg * 0.5, 6)}


def totem(semente=1):
    r = rng(semente)
    t = Tela(60, 96)
    pe = 86
    _tabua(t, 26, 26, 7, 60, r, 3.9, True)
    t.linha(12, 40, 47, 34, "madeira", 4, 4)
    t.linha(12, 39, 47, 33, "madeira", 6, 1)
    for x, c in ((14, "pano"), (42, "couro")):
        for j in range(20):
            t.ret(x - 3 + math.sin(j * .5), 40 + j, max(1, 7 - j * 0.28), 1, c, 4 - (j % 6 == 0))
    yy, xx = np.mgrid[0:24, 0:24]
    m = ((xx - 12) / 10) ** 2 + ((yy - 9) / 9) ** 2 < 1
    m |= (abs(xx - 12) < 6) & (yy > 10) & (yy < 22)
    t.campo(17, 6, m, "bruma", 5.4 - (xx - 9) / 10 * 1.6 - (yy > 17) * 1)
    t.ret(23, 14, 4, 5, "bruma", 0)
    t.ret(31, 14, 4, 5, "bruma", 0)
    t.ponto(24, 16, "fogo", 2)
    t.ponto(32, 16, "fogo", 2)
    t.ret(28, 20, 2, 3, "bruma", 1)
    for x in (25, 28, 31):
        t.ret(x, 25, 1, 3, "bruma", 1)
    for s in (-1, 1):
        for j in range(13):
            t.ret(29 + s * (9 + j * 0.6 + (j > 6) * (6 - j) * 0.5), 14 - j, 3 - (j > 8), 2, "bruma", 6 if s < 0 else 4)
    t.contorno("madeira", 0)
    grama_no_pe(t, 29.5, pe - 1, 9, r, 1.4)
    return {"camadas": [t], "pe": pe - 2, "cx": 29.5, "tipo": "fixo", "colisao": 7, "baixo": True, "sombra": (13, 5)}


def cavalete(semente=1):
    """Suporte com lanças e escudo tosco."""
    r = rng(semente)
    t = Tela(76, 80)
    pe = 68
    for x in (12, 58):
        _tabua(t, x, 30, 6, 38, r, 3.9, True)
    _tabua(t, 8, 36, 60, 5, r, 4.4)
    for x, d in ((22, -4), (33, 2), (47, 5)):
        t.linha(x, pe - 3, x + d, 14, "madeira", 5, 2)
        t.linha(x + 1, pe - 3, x + d + 1, 14, "madeira", 3, 1)
        for j in range(10):
            w = 1 + (min(j, 9 - j) * 0.9)
            t.ret(x + d - w / 2 + 0.5, 5 + j, w, 1, "pedra", 6 if j < 5 else 4)
    yy, xx = np.mgrid[0:26, 0:26]
    d = np.hypot(xx - 12.5, yy - 12.5)
    t.campo(26, 41, d < 12, "madeira", 4.4 - (xx - 9) / 12 * 1.4 - ((xx % 6) == 0) * 1.3)
    t.campo(26, 41, (d < 12.4) & (d > 9.8), "pedra", 4.6 - (xx - 9) / 12 * 2)
    t.campo(26, 41, d < 3.8, "pedra", 5.5 - (xx - 11) * 0.5)
    t.contorno("madeira", 0)
    grama_no_pe(t, 38, pe - 1, 28, r, 0.8)
    return {"camadas": [t], "pe": pe - 2, "cx": 38, "tipo": "fixo", "ret": (54, 12), "baixo": True, "sombra": (30, 6)}


def fogueira(quadros=8):
    saida = []
    for q in range(quadros):
        r = rng(77)
        t = Tela(64, 72)
        cx, pe = 32, 58
        for i in range(12):  # pedras do fundo e da frente em duas passadas
            a = math.pi + (i + 0.5) / 12 * math.pi
            _pedrinha(t, cx + math.cos(a) * 20, pe - 6 + math.sin(a) * 9, r)
        for x0, x1, y in ((18, 44, 2), (46, 20, 3), (24, 40, 6)):
            t.linha(x0, pe - 5 + y / 3, x1, pe - 9 - y / 2, "madeira", 2, 5)
            t.linha(x0, pe - 7 + y / 3, x1, pe - 11 - y / 2, "madeira", 4, 1)
        t.ret(cx - 9, pe - 8, 18, 3, "fogo", 1)
        # chama: campo de calor com ruído periódico
        fase = q / quadros * 2 * math.pi
        for y in range(8, pe - 4):
            k = (pe - 4 - y) / (pe - 12)
            for x in range(cx - 16, cx + 17):
                u = (x - cx - 3.2 * k * math.sin(fase + k * 5)) / 13
                calor = 1.08 - k * 1.05 - abs(u) * (1.0 + 0.7 * k)
                calor += 0.20 * math.sin(x * 0.55 + 2 * fase) * k + 0.17 * math.sin(y * 0.5 + 3 * fase + x * 0.9)
                if calor > 0.10:
                    t.ponto(x, y, "fogo", 0.6 + min(4.6, calor * 5.6))
        for i in range(12):
            a = (i + 0.5) / 12 * math.pi
            _pedrinha(t, cx + math.cos(a) * 20, pe - 5 + math.sin(a) * 9, r)
        saida.append(t)
    return {"quadros": saida, "pe": 58, "cx": 32, "tipo": "fogo", "colisao": 19, "baixo": True, "sombra": (24, 9)}


def _pedrinha(t, x, y, r):
    w, h = int(r.integers(7, 10)), int(r.integers(6, 8))
    yy, xx = np.mgrid[0:h, 0:w]
    m = ((xx - w / 2 + .5) / (w / 2)) ** 2 + ((yy - h / 2 + .5) / (h / 2)) ** 2 <= 1.05
    s = Tela(w + 2, h + 2)
    s.campo(1, 1, m, "pedra", 5.4 - xx / w * 2.4 - yy / h * 2.2)
    s.contorno("pedra", 0)
    t.colar(s, x - w / 2 - 1, y - h / 2 - 1)


def ossos(semente=1):
    r = rng(semente)
    t = Tela(40, 26)
    for x0, y0, x1, y1 in ((6, 16, 20, 11), (12, 9, 25, 18), (22, 17, 34, 13)):
        t.linha(x0, y0, x1, y1, "bruma", 5, 2)
        for x, y in ((x0, y0), (x1, y1)):
            t.ret(x - 1, y - 2, 3, 2, "bruma", 6)
            t.ret(x, y + 1, 2, 2, "bruma", 4)
    t.ret(17, 4, 9, 7, "bruma", 5)
    t.ret(17, 4, 6, 2, "bruma", 6)
    t.ret(19, 7, 2, 2, "bruma", 0)
    t.ret(23, 7, 2, 2, "bruma", 0)
    t.contorno("bruma", 0)
    grama_no_pe(t, 20, 19, 15, r, 0.6)
    return {"camadas": [t], "pe": 18, "cx": 20, "tipo": "fixo", "sombra": (15, 4)}


# ------------------------------------------------------------------ ponte
def ponte(semente=1, larg=176, prof=74):
    """Três peças: tabuleiro (chão), guarda-corpo do fundo e da frente."""
    r = rng(semente)
    W = larg + 20
    piso = Tela(W, prof + 34)
    x = 10
    arco = lambda x: -5 * math.sin((x - 10) / larg * math.pi)
    for px in range(10, 10 + larg):  # viga lateral visível na frente
        y = 8 + prof + arco(px)
        piso.ret(px, y, 1, 9, "madeira", 2)
        piso.ret(px, y, 1, 1, "madeira", 4)
        piso.ret(px, y + 8, 1, 2, "madeira", 0)
    while x < 10 + larg:
        w = int(min(r.integers(8, 12), 10 + larg - x))
        y = 8 + arco(x + w / 2) + r.integers(-1, 2)
        _tabua(piso, x, y, w, prof + r.integers(-1, 3), r, 4.3 + r.uniform(-0.7, 0.7), True, "couro")
        for yy in (6, prof - 8):
            piso.ponto(x + w // 2, y + yy, "pedra", 1)
        x += w
    piso.contorno("madeira", 0)
    pecas = []
    for frente in (False, True):
        t = Tela(W, 52)
        base = 42
        for y0 in (12, 24):
            for px in range(10, 10 + larg):
                y = base - 34 + y0 - 6 + arco(px)
                g = math.sin(px * 0.21) + math.sin(px * 0.07 + y0)
                t.ret(px, y, 1, 5, "madeira", 4.2 + (g > 1.2) * 0.7)
                t.ret(px, y, 1, 1, "madeira", 6)
                t.ret(px, y + 4, 1, 1, "madeira", 2)
        for i in range(5):
            px = 10 + i * (larg - 9) // 4
            y = base - 36 + arco(px + 4)
            _tabua(t, px, y, 9, 37, r, 4.7, True)
            t.ret(px - 1, y - 3, 11, 4, "madeira", 6)
            t.ret(px - 1, y, 11, 1, "madeira", 3)
        t.contorno("madeira", 0)
        pecas.append({"camadas": [t], "pe": base - 1, "cx": W / 2, "tipo": "fixo", "sombra": None})
    return [{"camadas": [piso], "pe": 8 + prof, "cx": W / 2, "tipo": "plano", "sombra": None}, *pecas]


def taboa(semente, quadros=5):
    """Taboas da beira do riacho, com vento."""
    saida = []
    for q in range(quadros):
        r = rng(semente)
        t = Tela(48, 56)
        cx, pe = 24, 48
        v = [-2.4, -0.8, 1.0, 2.8, 4.4][q]
        for i in range(13):
            u = r.uniform(-1, 1)
            comp = r.uniform(22, 38)
            x0, cur = cx + u * 9, u * 6 + r.normal(0, 1.5)
            tom = 3 + r.uniform(0, 2) - u * 0.6
            for j in range(int(comp)):
                s = j / comp
                x = round(x0 + (cur + v) * s * s)
                t.ponto(x, pe - j, "samambaia", tom + s * 1.4)
                if s < 0.5:
                    t.ponto(x + 1, pe - j, "samambaia", tom - 1)
            if i % 4 == 0:
                x = round(x0 + cur + v)
                t.ret(x - 1, pe - comp - 6, 3, 8, "couro", 2)
                t.ret(x - 1, pe - comp - 6, 1, 7, "couro", 4)
        t.contorno("samambaia", 0)
        saida.append(t)
    return {"quadros": saida, "pe": pe - 2, "cx": 24, "tipo": "capim", "sombra": (12, 4)}
