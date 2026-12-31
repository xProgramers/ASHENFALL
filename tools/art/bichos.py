"""Bichos de Greenfall: slime, lobo e javali. Reaproveitam os nomes dos ossos do esqueleto de gente:
braço/antebraço/mão = pata da frente, coxa/canela/pé = pata de trás, mecha = cauda. Frente = -Y."""
import numpy as np
from escultura import *
from esqueleto import OSSOS, Rx, Ry, Rz, nz, D2R, anima
from render3d import camera
from clipes import Clipe, laco, chao, solto

def troca(b): return b[:-1] + 'R' if b.endswith('L') else b
H = hexc

class Quadrupede:
    """pose por deslocamento de cada pata em relação ao repouso; `livre` (0..1) solta as patas do chão e as leva com o corpo"""
    def __init__(s, **k):
        s.__dict__.update(k); s.bola = 0; s.mao = 0
        r = {b: np.array(v_, float) for b, v_ in s.rest.items()}
        for b in list(r):
            if b.endswith('L'): r[b[:-1] + 'R'] = r[b] * (-1, 1, 1)
        s.rest = r; s.P0 = np.array([r[b] for b in OSSOS])
    def pose(s, q):
        g = lambda k, n=3: np.asarray(q.get(k, np.zeros(n)), float); R, P = {}, {}; r = s.rest
        a = g('rpel') * D2R; R['pelvis'] = Rz(a[0]) @ Rx(a[1]) @ Ry(a[2]); P['pelvis'] = r['pelvis'] + g('pel')
        c = g('rche') * D2R; R['peito'] = R['pelvis'] @ Rz(c[0]) @ Rx(c[1]) @ Ry(c[2]); P['peito'] = P['pelvis'] + R['pelvis'] @ (r['peito'] - r['pelvis'])
        h = g('rcab') * D2R; R['cabeca'] = R['peito'] @ Rz(h[0]) @ Rx(h[1]) @ Ry(h[2]); P['cabeca'] = P['peito'] + R['peito'] @ (r['cabeca'] - r['peito'] + g('estica'))
        t = g('cauda') * D2R; R['mecha'] = R['pelvis'] @ Rz(t[0]) @ Rx(t[1]); P['mecha'] = P['pelvis'] + R['pelvis'] @ (r['mecha'] - r['pelvis'])
        for L in 'LR': o = 'orelha' + L; R[o] = R['cabeca'] @ Rx(float(q.get('orelha', 0)) * D2R); P[o] = P['cabeca'] + R['cabeca'] @ (r[o] - r['cabeca'])
        livre = float(q.get('livre', 0))
        for (b1, b2, b3), pai, ch, polo in ((('braco', 'anteb', 'mao'), 'peito', 'f', 1.0), (('coxa', 'canela', 'pe'), 'pelvis', 't', -1.0)):
            for L, sg in (('L', 1), ('R', -1)):
                k1, k2, k3 = b1 + L, b2 + L, b3 + L; f = g(ch + L, 4); o = P[pai] + R[pai] @ (r[k1] - r[pai])
                solo = r[k3] + f[:3]; corpo = P[pai] + R[pai] @ (r[k3] + f[:3] - r[pai]); alvo = solo * (1 - livre) + corpo * livre
                l1, l2 = np.linalg.norm(r[k2] - r[k1]), np.linalg.norm(r[k3] - r[k2]); d = alvo - o; D = np.clip(np.linalg.norm(d), abs(l1 - l2) + 1, (l1 + l2) * .995); u = nz(d)
                cs = np.clip((l1 * l1 + D * D - l2 * l2) / (2 * l1 * D), -1, 1); pv = R[pai] @ np.array([sg * .12, polo, 0]); pv = nz(pv - u * (pv @ u)); m = o + u * l1 * cs + pv * l1 * np.sqrt(1 - cs * cs); fim = o + u * D
                for b, de, ate, r0, r1 in ((k1, o, m, r[k1], r[k2]), (k2, m, fim, r[k2], r[k3])): R[b] = s._gira(r1 - r0, ate - de, R[pai]); P[b] = de
                R[k3] = (R[pai] if livre > .5 else Rz(a[0])) @ Rx(f[3] * D2R); P[k3] = fim
        return R, P
    def _gira(s, u, w, base):
        """menor rotação que leva u a w, partindo da orientação do corpo"""
        u = base @ nz(u); w = nz(w); c = float(u @ w); x = np.cross(u, w); K = np.array([[0, -x[2], x[1]], [x[2], 0, -x[0]], [-x[1], x[0], 0]])
        return (np.eye(3) + K + K @ K / max(1 + c, 1e-3)) @ base
    def arr(s, RP): return np.array([RP[0][b] for b in OSSOS]), np.array([RP[1][b] for b in OSSOS])

def _patas(pc, r, x, cor, escuro, gf, gt, pata, passo=.8):
    """pernas em dois gomos e pata; gf/gt: raios (ombro, cotovelo, punho) e (anca, joelho, tornozelo)"""
    for b1, b2, b3, g in (('bracoL', 'antebL', 'maoL', gf), ('coxaL', 'canelaL', 'peL', gt)):
        a, b, c = (np.array(r[k], float) for k in (b1, b2, b3))
        p = esculpe(b1, lambda q: sune(4, cone(q, a, b, g[0], g[1]), cone(q, b, c, g[1], g[2])), np.minimum(np.minimum(a, b), c) - g[0] - 3, np.maximum(np.maximum(a, b), c) + g[0] + 3, passo, cor, b1, .05, 'pelo').grad(4, 52, .62, 1.05)
        d = p.V - b; eixo = nz(c - a); p.prende(b1, b2, ss(-5, 5, d @ eixo)); pc += [p, p.espelha(b1[:-1] + 'R', troca)]
        z = float(c[2]); q0 = esculpe(b3, lambda q: np.maximum(sune(2, cone(q, (c[0], c[1], z), (c[0], c[1] - 2, 5), g[2], g[2] + .6), elip(q, (c[0], c[1] - 5, 4), pata)), -q[..., 2]), c - (pata[0] + 4, 18, z + 2), c + (pata[0] + 4, 10, 6), .6, escuro, b3, .05, 'pata').grad(0, z, .8, 1.05)
        pc += [q0, q0.espelha(b3[:-1] + 'R', troca)]

def _olhos(pc, C, x, y, z, cor, tam=(2.6, 2.6, 3.0)):
    for g in (1, -1):
        o = esculpe('olho', lambda p: elip(p, C(g * x, y, z), tam), np.array(C(g * x, y, z)) - 5, np.array(C(g * x, y, z)) + 5, .5, H(cor), 'cabeca', 1.3, 'olho')
        o.pinta(lambda V, c: mix(c, v(.10, .05, .05), ss(1.7, 1.1, np.hypot(V[:, 0] - g * (x + .2), V[:, 2] - C(0, 0, z)[2])))); pc.append(o)

def _pelagem(p, cor2, cor3, z0, z1):
    """dorso escuro, barriga clara e riscos de pelo no sentido do corpo"""
    n = ruido(p.V * v(1, .35, 1), 4.0) + .5 * ruido(p.V * v(1, .5, 1), 1.8, 3)
    p.pinta(lambda V, c: mix(c, H(cor2), ss(z1 - 7, z1 + 4, V[:, 2] + 4 * n))); p.pinta(lambda V, c: mix(c, H(cor3), .85 * ss(z0 + 6, z0 - 5, V[:, 2] + 3 * n)))
    return p.pinta(lambda V, c: c * (1 + .13 * n)[:, None])

def _cabecao(pc, piv, k):
    # em pixels a cabeça some de frente: cresce em volta do pescoço
    for p in pc:
        if p.ossos[0] in ('cabeca', 'orelhaL', 'orelhaR'): p.V = (v(*piv) + (p.V - v(*piv)) * k).astype(F)

def lobo():
    r = dict(pelvis=(0, 20, 60), peito=(0, -14, 60), cabeca=(0, -40, 72), mecha=(0, 41, 64), orelhaL=(5, -52, 92), bracoL=(9.5, -26, 54), antebL=(9.5, -19, 33), maoL=(9.5, -25, 9), coxaL=(9.5, 28, 54), canelaL=(9.5, 20, 32), peL=(9.5, 33, 10))
    sk = Quadrupede(rest=r); pc = []; cor = H('#8b8c96')
    def corpo(p):
        d = sune(9, elip(p, (0, -20, 58), (15, 21, 18.5)), elip(p, (0, 6, 59), (11.5, 24, 12)), elip(p, (0, 28, 59), (12.5, 16, 14.5)))
        d = sune(6, d, cone(p, (0, -28, 65), (0, -44, 79), 13, 10)); tf = 0
        for i, (y, z) in enumerate(((-40, 92), (-31, 86), (-21, 80), (-9, 76))): d = sune(2, d, mecha(p, (0, y - 3, z - 9), (0, y + 2, z), (0, y + 12, z + 1), 5.2, .4))
        for g in (1, -1):
            for y, z in ((-38, 74), (-30, 62), (-34, 52)): d = sune(2, d, mecha(p, (g * 9, y, z), (g * 14, y + 4, z - 3), (g * 15, y + 13, z - 8), 4.6, .4))
        return d + .45 * np.sin(p[..., 1] * .7 + p[..., 2] * .5 + 2 * np.sin(p[..., 0] * .4))
    b = esculpe('corpo', corpo, (-23, -60, 34), (23, 50, 104), .85, cor, 'pelvis', .06, 'pelo'); _pelagem(b, '#4b4d5a', '#d3cfc4', 50, 70); b.prende('pelvis', 'peito', ss(16, -12, b.V[:, 1])); pc.append(b)
    C = lambda *a: (a[0], a[1] - 56, a[2] + 83)
    def cab(p):
        d = sune(4, elip(p, C(0, 0, 0), (11, 12.5, 10.5)), cone(p, C(0, -8, -2.5), C(0, -22, -5.5), 6.4, 3.8), elip(p, C(8, 4, -4), (5, 7, 7)), elip(p, C(-8, 4, -4), (5, 7, 7)))
        d = ssub(1, d, cone(p, C(4, -23, -8.2), C(5, -9, -8), .8, .8)); d = ssub(1, d, cone(p, C(-4, -23, -8.2), C(-5, -9, -8), .8, .8)); return sune(5, d, cone(p, (0, -40, 73), C(0, 4, -2), 9, 9))
    h = esculpe('cabeca', cab, (-18, -86, 60), (18, -28, 98), .65, cor, 'cabeca', .08, 'pelo')
    def pin(V, c):
        x, y, z = V[:, 0], V[:, 1] + 56, V[:, 2] - 83; c = mix(c, H('#4b4d5a'), ss(2, 8, z + 2 * ruido(V, 4)) * .9 + .5 * ss(3, 1, np.abs(x)) * (z > -3) * (y < -6)); c = mix(c, H('#e2ddd0'), ss(-3.5, -6.5, z) * (y < 2)); return mix(c, H('#1c1a20'), ss(-22.5, -24, y) * (z > -7))
    pc.append(h.pinta(pin)); _olhos(pc, C, 5.0, -9.6, 1.6, '#ffc93a')
    den = esculpe('dentes', lambda p: une(*[cone(p, C(g * 2.8, y, -7), C(g * 2.8, y - .5, -10.6), 1.3, .3) for g in (1, -1) for y in (-20.5, -16)]), C(-6, -25, -13), C(6, -10, -4), .45, H('#f2ead2'), 'cabeca', .3, 'dente'); pc.append(den)
    o = esculpe('orelhaL', lambda p: ssub(1, cone(p, C(6, 2, 7), C(9.5, 4, 22), 5.0, .7), cone(p, C(6.5, -3, 8), C(9.3, 1, 18), 2.8, .4)), C(0, -8, 2), C(16, 11, 26), .55, H('#5a5b68'), 'orelhaL', .06, 'orelha'); pc += [o, o.espelha('orelhaR', troca)]
    t = esculpe('cauda', lambda p: mecha(p, (0, 38, 64), (0, 60, 66), (0, 78, 44), 4.2, 1.0, 9, barriga=1.0) + .6 * np.sin(p[..., 1] * .9 + p[..., 2]), (-14, 28, 34), (14, 88, 80), .75, cor, 'mecha', .06, 'pelo'); t.pinta(lambda V, c: mix(c, H('#3f414d'), ss(56, 72, V[:, 1]))); _pelagem(t, '#4b4d5a', '#a9a7a4', 46, 66); pc.append(t)
    _patas(pc, r, 9.5, cor, H('#c9c4b8'), (8.5, 5.6, 4.0), (10.5, 6.2, 4.0), (5.4, 7.4, 4.6)); _cabecao(pc, (0, -42, 66), 1.3); return dict(id='lobo', sk=sk, pecas=pc, panos=[], arma=None, cols=[])

def javali():
    r = dict(pelvis=(0, 16, 48), peito=(0, -14, 50), cabeca=(0, -34, 52), mecha=(0, 40, 54), orelhaL=(8, -40, 68), bracoL=(11.5, -20, 38), antebL=(11.5, -15, 22), maoL=(11.5, -19, 7), coxaL=(11.5, 22, 38), canelaL=(11.5, 16, 22), peL=(11.5, 24, 8))
    sk = Quadrupede(rest=r); pc = []; cor = H('#7d5138')
    def corpo(p):
        d = sune(10, elip(p, (0, -14, 53), (20, 24, 24)), elip(p, (0, 14, 47), (18.5, 27, 19))); return d + .5 * np.sin(p[..., 1] * .8 + p[..., 2] * .7 + 2 * np.sin(p[..., 0] * .5))
    b = esculpe('corpo', corpo, (-26, -44, 22), (26, 46, 82), .9, cor, 'pelvis', .06, 'pelo'); _pelagem(b, '#503226', '#a8794f', 33, 62); b.prende('pelvis', 'peito', ss(14, -10, b.V[:, 1])); pc.append(b)
    def crina(p):
        d = 9e9
        for i, y in enumerate(np.linspace(-34, 24, 11)): z = 74 - .016 * (y + 14) ** 2; k = 1 - abs(y + 12) / 60; d = np.minimum(d, mecha(p, (0, y - 2, z - 6), (0, y + 1, z + 7 * k), (0, y + 9, z + 13 * k), 4.4, .4))
        return d
    c_ = esculpe('crina', crina, (-9, -46, 50), (9, 44, 96), .7, H('#2f2023'), 'pelvis', .1, 'crina'); c_.pinta(lambda V, c: mix(c, H('#6a3f30'), .7 * ss(72, 90, V[:, 2]))); c_.prende('pelvis', 'peito', ss(14, -10, c_.V[:, 1])); pc.append(c_)
    C = lambda *a: (a[0], a[1] - 46, a[2] + 50)
    def cab(p):
        d = sune(6, elip(p, C(0, 0, 0), (15, 17, 16.5)), cone(p, C(0, -10, -4), C(0, -27, -9), 11, 7.6)); d = sune(2, d, cone(p, C(0, -27, -9), C(0, -30, -9.4), 8.2, 8.2)); d = ssub(1.2, d, esfera(p, C(3.2, -38.6, -8.5), 2.2)); d = ssub(1.2, d, esfera(p, C(-3.2, -38.6, -8.5), 2.2))
        return ssub(1, d, cone(p, C(-9, -24, -14.5), C(9, -24, -14.5), 1.0, 1.0))
    h = esculpe('cabeca', cab, (-20, -90, 26), (20, -24, 72), .7, cor, 'cabeca', .08, 'pelo')
    def pin(V, c):
        x, y, z = V[:, 0], V[:, 1] + 46, V[:, 2] - 50; c = mix(c, H('#503226'), ss(3, 12, z + 3 * ruido(V, 4))); c = mix(c, H('#c08a72'), ss(-31, -33, y)); return mix(c, H('#4a2320'), ss(2.8, 2.0, np.hypot(np.abs(x) - 3.2, z + 8.5)) * (y < -33))
    pc.append(h.pinta(pin)); _olhos(pc, C, 9.4, -11.5, 4.5, '#ff6a35', (2.4, 2.4, 2.4))
    pc.append(esculpe('presas', lambda p: une(*[mecha(p, C(g * 6, -25, -14), C(g * 14, -31, -13), C(g * 13, -35, 3), 2.9, .5, barriga=.1) for g in (1, -1)]), C(-20, -44, -20), C(20, -18, 9), .5, H('#f4e8c8'), 'cabeca', .35, 'dente'))
    o = esculpe('orelhaL', lambda p: cone(p, C(10, 4, 11), C(17, 6, 23), 5.2, .8), C(2, -4, 4), C(24, 14, 28), .6, H('#5d392b'), 'orelhaL', .06, 'orelha'); pc += [o, o.espelha('orelhaR', troca)]
    pc.append(esculpe('cauda', lambda p: mecha(p, (0, 38, 54), (0, 48, 56), (0, 52, 42), 2.0, 1.8), (-6, 32, 34), (6, 60, 62), .6, H('#503226'), 'mecha', .05, 'crina'))
    _patas(pc, r, 11.5, H('#5f3b2b'), H('#2c2023'), (9.5, 6.6, 4.8), (11.5, 7, 4.8), (5.4, 6.2, 4.6)); _cabecao(pc, (0, -34, 44), 1.22); return dict(id='javali', sk=sk, pecas=pc, panos=[], arma=None, cols=[])

# ------------------------------------------------------------------ slime
class Bolha:
    """um osso só, que achata e estica"""
    def __init__(s): s.P0 = np.zeros((len(OSSOS), 3)); s.bola = s.torn = s.mao = 0
    def pose(s, q): k = float(q['sz']); w = float(q.get('sx', 1 / np.sqrt(k))); return Rx(float(q.get('inc', 0)) * D2R) @ np.diag([w, w, k]), np.array([0, float(q.get('y', 0)), float(q.get('z', 0))])
    def arr(s, RP): n = len(OSSOS); return np.repeat(RP[0][None], n, 0), np.repeat(RP[1][None], n, 0)

def slime():
    def corpo(p):
        a = np.arctan2(p[..., 1], p[..., 0]); d = sune(8, elip(p, (0, 0, 22), (35, 33, 33)), elip(p, (0, 0, 8), (41, 38, 11))) - 1.6 * np.sin(a * 5 + .6) * ss(16, 2, p[..., 2]); return np.maximum(d, 1 - p[..., 2])
    b = esculpe('corpo', corpo, (-48, -46, -1), (48, 46, 60), 1.1, H('#63b84a'), 'pelvis', .15, 'gelatina')
    def pin(V, c):
        x, y, z = V.T; c = mix(c, H('#2f7f4a'), .85 * ss(20, 2, z)); c = mix(c, H('#a6e35c'), .8 * ss(24, 50, z)); c = mix(c, H('#d4f58c'), .75 * np.exp(-(((x + 3) / 13) ** 2 + ((z - 24) / 9) ** 2)) * (y < 0) * .6)
        for bx, bz, br in ((-20, 14, 3.4), (22, 34, 3.0), (14, 11, 2.4), (-25, 30, 2.2)): c = mix(c, H('#c9f48e'), .9 * ss(1.1, .8, np.abs(np.hypot(x - bx, z - bz) - br)) * (y < 0))
        return c
    pc = [b.pinta(pin)]
    pc.append(esculpe('luz', lambda p: une(elip(p, (-13, -14, 47), (6.5, 4.5, 4)), esfera(p, (-22, -13, 39), 2.6)), (-28, -24, 32), (-3, -4, 56), .7, H('#f4ffd8'), 'pelvis', .9, 'brilho_slime'))
    for g in (1, -1):
        o = esculpe('olho', lambda p: elip(p, (g * 11.5, -30, 30), (4.8, 4, 7.6)), (g * 11.5 - 7, -38, 19), (g * 11.5 + 7, -22, 41), .6, H('#17301f'), 'pelvis', .1, 'olho'); o.pinta(lambda V, c: mix(c, v(1, 1, 1), ss(2.4, 1.6, np.hypot(V[:, 0] - g * 11.5 + 1.4, V[:, 2] - 33.5)))); pc.append(o)
    pc.append(esculpe('boca', lambda p: mecha(p, (-5, -33, 20), (0, -35, 16.5), (5, -33, 20), 1.7, 1.7, barriga=0), (-9, -40, 12), (9, -28, 25), .5, H('#17301f'), 'pelvis', .1, 'olho_boca'))
    return dict(id='slime', sk=Bolha(), pecas=pc, panos=[], arma=None, cols=[])

def clipes_slime():
    G = dict(sz=1.0, sx=1.0, z=0, y=0, inc=0); C = {}
    def idle(t, d): s = np.sin(2 * np.pi * t / 1100); return dict(G, sz=1 + .07 * s, sx=1 - .045 * s)
    C['idle'] = laco(idle, 1100, 8)
    def pulo(T, alto):
        chaves = [(0, dict(sz=.72, sx=1.17, z=0, inc=0)), (T * .16, dict(sz=1.12, sx=.92, z=2, inc=8)), (T * .45, dict(sz=1.12, sx=.94, z=alto, inc=2)), (T * .72, dict(sz=1.06, sx=.96, z=3, inc=-6)), (T * .84, dict(sz=.70, sx=1.20, z=0, inc=0)), (T, dict(sz=.72, sx=1.17, z=0, inc=0))]
        f = anima(chaves, G); return lambda t, d: f(t % T)
    C['walk'] = laco(pulo(700, 18), 700, 9, vel=60, passada=44); C['run'] = laco(pulo(520, 26), 520, 9, vel=130, passada=62)
    f = lambda ch, segs: _golpe(ch, G, segs)
    C['attack1'] = f([(0, dict(sz=1, sx=1, z=0, y=0, inc=0)), (330, dict(sz=.60, sx=1.27, inc=-8)), (430, dict(sz=.58, sx=1.29, inc=-9)), (500, dict(sz=1.22, sx=.88, z=20, y=-6, inc=14)), (560, dict(sz=1.0, sx=1.0, z=22, y=-14, inc=10)), (620, dict(sz=.62, sx=1.30, z=0, y=-14, inc=4)), (760, dict(sz=1.08, sx=.96, z=0, y=-6, inc=0)), (900, dict(sz=1, sx=1, z=0, y=0, inc=0))], [(450, 6), (160, 4), (340, 5)])
    C['cast'] = f([(0, dict(sz=1, sx=1, inc=0)), (300, dict(sz=1.28, sx=.88, inc=-14)), (450, dict(sz=1.32, sx=.87, inc=-17)), (520, dict(sz=.80, sx=1.12, inc=20)), (640, dict(sz=.92, sx=1.05, inc=8)), (850, dict(sz=1, sx=1, inc=0))], [(450, 6), (80, 2), (320, 5)])
    C['hit'] = solto([(0, dict(sz=1, sx=1, inc=0)), (60, dict(sz=.82, sx=1.12, inc=-18, y=5)), (150, dict(sz=1.14, sx=.93, inc=-6, y=4)), (300, dict(sz=1, sx=1, inc=0, y=0))], G, 300, 6)
    C['death'] = solto([(0, dict(sz=1, sx=1)), (90, dict(sz=1.25, sx=.88, inc=-6)), (220, dict(sz=.45, sx=1.25, inc=0)), (340, dict(sz=.30, sx=1.30)), (430, dict(sz=.20, sx=1.34)), (700, dict(sz=.13, sx=1.38))], G, 700, 10); return C

def _golpe(chaves, base, segs):
    t0, ts, f0 = 0, [], anima(chaves, base)
    for i, (d, n) in enumerate(segs): ts += [t0 + d * ((j + (.85 if i == 0 else .5)) / n) for j in range(n)]; t0 += d
    return Clipe(lambda t, d: f0(t), t0, ts, False, round(len(ts) * 1000 / t0, 2), ativo=segs[0][1], recup=segs[0][1] + segs[1][1])

# ------------------------------------------------------------------ andar e golpes de quatro patas
def _andar(cam, T, S, duty, sobe, fases, corpo):
    """fases: atraso de cada pata no ciclo; corpo(q, w): o balanço do tronco"""
    def f(t, d):
        ph = (t / T) % 1; w = 2 * np.pi * ph; L = S / cam.escala * chao(cam, d); L = min(L, 74 / max(duty, .3)); q = {}
        for k, a in fases.items():
            p = (ph + a) % 1; A = L * duty / 2
            if p < duty: u = p / duty; q[k] = (0, -A + 2 * A * u, 0, 0 if u < .7 else 40 * (u - .7) / .3)
            else: u = (p - duty) / (1 - duty); e = u * u * (3 - 2 * u); q[k] = (0, A - 2 * A * e, sobe * np.sin(np.pi * u), 40 * (1 - u))
        corpo(q, w); return q
    return f

def _clipes_quad(id, P):
    cam = camera(id); C = {}; G = dict(pel=(0, 0, 0), rpel=(0, 0, 0), rche=(0, 0, 0), rcab=(0, P['cab'], 0), cauda=(0, P['cau']), orelha=0, livre=0, fL=(0, 0, 0, 0), fR=(0, 0, 0, 0), tL=(0, 0, 0, 0), tR=(0, 0, 0, 0), estica=(0, 0, 0))
    def idle(t, d):
        w = 2 * np.pi * t / 1500; s, a = np.sin(w), np.sin(w - .9); return dict(G, pel=(0, 0, -1.2 + 1.1 * s), rche=(0, -1.6 * s, 0), rcab=(5 * np.sin(w - 1.4), P['cab'] + 2.5 * a, 0), cauda=(13 * np.sin(2 * w), P['cau']), fL=(1, -2, 0, 0), tR=(-1, 4, 0, 0))
    C['idle'] = laco(idle, 1500, 10)
    def anda(q, w): q.update(pel=(1.2 * np.sin(w), 0, -2 + 1.1 * np.cos(2 * w)), rpel=(2.5 * np.cos(w), 0, 2.4 * np.sin(w)), rche=(-4 * np.cos(w), 1.4 * np.sin(2 * w), 0), rcab=(3 * np.cos(w), P['cab'] + 3 * np.sin(2 * w - .8), 0), cauda=(9 * np.sin(w), P['cau']))
    C['walk'] = laco(_andar(cam, 760, P['walk'], .62, 8, dict(fL=0, tR=.25, fR=.5, tL=.75), anda), 760, 10, vel=70, passada=P['walk'])
    def corre(q, w): q.update(pel=(0, 0, -3 + 5.5 * np.sin(w - .5)), rpel=(0, 8 * np.sin(w + .9), 0), rche=(0, 11 * np.sin(w + 2.0), 0), rcab=(0, P['cab'] - 12 * np.sin(w + 1.5), 0), cauda=(0, P['cau'] - 40 + 14 * np.sin(w)), orelha=-28)
    C['run'] = laco(_andar(cam, 440, P['run'], .36, 13, dict(fL=0, fR=.12, tL=.52, tR=.62), corre), 440, 8, vel=260, passada=P['run'])
    f0 = dict(G)
    if id == 'lobo':
        C['attack1'] = _golpe([(0, f0), (230, dict(pel=(0, 9, -9), rpel=(0, -4, 0), rche=(0, -6, 0), rcab=(0, -16, 0), orelha=-35, cauda=(0, -20), fL=(0, 2, 0, 0), fR=(0, 2, 0, 0))), (340, dict(pel=(0, 11, -11), rcab=(0, -22, 0))), (410, dict(pel=(0, -13, -2), rpel=(0, 2, 0), rche=(0, 6, 0), rcab=(0, 16, 0), estica=(0, -7, 2), fL=(0, -13, 0, 0), fR=(0, -8, 0, 0))), (470, dict(pel=(0, -14, -4), rcab=(0, 30, 14), estica=(0, -8, -2))), (640, dict(pel=(0, -5, -3), rcab=(8, 8, -8), estica=(0, -2, 0), fL=(0, -8, 0, 0))), (800, f0)], G, [(350, 5), (110, 3), (340, 5)])
        C['attack2'] = _golpe([(0, f0), (300, dict(pel=(0, 12, -20), rpel=(0, 9, 0), rche=(0, 3, 0), rcab=(0, -26, 0), orelha=-40, cauda=(0, 20), fL=(0, -6, 0, 0), fR=(0, -4, 0, 0))), (560, dict(pel=(0, 15, -23), rpel=(0, 10, 0), rcab=(0, -30, 0))), (640, dict(pel=(0, -6, 20), rpel=(0, -22, 0), rche=(0, -8, 0), rcab=(0, 14, 0), livre=1, fL=(0, -20, 12, -30), fR=(0, -16, 10, -30), tL=(0, 22, -2, 60), tR=(0, 18, -4, 60), cauda=(0, -45))), (760, dict(pel=(0, -10, 26), rpel=(0, 4, 0), rcab=(0, 22, 0), livre=1, fL=(0, -20, 8, 0), fR=(0, -16, 4, 0), tL=(0, 26, 6, 70), tR=(0, 22, 4, 70))), (850, dict(pel=(0, -10, -9), rpel=(0, 14, 0), rche=(0, 5, 0), rcab=(0, 18, 0), livre=0, fL=(0, -20, 0, 0), fR=(0, -14, 0, 0), tL=(0, -6, 0, 0), tR=(0, -2, 0, 0))), (1000, dict(pel=(0, -4, -8), rpel=(0, 2, 0))), (1200, f0)], G, [(580, 7), (240, 4), (400, 6)])
        C['cast'] = _golpe([(0, f0), (300, dict(pel=(0, 6, -5), rpel=(0, -7, 0), rche=(0, -10, 0), rcab=(0, -30, 0), orelha=-30)), (560, dict(pel=(0, 8, -6), rpel=(0, -9, 0), rche=(0, -13, 0), rcab=(0, -58, 0), estica=(0, 0, 3), cauda=(0, 26))), (900, dict(rcab=(5, -62, 0))), (1000, dict(rcab=(-5, -60, 0))), (1300, f0)], G, [(600, 6), (300, 4), (400, 4)])
    else:
        C['attack1'] = _golpe([(0, f0), (260, dict(pel=(0, 7, -6), rche=(0, 8, 0), rcab=(-14, 24, -10), cauda=(20, 0))), (380, dict(pel=(0, 9, -7), rcab=(-18, 28, -14))), (450, dict(pel=(0, -10, -2), rche=(4, -10, 0), rcab=(12, -32, 14), estica=(0, -4, 3), fL=(0, -10, 0, 0), fR=(0, -6, 0, 0))), (520, dict(pel=(0, -10, 0), rcab=(18, -40, 18))), (680, dict(pel=(0, -4, -2), rcab=(4, 0, 0))), (850, f0)], G, [(400, 5), (110, 3), (340, 5)])
        def carga():
            prep = anima([(0, f0), (180, dict(pel=(0, 8, -7), rpel=(0, 5, 0), rcab=(0, 22, 0), fL=(0, 0, 0, 0))), (270, dict(fL=(0, -10, 9, 0))), (350, dict(fL=(0, 12, 0, 40))), (430, dict(fL=(0, -10, 9, 0))), (510, dict(fL=(0, 12, 0, 40))), (600, dict(fL=(0, -4, 0, 0))), (700, dict(pel=(0, 12, -10), rpel=(0, 7, 0), rcab=(0, 27, 0)))], G)
            fim = anima([(0, dict(pel=(0, -4, -4), rpel=(0, 10, 0), rcab=(0, 22, 0), fL=(0, -16, 0, 0), fR=(0, -13, 0, 0), tL=(0, -8, 0, 0), tR=(0, -5, 0, 0))), (260, dict(pel=(0, 0, -5), rpel=(0, 4, 0), rcab=(8, 10, 0))), (500, f0)], G); run = C['run'].f
            def f(t, d):
                if t < 700: return prep(t)
                if t < 1140: q = dict(G); q.update(run((t - 700) % 440, d)); q['rcab'] = (0, 26, 0); return q
                return fim(t - 1140)
            ts = [700 * (i + .85) / 7 for i in range(7)] + [700 + 440 * (i + .5) / 6 for i in range(6)] + [1140 + 500 * (i + .5) / 5 for i in range(5)]; return Clipe(f, 1640, ts, False, 11, ativo=7, recup=13)
        C['thrust'] = carga()
    C['hit'] = solto([(0, f0), (55, dict(pel=(2, 9, -4), rpel=(8, -5, 7), rche=(-10, -8, 0), rcab=(-22, -24, 12), orelha=-30)), (140, dict(pel=(2, 9, -7), rcab=(-10, 10, 6))), (300, f0)], G, 300, 6)
    lado = P['cai']; C['death'] = solto([(0, f0), (80, dict(pel=(0, 6, 2), rpel=(0, -6, 6), rcab=(-16, -30, 10))), (240, dict(pel=(4, 5, -14), rpel=(6, 3, 42), rcab=(-8, 8, 6), livre=.6)), (380, dict(pel=(9, 5, lado), rpel=(8, 0, 86), rche=(0, 0, 0), rcab=(0, 12, 6), livre=1, fL=(0, -8, 4, 10), fR=(0, -14, 0, 10), tL=(0, 8, 4, 30), tR=(0, 14, 0, 30), cauda=(0, 10))), (460, dict(pel=(9, 5, lado + 4), rpel=(8, 0, 82))), (560, dict(pel=(9, 5, lado), rpel=(8, 0, 90), livre=1)), (800, dict(pel=(9, 5, lado), rpel=(8, 0, 90), rcab=(0, 20, 8)))], G, 800, 10)
    return C

MODELOS = dict(slime=slime, lobo=lobo, javali=javali)
CLIPES = dict(slime=clipes_slime, lobo=lambda: _clipes_quad('lobo', dict(cab=4, cau=-6, walk=48, run=104, cai=-45)), javali=lambda: _clipes_quad('javali', dict(cab=8, cau=0, walk=38, run=84, cai=-28)))

import mourning as _m      # aranha e sapo
MODELOS.update(aranha=_m.aranha, sapo=_m.sapo); CLIPES.update(aranha=_m.clipes_aranha, sapo=_m.clipes_sapo)
