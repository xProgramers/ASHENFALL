"""Armas além da espada (que fica em heroi.py). Espaço da mão direita: punho em (0,0,0), ponta para -Y, antebraço vindo de +Z."""
import numpy as np
from escultura import *
from esqueleto import IDX

ALTO, FRENTE, FLECHA = 50.0, 10.0, 56.0      # meia altura do arco, recuo da corda, comprimento da flecha

def _local(sk):
    c = np.array([-sk.ombx, sk.omby, sk.ombz - sk.bra - sk.ante - sk.mao]); return c, lambda *a: tuple(np.array(a) + c)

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
    gema = esculpe('gema', lambda p: esfera(p, P(0, -61, 0), 8.2), P(-10, -72, -10), P(10, -50, 10), .6, H('#ff8a2e'), 'maoR', .7, 'gema')
    gema.pinta(lambda V, C: mix(C, H('#ffc65a'), .8 * ss(3, -7, V[:, 1] - o[1] + 58)))
    return [haste, g, gema]

def adagas(sk, c):
    """o par do Ladino: a mesma lâmina curta nas duas mãos"""
    from heroi import espada
    dr = espada(sk, dict(ouro='#8f7bb8', couro2='#3a2b46'), lam=31, larg=4.4, cor_lam='#cfe0e0'); o, _ = _local(sk); es = []
    for p in dr: p.V = o + (p.V - o) * (2.0, 1.12, 1.75)
    for p in espada(sk, dict(ouro='#8f7bb8', couro2='#3a2b46'), lam=31, larg=4.4, cor_lam='#cfe0e0'):
        p.V = o * (-1, 1, 1) + (p.V - o) * (2.0, 1.12, 1.75); p.ossos = tuple('maoL' if b == 'maoR' else b for b in p.ossos); p.nome += '_e'; es.append(p)
    return dr + es

ARMAS = dict(arco=arco, cajado=cajado, adagas=adagas)
PASTA = dict(espada='sword', arco='bow', cajado='staff', adagas='dagger')
# clipes de cada arma; os novos ('shoot', 'staff1', 'staff2') só existem com a arma deles
COMUNS = ('idle', 'walk', 'run', 'cast', 'dodge', 'block', 'hit', 'death')
CLIPES = dict(espada=COMUNS + ('attack1', 'attack2', 'thrust'), arco=COMUNS + ('shoot',), cajado=COMUNS + ('staff1', 'staff2'), adagas=COMUNS + ('attack1', 'attack2', 'thrust'))
PROPRIOS = dict(espada=CLIPES['espada'], arco=('shoot',), cajado=('staff1', 'staff2'), adagas=())
# o punho gira conforme a arma; o braço, e portanto o desenho do corpo, não muda
PUNHO = dict(arco=dict(idle=(48, 24), walk=(48, 26), run=(12, 22), cast=(40, 10)),
             cajado=dict(idle=(35, 80), walk=(30, 74), run=(8, 34), cast=(35, 72), hit=(60, 60), block=(-66, 38)))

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
