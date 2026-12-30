"""Os três personagens: volumes esculpidos, pintura e panos. Medidas em px do jogo (1 unidade = 1 px)."""
import numpy as np
from escultura import *
from esqueleto import Esqueleto
from pano import Pano

def troca(b): return b[:-1] + 'R' if b.endswith('L') else b

# ------------------------------------------------------------------ herói
CORES = {
    'hero-m': dict(pele='#e9b38a', rubor='#d97a5e', cabelo='#7a4326', cabelo2='#c07a45', olho='#2f6f8a', tunica='#3f7480', tunica2='#2c5260',
                   manga='#dfcda6', couro='#8a5430', couro2='#573524', calca='#6a5d4e', bota='#6b4029', bota2='#93603a', ouro='#d9ab55',
                   metal='#8496a8', capa='#a93a2b', capa2='#33292f', luva='#6e4529'),
    'hero-f': dict(pele='#f0bf9a', rubor='#e07f6c', cabelo='#e2c07c', cabelo2='#fbe9b4', olho='#4d8a4a', tunica='#8c2f49', tunica2='#5f2140',
                   manga='#e9dcc3', couro='#6b4432', couro2='#452d2b', calca='#4b4760', bota='#523634', bota2='#80553f', ouro='#d8b268',
                   metal='#8d9bae', capa='#2b7f80', capa2='#27303c', luva='#5a3a30'),
}

def cabeca_heroi(c, fem):
    hz = 147.; e = []
    C = lambda *a: (a[0], a[1], a[2] + hz)
    def rosto(p):
        d = sune(6, elip(p, C(0, 1.5, 3), (14.6, 15.6, 15.5)), elip(p, C(0, -3.5, -6.5), (10.8 if not fem else 9.8, 11, 10.5)))
        d = sune(4, d, esfera(p, C(0, -10.6, -13.2 if not fem else -13), 3.4 if not fem else 2.2))
        d = ssub(3, d, elip(p, C(5.8, -16.5, -1.5), (4.2, 3, 3.8))); d = ssub(3, d, elip(p, C(-5.8, -16.5, -1.5), (4.2, 3, 3.8)))
        d = sune(2.0, d, cone(p, C(0, -14.2, 0), C(0, -17.4, -5), 1.0, 1.9 if not fem else 1.35))
        for g in (1, -1): d = sune(1.5, d, elip(p, C(g * 14.6, 2.5, -2.5), (2.2, 4, 5.2)))
        return sune(3, d, cone(p, (0, 2, 118), (0, 1, hz - 6), 7 if not fem else 5.8, 6.6 if not fem else 5.6))
    pele, rub = hexc(c['pele']), hexc(c['rubor'])
    f = esculpe('rosto', rosto, (-19, -21, 118), (19, 19, 167), .55, pele, 'cabeca', .08, 'pele')
    def pinta(V, cor):
        x, y, z = V[:, 0], V[:, 1], V[:, 2] - hz; fr = y < -5; ax = np.abs(x)
        cor = mix(cor, rub, .42 * np.exp(-(((ax - 8) / 3.6) ** 2 + ((z + 6.2) / 2.6) ** 2)) * fr)
        cor = mix(cor, rub, .35 * np.exp(-((x / 2.2) ** 2 + ((z + 4.6) / 1.8) ** 2)) * fr)           # ponta do nariz
        cor = mix(cor, cor * v(.80, .66, .66), .75 * ss(-11, -16, z) * (y > -13))                      # pescoço sombreado
        cor = mix(cor, cor * v(.82, .70, .70), .6 * np.exp(-(((ax - 5.8) / 4.2) ** 2 + ((z - 3.4) / 1.8) ** 2)) * fr)
        # olhos: esclera, íris, pupila, brilho, cílio
        ex, ez = ax - 5.7, z + 1.3; hw, hh = 3.0, 3.5
        el = (ex / hw) ** 2 + (ez / hh) ** 2
        cor = mix(cor, v(.97, .94, .90), ss(1.15, .9, el) * fr)
        cor = mix(cor, v(.70, .66, .72), ss(.6, 2.6, ez) * (el < 1) * fr)
        ir = ((ax - 5.3) / 1.95) ** 2 + ((ez + .1) / 2.9) ** 2
        cor = mix(cor, hexc(c['olho']), ss(1.15, .85, ir) * (el < 1.1) * fr)
        cor = mix(cor, hexc(c['olho']) * .28, ss(.55, .3, ir - .0 + (ez < -.6) * .45) * (el < 1.1) * fr)
        cor = mix(cor, v(1, 1, 1), ss(1.2, .7, ((x - np.sign(x) * 5.3 + .9) / .75) ** 2 + ((ez - 1.1) / .8) ** 2) * fr)
        lid = np.abs(ez - (hh * np.sqrt(np.clip(1 - (ex / (hw + .7)) ** 2, 0, 1)) + .1))
        esp = 1.0 + (.35 if fem else 0)
        cor = mix(cor, v(.20, .11, .12), ss(esp + .35, esp - .35, lid) * (np.abs(ex) < hw + .5) * (ez > 0) * fr)
        if fem: cor = mix(cor, v(.20, .11, .12), ss(1.1, .6, np.abs(ez - .9 - (ex - 3) * .9)) * (ex > 2.4) * (ex < 4.6) * fr)
        # sobrancelha e boca
        br = np.abs(z - (4.7 if not fem else 5.1) - (ax - 5.5) * (.12) + ((ax - 5.5) / 5.5) ** 2 * 1.2)
        cor = mix(cor, hexc(c['cabelo']) * (.62 if not fem else .55), ss(1.25 if not fem else .85, .5 if not fem else .3, br) * (ax > 2.0) * (ax < 9.6) * fr)
        bo = np.abs(z + 9.9 - np.abs(x) * .10)
        cor = mix(cor, v(.50, .20, .20), ss(.75, .3, bo) * (ax < 3.0) * fr)
        cor = mix(cor, v(.83, .42, .40) if fem else v(.84, .52, .43), (.75 if fem else .4) * ss(1.7, .5, np.abs(z + 11.0)) * (ax < 2.6) * fr)
        if not fem:  # cicatriz na face + barba por fazer
            sc = np.abs((x + 8.2) - (z + 5.5) * .35); cor = mix(cor, v(.78, .42, .36), ss(.75, .35, sc) * (np.abs(z + 5.5) < 3.4) * fr)
            cor = mix(cor, cor * v(.80, .74, .76), .55 * ss(-8.6, -12, z) * ss(-2, -6, y) * (ax > 2.8))
        return cor
    f.pinta(pinta); e.append(f)
    # ---- cabelo
    if not fem:
        M = [  # franja jogada para o lado e topete revolto
            ((3, -11, 16), (-5, -20, 15), (-11.5, -17.5, 6), 3.8, .4), ((5, -10, 16.5), (0, -20.5, 14), (-4.2, -19, 5.8), 3.7, .4),
            ((6, -9, 16), (7, -20, 14), (2.2, -19.6, 6.8), 3.2, .4), ((6, -9, 15), (14, -17, 13), (11.4, -16.6, 3.6), 3.6, .4),
            ((9, -2, 14), (18, -2, 10), (15.6, -3, -1), 3.4, .4), ((-9, -2, 14), (-18, -2, 10), (-15.6, -2.5, 0), 3.3, .4),
            ((10, 6, 12), (20, 8, 4), (16, 8, -9), 4.2, .5), ((-10, 6, 12), (-20, 8, 4), (-16, 8, -9.5), 4.2, .5),
            ((4, 6, 16), (9, 2, 26), (17, 3, 22), 4.4, .4), ((-2, 3, 17), (-3, -6, 26), (-12, -8, 22), 4.4, .4),
            ((0, 8, 16), (0, 8, 27), (8, 15, 25), 4.6, .4), ((-5, 8, 15), (-10, 10, 25), (-18, 11, 18), 4.4, .4),
            ((3, 0, 17), (6, -9, 25), (0, -15, 21.5), 4.2, .4),
            ((6, 12, 12), (13, 20, 14), (17, 22, 5), 4.4, .4), ((-6, 12, 12), (-13, 20, 14), (-17, 21, 4), 4.4, .4),
            ((0, 14, 12), (1, 24, 14), (6, 27, 6), 4.8, .4),
            ((6, 14, 4), (12, 22, 0), (13, 19, -10), 4.8, .4), ((-6, 14, 4), (-12, 22, 0), (-13, 19, -11), 4.8, .4),
            ((0, 15, 4), (0, 25, 0), (2, 21, -13), 5.0, .4), ((-6, 13, 0), (-9, 21, -6), (-6, 18, -16), 4.4, .4), ((6, 13, 0), (9, 21, -6), (8, 17, -15), 4.4, .4)]
        casca = lambda p: ssub(2, elip(p, C(0, 2.6, 5), (16.4, 16.8, 15.6)), caixa(p, C(0, -14, -7), (18, 14.5, 13.5), 3))
        casca2 = lambda p: np.maximum(casca(p), -(p[..., 2] - (hz - 8)))
    else:
        M = [((4, -11, 16), (-4, -20.5, 16), (-13, -16.5, 4.5), 4.0, .4), ((5, -10, 17), (0, -20.5, 15), (-6, -19.5, 6.5), 3.6, .4),
             ((5, -10, 16.5), (13, -20, 15), (14.5, -15, 1), 4.2, .4), ((6, -9, 17), (6, -21, 14), (9, -19, 6.8), 3.0, .4),
             ((12, -4, 11), (19.5, -8, -2), (14.2, -9, -17), 3.5, .4), ((-12, -4, 11), (-19.5, -7, -3), (-14.4, -8, -18), 3.5, .4),
             ((13, -2, 8), (20, -3, -2), (15.5, -5, -14), 3.6, .4), ((-13, -2, 8), (-20, -3, -2), (-15.5, -5, -13), 3.6, .4),
             ((8, -8, 16), (14, 4, 21), (3, 15, 17), 4.4, 2.5), ((-8, -8, 16), (-14, 4, 21), (-3, 15, 17), 4.4, 2.5),
             ((0, -10, 18), (1, 4, 23), (0, 15, 18), 4.4, 2.6), ((14, 0, 6), (17, 10, 10), (5, 17, 15), 4.4, 2.4), ((-14, 0, 6), (-17, 10, 10), (-5, 17, 15), 4.4, 2.4),
             ((10, 8, -6), (13, 17, 2), (3, 19, 13), 4.4, 2.4), ((-10, 8, -6), (-13, 17, 2), (-3, 19, 13), 4.4, 2.4), ((0, 13, -8), (0, 20, 2), (0, 20, 13), 4.6, 2.6)]
        casca2 = lambda p: np.maximum(ssub(2, elip(p, C(0, 2.6, 4), (16.2, 16.6, 15.6)), caixa(p, C(0, -14, -6), (18, 12.5, 13.8), 3)), -(p[..., 2] - (hz - 11)))
    def cab(p):
        d = casca2(p)
        for a, b, cc, r0, r1 in M: d = sune(.9, d, mecha(p, C(*a), C(*b), C(*cc), r0, r1))
        return d
    h = esculpe('cabelo', cab, (-24, -25, 122), (24, 31, 178), .6, hexc(c['cabelo']), 'cabeca', .35, 'cabelo')
    def phair(V, cor):
        # identifica a mecha mais próxima e pinta fios + brilho por mecha
        best = np.full(len(V), 9e9, F); tt = np.zeros(len(V), F); idm = np.zeros(len(V), int)
        for i, (a, b, cc, r0, r1) in enumerate(M):
            P = bez(C(*a), C(*b), C(*cc), 14)
            D = np.linalg.norm(V[:, None] - P[None], axis=2) / (r0 + 1); j = D.argmin(1); m = D[np.arange(len(V)), j]
            k = m < best; best[k] = m[k]; tt[k] = j[k] / 13; idm[k] = i
        r = np.random.default_rng(3).random(len(M))[idm]
        cor = cor * (.80 + .34 * r)[:, None]
        cor = mix(cor, hexc(c['cabelo2']), .62 * np.exp(-((tt - .42) / .20) ** 2) * (V[:, 2] > hz - 2))
        cor = mix(cor, cor * v(.62, .52, .60), .55 * ss(.22, 0, tt)); cor = mix(cor, cor * v(.70, .60, .66), .4 * ss(hz + 4, hz - 14, V[:, 2]))
        return cor * (1 + .10 * ruido(V * v(1, 1, .25), 1.6))[:, None]
    h.pinta(phair)
    dist = np.linalg.norm(V_ := (h.V - v(0, 2, hz + 3)), axis=1)
    h.prende('cabeca', 'mecha', .85 * ss(17, 27, dist)); e.append(h)
    return e

def heroi(id):
    fem = id == 'hero-f'; c = CORES[id]; H = hexc; pc = []
    ombx = 21 if not fem else 18.5
    sk = Esqueleto(ombx=ombx, omby=1.0)
    pc += cabeca_heroi(c, fem); encolhe(pc, (0, 1, 127), .89)
    lat = lambda V: ss(sk.cinz + 1, sk.cinz + 20, V[:, 2])
    def torso(p): return torso0(p) + .5 * np.sin(p[..., 0] * .55 + p[..., 2] * .28 * np.sign(p[..., 0])) * ss(110, 97, p[..., 2]) * ss(84, 92, p[..., 2])
    def torso0(p):
        if not fem:
            d = sune(9, elip(p, (0, 0.5, 111), (19.5, 12.8, 16)), elip(p, (0, 0, 91), (15.8, 11, 15)))
            d = sune(5, d, cone(p, (-15, 1, 120), (15, 1, 120), 7.2, 7.2)); return sune(5, d, cone(p, (0, 1, 118), (0, 1, 127), 9, 7.5))
        d = sune(9, elip(p, (0, 0.8, 111), (16.2, 11, 15)), elip(p, (0, 0, 96), (11.6, 9, 12)), elip(p, (0, 0.5, 84), (16, 11.5, 9)))
        d = sune(4, d, elip(p, (5.6, -7.4, 109.5), (5.6, 5, 5.6)), elip(p, (-5.6, -7.4, 109.5), (5.6, 5, 5.6)))
        d = sune(5, d, cone(p, (-13.5, 1, 119.5), (13.5, 1, 119.5), 6, 6)); return sune(5, d, cone(p, (0, 1, 118), (0, 1, 126), 7.6, 6.2))
    lo, hi = (-31, -20, 74), (31, 22, 133)
    t = esculpe('tunica', torso, lo, hi, .8, H(c['tunica']), 'pelvis', .04, 'tunica').grad(80, 124, .72, 1.12)
    t.prende('pelvis', 'peito', lat(t.V)); pc.append(t)
    # gola em V com camisa e bordado
    def gola(V, cor):
        x, y, z = V.T; fr = y < 0; dv = z - (112 + np.abs(x) * 1.55)
        cor = mix(cor, H(c['manga']) * .92, (dv > 0) * fr); return mix(cor, H(c['ouro']), ss(2.0, 1.4, np.abs(dv + .8)) * fr)
    t.pinta(gola)
    def faixa(nome, mask, cor, esp, z0=80, z1=126, br=.15, mat=None, passo=.7):
        q = esculpe(nome, lambda p: np.maximum(torso(p) - esp, mask(p)), lo, hi, passo, H(cor), 'pelvis', br, mat or nome)
        q.prende('pelvis', 'peito', lat(q.V)); q.grad(z0, z1, .82, 1.1, .08, 6); pc.append(q); return q
    # cinto largo e tira diagonal
    zc = 88 if not fem else 90
    faixa('cinto', lambda p: np.abs(p[..., 2] - zc) - (4.0 if not fem else 3.4), c['couro'], 2.0, 82, 93)
    n = nzv((.62, 0, .78)); n = n if not fem else nzv((-.62, 0, .78))
    faixa('tira', lambda p: np.maximum(np.abs((p - v(0, 0, 107)) @ n) - 2.4, -(p[..., 2] - 86)), c['couro2'], 1.4)
    yb = -13.4 if not fem else -12.3
    fv = esculpe('fivela', lambda p: np.maximum(caixa(p, (0, yb, zc), (4.8, 1.5, 4.6), 1.2), -caixa(p, (0, yb, zc), (2.6, 4, 2.4), .6)), (-7, -18, zc - 7), (7, -9, zc + 7), .5, H(c['ouro']), 'pelvis', .8, 'ouro').grad(zc - 5, zc + 5, .8, 1.2); pc.append(fv)
    # bolsa do cinto e frasco de brasa (assinatura do personagem)
    g = 1 if not fem else -1
    bl = esculpe('bolsa', lambda p: sune(1.5, caixa(p, (g * 14.5, -7.5, 82), (5, 3.6, 5.2), 2.6), caixa(p, (g * 14.8, -8.6, 85), (5.4, 3.8, 2.2), 1.6)), (-22, -14, 74), (22, -1, 91), .6, H(c['couro']), 'pelvis', .2).grad(76, 88, .7, 1.15); pc.append(bl)
    fr = esculpe('frasco', lambda p: une(elip(p, (-g * 13.5, -9.5, 82.5), (3, 3, 3.8)), cone(p, (-g * 13.5, -9.5, 85), (-g * 13.5, -9.5, 88.5), 1.5, 1.5)), (-18, -14, 77), (18, -5, 91), .5, H('#ff9b3d'), 'pelvis', 1.4).pinta(lambda V, C: np.where((V[:, 2] > 86)[:, None], H(c['couro2']), C * (.8 + .06 * (V[:, 2:3] - 79)))); pc.append(fr)
    # ---- pernas (modeladas no lado L e espelhadas)
    hx = sk.hipx
    pr = esculpe('calcaL', lambda p: sune(5, cone(p, (hx, 0, 79), (hx, 0, 43), 9.4 if not fem else 9.2, 6.8 if not fem else 6.4), cone(p, (hx, 0, 43), (hx, 1, 22), 6.8, 5.6)), (-3, -12, 14), (22, 12, 90), .9, H(c['calca']), 'coxaL', .03, 'calca').grad(30, 78, .75, 1.08)
    pr.prende('coxaL', 'canelaL', ss(48, 37, pr.V[:, 2])); pc += [pr, pr.espelha('calcaR', troca)]
    zt = 33 if not fem else 40
    def bota(p):
        d = sune(3, cone(p, (hx, 1, zt - 2), (hx, .5, 12), 8.0 if not fem else 7.2, 6.0), cone(p, (hx, 2.5, 6.5), (hx, -9, 5.2), 6.2, 5.6), elip(p, (hx, -13, 5.2), (6.6, 7.4, 5.4)))
        d = np.maximum(d, -p[..., 2]); return np.maximum(d, p[..., 2] - zt)
    bt = esculpe('botaL', bota, (-2, -24, -1), (20, 14, zt + 2), .7, H(c['bota']), 'peL', .22, 'bota').grad(0, zt, .78, 1.12)
    bt.pinta(lambda V, C: mix(C, C * v(.45, .42, .48), ss(3.0, 2.2, V[:, 2])))
    bt.pinta(lambda V, C: mix(C, H(c['couro2']), ss(1.6, 1.1, np.abs(V[:, 2] - 15 - (V[:, 1]) * .3)) * .9))
    bt.prende('peL', 'canelaL', ss(6, 14, bt.V[:, 2])); pc += [bt, bt.espelha('botaR', troca)]
    def cano(p): return sune(.8, toro(p, (hx, .6, zt), 7.6 if not fem else 6.9, 2.0, 1.7), toro(p, (hx, .6, zt - 4), 7.8 if not fem else 7.0, 1.6, 1.6))
    cn = esculpe('canoL', cano, (-4, -13, zt - 9), (22, 14, zt + 6), .7, H(c['bota2']), 'canelaL', .2, 'bota2').grad(zt - 6, zt + 3, .78, 1.12); pc += [cn, cn.espelha('canoR', troca)]
    # ---- braços
    ox, oy, oz = sk.ombx, sk.omby, sk.ombz; ze = oz - sk.bra; zw = ze - sk.ante; k = 1 if not fem else .86
    def manga(p):
        d = sune(4, elip(p, (ox, oy, oz - 3), (7.4 * k, 7.4 * k, 6.4 * k)), cone(p, (ox, oy, oz - 5), (ox, oy, ze), 7.6 * k, 6.4 * k), cone(p, (ox, oy, ze), (ox, oy, ze - 9), 6.6 * k, 7.4 * k))
        ang = np.arctan2(p[..., 1] - oy, p[..., 0] - ox)
        return np.maximum(d + .45 * np.sin(p[..., 2] * .75 + 1.6 * np.sin(ang)) * ss(oz - 8, oz - 16, p[..., 2]), (ze - 9) - p[..., 2])
    mg = esculpe('mangaL', manga, (ox - 13, -12, ze - 11), (ox + 13, 14, oz + 11), .75, H(c['manga']), 'bracoL', .03, 'manga').grad(ze - 8, oz + 6, .74, 1.06)
    mg.prende('bracoL', 'antebL', ss(ze + 5, ze - 5, mg.V[:, 2])); pc += [mg, mg.espelha('mangaR', troca)]
    # ombro da túnica (meia-manga) com barra dourada
    def dobras(p): return np.sin(np.arctan2(p[..., 1] - oy, p[..., 0] - ox) * 7 + .22 * (p[..., 2] - oz))
    om = esculpe('ombroL', lambda p: np.maximum(sune(3, elip(p, (ox, oy, oz - .5), (9.6 * k, 9.4 * k, 8.8 * k)), cone(p, (ox, oy, oz), (ox + 1.2, oy, oz - 10), 8.8 * k, 9.8 * k)) + .55 * dobras(p) * ss(oz + 5, oz - 7, p[..., 2]), (oz - 10) - p[..., 2]), (ox - 13, -12, oz - 11), (ox + 14, 14, oz + 12), .75, H(c['tunica']), 'bracoL', .04, 'tunica').grad(oz - 10, oz + 8, .78, 1.12)
    om.pinta(lambda V, C: C * (1 + .13 * dobras(V) * ss(oz + 6, oz - 5, V[:, 2]))[:, None])
    om.pinta(lambda V, C: mix(mix(C, H(c['tunica2']), ss(oz - 4.2, oz - 4.7, V[:, 2])), H(c['ouro']), ss(oz - 7.2, oz - 7.7, V[:, 2])))
    om.prende('bracoL', 'peito', .35 * ss(oz - 4, oz + 8, om.V[:, 2])); om.V = om.V
    omR = om.espelha('ombroR', troca); pc.append(omR)
    def brc(p):
        d = np.maximum(cone(p, (ox, oy, ze - 5), (ox, oy, zw + 1), 7.0 * k, 5.4 * k), np.maximum(p[..., 2] - (ze - 5), zw + 1 - p[..., 2]))
        return une(d, toro(p, (ox, oy, ze - 5.5), 6.4 * k, 1.5, 1.4), toro(p, (ox, oy, zw + 2), 5.0 * k, 1.4, 1.3), toro(p, (ox, oy, ze - 12), 6.0 * k, 1.0, 1.4))
    br = esculpe('bracelL', brc, (ox - 11, -10, zw - 3), (ox + 11, 12, ze - 1), .6, H(c['couro']), 'antebL', .25, 'couro').grad(zw, ze - 4, .74, 1.14)
    br.pinta(lambda V, C: mix(C, H(c['ouro']), .85 * ss(1.4, .9, np.abs(V[:, 2] - ze + 12)))); pc += [br, br.espelha('bracelR', troca)]
    # mãos: punho (R sempre, L relaxada) — dedos expostos, luva sem dedos
    def punho(p, x):
        s = np.sign(x); zc_ = zw - 6.6
        d = caixa(p, (x, oy, zc_), (4.0, 5.2, 5.2), 2.8)
        for i in range(4):
            y = oy - 4.6 + i * 2.9
            d = sune(.6, d, cone(p, (x + s * 1.5, y, zc_ - 4.4), (x - s * 3.4, y, zc_ - 3.6), 1.9, 1.7))
        return sune(1, d, cone(p, (x - s * 3.4, oy - 4.5, zc_ + 3), (x - s * 4.0, oy - 5.5, zc_ - 2.6), 2.1, 1.7))
    def aberta(p, x):
        s = np.sign(x); zc_ = zw - 5
        d = caixa(p, (x, oy, zc_), (2.6, 4.8, 5.0), 2.4)
        for i in range(4):
            y = oy - 4.4 + i * 2.8; q = (i - 1.5)
            d = sune(.8, d, cone(p, (x, y, zc_ - 4), (x - s * 1.6, y + q * 1.0, zc_ - 10.5 + abs(q) * .9), 1.75, 1.35))
        return sune(1.2, d, cone(p, (x - s * .6, oy - 4, zc_ + 1), (x - s * 2.4, oy - 9, zc_ - 4), 2.0, 1.5))
    def luvas(V, C):
        return mix(C, H(c['luva']) * (.8 + .035 * np.clip(V[:, 2:3] - zw + 9, 0, 12)), ss(zw - 8.8, zw - 8.0, V[:, 2]))
    mR = esculpe('maoR', lambda p: punho(p, -ox), (-ox - 9, -9, zw - 15), (-ox + 9, 11, zw + 2), .55, H(c['pele']), 'maoR', .08, 'mao').pinta(luvas)
    mL = esculpe('maoL', lambda p: aberta(p, ox), (ox - 9, -13, zw - 19), (ox + 9, 12, zw + 2), .55, H(c['pele']), 'maoL', .08, 'mao').pinta(luvas); pc += [mR, mL]
    # ---- ombreira assimétrica de aço, no braço esquerdo
    s_ = 1; kk = 1.0 if not fem else .84
    def ombreira(p):
        q = p - v(ox + .8, oy, oz + 1); d = 9e9
        for z0, z1, r in ((-2.0, 99, 10.6), (-6.4, -1.4, 11.2), (-10.6, -5.8, 11.4)):
            r *= kk; e = elip(q, (0, 0, -2), (r, r * 1.03, r * .92)); e = np.maximum(e, -(e + 1.8))
            e = np.maximum(e, np.maximum(z0 * kk - q[..., 2], q[..., 2] - z1 * kk)); d = np.minimum(d, e)
            rz = r * np.sqrt(max(0, 1 - ((z0 * kk + 2.6) / (r * .92)) ** 2)); d = np.minimum(d, toro(q, (0, 0, z0 * kk + .4), rz, 1.05, 1.2))
        return np.minimum(d, np.maximum(elip(q, (0, 0, -2), (1.5, r * 1.12, r * 1.04)), -6 * kk - q[..., 2]))
    ob = esculpe('ombreira', ombreira, (ox - 14, -15, oz - 14), (ox + 17, 17, oz + 17), .55, H(c['metal']), 'bracoL', .95, 'metal').grad(oz - 12, oz + 12, .74, 1.10, .06)
    def pob(V, C):
        q = V - v(ox + .8, oy, oz + 1); r = [np.abs(q[:, 2] - z * kk - .4) for z in (-2, -6.4, -10.6)]
        return mix(C, H(c['ouro']), np.maximum.reduce([ss(1.5, 1.0, a) for a in r]) * (np.hypot(q[:, 0], q[:, 1]) > 9.0 * kk))
    ob.pinta(pob)
    ob.prende('bracoL', 'peito', .45 * ss(oz - 6, oz + 6, ob.V[:, 2])); pc.append(ob)
    # ---- gola/cachecol volumoso
    def cachecol(p):
        kx = 1 if not fem else .86
        d = sune(2.2, toro(p, (0, 0, 125.5), 11 * kx, 4.4 * kx, 1.0, (0, .16, 1), (1.08, 1)), toro(p, (0, -1.2, 121), 13.2 * kx, 4.2 * kx, .95, (.10, -.12, 1), (1.12, 1)))
        a = np.arctan2(p[..., 1], p[..., 0]); return d + .55 * np.sin(p[..., 2] * 1.15 + a * 2.2 + 1.2 * np.sin(a * 3))
    cc = esculpe('cachecol', cachecol, (-25, -24, 112), (25, 24, 134), .7, H(c['capa']), 'peito', .03, 'capa').grad(114, 131, .62, 1.12)
    pc.append(cc)
    # ---- panos
    U = lambda n, a, b: np.linspace(a, b, n)
    def grade(nu, nv, f): return np.array([[f(u, w) for w in np.linspace(0, 1, nv)] for u in np.linspace(0, 1, nu)])
    nc = 26; ang = np.linspace(0, 2 * np.pi, nc, endpoint=False)
    comp = 27 if not fem else 24
    rx0, ry0 = (16.6, 11.8) if not fem else (15.6, 11.4)
    def saia(a, w):
        dob = 1 + .055 * w * np.cos(a * 8); abre = 8.5 if not fem else 10
        # frente e costas mais compridas, laterais fendidas
        L = comp * (1 - .16 * np.abs(np.cos(a)) ** 6)
        return np.array([(rx0 + abre * w) * np.cos(a) * dob, (ry0 + (abre - .5) * w) * np.sin(a) * dob + .5, (86.5 if not fem else 88) - L * w])
    rs = np.array([[saia(a, w) for w in np.linspace(0, 1, 6)] for a in ang])
    def cor_saia(uv, V):
        a = uv[:, 0] * 2 * np.pi; w = uv[:, 1]
        C = H(c['tunica'])[None] * (1.0 - .16 * w + .10 * np.cos(a * 8) * w + .05 * ruido(V, 7))[:, None]
        C = C * mix(v(1, 1, 1)[None], v(.92, .92, 1.04)[None], w)
        C = mix(C, H(c['tunica2']), ss(.70, .72, w)); C = mix(C, H(c['ouro']) * .97, ss(.70, .73, w) * ss(.82, .79, w))
        return C
    panos = [Pano('saia', rs, 'pelvis', cor_saia, anel=True, puxa=[0, .10, .06, .045, .035, .03], mat='tunica_saia', arrasto=3.2, vento=.7, dobra=.3)]
    nu, nv = 13, 10
    if not fem:
        def capa(u, w):
            a = (u - .5) * np.pi * 1.02; R = 1 + .05 * np.cos(u * np.pi * 8) * ss(.05, .5, w)
            larg = 21.5 + 9 * w; prof = 12.5 + 5 * w; z = 122.5 - 6 * abs(u - .5) ** 1.5 * 2
            L = 82 + 5 * np.sin(u * 17) + 4 * np.sin(u * 31 + 1) - 14 * (abs(u - .5) * 2) ** 2
            return np.array([np.sin(a) * larg * R, 1 + max(np.cos(a), 0) * prof * R + (1.5 if w > 0 else 0) + 4 * w, z - L * w])
    else:
        def capa(u, w):  # meia-capa curta e assimétrica
            a = (u - .5) * np.pi * 1.0; R = 1 + .05 * np.cos(u * np.pi * 8) * ss(.05, .5, w)
            larg = 19 + 8 * w; prof = 11 + 5 * w; z = 121 - 6 * abs(u - .5) ** 1.5 * 2
            L = 40 + 26 * u + 3 * np.sin(u * 19) - 6 * (abs(u - .5) * 2) ** 2
            return np.array([np.sin(a) * larg * R, 1 + max(np.cos(a), 0) * prof * R + (1.2 if w > 0 else 0) + 3 * w, z - L * w])
    rc = grade(nu, nv, capa)
    def cor_capa(uv, V):
        u, w = uv.T; q = w + .045 * ruido(np.stack([u * 60, w * 40, 0 * u], 1), 6) + .03 * np.sin(u * 37)
        C = H(c['capa'])[None] * (1.10 - .30 * w + .21 * np.cos(u * np.pi * 8) * ss(.05, .4, w) + .06 * ruido(V, 8))[:, None]
        if not fem:   # barra chamuscada com fio de brasa: a marca de "Ashenfall"
            C = mix(C, H(c['capa2']), ss(.74, .90, q)); C = mix(C, H('#ff8a35'), .85 * ss(.030, .008, np.abs(q - .865)))
        else:
            C = mix(C, H(c['capa2']), ss(.80, .81, w)); C = mix(C, H(c['ouro']), ss(.80, .815, w) * ss(.88, .865, w))
        return C
    panos.append(Pano('capa', rc, 'peito', cor_capa, puxa=[0, .05, .02, .008] + [.004] * (nv - 4), mat='capa_pano', arrasto=2.4, dobra=.22, raio=2.4))
    if fem:  # rabo de cavalo trançado
        z0 = 164.; pts = [(0, 16.5 + 13 * np.sin(np.pi * min(w * 1.1, 1)) + 1 * w, z0 - 2 + 5 * np.sin(np.pi * min(w * 2.2, 1)) - 56 * w ** 1.15) for w in np.linspace(0, 1, 10)]
        def rtr(w): return (6.2 * np.sin(np.pi * np.clip(w * .86 + .12, 0, 1)) ** .6 + .3) * (1 + .13 * np.abs(np.sin(w * np.pi * 6.5))) * ss(1.02, .86, w) * ss(-.004, .05, w) + .15
        def cor_tr(uv, V):
            u, w = uv.T; fio = np.sin((w * 6.5 + np.abs(((u * 4) % 2) - 1) * .8) * np.pi)
            C = mix(np.broadcast_to(H(c['cabelo']), (len(u), 3)), H(c['cabelo2']), .5 * ss(0, 1, fio)); C = mix(C, H(c['cabelo']) * v(.55, .48, .5), .6 * ss(-.55, -1, fio))
            C = C * (1.04 - .22 * w)[:, None]
            return mix(C, H(c['capa']), (np.abs(w - .07) < .045) | (np.abs(w - .87) < .03))
        panos.append(Pano('tranca', [pts], 'cabeca', cor_tr, fixas=2, puxa=[0, 0, .03, .01] + [.003] * 6, sub=(1, 6), tubo=rtr, raio=5, brilho=.35, mat='cabelo', arrasto=1.6, dobra=.5))
    # ---- espada
    esp = espada(sk, c)
    cols = [('peito', (0, 1, 113), 'pelvis', (0, .5, 88), 14.8 if not fem else 12.8, 13.4 if not fem else 13),
            ('peito', (-14 * k, 1, 118), 'peito', (14 * k, 1, 118), 11.4 * k, 11.4 * k)]
    for g in (1, -1): cols.append(('peito', (g * 7 * k, 1, 113), 'pelvis', (g * 6 * k, .5, 88), 14.2 * k, 13.2 * k))
    for L, g in (('L', 1), ('R', -1)):
        cols += [('coxa' + L, (g * hx, 0, 77), 'canela' + L, (g * hx, 0, 42), 10.2, 7.6), ('canela' + L, (g * hx, 0, 42), 'pe' + L, (g * hx, 1, 11), 8.2, 7),
                 ('braco' + L, (g * ox, oy, oz), 'anteb' + L, (g * ox, oy, ze), 8.5, 7)]
    return dict(id=id, sk=sk, pecas=pc, panos=panos, arma=esp, cols=cols)

def encolhe(pecas, piv, k):
    for p in pecas: p.V = ((p.V - v(*piv)) * k + v(*piv)).astype(F)

def nzv(a): a = np.array(a, F); return a / np.linalg.norm(a)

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

def constroi(id): return goblin() if id == 'goblin' else heroi(id)
