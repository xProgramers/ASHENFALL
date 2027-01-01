"""Os 19 lendários: cada um com desenho só seu, tirado do nome e da história."""
from forja import *
from armas import lamina, punho, faiscas
from armaduras import centro, par, risca, arco, rebites, LADOS, CORPO, ombreira, _dedos, malha, q
FOGO, ALMA, AGUA, LUA = (255, 120, 30), (60, 240, 170), (100, 200, 255), (190, 210, 255)
AMARELO = (255, 214, 96)
def caveira(p, x, y, k=1., olho='alma', mat='osso', f=lambda z: z):
    c = lambda pts: f([(x + a * k, y + b * k) for a, b in pts])
    p.forma(mat, c(suave([(0, -5), (-4, -3.8), (-4.8, 0), (-3, 2), (-2.6, 4.6), (2.6, 4.6), (3, 2), (4.8, 0), (4, -3.8)], 5, True)), bisel=2.6 * k, tom=.05)
    for s in (-1, 1): p.forma(olho, c(disco(s * 2.1, -.2, 1.25)), bisel=.4, tom=.25 if olho != 'negro' else -.1, sombra=0)
    p.forma('negro', c([(0, 1), (-.7, 2.4), (.7, 2.4)]), bisel=.2, sombra=0)

def brasa_faminta():
    p, E = Peca(), DIAG
    ch = lambda k: E(suave([(-2.4 * k, 17), (-5.4 * k, 20), (-4.6 * k, 24), (-7 * k, 29), (-5 * k, 31), (-6.9 * k, 38), (-4.4 * k, 40.5), (-5.2 * k, 47), (-2 * k, 50), (.4, 56.5), (2.6 * k, 50), (5.2 * k, 44), (4 * k, 41), (6.8 * k, 35), (4.6 * k, 32), (6.2 * k, 26), (4 * k, 23), (2.4 * k, 17)], 5, True))
    p.forma('brasa', ch(1.3), bisel=2, tom=-.1, sombra=0); p.forma('brasa', ch(1.12), bisel=2, tom=.2, sombra=0)
    e = [(-3.2, 15), (-4.8, 20), (-3.6, 22), (-5.2, 27), (-3.9, 29.4), (-5.4, 35), (-3.8, 38), (-4.2, 43), (-2, 47), (0, 54)]; d = [(3.2, 15), (4.4, 19), (3.4, 24), (5, 29), (3.6, 32), (4.8, 38), (3.2, 41), (3, 46)]
    p.forma('negro', E(e + d[::-1]), bisel=1.8, perfil='chanfro', tom=-.04, ruido=.05, sombra=0)
    p.linha('brasa', E([(0, 17), (.9, 22), (-.9, 27), (.8, 32), (-.6, 37), (.6, 42), (0, 49)]), 1.7, fim=.6, tom=.45, sombra=0)
    for a, b in (((.6, 22), (3, 24.6)), ((-.8, 27), (-3.6, 30)), ((.8, 32), (3.4, 35)), ((-.6, 37), (-3.2, 40))): p.linha('brasa', E([a, b]), .9, tom=.2, sombra=0)
    punho(p, 'couro2', E, 5, 12, 2, 'brasa', 3)
    for s in (-1, 1): p.linha('negro', E(suave([(0, 13.6), (s * 6, 12.4), (s * 11, 15.6), (s * 10.4, 22)])), 3.6, fim=.6, tom=.1); p.linha('negro', E(suave([(s * 4, 12.6), (s * 7.4, 9.6), (s * 10.6, 10)])), 2, fim=.5, tom=.08)
    p.forma('ouro', E([(-4.4, 12), (-3.9, 16.4), (0, 18.6), (3.9, 16.4), (4.4, 12), (0, 9.8)]), bisel=1, tom=-.05); gema(p, 'brasa', *E((0, 14.2)), 2.3, None); p.forma('negro', E([(-.6, 12.6), (-.6, 15.8), (.6, 15.8), (.6, 12.6)]), bisel=.2, sombra=0)
    p.linha('negro', E([(0, 4.8), (0, 0)]), 3, fim=.8, tom=.1); gema(p, 'brasa', *E((0, 3.6)), 1.3, 'ouro'); p.brilho(*E((0, 34)), 20, FOGO, .75); p.brilho(*E((0, 14.2)), 8, FOGO, .8); faiscas(p, E, ((-10, 46), (9.6, 47), (4.7, 53), (11, 36)), AMARELO); return p
def ultimo_suspiro():
    """Adagas de osso polido; o último fôlego escapa em fumaça verde."""
    p = Peca()
    for c in (((16, 12), (21, 8), (18, 4), (23, 1)), ((32, 12), (28, 7), (32, 4), (29, 1)), ((24, 15), (26, 10), (23, 6))): p.linha('alma', suave(c), 2.6, fim=.6, tom=.05, sombra=0)
    for E in (Eixo(39, 42.4, -40, u=-1.3, v=1.38), Eixo(9, 42.4, 40, u=1.3, v=1.38)):
        lamina(p, 'osso', E, [(11, 1.9), (15, 2.9), (23, 2.2), (33, .1)], .06, esq=[(11, 1.9), (14, 1.6), (15.4, 2.9), (17, 1.6), (18.4, 2.6), (20, 1.4), (21.4, 2.2), (23, 1.2), (33, .1)]); p.linha('alma', E([(0, 12), (.2, 27)]), 1.3, fim=.5, tom=.35, sombra=0)
        punho(p, 'veu', E, 2, 9, 1.7, 'osso', 3); p.linha('osso', E(suave([(-5, 14), (-4, 10.4), (0, 9.6), (4, 10.4), (5, 14)])), 2.2, fim=1.6); caveira(p, *E((0, 10)), .62); p.linha('osso', E([(0, 2), (0, -1.6)]), 2.6, fim=.8)
    p.brilho(24, 16, 15, ALMA, .8); return p
def sino_de_cinzas():
    """A cabeça do martelo é um sino rachado, com brasa no lugar do badalo."""
    p, E = Peca(), DIAG; p.forma('teixo', E([(-1.4, 0), (-1.4, 38), (1.4, 38), (1.4, 0)]), bisel=1.8, tom=.08); punho(p, 'pano_s', E, 3, 12, 1.9, 'ouro', 4); [p.linha('ouro', E([(-1.9, v), (1.9, v)]), 1.8) for v in (18, 24)]; p.forma('ouro', E([(-1.9, 2), (0, 4), (1.9, 2), (0, -2)]), bisel=1)
    F = Eixo(17.4, 27, 45); s = [(-2, 26), (-5, 25), (-6.6, 20), (-7.6, 13), (-11, 7), (-12, 4)]; b = lambda z: [(y - 2, 0) for y in z]
    sino = [(-3, 24), (-7, 22.4), (-8.6, 17), (-9.6, 10), (-13, 5), (-13, 2.6)]; p.forma('brasa', E([(u * .72, v + 27) for u, v in disco(0, 3, 12.6, 24, ry=3.4)]), bisel=2, tom=.1)
    p.forma('bronze', E([(u * .77, v + 26) for u, v in sino + [(-u, v) for u, v in sino[::-1]]]), bisel=6, alto=.8, tom=.06, ruido=.03)
    for v, l in ((29.6, 12.4), (34.6, 9.8), (47, 7.6)): p.linha('ouro', E([(-l * .77, v), (l * .77, v)]), 1.7, sombra=.5)
    p.linha('brasa', E([(2, 29), (.6, 33), (3, 36), (1, 40), (2.6, 44)]), 1.8, fim=.7, tom=.35, sombra=0); p.linha('brasa', E([(3, 36), (5.4, 38)]), 1, tom=.2, sombra=0)
    for u in (-5, -2): p.linha('ouro', E([(u, 37), (u + .4, 43)]), 1, sombra=.5)
    p.forma('ouro', E(disco(0, 51, 2.8)), bisel=1.1, furos=[E(disco(0, 51, 1.2))])
    p.brilho(*E((1, 36)), 14, FOGO, .75); faiscas(p, E, ((-8, 26), (9, 25), (6, 22), (-6, 21)), AMARELO); faiscas(p, E, ((-9, 22), (3, 24)), (150, 140, 140)); return p
def ultimo_da_fileira():
    """Lança do soldado que ficou: estandarte rasgado e as plaquetas dos que caíram."""
    p, E = Peca(), Eixo(4.4, 43.6); p.forma('madeira', E([(-1.5, 0), (-1.5, 40), (1.5, 40), (1.5, 0)]), bisel=1.5, tom=-.04)
    p.forma('pano_s', E([(-1, 34), (-8, 32.6), (-15, 33.6), (-13, 29.4), (-16, 26), (-12, 24.4), (-14, 20), (-7, 20.6), (-1, 19)]), bisel=2.4, tom=.02); p.linha('ouro', E([(-1.4, 31.4), (-13, 31)]), 1); p.forma('ouro', E(disco(-7, 26, 2.3)), bisel=1.2); p.sulco(E([(-4, 20), (-4.6, 31)]), .5, .25)
    for i, v in enumerate((29, 25, 21)): p.linha('papel', E([(1, v + 2), (4.4, v)]), .6, sombra=0); p.forma(('aco', 'latao', 'aco')[i], E([(3.6, v + 1.4), (6.6, v + .6), (6, v - 3.4), (3, v - 2.6)]), bisel=.9, tom=.06)
    punho(p, 'pano_s', E, 9, 16, 1.9, 'ouro', 4); p.forma('ouro', E([(-2, 3), (2, 3), (0, -3)]), bisel=1.1)
    lamina(p, 'prata', E, [(38, 1.7), (43, 4.8), (48, 3.4), (57, .1)], .04); p.linha('ouro', E([(0, 40), (0, 51)]), 1.3, fim=.6); [p.linha('ouro', E(suave([(s, 37), (s * 6, 36.4), (s * 8, 40), (s * 7, 44.6)])), 2.3, fim=.6) for s in (-1, 1)]
    p.forma('ouro', E([(-2.6, 34), (-2.2, 39), (2.2, 39), (2.6, 34)]), bisel=1.3); gema(p, 'rubi', *E((0, 37)), 1.5, None); p.brilho(*E((0, 47)), 11, (255, 226, 150), .6); faiscas(p, E, ((5, 54), (-5, 52), (8, 49)), (255, 240, 190)); return p
def ultimo_horizonte():
    """Arco do poente: o sol se pondo no punho e o céu virando noite até as pontas."""
    p, E = Peca(), Eixo(9.6, 45.6, 45); L = 51; cu = lambda k: (-17.4 * (1 - abs(2 * k - 1) ** 2), k * L); ks = np.linspace(0, 1, 41)
    for k in np.linspace(.12, .88, 11): u, v = cu(k); a = (v - L / 2) / L * 2; p.linha('ambar', E([(u - 1, v), (u - 6.6 + 2.6 * abs(a), v + a * 6)]), 2, fim=.5, tom=.1, sombra=0)
    p.linha('ambar', E([cu(0), cu(1)]), .8, tom=.4, sombra=0); p.linha('ambar', E([(-22, L / 2), (2, L / 2)]), 1.2, tom=.35, sombra=0); p.forma('ambar', E([(-26, L / 2), (-20.6, L / 2 + 2.4), (-20.6, L / 2 - 2.4)]), bisel=.9, tom=.3)
    for s in (-1, 1): p.forma('pano_r', E([(0, L / 2), (2.6, L / 2 + s * 2.2), (6, L / 2 + s * 2.2), (3.8, L / 2)]), bisel=.7, tom=.1)
    for a, b, m in ((0, 9, 'pano_a'), (8, 15, 'pano_r'), (14, 27, 'rubi'), (26, 33, 'pano_r'), (32, 41, 'pano_a')): w = [1.6 + 3.2 * (1 - abs(2 * ks[i] - 1)) for i in (a, b - 1)]; p.linha(m, E([cu(k) for k in ks[a:b]]), w[0] if m != 'rubi' else 4.8, fim=w[1] if m != 'rubi' else 4.8, tom=.1, sombra=.3)
    for k in (.05, .12, .2, .8, .88, .95): p.forma('prata', E(disco(*cu(k), .5)), bisel=.3, tom=.5, sombra=0)
    for s in (0, 1): e = cu(s); p.linha('ouro', E(suave([e, (e[0] - 3, e[1] + (s - .5) * 2), (e[0] - 5, e[1] - (s - .5) * 3)])), 2, fim=.7)
    [p.linha('ouro', E([(cu(k)[0] - 3, k * L), (cu(k)[0] + 3, k * L)]), 1.6) for k in (.36, .64)]; gema(p, 'ambar', *E((-17.4, L / 2)), 2.9, 'ouro'); p.linha('ouro', E([(-17.6, L / 2 - 5), (-17.6, L / 2 + 5)]), .9, sombra=0); p.brilho(*E((-16, L / 2)), 17, (255, 150, 50), .7); return p
def portao_partido():
    """Besta feita do portão arrombado: grade de ferro, dobradiças e a corrente."""
    p = Peca(); arco(p, 'negro', suave([(3, 20), (6, 11), (14, 7.4), (24, 9)]), 5, tom=.12, ruido=.03)
    for f in LADOS: p.linha('ferro', f([(3.6, 20), (24, 27.4)]), 1.2, tom=.1); [p.linha('ferro', f([(x, y), (x - .6, y - 7 - k)]), 2, fim=1.4, tom=.12) or p.forma('ferro', f([(x - 2.2, y - 6.6 - k), (x - .7, y - 11 - k), (x + .9, y - 6.6 - k)]), bisel=.8, tom=.16) for k, (x, y) in enumerate(((7, 12.6), (12.4, 10), (18, 9.4)))]; p.linha('ouro', f(suave([(5, 15.4), (9, 11.4), (15, 9.6)])), 1.1, sombra=.4)
    centro(p, 'madeira', [(24, 9), (18.4, 9), (18.4, 30), (20.6, 34), (19, 45), (24, 46.6)], bisel=1.6, tom=-.06, ruido=.04); [p.sulco([(x, 10), (x, 31)], .8, .4) for x in (21.4, 26)]
    for y in (13.4, 25.6): centro(p, 'negro', [(24, y - 1.9), (16.4, y - 1.4), (16.4, y + 1.4), (24, y + 1.9)], bisel=1, tom=.14); rebites(p, 'ouro', [(18.6, y), (29.4, y)], 1)
    p.linha('brasa', [(25.4, 10), (23, 15), (26, 18.6), (22.6, 23), (25, 29)], 1.7, tom=.3, sombra=0); p.forma('ouro', disco(24, 19.6, 4.4), bisel=1.6, furos=[disco(24, 19.6, 2)]); p.forma('brasa', disco(24, 19.6, 2), bisel=1, tom=.3, sombra=0)
    for i, (x, y) in enumerate(((30, 30), (32, 33.4), (31.6, 37.2), (33.4, 40.6))): p.forma('ferro', disco(x, y, 2.3 if i % 2 else 1.7, ry=1.7 if i % 2 else 2.4), bisel=.8, furos=[disco(x, y, .9)], tom=.12)
    centro(p, 'negro', [(24, 42), (18.6, 41.6), (18.2, 46.4), (24, 47.6)], bisel=1.2, tom=.12); gema(p, 'brasa', 24, 44.4, 1.2, 'ouro'); p.brilho(24, 19.6, 13, FOGO, .7); [p.ponto(x, y, AMARELO) for x, y in ((15, 21), (33, 22), (14, 34), (20, 4))]; return p
def sede_do_santuario():
    """Cálice sagrado e seco no alto do cajado; a luz que sobra pinga dele."""
    p, E = Peca(), Eixo(4.4, 43.6); p.forma('osso', E([(-1.6, 0), (-1.6, 33), (1.6, 33), (1.6, 0)]), bisel=1.6, tom=.06); punho(p, 'pano_a', E, 12, 20, 2, 'ouro', 4); [p.linha('ouro', E([(-2.2, v), (2.2, v)]), 2) for v in (6, 26, 30)]; p.forma('ouro', E([(-2, 3), (2, 3), (0, -3)]), bisel=1)
    for s in (-1, 1): p.linha('ouro', E(suave([(s, 30), (s * 8, 31), (s * 12, 38), (s * 9.6, 45), (s * 11, 50)])), 2.8, fim=.7)
    p.forma('ouro', E([(-1.6, 30), (-1.2, 35), (-6.4, 38.4), (-8, 45), (-7.6, 48), (7.6, 48), (8, 45), (6.4, 38.4), (1.2, 35), (1.6, 30)]), bisel=3.4, tom=.02); p.forma('lagrima', E(disco(0, 48, 7.6, 24, ry=2.2)), bisel=1, tom=.25, sombra=0)
    gema(p, 'gema_a', *E((0, 42)), 2, 'ouro'); [p.linha('ouro', E([(s * 3.6, 39.6), (s * 5, 45)]), .9, tom=.2, sombra=.3) for s in (-1, 1)]; p.forma('lagrima', E([(0, 57), (-1.9, 52.4), (0, 50.6), (1.9, 52.4)]), bisel=1.4, tom=.25); p.brilho(*E((0, 46)), 15, AGUA, .8); faiscas(p, E, ((-4, 54), (5, 53), (-9, 54), (9, 35)), (200, 240, 255)); return p
def livro_sem_nome():
    """Capa preta, lisa, com um olho aberto onde devia estar o título."""
    p = Peca(); E = Eixo(22.6, 24, -9); p.forma('negro', E([(-15, -18), (-13, -20.4), (17.4, -20.4), (17.4, 15), (-13, 16)]), bisel=1.2); p.forma('papel', E([(-13, -18.6), (-13, 13), (16.4, 13), (16.4, -18.6)]), bisel=.8, tom=-.1); [p.linha('papel', E([(-12, v), (16, v)]), .5, tom=-.34, sombra=0) for v in (-17.6, -16.4)]
    p.forma('negro', E([(-15, -15.6), (-15, 19), (15, 19), (15, -15.6)]), bisel=1.8, tom=.06, ruido=.03); p.forma('negro', E([(-15, -15.6), (-15, 19), (-10.4, 19), (-10.4, -15.6)]), bisel=2.2, tom=.02); [p.linha('osso', E([(-15, v), (-10.4, v)]), 1.9) for v in (-10, 2, 13)]
    for w, b in ((1, 19), (-1, -15.6)): p.forma('osso', E([(15.6, b + w * .6), (15.6, b - w * 8), (12.4, b - w * 3.4), (7.6, b + w * .6)]), bisel=1.2)
    for a in np.linspace(0, 2 * math.pi, 14, endpoint=False): c = E((2, 2)); p.linha('rubi', [(c[0] + 8 * math.cos(a), c[1] + 6 * math.sin(a)), (c[0] + 11.4 * math.cos(a), c[1] + 10 * math.sin(a))], 1.2, fim=.5, sombra=.3)
    p.forma('pano_s', E(suave([(-8.6, 2), (-3, 7.6), (2, 8.8), (7, 7.6), (12.6, 2), (7, -3.6), (2, -4.8), (-3, -3.6)], 5, True)), bisel=2); p.forma('papel', E(suave([(-6.6, 2), (-2, 5.6), (2, 6.4), (6, 5.6), (10.6, 2), (6, -1.6), (2, -2.4), (-2, -1.6)], 5, True)), bisel=2, tom=.1)
    gema(p, 'brasa', *E((2, 2)), 3.6, None); p.forma('negro', E([(2, 5.4), (1, 2), (2, -1.4), (3, 2)]), bisel=.3, tom=-.1, sombra=0); p.linha('rubi', E(suave([(3, -4), (4.4, -8), (3.4, -12)])), 1.6, fim=.8); p.brilho(*E((2, 2)), 15, (255, 70, 50), .6); return p
def olhos_da_ruina():
    """Elmo da cidade caída, rachado, com fogo por trás da viseira."""
    p = Peca()
    for c in (((13, 18), (6, 15), (4.4, 6), (8.4, 1)), ((12, 25), (5, 25), (2.4, 18))): risca(p, 'negro', suave(c), 4, fim=.6, tom=.14)
    centro(p, 'brasa', suave([(24, 1), (20.6, 5), (19, 10)]) + [(24, 14)], bisel=2, tom=.1); centro(p, 'negro', [(24, 20), (14, 21), (14, 38), (24, 44)], bisel=3, tom=-.2)
    centro(p, 'pedra', suave([(24, 7), (16.6, 8.6), (11, 15), (10, 25), (11.4, 36), (16, 42)]) + [(19, 43), (20.6, 34), (24, 33)], bisel=7, alto=.85, tom=-.02, ruido=.04)
    par(p, 'negro', [(11.6, 21), (22.8, 25), (22.4, 29.4), (13, 27.6)], bisel=.8, tom=-.2, sombra=0)
    for f in LADOS: p.forma('brasa', f([(13.6, 23.2), (21.6, 26), (21.2, 28.2), (14.4, 26.6)]), bisel=.7, tom=.4, sombra=0); p.linha('brasa', f(suave([(13.6, 24), (10, 19.4), (10.4, 14)])), 2, fim=.5, tom=.2, sombra=0); p.linha('ouro', f([(11, 20), (22.6, 24)]), 1.5)
    centro(p, 'ouro', [(24, 9), (22, 11), (22.6, 22), (21.6, 24), (24, 37)], bisel=1.3); p.linha('brasa', [(30, 9), (28, 13), (31, 16), (29.6, 20)], 1.3, fim=.7, tom=.3, sombra=0); p.linha('brasa', [(17, 31), (15, 35), (17, 39)], 1.2, fim=.7, tom=.3, sombra=0); [p.sulco(f([(18 - i * 2, 33 + i), (18.4 - i * 2, 39 + i * .4)]), .8, .5) for f in LADOS for i in range(2)]
    gema(p, 'brasa', 24, 15, 1.7, 'ouro', 2.4); [p.brilho(x, 26, 11, FOGO, .8) for x in (17, 31)]; [p.ponto(x, y, AMARELO) for x, y in ((18, 3), (30, 2), (43, 11), (6, 30))]; return p
def casca_do_rei_morto():
    p = Peca(); centro(p, 'pano_s', [(24, 10), (14, 9), (8.6, 20), (10, 30), (5.4, 46.4), (11, 42.6), (14.6, 47), (19, 42.6), (24, 46.6)], bisel=2.2, tom=-.1); centro(p, 'negro', [(24, 9), (17, 9.4), (13, 14), (12, 22), (14.4, 31), (16, 36), (24, 39)], bisel=5)
    p.forma('alma', disco(24, 21.4, 5.2, ry=8), bisel=5, tom=.05, sombra=0); p.forma('alma', disco(24, 20, 2.6, ry=4.2), bisel=2.4, tom=.55, sombra=0)
    for i, y in enumerate((14.4, 18.4, 22.4, 26.4, 30)): risca(p, 'osso', suave([(23.2, y + .6), (19.4, y - 1.6), (14.4 + i * .35, y), (13.4 + i * .7, y + 3.4), (17.4 + i * .3, y + 4.2 - i * .1)]), 2.5, fim=1, tom=.04)
    for y in (13.4, 17, 20.6, 24.2, 27.8, 31.4): p.forma('osso', [(22.5, y - 1.5), (25.5, y - 1.5), (25, y + 1.6), (23, y + 1.6)], bisel=.9, tom=.06)
    for a, b, c, l in (((11, 17), (4.8, 17.6), (2, 12.4), 2.8), ((11, 13), (5, 11), (4.8, 4.2), 3), ((14, 11), (10.4, 7.4), (11.6, 1.6), 2.6)): risca(p, 'osso', suave([a, b, c]), l, fim=.4)
    for i in range(3)[::-1]: par(p, 'negro', suave([(18.6 - i * 1.4, 9 + i * 4), (12.6, 7.4 + i * 4.4), (8 - i * .3, 12 + i * 4), (7.4, 16.4 + i * 4), (13, 16.2 + i * 4), (16.6 - i, 13 + i * 4)], 6, True), bisel=2.8, tom=.1)
    [caveira(p, 12.6, 12.8, .86, f=f) for f in LADOS]
    centro(p, 'ouro', [(24, 10.4), (17.6, 9.4), (16, 3.6), (18.9, 6), (20.4, 1.8), (22, 6), (24, .8)], bisel=1.2, tom=-.04); gema(p, 'rubi', 24, 7.4, 1.3, None); centro(p, 'ouro', [(24, 34.4), (16.4, 32.8), (16.2, 35.6), (24, 37.8)], bisel=1); gema(p, 'alma', 24, 36.2, 1.6, 'ouro'); p.brilho(24, 21.4, 15, ALMA, .8); return p
def maos_do_oleiro():
    """Luvas de barro cozido, rachado, com o calor do forno por dentro."""
    p = Peca()
    for f in (espelha, lambda z: [(x + 1, y) for x, y in z]):
        _dedos(p, f, 'cobre', -.02); p.forma('cobre', f(suave([(4.6, 18), (11, 16), (18, 18), (18.4, 25), (16, 29), (6.6, 29), (4, 25)], 5, True)), bisel=3.4, tom=.02, ruido=.05); p.forma('cobre', f([(6, 28), (16.6, 28), (19.8, 42), (12, 45), (2.6, 42)]), bisel=3, tom=-.02, ruido=.05)
        for c in (((11, 17), (12.6, 21), (9.6, 24), (12, 28), (10, 33)), ((12.6, 21), (16, 22)), ((9.6, 24), (6, 23)), ((6, 9.6), (7, 13)), ((12.6, 7), (12.6, 11)), ((9, 8), (9.6, 12)), ((16.6, 10), (16, 14)), ((14, 34), (16, 38))): p.linha('brasa', f(c), 1.4, fim=.8, tom=.3, sombra=0)
        for y, g in ((30, 'ouro'), (41.6, 'ouro')): p.linha(g, f([(5.4 if y < 35 else 3, y), (11.4, y + 2), (17.4 if y < 35 else 19.4, y)]), 2)
        p.linha('lagrima', f([(4.6, 36), (7, 34), (9.4, 37), (11.8, 35), (14.2, 38), (16.4, 35), (18, 37)]), 1.3, tom=-.05); p.brilho(*f([(11, 22)])[0], 10, FOGO, .75)
    [p.ponto(x, y, AMARELO) for x, y in ((23, 6), (4, 13), (44, 11), (25, 33))]; return p
def marcha_longa():
    """Calças de quem andou o continente: capa de viagem, mapa, cantil e trevas de estrada brilhando nas costuras."""
    p = Peca(); par(p, 'pano_s', [(14, 9), (8, 22), (3.4, 42), (8, 39.6), (10.4, 45), (14, 40), (17, 20)], bisel=2, tom=-.02); par(p, 'couro2', [(24, 7), (12.6, 7), (10.6, 16), (10.8, 30), (11.6, 45), (20.8, 45), (22.4, 30), (24, 19)], bisel=3.6, tom=.06, ruido=.02)
    par(p, 'couro', [(23, 12), (12, 12), (10.4, 22), (10.8, 28), (21.8, 28), (23.4, 18)], bisel=2.2, tom=.08); risca(p, 'ambar', suave([(12.4, 13), (14.6, 19), (12.6, 24), (15.6, 28), (13.6, 34), (16, 44)]), 1.3, tom=.25, sombra=0)
    par(p, 'ouro', suave([(11, 29.6), (16.4, 27), (21.8, 29.6), (20.6, 34.6), (16.4, 37.4), (11.8, 34.6)], 4, True), bisel=2.2)
    for x in (16.4, 31.6): [p.linha('ambar' if k else 'couro2', [(x, 32), (x + 3.6 * math.cos(a), 32 + 3.6 * math.sin(a))], 1.3, fim=.5, tom=.2 * k, sombra=0) for k, a in ((0, .78), (0, 2.35), (0, 3.9), (0, 5.5), (1, 0), (1, 1.57), (1, 3.14), (1, 4.71))]
    for y in (39, 42.6): risca(p, 'ouro', [(11.6, y), (20.8, y + .6)], 1.4)
    centro(p, 'couro', [(24, 5), (12, 4.6), (11.6, 10), (24, 11)], bisel=1.4, tom=.06); p.linha('papel', [(29, 13), (36, 11)], 4.4, tom=.06); [p.sulco([(x, 10.6), (x + .8, 14.4)], .6, .4) for x in (31, 33.4)]; p.forma('lagrima', disco(13.4, 14.4, 3.2), bisel=2.4); p.forma('ouro', disco(13.4, 10.6, 1.3), bisel=.9)
    p.forma('ouro', disco(24, 8, 4, 24), bisel=1.5); p.forma('papel', disco(24, 8, 2.6), bisel=.6, tom=.1); p.linha('rubi', [(22.6, 9.6), (25.4, 6.4)], 1.2, sombra=0); p.brilho(24, 8, 8, (255, 200, 90), .6); p.brilho(16.4, 32, 8, (255, 180, 70), .7); p.brilho(31.6, 32, 8, (255, 180, 70), .7); return p
def passos_do_andarilho():
    """Botas aladas, gastas, que deixam rastro de vento."""
    p = Peca()
    for c in (((2, 44.6), (14, 43.4), (26, 45.6), (34, 44)), ((20, 41), (32, 41.6), (44, 39.4))): p.linha('lagrima', suave(c), 1.8, fim=.5, tom=.2, sombra=0)
    for f, s in ((lambda z: [(x + 14.6, y - 1.4) for x, y in z], -.12), (lambda z: [(x - .4, y + 2.4) for x, y in z], 0)):
        if s == 0: p.linha('negro', f(suave([(20.6, 6), (21.4, 20), (21.4, 26.4), (28, 30.4), (32.4, 36)])), 2, tom=-.5)
        p.forma('couro', f(suave([(8.4, 8), (20.6, 8), (20, 20), (20.6, 27), (27.4, 31), (31.4, 36), (31, 38.6)], 5) + [(8.4, 38.6)] + suave([(8, 36), (9.6, 27), (9, 18), (8.4, 8)], 5)), bisel=3.6, tom=s + .1, ruido=.03); p.forma('ouro', f([(7.6, 37.6), (31.6, 37.6), (31.4, 40), (7.6, 40.6)]), bisel=.9, tom=s)
        p.forma('pano_a', f([(7, 6), (22, 6), (21.6, 11.6), (18, 10.4), (14.6, 13), (11, 10.6), (7.4, 12.4)]), bisel=1.5, tom=s + .06); p.linha('ouro', f([(7, 6.4), (22, 6.4)]), 1.5, tom=s); p.linha('ouro', f(suave([(9, 30), (14.6, 31), (19.6, 27.4)])), 1.5, tom=s)
        for i, (x, y) in enumerate(((-2.6, 9), (-1, 15), (1.4, 20.4))): p.forma('prata', f(suave([(13, 24 - i * .6), (7, 20 + i), (x, y), (2.4 + i, 20 + i * 2), (9, 27 + i * .4)], 5, True)), bisel=1.6, tom=s + .04)
        gema(p, 'lagrima', *f([(13.6, 24)])[0], 1.9, 'ouro'); p.brilho(*f([(10, 20)])[0], 11, AGUA, .6)
    [p.ponto(x, y, (220, 245, 255)) for x, y in ((36, 3), (43, 9), (3, 7), (30, 5))]; return p
def ultima_chama():
    """Anel de vela: a última chama acesa do reino, protegida por garras de ouro."""
    p = Peca(); p.forma('ouro', disco(24, 32, 13, 48, ry=12), bisel=2.6, tom=-.04, furos=[disco(24, 31.6, 8.8, 48, ry=7.8)]); [p.linha('brasa', [(24 + a * math.cos(z), 32 + a * .92 * math.sin(z)) for a in (10, 12)], 1.3, tom=.25, sombra=0) for z in np.linspace(.3, 2.84, 7)]
    ch = suave([(24, -.4), (21, 5), (17.6, 9.6), (17.4, 15), (20.6, 19.4), (24, 20), (27.4, 19.4), (30.6, 15), (30, 10.4), (27.6, 8), (26.6, 4)], 5, True); p.forma('brasa', ch, bisel=4, tom=-.02); p.forma('brasa', [(24 + (x - 24) * .66, 20 + (y - 20) * .7) for x, y in ch], bisel=3, tom=.25, sombra=0); p.forma('brasa', [(24 + (x - 24) * .34, 19 + (y - 19) * .42) for x, y in ch], bisel=2, tom=.6, sombra=0)
    for c, l in ((((18, 23), (13.4, 18), (14.6, 11), (18, 8.6)), 2.8), (((21, 23), (18, 20), (18.4, 16)), 1.8)): risca(p, 'ouro', suave(c), l, fim=.7)
    centro(p, 'ouro', [(24, 19.6), (18, 18.6), (16, 22), (18.6, 25.4), (24, 26)], bisel=1.7); gema(p, 'rubi', 24, 22.6, 1.4, None); p.brilho(24, 11, 18, FOGO, .9); [p.ponto(x, y, AMARELO) for x, y in ((15, 3), (33, 4), (11, 9), (38, 12), (29, 1))]; return p
def vigilia():
    """Olho de prata que nunca fecha, sobre uma lua, para quem guarda a noite."""
    p = Peca(); cord = suave([(24, 2.6), (15, 4), (8.6, 10.6), (11, 17), (17, 21)], 7)
    for f in LADOS: [p.forma('prata', f(disco(*c, 1.3)), bisel=.9) for c in cord[::3]]; gema(p, 'pano_r', *f([(9.4, 13)])[0], 1.5, 'prata')
    n = 16; p.forma('ouro', [(24 + (15 if k % 2 == 0 else 10.4) * (1 if k % 4 == 0 else .88) * math.sin(k * math.pi / n), 31.4 + (15 if k % 2 == 0 else 10.4) * (1 if k % 4 == 0 else .88) * math.cos(k * math.pi / n)) for k in range(2 * n)], bisel=1.5, tom=-.02)
    p.forma('pano_a', disco(24, 31.4, 10, 32), bisel=2, tom=-.1); [p.forma('prata', disco(x, y, .5), bisel=.3, tom=.5, sombra=0) for x, y in ((18, 25.6), (30.6, 25), (24, 23.4), (19.6, 38), (29, 38.6))]
    p.forma('prata', suave([(13.6, 31.4), (18, 27.4), (24, 25.6), (30, 27.4), (34.4, 31.4), (30, 35.4), (24, 37.2), (18, 35.4)], 5, True), bisel=2.2, tom=.06); gema(p, 'gema_a', 24, 31.4, 3.9, 'ouro'); p.forma('negro', [(24, 28), (22.9, 31.4), (24, 34.8), (25.1, 31.4)], bisel=.3, sombra=0); p.linha('prata', [(24, 42), (24, 45)], 1.2); p.forma('lagrima', [(24, 43.6), (22.3, 46), (24, 47.6), (25.7, 46)], bisel=1, tom=.15); p.brilho(24, 31.4, 17, LUA, .6); return p
def presa_da_viuva():
    """Adagas de aranha: lâminas em presa, pingando veneno, e a ampulheta vermelha."""
    p = Peca(); [p.linha('veu', c, .6, tom=.2, sombra=0) for c in ([(24, 24), (24, 1)], [(24, 24), (5, 4)], [(24, 24), (43, 4)], suave([(14, 13), (24, 15.6), (34, 13)]), suave([(8.6, 7.6), (24, 9), (39.4, 7.6)]))]
    for s in (-1, 1):
        g = (lambda z: z) if s > 0 else espelha; pr = suave([(20, 29), (12, 24), (7, 15), (9.6, 4)]) + suave([(9.6, 4), (12.6, 13), (18, 20), (25, 25)])
        p.forma('negro', g(pr), bisel=2.2, tom=.1); p.linha('gema_v', g(suave([(19, 26.6), (13, 21), (9.6, 14), (9.8, 6)])), 1.5, fim=.6, tom=.15, sombra=0); p.forma('gema_v', g([(9.4, .4), (8, 3.4), (9.4, 5), (10.9, 3.4)]), bisel=1, tom=.2)
        p.linha('couro2', g([(24, 28), (34, 41)]), 3.8, tom=.08); [p.linha('rubi', g([(26 + i * 2.6, 32.6 + i * 3.3), (29 + i * 2.6, 30.4 + i * 3.3)]), 1, sombra=.4) for i in range(4)]; p.forma('negro', g(disco(35, 42.4, 2.6)), bisel=2, tom=.12)
        for i, (x, y) in enumerate(((13, 31), (11, 36), (13, 42))): p.linha('negro', g(suave([(22, 27 + i), (16.6, 26.4 + i * 3.4), (x - 3, y)])), 1.8, fim=.6, tom=.14)
    p.forma('negro', disco(24, 22.6, 3.4), bisel=2.6, tom=.1); p.forma('negro', disco(24, 29.4, 5.8, ry=6.4), bisel=5, tom=.06); p.forma('rubi', [(21.4, 26), (26.6, 26), (24.5, 29.4), (26.6, 33), (21.4, 33), (23.5, 29.4)], bisel=.9, tom=.15); [p.forma('gema_v', disco(x, 21.6, .8), bisel=.4, tom=.4, sombra=0) for x in (22.5, 25.5)]; p.brilho(24, 26, 17, (110, 240, 110), .5); return p
def lagrima_de_morvana():
    """A bruxa do pântano chorou uma vez; a lágrima ficou presa em raízes de cipreste."""
    p, E = Peca(), Eixo(4.4, 43.6); p.forma('teixo', E(suave([(-1.2, 0), (-2.1, 12), (-1.2, 23), (-2, 33), (2, 33), (1.4, 22), (2.1, 11), (1.2, 0)], 5, True)), bisel=1.8, tom=.1, ruido=.03); p.linha('alga', E(suave([(-2, 4), (2, 8), (-2, 13), (2, 18), (-2, 23), (2, 28)])), 1.4, tom=.05); [p.linha('ouro', E([(-2.3, v), (2.3, v)]), 1.8) for v in (10, 30)]
    for c, l in (((0, 31), (-8, 33), (-12, 40), (-8.4, 49), (-10, 54)), 3.6), (((0, 31), (8, 33), (11.6, 39), (8.6, 47), (10.6, 52)), 3.6): p.linha('teixo', E(suave(c)), l, fim=.7, tom=.12)
    for a in ((-11.6, 40), (-9, 48), (11, 40)): p.linha('alga', E(suave([a, (a[0] * 1.2, a[1] - 5), (a[0] * 1.05, a[1] - 11)])), 1.8, fim=.7, tom=.06)
    p.forma('lagrima', E(suave([(0, 32.6), (-5.6, 36), (-6.4, 42), (-3, 47), (0, 56), (3, 47), (6.4, 42), (5.6, 36)], 6, True)), bisel=6, tom=.06); p.forma('lagrima', E(suave([(-1, 35.6), (-3.8, 38), (-4, 42), (-2, 45), (-2.6, 41), (-2, 38)], 5, True)), bisel=.5, tom=.5, sombra=0)
    p.forma('gema_v', E(disco(1.6, 39.6, 1.9)), bisel=1.5, tom=.1, sombra=0); [p.linha('ouro', E(suave([(s, 31), (s * 5, 32.6), (s * 7.6, 37)])), 2.2, fim=.7) for s in (-1, 1)]; p.brilho(*E((0, 43)), 17, AGUA, .85); faiscas(p, E, ((-5, 53), (6, 52), (14, 44), (-14, 46)), (200, 240, 255)); return p
def manto_da_carpideira():
    """O manto de quem chora os mortos: véu, rosto de porcelana e lágrimas de luz."""
    p = Peca(); centro(p, 'pano_r', [(24, 9), (13, 10), (7, 24), (2.4, 45), (6, 42.4), (9, 47), (13, 43), (17, 47.4), (20.6, 43.6), (24, 47)], bisel=3, tom=-.16); [p.sulco(f(suave(c)), .7, .24) for f in LADOS for c in (((14, 18), (10, 30), (7, 42)), ((18, 24), (15, 34), (13.4, 43)), ((21.6, 26), (20.6, 36), (20, 43)))]
    centro(p, 'veu', suave([(24, 1), (16, 3.4), (12.6, 11), (10, 20), (5.6, 27), (10, 28.6), (16, 26), (24, 30)], 6), bisel=4, tom=-.06); centro(p, 'negro', suave([(24, 5.4), (18.6, 7), (17, 13), (19.4, 20), (24, 23)], 6), bisel=1, tom=-.2)
    centro(p, 'papel', suave([(24, 7), (19.8, 8.6), (19, 13.4), (21, 18.6), (24, 21)], 6), bisel=3, tom=.12)
    for f in LADOS: p.linha('negro', f([(20.4, 13), (22.6, 13.4)]), .9, sombra=0); p.linha('lagrima', f([(21.4, 14), (21.2, 19), (20, 25), (21, 32)]), 1.3, fim=.6, tom=.3, sombra=0); p.linha('prata', f(suave([(16.6, 6), (14.6, 12), (15.4, 18), (20, 25)])), 1.2); [p.linha('prata', f([(x, y), (x - .4, y + 3.4)]), .8, sombra=.3) or p.forma('lagrima', f(disco(x - .4, y + 4.6, 1.3, ry=1.8)), bisel=1, tom=.15) for x, y in ((8, 27.4), (12, 27.6), (16, 26.4))]
    p.linha('rubi', [(23.2, 17.6), (24.8, 17.6)], 1, sombra=0); centro(p, 'prata', [(24, 24.6), (20.4, 27), (24, 33.4)], bisel=1.3); gema(p, 'lagrima', 24, 28, 1.7, None, 2.4); arco(p, 'prata', suave([(19, 5), (21, 3.4), (24, 5.4)]), 1.3); gema(p, 'lagrima', 24, 4.4, 1.1, 'prata'); p.brilho(24, 21, 17, AGUA, .6); return p
def alianca_do_afogado():
    """Aliança verde do fundo do lago, com craca, alga e a mão que ainda a segura."""
    p = Peca(); p.forma('azin', disco(25, 29, 15, 48, ry=14), bisel=3, tom=.05, furos=[disco(25, 28.6, 9.8, 48, ry=8.8)], ruido=.06); p.linha('ouro', [(25 + 12.5 * math.cos(z), 29 + 11.5 * math.sin(z)) for z in np.linspace(-.5, 1.3, 14)], 1.5, sombra=.3)
    for z, k in ((.5, 1.9), (.86, 1.4), (1.9, 1.6)): x, y = 25 + 14 * math.cos(z), 29 + 13 * math.sin(z); p.forma('osso', disco(x, y, k), bisel=1.2); p.forma('negro', disco(x, y, k * .4), bisel=.2, sombra=0)
    p.linha('alga', suave([(36, 20), (40, 26), (37, 32), (40, 38), (38, 44)]), 2.4, fim=.7, tom=.04); p.linha('alga', suave([(33, 41), (35, 45), (32, 47)]), 1.8, fim=.6)
    gema(p, 'lagrima', 25, 11.6, 6, 'azin'); p.forma('gema_a', disco(26.4, 13, 3), bisel=2.4, tom=-.1, sombra=0); p.forma('lagrima', disco(22.6, 9, 1.6), bisel=.4, tom=.6, sombra=0); [p.forma('lagrima', disco(x, y, k), bisel=.4, tom=.45, sombra=0) for x, y, k in ((28.4, 8.6, .7), (26, 14.6, .8), (29, 13, .6))]
    for c in (((7, 46), (8, 36), (11, 27), (14, 21), (18, 15)), ((9, 38), (14, 30), (17, 25), (20, 18)), ((8, 36), (6, 26), (8, 16), (15, 10))): p.linha('osso', suave(c), 3, fim=1.7, tom=.02); [p.forma('osso', disco(*c[i], 1.9), bisel=1.5, tom=.05) for i in (2, 3)]
    p.brilho(25, 12, 15, AGUA, .75); [p.forma('lagrima', disco(x, y, 1, 12), bisel=.6, tom=.3, sombra=0) for x, y in ((37, 6), (41, 11), (36.6, 1.8))]; return p
def elo_de_grukk():
    """Elo de corrente de goblin batido até virar anel: ferro torto, um pedaço do elo seguinte ainda preso e um dente no lugar da pedra."""
    p = Peca(); p.forma('negro', disco(37, 36, 9, 32, ry=6.4), bisel=2.2, tom=.1, furos=[disco(37, 36, 5, 32, ry=2.8)], ruido=.05)
    p.forma('ferro', disco(23, 29, 16, 40, ry=14.6), bisel=3.4, tom=-.02, furos=[disco(23, 29, 10, 40, ry=8.8)], ruido=.07)
    for z in (.35, 1.1, 2.2, 2.9): x, y = 23 + 13 * math.cos(z), 29 + 11.7 * math.sin(z); p.forma('ouro', disco(x, y, 1.5), bisel=1, tom=.05)
    [p.sulco([(23 + 10.6 * math.cos(z), 29 + 9.6 * math.sin(z)), (23 + 15 * math.cos(z + .12), 29 + 13.6 * math.sin(z + .12))], .8, .3) for z in (.7, 1.6, 2.55, 3.4, 5.9)]
    p.forma('negro', [(14, 17), (16, 10.6), (30, 10.6), (32, 17), (23, 20.4)], bisel=1.8, tom=.12); p.forma('osso', suave([(18, 15.6), (19.4, 8), (24.6, 1.6), (26.6, 9), (28, 15.6), (23, 17.4)], 5, True), bisel=2.6, tom=.06); p.linha('negro', [(17, 15), (29, 15)], 1.2, sombra=0); p.brilho(23, 12, 15, FOGO, .55); return p
LENDARIOS = {'brasa-faminta': brasa_faminta, 'ultimo-suspiro': ultimo_suspiro, 'sino-de-cinzas': sino_de_cinzas, 'ultimo-da-fileira': ultimo_da_fileira, 'ultimo-horizonte': ultimo_horizonte, 'portao-partido': portao_partido, 'sede-do-santuario': sede_do_santuario, 'livro-sem-nome': livro_sem_nome, 'olhos-da-ruina': olhos_da_ruina, 'casca-do-rei': casca_do_rei_morto, 'maos-do-oleiro': maos_do_oleiro, 'marcha-longa': marcha_longa, 'passos-do-andarilho': passos_do_andarilho, 'ultima-chama': ultima_chama, 'vigilia': vigilia, 'presa-da-viuva': presa_da_viuva, 'lagrima-de-morvana': lagrima_de_morvana, 'manto-da-carpideira': manto_da_carpideira, 'alianca-do-afogado': alianca_do_afogado, 'elo-de-grukk': elo_de_grukk}
