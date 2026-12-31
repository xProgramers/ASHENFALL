"""O escudo e as armas além da espada (que fica em heroi.py). Espaço da mão direita: punho em (0,0,0), ponta para -Y, antebraço vindo de +Z."""
import numpy as np
from escultura import *
from esqueleto import IDX

ALTO, FRENTE, FLECHA = 50.0, 10.0, 56.0      # meia altura do arco, recuo da corda, comprimento da flecha

def _local(sk):
    c = np.array([-sk.ombx, sk.omby, sk.ombz - sk.bra - sk.ante - sk.mao]); return c, lambda *a: tuple(np.array(a) + c)

def escudo(sk, cor, metal):
    x, y, z = sk.ombx + 8, sk.omby, sk.ombz - sk.bra - sk.ante - 4; q = lambda p: (p - v(x, y, z)) * v(1, .92, .92)
    f = lambda p: np.maximum(np.abs(np.linalg.norm(q(p) + v(34, 0, 0), axis=-1) - 38) - 1.6, np.hypot(q(p)[..., 1], q(p)[..., 2]) - 24)
    e = esculpe('escudo', f, (x - 14, y - 30, z - 30), (x + 9, y + 30, z + 30), .7, hexc(cor), 'maoL', .1, 'escudo')
    def pe(V, C):
        a = (V - v(x, y, z)) * v(1, .92, .92); r = np.hypot(a[:, 1], a[:, 2]); C = C * (.88 + .20 * (np.floor(a[:, 1] / 7) % 2))[:, None]; C = mix(C, hexc(metal), ss(19, 20, r)); C = mix(C, hexc(metal), ss(2.6, 1.8, np.abs(a[:, 2])) * (r < 21)); return C
    e.pinta(pe); u = esculpe('umbo', lambda p: elip(p, (x + 5, y, z), (6, 7.5, 7.5)), (x - 3, y - 9, z - 9), (x + 13, y + 9, z + 9), .55, hexc(metal), 'maoL', .75, 'umbo'); return [e, u]

def arco(sk, c):
    o, P = _local(sk); H = hexc
    curva = lambda y: -5 + 15 * (abs(y) / ALTO) ** 1.7 - 5 * max(0, abs(y) / ALTO - .82) / .18
    ys = np.linspace(-ALTO, ALTO, 17)
    madeira = esculpe('arco', lambda p: une(*[cone(p, P(0, a, curva(a)), P(0, b, curva(b)), 3.7 - 1.3 * abs(a) / ALTO, 3.7 - 1.3 * abs(b) / ALTO) for a, b in zip(ys, ys[1:])]),
                      P(-6, -ALTO - 6, -12), P(6, ALTO + 6, 18), .6, H('#a8662f'), 'maoR', .3, 'arco')
    madeira.pinta(lambda V, C: mix(C, H('#e2b45c'), ss(ALTO * .80, ALTO * .86, np.abs(V[:, 1] - o[1])))); madeira.pinta(lambda V, C: mix(C, H('#4a2c22'), ss(8.5, 7, np.abs(V[:, 1] - o[1]))))
    corda = esculpe('corda_arco', lambda p: cone(p, P(0, -ALTO, FRENTE), P(0, ALTO, FRENTE), 1.25, 1.25), P(-3, -ALTO - 3, FRENTE - 3), P(3, ALTO + 3, FRENTE + 3), .6, H('#efe6cf'), 'maoR', .5, 'corda_arco')
    def f(p):
        d = une(cone(p, P(0, 0, 0), P(0, 0, -FLECHA + 8), 1.5, 1.5), cone(p, P(0, 0, -FLECHA + 11), P(0, 0, -FLECHA), 3.6, .4))
        return une(d, np.maximum(cone(p, P(0, 0, 0), P(0, 0, -11), 3.8, 2.4), np.minimum(np.abs(p[..., 0] - o[0]), np.abs(p[..., 1] - o[1])) - .7))
    flecha = esculpe('flecha', f, P(-6, -6, -FLECHA - 2), P(6, 6, 5), .6, H('#c98f4e'), 'maoR', .4, 'flecha')
    flecha.pinta(lambda V, C: mix(C, H('#dfe8ee'), ss(-FLECHA + 13, -FLECHA + 11, V[:, 2] - o[2]))); flecha.pinta(lambda V, C: mix(C, H('#f1ead8'), ss(-13, -10, V[:, 2] - o[2])))
    return [madeira, corda, flecha]

def cajado(sk, c):
    o, P = _local(sk); H = hexc
    haste = esculpe('haste', lambda p: sune(1, cone(p, P(0, 60, 0), P(0, 0, 0), 2.5, 3.0), cone(p, P(0, 0, 0), P(0, -48, 0), 3.0, 3.4)) + .35 * ruido(p, 5), P(-7, -52, -7), P(7, 64, 7), .7, H('#8a5636'), 'maoR', .2, 'haste')
    haste.pinta(lambda V, C: mix(C, H('#d9a63f'), ss(4, 3, np.abs(V[:, 1] - o[1] - 57)) + ss(3.4, 2.4, np.abs(V[:, 1] - o[1] + 42))))
    def garras(p):
        d = 9e9
        for i in range(3):
            a = i * 2 * np.pi / 3 + .5; x, z = np.cos(a), np.sin(a); d = np.minimum(d, mecha(p, P(x * 2, -44, z * 2), P(x * 14, -55, z * 14), P(x * 6, -73, z * 6), 3.0, .8))
        return d
    g = esculpe('garras', garras, P(-15, -78, -15), P(15, -40, 15), .6, H('#6e4129'), 'maoR', .2, 'haste')
    gema = esculpe('gema', lambda p: esfera(p, P(0, -61, 0), 8.2), P(-10, -72, -10), P(10, -50, 10), .6, H((c or {}).get('gema', '#ff8a2e')), 'maoR', .7, 'gema')
    gema.pinta(lambda V, C: mix(C, H((c or {}).get('gema2', '#ffc65a')), .8 * ss(3, -7, V[:, 1] - o[1] + 58)))
    return [haste, g, gema]

def adagas(sk, c):
    """o par do Ladino: a mesma lâmina curta nas duas mãos"""
    from heroi import espada
    dr = espada(sk, dict(ouro='#8f7bb8', couro2='#3a2b46'), lam=31, larg=4.4, cor_lam='#cfe0e0'); o, _ = _local(sk); es = []
    for p in dr: p.V = o + (p.V - o) * (2.0, 1.12, 1.75)
    for p in espada(sk, dict(ouro='#8f7bb8', couro2='#3a2b46'), lam=31, larg=4.4, cor_lam='#cfe0e0'):
        p.V = o * (-1, 1, 1) + (p.V - o) * (2.0, 1.12, 1.75); p.ossos = tuple('maoL' if b == 'maoR' else b for b in p.ossos); p.nome += '_e'; es.append(p)
    return dr + es

def martelo(sk, c):
    """cabo longo e cabeça de forja: o peso fica todo na ponta"""
    o, P = _local(sk); H = hexc
    cabo = esculpe('cabo_m', lambda p: cone(p, P(0, 22, 0), P(0, -50, 0), 2.7, 2.7), P(-6, -54, -6), P(6, 26, 6), .7, H('#7a4a2c'), 'maoR', .2, 'cabo_m')
    cabo.pinta(lambda V, C: mix(C, H('#3a2620'), ss(9, 7.5, np.abs(V[:, 1] - o[1])))); cabo.pinta(lambda V, C: mix(C, H('#c9983c'), ss(18, 19.5, V[:, 1] - o[1])))
    cabeca = esculpe('cabeca_m', lambda p: sune(1.2, caixa(p, P(0, -50, 0), (8.6, 9.5, 15.5), 2.0), caixa(p, P(0, -50, 14.5), (10.2, 11, 3.6), 1.4), caixa(p, P(0, -50, -14.5), (10.2, 11, 3.6), 1.4)), P(-13, -64, -21), P(13, -36, 21), .8, H('#8d9bb0'), 'maoR', .8, 'cabeca_m')
    cabeca.pinta(lambda V, C: mix(C, H('#d9a63f'), ss(3.4, 2.6, np.abs(V[:, 2] - o[2])))); cabeca.pinta(lambda V, C: mix(C, H('#dfe9f2'), ss(17, 17.8, np.abs(V[:, 2] - o[2]))))
    return [cabo, cabeca]

def lanca(sk, c):
    o, P = _local(sk); H = hexc
    haste = esculpe('haste_l', lambda p: cone(p, P(0, 58, 0), P(0, -44, 0), 2.3, 2.6), P(-6, -48, -6), P(6, 62, 6), .7, H('#a06a3c'), 'maoR', .2, 'haste_l')
    haste.pinta(lambda V, C: mix(C, H('#5a3222'), ss(9, 7.5, np.abs(V[:, 1] - o[1])))); haste.pinta(lambda V, C: mix(C, H('#c9d6e0'), ss(52, 54, V[:, 1] - o[1])))
    def folha(p):
        y = -(p[..., 1] - o[1]) - 42; w = 7.6 * np.clip(y / 7, 0, 1) ** .7 * np.clip((25 - y) / 19, 0, 1) ** .8
        d = (np.abs(p[..., 0] - o[0]) * 1.7 + np.abs(p[..., 2] - o[2]) - w) * .5; return np.maximum(d, np.maximum(-y, y - 25))
    ponta = esculpe('ponta_l', folha, P(-7, -69, -10), P(7, -40, 10), .6, H('#cfdce6'), 'maoR', 1.0, 'ponta_l')
    ponta.pinta(lambda V, C: mix(C, C * v(.62, .70, .84), ss(1.6, .7, np.abs(V[:, 2] - o[2]))))
    fita = esculpe('fita_l', lambda p: sune(1, esfera(p, P(0, -41, 0), 4.6), mecha(p, P(0, -40, 2), P(3, -33, 9), P(1, -24, 11), 3.0, 1.0), mecha(p, P(0, -40, -2), P(-3, -34, -8), P(-1, -27, -11), 2.8, 1.0)), P(-9, -48, -16), P(9, -18, 16), .7, H('#b83a34'), 'maoR', .1, 'fita_l')
    return [haste, ponta, fita]

def besta(sk, c):
    """coronha na linha do antebraço, arco deitado na frente, virote no trilho"""
    o, P = _local(sk); H = hexc
    cor = esculpe('coronha', lambda p: sune(2, caixa(p, P(0, -14, 3), (3.4, 25, 3.2), 1.4), caixa(p, P(0, 17, 1), (3.4, 9, 6.2), 2)), P(-8, -44, -9), P(8, 30, 12), .7, H('#8a5230'), 'maoR', .25, 'coronha')
    cor.pinta(lambda V, C: mix(C, H('#d0a04a'), ss(2.2, 1.4, np.abs(V[:, 1] - o[1] + 24)) + ss(2.2, 1.4, np.abs(V[:, 1] - o[1] - 9))))
    curva = lambda x: -36 + 13 * (abs(x) / 27) ** 1.8; xs = np.linspace(-27, 27, 13)
    aro = esculpe('aro_b', lambda p: une(*[cone(p, P(a, curva(a), 5), P(b, curva(b), 5), 3.6 - 1.4 * abs(a) / 27, 3.6 - 1.4 * abs(b) / 27) for a, b in zip(xs, xs[1:])]), P(-32, -44, 0), P(32, -18, 11), .7, H('#7f8da3'), 'maoR', .8, 'aro_b')
    corda = esculpe('corda_b', lambda p: une(cone(p, P(-27, curva(27), 6), P(0, -8, 7), 1.1, 1.1), cone(p, P(27, curva(27), 6), P(0, -8, 7), 1.1, 1.1)), P(-30, -27, 3), P(30, -4, 11), .7, H('#efe6cf'), 'maoR', .4, 'corda_b')
    vir = esculpe('virote', lambda p: une(cone(p, P(0, -6, 8), P(0, -44, 8), 1.5, 1.5), cone(p, P(0, -42, 8), P(0, -54, 8), 3.6, .5)), P(-6, -57, 3), P(6, -3, 13), .6, H('#dfe8ee'), 'maoR', .6, 'virote')
    return [cor, aro, corda, vir]

def livro(sk, c):
    """aberto na palma, páginas para cima"""
    o, P = _local(sk); H = hexc
    def dobra(p): q = p.copy(); q[..., 2] = q[..., 2] - .30 * np.abs(p[..., 0] - o[0]); return q
    capa = esculpe('capa_l', lambda p: caixa(dobra(p), P(0, -9, 2), (21, 16, 1.7), 1.2) * .85, P(-26, -29, -3), P(26, 11, 15), .8, H('#5b2f8f'), 'maoR', .3, 'capa_l')
    capa.pinta(lambda V, C: mix(C, H('#e2b04a'), ss(17.5, 18.6, np.abs(V[:, 0] - o[0])) * ss(10.5, 11.6, np.abs(V[:, 1] - o[1] + 9))))
    pag = esculpe('paginas', lambda p: np.maximum(caixa(dobra(p), P(0, -9, 5), (18.5, 13.6, 2.4), 1.0) * .85, .9 - np.abs(p[..., 0] - o[0])), P(-24, -26, 0), P(24, 8, 17), .7, H('#f4ead0'), 'maoR', .3, 'paginas')
    pag.pinta(lambda V, C: mix(C, H('#8a5ad0'), .8 * ss(.9, .4, np.abs(np.mod(V[:, 1] - o[1], 5.5) - 2.7)) * (np.abs(np.abs(V[:, 0] - o[0]) - 9.5) < 6.2) * (V[:, 2] - o[2] > 5)))
    return [capa, pag]

ARMAS = dict(arco=arco, cajado=cajado, adagas=adagas, martelo=martelo, lanca=lanca, besta=besta, livro=livro)
PASTA = dict(espada='sword', arco='bow', cajado='staff', adagas='dagger', martelo='hammer', besta='crossbow', lanca='spear', livro='book')
# clipes de cada arma; os novos só existem com a arma deles
COMUNS = ('idle', 'walk', 'run', 'cast', 'dodge', 'block', 'hit', 'death')
PROPRIOS = dict(espada=COMUNS + ('attack1', 'attack2', 'thrust'), arco=('shoot',), cajado=('staff1', 'staff2'), adagas=('dagger1', 'dagger2'), martelo=('hammer1', 'hammer2'), besta=('aim',), lanca=('spear1', 'spear2'), livro=('book1', 'book2'))
CLIPES = {a: p if a == 'espada' else COMUNS + p for a, p in PROPRIOS.items()}
CLIPES['adagas'] += ('attack1', 'attack2', 'thrust')     # as adagas também usam os três da espada
# o punho gira conforme a arma; o braço, e portanto o desenho do corpo, não muda
PUNHO = dict(arco=dict(idle=(48, 24), walk=(48, 26), run=(12, 22), cast=(40, 10)),
             cajado=dict(idle=(35, 80), walk=(30, 74), run=(8, 34), cast=(35, 72), hit=(60, 60), block=(-66, 38)),
             martelo=dict(idle=(150, 50), walk=(150, 52), run=(150, 34), cast=(120, 40), hit=(110, 40), block=(-66, 24)),
             lanca=dict(idle=(35, 78), walk=(30, 72), run=(10, 16), cast=(35, 70), hit=(60, 60), block=(-66, 18)),
             besta=dict(idle=(12, -14), walk=(12, -14), run=(14, -10), cast=(30, 0), hit=(40, 20), block=(-40, 24)),
             livro=dict(idle=(14, 6), walk=(14, 4), run=(18, 8), cast=(30, 10), hit=(40, 20), block=(-20, 40)))

def empunha(arma, clipe, q):
    g = PUNHO.get(arma, {}).get(clipe)
    if g: q = dict(q); q['gR'] = np.array(g, float); q['fioR'] = 0.0
    return q

def puxa(malha, V, RR, PP, P0, sk, tensa, flecha):
    """corda e flecha acompanham a mão esquerda: não dá para fazer só com ossos"""
    m = IDX['maoR']; R, o = RR[m], PP[m]; c, _ = _local(sk); no0 = R @ (c + (0, 0, FRENTE) - P0[m]) + o; punho = R @ (c + (0, 0, -4) - P0[m]) + o
    e = IDX['maoL']; mao = PP[e] + RR[e] @ np.array([0, 0, -sk.mao]); no = no0 + (mao - no0) * tensa; n = 0; V = V.copy()
    for p in malha.pecas:
        s = slice(n, n + len(p.V)); n += len(p.V); L = p.V - c
        if p.nome == 'corda_arco': V[s] += (no - no0) * (1 - np.abs(L[:, 1:2]) / ALTO).clip(0, 1)
        if p.nome == 'flecha':
            if flecha < .5: V[s] = punho; continue
            d = punho - no; d /= np.linalg.norm(d); a = np.cross(d, (0, 0, 1.)); a /= np.linalg.norm(a) + 1e-9; b = np.cross(d, a); V[s] = no - d * L[:, 2:3] + a * L[:, :1] + b * L[:, 1:2]
    return V
