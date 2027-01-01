"""Roupa de mago: cinco chapéus e cinco túnicas, em 4 acabamentos. As mesmas cores e cortes de tools/art/roupa/magia.py."""
from forja import *
from armas import fulgor, CLARO
from armaduras import q, centro, par, risca, arco, brilhos, LADOS
COMUM = ('corda', 'pano_s', 'couro2', 'cera', 'veu')
TOM = (-.1, -.2, 0, -.05, -.12)
def _tema(t, r):
    T = Tema(t, r); la = COMUM[t - 1] if r == 0 else T.pano; tom = TOM[t - 1] if r == 0 else (-.02 if t < 4 else -.1)
    o = (('couro2', 'couro2', 'latao', 'bronze', 'osso')[t - 1]) if r == 0 else ('osso' if t == 5 and r == 1 else T.orla); return T, la, tom, o
def chapeu(t, r):
    p = Peca(); T, la, tom, o = _tema(t, r); W = (16, 20, 21.4, 22, 21.4)[t - 1]; y = 35; topo = (12, 8, 4, 9, 4)[t - 1]; px = (25, 28, 30.5, 38, 17)[t - 1]; cai = (0, .6, 1, 4, 2)[t - 1]
    if t == 5: par(p, 'veu', [(13, 36), (20, 37), (19, 45), (16, 42.6), (14, 46), (11.6, 42)], bisel=1.2, tom=-.16)
    p.forma(la, disco(24, y, W, ry=7.4), bisel=3, tom=tom - .06); p.forma('negro', disco(24, y + 2.6, W - 5, ry=3.6), bisel=1, tom=-.16, sombra=0)
    aba = suave([(24 - W, y - 1 + cai), (24 - W * .6, y - 3.4), (24, y - 4.4), (24 + W * .6, y - 3.4), (24 + W, y - 1 + cai), (24 + W * .72, y + 4.4 + cai * .5), (24, y + 5), (24 - W * .72, y + 4.4 + cai * .5)], 7, True); p.forma(la, aba, bisel=2.6, tom=tom)
    if r: p.linha(o, suave([(24 - W + .8, y + .6 + cai), (24 - W * .7, y + 4 + cai * .5), (24, y + 4.6), (24 + W * .7, y + 4 + cai * .5), (24 + W - .8, y + .6 + cai)]), 1.5)
    ponta = [(px - 2.4, topo + 1.6), (px, topo), (px + 1.8, topo + 2.4)] if t != 4 else [(px - 1, topo), (px + 2.6, topo + 3.4), (px + 1, topo + 5)]
    meio = [(14.6, 22), (19 if t != 5 else 14, 14)], [(30 if t != 4 else 32, 15), (33.2, 23)]
    p.forma(la, suave([(12, y)] + meio[0]) + ponta + suave(meio[1] + [(36, y)]) + [(24, y + 2)], bisel=6.5, alto=.9, tom=tom, ruido=.025)
    p.sulco(suave([(15.4, 24), (21, 22.4), (27, 24.6)]), .7, .3); p.sulco(suave([(31.4, 17.6), (26, 18.6), (22.6, 16.4)]), .7, .28)
    p.linha(o, suave([(12.6, y - 2), (18, y + 1), (24, y + 1.8), (30, y + 1), (35.4, y - 2)]), 3.6, tom=.0 if r else .06)
    if t == 4: p.linha('corda', [(px + 1.4, topo + 4), (px + 1.8, topo + 9)], .8); gema(p, 'ambar', px + 1.8, topo + 11.4, 2.1, 'bronze', 2.6); p.brilho(px + 1.8, topo + 11.4, 8, (255, 190, 80), .6)
    if t == 5: [p.forma('osso', disco(x, y + 5.4, 1.5, ry=2.2), bisel=1) for x in (9, 39)]
    if r == 0 and t in (2, 3): p.forma('latao' if t == 3 else 'ferro', [(20.8, y - 2.4), (27.2, y - 2.4), (27.2, y + 4), (20.8, y + 4)], bisel=.9, furos=[[(22.6, y - .6), (25.4, y - .6), (25.4, y + 2.2), (22.6, y + 2.2)]])
    if r == 1:
        p.forma(T.pano, suave([(34, y - 4), (35.6, y - 14), (42, y - 21), (43.6, y - 13), (41, y - 6), (37, y - 2)], 5, True), bisel=2, tom=.1); p.sulco(suave([(36, y - 4), (39, y - 11), (42, y - 17)]), .6, .3)
        p.forma(o, disco(24, y + .6, 2.9), bisel=1.5); gema(p, T.gema, 24, y + .6, 1.5, None)
    if r >= 2:
        e = r - 2; p.forma(o, [(24, y - 6 - e), (20.2 - e * .5, y + .4), (24, y + 6.4 + e * .4), (27.8 + e * .5, y + .4)], bisel=1.3); gema(p, T.gema, 24, y + .2, 2 + .4 * e, None, 2.9 + .4 * e); fulgor(p, T, [(24, y, 11 + 2 * e)])
    if r == 3:
        p.linha(o, suave([(18, 18.4), (23, 20.4), (31, 18.6)] if t != 5 else [(15, 17), (20, 19.6), (30.4, 18)]), 1.8)
        if t != 4: p.forma(T.gema, [(px, topo - 3.6), (px - 2.2, topo + .4), (px, topo + 4), (px + 2.2, topo + .4)], bisel=1, tom=.14); p.brilho(px, topo, 8, T.luz, .7)
    brilhos(p, r, ((8, 14), (41, 10), (6, 27), (43, 42))); return p
def tunica(t, r):
    p = Peca(); T, la, tom, o = _tema(t, r); c = ('abismo' if t == 4 else 'negro') if t >= 4 else la
    if r >= 2: centro(p, la, [(24, 8), (14, 9), (8, 22), (5.4, 44), (11, 46.4), (24, 45)], bisel=2.4, tom=tom - .24); risca(p, o, suave([(6, 43.4), (10.8, 45.6), (15, 45)]), 1.1)
    # mangas de sino
    par(p, la, suave([(17, 9), (11.4, 12), (7.4, 21), (3, 31), (6.6, 35), (12, 34), (14.6, 25), (17.6, 17)], 6, True), bisel=2.8, tom=tom - .04); par(p, 'negro', suave([(3.8, 32), (7.4, 33), (11.4, 33.2), (7.4, 35.4)], 5, True), bisel=.8, tom=-.16, sombra=0)
    if r or t > 2: risca(p, o, suave([(3.2, 31), (7.2, 33.2), (12, 33)]), 1.5)
    barra = [(24, 47), (18.6, 46.4), (11.4, 45)] if t != 5 else [(24, 44), (21.4, 47.4), (19, 43.6), (16, 47), (14, 43), (10.6, 45.6)]
    centro(p, la, [(24, 8.4), (18, 8.6), (14.6, 13), (14.8, 22), (15.6, 29)] + barra[::-1], bisel=3.6, tom=tom, ruido=.02)
    for a, b in ((20.6, 18.8), (17.4, 14.6)): [p.sulco(f([(a, 33), (b, 44.4)]), .7, .26) for f in LADOS]
    if t in (3, 4): centro(p, ('pano_s' if r == 0 else la) if t == 3 else 'abismo', [(24, 31), (22.4, 31), (19.4, 46.4), (24, 47)], bisel=1, tom=.16 if r and t == 3 else 0)
    if (r or t == 3) and t != 5: arco(p, o, suave([(11.8, 44.2), (18.6, 45.6), (24, 46.2)]), 1.6)
    if t == 3: risca(p, o, [(21, 12), (21, 30)], 1.7)
    if t >= 2:      # pelerine nos ombros
        f = (17, 19, 18, 23, 21.6)[t - 1]; bico = [(24, f + 2), (17, f + .6), (9.4, f - 4)] if t != 5 else [(24, f + 2.6), (21, f - 1.6), (17.4, f + 1.4), (14, f - 3), (9.6, f - 2)]
        centro(p, c, [(24, 8), (17.6, 7.6), (11.6, 11), (9, 16)] + bico[::-1], bisel=3, tom=(tom - .1 if t < 4 else -.02 + .03 * r)); (r or t > 2) and arco(p, o, suave(bico[::-1], 4) if t != 5 else bico[::-1], 1.4)
    if t == 5: [gema(p, 'osso', x, y, 1.2, None) for x, y in ((18.6, 24), (21, 26.6), (24, 27.8), (27, 26.6), (29.4, 24))]
    centro(p, c if t >= 4 else la, [(24, 10.4), (18.6, 9.4), (17.4, 4.8), (20.6, 6), (24, 6.8)], bisel=1.4, tom=tom); r and arco(p, o, [(17.6, 5), (20.6, 6.2), (24, 7)], 1)
    centro(p, 'corda' if t == 1 and r == 0 else ('couro', 'couro', 'couro2', o)[r], [(24, 29.4), (15.2, 28.4), (14.8, 32), (24, 33.4)], bisel=1.2)
    if t == 1: p.linha('corda' if r == 0 else o, suave([(25, 32), (27.4, 37), (26.6, 42)]), 1.5)
    if r == 0: p.forma(('latao', 'latao', 'latao', 'bronze', 'osso')[t - 1], disco(24, 31.4, 2.3), bisel=1.2)
    else: p.forma(o, disco(24, 31.4, 2.6 + .3 * (r == 3)), bisel=1.3); gema(p, T.gema, 24, 31.4, 1.3, None)
    if r >= 2: e = r - 2; p.forma(o, [(24, 11), (20 - e, 17), (24, 24 + e), (28 + e, 17)], bisel=1.3); gema(p, T.gema, 24, 17, 2.1 + .5 * e, None, 3 + .5 * e)
    elif r == 1: p.forma(o, disco(24, 13.4, 2.4), bisel=1.2); gema(p, T.gema, 24, 13.4, 1.2, None)
    if r == 3:
        for pts in ([(8, 13), (4.4, 2.6), (11.4, 10)], [(6, 17.4), (.8, 9.4), (8.4, 13)]): par(p, T.gema, pts, bisel=1.3, tom=.1)
    fulgor(p, T, [(24, 17, 9 + 3 * (r - 2))]); brilhos(p, r, ((3, 24), (45, 22), (18, 2), (31, 3))); return p
MAGIA = {'helmet-pano': chapeu, 'chest-pano': tunica}
