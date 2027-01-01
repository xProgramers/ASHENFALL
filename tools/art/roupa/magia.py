"""Roupa de mago: cinco túnicas e cinco chapéus (modelos 6 a 10 do torso e do elmo), nos mesmos quatro acabamentos das outras peças.
O modelo dá o corte e o pano do comum; a raridade dá a cor, a orla, a pedra e a capa."""
import numpy as np
from base import *
from materiais import cor as M, Tema as _Tema
import torso as R, elmo as E
H = hexc; PI = np.pi
COMUM = (('corda', 3.0), ('pano_s', 2.05), ('couro2', 3.3), ('cera', 3.3), ('veu', 2.3))      # linho cru, lã tingida de barro, lã escura, pano encerado, luto
class Tema(_Tema):
    """t de 1 a 5 aqui dentro. Orla: cordão no comum, latão, ouro; osso no modelo do Pranto"""
    def __init__(s, t, r):
        super().__init__(t, r); s.lã, s.tl = COMUM[t - 1] if r == 0 else (('pano_v', 'pano_a', 'pano_r')[r - 1], (3.2, 3.3, 3.1)[r - 1])
        if t >= 4 and r: s.tl -= .5      # em Mourning o mesmo tingimento, mais fundo
        s.orla = ('corda' if t < 4 else ('bronze' if t == 4 else 'osso')) if r == 0 else ('osso' if t == 5 and r == 1 else s.orla)
    def pn(s, d=0.): return M(s.lã, s.tl + d)

# ---------------------------------------------------------------- túnicas
def manga(cx, c, orla, boca=10.5, br=.03):
    """manga de sino: justa no ombro, aberta do cotovelo ao punho"""
    k = cx.k; x, y, z1 = cx.ox, cx.oy, cx.zw + 3
    def f(p):
        fora = sune(4, cx.braco(p) - 1.1, cone(p, (x, y, cx.ze + 4), (x + 1.2, y + 1.8, z1), 6.6 * k, boca * k)); dentro = cone(p, (x, y, cx.ze - 2), (x + 1.2, y + 1.8, z1), 4.5 * k, (boca - 2) * k)
        return np.maximum(np.maximum(fora, z1 - p[..., 2]), np.where(p[..., 2] < z1 + 5, -dentro, -9))
    q = R.gr(cx.no_braco('manga', f, c, br, 'manga', .7, folga=18), z1, cx.oz, .74, 1.1); return R.racha(q, lambda V: V[:, 2] < z1 + 4.2, orla, .5, 'punho') if orla else q
def barra(cx, T, desce=15., abre=.16, orla=None, fenda=None, rasga=0., bicos=(0, 0.)):
    """saia comprida até a canela: o pano já simulado, alongado e aberto embaixo"""
    s = R.saia(cx, T.pn(), 1, bicos, orla, listra=.17, abre=fenda, rasga=rasga)
    for p in s: R.solta(p, lambda V, N, uv: V + np.c_[V[:, :2] - V[:, :2].mean(0), 0 * V[:, 2]] * (abre * uv[:, 1:]) - np.array([0, 0, desce]) * uv[:, 1:])
    return s
def estrelas(cx, T, n=2):
    """épico: cristais que se erguem dos ombros"""
    o = np.array([cx.ox, cx.oy, cx.oz]); L = [((7, 1, 8), (12, 1, 21), 3.6), ((13, 0, 3), (23, 0, 11), 3.0)][:n]
    f = lambda p: une(*[np.minimum(cone(p, o + a, o + b, r, .8), cone(p, o + a, o + np.array(a) * .6, r, 1.6)) for a, b, r in L]); q = cx.no_ombro('cristal', f, M(T.gema, 4.3), .35, 'olho_cristal', .55, 32, 20, 26)
    return [x.pinta(lambda V, C: mix(C, H(M(T.gema, 5.6)), .8 * ss(cx.oz + 8, cx.oz + 18, V[:, 2]))) for x in q]
def faixa(cx, T, cor, br, w=5.2, z0=102):
    """estola: tira de pano na frente, do pescoço ao cinto"""
    return [cx.no_tronco('estola', lambda p: np.maximum(cx.tronco(p) - 2.4, np.maximum(np.maximum(z0 - p[..., 2], p[..., 2] - 136), np.maximum(np.abs(np.abs(p[..., 0]) - 6.4 * cx.k) - w / 2, p[..., 1]))), cor, br, 'estola', .6)]
def tunica(cx, t, r):
    T = Tema(t, r); c, esc = T.pn(), T.pn(-.9); o = T.c('orla', 4) if r else M(T.orla, 3.6); k = cx.k; P = R.gr([cx.no_tronco('veste', lambda p: np.maximum(R.quadril(cx)(p) - 1.3, 84 - p[..., 2]), c, .03, 'veste', .8)], 92, 134, .76, 1.1)
    P[0].pinta(lambda V, C: mix(C, H(esc), .6 * ss(.35, .8, np.sin(np.arctan2(V[:, 1], V[:, 0]) * 9)) * ss(118, 104, V[:, 2])))
    P += manga(cx, c, o if r or t > 2 else None, (8.2, 9.6, 11, 10.4, 11.4)[t - 1]); ouro = o if r else None
    if t == 1:      # aprendiz: reta, cinto de corda com a ponta caída
        P += barra(cx, T, 23, .16, ouro) + R.gola(cx, esc, .05, ouro, 3) + R.cinto(cx, T, M('corda', 4) if r else M('couro', 2.8), .06, pedra=r > 0, fivela='latao', h=2.6)
    elif t == 2:    # linho: pelerine curta nos ombros
        P += barra(cx, T, 25, .2, ouro) + R.manto(cx, T.pn(-.5), .8, o if r else M('corda', 3.4)) + R.gola(cx, c, .05, ouro, 4) + R.cinto(cx, T, M('couro', 3.3), .12, pedra=r > 0, fivela='latao')
    elif t == 3:    # mago: fenda na frente com outro pano, estola bordada
        P += barra(cx, T, 27, .26, o, (T.pn(1.1) if r else M('pano_s', 3), .34)) + faixa(cx, T, o, .5) + R.manto(cx, T.pn(-.6), .7, o) + R.gola(cx, T.pn(-.4), .05, o, 6) + R.cinto(cx, T, M('couro', 3) if r < 3 else M('ouro', 3.7), .14 if r < 3 else .7, pedra=r > 0, fivela='latao')
    elif t == 4:    # vigília: pano grosso em duas camadas contra a chuva
        P += barra(cx, T, 27, .28, ouro, (M('abismo', 2.4), .3)) + R.manto(cx, M('cera', 3 + .2 * r), 1, o) + R.gola(cx, M('cera', 2.6), .08, ouro, 6) + R.cinto(cx, T, M('couro2', 3), .12, pedra=r > 0, fivela='bronze')
    else:           # pranto: luto rasgado, contas de osso
        P += barra(cx, T, 29, .3, None, None, .3) + R.manto(cx, M('negro', 3.2), .95, o if r else M('osso', 3.6), bicos=(7, .22)) + R.gola(cx, M('negro', 3), .1, o if r else M('osso', 3.6), 7) + R.cinto(cx, T, M('negro', 3.2), .2, pedra=r > 0, fivela='osso')
        P += [cx.no_tronco('contas', lambda p: une(*[esfera(p, (x * k, R.ysup(cx, z, 2.6, x * k) - 1.4, z), 2.1) for x, z in ((0, 109), (-5.5, 113), (5.5, 113), (-9.5, 120), (9.5, 120))]), M('osso', 4.2), .15, 'osso_c', .5, (-16, -24, 104), (16, 0, 126))]
    if r >= 2 or (t == 4 and r): P += R.capa(cx, T.pn(-.5) if r > 1 else M('cera', 2.9), .98 if t < 5 else 1, (0, 0) if t < 5 else (7, .14), o, dob=.22, larga=1.2 + .08 * r)
    if r == 1: P += R.joia(cx, 127, 3.4, 3.4, T, 2.2, esp=3.4, redonda=True, sai=2.4)
    if r >= 2: P += R.joias(cx, T, 122)
    if r == 3: P += estrelas(cx, T)
    return P

# ---------------------------------------------------------------- chapéus
def chapeu(cx, t, r):
    """copa em cone que dobra para trás e para o lado, aba larga levantada na frente para não tapar os olhos"""
    T = Tema(t, r); c, esc, cl = T.pn(.2), T.pn(-.7), T.pn(1); o = T.orla if r else ('couro2' if t != 5 else 'osso'); co = M(o, 4 if r or t == 5 else 3)
    W = (20.5, 25, 27, 28.5, 27.5)[t - 1]; alto = (23, 26, 31, 25, 30)[t - 1]; tomba = (6, 9, 10, 17, 8)[t - 1]; lado = (2, 4, 6, 8, -6)[t - 1]; cai = (.6, .9, .5, 3.2, 1.6)[t - 1]
    def plano(p):      # altura da aba: sobe na frente, pende nos lados quando o chapéu é mole
        x, y = p[..., 0], p[..., 1] - 2; d = np.hypot(x, y); return 8.6 - .17 * y + 3.2 * ss(13, W - 4, d) * np.maximum(-y / (d + 1e-3), 0) ** 2 - cai * ss(15, W, d) * (np.abs(x) / (d + 1e-3)) ** 2 * 2
    def aba(p): x, y = p[..., 0], p[..., 1] - 2; a = np.arctan2(x, -y); w = W - (W - 20) * np.maximum(np.cos(a), 0) ** 1.5 - (1.6 * np.abs(np.sin(a * 4.5)) if t == 5 else 0); return np.maximum((np.hypot(x, y * 1.02) - w) * .9, np.abs(p[..., 2] - plano(p)) - 1.35)
    lo, hi = (-W - 3, -W - 1, -6), (W + 3, W + 5, 17); ab = E.faz('aba', aba, c, .04, 'aba', lo, hi, .55)
    def fa(x, y, z, C): d = np.hypot(x, y - 2); return mix(C * (.9 + .16 * ss(15, W, d))[:, None], H(co) if r else C * .72, ss(W - 7.6 + 4 * (y > 2), W - 6.6 + 4 * (y > 2), d) * (np.abs(z - plano(np.stack([x, y, z], 1))) < 3) * (r > 0))
    E.pinta(ab, fa)
    P = bez((0, 2.4, 6), (0, 4, 6 + alto * .8), (lado, 2.4 + tomba, 6 + alto), 12); rr = [16.6, 15.4, 13.4, 11, 8.4, 5.8, 3.4, 1.4] if t != 1 else [16.6, 15, 12.6, 9.8, 7, 4.4, 2]
    R_ = np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(rr)), rr); pa = np.array(P)
    cone_ = lambda p: np.minimum.reduce([cone(p, pa[i], pa[i + 1], R_[i], R_[i + 1]) for i in range(len(pa) - 1)])      # cortada na aba: sem isto a base redonda desce sobre os olhos
    cp = E.faz('copa', lambda p: np.maximum(cone_(p), plano(p) - 1 - p[..., 2]), c, .04, 'copa', (-22, -20, 2), (24, 32, 12 + alto), .6); cp = E.sombreia(cp, 4, 6 + alto, .78, 1.16, .05)
    E.pinta(cp, lambda x, y, z, C: E.risco(E.risco(C, np.abs(z - 15 - .28 * x), 1.3, .34), np.abs(z - 23 + .35 * x), 1.2, .3))      # dobras do feltro
    cp.prende('cabeca', 'mecha', .4 * ss(18, 6 + alto, cp.V[:, 2] - E.HZ))
    fx = E.faz('faixa', lambda p: np.maximum(np.hypot(p[..., 0], (p[..., 1] - 2.6)) - 17.6 + .16 * (p[..., 2] - 8), np.abs(p[..., 2] - 11.8 + .17 * (p[..., 1] - 2)) - 2.5), co, .7 if r else .08, 'ouro' if r else 'fita', (-20, -18, 2), (20, 23, 18), .5)
    s = [ab, cp, fx] + cabelo_baixo(cx) + E.tranca(cx); yf = -15.6
    if t == 4:      # lanterna de vigia pendurada na ponta
        b = np.array(P[-1]); s += [E.faz('fio', lambda p: cone(p, tuple(b), tuple(b + (1, 2, -7)), .9, .9), M('corda', 4), .05, None, b - (4, 4, 12), b + (5, 7, 4), .45), E.faz('olho_lume', lambda p: elip(p, tuple(b + (1.2, 2.2, -9.5)), (3, 3, 3.8)), M('ambar', 4.8), .1, None, b + (-4, -3, -15), b + (7, 7, -4), .45)]
    if t == 5: s += E.dois(E.faz('osso', lambda p: np.minimum(*[cone(p, (15.5, a, 9), (18.5, a - .5, 2), 1.5, 1.2) for a in (-2, 5)]), M('osso', 4.3), .1, 'osso_c', (12, -6, -2), (22, 9, 13), .45))
    if r == 0 and t in (2, 3): s += [E.faz('fivela', lambda p: np.maximum(np.maximum(np.abs(p[..., 0]) - 3.9, np.abs(p[..., 2] - 12.6) - 3.6), np.abs(p[..., 1] - yf) - 1.6), M('latao' if t == 3 else 'ferro', 4.4), .7, 'aro', (-6, yf - 3, 7), (6, yf + 3, 18), .45)]
    if r == 1: s += [E.faz('medalha', lambda p: elip(p, (0, yf, 12.4), (4.2, 1.9, 4.2)), M(T.orla, 4), .75, 'aro', (-6, yf - 3, 7), (6, yf + 3, 18), .45), E.joia(0, yf - 1.4, 12.4, 2.5, 2.5, T.gema)] + E.pena(15, 4, 9, 20)
    if r >= 2:
        e = 1 + .18 * (r - 2); s += [E.faz('losango', lambda p: np.maximum(np.abs(p[..., 0]) * .74 + np.abs(p[..., 2] - 13.4) * .5 - 3.9 * e, np.abs(p[..., 1] - yf) - 1.7), M(T.orla, 4), .75, 'aro', (-8, yf - 3, 3), (8, yf + 3, 24), .45), E.joia(0, yf - 1.6, 13.4, 2.8 * e, 3.8 * e, T.gema)]
    if r == 3:      # segundo anel de ouro na copa e cristal na ponta
        b = np.array(P[-1]); s += [E.faz('olho_ponta', lambda p: (np.abs(p[..., 0] - b[0]) + np.abs(p[..., 1] - b[1]) + .62 * np.abs(p[..., 2] - b[2] - 2) - 4.3) * .6, M(T.gema, 4.8), .3, None, b - 7, b + 10, .45)]
        s += [E.faz('anel', lambda p: np.maximum(cone_(p) - 1.5, np.abs(p[..., 2] - 9 - alto * .52 + .2 * p[..., 1]) - 1.7), M('ouro', 4.2), .75, 'ouro', (-20, -20, 8), (22, 28, 6 + alto), .5)]
    return s
def cabelo_baixo(cx): return E.cabelo(cx, lambda x, y, z: z < 8.4 - .17 * (y - 2), lambda x, y, z: 1 - .08 * ss(-4, 5, z))
