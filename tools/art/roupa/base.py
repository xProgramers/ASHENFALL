"""O que todo autor de peça usa: medidas do corpo, superfícies de apoio e a roupa de viajante separada por lugar."""
import copy
import numpy as np
from escultura import *
from pano import Pano
from modelos import troca, nzv, encolhe
from motor import modelo, Malha

LUGARES = ('cabeca', 'elmo', 'torso', 'maos', 'pernas', 'pes')      # folhas; cabeca é só o rosto, sempre presente
PADRAO = dict(cabeca=('rosto',), elmo=('testeira', 'cabelo', 'tranca'), maos=('bracel', 'mao'), pernas=('calca',), pes=('bota', 'cano'),
              torso=('tunica', 'peitoral', 'correia', 'fivela', 'cinto', 'ponta', 'bolsa', 'pergaminho', 'alca', 'saquinho', 'manga', 'ombro', 'gola', 'capuz', 'broche', 'saia', 'capa', 'manto'))
CORES = dict(elmo=40, torso=48, maos=28, pernas=28, pes=28, cabeca=32)      # cores por folha

class Corpo:
    """Medidas em repouso (braços caídos, frente = -Y, cima = +Z, esquerda do personagem = +X; 1 unidade ~ 1/3 de pixel do quadro).
    fem, k (largura do tronco: 1 ou .87), sk; ombro L em (ox, oy, oz), cotovelo ze, punho zw; quadril hx, joelho hj, topo da bota zt; cabeça centrada em (0, 1, hz)."""
    def __init__(s, id):
        m = modelo(id); s.id, s.m, s.sk = id, m, m['sk']; s.fem = id == 'hero-f'; s.k = .87 if s.fem else 1
        s.ox, s.oy, s.oz = s.sk.ombx, s.sk.omby, s.sk.ombz; s.ze = s.oz - s.sk.bra; s.zw = s.ze - s.sk.ante
        s.hx, s.hj, s.zt, s.hz, s.kp = s.sk.hipx, s.sk.hipz - s.sk.coxa, 37, 161., (1 if not s.fem else .93)
    def padrao(s, lugar=None, *nomes):
        """cópias das peças de viajante de um lugar, ou só das que começam com os nomes dados"""
        pref = nomes or PADRAO[lugar]; return [copy.copy(p) for p in s.m['pecas'] + s.m['panos'] if p.nome.startswith(pref) and not (lugar is None and p.nome == '')]
    # ---- superfícies (campos de distância em repouso; some uma espessura: cx.tronco(p) - 2)
    def tronco(s, p):
        if not s.fem:
            d = sune(9, elip(p, (0, .5, 123.5), (17.6, 11.8, 16)), elip(p, (0, 0, 102), (13.6, 9.8, 16)))
            d = sune(5, d, cone(p, (-14, 1, 133), (14, 1, 133), 6.6, 6.6)); return sune(5, d, cone(p, (0, 1, 131), (0, 1, 141), 9, 7))
        d = sune(9, elip(p, (0, .8, 124), (14.8, 10.2, 15)), elip(p, (0, 0, 108), (10.8, 8.4, 12)), elip(p, (0, .5, 95), (14.8, 10.8, 9.5)))
        d = sune(4, d, elip(p, (5.2, -6.6, 122.5), (5.6, 5, 5.6)), elip(p, (-5.2, -6.6, 122.5), (5.6, 5, 5.6)))
        d = sune(5, d, cone(p, (-12, 1, 132.5), (12, 1, 132.5), 5.6, 5.6)); return sune(5, d, cone(p, (0, 1, 131), (0, 1, 140), 7.2, 5.8))
    def braco(s, p):
        """braço esquerdo, do ombro ao punho"""
        ox, oy, oz, ze, zw, k = s.ox, s.oy, s.oz, s.ze, s.zw, s.k
        return sune(4, cone(p, (ox, oy, oz - 5), (ox, oy, ze), 6.8 * k, 6.2 * k), cone(p, (ox, oy, ze), (ox, oy, zw), 6.7 * k, 5.0 * k))
    def perna(s, p):
        """perna esquerda, do quadril ao tornozelo"""
        hx, hj, k = s.hx, s.hj, s.kp; return sune(5, cone(p, (hx, 0, 90), (hx, 0, hj + 2), 8.6, 6.4 * k), cone(p, (hx, 0, hj + 2), (hx, .5, 12), 6.8 * k, 5.4 * k))
    def pe(s, p):
        """bota esquerda lisa, da sola ao cano zt"""
        hx, zt, k = s.hx, s.zt, s.kp; d = sune(3, cone(p, (hx, .8, zt), (hx, .5, 12), 7.0 * k, 5.4 * k), cone(p, (hx, 2.5, 6.2), (hx, -9, 5.0), 5.8, 5.3), elip(p, (hx, -12.6, 5.0), (6.1, 7.2, 5.2))); return np.maximum(np.maximum(d, -p[..., 2]), p[..., 2] - zt)
    def cranio(s, p):
        """cabeça lisa com folga para o cabelo; antes do encolhimento (ver na_cabeca)"""
        return elip(p, (0, 2.4, s.hz + 4), (16.6, 17.8, 17))
    # ---- esculpir e prender
    def no_tronco(s, nome, f, cor, brilho=.1, mat=None, passo=.65, lo=(-34, -26, 78), hi=(34, 28, 150)):
        """campo f preso ao tronco (quadril -> peito)"""
        q = esculpe(nome, f, lo, hi, passo, hexc(cor), 'pelvis', brilho, mat or nome); q.prende('pelvis', 'peito', ss(100, 119, q.V[:, 2])); return q
    def no_braco(s, nome, f, cor, brilho=.1, mat=None, passo=.6, folga=14, z0=None, z1=None, par=True):
        """campo do braço ESQUERDO, dobrando no cotovelo; devolve os dois lados"""
        q = esculpe(nome + 'L', f, (s.ox - folga, s.oy - folga, (z0 or s.zw) - 3), (s.ox + folga, s.oy + folga, (z1 or s.oz + 12) + 3), passo, hexc(cor), 'bracoL', brilho, mat or nome); q.prende('bracoL', 'antebL', ss(s.ze + 5, s.ze - 5, q.V[:, 2])); return s.par(q) if par else [q]
    def no_ombro(s, nome, f, cor, brilho=.1, mat=None, passo=.65, folga=22, baixo=26, alto=24):
        """ombreira ESQUERDA: segue o braço, com um pouco do peito no alto"""
        q = esculpe(nome + 'L', f, (s.ox - 16, s.oy - folga, s.oz - baixo), (s.ox + folga, s.oy + folga, s.oz + alto), passo, hexc(cor), 'bracoL', brilho, mat or nome); q.prende('bracoL', 'peito', .35 + .25 * ss(s.oz - 4, s.oz + 10, q.V[:, 2])); return s.par(q)
    def na_perna(s, nome, f, cor, brilho=.1, mat=None, passo=.7, folga=16, z0=8, z1=100):
        """campo da perna ESQUERDA, dobrando no joelho"""
        q = esculpe(nome + 'L', f, (s.hx - folga, -folga, z0), (s.hx + folga, folga, z1), passo, hexc(cor), 'coxaL', brilho, mat or nome); q.prende('coxaL', 'canelaL', ss(s.hj + 6, s.hj - 6, q.V[:, 2])); return s.par(q)
    def no_pe(s, nome, f, cor, brilho=.1, mat=None, passo=.6, lo=None, hi=None):
        """campo do pé ESQUERDO, dobrando no tornozelo"""
        q = esculpe(nome + 'L', f, lo or (s.hx - 15, -28, -1), hi or (s.hx + 15, 18, 52), passo, hexc(cor), 'peL', brilho, mat or nome); q.prende('peL', 'canelaL', ss(6, 14, q.V[:, 2])); return s.par(q)
    def na_mao(s, nome, f, cor, lado, brilho=.1, mat=None, passo=.5, folga=13):
        """campo preso a uma mão ('L' aberta, 'R' fechada no cabo da arma); centro em (±ox, oy, zw - 6)"""
        x = s.ox if lado == 'L' else -s.ox; return [esculpe(nome + lado, f, (x - folga, s.oy - folga, s.zw - 22), (x + folga, s.oy + folga, s.zw + 6), passo, hexc(cor), 'mao' + lado, brilho, mat or nome)]
    def na_cabeca(s, pecas):
        """encolhe o que foi esculpido em volta de (0, 1, hz = 161) para o tamanho da cabeça do herói; use em toda peça de cabeça própria (o padrão já vem encolhido)"""
        encolhe(pecas, (0, 1, 143), .80 if not s.fem else .79); return pecas
    def par(s, q):
        """a peça da esquerda e o espelho dela"""
        r = q.espelha(q.nome[:-1] + 'R', troca); r.mat = q.mat; return [q, r]
    # ---- panos: o movimento já está simulado; troque a cor e, se quiser, recorte
    def pano(s, molde, cor, corta=None, nome=None, brilho=None):
        """molde: 'saia' (túnica, anel), 'capa' (costas), 'manto' (sobre os ombros, anel) ou 'tranca' (só hero-f).
        cor(uv, V) -> cores; uv[:,0] dá a volta (ou a largura da capa), uv[:,1] desce de 0 a 1. corta(uv) -> True onde o pano some (barra rasgada, abertura, capa curta)."""
        p = copy.copy(next(q for q in s.m['panos'] if q.nome == molde)); p.molde = molde; p.nome = p.mat = nome or molde + '_novo'; p.cor = np.clip(cor(p.uv, p.Vrest), 0, 1).astype(F)
        if brilho is not None: p.brilho = brilho
        if corta is not None: p.some = np.asarray(corta(p.uv), bool)
        return p

_mq = {}
def vol(p):
    """volume com sinal: diz se os triângulos olham para fora"""
    a, b, c = (p.V[p.T[:, i]].astype(float) - p.V.mean(0) for i in range(3)); return np.einsum('ij,ij->', a, np.cross(b, c))
def manequim(id, cabelo=True):
    """corpo que só faz sombra sobre as peças de cima; 1,4 por dentro da pele. Sem o cabelo para os elmos, que são menores que ele"""
    if (id, cabelo) not in _mq:
        cx = Corpo(id); ps = [copy.copy(p) for p in cx.padrao(None, 'rosto', 'tunica', 'manga', 'mao', *(['cabelo'] if cabelo else []))]; ps = [p for p in ps if p.nome != 'manto']
        for p in ps:
            a, b, c = (p.V[p.T[:, i]] for i in range(3)); n = np.cross(b - a, c - a); N = np.zeros_like(p.V)
            for i in range(3): np.add.at(N, p.T[:, i], n)
            p.V = (p.V - 1.4 * np.sign(vol(p)) * N / (np.linalg.norm(N, axis=1)[:, None] + 1e-9)).astype(F)
        _mq[id, cabelo] = Malha(id, [ps])
    return _mq[id, cabelo]
