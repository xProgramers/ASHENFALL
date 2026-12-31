"""Herói e heroína: mesma roupa de viajante, cabelo, rosto e silhueta próprios. 1 unidade ~ 1 px (ver CAMERAS em render3d)."""
import numpy as np
from escultura import *
from esqueleto import Esqueleto
from pano import Pano
from modelos import troca, nzv, encolhe

ROUPA = dict(tunica='#69864a', tunica2='#46602f', barra='#d9c798', camisa='#e4d9bd', couro='#8a5a38', couro2='#5d3a26', couro3='#a87248', calca='#57493a',
             bota='#74492e', bota2='#96643f', faixa_b='#8d6444', ouro='#dcb455', capa='#4a7480', capa2='#2e5060', luva='#69442c', saco='#a58c63', metal='#8d9bae')
CORES = {
    'hero-m': dict(ROUPA, pele='#e8b48c', rubor='#d0806a', cabelo='#70452c', cabelo2='#ad7850', olho='#5a3a22', testeira='#a8905f'),
    'hero-f': dict(ROUPA, pele='#efc09c', rubor='#d97f6e', cabelo='#b9803f', cabelo2='#efc981', olho='#4c7a44', testeira='#7d4a3a'),
}

def fios(fem):
    """mechas (raiz, meio, ponta, raio na raiz, raio na ponta) em camadas que saem do topo da cabeça"""
    rg = np.random.default_rng(11 if not fem else 5); M = []; topo = np.array([1.5, 3.5, 17.0])
    def sup(az, z, k=1.0):  # ponto na superfície do crânio; az 0 = nuca, 180 = testa
        q = np.sqrt(max(0, 1 - ((z - 4) / 16.5) ** 2)); a = np.radians(az); return np.array([np.sin(a) * 15.6 * q * k, 2.6 + np.cos(a) * 16.6 * q * k, z])
    def anel(n, z_meio, z_ponta, r, abre, faixa, desl=0, sorte=1.0):
        for i in range(n):
            az = faixa[0] + (faixa[1] - faixa[0]) * (i + .5) / n + rg.uniform(-6, 6) + desl; dz = rg.uniform(-2, 2) * sorte
            m = sup(az, z_meio + dz * .5, 1.17); p = sup(az + rg.uniform(-9, 9), z_ponta + dz, 1.0); fora = np.array([np.sin(np.radians(az)), np.cos(np.radians(az)), 0])
            p = p + fora * (abre + rg.uniform(-.8, 1.4)); M.append((tuple(topo + (sup(az, 15) - topo) * .35), tuple(m), tuple(p), r * rg.uniform(.88, 1.12), .25))
    if not fem:
        anel(10, 1, -14.5, 3.1, 2.2, (-78, 78)); anel(11, 7, -7, 3.0, 5.4, (-98, 98), 5); anel(10, 13, 1.5, 3.0, 6.6, (-112, 112)); anel(8, 18, 10, 3.0, 7.0, (-125, 125), 9)
        M += [((3, -3, 19), (9, -15, 21), (15.4, -16.0, 8.5), 2.9, .2), ((3, -4, 19), (7, -19, 19.5), (9.4, -19.6, 5.6), 2.6, .2), ((2, -4, 19), (3, -20, 20), (3.4, -20.2, 12), 2.2, .2),
              ((1, -4, 19), (-3.5, -20, 20), (-5.0, -20.0, 10.5), 2.4, .2), ((0, -4, 19), (-9, -18, 19), (-11.6, -17.6, 5.4), 2.7, .2), ((0, -2, 19), (-15, -11, 17), (-18.4, -12.0, 7.5), 2.8, .2), ((5, 0, 18), (16, -7, 16), (20, -8, 7.0), 2.8, .2),
              ((0, 3, 18), (-4, 0, 26), (-10, -5, 25.5), 2.7, .2), ((3, 4, 18), (6, 5, 26), (13, 4, 24), 2.7, .2), ((0, 6, 18), (2, 12, 25), (-3, 19, 23), 2.7, .2),
              ((13, -1, 4), (16.6, -4, 0), (14.6, -6.5, -7), 2.1, .2), ((-13, -1, 4), (-16.6, -4, 0), (-14.6, -6.5, -7.5), 2.1, .2)]
    else:
        nuca = np.array([0, 17.5, 1.5])     # tudo é puxado para o prendedor
        for az in (-150, -122, -96, -70, -44, -18, 10, 38, 66, 94, 120, 146):
            a = sup(az, 13 if abs(az) > 100 else (5 if abs(az) > 55 else -7), .98); m = sup(az * .62, 10 if abs(az) > 100 else 4, 1.09); M.append((tuple(a), tuple(m), tuple(nuca), 3.0, 2.0))
        M += [((-3, -7, 18), (4, -19.5, 19.5), (12.6, -17, 5), 3.3, .25), ((-3, -7, 18), (-1, -20, 18.5), (4.6, -20.2, 6.6), 2.7, .25), ((-4, -7, 18), (-9, -18, 17.5), (-12.4, -16.2, 4), 3.0, .25),
              ((11, -8, 13), (17.8, -11, 2), (13.6, -12.6, -15), 2.5, .2), ((-11, -8, 13), (-17.8, -11, 2), (-13.8, -12.2, -18), 2.6, .2), ((13, -4, 9), (17.6, -5, -2), (15.4, -4, -11), 2.4, .2), ((-13, -4, 9), (-17.6, -5, -2), (-15.4, -4, -10), 2.4, .2)]
    return M

def cabeca(c, fem, hz):
    e = []; C = lambda *a: (a[0], a[1], a[2] + hz)
    def rosto(p):
        d = sune(6, elip(p, C(0, 1.5, 3), (14.2, 15.4, 15.5)), elip(p, C(0, -3.2, -8), (10.6 if not fem else 9.3, 11, 11)))
        d = sune(4, d, esfera(p, C(0, -9.8, -16.0 if not fem else -15.4), 3.7 if not fem else 2.3))
        if not fem: d = sune(4, d, cone(p, C(9.0, -1, -11), C(4, -8, -15.5), 2.6, 2.6), cone(p, C(-9.0, -1, -11), C(-4, -8, -15.5), 2.6, 2.6))
        for g in (1, -1): d = ssub(3, d, elip(p, C(g * 5.6, -16.6, -2), (4.0, 3, 3.2)))
        d = sune(2.0, d, cone(p, C(0, -14.4, 1), C(0, -17.6, -5.6), .9, 1.6 if not fem else 1.2))
        for g in (1, -1): d = sune(1.5, d, elip(p, C(g * 14.4, 2.5, -3), (2.1, 3.8, 5.0)))
        return sune(3, d, cone(p, (0, 2, hz - 30), (0, 1, hz - 6), 7.4 if not fem else 5.9, 6.9 if not fem else 5.5))
    f = esculpe('rosto', rosto, (-19, -21, hz - 30), (19, 19, hz + 20), .55, hexc(c['pele']), 'cabeca', .08, 'pele'); rub = hexc(c['rubor'])
    def pinta(V, cor):
        x, y, z = V[:, 0], V[:, 1], V[:, 2] - hz; fr = y < -5; ax = np.abs(x); esc = v(.80, .66, .64)
        cor = mix(cor, rub, (.22 if not fem else .34) * np.exp(-(((ax - 7.6) / 3.6) ** 2 + ((z + 7) / 2.6) ** 2)) * fr)
        cor = mix(cor, cor * esc, .55 * np.exp(-(((ax - 1.9) / 1.0) ** 2 + ((z + 2.4) / 4.5) ** 2)) * fr)          # lados do nariz
        cor = mix(cor, cor * esc, .55 * np.exp(-((x / 2.6) ** 2 + ((z + 7.6) / .9) ** 2)) * fr)                   # sob o nariz
        cor = mix(cor, cor * v(.76, .62, .64), .8 * ss(-13, -18, z) * (y > -12.5))
        cor = mix(cor, cor * esc, .55 * np.exp(-(((ax - 5.6) / 4.2) ** 2 + ((z - 1.6) / 1.5) ** 2)) * fr)
        ex, ez = ax - 5.6, z + 2.1; hw, hh = (2.9, 2.55) if not fem else (3.0, 2.95)
        el = (ex / hw) ** 2 + (ez / hh) ** 2; cor = mix(cor, v(.96, .93, .88), ss(1.15, .9, el) * fr); cor = mix(cor, v(.72, .66, .68), ss(.4, 2.0, ez) * (el < 1) * fr)
        ir = ((ax - 5.35) / 1.75) ** 2 + ((ez - .15) / 2.45) ** 2; cor = mix(cor, hexc(c['olho']) * 1.25, ss(1.15, .85, ir) * (el < 1.1) * fr)
        cor = mix(cor, hexc(c['olho']) * .28, ss(.62, .34, ir + (ez < -.7) * .4) * (el < 1.1) * fr)
        cor = mix(cor, v(1, 1, 1), ss(1.2, .7, ((x - np.sign(x) * 5.35 + .8) / .65) ** 2 + ((ez - 1.0) / .7) ** 2) * fr)
        lid = np.abs(ez - (hh * np.sqrt(np.clip(1 - (ex / (hw + .7)) ** 2, 0, 1)) + .1)); esp = .85 + (.3 if fem else 0); tin = v(.20, .11, .10)
        cor = mix(cor, tin, ss(esp + .35, esp - .35, lid) * (np.abs(ex) < hw + .5) * (ez > 0) * fr)
        if fem: cor = mix(cor, tin, ss(1.1, .6, np.abs(ez - .8 - (ex - 3) * .9)) * (ex > 2.4) * (ex < 4.4) * fr)
        br = np.abs(z - (3.7 if not fem else 4.0) - (ax - 5.5) * (.07 if not fem else .06) + ((ax - 6) / 5.5) ** 2 * 1.1)
        cor = mix(cor, hexc(c['cabelo']) * .52, ss(1.25 if not fem else .85, .5 if not fem else .3, br) * (ax > 2.0) * (ax < 9.8) * fr)
        bo = np.abs(z + 11.6 - np.maximum(ax - 1.2, 0) * .22); cor = mix(cor, v(.46, .19, .17), ss(.72, .3, bo) * (ax < 3.3) * fr)
        cor = mix(cor, v(.80, .42, .38) if fem else v(.80, .52, .43), (.7 if fem else .35) * ss(1.5, .5, np.abs(z + 12.7)) * (ax < 2.5) * fr)
        cor = mix(cor, cor * v(.84, .73, .70), .5 * ss(1.4, .4, np.abs(z + 14.3)) * (ax < 2.6) * fr)
        return cor
    e.append(f.pinta(pinta))
    # testeira: some sob a franja e fecha com nó atrás
    inc = lambda p: (p[..., 2] - hz) - 7.6 + (p[..., 1] - 2) * .10
    tt = esculpe('testeira', lambda p: une(np.maximum(elip(p, C(0, 1.7, 3), (15.7, 16.9, 16.7)) + .25 * np.sin(inc(p) * 3.1), np.abs(inc(p)) - 2.5), *([] if fem else [cone(p, C(-1, 18, 5), C(-4, 24, -6), 1.9, 1.3), cone(p, C(1, 18, 5), C(4, 23, -4), 1.9, 1.2)])),
                 (-20, -20, hz - 9), (20, 28, hz + 16), .5, hexc(c['testeira']), 'cabeca', .08, 'testeira')
    tt.pinta(lambda V, C_: C_ * (1 + .22 * np.sin(inc(V) * 3.1 + V[:, 0] * .5) + .08 * ruido(V, 2.5))[:, None]); e.append(tt)
    M = fios(fem)
    def casca(p):
        d = ssub(1.5, elip(p, C(0, 2.8, 4.5), (15.6, 16.2, 15.6)), caixa(p, C(0, -15, -8), (19, 14.2 if not fem else 12.4, 17.5), 3)); return np.maximum(d, -(p[..., 2] - (hz - 11)))
    def cab(p):
        d = casca(p)
        for a, b, cc, r0, r1 in M: d = sune(.7, d, mecha(p, C(*a), C(*b), C(*cc), r0, r1, 8, barriga=.18 if not fem else .15))
        return d
    h = esculpe('cabelo', cab, (-26, -27, hz - 24), (26, 32, hz + 32), .55, hexc(c['cabelo']), 'cabeca', .22, 'cabelo')
    def phair(V, cor):
        best = np.full(len(V), 9e9, F); tt_ = np.zeros(len(V), F); idm = np.zeros(len(V), int)
        for i, (a, b, cc, r0, r1) in enumerate(M):
            P = bez(C(*a), C(*b), C(*cc), 14); D = np.linalg.norm(V[:, None] - P[None], axis=2) / (r0 + 1); j = D.argmin(1); m = D[np.arange(len(V)), j]
            k = m < best; best[k] = m[k]; tt_[k] = j[k] / 13; idm[k] = i
        rr = np.random.default_rng(3).random(len(M))[idm]; cor = cor * (.80 + .36 * rr)[:, None]; z = V[:, 2] - hz
        cor = mix(cor, hexc(c['cabelo2']), .62 * np.exp(-((tt_ - .50) / .17) ** 2) * ss(-6, 6, z)); cor = mix(cor, cor * v(.60, .50, .56), .5 * ss(.25, 0, tt_))
        cor = mix(cor, cor * v(.62, .52, .58), .55 * ss(3, -14, z)); cor = mix(cor, cor * v(.66, .56, .60), .5 * ss(.62, .95, best))
        return cor * (1 + .10 * ruido(V * v(1, 1, .25), 1.5))[:, None]
    h.pinta(phair); dist = np.linalg.norm(h.V - v(0, 2, hz + 3), axis=1); h.prende('cabeca', 'mecha', .85 * ss(17, 27, dist)); e.append(h); return e

def heroi(id):
    c = CORES[id]; fem = c.get('fem', id == 'hero-f'); H = hexc; pc = []; K = 1 if not fem else .87
    sk = Esqueleto(hipx=8.3 if not fem else 8.0, hipz=88, coxa=41, canela=38, torn=9, cinz=99, ombx=19.5 if not fem else 17.0, omby=1.0, ombz=134, bra=27, ante=25, mao=7, pescz=143)
    pc += cabeca(c, fem, 161.); encolhe(pc, (0, 1, 143), .80 if not fem else .79)
    lat = lambda V: ss(100, 119, V[:, 2])
    def torso0(p):
        if not fem:
            d = sune(9, elip(p, (0, .5, 123.5), (17.6, 11.8, 16)), elip(p, (0, 0, 102), (13.6, 9.8, 16)))
            d = sune(5, d, cone(p, (-14, 1, 133), (14, 1, 133), 6.6, 6.6)); return sune(5, d, cone(p, (0, 1, 131), (0, 1, 141), 9, 7))
        d = sune(9, elip(p, (0, .8, 124), (14.8, 10.2, 15)), elip(p, (0, 0, 108), (10.8, 8.4, 12)), elip(p, (0, .5, 95), (14.8, 10.8, 9.5)))
        d = sune(4, d, elip(p, (5.2, -6.6, 122.5), (5.6, 5, 5.6)), elip(p, (-5.2, -6.6, 122.5), (5.6, 5, 5.6)))
        d = sune(5, d, cone(p, (-12, 1, 132.5), (12, 1, 132.5), 5.6, 5.6)); return sune(5, d, cone(p, (0, 1, 131), (0, 1, 140), 7.2, 5.8))
    def torso(p):
        return torso0(p) + .55 * np.sin(p[..., 0] * .6 + p[..., 2] * .30 * np.sign(p[..., 0]) + .4) * ss(118, 111, p[..., 2]) * ss(98, 104, p[..., 2])
    lo, hi = (-31, -22, 84), (31, 22, 147)
    t = esculpe('tunica', torso, lo, hi, .75, H(c['tunica']), 'pelvis', .02, 'tunica').grad(94, 134, .74, 1.12); t.prende('pelvis', 'peito', lat(t.V))
    def frente(V, C):   # carcela creme com alamares
        x, y, z = V.T; fr = y < -2; C = mix(C, H(c['barra']), ss(2.9, 2.4, np.abs(x)) * fr); C = mix(C, H(c['barra']) * .62, ss(.6, .3, np.abs(x)) * fr)
        al = np.min([np.abs(z - q) for q in (106.5, 113)], 0); return mix(C, H(c['couro2']), ss(1.15, .7, al) * (np.abs(x) < 4.6) * fr)
    t.pinta(frente); pc.append(t)
    def casca(nome, mask, cor, esp, z0, z1, br=.12, mat=None, passo=.65, base=torso0):
        q = esculpe(nome, lambda p: np.maximum(base(p) - esp, mask(p)), lo, hi, passo, H(cor), 'pelvis', br, mat or nome); q.prende('pelvis', 'peito', lat(q.V)); q.grad(z0, z1, .80, 1.10, .10, 5); pc.append(q); return q
    # peitoral de couro: dois painéis com cavas e costura
    zb = 113.5
    def mpeit(p):
        x, y, z = p[..., 0], p[..., 1], p[..., 2]; ax = np.abs(x)
        baixo = zb + .22 * ax - 1.6 * (y > 0) - z; vao = np.where(y < 0, 3.0 + (z - zb) * .10 - ax, -9); return np.maximum(np.maximum(baixo, vao), np.maximum(z - 136, ax - 17.5 * K))
    pt = casca('peitoral', mpeit, c['couro'], 1.5, 112, 134, .14, 'peitoral')
    def ppt(V, C):
        x, y, z = V.T; ax = np.abs(x); C = mix(C, H(c['couro2']), .8 * ss(1.5, .9, np.abs(z - zb - .22 * ax - 1.1)) ); C = mix(C, H(c['couro2']), .7 * ss(.7, .3, np.abs(ax - 9.5 * K - .03 * (z - zb))) * (y < 0))
        return mix(C, H(c['couro3']), .45 * np.exp(-(((ax - 8 * K) / 5) ** 2 + ((z - 126) / 5) ** 2)) * (y < 0))
    pt.pinta(ppt)
    # correias cruzadas: a do lado esquerdo sustenta a bolsa no quadril direito
    zc = 100.5
    n1, n2 = nzv((.60, 0, .80)), nzv((-.66, 0, .75)); pl = lambda p, n, z: (p - v(0, 0, z)) @ n
    casca('correia1', lambda p: np.maximum(np.abs(pl(p, n1 * v(-1, 1, 1), 119)) - 1.9, zc - 2 - p[..., 2]), c['couro2'], 2.6, 98, 136, .18, 'correia1')
    casca('correia2', lambda p: np.maximum(np.abs(pl(p, n2 * v(-1, 1, 1), 121)) - 1.9, zc + 6 - p[..., 2]), c['couro3'], 3.5, 98, 136, .2, 'correia2')
    def fivela(p, cx, cy, cz, w, hh, ang=0):
        R = np.array([[np.cos(ang), 0, -np.sin(ang)], [0, 1, 0], [np.sin(ang), 0, np.cos(ang)]]); return np.maximum(caixa(p, (cx, cy, cz), (w, 1.4, hh), 1, R), -caixa(p, (cx, cy, cz), (w - 1.6, 4, hh - 1.6), .5, R))
    yb = -11.7 if not fem else -10.9
    f1 = esculpe('fivela', lambda p: fivela(p, 0, yb - 1.6, zc, 4.6, 4.2), (-7, yb - 6, zc - 7), (7, yb + 4, zc + 7), .45, H(c['ouro']), 'pelvis', .75, 'ouro').grad(zc - 5, zc + 5, .8, 1.2); pc.append(f1)
    yf = -15.6 if not fem else -15.4
    f2 = esculpe('fivela2', lambda p: fivela(p, 5.4 * K, yf, 124.5, 3.0, 3.4, .72), (-1, yf - 5, 118), (13, yf + 6, 131), .45, H(c['ouro']), 'peito', .75, 'ouro').grad(120, 129, .8, 1.2); pc.append(f2)
    # cinto e segundo cinto caído
    casca('cinto', lambda p: np.abs(p[..., 2] - zc) - 3.3, c['couro'], 1.9, 96, 105, .16, 'cinto')
    ci2 = casca('cinto2', lambda p: np.abs(p[..., 2] - 93.5 - p[..., 0] * .22) - 1.8, c['couro2'], 3.6, 88, 99, .16, 'cinto2', base=lambda p: np.minimum(torso0(p), elip(p, (0, .5, 92), (15.6 if not fem else 15.4, 11.4, 14))))
    # ponta de cinto pendurada
    pc.append(esculpe('ponta', lambda p: une(caixa(p, (6.5, -14.6, 90), (1.9, .9, 7.5), .6), caixa(p, (6.5, -14.8, 82.6), (2.1, 1.2, 1.8), .6)), (2, -19, 78), (11, -11, 100), .5, H(c['couro']), 'pelvis', .15, 'ponta').pinta(lambda V, C: mix(C, H(c['ouro']), ss(84.6, 84, V[:, 2]))))
    # bolsa lateral (quadril direito) com aba, fivela, frasco e pergaminho
    B = (-19.5 * (1 if not fem else .95), .5, 86.0); R = lambda *a: (a[0] + B[0], a[1] + B[1], a[2] + B[2])
    def bolsa(p): return sune(1.2, caixa(p, B, (4.2, 7.4, 7.2), 2.4), caixa(p, R(-.5, 0, 4.0), (4.9, 7.8, 3.9), 2.0))
    bl = esculpe('bolsa', bolsa, (-30, -11, 74), (-11, 12, 97), .55, H(c['couro']), 'pelvis', .16, 'bolsa').grad(78, 95, .72, 1.16, .10, 4)
    def pb(V, C):
        y, z = V[:, 1] - B[1], V[:, 2] - B[2]; C = mix(C, H(c['couro2']), ss(.9, .4, np.abs(z - .3)) * .9); C = mix(C, H(c['couro2']), ss(1.5, 1.1, np.abs(np.abs(y) - 4.2)) * (z < 6) * .7)
        return mix(C, H(c['ouro']), ss(1.5, 1.1, np.hypot(np.abs(y) - 4.2, z + 1.2)))
    bl.pinta(pb)
    rolo = esculpe('pergaminho', lambda p: cone(p, R(1, 5.6, 5), R(-1, 7.2, 10.5), 1.8, 1.9), (-28, 0, 84), (-12, 14, 102), .5, H('#c4ac7c'), 'pelvis', .02, 'rolo').grad(88, 100, .8, 1.05)
    alca = esculpe('alca', lambda p: np.minimum(cone(p, R(1.5, -5.6, 6), (-13 * K, -7, 100), 1.2, 1.2), cone(p, R(1.5, 5.6, 6), (-13 * K, 7, 100), 1.2, 1.2)), (-26, -14, 88), (-6, 14, 104), .5, H(c['couro2']), 'pelvis', .1, 'bolsa')
    for q in (bl, rolo, alca): q.prende('pelvis', 'coxaR', np.full(len(q.V), .30)); pc.append(q)
    sa = esculpe('saquinho', lambda p: une(sune(1.5, elip(p, (-8.6, -15.2, 87.5), (4.0, 3.5, 4.6)), cone(p, (-8.6, -14.6, 91), (-8.6, -13.6, 95), 1.6, 2.0)), toro(p, (-8.6, -14.6, 92), 1.9, .7)), (-15, -21, 81), (-2, -9, 98), .45, H(c['saco']), 'pelvis', .04, 'saco').grad(83, 94, .74, 1.14)
    sa.pinta(lambda V, C: mix(C, H(c['couro2']), ss(1.0, .6, np.abs(V[:, 2] - 92)))); sa.prende('pelvis', 'coxaR', np.full(len(sa.V), .15)); pc.append(sa)
    # ---- pernas
    hx = sk.hipx; k_ = 1 if not fem else .93; hj = sk.hipz - sk.coxa
    def perna(p):
        d = sune(5, cone(p, (hx, 0, 90), (hx, 0, hj + 2), 8.6, 6.4 * k_), cone(p, (hx, 0, hj + 2), (hx, .5, hj - 12), 6.8 * k_, 6.4 * k_))
        a = np.arctan2(p[..., 1], p[..., 0] - hx); return d + .55 * np.sin(p[..., 2] * .85 + 1.7 * np.sin(a + .6)) * ss(hj + 16, hj + 2, p[..., 2])
    pr = esculpe('calcaL', perna, (-4, -12, hj - 18), (22, 12, 100), .8, H(c['calca']), 'coxaL', .02, 'calca').grad(hj - 8, 88, .78, 1.12)
    pr.pinta(lambda V, C: mix(C, H(c['tunica2']), ss(71, 75, V[:, 2])))      # sob a saia: se a coxa encostar no pano, não aparece mancha
    pr.prende('coxaL', 'canelaL', ss(hj + 6, hj - 6, pr.V[:, 2])); pc += [pr, pr.espelha('calcaR', troca)]
    zt = 37
    def tiras(p):     # faixas enroladas na canela
        a = np.arctan2(p[..., 1], p[..., 0] - hx); s_ = p[..., 2] * .20 + .16 * np.sin(a) + .10 * np.sin(a * 2 + 1); return np.abs((s_ % 1) - .5) * 2, np.floor(s_)
    def bota(p):
        d = sune(3, cone(p, (hx, .8, zt), (hx, .5, 12), 7.0 * k_, 5.4 * k_), cone(p, (hx, 2.5, 6.2), (hx, -9, 5.0), 5.8, 5.3), elip(p, (hx, -12.6, 5.0), (6.1, 7.2, 5.2)))
        f, _ = tiras(p); d = d - .75 * (1 - f ** 3) * ss(9.5, 12, p[..., 2]) * ss(zt - 1, zt - 4, p[..., 2]); return np.maximum(np.maximum(d, -p[..., 2]), p[..., 2] - zt)
    bt = esculpe('botaL', bota, (-3, -24, -1), (20, 14, zt + 2), .6, H(c['bota']), 'peL', .16, 'bota').grad(0, zt, .78, 1.14)
    def pbt(V, C):
        f, k = tiras(V); m = ss(9.5, 12, V[:, 2]); C = mix(C, H(c['faixa_b']) * (.90 + .16 * ((k % 2)))[:, None], m * .85); C = mix(C, H(c['couro2']) * .8, m * ss(.80, .97, f))
        C = mix(C, C * v(.42, .38, .42), ss(2.6, 1.9, V[:, 2])); return mix(C, H(c['couro2']), .8 * ss(1.0, .5, np.abs(V[:, 1] + 6 + .2 * V[:, 2])) * (V[:, 2] < 11))
    bt.pinta(pbt); bt.prende('peL', 'canelaL', ss(6, 14, bt.V[:, 2])); pc += [bt, bt.espelha('botaR', troca)]
    def dobra(p):     # cano dobrado, com recortes
        q = p - v(hx, .8, zt - 3); a = np.arctan2(q[..., 1], q[..., 0]); r = np.hypot(q[..., 0], q[..., 1]); z = q[..., 2]; R0 = (8.6 - .16 * z) * k_
        borda = -4.6 + 1.2 * np.cos(a * 4 + .6); d = np.maximum(np.abs(r - R0) - 1.25, np.maximum(z - 5.2, borda - z)); return np.maximum(d, .9 - np.minimum(np.abs(r * np.sin(a + 1.95)), 9) - 9 * (np.cos(a + 1.95) < 0))
    cn = esculpe('canoL', dobra, (-5, -14, zt - 11), (23, 15, zt + 4), .55, H(c['bota2']), 'canelaL', .14, 'bota2').grad(zt - 8, zt + 2, .76, 1.16, .1, 4); pc += [cn, cn.espelha('canoR', troca)]
    # ---- braços
    ox, oy, oz = sk.ombx, sk.omby, sk.ombz; ze = oz - sk.bra; zw = ze - sk.ante; k = K
    def manga(p):
        d = sune(4, cone(p, (ox, oy, oz - 5), (ox, oy, ze), 6.8 * k, 6.2 * k), cone(p, (ox, oy, ze), (ox, oy, ze - 8), 6.4 * k, 7.0 * k)); a = np.arctan2(p[..., 1] - oy, p[..., 0] - ox)
        return np.maximum(d + .6 * np.sin(p[..., 2] * .85 + 1.8 * np.sin(a + .5)) * ss(oz - 8, oz - 14, p[..., 2]), (ze - 8) - p[..., 2])
    mg = esculpe('mangaL', manga, (ox - 12, -11, ze - 10), (ox + 12, 13, oz + 5), .7, H(c['camisa']), 'bracoL', .02, 'manga').grad(ze - 6, oz, .76, 1.04); mg.prende('bracoL', 'antebL', ss(ze + 5, ze - 5, mg.V[:, 2])); pc += [mg, mg.espelha('mangaR', troca)]
    dob = lambda p: np.sin(np.arctan2(p[..., 1] - oy, p[..., 0] - ox) * 6 + .25 * (p[..., 2] - oz)); zo = oz - 14.5
    om = esculpe('ombroL', lambda p: np.maximum(sune(3, elip(p, (ox, oy, oz - .5), (8.6 * k, 8.6 * k, 8.2 * k)), cone(p, (ox, oy, oz), (ox + 1.2, oy, zo - 1), 8.0 * k, 9.0 * k)) + .5 * dob(p) * ss(oz + 2, oz - 8, p[..., 2]), zo - p[..., 2]), (ox - 13, -12, zo - 2), (ox + 14, 14, oz + 11), .65, H(c['tunica']), 'bracoL', .02, 'tunica').grad(zo, oz + 6, .80, 1.12)
    om.pinta(lambda V, C: C * (1 + .13 * dob(V) * ss(oz + 2, oz - 6, V[:, 2]))[:, None])
    om.pinta(lambda V, C: mix(mix(C, H(c['barra']), ss(.8, .4, np.abs(V[:, 2] - zo - 5 - .9 * np.sin(np.arctan2(V[:, 1] - oy, V[:, 0] - ox) * 9))) * .8), H(c['barra']), ss(zo + 2.6, zo + 2.1, V[:, 2]))); om.prende('bracoL', 'peito', .35 * ss(oz - 4, oz + 8, om.V[:, 2])); pc += [om, om.espelha('ombroR', troca)]
    def brc(p):
        d = np.maximum(cone(p, (ox, oy, ze - 4), (ox, oy, zw), 6.7 * k, 5.0 * k), np.maximum(p[..., 2] - (ze - 4), zw - p[..., 2])); return une(d, toro(p, (ox, oy, ze - 4.6), 6.1 * k, 1.3, 1.6), np.maximum(cone(p, (ox, oy, ze - 4), (ox, oy, zw), 7.6 * k, 5.9 * k), np.abs(p[..., 2] - ze + 13) - 2.0), toro(p, (ox, oy, zw + 1.4), 4.8 * k, 1.2, 1.3))
    br = esculpe('bracelL', brc, (ox - 11, -10, zw - 3), (ox + 11, 12, ze), .55, H(c['couro']), 'antebL', .16, 'couro').grad(zw, ze - 3, .76, 1.14)
    def pbr(V, C):
        z = V[:, 2] - ze; C = mix(C, H(c['couro2']), .85 * ss(2.4, 2.0, np.abs(z + 13))); C = mix(C, H(c['couro2']), .7 * ss(.7, .3, np.abs(z + 7.2))); return mix(C, H(c['ouro']), ss(2.2, 1.7, np.hypot((V[:, 1] - oy) * .8, z + 13)) * (V[:, 0] > ox))
    br.pinta(pbr); pc += [br, br.espelha('bracelR', troca)]
    def punho(p, x):
        s = np.sign(x); z_ = zw - 6.4; d = caixa(p, (x, oy, z_), (3.7, 4.8, 4.8), 2.6)
        for i in range(4): y = oy - 4.2 + i * 2.7; d = sune(.6, d, cone(p, (x + s * 1.5, y, z_ - 4.0), (x - s * 3.2, y, z_ - 3.4), 1.75, 1.55))
        return sune(1, d, cone(p, (x - s * 3.2, oy - 4.2, z_ + 3), (x - s * 3.8, oy - 5.2, z_ - 2.6), 1.9, 1.55))
    def aberta(p, x):
        s = np.sign(x); z_ = zw - 5; d = caixa(p, (x, oy, z_), (2.4, 4.4, 4.8), 2.2)
        for i in range(4): y = oy - 4.0 + i * 2.6; q = i - 1.5; d = sune(.8, d, cone(p, (x, y, z_ - 4), (x - s * 1.6, y + q, z_ - 10 + abs(q) * .9), 1.6, 1.25))
        return sune(1.2, d, cone(p, (x - s * .6, oy - 3.6, z_ + 1), (x - s * 2.4, oy - 8.4, z_ - 4), 1.85, 1.4))
    luvas = lambda V, C: mix(C, H(c['luva']) * (.8 + .035 * np.clip(V[:, 2:3] - zw + 9, 0, 12)), ss(zw - 8.6, zw - 7.8, V[:, 2]))
    pc += [esculpe('maoR', lambda p: punho(p, -ox), (-ox - 9, -9, zw - 15), (-ox + 9, 11, zw + 2), .5, H(c['pele']), 'maoR', .06, 'mao').pinta(luvas), esculpe('maoL', lambda p: aberta(p, ox), (ox - 9, -13, zw - 19), (ox + 9, 12, zw + 2), .5, H(c['pele']), 'maoL', .06, 'mao').pinta(luvas)]
    # ---- gola da camisa, dobras do capuz e broche de folha
    def gola(p):
        q = p - v(0, .5, 142.5); r = np.hypot(q[..., 0], q[..., 1] * 1.08); d = np.maximum(np.abs(r - (7.9 * K + .22 * q[..., 2])) - 1.0, np.abs(q[..., 2] - 1.5) - 4.0); return np.maximum(d, (3.4 + q[..., 2] * .5) - np.abs(q[..., 0]) - 9 * (q[..., 1] > 0))
    pc.append(esculpe('gola', gola, (-13, -13, 135), (13, 13, 150), .5, H(c['camisa']), 'peito', .02, 'manga').grad(138, 147, .82, 1.06))
    def capuz(p):
        a = np.arctan2(p[..., 1], p[..., 0]); cx = 1 if not fem else .88
        d = sune(1.6, toro(p, (0, 1.2, 141.8), 12.0 * cx, 3.1, 1.1, (0, .20, 1), (1.06, 1)), toro(p, (0, .2, 138.6), 15.6 * cx, 3.1, 1.05, (.12, .02, 1), (1.12, 1)), toro(p, (0, 5.5, 139), 12.5 * cx, 4.4, 1.0, (0, .42, 1), (1.1, .9)))
        return d + .5 * np.sin(p[..., 2] * 1.3 + a * 2.2 + 1.2 * np.sin(a * 3))
    cz = esculpe('capuz', capuz, (-25, -24, 127), (25, 26, 150), .65, H(c['capa']), 'peito', .02, 'capa').grad(131, 146, .70, 1.16)
    pc.append(cz)
    xb, yb2, zb2 = -8.2 * K, -16.6 if not fem else -15.6, 134.5
    def folha(p):
        q = (p - v(xb, yb2, zb2)); u = q @ nzv((-.55, .10, .83)); w = q @ nzv((.83, 0, .55)); n = q[..., 1] + .12 * np.abs(w); la = 3.3 * np.clip(1 - (u / 6.2) ** 2, 0, 1) ** .8 * (1 - .10 * u / 6)
        return np.maximum(np.maximum(np.abs(w) - la, np.abs(n) - 1.1), np.abs(u) - 6.2) * .8
    fo = esculpe('broche', folha, (xb - 9, yb2 - 5, zb2 - 9), (xb + 9, yb2 + 5, zb2 + 9), .4, H('#e8c155'), 'peito', .7, 'broche')
    fo.pinta(lambda V, C: C * (.86 + .22 * np.cos(((V - v(xb, yb2, zb2)) @ nzv((-.55, .10, .83)) - 1.1 * np.abs((V - v(xb, yb2, zb2)) @ nzv((.83, 0, .55)))) * 2.1))[:, None]); pc.append(fo)
    # ================= panos
    nc = 34; ang = np.linspace(0, 2 * np.pi, nc, endpoint=False); frente_ = -np.pi / 2
    dA = lambda a: (a - frente_ + np.pi) % (2 * np.pi) - np.pi
    comp = c.get('saia', 34 if not fem else 32); rx0, ry0 = (14.9, 11.0) if not fem else (14.8, 11.2)
    def saia(a, w):
        dob_ = 1 + .05 * w * np.cos(a * 9); ab = c.get('roda', 8.6 if not fem else 9.4); ab_f = .30 * w + .05; den = 1 - .10 * ss(ab_f + .10, ab_f - .02, abs(dA(a))) * ss(0, .3, w)
        L = comp * (1 - .13 * ss(.55, .1, abs(dA(a))) * (w > 0)); return np.array([(rx0 + ab * w) * np.cos(a) * dob_ * den, (ry0 + (ab - .5) * w) * np.sin(a) * dob_ * den + .4, 98 - L * w])
    rs = np.array([[saia(a, w) for w in np.linspace(0, 1, 7)] for a in ang])
    def cor_saia(uv, V):
        a = uv[:, 0] * 2 * np.pi; w = uv[:, 1]; da = np.abs(dA(a)); lim = .30 * w + .05
        C = H(c['tunica'])[None] * (1.04 - .20 * w + .13 * np.cos(a * 9) * ss(0, .5, w) + .07 * ruido(V, 6))[:, None]; C = mix(C, C * v(1.10, .98, .72), .35 * ss(.1, .6, ruido(V, 9, 4)))
        cam = H(c['camisa'])[None] * (.98 - .10 * w + .10 * np.cos(da * 26))[:, None]; barra = np.maximum(ss(.875, .895, w), ss(lim + .14, lim + .11, da) * ss(.02, .06, w))
        C = mix(C, H(c['barra']), barra); C = mix(C, H(c['tunica2']), .7 * ss(.035, .015, np.abs(w - .855)) * (da > lim + .16)); C = mix(C, cam, ss(lim + .015, lim - .015, da)); return mix(C, C * v(.55, .50, .55), .55 * ss(.035, .0, np.abs(da - lim)))
    panos = [Pano('saia', rs, 'pelvis', cor_saia, anel=True, puxa=[0, .10, .06, .045, .038, .032, .028], mat='tunica_saia', frente=True, arrasto=3.2, vento=.6, dobra=.3)]
    nu, nv = 15, 11; comp_c = 92 if not fem else 84
    def capa(u, w):
        a = (u - .5) * np.pi * 1.06; R_ = 1 + .055 * np.cos(u * np.pi * 9) * ss(.05, .5, w); larg = (17.5 + 12 * w) * (1 if not fem else .92); prof = 10.5 + 6 * w
        L = comp_c + 2.5 * np.sin(u * 13) - 9 * (abs(u - .5) * 2) ** 3; return np.array([np.sin(a) * larg * R_, 1 + max(np.cos(a), 0) * prof * R_ + 4 * w, 135 - 5 * abs(u - .5) ** 1.5 * 2 - L * w])
    rc = np.array([[capa(u, w) for w in np.linspace(0, 1, nv)] for u in np.linspace(0, 1, nu)])
    def cor_capa(uv, V):
        u, w = uv.T; C = H(c['capa'])[None] * (1.08 - .20 * w + .26 * np.cos(u * np.pi * 9 + 1.2 * np.sin(w * 4)) * ss(.05, .4, w) + .04 * ruido(V, 7))[:, None]; C = C * (1 - .20 * ss(.80, .99, np.sin(u * 47 + 2.5 * np.sin(w * 3.3 + u * 4))) * ss(.1, .35, w))[:, None]
        C = mix(C, H(c['capa2']), .75 * ss(.965, .985, w)); return mix(C, H(c['capa2']), .7 * ss(.012, .006, np.abs(w - .93)))
    panos.append(Pano('capa', rc, 'peito', cor_capa, puxa=[0, .05, .015, .004] + [.0005] * (nv - 4), mat='capa_pano', arrasto=2.5, dobra=.22, raio=2.2, sub=(3, 3)))
    nm = 30; am = np.linspace(0, 2 * np.pi, nm, endpoint=False)
    def manto(a, w):   # sobre os ombros: sai do pescoço, cobre a curva do ombro e cai
        co, se = np.cos(a), np.sin(a); s = np.sin(np.pi / 2 * min(w * 1.25, 1)) ** .9; lx = ((12 + (28.5 - 12) * s) if not fem else (10.5 + (25 - 10.5) * s)); ly = (10 + (15.2 - 10) * s) * (1 if not fem else .95)
        cai = (15.5 * abs(co) ** 1.3 + (11 + 3 * np.sin(a * 2)) * abs(se) ** 1.5 + (6 if se > 0 else 0)) * (1 if not fem else .94); o = 1 + .05 * w * np.cos(a * 9 + 3 * w)
        return np.array([lx * co * o, ly * se * o + 1, 141.5 - cai * w ** 1.7])
    rm = np.array([[manto(a, w) for w in np.linspace(0, 1, 7)] for a in am])
    def cor_manto(uv, V):
        a = uv[:, 0] * 2 * np.pi; w = uv[:, 1]; C = H(c['capa'])[None] * (1.10 - .10 * w + .15 * np.cos(a * 9 + 3 * w) * ss(.2, .8, w))[:, None]
        for k_f, m_f, f_f in ((13, 2.4, 0.), (9, -1.7, 2.)): C = C * (1 - .24 * ss(.55, .98, np.sin(w * k_f + m_f * np.sin(a + f_f) + 1.3 * np.sin(a * 2 + f_f))) * ss(0, .15, w))[:, None]
        C = mix(C, C * v(1.10, 1.03, .86), .3 * ss(.0, .7, ruido(V, 9, 2))); return mix(C, H(c['capa2']), .75 * ss(.92, .95, w))
    panos.append(Pano('manto', rm, 'peito', cor_manto, anel=True, iters=6, puxa=[0, .16, .12, .09, .07, .05, .04], mat='manto', arrasto=3.2, vento=.35, dobra=.35, raio=1.6, sub=(3, 4)))
    if fem:  # trança comprida
        ab = lambda q: (np.asarray(q) - (0, 1, 143)) * .79 + (0, 1, 143); pts = [ab((0, 17 + 10 * np.sin(np.pi * min(w * 1.1, 1)), 162.5 - 62 * w ** 1.12 + 2 * np.sin(np.pi * min(w * 2.2, 1)))) for w in np.linspace(0, 1, 10)]
        rtr = lambda w: (4.9 * np.sin(np.pi * np.clip(w * .86 + .12, 0, 1)) ** .55 + .3) * (1 + .15 * np.abs(np.sin(w * np.pi * 7.5))) * ss(1.02, .88, w) * ss(-.004, .05, w) + .15
        def cor_tr(uv, V):
            u, w = uv.T; fio = np.sin((w * 7.5 + np.abs(((u * 4) % 2) - 1) * .8) * np.pi); C = mix(np.broadcast_to(H(c['cabelo']), (len(u), 3)), H(c['cabelo2']), .5 * ss(0, 1, fio)); C = mix(C, H(c['cabelo']) * v(.50, .42, .45), .65 * ss(-.55, -1, fio))
            return mix(C * (1.04 - .22 * w)[:, None], H(c['couro2']), (np.abs(w - .06) < .035) | (np.abs(w - .88) < .03))
        panos.append(Pano('tranca', [pts], 'cabeca', cor_tr, fixas=2, puxa=[0, 0, .03, .006] + [.0008] * 6, sub=(1, 7), tubo=rtr, raio=4.6, brilho=.25, mat='cabelo', arrasto=1.6, dobra=.5))
    cols = [('peito', (0, 1, 126), 'pelvis', (0, .5, 99), 13.6 if not fem else 12.2, 12.4 if not fem else 12.2), ('peito', (-13 * K, 1, 132), 'peito', (13 * K, 1, 132), 9.6 * K, 9.6 * K)]
    for g in (1, -1): cols.append(('peito', (g * 6.5 * K, .5, 125), 'pelvis', (g * 5 * K, .5, 97), 13.4 * K, 12.2 * K))
    for L, g in (('L', 1), ('R', -1)):
        cols += [('coxa' + L, (g * hx, 0, 87), 'canela' + L, (g * hx, 0, hj), 9.4, 7.4), ('canela' + L, (g * hx, 0, hj), 'pe' + L, (g * hx, 1, 11), 8.6, 6.8), ('braco' + L, (g * ox, oy, oz), 'anteb' + L, (g * ox, oy, ze), 10.2 * K, 9.0 * K)]
    cols_saia = [q for q in cols if not q[0].startswith('braco')] + [('pelvis', (0, .4, 100), 'pelvis', (0, .4, 94), 11.5, 11.5)]
    cols_corda = cols + [('peito', (-19 * K, 3, 131), 'peito', (19 * K, 3, 131), 11.5, 11.5)]
    return dict(id=id, sk=sk, pecas=pc, panos=panos, arma=espada(sk, c), cols=cols, cols_por={'saia': cols_saia, 'capa': cols + [('pelvis', (-20, -5, 87), 'pelvis', (-20, 6, 87), 9.5, 9.5)], 'tranca': cols_corda}, sob={'capa': 'saia', 'manto': 'capa'})

def espada(sk, c, lam=58, larg=4.7, cor_lam='#c3d2de', cor_g=None):
    """Armas ficam no espaço da mão direita: punho no centro da mão, lâmina para -Y. Copie esta função para criar outras."""
    H = hexc; x0, y0 = -sk.ombx, sk.omby; z0 = sk.ombz - sk.bra - sk.ante - sk.mao; yg = y0 - 8.5
    P = lambda *a: (a[0] + x0, a[1] + y0, a[2] + z0)
    def lamina(p):
        x, y, z = p[..., 0] - x0, yg - p[..., 1], p[..., 2] - z0
        w = larg * (1 - .16 * ss(0, lam * .7, y)) * np.sqrt(np.clip(1 - ss(lam * .74, lam, y) ** 1.0, 0, 1) + 1e-4)
        w = w - .5 * ss(3, 0, np.abs(y - 6)); d = (np.abs(x) * 2.4 + np.abs(z) - w) * .42
        d = np.maximum(d, .9 * (1.0 * ss(.9, .5, np.abs(z)) * (y < lam * .62) + 0) * 0 + np.abs(x) - 1.5)
        return np.maximum(d, np.maximum(-y, y - lam))
    L = esculpe('lamina', lamina, (x0 - 4, yg - lam - 2, z0 - 7), (x0 + 4, yg + 1, z0 + 7), .5, H(cor_lam), 'maoR', 1.0, 'lamina')
    def pl(V, C):
        y, z = yg - V[:, 1], V[:, 2] - z0
        C = mix(C, C * v(.62, .68, .80), ss(1.35, .8, np.abs(z)) * (y < lam * .66) * (y > 2)); C = mix(C, v(.96, .99, 1), .75 * ss(.55, .85, np.abs(z) / (larg * .84)))
        return mix(C, C * v(.80, .72, .74), .35 * ss(14, 0, y))
    L.pinta(pl)
    def guarda(p):
        d = une(cone(p, P(0, -8.0, 0), P(0, -9.6, 9.6), 2.0, 1.7), cone(p, P(0, -8.0, 0), P(0, -9.6, -9.6), 2.0, 1.7), esfera(p, P(0, -9.6, 9.8), 2.3), esfera(p, P(0, -9.6, -9.8), 2.3))
        return une(sune(1, d, caixa(p, P(0, -8.2, 0), (2.4, 2.4, 3.4), .8)), esfera(p, P(0, 9.4, 0), 3.0))
    G = esculpe('guarda', guarda, (x0 - 5, y0 - 14, z0 - 14), (x0 + 5, y0 + 14, z0 + 14), .5, H(cor_g or c['ouro']), 'maoR', .85, 'guarda').grad(z0 - 10, z0 + 10, .8, 1.15)
    G.pinta(lambda V, C: mix(C, v(1, .55, .22), ss(2.0, 1.5, np.linalg.norm((V - v(*P(0, -8.4, 0))) * v(0, 1, 1), axis=1))))
    B = esculpe('cabo', lambda p: cone(p, P(0, -7, 0), P(0, 8, 0), 1.9, 1.7) + .25 * np.sin(p[..., 1] * 2.2), (x0 - 4, y0 - 9, z0 - 4), (x0 + 4, y0 + 10, z0 + 4), .5, H(c['couro2']), 'maoR', .15, 'cabo')
    return [L, G, B]

