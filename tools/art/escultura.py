"""Escultura por campos de distância (SDF) -> malha, com pintura por vértice."""
import numpy as np
from skimage.measure import marching_cubes

F = np.float32
def v(*a): return np.array(a, F)
def _len(p): return np.sqrt(np.einsum('...i,...i->...', p, p))

# ---------- primitivas (p: (...,3)) ----------
def esfera(p, c, r): return _len(p - v(*c)) - r
def elip(p, c, r):
    r = v(*r); q = p - v(*c)
    k0 = _len(q / r); k1 = _len(q / (r * r))
    return k0 * (k0 - 1) / np.maximum(k1, 1e-6)
def cone(p, a, b, ra, rb):
    """cápsula com raio variável (aproximação suave)"""
    a, b = v(*a), v(*b); ba = b - a
    h = np.clip(((p - a) @ ba) / float(ba @ ba), 0, 1)
    return _len(p - a - h[..., None] * ba) - (ra + (rb - ra) * h)
def caixa(p, c, h, r=0.0, R=None):
    q = p - v(*c)
    if R is not None: q = q @ np.asarray(R, F)
    d = np.abs(q) - (v(*h) - r)
    return _len(np.maximum(d, 0)) + np.minimum(d.max(-1), 0) - r
def toro(p, c, R, r, achata=1.0, eixo=(0, 0, 1), elipse=(1, 1)):
    q = p - v(*c); n = v(*eixo); n = n / np.linalg.norm(n)
    z = q @ n; q2 = q - z[..., None] * n
    q2 = q2 / v(elipse[0], elipse[1], 1)
    d = _len(q2) - R
    return np.sqrt((d * min(elipse)) ** 2 + (z / achata) ** 2) - r
def une(*ds): return np.minimum.reduce(ds)
def sune(k, *ds):
    d = ds[0]
    for e in ds[1:]:
        h = np.clip(0.5 + 0.5 * (e - d) / k, 0, 1)
        d = e * (1 - h) + d * h - k * h * (1 - h) if False else (e + (d - e) * h - k * h * (1 - h))
    return d
def ssub(k, d, corte):
    h = np.clip(0.5 - 0.5 * (d + corte) / k, 0, 1)
    return d + (-corte - d) * h + k * h * (1 - h)
def bez(a, b, c, n):
    t = np.linspace(0, 1, n)[:, None]; a, b, c = map(np.asarray, (a, b, c))
    return (1 - t) ** 2 * a + 2 * t * (1 - t) * b + t * t * c
def mecha(p, a, b, c, r0, r1, n=7, achata=None, barriga=0.35):
    """mecha de cabelo: tubo curvo que engrossa no meio e termina em ponta"""
    pts = bez(a, b, c, n); t = np.linspace(0, 1, n)
    rr = (r0 + (r1 - r0) * t ** 1.4) * (1 + barriga * np.sin(np.pi * np.minimum(t * 1.3, 1)))
    lo = pts.min(0) - r0 * 2 - 3; hi = pts.max(0) + r0 * 2 + 3
    d = np.full(p.shape[:-1], 6.0, F)
    m = ((p > v(*lo)) & (p < v(*hi))).all(-1)
    if m.any():
        q = p[m]
        d[m] = np.minimum.reduce([cone(q, pts[i], pts[i + 1], rr[i], rr[i + 1]) for i in range(n - 1)])
    return d

# ---------- ruído de valor 3D ----------
_rng = np.random.default_rng(7); _T = _rng.random((32, 32, 32)).astype(F)
def ruido(p, esc, seed=0):
    q = np.asarray(p, F) / esc + seed * 3.71
    i = np.floor(q).astype(int); f = q - i; f = f * f * (3 - 2 * f)
    r = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (f[..., 0] if dx else 1 - f[..., 0]) * (f[..., 1] if dy else 1 - f[..., 1]) * (f[..., 2] if dz else 1 - f[..., 2])
                r = r + w * _T[(i[..., 0] + dx) % 32, (i[..., 1] + dy) % 32, (i[..., 2] + dz) % 32]
    return r * 2 - 1

def hexc(h):
    h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], F)
def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mix(a, b, t): return a + (b - a) * np.asarray(t)[..., None]

class Peca:
    """Malha pintada e presa a até dois ossos."""
    def __init__(s, nome, V, T, cor, osso, brilho=0.0, mat=None):
        s.nome = nome; s.V = V.astype(F); s.T = T.astype(np.int32); n = len(V)
        s.cor = np.broadcast_to(np.asarray(cor, F), (n, 3)).copy()
        s.brilho = np.broadcast_to(np.asarray(brilho, F), (n,)).copy()
        s.mat = mat or nome; s.bi = np.zeros((n, 2), int); s.bw = np.zeros((n, 2), F)
        s.prende(osso)
    def prende(s, a, b=None, w=None):
        """osso a com peso 1-w, osso b com peso w"""
        s.ossos = (a, b or a)
        w = np.zeros(len(s.V), F) if w is None else np.asarray(w, F)
        s.w = np.stack([1 - w, w], 1); return s
    def pinta(s, f): s.cor = np.clip(f(s.V, s.cor), 0, 1).astype(F); return s
    def grad(s, z0, z1, k0=0.72, k1=1.08, manchas=0.07, esc=9):
        """degradê pintado (base escura -> topo claro) + manchas de pincel"""
        t = ss(z0, z1, s.V[:, 2])
        g = k0 + (k1 - k0) * t + manchas * ruido(s.V, esc) + manchas * .5 * ruido(s.V, esc * .35, 3)
        # sombras puxam para o frio, luzes para o quente
        tint = np.stack([g, g * (0.985 + .015 * t), g * (1.10 - .12 * t)], 1)
        s.cor = np.clip(s.cor * tint, 0, 1).astype(F); return s
    def espelha(s, nome, troca=lambda b: b):
        V = s.V * v(-1, 1, 1); q = Peca(nome, V, s.T[:, ::-1], s.cor, 'x', s.brilho, nome)
        q.ossos = tuple(troca(b) for b in s.ossos); q.w = s.w.copy(); return q

def esculpe(nome, f, lo, hi, passo, cor, osso, brilho=0.0, mat=None, suaviza=0):
    lo, hi = np.array(lo, F), np.array(hi, F); n = np.ceil((hi - lo) / passo).astype(int) + 1
    ax = [lo[i] + passo * np.arange(n[i], dtype=F) for i in range(3)]
    P = np.stack(np.meshgrid(*ax, indexing='ij'), -1)
    D = f(P).astype(F)
    for i in range(3):  # fecha a malha nas bordas da grade
        for j in (0, -1):
            sl = [slice(None)] * 3; sl[i] = j; D[tuple(sl)] = np.maximum(D[tuple(sl)], .3)
    V, T, _, _ = marching_cubes(D, 0.0)
    V = V * passo + lo
    # projeta os vértices no zero do campo: remove o serrilhado da grade
    return Peca(nome, V.astype(F), T[:, ::-1], cor, osso, brilho, mat)
