import sys; from forja import *
A = 1 / math.sqrt(2)
def W(u, v, o=(5.6, 42.4)):
    u *= 1.3
    return (o[0] + (v + u) * A, o[1] - (v - u) * A)   # v: do pomo à ponta; u: para a direita da lâmina
def w(pts): return [W(*p) for p in pts]
def lamina(p, mat, perfil, tom=0, fio=.55, **k):
    """perfil: [(v, meia largura)]; duas faces, a de cima mais clara, e o fio."""
    e = [(-l, v) for v, l in perfil]; d = [(l, v) for v, l in perfil]
    p.forma(mat, w(e + d[::-1]), bisel=.8, perfil='chanfro', tom=.02 + tom, **k)
    p.forma(mat, w([(-l + fio, v) for v, l in perfil] + [(0, perfil[-1][0] - .8), (0, perfil[0][0])]), bisel=.3, perfil='chanfro', alto=.3, tom=.26 + tom, sombra=0, **k)
    p.forma(mat, w([(l - fio, v) for v, l in perfil] + [(0, perfil[-1][0] - .8), (0, perfil[0][0])]), bisel=.3, perfil='chanfro', alto=.3, tom=-.16 + tom, sombra=0, **k)
def cabo(p, mat, v0, v1, l=1.5, volta=None, n=5):
    p.forma(mat, w([(-l, v0), (-l * 1.12, (v0 + v1) / 2), (-l, v1), (l, v1), (l * 1.12, (v0 + v1) / 2), (l, v0)]), bisel=l)
    for i in range(n):
        v = v0 + (v1 - v0) * (i + .6) / n
        if volta: p.linha(volta, w([(-l, v - .5), (l, v + .5)]), .7, sombra=.5)
        else: p.sulco(w([(-l, v - .5), (l, v + .5)]), .5, .22)

def espada_comum():
    p = Peca(); lamina(p, 'ferro', [(15, 2.3), (44, 2.1), (49, 1.3), (52, .1)], tom=-.04, ruido=.05)
    p.sulco(w([(-2, 30), (-.6, 29)]), .7, .5); p.sulco(w([(2, 39), (.9, 38)]), .7, .5)
    cabo(p, 'couro', 4, 13.5); p.forma('ferro', w([(-6, 13), (-6, 15.4), (6, 15.4), (6, 13)]), bisel=1, tom=-.05); p.forma('ferro', disco(*W(0, 2.6), 2.1), bisel=1.8, tom=-.05); return p
def espada_incomum():
    p = Peca(); lamina(p, 'aco', [(15, 2.9), (42, 2.5), (48.5, 1.6), (53, .1)]); p.linha('aco', w([(0, 17), (0, 38)]), .9, tom=-.34, sombra=0)
    cabo(p, 'couro', 4.4, 13, volta='latao', n=4)
    for s in (-1, 1): p.linha('latao', w(suave([(0, 14.2), (s * 4, 14), (s * 7, 15.8)])), 2.2, fim=1.7); p.forma('latao', disco(*W(s * 7.2, 16), 1.5), bisel=1.3)
    p.forma('latao', disco(*W(0, 14.3), 2.1), bisel=1.5); p.forma('latao', disco(*W(0, 2.8), 2.7), bisel=2); gema(p, 'gema_v', *W(0, 2.8), 1.3, None)
    p.linha('pano_v', w(suave([(-1.6, 4.6), (-5, 4), (-7, 6.4)])), 1.5, fim=.7); return p
def espada_rara():
    p = Peca(); lamina(p, 'prata', [(15, 2.6), (18, 3.3), (40, 2.9), (47.5, 2.1), (54, .1)]); p.linha('pano_a', w([(0, 18), (0, 42)]), 1.5, tom=-.1, sombra=0)
    for v in (21, 25.5, 30, 34.5, 39): p.linha('gema_a', w([(-.5, v - .7), (.5, v + .7)]), .8, tom=.45, sombra=0)
    cabo(p, 'pano_a', 4.8, 12.6, volta='prata', n=4)
    for s in (-1, 1):
        p.linha('ouro', w(suave([(0, 14), (s * 4, 13), (s * 7.4, 15), (s * 8.2, 19)])), 2.7, fim=1); p.linha('ouro', w(suave([(s * 3, 14), (s * 4.8, 16.6), (s * 3.6, 18.6)])), 1.1, fim=.6)
    p.forma('ouro', w([(-3, 12.4), (-2.6, 16.4), (0, 18.6), (2.6, 16.4), (3, 12.4), (0, 11)]), bisel=1.1); gema(p, 'gema_a', *W(0, 14.5), 1.7, None)
    p.forma('ouro', w([(-2.4, 2.8), (0, 5), (2.4, 2.8), (0, -.2)]), bisel=1.1); gema(p, 'gema_a', *W(0, 2.5), .9, None)
    p.brilho(*W(0, 31), 11, (70, 150, 255), .5); p.brilho(*W(0, 14.5), 6, (90, 180, 255), .7); return p
def espada_epica():
    p = Peca(); lamina(p, 'negro', [(15, 2.5), (19, 3.7), (22, 2.6), (30, 2.9), (41, 3.7), (48, 2.3), (54.5, .1)], tom=.12)
    for s in (-1, 1): p.forma('ouro', w([(s * 2.4, 18), (s * 6.6, 22.6), (s * 2.3, 22)]), bisel=.8)
    p.linha('gema_r', w([(0, 18), (0, 47)]), 1.5, fim=.5, tom=.3, sombra=0)
    for v, s in ((25, 1), (29, -1), (33, 1), (37, -1), (41, 1)): p.linha('gema_r', w([(0, v), (s * 1.9, v + 2)]), .7, tom=.2, sombra=0)
    cabo(p, 'pano_r', 5, 12.4, volta='ouro', n=4)
    for s in (-1, 1):
        for k, (a, b, c) in enumerate((((3.4, 14.6), (7.6, 15.2), (10, 20)), ((3.2, 13.4), (7.4, 12.4), (9.8, 15)), ((2.6, 12.2), (5.6, 10), (7.8, 10.6)))): p.linha('ouro', w(suave([(s * .5, 14 - k), *[(s * x, v) for x, v in (a, b, c)]])), 2.1, fim=.6)
    p.forma('ouro', w([(-3.1, 12), (-3.1, 16), (0, 19.4), (3.1, 16), (3.1, 12), (0, 10)]), bisel=1.1); gema(p, 'gema_r', *W(0, 14.4), 2.1, None)
    p.forma('ouro', w([(-2.9, 3.4), (-1.2, 5.4), (1.2, 5.4), (2.9, 3.4), (1.2, 2.2), (0, -1.4), (-1.2, 2.2)]), bisel=.9); gema(p, 'gema_r', *W(0, 3.5), 1, None)
    p.brilho(*W(0, 34), 15, (170, 70, 255), .7); p.brilho(*W(0, 14.4), 8, (200, 110, 255), .8)
    for u, v in ((6, 31), (-6, 40), (5.5, 46), (-7, 27)): x, y = W(u, v); p.ponto(x, y, (228, 170, 255))
    return p
def espada_lendaria():
    """Brasa Faminta: aço queimado, rachado, com o fogo saindo pelo fio."""
    p = Peca()
    chama = lambda k: w(suave([(-2.4 * k, 17), (-5.4 * k, 20), (-4.6 * k, 24), (-7 * k, 29), (-5 * k, 31), (-6.9 * k, 38), (-4.4 * k, 40.5), (-5.2 * k, 47), (-2 * k, 50), (.4, 56.5), (2.6 * k, 50), (5.2 * k, 44), (4 * k, 41), (6.8 * k, 35), (4.6 * k, 32), (6.2 * k, 26), (4 * k, 23), (2.4 * k, 17)], 5, True))
    p.forma('brasa', chama(1), bisel=2, tom=-.1, sombra=0); p.forma('brasa', chama(.86), bisel=2, tom=.2, sombra=0)
    e = [(-2.6, 15), (-3.9, 20), (-2.9, 22), (-4.2, 27), (-3.1, 29.4), (-4.3, 35), (-3, 38), (-3.4, 43), (-1.6, 47), (0, 54)]; d = [(2.6, 15), (3.5, 19), (2.7, 24), (4, 29), (2.9, 32), (3.9, 38), (2.6, 41), (2.4, 46)]
    p.forma('negro', w(e + d[::-1]), bisel=1.5, perfil='chanfro', tom=-.04, ruido=.05, sombra=0); p.forma('negro', w([(-.4, 16), *[(x + 1, v) for x, v in e[:-1]], (-.2, 51)]), bisel=.4, perfil='chanfro', tom=.06, sombra=0)
    p.linha('brasa', w([(0, 17), (.7, 22), (-.7, 27), (.6, 32), (-.5, 37), (.5, 42), (0, 49)]), 1.6, fim=.6, tom=.45, sombra=0)
    for a, b in (((.5, 22), (2.4, 24.6)), ((-.6, 27), (-2.8, 30)), ((.6, 32), (2.6, 35)), ((-.5, 37), (-2.5, 40))): p.linha('brasa', w([a, b]), .8, tom=.2, sombra=0)
    cabo(p, 'couro2', 5, 12, volta='brasa', n=3)
    for s in (-1, 1):
        p.linha('negro', w(suave([(0, 13.6), (s * 5, 12.4), (s * 9, 15.6), (s * 8.4, 21)])), 3.3, fim=.6, tom=.1); p.linha('negro', w(suave([(s * 3, 12.6), (s * 6, 9.6), (s * 8.6, 10)])), 1.8, fim=.5, tom=.08)
    p.forma('ouro', w([(-3.4, 12), (-3, 16.4), (0, 18.6), (3, 16.4), (3.4, 12), (0, 9.8)]), bisel=1, tom=-.05); gema(p, 'brasa', *W(0, 14.2), 2.2, None); p.forma('negro', w([(-.5, 12.6), (-.5, 15.8), (.5, 15.8), (.5, 12.6)]), bisel=.2, sombra=0)
    p.linha('negro', w([(0, 4.8), (0, 0)]), 3, fim=.8, tom=.1); gema(p, 'brasa', *W(0, 3.6), 1.3, 'ouro')
    p.brilho(*W(0, 34), 20, (255, 110, 20), .75); p.brilho(*W(0, 14.2), 8, (255, 160, 40), .8)
    for u, v, c in ((9, 36, 1), (-9.6, 29, 0), (-8, 46, 1), (7.4, 47, 0), (3.6, 53, 1), (10.4, 27, 0)): x, y = W(u, v); p.ponto(x, y, (255, 214, 96) if c else (244, 120, 36))
    return p

def par(p, mat, pts, **k): p.forma(mat, [pts, espelha(pts)], **k)
def tronco(p, mat, pts, **k): p.forma(mat, pts + espelha(pts)[::-1], **k)
CORPO = [(24, 9), (19, 9.4), (15.4, 12), (13.2, 17), (13.6, 23), (15, 28.5), (16.4, 32), (24, 33.4)]
def peito_comum():
    p = Peca(); tronco(p, 'couro', [(24, 8), (18, 7.6), (13, 11), (11.5, 18), (13.4, 30), (12.4, 42), (24, 43)], bisel=3, tom=-.1)
    for y in (36, 39.5): p.sulco([(13, y), (24, y + 1), (35, y)], .5, .2)
    tronco(p, 'ferro', CORPO, bisel=5, alto=.8, ruido=.045, tom=-.04); p.sulco([(24, 12), (24, 32)], .5, .2); p.sulco([(17, 19), (20, 21)], .6, .4); p.sulco([(29, 26), (31, 24.6)], .6, .4)
    par(p, 'couro', [(17.4, 6.6), (20.4, 6.6), (19, 13.6), (16.2, 13.2)], bisel=.9, tom=.05); par(p, 'ferro', disco(17.6, 13.4, 1), bisel=.8)
    tronco(p, 'couro', [(24, 32.4), (15.8, 31), (15.4, 34.4), (24, 36)], bisel=1.1); p.forma('ferro', [(21.8, 32), (26.2, 32), (26.2, 36.4), (21.8, 36.4)], bisel=.8, furos=[[(23.2, 33.4), (24.8, 33.4), (24.8, 35), (23.2, 35)]]); return p
def ombreira(p, mat, orla, n=3, abre=0., cor=.9, tom=0.):
    for i in range(n)[::-1]:
        y = 11.4 + i * 4; x = 9.8 - abre - i * .5; a = suave([(19.4 - i * 1.6, y - 2.6), (13.6, y - 4.4 + i * .8), (x, y), (x - .8, y + 4.6), (13.4 - i * .3, y + 4.8), (17.2 - i, y + 2)], 6, True)
        par(p, mat, a, bisel=2.8, tom=tom); b = suave([(x - .5, y + 4.1), (12, y + 4.9), (16.6 - i, y + 2.4)], 6)
        for q in (b, espelha(b)): p.linha(orla, q, cor, sombra=.3)
def peito_incomum():
    p = Peca(); tronco(p, 'pano_v', [(24, 9), (17, 9), (13, 16), (14, 30), (11, 43.6), (18, 42.4), (24, 44.4)], bisel=2.4, tom=-.04)
    for x in (15.6, 19.6): p.sulco([(x + 1, 34), (x - 1, 43)], .6, .2); p.sulco(espelha([(x + 1, 34), (x - 1, 43)]), .6, .2)
    tronco(p, 'aco', CORPO, bisel=5.4, alto=.85); p.sulco([(24, 11), (24, 31)], .5, .25)
    for q in (suave([(16, 24.5), (20, 23.6), (24, 25.4)]), suave([(16.4, 28.4), (20, 27.8), (24, 29.6)])): p.sulco(q + espelha(q)[::-1], .6, .25)
    c = suave([(17.6, 9.6), (19.6, 12.4), (24, 13.6)]); p.linha('latao', c + espelha(c)[::-1], 1.5)
    ombreira(p, 'aco', 'latao', 2); tronco(p, 'couro', [(24, 32), (15.8, 30.6), (15.2, 34.6), (24, 36.2)], bisel=1.2); p.forma('latao', disco(24, 34.1, 2.6), bisel=1.4); gema(p, 'gema_v', 24, 34.1, 1.2, None); return p
def saiote(p, mat, orla, n=3, tom=0.):
    for i in range(n)[::-1]:
        x0 = 24 - 3.2 - i * 3.3; a = [(x0 + 3.5, 33.4 - i * .4), (x0 - .6, 33 - i * .6), (x0 - 1.7 - i * .3, 41.4 - i * .8), (x0 + .8, 43.6 - i), (x0 + 3, 41.8 - i * .6)]
        par(p, mat, a, bisel=1.3, tom=tom)
        for q in ([(x0 - 1.4 - i * .3, 41.2 - i * .8), (x0 + .8, 43.1 - i), (x0 + 2.7, 41.4 - i * .6)],): p.linha(orla, q, .8, sombra=.2); p.linha(orla, espelha(q), .8, sombra=.2)
def peito_raro():
    p = Peca(); tronco(p, 'pano_a', [(24, 10), (16, 10), (13, 18), (14, 30), (12, 45), (20, 43), (24, 46)], bisel=2.4, tom=-.05); saiote(p, 'prata', 'ouro', 3)
    tronco(p, 'prata', CORPO, bisel=5.6, alto=.9)
    for q in (suave([(15.4, 21.5), (19.5, 22.6), (22, 26), (24, 31)]), suave([(15.6, 26), (18.6, 27), (20.6, 30.6)])): p.linha('ouro', q, .9, sombra=.5); p.linha('ouro', espelha(q), .9, sombra=.5)
    c = suave([(16.4, 10.4), (19.4, 13.4), (24, 15)]); p.linha('ouro', c + espelha(c)[::-1], 1.7); ombreira(p, 'prata', 'ouro', 3, .9)
    tronco(p, 'prata', [(24, 9.4), (18.4, 8.2), (17.6, 4.8), (20, 6), (24, 7)], bisel=1.4); g = [(17.8, 5), (20, 6.1), (24, 7.1)]; p.linha('ouro', g + espelha(g)[::-1], .9)
    p.forma('ouro', [(24, 13.6), (20.6, 18.4), (24, 24.4), (27.4, 18.4)], bisel=1.2); gema(p, 'gema_a', 24, 18.6, 1.9, None, 2.6)
    tronco(p, 'pano_a', [(24, 31.6), (15.8, 30.4), (15.4, 33.6), (24, 35.2)], bisel=1.1); p.forma('ouro', disco(24, 33.6, 2.3), bisel=1.3); gema(p, 'gema_a', 24, 33.6, 1, None)
    p.brilho(24, 18.6, 9, (80, 170, 255), .75); return p
def peito_epico():
    p = Peca(); tronco(p, 'pano_r', [(24, 10), (15, 10), (11, 20), (12, 32), (8.6, 46), (15, 43.6), (19, 46.4), (24, 44)], bisel=2.4, tom=-.06); saiote(p, 'negro', 'ouro', 3, .06)
    tronco(p, 'negro', CORPO, bisel=5.6, alto=.9, tom=.07)
    for q in (suave([(14.6, 18.6), (18, 21), (20.6, 21.4)]), suave([(14.8, 23), (18.4, 25.4), (21.4, 25)]), suave([(15.6, 27.6), (19, 29.6), (22.4, 28.4)])): p.linha('ouro', q, 1.2, fim=.6, sombra=.5); p.linha('ouro', espelha(q), 1.2, fim=.6, sombra=.5)
    for i, (a, b, c) in enumerate((((9, 18), (4.6, 17), (1.6, 11)), ((10, 14), (5.6, 11.4), (4.4, 4.4)), ((13, 11.4), (10, 8), (10.6, 2.4)))):
        for f in (lambda q: q, espelha): p.linha('ouro', f(suave([a, b, c])), 3, fim=.4)
    ombreira(p, 'negro', 'ouro', 3, 1.6, 1.1, .07)
    tronco(p, 'negro', [(24, 10), (18, 9), (15.6, 3), (20, 5.8), (24, 7.4)], bisel=1.5, tom=.08); g = [(15.9, 3.3), (20, 6), (24, 7.5)]; p.linha('ouro', g + espelha(g)[::-1], 1)
    p.forma('ouro', [(24, 11), (21.6, 15), (18.4, 17.6), (21.2, 21.4), (24, 28.6), (26.8, 21.4), (29.6, 17.6), (26.4, 15)], bisel=1.2); gema(p, 'gema_r', 24, 18.4, 2.6, None, 3.4)
    for x in (13.2, 34.8): gema(p, 'gema_r', x, 11.6, 1.2, 'ouro')
    tronco(p, 'ouro', [(24, 31.8), (16, 30.4), (15.4, 33.4), (24, 35.4)], bisel=1.1); p.forma('ouro', [(24, 30.4), (20.8, 33.8), (24, 38.6), (27.2, 33.8)], bisel=1.2); gema(p, 'gema_r', 24, 34, 1.3, None)
    p.brilho(24, 18.4, 12, (180, 80, 255), .8); p.brilho(13.2, 11.6, 5, (190, 100, 255), .5); p.brilho(34.8, 11.6, 5, (190, 100, 255), .5); return p
def peito_lendario():
    """Casca do Rei Morto: as costelas do rei sobre a placa, e a alma dele ainda acesa dentro."""
    p = Peca(); tronco(p, 'pano_s', [(24, 10), (14, 9), (8.6, 20), (10, 30), (5.4, 46.4), (11, 42.6), (14.6, 47), (19, 42.6), (24, 46.6)], bisel=2.2, tom=-.1)
    tronco(p, 'negro', [(24, 9), (17, 9.4), (13, 14), (12, 22), (14.4, 31), (16, 36), (24, 39)], bisel=5, tom=.0)
    p.forma('alma', disco(24, 21.4, 5.2, ry=8), bisel=5, tom=.05, sombra=0); p.forma('alma', disco(24, 20, 2.6, ry=4.2), bisel=2.4, tom=.55, sombra=0)
    for i, y in enumerate((14.4, 18.4, 22.4, 26.4, 30)):
        q = suave([(23.2, y + .6), (19.4, y - 1.6), (14.4 + i * .35, y), (13.4 + i * .7, y + 3.4), (17.4 + i * .3, y + 4.2 - i * .1)]); p.linha('osso', q, 2.5, fim=1, tom=.04); p.linha('osso', espelha(q), 2.5, fim=1, tom=.04)
    for i, y in enumerate((13.4, 17, 20.6, 24.2, 27.8, 31.4)): p.forma('osso', [(22.5, y - 1.5), (25.5, y - 1.5), (25 , y + 1.6), (23, y + 1.6)], bisel=.9, tom=.06)
    for a, b, c, l in (((11, 17), (4.8, 17.6), (2, 12.4), 2.8), ((11, 13), (5, 11), (4.8, 4.2), 3), ((14, 11), (10.4, 7.4), (11.6, 1.6), 2.6)):
        for f in (lambda q: q, espelha): p.linha('osso', f(suave([a, b, c])), l, fim=.4)
    for i in range(3)[::-1]: par(p, 'negro', suave([(18.6 - i * 1.4, 9 + i * 4), (12.6, 7.4 + i * 4.4), (8 - i * .3, 12 + i * 4), (7.4, 16.4 + i * 4), (13, 16.2 + i * 4), (16.6 - i, 13 + i * 4)], 6, True), bisel=2.8, tom=.1)
    # crânio em cada ombro
    for f in (lambda q: q, espelha):
        p.forma('osso', f(suave([(12.6, 8.2), (9, 10), (8.8, 13.6), (10.6, 15), (10.9, 17.2), (14.3, 17.2), (14.6, 15), (16.4, 13.6), (16.2, 10)], 6, True)), bisel=2.4, tom=.08)
        for x in (10.8, 14.4): p.forma('alma', f(disco(x, 13.2, 1)), bisel=.3, tom=.3, sombra=0)
    # coroa na gola
    tronco(p, 'ouro', [(24, 10.4), (17.6, 9.4), (16, 3.6), (18.9, 6), (20.4, 1.8), (22, 6), (24, .8)], bisel=1.2, tom=-.04); gema(p, 'pano_s', 24, 7.4, 1.3, None)
    tronco(p, 'ouro', [(24, 34.4), (16.4, 32.8), (16.2, 35.6), (24, 37.8)], bisel=1); gema(p, 'alma', 24, 36.2, 1.6, 'ouro')
    p.brilho(24, 21.4, 15, (60, 240, 170), .8); p.brilho(12.6, 13.2, 4, (80, 240, 180), .5); p.brilho(35.4, 13.2, 4, (80, 240, 180), .5); return p
TODOS = [[f() for f in l] for l in ((espada_comum, espada_incomum, espada_rara, espada_epica, espada_lendaria), (peito_comum, peito_incomum, peito_raro, peito_epico, peito_lendario))]
if __name__ == '__main__':
    ims = [[p.imagem() for p in l] for l in TODOS]; W0 = Image.new('RGBA', (5 * 300, 2 * 300), (34, 27, 30, 255))
    for j, l in enumerate(ims):
        for i, im in enumerate(l): W0.alpha_composite(im.resize((288, 288), 0), (i * 300 + 6, j * 300 + 6)); im.save(f'a{j}{i}.png')
    W0.convert('RGB').save('a.png')
