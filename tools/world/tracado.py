"""Traçado de um mapa: por onde passam caminho, água, clareiras e salas. Medidas em px de arte."""
import os
from importlib import import_module

import numpy as np
from scipy import ndimage as ndi
from scipy.interpolate import splev, splprep

from paleta import BIOMA
from util import rng, ruido

M = import_module(f"mapas.m{os.environ.get('MAPA', '1')}")
COLS, LINS, LADO = M.COLS, M.LINS, 32
W, H = COLS * LADO, LINS * LADO
INICIO, PONTE = M.INICIO, M.PONTE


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
    for nome, (pts, meia) in M.CAMINHOS.items():
        d = distancia(curva(pts))
        d_cam = np.minimum(d_cam, d - meia)
        aberto = np.minimum(aberto, d - meia - 46)
    d_cam += (n2 - 0.5) * 15 + (fino - 0.5) * 5 + (n1 - 0.5) * 9
    if BIOMA == "pantano":  # manchas de lama fora da trilha
        d_cam = np.minimum(d_cam, (0.66 - ruido(H, W, 70, r, 2)) * 170 + (fino - 0.5) * 6)
    for cx, cy, rx, ry in M.ABERTOS:
        q = np.hypot((xx - cx) / rx, (yy - cy) / ry)
        aberto = np.minimum(aberto, (q - 1) * min(rx, ry))
    aberto = aberto + ondul
    zona = np.zeros((H, W), bool)
    if M.ZONA:
        _, x0, y0, x1, y1 = M.ZONA
        zona = (xx >= x0) & (xx < x1) & (yy >= y0) & (yy < y1)
    if M.SALAS:
        aberto = np.where(zona, 1e3, aberto)
    for x0, y0, x1, y1 in M.SALAS:  # paredes retas: sem ondulação
        aberto = np.minimum(aberto, np.maximum.reduce([x0 - xx, xx - x1, y0 - yy, yy - y1]).astype(float))
    borda = np.minimum.reduce([xx, yy, W - 1 - xx, H - 1 - yy]).astype(float)
    fecha = 84 - borda  # a mata sempre fecha as margens, menos nas saídas
    for sx, sy in M.SAIDAS:
        fecha[(np.abs(xx - sx) < 100) & (np.abs(yy - sy) < 100)] = -1e9
    aberto = np.maximum(aberto, fecha)

    d_rio, rio = np.full((H, W), 1e3), None
    for cx, cy, rx, ry in M.LAGOS:
        d_rio = np.minimum(d_rio, (np.hypot((xx - cx) / rx, (yy - cy) / ry) - 1) * min(rx, ry) + (n2 - 0.5) * 10)
    if M.RIACHO:
        rio = curva(M.RIACHO)
        d_riacho = distancia(rio) - (45 + (n3 - 0.5) * 16 + (n2 - 0.5) * 5)
        # sob a ponte o leito é regular
        k = np.exp(-(((yy - PONTE[1]) / 60.0) ** 2))
        d_rio = np.minimum(d_rio, d_riacho * (1 - k) + (distancia(rio) - 45) * k)

    andavel = aberto <= 0
    lab, _ = ndi.label(andavel | (d_rio < 20))
    andavel &= lab == lab[INICIO[1], INICIO[0]]
    d_mata = np.where(andavel, -ndi.distance_transform_edt(andavel), ndi.distance_transform_edt(~andavel))
    return {"cam": d_cam, "rio": d_rio, "mata": d_mata, "eixo_rio": rio, "n1": n1, "n2": n2, "n3": n3, "fino": fino, "zona": zona, "parede": zona & (d_mata > 0), "falha": zona & (n2 + (n1 - 0.5) * 0.6 > 0.66) & (d_mata < 0)}
