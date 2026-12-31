"""Gente de Greenfall: bandidos, moradores e o cavaleiro caído. Partem do corpo do herói, trocam cores, tiram peças e vestem outras."""
import numpy as np
from escultura import *
from esqueleto import Rx
from pano import Pano
from modelos import troca, encolhe
import heroi as base
from tipos import GENTE

H = hexc
COMUM = dict(base.ROUPA)
CORES = {
    'bandido': dict(COMUM, pele='#c99470', rubor='#b06a55', cabelo='#2e2326', cabelo2='#54404a', olho='#2a1a16', testeira='#7c2f2b', tunica='#6d4038', tunica2='#46282a', barra='#a07b56', camisa='#a89a82', couro='#4a3631', couro2='#2f2323', couro3='#6b4b3c', calca='#3b3438', bota='#3a2a28', bota2='#553c35', faixa_b='#6b5a4c', capa='#7c2f2b', capa2='#4f1f24', luva='#33262a', ouro='#a9a39a'),
    'bandido-arco': dict(COMUM, pele='#d0a07c', rubor='#b87560', cabelo='#5a3524', cabelo2='#8a5a3a', olho='#2a1a16', testeira='#4b5a35', tunica='#5a5f3c', tunica2='#3a4029', barra='#8f8258', camisa='#9c9276', couro='#5c4330', couro2='#362820', couro3='#7c5a3c', calca='#443c34', bota='#47342a', bota2='#614636', faixa_b='#74634c', capa='#4b5a35', capa2='#303c26', luva='#3b2c26', ouro='#a9a39a'),
    'bandido-escudo': dict(COMUM, pele='#b98262', rubor='#a05e4c', cabelo='#1f1a1f', cabelo2='#443a44', olho='#2a1a16', testeira='#3c3a48', tunica='#4a4a5c', tunica2='#30303f', barra='#8d8a94', camisa='#8f8b86', couro='#54443c', couro2='#33292a', couro3='#75604e', calca='#34323c', bota='#33292c', bota2='#4a3c3c', faixa_b='#66605c', capa='#3c3a48', capa2='#282733', luva='#2c272e', ouro='#b8bcc4'),
    'cavaleiro': dict(COMUM, pele='#6a5a5c', rubor='#6a5a5c', cabelo='#2a2024', cabelo2='#443439', olho='#ff7a2a', testeira='#33303a', tunica='#3a3440', tunica2='#26222c', barra='#8a5a34', camisa='#3c3844', couro='#43404c', couro2='#26232c', couro3='#5a5664', calca='#2c2932', bota='#4a4854', bota2='#5e5c6a', faixa_b='#56535f', capa='#7a231f', capa2='#4a1418', luva='#3c3a46', ouro='#c98a3a'),
    'npc-maeve': dict(COMUM, fem=True, pele='#e2b795', rubor='#c98270', cabelo='#b9b4b4', cabelo2='#ece8e2', olho='#4a5a7a', testeira='#7a5a8a', tunica='#6a4f82', tunica2='#46345c', barra='#d8c08a', camisa='#e6dcc8', capa='#8a7396', capa2='#5a4668', calca='#4a4250'),
    'npc-bram': dict(COMUM, pele='#c98c66', rubor='#c0664e', cabelo='#7a3a22', cabelo2='#b4623a', olho='#3a2a1c', testeira='#4a3a34', tunica='#8a5a3c', tunica2='#5c3a2a', barra='#a07a52', camisa='#c4b494', calca='#4a4440', capa='#5c4a40', capa2='#3c302c'),
    'npc-ilda': dict(COMUM, fem=True, pele='#d9a27c', rubor='#cf7a66', cabelo='#4a2a2a', cabelo2='#83504a', olho='#3f6a3c', testeira='#c0564c', tunica='#3f7a68', tunica2='#2a5548', barra='#ece0c0', camisa='#f0e6d0', capa='#c0564c', capa2='#8a3a38', calca='#54443c'),
    'npc-tobin': dict(COMUM, pele='#dba67e', rubor='#c8755f', cabelo='#a8763e', cabelo2='#d9ab66', olho='#4a6a3a', testeira='#6a5230', tunica='#7a6a3e', tunica2='#52482a', barra='#c0a468', camisa='#d6cbaa', capa='#4f6b3a', capa2='#354a28'),
    'npc-rowan': dict(COMUM, pele='#b5805e', rubor='#a85f4c', cabelo='#2c2220', cabelo2='#5a463c', olho='#3a3028', testeira='#8d9bae', tunica='#3d5f8f', tunica2='#28406a', barra='#d6dbe2', camisa='#c8ccd2', couro='#7f8a9a', couro2='#4a5262', couro3='#a7b2c0', capa='#3d5f8f', capa2='#28406a', bota='#5c5a64', bota2='#747480', ouro='#e0c06a'),
}
base.CORES.update(CORES)
TIRA = {
    'bandido': 'cabelo,testeira,broche,capa,manto,bolsa,alca,pergaminho,saquinho', 'bandido-arco': 'cabelo,testeira,broche,capa,manto', 'bandido-escudo': 'cabelo,testeira,broche,capa,manto,bolsa,alca,pergaminho,saquinho',
    'cavaleiro': 'cabelo,testeira,rosto,broche,manto,bolsa,alca,pergaminho,saquinho,peitoral,correia1,correia2,fivela2,ponta,cinto2,gola,capuz,ombroL,ombroR,bracelL,bracelR',
    'npc-maeve': 'capa,bolsa,alca,pergaminho,correia1,correia2,fivela2,peitoral', 'npc-bram': 'capa,manto,capuz,broche,bolsa,alca,pergaminho,correia1,correia2,fivela2,peitoral,gola', 'npc-ilda': 'capa,manto,capuz,broche,correia1,correia2,fivela2,peitoral',
    'npc-tobin': 'broche,capa,cabelo,testeira', 'npc-rowan': 'cabelo,testeira,capa,bolsa,alca,pergaminho,saquinho',
}

# ---------- peças de vestir. Cabeça em volta de (0, 1, 143+): as medidas já são as do rosto encolhido
HZ, K = 143 + 18 * .80, .80
def P(x, y, z): return (x * K, 1 + (y - 1) * K, HZ + z * K)

def capuz_alto(c, mascara=True):
    def f(p):
        q = p - v(0, 1, HZ); d = sune(5, elip(p, P(0, 3.5, 5), (15.4, 16.2, 16.4)), cone(p, P(0, 9, 14), P(0, 21, 9), 8, 3.5), elip(p, P(0, 5, -14), (13.4, 12.5, 9)))
        d = ssub(2.0, d, elip(p, P(0, -17, -1), (9.6, 11.5, 11.0))); return d + .45 * np.sin(q[..., 2] * .8 + 2.2 * np.sin(np.arctan2(q[..., 1], q[..., 0]) * 2))
    k = esculpe('capuz_alto', f, (-20, -22, HZ - 26), (20, 28, HZ + 24), .6, H(c['capa']), 'cabeca', .03, 'capuz_alto').grad(HZ - 16, HZ + 16, .72, 1.18); k.pinta(lambda V, C: mix(C, H(c['capa2']), .8 * ss(2.4, 1.2, np.abs(elip(V, P(0, -17, -1), (9.6, 11.5, 11.0)) - 1.2)))); out = [k]
    if mascara:
        m = esculpe('mascara', lambda p: np.maximum(sune(3, elip(p, P(0, 1.5, 3), (12.6, 13.4, 13.4)), elip(p, P(0, -3.6, -8), (9.6, 10.2, 10))), np.maximum(p[..., 2] - P(0, 0, -4.4)[2] - .05 * np.abs(p[..., 0]), p[..., 1] - 2)), (-17, -20, HZ - 20), (17, 6, HZ + 2), .5, H(c['testeira']), 'cabeca', .03, 'mascara')
        m.grad(HZ - 14, HZ - 2, .74, 1.12); out.append(m)
    return out

def elmo(c, fechado=False, chifres=False):
    aco = H(c['metal'] if not fechado else '#5a5666')
    def f(p):
        d = elip(p, P(0, 2.4, 4), (14.2, 15.2, 15.6))
        if fechado: d = sune(3, d, elip(p, P(0, -3, -9), (11.4, 12.6, 9.5))); d = np.minimum(d, np.maximum(np.abs(p[..., 0]) - 1.1, elip(p, P(0, 2, 4), (15, 16.6, 17.2)))); return ssub(.6, d, caixa(p, P(0, -17, -1.2), (9.5, 7, 1.9), .6))
        d = ssub(1.5, d, caixa(p, P(0, -15, -10), (10.6, 10, 11.5), 3)); return np.minimum(d, cone(p, P(0, -16.5, 6), P(0, -18, -5), 1.5, 1.8))
    e = esculpe('elmo', f, (-18, -20, HZ - 20), (18, 20, HZ + 20), .5, aco, 'cabeca', .75, 'elmo').grad(HZ - 14, HZ + 15, .7, 1.15); out = [e]
    if fechado:
        out.append(esculpe('olho', lambda p: une(elip(p, P(5.4, -13.6, -1.2), (2.9, 2.0, 1.7)), elip(p, P(-5.4, -13.6, -1.2), (2.9, 2.0, 1.7))), (-10, -18, HZ - 5), (10, -6, HZ + 4), .4, H('#ffb03a'), 'cabeca', 1.4, 'olho'))
    if chifres:
        q = lambda p: une(*[mecha(p, P(g * 13, 2, 11), P(g * 28, 2, 15), P(g * 27, -3, 36), 4.2, .5, barriga=.15) for g in (1, -1)]); out.append(esculpe('chifres', q, (-30, -12, HZ + 2), (30, 12, HZ + 34), .6, H('#c9b48e'), 'cabeca', .2, 'chifre').grad(HZ + 6, HZ + 28, .62, 1.2))
    return out

def barba(c, longa=1.0):
    T = [((g * x, -9, -7), (g * x * 1.15, -17, -14), (g * x * .7, -15, -20 - 12 * longa * (1 - x / 16)), 3.6) for g in (1, -1) for x in (2, 6, 10)] + [((0, -13, -9), (0, -19, -17), (0, -17, -34 * longa), 3.6)]
    B = [((g * .8, -17.5, -8), (g * 5, -20, -8.5), (g * 9.5, -16, -14), 2.2) for g in (1, -1)]
    b = esculpe('barba', lambda p: sune(1, *[mecha(p, P(*a), P(*m), P(*z), r * K, .4) for a, m, z, r in T + B]), (-18, -24, HZ - 34), (18, 0, HZ), .55, H(c['cabelo']), 'cabeca', .15, 'barba')
    b.grad(HZ - 28, HZ - 6, .78, 1.2); return [b]

def avental(sk, cor, cor2):
    def f(p):
        x, y, z = p[..., 0], p[..., 1], p[..., 2]; corpo = np.minimum(elip(p, (0, .5, 122), (19.4, 14.4, 20)), elip(p, (0, .2, 98), (17.6, 14.6, 24))); larg = np.where(z > 112, 10.5, 16.5)
        return np.maximum(np.maximum(np.abs(corpo) - .9, y + 3), np.maximum(np.abs(x) - larg, np.maximum(z - 132, 78 - z)))
    a = esculpe('avental', f, (-22, -26, 74), (22, 0, 136), .65, H(cor), 'pelvis', .08, 'avental').grad(78, 130, .78, 1.1); a.pinta(lambda V, C: mix(C, H(cor2), ss(1.6, .9, np.abs(V[:, 2] - 101)))); a.prende('pelvis', 'peito', ss(100, 119, a.V[:, 2])); return a

def placas(c, sk, cor, borda, k=1.0, espinhos=False):
    """couraça e ombreiras"""
    def f(p): return np.maximum(sune(6, elip(p, (0, 0, 124), (19.6 * k, 15.6 * k, 17.5)), elip(p, (0, -4, 126), (15 * k, 14 * k, 12)), cone(p, (-14, 1, 133), (14, 1, 133), 8, 8)), np.maximum(106 - p[..., 2], p[..., 2] - 139))
    p0 = esculpe('couraca', f, (-26, -24, 102), (26, 22, 142), .7, H(cor), 'peito', .72, 'couraca').grad(106, 136, .7, 1.15); p0.pinta(lambda V, C: mix(C, H(borda), ss(1.8, 1.0, np.abs(V[:, 2] - 108.4)) + .8 * ss(1.3, .7, np.abs(V[:, 0])) * (V[:, 1] < 0))); out = [p0]
    x0, z0 = sk.ombx, sk.ombz; r = 10.5 * k
    def o(p):
        d = np.maximum(elip(p, (x0 + 2, 1, z0 + 1), (r + 2, r + 1.5, r)), z0 - 5 - p[..., 2]); d = np.minimum(d, np.maximum(elip(p, (x0 + 4, 1, z0 - 4), (r + 1.5, r + .5, r)), z0 - 12 - p[..., 2]))
        if espinhos: d = une(d, cone(p, (x0 + 6, 1, z0 + 8), (x0 + 14, 1, z0 + 23), 3.6, .4), cone(p, (x0 + 12, 1, z0 + 3), (x0 + 25, 1, z0 + 11), 3.4, .4))
        return d
    w = esculpe('ombreiraL', o, (x0 - 16, -18, z0 - 16), (x0 + 30, 20, z0 + 27), .65, H(cor), 'bracoL', .72, 'couraca').grad(z0 - 12, z0 + 12, .7, 1.2); w.pinta(lambda V, C: mix(C, H(borda), ss(1.7, 1.0, np.abs(V[:, 2] - z0 + 4.2)))); w.prende('bracoL', 'peito', .4 * ss(z0 - 4, z0 + 8, w.V[:, 2])); return out + [w, w.espelha('ombreiraR', troca)]

def escudo(sk, cor, metal):
    x, y, z = sk.ombx + 8, sk.omby, sk.ombz - sk.bra - sk.ante - 4; q = lambda p: (p - v(x, y, z)) * v(1, .92, .92)
    f = lambda p: np.maximum(np.abs(np.linalg.norm(q(p) + v(34, 0, 0), axis=-1) - 38) - 1.6, np.hypot(q(p)[..., 1], q(p)[..., 2]) - 24)
    e = esculpe('escudo', f, (x - 14, y - 30, z - 30), (x + 9, y + 30, z + 30), .7, H(cor), 'maoL', .1, 'escudo')
    def pe(V, C):
        a = (V - v(x, y, z)) * v(1, .92, .92); r = np.hypot(a[:, 1], a[:, 2]); C = C * (.88 + .20 * (np.floor(a[:, 1] / 7) % 2))[:, None]; C = mix(C, H(metal), ss(19, 20, r)); C = mix(C, H(metal), ss(2.6, 1.8, np.abs(a[:, 2])) * (r < 21)); return C
    e.pinta(pe); u = esculpe('umbo', lambda p: elip(p, (x + 5, y, z), (6, 7.5, 7.5)), (x - 3, y - 9, z - 9), (x + 13, y + 9, z + 9), .55, H(metal), 'maoL', .75, 'umbo'); return [e, u]

def constroi(id):
    import mourning as m2
    if id in m2.CORES: CORES[id] = m2.CORES[id]; base.CORES[id] = m2.CORES[id]; TIRA[id] = m2.TIRA[id]
    m = base.heroi(id); c = base.CORES[id]; sk = m['sk']; fora = set(TIRA[id].split(',')); m['pecas'] = [p for p in m['pecas'] if p.nome not in fora]; m['panos'] = [p for p in m['panos'] if p.nome not in fora]; pc = m['pecas']
    if id == 'bandido': pc += capuz_alto(c)
    if id == 'bandido-arco': pc += capuz_alto(c, mascara=False)
    if id == 'bandido-escudo': pc += elmo(dict(c, metal='#8b8f9c')) + barba(c, .6) + placas(c, sk, '#7d8290', '#4a3a34') + escudo(sk, '#7a4630', '#9aa0ac')
    if id == 'npc-bram': pc += barba(c, .9) + [avental(sk, '#5a4034', '#33242a')]
    if id == 'npc-ilda': pc.append(avental(sk, '#ece2c6', '#c0564c'))
    if id == 'npc-tobin': pc += capuz_alto(c, mascara=False) + barba(c, .35)
    if id == 'npc-rowan': pc += elmo(dict(c, metal='#a9b4c2')) + placas(c, sk, '#a9b4c2', '#e0c06a')
    if id == 'cavaleiro':
        pc += elmo(c, fechado=True, chifres=True) + placas(c, sk, '#5a5666', '#c98a3a', 1.16, espinhos=True)
        ox, oy, oz = sk.ombx, sk.omby, sk.ombz; ze = oz - sk.bra; zw = ze - sk.ante
        g = esculpe('manoplaL', lambda p: sune(1.5, np.maximum(cone(p, (ox, oy, ze - 2), (ox, oy, zw), 8.2, 6.4), np.maximum(p[..., 2] - ze + 2, zw - p[..., 2])), toro(p, (ox, oy, ze - 5), 7.4, 2.0, 1.4)), (ox - 13, -13, zw - 3), (ox + 13, 15, ze + 3), .6, H('#5a5666'), 'antebL', .72, 'couraca').grad(zw, ze, .7, 1.15); pc += [g, g.espelha('manoplaR', troca)]
        for p in base.espada(sk, dict(c, ouro='#8a4a2a'), lam=84, larg=7.6, cor_lam='#8a8694'):
            if p.nome == 'lamina': p.pinta(lambda V, C: mix(C, H('#ff8a2e'), ss(1.5, .7, np.abs(V[:, 2] - (oz - sk.bra - sk.ante - sk.mao)) - .8 * (ruido(V, 5) > .1)) * (V[:, 1] < oy - 14)))
            m.setdefault('arma_', []).append(p)
        m['arma'] = m.pop('arma_')
    if id in m2.CORES: m2.veste(id, m, c, sk)
    if GENTE[id]['arma'] is None: m['arma'] = None
    m['sob'] = {k: a for k, a in m['sob'].items() if k not in fora and a not in fora}; return m
