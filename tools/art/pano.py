"""Pano simulado (Verlet): capa, saia da túnica, cachecol, trança. Dá o atraso natural de tecido."""
import numpy as np
from scipy.interpolate import CubicSpline
from escultura import F
from esqueleto import IDX, Rz

def _n(d): return np.sqrt(np.einsum('ij,ij->i', d, d))

class Pano:
    def __init__(s, nome, rest, osso, cor, anel=False, fixas=1, puxa=0.0, sub=(4, 4), brilho=0.0, arrasto=2.6,
                 massa=1.0, raio=1.2, tubo=None, osso_fix=None, vento=1.0, iters=8, mat=None, dobra=.25, frente=False):
        """rest: (nu,nv,3) em repouso; linha v=0 presa ao osso. puxa: rigidez (0..1) por linha rumo à forma de repouso.
        tubo: raios (nv,) se for uma corda (nu=1), p.ex. trança."""
        s.nome, s.osso, s.anel, s.fixas, s.arrasto, s.massa, s.raio, s.tubo = nome, osso, anel, fixas, arrasto, massa, raio, tubo
        s.rest = np.asarray(rest, float); s.nu, s.nv = s.rest.shape[:2]; s.vento = vento; s.iters = iters; s.dobra = dobra
        s.puxa = np.broadcast_to(np.asarray(puxa, float), (s.nv,)); s.sub = sub; s.brilho = brilho; s.mat = mat or nome
        s.frente = frente      # pano frontal que a coxa empurra para fora (saia aberta)
        s.osso_fix = osso_fix  # (ossos, pesos por coluna) para linha presa entre dois ossos
        s._restricoes(); s._malha(cor)

    def _restricoes(s):
        nu, nv = s.nu, s.nv; id = lambda i, j: (i % nu) * nv + j; L = []
        def lote(pares, k):
            if not pares: return
            a, b = np.array(pares).T; r = s.rest.reshape(-1, 3)
            L.append((a, b, np.linalg.norm(r[a] - r[b], axis=1), k))
        colu = range(nu if s.anel else nu - 1)
        for par in (0, 1):
            lote([(id(i, j), id(i, j + 1)) for i in range(nu) for j in range(nv - 1) if j % 2 == par], 1.0)
            if nu > 1: lote([(id(i, j), id(i + 1, j)) for i in colu if i % 2 == par for j in range(nv)], 1.0)
            if nu > 1:
                lote([(id(i, j), id(i + 1, j + 1)) for i in colu if i % 2 == par for j in range(nv - 1)], .5)
                lote([(id(i, j + 1), id(i + 1, j)) for i in colu if i % 2 == par for j in range(nv - 1)], .5)
        for g in (0, 1):
            lote([(id(i, j), id(i, j + 2)) for i in range(nu) for j in range(nv - 2) if (j // 2) % 2 == g], s.dobra)
            if nu > 3: lote([(id(i, j), id(i + 2, j)) for i in (range(nu) if s.anel else range(nu - 2)) if (i // 2) % 2 == g for j in range(nv)], s.dobra)
        s.L = L; s.w = np.ones(nu * nv); s.w[(np.arange(nu)[:, None] * nv + np.arange(s.fixas)).ravel()] = 0

    def alvo(s, RR, PP, P0):
        """forma de repouso levada pelo osso (ou mistura de ossos)"""
        r = s.rest.reshape(-1, 3)
        if s.osso_fix is None:
            b = IDX[s.osso]; return (r - P0[b]) @ RR[b].T + PP[b]
        out = 0
        for b, w in zip(*s.osso_fix):
            b = IDX[b]; out = out + ((r - P0[b]) @ RR[b].T + PP[b]) * np.repeat(np.asarray(w, float), s.nv)[:, None]
        return out

    def simula(s, amostra, P0, colisores, T, tempos, laco, vel, pre=3, dt=1 / 240., fase=0.0, sob=()):
        """amostra(t s)->(RR,PP); tempos: instantes de saída (s); vel(t): velocidade do personagem no espaço local;
        sob: pano já simulado que fica por baixo deste (manto sobre capa sobre saia)"""
        s.hist = {}
        g = np.array([0, 0, -620.0]) * s.massa
        ini = -pre * T if laco else -0.8
        n0 = int(np.floor(ini / dt)); n1 = int(np.ceil(max(tempos) / dt)) + 1
        RR, PP = amostra(ini); X = s.alvo(RR, PP, P0); Xa = X.copy(); saida = {}
        quer = {int(round(t / dt)): i for i, t in enumerate(tempos)}
        jj = np.tile(np.arange(s.nv), s.nu) / max(s.nv - 1, 1); ii = np.repeat(np.arange(s.nu), s.nv)
        px = np.tile(s.puxa, s.nu)[:, None]; W = s.w[:, None]
        for n in range(n0, n1 + 1):
            t = n * dt; RR, PP = amostra(t); A = s.alvo(RR, PP, P0)
            ar = -np.asarray(vel(t), float) * s.vento
            fas = 2 * np.pi * t / T if laco else 2 * np.pi * t / .8
            turb = np.stack([np.sin(fas - jj * 3.2 + ii * .5 + fase), np.sin(2 * fas - jj * 4 + ii * .8), 0 * jj], 1)
            sopro = ar + turb * (14 + .14 * np.linalg.norm(ar)) * jj[:, None]
            V = (X - Xa) / dt
            V += (g + (sopro - V) * s.arrasto) * dt
            V *= np.minimum(1, 900 / np.maximum(_n(V), 1e-6))[:, None]
            Xn = X + V * dt * W; Xa = X; X = Xn
            X += (A - X) * px * W
            X = np.where(W == 0, A, X)
            for k in range(s.iters):
                for a, b, r, rig in s.L:
                    d = X[b] - X[a]; l = _n(d); w = s.w[a] + s.w[b]
                    c = (rig * (l - r) / np.maximum(l * np.maximum(w, 1e-9), 1e-9))[:, None] * d
                    X[a] += c * s.w[a][:, None]; X[b] -= c * s.w[b][:, None]
                if k % 3 == 1 or k == s.iters - 1:
                    X = s._colide(X, RR, PP, P0, colisores)
                    for b in sob: X = s._sobre(X, b, n)
            s.hist[n] = X.copy()
            if n in quer: saida[quer[n]] = X.copy()
        return np.array([saida[i] for i in range(len(tempos))])

    def _sobre(s, X, sob, n):
        S = sob.hist[n].reshape(sob.nu, sob.nv, 3); N = S - S.mean(0); N /= np.linalg.norm(N, axis=2)[..., None]
        S, N = S.reshape(-1, 3), N.reshape(-1, 3); D = np.linalg.norm(X[:, None] - S[None], axis=2); j = D.argmin(1); i = np.arange(len(X))
        f = 3.6 - ((X - S[j]) * N[j]).sum(1); m = (f > 0) & (D[i, j] < 13) & (s.w > 0) & (N[j, 1] > -.2); X[m] += (N[j] * f[:, None])[m]
        return X

    def _colide(s, X, RR, PP, P0, cols):
        for (ba, la, bb, lb, ra, rb) in cols:
            a = RR[IDX[ba]] @ (np.asarray(la) - P0[IDX[ba]]) + PP[IDX[ba]]
            b = RR[IDX[bb]] @ (np.asarray(lb) - P0[IDX[bb]]) + PP[IDX[bb]]
            ab = b - a; h = np.clip((X - a) @ ab / max(ab @ ab, 1e-6), 0, 1)
            d = X - a - h[:, None] * ab; l = _n(d); r = ra + (rb - ra) * h + s.raio
            f = (l < r) & (s.w > 0)
            X[f] += (d[f] / np.maximum(l[f], 1e-6)[:, None]) * (r[f] - l[f])[:, None]
        if s.frente:     # a coxa que sobe levanta a frente da saia em vez de furá-la
            fr = (s.rest.reshape(-1, 3)[:, 1] < -2) & (s.w > 0)
            for (ba, la, bb, lb, ra, rb) in cols:
                if not ba.startswith('coxa'): continue
                a = RR[IDX[ba]] @ (np.asarray(la) - P0[IDX[ba]]) + PP[IDX[ba]]; b = RR[IDX[bb]] @ (np.asarray(lb) - P0[IDX[bb]]) + PP[IDX[bb]]
                c = np.linalg.norm(b - a); u = (b - a) / c; nn = np.array([0, -1., 0]); nn = nn - u * (nn @ u); nn /= max(np.linalg.norm(nn), 1e-6)
                D = X - a; h = D @ u / c; la_ = D @ np.cross(u, nn); r = ra + (rb - ra) * np.clip(h, 0, 1) + s.raio
                pr = np.sqrt(np.maximum(r * r - la_ * la_, 0)) - D @ nn; f = fr & (h > 0) & (h < 1) & (np.abs(la_) < r) & (pr > 0) & (pr < 2.2 * r); X[f] += nn * pr[f][:, None]
        ch = X[:, 2] < 1.5; X[ch, 2] = 1.5
        return X

    # ---- malha de saída, reamostrada por spline ----
    def _malha(s, cor):
        su, sv = s.sub; nu, nv = s.nu, s.nv
        s.tv = np.linspace(0, nv - 1, (nv - 1) * sv + 1); E = np.eye(nv)
        s.Mv = CubicSpline(np.arange(nv), E)(s.tv) if nv > 2 else np.stack([1 - s.tv, s.tv], 1)
        if s.tubo is not None:
            s.nl = 12; ang = np.linspace(0, 2 * np.pi, s.nl, endpoint=False); s.ang = ang; NU = s.nl; anel = True
            s.tu = np.arange(s.nl) / s.nl * (nu - 1 or 1)
        elif s.anel:
            s.tu = np.linspace(0, nu, nu * su, endpoint=False)
            s.Mu = CubicSpline(np.arange(nu + 1), np.r_[np.eye(nu), np.eye(nu)[:1]], bc_type='periodic')(s.tu); NU = len(s.tu); anel = True
        else:
            s.tu = np.linspace(0, nu - 1, (nu - 1) * su + 1); s.Mu = CubicSpline(np.arange(nu), np.eye(nu))(s.tu); NU = len(s.tu); anel = False
        NV = len(s.tv); T = []
        for i in range(NU if anel else NU - 1):
            k = (i + 1) % NU
            a = i * NV + np.arange(NV - 1); b = k * NV + np.arange(NV - 1)
            T += [np.stack([a, b, b + 1], 1), np.stack([a, b + 1, a + 1], 1)]
        s.T = np.concatenate(T).astype(np.int32)
        U, Vv = np.meshgrid(s.tu / (nu if s.anel else max(nu - 1, 1)), s.tv / (nv - 1), indexing='ij')
        s.uv = np.stack([U.ravel(), Vv.ravel()], 1)
        r = s.malha(s.rest.reshape(-1, 3)); s.Vrest = r
        s.cor = np.clip(cor(s.uv, r), 0, 1).astype(F)
    def malha(s, X):
        X = X.reshape(s.nu, s.nv, 3)
        if s.tubo is not None:
            C = s.Mv @ X[0]; d = np.gradient(C, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]
            a = np.cross(d, [1., 0, 0]); a /= np.linalg.norm(a, axis=1)[:, None]; b = np.cross(d, a)
            r = np.interp(s.tv, np.arange(s.nv), s.tubo) if callable(s.tubo) is False else s.tubo(s.tv / (s.nv - 1))
            return (C[None] + (np.cos(s.ang)[:, None, None] * a[None] + np.sin(s.ang)[:, None, None] * b[None]) * r[None, :, None]).reshape(-1, 3)
        return np.matmul(s.Mv, (s.Mu @ X.reshape(s.nu, -1)).reshape(-1, s.nv, 3)).reshape(-1, 3)
