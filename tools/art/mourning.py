"""Mourning: aranha, sapo, afogados, ossadas, bruxas, Morvana e os moradores do cais."""
import numpy as np
from escultura import *
from esqueleto import OSSOS, Rx, Ry, Rz, nz, D2R, anima
from render3d import camera
import heroi as base
H = hexc

# ------------------------------------------------------------------ aranha
PERNA8 = ['bracoL', 'antebL', 'maoL', 'mecha', 'bracoR', 'antebR', 'maoR', 'cabeca', 'coxaL', 'canelaL', 'peL', 'orelhaL', 'coxaR', 'canelaR', 'peR', 'orelhaR']
def _perna(i, sg):
    """raiz, joelho e pé da perna i (0 = da frente) do lado sg"""
    a = np.radians((24, 62, 108, 146)[i]); d = np.array([sg * np.sin(a), -np.cos(a), 0]); c = np.array([0, -12, 0]); r = (66, 60, 60, 70)[i]
    return c + d * 13 + (0, 0, 27), c + d * (r * .50) + (0, 0, 53), c + d * r + (0, 0, 2)
class Aracnideo:
    """abdome = pelvis, cefalotórax = peito, e cada perna em dois gomos com os outros dezesseis ossos"""
    def __init__(s):
        s.bola = s.torn = s.mao = 0; s.pernas = []; r = {'pelvis': (0, 6, 30), 'peito': (0, -12, 28)}
        for k in range(8):
            i, sg = k % 4, 1 if k < 4 else -1; o, m, f = _perna(i, sg); b1, b2 = PERNA8[2 * k:2 * k + 2]; r[b1], r[b2] = o, m; s.pernas.append((b1, b2, o, m, f))
        s.rest = {k: np.array(x, float) for k, x in r.items()}; s.P0 = np.array([s.rest[b] for b in OSSOS])
    def pose(s, q):
        g = lambda k, n=3: np.asarray(q.get(k, np.zeros(n)), float); R, P = {}, {}; r = s.rest
        a = g('rpel') * D2R; Rp = Rz(a[0]) @ Rx(a[1]) @ Ry(a[2]); R['peito'] = Rp; P['peito'] = r['peito'] + g('pel')
        b = g('abd') * D2R; R['pelvis'] = Rp @ Rz(b[0]) @ Rx(b[1]); P['pelvis'] = P['peito'] + Rp @ (r['pelvis'] - r['peito'])
        livre = float(q.get('livre', 0)); pes = np.asarray(q.get('pes', np.zeros(24)), float).reshape(8, 3)
        for k, (b1, b2, o0, m0, f0) in enumerate(s.pernas):
            o = P['peito'] + Rp @ (o0 - r['peito']); solo = f0 + pes[k]; corpo = P['peito'] + Rp @ (f0 + pes[k] - r['peito']); alvo = solo * (1 - livre) + corpo * livre
            l1, l2 = np.linalg.norm(m0 - o0), np.linalg.norm(f0 - m0); d = alvo - o; D = np.clip(np.linalg.norm(d), abs(l1 - l2) + 1, (l1 + l2) * .995); u = nz(d)
            cs = np.clip((l1 * l1 + D * D - l2 * l2) / (2 * l1 * D), -1, 1); pv = Rp @ np.array([0, 0, 1.]); pv = nz(pv - u * (pv @ u)); m = o + u * l1 * cs + pv * l1 * np.sqrt(1 - cs * cs); f = o + u * D
            R[b1], P[b1] = s._gira(m0 - o0, m - o, Rp), o; R[b2], P[b2] = s._gira(f0 - m0, f - m, Rp), m
        return R, P
    def _gira(s, u, w, b0):
        u = b0 @ nz(u); w = nz(w); c = float(u @ w); x = np.cross(u, w); K = np.array([[0, -x[2], x[1]], [x[2], 0, -x[0]], [-x[1], x[0], 0]]); return (np.eye(3) + K + K @ K / max(1 + c, 1e-3)) @ b0
    def arr(s, RP): return np.array([RP[0][b] for b in OSSOS]), np.array([RP[1][b] for b in OSSOS])

def aranha():
    sk = Aracnideo(); pc = []; cor = H('#5c4a63')
    ab = esculpe('abdome', lambda p: sune(5, elip(p, (0, 30, 35), (22, 27, 21)), cone(p, (0, 54, 32), (0, 60, 28), 6, 2.5), elip(p, (0, 6, 29), (8, 9, 8))) + .7 * ruido(p, 4), (-27, -6, 8), (27, 66, 62), .9, cor, 'pelvis', .08, 'abdome')
    def pin(V, c):
        x, y, z = V.T; n = ruido(V, 4); c = c * (1 + .14 * n)[:, None]; c = mix(c, H('#332838'), .8 * ss(34, 20, z)); ax = np.abs(x)
        lin = np.minimum.reduce([np.hypot(ax - 2 - 7 * np.abs(np.sin((y - 14) * .16)), 0 * y) + 0, 9 + 0 * y]); c = mix(c, H('#d9d06a'), .95 * ss(2.6, 1.5, lin) * ss(44, 49, z) * (y > 10) * (y < 50))
        return mix(c, H('#8fae4a'), .75 * ss(.35, .6, ruido(V, 7, 4)) * ss(28, 38, z))
    pc.append(ab.pinta(pin))
    ce = esculpe('torax', lambda p: sune(4, elip(p, (0, -13, 28), (14.5, 15.5, 10.5)), elip(p, (0, -26, 27), (10.5, 9, 9))) + .5 * ruido(p, 3), (-20, -42, 12), (20, 8, 44), .7, H('#493a50'), 'peito', .08, 'torax'); ce.grad(18, 38, .7, 1.25); pc.append(ce)
    pl = esculpe('pelos', lambda p: une(*[mecha(p, (x, y, z), (x * 1.2, y + 3, z + 7), (x * 1.3, y + 8, z + 10), 2.0, .3) for x, y, z in ((0, -18, 36), (7, -13, 35), (-7, -13, 35), (0, 20, 54), (10, 26, 52), (-10, 26, 52), (0, 34, 54), (12, 38, 46), (-12, 38, 46))]), (-22, -24, 30), (22, 56, 70), .7, H('#8d7a92'), 'pelvis', .1, 'pelos')
    pl.prende('pelvis', 'peito', (pl.V[:, 1] < 0).astype(float)); pc.append(pl)
    for g in (1, -1):
        pc.append(esculpe('presa', lambda p: une(cone(p, (g * 4.6, -32, 26), (g * 5.4, -37, 21), 4.2, 3.2), mecha(p, (g * 5.4, -37, 20), (g * 6, -41, 14), (g * 2.8, -39, 8), 2.3, .4)), (g * 5 - 10, -48, 4), (g * 5 + 10, -24, 34), .55, H('#2f2433'), 'peito', .3, 'presa').pinta(lambda V, c: mix(c, H('#b6e05a'), ss(17, 11, V[:, 2]))))
        for x, y, z, r in ((3.4, -34.0, 32.0, 2.5), (8.2, -31, 32.5, 2.1), (6.0, -31, 36.2, 1.7)):
            pc.append(esculpe('olho', lambda p: esfera(p, (g * x, y, z), r), (g * x - 5, y - 5, z - 5), (g * x + 5, y + 5, z + 5), .45, H('#ff5a3c'), 'peito', 1.4, 'olho'))
    for k, (b1, b2, o, m, f) in enumerate(sk.pernas):
        a, b = min(range(2), key=lambda i: 0), 0
        lo, hi = np.minimum(np.minimum(o, m), f) - 7, np.maximum(np.maximum(o, m), f) + 7
        q = esculpe('perna%d' % k, lambda p: sune(1.5, cone(p, o, m, 4.4, 3.5), cone(p, m, m + (f - m) * .45, 3.9, 3.1), cone(p, m + (f - m) * .45, f, 3.1, 1.3)), lo, hi, .75, H('#54435b'), b1, .1, 'perna8')
        eixo = nz(f - o); w = ss(-2.5, 2.5, (q.V - m) @ eixo); t = np.where(w > .5, 1 + np.clip((q.V - m) @ nz(f - m) / np.linalg.norm(f - m), 0, 1), np.clip((q.V - o) @ nz(m - o) / np.linalg.norm(m - o), 0, 1))
        q.pinta(lambda V, c: mix(mix(c, H('#c7b86a'), .9 * (ss(.10, .06, np.abs(t - .93)) + ss(.09, .05, np.abs(t - 1.42)))), H('#2b2130'), ss(1.7, 1.95, t))); q.prende(b1, b2, w); pc.append(q)
    return dict(id='aranha', sk=sk, pecas=pc, panos=[], arma=None, cols=[])

def _pes(**k):
    """pes(frente=(x,y,z), ...): x para fora. Pernas 0..3 da frente para trás, dos dois lados"""
    m = np.zeros((8, 3))
    for n, (x, y, z) in k.items():
        for i in dict(p0=(0,), p1=(1,), p2=(2,), p3=(3,), todas=range(4))[n]: m[i] += (x, y, z); m[i + 4] += (-x, y, z)
    return m.ravel()
def clipes_aranha():
    from clipes import laco, solto, chao
    from bichos import _golpe
    cam = camera('aranha'); C = {}; G = dict(pel=(0, 0, 0), rpel=(0, 0, 0), abd=(0, 0), livre=0, pes=_pes())
    def idle(t, d):
        w = 2 * np.pi * t / 1400; m = _pes().reshape(8, 3); m[0, 2] = 5 * max(0, np.sin(w)) ** 2; m[4, 2] = 5 * max(0, np.sin(w + np.pi)) ** 2; return dict(G, pel=(0, 0, 1.4 * np.sin(2 * w)), rpel=(2 * np.sin(w), 0, 0), abd=(3 * np.sin(w - .5), 3 * np.sin(2 * w - .8)), pes=m.ravel())
    C['idle'] = laco(idle, 1400, 10)
    def anda(T, S, duty, sobe, bal):
        def f(t, d):
            ph = t / T % 1; w = 2 * np.pi * ph; L = min(S / cam.escala * chao(cam, d), 46 / duty); m = np.zeros((8, 3))
            for k in range(8):
                p = (ph + .5 * ((k % 4 + k // 4) % 2) + .07 * (k % 4)) % 1; A = L * duty / 2
                if p < duty: m[k, 1] = -A + 2 * A * p / duty
                else: u = (p - duty) / (1 - duty); e = u * u * (3 - 2 * u); m[k, 1:] = A - 2 * A * e, sobe * np.sin(np.pi * u)
            return dict(G, pel=(1.2 * np.sin(w), 0, bal * np.cos(2 * w)), rpel=(3 * np.sin(w), 0, 2 * np.cos(w)), abd=(-5 * np.sin(w), 3 * np.cos(2 * w)), pes=m.ravel())
        return f
    C['walk'] = laco(anda(600, 40, .58, 10, 1), 600, 8, vel=70, passada=40); C['run'] = laco(anda(360, 66, .46, 14, 2), 360, 8, vel=230, passada=66); z = dict(G)
    C['attack1'] = _golpe([(0, z), (260, dict(pel=(0, 9, 5), rpel=(0, -20, 0), abd=(0, 12), pes=_pes(p0=(2, 8, 30), p1=(0, 2, 6)))), (380, dict(pel=(0, 11, 6), rpel=(0, -24, 0), pes=_pes(p0=(4, 10, 36), p1=(0, 2, 8)))), (440, dict(pel=(0, -15, -4), rpel=(0, 12, 0), abd=(0, -10), pes=_pes(p0=(-6, -12, 0), p1=(0, -8, 0)))), (520, dict(pel=(0, -16, -5), rpel=(0, 16, 0), pes=_pes(p0=(-8, -12, 0), p1=(0, -8, 0)))), (680, dict(pel=(0, -5, 0), rpel=(0, 2, 0))), (820, z)], G, [(390, 5), (110, 3), (320, 5)])
    C['attack2'] = _golpe([(0, z), (300, dict(pel=(0, 10, -14), rpel=(0, 6, 0), pes=_pes(todas=(4, 0, 0)))), (540, dict(pel=(0, 12, -17), rpel=(0, 9, 0), pes=_pes(todas=(5, 0, 0)))), (620, dict(pel=(0, -6, 26), rpel=(0, -14, 0), livre=1, pes=_pes(p0=(-4, -14, 4), p1=(0, -8, 0), p2=(0, 8, -6), p3=(-4, 14, -8)))), (740, dict(pel=(0, -10, 30), rpel=(0, 6, 0), livre=1, pes=_pes(p0=(-6, -14, 14), p1=(0, -6, 6), p2=(0, 6, 0), p3=(-6, 10, -4)))), (830, dict(pel=(0, -10, -12), rpel=(0, 8, 0), livre=0, pes=_pes(todas=(5, -4, 0)))), (1000, dict(pel=(0, -4, -6), rpel=(0, 2, 0))), (1200, z)], G, [(580, 7), (240, 4), (380, 5)])
    C['cast'] = _golpe([(0, z), (300, dict(pel=(0, 2, 10), rpel=(0, -26, 0), abd=(0, -30), pes=_pes(p0=(0, 6, 34), p1=(4, 0, 12)))), (500, dict(pel=(0, 3, 13), rpel=(0, -32, 0), abd=(0, -44), pes=_pes(p0=(2, 8, 42), p1=(4, 0, 16)))), (570, dict(pel=(0, -5, 4), rpel=(0, 6, 0), abd=(0, 24), pes=_pes(p0=(-4, -10, 6)))), (680, dict(pel=(0, -3, 0), rpel=(0, 4, 0), abd=(0, 10), pes=_pes())), (900, z)], G, [(520, 7), (90, 2), (300, 4)])
    C['hit'] = solto([(0, z), (55, dict(pel=(2, 9, -3), rpel=(9, -10, 8), abd=(-14, 14), pes=_pes(p0=(3, 4, 12)))), (150, dict(pel=(1, 7, -6), rpel=(4, 4, 3))), (300, z)], G, 300, 6)
    enc = _pes(p0=(-26, 22, 26), p1=(-34, 10, 28), p2=(-34, -10, 28), p3=(-24, -26, 26))
    C['death'] = solto([(0, z), (80, dict(pel=(0, 6, 8), rpel=(0, -16, 10), livre=0, pes=_pes(todas=(0, 0, 8)))), (260, dict(pel=(3, 4, 22), rpel=(6, 0, 95), livre=1, pes=enc * .35)), (400, dict(pel=(5, 3, -4), rpel=(8, 0, 176), livre=1, pes=enc * .7)), (470, dict(pel=(5, 3, 0), rpel=(8, 0, 184), pes=enc * .75)), (580, dict(pel=(5, 3, -5), rpel=(8, 0, 180), abd=(0, 0), livre=1, pes=enc * .95)), (800, dict(pel=(5, 3, -5), rpel=(8, 0, 180), livre=1, pes=enc * 1.05))], G, 800, 10)
    return C

# ------------------------------------------------------------------ sapo
def _sapo_sk():
    from bichos import Quadrupede
    class Sapo(Quadrupede):
        """papo (mecha) infla e língua (orelhaL) estica: os dois ossos também mudam de tamanho"""
        def pose(s, q):
            R, P = super().pose(q); k = float(q.get('papo', 0)); l = float(q.get('lingua', 0)); R['mecha'] = R['cabeca'] @ np.diag([1 + .5 * k, 1 + .8 * k, 1 + .55 * k]); P['mecha'] = P['cabeca'] + R['cabeca'] @ (s.rest['mecha'] - s.rest['cabeca'])
            R['orelhaL'] = R['cabeca'] @ np.diag([1, max(l, .02), 1]); P['orelhaL'] = P['cabeca'] + R['cabeca'] @ (s.rest['orelhaL'] - s.rest['cabeca']); return R, P
    r = dict(pelvis=(0, 14, 22), peito=(0, -6, 28), cabeca=(0, -16, 32), mecha=(0, -26, 18), orelhaL=(0, -30, 25), bracoL=(17, -14, 22), antebL=(29, -10, 17), maoL=(27, -24, 3), coxaL=(16, 20, 20), canelaL=(36, 2, 17), peL=(33, 22, 4))
    sk = Sapo(rest=r); sk.rest['orelhaR'] = np.array([0, -30, 25.]); sk.P0 = np.array([sk.rest[b] for b in OSSOS]); return sk
def sapo():
    from bichos import troca
    sk = _sapo_sk(); r = sk.rest; pc = []; cor = H('#7d8a3c')
    VER = [(12, 4, 44, 4.2), (-9, 10, 45, 5), (2, 20, 43, 4.4), (16, 18, 37, 4), (-18, 16, 36, 4.6), (-3, -4, 48, 3.4), (20, 6, 36, 3.6), (-20, 0, 38, 3.8), (8, 28, 36, 4), (-8, 30, 34, 3.6)]
    def corpo(p): return sune(3, sune(10, elip(p, (0, 10, 26), (27, 27, 19)), elip(p, (0, -8, 29), (24, 19, 18))), *[esfera(p, (x, y, z), k) for x, y, z, k in VER]) + .5 * ruido(p, 3)
    b = esculpe('corpo', lambda p: np.maximum(corpo(p), 4 - p[..., 2]), (-33, -32, 2), (33, 42, 56), .9, cor, 'pelvis', .1, 'couro_sapo')
    def pin(V, c):
        n = ruido(V, 5, 2); c = c * (1 + .12 * ruido(V, 3))[:, None]; c = mix(c, H('#4c5a2c'), .85 * ss(.15, .45, n) * ss(24, 34, V[:, 2])); c = mix(c, H('#d8cf9a'), ss(18, 11, V[:, 2])); d = np.min([np.linalg.norm(V - np.array(q[:3]), axis=1) - q[3] for q in VER], 0); return mix(c, H('#c65f8a'), .9 * ss(1.4, .4, d) * (V[:, 2] > 34))
    b.pinta(pin); b.prende('pelvis', 'peito', ss(10, -6, b.V[:, 1])); pc.append(b)
    def cab(p):
        d = sune(7, elip(p, (0, -26, 32), (23, 17, 12)), elip(p, (0, -20, 27), (22, 16, 11))); d = sune(3, d, esfera(p, (13, -27, 43), 7), esfera(p, (-13, -27, 43), 7)); return ssub(1, d, np.maximum(np.abs(p[..., 2] - 27 - .012 * p[..., 0] ** 2) - 1.0, 24 + p[..., 1]))
    h = esculpe('cabeca', cab, (-29, -48, 12), (29, 0, 54), .75, cor, 'cabeca', .1, 'couro_sapo')
    h.pinta(lambda V, c: mix(mix(mix(c, H('#4c5a2c'), .7 * ss(.15, .45, ruido(V, 5, 2)) * (V[:, 2] > 31)), H('#d8cf9a'), ss(26.5, 24.5, V[:, 2])), H('#3a1f26'), ss(1.7, 1.0, np.abs(V[:, 2] - 27 - .012 * V[:, 0] ** 2)) * (V[:, 1] < -26))); pc.append(h)
    for g in (1, -1):
        o = esculpe('olho', lambda p: elip(p, (g * 13.6, -31, 44.5), (5, 4.6, 5)), (g * 13.6 - 7, -39, 37), (g * 13.6 + 7, -23, 52), .5, H('#ffb52e'), 'cabeca', 1.3, 'olho'); o.pinta(lambda V, c: mix(c, v(.10, .05, .05), ss(1.6, 1.0, np.abs(V[:, 2] - 44.5)) * ss(3.8, 3.2, np.abs(V[:, 0] - g * 13.8)))); pc.append(o)
    pc.append(esculpe('papo', lambda p: elip(p, (0, -26, 18), (15, 12, 9)), (-19, -42, 7), (19, -10, 30), .7, H('#e2d79c'), 'mecha', .15, 'papo').grad(10, 26, .8, 1.1))
    pc.append(esculpe('lingua', lambda p: une(cone(p, (0, -30, 25), (0, -78, 25), 3.0, 3.0), esfera(p, (0, -80, 25), 5.5)), (-8, -90, 17), (8, -26, 33), .7, H('#e0607c'), 'orelhaL', .3, 'lingua'))
    for b1, b2, b3, g, dedos in (('bracoL', 'antebL', 'maoL', (8.5, 6, 4.4), 7), ('coxaL', 'canelaL', 'peL', (12, 8.5, 5), 12)):
        a, m, f = (np.array(r[k], float) for k in (b1, b2, b3)); lo, hi = np.minimum(np.minimum(a, m), f) - g[0] - 3, np.maximum(np.maximum(a, m), f) + g[0] + 3
        p_ = esculpe(b1, lambda p: np.maximum(sune(4, cone(p, a, m, g[0], g[1]), cone(p, m, f, g[1], g[2])), .5 - p[..., 2]), lo, hi, .8, cor, b1, .1, 'couro_sapo').grad(2, 34, .72, 1.08); p_.pinta(lambda V, c: mix(c, H('#4c5a2c'), .7 * ss(.6, .9, np.sin((V - a) @ nz(m - a) * .45 + 1)))); p_.prende(b1, b2, ss(-4, 4, (p_.V - m) @ nz(f - a))); pc += [p_, p_.espelha(b1[:-1] + 'R', troca)]
        q = esculpe(b3, lambda p: np.maximum(une(*[cone(p, (f[0], f[1], 3), (f[0] + dedos * np.sin(t), f[1] - dedos * np.cos(t), 2.4), 3.6, 2.6) for t in (-.6, .15, .9)]), .2 - p[..., 2]), f - (18, 20, 6), f + (18, 12, 8), .6, H('#a9a85a'), b3, .1, 'pata_sapo'); pc += [q, q.espelha(b3[:-1] + 'R', troca)]
    return dict(id='sapo', sk=sk, pecas=pc, panos=[], arma=None, cols=[])
def clipes_sapo():
    from clipes import laco, solto
    from bichos import _golpe
    C = {}; G = dict(pel=(0, 0, 0), rpel=(0, 0, 0), rche=(0, 0, 0), rcab=(0, 0, 0), papo=0, lingua=0, livre=0, fL=(0, 0, 0, 0), fR=(0, 0, 0, 0), tL=(0, 0, 0, 0), tR=(0, 0, 0, 0), estica=(0, 0, 0)); z = dict(G)
    def idle(t, d): w = 2 * np.pi * t / 1600; k = max(0, np.sin(w)); return dict(G, pel=(0, 0, .9 * np.sin(2 * w)), papo=.75 * k * k, rcab=(0, -3 * k, 0))
    C['idle'] = laco(idle, 1600, 10)
    def pulo(T, alto):
        ar = dict(livre=1, fL=(2, 6, 0, 0), fR=(-2, 6, 0, 0), tL=(-6, 20, -6, 40), tR=(6, 20, -6, 40)); ch = dict(livre=0, fL=(0, 0, 0, 0), fR=(0, 0, 0, 0), tL=(0, 0, 0, 0), tR=(0, 0, 0, 0))
        k = [(0, dict(ch, pel=(0, 4, -6), rpel=(0, 0, 0))), (T * .2, dict(ch, pel=(0, 2, -8), rpel=(0, -8, 0))), (T * .34, dict(ar, pel=(0, -2, alto * .6), rpel=(0, -20, 0))), (T * .54, dict(ar, pel=(0, 0, alto), rpel=(0, 0, 0))), (T * .72, dict(livre=1, fL=(0, -8, -2, 0), fR=(0, -8, -2, 0), tL=(-2, 6, 0, 20), tR=(2, 6, 0, 20), pel=(0, 0, alto * .4), rpel=(0, 14, 0))), (T * .84, dict(ch, pel=(0, 1, -7), rpel=(0, 5, 0))), (T, dict(ch, pel=(0, 4, -6), rpel=(0, 0, 0)))]
        f = anima(k, G); return lambda t, d: f(t % T)
    C['walk'] = laco(pulo(720, 14), 720, 9, vel=60, passada=46); C['run'] = laco(pulo(520, 24), 520, 9, vel=140, passada=74)
    C['attack1'] = _golpe([(0, z), (260, dict(pel=(0, 6, -4), rpel=(0, -10, 0), rcab=(0, -10, 0), papo=.5)), (410, dict(pel=(0, 8, -5), rpel=(0, -13, 0), papo=.7, lingua=0)), (455, dict(pel=(0, -4, 0), rpel=(0, 4, 0), rcab=(0, 5, 0), papo=.1, lingua=.9)), (520, dict(lingua=1.15)), (610, dict(lingua=.35)), (680, dict(lingua=0, pel=(0, 0, -2))), (840, z)], G, [(420, 5), (120, 3), (300, 5)])
    C['cast'] = _golpe([(0, z), (300, dict(pel=(0, 4, 3), rpel=(0, -16, 0), rcab=(0, -12, 0), papo=1.0)), (520, dict(pel=(0, 6, 4), rpel=(0, -20, 0), papo=1.5)), (590, dict(pel=(0, -5, -2), rpel=(0, 8, 0), rcab=(0, 8, 0), papo=0)), (700, dict(pel=(0, -3, -3), rpel=(0, 5, 0), papo=0)), (900, z)], G, [(540, 7), (90, 2), (270, 4)])
    C['attack2'] = _golpe([(0, z), (320, dict(pel=(0, 6, -9), rpel=(0, -4, 0), papo=.4)), (560, dict(pel=(0, 7, -11), rpel=(0, -10, 0))), (640, dict(livre=1, pel=(0, -4, 30), rpel=(0, -26, 0), tL=(-6, 24, -8, 50), tR=(6, 24, -8, 50))), (760, dict(livre=1, pel=(0, -4, 34), rpel=(0, 6, 0), tL=(-4, 14, -4, 30), tR=(4, 14, -4, 30))), (840, dict(livre=0, pel=(0, -4, -11), rpel=(0, 6, 0), tL=(0, 0, 0, 0), tR=(0, 0, 0, 0))), (1000, dict(pel=(0, 0, -5), rpel=(0, 0, 0), papo=.6)), (1200, z)], G, [(590, 7), (240, 4), (370, 5)])
    C['hit'] = solto([(0, z), (55, dict(pel=(2, 7, -4), rpel=(8, -10, 8), rcab=(-10, -14, 0), papo=.6)), (150, dict(pel=(1, 6, -5), rpel=(3, 4, 0))), (300, z)], G, 300, 6)
    C['death'] = solto([(0, z), (80, dict(pel=(0, 6, 4), rpel=(0, -18, 8), papo=1.2)), (260, dict(pel=(4, 4, 20), rpel=(6, 0, 100), livre=1, papo=.4)), (400, dict(pel=(6, 3, 6), rpel=(8, 0, 172), livre=1, fL=(8, 4, 8, 0), fR=(-8, 4, 8, 0), tL=(6, 16, 6, 40), tR=(-6, 16, 6, 40))), (480, dict(pel=(6, 3, 11), rpel=(8, 0, 184))), (580, dict(pel=(6, 3, 6), rpel=(8, 0, 180), livre=1, papo=0)), (800, dict(pel=(6, 3, 6), rpel=(8, 0, 180), rcab=(0, -10, 0)))], G, 800, 10)
    return C

# ------------------------------------------------------------------ gente
COMUM = dict(base.ROUPA)
CORES = {
    'afogado': dict(COMUM, pele='#b9d4b4', rubor='#8fb0a0', cabelo='#33483c', cabelo2='#5a7a58', olho='#e9ffd0', testeira='#4a5a48', tunica='#6f8290', tunica2='#4a5a68', barra='#a39a78', camisa='#a9b8ae', couro='#4a4236', couro2='#2f2b26', couro3='#665c46', calca='#5a5a5c', bota='#54483c', bota2='#6b5c4a', faixa_b='#66705f', capa='#3f5148', capa2='#2a3833', luva='#b9d4b4', ouro='#8a8a5c', saco='#4d5a44', saia=38),
    'ossada': dict(COMUM, pele='#d9d2b4', rubor='#d9d2b4', cabelo='#2a2a26', cabelo2='#44443a', olho='#9fff6a', testeira='#4a3a34', tunica='#5a4650', tunica2='#3a2c36', barra='#84705a', camisa='#40363a', couro='#4a4236', couro2='#2f2b26', couro3='#665c46', calca='#3b3438', bota='#4a4036', bota2='#5d5142', faixa_b='#66605c', capa='#5a4650', capa2='#3a2c36', luva='#d9d2b4', ouro='#8f8a6a', saia=40),
    'bruxa': dict(COMUM, fem=True, pele='#b9c49a', rubor='#93a070', cabelo='#8d94a0', cabelo2='#c4c9d0', olho='#c24ad0', testeira='#3d2f52', tunica='#4a3a66', tunica2='#2f2444', barra='#9a86b8', camisa='#5f4c80', couro='#54443c', couro2='#33292a', couro3='#75604e', calca='#33293f', bota='#33292c', bota2='#4a3c3c', faixa_b='#5c4d6c', capa='#3d2f52', capa2='#271d38', luva='#b9c49a', ouro='#b8a45a', saia=74, roda=17),
    'morvana': dict(COMUM, fem=True, pele='#c9d2cc', rubor='#9fb0ac', cabelo='#e3e6e2', cabelo2='#ffffff', olho='#7affc8', testeira='#1f3a3c', tunica='#1f4a4c', tunica2='#143236', barra='#a8c8a0', camisa='#2f6664', couro='#2a3436', couro2='#1b2426', couro3='#4b5c58', calca='#1f2c30', bota='#1f2c30', bota2='#2f3f42', faixa_b='#3f5a58', capa='#17363a', capa2='#0f2428', luva='#c9d2cc', ouro='#d2c07a', saia=80, roda=22),
    'npc-nessa': dict(COMUM, fem=True, pele='#a9714e', rubor='#96553f', cabelo='#2a2024', cabelo2='#54404a', olho='#3a2a1c', testeira='#c98a3a', tunica='#3f6a78', tunica2='#2a4a56', barra='#d9c08a', camisa='#d6cbaa', capa='#c98a3a', capa2='#8f5e26', calca='#4a4440', bota='#4a3a30', bota2='#66503c'),
    'npc-osmar': dict(COMUM, pele='#d6b090', rubor='#c08270', cabelo='#d9d6cc', cabelo2='#ffffff', olho='#4a5a6a', testeira='#6a5230', tunica='#7a5a44', tunica2='#54392c', barra='#a8885a', camisa='#c9b894', capa='#7a5a44', capa2='#54392c', calca='#4a3c34', saia=66, roda=13),
    'npc-dalva': dict(COMUM, fem=True, pele='#e0ab84', rubor='#cf7a5e', cabelo='#a8442a', cabelo2='#df7a44', olho='#3f6a5a', testeira='#54606a', tunica='#66605a', tunica2='#46413e', barra='#a89a82', camisa='#c9bda4', capa='#54606a', capa2='#39424a', calca='#4a4440'),
}
_CORPO = 'rosto,testeira,cabelo,tunica,fivela,fivela2,cinto2,ponta,saquinho,calcaL,calcaR,botaL,botaR,canoL,canoR,mangaL,mangaR,ombroL,ombroR,bracelL,bracelR,maoR,maoL,gola,capuz,broche,capa,manto,bolsa,alca,pergaminho,correia1,correia2,peitoral'
TIRA = {
    'afogado': 'cabelo,testeira,broche,capa,manto,capuz,bolsa,alca,pergaminho,correia1,correia2,fivela2,peitoral,saquinho,cinto2,ponta', 'ossada': _CORPO, 'ossada-arco': _CORPO,
    'bruxa': 'testeira,broche,bolsa,alca,pergaminho,correia1,correia2,fivela2,peitoral,capa,capuz', 'morvana': 'testeira,broche,bolsa,alca,pergaminho,correia1,correia2,fivela2,peitoral,saquinho,tranca,capuz,ponta',
    'npc-nessa': 'capa,manto,broche,bolsa,alca,pergaminho,peitoral', 'npc-osmar': 'capa,manto,broche,bolsa,alca,pergaminho,correia1,correia2,fivela2,peitoral,testeira', 'npc-dalva': 'capa,manto,capuz,broche,bolsa,alca,pergaminho,correia1,correia2,fivela2,peitoral,tranca',
}
CORES['ossada-arco'] = dict(CORES['ossada'], tunica='#4a5644', tunica2='#303a2e', olho='#ffb84a')

def _ossos(c, sk):
    from modelos import troca
    from gente import P, HZ
    pc = []; os_ = H(c['pele']); som = lambda q, a, b: q.grad(a, b, .72, 1.12)
    def cr(p):
        d = sune(3, elip(p, P(0, 2.5, 5), (11.6, 13, 11.4)), elip(p, P(0, -5.5, -7), (8.0, 9, 6.6))); d = ssub(1, d, elip(p, P(5.6, -13.5, 0), (4.6, 6, 4.6))); d = ssub(1, d, elip(p, P(-5.6, -13.5, 0), (4.6, 6, 4.6))); return ssub(.6, d, cone(p, P(0, -16, -4), P(0, -16, -7), 1.2, 2.0))
    q = som(esculpe('cranio', cr, (-16, -18, HZ - 16), (16, 20, HZ + 18), .5, os_, 'cabeca', .15, 'cranio'), HZ - 12, HZ + 12)
    def pin(V, C):
        x, y, z = np.abs(V[:, 0]) / .8, (V[:, 1] - 1) / .8 + 1, (V[:, 2] - HZ) / .8; C = mix(C, H('#241d22'), ss(1.35, 1.0, ((x - 5.6) / 5) ** 2 + (z / 5) ** 2) * (y < -4)); C = mix(C, H('#3a2f30'), ss(1.6, 1.0, np.abs(z + 9.5)) * (x < 6.5) * (y < -6)); return mix(C, H('#8c8a62'), .5 * ss(.3, .6, ruido(V, 5, 3)))
    pc.append(q.pinta(pin))
    pc.append(esculpe('olho', lambda p: une(esfera(p, P(5.6, -12, 0), 2.1), esfera(p, P(-5.6, -12, 0), 2.1)), (-10, -14, HZ - 5), (10, -4, HZ + 5), .4, H(c['olho']), 'cabeca', 1.5, 'olho'))
    # em pixels, arco por arco some: a caixa é um volume só, com os vãos cavados e pintados
    def vao(p): return np.abs(np.mod(p[..., 2] + .012 * p[..., 0] ** 2 - 104, 8.6) - 4.3)
    def tor(p):
        d = sune(3, elip(p, (0, 1, 123), (16.5, 11.5, 17)), cone(p, (-18, 1, 134), (18, 1, 134), 3.2, 3.2)); d = np.where((p[..., 2] < 132) & (p[..., 2] > 106), d + 2.6 * ss(1.5, 3.2, vao(p)) * ss(1.5, 3, np.abs(p[..., 0])), d)
        return sune(1.5, d, cone(p, (0, 3, 92), (0, 4, 112), 4, 4), elip(p, (0, 1, 95), (12, 8, 6)))
    t = som(esculpe('costelas', tor, (-26, -16, 86), (26, 18, 144), .6, os_, 'pelvis', .1, 'osso'), 90, 134)
    t.pinta(lambda V, C: mix(C, H('#33272e'), .95 * ss(1.4, 2.6, vao(V)) * ss(1.2, 2.4, np.abs(V[:, 0])) * (V[:, 2] < 132) * (V[:, 2] > 106))); t.prende('pelvis', 'peito', ss(100, 112, t.V[:, 2])); pc.append(t)
    x, y, z = sk.ombx, sk.omby, sk.ombz; ze = z - sk.bra; zw = ze - sk.ante; hx = sk.hipx; hk = sk.hipz - sk.coxa
    ju = lambda p, a, b, r: une(cone(p, a, b, r, r), esfera(p, a, r * 1.55), esfera(p, b, r * 1.45))
    b = som(esculpe('ossoBL', lambda p: une(ju(p, (x, y, z), (x, y, ze), 2.7), ju(p, (x - 1.4, y, ze), (x - 1.4, y, zw), 1.9), cone(p, (x + 2, y, ze), (x + 2, y, zw), 1.7, 1.7)), (x - 8, y - 8, zw - 6), (x + 8, y + 8, z + 6), .55, os_, 'bracoL', .1, 'osso'), zw, z); b.prende('bracoL', 'antebL', ss(ze + 2, ze - 2, b.V[:, 2])); pc += [b, b.espelha('ossoBR', troca)]
    m = esculpe('maoL', lambda p: une(elip(p, (x, y, zw - 4), (3, 4.4, 3.6)), *[cone(p, (x, y + a, zw - 6), (x - 2.5, y + a * 1.5 - 1, zw - 13), 1.6, 1.1) for a in (-3.4, 0, 3.4)]), (x - 8, y - 9, zw - 17), (x + 7, y + 9, zw + 2), .5, os_, 'maoL', .1, 'osso'); pc += [m, m.espelha('maoR', troca)]
    p_ = som(esculpe('ossoPL', lambda p: une(ju(p, (hx, 0, sk.hipz), (hx, 0, hk), 3.2), ju(p, (hx, 0, hk), (hx, 0, sk.torn + 1), 2.6)), (hx - 8, -8, 4), (hx + 8, 8, sk.hipz + 7), .6, os_, 'coxaL', .1, 'osso'), 10, 80); p_.prende('coxaL', 'canelaL', ss(hk + 2, hk - 2, p_.V[:, 2])); pc += [p_, p_.espelha('ossoPR', troca)]
    f = esculpe('peL', lambda p: np.maximum(une(cone(p, (hx, 4, 4.5), (hx, -6, 4), 3.4, 3.4), *[cone(p, (hx + a, -5, 3.6), (hx + a * 1.7, -15, 2.4), 2.2, 1.5) for a in (-3, 0, 3)]), -p[..., 2]), (hx - 10, -20, -1), (hx + 10, 10, 11), .55, os_, 'peL', .1, 'osso'); pc += [f, f.espelha('peR', troca)]
    return pc

def _algas(c, sk, cor='#56773a', n=9, sem=0):
    """fios de alga pendurados nos ombros e no peito"""
    rg = np.random.default_rng(3 + sem); F_ = []
    for i in range(n):
        a = 2 * np.pi * i / n + rg.uniform(-.2, .2); x, y = np.cos(a), np.sin(a); L = rg.uniform(14, 30); F_.append(((x * 17, 1 + y * 11, 137), (x * 23, 1 + y * 17, 132), (x * 22, 1 + y * 17, 134 - L), rg.uniform(2.2, 3.4)))
    q = esculpe('algas', lambda p: une(*[mecha(p, a, b, d, r, .8, 8) for a, b, d, r in F_]), (-32, -26, 98), (32, 28, 144), .65, H(cor), 'peito', .1, 'algas').grad(104, 138, .62, 1.15); return [q]

def _cabeleira(sk):
    """algas escorridas no lugar do cabelo"""
    from gente import P, HZ
    rg = np.random.default_rng(9); F_ = []
    for a in np.linspace(-.15, np.pi + .15, 13):
        x, y = np.cos(a), np.sin(a); L = rg.uniform(12, 26); F_.append((P(x * 6, 2 + y * 6, 17), P(x * 17, 2 + y * 17, 14), P(x * 16, 2 + y * 19, 6 - L), 3.6))
    F_ += [(P(0, 0, 17), P(g * 7, -15, 17), P(g * 9.5, -17, z), 2.6) for g, z in ((1, -2), (-1, 5))]
    q = esculpe('algas_c', lambda p: une(np.maximum(elip(p, P(0, 3, 5), (14, 14.6, 14.4)), P(0, 0, 9)[2] - .5 * (p[..., 1] - 1) - p[..., 2]), *[mecha(p, a, b, d, r, .9, 8) for a, b, d, r in F_]), (-22, -20, HZ - 26), (22, 28, HZ + 20), .6, H('#5c7c3c'), 'cabeca', .1, 'algas').grad(HZ - 16, HZ + 14, .55, 1.25)
    return [q.pinta(lambda V, C: mix(C, H('#2f5038'), .7 * ss(.2, .6, ruido(V * v(1, 1, .3), 2.6, 4))))]

def _chapeu(c):
    from gente import P, HZ
    f = lambda p: une(np.maximum(np.abs(p[..., 2] - P(0, 0, 11)[2] + .012 * ((p[..., 0]) ** 2) - .10 * p[..., 1] - 1.2 * np.sin(np.arctan2(p[..., 1], p[..., 0]) * 3)) - 1.4, np.hypot(p[..., 0], p[..., 1] - 2) - 25), sune(2, cone(p, P(0, 2, 11), P(0, 4, 25), 12, 7.5), cone(p, P(0, 4, 25), P(4, 10, 38), 7.5, 4.2), cone(p, P(4, 10, 38), P(11, 15, 42), 4.2, 1.2)))
    q = esculpe('chapeu', f, (-28, -26, HZ - 2), (28, 32, HZ + 40), .7, H(c['capa']), 'cabeca', .05, 'chapeu').grad(HZ + 2, HZ + 32, .78, 1.3); z0 = P(0, 0, 14.5)[2]
    return [q.pinta(lambda V, C: mix(C, H(c['ouro']), ss(2.6, 1.8, np.abs(V[:, 2] - z0)) * ss(18, 15, np.hypot(V[:, 0], V[:, 1] - 2))))]

def _coroa(c, sk):
    """galhos em leque, véu e gola de espinhos"""
    from gente import P, HZ
    G = [((g * 8, 2, 13), (g * 19, 5, 22), (g * 21, 3, 40), 3.3) for g in (1, -1)] + [((g * 17, 4.5, 24), (g * 28, 4, 27), (g * 33, 1, 38), 2.4) for g in (1, -1)] + [((g * 19, 4, 30), (g * 13, 3, 36), (g * 11, 1, 46), 2.0) for g in (1, -1)] + [((g * 4, 1, 16), (g * 6, 2, 26), (g * 4, 0, 34), 2.4) for g in (1, -1)]
    q = esculpe('galhos', lambda p: une(*[mecha(p, P(*a), P(*b), P(*d), r, .5, barriga=.1) for a, b, d, r in G]), (-34, -12, HZ + 4), (34, 14, HZ + 46), .6, H('#8a7458'), 'cabeca', .15, 'galhos').grad(HZ + 8, HZ + 36, .6, 1.35)
    ar = esculpe('aro', lambda p: toro(p, P(0, 2, 11), 12.2, 1.9, 1.3), (-18, -18, HZ + 2), (18, 20, HZ + 15), .5, H(c['ouro']), 'cabeca', .8, 'ouro')
    jo = esculpe('joia', lambda p: elip(p, P(0, -14.5, 11.5), (2.6, 2, 3.6)), P(-5, -20, 4), P(5, -8, 18), .4, H(c['olho']), 'cabeca', 1.4, 'olho')
    E_ = [(np.cos(a), np.sin(a)) for a in np.linspace(-.5, np.pi + .5, 9)]
    es = esculpe('gola_e', lambda p: une(*[mecha(p, (x * 14, 1 + y * 9, 134), (x * 25, 1 + y * 17, 139), (x * 31, 2 + y * 22, 156 - 6 * abs(x)), 3.4, .5, barriga=.2) for x, y in E_]), (-38, -16, 126), (38, 32, 164), .7, H('#22484a'), 'peito', .1, 'gola_e').grad(130, 158, .7, 1.6)
    return [q, ar, jo, es]

def veste(id, m, c, sk):
    from gente import capuz_alto, barba, avental
    pc = m['pecas']; m['cores'] = dict(bruxa=dict(gema='#b04ae0', gema2='#f0a8ff'), morvana=dict(gema='#3fe0b0', gema2='#d8ffe8')).get(id)
    if id == 'ossada-arco': pc += capuz_alto(c, mascara=False)
    # sem as braçadeiras de couro o antebraço some: viram manga, ou pele
    manga = dict(afogado=c['pele'], bruxa=c['camisa'], morvana=c['camisa']).get(id, None) or (c['tunica'] if id == 'npc-osmar' else None)
    for p in pc:
        if manga and p.nome.startswith('bracel'): p.cor = (np.broadcast_to(H(manga), p.cor.shape) * (.85 + .3 * ss(.1, .5, p.cor.mean(1)))[:, None]).astype(F)
    if id.startswith('ossada'):
        pc += _ossos(c, sk)
        if m['arma']:
            for p in m['arma']: p.pinta(lambda V, C: mix(C, H('#8a5a3a'), .55 * ss(.1, .5, ruido(V, 5, 6))))
    if id == 'afogado': pc += _algas(c, sk) + _cabeleira(sk)
    if id == 'bruxa': pc += _chapeu(c)
    if id == 'morvana': pc += _coroa(c, sk)
    if id == 'npc-osmar': pc += barba(c, 1.1)
    if id == 'npc-dalva': pc.append(avental(sk, '#54443c', '#2f2726'))

def jeito(id, C):
    """o corpo do herói com outra postura: o morto anda caído para a frente, com os braços pendentes"""
    if id == 'afogado':
        def curva(f, k, bracos):
            def g(t, d):
                q = dict(f(t, d)); q['rche'] = np.array(q['rche'], float) + (0, 15 * k, 5 * k); q['rcab'] = np.array(q['rcab'], float) + (0, 12 * k, 10 * k)
                if bracos: w = 2 * np.pi * t / 900; q.update(refL=0, refR=0, mL=(-14, -8 + 5 * np.sin(w), 47), mR=(16, -20 + 5 * np.sin(w + 1), 46), cotL=(-120, -30), cotR=(120, -30), gL=(0, -40), gR=(0, -40))
                return q
            return g
        for n in ('idle', 'walk', 'run'): C[n].f = curva(C[n].f, 1.0, n != 'idle')
    return C
