"""Elmos: gorro de couro, elmo de ferro, elmo de cavaleiro, capuz de barqueiro, elmo fúnebre e o lendário Olhos da Ruína.
Tudo é esculpido em coordenadas da cabeça (centro na origem, olhos em z = -2, queixo em -17) e encolhido no fim por cx.na_cabeca. Um pixel ~ 2,4 unidades daqui."""
import copy
import numpy as np
from base import *
from materiais import cor, Tema
HZ = 161.; LO, HI = (-22, -25, -23), (22, 27, 26)

# ---------------------------------------------------------------- ferramentas
def faz(nome, f, c, brilho=.1, mat=None, lo=LO, hi=HI, passo=.55):
    o = v(0, 0, HZ); return esculpe(nome, lambda p: f(p - o), np.add(lo, o), np.add(hi, o), passo, hexc(c), 'cabeca', brilho, mat or nome)
def pinta(q, f): q.cor = np.clip(f(*(q.V - v(0, 0, HZ)).T, q.cor), 0, 1.9).astype(F); return q      # acima de 1 = luz própria: vence a sombra
def sombreia(q, z0=-14, z1=18, a=.74, b=1.12, m=.05, esc=7): return q.grad(HZ + z0, HZ + z1, a, b, m, esc)
def risco(c, d, larg, forca=.45): return mix(c, c * v(.62, .54, .62), forca * 2 * ss(larg, larg * .5, d))
def dois(q):
    """a peça da esquerda e o espelho dela"""
    r = q.espelha(q.nome + 'R'); r.mat = q.mat; return [q, r]
def casco(p, e=0.): return elip(p, (0, 2.2, 3.5), (16.8 + e, 17.8 + e, 17 + e))
def no_casco(az, z, e=0.):
    """ponto na superfície do casco; az 0 = testa, 90 = orelha esquerda"""
    s = np.sqrt(max(0, 1 - ((z - 3.5) / (17 + e)) ** 2)); a = np.radians(az); return (np.sin(a) * (16.8 + e) * s, 2.2 - np.cos(a) * (17.8 + e) * s, z)
def aba(p): return p[..., 2] - 3.5 + .2 * (p[..., 1] - 2)        # plano da aba: alto na testa, baixo na nuca
def tubo(nome, pts, r0, r1, c, brilho=.1, mat=None, n=9, chato=None, passo=.5, exp=1.):
    """tubo pela curva de 3 pontos (ou lista maior); chato = (normal, k) achata como folha"""
    P = bez(*pts, n) if len(pts) == 3 else np.array(pts, float); t = np.linspace(0, 1, len(P)) ** exp; R = r0 + (r1 - r0) * t if np.isscalar(r1) else np.interp(t, np.linspace(0, 1, len(r1)), r1)
    m = max(R) + 2; lo, hi = P.min(0) - m, P.max(0) + m; A = np.eye(3)
    if chato: u = np.array(chato[0], float); u /= np.linalg.norm(u); A = A + (chato[1] - 1) * np.outer(u, u)
    PA = P @ A; return faz(nome, lambda p: np.minimum.reduce([cone(p @ A.astype(F), PA[i], PA[i + 1], R[i], R[i + 1]) for i in range(len(P) - 1)]), c, brilho, mat, lo, hi, passo)
def joia(x, y, z, r, rz, mat, nome='olho_gema'):
    """pedra com luz própria, clara no alto à esquerda"""
    a, b, c = (hexc(cor(mat, t)) for t in (2.8, 3.6, 5)); q = faz(nome, lambda p: elip(p, (x, y, z), (r, r * .9, rz)), cor(mat, 4), .1, None, (x - r - 1, y - r - 1, z - rz - 1), (x + r + 1, y + r + 1, z + rz + 1), .4)
    return pinta(q, lambda X, Y, Z, C: mix(mix(np.broadcast_to(a * 1.25, C.shape), b * 1.35, ss(-.5, .1, (Z - z) / rz)), c * 1.2, ss(.45, .8, (Z - z) / rz - (X - x) / r * .4)))
def olhos(c, x=5.4, y=-19, z=-2.4, rx=2.5, rz=1.7, tom=3.7):
    """par de olhos acesos"""
    e = hexc(cor(c, tom)) * 1.5; return [pinta(faz('olhos', lambda p: np.minimum(*[elip(p, (g * x, y, z), (rx, 1.8, rz)) for g in (1, -1)]), c='#ffffff', mat='olho_aceso', lo=(-x - rx - 1, y - 3, z - rz - 1), hi=(x + rx + 1, y + 3, z + rz + 1), passo=.4), lambda X, Y, Z, C: np.broadcast_to(e, C.shape))]
def cabelo(cx, fica, aperta=None):
    """o cabelo do herói, só onde fica(x, y, z) é verdade; aperta(x, y, z) -> escala em volta do eixo da cabeça"""
    h = copy.copy(cx.padrao(None, 'cabelo')[0]); k = .80 if not cx.fem else .79; o = np.array([0, 1, 143.]); L = (h.V - o) / k + o - (0, 0, HZ); x, y, z = L.T; ok = fica(x, y, z); h.T = h.T[ok[h.T].all(1)]
    if aperta is not None: s = aperta(x, y, z)[:, None]; L = np.c_[(L[:, :2] - (0, 2)) * s + (0, 2), z]; h.V = ((L + (0, 0, HZ) - o) * k + o).astype(F)
    return [h]
def tranca(cx): return cx.padrao(None, 'tranca') if cx.fem else []

# ---------------------------------------------------------------- enfeites de raridade
def pena(x=16.5, y=3, z=5, alt=27, c='pano_v'):
    """incomum: pena grande que sobe e cai para trás, presa na têmpora esquerda"""
    P = bez((x, y, z), (x + 5, y + 1, z + alt * .62), (x + 9.5, y + 11, z + alt), 11); q = tubo('pena', P, 1, [1.0, 3.6, 5.2, 5.6, 4.8, 2.8, .8], cor(c, 4.5), .05, chato=((-.55, -.80, .2), 2.6)); rg = ss(.35, .0, 1)
    def f(X, Y, Z, C):
        D = np.linalg.norm(np.stack([X, Y, Z], 1)[:, None] - P[None], axis=2); d, j = D.min(1), D.argmin(1); C = mix(C, hexc(cor(c, 3)), .75 * ss(1.4, 3.6, d)); C = mix(C, hexc(cor(c, 5.2)), ss(1.3, .5, d) * .9); return C * (.82 + .03 * j)[:, None]
    pinta(q, f); q.prende('cabeca', 'mecha', .55 * ss(z + 6, z + alt, q.V[:, 2] - HZ)); return [q]
def crista(c, H=8.5, a0=38, a1=172, w=4.5, base=casco, dente=1.1, peso=.35):
    """raro: crista de crina no meio do casco, da testa à nuca; dá tufo de frente e leque de perfil"""
    def ang(p): return np.degrees(np.arctan2(p[..., 2] - 3.5, -(p[..., 1] - 2.2)) % (2 * np.pi))
    def f(p):
        t = ang(p); d = base(p); u = np.clip((t - a0) / (a1 - a0), 0, 1); h = H * np.sin(np.pi * np.clip(u * .86 + .12, 0, 1)) ** .6 + dente * np.sin(t * .42); return np.maximum(np.maximum(d - h, np.abs(p[..., 0]) - w * (1 - .35 * np.clip(d / H, 0, 1))), np.maximum(-d - 2, np.maximum(a0 - t, t - a1) * .3))
    q = faz('crista', f, cor(c, 4), .06, None, (-6, -28, -12), (6, 34, 34))
    def g(X, Y, Z, C): p = np.stack([X, Y, Z], 1); d = base(p); t = ang(p); C = mix(C * .70, hexc(cor(c, 4.7)), ss(.5, H * .8, d)); return C * (1 + .17 * np.sin(t * .42))[:, None]
    pinta(q, g); q.prende('cabeca', 'mecha', peso * ss(2, H, base(q.V - v(0, 0, HZ)))); return [q]
def chifre(nome, pts, r0, r1, c, brilho=.75):
    """chifre: curva grossa na raiz, ponta clara, anéis"""
    q = tubo(nome, pts, r0, r1, cor(c, 4), brilho, 'chifre', 12); P = bez(*pts, 24)
    def f(X, Y, Z, C): t = np.linalg.norm(np.stack([X, Y, Z], 1)[:, None] - P[None], axis=2).argmin(1) / 23; return mix(C * .78, hexc(cor(c, 5)), ss(.1, .85, t)) * (1 - .22 * (np.sin(t * 34) > .5) * (t < .5))[:, None]
    return dois(pinta(q, f))
def chifres(c='ouro', z=6, menor=True):
    """épico: par grande que abre e sobe, par menor por dentro"""
    return chifre('chifre', ((14, -2, z), (32, -3, z - 2), (26, 3, z + 23)), 3.3, 1.2, c) + (chifre('chifrinho', ((11.5, 1, z + 9), (20, 1, z + 10), (17, 3, z + 21)), 2.3, 1.0, c) if menor else [])
def diadema(T, zg, r, e=1.6, yg=None, asas=True, alto=8):
    """raro e épico: losango de ouro com a pedra na testa e duas asas de ouro que sobem para as têmporas"""
    x, y, z = no_casco(0, zg, e); y = y if yg is None else yg; k = 1 + .15 * (r - 2); o = T.orla; s = []
    lo = faz('losango', lambda p: np.maximum(np.abs(p[..., 0]) * .78 + np.abs(p[..., 2] - zg) * .5 - 3.6 * k, np.abs(p[..., 1] - y) - 1.5), cor(o, 4), .75, 'ouro', (-7, y - 3, zg - 10), (7, y + 3, zg + 10), .45); s += [lo, joia(0, y - 1.3, zg, 2.5 * k, 3.5 * k, T.gema)]
    if asas: P = [no_casco(a, zg - 1 + alto * u ** 1.3, e + .2 + 2.6 * max(0, u - .75) * 4) for a, u in zip((4, 20, 36, 52, 68, 82), np.linspace(0, 1, 6))]; s += dois(tubo('asa', P, 1.9, 1.0, cor(o, 4), .75, 'ouro'))
    return s
def medalha(T, zg, e=1.6, y=None):
    """incomum: disco de latão com pedra verde"""
    y = no_casco(0, zg, e)[1] if y is None else y; return [faz('medalha', lambda p: elip(p, (0, y, zg), (4.2, 1.8, 4.2)), cor(T.orla, 4), .75, 'ouro', (-6, y - 3, zg - 6), (6, y + 3, zg + 6), .45), joia(0, y - 1.3, zg, 2.5, 2.5, T.gema)]
def queixo():
    """fundo escuro dos elmos fechados: esconde queixo e pescoço quando o corpo rola"""
    return [faz('queixo', lambda p: np.maximum(elip(p, (0, -2, -13), (11.5, 13.5, 10.5)), -21.5 - p[..., 2]), '#1a1422', 0, 'vazio', (-13, -17, -23), (13, 13, 0))]
def metal(T, tom=4): return cor(T.metal, tom + T.tom * 2 - (.55 if T.metal == 'prata' else .1))

# ---------------------------------------------------------------- modelos
def gorro(cx, T, r):
    m, tm = (('couro', 3.9), ('couro', 4.3), ('couro2', 4.1), ('capa', 4.2))[r]; o = T.orla if r else 'couro2'; c = cor(m, tm)
    if r == 0: c = '#8a6a4b'       # couro gasto, mais frio que o cabelo
    cp = faz('gorro', lambda p: np.maximum(casco(p), -aba(p)), c, .2)
    def f(x, y, z, C): return risco(C, np.abs(x), 2.4, .5)
    pinta(sombreia(cp, 0, 20, .80, 1.14, .025), f)
    fx = faz('faixa', lambda p: np.maximum(casco(p, 1.9), np.abs(aba(p)) - 2.7), cor(o, 4 if r else 3.1), .75 if r else .1, 'ouro' if r else 'faixa', passo=.5)
    rb = [] if r else sum([dois(faz('rebite', lambda p, c=no_casco(a, za, 2.2): esfera(p, c, 1.7), cor('ferro', 5), .75, 'aro', np.subtract(no_casco(a, za, 2.2), 3), np.add(no_casco(a, za, 2.2), 3), .4)) for a, za in ((26, 6.6), (66, 5), (128, 1.6))], [])
    def orelha(p):
        d = elip(p, (0, 1.5, 2), (18.0, 17.8, 24)); z = p[..., 2]; w = 2.2 + 6.0 * ss(-19, -7, z); return np.maximum(np.maximum(d, -d - 3.4), np.maximum(np.abs(p[..., 1] - .5) - w, np.maximum(aba(p), -18 - z)) * .9)
    ab = faz('orelha', orelha, c, .08, None, (6, -12, -21), (21, 13, 9), .5); pinta(sombreia(ab, -18, 6, .72, 1.06), lambda x, y, z, C: risco(C, np.abs(np.abs(y - .5) - 2.2 - 6 * ss(-19, -7, z) + 1.8), 1.1, .4))
    s = [cp, fx] + rb + dois(ab) + cabelo(cx, lambda x, y, z: (z - 3.5 + .2 * (y - 2) < 1.5) & ((np.abs(x) < 10.5) | (y > 9) | (y < -8)), lambda x, y, z: 1 - .10 * ss(-4, 4, z)) + tranca(cx)
    if r == 1: s += medalha(T, 6.8, 2) + pena()
    if r >= 2: s += diadema(T, 8.5, r, 2.2) + crista(T.pano, 9, 62, 138, 4.8)
    if r == 3: s += chifres()
    return s

def ferro(cx, T, r):
    c = metal(T, 4 if r else 3.7); o = T.orla if r else T.metal; co = cor(o, 4 if r else 4.6)
    cp = pinta(sombreia(faz('casco', lambda p: np.maximum(casco(p, .3), -aba(p)), c, .58), 0, 20, .86, 1.12, .02 + .05 * (r == 0)), lambda x, y, z, C: risco(C, np.abs(np.abs(x) - 3.4), 1.1, .3))
    fx = faz('faixa', lambda p: np.maximum(casco(p, 2), np.abs(aba(p)) - 2.6), co, .75, 'ouro' if r else 'aro', passo=.5); ar = faz('aresta', lambda p: np.maximum(np.maximum(casco(p, 1.9), np.abs(p[..., 0]) - 1.9), -aba(p)), co, .75, 'ouro' if r else 'aro', passo=.5)
    nz = faz('nasal', lambda p: caixa(p, (0, -18.0, -.8), (2.1, 1.5, 7.6), .9), metal(T, 4.1), .5, 'nasal', (-5, -22, -11), (5, -14, 9), .45)
    def face(p):
        d = elip(p, (0, .5, 1), (18.0, 18.6, 24)); y, z = p[..., 1], p[..., 2]; return np.maximum(np.maximum(d, -d - 2.8), np.maximum(np.maximum(y - 4 - .15 * z, -7.5 - y + .18 * (z + 6)), np.maximum(aba(p), -18.5 - z + .25 * np.abs(y + 5))))
    fc = pinta(sombreia(faz('face', face, c, .7 if r else .45, None, (4, -19, -22), (21, 8, 9), .5), -18, 6, .78, 1.08), lambda x, y, z, C: risco(C, np.abs(y - 1.5 - .15 * z), 1.2, .4))
    def nuca(p): d = elip(p, (0, 1.5, 2), (17.6, 18.4, 24)) - 2.2 * ss(-4, -14, p[..., 2]); return np.maximum(np.maximum(d, -d - 2.6), np.maximum(5 - p[..., 1], np.maximum(aba(p), -11.5 - p[..., 2])))
    nu = pinta(sombreia(faz('nuca', nuca, c, .6 if r else .4, 'face', (-22, 3, -14), (22, 26, 6)), -12, 2, .78, 1.05), lambda x, y, z, C: risco(C, np.abs(z + 6.3), 1.1, .5))
    s = [cp, fx, ar, nz, nu] + dois(fc) + cabelo(cx, lambda x, y, z: ((z < -9) & (y > 6)) | ((z < 0) & (y < -8)), lambda x, y, z: np.full(len(x), .93)) + tranca(cx)
    if r == 1: s += medalha(T, 6.8, 2.2) + pena()
    if r >= 2: s += diadema(T, 8.5, r, 2.4) + crista(T.pano, 8.5, 48, 172, 4.4)
    if r == 3: s += chifres()
    return s

def fechado(p): return sune(5, casco(p), elip(p, (0, .4, -5.5), (15.6, 18.6, 15.2)), elip(p, (0, -7, -14), (6, 11, 7))) - .9 * ss(6, 0, np.abs(p[..., 0])) * (p[..., 1] < 0)
def cavaleiro(cx, T, r):
    c = metal(T, 4 if r else 3.5); o = T.orla if r else T.metal; co = cor(o, 4 if r else 4.7); mt = 'ouro' if r else 'aro'
    zf = lambda p: p[..., 2] + 1.6 - .07 * np.abs(p[..., 0])
    def f(x, y, z, C):
        fr = y < 0
        for a in (5.6, 9.6): C = mix(C, C * v(.34, .30, .40), ss(1.2, .8, np.abs(np.abs(x) - a)) * (z < -7.5) * (z > -14) * fr)
        return risco(C, np.abs(y - 3 + .1 * z), 1.2, .32)
    cp = pinta(sombreia(faz('elmo', lambda p: np.maximum(fechado(p), -18.8 - p[..., 2] + .1 * (p[..., 1] - 4)), c, .58), -16, 18, .78, 1.12, .02 + .04 * (r == 0)), f)
    fe = faz('fenda', lambda p: np.maximum(np.maximum(fechado(p) - .5, np.abs(zf(p)) - 2.0), np.maximum(p[..., 1] + 3, np.abs(p[..., 0]) - 14)), '#0d0a12', 0, 'olho_fenda', (-17, -24, -7), (17, 0, 5), .45)
    te = faz('tesoura', lambda p: np.maximum(fechado(p) - 1.5, np.minimum(np.abs(zf(p) - 4.0) - 1.7, np.maximum(np.maximum(np.abs(p[..., 0]) - 1.6, zf(p) - 4), p[..., 1] + 2))), co, .75, mt, passo=.5)
    rb = [faz('rebite', lambda p: esfera(p, (15.9, -4.5, -6.5), 2.0), co, .75, mt, (12, -8, -10), (19, -1, -3), .45)]
    s = [cp, fe, te] + queixo() + dois(rb[0]) + tranca(cx)
    if r == 1: s += medalha(T, 8.2, 1.8) + pena()
    if r >= 2: s += diadema(T, 10, r, 2)
    if r >= 2:   # penacho de torneio: crista que cai pela nuca
        cr = crista(T.pano, 9, 66, 168, 4.4); cd = tubo('cauda', ((0, 20, 13), (0, 35, 9), (0, 30, -13)), 1, [3.2, 4.6, 4.4, 3.2, 1.0], cor(T.pano, 4), .06, 'crista', 11, passo=.55); pinta(cd, lambda x, y, z, C: C * (.96 + .2 * np.sin(z * .9 + x * 1.2))[:, None]); cd.prende('cabeca', 'mecha', .9 * ss(18, 32, cd.V[:, 1])); s += cr + [cd]
    if r == 3: s += chifres(z=7)
    return s

def barqueiro(cx, T, r):
    tm = (3.7, 4.1, 4.4, 4.2)[r]; c = cor('cera', tm); o = T.orla if r else 'bronze'
    fora = lambda p: sune(7, elip(p, (0, 1.5, 3.5), (18.4, 22, 19)), elip(p, (0, 11, 13), (9, 12, 9)), elip(p, (0, 1.5, -17), (20.5, 17.5, 7.5)))
    boca = lambda p: elip(p, (0, -19, -2.5), (11.5, 13, 14.5))
    cp = faz('capuz', lambda p: np.maximum(ssub(1.5, fora(p) - .7 * np.sin(np.arctan2(p[..., 0], -p[..., 1]) * 9) * ss(-2, -18, p[..., 2]), boca(p)), -21.5 - p[..., 2] + .002 * p[..., 0] ** 2), c, .05)
    def f(x, y, z, C):
        b = boca(np.stack([x, y, z], 1)); C = mix(C, C * v(.5, .48, .56), .9 * ss(.9, .0, b)); C = risco(C, np.abs(b - 6.2 - .6 * np.sin(z * .3)) + 9 * (y > 3), 1.5, .38); C = risco(C, np.abs(np.abs(x) - 7 - .25 * (16 - z)) + 9 * (y < 7), 1.5, .35); return C
    pinta(sombreia(cp, -20, 20, .74, 1.14, .07), f)
    vz = faz('vazio', lambda p: elip(p, (0, -3, -4.5), (13.2, 16.9, 17)), '#17121f', 0, 'vazio'); ro = faz('rolo', lambda p: np.maximum(np.abs(boca(p) - .9) - 1.5, np.abs(fora(p) + .2) - 1.5), cor(o, 4 if r else 3.6), .75 if r else .08, 'ouro' if r else 'rolo', (-16, -26, -21), (16, 0, 17), .5)
    bx = faz('broche', lambda p: elip(p, (0, -16.8, -17.6), (4, 2, 3.4)), cor(o, 4), .75, 'ouro', (-6, -21, -22), (6, -12, -13), .45)
    s = [cp, vz, ro, bx] + queixo() + olhos(T.gema or 'ambar')
    if r: s += [joia(0, -18.6, -17.6, 2.3, 2.2, T.gema)]
    if r == 1: s += pena(16, 4, 7, 24)
    if r >= 2:
        arc = lambda p: np.maximum(np.abs(boca(p) - 7.2) - 1.5, np.maximum(np.abs(fora(p)) - 1.5, -6 - p[..., 2])); s += [faz('arco', arc, cor(o, 4), .75, 'ouro', (-21, -26, -10), (21, 6, 25), .5)] + crista(T.pano, 6.5, 62, 165, 4, fora)
        s += [faz('losango', lambda p: elip(p, (0, -17.0, 15.5), (4.2, 2.2, 5.4)), cor(o, 4), .75, 'ouro', (-7, -22, 8), (7, -12, 23), .45), joia(0, -18.4, 15.5, 2.7, 3.6, T.gema)]
    if r == 3: s += chifres(z=7)
    return s

def funebre(cx, T, r):
    c = cor('negro', 4.0 + .15 * r); o = T.orla; os_ = 'osso'
    capa = lambda p: sune(4, casco(p), elip(p, (0, 2.5, -4), (16.8, 17, 15.5)))
    fr = faz('forro', lambda p: elip(p, (0, -.5, -4), (15.6, 15.4, 15.6)), '#1a1422', 0, 'vazio')
    cp = pinta(sombreia(faz('coifa', lambda p: np.maximum(capa(p), np.maximum(-15 - p[..., 2], -6 - p[..., 1] - 1.6 * (p[..., 2] - 4))), c, .5), -14, 18, .76, 1.14), lambda x, y, z, C: risco(risco(C, np.abs(x) + 9 * (y < 0), 1.4), np.abs(z + 5) + 9 * (y < 4), 1.2))
    def cav(p):
        d = sune(3, elip(p, (0, -2, 2), (15.0, 17.6, 12.0)), elip(p, (0, -5.5, -11.5), (10.2, 14.4, 7.6))); d = sune(2, d, cone(p, (-10.5, -11.5, -6.5), (10.5, -11.5, -6.5), 3, 3)); return np.maximum(d, p[..., 1] + 2)
    def orb(p): return np.minimum(*[((p[..., 0] - g * 5.9) / 4.1) ** 2 + ((p[..., 2] + .8) / 4.3) ** 2 - 1 for g in (1, -1)]) * 2
    cv = faz('caveira', cav, cor(os_, 4.0), .08, None, (-18, -24, -22), (18, 2, 18), .5)
    def f(x, y, z, C):
        ax = np.abs(x); ne = v(.10, .07, .10); C = mix(C, ne, ss(.4, -.2, np.maximum(ax - 2.2 * np.clip((-5.4 - z) / 4, 0, 1), -10 - z)) * (z < -5) * (y < -10))
        C = mix(C, C * v(.36, .28, .30), ss(1.2, .8, np.abs(z + 14)) * (ax < 7.5) * (y < -6)); return mix(C, C * v(.5, .4, .4), ss(.9, .5, np.abs((ax % 4) - 2)) * (z < -12) * (z > -17.5) * (ax < 7.5) * (y < -6))
    pinta(sombreia(cv, -18, 12, .76, 1.08, .05), f); oc = faz('orbita', lambda p: np.maximum(np.maximum(cav(p) - .7, orb(p)), p[..., 1] + 8), '#120c14', 0, 'olho_orbita', (-12, -24, -7), (12, -6, 5), .45)
    s = [cp, fr, cv, oc] + queixo() + olhos(T.gema or 'pano_s', 5.9, -19, -1.6, 1.7, 1.7) + tranca(cx)
    bd = lambda p: p[..., 2] - 13 + .5 * (p[..., 1] + 8)
    if r: s += [faz('testa', lambda p: np.maximum(casco(p, 1.6), np.abs(bd(p)) - 1.9), cor(o, 4.2), .75 if r > 1 else .2, 'ouro' if r > 1 else 'caveira', passo=.5)]
    if r < 1: s += chifre('chifre', ((12, 1, 12), (24, 1, 11), (22, -2, 25)), 2.8, 1.0, os_, .15)
    if r == 1: s += medalha(T, 14, 1.4) + pena(15, 4, 9, 24)
    if r >= 2: s += diadema(T, 14.5, r, 1.6, asas=True, alto=6) + crista(T.pano, 8, 75, 165, 4.4)
    if r == 3: s += chifres(z=5, menor=False) + chifre('ossinho', ((11, 1, 15), (19, 1, 16), (17, -1, 27)), 2.3, 1.0, os_, .15)
    return s

def olhos_da_ruina(cx, t=0, r=3):
    """elmo da cidade caída: pedra escura rachada, quatro chifres negros, fogo na viseira e no topo"""
    br = [hexc(cor('brasa', k)) for k in (3, 4, 4.8)]
    cp = faz('ruina', lambda p: np.maximum(fechado(p) - .4 * ruido(p, 5), np.maximum(-18.8 - p[..., 2] + .1 * (p[..., 1] - 4), -caixa(p, (0, -18, -17), (2.4, 9, 6.5), 1))), cor('pedra', 2.9), .3)
    R = [np.array(k, float) for k in ([(8, 20), (5, 14), (9, 10), (6.5, 5)], [(-8.5, -6), (-11, -10), (-8, -13), (-9.5, -17)])]
    def f(x, y, z, C):
        for P in R:
            d = np.min([np.linalg.norm(np.stack([x, z], 1) - a - np.clip(((np.stack([x, z], 1) - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1)[:, None] * (b - a), axis=1) for a, b in zip(P, P[1:])], 0); C = mix(C, br[1] * 1.4, ss(1.5, .9, d) * (y < 3))
        return C
    pinta(sombreia(cp, -18, 20, .70, 1.16, .10, 5), f)
    zo = lambda p: p[..., 2] + 3.4 - .42 * np.abs(p[..., 0])
    ol = faz('olhar', lambda p: np.maximum(np.maximum(fechado(p) - .9, np.abs(zo(p) - .2) - 2.8 + .07 * np.abs(p[..., 0])), np.maximum(p[..., 1] + 3, 2.9 - np.abs(p[..., 0]))), cor('brasa', 5), 0, 'olho_brasa', (-19, -24, -8), (19, 0, 9), .45); pinta(ol, lambda x, y, z, C: mix(np.broadcast_to(br[2] * 1.5, C.shape), br[0] * 1.5, ss(8, 15, np.abs(x))))
    fd = faz('fenda', lambda p: np.maximum(np.maximum(fechado(p) - .4, np.abs(zo(p)) - 4.4), np.maximum(p[..., 1] + 1, np.abs(p[..., 0]) - 15.5)), '#0d0a12', 0, 'olho_fenda', (-19, -24, -12), (19, 2, 12), .45)
    sb = faz('sobrolho', lambda p: np.maximum(np.maximum(fechado(p) - 2.4, np.abs(zo(p) - 5.2) - 1.6), p[..., 1] - 1), cor('negro', 3.6), .5, 'sobrolho', (-21, -25, -8), (21, 3, 17), .5); na = faz('nariz', lambda p: np.maximum(np.maximum(fechado(p) - 2.2, np.abs(p[..., 0]) - 1.8 - 1.2 * ss(4, 9, p[..., 2])), np.maximum(-10 - p[..., 2], p[..., 2] - 15 + np.abs(p[..., 0]))), cor('ouro', 3.4), .75, 'ouro', (-6, -25, -13), (6, 0, 20), .45)
    s = queixo() + [cp, fd, ol, sb, na, joia(0, no_casco(0, 9.5, 3)[1], 9.5, 2.6, 3.8, 'brasa')] + chifre('chifre', ((13, 2, 8), (37, 3, 7), (25, -4, 35)), 4.0, 1.1, 'negro', .5) + chifre('chifrinho', ((14, 2, -5), (28, 2, -8), (26, -2, 6)), 2.7, 1.0, 'negro', .5)
    fg = crista('brasa', 11, 62, 150, 4.4, dente=2.6, peso=.7)[0]; pinta(fg, lambda x, y, z, C: mix(mix(np.broadcast_to(br[2] * 1.3, C.shape), br[1] * 1.3, ss(1, 6, d := casco(np.stack([x, y, z], 1)))), br[0] * 1.2, ss(6, 11, d))); fg.mat = 'olho_fogo'
    return s + [fg] + tranca(cx)

MODELOS = (gorro, ferro, cavaleiro, barqueiro, funebre)
def elmo(cx, t, r):
    """na_cabeca só no que é novo: cabelo e trança já vêm encolhidos"""
    T = Tema(t, r); return acerta(cx, MODELOS[t - 1](cx, T, r))
def acerta(cx, s): n = [p for p in s if hasattr(p, 'ossos') and p.nome != 'cabelo']; cx.na_cabeca(n); return s
PECAS = {'elmo': elmo}
LENDARIOS = {'olhos-da-ruina': lambda cx, t=0, r=3: acerta(cx, olhos_da_ruina(cx))}
