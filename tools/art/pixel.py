"""Acabamento em pixel art: cada pixel nasce do tom mais votado entre as amostras 3D dele, com contorno de um pixel."""
import numpy as np
from scipy import ndimage as nd
from render3d import SOL, ESC, Q

# multiplicador de cor por tom, do escuro ao claro: a sombra puxa para o roxo e a luz para o amarelo
RAMPA = np.array([[.40, .33, .47], [.66, .59, .72], [.96, .93, .95], [1.22, 1.16, 1.02]])
RAMPA_PELE = np.array([[.60, .42, .44], [.82, .66, .64], [1.02, .99, .96], [1.14, 1.10, 1.04]])
CORTES = np.array([.34, .56, .86])
TINTA = np.array([.105, .065, .10])

def celulas(v): return v.reshape(Q, ESC, Q, ESC, *v.shape[2:]).swapaxes(1, 2).reshape(Q, Q, ESC * ESC, *v.shape[2:])

def pinta(g, pele=(), peso=None, traco=True):
    """passes -> dict(cor QxQx3, a QxQ, z QxQ) sem contorno. `peso`: material -> voto (olhos valem mais, para não sumirem)"""
    a, n = g['a'], g['n']; idm = np.where(a, np.rint(g['dados'][..., 0] * 64).astype(int), 0); br = g['dados'][..., 1]
    ndl = n @ SOL; som = np.where(ndl > .05, np.clip(g['luz'] / np.maximum(ndl, .05), 0, 1), 0)
    am = a.astype(float); zz = np.where(a, g['z'], 0); w = nd.gaussian_filter(am, 7) + 1e-6
    oc = np.clip((zz - nd.gaussian_filter(zz, 7) / w) * .035, 0, .35)
    L = np.minimum(ndl * .5 + .5, .36 + .70 * som) - oc + .05 * n[..., 2]
    tom = np.digitize(L, CORTES); met = (br > .6) & a
    # metal: contraste de espelho, com faixa clara estreita
    tom = np.where(met, np.digitize(L + .10 * np.sin(n[..., 0] * 6 + n[..., 2] * 4), [.30, .46, .66]), tom)
    R = np.where(np.isin(idm, pele)[..., None], RAMPA_PELE[tom], RAMPA[tom]); C = np.clip(g['cor'] * R, 0, 1)
    A, I, T, K, Z = (celulas(x) for x in (a, idm, tom, C, g['z'])); cheio = A.mean(2) >= .42; B = celulas(g['cor']); E = A & (B.mean(-1) < .30)
    voto = np.ones(66); 
    for m, p in (peso or {}).items(): voto[m] = p
    rot = I * 4 + T; pv = voto[I] * A; ys, xs = np.nonzero(cheio); cor = np.zeros((Q, Q, 3)); z = np.full((Q, Q), 1e4); mat = np.zeros((Q, Q), int)
    for y, x in zip(ys, xs):
        h = np.bincount(I[y, x], pv[y, x]); m = h.argmax(); s = I[y, x] == m
        if traco and m in pele and (e := s & E[y, x]).sum() > .16 * s.sum():      # olho, sobrancelha: traço pequeno que a votação apagaria
            cor[y, x] = B[y, x][e].mean(0) * .55; z[y, x] = Z[y, x][s].mean(); mat[y, x] = 65; continue
        h = np.bincount(T[y, x][s]); s &= T[y, x] == h.argmax()
        cor[y, x] = K[y, x][s].mean(0); z[y, x] = Z[y, x][s].mean(); mat[y, x] = m
    return dict(cor=cor, a=cheio, z=z, mat=mat)

def _viz(v, fora):
    P = np.pad(v, 1, constant_values=fora); return P[:-2, 1:-1], P[2:, 1:-1], P[1:-1, :-2], P[1:-1, 2:]

def traca(p, salto=9.0, olhos=()):
    """vinco escuro onde uma parte passa na frente de outra e contorno externo de um pixel -> RGBA uint8, com a profundidade do traço"""
    cor, a, z = p['cor'].copy(), p['a'], p['z']; perto = np.min(_viz(np.where(a, z, 1e4), 1e4), 0)
    v = a & (z - perto > salto) & ~np.isin(p['mat'], [65, *olhos]); cor[v] = cor[v] * [.42, .36, .46] + TINTA * .35
    fora = ~a & np.max(_viz(a, False), 0); viz = np.stack(_viz(a, False)); soma = np.zeros((Q, Q, 3))
    P = np.pad(cor, ((1, 1), (1, 1), (0, 0)))
    for k, s in enumerate((P[:-2, 1:-1], P[2:, 1:-1], P[1:-1, :-2], P[1:-1, 2:])): soma += s * viz[k][..., None]
    md = soma / np.maximum(viz.sum(0), 1)[..., None]; cor[fora] = md[fora] * .16 + TINTA
    out = np.zeros((Q, Q, 4), np.uint8); t = a | fora; out[t] = np.c_[np.clip(cor[t], 0, 1) * 255, np.full(t.sum(), 255)].round(); return out, np.where(a, z, np.where(fora, perto, 1e4))

def paleta(imgs, n=44):
    """paleta única do personagem (Lab, k-médias) aplicada a todos os quadros"""
    from skimage.color import rgb2lab, lab2rgb
    from scipy.cluster.vq import kmeans2
    px = np.concatenate([i[i[..., 3] > 0][:, :3] for i in imgs]); u, inv, c = np.unique(px, axis=0, return_inverse=True, return_counts=True)
    lab = rgb2lab(u[None] / 255.)[0]; rg = np.random.default_rng(3); am = lab[rg.choice(len(u), min(60000, len(u) * 3), p=c ** .6 / (c ** .6).sum())]
    ce, _ = kmeans2(am, n, iter=30, minit='++', seed=4); perto = np.concatenate([((b[:, None] - ce[None]) ** 2).sum(-1).argmin(1) for b in np.array_split(lab, len(lab) // 4000 + 1)])
    cor = np.rint(np.clip(lab2rgb(ce[None])[0], 0, 1) * 255).astype(np.uint8)[perto][inv]; k = 0; out = []
    for i in imgs:
        o = i.copy(); m = i[..., 3] > 0; q = int(m.sum()); o[m, :3] = cor[k:k + q]; k += q; out.append(o)
    return out
