"""Peças dos Campos e Mata do Norte: lavoura, moinho, celeiros, carroças, serraria, pedras antigas e caçadores."""
import math

import numpy as np

from arvores import carvalho, grama_no_pe
from props import _bloco, _janela, _musgo, _tabua, tenda
from props3 import casa_ruina
from util import Tela, rng, ruido


# ------------------------------------------------------------------ lavoura
def _talo(t, x, y, tom):
    """Ouro do trigo: palha escura no pé, amarelo quente na espiga."""
    t.ponto(x, y, "couro" if tom < 3.5 else "flor_amarela", tom if tom < 3.5 else tom - 3.5)


def trigal(semente, larg=104, alt=28, pes=15, laminas=7, abre=1.0):
    """Fileira de trigo maduro: o vento e quem passa a inclinam."""
    saida = []
    for q in range(5):
        r = rng(semente)
        W, H = larg + 24, alt + 16
        pe = alt + 9
        t = Tela(W, H)
        vento = [-3.2, -1.3, 0.8, 2.9, 5.0][q]
        for i in range(pes):
            x = 12 + (i + 0.5) * larg / pes + r.uniform(-2, 2)
            y = pe - r.uniform(0, 4)
            t.ret(x - 4, y - 8, 9, 9, "couro", 2)
            for _ in range(laminas):
                x0, comp, inc = x + r.uniform(-4, 4), alt * r.uniform(0.68, 1.0), r.uniform(-3.5, 3.5) * abre
                claro = r.uniform(-0.3, 0.5)
                for j in range(int(comp)):
                    s = j / comp
                    a, b = round(x0 + (inc + vento * comp / alt) * s ** 1.7), round(y - j)
                    _talo(t, a, b, 2.5 + claro + s * 2)
                    if s < 0.55:
                        t.ponto(a + 1, b, "couro", 2 + claro)
                for j in range(6):  # espiga
                    t.ret(a - (j % 2), b - 3 + j, 2 + (1 < j < 4), 1, "flor_amarela", 2 if j < 3 else 1)
        saida.append(t)
    return {"quadros": saida, "pe": pe, "cx": W / 2, "tipo": "capim", "sombra": (larg * 0.48, 6)}


def seto(semente, larg=66, alt=62):
    """Trigo alto e fechado: a parede do labirinto."""
    p = trigal(semente, larg, alt, 11, 10, 0.8)
    for t in p["quadros"]:  # pé escuro e fechado: vê-se que não dá para atravessar
        pe, r = int(p["pe"]), rng(semente + 1)
        for x in range(11, larg + 14):
            h = 32 + r.integers(0, 12)
            for y in range(pe - h, pe + 1):
                if not t.a[y, x] or r.uniform() < 0.30:
                    t.ponto(x, y, "couro", 1.2 + (y < pe - h * 0.6) + r.uniform(-0.5, 0.8))
        t.contorno("couro", 0)
    return {**p, "ret": (larg - 2, 30), "sombra": (larg * 0.5, 9)}


def restolho(semente, larg=128, alt=64):
    """Chão colhido: carreiras de palha cortada sobre a terra."""
    r = rng(semente)
    t = Tela(larg, alt)
    for y in range(6, alt - 2, 11):
        for x in range(0, larg):
            if r.uniform() < 0.80:
                t.ponto(x, y + 2, "terra", 1.6 + r.uniform(-0.5, 0.6))
            if r.uniform() < 0.5:
                t.ponto(x, y + 3, "terra", 5.5)
        x = 1
        while x < larg - 2:
            if r.uniform() < 0.86:
                tom, h = r.uniform(2.6, 4.2), int(r.integers(3, 7))
                for j in range(h):
                    _talo(t, x + (j > 2) * r.integers(-1, 2), y + 2 - j, tom + j * 0.25)
                t.ponto(x + 1, y + 2, "couro", 2)
            x += int(r.integers(2, 5))
        for _ in range(4):  # palha solta entre as carreiras
            x0 = r.uniform(2, larg - 12)
            t.linha(x0, y + r.uniform(4, 7), x0 + r.uniform(4, 9), y + r.uniform(4, 8), "flor_amarela", r.integers(0, 2))
    return {"camadas": [t], "pe": alt / 2, "cx": larg / 2, "tipo": "plano", "sombra": None}


def arado(semente, larg=128, alt=64):
    """Terra virada em sulcos, à espera da semente."""
    r = rng(semente)
    t = Tela(larg, alt)
    n = ruido(alt, larg, 9, r, 2)
    for y0 in range(4, alt - 6, 12):
        for x in range(larg):
            b = y0 + round((n[y0, x] - 0.5) * 3)
            for k, tom in enumerate((5.2, 4.2, 3.3, 1.8, 0.8, 1.2)):
                if r.uniform() < 0.94:
                    t.ponto(x, b + k, "terra", tom + (n[min(alt - 1, b + k), x] - 0.5) * 2)
    return {"camadas": [t], "pe": alt / 2, "cx": larg / 2, "tipo": "plano", "sombra": None}


def feno(semente=1):
    """Fardo redondo de palha dourada, deitado."""
    r = rng(semente)
    t = Tela(70, 52)
    pe, q = 42, 17
    for x in range(12, 50):  # corpo
        for y in range(-q, q + 1):
            u = y / q
            _talo(t, x, pe - q + y, 4.9 - u * 1.3 + (math.sin(y * 1.3 + math.sin(x * 0.4) * 1.2) > 0.75) * 0.7 - (u > 0.55) * 1.2 + r.uniform(-0.5, 0.5))
    for y in range(-q, q + 1):  # ponta enrolada
        for x in range(-11, 12):
            d = math.hypot(x / 11, y / q)
            if d <= 1:
                _talo(t, 50 + x, pe - q + y, 2.2 if d > 0.92 else 4.9 - (int(d * 7 + math.atan2(y, x) / 6.28) % 2) * 1.6 + r.uniform(-0.3, 0.3))
    for x in (20, 36):
        for y in range(-q, q + 1):
            t.ponto(x + (abs(y) > 14), pe - q + y, "couro", 1.6)
    for _ in range(26):
        x = r.uniform(8, 60)
        t.linha(x, pe + r.uniform(-1, 3), x + r.uniform(-5, 5), pe + r.uniform(-1, 4), "flor_amarela", r.integers(0, 2))
    t.contorno("couro", 0)
    return {"camadas": [t], "pe": pe - 1, "cx": 35, "tipo": "fixo", "ret": (50, 20), "baixo": True, "sombra": (29, 8)}


def meda(semente=1):
    """Monte alto de palha em volta de uma estaca."""
    r = rng(semente)
    t = Tela(96, 108)
    cx, pe = 48, 96
    t.linha(cx + 1, 4, cx, 24, "madeira", 4, 3)
    for y in range(14, pe + 1):
        k = (y - 14) / (pe - 14)
        meia = 38 * math.sin(min(1, k * 1.15) * math.pi / 2) ** 0.8 * (1 if k < 0.88 else 1 - (k - 0.88) * 1.1)
        for x in range(int(cx - meia), int(cx + meia) + 1):
            u = (x - cx) / max(1, meia)
            _talo(t, x, y, 4.9 - (u + 0.2) * 1.5 - k * 0.7 + (math.sin(x * 0.9 + u * y * 0.05) > 0.7) * 0.6 + r.uniform(-0.6, 0.6))
    for _ in range(170):  # fios que escorrem do alto
        k, u = r.uniform(0.05, 0.95), r.uniform(-0.95, 0.95)
        y = 14 + k * (pe - 14)
        x = cx + u * 36 * math.sin(min(1, k * 1.15) * math.pi / 2) ** 0.8
        t.linha(x, y, x + u * 5, y + r.uniform(5, 12), "flor_amarela" if u < 0.3 else "couro", r.integers(1, 3) if u < 0.3 else 3)
    t.contorno("couro", 0)
    grama_no_pe(t, cx, pe - 1, 34, r, 0.8)
    return {"camadas": [t], "pe": pe - 3, "cx": cx, "tipo": "fixo", "ret": (66, 26), "sombra": (42, 11)}


def cascalho(semente):
    """Mancha de rocha solta: desfaz a linha em que a relva encontra a serra."""
    r = rng(semente)
    W, H = 104, 66
    t = Tela(W, H)
    n, fina = ruido(H, W, 16, r, 3), ruido(H, W, 5, r, 2)
    yy, xx = np.mgrid[0:H, 0:W]
    m = np.hypot((xx - W / 2) / (W * 0.40), (yy - H / 2) / (H * 0.40)) + (n - 0.5) * 1.5 < 0.92
    t.campo(0, 0, m, "rocha", 3.4 + (n - 0.5) * 2 + (fina - 0.5) * 1.5)
    t.campo(0, 0, m & ~np.roll(m, -1, 0), "rocha", 1.4)
    for _ in range(16):
        x, y, w = r.uniform(4, W - 10), r.uniform(6, H - 8), int(r.integers(3, 7))
        t.ret(x, y + 1, w, 3, "rocha", 3.4)
        t.ret(x, y, w - 1, 2, "rocha", 5)
        t.ret(x + 1, y + 4, w, 1, "rocha", 1)
    return {"camadas": [t], "pe": H / 2, "cx": W / 2, "tipo": "plano", "sombra": None}


def aboboras(semente, n=5):
    r = rng(semente)
    t = Tela(86, 52)
    for _ in range(60):
        x, y = 43 + r.normal(0, 17), 30 + r.normal(0, 7)
        t.ret(x, y, 4, 3, "samambaia", r.uniform(1, 5))
    for x, y, q in sorted(((r.uniform(16, 70), r.uniform(20, 40), r.uniform(6, 10)) for _ in range(n)), key=lambda p: p[1]):
        for j in range(int(-q * 0.8), int(q * 0.8) + 1):
            for i in range(int(-q), int(q) + 1):
                if (i / q) ** 2 + (j / (q * 0.8)) ** 2 < 1:
                    t.ponto(x + i, y + j, "outono", 4.6 - i / q * 1.2 - j / q * 1.2 - (abs(math.sin(i / q * 4.5)) < 0.25) * 1.1)
        t.ret(x - 1, y - q * 0.8 - 3, 3, 4, "samambaia", 2)
    t.contorno("outono", 0)
    return {"camadas": [t], "pe": 42, "cx": 43, "tipo": "fixo", "ret": (52, 16), "baixo": True, "sombra": (30, 7)}


# ------------------------------------------------------------------ construções
def moinho(semente=3):
    """Moinho de vento: torre caiada, chapéu de telha e quatro pás de pano."""
    r = rng(semente)
    W, H = 250, 300
    t = Tela(W, H)
    cx, pe, topo = 125, 284, 128
    g = ruido(H, W, 18, r, 3)
    for y in range(topo, pe + 1):
        k = (y - topo) / (pe - topo)
        meia = 36 + 20 * k
        for x in range(int(cx - meia), int(cx + meia) + 1):
            u = (x - cx) / meia
            if y > pe - 5 * u * u:
                continue
            t.ponto(x, y, "reboco", 5.0 - (u + 0.35) * 1.9 + (g[y, x] - 0.5) * 2 - (y < topo + 10) * 1.6)
    for f in range(4):  # alicerce
        x = cx - 56 + f
        while x < cx + 54 - f:
            w = int(min(r.integers(10, 18), cx + 55 - f - x))
            _bloco(t, x, pe - 9 * (f + 1) - 2 + int(5 * (1 - ((x - cx) / 56) ** 2)) - 3, w, 9, r, tom=3.6 + r.uniform(-0.6, 0.6))
            x += w
    for _ in range(7):  # reboco caído
        x, y = cx + r.uniform(-30, 22), r.uniform(topo + 20, pe - 60)
        for a in range(3):
            _bloco(t, x + a * 7 - (a % 2) * 3, y + (a % 2) * 6, 8, 6, r, "couro", 4)
    for i in range(52):  # chapéu
        meia = 3 + (i / 52) ** 0.8 * 45
        for x in range(int(cx - meia), int(cx + meia) + 1):
            u = (x - cx) / meia
            t.ponto(x, topo - 40 + i + 3 * (1 - u * u), "telha", 4.6 - (u + 0.3) * 2 - (i % 7 == 6) * 1.6 + ((x + i // 7 * 5) % 9 == 0) * -1.0)
    _janela(t, cx - 10, pe - 104, r, 18, 20, floreira=False)
    px, py = cx - 16, pe - 56
    _tabua(t, px - 5, py - 6, 42, 7, r, 3.4)
    for i in range(4):
        _tabua(t, px + i * 8, py, 8, 55, r, 4.2 - i * 0.3, True, "couro")
    t.ret(px, py, 32, 4, "couro", 1)
    t.ret(px + 25, py + 28, 3, 4, "fogo", 3)
    t.contorno("telha", 0)
    # pás, na frente de tudo
    hx, hy = cx, topo - 4
    pas = Tela(W, H)
    for k in range(4):
        a = math.radians(38 + 90 * k)
        ux, uy = math.cos(a), math.sin(a)
        vx, vy = -uy, ux
        for i in range(22, 112):  # pano entre as ripas
            for j in range(3, 23):
                if (k == 2 and i > 74 and (i * 7 + j * 5) % 11 < 7) or (k == 0 and 40 < i < 58 and j > 9 + (i % 5)):
                    continue  # rasgos
                x, y = hx + ux * i + vx * j, hy + uy * i + vy * j
                ripa = i % 15 < 2 or j > 20 or j < 5
                for ox in (0, 1):
                    pas.ponto(x + ox, y, "madeira" if ripa else "bruma", 4 if ripa else 5.4 - j * 0.05 - (i % 15 < 4) * 0.8)
        pas.linha(hx, hy, hx + ux * 114, hy + uy * 114, "madeira", 2, 5)
        pas.linha(hx - 1, hy - 1, hx + ux * 113 - 1, hy + uy * 113 - 1, "madeira", 5, 2)
    pas.contorno("madeira", 0)
    t.colar(pas, 0, 0)
    for y in range(-8, 9):
        for x in range(-8, 9):
            if math.hypot(x, y) < 8:
                t.ponto(hx + x, hy + y, "madeira", 5 - (x + y) * 0.2 if math.hypot(x, y) < 6.5 else 0)
    grama_no_pe(t, cx, pe - 1, 52, r, 0.8)
    return {"camadas": [t], "pe": pe - 5, "cx": cx, "tipo": "casa", "ret": (104, 56), "sombra": (66, 20), "luzes": [(cx, pe - 94)]}


def celeiro(semente=5, queimado=False):
    """Celeiro de tábuas com telhado de duas quebras. O queimado é só o esqueleto."""
    r = rng(semente)
    W, H = 236, 236
    t = Tela(W, H)
    cx, pe = 118, 218
    meia, base, quebra, cume = 86, pe - 76, pe - 122, pe - 150

    def perfil(x):
        u = abs(x - cx)
        return base - (meia - u) / (meia - 56) * (base - quebra) if u > 56 else quebra - (56 - u) / 56 * (quebra - cume)
    n = ruido(H, W, 20, r, 3)
    fundo = 40
    for x in range(cx - meia - 6, cx + meia + 7):  # telhado que se afasta
        y1 = perfil(min(max(x, cx - meia), cx + meia))
        for y in range(int(y1 - fundo), int(y1) + 1):
            i = y - int(y1 - fundo)
            if queimado and (n[y, x] > 0.47 or i < 6 + n[y, x] * 20):
                if (x - cx) % 26 in (0, 1, 2, 3) and n[y, x] < 0.72:
                    t.ponto(x, y, "rocha", 2 + ((x - cx) % 26 == 0) * 2)
                continue
            tom = 4.2 - (x - cx) / meia * 1.2 - (i % 8 == 7) * 1.7 - ((x + i // 8 * 4) % 9 == 0) * 1.2 + (n[y, x] - 0.5) * 1.6
            t.ponto(x, y, "rocha" if queimado else "ardosia", tom - queimado * 1.4)
    rampa = "rocha" if queimado else "telha"
    for x in range(cx - meia, cx + meia + 1):  # fachada
        for y in range(int(perfil(x)), pe + 1):
            if queimado and n[y, x] > 0.60 - max(0, (pe - y) / 150) * 0.16 and y < pe - 14:
                continue
            tab = (x - cx + meia) % 11
            t.ponto(x, y, rampa, 3.6 - (x - cx) / meia * 0.7 + (tab == 1) * 0.8 - (tab == 0) * 1.7 + (n[y, x] - 0.5) * 1.8 - (y < perfil(x) + 12) * 1.1)
    trave = "rocha" if queimado else "bruma"
    pts = [(cx - meia - 5, base + 8), (cx - 56, quebra), (cx, cume), (cx + 56, quebra), (cx + meia + 5, base + 8)]
    for (a, b), (c, d) in zip(pts, pts[1:]):
        t.linha(a, b, c, d, trave, 3, 6)
        t.linha(a, b - 2, c, d - 2, trave, 5, 2)
    for x in (cx - meia, cx + meia - 6):
        _tabua(t, x, base, 7, pe - base, r, 4 if not queimado else 3, True, trave)
    if queimado:
        for x0, x1, y0, y1 in ((cx - 60, cx - 20, pe - 90, pe), (cx + 64, cx + 26, pe - 100, pe - 4), (cx - 30, cx + 40, pe - 60, pe - 34)):
            t.linha(x0, y0, x1, y1, "rocha", 2, 6)
            t.linha(x0 - 1, y0 - 2, x1 - 1, y1 - 2, "rocha", 5, 1)
        for y in range(pe - 58, pe + 1):  # vão da porta, preto de fuligem
            t.ret(cx - 26, y, 52, 1, "rocha", 0.5)
        for _ in range(46):
            x, y = cx + r.uniform(-1, 1) * meia, pe - r.uniform(0, 1) ** 2 * 110
            if 0 < y < H and t.a[int(y), int(x)]:
                t.ret(x, y, r.integers(1, 4), 1, "fogo", r.integers(0, 3))
        for i in range(12):  # tábuas caídas na frente
            x = cx + r.uniform(-90, 80)
            t.linha(x, pe + r.uniform(-4, 5), x + r.uniform(12, 30), pe + r.uniform(-6, 6), "rocha", r.uniform(2, 4.5), 3)
    else:
        for x in (cx - 34, cx + 1):  # porta dupla com travessas em X
            for i in range(3):
                _tabua(t, x + i * 11, pe - 62, 11, 61, r, 3.4 - i * 0.2, True, "madeira")
            for a, b, c, d in ((x, pe - 60, x + 32, pe - 4), (x + 32, pe - 60, x, pe - 4)):
                t.linha(a, b, c, d, "bruma", 4, 3)
            for y in (pe - 63, pe - 4):
                t.ret(x, y, 33, 4, "bruma", 5)
            for a in (x, x + 30):
                t.ret(a, pe - 63, 3, 62, "bruma", 4 if a == x else 3)
        t.ret(cx - 13, quebra + 2, 26, 26, "bruma", 4)  # janela do feno
        t.ret(cx - 10, quebra + 5, 20, 20, "madeira", 0)
        for _ in range(60):
            x = cx + r.uniform(-10, 8)
            t.linha(x, quebra + 24, x + r.uniform(-3, 3), quebra + 15 + r.uniform(0, 12), "betula", r.uniform(3, 6))
        mm = np.zeros((H, W), bool)
        mm[:quebra] = True
        _musgo(t, mm & t.a, r, 0.30)
    t.contorno(rampa, 0)
    grama_no_pe(t, cx, pe, meia, r, 0.7)
    p = {"camadas": [t], "pe": pe - 2, "cx": cx, "tipo": "casa", "ret": (meia * 2, 66), "sombra": (meia * 1.05, 18)}
    if queimado:
        p["brilho"] = ("#ff8a3a", 120, 0.34, 30)
    return p


# ------------------------------------------------------------------ carroças
def _roda(t, x, y, q, r, deitada=1.0):
    for j in range(int(-q * deitada) - 1, int(q * deitada) + 2):
        for i in range(int(-q) - 1, int(q) + 2):
            d = math.hypot(i, j / deitada)
            if d < q and (d > q - 4 or d < 4):
                t.ponto(x + i, y + j, "madeira", 4.8 - (i + j) / q * 1.3 if d < q - 1 else 1.5)
    for k in range(4):
        a = math.pi * k / 4 + 0.3
        t.linha(x - math.cos(a) * (q - 3), y - math.sin(a) * (q - 3) * deitada, x + math.cos(a) * (q - 3), y + math.sin(a) * (q - 3) * deitada, "madeira", 4, 2)


def carroca(semente=1, estado="inteira"):
    """Carroça de colheita: inteira, coberta ou tombada."""
    r = rng(semente)
    W, H = 168, 120
    t = Tela(W, H)
    pe = 104
    if estado == "tombada":
        for i in range(6):  # fundo de tábuas voltado para nós
            _tabua(t, 26 + i * 16, 34 + i * 3, 15, 48 - (i == 3) * 18, r, 3.6 + r.uniform(-0.6, 0.6), True)
        t.linha(22, 44, 124, 64, "madeira", 2, 6)
        t.linha(22, 78, 124, 92, "madeira", 2, 6)
        t.linha(22, 42, 124, 62, "madeira", 5, 1)
        _roda(t, 42, 40, 21, r, 0.95)
        _roda(t, 134, 94, 19, r, 0.42)
        for _ in range(16):
            x = r.uniform(18, 128)
            t.linha(x, pe - r.uniform(0, 8), x + r.uniform(6, 16), pe - r.uniform(0, 9), "madeira", r.uniform(3, 6), 2)
        ret = (112, 40)
    else:
        for y in (66,):
            _roda(t, 40, 84, 19, r)
            _roda(t, 112, 84, 19, r)
        for f in range(3):
            _tabua(t, 16, 46 + f * 10, 122, 10, r, 4.6 - f * 0.4)
        for x in (18, 56, 94, 132):
            _tabua(t, x, 40, 6, 38, r, 3.4, True)
        t.linha(136, 72, 164, 92, "madeira", 3, 5)
        if estado == "coberta":
            n = ruido(H, W, 16, r, 2)
            for y in range(6, 48):
                l = 62 * math.sqrt(max(0, 1 - ((48 - y) / 43) ** 2.6))
                for x in range(int(77 - l), int(77 + l)):
                    if n[y, x] > 0.80:
                        continue  # furos na lona
                    t.ponto(x, y, "bruma", 5.4 - (x - 77) / 62 * 1.5 - (48 - y < 6) - (abs((x - 77) % 30) < 2) * 1.2 + (n[y, x] - 0.5) * 2)
        else:
            for _ in range(420):
                x, q = 77 + r.normal(0, 26), r.uniform(0, 1)
                if 22 < x < 132:
                    y = 47 - q * 24 * (1 - abs(x - 77) / 62)
                    t.linha(x, y, x + r.uniform(-6, 6), y + r.uniform(-3, 2), "flor_amarela", 0.1 + q * 1.8)
        ret = (124, 34)
    t.contorno("madeira", 0)
    grama_no_pe(t, 78, pe - 1, 58, r, 0.8)
    return {"camadas": [t], "pe": pe - 2, "cx": 78, "tipo": "fixo", "ret": ret, "sombra": (66, 11)}


def roda(semente=2):
    t = Tela(56, 40)
    _roda(t, 28, 20, 22, rng(semente), 0.62)
    t.contorno("madeira", 0)
    return {"camadas": [t], "pe": 22, "cx": 28, "tipo": "plano", "sombra": None}


# ------------------------------------------------------------------ serraria
def toras(semente=1):
    """Pilha de toras vistas de topo."""
    r = rng(semente)
    t = Tela(150, 92)
    pe = 78
    for fila, n in enumerate((4, 3, 2)):
        for i in range(n):
            cx, cy, q = 28 + i * 26 + fila * 13, pe - 14 - fila * 21, 13
            for y in range(-q, q + 1):
                for x in range(0, 40):  # corpo que recua para a direita
                    if abs(y) < q * 0.98:
                        t.ponto(cx + x, cy + y - x * 0.16, "madeira", 3.4 - y / q * 1.8 + (math.sin(y * 1.8 + x * 0.1) > 0.7) * 0.9)
            for y in range(-q, q + 1):
                for x in range(-q, q + 1):
                    d = math.hypot(x, y)
                    if d <= q:
                        t.ponto(cx + x, cy + y, "madeira", 1.6 if d > q - 2 else (6.2 if int(d * 0.8 + i) % 2 else 5.2))
            t.linha(cx, cy, cx + r.uniform(-8, 8), cy + r.uniform(-8, 8), "madeira", 3)
    t.contorno("madeira", 0)
    grama_no_pe(t, 70, pe, 54, r, 0.9)
    return {"camadas": [t], "pe": pe - 1, "cx": 74, "tipo": "fixo", "ret": (124, 32), "sombra": (66, 10)}


def serra(semente=1):
    """Bancada com a serra grande cravada numa tora."""
    r = rng(semente)
    t = Tela(170, 112)
    pe = 98
    for x in (26, 66, 128):
        t.linha(x, pe, x + 8, pe - 34, "madeira", 2, 5)
        t.linha(x + 18, pe, x + 10, pe - 34, "madeira", 4, 5)
    for v in range(-12, 13):
        for x in range(10, 156):
            t.ponto(x, pe - 42 + v, "madeira", 4 - v / 12 * 2 + (math.sin(v * 2 + math.sin(x * 0.1)) > 0.8) * 0.8)
    for y in range(-12, 13):
        for x in range(-6, 7):
            d = math.hypot(x / 6, y / 12)
            if d < 1:
                t.ponto(155 + x, pe - 42 + y, "madeira", 2 if d > 0.85 else 6 - int(d * 6) % 2)
    q = 31
    for y in range(-q - 3, 14):  # disco de aço
        for x in range(-q - 3, q + 4):
            d, a = math.hypot(x, y), math.atan2(y, x)
            if d < q + 2.5 * (math.sin(a * 22) > 0):
                t.ponto(84 + x, pe - 52 + y, "pedra", 5.4 - (x + y) / q * 1.6 - (d < 6) * 4 - (abs(d - q * 0.62) < 1) * 0.8)
    for _ in range(90):  # serragem
        t.ret(84 + r.normal(0, 26), pe + r.uniform(-4, 6), 2, 1, "madeira", r.uniform(5, 7))
    t.contorno("madeira", 0)
    return {"camadas": [t], "pe": pe - 2, "cx": 84, "tipo": "fixo", "ret": (140, 26), "sombra": (72, 10)}


# ------------------------------------------------------------------ pedras antigas
def menir(semente, alt=100, larg=36, deitado=False):
    r = rng(semente)
    if deitado:
        t = Tela(alt + 24, larg + 30)
        for i in range(4):
            _bloco(t, 12 + i * alt / 4, 14 + abs(i - 1.5) * 1.5, alt / 4 + 1, larg - abs(i - 1.5) * 3, r, tom=3.6 - i * 0.2, topo=6)
        mm = np.zeros((t.h, t.w), bool)
        mm[:24] = True
        _musgo(t, mm, r, 0.5)
        t.contorno("pedra", 0, 1)
        pe = larg + 14
        grama_no_pe(t, alt / 2 + 12, pe, alt * 0.45, r, 0.9)
        return {"camadas": [t], "pe": pe - 2, "cx": alt / 2 + 12, "tipo": "fixo", "ret": (alt - 6, 22), "baixo": True, "sombra": (alt * 0.5, 9)}
    W, H = larg + 40, alt + 30
    t = Tela(W, H)
    cx, pe = W / 2, alt + 16
    n, inc = ruido(H, W, 11, r, 3), r.uniform(-0.10, 0.10)
    for y in range(14, pe + 1):
        k = (y - 14) / (pe - 14)
        meia = larg / 2 * (0.62 + 0.38 * k) * min(1, 0.25 + (k * 9) ** 0.6)
        c = cx + (pe - y) * inc
        for x in range(int(c - meia), int(c + meia) + 1):
            u = (x - c) / meia
            face = 4.9 if u < 0.42 - k * 0.1 else 2.9
            t.ponto(x, y, "pedra", face - u * 0.6 + (n[y, x] - 0.5) * 3 - (k > 0.9) * 0.8)
    x, y = cx - 7 + (alt * 0.52) * inc, pe - alt * 0.52  # sinal gravado
    for a, b, c, d in ((0, 0, 0, 22), (0, 4, 8, 12), (8, 12, 0, 18), (-5, 0, 5, 0)):
        t.linha(x + a, y + b, x + c, y + d, "runa", 2, 2)
        t.linha(x + a, y + b, x + c, y + d, "runa", 3)
    mm = np.zeros((H, W), bool)
    mm[:int(14 + alt * 0.4), :int(cx + 4)] = True
    _musgo(t, mm, r, 0.42)
    t.contorno("pedra", 0, 1)
    grama_no_pe(t, cx, pe - 1, larg * 0.6, r, 1)
    return {"camadas": [t], "pe": pe - 3, "cx": cx, "tipo": "fixo", "colisao": larg * 0.46, "sombra": (larg * 0.62, 9), "brilho": ("#5fe0c4", 50, 0.24, alt * 0.45)}


# ------------------------------------------------------------------ caçadores
def plataforma(semente=1):
    """Posto de tiro: tablado alto sobre quatro estacas, com escada e parapeito."""
    r = rng(semente)
    W, H = 134, 206
    t = Tela(W, H)
    cx, pe = 67, 192
    for x in (24, 100):  # estacas de trás
        _tabua(t, x, 78, 8, pe - 98, r, 2.2, True)
    t.linha(26, pe - 30, 104, 90, "madeira", 2, 4)
    t.linha(104, pe - 30, 26, 90, "madeira", 2, 4)
    for x in (12, 112):
        _tabua(t, x, 74, 10, pe - 74, r, 3.8, True)
    for y in range(58, 82):  # tablado visto de cima
        for x in range(8, 127):
            t.ponto(x, y, "madeira", 4.8 - ((x - 8) % 12 == 0) * 2.2 - (x - 67) / 60 * 0.8 + ((x * 7 + y) % 13 == 0) * 0.8)
    _tabua(t, 6, 80, 122, 8, r, 3.4)
    for x in (54, 76):  # escada
        t.linha(x, 84, x - 2, pe, "madeira", 4, 4)
    for y in range(94, pe - 4, 13):
        t.linha(54, y, 76, y, "madeira", 5, 3)
    for x in (8, 118):
        _tabua(t, x, 28, 6, 52, r, 4, True)
    for y in (40, 52):  # parapeito de trás
        _tabua(t, 10, y, 112, 5, r, 3.8)
    for x in range(4, 131):  # telheiro de couro
        for y in range(8, 32):
            u = (x - 67) / 64
            if y > 8 + abs(u) * 14 and y < 27 + abs(u) * 5 - (x % 9 < 3) * 2:
                t.ponto(x, y, "couro", 4.8 - u * 1.4 - (x % 21 == 0) * 1.4 - (y > 22) * 0.8)
    for j in range(26):  # flâmula
        t.ret(97 + math.sin(j * 0.4), 84 + j, 13 - (j > 18) * (j - 18), 1, "pano", 3.4 - (j % 7 == 0) * 0.8)
    t.contorno("madeira", 0)
    grama_no_pe(t, cx, pe, 54, r, 0.8)
    return {"camadas": [t], "pe": pe - 2, "cx": cx, "tipo": "casa", "ret": (112, 42), "sombra": (60, 15)}


def armadilha(semente=1):
    """Dentes de ferro abertos no chão."""
    t = Tela(50, 36)
    for q, tom in ((17, 2), (15, 4)):
        for k in range(70):
            a = k / 70 * 2 * math.pi
            t.ret(25 + math.cos(a) * q, 19 + math.sin(a) * q * 0.55, 2, 2, "pedra", tom - math.sin(a))
    for k in range(12):
        a = k / 12 * 2 * math.pi + 0.2
        x, y = 25 + math.cos(a) * 15, 18 + math.sin(a) * 8
        t.linha(x, y, x - math.cos(a) * 2, y - 5, "pedra", 6)
    t.ret(21, 17, 8, 5, "rocha", 3)
    t.linha(41, 21, 48, 28, "pedra", 3, 2)
    t.contorno("rocha", 0)
    return {"camadas": [t], "pe": 20, "cx": 25, "tipo": "plano", "sombra": None}


def estacas(semente=1):
    """Fileira de estacas inclinadas contra quem chega."""
    r = rng(semente)
    t = Tela(116, 66)
    pe = 54
    for i in range(8):
        x, d = 14 + i * 12 + r.uniform(-2, 2), 9 if i % 2 else -7
        for j in range(38):
            e = max(1, min(6, (38 - j) * 0.5))
            t.ret(x + d * j / 38 - e / 2, pe - j, e, 1, "madeira", 6.4 if j > 30 else 4.6)
            t.ret(x + d * j / 38 + e / 2 - 1, pe - j, max(1, e / 3), 1, "madeira", 2.4)
    _tabua(t, 6, pe - 14, 104, 6, r, 3.4)
    t.contorno("madeira", 0)
    grama_no_pe(t, 58, pe, 48, r, 0.9)
    return {"camadas": [t], "pe": pe - 2, "cx": 58, "tipo": "fixo", "ret": (96, 10), "baixo": True, "sombra": (50, 6)}


def alvo(semente=1):
    """Alvo de palha crivado de flechas."""
    t = Tela(58, 82)
    pe = 72
    t.linha(14, pe, 26, 14, "madeira", 3, 4)
    t.linha(44, pe, 32, 14, "madeira", 2, 4)
    for y in range(-19, 20):
        for x in range(-19, 20):
            d = math.hypot(x, y)
            if d < 19:
                t.ponto(29 + x, 36 + y, "pano" if d < 4 or 9 < d < 14 else "betula", (3.4 if d < 4 or 9 < d < 14 else 5) - (x + y) / 19 * 0.9)
    for x, y in ((3, -2), (-8, 6), (10, 9)):
        t.linha(29 + x, 36 + y, 29 + x + 9, 36 + y - 7, "bruma", 4)
        t.ret(29 + x + 8, 36 + y - 9, 3, 3, "bruma", 6)
    t.contorno("madeira", 0)
    return {"camadas": [t], "pe": pe - 2, "cx": 29, "tipo": "fixo", "colisao": 15, "baixo": True, "sombra": (20, 6)}


def varal(semente=1):
    """Peles esticadas para secar."""
    r = rng(semente)
    t = Tela(134, 88)
    pe = 76
    for x in (10, 116):
        _tabua(t, x, 14, 7, pe - 14, r, 3.8, True)
    _tabua(t, 6, 18, 122, 5, r, 4.4)
    for k, (x0, l, h, rampa) in enumerate(((22, 25, 38, "couro"), (55, 22, 44, "bruma"), (85, 25, 36, "couro"))):
        for y in range(h):
            m = l / 2 * (0.86 + 0.22 * math.sin(y / h * 9 + k)) * (1 if y < h - 8 else 1 - (y - h + 8) / 12)
            for x in range(int(-m), int(m) + 1):
                t.ponto(x0 + l / 2 + x, 24 + y, rampa, 4.2 - x / l * 2 + (abs(x) < 2) * 0.7 - (y < 3) * 1.4)
    t.contorno("madeira", 0)
    grama_no_pe(t, 66, pe, 54, r, 0.5)
    return {"camadas": [t], "pe": pe - 2, "cx": 66, "tipo": "fixo", "ret": (112, 10), "sombra": (56, 6)}


def barreira(semente=1):
    """Tronco atravessado em cavaletes: o pedágio dos bandidos."""
    r = rng(semente)
    t = Tela(130, 66)
    pe = 54
    for x in (18, 98):
        t.linha(x - 9, pe, x + 9, 12, "madeira", 3, 5)
        t.linha(x + 9, pe, x - 9, 12, "madeira", 4, 5)
    for x in range(4, 126):
        t.ret(x, 24, 1, 10, "pano" if (x // 16) % 2 else "bruma", 3 if (x // 16) % 2 else 5)
        t.ponto(x, 24, "bruma", 6)
        t.ponto(x, 33, "pano", 1)
    t.contorno("madeira", 0)
    grama_no_pe(t, 64, pe, 48, r, 0.8)
    return {"camadas": [t], "pe": pe - 2, "cx": 64, "tipo": "fixo", "ret": (112, 10), "baixo": True, "sombra": (56, 6)}


def pecas():
    c = {"m2_moinho": moinho(), "m2_celeiro": celeiro(), "m2_celeiro_queimado": celeiro(9, True),
         "m2_carroca1": carroca(1), "m2_carroca2": carroca(2, "coberta"), "m2_carroca3": carroca(3, "tombada"), "m2_roda": roda(),
         "m2_toras": toras(), "m2_serra": serra(), "m2_plataforma": plataforma(), "m2_armadilha": armadilha(), "m2_estacas": estacas(),
         "m2_alvo": alvo(), "m2_varal": varal(), "m2_barreira": barreira(), "m2_seto": seto(300), "m2_feno": feno(), "m2_meda": meda(), "m2_cascalho1": cascalho(350), "m2_cascalho2": cascalho(351),
         "m2_ruina1": casa_ruina(61, 150, "telha"), "m2_ruina2": casa_ruina(64, 176, "ardosia"), "m2_tenda": tenda(6, 128, "pano"),
         "m2_menir1": menir(1, 104, 38), "m2_menir2": menir(2, 82, 34), "m2_menir3": menir(3, 122, 42), "m2_menir_caido": menir(4, 96, 30, True),
         "m2_bordo2": carvalho(23, 150, 116, 56, "outono"), "m2_bordo3": carvalho(26, 122, 102, 50, "outono"), "m2_rubro": carvalho(28, 138, 112, 54, "telha"),
         "m2_dourado": carvalho(29, 146, 112, 54, "betula")}
    for i in range(3):
        c[f"m2_trigal{i + 1}"] = trigal(310 + i)
        c[f"m2_restolho{i + 1}"] = restolho(320 + i)
    for i in range(2):
        c[f"m2_arado{i + 1}"] = arado(330 + i)
        c[f"m2_aboboras{i + 1}"] = aboboras(340 + i, 5 + i * 2)
    return c


