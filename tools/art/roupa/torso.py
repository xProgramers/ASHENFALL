"""Armaduras de peito. Cada modelo tem um corte (gibão, cota, peitoral, casaco, couraça) e cada raridade um acabamento: veste, cinto, saia, ombreiras, joia e capa."""
import copy
import numpy as np
from base import *
from materiais import cor as M, Tema
H = hexc; PI = np.pi
# ---------------------------------------------------------------- utilitários
def racha(ps, f, cor, brilho, mat):
    """separa das peças a parte onde f(V) vale, com outra cor e outro material: orla nítida sem malha nova. No lado direito f recebe x espelhado"""
    out = []
    for q in ps:
        m = np.asarray(f(q.V * v(-1, 1, 1) if q.nome.endswith('R') else q.V), bool)[q.T].sum(1) > 1
        for sel, novo in ((~m, 0), (m, 1)):
            if not sel.any(): continue
            T = q.T[sel]; u, inv = np.unique(T, return_inverse=True); n = copy.copy(q); n.V, n.T, n.cor, n.brilho, n.w = q.V[u], inv.reshape(-1, 3).astype(np.int32), q.cor[u].copy(), q.brilho[u].copy(), q.w[u]
            if novo: n.nome = q.nome[:-1] + '_o' + q.nome[-1]; n.mat = mat; n.cor[:] = H(cor); n.brilho[:] = brilho
            out.append(n)
    return out
def L(*ls): return [q for l in ls for q in (l if isinstance(l, list) else [l])]
def gr(ps, z0, z1, k0=.78, k1=1.1, m=.05, esc=7): [q.grad(z0, z1, k0, k1, m, esc) for q in L(ps)]; return ps
def ysup(cx, z, esp=0, x=0., lado=-1):
    """y da superfície do tronco na frente (-1) ou nas costas (1)"""
    y = np.linspace(0, 24, 241) * lado; d = cx.tronco(np.stack([np.full_like(y, x), y, np.full_like(y, z)], -1).astype(F)) - esp; return float(y[np.argmax(d > 0)])
def sobre(cx, nome, esp, mask, cor, br=.1, mat=None, passo=.7, lo=(-32, -25, 82), hi=(32, 25, 150), base=None):
    """casca sobre o tronco, recortada por mask(x, y, z) < 0"""
    b = base or cx.tronco; return cx.no_tronco(nome, lambda p: np.maximum(b(p) - esp, mask(p[..., 0], p[..., 1], p[..., 2])), cor, br, mat, passo, lo, hi)
def quadril(cx): return lambda p: sune(3, cx.tronco(p), elip(p, (0, .5, 92), ((15.0, 10.9, 13) if not cx.fem else (14.8, 10.9, 13))))
def joia(cx, z, rx, rz, T, aro=2.2, cor=None, esp=2.5, orla=None, tom=5, redonda=False, sai=1.6):
    """pedra lapidada no peito, com aro"""
    y = ysup(cx, z, esp) - sai; g = cor or M(T.gema, 3.9 if T.r == 3 else 4.2); la = (lambda p, a, b: (np.hypot(p[..., 0] / a, (p[..., 2] - z) / b) - 1) * min(a, b)) if redonda else (lambda p, a, b: (np.abs(p[..., 0]) / a + np.abs(p[..., 2] - z) / b - 1) * min(a, b) * .8)
    lim = lambda a: ((-rx - 6, y - 6, z - rz - 7), (rx + 6, y + 7, z + rz + 7)); out = []
    if aro: out.append(cx.no_tronco('aro', lambda p: np.maximum(la(p, rx + aro, rz + aro * 1.35), np.abs(p[..., 1] - y - 2) - 3.6), orla or T.c('orla'), .75, 'aro', .5, *lim(0)))
    p_ = cx.no_tronco('olho_pedra', lambda p: np.maximum(la(p, rx, rz) + .35 * np.maximum(y - p[..., 1], 0), np.abs(p[..., 1] - y) - 3.4), g, .3, 'olho_pedra', .45, *lim(0))
    p_.pinta(lambda V, C: mix(C, H(M(T.gema, 6) if T.gema and not cor else '#ffffff'), .8 * ss(.35 * rz, .6 * rz, V[:, 2] - z - V[:, 0] * .8))); out.append(p_); return out
def dente(x, n, prof, fase=0.): return prof * (1 - np.abs(((x * n + fase) % 1) * 2 - 1))      # barra em bicos
dA = lambda u: (u * 2 * PI - 1.5 * PI + PI) % (2 * PI) - PI      # ângulo a partir da frente na saia e no manto
def camada(p, onde, cor, brilho, mat):
    """parte de um pano com outro material; vem antes do pano inteiro na lista (empate de profundidade: fica o primeiro)"""
    q = copy.copy(p); q.mat = q.nome = mat; c = np.broadcast_to(H(cor) if isinstance(cor, str) else cor, p.cor.shape); k = (p.cor.mean(1) / p.cor.mean())[:, None]; q.cor = np.clip(c * (k if isinstance(cor, str) else 1), 0, 1).astype(F); q.brilho = brilho
    fora = ~np.asarray(onde(p.uv), bool); q.some = fora if getattr(p, 'some', None) is None else fora | p.some; return q
def solta(p, f):
    """deforma a malha já simulada: f(V, N, uv) -> V"""
    g = p.malha; T = p.T
    def nova(X):
        V = g(X); a, b, c = (V[T[:, i]] for i in range(3)); n = np.cross(b - a, c - a); N = np.zeros_like(V)
        for i in range(3): np.add.at(N, T[:, i], n)
        return f(V, N / (np.linalg.norm(N, axis=1)[:, None] + 1e-9), p.uv)
    p.malha = nova; return p
# ---------------------------------------------------------------- partes
def corpo(cx, cor, br=.05, mat='veste', esp=.9, passo=.8):
    b = quadril(cx); return gr(cx.no_tronco('veste', lambda p: np.maximum(b(p) - esp, 84 - p[..., 2]), cor, br, mat, passo), 92, 134, .76, 1.1)
def mangas(cx, cor, cor2=None, br=.04, mat='manga', gorda=.9):
    """do ombro ao punho; fina embaixo para caber na luva"""
    q = cx.no_braco('manga', lambda p: np.maximum(cx.braco(p) - gorda + (gorda + 2.3) * ss(cx.ze + 1, cx.ze - 5, p[..., 2]) + .5 * np.sin(p[..., 2] * .8 + p[..., 1] * .25) * ss(cx.ze - 2, cx.ze + 4, p[..., 2]) * (br < .5), cx.zw - p[..., 2]), cor, br, mat, .75)
    gr(q, cx.zw, cx.oz, .78, 1.1)
    if cor2: q = racha(q, lambda V: np.abs(V[:, 2] - cx.ze + 1) < 2.2, cor2, .1, 'punho')
    return q
def gola(cx, cor, br, orla=None, alto=5., mat='gola', abre=.35):
    k = cx.k
    def f(p):
        x, y, z = p[..., 0], p[..., 1] - .5, p[..., 2] - 139; r = np.hypot(x, y * 1.05); return np.maximum(np.abs(r - (9.2 * k + abre * z)) - 1.3, np.maximum(-4 - z, z - alto - .25 * y))
    q = [cx.no_tronco('gola', f, cor, br, mat, .6, (-17, -17, 133), (17, 19, 151))]
    return racha(q, lambda V: V[:, 2] - 139 > alto + .25 * (V[:, 1] - .5) - 2.4, orla, .75, 'orla') if orla else q
def gorjal(cx, cor, br, orla=None, baixo=128., esp=2.6, bico=5., mat='gorjal', w=4.4, vao=0):
    """placa do pescoço aos ombros: esconde o alto da capa; bico para baixo na frente; vao: sem orla no meio do peito, onde fica a joia"""
    lim = lambda x, y: baixo - bico * np.maximum(1 - np.abs(x) / (13 * cx.k), 0) * np.where(y < 0, 1, .6)
    q = [gr(sobre(cx, 'gorjal', esp, lambda x, y, z: np.maximum(lim(x, y) - z, np.maximum(z - 141, np.abs(x) - 20 * cx.k)), cor, br, mat), baixo - 4, 140, .85, 1.08)]
    return racha(q, lambda V: (V[:, 2] < lim(V[:, 0], V[:, 1]) + w) & ((V[:, 1] > 0) | (np.abs(V[:, 0]) > vao * cx.k)), orla, .75, 'orla') if orla else q
def cinto(cx, T, cor, br=.14, fivela='ferro', z=100.5, esp=2.3, h=3.9, pedra=True, r=4.4):
    c = gr(sobre(cx, 'cinto', esp, lambda x, y, zz: np.abs(zz - z + .08 * np.abs(x)) - h, cor, br, base=quadril(cx), lo=(-24, -20, 92), hi=(24, 20, 109)), z - 4, z + 4, .82, 1.14); y = ysup(cx, z, esp)
    if not pedra:
        fv = cx.no_tronco('fivela', lambda p: np.maximum(caixa(p, (0, y, z), (4.8, 1.8, 4.6), 1), -caixa(p, (0, y, z), (2.0, 5, 1.8), .4)), M(fivela, 4.2), .7, 'fivela', .5, (-7, y - 5, z - 7), (7, y + 5, z + 7)); return [c, fv]
    return [c] + joia(cx, z, r - 1.4, r - 1.4, T, 2.4, esp=esp + .6, redonda=True)
def saia(cx, cor, fim=1., bicos=(0, 0.), orla=None, sob=None, mat='saia', br=.03, listra=.13, cor2=None, orla_em=None, abre=None, brs=None, rasga=0.):
    """saia da túnica. fim: comprimento (0 a 1); bicos (quantos, fundura); orla: cor da barra; sob: (cor, até onde a peça de cima vai): pano que sobra por baixo; abre: (cor, meia largura) fenda na frente"""
    n, pf = bicos
    def tinta(uv, V):
        a = uv[:, 0] * 2 * PI; w = uv[:, 1]; c = H(cor)[None] * (1.06 - .2 * w + listra * np.cos(a * 9) * ss(0, .4, w) + .05 * ruido(V, 6))[:, None]; return c
    def cai(uv):
        u, w = uv.T; lim = fim - dente(u, n, pf, .5) if n else np.full(len(u), fim)
        if rasga: lim = lim - rasga * np.array([.9, .3, .7, .1, .8, .4, 1, .2, .6])[(u * 9).astype(int) % 9] * .5 - dente(u, 9, rasga * .5)
        return w > lim
    p = cx.pano('saia', tinta, cai if fim < 1 or n or rasga else None, mat, br); p.mat = mat; C = [p]
    if sob:
        c2, ate = sob; cima = lambda uv: uv[:, 1] < ate; p.mat = 'forro'; p.cor = np.clip(p.cor / H(cor) * H(c2), 0, 1).astype(F); p.brilho = .03; C.insert(0, camada(p, cima, cor, br, mat))
        if orla: C.insert(0, camada(p, lambda uv: np.abs(uv[:, 1] - ate + .03) < .072, orla, .7, 'orla_s'))
    elif orla: lim = (lambda uv: uv[:, 1] > fim - .11 - (dente(uv[:, 0], n, pf, .5) if n else 0)); C.insert(0, camada(p, lim, orla, .7, 'orla_s'))
    if abre: C.insert(0, camada(p, lambda uv: np.abs(dA(uv[:, 0])) < abre[1] * (.35 + .9 * uv[:, 1]), abre[0], .03, 'fenda'))
    return C
def capa(cx, cor, fim=1., bicos=(0, 0.), orla=None, mat='capa', dob=.2, rasga=0., wo=.085, larga=1.28, lados=True):
    n, pf = bicos
    def lim(u):
        l = np.full(len(u), fim) - (dente(u, n, pf) if n else 0)
        if rasga: i = np.clip((u * 5).astype(int), 0, 4); l = l - rasga * np.array([.8, .35, .7, .15, 1])[i] * .45 - dente(u, 5, rasga * .55)
        return l
    def tinta(uv, V):
        u, w = uv.T; return H(cor)[None] * (1.1 - .24 * w + dob * np.cos(u * PI * 9 + 1.1 * np.sin(w * 4)) * ss(.05, .4, w) + .04 * ruido(V, 7))[:, None]
    p = cx.pano('capa', tinta, lambda uv: uv[:, 1] > lim(uv[:, 0]), mat); C = [p]
    if larga != 1: solta(p, lambda V, N, uv: V + (V - V.mean(0)) * np.array([larga - 1, 0, 0]) * uv[:, 1:])
    if orla: C.insert(0, camada(p, lambda uv: (uv[:, 1] > lim(uv[:, 0]) - wo) | (lados & (np.abs(uv[:, 0] - .5) > .455)), orla, .6, 'orla_c'))
    return C
def manto(cx, cor, fim=1., orla=None, mat='manto_', bicos=(0, 0.), dob=.14, wo=.16, br=.03):
    n, pf = bicos; lim = lambda uv: fim - (dente(uv[:, 0], n, pf, .5) if n else 0)
    def tinta(uv, V): a = uv[:, 0] * 2 * PI; w = uv[:, 1]; return H(cor)[None] * (1.12 - .16 * w + dob * np.cos(a * 9 + 3 * w) * ss(.2, .8, w))[:, None]
    p = cx.pano('manto', tinta, lambda uv: uv[:, 1] > lim(uv), mat, br); return ([camada(p, lambda uv: uv[:, 1] > lim(uv) - wo, orla, .6, 'orla_m')] if orla else []) + [p]
def ombreira(cx, cor, br, orla=None, n=2, R=11.5, desce=8.5, sobe=0., lisa=False, mat='ombro', w=4.4, cai=.28, passo=.7, r0=-7.):
    """lâminas em escama, da mais alta para a mais baixa; cada uma com a borda em outra cor; lisa: a de cima sem borda, para o chifre aparecer"""
    ox, oy, oz, k = cx.ox, cx.oy, cx.oz, cx.k; out = []
    orla_, n_ = orla, n
    for i in range(n)[::-1]:
        orla = None if lisa and i == 0 else orla_; zc = oz + sobe - 1 - desce * i; z0 = zc + r0; r = (R - 1.1 * i) * k; c = (ox + 1.6 - .2 * i, oy, zc)
        b = lambda q: z0 - cai * (q[..., 0] - ox) + .012 * (q[..., 1] - oy) ** 2
        f = lambda p: np.maximum(elip(p, c, (r, r * 1.04, 13 * k)) - (1.5 * ss(w + .6, w - .6, p[..., 2] - b(p)) if orla else 0), b(p) - p[..., 2])
        q = gr(cx.no_ombro(f'ombro{i}', f, cor, br, f'{mat}{i % 2}', passo), z0, zc + 9, .82, 1.1); out += racha(q, lambda V: V[:, 2] < b(V) + w, orla, .75, f'orla{i}') if orla else q
    return out
def chifre(cx, lista, cor, br=.3, mat='chifre', osso2=None):
    """pontas que saem da ombreira esquerda: (raiz, meio, ponta, raio, raio da ponta) relativos ao ombro"""
    o = np.array([cx.ox, cx.oy, cx.oz]); f = lambda p: une(*[mecha(p, o + a, o + b, o + c, r0, r1, 8, barriga=.05) for a, b, c, r0, r1 in lista])
    return [q.pinta(lambda V, C: C * (.82 + .3 * ss(cx.oz - 4, cx.oz + 16, V[:, 2]))[:, None]) for q in cx.no_ombro('chifre', f, cor, br, mat, .6, 34, 24, 19)]
def pontas3(cx, k=1., n=2):
    return [((4, 0, 3), (32, -1, -6), (25, -2, 16.5), 4.3 * k, 1.5), ((8, -3, -9), (27, -5, -17), (29, -6, -4), 3.8 * k, 1.5)][:n]
# ---------------------------------------------------------------- acabamento comum às raridades
def joias(cx, T, z=119, e=1.):
    """medalhão no peito, como no item"""
    if T.r == 2: return joia(cx, z, 5.8 * e, 7.4 * e, T, 2.6, sai=3)
    if T.r == 3: return joia(cx, z + (T.t != 5), 6.2 * e, 8 * e, T, 3.0, sai=3.4)
    return []
def cintura(cx, T, **k):
    if T.r == 0: return cinto(cx, T, M('couro' if T.t < 4 else 'couro2', 3.2), fivela='osso' if T.t == 5 else 'ferro', pedra=False, **k)
    return cinto(cx, T, (None, M('couro', 3.6), T.c('pano', 3.8), M('ouro', 3.7))[T.r], .7 if T.r == 3 else .12, r=4.4 + .5 * (T.r == 3), **k)

def gibao(cx, T):
    r = T.r; co = ('couro', 'couro', 'couro2', 'capa')[r]; c = M(co, (3.3, 4, 3.9, 3.7)[r]); c2 = M(co, (2.4, 3, 2.9, 2.8)[r]); o = T.c('orla', 4); k = cx.k; P = []
    P.append(corpo(cx, c2)); P += mangas(cx, (M('corda', 2.9), M('pano_v', 3.2), M('pano_a', 3.2), M('pano_r', 3))[r], None)
    zb = 105; g = sobre(cx, 'colete', 2.2, lambda x, y, z: np.maximum(zb - z, np.maximum(z - 137, np.where(y < 0, 1.5 - np.abs(x), -9))), c, .15); gr(g, 104, 134, .8, 1.1, .1, 5)
    g.pinta(lambda V, C: mix(C, H(c2), .8 * ss(.9, .4, np.abs(np.abs(V[:, 0]) - 10.5 * k + .12 * (V[:, 2] - 105))) * (V[:, 1] < 0))); P.append(g)
    if r < 2:      # cadarço
        P += [cx.no_tronco('cadarco', lambda p: une(*[cone(p, (-3.4, ysup(cx, z, 2.2) - .3, z - 1.4), (3.4, ysup(cx, z, 2.2) - .3, z + 1.4), 1.25, 1.25) for z in (109, 117, 125)]), M('corda', 4.2), .05, 'cadarco', .5, (-6, -20, 104), (6, -4, 130))]
    P += cintura(cx, T)
    if r == 0: P += saia(cx, M('couro', 2.9), .62, listra=.08) + ombreira(cx, c, .15, None, 1, 10.2, r0=-8, cai=.1) + gola(cx, c2, .1, None, 2)
    if r == 1: P += saia(cx, T.c('pano', 3.6), .95, (9, .17)) + ombreira(cx, c, .15, o, 1, 11, r0=-8, cai=.1) + gorjal(cx, c, .15, o, 131, 2.9, 4) + gola(cx, c2, .1, None, 2)
    if r == 2: P += saia(cx, c, 1, (9, .15), o, (T.c('pano', 3.8), .68)) + ombreira(cx, c, .2, o, 2, 11.5) + gorjal(cx, c, .2, o, 131, 2.9, 2, vao=40) + gola(cx, c, .2, o, 5)
    if r == 3: P += saia(cx, c, 1, (9, .2), o, (T.c('pano', 3.4), .62)) + ombreira(cx, c, .2, o, 2, 12.4, lisa=True) + gorjal(cx, c, .2, o, 131, 2.9, 2, vao=40) + gola(cx, c, .2, o, 6) + chifre(cx, pontas3(cx, 1.1, 1), o, .5) + capa(cx, T.c('pano', 3.4), .97, (5, .1), larga=1.35)
    return P + joias(cx, T)
def elos(V, esc=1.):      # anéis: fiadas alternadas, grandes o bastante para o pixel
    a = np.arctan2(V[:, 1], V[:, 0]) * (11 if esc == 1 else 6); i = np.floor(V[:, 2] / 4.6); return ss(-.25, .25, np.sin(a + i * PI))
def cota(cx, T):
    r = T.r; m = T.metal; tm = (3, 3.2, 2.9, 3.9)[r]; me = 'ferro' if r == 3 else m; tm = 3 if r == 3 else tm; c = M(me, tm); cs = M(me, tm - 1.3); o = T.c('orla', 4); P = []
    b = corpo(cx, c, .3, 'malha', 1.6); b.pinta(lambda V, C: mix(C, H(cs), .8 * elos(V))); P.append(b); q = mangas(cx, c, None, .3, 'malha_m', 1.3); [x.pinta(lambda V, C: mix(C, H(cs), .8 * elos(V - v(np.sign(V[0, 0]) * cx.ox, cx.oy, 0), .5))) for x in q]; P += q
    P += cintura(cx, T); ms = lambda ps: [p.__setattr__('cor', mix(p.cor, H(cs), .7 * ((np.floor(p.uv[:, 0] * 30) + np.floor(p.uv[:, 1] * 8)) % 2)).astype(F)) for p in ps if p.mat == 'saia'] and ps or ps
    if r == 0: P += ms(saia(cx, c, .72, listra=.05, br=.3)) + ombreira(cx, M('ferro', 3.9), .65, None, 1, 10.4, r0=-7, cai=.1) + gorjal(cx, M('couro', 3.2), .1, None, 133, 2.6, 2) + gola(cx, M('couro', 3), .1, None, 2)
    if r == 1: P += ms(saia(cx, c, 1, (9, .15), o, (T.c('pano', 3.6), .66), br=.3)) + ombreira(cx, M(m, 3.8), .7, o, 2, 10.8) + gorjal(cx, c, .3, o, 131, 2.9, 4) + gola(cx, c, .3, None, 2)
    if r == 2: P += ms(saia(cx, c, 1, (9, .15), o, (T.c('pano', 3.8), .66), br=.3)) + ombreira(cx, M(m, 3.4), .75, o, 3, 11.8, 7.5) + gorjal(cx, c, .3, o, 131, 2.9, 2, vao=40) + gola(cx, M(m, 3.4), .7, o, 5)
    if r == 3: P += ms(saia(cx, c, 1, (9, .2), o, (T.c('pano', 3.4), .62), br=.3)) + ombreira(cx, M(m, 3.8), .6, o, 3, 12.4, 7.5, lisa=True) + gorjal(cx, c, .3, o, 131, 2.9, 2, vao=40) + gola(cx, M(m, 3.8), .6, o, 6) + chifre(cx, pontas3(cx), o, .5) + capa(cx, T.c('pano', 3.4), .97, (5, .1), larga=1.35)
    if r == 2:      # tabardo azul sobre a malha
        a = T.c('pano', 3.8); tb = sobre(cx, 'tabardo', 2.5, lambda x, y, z: np.maximum(104 - z, np.maximum(z - 135, np.abs(x) - 10 * cx.k)), a, .04); P += racha([tb], lambda V: (np.abs(V[:, 0]) > 5.9 * cx.k) & (V[:, 1] > 0), o, .7, 'orla_t')
        sa = next(p for p in P if p.nome == 'saia' or getattr(p, 'molde', '') == 'saia'); P.insert(0, camada(sa, lambda uv: np.abs(np.abs(dA(uv[:, 0])) - PI / 2) > PI / 2 - .5, a, .03, 'tabardo_s'))
    return P + joias(cx, T)
def peitoral(cx, T):
    r = T.r; m = T.metal; c = M(m, (3.5, 3.7, 3.3, 3.5)[r]); cs = M(m, (2.4, 2.6, 2.4, 2.4)[r]); o = T.c('orla', 4); P = []
    P.append(corpo(cx, (M('couro', 2.6), M('pano_v', 2.8), M('pano_a', 2.9), M('pano_r', 2.7))[r])); P += mangas(cx, c, None, .7, 'aco_m', 1.2)
    P = racha(P, lambda V: (np.abs(V[:, 2] - cx.ze) < 3.4) & (np.abs(V[:, 0]) > cx.ox - 9), cs, .6, 'cotov') if r == 0 else P
    g = sobre(cx, 'couraca', 2.6, lambda x, y, z: np.maximum(104.5 - z, np.maximum(z - 137, np.abs(x) - 17.5 * cx.k)), c, .75, base=lambda p: cx.tronco(p) - 1.6 * np.exp(-(p[..., 0] / 5) ** 2) * (p[..., 1] < 0) * ss(104, 116, p[..., 2])); gr(g, 104, 134, .82, 1.1, .03)
    g.pinta(lambda V, C: mix(C, H(cs), .85 * ss(1.5, .9, np.abs(V[:, 2] - 112 - .045 * (np.abs(V[:, 0]) - 9) ** 2)) * (V[:, 1] < 0))) if r < 2 else 0; P.append(g); P += cintura(cx, T)
    pl = lambda ps: [p.__setattr__('cor', mix(p.cor, H(cs), .9 * ss(.16, .1, np.abs(((p.uv[:, 0] * 12) % 1) - .5))).astype(F)) for p in ps if p.mat == 'saia'] and ps or ps
    if r == 0: P += pl(saia(cx, c, .7, listra=.0, br=.65)) + ombreira(cx, c, .75, None, 2, 11.4) + gorjal(cx, c, .75, None, 131, 3, 3) + gola(cx, c, .75, None, 3)
    if r == 1: P += pl(saia(cx, c, 1, (9, .15), o, (T.c('pano', 3.6), .66), br=.65, listra=0)) + ombreira(cx, c, .75, o, 2, 12) + gorjal(cx, c, .75, o, 131, 3.2, 4) + gola(cx, c, .75, None, 4)
    if r == 2: P += pl(saia(cx, c, 1, (9, .15), o, (T.c('pano', 3.8), .66), br=.65, listra=0)) + ombreira(cx, c, .75, o, 3, 12.8, 7.5) + gorjal(cx, c, .75, o, 131, 3.2, 2, vao=40) + gola(cx, c, .75, o, 6) + capa(cx, T.c('pano', 3.6), 1, (0, 0), o)
    if r == 3: P += pl(saia(cx, c, 1, (9, .2), o, (T.c('pano', 3.4), .62), br=.65, listra=0)) + ombreira(cx, c, .75, o, 3, 13.4, 7.5, lisa=True) + gorjal(cx, c, .75, o, 131, 3.2, 2, vao=40) + gola(cx, c, .75, o, 7) + chifre(cx, pontas3(cx, 1.1), o, .5) + capa(cx, T.c('pano', 3.4), 1, larga=1.35, orla=o)
    return P + joias(cx, T)
def casaco(cx, T):
    r = T.r; c = M('cera', (3.2, 3.6, 3.9, 3.8)[r]); c2 = M('cera', (2.2, 2.6, 2.8, 2.7)[r]); o = T.c('orla', 4); P = []
    b = corpo(cx, c, .15, 'casaco', 1.8); b.pinta(lambda V, C: mix(C, H(c2), ss(1.6, 1.1, np.abs(V[:, 0])) * (V[:, 1] < 0))); P.append(b); P += mangas(cx, c, None, .14, 'casaco_m', 1.5); P += cintura(cx, T)
    bt = [cx.no_tronco('botao', lambda p: une(*[esfera(p, (4.6, ysup(cx, z, 1.8, 4.6), z), 1.9) for z in (109, 117.5, 126)]), M('osso', 4) if r == 0 else o, .5, 'botao', .5, (1, -20, 105), (8, -5, 130))] if r < 2 else []; P += bt
    f = [None, T.c('pano', 3.5), T.c('pano', 3.9), T.c('pano', 3.6)][r] or M('couro2', 2.2)
    P += saia(cx, c, 1, orla=o if r else None, br=.12, abre=(f, .42)) + gola(cx, c, .15, o if r > 1 else None, 5 + r)
    if r == 0: P += manto(cx, c, .8) + capa(cx, c, .62, dob=.1); P += [sobre(cx, 'tira', 3, lambda x, y, z: np.abs(z - 116 - .62 * x) - 2, M('corda', 3.7), .1)]
    if r == 1: P += manto(cx, c, .9, o) + capa(cx, c, .66, orla=None, dob=.1)
    if r == 2: P += manto(cx, c, .9, o) + capa(cx, c, .8, orla=o, dob=.12) + ombreira(cx, c, .2, o, 1, 13, sobe=2)
    if r == 3: P += manto(cx, c, .9, o) + capa(cx, T.c('pano', 3.4), .97, (5, .1), larga=1.35, orla=o) + ombreira(cx, c, .2, o, 2, 13.4, sobe=2, lisa=True) + chifre(cx, pontas3(cx, 1.1, 1), o, .5)
    return P + joias(cx, T)
def costelas(cx, cor, zs=(97, 105.6, 114.2, 122.8), esp=3.6, h=1.9, br=.2, mat='osso', topo=133):
    """costelas grossas que abraçam o tronco, com esterno e espinha; zs em altura de tela (z - .82|y|), para cada uma cair numa fiada de pixels"""
    k = cx.k
    def f(p):
        x, y, z = p[..., 0], p[..., 1], p[..., 2]; ax = np.abs(x); d = cx.tronco(p); s = np.abs(d - esp + 1.6) - 1.5; cv = lambda q: z - .82 * np.abs(y) - q + .05 * np.maximum(ax - 8 * k, 0) ** 2
        r = np.maximum(np.min([np.abs(cv(q)) for q in zs], 0) - h, np.maximum(s, 102 - z)); es = np.maximum(s, np.maximum(ax - 2, np.maximum(102 - z, z - topo))); return np.minimum(r, es)
    return gr(cx.no_tronco('costela', f, cor, br, mat, .6, (-26, -24, 99), (26, 22, topo + 2)), 100, 130, .86, 1.1)
def funebre(cx, T):
    r = T.r; c = M('negro', (3.4, 3.7, 3.8, 3.8)[r]); c2 = M('negro', 2.2); o = T.c('orla', 4); os_ = M('osso', (3.6, 4, 4.1, 4.2)[r]); P = []
    P.append(corpo(cx, c2, .1)); P += mangas(cx, M('negro', 3), None, .1); P.append(costelas(cx, os_, topo=133)); P += cintura(cx, T)
    ch = [((6, 0, 4), (19, -1, 3), (20, -2, 17), 3.9, 1.4)]
    if r == 0: P += saia(cx, M('veu', 2.9), .9, rasga=.35) + ombreira(cx, c, .35, None, 1, 11) + gorjal(cx, c, .3, None, 132, 2.9, 2) + gola(cx, c, .3, None, 3) + chifre(cx, ch, os_)
    if r == 1: P += saia(cx, T.c('pano', 3.6), .98, (9, .22)) + ombreira(cx, c, .5, o, 2, 11.4) + gorjal(cx, c, .4, o, 132, 2.9, 2) + gola(cx, c, .3, None, 3) + chifre(cx, ch, os_)
    if r == 2: P += saia(cx, c, 1, (9, .15), o, (T.c('pano', 3.8), .68)) + ombreira(cx, c, .65, o, 3, 12, 7.5) + gorjal(cx, c, .6, o, 131, 3, 2, vao=40) + gola(cx, c, .6, o, 5) + capa(cx, T.c('pano', 3.2), .8, rasga=.3)
    if r == 3: P += saia(cx, c, 1, (9, .2), o, (T.c('pano', 3.4), .62)) + ombreira(cx, c, .65, o, 3, 12.6, 7.5, lisa=True) + gorjal(cx, c, .6, o, 131, 3, 2, vao=40) + gola(cx, c, .6, o, 7) + chifre(cx, pontas3(cx, 1.1)[:1], os_) + chifre(cx, pontas3(cx, 1.1)[1:], o, .5, 'chifre2') + capa(cx, T.c('pano', 3.3), 1, rasga=.3, larga=1.35)
    return P + (joia(cx, 121, 4.6 + .6 * (r == 3), 6.4 + r - 2, T, 0, sai=3.2) if r > 1 else [])
CORTE = [gibao, cota, peitoral, casaco, funebre]
def torso(cx, t, r): return CORTE[t - 1](cx, Tema(t, r))
PECAS = {'torso': torso}
# ---------------------------------------------------------------- lendários
def esponja(cx, cor, R=17., z=137.5, r=5.2, mat='pelo', cor2=None):
    """gola de pelo em tufos, grossa nos ombros e nas costas"""
    k = cx.k
    def f(p):
        a = np.arctan2(p[..., 1], p[..., 0]); t = .5 + .5 * np.sin(a * 11 + p[..., 2] * .35); return toro(p, (0, 1.6, z), R * k, r, 1.25, (0, .22, 1), (1.22, .86)) - 1.8 * t * ss(z + 5, z - 5, p[..., 2]) + 1.4 * (1 - np.sin(a)) * ss(8, -2, p[..., 1])
    q = cx.no_tronco('pelo', f, cor, .08, mat, .75, (-38, -26, z - 15), (38, 30, 151)); return q.pinta(lambda V, C: mix(C, H(cor2 or cor) * (1 if cor2 else .6), .8 * ss(.1, .8, np.sin(np.arctan2(V[:, 1], V[:, 0]) * 11 + V[:, 2] * .35 + PI)))[:])
def caveiras(cx):
    """um crânio em cada ombro, olhos acesos"""
    c = np.array([cx.ox + 7, -4, cx.oz + 4.]); R = nzv((.25, -.9, 0)); S = np.array([-R[1], R[0], 0]); e = 1 if not cx.fem else .92
    P_ = lambda a, b, h: tuple(c + (S * a + R * b + np.array([0, 0, h])) * e)
    olho = lambda p, r: np.minimum(esfera(p, P_(4.6, 6.4, 5), r), esfera(p, P_(-4.6, 6.4, 5), r))
    f = lambda p: np.maximum(sune(3, esfera(p, P_(0, 0, 2), 9 * e), caixa(p, P_(0, 3.8, -6.4), (4.4 * e,) * 3, 3)), -olho(p, 3.3 * e)); q = gr(cx.no_ombro('caveira', f, M('osso', 3.2), .1, 'osso_c', .6, 26), cx.oz - 8, cx.oz + 12, .78, 1.12)
    return q + cx.no_ombro('brasa', lambda p: olho(p, 2.5 * e), M('alma', 4.3), .1, 'olho_alma', .55, 26)
def casca_do_rei(cx):
    k = cx.k; al, os_, ou = M('alma', 4), M('osso', 4.2), M('ouro', 4); P = []
    b = corpo(cx, M('negro', 2.3), .1); P.append(b)
    nuc = sobre(cx, 'nucleo', 1.3, lambda x, y, z: np.maximum(np.maximum(y + 2, 104 - z), np.abs(x) - 12 * k), al, .1, 'olho_nucleo'); nuc.pinta(lambda V, C: mix(C, H(M('alma', 2.2)), ss(5 * k, 11 * k, np.abs(V[:, 0])))); P.append(nuc)
    P += mangas(cx, M('negro', 3.2), None, .2) + [costelas(cx, os_, esp=4, h=1.9, topo=134)] + ombreira(cx, M('negro', 3.6), .3, None, 2, 12.5, 8)
    P += [esponja(cx, M('negro', 3.3), cor2=M('negro', 4.6))] + caveiras(cx) + chifre(cx, [((8, 2, 4), (29, 1, 1), (24, 0, 16.5), 3.8, 1.4), ((9, 1, -6), (27, -1, -14), (30, -2, -2), 3.4, 1.4)], os_)
    def coroa(p):      # a coroa do rei morto, caída no pescoço: pontas atrás e dos lados, baixa na frente
        x, y, z = p[..., 0], p[..., 1] - 2, p[..., 2] - 141.5; r = np.hypot(x * .9, y * 1.02); a = np.arctan2(y, x); alto = 1.5 + ss(-6, 4, y) * (1.5 + 7 * np.abs(((a / (2 * PI) * 9 + .25) % 1) * 2 - 1) ** 1.2); return np.maximum(np.abs(r - 17.4 * k - .25 * z) - 1.8, np.maximum(-3.5 - z, z - alto)) * .8
    P.append(cx.no_tronco('coroa', coroa, ou, .75, 'coroa', .55, (-27, -22, 136), (27, 27, 152)))
    P += cinto(cx, Tema(5, 3), M('ouro', 3.7), .7, pedra=False)[:1] + joia(cx, 100.5, 3.6, 3.6, Tema(5, 3), 2.4, M('alma', 4.6), 3, ou, redonda=True)
    verm = M('pano_s', 2.4); return P + saia(cx, verm, 1, rasga=.4) + capa(cx, verm, 1.01, rasga=.34, larga=1.45, dob=.24)
def manto_da_carpideira(cx):
    k = cx.k; rx, ve, pr, la = M('pano_r', 2.9), M('veu', 3.3), M('prata', 3.8), M('lagrima', 4.6); T = Tema(4, 2); P = [corpo(cx, rx)]
    mg = cx.no_braco('manga', lambda p: np.maximum(np.maximum(sune(4, cx.braco(p) - 1, cone(p, (cx.ox, cx.oy, cx.ze + 3), (cx.ox + 1, cx.oy + 1.5, cx.ze - 9), 7 * k, 10.5 * k)), cx.zw - p[..., 2]), np.where(p[..., 2] < cx.ze - 8, cx.braco(p) + 1.1, -9)), rx, .03, 'manga', .7); P += racha(gr(mg, cx.zw, cx.oz, .74, 1.1), lambda V: np.abs(V[:, 2] - cx.ze + 6.5) < 2.3, pr, .6, 'punho')
    s = saia(cx, rx, 1, (9, .14), None, listra=.2); s[0].nome = 'vestido'; [solta(p, lambda V, N, uv: V + np.c_[V[:, :2] - V[:, :2].mean(0), 0 * V[:, 2]] * (.16 * uv[:, 1:]) - np.array([0, 0, 15.]) * uv[:, 1:]) for p in s]; P += s
    c = capa(cx, rx, 1.02, (7, .12), None, dob=.26, larga=1.65); gota = camada(c[-1], lambda uv: (np.abs(((uv[:, 0] * 5) % 1) - .5) < .17) & (uv[:, 1] > .2) & (uv[:, 1] < .31), la, .3, 'olho_gota'); P += [gota] + c
    P += manto(cx, ve, 1, pr, wo=.2, dob=.2)
    cap = lambda p: sune(2.5, toro(p, (0, 3, 140.5), 12.4 * k, 4.4, 1.1, (0, .28, 1), (1.12, 1)), elip(p, (0, 15, 138), (11 * k, 7.5, 9.5))) + .5 * np.sin(p[..., 2] * 1.1 + p[..., 0] * .3); P.append(gr(cx.no_tronco('capuz_luto', cap, ve, .05, 'veu', .75, (-26, -20, 124), (26, 28, 150.5)), 130, 148, .72, 1.16))
    P.append(cx.no_tronco('gotas', lambda p: une(*[sune(1, esfera(p, (x * k, -15.6 + .018 * x * x, z), 2.3), cone(p, (x * k, -15.6 + .018 * x * x, z), (x * k, -14.6 + .018 * x * x, z + 6), 1.9, .9)) for x, z in ((-16, 121), (16, 121), (-10, 113), (10, 113))]), la, .4, 'olho_gota2', .5, (-20, -20, 109), (20, -5, 129)))
    P += cinto(cx, T, M('veu', 2.6), .1, pedra=False)[:1] + joia(cx, 121, 6, 8.6, T, 2.8, la, 3, pr, sai=4); return P
LENDARIOS = {'casca-do-rei': casca_do_rei, 'manto-da-carpideira': manto_da_carpideira}
