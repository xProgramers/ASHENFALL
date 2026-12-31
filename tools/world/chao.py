"""Pinta o chão inteiro numa única tela contínua (sem emendas nem repetição) e os detalhes soltos."""
import math

import numpy as np
from scipy import ndimage as ndi

from tracado import AREA, H, INICIO, M, W
from util import ARR, Tela, rng, ruido

MATS = ["relva", "terra", "agua", "pedra", "runa", "carvalho", "outono", "rocha"]
ID = {m: i for i, m in enumerate(MATS)}


def desloca(m, dy, dx):
    """m[y-dy, x-dx], sem dar a volta."""
    s = np.zeros_like(m)
    ys, yd = (slice(0, H - dy), slice(dy, H)) if dy >= 0 else (slice(-dy, H), slice(0, H + dy))
    xs, xd = (slice(0, W - dx), slice(dx, W)) if dx >= 0 else (slice(-dx, W), slice(0, W + dx))
    s[yd, xd] = m[ys, xs]
    return s


class Chao:
    def __init__(self):
        self.mat = np.zeros((H, W), np.uint8)
        self.tom = np.zeros((H, W), np.float32)

    def carimbar(self, xs, ys, forma, so=None, mat=None, absoluto=None):
        """forma: [(dx, dy, tom)] — soma ao tom, ou define se `absoluto` (tom por carimbo)."""
        xs, ys = np.asarray(xs, int), np.asarray(ys, int)
        for dx, dy, dt in forma:
            x, y = xs + dx, ys + dy
            ok = (x >= 0) & (x < W) & (y >= 0) & (y < H)
            if so is not None:
                ok &= so[np.clip(y, 0, H - 1), np.clip(x, 0, W - 1)]
            xo, yo = x[ok], y[ok]
            if absoluto is not None:
                self.tom[yo, xo] = np.broadcast_to(absoluto, xs.shape)[ok] + dt
            else:
                self.tom[yo, xo] += dt
            if mat is not None:
                self.mat[yo, xo] = ID[mat]

    def imagem(self):
        rgb = np.zeros((H, W, 3), np.uint8)
        for m, i in ID.items():
            sel = self.mat == i
            c = ARR[m]
            rgb[sel] = c[np.clip(np.rint(self.tom[sel]), 0, len(c) - 1).astype(int)]
        return rgb


def _sorteia(r, n, prob):
    """n pontos aceitos com probabilidade dada pelo campo."""
    n = int(n * AREA)
    x, y = r.integers(0, W, n), r.integers(0, H, n)
    ok = r.uniform(0, 1, n) < prob[y, x]
    return x[ok], y[ok]


def piso(ch, c, terra, r):
    """Chão de dentro: rocha úmida na gruta, lajotas gastas no forte."""
    zona = c["zona"] & ~terra
    if not zona.any():
        return
    n, fina = ruido(H, W, 34, r, 3), ruido(H, W, 5, r, 2)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.int32)
    if M.ZONA[0] == "rocha":
        ch.mat[zona] = ID["rocha"]
        ch.tom[zona] = np.rint(3.5 + (n - 0.5) * 2.6 + (fina - 0.5) * 1.5)[zona]
        poca = zona & (n < 0.30)
        ch.tom[poca] = 1.9
        ch.tom[poca & desloca(~poca, 1, 0)] = 1.0
        ch.tom[poca & desloca(~poca, -1, 0)] = 5
        x, y = _sorteia(r, 60000, np.where(zona & ~poca, 0.10, 0))
        ch.carimbar(x, y, [(0, 0, 1.2), (1, 0, 0.8), (0, 1, -1.2), (1, 1, -1.2)], zona)
        x, y = _sorteia(r, 5000, np.where(zona & ~poca, 0.25, 0))
        ch.carimbar(x, y, [(0, 0, -1.6), (1, 1, -1.6), (2, 1, -1.6), (3, 2, -1.6), (4, 2, -1.4), (1, 0, 0.8), (3, 1, 0.8)], zona)
        return
    lin = yy // 18
    desl = r.integers(0, 28, H // 18 + 2)[lin]
    col = (xx + desl) // 28
    var = r.uniform(-0.8, 0.8, (H // 18 + 2, W // 28 + 3))[lin, col]
    junta = (yy % 18 < 1) | ((xx + desl) % 28 < 1)
    pisa = zona & ~c["falha"]
    ch.mat[pisa] = ID["pedra"]
    ch.tom[pisa] = (3.5 + var + (fina - 0.5) * 1.5 + (n - 0.5) * 1.6)[pisa]
    ch.tom[pisa & ((yy % 18 == 1) | ((xx + desl) % 28 == 1))] += 0.6
    ch.tom[pisa & junta] = 1.7
    verde = pisa & junta & (n > 0.54)
    ch.mat[verde] = ID["relva"]
    ch.tom[verde] = 2.4


ALT_PAREDE = 52


def paredes(ch, c, r):
    """Topo escuro e, onde há chão logo abaixo, a face da parede."""
    p = c["parede"]
    if not p.any():
        return
    mat = "rocha" if M.ZONA[0] == "rocha" else "pedra"
    n, fina = ruido(H, W, 15, r, 3), ruido(H, W, 5, r, 2)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.int32)
    ch.mat[p] = ID["rocha"]
    ch.tom[p] = np.rint(1.7 - np.clip(c["mata"] / 46, 0, 1.5) + (n - 0.5) * 1.6)[p]
    k = np.zeros((H, W), int)
    for d in range(ALT_PAREDE, 0, -1):
        k[p & desloca(~p, -d, 0)] = d
    face = k > 0
    ch.mat[face] = ID[mat]
    sobe = k / ALT_PAREDE
    if mat == "rocha":
        dobra = ruido(H, W, 22, r, 1)
        t = 2.6 + sobe * 1.5 + (n - 0.5) * 3.4 + np.sin(xx * 0.16 + dobra * 14) * 0.9 + (fina - 0.5) * 1.2
    else:
        fi = (k - 1) // 8
        ux = xx + (fi % 2) * 9
        var = r.uniform(-0.8, 0.8, (8, W // 18 + 3))[np.clip(fi, 0, 7), ux // 18]
        t = 3.3 + sobe * 0.9 + var + (fina - 0.5) * 1.4 + (n - 0.5) * 1.0
        t = np.where(((k - 1) % 8 == 0) | (ux % 18 == 0), 1.2, np.where((k - 1) % 8 == 7, t + 0.8, t))
    ch.tom[face] = np.rint(t)[face]
    ch.tom[face & (k <= 3)] -= 1.4
    beira = p & ~face & (desloca(face, -1, 0) | desloca(face, -2, 0))
    ch.mat[beira] = ID[mat]
    ch.tom[beira] = 5.6 if mat == "pedra" else 5
    lado = p & ~face & ~beira & (c["mata"] < 5)  # quina clara nas laterais e na borda de baixo
    ch.mat[lado] = ID[mat]
    ch.tom[lado] = 3.2
    ch.tom[p & (c["mata"] < 1.6) & ~face] = 0.8
    for d in range(1, 15):  # sombra ao pé da parede
        ch.tom[~p & desloca(p, d, 0)] -= 0.12
    ch.tom[~p & desloca(p, 1, 0)] = 0


def lajes(ch, r):
    """Piso circular do Santuário, em perspectiva, tomado pela relva."""
    if not M.LAJES:
        return
    cx, cy, R = M.LAJES
    yy, xx = np.mgrid[0:H, 0:W].astype(np.int32)
    dx, dy = xx - cx, (yy - cy) / 0.70
    d = np.hypot(dx, dy) / R
    a = np.arctan2(dy, dx) + math.pi
    n = ruido(H, W, 40, r, 3)
    fina = ruido(H, W, 5, r, 2)
    limites = [0, 0.24, 0.46, 0.52, 0.76, 1.0]
    partes = [6, 12, 48, 20, 26]
    for i in range(5):
        dentro = (d >= limites[i]) & (d < limites[i + 1])
        k = partes[i]
        f = a / (2 * math.pi) * k + i * 0.37
        idx = np.floor(f).astype(int) % k
        var = r.uniform(-0.75, 0.75, k)[idx]
        falta = r.uniform(0, 1, k)[idx]
        larg_px = np.maximum(d, 0.05) * R * 2 * math.pi / k
        junta = ((f % 1) * larg_px < 1.6) | ((d - limites[i]) * R < 1.7)
        some = (n + d * 0.34 > 0.97) | ((falta < 0.08 + 0.28 * (i == 4)) & (i > 0))
        m = dentro & ~some
        if i == 2:  # canaleta de runas
            ch.mat[m] = ID["pedra"]
            ch.tom[m] = 1.8
            brilho = m & ((f % 1) > 0.3) & ((f % 1) < 0.72) & (abs(d - 0.49) < 0.014)
            ch.mat[brilho] = ID["runa"]
            ch.tom[brilho] = (1.6 + var)[brilho]
            continue
        ch.mat[m] = ID["pedra"]
        ch.tom[m] = (4.0 + var + (fina - 0.5) * 1.5 + (n - 0.5) * 1.5)[m]
        luzb = m & ((f % 1) * larg_px < 3.0) & ~junta
        ch.tom[luzb] += 0.7
        ch.tom[m & junta] = 1.6
        verde = m & junta & (n > 0.5)
        ch.mat[verde] = ID["relva"]
        ch.tom[verde] = 2.6


def pintar(c, props):
    """c: campos do traçado. props: lista com x, y (base) e dados de sombra."""
    r = rng(99)
    ch = Chao()
    g200, g45 = ruido(H, W, 210, r, 2), ruido(H, W, 44, r, 3)
    chuvisco = ndi.gaussian_filter(r.standard_normal((H, W), dtype=np.float32), 0.8)
    chuvisco /= chuvisco.std()
    mata, rio, cam = c["mata"], c["rio"], c["cam"]

    # --- relva: manchas largas e calmas, com borda recortada por tufos
    g14 = ruido(H, W, 13, r, 2)
    sombra_mata = np.clip((mata + 22) / 80, 0, 1)
    base = 4.35 + (g200 - 0.5) * 1.9 + (g45 - 0.5) * 2.0 + (g14 - 0.5) * 0.55 - sombra_mata * 2.2
    base += 0.4 * np.exp(-np.clip(cam, 0, None) / 40)
    aberta = mata < -12
    base = np.where(aberta, np.maximum(base, 3.55), base)
    base = np.clip(base, 1, 5.4)
    plano = np.rint(base)
    ch.tom[:] = plano
    relva = np.ones((H, W), bool)

    # serapilheira no interior da mata
    n = ruido(H, W, 30, r, 3)
    folhi = (mata > 24) & (n + np.clip(mata / 300, 0, 0.16) > 0.66)
    ch.mat[folhi] = ID["terra"]
    ch.tom[folhi] = np.rint(1.0 + (g45[folhi] - 0.5) * 1.6 + (g14[folhi] - 0.5) * 1.4)

    # borda entre manchas: as lâminas da mais clara sobem sobre a mais escura
    acima = desloca(plano, 1, 0)
    ys, xs = np.where((plano > acima) & (ch.mat == ID["relva"]) & (np.arange(H)[:, None] > 4))
    k = r.uniform(0, 1, len(xs)) < 0.42
    xs, ys = xs[k], ys[k]
    t0 = plano[ys, xs]
    for i, f in enumerate(([(0, 0, 0), (0, -1, 0), (0, -2, 0.0)], [(0, 0, 0), (0, -1, 0), (1, -2, 0), (1, -3, 0)],
                           [(0, 0, 0), (0, -1, 0), (-1, -2, 0)], [(0, 0, 0), (0, -1, 0), (0, -2, 0), (0, -3, 0), (0, -4, 0)])):
        ch.carimbar(xs[i::4], ys[i::4], f, so=ch.mat == ID["relva"], absoluto=t0[i::4])

    # tufos: raiz escura, lâminas claras; agrupados, deixando áreas de descanso
    livre_r = (cam >= 0) & (rio >= 0) & ~folhi
    grupo = np.clip((ruido(H, W, 36, r, 3) - 0.42) * 3.2, 0.03, 1) * livre_r
    tufo_a = [(-3, 0, -1), (-3, -1, 1), (-4, -2, 1), (-1, 0, -1), (-1, -1, 0), (-1, -2, 1), (-1, -3, 1), (1, 0, -1), (1, -1, 1), (1, -2, 1), (3, 0, -1), (3, -1, 0), (4, -2, 1),
              (4, -3, 1), (0, 0, -1), (2, 0, -1), (-2, 0, -1), (0, 1, -1), (1, 1, -1), (-1, 1, -1)]
    tufo_b = [(-2, 0, -1), (-3, -1, 1), (0, 0, -1), (0, -1, 1), (0, -2, 1), (2, 0, -1), (3, -1, 1), (-1, 0, -1), (1, 0, -1), (0, 1, -1)]
    tufo_c = [(0, 0, -1), (0, -1, 1), (1, -2, 1), (2, 0, -1), (2, -1, 1), (1, 0, -1)]
    tufo_d = [(-4, 0, -1), (-4, -1, 0), (-5, -2, 1), (-5, -3, 1), (-2, 0, -1), (-2, -1, 1), (-2, -2, 1), (-2, -3, 1), (0, 0, -1), (0, -1, 0), (0, -2, 1), (0, -3, 1), (0, -4, 1),
              (2, 0, -1), (2, -1, 0), (3, -2, 1), (3, -3, 1), (4, 0, -1), (4, -1, 1), (5, -2, 1), (-3, 0, -1), (-1, 0, -1), (1, 0, -1), (3, 0, -1), (-2, 1, -1), (-1, 1, -1), (0, 1, -1), (1, 1, -1), (2, 1, -1)]
    for f, q in ((tufo_a, 13000), (tufo_b, 16000), (tufo_c, 20000), (tufo_d, 8000)):
        x, y = _sorteia(r, q, grupo)
        ch.carimbar(x, y, f, relva, absoluto=plano[y, x])
    x, y = _sorteia(r, 24000, livre_r * 0.35)
    ch.carimbar(x, y, [(0, 0, -1), (0, -1, 1)], relva)
    # trevo rasteiro em manchas
    trevo = np.where((ruido(H, W, 60, r, 3) > 0.68) & (cam > 5) & (rio > 8) & (mata < 20), 0.75, 0)
    x, y = _sorteia(r, 22000, trevo)
    ch.carimbar(x, y, [(0, 0, 1), (1, 0, 1), (3, 0, 1), (2, 1, 0), (0, 1, -1), (1, 1, -1), (1, -2, 1), (2, -2, 1), (3, 1, -1)], relva, absoluto=plano[y, x])

    # folhas caídas
    x, y = _sorteia(r, 24000, np.where((mata > -10) & (rio > 4), 0.4 + 0.5 * folhi, 0.008))
    tons = r.uniform(1.4, 3.6, len(x)) - np.clip(mata[y, x] / 80, 0, 1.2)
    ch.carimbar(x, y, [(0, 0, 0.7), (1, 0, 0), (2, 0, 0), (1, 1, -1), (2, -1, 0.7)], mat="outono", absoluto=tons)

    # --- caminho de terra
    n2 = ruido(H, W, 18, r, 3)
    terra = (cam < 0) & (rio > 2)
    ch.mat[terra] = ID["terra"]
    centro = np.clip(-cam / 24, 0, 1)
    ch.tom[terra] = np.rint((3.7 + centro * 0.9 + (n2 - 0.5) * 2.1 + (g45 - 0.5) * 1.4 + (g14 - 0.5) * 0.8)[terra])
    # falhas de relva dentro da trilha
    ilha = terra & (cam > -9) & (n2 > 0.74)
    ch.mat[ilha] = ID["relva"]
    ch.tom[ilha] = plano[ilha]
    terra &= ~ilha
    # marcas de roda: dois sulcos suaves
    for alvo in (-15.5,):
        s = terra & (abs(cam - alvo - (g45 - .5) * 5) < 2.0) & (n > 0.40)
        ch.tom[s] -= 0.9
        ch.tom[desloca(s, 2, 1) & terra & ~s] += 0.5
    # a relva é mais alta que a terra: sombra embaixo/direita dela, luz na borda oposta
    for dy, dx, dt in ((1, 0, -1.6), (2, 1, -1.1), (3, 1, -0.6), (0, 1, -0.8)):
        ch.tom[terra & desloca(~terra & (ch.mat == ID["relva"]), dy, dx)] += dt
    ch.tom[terra & desloca(~terra, -1, 0)] += 0.7
    # pedrinhas e grãos
    x, y = _sorteia(r, 60000, np.where(terra, 0.10, 0))
    ch.carimbar(x, y, [(0, 0, 0.9), (1, 0, 0.5), (0, 1, -1.0), (1, 1, -1.0)], terra)
    x, y = _sorteia(r, 60000, np.where(terra & (cam > -16), 0.07, np.where(terra, 0.016, 0)))
    for forma, i in (([(0, 0, 1), (1, 0, 1), (2, 0, 0), (0, 1, 0), (1, 1, 0), (2, 1, -1), (0, 2, -3), (1, 2, -3), (2, 2, -3), (3, 2, -3)], 0),
                     ([(0, 0, 1), (1, 0, 0), (0, 1, -1), (1, 1, -2)], 1)):
        ch.carimbar(x[i::2], y[i::2], forma, mat="pedra", absoluto=r.uniform(4, 5.4, len(x[i::2])))

    piso(ch, c, terra & (M.ZONA is None or M.ZONA[0] == "rocha" or ~c["zona"]), r)
    lajes(ch, r)

    # --- riacho
    agua = rio < 0
    beira = (rio >= 0) & (rio < 6 + (n2 - 0.5) * 11)
    ch.mat[beira] = ID["terra"]
    ch.tom[beira] = np.rint((3.2 + (n2 - 0.5) * 2.4 + chuvisco * 0.3)[beira])
    ch.tom[beira & desloca(~beira & ~agua, 1, 1)] -= 1.4
    ch.mat[agua] = ID["agua"]
    prof = np.clip(-rio / 34, 0, 1)
    nx = ruido(H, W, 26, r, 2)
    onda = np.sin(np.arange(H, dtype=np.float32)[:, None] * 0.33 + (nx - 0.5) * 16) * 0.28
    ch.tom[agua] = np.rint((4.9 - prof ** 0.7 * 3.0 + (nx - 0.5) * 1.6 + onda + chuvisco * 0.10)[agua])
    # leito raso: seixos
    x, y = _sorteia(r, 60000, np.where(agua & (rio > -15), 0.13, np.where(agua, 0.015, 0)))
    ch.carimbar(x, y, [(0, 0, 0.8), (1, 0, 0.8), (2, 0, 0.6), (0, 1, -1), (1, 1, -1), (2, 1, -1)], agua)
    # barranco: face de terra sob a margem de cima, fina nas laterais
    face = np.zeros((H, W), bool)
    for k in range(1, 9):
        face |= agua & desloca(~agua, k, 0)
    for k in range(1, 4):
        face |= agua & (desloca(~agua, 0, k) | desloca(~agua, 0, -k))
    ch.mat[face] = ID["terra"]
    ch.tom[face] = np.rint((1.8 + (n2 - 0.5) * 2.4 + chuvisco * 0.35)[face])
    ch.tom[face & desloca(~agua, 1, 0)] = 0.6
    ch.tom[face & desloca(~agua, 0, -1)] = 3.6
    livre = agua & ~face
    lin = livre & (desloca(face, 1, 0) | desloca(face, 0, 1))
    ch.tom[lin] = 0
    ch.tom[livre & desloca(lin, 1, 1) & ~lin] = 1.4
    ch.tom[livre & desloca(face, 0, -1)] = 6
    ch.tom[livre & desloca(~livre, -1, 0)] = 6
    # sombra da margem oeste na água
    for k in range(2, 9):
        ch.tom[livre & desloca(face, 0, k)] -= 0.16

    # tufos que avançam sobre a terra: sobem na borda de baixo, pendem na de cima
    eh_relva = ch.mat == ID["relva"]
    solo = ((ch.mat == ID["terra"]) & ~face) | (ch.mat == ID["pedra"])
    pedra_ok = ~livre
    ys, xs = np.where(eh_relva & desloca(solo, 1, 0))  # terra logo acima
    k = r.uniform(0, 1, len(xs)) < 0.60
    xs, ys = xs[k], ys[k]
    b = np.clip(plano[ys, xs], 1, 6)
    subir = ([(0, 1, -1), (0, 0, 0), (0, -1, 0), (0, -2, 1), (0, -3, 1)], [(0, 1, -1), (0, 0, 0), (0, -1, 0), (1, -2, 1)], [(0, 1, -1), (0, 0, 0), (-1, -1, 0), (-1, -2, 1), (-2, -3, 1)],
             [(0, 0, 0), (1, -1, 0), (1, -2, 1), (2, -3, 1), (2, -4, 1)], [(0, 0, 0), (0, -1, 1)])
    for i, forma in enumerate(subir):
        ch.carimbar(xs[i::5], ys[i::5], forma, pedra_ok, "relva", b[i::5])
    ys, xs = np.where(eh_relva & desloca(solo, -1, 0))  # terra logo abaixo
    k = r.uniform(0, 1, len(xs)) < 0.45
    xs, ys = xs[k], ys[k]
    b = np.clip(plano[ys, xs], 1, 6)
    for i, forma in enumerate(([(0, 0, 0), (0, 1, 0), (0, 2, -1)], [(0, 0, 0), (0, 1, -1)], [(0, 0, 0), (1, 1, 0), (1, 2, 0), (1, 3, -1)], [(0, 0, 1), (-1, 1, 0), (-1, 2, -1)])):
        ch.carimbar(xs[i::4], ys[i::4], forma, pedra_ok, "relva", b[i::4])
    for lado in (-1, 1):  # laterais
        ys, xs = np.where(eh_relva & desloca(solo, 0, -lado))
        k = r.uniform(0, 1, len(xs)) < 0.30
        xs, ys = xs[k], ys[k]
        ch.carimbar(xs, ys, [(0, 1, -1), (0, 0, 0), (lado, -1, 0), (lado * 2, -2, 1), (lado * 2, -3, 1)], pedra_ok, "relva", np.clip(plano[ys, xs], 1, 6))

    paredes(ch, c, r)
    # --- sombras projetadas, unidas numa só máscara para não escurecer em dobro
    somb = np.zeros((H, W), np.float32)
    ruidos = ruido(H, W, 9, r, 2)
    for p in props:
        if not p.get("sombra"):
            continue
        rx, ry = p["sombra"]
        arv = p["tipo"] == "arvore"
        cx, cy = p["x"] + rx * (0.30 if arv else 0.22), p["y"] + (ry * 0.10 if arv else 0)
        folga = 14
        x0, x1 = int(max(0, cx - rx - folga)), int(min(W, cx + rx + folga))
        y0, y1 = int(max(0, cy - ry - folga)), int(min(H, cy + ry + folga))
        if x1 <= x0 or y1 <= y0:
            continue
        yy, xx = np.mgrid[y0:y1, x0:x1]
        d = np.hypot((xx - cx) / rx, (yy - cy) / ry)
        rr = ruidos[y0:y1, x0:x1]
        if arv:
            v = np.clip((1.10 - d + (rr - 0.5) * 0.75) * 5, 0, 1) * 0.95
            v = np.maximum(v, np.clip((1 - np.hypot((xx - p["x"] - 3) / (rx * 0.30), (yy - p["y"]) / (ry * 0.5))) * 3, 0, 1) * 1.9)
        else:
            v = np.clip((1.12 - d + (rr - 0.5) * 0.2) * 5, 0, 1) * 1.9
        somb[y0:y1, x0:x1] = np.maximum(somb[y0:y1, x0:x1], v)
        if p["tipo"] == "casa":
            larg = rx * 1.8
            yb = int(p["y"])
            somb[yb - 2:yb + 7, int(p["x"] - larg / 2):int(p["x"] + larg / 2) + 6] = 1.9
            for k in range(46):
                yk = int(p["y"] - 44 + k)
                xa = int(p["x"] + larg / 2)
                xb = int(xa + 10 + k * 0.5)
                if 0 <= yk < H:
                    somb[yk, xa:min(W, xb)] = 1.7
    ch.tom -= somb * np.where(ch.mat == ID["agua"], 0.7, 1.0)
    return ch.imagem()


# ------------------------------------------------------------------ camada "details"
def detalhes():
    """Folha 8x8 de tiles 32x32 transparentes: flores, seixos, cogumelos, folhas, gravetos."""
    r = rng(5)
    folha = Tela(256, 256)

    def flor(x, y, c, grande):
        t = folha
        t.ponto(x, y + 2, "relva", 2)
        t.ponto(x, y + 3, "relva", 1)
        if grande:
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                t.ponto(x + dx, y + dy, c, 2 if dx + dy < 0 else 1)
            t.ponto(x, y, "flor_amarela" if c != "flor_amarela" else "outono", 1 if c != "flor_amarela" else 3)
            t.ponto(x + 1, y + 1, c, 0)
        else:
            t.ret(x, y, 2, 1, c, 2)
            t.ret(x, y + 1, 2, 1, c, 0)

    cores = ["flor_branca", "flor_amarela", "flor_lilas", "flor_azul", "flor_rosa"]
    i = 0

    def canto(n):
        return (n % 8) * 32, (n // 8) * 32

    for c in cores:  # 0..44: três densidades por cor, três desenhos de cada
        for dens in (3, 3, 3, 6, 6, 6, 9, 9, 9):
            ox, oy = canto(i)
            for _ in range(dens):
                flor(ox + int(r.integers(3, 28)), oy + int(r.integers(3, 27)), c, r.uniform() < 0.6)
            i += 1
    for k in range(4):  # 45..48 seixos
        ox, oy = canto(i)
        for _ in range(3 + k):
            x, y, w = ox + r.integers(3, 24), oy + r.integers(4, 26), int(r.integers(3, 6))
            folha.ret(x, y + 1, w, 2, "pedra", 4)
            folha.ret(x, y, w - 1, 1, "pedra", 6)
            folha.ret(x + 1, y + 3, w, 1, "relva", 1)
        i += 1
    for k in range(3):  # 49..51 cogumelos
        ox, oy = canto(i)
        for _ in range(2 + k):
            x, y = ox + r.integers(4, 24), oy + r.integers(5, 24)
            cor = "telha" if k != 1 else "couro"
            folha.ret(x + 1, y + 2, 2, 3, "bruma", 5)
            folha.ret(x + 2, y + 2, 1, 3, "bruma", 3)
            folha.ret(x - 1, y, 6, 2, cor, 3)
            folha.ret(x, y - 1, 4, 1, cor, 4)
            folha.ponto(x, y, "bruma", 6)
            folha.ponto(x + 3, y - 1, "bruma", 6)
            folha.ret(x, y + 5, 5, 1, "relva", 1)
        i += 1
    for k in range(4):  # 52..55 folhas caídas
        ox, oy = canto(i)
        for _ in range(5 + k * 2):
            x, y, tom = ox + r.integers(2, 28), oy + r.integers(2, 28), r.integers(3, 6)
            for dx, dy, dt in ((0, 0, 0), (1, 0, 1), (1, -1, 1), (0, 1, -2), (2, 0, 0)):
                folha.ponto(x + dx, y + dy, "outono" if k % 2 else "betula", tom + dt)
        i += 1
    for k in range(3):  # 56..58 gravetos
        ox, oy = canto(i)
        x, y = ox + 6, oy + 12 + k * 3
        dy = (-0.3, 0.25, 0.1)[k]
        folha.linha(x, y + 1, x + 18, y + 18 * dy + 1, "madeira", 1)
        folha.linha(x, y, x + 18, y + 18 * dy, "madeira", 5)
        folha.linha(x + 8, y + 8 * dy, x + 13, y - 5, "madeira", 4)
        i += 1
    for k in range(3):  # 59..61 folhas largas rasteiras
        ox, oy = canto(i)
        for _ in range(3 + k):
            x, y = ox + r.integers(6, 25), oy + r.integers(6, 25)
            for a in np.linspace(0, 2 * math.pi, 6)[:-1] + r.uniform(0, 1):
                for q in range(1, 5):
                    folha.ponto(x + math.cos(a) * q, y + math.sin(a) * q * 0.8, "samambaia", 5 - q * 0.4 - math.cos(a) - math.sin(a))
            folha.ponto(x, y, "samambaia", 2)
        i += 1
    return folha


# ------------------------------------------------------------------ brilho do riacho
QUADROS_AGUA = 10
ALT_SEG = 128


def brilho_lago(c, lago, i):
    """Água parada: cristas curtas que surgem e somem no lugar."""
    r = rng(500 + i)
    cx, cy, rx, ry = lago
    x0, y0, w, h = int(cx - rx - 12), int(cy - ry - 12), int(rx * 2 + 24), int(ry * 2 + 24)
    n = int(rx * ry / 60)
    xs, ys, fase, comp = r.uniform(0, w, n), r.uniform(0, h, n), r.integers(0, QUADROS_AGUA, n), r.uniform(3, 9, n)
    quadros = []
    for q in range(QUADROS_AGUA):
        t = Tela(w, h)
        for k in range(n):
            vida = math.sin(math.pi * (((q + fase[k]) % QUADROS_AGUA) + 0.5) / QUADROS_AGUA)
            L = comp[k] * vida
            for s in range(-int(L), int(L) + 1):
                a, b = round(xs[k] + s), round(ys[k] + (s / max(3, L)) ** 2 * 2)
                if vida > 0.3 and 0 <= a < w and 0 <= b < h and c["rio"][min(H - 1, b + y0), min(W - 1, a + x0)] < -7:
                    t.ponto(a, b, "agua", 6 if vida > 0.9 and abs(s) < 2 else 4)
        quadros.append(t)
    return (x0, y0, quadros)


def brilho_lagos(c):
    """Um lago pequeno tem reflexos próprios. Num mapa de muita água, poucos ladrilhos se repetem: o atlas não cresce com a lagoa."""
    if sum(rx * ry for _, _, rx, ry in M.LAGOS) < 160_000:
        return [brilho_lago(c, lago, i) for i, lago in enumerate(M.LAGOS)]
    lw, lh, tudo = 96, 48, {"rio": np.full((H, W), -99.0, np.float32)}
    tipos = [brilho_lago(tudo, (200, 200, lw / 2 - 12, lh / 2 - 12), i)[2] for i in range(8)]
    r, segs = rng(777), []
    for y in range(0, H - lh, lh):
        for x in range(0, W - lw, lw):
            if c["rio"][y:y + lh, x:x + lw].max() < -7 and (c["eixo_rio"] is None or any(math.hypot((x + lw / 2 - cx) / rx, (y + lh / 2 - cy) / ry) < 1 for cx, cy, rx, ry in M.LAGOS)):
                segs.append((x, y, tipos[int(r.integers(8))]))
    return segs


def brilho_agua(c):
    """Quadros transparentes de reflexos que descem a correnteza, em faixas de 128 px."""
    segs = brilho_lagos(c)
    eixo = c["eixo_rio"]
    if eixo is None:
        return segs
    r = rng(321)
    rio = c["rio"]
    n = int(1500 * len(eixo) / 800)
    i0 = r.integers(0, len(eixo) - 40, n)
    lado = r.uniform(-1, 1, n)
    fase = r.integers(0, QUADROS_AGUA, n)
    comp = r.uniform(3, 9, n)
    vel = 2.6 * (1.15 - 0.6 * np.abs(lado))
    tan = np.gradient(eixo, axis=0)
    tan /= np.hypot(tan[:, 0], tan[:, 1])[:, None]
    quadros = []
    for q in range(QUADROS_AGUA):
        t = Tela(W, H)
        idade = (q + fase) % QUADROS_AGUA
        vida = np.sin(math.pi * (idade + 0.5) / QUADROS_AGUA)
        for k in range(n):
            if vida[k] < 0.3:
                continue
            j = int(min(len(eixo) - 1, i0[k] + idade[k] * vel[k] / 2))
            px, py = eixo[j]
            tx, ty = tan[j]
            x = px - ty * lado[k] * 44
            y = py + tx * lado[k] * 44
            L = comp[k] * vida[k]
            if k % 3:  # crista curta, atravessada, em arco
                for s in range(-int(L), int(L) + 1):
                    a, b = round(x + s), round(y + (s / max(3, L)) ** 2 * 2.2)
                    if 0 <= a < W and 0 <= b < H and rio[b, a] < -7:
                        t.ponto(a, b, "agua", 5 if abs(s) < L * 0.6 and vida[k] > 0.75 else 4)
                        if k % 9 == 1 and abs(s) < L * 0.3 and vida[k] > 0.9:
                            t.ponto(a, b, "agua", 7)
            else:  # fio de correnteza
                for s in range(int(L * 1.5)):
                    jj = min(len(eixo) - 1, j + s // 2)
                    a = round(eixo[jj][0] - tan[jj][1] * lado[k] * 44)
                    b = round(eixo[jj][1] + tan[jj][0] * lado[k] * 44)
                    if 0 <= a < W and 0 <= b < H and rio[b, a] < -7:
                        t.ponto(a, b, "agua", 4)
        quadros.append(t)
    for y0 in range(0, H, ALT_SEG):
        a = np.any([t.a[y0:y0 + ALT_SEG] for t in quadros], axis=0)
        xs = np.where(a.any(0))[0]
        if not len(xs):  # o rio não passa por esta faixa
            continue
        x0, x1 = int(xs.min()), int(xs.max() + 1)
        fr = []
        for t in quadros:
            s = Tela(x1 - x0, ALT_SEG)
            s.rgb, s.a = t.rgb[y0:y0 + ALT_SEG, x0:x1].copy(), t.a[y0:y0 + ALT_SEG, x0:x1].copy()
            fr.append(s)
        segs.append((x0, y0, fr))
    return segs


__all__ = ["pintar", "detalhes", "brilho_agua", "INICIO"]
