"""Armaduras e joias: 5 modelos cada, em 4 acabamentos."""
from forja import *
from armas import fulgor, CLARO
I = lambda q: q
LADOS = (I, espelha)
def q(pts): return pts + espelha(pts)[::-1]
def centro(p, mat, pts, **k): p.forma(mat, q(pts), **k)
def par(p, mat, pts, **k): p.forma(mat, [pts, espelha(pts)], **k)
def risca(p, mat, pts, l, **k): [p.linha(mat, f(pts), l, **k) for f in LADOS]
def arco(p, mat, pts, l, **k): p.linha(mat, pts + espelha(pts)[::-1], l, **k)
def rebites(p, mat, pts, r=.8): [p.forma(mat, disco(x, y, r), bisel=.6, sombra=.4) for x, y in pts]
def malha(p, x0, y0, x1, y1):
    for j, y in enumerate(np.arange(y0, y1, 2.1)):
        for x in np.arange(x0 + (j % 2) * 1.1, x1, 2.2): p.sulco([(x, y), (x + 1, y + .6)], .7, .26)
def chifres(p, T, lista, l=2.6): [risca(p, T.orla if T.t != 5 else ('osso' if i % 2 else T.orla), suave(c), l, fim=.5) for i, c in enumerate(lista)]
def brilhos(p, r, pts):
    if r == 3: [p.ponto(x, y, CLARO) for x, y in pts]

CORPO = [(24, 9), (19, 9.4), (15.4, 12), (13.2, 17), (13.6, 23), (15, 28.5), (16.4, 32), (24, 33.4)]
def saiote(p, mat, orla, n=3, tom=0.):
    for i in range(n)[::-1]:
        x0 = 20.8 - i * 3.3; par(p, mat, [(x0 + 3.5, 33.4 - i * .4), (x0 - .6, 33 - i * .6), (x0 - 1.7 - i * .3, 41.4 - i * .8), (x0 + .8, 43.6 - i), (x0 + 3, 41.8 - i * .6)], bisel=1.3, tom=tom)
        if orla: risca(p, orla, [(x0 - 1.4 - i * .3, 41.2 - i * .8), (x0 + .8, 43.1 - i), (x0 + 2.7, 41.4 - i * .6)], .8, sombra=.2)
def ombreira(p, mat, orla, n=3, abre=0., cor=.9, tom=0.):
    for i in range(n)[::-1]:
        y = 11.4 + i * 4; x = 9.8 - abre - i * .5; par(p, mat, suave([(19.4 - i * 1.6, y - 2.6), (13.6, y - 4.4 + i * .8), (x, y), (x - .8, y + 4.6), (13.4 - i * .3, y + 4.8), (17.2 - i, y + 2)], 6, True), bisel=2.8, tom=tom)
        if orla: risca(p, orla, suave([(x - .5, y + 4.1), (12, y + 4.9), (16.6 - i, y + 2.4)], 6), cor, sombra=.3)
def chest(t, r):
    p, T = Peca(), Tema(t, r); m, tom, o = T.metal, T.tom, T.orla
    if t == 1: m, tom = ('couro', 'couro', 'couro2', 'capa')[r], (-.04, .06, .08, .1)[r]
    if t == 4: m, tom = 'cera', (-.06, .03, .08, .06)[r]
    if r == 3: centro(p, T.pano, [(24, 10), (15, 10), (11, 20), (12, 32), (8.6, 46), (15, 43.6), (19, 46.4), (24, 44)], bisel=2.4, tom=-.06)
    elif r or t >= 4: centro(p, T.pano, [(24, 10), (16, 10), (13, 18), (14, 30), (11.4, 45), (20, 43), (24, 46)], bisel=2.4, tom=-.06)
    else: centro(p, 'couro', [(24, 8), (18, 7.6), (13, 11), (11.5, 18), (13.4, 30), (12.4, 42), (24, 43)], bisel=3, tom=-.12)
    for x in (15, 19): [p.sulco(f([(x + 1, 35), (x - .6, 43)]), .6, .2) for f in LADOS]
    if t == 2: centro(p, m, [(24, 30), (15, 30), (13.4, 41), (18.6, 42.6), (24, 41)], bisel=1.4, tom=tom - .08); malha(p, 14, 33, 35, 42)
    if t == 3 or (r >= 2 and t != 4): saiote(p, m, o if r else None, 3, tom)
    if t == 4: [par(p, m, [(23.4, 31), (15.4, 30), (11 - r * .4, 44.6), (16, 46), (22.6, 44)], bisel=2, tom=tom) for _ in (0,)]
    centro(p, m, CORPO, bisel=5.4, alto=.85, tom=tom, ruido=T.gasto + (.03 if t in (1, 4) else 0))
    if t == 1:
        p.sulco([(24, 12), (24, 32)], .6, .3); [p.linha('corda', [(22.2, y), (25.8, y + 1.6)], .9) for y in (14, 18, 22, 26)]; [p.sulco(f([(15, 17), (18, 23), (17.4, 30)]), .6, .22) for f in LADOS]
    elif t == 2: malha(p, 14.6, 12.6, 33.6, 32)
    elif t == 3: p.sulco([(24, 11), (24, 31)], .6, .3); [p.sulco(f(suave([(15, 24.5), (19, 27), (23.6, 26.4)])), .7, .28) for f in LADOS]
    elif t == 4:
        p.sulco([(24, 11), (24, 33)], .6, .32); rebites(p, 'osso' if r == 0 else o, [(26.4, y) for y in (15, 20, 25, 30)], 1)
        if r == 0: p.linha('corda', suave([(15.4, 14), (22, 23), (32.6, 29)]), 1.7)
    if t == 5:
        for y in (15.6, 19.2, 22.8, 26.4) if r < 2 else (22, 25.4, 28.6): risca(p, 'osso', suave([(23, y + .6), (19, y - 1), (15, y + 1), (15.4, y + 3.4)]), 1.9, fim=.8)
        centro(p, 'osso', [(24, 13), (22.7, 13), (23, 31), (24, 32)], bisel=1)
    if t == 1: [par(p, m, suave([(19, 9), (13, 7.6), (9.4 - r * .4, 12), (9.6, 18), (14, 18.4), (17, 14)], 5, True), bisel=2.6, tom=tom + .02) for _ in (0,)]; r and risca(p, o, suave([(9.6, 17), (13, 18), (16.4, 14.6)]), .9)
    elif t == 4:
        par(p, m, suave([(20, 8.6), (13, 7), (8.4, 12), (8.4, 20), (14, 21), (17.6, 15)], 5, True), bisel=2.8, tom=tom + .03)
        if r: risca(p, o, suave([(8.6, 19.4), (13.6, 20.6), (17.2, 15.4)]), 1)
    elif r or t >= 3: ombreira(p, m, o if r else None, min(r + 1, 3) if t != 3 else 3, .5 * r, .9, tom)
    else: par(p, m, suave([(18.6, 9), (13.6, 8), (10, 12), (10.4, 17), (14, 17), (17, 13)], 5, True), bisel=2.6, tom=tom)
    if t == 5 and r < 2: risca(p, 'osso', suave([(13, 9), (9, 7), (7.4, 3)]), 2.4, fim=.5)
    c = suave([(16.8, 9.8), (19.4, 13), (24, 14.4)])
    if r: arco(p, o, c, 1.5)
    if r >= 2 or t in (3, 4, 5): centro(p, m, [(24, 9.6), (18.2, 8.6), (17 - (r == 3), 4.4 - (r == 3)), (20, 6), (24, 7.2)], bisel=1.4, tom=tom + .03); r and arco(p, o, [(17.2 - (r == 3), 4.6 - (r == 3)), (20, 6.1), (24, 7.3)], .9)
    if r == 3: chifres(p, T, (((9, 18), (4.6, 17), (1.6, 11)), ((10, 13), (5.6, 10.6), (4.4, 4)), ((13, 10), (10, 7), (10.6, 2))))
    if r >= 2 and t != 5:
        for c in (((15, 21.5), (19, 22.8), (21.6, 26), (23.6, 30.6)), ((15.4, 26), (18.4, 27), (20.4, 30.6))): risca(p, o, suave(c), 1, sombra=.5)
    if r == 2: p.forma(o, [(24, 13), (20.4, 18), (24, 24.4), (27.6, 18)], bisel=1.2); gema(p, T.gema, 24, 18.2, 1.9, None, 2.6)
    if r == 3: p.forma(o, [(24, 11), (21.6, 15), (18.4, 17.6), (21.2, 21.4), (24, 28.6), (26.8, 21.4), (29.6, 17.6), (26.4, 15)], bisel=1.2); gema(p, T.gema, 24, 18.4, 2.6, None, 3.4); [gema(p, T.gema, x, 11.6, 1.2, 'ouro') for x in (13.2, 34.8)]
    cinto = ('couro' if t < 4 else 'couro2', 'couro', T.pano, o)[r]; centro(p, cinto, [(24, 32), (15.8, 30.6), (15.2, 34.4), (24, 36)], bisel=1.2)
    if r == 0: p.forma(o if t == 5 else 'ferro', [(21.8, 31.6), (26.2, 31.6), (26.2, 36.2), (21.8, 36.2)], bisel=.8, furos=[[(23.2, 33), (24.8, 33), (24.8, 34.8), (23.2, 34.8)]])
    else: p.forma(o, disco(24, 34, 2.4 + .3 * (r == 3)), bisel=1.3); gema(p, T.gema, 24, 34, 1.2, None)
    fulgor(p, T, [(24, 18.6, 9 + 3 * (r - 2))]); brilhos(p, r, ((7, 24), (41, 27), (20, 3), (29, 2))); return p

def helmet(t, r):
    p, T = Peca(), Tema(t, r); m, tom, o = T.metal, T.tom, T.orla
    if t == 1: m, tom = ('couro', 'couro', 'couro2', 'capa')[r], (0, .07, .1, .1)[r]
    if t == 4: m, tom = 'cera', (-.04, .05, .1, .07)[r]
    if r >= 2 and t != 4:  # penacho
        centro(p, T.pano, suave([(24, 2), (20.6, 2.6), (19.4, 8), (21, 15), (24, 16)]), bisel=2.4, tom=.02); [p.sulco(f([(22.4, 4), (21.6, 10)]), .5, .25) for f in LADOS]
    if r == 3: chifres(p, T, (((12, 20), (5.6, 18), (3.6, 9), (6.6, 3)), ((13, 15), (9.4, 11), (10.6, 5))), 4)
    if t == 1:
        centro(p, 'couro2', [(24, 24), (12, 24), (11, 36), (15, 41), (19, 36), (24, 35)], bisel=2, tom=-.1)
        centro(p, m, suave([(24, 8), (17, 9.4), (12, 15), (10.6, 25), (11, 27)]) + [(24, 28)], bisel=7, alto=.8, tom=tom, ruido=.03); p.sulco([(24, 9), (24, 26)], .6, .28); [p.sulco(f(suave([(19, 10), (16, 17), (15.6, 26)])), .6, .24) for f in LADOS]
        par(p, m, [(11, 26), (17, 27.6), (16.4, 36), (13.6, 41), (11.4, 35)], bisel=1.8, tom=tom - .04); centro(p, o if r else 'couro2', [(24, 24.4), (10.6, 23), (10.4, 27), (24, 28.8)], bisel=1.4); rebites(p, 'ferro' if r == 0 else 'ouro', [(13.4, 25.4), (18, 26.4), (30, 26.4), (34.6, 25.4)], .9)
        p.sulco([(13, 41), (16, 44)], .5, 0)
    elif t == 4:
        centro(p, 'negro', suave([(24, 15), (16, 19), (14, 29), (17, 37), (24, 40)]), bisel=3, tom=-.1)
        cap = suave([(24, 4), (16, 7), (10.4, 16), (9.6, 28), (11, 38), (8.4, 44)]) + [(16, 45), (24, 46)]
        centro(p, m, cap, bisel=4.6, tom=tom, furos=[q(suave([(24, 15.6), (17.4, 19), (15, 28), (18, 37), (24, 40.6)]))], ruido=.03); [p.sulco(f(suave(c)), .6, .26) for f in LADOS for c in (((20, 7), (14, 16), (12.4, 27)), ((13, 32), (14, 39), (12.6, 44)))]
        for x in (20.4, 27.6): p.forma('bronze' if r == 0 else T.gema, disco(x, 27, 1.5, ry=1), bisel=.4, tom=.3, sombra=0)
        arco(p, o if r else 'corda', suave([(18.4, 37.4), (15.2, 29), (17.6, 19.4), (24, 15.8)]), 1.5 if r else 1); p.forma(o, disco(24, 42.4, 2.2), bisel=1.3); r and gema(p, T.gema, 24, 42.4, 1.2, None)
        if r >= 2: risca(p, o, suave([(22, 11), (16, 13.4), (12.4, 20), (11.6, 27)]), 1.1); gema(p, T.gema, 24, 11, 1.7, o, 2.2)
    else:
        centro(p, 'negro', [(24, 20), (14, 21), (14, 36), (18, 42), (24, 43)], bisel=3, tom=-.12)
        if t == 2:
            centro(p, m, suave([(24, 6), (17, 7.6), (11.4, 14), (10.4, 24), (10.6, 27)]) + [(24, 27)], bisel=8, alto=.8, tom=tom, ruido=T.gasto); centro(p, m, [(24, 26), (21.9, 26), (22, 36), (24, 37.6)], bisel=1.2, tom=tom + .1)
            par(p, m, [(10.4, 26), (16.4, 27), (17.4, 38), (14.4, 42), (11, 37)], bisel=1.8, tom=tom); centro(p, o if r else m, [(24, 23.4), (10, 22.4), (10, 26.6), (24, 28)], bisel=1.4, tom=0 if r else tom + .06); rebites(p, 'aco' if r == 0 else 'ouro', [(12.4, 24.6), (17.6, 25.4), (30.4, 25.4), (35.6, 24.6)], .8)
            centro(p, o if r else m, [(24, 5.4), (22.7, 6), (22.7, 24), (24, 24)], bisel=1, tom=0 if r else tom + .05)
        elif t == 3:
            centro(p, m, suave([(24, 5.6), (16.6, 7.4), (11, 14), (10, 24), (11, 34), (15, 41)]) + [(24, 45)], bisel=7, alto=.85, tom=tom)
            p.forma('negro', [[(12, 22.6), (22.8, 24), (22.8, 26.6), (12.4, 25.4)], espelha([(12, 22.6), (22.8, 24), (22.8, 26.6), (12.4, 25.4)])], bisel=.5, tom=-.2, sombra=0)
            [p.sulco(f([(x, 31 + i * .6), (x - .4, 37 + i)]), .9, .5) for f in LADOS for i, x in enumerate((15, 17.6, 20.2))]; arco(p, o if r else m, [(10.6, 20.4), (24, 22.6)], 1.7, tom=0 if r else tom + .08); p.linha(o if r else m, [(24, 23), (24, 44)], 1.4, tom=0 if r else tom + .08); rebites(p, 'ferro' if r == 0 else o, [(11.6, 28), (36.4, 28)], 1.5)
        else:
            centro(p, m, suave([(24, 5), (16, 7), (10.4, 14.6), (10, 25)]) + [(13, 30), (24, 28)], bisel=7, alto=.85, tom=tom, ruido=T.gasto)
            centro(p, 'osso', suave([(24, 15), (17.4, 16), (13, 21), (13, 28), (16.6, 33), (17.4, 41)]) + [(24, 43)], bisel=5, alto=.8, tom=.02)
            for x in (19, 29): p.forma('negro', disco(x, 27, 3.1, ry=2.8), bisel=1, tom=-.15, sombra=0); p.forma(T.gema or 'pano_s', disco(x, 27, 1.1), bisel=.4, tom=.35, sombra=0)
            p.forma('negro', [(24, 29.6), (22.4, 34), (25.6, 34)], bisel=.4, tom=-.1, sombra=0); [p.sulco([(x, 37), (x, 42)], .7, .5) for x in (19.6, 21.8, 24, 26.2, 28.4)]
            par(p, m, [(10, 24), (13.4, 27), (16, 34), (14, 42), (10.6, 34)], bisel=1.7, tom=tom)
            if r: arco(p, o if r > 1 else 'osso', suave([(10.4, 23), (16, 15.6), (24, 13.4)]), 1.5)
            else: risca(p, 'osso', suave([(13, 13), (9, 10), (8.4, 5)]), 2.6, fim=.5)
    if t != 4:
        y = {1: 25.8, 2: 25, 3: 19, 5: 11}[t]
        if r == 1: p.forma(o, disco(24, y, 2.5), bisel=1.5); gema(p, T.gema, 24, y, 1.3, None); p.forma(T.pano, suave([(34, y - 2), (37, y - 10), (42.6, y - 17), (43.6, y - 9), (41, y - 2), (36.6, y + 2)], 5, True), bisel=2); p.sulco(suave([(36, y), (39.4, y - 7), (42, y - 13)]), .6, .3); p.forma(o, disco(36, y, 1.7), bisel=1.2)
        if r >= 2:
            risca(p, o, suave([(22, y - 1), (17, y - 5), (13, y - 5.6), (10, y - 9)]), 2, fim=.6); p.forma(o, [(24, y - 7 - r), (21, y - 1), (24, y + 4), (27, y - 1)], bisel=1.2); gema(p, T.gema, 24, y - 1.4, 1.5 + .3 * (r - 2), None, 2.3)
            fulgor(p, T, [(24, y - 1, 10 + 2 * (r - 2))])
    else: fulgor(p, T, [(20.4, 27, 5), (27.6, 27, 5), (24, 11, 6)])
    brilhos(p, r, ((16, 4), (33, 3), (43, 20), (5, 26))); return p

def _dedos(p, f, mat, tom, orla=None):
    for i, (x, y) in enumerate(((5.6, 8.6), (9, 5.6), (12.8, 5), (16.4, 7.4))):
        p.linha(mat, f([(x + .8, 21), (x, y)]), 3.7, fim=3, tom=tom); [p.sulco(f([(x - 1.6, y + k), (x + 2, y + k - .2)]), .6, .3) for k in (4, 8)]
        if orla: p.linha(orla, f([(x - 1.2, y + 2.2), (x + 1.3, y + 2)]), 1, sombra=.4)
    p.linha(mat, f(suave([(17, 25), (20.4, 21), (21, 16)])), 4, fim=3, tom=tom)
def gloves(t, r):
    p, T = Peca(), Tema(t, r); m, tom, o = T.metal, T.tom, T.orla; dedo = 'couro' if t < 4 else 'couro2'
    if t == 1: m, tom = ('couro', 'couro', 'couro2', 'capa')[r], (0, .07, .1, .12)[r]; dedo = m
    if t == 4: m, tom = 'cera', (-.03, .05, .1, .08)[r]; dedo = m
    for f in (lambda z: espelha(z), lambda z: [(x + 1, y) for x, y in z]):
        _dedos(p, f, m if t == 3 or (t == 5 and r) else dedo, tom if t != 2 else -.02, o if r >= 2 else ('osso' if t == 5 else None))
        p.forma(m, f(suave([(4.6, 18), (11, 16), (18, 18), (18.4, 25), (16, 29), (6.6, 29), (4, 25)], 5, True)), bisel=3, tom=tom, ruido=T.gasto)
        cano = [(6, 28), (16.6, 28), (19.4, 42), (12, 44.4), (3, 42)]
        if r == 3: [p.linha(o if t != 5 or k else 'osso', f(suave(c)), 2.7, fim=.5) for k, c in enumerate((((5, 40), (1.4, 37), (1.2, 31)), ((6, 34), (2.6, 30), (2.6, 25))))]
        p.forma(m if r < 3 or t != 1 else 'negro', f(cano), bisel=3, tom=tom - .02, ruido=T.gasto)
        if t == 1: [p.linha('corda' if r < 2 else o, f([(8.4, y), (13.6, y + 2)]), .9) for y in (32, 36)]; p.linha('couro2' if r == 0 else o, f([(3.4, 41), (12, 43.2), (19, 41)]), 2)
        elif t == 2: [p.sulco(f([(5.4 - i * .6, 31.6 + i * 3.4), (17.4 + i * .5, 31.6 + i * 3.4)]), .7, .34) for i in range(3)]; rebites(p, 'aco' if r == 0 else o, f([(6.6, 21), (10.2, 20), (13.6, 20.4)]), .95)
        elif t == 3: [p.forma(m, f([(6 - i * .9, 28 + i * 4), (16.6 + i * .8, 28 + i * 4), (17.6 + i * .8, 32.6 + i * 4), (11.6, 34.4 + i * 4), (5 - i * .8, 32.6 + i * 4)]), bisel=1.5, tom=tom) for i in range(3)]; p.sulco(f([(6, 21), (11, 19.4), (16, 21)]), .7, .35)
        elif t == 4: p.linha('corda' if r < 2 else o, f([(5.8, 29.4), (16.8, 29.4)]), 2.2); [p.sulco(f([(7 + i * 3, 32), (6 + i * 3.6, 41)]), .6, .26) for i in range(4)]; p.linha('corda' if r < 2 else o, f([(3.8, 40), (18.6, 40)]), 1.5)
        else: [p.linha('osso', f([(6 + i * 3.4, 30), (5 + i * 4, 40)]), 2, fim=1.2) for i in range(4)]; p.linha(o if r > 1 else 'negro', f([(5.6, 29), (17, 29)]), 2); [p.linha('osso', f([(6.4 + i * 3.6, 20), (6 + i * 3.8, 16.6)]), 1.8, fim=.6) for i in range(3)]
        if r:
            if t not in (1,): p.linha(o, f([(3.4, 41.4), (12, 43.8), (19, 41.4)]), 1.5)
            c = f([(11, 23.4)])[0]; p.forma(o, disco(*c, 2.6 + .3 * r) if r < 3 else f([(11, 17.6), (13, 22), (17, 23.4), (13, 25), (11, 30), (9, 25), (5, 23.4), (9, 22)]), bisel=1.3); gema(p, T.gema, *c, 1.4 + .3 * (r - 1), None)
            if r >= 2: [p.linha(o, f([(5.6, yy), (11.4, yy + 3.4), (17.2, yy)]), 1.1, sombra=.4) for yy in (31.4, 35.4)[:r - 1]]
            fulgor(p, T, [(*c, 7 + 2 * (r - 2))])
    brilhos(p, r, ((23, 6), (4, 14), (44, 13), (24, 36))); return p

def pants(t, r):
    p, T = Peca(), Tema(t, r); m, tom, o = T.metal, T.tom, T.orla; base = [['couro', 'couro2', 'couro2', 'cera', 'veu'][t - 1], 'pano_v', 'pano_a', 'pano_r'][r]; bt = (-.04, -.04, -.06, -.1)[r]
    if t == 1: m, tom = ('couro', 'couro', 'couro2', 'capa')[r], (0, .07, .1, .12)[r]
    if t == 4: m, tom = 'cera', (0, .07, .1, .08)[r]
    if r == 3: par(p, T.pano, [(13, 10), (9, 24), (5.4, 40), (10, 37.6), (13, 41), (16, 20)], bisel=1.8, tom=-.02); chifres(p, T, (((10, 18), (5, 17), (3, 11)), ((11, 29), (6.4, 28), (4, 22))), 2.6)
    par(p, base, [(24, 7), (12.6, 7), (10.6, 16), (10.8, 30), (11.6, 45), (20.8, 45), (22.4, 30), (24, 19)], bisel=3.6, tom=bt, ruido=.02); [p.sulco(f([(20.6, 20), (18.6, 26)]), .6, .25) for f in LADOS]
    if t == 1:
        if r == 0: p.forma('couro2', [(28, 17), (34, 16.4), (34.4, 23), (28.6, 23.4)], bisel=.9); [p.sulco([(x, 16.4), (x, 18)], .5, .4) for x in (29, 31, 33)]
        par(p, m, [(11.4, 26), (21.6, 26), (21, 34), (16, 36), (11.4, 34)], bisel=1.8, tom=tom + .03); [p.linha('corda' if r < 2 else o, f([(11.6, y), (20.8, y + .6)]), 1.2) for f in LADOS for y in (39, 42)]
    elif t == 2: par(p, m, [(23, 11), (12, 11), (10.8, 22), (11.4, 29), (21.6, 29), (23.4, 18)], bisel=2.6, tom=tom, ruido=T.gasto); malha(p, 11.6, 13, 36, 28.6); par(p, m, suave([(11, 29), (16.4, 27), (21.8, 29), (21, 34), (16.4, 36), (11.6, 34)], 4, True), bisel=2.4, tom=tom + .06); par(p, m, [(12, 36), (21, 36), (20.4, 44.6), (12.2, 44.6)], bisel=2.4, tom=tom)
    elif t in (3, 5):
        for i in range(3): par(p, m, [(22.6 - i * .3, 11.4 + i * 4.6), (11.4, 10.6 + i * 4.6), (10, 16 + i * 4.6), (16, 18.4 + i * 4.6), (22.4 - i * .4, 16 + i * 4.6)], bisel=1.6, tom=tom)
        par(p, 'osso' if t == 5 else m, suave([(10.6, 29), (16.4, 26.4), (22, 29), (20.8, 34.4), (16.4, 37), (11.4, 34.4)], 4, True), bisel=2.6, tom=.02 if t == 5 else tom + .06); par(p, m, [(11.8, 36), (21.2, 36), (20.6, 45), (12, 45)], bisel=2.8, tom=tom); [p.sulco(f([(16.4, 37), (16.4, 44.6)]), .6, .3) for f in LADOS]
        if t == 5: [p.forma('negro', f(disco(x, 31, 1.2)), bisel=.4, sombra=0) for f in LADOS for x in (14.4, 18.4)]; [p.sulco(f([(x, 34), (x, 36)]), .6, .5) for f in LADOS for x in (15.4, 17.4)]
    else:
        par(p, m, [(23.6, 9), (12.4, 9), (9, 24), (8.4, 30), (15, 31.6), (21, 29), (23.6, 18)], bisel=2.6, tom=tom); [p.sulco(f([(15, 12), (12, 29)]), .6, .26) for f in LADOS]; par(p, 'couro2', [(11, 33), (21.8, 33), (21, 45), (11.8, 45)], bisel=2.2, tom=.06); [p.linha('corda' if r < 2 else o, f([(11.4, y), (21.4, y + 1.4)]), 1.1) for f in LADOS for y in (35, 38.4, 41.8)]
    if r:
        risca(p, o, [(11.8, 44.4), (20.8, 44.4)], 1.4)
        if t in (2, 3, 5): risca(p, o, suave([(11.4, 34.4), (16.4, 36.6), (20.8, 34.4)]), 1)
        [(p.forma(o, disco(x, 31, 2.4 + .2 * r), bisel=1.3), gema(p, T.gema, x, 31, 1.3 + .2 * (r - 1), None)) for x in (16.4, 31.6)] if t != 5 else None
    if r >= 2: risca(p, o, suave([(21.6, 13), (17, 17), (13.6, 23), (12, 26)]), 1.1); centro(p, T.pano, [(24, 10), (20.4, 10), (20, 24), (24, 30)], bisel=1.4, tom=.04); arco(p, o, [(20.2, 23.8), (24, 29.6)], 1)
    centro(p, ('couro2', 'couro', 'couro', o)[r] if t != 1 or r else 'couro2', [(24, 5.4), (12.2, 5), (11.8, 9.6), (24, 10.6)], bisel=1.3); y = 7.8
    if r == 0: p.forma(o if t != 1 else 'ferro', [(21.6, 5.4), (26.4, 5.4), (26.4, 10.4), (21.6, 10.4)], bisel=.8, furos=[[(23.2, 7), (24.8, 7), (24.8, 8.8), (23.2, 8.8)]])
    else: p.forma(o, disco(24, y, 2.8) if r < 3 else [(24, 3), (20, y), (24, 14), (28, y)], bisel=1.4); gema(p, T.gema, 24, y, 1.5 + .1 * r, None)
    fulgor(p, T, [(24, y, 6 + 2 * (r - 2)), (16.4, 31, 6), (31.6, 31, 6)]); brilhos(p, r, ((8, 6), (41, 8), (24, 38), (43, 32))); return p

def boots(t, r):
    p, T = Peca(), Tema(t, r); m, tom, o = T.metal, T.tom, T.orla; base = ['couro', 'couro', 'couro2', 'cera', 'couro2'][t - 1]; bt = (-.02, .05, .06, 0)[r]
    if r == 3 and t < 4: base = 'capa' if t == 1 else 'couro2'; bt = .06
    for f, s in ((lambda z: [(x + 14.6, y - 3.8) for x, y in z], -.12), (lambda z: [(x - 1, y + 1) for x, y in z], 0)):
        if r == 3: [p.linha(o if k or t != 5 else 'osso', f(suave(c)), 2.7, fim=.5) for k, c in enumerate((((10, 13), (5, 12), (2.6, 5)), ((10, 20), (5.6, 20), (3.4, 15))))]
        elif r == 2: p.linha(o, f(suave([(10, 14), (6, 12), (4.4, 6.6)])), 2.3, fim=.6)
        if s == 0: p.linha('negro', f(suave([(20.6, 6), (21.4, 20), (21.4, 26.4), (28, 30.4), (32.4, 36), (32.4, 41)])), 2, tom=-.5, sombra=.6)
        p.forma(base, f(suave([(8.4, 8), (20.6, 8), (20, 20), (20.6, 27), (27.4, 31), (31.4, 36), (31, 39.6)], 5) + [(8.4, 39.6)] + suave([(8, 36), (9.6, 27), (9, 18), (8.4, 8)], 5)), bisel=3.6, tom=bt + s, ruido=.02)
        p.forma('couro2' if r < 2 else 'negro', f([(7.6, 38.6), (31.6, 38.6), (31.4, 41.6), (16, 41.6), (15.4, 42.8), (7.6, 42.8)]), bisel=.9, tom=-.08)
        if t in (2, 3, 5) or (r == 3 and t != 4):
            mm = 'capa' if t == 1 else m
            p.forma(mm, f(suave([(23, 29.4), (28.4, 32), (31.6, 37)]) + [(31, 39.4), (22, 39.4)]), bisel=2, tom=tom + s + .04)
            if t != 2: [p.forma(mm, f([(18 + i * 2.8, 27 + i * 1.6), (22.6 + i * 2.8, 29 + i * 1.6), (22 + i * 2.6, 39), (17 + i * 2.6, 39)]), bisel=1.3, tom=tom + s) for i in range(2)]; p.forma(mm, f([(10.4, 10), (21, 9), (20.6, 25), (16, 27.4), (10.6, 25)]), bisel=2.6, tom=tom + s); p.sulco(f([(16.6, 10), (16.4, 26)]), .6, .3)
            else: [p.linha(m, f([(9.4, y), (20.2, y)]), 2.2, tom=tom + s) for y in (15, 22)]
        if t == 5: p.forma('osso', f(suave([(12, 11), (16, 9), (20.4, 11), (20, 16), (18, 20), (14, 20), (12.2, 16)], 4, True)), bisel=2.2, tom=s); [p.forma('negro' if r == 0 else T.gema, f(disco(x, 14.6, 1.2)), bisel=.4, tom=.2 * (r > 0), sombra=0) for x in (14.6, 18)]; [p.linha('osso', f([(x, 36), (x + 2, 39)]), 1.8, fim=.6) for x in (24, 27, 29.6)]
        if t == 1: [p.linha('corda' if r < 2 else o, f([(13.6, y), (19.8, y + 1.6)]), .9) for y in (13, 17, 21)]
        if t == 4: p.forma(base, f([(7, 6), (22, 6), (22.6, 14), (15, 15.4), (6.6, 14)]), bisel=1.8, tom=bt + s + .08); [p.linha('corda' if r < 2 else o, f([(9.6, y), (20.6, y + .8)]), 1.4) for y in (20, 24)]; p.linha('alga', f(suave([(25, 39), (26, 36), (24.6, 33)])), 1.6, fim=.7)
        if t != 4: p.forma(('couro2' if t < 3 else base) if r == 0 else o, f([(7.4, 6), (21.6, 6), (21.4, 10), (7.6, 10)]), bisel=1.5, tom=s)
        if r:
            if t == 4: p.linha(o, f([(7, 13.6), (15, 15), (22.2, 13.6)]), 1.3)
            p.linha(o, f(suave([(9, 31), (14, 32), (18.6, 28.4)])), 1.3); c = f([(14.6, 15 if t != 5 else 23.4)])[0]
            if t != 1 or r > 1: p.forma(o, disco(*c, 2.5) if r == 1 else [(c[0], c[1] - 5), (c[0] - 3, c[1]), (c[0], c[1] + 5), (c[0] + 3, c[1])], bisel=1.3); gema(p, T.gema, *c, 1.3 + .2 * (r - 1), None)
            fulgor(p, T, [(*c, 6 + 2 * (r - 2))])
        if r == 1: p.linha(T.pano, f(suave([(8.4, 11), (5, 13), (5, 18), (2.6, 21)])), 2.4, fim=.8)
    brilhos(p, r, ((27, 3), (43, 14), (38, 24), (6, 30))); return p

def ring(t, r):
    p, T = Peca(), Tema(t, r); m = ('cobre', 'prata', 'ouro', 'azin', 'negro')[t - 1]; tom = (-.04, .02, .05, .08)[r] + .03 * (t == 5); o = T.orla if r else m; C = (24, 30)
    G = T.gema or (None, 'lagrima', 'rubi', 'gema_v', 'abismo')[t - 1]; y = 14.4
    p.forma(m, disco(*C, 14.6, 48, ry=13.6), bisel=2.6, tom=tom, furos=[disco(24, 29.4, 10, 48, ry=9)], ruido=.05 if r == 0 and t in (1, 4) else 0)
    p.forma(m, [(24 + 11.6 * math.cos(a), 31 + 10.6 * math.sin(a)) for a in np.linspace(math.pi * 1.06, math.pi * 1.94, 20)] + [(24 + 9.6 * math.cos(a), 29.6 + 8.6 * math.sin(a)) for a in np.linspace(math.pi * 1.94, math.pi * 1.06, 20)], bisel=.8, tom=-.2, sombra=0)
    if t == 2 or r == 1: [p.linha(o if r else m, [(24 + a * math.cos(z), 30 + a * .93 * math.sin(z)) for a in (11, 13.8)], .9, tom=-.1 if not r else 0, sombra=.4) for z in np.linspace(.3, 2.84, 7)]
    if t == 4: [p.forma(m, [(24 + 14 * math.cos(z), 30 + 13 * math.sin(z)), (24 + 17.6 * math.cos(z + .1), 30 + 16.6 * math.sin(z + .1)), (24 + 14 * math.cos(z + .24), 30 + 13 * math.sin(z + .24))], bisel=.8, tom=tom) for z in (.5, 1.1, 1.7, 2.3)]
    if t == 5: [p.linha('osso', [(24 + 12.2 * math.cos(z), 30 + 11.3 * math.sin(z)), (24 + 12.2 * math.cos(z + .24), 30 + 11.3 * math.sin(z + .24))], 2, sombra=.5) for z in np.linspace(.2, 2.7, 6)]
    if r >= 2: [par(p, o, suave(c, 5, True), bisel=1.5) for c in (((21, 20), (15, 16.6), (9.6, 21), (10.4, 26.6), (13.4, 21.4), (19, 21)),)]; rebites(p, T.gema, [(24 + 12.3 * math.cos(z), 30 + 11.4 * math.sin(z)) for z in (.5, 1.04, 1.57, 2.1, 2.64)], .9)
    if r == 3: centro(p, o if t != 5 else 'osso', [(24, .6), (22, 7), (18.6, 2.6), (18, 9), (12.4, 6.4), (15, 13), (10.6, 14), (16, 19), (24, 21)], bisel=1.3)
    if G is None: p.forma(m, suave([(17, 17), (19, 12.6), (24, 11.4), (29, 12.6), (31, 17), (24, 20)], 5, True), bisel=2.4, tom=tom + .04); p.sulco([(21, 15), (24, 13.4), (27, 15), (24, 17), (21, 15)], .7, .4)
    else:
        R0 = 3.2 + .7 * r; p.forma(o, [(24 - R0 - 1.8, y), (24 - R0, y + R0 + 1.4), (24 + R0, y + R0 + 1.4), (24 + R0 + 1.8, y)], bisel=1.4, tom=0 if r else tom)
        corte = disco(24, y, R0, 20) if t in (1, 4) else [(24 + R0 * 1.12 * math.cos(a), y + R0 * 1.12 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 8, endpoint=False) + math.pi / 8] if t != 5 else suave([(24, y - R0 * 1.5), (24 - R0, y + .6), (24, y + R0), (24 + R0, y + .6)], 5, True)
        p.forma(G, corte, bisel=R0 * .9, perfil='redondo' if t in (1, 4, 5) else 'chanfro', tom=.12); p.forma(G, [(24 - R0 * .6, y - R0 * .1), (24 - R0 * .1, y - R0 * .7), (24, y - R0 * .3), (24 - R0 * .3, y + R0 * .1)], bisel=.3, tom=.55, sombra=0)
        [p.linha(o if r else m, [(24 + sx * (R0 + .4), y + sy * (R0 - .6)), (24 + sx * (R0 - 1.4), y + sy * (R0 - 2))], 1.5, tom=.05) for sx in (-1, 1) for sy in (-1, 1)]
    fulgor(p, T, [(24, y, 12 + 2 * (r - 2))]); brilhos(p, r, ((12, 8), (37, 4), (41, 16), (30, 2))); return p

def amulet(t, r):
    p, T = Peca(), Tema(t, r); cor = ('corda', 'prata', 'ouro', 'veu', 'negro')[t - 1]; o = T.orla if r else ('osso', 'prata', 'ouro', 'prata', 'negro')[t - 1]; G = ['osso' if r == 0 else T.gema, T.gema or 'lagrima', 'ambar', T.gema or 'veu', 'lagrima'][t - 1]; y = 32
    cord = suave([(24, 2.6), (15, 4), (8.6, 10.6), (11, 18.6), (20, 24.4)], 7)
    for f in LADOS:
        if t == 1 or t == 4: p.linha(cor, f(cord), 1.5, tom=.04)
        else: [p.forma(cor if r < 2 else o, f(disco(*c, 1.25)), bisel=.9, tom=.05) for c in cord[::3]]
        if t == 1: [p.linha('osso', f([(x, yy), (x - 1.6, yy + 5)]), 2.4, fim=.7) for x, yy in ((11, 17), (15.4, 21))]
        if r == 2: gema(p, T.gema, *f([(11, 18.4)])[0], 1.3, o)
        if r == 3: gema(p, T.gema, *f([(9.4, 15)])[0], 1.3, o); gema(p, T.gema, *f([(14.4, 21)])[0], 1.3, o)
    p.forma(o, disco(24, 24, 2.4), bisel=1, furos=[disco(24, 23.6, 1)])
    if r == 2: [par(p, o, suave([(21, 28 + k * 4), (14 + k, 23.4 + k * 4), (7.4 + k * 2, 24 + k * 4.4), (10 + k * 2, 30 + k * 3.6), (20, 35 + k * 4)], 5, True), bisel=1.5, tom=-.03) for k in (1, 0)]
    if r == 3:
        n = 12; p.forma(o if t != 5 else 'osso', [(24 + (13.4 if k % 2 == 0 else 9) * (1 - .12 * (k % 4 == 2)) * math.sin(k * math.pi / n), 32.6 + (13.4 if k % 2 == 0 else 9) * (1 - .12 * (k % 4 == 2)) * math.cos(k * math.pi / n)) for k in range(2 * n)], bisel=1.4, tom=-.04)
    if t == 1:
        if r: p.forma(o, disco(24, y, 7.4), bisel=1.6)
        centro(p, 'osso', suave([(24, 25.6), (19.6, 26.6), (17.6, 31), (19.4, 35), (20.4, 39.4)]) + [(24, 40.4)], bisel=3, tom=.04); [p.forma('negro' if not r else T.gema, disco(x, 31.6, 1.5), bisel=.5, tom=.2 * (r > 0), sombra=0) for x in (21.4, 26.6)]; p.forma('negro', [(24, 33), (23.1, 35), (24.9, 35)], bisel=.2, sombra=0); [p.sulco([(x, 37), (x, 40)], .6, .5) for x in (22.4, 24, 25.6)]
    elif t == 2: p.forma(o, disco(24, y + .6, 8.2, 30), bisel=1.8); p.forma('prata', disco(24, y + .6, 6.2, 30), bisel=1, tom=-.06); [p.linha(o, [(24 + 2.4 * math.cos(a), 32.6 + 2.4 * math.sin(a)), (24 + 7 * math.cos(a), 32.6 + 7 * math.sin(a))], 1.1, sombra=.4) for a in np.arange(8) * math.pi / 4]; gema(p, G, 24, 32.6, 2.6 + .3 * r, o)
    elif t == 3: p.forma(o, [(24, 23.6), (16.6, 29), (17.4, 37), (24, 43.6), (30.6, 37), (31.4, 29)], bisel=1.8); p.forma('ambar', [(24, 26), (18.9, 30), (19.5, 36), (24, 40.8), (28.5, 36), (29.1, 30)], bisel=3, perfil='chanfro', alto=.8, tom=.1); p.forma('ambar', [(21, 30), (23.4, 28), (23.4, 31), (21.4, 34)], bisel=.3, tom=.55, sombra=0); p.linha('negro', [(25, 33), (26, 36)], 1.3, sombra=0); p.brilho(24, 33, 10, (255, 170, 60), .5)
    elif t == 4:
        p.forma(o, disco(24, y + 1, 8.6, 32), bisel=1.4, furos=[disco(24, y + 1, 6.9, 32)]); [p.linha('veu', [(24, 33), (24 + 7.4 * math.cos(a), 33 + 7.4 * math.sin(a))], .8, tom=.25, sombra=.3) for a in np.arange(8) * math.pi / 4 + .2]
        for R0 in (3.2, 5.4): p.linha('veu', [(24 + R0 * math.cos(a), 33 + R0 * math.sin(a)) for a in np.arange(9) * math.pi / 4 + .2], .8, tom=.25, sombra=.3)
        p.forma(T.gema or 'negro', disco(24, 33.6, 2.3 + .2 * r), bisel=2, tom=.1); p.forma(T.gema or 'negro', disco(24, 30.6, 1.4), bisel=1, tom=.1); [p.linha('negro', [(24 + s * 1.6, 33 + k), (24 + s * 4, 31.6 + k * 1.8), (24 + s * 5, 34 + k * 1.8)], .8, sombra=.3) for s in (-1, 1) for k in (-1, .6, 2)]
    else: p.forma(o if r else 'negro', suave([(24, 22.6), (17.4, 31), (17, 37), (24, 43.4), (31, 37), (30.6, 31)], 6, True), bisel=1.8, tom=.06); p.forma(G, suave([(24, 25.6), (19.8, 32), (19.6, 37), (24, 40.8), (28.4, 37), (28.2, 32)], 6, True), bisel=4, tom=.08); p.forma(G, disco(22, 34.6, 1.2, ry=1.9), bisel=.3, tom=.55, sombra=0); risca(p, 'osso', suave([(17.4, 37), (20, 42), (24, 44)]), 1.6, fim=1); p.brilho(24, 34, 10, (120, 205, 255), .5)
    fulgor(p, T, [(24, 33, 12 + 2 * (r - 2))]); brilhos(p, r, ((8, 30), (40, 28), (36, 42), (24, 14))); return p
ARMADURAS = dict(helmet=helmet, chest=chest, gloves=gloves, pants=pants, boots=boots, ring=ring, amulet=amulet)
