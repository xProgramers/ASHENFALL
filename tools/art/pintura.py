"""Acabamento 2D: tons de cel com borda pincelada, luz de contorno, traço colorido. Trabalha a 4x e reduz no fim."""
import numpy as np
from scipy import ndimage as nd
from render3d import SOL, ESC, Q
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
RIM = np.array([.80, .55, .25]); RIM = RIM / np.linalg.norm(RIM)
SOMBRA = np.array([.58, .53, .72]); MEIO = np.array([.92, .895, .945]); LUZ = np.array([1.17, 1.12, 1.0])
PELE = np.array([.80, .66, .70])   # sombra da pele mais quente e clara, para o rosto ler
CRIM = np.array([.70, .86, 1.0])

def recorte(a, m=14):
    ys = np.flatnonzero(a.any(1)); xs = np.flatnonzero(a.any(0))
    if not len(ys): return None
    H, W = a.shape; r = ESC
    f = lambda v: v // r * r
    y0, y1 = max(0, f(ys[0] - m)), min(H, f(ys[-1] + m) + r); x0, x1 = max(0, f(xs[0] - m)), min(W, f(xs[-1] + m) + r)
    return slice(y0, y1), slice(x0, x1)

def aplica(g, vis, traco=1.25, fino=False, capas=()):
    """passes -> RGBA pré-multiplicado em alta resolução (quadro inteiro) + recorte. fino: quarto tom e cor mais contida (heróis); capas: ids de pano com avesso escuro"""
    VIS = vis; MEIA = SOL + VIS; MEIA = MEIA / np.linalg.norm(MEIA)
    rc = recorte(g['a'])
    if rc is None: return None, None
    g = {k: v[rc] for k, v in g.items()}; a, z, n = g['a'], g['z'], g['n']; e = ESC / 4
    ndl = n @ SOL; som = np.where(ndl > .05, np.clip(g['luz'] / np.maximum(ndl, .05), 0, 1), 0)
    som = nd.gaussian_filter(som, 1.6 * e); br = g['dados'][..., 1]; rui = g['dados'][..., 2]; idm = np.rint(g['dados'][..., 0] * 64).astype(int); idm[~a] = -1
    # oclusão por profundidade em duas escalas
    zz = np.where(a, z, np.nan); am = a.astype(float); oc = 0
    for s_, k in ((5 * e, .050), (16 * e, .020)):
        w = nd.gaussian_filter(am, s_) + 1e-6; zb = nd.gaussian_filter(np.where(a, z, 0), s_) / w
        oc = oc + np.clip((np.where(a, z, 0) - zb) * k, 0, .5)
    oc = np.clip(oc, 0, .62)
    # luz -> 3 tons, com o limite deslocado pelo ruído (cara de pincel)
    L = np.minimum(ndl * .5 + .5, .40 + .62 * som) + .055 * rui - .42 * oc
    t1, t2 = ss(.50, .60, L), ss(.80, .88, L)
    S_ = np.where((idm == 1)[..., None], PELE, SOMBRA); tom = S_ + (MEIO - S_) * t1[..., None]; tom = tom + (LUZ - tom) * t2[..., None]
    tom = tom * (1 + .10 * np.clip(n[..., 2:3], -1, 1) - .05)
    if fino:
        tom = tom * (1 + .075 * ss(.92, .97, L)[..., None] - .10 * ss(.40, .30, L)[..., None]); g['cor'] = np.where((np.isin(idm, capas) & g['verso'])[..., None], g['cor'] * np.array([.60, .62, .70]), g['cor'])
    C = g['cor'] * tom; C = C * (1 - .30 * oc[..., None] * np.array([1, 1.05, .8]))
    lum = C.mean(-1, keepdims=True); C = lum + (C - lum) * ((1.02 if fino else 1.10) + .10 * (1 - t1[..., None]))
    # brilhos
    nh = np.clip(n @ MEIA, 0, 1); esp = np.clip(br, 0, 1)
    met = esp > .6
    sp = np.where(met, ss(.968, .985, nh + .008 * rui) * .9 + ss(.80, .86, nh + .02 * rui) * .22, ss(.93, .97, nh + .02 * rui) * esp * .75) * np.clip(som + .25, 0, 1)
    C = C + (np.array([1, .97, .90]) - C) * np.clip(sp, 0, 1)[..., None] * .8
    esc_m = np.where(met & (nh < .55), .72, 1.0); C = C * esc_m[..., None]
    # luz de recorte fria, do lado oposto ao sol
    nv = np.clip(n @ VIS, 0, 1); fr = ss(.50, .68, 1 - nv + .04 * rui) * ss(.12, .42, n @ RIM)
    C = C + (np.clip(g['cor'] * .95 + .26 * CRIM, 0, 1) - C) * (fr * .8 * (1 - .8 * oc))[..., None]
    C = np.where((br > 1.05)[..., None], np.clip(g['cor'] * 1.18, 0, 1), C)
    C = np.clip(C, 0, 1)
    # traços internos: salto de profundidade (mais grosso) e troca de material (fino)
    er = int(round(2 * e)); zi = np.where(a, z, 9e3)
    frente = nd.minimum_filter(zi, size=2 * er + 1); salto = ss(3.0, 7.5, np.where(a, z - frente, 0))
    mm = np.zeros(a.shape); r1 = max(1, int(round(e)))
    for dy, dx in ((0, r1), (r1, 0), (0, -r1), (-r1, 0)):
        o = np.roll(idm, (dy, dx), (0, 1)); zo = np.roll(zi, (dy, dx), (0, 1)); mm = np.maximum(mm, (o != idm) & (o >= 0) & (zo <= z + .6))
    # vinco: normal muda rápido e côncavo
    nb = np.stack([nd.gaussian_filter(np.where(a, n[..., i], 0), 2.2 * e) for i in range(3)], -1); vinco = ss(.10, .26, 1 - np.linalg.norm(nb, axis=-1) / np.maximum(nd.gaussian_filter(am, 2.2 * e), .2)) * ss(.02, .10, oc)
    lin = np.clip(np.maximum.reduce([salto * .86, mm * .50, vinco * .42]), 0, 1) * a; lin = nd.gaussian_filter(lin, .7 * e)
    tinta = lambda c: np.clip(c * np.array([.30, .22, .30]) + np.array([.045, .022, .055]), 0, 1)
    C = C + (tinta(C) - C) * lin[..., None]
    # contorno externo: cor puxada do pixel vizinho, nunca preto
    d, (iy, ix) = nd.distance_transform_edt(~a, return_indices=True); cv = nd.uniform_filter(C, size=(int(5 * e) | 1,) * 2 + (0,)) if False else C
    al = np.where(a, 1.0, ss(traco * ESC + .5, traco * ESC - .5, d)); O = tinta(cv[iy, ix]); C = np.where(a[..., None], C, O)
    return np.dstack([C * al[..., None], al]), rc

def reduz(P, rc, esc=ESC):
    """média por blocos -> quadro final RGBA (uint8, alfa direto)"""
    out = np.zeros((Q, Q, 4))
    if P is None: return out.astype(np.uint8)
    h, w = P.shape[:2]; B = P.reshape(h // esc, esc, w // esc, esc, 4).mean((1, 3))
    y, x = rc[0].start // esc, rc[1].start // esc; out[y:y + B.shape[0], x:x + B.shape[1]] = B
    al = out[..., 3:]; rgb = np.where(al > 0, out[..., :3] / np.maximum(al, 1e-6), 0)
    # nitidez leve, só dentro da figura
    bl = nd.gaussian_filter(out, (.8, .8, 0)); rb = np.where(bl[..., 3:] > .05, bl[..., :3] / np.maximum(bl[..., 3:], 1e-6), rgb); rgb = np.clip(rgb + .38 * (rgb - rb) * (al > .9), 0, 1)
    al = np.where(al < .03, 0, al); return np.rint(np.dstack([rgb, al]) * 255).astype(np.uint8)
