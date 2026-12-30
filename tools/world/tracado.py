"""Traçado de Greenfall 01: por onde passam caminho, riacho e clareiras. Medidas em px de arte."""
import numpy as np
from scipy import ndimage as ndi
from scipy.interpolate import splev, splprep

from util import rng, ruido

COLS, LINS, LADO = 60, 44, 32
W, H = COLS * LADO, LINS * LADO

INICIO = (336, 1118)
PONTE = (914, 640)
RUINA = (480, 330)
CLAREIRA = (1430, 590)
BOSQUE = (1440, 1130)

CAMINHOS = {
    "principal": ([(150, 1085), (300, 1082), (430, 1060), (560, 955), (655, 800), (770, 668), (914, 641), (1060, 648), (1190, 600), (1340, 585)], 25),
    "ruina": ([(655, 805), (612, 680), (545, 560), (488, 450), (480, 390)], 18),
    "bosque": ([(1360, 590), (1440, 700), (1492, 840), (1470, 980), (1440, 1090)], 18),
    "porta1": ([(222, 1000), (228, 1040), (262, 1080)], 15),
    "porta2": ([(436, 985), (432, 1020), (420, 1062)], 13),
}
RIACHO = [(1015, -60), (1000, 100), (945, 270), (900, 430), (913, 560), (914, 640), (912, 730), (862, 880), (828, 1030), (870, 1180), (905, 1320), (900, 1470)]
ABERTOS = [(300, 1085, 232, 178), (600, 1090, 200, 120), (RUINA[0], RUINA[1] + 10, 222, 172), (CLAREIRA[0], CLAREIRA[1], 350, 292),
           (BOSQUE[0], BOSQUE[1], 235, 168), (700, 790, 120, 110)]


def curva(pontos, passo=2.0):
    p = np.array(pontos, float)
    tck, _ = splprep(p.T, s=0, k=min(3, len(p) - 1))
    u = np.linspace(0, 1, 4000)
    xy = np.array(splev(u, tck)).T
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(xy, axis=0).T))]
    alvo = np.arange(0, d[-1], passo)
    return np.c_[np.interp(alvo, d, xy[:, 0]), np.interp(alvo, d, xy[:, 1])]


def distancia(xy):
    m = np.ones((H, W), bool)
    q = np.rint(xy).astype(int)
    ok = (q[:, 0] >= 0) & (q[:, 0] < W) & (q[:, 1] >= 0) & (q[:, 1] < H)
    m[q[ok, 1], q[ok, 0]] = False
    return ndi.distance_transform_edt(m)


def calcular():
    r = rng(2024)
    n1, n2, n3 = ruido(H, W, 90, r, 2), ruido(H, W, 26, r, 2), ruido(H, W, 60, r, 2)
    fino = ruido(H, W, 7, r, 2)
    yy, xx = np.mgrid[0:H, 0:W]
    ondul = (n1 - 0.5) * 26 + (n2 - 0.5) * 12

    d_cam = np.full((H, W), 1e9)
    aberto = np.full((H, W), 1e9)
    for nome, (pts, meia) in CAMINHOS.items():
        d = distancia(curva(pts))
        d_cam = np.minimum(d_cam, d - meia)
        aberto = np.minimum(aberto, d - meia - 46)
    d_cam += (n2 - 0.5) * 14 + (fino - 0.5) * 3 + (n1 - 0.5) * 10
    for cx, cy, rx, ry in ABERTOS:
        q = np.hypot((xx - cx) / rx, (yy - cy) / ry)
        aberto = np.minimum(aberto, (q - 1) * min(rx, ry))
    aberto = aberto + ondul
    borda = np.minimum.reduce([xx, yy, W - 1 - xx, H - 1 - yy]).astype(float)
    aberto = np.maximum(aberto, 84 - borda)  # a mata sempre fecha as margens

    rio = curva(RIACHO)
    d_rio = distancia(rio) - (45 + (n3 - 0.5) * 16 + (n2 - 0.5) * 5)
    # sob a ponte o leito é regular
    k = np.exp(-(((yy - PONTE[1]) / 60.0) ** 2))
    d_rio = d_rio * (1 - k) + (distancia(rio) - 45) * k

    andavel = aberto <= 0
    lab, _ = ndi.label(andavel | (d_rio < 20))
    andavel &= lab == lab[INICIO[1], INICIO[0]]
    d_mata = np.where(andavel, -ndi.distance_transform_edt(andavel), ndi.distance_transform_edt(~andavel))
    return {"cam": d_cam, "rio": d_rio, "mata": d_mata, "eixo_rio": rio, "n1": n1, "n2": n2, "n3": n3, "fino": fino}
