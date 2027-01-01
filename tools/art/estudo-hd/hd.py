"""Estudo HD: mesmas poses e panos do jogo, peças novas e um acabamento próprio (G-buffer em alta, luz por pixel, redução suave)."""
import os, sys, ctypes
os.environ['ESTILO'] = 'H'; os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
AQUI = os.path.dirname(os.path.abspath(__file__)); R = AQUI + '/tools/art'; sys.path.insert(0, R + '/roupa'); sys.path.insert(0, R); sys.path.insert(0, AQUI)
import numpy as np, scipy.ndimage as ndi
import motor, base, estilo
from motor import IDX, Rz, CAM, ANC
LIB = ctypes.CDLL(AQUI + '/ras.so'); ptr = lambda a: a.ctypes.data_as(ctypes.c_void_p)
K96 = CAM.escala * 96 / 256
SOL = np.array([-.50, -.52, .74]); SOL /= np.linalg.norm(SOL)
VER = np.array([0, -CAM.cosseno, CAM.seno])
def nzz(a): return a / (np.linalg.norm(a, axis=-1, keepdims=True) + 1e-9)
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def normais(V, T):
    a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]; n = np.cross(b - a, c - a); N = np.zeros_like(V)
    for k in range(3):
        for e in range(3): N[:, e] += np.bincount(T[:, k], n[:, e], len(V))
    return nzz(N)
def ras(W, H, S, T):
    S = np.ascontiguousarray(S, 'f4'); T = np.ascontiguousarray(T, 'i4'); I = np.full((H, W), -1, 'i4'); B = np.zeros((H, W, 2), 'f4'); Z = np.full((H, W), 1e6, 'f4')
    LIB.ras(W, H, ptr(S), len(T), ptr(T), ptr(I), ptr(B), ptr(Z)); return I, B, Z
# sombra, meio, luz por família de material (multiplicam a cor pintada)
RAMPA = {'pele': ((.74, .50, .50), (.95, .82, .78), (1.05, 1.03, .99)), 'pano': ((.40, .40, .60), (.78, .77, .87), (1.13, 1.09, .99)),
         'cabelo': ((.46, .36, .44), (.84, .78, .80), (1.16, 1.11, 1.0)), 'metal': ((.38, .41, .58), (.74, .77, .87), (1.14, 1.13, 1.08)), 'couro': ((.42, .36, .48), (.82, .77, .80), (1.16, 1.09, .98))}
FAM = list(RAMPA)
def familia(m, br):
    if m.startswith(('pele', 'rosto')) or m == 'mao_pele': return 0
    if m.startswith(('cabelo', 'mecha')): return 2
    if br > .5: return 3
    if br > .09: return 4
    return 1
class Modelo:
    def __init__(s, id, pecas):
        s.prep(id, motor.Malha(id, [pecas]))
    def prep(s, id, malha):
        s.m = M = malha; s.dono = None; s.mov = motor.movimento(id); s.id = id
        nome = {i: m for m, i in M.mats.items()}; s.fam = np.array([0] + [0] * len(nome)); 
        for i, m in nome.items(): s.fam[i] = familia(m, float(np.median(M.br[M.mat == i])))
        s.pele = [i for i, m in nome.items() if m == 'pele']
        # repouso na cabeça, sem o encolhimento, para desenhar o rosto por pixel; peça por peça, para as linhas
        s.rep = np.zeros((len(M.mat), 3), 'f4'); n = 0; s.gr = np.zeros(len(M.mat), 'i4'); k = .80 if id == 'hero-m' else .79; g = 0
        for p in M.pecas:
            if p.nome == 'rosto': s.rep[n:n + len(p.V)] = (p.V - (0, 1, 143)) / k + (0, 1, 143 - 161)
            q = getattr(p, 'grupo', None); s.gr[n:n + len(p.V)] = g + (q if q is not None else 0); g += 1 + (int(q.max()) if q is not None else 0); n += len(p.V)
        for p, _ in M.pano: s.gr[n:n + len(p.Vrest)] = g; g += 1; n += len(p.Vrest)
    def arma(s, a, nome, q):
        import arsenal; return arsenal.malha(s.id, a, nome)
def junta_malhas(ms): return ms
def quadro(partes, clipe, d, i, F=2, SS=5, dono=None, tilt=9, crop=True, info=False):
    """partes: [Modelo]; devolve RGBA do quadro 96*F"""
    import armas
    N = 96 * F * SS; k = K96 * F * SS; G = Rz(np.radians(CAM.giro[d])).T * np.array([1, 1, CAM.alto]); S_, T_, A = [], [], dict(n=[], cor=[], br=[], fam=[], gr=[], rep=[], pele=[]); base_ = gb = 0
    for P in partes:
        M = P.m; mv = P.mov[(P.dono or motor.DONO[clipe], clipe, d)]
        if tilt:      # queixo um pouco erguido: a câmera olha de cima e o rosto aparece
            mv = dict(mv, RR=mv['RR'].copy()); Rt = base_rot(-tilt)
            for b in ('cabeca', 'mecha', 'orelhaL', 'orelhaR'): mv['RR'][i][IDX[b]] = mv['RR'][i][IDX[b]] @ Rt
        V = M.posa(mv, i) @ G; T = M.T; n = normais(V, T); S_.append(V); T_.append(T + base_); base_ += len(V)
        A['n'].append(n); A['cor'].append(M.cor[0]); A['br'].append(M.br); A['fam'].append(P.fam[M.mat]); A['gr'].append(P.gr + gb); gb += P.gr.max() + 1; A['rep'].append(P.rep); A['pele'].append(np.isin(M.mat, P.pele))
    V = np.concatenate(S_); T = np.concatenate(T_); A = {q: np.concatenate(v) for q, v in A.items()}
    X = np.stack([V[:, 0] * k + ANC[0] * N, ANC[1] * N - (V[:, 1] * CAM.seno + V[:, 2] * CAM.cosseno) * k, V[:, 1] * CAM.cosseno - V[:, 2] * CAM.seno], 1)
    I, B, Z = ras(N, N, X, T); a = I >= 0; ys, xs = np.nonzero(a.any(1))[0], np.nonzero(a.any(0))[0]; m = SS * 4; y0, y1, x0, x1 = max(ys[0] - m, 0) // SS * SS, min(ys[-1] + m, N), max(xs[0] - m, 0) // SS * SS, min(xs[-1] + m, N)
    sl = np.s_[y0:y1, x0:x1]; I, B, Z, a = I[sl], B[sl], Z[sl], a[sl]; yy, xx = np.nonzero(a); t = T[I[a]]; u = B[a]; w = np.stack([1 - u.sum(1), u[:, 0], u[:, 1]], 1)
    itp = lambda q: np.einsum('ij,ijk->ik', w, q[t]) if q.ndim == 2 else (w * q[t]).sum(1)
    n = nzz(itp(A['n'])); vd = n @ VER; n = np.where(vd[:, None] < 0, -n, n); P3 = itp(V); cor = itp(A['cor']).astype(float); br = itp(A['br'].astype(float)); fam = A['fam'][t[:, 0]]; gr = A['gr'][t[:, 0]]; rep = itp(A['rep'].astype(float)); pele = A['pele'][t[:, 0]]
    im = lambda v, f=0.: _im(v, a, f)
    # sombra própria projetada
    e1 = nzz(np.cross(SOL, [0, 0, 1.])); e2 = np.cross(e1, SOL); ks = 3.2; ps = np.stack([V @ e1, V @ e2, -(V @ SOL)], 1); o = ps[:, :2].min(0) - 4; W_ = (np.ptp(ps[:, :2], axis=0) * ks + 8 * ks).astype(int) + 2
    _, _, Zs = ras(int(W_[0]), int(W_[1]), np.stack([(ps[:, 0] - o[0]) * ks, (ps[:, 1] - o[1]) * ks, ps[:, 2]], 1), T)
    q = P3 + n * 1.2; qx, qy, qz = (q @ e1 - o[0]) * ks, (q @ e2 - o[1]) * ks, -(q @ SOL); luz = np.zeros(len(q)); nd = 0
    for dx, dy in ((0, 0), (2, 0), (-2, 0), (0, 2), (0, -2), (3, 3), (-3, 3), (3, -3), (-3, -3), (5, 0), (-5, 0), (0, 5), (0, -5)):
        ix, iy = np.clip((qx + dx).astype(int), 0, W_[0] - 1), np.clip((qy + dy).astype(int), 0, W_[1] - 1); luz += Zs[iy, ix] > qz - 1.3; nd += 1
    luz /= nd
    # oclusão: quanto a vizinhança está na frente, em três tamanhos
    Zf = np.where(a, Z, np.nan); fundo = np.where(a, Z, Z[a].max() + 30); oc = np.zeros(len(q))
    for r, lim, pe in ((SS * F * .9, 7, .5), (SS * F * 2.0, 14, .7), (SS * F * 4.0, 26, .45)):
        b = ndi.gaussian_filter(np.where(a, Z, 0).astype('f4'), r); c = ndi.gaussian_filter(a.astype('f4'), r); oc += pe * np.clip((Z[a] - (b / np.maximum(c, 1e-3))[a]) / lim, 0, 1)
    oc = np.clip(oc, 0, 1) * np.where(fam == 2, .25, 1); luz = np.where(fam == 2, .35 + .65 * luz, luz)
    # luz
    ndl = n @ SOL; l = np.clip((ndl + .25) / 1.25, 0, 1) * (.30 + .70 * luz); l = l * (1 - .55 * oc) + .10 * np.clip(n[:, 2], 0, 1)
    R = np.array([RAMPA[f] for f in FAM])[fam]; x = np.clip(l, 0, 1)
    # tons macios, mas com degraus que lembram a arte do mapa
    def deg(x, c, s=.055): return ss(c - s, c + s, x)
    tom = .55 * x / .9 + .45 * (deg(x, .22) * .27 + deg(x, .38) * .27 + deg(x, .56) * .26 + deg(x, .76) * .20); tom = np.clip(tom, 0, 1)
    meio = .5; f1 = np.clip(tom / meio, 0, 1)[:, None]; f2 = np.clip((tom - meio) / (1 - meio), 0, 1)[:, None]; mult = np.where(tom[:, None] < meio, R[:, 0] * (1 - f1) + R[:, 1] * f1, R[:, 1] * (1 - f2) + R[:, 2] * f2)
    if pele.any(): 
        from cara import pinta_rosto; cor[pele], liso = pinta_rosto(rep[pele], partes[0].id, n[pele]); e = np.zeros(len(cor)); e[pele] = liso; mult = mult * (1 - e[:, None]) + (mult * .35 + .65) * e[:, None]
    C = cor * mult * (1 - .26 * oc[:, None])
    h = nzz(SOL + VER); nh = np.clip(n @ h, 0, 1); esp = np.where(fam == 3, .75 * ss(.90, .985, nh) + .25 * ss(.70, .9, nh), np.where(fam == 4, .16 * ss(.86, .98, nh), np.where(fam == 2, .0, 0))) * (.25 + .75 * luz); C = C + esp[:, None] * np.array([1., .97, .88]) * (.35 + .65 * np.clip(cor.mean(1), 0, 1))[:, None]
    # luz de recorte fria, vinda de trás à direita
    rec = nzz(np.array([.75, .55, .35])); fr = (1 - np.clip(n @ VER, 0, 1)) ** 2.2 * np.clip(n @ rec + .15, 0, 1); C = C + (fr * np.where(fam == 0, .22, .42))[:, None] * np.array([.55, .78, 1.0]) * (.35 + .65 * cor)
    img = np.zeros((*a.shape, 3)); img[a] = np.clip(C, 0, 1.0); g2 = np.full(a.shape, -1); g2[a] = gr; feat = np.zeros(a.shape, bool); 
    # linhas internas: onde uma peça passa na frente de outra
    r = max(1, int(round(SS * F * .28))); zm = ndi.minimum_filter(np.where(a, Z, 1e6).astype('f4'), size=2 * r + 1); dz = np.where(a, Z - zm, 0); lin = ss(3.0, 8.0, dz); gmn = ndi.maximum_filter(g2, size=2 * r + 1) != g2
    fm = np.zeros(a.shape, int); fm[a] = fam; lin = np.where(fm == 2, .8 * ss(.8, 2.6, dz), lin); lin = np.where(a & gmn & (dz > .6), np.maximum(lin, .45 * ss(.6, 2.5, dz)), lin); lin = ndi.gaussian_filter(lin.astype('f4'), SS * .22) * a
    esc = img * np.array([.42, .36, .46]) + np.array([.05, .03, .07]); img = img * (1 - lin[..., None] * .85) + esc * lin[..., None] * .85
    # contorno de fora: fino e da cor da peça
    dist, ij = ndi.distance_transform_edt(~a, return_indices=True); esp_ = SS * F * .42; fora = ss(esp_ + .8, esp_ - .8, dist) * ~a; viz = img[tuple(ij)]; viz = ndi.gaussian_filter(viz, (SS * .6, SS * .6, 0)); tinta = viz * np.array([.34, .29, .38]) + np.array([.06, .04, .09])
    al = np.where(a, 1, fora); img = np.where(a[..., None], img, tinta) * al[..., None]
    # redução com filtro suave e um nada de nitidez
    H_, W2 = a.shape[0] // SS, a.shape[1] // SS; pm = np.concatenate([img, al[..., None]], 2)[:H_ * SS, :W2 * SS].reshape(H_, SS, W2, SS, 4).mean((1, 3)); al2 = pm[..., 3:]; c2 = pm[..., :3] / np.maximum(al2, 1e-4)
    bl = ndi.gaussian_filter(pm, (.8, .8, 0)); bl = bl[..., :3] / np.maximum(bl[..., 3:], 1e-4); c2 = np.clip(c2 + .35 * (c2 - bl), 0, 1)
    al2 = np.clip((al2 - .12) / .76, 0, 1); out = np.zeros((96 * F, 96 * F, 4), 'u1'); out[y0 // SS:y0 // SS + H_, x0 // SS:x0 // SS + W2] = np.concatenate([c2, al2], 2) * 255 + .5
    return out
def _im(v, a, f): o = np.full((*a.shape, *v.shape[1:]), f); o[a] = v; return o
def base_rot(g): 
    from esqueleto import Rx; return Rx(np.radians(g))
