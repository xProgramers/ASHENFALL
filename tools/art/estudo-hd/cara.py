"""Cabeça nova: rosto esculpido, traços desenhados por pixel e cabelo em mechas inteiras."""
import numpy as np
from escultura import *
from modelos import encolhe
H = hexc
PAL = {'hero-m': dict(pele='#f0bd96', rubor='#e0836a', olho='#3d7aa6', cab='#7a472c', cab2='#c4824c', cab3='#3c2120', sobra='#4b2a20', boca='#a04c44', tin='#2e1a20'),
       'hero-f': dict(pele='#f8d0b0', rubor='#ee9280', olho='#2f9468', cab='#d99c48', cab2='#ffe09a', cab3='#8f5429', sobra='#9a6230', boca='#cc5c5c', tin='#3e2024')}
def rosto(id):
    fem = id == 'hero-f'; hz = 161.; C = lambda *a: (a[0], a[1], a[2] + hz)
    def f(p):
        d = sune(6, elip(p, C(0, 2, 4), (14.0, 15.2, 14.6)), elip(p, C(0, -2.4, -6), (11.4 if not fem else 10.6, 11.6, 11.4)))
        d = sune(4, d, esfera(p, C(0, -9.2, -15.4 if not fem else -14.8), 4.0 if not fem else 2.7))
        if not fem: d = sune(4, d, cone(p, C(9.0, -1, -10), C(4, -8, -15), 2.8, 3.0), cone(p, C(-9.0, -1, -10), C(-4, -8, -15), 2.8, 3.0))
        for g in (1, -1): d = ssub(3, d, elip(p, C(g * 6.0, -17.0, -1.4), (4.4, 3, 3.4)))
        d = sune(1.6, d, cone(p, C(0, -14.2, -.5), C(0, -17.3, -6.0), .8, 1.5 if not fem else 1.15))
        d = sune(1.2, d, cone(p, C(-1.6, -13.2, -11.2), C(1.6, -13.2, -11.2), .9, .9))
        for g in (1, -1): d = sune(1.2, d, elip(p, C(g * 14.0, 2.8, -2.6), (1.9, 3.6, 4.8)))
        return sune(3, d, cone(p, (0, 2, hz - 30), (0, 1.5, hz - 6), 7.2 if not fem else 5.6, 6.6 if not fem else 5.2))
    return esculpe('rosto', f, (-19, -21, hz - 30), (19, 19, hz + 20), .6, H(PAL[id]['pele']), 'cabeca', .05, 'pele')
def pinta_rosto(r, id, n):
    """r: posição em repouso (x, y, z a partir do meio da cabeça); devolve cor e quanto a luz não deve mexer (olhos)"""
    fem = id == 'hero-f'; c = PAL[id]; x, y, z = r.T; ax = np.abs(x); fr = ss(-4, -7, y); cor = np.broadcast_to(H(c['pele']).astype(float), (len(x), 3)).copy(); mi = lambda a, b, t: a + (np.asarray(b) - a) * np.clip(t, 0, 1)[:, None]
    e = lambda cx, cz, rx, rz: ((ax - cx) / rx) ** 2 + ((z - cz) / rz) ** 2
    cor = mi(cor, H(c['rubor']), (.30 if not fem else .42) * np.exp(-e(8.6, -7.0, 3.4, 2.4)) * fr); cor = mi(cor, cor * [.84, .66, .64], .55 * ss(-12.5, -18, z))
    cor = mi(cor, cor * [.82, .64, .62], .5 * np.exp(-((x / 2.2) ** 2 + ((z + 8.4) / .9) ** 2)) * fr); cor = mi(cor, np.ones(3), .30 * np.exp(-((x / .8) ** 2 + ((z + 5.0) / 2.0) ** 2)) * fr)
    cor = mi(cor, cor * [.80, .62, .62], .45 * np.exp(-e(6.0, 2.6, 4.2, 1.1)) * fr)
    # boca: um traço com cantos firmes e o lábio de baixo
    bo = np.abs(z + 11.5 - .17 * np.maximum(ax - .8, 0) ** 1.5); cor = mi(cor, H(c['boca']) * .72, ss(.95, .45, bo) * ss(4.1, 3.4, ax) * fr); cor = mi(cor, H(c['boca']) * 1.25, (.60 if fem else .28) * ss(1.1, .4, np.abs(z + 12.9)) * ss(2.6, 1.8, ax) * fr)
    liso = np.zeros(len(x)); tin = H(c['tin']); cx, cz = (6.1, -2.0); hw, hh = (3.5, 3.0) if not fem else (3.6, 3.5); ex, ez = ax - cx, z - cz; ez = ez - .10 * ex      # canto de fora mais alto
    cima = hh * np.sqrt(np.clip(1 - (ex / (hw + .3)) ** 2, 0, 1)) * (.86 if not fem else 1); baixo = -hh * .92 * np.sqrt(np.clip(1 - (ex / (hw + .1)) ** 2, 0, 1)); olho = ss(-.25, .25, cima - ez) * ss(-.25, .25, ez - baixo) * (np.abs(ex) < hw + .2) * fr
    br = np.array([.97, .95, .95]) * (1 - .22 * ss(.6, 2.6, ez))[:, None]; ir = np.hypot((ex + .35) / 2.15, (ez - .1) / 2.9); ic = H(c['olho'])[None] * (1.25 - .85 * ss(-1.6, 1.9, ez))[:, None]
    ic = np.where((ir > .80)[:, None], ic * .55, ic); ic = mi(ic, H(c['olho']) * .18, ss(.50, .36, np.hypot((ex + .35) / 2.15, (ez - .25) / 2.6))); ol = mi(br, ic, ss(1.04, .94, ir)); ol = mi(ol, np.ones(3), ss(.85, .55, np.hypot(x - np.sign(x) * (cx - .35) + 1.0, (ez - 1.2) * .9)))
    cor = mi(cor, ol, olho); liso = np.maximum(liso, olho)
    ci = ss(.95, .55, np.abs(ez - cima - .35)) * ss(hw + .9, hw + .4, np.abs(ex)) * (ez > -.6 - .0 * ex) * fr; cor = mi(cor, tin, ci); liso = np.maximum(liso, ci)
    if fem: k = ss(.75, .35, np.abs(ez - .9 - (ex - 3.2) * .75)) * (ex > 2.6) * (ex < 4.9) * ss(-6.5, -8, y); cor = mi(cor, tin, k)
    cor = mi(cor, cor * [.72, .50, .50], .55 * ss(.5, .1, np.abs(ez - baixo + .25)) * (np.abs(ex) < hw - .6) * (1 - olho) * fr)
    sb = np.abs(z - (3.7 if not fem else 4.5) - (ax - 6) * (.06 if not fem else .04) + ((ax - 7) / 5.2) ** 2 * 1.0); es = (1.05 if not fem else .62) * ss(10.9, 7.5, ax) ; k = ss(11.2, 10.4, ax) * ss(-6, -8, y) * ss(es + .25, es - .25, sb) * ss(1.9, 2.5, ax) * fr; cor = mi(cor, H(c['sobra']), k); liso = np.maximum(liso, k * .6)
    return cor, liso
# ------------------------------------------------------------ cabelo
CC = np.array([0, 2.2, 3.5]); RC = np.array([14.9, 16.0, 15.6])
def esf(az, el, r=1.):
    """az 0 = nuca, 180 = testa, + = esquerda do personagem; el 90 = topo"""
    a, e = np.radians(az), np.radians(el); return CC + RC * np.stack([np.sin(a) * np.cos(e), np.cos(a) * np.cos(e), np.sin(e) * np.ones_like(a)], -1) * np.asarray(r)[..., None]
def bez4(P, n):
    t = np.linspace(0, 1, n)[:, None]; P = [np.asarray(p, float) for p in P]
    if len(P) == 3: return (1 - t) ** 2 * P[0] + 2 * t * (1 - t) * P[1] + t * t * P[2]
    return (1 - t) ** 3 * P[0] + 3 * t * (1 - t) ** 2 * P[1] + 3 * t * t * (1 - t) * P[2] + t ** 3 * P[3]
def cacho(path, w, th, n=10, ponta=1.0, raiz=.55):
    """mecha de seção em gota, deitada sobre o crânio, que afina até a ponta"""
    m = len(path); t = np.linspace(0, 1, m); d = np.gradient(path, axis=0); d /= np.linalg.norm(d, axis=1)[:, None] + 1e-9; fo = path - CC; fo = fo - (fo * d).sum(1)[:, None] * d; fo /= np.linalg.norm(fo, axis=1)[:, None] + 1e-9; la = np.cross(d, fo)
    pr = (raiz + (1 - raiz) * ss(0, .40, t)) * np.clip(1 - ss(.45, 1.02, t) * ponta, .03, 1); a = np.linspace(0, 2 * np.pi, n, endpoint=False); V = []
    for k in range(n): V.append(path + la * (np.cos(a[k]) * w * pr)[:, None] + fo * (np.sin(a[k]) * th * pr * (1 if np.sin(a[k]) > 0 else .5))[:, None])
    V = np.stack(V, 1).reshape(-1, 3); T = []
    for i in range(m - 1):
        for k in range(n): p, q = i * n + k, i * n + (k + 1) % n; T += [(p, p + n, q + n), (p, q + n, q)]
    return V, np.array(T), np.repeat(t, n), np.tile(np.cos(a), m)
def geo(az0, az1, el0, el1, sobe, abre, n=16):
    t = np.linspace(0, 1, n); return esf(az0 + (az1 - az0) * t ** .8, el0 + (el1 - el0) * t, 1.02 + sobe * np.sin(np.pi * np.minimum(t * 1.15, 1)) + abre * t ** 3)
def mechas(id):
    rg = np.random.default_rng(4); M = []
    if id == 'hero-m':
        # nuca: fios compridos que descem do topo; por cima, uma camada mais curta que vira a ponta
        for az, e in zip(np.linspace(-102, 102, 8), (-22, -38, -46, -50, -46, -50, -40, -24)): M.append((geo(az * .45 - 10, az + 4, 80, e, .05, .10, 22), 5.2, 2.6, .9))
        for az, e in zip((-112, -76, -40, -8, 26, 62, 100), (-6, -24, -14, -30, -16, -26, -4)): M.append((geo(az * .40 - 26, az + 8, 86, e, .10, .15, 22), 4.6, 2.7, .85))
        for g in (1, -1): M.append((bez4([(g * 12, -4, 9), (g * 15.6, -5, 5), (g * 15.2, -5.5, -2), (g * 13.0, -7.4, -9)], 14), 2.7, 1.5))
        r = (-1.0, 7, 17.6)      # franja nasce perto do topo e cai para a esquerda do personagem
        for a, b, c, w in (((-12, -3, 20.6), (-17.5, -11, 14), (-15.4, -12.6, 3.5), 4.2), ((-8, -8, 22.8), (-13, -16.5, 17), (-11.0, -16.6, 6.5), 4.0), ((0, -9, 24.2), (3, -19, 19), (0.2, -18.0, 8.2), 4.4), ((6, -7, 24.0), (12, -17, 19.5), (9.0, -17.0, 6.4), 4.6), ((11, -1, 22.4), (17.8, -10.5, 18), (16.4, -12.6, 4.0), 4.4)): M.append((bez4([r, a, b, c], 18), w, 2.5))
        M.append((bez4([(0, 10, 16.6), (3, 1, 23.5), (9, -6, 22.5), (15, -8, 15)], 16), 4.0, 2.4)); M.append((bez4([(0, 10, 16.6), (-5, 4, 23), (-12, -1, 21.5), (-16.4, -3, 13)], 16), 4.0, 2.4))
        for P_, w in (([(-4, 7, 16), (-6, 1, 22.5), (-1, -6, 24), (6, -9, 23.5)], 4.2), ([(3, 8, 16), (7, 4, 22.5), (12.5, 0, 23), (18, -3, 20)], 4.2), ([(0, 11, 14), (-4, 9, 21.5), (-11, 5, 22.5), (-17.5, 2, 19.5)], 4.2), 
                      ([(13, 4, 10), (18, 1, 9), (20, -2, 4), (20.5, -4, -2)], 3.2), ([(-13, 4, 10), (-18, 1, 9), (-20, -2, 4), (-20.5, -3, -3)], 3.2), ([(12, 12, 4), (16, 15, 2), (17.5, 15, -3), (19, 14, -6)], 3.2), ([(-12, 12, 4), (-16, 15, 2), (-17.5, 15, -3), (-19, 14, -6)], 3.2)): M.append((bez4(P_, 14), w, 2.1, .7))
    else:
        nuca = np.array([0, 18.6, -4.0]); ris = lambda s: np.array([2.5 - 2.5 * s, -11 + 20 * s, 16.4 + 3.4 * np.sin(np.pi * (.25 + .6 * s))])      # risca do cabelo, um pouco para o lado
        for g in (1, -1):
            for s, zz, w in ((.02, -5, 4.6), (.22, -1, 4.8), (.42, 3.5, 4.8), (.62, 8, 4.8), (.82, 12, 4.6)):      # da risca para a trança, contornando a cabeça
                a = ris(s); M.append((bez4([a, a + (g * 10, 0, 2.2), (g * (19.5 - 4 * s), 4 + 9 * s, zz), nuca + (g * 1.6, -.6, (zz + 5) * .28)], 20), w, 2.4))
            M.append((bez4([(g * 10, -4, 11), (g * 18, -2, 3), (g * 17, 10, -10), nuca + (g * 1, -.5, -3)], 16), 4.4, 2.2))
        M.append((bez4([(0, 6, 19.5), (0, 15, 21), (0, 21.5, 10), nuca], 18), 5.4, 2.3))
        r = (2.5, -7, 18.0)
        M += [(bez4([r, (10, -11, 18.6), (17.2, -12.5, 6), (13.4, -13.6, -12)], 20), 3.4, 2.0), (bez4([r, (-9, -11.5, 19.4), (-17.6, -12.5, 7), (-13.8, -13.2, -15)], 20), 3.6, 2.0),
              (bez4([r, (8, -13, 19.8), (15, -15.2, 13), (12.6, -15.8, 1.5)], 18), 3.7, 2.1), (bez4([r, (-3, -13.5, 20.2), (-11, -17.0, 15), (-11.8, -16.4, 2.6)], 18), 4.1, 2.2), (bez4([r, (-1, -13, 20.2), (-6, -17.4, 17), (-5.8, -17.6, 6.6)], 16), 3.3, 2.0)]
    return M
def cabelo(id):
    c = PAL[id]; hz = 161.; rg = np.random.default_rng(9); V, T, C, G = [], [], [], []; n = 0; fem = id == 'hero-f'
    for k, (p, w, th, *ra) in enumerate(mechas(id)):
        v_, t_, u, lado = cacho(p, w, th, raiz=ra[0] if ra else .55); V.append(v_); T.append(t_ + n); n += len(v_); z = v_[:, 2]; cor = np.broadcast_to(H(c['cab']).astype(float), (len(u), 3)) * rg.uniform(.92, 1.08)
        fio = .5 + .5 * np.sin(lado * 7 + k); cor = mix(cor, H(c['cab2']), (.62 if not fem else .70) * np.exp(-((u - .42) / .17) ** 2) * ss(-9, 8, z) * (.65 + .35 * fio)); cor = mix(cor, H(c['cab3']), (.45 if not fem else .06) * ss(.20, .0, u) + (.28 if not fem else .16) * ss(.72, 1, u) + (.30 if not fem else .06) * ss(.55, 1, np.abs(lado)) * (lado > 0) + .40 * ss(2, -14, z) * (not fem)); C.append(cor); G.append(np.full(len(u), k + 1))
    t = lambda p: np.maximum(elip(p, (0, 2.4, hz + 4.2), (14.9, 16.1, 15.4)), np.maximum(-(p[..., 2] - hz + 9) , ((-3.0 - p[..., 1]) * .8 - (p[..., 2] - hz - 9)) * .7))
    b = esculpe('cabelo', t, (-18, -18, hz - 12), (18, 21, hz + 22), .8, H(c['cab3']) if not fem else H(c['cab']) * .97, 'cabeca', .05, 'cabelo'); nb = len(b.V)
    P = Peca('cabelo', np.concatenate([b.V] + [v_ + v(0, 0, hz) for v_ in V]), np.concatenate([b.T] + [q + nb for q in T]), np.concatenate([b.cor] + C).clip(0, 1), 'cabeca', .05, 'cabelo'); P.grupo = np.concatenate([np.zeros(nb, int)] + G).astype(int)
    P.cor = np.concatenate([b.cor] + C).clip(0, 1).astype('f4'); d = np.linalg.norm(P.V - v(0, 2, hz + 3), axis=1); P.prende('cabeca', 'mecha', .6 * ss(17, 27, d)); return P
def cabeca(id):
    q = [rosto(id), cabelo(id)]; encolhe(q, (0, 1, 143), .80 if id == 'hero-m' else .79); return q

# ------------------------------------------------------------ mãos, cachecol e acertos na roupa de viajante
def mao(id, lado, c, zw, ox, oy):
    """punho de luva: palma arredondada, quatro dedos fechados e polegar por cima. O cabo passa pelo eixo Y."""
    x0 = lado * ox; s = lado; z = zw - 6.2; k = 1 if id == 'hero-m' else .9
    def palma(p): return sune(2, elip(p, (x0 + s * 1.2, oy, z + .4), (3.2 * k, 4.9 * k, 4.9 * k)), cone(p, (x0, oy, zw + 1.5), (x0, oy, z + 3), 3.9 * k, 3.7 * k))
    ps = [(palma, None)]
    for i in range(4):
        y = oy + (-3.9 + i * 2.55) * k; r = (1.55, 1.65, 1.6, 1.4)[i] * k
        ps.append((lambda p, y=y, r=r: sune(.5, cone(p, (x0 + s * 2.2, y, z - 3.2), (x0 - s * 1.2, y, z - 4.9), r, r), cone(p, (x0 - s * 1.2, y, z - 4.9), (x0 - s * 3.4, y, z - 2.2), r, r * .95), cone(p, (x0 - s * 3.4, y, z - 2.2), (x0 - s * 2.4, y, z + .6), r * .95, r * .85)), i))
    ps.append((lambda p: sune(.5, cone(p, (x0 - s * .6, oy - 4.2 * k, z + 3), (x0 - s * 3.6, oy - 4.6 * k, z + 1.0), 1.7 * k, 1.6 * k), cone(p, (x0 - s * 3.6, oy - 4.6 * k, z + 1.0), (x0 - s * 4.0, oy - 2.2 * k, z - 1.4), 1.6 * k, 1.35 * k)), 9))
    V, T, C, G, n = [], [], [], [], 0; lu = H(c['luva']) * .86
    for j, (f, q) in enumerate(ps):
        m = esculpe('maoL' if lado > 0 else 'maoR', f, (x0 - 9, oy - 9, z - 9), (x0 + 9, oy + 9, zw + 4), .45, lu, 'maoL' if lado > 0 else 'maoR', .12, 'mao'); V.append(m.V); T.append(m.T + n); n += len(m.V); G.append(np.full(len(m.V), 0 if q is None else 1)); C.append(np.broadcast_to(lu * (1.0 if q is None else 1.10), m.V.shape))
    nm = 'maoL' if lado > 0 else 'maoR'; P = Peca(nm, np.concatenate(V), np.concatenate(T), np.concatenate(C).clip(0, 1), nm, .12, 'mao'); P.cor = np.concatenate(C).clip(0, 1).astype('f4'); P.grupo = np.concatenate(G); return P
def cachecol(id, c):
    """duas voltas de pano grosso, com dobras em diagonal, e o nó com a ponta caída"""
    k = 1 if id == 'hero-m' else .88; out = []
    def volta(nome, ce, R0, r0, ax, esc, n, tor, fo):
        def f(p):
            q = p - v(*ce); a = np.arctan2(q[..., 1], q[..., 0]); rr = np.hypot(q[..., 0], q[..., 1]) - R0; th = np.arctan2(q[..., 2] - q[..., 1] * ax[1], rr); w = a * n + th * tor + .6 * np.sin(a * 2 + fo); d = toro(p, ce, R0, r0, 1.0, ax, esc)
            return (d - .85 * (np.abs(np.sin(w * .5)) ** .7 - .55)) * .8
        m = esculpe(nome, f, (-26, -25, 122), (26, 26, 153), .6, H(c['capa']), 'peito', .02, 'capa')
        q = m.V - v(*ce); a = np.arctan2(q[:, 1], q[:, 0]); th = np.arctan2(q[:, 2] - q[:, 1] * ax[1], np.hypot(q[:, 0], q[:, 1]) - R0); w = a * n + th * tor + .6 * np.sin(a * 2 + fo)
        m.cor = (m.cor * (.80 + .34 * np.abs(np.sin(w * .5)) ** .6)[:, None]).clip(0, 1).astype('f4'); return m
    out.append(volta('cachecol2', (0, .6, 136.4), 15.2 * k, 4.3, (.10, .20, 1), (1.10, 1), 5, 1.6, .5)); out.append(volta('cachecol1', (0, 1.0, 141.6), 11.6 * k, 4.0, (-.10, .26, 1), (1.05, 1), 4, -1.5, 2.)); return out
def veste_nova(id, ps, c, sk):
    zw = sk.ombz - sk.bra - sk.ante; ox, oy = sk.ombx, sk.omby; ps = [p for p in ps if p.nome not in ('capuz', 'maoL', 'maoR')]; ze = sk.ombz - sk.bra
    for p in ps:
        if p.nome in ('mangaL', 'mangaR'):      # a manga some por dentro do braçal
            x0 = ox if p.nome[-1] == 'L' else -ox; t = ss(ze - 2, ze - 5, p.V[:, 2])[:, None]; e = v(x0, oy, 0); q = p.V - e; q[:, :2] *= 1 - .22 * t; p.V = (q + e).astype('f4')
        if p.nome == 'broche': p.V = (p.V + v(-1.5, -4.2, -4.0)).astype('f4')
    return ps + cachecol(id, c)
