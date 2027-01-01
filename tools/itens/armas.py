"""As oito armas: 5 modelos cada, em 4 acabamentos."""
from forja import *

def lamina(p, mat, E, perfil, tom=0, fio=.6, esq=None, **k):
    """perfil: [(v, meia largura)] da direita; `esq` só se a esquerda for diferente. Uma face clara, outra escura, e o fio."""
    esq = esq or perfil; a, b = perfil[0][0], max(perfil[-1][0], esq[-1][0]) - .8
    p.forma(mat, E([(-l, v) for v, l in esq] + [(l, v) for v, l in perfil][::-1]), bisel=.8, perfil='chanfro', tom=.02 + tom, **k); k.pop('ruido', 0)
    p.forma(mat, E([(-max(l - fio, .05), v) for v, l in esq] + [(0, b), (0, a)]), bisel=.3, perfil='chanfro', alto=.3, tom=.26 + tom, sombra=0, **k)
    p.forma(mat, E([(max(l - fio, .05), v) for v, l in perfil] + [(0, b), (0, a)]), bisel=.3, perfil='chanfro', alto=.3, tom=-.16 + tom, sombra=0, **k)
def punho(p, mat, E, v0, v1, l=2, volta=None, n=5):
    p.forma(mat, E([(-l, v0), (-l * 1.12, (v0 + v1) / 2), (-l, v1), (l, v1), (l * 1.12, (v0 + v1) / 2), (l, v0)]), bisel=l)
    for i in range(n):
        v = v0 + (v1 - v0) * (i + .6) / n
        if volta: p.linha(volta, E([(-l, v - .6), (l, v + .6)]), .75, sombra=.5)
        else: p.sulco(E([(-l, v - .6), (l, v + .6)]), .5, .22)
def haste(p, mat, E, v0, v1, l=1.6, nos=(), anel=None, tom=0):
    p.forma(mat, E([(-l, v0), (-l, v1), (l, v1), (l, v0)]), bisel=l, tom=tom)
    p.sulco(E([(l * .1, v0 + 2), (l * .3, (v0 + v1) / 2), (0, v1 - 2)]), .4, .14)
    for v in nos: p.linha(anel, E([(-l - .3, v), (l + .3, v)]), 1.7, sombra=.6)
def runas(p, E, mat, vs, l=.7, larg=.8):
    for i, v in enumerate(vs): s = (-1) ** i; p.linha(mat, E([(-l * s, v - .8), (l * s, v + .8)]), larg, tom=.4, sombra=0)
def faiscas(p, E, uv, cor):
    for q in uv: p.ponto(*E(q), cor)
def fulgor(p, T, pontos):
    if T.luz:
        for x, y, r in pontos: p.brilho(x, y, r, T.luz, .55 if T.r == 2 else .8)
CLARO = (232, 180, 255)

def guarda(p, T, E, v, k=1.):
    """Da barra lisa às garras: quanto mais raro, mais trabalhada."""
    o, r, t = T.orla, T.r, T.t
    f = lambda pts: E([(u * k, v + w) for u, w in pts])
    if r == 0:
        if t == 4: p.linha(o, f(suave([(-6.6, 2.6), (-4, .2), (0, 0), (4, .2), (6.6, -2.2)])), 2.2, fim=2)
        elif t == 5: p.linha(o, f([(-6, .4), (6, .4)]), 2.2); [p.forma(o, disco(*E((s * 6.2 * k, v + q)), 1.3), bisel=1.1) for s in (-1, 1) for q in (-.6, 1.4)]
        else: p.forma(o, f([(-6, -1), (-6.3, 1.4), (6.3, 1.4), (6, -1)]), bisel=1, tom=-.04, ruido=T.gasto)
        return
    for s in (-1, 1):
        if r == 1: p.linha(o, f(suave([(0, .2), (s * 4, 0), (s * 6.6, 1.8 if t != 4 else s * 2)])), 2.3, fim=1.8); p.forma(o, disco(*E((s * 6.8 * k, v + (2 if t != 4 else s * 2))), 1.6), bisel=1.3)
        elif r == 2: p.linha(o, f(suave([(0, 0), (s * 4, -1), (s * 7, 1), (s * 7.8, 5)])), 2.8, fim=1); p.linha(o, f(suave([(s * 3, 0), (s * 4.8, 2.6), (s * 3.6, 4.6)])), 1.2, fim=.6)
        else:
            for i, c in enumerate((((3.4, .6), (7.2, 1.2), (9, 6)), ((3.2, -.6), (7, -1.6), (9, 1)), ((2.6, -1.8), (5.4, -4), (7.2, -3.4)))): p.linha(o if i != 1 or t != 5 else 'osso', f(suave([(s * .5, -i), *[(s * x, y) for x, y in c]])), 2.2, fim=.6)
    if r == 1: p.forma(o, disco(*E((0, v + .3)), 2.2), bisel=1.5); gema(p, T.gema, *E((0, v + .3)), 1.05, None)
    else: p.forma(o, f([(-2.6, -2), (-2.4, 2), (0, 4.8), (2.4, 2), (2.6, -2), (0, -3.6)]), bisel=1.1); gema(p, T.gema, *E((0, v + .4)), 1.7 + .3 * (r - 2), None)
def pomo(p, T, E, v, k=1.):
    x, y = E((0, v))
    if T.r == 0: p.forma(T.orla, disco(x, y, 2.1 * k), bisel=1.8, tom=-.04)
    elif T.r == 1: p.forma(T.orla, disco(x, y, 2.5 * k), bisel=1.9); gema(p, T.gema, x, y, 1.1 * k, None)
    else: p.forma(T.orla, E([(-2 * k, v), (0, v + 2.4), (2 * k, v), (0, v - 3.2)]), bisel=1.1); gema(p, T.gema, x, y, .95 * k, None)

LAMINAS = {1: ([(15, 2.7), (44, 2.4), (49, 1.5), (52, .1)], None), 2: ([(15, 3), (40, 2.9), (47.5, 2), (53, .1)], None), 3: ([(15, 3.2), (18, 3.9), (38, 3.3), (47, 2.3), (54.5, .1)], None),
           4: ([(15, 2.2), (24, 2.5), (34, 3.5), (42, 4.3), (49, 3), (53.4, .1)], [(15, 2.2), (26, 2.2), (36, 2.6), (39, 4.6), (41, 2.7), (48, 1.8), (53.4, .1)]),
           5: ([(15, 2.6), (19, 3.8), (23, 2.5), (27.5, 3.8), (32, 2.4), (36.5, 3.6), (41, 2.2), (45, 3), (54.5, .1)], [(15, 2.6), (17, 2.5), (21, 3.8), (25, 2.5), (29.5, 3.8), (34, 2.4), (38.5, 3.5), (43, 2.1), (47, 2.4), (54.5, .1)])}
def desgaste(p, E, pts):
    for u, v in pts: p.sulco(E([(u, v), (u * .35, v - 1)]), .7, .5)
def sword(t, r):
    p, T, E = Peca(), Tema(t, r), DIAG; d, e = LAMINAS[t]; lamina(p, T.metal, E, d, T.tom, esq=e, ruido=T.gasto)
    if r == 0 and t < 3: desgaste(p, E, ((-2.6, 30), (2.5, 39), (2.7, 22)))
    if r == 0 and t >= 3: p.linha(T.metal, E([(0, 17), (0, 34)]), 1, tom=-.3, sombra=0)
    if r == 1: p.linha(T.metal, E([(0, 17), (0, 38)]), 1.1, tom=-.34, sombra=0)
    if r == 2: p.linha(T.pano, E([(0, 18), (0, 42)]), 1.6, tom=-.1, sombra=0); runas(p, E, T.gema, range(21, 41, 4))
    if r == 3:
        p.linha(T.gema, E([(0, 18), (0, 47)]), 1.6, fim=.5, tom=.3, sombra=0)
        for i, v in enumerate(range(24, 43, 4)): p.linha(T.gema, E([(0, v), ((-1) ** i * 2, v + 2)]), .8, tom=.2, sombra=0)
        for s in (-1, 1): p.forma(T.orla, E([(s * 2.6, 18), (s * 6.4, 22.6), (s * 2.4, 22.4)]), bisel=.8)
    punho(p, T.cabo, E, 4.6, 13, volta=None if r == 0 else T.orla, n=5 if r == 0 else 4); guarda(p, T, E, 14); pomo(p, T, E, 2.7)
    if r == 1: p.linha(T.pano, E(suave([(-1.6, 4.6), (-4.4, 3.4), (-4.4, 7), (-6.4, 8.6)])), 1.7, fim=.8)
    if t == 5 and r: p.forma('osso', disco(*E((0, 19.4)), 1.8), bisel=1.4); [p.forma('negro', disco(*E((s * .8, 19.6)), .5), bisel=.2, sombra=0) for s in (-1, 1)]
    fulgor(p, T, [(*E((0, 31 + 3 * (r - 2))), 12 + 3 * (r - 2)), (*E((0, 14.4)), 7)])
    if r == 3: faiscas(p, E, ((5, 31), (-5, 40), (4.6, 46), (-5.6, 27)), CLARO)
    return p
ADAGAS = {1: ([(11, 2), (26, 1.9), (31, .1)], None), 2: ([(11, 2.2), (25, 2.1), (32.5, .1)], None), 3: ([(11, 1.9), (14, 2.6), (22, 1.9), (34.5, .1)], None), 4: ([(11, 2), (18, 3), (26, 2.5), (33, .1)], [(11, 1.9), (18, 1.3), (26, .9), (33, .1)]),
          5: ([(11, 2), (15, 3), (18, 1.9), (22, 2.8), (25.5, 1.7), (34, .1)], [(11, 2), (13, 1.9), (16.5, 2.9), (20, 1.8), (24, 2.5), (34, .1)])}
def dagger(t, r):
    p, T = Peca(), Tema(t, r); d, e = ADAGAS[t]
    for E in (Eixo(38, 41.6, -42, u=-1.25, v=1.32), Eixo(10, 41.6, 42, u=1.25, v=1.32)):
        lamina(p, T.metal, E, d, T.tom, esq=e, ruido=T.gasto)
        if r == 0 and t < 3: desgaste(p, E, ((-1.9, 20), (1.9, 25)))
        if r == 1: p.linha(T.metal, E([(0, 12), (0, 23)]), .8, tom=-.34, sombra=0)
        if r == 2: runas(p, E, T.gema, (15, 18.6, 22.2), .6)
        if r == 3: p.linha(T.gema, E([(0, 12), (0, 28)]), 1.4, fim=.5, tom=.3, sombra=0)
        punho(p, T.cabo, E, 2.6, 9.4, 1.6, None if r == 0 else T.orla, 3); guarda(p, T, E, 10, .62); pomo(p, T, E, 1.2, .8)
    fulgor(p, T, [(24, 20, 14), (12, 14, 8), (36, 14, 8)])
    if r == 3: [p.ponto(x, y, CLARO) for x, y in ((24, 6), (17, 10), (32, 9), (6, 17), (43, 20))]
    return p

def hammer(t, r):
    p, T, E = Peca(), Tema(t, r), DIAG; nos = () if r == 0 and t < 3 else (19, 26) if r < 3 else (17, 22, 27)
    haste(p, T.pau, E, 0, 40, 1.7, nos, T.orla); punho(p, T.cabo, E, 3, 12, 2.1, None if r == 0 else T.orla, 4); pomo(p, T, E, 1.4, .95)
    q = lambda u0, v0, u1, v1: E([(u0, v0), (u0, v1), (u1, v1), (u1, v0)]); m, tom = T.metal, T.tom
    if t == 1:
        p.forma('madeira', q(-9, 34, 9, 46), bisel=3, tom=.02 + .05 * r, ruido=.03)
        for u in (-5.6, 5.6): p.forma(m, q(u - 1.3, 33.4, u + 1.3, 46.6), bisel=1, tom=tom, ruido=T.gasto)
        if r: [p.forma(m, q(s * 8, 33.6, s * 10.6, 46.4), bisel=1.2, tom=tom) for s in (-1, 1)]
    elif t == 2:
        p.forma(m, q(-7, 34.6, 7, 45.4), bisel=2, tom=tom, perfil='chanfro', alto=.7, ruido=T.gasto)
        for s in (-1, 1): p.forma(m, E([(s * 6, 34), (s * 10.4, 32.6), (s * 10.8, 47.4), (s * 6, 46)]), bisel=1.5, tom=tom + .06, ruido=T.gasto)
    elif t == 3:
        p.forma(m, E([(-4, 35), (-4, 45), (-9, 43), (-14.4, 37.4), (-9, 37.4)]), bisel=1.8, tom=tom); p.forma(m, q(-4.6, 34, 6, 46), bisel=2, tom=tom, perfil='chanfro', alto=.7)
        p.forma(m, E([(5.4, 33.4), (9.6, 32.2), (10.4, 36), (9.4, 40), (10.4, 44), (9.6, 47.8), (5.4, 46.6)]), bisel=1.5, tom=tom + .08); p.forma(m, E([(-2, 45.4), (2, 45.4), (0, 52)]), bisel=1.2, tom=tom + .05)
    elif t == 4:
        p.linha(m, E([(0, 30), (0, 50)]), 3.4, tom=tom, ruido=T.gasto); p.linha(m, E(suave([(-13, 35.4), (-9.6, 42.6), (0, 46.6), (9.6, 42.6), (13, 35.4)])), 5, tom=tom, ruido=T.gasto)
        for s in (-1, 1): p.forma(m, E([(s * 9.4, 37.6), (s * 13.4, 30), (s * 16, 38.6)]), bisel=1.4, tom=tom + .06)
        p.linha(m, E([(-6, 33.4), (6, 33.4)]), 2, tom=tom); p.forma(m, disco(*E((0, 51)), 2.6), bisel=1, furos=[disco(*E((0, 51)), 1.1)], tom=tom)
        p.linha('corda', E(suave([(-2.6, 28), (3, 30), (-2.6, 33), (3.4, 36.4), (5.4, 32), (5, 27)])), 1.4)
    else:
        p.forma('pedra', E([(-10.6, 33), (-10.6, 47), (-6, 47), (6, 47), (10.6, 45), (12.4, 40), (10.6, 35), (6, 33)]), bisel=1.8, perfil='chanfro', alto=.7, ruido=.05, tom=.03 * r); p.sulco(E([(-8, 35), (-5, 38), (-6.6, 41)]), .5, .35)
        p.linha('negro' if r < 2 else 'ouro', E([(3, 40), (10, 40)]), 1.3, sombra=.3); p.linha('negro' if r < 2 else 'ouro', E([(7.4, 37), (7.4, 43)]), 1.3, sombra=.3)
        for u in (-9.4, -1): p.forma(m, q(u - 1.2, 32.4, u + 1.2, 47.6), bisel=1, tom=tom + .05)
    if r and t not in (4,):
        for v in (34.2, 45.8): p.linha(T.orla, E([(-5.4, v), (5.4, v)]), 1.2, sombra=.3)
    c = E((0, 40 if t != 4 else 44.6))
    if r == 1: p.forma(T.orla, disco(*c, 2.5), bisel=1.4); gema(p, T.gema, *c, 1.3, None)
    if r == 2: p.forma(T.orla, E([(-4, c_ := 40 if t != 4 else 44.6), (0, c_ + 4), (4, c_), (0, c_ - 4)]), bisel=1.2); gema(p, T.gema, *c, 2, None)
    if r == 3:
        for s in (-1, 1):
            if t != 4: p.linha(T.orla, E(suave([(s * 5, 46), (s * 9, 49.6), (s * 11.6, 54)])), 2.4, fim=.5); p.linha(T.orla, E(suave([(s * 5, 34), (s * 9, 30.4), (s * 11.6, 26)])), 2.4, fim=.5)
            else: p.linha(T.orla, E(suave([(s * 4, 46), (s * 6, 50), (s * 9, 52)])), 2.2, fim=.5)
        p.forma(T.orla, E([(-4.6, c_ := 40 if t != 4 else 44.6), (-1.4, c_ + 1.6), (0, c_ + 5.6), (1.4, c_ + 1.6), (4.6, c_), (1.4, c_ - 1.6), (0, c_ - 5.6), (-1.4, c_ - 1.6)]), bisel=1.1); gema(p, T.gema, *c, 2.3, None)
    fulgor(p, T, [(*c, 11 + 3 * (r - 2))])
    if r == 3: faiscas(p, E, ((-6, 54), (4, 52), (14, 47), (-14, 44), (3, 30)), CLARO)
    return p

def spear(t, r):
    p, T, E = Peca(), Tema(t, r), Eixo(4.4, 43.6); m, tom = T.metal, T.tom
    haste(p, T.pau, E, 0, 40, 1.45, () if r == 0 else (8, 28) if r < 3 else (6, 10, 26, 30), T.orla); punho(p, T.cabo, E, 15, 23, 1.9, None if r == 0 else T.orla, 4); pomo(p, T, E, 1, .75)
    if t == 1: lamina(p, m, E, [(38, 1.4), (41, 3), (46, 2.4), (52, .1)], tom, ruido=T.gasto); p.forma('corda', E([(-1.9, 35.6), (-1.9, 39), (1.9, 39), (1.9, 35.6)]), bisel=1.4); [p.sulco(E([(-2, v), (2, v + .6)]), .4, .25) for v in (36.4, 37.8)]
    elif t == 2: lamina(p, m, E, [(37, 1.5), (41.6, 4), (46, 3), (54, .1)], tom, ruido=T.gasto); p.forma(m, E([(-2, 34), (-1.6, 38.4), (1.6, 38.4), (2, 34)]), bisel=1.4, tom=tom)
    elif t == 3:
        lamina(p, m, E, [(35, 2.2), (39, 3.2), (55.4, .1)], tom); p.forma(m, E([(-7.4, 30.6), (-2.6, 36.4), (2.6, 36.4), (7.4, 30.6), (0, 32.4)]), bisel=2, tom=tom + .03)
        p.forma(T.pano, E([(-1.4, 29.6), (-8.6, 27.4), (-6.4, 23.4), (-10, 19), (-1.4, 20.6)]), bisel=1.4)
    elif t == 4:
        lamina(p, m, E, [(36, 1.7), (40, 1.9), (47.6, 1.8), (44, 5.4), (50, 2.6), (54.6, .1)], tom, esq=[(36, 1.7), (40, 1.8), (37, 5.2), (43.4, 2.2), (54.6, .1)], ruido=T.gasto)
        p.linha('corda', E(suave([(-2, 33), (2, 34.4), (-2, 35.8), (2.2, 37)])), 1.3); p.linha('corda', E(suave([(2, 33), (6, 30), (4, 24), (7.4, 19)])), 1.3)
    else:
        lamina(p, 'osso' if r < 2 else m, E, [(39, 1.5), (43, 2.9), (47, 1.9), (55, .1)], tom + (.05 if r < 2 else 0), ruido=T.gasto)
        for s in (-1, 1): p.linha('osso', E(suave([(s * 1, 37), (s * 5.4, 39), (s * 5.6, 46)])), 2.1, fim=.5)
        p.forma('osso', E(suave([(-2.2, 33), (-3.1, 36.6), (-2.2, 39.8), (0, 40.6), (2.2, 39.8), (3.1, 36.6), (2.2, 33), (0, 32.4)], 5, True)), bisel=2); [p.forma('negro' if r < 2 else T.gema, disco(*E((s * 1.3, 37)), .8), bisel=.3, tom=.2 * (r > 1), sombra=0) for s in (-1, 1)]
    if r == 1: p.linha(T.pano, E(suave([(-1, 33), (-4.4, 31), (-4, 27), (-6.4, 24.6)])), 2.2, fim=.9); p.linha(T.pano, E(suave([(1, 33), (4, 30), (3.6, 27)])), 1.9, fim=.8)
    if r >= 1 and t != 5: p.forma(T.orla, disco(*E((0, 35.4)), 2.1), bisel=1.5); gema(p, T.gema, *E((0, 35.4)), 1.1, None)
    if r >= 2:
        for s in (-1, 1):
            p.linha(T.orla, E(suave([(s, 34.4), (s * 5, 34), (s * 7, 37.6), (s * 6.2, 42)])), 2.1, fim=.6)
            if r == 3: p.linha(T.orla, E(suave([(s, 33), (s * 5.4, 31), (s * 8.6, 33)])), 1.9, fim=.5); p.linha(T.orla, E(suave([(s, 32), (s * 4, 28.4), (s * 7, 28)])), 1.6, fim=.5)
        if r == 2: runas(p, E, T.gema, (40, 43.4, 46.6), .6)
        else: p.linha(T.gema, E([(0, 39), (0, 51)]), 1.5, fim=.5, tom=.3, sombra=0)
        fulgor(p, T, [(*E((0, 44)), 11 + 2 * (r - 2)), (*E((0, 35.4)), 6)])
    if r == 3: faiscas(p, E, ((5, 50), (-5, 49), (9, 42), (-9, 40)), CLARO)
    return p

def bow(t, r):
    """Corda na diagonal, barriga para o alto à esquerda."""
    p, T, E = Peca(), Tema(t, r), Eixo(9.6, 45.6, 45); L = 51
    alt = {1: 14, 2: 15, 3: 17, 4: 15, 5: 17}[t]; rec = {1: 0, 2: 2.6, 3: 1, 4: 3.6, 5: 2}[t]; mat = ['madeira', 'madeira', 'madeira', 'teixo', 'osso'][t - 1]; tom = [-.05, .02, .07, .05][r] + (.1 if t == 4 and r else 0)
    if r == 3 and t < 4: mat = 'negro'; tom = .12
    def curva(k): x = k * 2 - 1; return (-alt * (1 - abs(x) ** 2.1) + (rec if abs(x) > .9 else 0) * -(abs(x) - .9) * 10, k * L)
    pts = [curva(k) for k in np.linspace(0, 1, 25)]; m = 12
    p.linha('corda' if r < 2 else 'papel', E([pts[0], pts[-1]]), .7, tom=.15, sombra=0)
    fl = [(-alt + 1, L / 2), (9, L / 2)]
    p.linha('madeira', E([(-alt - 4, L / 2), (2, L / 2)]), 1, tom=.1); p.forma('aco' if r < 3 else 'gema_r', E([(-alt - 8, L / 2), (-alt - 3.4, L / 2 + 2), (-alt - 3.4, L / 2 - 2)]), bisel=.9, tom=.1)
    for s in (-1, 1): p.forma(T.pano if r else 'osso', E([(0, L / 2), (2.4, L / 2 + s * 2), (5.6, L / 2 + s * 2), (3.6, L / 2)]), bisel=.7)
    p.linha(mat, E(pts[:m + 1][::-1]), 4.4, fim=1.7, tom=tom, ruido=T.gasto); p.linha(mat, E(pts[m:]), 4.4, fim=1.7, tom=tom, ruido=T.gasto)
    at = lambda k, d=0: (curva(k)[0] + d, curva(k)[1])
    if t == 5:
        for k in (.14, .24, .34, .66, .76, .86): u, v = at(k); s = 1 if k > .5 else -1; p.linha('osso', E(suave([(u, v), (u - 3.6, v + s * 1.4), (u - 6.4, v + s * 4.6)])), 1.9, fim=.5, tom=.04)
    if t == 4: [p.linha('corda', E([(at(k)[0] - 2, k * L - .8), (at(k)[0] + 2, k * L + .8)]), 1, sombra=.5) for k in (.2, .24, .28, .72, .76, .8)]
    if t == 2 and r == 0: [p.linha('couro', E([(at(k)[0] - 2, k * L), (at(k)[0] + 2, k * L)]), 1.6) for k in (.25, .75)]
    if t == 3 or r: [p.linha(T.orla if r else 'ferro', E([(at(k)[0] - 2.2, k * L - .5 + (k > .5)), (at(k)[0] + 2.2, k * L + .5 - (k > .5))]), 1.5) for k in ((.16, .84) if r < 2 else (.1, .18, .82, .9))]
    c = (-alt, L / 2); p.forma(T.cabo, E([(c[0] - 2.5, c[1] - 4.6), (c[0] - 2.7, c[1] + 4.6), (c[0] + 2.5, c[1] + 4.4), (c[0] + 2.5, c[1] - 4.4)]), bisel=2); [p.sulco(E([(c[0] - 2.5, c[1] + q), (c[0] + 2.5, c[1] + q + .6)]), .5, .22) for q in (-3, -1, 1, 3)]
    if r:
        for s in (-1, 1): p.linha(T.orla, E([(c[0] - 2.8, c[1] + s * 4.8), (c[0] + 2.8, c[1] + s * 4.6)]), 1.4)
        gema(p, T.gema, *E(c), 1.2 + .25 * r, T.orla)
    if r >= 2:
        for s in (-1, 1):
            for q, w in ((.5 + s * .2, 1), (.5 + s * .32, .8))[:r - 1]: u, v = at(q); p.linha(T.orla, E(suave([(u, v), (u - 5 * w, v + s * 1), (u - 7.4 * w, v + s * 6 * w)])), 2.2, fim=.5)
            e = at(.5 + s * .5); p.linha(T.orla, E(suave([e, (e[0] - 3, e[1] + s * .6), (e[0] - 5, e[1] - s * 1.6)])), 1.9, fim=.6)
        for k in (.3, .38, .62, .7): p.forma(T.gema, disco(*E(at(k)), .8), bisel=.6, tom=.4, sombra=0)
        fulgor(p, T, [(*E(c), 9), (*E(at(.28)), 7 + r), (*E(at(.72)), 7 + r)])
    if r == 3: faiscas(p, E, ((-19, 12), (-21, 38), (-4, 16), (-6, 40)), CLARO)
    return p

def crossbow(t, r):
    p, T = Peca(), Tema(t, r); m, tom = T.metal, T.tom; pau = T.pau if r < 3 else 'negro'; C = 24
    q = lambda pts: pts + espelha(pts)[::-1]; y0 = 12
    vir = 'aco' if t != 5 else 'osso'; p.linha('madeira', [(24, 8), (24, 24)], 1.6, tom=.1)
    p.forma(pau, q([(21.4, 11), (21.2, 30), (20, 38), (19.4, 45), (22, 46.4)]), bisel=2.2, tom=(0, .03, .05, .1)[r], ruido=.03); p.linha('couro2' if r < 2 else T.orla, [(24, 13), (24, 27)], 1.3, tom=-.15, sombra=0)
    a = {1: [(23, 13), (14, 11.4), (6, 16.4), (3, 21)], 2: [(23, 12.6), (14, 9.6), (6, 13.6), (2.4, 20)], 3: [(23, 12), (15, 7.6), (6.4, 10.4), (2.6, 18), (4, 22)], 4: [(23, 12.6), (15, 10), (7, 11), (3, 16.4), (5.4, 22), (8.4, 19.4)], 5: [(23, 12), (15, 8), (7, 9.6), (2.6, 16), (3, 23)]}[t]
    aro = suave(a); mat = 'madeira' if t == 1 else ('osso' if t == 5 and r < 2 else m); pt = a[-1] if t != 4 else a[-2]
    for f in (lambda z: z, espelha):
        p.linha('papel', f([pt, (24, 26.4)]), .8, sombra=.4); p.linha(mat, f(aro), 4.2, fim=1.8, tom=tom + (.05 if t == 1 else 0), ruido=T.gasto)
        if t == 5: [p.linha('osso', f(suave([aro[i], (aro[i][0] - 1, aro[i][1] - 3), (aro[i][0] - 3, aro[i][1] - 5)])), 1.7, fim=.5) for i in (9, 15, 20)]
        if r: [p.linha(T.orla, f([(aro[i][0] - .4, aro[i][1] - 2.2), (aro[i][0] + .4, aro[i][1] + 2.2)]), 1.5) for i in ((10,) if r == 1 else (8, 15))]
        if r >= 2: p.linha(T.orla, f(suave([(14, 9.6), (11.6, 5.6), (13, 2.4)])), 2.1, fim=.5); p.linha(T.orla, f(suave([(21, 31), (17, 33), (16.4, 37)])), 1.8, fim=.6)
        if r == 3: p.linha(T.orla, f(suave([(8, 12), (4.4, 8.4), (4.8, 4.6)])), 2.1, fim=.5); p.linha(T.orla, f(suave([(20.4, 36), (15.4, 38.6), (14.4, 43)])), 1.7, fim=.5)
    p.forma(vir if r < 3 else 'gema_r', [(24, 1), (26.6, 6.6), (24.8, 6), (24.8, 9), (23.2, 9), (23.2, 6), (21.4, 6.6)], bisel=.8, tom=.14)
    if t == 4: [p.forma(m, f([(23.4, 4.6), (20, 9.6), (23.4, 8.4)]), bisel=.7, tom=tom + .1) for f in (lambda z: z, espelha)]
    p.forma(m if r == 0 else T.orla, q([(20.2, 11.4), (20.2, 16), (22, 17.6)]), bisel=1.3, tom=-.02 if r == 0 else 0)
    p.linha('ferro' if r < 2 else T.orla, suave([(25.8, 29), (28.4, 31), (27.4, 34.4)]), 1.3)
    p.forma('ferro' if r == 0 else T.orla, q([(20.8, 25.4), (20.8, 28), (24, 28.6)]), bisel=1)
    if t == 3: [p.forma(m, q([(20, y), (20, y + 2.2)]), bisel=.9, tom=tom) for y in (34, 40)]
    if t == 2 and r == 0: p.forma('couro', q([(20, 34), (19.6, 39)]), bisel=1.2)
    if r: gema(p, T.gema, 24, 14, 1.2 + .3 * r, None); p.forma(T.orla, q([(19, 43), (18.8, 46), (24, 47)]), bisel=1)
    if r >= 2: gema(p, T.gema, 24, 36, 1.2, T.orla); fulgor(p, T, [(24, 13, 10 + 2 * (r - 2)), (24, 36, 6)])
    if r == 3: [p.ponto(x, y, CLARO) for x, y in ((9, 3), (39, 4), (18, 4), (31, 24), (16, 25))]
    return p

def staff(t, r):
    p, T, E = Peca(), Tema(t, r), Eixo(4.4, 43.6); H0 = 43; pau = T.pau if r < 3 or t > 3 else 'negro'; tom = (-.02, .04, .06, .1)[r] + (.06 if t > 3 else 0)
    G = [[None, 'gema_v', 'gema_a', 'gema_r'], ['gema_v', 'gema_v', 'gema_a', 'gema_r'], ['ambar', 'ambar', 'ambar', 'ambar'], ['alga', 'gema_v', 'gema_a', 'gema_r'], ['lagrima'] * 4][t - 1][r]
    p.forma(pau, E(suave([(-1.2, 0), (-1.9, 12), (-1.2, 24), (-1.9, 35), (1.9, 35), (1.3, 23), (1.9, 12), (1.2, 0)], 5, True)), bisel=1.7, tom=tom, ruido=.03); p.sulco(E([(.2, 3), (.5, 14), (0, 32)]), .4, .16)
    punho(p, T.cabo, E, 14, 21, 2.1, None if r == 0 else T.orla, 4)
    if r: [p.linha(T.orla, E([(-2.2, v), (2.2, v)]), 1.7) for v in ((28,) if r == 1 else (6, 28, 31))]; p.forma(T.orla, E([(-1.9, 4), (1.9, 4), (0, -2)]), bisel=1)
    g = lambda u, v, k=1: E((u, v)); x, y = E((0, H0))
    if t == 1:
        for c, l in ((((0, 33), (-4.4, 38), (-3, 44.6), (1.6, 46)), 3.4), (((0, 34), (3.6, 38), (4.6, 42)), 2.6), (((-3.4, 37), (-6.4, 37.4), (-7.6, 40)), 1.6)): p.linha(pau, E(suave(c)), l, fim=1, tom=tom, ruido=.03)
        if G: gema(p, G, *E((.6, 41)), 2 + .3 * r, T.orla)
    elif t == 2:
        p.linha(pau, E(suave([(0, 33), (-4.6, 38), (-5, 45), (0, 49), (4.6, 46), (4, 41.4), (.8, 41)])), 3.6, fim=1.4, tom=tom)
        for a in ((-6, 40, -9.4, 42.6), (-4, 47.6, -6.4, 51), (4, 48, 7.4, 50), (2.4, 36, 6, 37.6)): p.forma('pano_v', E(suave([(a[0], a[1]), ((a[0] + a[2]) / 2 - 1, (a[1] + a[3]) / 2 + 1.2), (a[2], a[3]), ((a[0] + a[2]) / 2 + 1, (a[1] + a[3]) / 2 - 1.2)], 4, True)), bisel=1)
        gema(p, G, x, y, 1.9 + .35 * r, T.orla if r else None)
    elif t == 3:
        for s in (-1, 1): p.linha(T.orla if r else 'latao', E(suave([(0, 33.4), (s * 5.4, 36.6), (s * 6.4, 43), (s * 2.6, 48.6)])), 2.9, fim=.9)
        p.forma(T.orla if r else 'latao', E([(-3, 32), (-2, 36.6), (2, 36.6), (3, 32)]), bisel=1.3)
        p.forma(G, E([(0, 36.6), (-3.4, 41), (-2.2, 47.6), (0, 51), (2.2, 47.6), (3.4, 41)]), bisel=2.6, perfil='chanfro', alto=.8, tom=.12); p.forma(G, E([(-.4, 39), (-2, 42), (-1.2, 47)]), bisel=.3, tom=.5, sombra=0)
    elif t == 4:
        for c in (((0, 33), (-6, 37), (-7.4, 44), (-3, 50)), ((0, 33), (5.4, 36), (7, 42), (4.4, 47.6)), ((0, 34), (-2.6, 39), (-1, 41))): p.linha(pau, E(suave(c)), 3, fim=.8, tom=tom)
        for s in ((-7, 42), (6.8, 41)): p.linha('alga', E(suave([s, (s[0] * 1.25, s[1] - 4), (s[0] * 1.05, s[1] - 8)])), 1.6, fim=.7)
        gema(p, G, x, y, 3 + .2 * r, T.orla if r else 'bronze'); p.brilho(x, y, 9, (120, 220, 150) if r < 2 else T.luz, .55)
    else:
        p.linha(T.orla if r else 'negro', E(suave([(1, 33), (-6, 36), (-8, 43.6), (-3.4, 50.6), (3, 51)])), 3.8, fim=.7, tom=0 if r else .1); p.linha('osso', E(suave([(1, 33.6), (5.4, 35.6), (7, 40)])), 2.4, fim=.6)
        for c in ((-7.6, 41), (-7, 46)): p.linha('veu', E(suave([c, (c[0] - 3, c[1] - 3), (c[0] - 2, c[1] - 9)])), 2, fim=.7)
        p.forma(G, E(suave([(1.4, 37), (-2.4, 40.4), (-1.4, 44), (4.4, 50), (4.8, 43), (4.4, 39)], 6, True)), bisel=3, tom=.1); p.forma(G, disco(*E((-.4, 42)), .9), bisel=.3, tom=.5, sombra=0); p.brilho(*E((1.6, 43)), 9, (120, 205, 255) if r < 3 else T.luz, .6)
    if r >= 2:
        for s in (-1, 1):
            p.linha(T.orla, E(suave([(s * 1.6, 33), (s * 7, 33), (s * 10, 37.6), (s * 9.4, 42)])), 2.1, fim=.5)
            if r == 3: p.linha(T.orla, E(suave([(s * 1.6, 31.6), (s * 7, 29), (s * 10.4, 30)])), 2, fim=.5); p.linha(T.orla, E(suave([(s * 7, 44), (s * 8, 48), (s * 6, 52)])), 1.8, fim=.5)
        fulgor(p, T, [(x, y, 11 + 2 * (r - 2))])
    if t == 3: p.brilho(x, y, 9 + r, (255, 170, 60), .5 + .1 * r)
    if r == 3: faiscas(p, E, ((0, 53), (-9, 47), (11, 45), (-12, 38), (8, 33)), CLARO)
    return p

def book(t, r):
    p, T = Peca(), Tema(t, r); E = Eixo(22.6, 24, -9); capa = [['couro', 'couro2', 'pano_s', 'cera', 'couro2'][t - 1], 'pano_v', 'pano_a', 'capa'][r]
    q = lambda a, b, c, d: E([(a, b), (a, d), (c, d), (c, b)]); ins = T.orla if r else ['couro', 'latao', 'latao', 'bronze', 'osso'][t - 1]
    p.forma(capa, E([(-15, -18), (-13, -20.4), (17.4, -20.4), (17.4, 15), (-13, 16)]), bisel=1.2, tom=-.16); p.forma('papel', q(-13, -18.6, 16.4, 13), bisel=.8, tom=-.05)
    for v in (-17.6, -16.4): p.linha('papel', E([(-12, v), (16, v)]), .5, tom=-.3, sombra=0)
    a = [(-15, -15.6), (-15, 19), (15, 19), (15, -15.6)]
    if t == 1: a = [(-15, -15.6), (-15, 19), (9, 19), (11, 17), (15, 17.4), (15, -11), (13, -12.4), (13.4, -15.6)]
    p.forma(capa, E(a), bisel=1.6, perfil='chanfro', alto=.8, tom=(-.02, .03, .04, .06)[r], ruido=.05 if t in (1, 4, 5) else .02); p.forma(capa, q(-15, -15.6, -10.4, 19), bisel=2.2, tom=-.06)
    for v in (-10, 2, 13): p.linha(ins if r else capa, E([(-15, v), (-10.4, v)]), 1.8, tom=0 if r else .1)
    if t == 1 and r == 0: p.sulco(E([(-4, 12), (0, 8), (-1, 3)]), .5, .35); p.sulco(E([(6, -6), (9, -10)]), .5, .35)
    for s, w in ((1, 1), (1, -1)) if r or t > 1 else (): b = 19 if w > 0 else -15.6; p.forma(ins, E([(15.4, b + w * .4), (15.4, b - w * 7), (8.4, b + w * .4)]), bisel=1)
    if r >= 2: p.linha(ins, E([(-8, -12.6), (-8, 16), (12, 16), (12, -12.6), (-8, -12.6)]), .9, sombra=.3)
    c = E((2, 2)); el = T.gema or ins
    if t == 1:
        if r: p.forma(ins, disco(*c, 4.4), bisel=1.4); gema(p, T.gema, *c, 2.4, None)
        else: p.linha('couro2', E([(9, -15.6), (9, 19)]), 2.6)
    elif t == 2:
        p.forma(ins, disco(*c, 6.6), bisel=1, furos=[disco(*c, 5.2)])
        for k in range(3): a0 = k * 2 * math.pi / 3 + .4; a1 = a0 + 2 * math.pi / 3; p.linha(el, [(c[0] + 5 * math.cos(z), c[1] + 5 * math.sin(z)) for z in (a0, a1)], 1, tom=.25 * (r > 0), sombra=.3)
        gema(p, el, *c, 1.5, None) if r else p.forma(ins, disco(*c, 1.2), bisel=1)
    elif t == 3:
        for v in (10, -6): p.linha('couro2' if r < 2 else ins, E([(-10, v), (15, v)]), 2.6); p.forma(ins, q(10.6, v - 2.2, 15.6, v + 2.2), bisel=1)
        p.forma('rubi' if r == 0 else ins, [(c[0] + (5.6 + .7 * (k % 2)) * math.cos(k * math.pi / 8), c[1] + (5.6 + .7 * (k % 2)) * math.sin(k * math.pi / 8)) for k in range(16)], bisel=1.6, tom=-.08 if r == 0 else 0)
        if r: gema(p, T.gema, *c, 2.6, None)
        else: p.linha('rubi', E([(0, 0), (2, 5), (4, 0)]), 1, tom=.1); p.linha('rubi', E([(2, 5), (2, -1.6)]), 1, tom=.1)
    elif t == 4:
        for u, l in ((-6, 9), (0, 5), (7, 12), (12, 6)): p.linha('alga', E(suave([(u, 19.6), (u + 1.4, 19 - l * .5), (u - .6, 19 - l)])), 2, fim=.8)
        for u, l in ((-9, 3.4), (4, 5), (11, 3)): p.linha('agua' if 'agua' in R else 'lagrima', E([(u, -15.6), (u, -15.6 - l)]), 1.7, fim=1.2, tom=.05)
        p.forma(ins, disco(*c, 5.4), bisel=1.4); [p.sulco([c, (c[0] + 5 * math.cos(z), c[1] + 5 * math.sin(z))], .5, .3) for z in np.linspace(3.5, 5.9, 5)]; gema(p, el if r else 'osso', c[0], c[1] + 1.4, 1.7, None)
    else:
        f = lambda u, v: E((2 + u, 2 + v)); p.forma('osso', [f(*z) for z in suave([(-5.4, 2), (-4, 6.8), (0, 8.4), (4, 6.8), (5.4, 2), (3.8, -1), (3.2, -5), (-3.2, -5), (-3.8, -1)], 5, True)], bisel=3)
        for s in (-1, 1): p.forma('negro' if r == 0 else T.gema or 'negro', disco(*f(s * 2.3, 2), 1.6), bisel=.6, tom=.15 * (r > 0), sombra=0)
        p.forma('negro', [f(0, 0), f(-.9, -1.9), f(.9, -1.9)], bisel=.3, sombra=0); [p.sulco([f(u, -2.8), f(u, -5)], .5, .5) for u in (-1.6, 0, 1.6)]
        for s in (-1, 1): p.linha('osso', E(suave([(2 + s * 13, -12), (2 + s * 7, -9), (2 + s * 4, -6)])) if s > 0 else E(suave([(-8, -13), (-5, -10), (-2.6, -6.4)])), 1.7, fim=.8)
    if r == 3:
        for z in np.linspace(0, 2 * math.pi, 8, endpoint=False) + .4: p.linha(ins, [(c[0] + 6.6 * math.cos(z), c[1] + 6.6 * math.sin(z)), (c[0] + 10 * math.cos(z), c[1] + 10 * math.sin(z))], 1.6, fim=.5)
        p.forma(ins, E([(13, -1), (18, 2), (13, 5)]), bisel=1); gema(p, T.gema, *E((15, 2)), 1.1, None)
    fulgor(p, T, [(*c, 12 + 2 * (r - 2))])
    if r == 3: [p.ponto(x, y, CLARO) for x, y in ((12, 8), (38, 12), (31, 38), (14, 33), (42, 30))]
    return p
ARMAS = dict(sword=sword, dagger=dagger, hammer=hammer, spear=spear, bow=bow, crossbow=crossbow, staff=staff, book=book)
