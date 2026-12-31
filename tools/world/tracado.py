"""Traçado de um mapa: por onde passam caminho, água, clareiras e salas. Medidas em px de arte."""
import os
from importlib import import_module

import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from scipy.interpolate import splev, splprep

from paleta import BIOMA
from util import rng, ruido

M = import_module(f"mapas.m{os.environ.get('MAPA', '1')}")
# O que um mapa pode deixar de declarar. O significado de cada um está em mapas/GUIA.md.
for _nome, _valor in {"PONTES": [], "LAJES": None, "RIACHO": None, "LAGOS": [], "SALAS": [], "ZONA": None, "ZONA_MAIS": [], "CAMPO": 0, "BOSQUES": 420, "FECHADOS": [],
                      "BORDO": 0, "SOIS": (), "MORADORES": [], "PAPEIS": [], "REGIOES": [], "MARCOS": [], "SAIDAS": []}.items():
    if not hasattr(M, _nome):
        setattr(M, _nome, _valor)
COLS, LINS, LADO = M.COLS, M.LINS, 32
W, H = COLS * LADO, LINS * LADO
INICIO, PONTES = M.INICIO, M.PONTES
AREA = W * H / (1920 * 1408)  # quantas vezes o primeiro mapa; dá a medida dos sorteios


def curva(pontos, passo=2.0):
    p = np.array(pontos, float)
    tck, _ = splprep(p.T, s=0, k=min(3, len(p) - 1))
    u = np.linspace(0, 1, 4000)
    xy = np.array(splev(u, tck)).T
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(xy, axis=0).T))]
    alvo = np.arange(0, d[-1], passo)
    return np.c_[np.interp(alvo, d, xy[:, 0]), np.interp(alvo, d, xy[:, 1])]


def distancia(xy):
    """Distância até a linha, medida na metade da resolução e ampliada."""
    q = (np.asarray(xy) / 2).astype(int)
    h, w = H // 2, W // 2
    fora = np.full((H, W), 1e6, np.float32)
    dentro = q[(q[:, 0] >= 0) & (q[:, 0] < w) & (q[:, 1] >= 0) & (q[:, 1] < h)]
    if not len(dentro):
        return fora
    # só a vizinhança interessa: além de 400 px tudo é "longe"
    x0, y0 = np.maximum(0, dentro.min(0) - 200)
    x1, y1 = np.minimum((w, h), dentro.max(0) + 201)
    m = np.ones((y1 - y0, x1 - x0), bool)
    m[dentro[:, 1] - y0, dentro[:, 0] - x0] = False
    d = (ndi.distance_transform_edt(m) * 2).astype(np.float32)
    fora[y0 * 2:y1 * 2, x0 * 2:x1 * 2] = np.asarray(Image.fromarray(d).resize(((x1 - x0) * 2, (y1 - y0) * 2), Image.BILINEAR))
    return fora


def calcular():
    r = rng(2024)
    n1, n2, n3 = ruido(H, W, 90, r, 2), ruido(H, W, 26, r, 2), ruido(H, W, 60, r, 2)
    fino = ruido(H, W, 7, r, 2)
    yy, xx = np.ogrid[0:H, 0:W]
    yy, xx = yy.astype(np.float32), xx.astype(np.float32)
    ondul = (n1 - 0.5) * 26 + (n2 - 0.5) * 12

    d_cam = np.full((H, W), 1e9, np.float32)
    aberto = np.full((H, W), 1e9, np.float32)
    for nome, (pts, meia) in M.CAMINHOS.items():
        d = distancia(curva(pts))
        d_cam = np.minimum(d_cam, d - meia)
        aberto = np.minimum(aberto, d - meia - 46)
    d_cam += (n2 - 0.5) * 15 + (fino - 0.5) * 5 + (n1 - 0.5) * 9
    if BIOMA == "pantano":  # manchas de lama fora da trilha
        d_cam = np.minimum(d_cam, (0.66 - ruido(H, W, 70, r, 2)) * 170 + (fino - 0.5) * 6)
    # em volta de um marco e da chegada de uma passagem há sempre chão livre
    chegadas = [(x, y + 20, 150, 110) for _, _, x, y in M.MARCOS] + [(*q[7], 120, 100) for q in M.PASSAGENS]
    for cx, cy, rx, ry in [*M.ABERTOS, *(chegadas if not M.SALAS else [])]:
        q = np.hypot((xx - cx) / rx, (yy - cy) / ry)
        aberto = np.minimum(aberto, (q - 1) * min(rx, ry))
    aberto_feito = aberto.copy()
    if M.CAMPO:  # campo aberto com bosques: `CAMPO` é a parte do mapa que fica livre
        largo = ruido(H, W, M.BOSQUES, r, 2)
        aberto = np.minimum(aberto, (np.quantile(largo[::8, ::8], 1 - M.CAMPO) - largo) * M.BOSQUES * 1.5)
    for cx, cy, rx, ry in M.FECHADOS:  # mata ou rocha garantida, por cima do campo; estradas e clareiras vencem
        q = np.hypot((xx - cx) / rx, (yy - cy) / ry)
        dentro = (1 - q) * min(rx, ry)
        aberto = np.where((dentro > 0) & (aberto_feito > 0), np.maximum(aberto, dentro), aberto)
    aberto = aberto + ondul
    zona = np.zeros((H, W), bool)
    if M.ZONA:
        for x0, y0, x1, y1 in (M.ZONA[1:], *M.ZONA_MAIS):
            zona |= (xx >= x0) & (xx < x1) & (yy >= y0) & (yy < y1)
    if M.SALAS:
        aberto = np.where(zona, np.float32(1e3), aberto)
    for x0, y0, x1, y1 in M.SALAS:  # paredes retas: sem ondulação
        aberto = np.minimum(aberto, np.maximum(np.maximum(x0 - xx, xx - x1), np.maximum(y0 - yy, yy - y1)))
    borda = np.minimum(np.minimum(xx, W - 1 - xx), np.minimum(yy, H - 1 - yy))
    fecha = 84 - borda  # a mata sempre fecha as margens, menos nas saídas
    for sx, sy in M.SAIDAS:
        fecha[(np.abs(xx - sx) < 100) & (np.abs(yy - sy) < 100)] = -1e9
    aberto = np.maximum(aberto, fecha)

    d_rio, rio = np.full((H, W), 1e3, np.float32), None
    for cx, cy, rx, ry in M.LAGOS:
        d_rio = np.minimum(d_rio, (np.hypot((xx - cx) / rx, (yy - cy) / ry) - 1) * min(rx, ry) + (n2 - 0.5) * 10)
    if M.RIACHO:
        rio = curva(M.RIACHO)
        d_riacho = distancia(rio) - (45 + (n3 - 0.5) * 16 + (n2 - 0.5) * 5)
        # sob a ponte o leito é regular
        k = np.zeros((H, 1), np.float32)
        for _, py in PONTES:
            k = np.maximum(k, np.exp(-(((yy - py) / 60.0) ** 2)))
        d_rio = np.minimum(d_rio, d_riacho * (1 - k) + (distancia(rio) - 45) * k)

    andavel = aberto <= 0
    lab, _ = ndi.label(andavel | (d_rio < 20))
    andavel &= lab == lab[INICIO[1], INICIO[0]]
    d_mata = np.where(andavel, -ndi.distance_transform_edt(andavel).astype(np.float32), ndi.distance_transform_edt(~andavel).astype(np.float32))
    return {"cam": d_cam, "rio": d_rio, "mata": d_mata, "eixo_rio": rio, "n1": n1, "n2": n2, "n3": n3, "fino": fino, "zona": zona, "parede": zona & (d_mata > 0), "falha": zona & (n2 + (n1 - 0.5) * 0.6 > 0.66) & (d_mata < 0)}
