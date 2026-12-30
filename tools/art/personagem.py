"""Junta modelo + esqueleto + pano + render + pintura e gera um quadro."""
import numpy as np
from escultura import ruido
from esqueleto import IDX, Rz
import modelos, pintura
from render3d import Cena, camera

class Malhao:
    """várias peças numa malha só"""
    def __init__(s, pecas, panos, mats):
        s.pecas, s.panos = pecas, panos; V, T, c, d = [], [], [], []; n = 0; s.bi, s.bw = [], []
        def add(v, t, cor, br, mat, rr):
            nonlocal n
            i = mats.setdefault(mat, len(mats) + 1); V.append(v); T.append(t + n); c.append(cor); n += len(v)
            r = ruido(rr, 5.5, 5) * .65 + ruido(rr, 2.6, 9) * .35
            d.append(np.stack([np.full(len(v), i / 64), np.broadcast_to(br, len(v)), r], 1))
        for p in pecas:
            add(p.V, p.T, p.cor, p.brilho, p.mat, p.V); s.bi.append(np.tile([IDX[p.ossos[0]], IDX[p.ossos[1]]], (len(p.V), 1))); s.bw.append(p.w)
        s.nr = n
        for p in panos: add(p.Vrest, p.T, p.cor, p.brilho, p.mat, p.Vrest)
        s.V, s.T, s.cor, s.dados = map(np.concatenate, (V, T, c, d)); s.bi = np.concatenate(s.bi) if s.bi else None; s.bw = np.concatenate(s.bw)
    def posa(s, RR, PP, P0, X):
        V = s.V[:s.nr]; out = 0
        for k in (0, 1):
            b = s.bi[:, k]; out = out + s.bw[:, k:k + 1] * (np.einsum('nij,nj->ni', RR[b], V - P0[b]) + PP[b])
        return np.concatenate([out] + [p.malha(x) for p, x in zip(s.panos, X)])

class Personagem:
    def __init__(s, id, threads=1):
        s.m = modelos.constroi(id); s.sk = s.m['sk']; mats = {}
        s.corpo = Malhao(s.m['pecas'], s.m['panos'], mats); s.arma = Malhao(s.m['arma'], [], mats) if s.m['arma'] else None
        s.cam = camera(id); s.fino = id != 'goblin'; s.capas = [mats[m] for m in ('capa_pano',) if m in mats]
        s.cena = Cena(s.cam, threads); s.cena.malha('corpo', s.corpo.V, s.corpo.T, s.corpo.cor, s.corpo.dados)
        if s.arma: s.cena.malha('arma', s.arma.V, s.arma.T, s.arma.cor, s.arma.dados)
    def quadro(s, RR, PP, X, giro):
        """devolve (corpo RGBA, arma RGBA ou None); a arma já sai recortada pelo corpo"""
        G = Rz(np.radians(giro)); P0 = s.sk.P0
        s.cena.atualiza('corpo', s.corpo.posa(RR, PP, P0, X) @ G.T); gc = s.cena.tira('corpo')
        A, rc = pintura.aplica(gc, s.cam.vis, fino=s.fino, capas=s.capas); corpo = pintura.reduz(A, rc)
        if not s.arma: return corpo, None
        s.cena.atualiza('arma', s.arma.posa(RR, PP, P0, []) @ G.T); ga = s.cena.tira('arma')
        A, rc = pintura.aplica(ga, s.cam.vis, 1.1)
        if A is not None:
            # oclusão: some onde o corpo está na frente; o traço da arma também respeita o corpo
            from scipy import ndimage as nd
            z = ga['z'][rc]; d, (iy, ix) = nd.distance_transform_edt(~ga['a'][rc], return_indices=True)
            A = A * (z[iy, ix] < gc['z'][rc] + .3)[..., None]
        return corpo, pintura.reduz(A, rc)

def compoe(c, a, fundo=None):
    c = c.astype(float) / 255; o = c.copy(); o[..., :3] *= o[..., 3:]
    if a is not None:
        a = a.astype(float) / 255; o = np.dstack([a[..., :3] * a[..., 3:], a[..., 3:]]) + o * (1 - a[..., 3:])
    if fundo is not None: return np.rint((o[..., :3] + np.asarray(fundo) * (1 - o[..., 3:])) * 255).clip(0, 255).astype(np.uint8)
    al = o[..., 3:]; return np.rint(np.dstack([o[..., :3] / np.maximum(al, 1e-6), al]) * 255).clip(0, 255).astype(np.uint8)
