"""Motor do vestuário: poses e panos calculados uma vez por herói; cada peça de roupa vira uma folha com cor e profundidade por pixel.
O jogo junta as folhas pela profundidade (src/shared/wardrobe), então qualquer combinação de peças se encaixa."""
import ctypes, json, os, subprocess, sys, zlib
os.environ.setdefault('OMP_NUM_THREADS', '1'); os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
import numpy as np
from multiprocessing import get_context
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(AQUI)); sys.path.insert(0, AQUI); sys.dont_write_bytecode = True
CACHE = os.path.join(AQUI, '../.cache/roupa'); os.makedirs(CACHE, exist_ok=True)
from escultura import ruido
from esqueleto import IDX, Rz
from render3d import camera, Q, VQ, ANC, SOL
from clipes import clipes
import armas, modelos
DIRS = ['S', 'SE', 'E', 'NE', 'N']; HEROIS = ('hero-m', 'hero-f'); INTEIROS = ('dodge', 'death')
VOLUME = dict(cabeca=1.56, mecha=1.56, maoL=1.4, maoR=1.4, peL=1.22, peR=1.22)
PELE = ('pele', 'rosto', 'mao')      # materiais que usam a rampa de pele (todo nome que começa assim); 'olho' no nome: voto triplo e sem vinco
NP = 4
fork = get_context('fork')

def _lib():
    so = os.path.join(CACHE, 'desenha.so'); c = os.path.join(AQUI, 'desenha.c')
    if not os.path.exists(so) or os.path.getmtime(so) < os.path.getmtime(c):
        t = f'{so}.{os.getpid()}'; subprocess.run(['gcc', '-O3', '-march=native', '-ffast-math', '-shared', '-fPIC', '-o', t, c, '-lm'], check=True); os.replace(t, so)
    return ctypes.CDLL(so)
LIB = _lib()
class Cam(ctypes.Structure): _fields_ = [('esc', ctypes.c_float), ('cx', ctypes.c_float), ('cy', ctypes.c_float), ('seno', ctypes.c_float), ('cosseno', ctypes.c_float), ('sol', ctypes.c_float * 3), ('q', ctypes.c_int)]
CAM = camera('heroi'); K = CAM.escala * Q / VQ
_cam = Cam(K, ANC[0] * Q, ANC[1] * Q, CAM.seno, CAM.cosseno, (ctypes.c_float * 3)(*SOL), Q)
ptr = lambda a: a.ctypes.data_as(ctypes.c_void_p)

# ---------------------------------------------------------------- movimento
_modelo = {}
def modelo(id):
    """o herói de viajante, sem o aumento de cabeça, mãos e pés (o motor aplica em tudo)"""
    if id not in _modelo: _modelo[id] = modelos.constroi(id)
    return _modelo[id]
class _P: pass
def _sim(a):
    import gera
    id, arma, c, d = a; P = _P(); P.m = modelo(id); P.sk = P.m['sk']; P.cam = CAM; P.bicho = False
    if arma != 'espada' and c not in armas.PROPRIOS[arma]: P.m = dict(P.m, panos=[])      # nos clipes comuns a arma só troca o punho
    C = clipes(id)[c]; f0 = C.f; C.f = lambda t, d_: armas.empunha(arma, c, f0(t, d_)); fr = gera.simula(P, C, d)
    qs = [C.f(C.tempos[i], d) for i in range(len(fr))]; G = Rz(np.radians(CAM.giro[d])); q = []
    for RR, PP, X in fr: h = G @ PP[IDX['pelvis']]; q.append((h[0] * K + ANC[0] * Q, ANC[1] * Q - (h[1] * CAM.seno + h[2] * CAM.alto * CAM.cosseno) * K))
    return a, dict(RR=np.array([f[0] for f in fr], 'f4'), PP=np.array([f[1] for f in fr], 'f4'), X=[np.array([f[2][i] for f in fr], 'f4') for i in range(len(P.m['panos']))],
                   quadril=np.array(q), tensa=[float(k.get('tensa', 0)) for k in qs], flecha=[float(k.get('flecha', 0)) for k in qs])
def movimento(id):
    """{(arma, clipe, dir): RR, PP, X (um por pano de modelo(id)), quadril}. O corpo usa a arma dona do clipe."""
    import pickle; f = os.path.join(CACHE, f'{id}-mov.pkl')
    if os.path.exists(f): return pickle.load(open(f, 'rb'))
    modelo(id); T = [(id, a, c, d) for a, cs in armas.CLIPES.items() for c in cs for d in DIRS]
    with fork.Pool(NP) as p: M = {a[1:]: m for a, m in p.imap_unordered(_sim, T, 1)}      # uns minutos, uma vez só
    pickle.dump(M, open(f, 'wb')); return M
DONO = {c: a for a, cs in armas.PROPRIOS.items() for c in cs}
def quadros(id, arma=None):
    """ordem dos quadros na folha: (clipe, dir, índice)"""
    C = clipes(id); return [(c, d, i) for c in C if not arma or c in armas.CLIPES[arma] for d in DIRS for i in range(len(C[c].tempos))]

# ---------------------------------------------------------------- malha
class Malha:
    """peças e panos de uma folha. cores: uma lista de peças por raridade, todas com a mesma forma"""
    def __init__(s, id, versoes, sombra=None, ajusta=True, fundo=0):
        """fundo: empurra a folha para trás (o rosto perde o empate com o cabelo)"""
        from escultura import F
        m = modelo(id); s.id, s.sk, s.fundo = id, m['sk'], fundo; P0 = s.sk.P0; nomes = [p.nome for p in m['panos']]; s.versoes = versoes; pecas = versoes[0]
        V, T, mt, br, bw, s.pano, s.trechos = [], [], [], [], [], [], []; n = 0; mats = {}
        for p in (p for p in pecas if hasattr(p, 'ossos')):
            W = np.asarray(p.V, float)
            if ajusta:
                f = np.stack([np.full(len(W), VOLUME.get(b, 1.0)) for b in p.ossos[:2]], 1); f = (f * p.w).sum(1, keepdims=True); o = P0[IDX[p.ossos[0]]]; W = o + (W - o) * f
            V.append(W); T.append(p.T + n); s.trechos.append((IDX[p.ossos[0]], IDX[p.ossos[1]], n, n + len(W))); n += len(W); bw.append(p.w)
            mt.append(np.full(len(W), mats.setdefault(p.mat, len(mats) + 1))); br.append(np.broadcast_to(p.brilho, len(W)))
        s.nr = n
        for p in (p for p in pecas if not hasattr(p, 'ossos')):      # pano: `some` esconde triângulos, `molde` diz de qual simulação ele usa o movimento
            t = p.T if getattr(p, 'some', None) is None else p.T[~p.some[p.T].any(1)]
            s.pano.append((p, nomes.index(getattr(p, 'molde', p.nome)))); T.append(t + n); n += len(p.Vrest); mt.append(np.full(len(p.Vrest), mats.setdefault(p.mat, len(mats) + 1))); br.append(np.full(len(p.Vrest), p.brilho))
        assert len(mats) < 64; s.mats = mats; ca = lambda l, t: np.ascontiguousarray(np.concatenate(l), t)
        s.V = np.concatenate(V) if V else np.zeros((0, 3)); s.T = ca(T, 'i4'); s.bw = np.concatenate(bw) if bw else np.zeros((0, 2)); s.mat = ca(mt, 'u1'); s.br = ca(br, 'f4')
        rig = lambda l: [p for p in l if hasattr(p, 'ossos')] + [p for p in l if not hasattr(p, 'ossos')]
        s.cor = np.ascontiguousarray(np.stack([np.concatenate([p.cor for p in rig(v)]) for v in versoes]), 'f4'); assert s.cor.shape[1] == n, 'as raridades de uma folha têm de ter a mesma forma'
        s.tipo = np.zeros(66, 'u1')
        for m_, i in mats.items(): s.tipo[i] = (m_.startswith(PELE)) | (2 if 'olho' in m_ else 0)
        s.sombra = sombra; s.pecas = [p for p in pecas if hasattr(p, 'ossos')]
    def posa(s, mov, i):
        RR, PP, P0 = mov['RR'][i], mov['PP'][i], s.sk.P0
        # por par de ossos: uma mistura de matrizes por trecho contínuo
        out = np.empty((s.nr, 3))
        for a, b, i0, i1 in s.trechos:
            V, w = s.V[i0:i1], s.bw[i0:i1]; A = (V - P0[a]) @ RR[a].T + PP[a]; out[i0:i1] = A if a == b else w[:, :1] * A + w[:, 1:] * ((V - P0[b]) @ RR[b].T + PP[b])
        return np.concatenate([out if s.nr else np.zeros((0, 3))] + [p.malha(mov['X'][j][i].astype(float)) for p, j in s.pano]) if s.pano else out
    def quadro(s, mov, i, d, arma=None):
        G = Rz(np.radians(CAM.giro[d])).T * np.array([1, 1, CAM.alto]); V = s.posa(mov, i)
        if arma == 'arco': V = armas.puxa(s, V, mov['RR'][i].astype(float), mov['PP'][i].astype(float), s.sk.P0, s.sk, mov['tensa'][i], mov['flecha'][i])
        V = V @ G
        if arma == 'arco' and d in ('N', 'NE') and not mov['tensa'][i]: V = V + np.array([0, CAM.cosseno, -CAM.seno]) * 24      # de costas, o arco em descanso fica atrás do corpo, sem furar a capa: anda só na linha do olhar
        V = np.ascontiguousarray(V, 'f4'); nr = len(s.cor); O = np.zeros((nr, Q, Q, 3), 'f4'); Z = np.zeros((Q, Q), 'f4'); M = np.zeros((Q, Q), 'i4'); Vc, Tc = np.zeros((1, 3), 'f4'), np.zeros((0, 3), 'i4')
        if s.sombra: Vc = np.ascontiguousarray(s.sombra.posa(mov, i) @ G, 'f4'); Tc = s.sombra.T
        LIB.quadro(ctypes.byref(_cam), len(V), ptr(V), len(s.T), ptr(s.T), nr, ptr(s.cor), ptr(s.mat), ptr(s.br), ptr(s.tipo), len(Tc), ptr(Vc), ptr(Tc), ptr(O), ptr(Z), ptr(M))
        # sem vinco: traço do rosto e olhos
        return O, Z, (M == 65) | ((s.tipo[M] & 2) > 0)

# ---------------------------------------------------------------- folha
_g = {}
def _lote(l):
    m, mov, arma = _g['m'], _g['mov'], _g['arma']; r = []
    for c, d, i in l:
        O, Z, liso = m.quadro(mov[(arma or DONO[c], c, d)], i, d, arma); a = Z < 1e4
        if not a.any(): r.append(None); continue
        ys, xs = np.flatnonzero(a.any(1)), np.flatnonzero(a.any(0)); s = np.s_[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1]
        r.append((xs[0], ys[0], (np.clip(O[(slice(None), *s)], 0, 1) * 255 + .5).astype('u1'), np.where(a[s], np.clip(np.rint((Z[s] - 434 + m.fundo) / 2), 1, 127) * 2, 0).astype('u1'), liso[s]))
    return r
def desenha(malha, lista=None, arma=None, mov=None):
    """desenha a lista de quadros em paralelo -> [(x, y, cor[raridade,h,w,3], z[h,w] (0 = vazio), liso[h,w]) ou None]"""
    lista = lista or quadros(malha.id, arma); _g.update(m=malha, mov=mov or movimento(malha.id), arma=arma); l = [lista[i:i + 12] for i in range(0, len(lista), 12)]
    if len(lista) < 24: return _lote(lista)
    with fork.Pool(NP) as p: return [f for r in p.map(_lote, l, 1) for f in r]

def paleta(fr, n):
    """uma paleta por raridade, com o mesmo índice: agrupa pelas cores de todas as raridades juntas -> (paletas[r,n,3] u8, índices por quadro a partir de 1)"""
    from scipy.cluster.vq import kmeans2
    from skimage.color import rgb2lab, lab2rgb
    px = np.concatenate([np.concatenate([f[2][:, f[3] > 0].transpose(1, 0, 2).reshape(-1, f[2].shape[0] * 3), f[4][f[3] > 0][:, None]], 1) for f in fr if f]); u, inv, c = np.unique(px, axis=0, return_inverse=True, return_counts=True); inv = inv.ravel()
    nr = (u.shape[1] - 1) // 3; lab = rgb2lab(u[:, :-1].reshape(len(u), nr, 3) / 255.).reshape(len(u), -1); lab = np.c_[lab, u[:, -1] * 60.]; rg = np.random.default_rng(3); pal, rot = [], np.zeros(len(u), int)
    am = lab[rg.choice(len(u), min(40000, len(u) * 3), p=c ** .6 / (c ** .6).sum())]; ce, _ = kmeans2(am, min(n, len(np.unique(am, axis=0))), iter=25, minit='++', seed=4)
    rot = np.concatenate([((b[:, None] - ce[None]) ** 2).sum(-1).argmin(1) for b in np.array_split(lab, len(lab) // 4000 + 1)]); us = np.unique(rot); rot = np.searchsorted(us, rot); ce = ce[us]
    pal = np.rint(np.clip(lab2rgb(ce[:, :-1].reshape(len(ce), nr, 3)), 0, 1) * 255).astype('u1').transpose(1, 0, 2); ix = (rot[inv] + 1).astype('u1'); out, k = [], 0
    for f in fr:
        if not f: out.append(None); continue
        m = f[3] > 0; I = np.zeros(m.shape, 'u1'); q = int(m.sum()); I[m] = ix[k:k + q]; k += q; out.append(I)
    return pal, (ce[:, -1] > 30).astype('u1'), out

def preve(v):
    """diferença para o previsto pelos vizinhos da esquerda, de cima e da diagonal (preditor MED); 0 no vazio"""
    v = v.astype(int); P = np.pad(v, ((1, 0), (1, 0))); e, c, x = P[1:, :-1], P[:-1, 1:], P[:-1, :-1]; mi, ma = np.minimum(e, c), np.maximum(e, c)
    p = np.where(x >= ma, mi, np.where(x <= mi, ma, e + c - x)); return (np.where(v > 0, v - np.where(mi > 0, p, ma), 0) % 256).astype('u1').tobytes()

def grava(destino, fr, ncor):
    """<destino>.ves: deflate de [versão u8 = 2, raridades u8, cores u8, 0 | quadros u16 | desenhos u16 | paletas r*n*3 | lisos n | quadro->desenho u16 | desenho: x y l a (u8) | índices | profundidades / 2, pelo erro de previsão (ver preve)]"""
    pal, liso, ix = paleta(fr, ncor); uni, ref, cab, pi, pz = {}, [], [], [], []
    for f, I in zip(fr, ix):
        k = b'' if f is None else bytes([f[0], f[1], *I.shape]) + I.tobytes() + f[3].tobytes()
        if k not in uni:
            uni[k] = len(uni)
            if f is None: cab.append((0, 0, 0, 0))
            else: z = f[3]; cab.append((f[0], f[1], I.shape[1], I.shape[0])); pi.append(I.tobytes()); pz.append(preve(z // 2))
        ref.append(uni[k])
    b = bytes([2, pal.shape[0], pal.shape[1], 0]) + np.array([len(fr), len(uni)], '<u2').tobytes() + pal.tobytes() + liso.tobytes() + np.array(ref, '<u2').tobytes() + np.array(cab, 'u1').tobytes() + b''.join(pi) + b''.join(pz)
    os.makedirs(os.path.dirname(destino), exist_ok=True); z = zlib.compress(b, 9); open(destino + '.ves', 'wb').write(z); return len(z)
