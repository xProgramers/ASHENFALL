"""Goblin (volumes esculpidos, pintura e panos) e a porta de entrada `constroi`. O herói fica em heroi.py."""
import numpy as np
from escultura import *
from esqueleto import Esqueleto
from pano import Pano
from tipos import GENTE, rig

def troca(b): return b[:-1] + 'R' if b.endswith('L') else b
def nzv(a): a = np.array(a, F); return a / np.linalg.norm(a)
def encolhe(pecas, piv, k):
    for p in pecas: p.V = ((p.V - v(*piv)) * k + v(*piv)).astype(F)

# ------------------------------------------------------------------ goblin
def goblin():
    H = hexc; pc = []
    sk = Esqueleto(hipx=9, hipz=42, coxa=20, canela=17, torn=7, cinz=48, ombx=20, omby=-2, ombz=75, bra=22, ante=22, mao=8, pescz=80, pescy=-6, passo_larg=11, bola=12)
    pele, pele2, esc = H('#7e9a45'), H('#c0c574'), H('#4a6236')
    hz, hy = 88., -13.
    C = lambda *a: (a[0], a[1] + hy, a[2] + hz)
    def rosto(p):
        d = sune(6, elip(p, C(0, 3, 4), (16.5, 15, 13)), elip(p, C(0, -4, -6), (13.5, 11, 8.5)))
        d = sune(4, d, cone(p, C(-8, -9, 4.5), C(8, -9, 4.5), 4.4, 4.4), esfera(p, C(0, -12, -11), 4.2))
        d = ssub(2.5, d, elip(p, C(6.4, -15.5, -.6), (4.6, 4, 3.4))); d = ssub(2.5, d, elip(p, C(-6.4, -15.5, -.6), (4.6, 4, 3.4)))
        d = sune(2.5, d, cone(p, C(0, -12, 2.5), C(0, -21, -3), 2.6, 3.6), esfera(p, C(0, -24, -6.2), 2.6)); d = sune(1.2, d, esfera(p, C(3.2, -18.5, -4.6), 2.2), esfera(p, C(-3.2, -18.5, -4.6), 2.2))
        d = ssub(1, d, cone(p, C(-8, -13.5, -8.0), C(8, -13.5, -8.0), .9, .9))
        d = sune(4, d, cone(p, (0, -2, 72), C(0, 4, -4), 8, 8)); return d
    f = esculpe('rosto', rosto, (-21, -42, 66), (21, 8, 108), .6, pele, 'cabeca', .12, 'pele')
    def pinta(V, cor):
        x, y, z = V[:, 0], V[:, 1] - hy, V[:, 2] - hz; ax = np.abs(x); fr = y < -6
        cor = mix(cor, pele2, .7 * ss(-5, -11, z) * fr); cor = mix(cor, H('#c9763f'), .45 * ss(-17, -23, y))
        cor = mix(cor, esc, .55 * ss(6, 16, z + .3 * ruido(V, 4) * 6) + .28 * (ruido(V, 3.4) > .45))
        frn = (y > -17.6) & fr & (ax > 2.4); fr0, fr = fr, frn; ex, ez = ax - 6.4, z + .6; el = (ex / 4.3) ** 2 + ((ez + .15 * ex) / 3.0) ** 2
        cor = mix(cor, H('#2a2418'), ss(1.9, 1.3, el) * fr)
        cor = mix(cor, H('#ffd23f'), ss(1.1, .85, el) * fr); cor = mix(cor, H('#ff8f1f'), ss(.6, .2, el) * .6 * fr)
        cor = mix(cor, H('#241208'), ss(1.2, .8, (((ax - 5.6) / 1.1) ** 2 + (ez / 2.3) ** 2)) * fr)
        fr = fr0; cor = mix(cor, H('#2e2b17'), ss(1.5, .7, np.abs(z - 4.2 - (ax - 6) * .45)) * (ax > 1.5) * (ax < 12) * fr)
        cor = mix(cor, H('#3a1a18'), ss(1.6, .9, np.abs(z + 8.0 - .02 * ax ** 2)) * (ax < 9.2) * (y < -9))
        return cor * (1 + .06 * ruido(V, 5, 2))[:, None]
    f.pinta(pinta); f.brilho = np.where((((np.abs(f.V[:, 0]) - 6.4) / 4.3) ** 2 + ((f.V[:, 2] - hz + .6) / 3.0) ** 2 < 1) & (f.V[:, 1] < hy - 6) & (f.V[:, 1] > hy - 17.6) & (np.abs(f.V[:, 0]) > 2.4) & (f.cor[:, 0] > .7), 1.35, f.brilho).astype(F); pc.append(f)
    # dentes
    dn = esculpe('dentes', lambda p: une(cone(p, C(4.6, -14.6, -9.4), C(5.4, -16, -3.6), 1.8, .5), cone(p, C(-5.2, -14.4, -9.4), C(-6.2, -15.6, -4.4), 1.7, .5), cone(p, C(1.2, -15.6, -9), C(1.2, -16.4, -6.4), 1.1, .5), cone(p, C(-2, -15.6, -9), C(-2, -16.4, -6.6), 1.1, .5)), C(-9, -20, -13), C(9, -10, 0), .45, H('#efe2b8'), 'cabeca', .2, 'dente'); pc.append(dn)
    # orelhas enormes, com rasgo e argola
    def orelha(p):
        q = p - v(*C(13, 3, 1)); t = np.clip(q @ nzv((1, .28, .32)) / 31, 0, 1)
        d = mecha(p, C(12, 3, 1), C(26, 7, 7), C(43, 13, 10), 6.6, .6, 9, barriga=.55)
        n = nzv((-.18, .92, -.35)); e = np.abs((p - v(*C(13, 3, 1))) @ n) - (2.6 - 1.4 * t)
        d = np.maximum(d, e * .8); d = ssub(1.4, d, mecha(p, C(14, -.5, 1), C(26, 3.2, 7), C(38, 9, 9.4), 3.6, .3, 8))
        return np.maximum(d, -esfera(p, C(31, 8, 1.6), 3.0))
    o = esculpe('orelhaL', orelha, (9, -20, 78), (60, 8, 112), .65, pele, 'orelhaL', .08, 'orelha')
    def po(V, cor):
        q = np.linalg.norm(V[:, None] - bez(C(14, -.5, 1), C(26, 3.2, 7), C(38, 9, 9.4), 12)[None], axis=2).min(1)
        return mix(cor, H('#c96f4a'), .8 * ss(4.4, 2.6, q)) * (.9 + .008 * (V[:, 0] - 12))[:, None]
    o.pinta(po); o.prende('cabeca', 'orelhaL', ss(12, 22, o.V[:, 0])); pc += [o]; oR = o.espelha('orelhaR', troca); pc.append(oR)
    ar = esculpe('argola', lambda p: toro(p, C(-36, 9.5, 2.6), 3.2, .95, 1, (0, 1, 0)), (-42, -10, 82), (-30, 2, 98), .45, H('#e0b04e'), 'orelhaR', .9, 'ouro'); pc.append(ar)
    # cabelo: moicano ralo de tufos
    T = [((0, -8, 14), (0, -13, 23), (3, -8, 28), 2.8), ((0, -2, 16), (0, -4, 27), (-3, 3, 31), 3.0), ((0, 5, 16), (0, 8, 26), (3, 14, 27), 3.0), ((0, 11, 12), (0, 18, 20), (-2, 24, 17), 2.8), ((0, 14, 7), (0, 22, 9), (1, 27, 4), 2.6)]
    ca = esculpe('cabelo', lambda p: sune(1, *[mecha(p, C(*a), C(*b), C(*c), r, .3) for a, b, c, r in T]), (-9, -32, 90), (9, 20, 122), .6, H('#3a2a2c'), 'cabeca', .3, 'cabelo').grad(98, 118, .8, 1.5)
    ca.prende('cabeca', 'mecha', ss(104, 114, ca.V[:, 2])); pc.append(ca)
    # tronco corcunda
    def tr(p):
        d = sune(9, elip(p, (0, 4, 68), (19, 15, 15)), elip(p, (0, -3, 54), (16, 14.5, 12))); return sune(6, d, cone(p, (-16, -1, 75), (16, -1, 75), 7.5, 7.5))
    lat = lambda V: ss(50, 66, V[:, 2]); lo, hi = (-30, -22, 36), (30, 24, 90)
    t = esculpe('tronco', tr, lo, hi, .8, pele, 'pelvis', .1, 'pele_t').grad(44, 84, .74, 1.1); t.prende('pelvis', 'peito', lat(t.V))
    t.pinta(lambda V, c: mix(c, pele2, .7 * ss(-6, -14, V[:, 1]) * ss(13, 6, np.abs(V[:, 0])))); t.pinta(lambda V, c: mix(c, esc, .55 * (ruido(V, 4.4) > .4) * (V[:, 1] > -4))); pc.append(t)
    def colete(p):
        borda = 1.6 * ruido(p, 5); x, y, z = p[..., 0], p[..., 1], p[..., 2]
        ab = np.where(y < 0, 7.5 + (76 - z) * .10 + borda - np.abs(x), -9); d = np.maximum(tr(p) - 1.9, ab)
        return np.maximum(d, (47 + borda) - z)
    cv = esculpe('colete', colete, lo, hi, .75, H('#7b4e33'), 'pelvis', .08, 'colete').grad(46, 84, .68, 1.12, .12, 5); cv.prende('pelvis', 'peito', lat(cv.V)); pc.append(cv)
    pel = esculpe('pele_animal', lambda p: sune(1.2, *[mecha(p, (np.cos(a) * 12, 1 + np.sin(a) * 9, 81), (np.cos(a) * 21, 1 + np.sin(a) * 16, 84), (np.cos(a + .12) * (25 + 3 * np.sin(i * 5)), 1 + np.sin(a + .12) * 20, 70 + 3 * np.sin(i * 7)), 4.6, .4) for i, a in enumerate(np.linspace(-.35, np.pi + .35, 15))]), (-33, -14, 60), (33, 28, 94), .75, H('#a3937c'), 'peito', .05, 'pelo').grad(66, 88, .62, 1.15, .14, 3); pc.append(pel)
    ci = esculpe('corda', lambda p: np.maximum(tr(p) - 2.8 - .5 * np.sin((np.arctan2(p[..., 1], p[..., 0]) * 9 + p[..., 2] * .9)), np.abs(p[..., 2] - 47.5) - 2.6), lo, hi, .7, H('#c9a56a'), 'pelvis', .05).grad(44, 51, .75, 1.1); pc.append(ci)
    # colar de ossos
    def colar(p):
        d = 9e9
        for i, a in enumerate(np.linspace(-2.5, -.64, 6)):
            x, y = np.cos(a) * 15, np.sin(a) * 12 + 1; d = np.minimum(d, cone(p, (x, y - 1.5, 74 - 5 * (1 - abs(np.cos(a)))), (x * 1.02, y - 3.5, 67 - 5 * (1 - abs(np.cos(a)))), 1.9, .6))
        return d
    pc.append(esculpe('colar', colar, (-20, -20, 56), (20, 0, 80), .55, H('#eadfc0'), 'peito', .15).grad(60, 76, .8, 1.05))
    hx = sk.hipx
    pr = esculpe('pernaL', lambda p: sune(4, cone(p, (hx, 0, 43), (hx, 0, 22), 8.6, 5.8), cone(p, (hx, 0, 22), (hx, 0, 7), 6.0, 4.6)), (-3, -12, 2), (22, 12, 54), .8, pele, 'coxaL', .08, 'perna').grad(4, 40, .74, 1.05)
    pr.pinta(lambda V, c: mix(c, H('#8a7152') * (.9 + .15 * np.sin(V[:, 2:3] * 1.9 + V[:, :1] * .4)), ss(17.5, 16.5, V[:, 2])))
    pr.prende('coxaL', 'canelaL', ss(26, 17, pr.V[:, 2])); pc += [pr, pr.espelha('pernaR', troca)]
    def pe(p):
        d = sune(3, cone(p, (hx, 3, 5), (hx, -8, 4.4), 5.2, 5.2), esfera(p, (hx, 0, 8), 5))
        for i in (-1, 0, 1): d = sune(1.3, d, cone(p, (hx + i * 3.2, -10, 4), (hx + i * 5.0, -18 + abs(i) * 1.5, 3), 3.2, 2.4))
        return np.maximum(d, -p[..., 2])
    pp = esculpe('peL', pe, (-4, -24, -1), (22, 11, 15), .6, pele, 'peL', .08, 'pe').grad(0, 12, .78, 1.05)
    pp.pinta(lambda V, c: mix(c, H('#4a3a28'), ss(-17.6, -18.6, V[:, 1]))); pc += [pp, pp.espelha('peR', troca)]
    ox, oy, oz = sk.ombx, sk.omby, sk.ombz; ze = oz - sk.bra; zw = ze - sk.ante
    def bra(p): return sune(4, elip(p, (ox, oy, oz), (9, 9, 8.6)), cone(p, (ox, oy, oz - 3), (ox, oy, ze), 7, 5), cone(p, (ox, oy, ze), (ox, oy, ze - 9), 5.4, 7), cone(p, (ox, oy, ze - 9), (ox, oy, zw), 7, 4.8))
    b = esculpe('bracoL', bra, (ox - 12, -14, zw - 6), (ox + 12, 10, oz + 11), .8, pele, 'bracoL', .1, 'braco').grad(zw, oz + 6, .8, 1.08)
    b.pinta(lambda V, c: mix(c, H('#8a7152') * (.88 + .17 * np.sin(V[:, 2:3] * 1.7 + V[:, :1] * .5)), ss(zw + 13, zw + 12, V[:, 2]) * ss(zw + 0, zw + 1, V[:, 2])))
    b.prende('bracoL', 'antebL', ss(ze + 5, ze - 5, b.V[:, 2])); pc += [b, b.espelha('bracoR', troca)]
    def mao(p, x, fechada):
        s = np.sign(x); z = zw - 7; d = caixa(p, (x, oy, z), (4.2, 5.8, 5.6), 3)
        for i in range(3):
            y = oy - 4.4 + i * 4.2
            if fechada: d = sune(.8, d, cone(p, (x + s * 1.5, y, z - 5), (x - s * 4, y, z - 4), 2.5, 2.2))
            else: d = sune(.8, d, cone(p, (x, y, z - 4), (x - s * 2.5, y * 1.35 + .6, z - 12), 2.5, 1.5))
        return sune(1, d, cone(p, (x - s * 3, oy - 5, z + 3), (x - s * 4.5, oy - 8, z - 3), 2.4, 1.7))
    garra = lambda V, c: mix(c, H('#4a3a28'), ss(zw - 17.6, zw - 18.4, V[:, 2]))
    pc.append(esculpe('maoL', lambda p: mao(p, ox, False), (ox - 11, -16, zw - 22), (ox + 11, 12, zw + 3), .6, pele, 'maoL', .1, 'mao').grad(zw - 18, zw, .85, 1.08).pinta(garra))
    pc.append(esculpe('maoR', lambda p: mao(p, -ox, True), (-ox - 11, -16, zw - 18), (-ox + 11, 12, zw + 3), .6, pele, 'maoR', .1, 'mao').grad(zw - 14, zw, .85, 1.08))
    # clava de osso e ferro, nas costas da mão -> -Y
    x0, y0, z0 = -ox, oy, zw - 8; P = lambda *a: (a[0] + x0, a[1] + y0, a[2] + z0)
    def clava(p):
        d = sune(3, cone(p, P(0, 12, 0), P(0, -18, .5), 2.4, 3.2), cone(p, P(0, -18, .5), P(.6, -46, -1), 3.8, 8.6)); return d + .5 * ruido(p, 5)
    cl = esculpe('clava', clava, (x0 - 13, y0 - 60, z0 - 13), (x0 + 13, y0 + 17, z0 + 13), .7, H('#8a6039'), 'maoR', .06, 'madeira')
    cl.pinta(lambda V, c: c * (.92 + .16 * np.sin(np.arctan2(V[:, 2] - z0, V[:, 0] - x0) * 7 + V[:, 1] * .12) + .10 * ruido(V, 3))[:, None]); cl.pinta(lambda V, c: mix(c, c * v(.62, .6, .7), ss(y0 - 14, y0 - 4, V[:, 1]))); pc.append(cl)
    def ferro(p):
        d = np.maximum(clava(p) - 1.3, np.abs(p[..., 1] - (y0 - 33)) - 2.6)
        for yy, n in ((-39, 4), (-27, 4), (-46, 5)):
            for i in range(n):
                a = i * 2 * np.pi / n + yy; r = 7.6 if yy < -30 else 5.4; d = np.minimum(d, cone(p, P(np.cos(a) * r, yy, np.sin(a) * r), P(np.cos(a) * (r + 6.6), yy - 1.5, np.sin(a) * (r + 6.6)), 2.1, .4))
        return d
    pc.append(esculpe('ferro', ferro, (x0 - 18, y0 - 56, z0 - 18), (x0 + 18, y0 - 18, z0 + 18), .6, H('#99a0a8'), 'maoR', .75, 'metal').pinta(lambda V, c: mix(c, H('#8f5a3a'), .55 * (ruido(V, 3) > .25))))
    ag = np.linspace(0, 2 * np.pi, 20, endpoint=False)
    def tanga(a, w):
        L = 13 + 9 * np.abs(np.sin(a)) ** 3 + 2.5 * np.sin(a * 5 + 1); k = 1 + .06 * w * np.cos(a * 6)
        return np.array([(17 + 5 * w) * np.cos(a) * k, (15.5 + 6 * w) * np.sin(a) * k - 1, 46.5 - L * w])
    rs = np.array([[tanga(a, w) for w in np.linspace(0, 1, 5)] for a in ag])
    def cs(uv, V):
        a = uv[:, 0] * 2 * np.pi; w = uv[:, 1]; c = H('#6d3f3a')[None] * (1.05 - .3 * w + .12 * np.cos(a * 6) * w + .12 * ruido(V, 5))[:, None]
        return mix(c, H('#3c2a2c'), .7 * ss(.7, 1, w + .1 * ruido(V, 3)))
    panos = [Pano('tanga', rs, 'pelvis', cs, anel=True, puxa=[0, .09, .05, .035, .025], arrasto=3, vento=.7, mat='tanga')]
    cols = []
    for L, g in (('L', 1), ('R', -1)):
        cols += [('coxa' + L, (g * hx, 0, 41), 'canela' + L, (g * hx, 0, 22), 9.2, 7), ('canela' + L, (g * hx, 0, 22), 'pe' + L, (g * hx, 0, 9), 7, 6)]
    return dict(id='goblin', sk=sk, pecas=pc, panos=panos, arma=None, cols=cols)

def constroi(id):
    if id == 'goblin': return goblin()
    if rig(id) == 'bicho':
        import bichos
        return bichos.MODELOS[id]()
    if id in GENTE:
        import gente
        return gente.constroi(id)
    from heroi import heroi
    return heroi(id)
