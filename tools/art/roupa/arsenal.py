"""As armas como elas são na mochila, com volume, na mão do herói.
Cada desenho de tools/itens (modelo, acabamento ou lendário) é feito de formas com largura de borda e material: aqui cada forma ganha espessura e vai para o espaço da mão
(punho na origem, ponta para -Y, antebraço vindo de +Z). O livro, que na mochila está fechado, é esculpido aberto com os mesmos materiais."""
import importlib, math, os, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
import motor, materiais
import armas as antigas
from escultura import esculpe, hexc, mix, ss, v as vet, caixa, esfera, cone, une, sune, mecha
TIPOS = dict(espada='sword', arco='bow', cajado='staff', adagas='dagger', martelo='hammer', besta='crossbow', lanca='spear', livro='book')
LENDARIO = {'brasa-faminta': 'espada', 'ultimo-suspiro': 'adagas', 'sino-de-cinzas': 'martelo', 'ultimo-da-fileira': 'lanca', 'ultimo-horizonte': 'arco', 'portao-partido': 'besta', 'sede-do-santuario': 'cajado', 'livro-sem-nome': 'livro', 'presa-da-viuva': 'adagas', 'lagrima-de-morvana': 'cajado'}
LUZ = {'gema_v', 'gema_a', 'gema_r', 'brasa', 'ambar', 'lagrima', 'alma', 'rubi'}      # o que brilha fica num tom de cor cheia, sem chegar ao branco
def tinta(mat, tom): return hexc(materiais.cor(mat, float(np.clip(3.5 + 2.2 * tom, 2.6, 4.5) if mat in LUZ else np.clip(3.45 + 5 * tom, .6, 5))))
def nomes(arma): return [f'arma-{TIPOS[arma]}-{t}{r}' for t in range(1, 6) for r in 'abcd'] + [l for l, a in LENDARIO.items() if a == arma]

def _itens():
    """os módulos da mochila têm nomes iguais aos daqui: entram por uma porta à parte, com um Peca que só anota as formas"""
    N = ('forja', 'armas', 'armaduras', 'lendarios'); fora = {k: sys.modules.pop(k, None) for k in N}; d = os.path.join(motor.AQUI, '../../itens'); sys.path.insert(0, d)
    try: m = {k: importlib.import_module(k) for k in N}
    finally:
        sys.path.remove(d); [sys.modules.pop(k, None) for k in N]; sys.modules.update({k: x for k, x in fora.items() if x})
    P = m['forja'].Peca
    def forma(s, mat, polis, bisel=1.6, alto=1., tom=0., perfil='redondo', furos=(), sombra=1., **_):
        if isinstance(polis[0][0], (int, float, np.floating)): polis = [polis]
        s.cam.append(dict(mat=mat, p=[np.array(q, float) for q in polis], furos=[np.array(q, float) for q in furos], b=max(bisel, .2), alto=alto, tom=tom, perfil=perfil, sombra=sombra)); return s
    P.forma = forma; P.sulco = lambda s, *a, **k: None; return m
ITENS = _itens(); EIXO = ITENS['forja'].Eixo; BRILHA = ITENS['forja'].BRILHA
def ler(nome):
    p = ITENS['lendarios'].LENDARIOS[nome]() if nome in LENDARIO else ITENS['armas'].ARMAS[nome.split('-')[1]](int(nome[-2]), 'abcd'.index(nome[-1]))
    return p.cam, p.brilhos

class Placa:
    """as formas passadas para o plano (a, b) da mão, com meia espessura H e cor por ponto"""
    R = 4
    def __init__(s, formas, brilhos, leva, larg, esp, corpo=None):
        """leva: (x, y) da mochila -> (a, b) da mão; larg: quanto uma largura cresce; esp: quanto a espessura cresce; corpo(forma, centro, área) -> meia espessura fixa ou None"""
        for f in formas: f['q'] = [leva(p) for p in f['p']]; f['g'] = [leva(p) for p in f['furos']]
        for f in formas:      # gema pequena cresce, para sobrar cor no tamanho do jogo
            z = np.concatenate(f['q']); k = np.ptp(z, 0)
            if f['mat'] in LUZ and .3 < k.min() / k.max() and 3 < k.max() < 13: f['q'] = [z.mean(0) + (q - z.mean(0)) * 1.45 for q in f['q']]; f['gema'] = True
        T = np.concatenate([q for f in formas for q in f['q']]); s.lo = T.min(0) - 4; s.hi = T.max(0) + 4; w, h = (np.ceil((s.hi - s.lo) * s.R)).astype(int) + 1
        H = np.full((h, w), -9.); C = np.zeros((h, w, 3)); B = np.zeros((h, w)); px = lambda q: [tuple(z) for z in (q - s.lo) * s.R]
        for f in formas:
            im = Image.new('L', (w, h)); d = ImageDraw.Draw(im); [d.polygon(px(q), fill=255) for q in f['q'] if len(q) > 2]; [d.polygon(px(q), fill=0) for q in f['g']]; m = np.array(im) > 0
            if not m.any(): continue
            D = ndi.distance_transform_edt(m) / s.R; b = f['b'] * larg; yx = np.argwhere(m).mean(0)[::-1] / s.R + s.lo; gros = corpo and corpo(f, yx, m.sum() / s.R ** 2)
            if gros: t = np.clip(D / (gros * .45), 0, 1); e = np.sqrt(1 - (1 - t) ** 2) * gros
            elif f['perfil'] == 'redondo': t = np.clip(D / b, 0, 1); e = np.sqrt(1 - (1 - t) ** 2) * b * f['alto'] * esp
            else: e = np.minimum(D, b) * f['alto'] * esp
            H = np.where(m, np.maximum(H + (1.1 if f.get('gema') else .45 if f['sombra'] else .1), np.maximum(e, .9)), H); C[m] = tinta(f['mat'], f['tom']); B[m] = .85 if f['mat'] in BRILHA else .15
        yy, xx = np.mgrid[0:h, 0:w] / s.R; 
        for x, y, r, cor, f in brilhos:
            o = leva(np.array([[x, y]], float))[0] - s.lo; g = np.clip(1 - np.hypot(xx - o[0], yy - o[1]) / (r * larg), 0, 1) ** 1.7 * f; C = np.minimum(1, C + np.array(cor) / 255. * g[..., None] * .16)
        cheio = H > 0; fora, ij = ndi.distance_transform_edt(~cheio, return_indices=True); s.H = ndi.gaussian_filter(np.where(cheio, H, 0), 1.2); s.H = np.where(cheio, s.H, -fora / s.R); s.C = C[tuple(ij)]; s.B = B[tuple(ij)]
    def em(s, M, a, b):
        x = (a - s.lo[0]) * s.R; y = (b - s.lo[1]) * s.R
        if M.ndim == 2: return ndi.map_coordinates(M, [y, x], order=1, mode='nearest')
        return M[np.clip(np.rint(y), 0, M.shape[0] - 1).astype(int), np.clip(np.rint(x), 0, M.shape[1] - 1).astype(int)]

def volume(nome, placa, o, osso='maoR', plano='zy', cruz=0., passo=.7, ergue=0.):
    """plano 'zy': a -> Z, b -> Y, espessura em X. 'xy': a -> X, b -> Y, espessura em Z. cruz: repete a placa a 90 graus, nesse tamanho, para quem é redondo"""
    i, k = (2, 0) if plano == 'zy' else (0, 2); t = float(placa.H.max()) + 1.5; e = max(t, cruz * max(abs(placa.lo[0]), abs(placa.hi[0]))) if cruz else t
    def campos(p):
        a, b, c = p[..., i] - o[i], p[..., 1] - o[1], p[..., k] - o[k] - ergue; f = (np.abs(c) - placa.em(placa.H, a, b)) * .7
        return (f, (np.abs(a) - placa.em(placa.H, c / cruz, b)) * .7) if cruz else (f, None)
    def f(p): x, y = campos(p); return x if y is None else np.minimum(x, y)
    lo, hi = np.zeros(3), np.zeros(3); lo[i], hi[i] = placa.lo[0], placa.hi[0]; lo[1], hi[1] = placa.lo[1], placa.hi[1]; lo[k], hi[k] = ergue - e, ergue + e
    if cruz: lo[i] = min(lo[i], -t); hi[i] = max(hi[i], t)
    m = esculpe(nome, f, o + lo, o + hi, passo, hexc('#808080'), osso, .5, nome); V = m.V; x, y = campos(V); a, b, c = V[:, i] - o[i], V[:, 1] - o[1], V[:, k] - o[k] - ergue
    u = a if y is None else np.where(y < x, c / cruz, a); m.cor = placa.em(placa.C, u, b).astype('f4'); m.brilho = placa.em(placa.B, u, b); return m

def _reta(E, v0, sv, sv2, su):
    """régua da mochila -> mão: o ponto v0 do cabo fica no punho; sv estica para a ponta, sv2 para o pé, su na largura"""
    M = np.linalg.inv(np.array([E.u, E.v]).T)
    def leva(p): q = (np.asarray(p, float) - E.o) @ M.T; d = q[:, 1] - v0; return np.stack([q[:, 0] * su, -np.where(d > 0, d * sv, d * sv2)], 1)
    return leva
LANCA = EIXO(4.4, 43.6); DIAG = ITENS['forja'].DIAG
def _mao(sk, lado=-1): return np.array([lado * sk.ombx, sk.omby, sk.ombz - sk.bra - sk.ante - sk.mao])

def espada(sk, n):
    f, b = ler(n); r = [volume('espada', Placa(f, b, _reta(DIAG, 9, 1.5 if n in LENDARIO else 1.62, 1.62, 2.4), 2.4, 1.3), _mao(sk))]
    for p in antigas.escudo(sk, '#3f6d86', '#c9d3dc'): c = sk.P0[motor.IDX['maoL']]; p.V = c + (p.V - c) * 1.3; r.append(p)
    return r
def adagas(sk, n):
    """as duas saem da primeira do desenho; a fumaça do Último Suspiro não vai"""
    f, b = ler(n)
    if n == 'presa-da-viuva':
        reta = _reta(EIXO(35, 42.4, -33.3), 9, 1.25, 1.25, 1.5)
        def leva(p): q = reta(p); q[:, 0] += 7 * np.sin(np.pi * np.clip((-q[:, 1] + 4) / 50, 0, 1)); return q      # a presa é muito curva: abre quase toda a curva, para a lâmina seguir a mão
        pl = Placa(f[17:26], b, leva, 1.5, 1.4); return [volume('adaga', pl, _mao(sk), passo=.6), volume('adaga_e', pl, _mao(sk, 1), 'maoL', passo=.6)]      # sem a teia e as pernas da aranha
    f = f[3:] if n in LENDARIO else f; f = f[:len(f) // 2]; E = EIXO(39, 42.4, -40, u=-1.3, v=1.38) if n in LENDARIO else EIXO(38, 41.6, -42, u=-1.25, v=1.32); pl = Placa(f, b, _reta(E, 6, 1.72, 1.72, 2.1), 2.1 / 1.28, 1.7)
    return [volume('adaga', pl, _mao(sk), passo=.6), volume('adaga_e', pl, _mao(sk, 1), 'maoL', passo=.6)]
def martelo(sk, n):
    f, b = ler(n); leg = n in LENDARIO
    if leg: [g.update(tom=g['tom'] - .22) for g in f if g['mat'] == 'bronze']
    def corpo(f, c, area): return None if leg or area < 90 or c[1] > -36 else 6.5 if f['mat'] == 'pedra' else 8.5
    return [volume('martelo', Placa(f, b, _reta(DIAG, 7.5, 1.55, 1.9, 1.75), 1.75, 1.15, corpo), _mao(sk), passo=.8)]
def lanca(sk, n): f, b = ler(n); return [volume('lanca', Placa(f, b, _reta(LANCA, 19, 1.82 if n in LENDARIO else 1.95, 2.7, 1.75), 1.75, 1.3), _mao(sk), cruz=0 if n in LENDARIO else .55)]
def cajado(sk, n):
    """a pedra maior vira uma bola de verdade entre as garras: aparece de todo lado"""
    f, b = ler(n); o = _mao(sk); leva = _reta(LANCA, 17.5, 1.9 if n in LENDARIO else 2.15, 3.2, 1.8); r = [volume('cajado', Placa(f, b, leva, 1.8, 1.1), o, cruz=.8)]; g = [(np.ptp(np.concatenate(x['q']), 0).min(), x) for x in f if x['mat'] in LUZ | {'alga'} and len(x['p']) == 1 and leva(x['p'][0]).mean(0)[1] < -30]
    if g: k, x = max(g, key=lambda z: z[0]); c = np.concatenate(x['q']); c = (c.min(0) + c.max(0)) / 2; k = float(np.clip(k * .5, 5, 8.2)); p = o + (0, c[1], c[0]); r.append(esculpe('pedra', lambda q: esfera(q, tuple(p), k), p - k - 1.5, p + k + 1.5, .6, tinta(x['mat'], .1), 'maoR', .8, 'pedra'))
    return r
def arco(sk, n):
    """a curva da mochila é endireitada e volta na curva que a corda do jogo conhece; corda e flecha são as que se mexem"""
    f, b = ler(n); leg = n in LENDARIO; t = 0 if leg else int(n[-2]); E = EIXO(9.6, 45.6, 45); L = 51; M = np.linalg.inv(np.array([E.u, E.v]).T); alt = 17.4 if leg else {1: 14, 2: 15, 3: 17, 4: 15, 5: 17}[t]; rec = 0 if leg else {1: 0, 2: 2.6, 3: 1, 4: 3.6, 5: 2}[t]; ex = 2 if leg else 2.1
    def leva(p):
        q = (np.asarray(p, float) - E.o) @ M.T; x = np.clip(q[:, 1] / L * 2 - 1, -1.05, 1.05); m = -alt * (1 - np.abs(x).clip(0, 1) ** ex) - rec * 10 * (np.abs(x) - .9).clip(0, .1); y = x * antigas.ALTO
        z = -5 + 15 * np.abs(x).clip(0, 1) ** 1.9 - 5 * (np.abs(x) - .82).clip(0) / .18; return np.stack([z + (q[:, 0] - m) * 1.55, -y], 1)
    # fora: corda, haste, ponta e penas da flecha do desenho
    f = [g for g in f if not _solta(g, E, M, L, alt)]; r = [volume('arco', Placa(f, b, leva, 1.55, 1.35), _mao(sk))]
    for p in antigas.arco(sk, None)[1:]:
        if leg and p.nome == 'corda_arco': p.cor = np.broadcast_to(hexc(materiais.cor('ambar', 5.5)), p.cor.shape).copy()
        if p.nome == 'flecha' and (leg or n[-1] in 'bcd'):
            z = p.V[:, 2] - _mao(sk)[2]; pena = 'ambar' if leg else dict(b='pano_v', c='pano_a', d='pano_r')[n[-1]]; ponta = 'ambar' if leg else 'gema_r' if n[-1] == 'd' else 'aco'
            p.cor = mix(mix(p.cor, hexc(materiais.cor(ponta, 5)), ss(-antigas.FLECHA + 13, -antigas.FLECHA + 11, z)), hexc(materiais.cor(pena, 4.4)), ss(-13, -10, z))
        r.append(p)
    return r
def _solta(g, E, M, L, alt):
    q = (np.concatenate(g['p']) - E.o) @ M.T; u0, u1, v0, v1 = q[:, 0].min(), q[:, 0].max(), q[:, 1].min(), q[:, 1].max()
    corda = v1 - v0 > L * .95 and u1 - u0 < 3; flecha = v1 - v0 < 6.5 and abs((v0 + v1) / 2 - L / 2) < 3.3 and (u1 > -3 or u1 < -alt - 2.6 or u1 - u0 > 14); return corda or flecha
def besta(sk, n):
    f, b = ler(n); o = _mao(sk); leva = lambda p: np.stack([(p[:, 0] - 24) * 1.3, (p[:, 1] - 31.5) * 1.75], 1); leg = n in LENDARIO
    if not leg: f = [g for g in f if not (np.concatenate(g['p'])[:, 1].max() < 9.2 and abs(np.concatenate(g['p'])[:, 0].mean() - 24) < 3) and not (g['mat'] == 'papel')][1:]
    r = [volume('besta', Placa(f, b, leva, 1.5, 1.35), o, plano='xy', ergue=3)]; y0 = (20 - 31.5) * 1.75; H = hexc; P = lambda *a: tuple(np.array(a) + o)
    if not leg: r.append(esculpe('corda_b', lambda p: une(cone(p, P(-26, y0, 6), P(0, -8, 8.5), 1.2, 1.2), cone(p, P(26, y0, 6), P(0, -8, 8.5), 1.2, 1.2)), P(-30, y0 - 4, 3), P(30, -4, 12), .7, H('#efe6cf'), 'maoR', .4, 'corda_b'))
    c = 'brasa' if leg else dict(a='aco', b='aco', c='gema_a', d='gema_r')[n[-1]]; c = 'osso' if not leg and n[-2] == '5' and n[-1] in 'ab' else c
    vir = esculpe('virote', lambda p: une(cone(p, P(0, -6, 10), P(0, -46, 10), 1.6, 1.6), cone(p, P(0, -44, 10), P(0, -57, 10), 4.2, .5)), P(-6, -60, 4), P(6, -3, 16), .6, H(materiais.cor('madeira', 5)), 'maoR', .6, 'virote'); vir.pinta(lambda V, C: mix(C, H(materiais.cor(c, 5)), ss(-41, -43.5, V[:, 1] - o[1]))); r.append(vir); return r
def livro(sk, n):
    o = _mao(sk); P = lambda *a: tuple(np.array(a) + o); leg = n in LENDARIO; t, r = (0, 3) if leg else (int(n[-2]), 'abcd'.index(n[-1])); T = None if leg else ITENS['forja'].Tema(t, r); cor = lambda m, x=4: hexc(materiais.cor(m, x))
    capa = 'negro' if leg else [['couro', 'couro2', 'pano_s', 'cera', 'couro2'][t - 1], 'pano_v', 'pano_a', 'capa'][r]; ins = 'osso' if leg else T.orla if r else ['couro2', 'latao', 'latao', 'bronze', 'osso'][t - 1]; luz = 'brasa' if leg else T.gema; tinta = cor('rubi', 3) if leg else cor(luz, 3) if luz else cor('couro2', 2)
    def dobra(p): q = p.copy(); q[..., 2] = q[..., 2] - .30 * np.abs(p[..., 0] - o[0]); return q
    Mx, My = 25, 20; c = esculpe('capa_l', lambda p: caixa(dobra(p), P(0, -9, 2), (Mx, My, 2.1), 1.2) * .85, P(-30, -33, -4), P(30, 15, 18), .8, cor(capa, 4), 'maoR', .3, 'capa_l')
    def orna(V, C):
        x, y = np.abs(V[:, 0] - o[0]), np.abs(V[:, 1] - o[1] + 9); canto = ss(12, 10.5, (Mx - x) + (My - y)); borda = 0
        C = mix(C, cor(ins, 3.8), np.maximum(canto * (r > 0 or t > 1), borda)); return mix(C, cor(ins, 4), ss(2.6, 1.8, x) * (r > 1))
    c.pinta(orna); pc = [c]; pag = esculpe('paginas', lambda p: np.maximum(caixa(dobra(p), P(0, -9, 5.2), (18, 13, 2.6), 1.0) * .85, .9 - np.abs(p[..., 0] - o[0])), P(-25, -27, 0), P(25, 9, 18), .7, cor('papel', 4.3 if t not in (4, 5) else 3.8), 'maoR', .25, 'paginas')
    def escrita(V, C):
        x, y = np.abs(V[:, 0] - o[0]), V[:, 1] - o[1]; cima = V[:, 2] - o[2] > 5; C = mix(C, tinta, .8 * ss(.9, .4, np.abs(np.mod(y, 5.5) - 2.7)) * (np.abs(x - 10) < 6.2) * cima * (1 if r < 2 else ((V[:, 0] > o[0])))); esq = V[:, 0] < o[0]
        if r >= 2: d = np.hypot(x - 10, (y + 9) * 1.0); C = mix(C, tinta, ss(1.4, .8, np.abs(d - 6)) * esq * cima); C = mix(C, cor(luz, 4), ss(3, 2.2, d) * esq * cima)
        return C
    pag.pinta(escrita); pc.append(pag); bola = lambda nome, x, y, z, k, m, tom, br=.8: pc.append(esculpe(nome, lambda p: esfera(p, P(x, y, z), k), P(x - k - 1.5, y - k - 1.5, z - k - 1.5), P(x + k + 1.5, y + k + 1.5, z + k + 1.5), .6, cor(m, tom), 'maoR', br, nome))
    # fita, pingente e o que é de cada modelo
    fita = 'rubi' if leg else 'alga' if t == 4 else 'veu' if t == 5 and r == 0 else T.pano if r else None
    if fita: pc.append(esculpe('fita_l', lambda p: une(cone(p, P(3, 8, 5), P(4, 14, 1), 2.2, 2), cone(p, P(4, 14, 1), P(2, 21, -6), 2, 1.2)), P(-2, 4, -9), P(8, 24, 9), .7, cor(fita, 4), 'maoR', .1, 'fita_l'))
    if t == 3: pc.append(esculpe('correia', lambda p: caixa(dobra(p), P(0, -9, 3), (Mx + .8, 3, 3.4), 1) * .85, P(-30, -15, -4), P(30, -3, 18), .8, cor('couro2' if r < 2 else ins, 4), 'maoR', .4, 'correia')); pc[-1].pinta(lambda V, C: mix(C, cor('rubi', 4), ss(4.4, 3.6, Mx + 1 - np.abs(V[:, 0] - o[0]))))
    if t == 5 or leg: [bola('caveira', s * (Mx + .5), -26, 8.6, 3.6, 'osso', 4.6, .2) for s in (-1, 1)]
    if r == 3:      # no épico e no lendário, a gema se solta e paira sobre as páginas
        pc.append(esculpe('gema', lambda p: np.maximum(np.abs(p[..., 0] - o[0]) * .62 + np.abs(p[..., 1] - o[1] + 9) * .62 + np.abs(p[..., 2] - o[2] - 23) * .5 - 4.6, -99), P(-10, -19, 11), P(10, 1, 35), .6, cor(luz, 3.6), 'maoR', .6, 'gema')); pc[-1].pinta(lambda V, C: mix(C, cor(luz, 4.6), ss(23, 31, V[:, 2] - o[2])))
        if leg: pc[-1].pinta(lambda V, C: mix(C, cor('negro', 1), ss(1.5, .9, np.abs(V[:, 0] - o[0])) * (np.abs(V[:, 2] - o[2] - 23) < 4)))
    return pc
FAZ = dict(espada=espada, adagas=adagas, martelo=martelo, lanca=lanca, arco=arco, cajado=cajado, besta=besta, livro=livro)
def malha(id, arma, nome): return motor.Malha(id, [FAZ[arma](motor.modelo(id)['sk'], nome)], ajusta=False)
