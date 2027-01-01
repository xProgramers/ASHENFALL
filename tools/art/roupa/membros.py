"""Luvas, calças e botas vestidas: modelos 1 couro, 2 ferro e malha, 3 aço, 4 encerado do pântano, 5 fúnebre; e os lendários de mãos, pernas e pés.
Um material por cor: a votação do pixel deixa cada borda limpa. Medidas em base.py; 3 unidades ~ 1 pixel."""
from base import *
from materiais import Tema, cor as _cor

METAL = dict(ferro=.64, aco=.72, prata=.74, negro=.62, latao=.7, ouro=.76, bronze=.64, cobre=.3); FOSCO = dict(couro=.14, couro2=.14, capa=.16, cera=.12, osso=.12, corda=.05, madeira=.08, brasa=.1, lagrima=.3)
BAIXA = dict(ouro=.75, latao=.8, prata=.95, aco=.75, ferro=.6, bronze=.5, osso=.45, negro=.1, gema_v=.9, gema_a=1., gema_r=1.)      # a luz do motor clareia metal e gema: o tom base desce
cor = lambda m, tom: _cor(m, max(tom - BAIXA.get(m, 0), 0))
br = lambda m: METAL.get(m, FOSCO.get(m, .45 if m.startswith('gema') else .04))
MAT = lambda t, m, r: ('couro', 'couro', 'couro2', 'capa')[r] if t == 1 else 'cera' if t == 4 else m      # matéria principal: couro e encerado não viram metal
ang = lambda p, x, y: np.arctan2(p[..., 1] - y, p[..., 0] - x)
def faixa(d, z, a, b): return np.maximum(d, np.maximum(a - z, z - b))      # recorta o campo entre duas alturas
def degrau(z, z0, h): return 1 - ((z - z0) / h) % 1      # lâminas sobrepostas: mais grossa na borda de baixo
def losango(p, c, w, h, e, n=(0, -1, 0)):
    """losango chato de frente para n"""
    q = p - v(*c); n = nzv(n); l = nzv(np.cross((0, 0, 1), n)); u, f = np.abs(q @ l), q @ n; return np.maximum(u / w + np.abs(q[..., 2]) / h - 1, (np.abs(f) - e) / 3) * 3 * .8
def suja(q, r, z0, z1, k0=.78, k1=1.12, esc=6): return q.grad(z0, z1, k0, k1, (.13, .07, .05, .05)[r], esc)

# ================================================================ mãos
def punho(p, cx, e=0.):
    """mão direita fechada no cabo"""
    x, oy, z_ = -cx.ox, cx.oy, cx.zw - 6.4; d = caixa(p, (x, oy, z_), (3.7, 4.8, 4.8), 2.6)
    for i in range(4): y = oy - 4.2 + i * 2.7; d = sune(.6, d, cone(p, (x - 1.5, y, z_ - 4.0), (x + 3.2, y, z_ - 3.4), 1.75, 1.55))
    return sune(1, d, cone(p, (x + 3.2, oy - 4.2, z_ + 3), (x + 3.8, oy - 5.2, z_ - 2.6), 1.9, 1.55)) - e
def aberta(p, cx, e=0.):
    """mão esquerda aberta"""
    x, oy, z_ = cx.ox, cx.oy, cx.zw - 5; d = caixa(p, (x, oy, z_), (2.4, 4.4, 4.8), 2.2)
    for i in range(4): y = oy - 4.0 + i * 2.6; q = i - 1.5; d = sune(.8, d, cone(p, (x, y, z_ - 4), (x - 1.6, y + q, z_ - 10 + abs(q) * .9), 1.6, 1.25))
    return sune(1.2, d, cone(p, (x - .6, oy - 3.6, z_ + 1), (x - 2.4, oy - 8.4, z_ - 4), 1.85, 1.4)) - e
def nas_maos(cx, nome, f, m, tom, brilho=None, mat=None):
    """f(p, s, x): s = +1 na mão aberta (L), -1 no punho (R); o dorso olha para +s em x"""
    return [q for l, s in (('L', 1), ('R', -1)) for q in cx.na_mao(nome, lambda p: f(p, s, s * cx.ox), cor(m, tom), l, br(m) if brilho is None else brilho, mat or nome, folga=12)]
def mao(cx, m, tom, e=.5): return nas_maos(cx, 'luva', lambda p, s, x: (aberta if s > 0 else punho)(p, cx, e), m, tom)
def dorso(p, s, x, cx, e=0.):
    """placa que cobre as costas da mão e dobra um pouco para a frente"""
    oy, zw = cx.oy, cx.zw; return np.maximum(elip(p, (x + s * (1.4 if s > 0 else 2.0), oy - .2, zw - 4.2), ((4.0 if s > 0 else 4.6) + e, 6.4 + e, 6.6 + e)), -s * (p[..., 0] - x) - 1.6)
def nos(p, s, x, cx, r=1.7):
    """os nós dos dedos, uma barra saliente"""
    z = cx.zw - (9.0 if s > 0 else 10.2); u = x + s * (2.4 if s > 0 else 3.6); return cone(p, (u, cx.oy - 4.4, z), (u, cx.oy + 4.4, z), r, r)
GEMA_M = lambda cx, s, x: (x + s * (4.2 if s > 0 else 5.2), cx.oy - 3.6, cx.zw - 4.6)
def punhal(cx, k=1.):
    """raio do cano da manopla: cobre a manga e abre para o cotovelo"""
    zw = cx.zw; return lambda z: (7.0 + 3.1 * np.clip((z - zw) / 20, 0, 1) ** 1.5 * k) * cx.k + (0 if not cx.fem else .7)
def cano_m(cx, nome, f, m, tom, brilho=None, mat=None, z1=None, folga=18, passo=.55):
    q = cx.no_braco(nome, f, cor(m, tom), br(m) if brilho is None else brilho, mat or nome, passo, folga, cx.zw - 1, z1 or cx.ze - 2, par=False)[0]; q.prende('antebL'); return q
def maos(cx, t, r):
    T = Tema(t, r); ox, oy, ze, zw = cx.ox, cx.oy, cx.ze, cx.zw; o = T.orla; m = MAT(t, T.metal, r); P = []; za = ze - 5; R = punhal(cx); C = lambda p, e=0.: np.hypot(p[..., 0] - ox - .6, p[..., 1] - oy) * .93 - R(p[..., 2]) - e
    tom = {1: (3.6, 4.2, 4.1, 3.9), 2: (3.8, 4.1, 4.2, 3.6), 3: (3.9, 4.2, 4.3, 3.9), 4: (3.5, 4, 4.3, 4.2), 5: (2.9, 3.2, 3.3, 3.3)}[t][r]
    dedo, td = {1: (m, tom), 2: ('couro', 3.6), 3: (m, tom - .3), 4: (m, tom - .2), 5: ('couro2' if not r else 'negro', 3)}[t]; P += mao(cx, dedo, td, .7 if t != 3 else .9)
    # cano
    nl = {2: 6.5, 3: 6.5}.get(t)
    def cano(p):
        z = p[..., 2]; d = C(p)
        if nl: d = d - 1.3 * degrau(z, zw, nl)
        elif t == 4: d = d - .6 * np.sin(ang(p, ox, oy) * 7) * ss(zw + 2, za, z)
        elif t == 1: d = d - .35 * np.sin(z * .8 + 1.5 * np.sin(ang(p, ox, oy)))
        return faixa(d, z, zw - .5, za)
    q = suja(cano_m(cx, 'manopla', cano, m if (t, r) != (1, 3) else 'negro', tom if (t, r) != (1, 3) else 3.9), r, zw, za, .80, 1.10)
    if nl: q.pinta(lambda V, c: mix(c, c * .5, ss(.40, .25, 1 - degrau(V[:, 2], zw, nl))))
    P += cx.par(q)
    # borda do cotovelo: larga e clara, o que faz a manopla ser lida de longe
    ob, tb = ({1: ('couro2', 2.8), 2: ('ferro', 3.0), 3: ('aco', 3.0), 4: ('corda', 3.8), 5: ('negro', 3.0)}[t] if not r else (o, 4.1))
    P += cx.par(cano_m(cx, 'aba', lambda p: faixa(C(p, 1.5), p[..., 2], za - 2.0 - .8 * np.cos(ang(p, ox, oy) + 1.2), za + .9), ob, tb))
    if t in (4, 5): P += cx.par(cano_m(cx, 'pulso', lambda p: faixa(C(p, 1.2), p[..., 2], zw - .2, zw + 2.9), 'corda' if t == 4 and r < 2 else 'negro' if t == 5 and r < 2 else o, 3.9 if t == 4 or r > 1 else 2.6))
    if t == 1 and r < 2: P += cx.par(cano_m(cx, 'laco', lambda p: np.maximum(C(p, 1.0), np.minimum(*(np.abs(p[..., 2] - z - .35 * np.abs((p[..., 1] - oy) * .7 + (p[..., 0] - ox) * .7)) - .9 for z in (zw + 6, zw + 11.5)))), 'corda', 3.8))
    if t == 5: P += cx.par(cano_m(cx, 'ossos', lambda p: np.minimum.reduce([cone(p, (ox + .6 + np.cos(a) * (R(zw + 3) + .6), oy + np.sin(a) * (R(zw + 3) + .6), zw + 4.5), (ox + .6 + np.cos(a) * (R(za - 5) + .6), oy + np.sin(a) * (R(za - 5) + .6), za - 5.5), 1.6, 1.4) for a in np.radians((-165, -115, -65, -15, 35, 85, 135))]), 'osso', 4.1))
    if r >= 2 and t != 5:      # divisa dourada no cano, descendo para os lados
        P += cx.par(cano_m(cx, 'divisa', lambda p: np.maximum(C(p, 2.0), np.abs(p[..., 2] - zw - 11.5 + 2.2 * np.abs((ang(p, ox, oy) + 1.0 + np.pi) % (2 * np.pi) - np.pi)) - 1.25), o, 4.2))
    # dorso
    if t in (2, 3, 5) or r == 3:
        md, tmd = (m, tom + .25) if t != 5 else ('negro', 3.5); P += nas_maos(cx, 'dorso', lambda p, s, x: dorso(p, s, x, cx), md, tmd)
        if t != 1 and t != 4: P += nas_maos(cx, 'nos', lambda p, s, x: nos(p, s, x, cx), 'osso' if t == 5 else (o if r >= 2 else m), 4.2 if t == 5 else 4.4)
    elif r >= 2: P += nas_maos(cx, 'nos', lambda p, s, x: nos(p, s, x, cx, 1.4), o, 4.2)
    if r:
        def engaste(p, s, x):
            c = GEMA_M(cx, s, x); d = esfera(p, c, 2.7)
            return d if r < 3 else une(d, cone(p, c, (c[0], c[1], c[2] + 5.2), 1.6, .7), cone(p, c, (c[0], c[1], c[2] - 5), 1.6, .7), cone(p, c, (c[0] - s * 1.8, c[1] - 4.4, c[2]), 1.6, .7), cone(p, c, (c[0] + s * .4, c[1] + 5, c[2]), 1.6, .7))
        P += nas_maos(cx, 'engaste', engaste, o, 4.3); P += nas_maos(cx, 'gema', lambda p, s, x: esfera(p, tuple(np.array(GEMA_M(cx, s, x)) + (s * 1.3, -1.3, .4)), 2.1), T.gema, 4.6, mat='olho_gema_m')
    if r == 3:      # pontas que sobem do cano
        L = (((8, 1, zw + 13), (17, 2, zw + 12), (17.5, 3, zw + 25)), ((6, 1, zw + 5), (13.5, 2, zw + 2), (15, 3, zw + 11)))
        for i, l in enumerate(L): P += cx.par(cano_m(cx, f'ponta{i}', lambda p: mecha(p, *((ox + a, oy + b, c) for a, b, c in l), 1.7, 1.0), 'osso' if t == 5 and i else o, 4.3, mat='ponta_m', z1=ze + 4))
    return P

# ================================================================ pernas
def joelho(cx, nome, f, m, tom, brilho=None, mat=None, z=(34, 62), w=.45, y=(-20, 12), passo=.6):
    """peça rígida no joelho, metade coxa, metade canela"""
    q = esculpe(nome + 'L', f, (cx.hx - 15, y[0], z[0]), (cx.hx + 17, y[1], z[1]), passo, hexc(cor(m, tom)), 'coxaL', br(m) if brilho is None else brilho, mat or nome); q.prende('coxaL', 'canelaL', np.full(len(q.V), w)); return cx.par(q)
def na_coxa(cx, nome, f, m, tom, brilho=None, mat=None, z0=8, z1=100, folga=18, passo=.65): return cx.na_perna(nome, f, cor(m, tom), br(m) if brilho is None else brilho, mat or nome, passo, folga, z0, z1)
def no_quadril(cx, nome, f, m, tom, lo=(-19, -17, 64), hi=(19, 15, 99), mat=None): return esculpe(nome, f, lo, hi, .65, hexc(cor(m, tom)), 'pelvis', br(m), mat or nome)
def pano_lateral(cx, m, tom, orla=None, z0=45, rasga=2.2):
    """pano preso à coxa, aberto para fora e para trás, de barra rasgada"""
    hx = cx.hx
    def f(p, e=0.):
        z = p[..., 2]; u = np.clip((88 - z) / 44, 0, 1); a = ang(p, hx, 0); r = np.hypot(p[..., 0] - hx, p[..., 1]); R = 8.8 + 8.0 * u ** 1.3 + .8 * np.sin(a * 6) * u; da = np.abs(a - .35); aba = .95 + .2 * u
        return np.maximum(np.maximum(np.abs(r - R) - 1.15 - e, (da - aba) * R), np.maximum(z - 90, z0 + rasga * np.sin(a * 6.5 + .8) + 4 * np.abs(a - .6) ** 2 - z)) * .85
    P = [q.grad(z0, 88, .78, 1.1, .06, 7) for q in na_coxa(cx, 'panolado', f, m, tom, folga=22, z0=z0 - 6, z1=92)]
    if orla: P += na_coxa(cx, 'panobarra', lambda p: np.maximum(f(p, .5), p[..., 2] - (z0 + 3.2 + rasga * np.sin(ang(p, hx, 0) * 6.5 + .8) + 4 * np.abs(ang(p, hx, 0) - .6) ** 2)), orla, 4.1, folga=22, z0=z0 - 6, z1=z0 + 16)
    for q in P: q.prende('coxaL' if q.nome.endswith('L') else 'coxaR')
    return P
def joelheira(p, hx, e=0., w=6.8, h=6.8, z=50.5): return np.maximum(elip(p, (hx, -4.2, z), (w + e, 6.6 + e, h + e)), p[..., 1] + 1.0)
def pernas(cx, t, r):
    T = Tema(t, r); hx, hj = cx.hx, cx.hj; o = T.orla; m = MAT(t, T.metal, r); P = []; per = cx.perna
    tom = {1: (3.6, 4.1, 4.1, 3.9), 2: (3.8, 4.1, 4.2, 3.7), 3: (3.9, 4.2, 4.3, 3.9), 4: (3.6, 4.1, 4.3, 4.2), 5: (3.0, 3.2, 3.3, 3.3)}[t][r]
    pn, tp = ((['couro', 'couro2', 'couro2', 'cera', 'veu'][t - 1], (3.5, 2.8, 2.9, 3.3, 2.4)[t - 1]) if not r else (T.pano, (0, 3.5, 3.7, 3.3)[r]))
    # calça de pano e fundilho
    sola = lambda p: per(p) + .5 * np.sin(p[..., 2] * .8 + 1.7 * np.sin(ang(p, hx, 0) + .6)) * ss(36, 44, p[..., 2]) + .9 * ss(36, 32, p[..., 2])
    Q = [suja(q, r, 36, 88, .80, 1.10) for q in na_coxa(cx, 'calcas', sola, pn, tp, passo=.7)]; P += Q
    if t == 4: [q.pinta(lambda V, c: mix(c, hexc(cor('couro2', 2.3)), ss(56, 54, V[:, 2]))) for q in Q]      # canela escura entre as cordas
    P.append(suja(no_quadril(cx, 'fundilho', lambda p: elip(p, (0, .3, 89), (15, 10, 12)), pn, tp, mat='calcas'), r, 76, 96))
    P.append(no_quadril(cx, 'cintura', lambda p: faixa(elip(p, (0, .3, 89), (16, 11, 30)), p[..., 2], 90, 95), o if r == 3 else 'couro' if r else 'couro2', 4 if r else 3))
    if r >= 2: P.append(no_quadril(cx, 'frente', lambda p: np.maximum(np.maximum(np.abs(p[..., 1] + 11.0 + (92 - p[..., 2]) * .03) - 1.0, np.abs(p[..., 0]) - 4.6), np.maximum(p[..., 2] - 92, 66 + .9 * np.abs(p[..., 0]) - p[..., 2])), T.pano, 4.2))
    # coxote
    if t in (2, 3, 5):
        h = 6.6; z0 = 54.5
        def coxa(p):
            z = p[..., 2]; d = per(p) - (1.0 if t == 2 else .5 + 1.5 * degrau(z, z0, h)); y = p[..., 1]; a = ang(p, hx, 0)
            return np.maximum(faixa(d, z, z0 - 1.5, 90), 2.2 - np.abs(((a - np.pi * .78 + np.pi) % (2 * np.pi)) - np.pi) * 7)      # fenda atrás, por dentro: mostra o pano
        for q in (Q := na_coxa(cx, 'coxote', coxa, m, tom, z0=50, z1=93)):
            suja(q, r, 52, 88, .82, 1.1)
            if t == 2: q.pinta(lambda V, c: c * (1 + .24 * np.sign(np.sin(V[:, 2] * 1.05) * np.sin(ang(V, hx * np.sign(V[:, :1].mean()), 0) * 9 + np.floor(V[:, 2] / 3) * 1.5)))[:, None])
            else: q.pinta(lambda V, c: mix(c, c * .5, ss(.40, .25, 1 - degrau(V[:, 2], z0, h))))
        P += Q
    if t == 4:      # calção largo de encerado até o joelho, com franzidos
        folgado = lambda p: np.maximum(cone(p, (hx, 0, 92), (hx + .8, .2, 50), 8.8, 11.2) - .7 * np.sin(ang(p, hx, 0) * 7 + .4) * ss(84, 56, p[..., 2]), np.maximum(50 + 1.0 * np.sin(ang(p, hx, 0) * 5) - p[..., 2], p[..., 2] - 91))
        P += [suja(q, r, 50, 86, .76, 1.14) for q in na_coxa(cx, 'calcao', folgado, m, tom, z0=46, z1=93)]
        P += na_coxa(cx, 'cordas', lambda p: np.maximum(per(p) - 2.4, np.abs(p[..., 2] - 46.4 + .9 * np.sin(ang(p, hx, 0) + .5)) - 1.7), 'corda' if r < 2 else o, 3.9, z0=40, z1=54)
    # joelheira
    if t in (1, 2, 3) and (t != 1 or r):
        mj, tj = (m, tom + .2); mj = 'couro' if t == 1 and r < 3 else mj
        P += joelho(cx, 'joelho', lambda p: joelheira(p, hx, -1.0 if t == 1 else 0), mj, tj)
        if t == 3: P += joelho(cx, 'asinha', lambda p: np.maximum(elip(p, (hx + 7.0, -1.0, 51), (2.4, 5.2, 5.2)), 44 - p[..., 2]), m, tom + .3)      # leque lateral
    if t == 1 and not r: P += joelho(cx, 'joelho', lambda p: np.maximum(per(p) - 1.5, np.maximum(np.abs(p[..., 2] - 48) - 6.5, p[..., 1] + 1)), 'couro', 4.2); P += na_coxa(cx, 'remendo', lambda p: np.maximum(per(p) - 1.1, caixa(p, (hx + 5, -7, 66), (4, 6, 4.5), .6)), 'couro2', 3.3)[:1]
    if t == 5: P += caveira_j(cx, T, r)
    elif r:
        zg = 50.5 if t != 4 else 49; yg = -10.8 if t != 4 else -8.4; c = (hx, yg, zg)
        if t == 4: P += joelho(cx, 'aro', lambda p: elip(p, (hx, -6.4, zg), (5.0, 3.6, 5.0)), o, 4.2)
        if r == 3: P += joelho(cx, 'estrela', lambda p: une(losango(p, c, 3.2, 7.2, 1.2), losango(p, c, 7.2, 3.0, 1.2)), o, 4.4)
        P += joelho(cx, 'gema', lambda p: esfera(p, (hx, yg - .3, zg), 1.7 + .2 * r), T.gema, 4.6, mat='olho_gema_j')
    if t in (1, 2, 3, 5):      # só o alto da canela: o resto é da bota, e uma bota justa não pode ser furada
        P += na_coxa(cx, 'caneleira', lambda p: faixa(per(p) - .9, p[..., 2], 33, 44), m, tom - .2, z0=30, z1=47)
    if r == 3:
        P += pano_lateral(cx, T.pano, 4.1, o)
        P += joelho(cx, 'garra', lambda p: une(mecha(p, (hx + 7, -2, 50), (hx + 13, -3, 50), (hx + 13.6, -2.5, 60), 2.0, 1.1), mecha(p, (hx + 6.5, -2, 45), (hx + 11, -5, 43), (hx + 13.6, -5, 48.5), 1.7, 1.0)), 'osso' if t == 5 else o, 4.3, z=(36, 62))
    return P
def caveira_j(cx, T, r):
    """joelheira em forma de caveira, olhos fundos (acesos a partir do incomum)"""
    hx = cx.hx; P = []
    P += joelho(cx, 'caveira', lambda p: np.maximum(sune(1.5, elip(p, (hx, -4.6, 52), (8.2, 6.8, 6.6)), caixa(p, (hx, -6.6, 45.2), (4.2, 4, 3.4), 1.6)), p[..., 1] + .5), 'osso', 4.3)
    return P + joelho(cx, 'orbita', lambda p: une(esfera(p, (hx - 3.3, -10.2, 50.8), 2.35), esfera(p, (hx + 3.3, -10.2, 50.8), 2.35)), T.gema or 'negro', 2.0 if r else .8, .05, 'orbita_j')

# ================================================================ pés
def no_pe(cx, nome, f, m, tom, brilho=None, mat=None, lo=(-13, -27, -1), hi=(16, 16, 46), passo=.6): return cx.no_pe(nome, f, cor(m, tom), br(m) if brilho is None else brilho, mat or nome, passo, (cx.hx + lo[0], lo[1], lo[2]), (cx.hx + hi[0], hi[1], hi[2]))
RC = lambda cx, z: (6.5 + 2.9 * np.clip((z - 12) / 26, 0, 1)) * cx.kp + (.5 if cx.fem else 0)      # raio do cano: sempre por fora da calça
ZC = 38
def cano(p, cx, e=0.): z = p[..., 2]; return np.hypot(p[..., 0] - cx.hx - .2, p[..., 1] - .7) * .97 - RC(cx, z) - e
def sapato(p, cx, e=0.):
    hx = cx.hx; return sune(3, cone(p, (hx, 2.5, 6.4), (hx, -9, 5.4), 6.0 + e, 5.6 + e), elip(p, (hx, -12.4, 5.2), (6.3 + e, 7.4 + e, 5.6 + e)))
def bota(p, cx, e=0.): d = sune(3.5, faixa(cano(p, cx, e), p[..., 2], 8, ZC), sapato(p, cx, e)); return np.maximum(np.maximum(d, -p[..., 2]), p[..., 2] - ZC)
def solado(cx, m, tom, h=2.9): return no_pe(cx, 'solado', lambda p: np.maximum(sapato(p, cx, 1.0 if h > 2 else .5), np.maximum(p[..., 2] - h, -p[..., 2])), m, tom, .05 if not m in METAL else None, hi=(13, 12, 6))
def pes(cx, t, r):
    T = Tema(t, r); hx = cx.hx; o = T.orla; m = T.metal; P = []
    tom = {1: 4, 2: (3.8, 4.1, 4.3, 3.8), 3: (3.9, 4.1, 4.3, 3.9), 4: 4, 5: (3.2, 3.3, 3.3, 3.4)}[t]; tom = tom if np.isscalar(tom) else tom[r]
    b = ['couro', 'couro', 'couro2', 'cera', 'couro2'][t - 1]; tb = {1: (3.3, 3.9, 4.2, 3.9), 2: (3.2, 3.7, 3.9, 3.3), 3: (2.8, 3.1, 3.4, 3.3), 4: (3.4, 3.9, 4.2, 4.1), 5: (2.8, 3.2, 2.9, 2.9)}[t][r]; b = 'capa' if (t, r) == (1, 3) else b
    for q in (Q := no_pe(cx, 'couro_b', lambda p: bota(p, cx) + .35 * np.sin(p[..., 2] * .75 + 1.6 * np.sin(ang(p, hx, 0))) * ss(10, 16, p[..., 2]), b, tb)): suja(q, r, 0, 38, .76, 1.14)
    if t == 3:      # o couro do peito do pé aparecia como um furo entre as placas
        for q in Q: q.pinta(lambda V, c: mix(c, hexc(cor(m, tom - .5)), ss(19, 17, V[:, 2])))
    P += Q; P += solado(cx, 'couro2' if r < 2 else 'negro', 2.3)
    # boca do cano
    mb, tbo = (('couro2', 2.9) if t < 3 else (b, tb + .5)) if r == 0 else (o if (t, r) != (5, 1) else 'latao', 4.0)
    if t == 4:      # dobra larga de encerado, com a corda embaixo
        P += [suja(q, r, 28, 42, .84, 1.1) for q in no_pe(cx, 'dobra', lambda p: np.maximum(faixa(cano(p, cx, 2.1 + .05 * (ZC - p[..., 2])), p[..., 2], 30 + 1.6 * np.cos(ang(p, hx, 0) * 2 + .6), ZC + 1.6), -9), b, tb + .45, lo=(-14, -14, 26))]
        if r: P += no_pe(cx, 'boca', lambda p: faixa(cano(p, cx, 2.9), p[..., 2], 29 + 1.6 * np.cos(ang(p, hx, 0) * 2 + .6), 32 + 1.6 * np.cos(ang(p, hx, 0) * 2 + .6)), o, 4.1, lo=(-14, -14, 26))
        P += no_pe(cx, 'corda_b', lambda p: np.maximum(cano(p, cx, 1.1), np.minimum(*(np.abs(p[..., 2] - z + 1.0 * np.sin(ang(p, hx, 0))) - 1.35 for z in (18.5, 24.5)))), 'corda' if r < 2 else o, 4, lo=(-12, -12, 14), hi=(13, 13, 30))
    else: P += no_pe(cx, 'boca', lambda p: faixa(cano(p, cx, 1.9), p[..., 2], ZC - (3.4 if t != 5 else 2.6), ZC + .8), mb, tbo, lo=(-14, -14, 33))
    # metal
    if t in (2, 3, 5) or (t == 1 and r == 3):
        mm, tm = ('capa', 4.4) if t == 1 else (m, tom)
        if t == 2: P += no_pe(cx, 'bico', lambda p: np.maximum(np.maximum(sapato(p, cx, .9), p[..., 1] + 10.2 + .25 * (p[..., 2] - 5)), 2.6 - p[..., 2]), mm, tm + .2, hi=(13, 0, 16)); P += no_pe(cx, 'cintas', lambda p: np.maximum(cano(p, cx, 1.3), np.minimum(*(np.abs(p[..., 2] - z) - 1.6 for z in (17.5, 26.5)))), mm, tm, lo=(-13, -13, 13), hi=(14, 14, 32))
        else:
            la = lambda p: 1.6 * (1 - ((p[..., 1] + 20) / 6.4) % 1)
            for q in (Q := no_pe(cx, 'sapata', lambda p: np.maximum(np.maximum(sapato(p, cx, 1.0 if t == 3 else .3) - (1.5 - la(p)), p[..., 1] - (6 if t == 3 else 1) + .3 * p[..., 2]), 2.6 - p[..., 2]), mm, tm, hi=(13, 8, 20))): q.pinta(lambda V, c: mix(c, c * .66, ss(.62, .76, ((V[:, 1] + 20) / 6.4) % 1)))
            P += Q
            if t != 5: P += no_pe(cx, 'greva', lambda p: np.maximum(faixa(cano(p, cx, 1.5) - 1.1 * np.exp(-((p[..., 0] - hx) / 1.8) ** 2), p[..., 2], 10 + .25 * np.abs(p[..., 0] - hx), 37), p[..., 1] - 2.5), mm, tm + .1, lo=(-13, -16, 7), hi=(14, 6, 40))
    if t == 5:
        P += no_pe(cx, 'caveira_b', lambda p: np.maximum(sune(1.3, elip(p, (hx, -8.4, 26.6), (7.0, 5.6, 6.0)), caixa(p, (hx, -9.4, 20.0), (3.6, 3.6, 3.2), 1.2)), p[..., 1] + 3), 'osso', 3.5, lo=(-10, -18, 14), hi=(10, 0, 38))
        P += no_pe(cx, 'orbita_b', lambda p: une(esfera(p, (hx - 3.1, -13.0, 26.2), 1.45), esfera(p, (hx + 3.1, -13.0, 26.2), 1.45)), T.gema or 'negro', 4.5 if r else 1, .05, 'olho_caveira_b', lo=(-7, -17, 22), hi=(7, -8, 31), passo=.5)
        P += no_pe(cx, 'garras', lambda p: une(*(cone(p, (hx + x, -16.5 + abs(x) * .35, 7.0), (hx + x * 1.15, -21.6 + abs(x) * .6, 2.2), 1.7, 1.1) for x in (-4.2, 0, 4.2))), 'osso', 4.4, lo=(-9, -26, 0), hi=(9, -10, 11), passo=.5)
    if t == 1: P += no_pe(cx, 'laco', lambda p: np.maximum(np.maximum(cano(p, cx, 1.1), np.minimum.reduce([np.abs(p[..., 2] - z - .35 * (p[..., 0] - hx)) - 1.1 for z in ((18, 24, 30) if r < 2 else (17,))])), np.maximum(p[..., 1] + 3, np.abs(p[..., 0] - hx) - 4.6)), 'corda' if r < 2 else o, 4, lo=(-10, -14, 12), hi=(10, 0, 36))
    if r:
        if t != 5 and (t, r) != (1, 1):      # no incomum e no raro só a pedra: engaste embolava com a boca dourada
            c = (hx, -11.2 - (1.8 if t in (2, 3) else 0) - (.8 if t == 4 else 0), 26.5); w = (3.6, 3.4, 4.2)[r - 1]
            if r == 3: P += no_pe(cx, 'engaste_b', lambda p: losango(p, c, w, w * 1.6, 1.6), o, 4.3, lo=(-9, -18, 13), hi=(9, -5, 40))
            P += no_pe(cx, 'gema', lambda p: esfera(p, (c[0], c[1] - 1.8, c[2]), 2.3 + .2 * r), T.gema, 4.6, mat='olho_gema_b', lo=(-6, -20, 20), hi=(6, -6, 34))
        if r == 1: P += no_pe(cx, 'fita', lambda p: une(cone(p, (hx + 9.5, 1, 37), (hx + 12.5, 3, 28), 2.0, 1.5), cone(p, (hx + 12.5, 3, 28), (hx + 11.4, 5, 20), 1.5, 1.0)), 'pano_v', 4.5, lo=(4, -6, 16), hi=(18, 12, 42))
    if r >= 2:      # esporas que sobem ao lado do cano
        L = (((8, 2, 31), (14.5, 4, 31), (14.5, 5, 43)),) if r == 2 else (((8, 2, 32), (15, 4, 32), (15, 5, 45)), ((7, 2, 22), (13.5, 5, 20), (14.5, 7, 31)))
        for i, l in enumerate(L): P += no_pe(cx, f'espora{i}', lambda p: mecha(p, *((hx + a, y, z) for a, y, z in l), 2.0, 1.2), 'osso' if t == 5 and (i or r == 2) else o, 4.3, mat='espora', lo=(2, -6, 14), hi=(21, 14, 48))
    return P
PECAS = {'maos': maos, 'pernas': pernas, 'pes': pes}

# ================================================================ lendários
def maos_do_oleiro(cx):
    """barro cozido rachado, o forno aceso por dentro"""
    ox, oy, ze, zw = cx.ox, cx.oy, cx.ze, cx.zw; za = ze - 4.5; R = punhal(cx); C = lambda p, e=0.: np.hypot(p[..., 0] - ox - .6, p[..., 1] - oy) * .93 - R(p[..., 2]) - e; P = []
    quente = lambda V, c: mix(c, hexc(cor('brasa', 4.3)), .95 * ss(zw - 10.5, zw - 14.5, V[:, 2]))      # pontas dos dedos em brasa
    P += [q.pinta(quente) for q in mao(cx, 'cobre', 3.2, 1.1)]; P += [suja(q, 0, zw - 11, zw + 2, .85, 1.12, 4) for q in nas_maos(cx, 'dorso', lambda p, s, x: dorso(p, s, x, cx, .3), 'cobre', 3.4)]
    P += cx.par(suja(cano_m(cx, 'manopla', lambda p: faixa(C(p, .6 + .35 * ruido(p, 4)), p[..., 2], zw - .5, za), 'cobre', 3.5), 0, zw, za, .82, 1.1))
    def racha(p, s, x):
        u = x + s * (4.3 if s > 0 else 5.3); oz = zw; q = [(u - s, oy - 4.6, oz + 1), (u + s * .2, oy - 4.6, oz - 2.6), (u - s * 1.6, oy - 5.8, oz - 5.4), (u - s * 1.2, oy - 4.6, oz - 9.5)]; l = [(u + s * .2, oy - 4.6, oz - 2.6), (u + s * .9, oy - .6, oz - 4.6), (u + s * .4, oy + 3.4, oz - 3)]; g = [(u + s * .9, oy - .6, oz - 4.6), (u + s * .4, oy + .6, oz - 9)]
        return une(*(cone(p, a, b, 1.15, 1.15) for L in (q, l, g) for a, b in zip(L, L[1:])))
    P += nas_maos(cx, 'racha', racha, 'brasa', 4.9, .05, 'olho_racha_m')
    def veias(p):
        d = []
        for a0 in np.radians((-140, -68, 5, 120)):
            pt = [(ox + .6 + np.cos(a) * (R(z) + .9), oy + np.sin(a) * (R(z) + .9), z) for a, z in ((a0, zw + 2), (a0 + .32, zw + 6), (a0 - .1, zw + 9.5), (a0 + .2, za - 3))]; d += [cone(p, a, b, 1.05, .95) for a, b in zip(pt, pt[1:])]
        return np.minimum.reduce(d)
    P += cx.par(cano_m(cx, 'veias', veias, 'brasa', 4.3, .05, 'racha_c'))
    P += cx.par(cano_m(cx, 'aba', lambda p: faixa(C(p, 2.0), p[..., 2], za - 1.7 - .7 * np.cos(ang(p, ox, oy) + 1.2), za + 1.1), 'ouro', 4)); P += cx.par(cano_m(cx, 'pulso', lambda p: faixa(C(p, 1.7), p[..., 2], zw - .2, zw + 2.2), 'ouro', 4))
    P += cx.par(cano_m(cx, 'esmalte', lambda p: np.maximum(C(p, 1.7), np.abs(p[..., 2] - zw - 10.5 - 2.0 * np.arcsin(np.sin(ang(p, ox, oy) * 5)) / 1.57) - 1.3), 'lagrima', 3.5)); return P

def marcha_longa(cx):
    """joelhos de leão em ouro, pano de viagem vermelho, costura que brilha"""
    hx, per = cx.hx, cx.perna; P = [suja(q, 0, 36, 88, .82, 1.12) for q in na_coxa(cx, 'calcas', lambda p: per(p) + .5 * np.sin(p[..., 2] * .8 + 1.7 * np.sin(ang(p, hx, 0) + .6)) * ss(36, 44, p[..., 2]) + .9 * ss(36, 32, p[..., 2]), 'couro2', 3.5, passo=.7)]
    P.append(no_quadril(cx, 'fundilho', lambda p: elip(p, (0, .3, 89), (15, 10, 12)), 'couro2', 3.5, mat='calcas')); P.append(no_quadril(cx, 'cintura', lambda p: faixa(elip(p, (0, .3, 89), (16, 11, 30)), p[..., 2], 90, 95), 'couro', 4))
    P.append(no_quadril(cx, 'fivelao', lambda p: elip(p, (0, -11.6, 91), (5, 2, 5)), 'ouro', 4.3)); P.append(no_quadril(cx, 'bussola', lambda p: esfera(p, (0, -13.4, 91), 2.6), 'rubi', 4.2, mat='olho_bussola'))
    P += [suja(q, 0, 54, 88, .84, 1.12) for q in na_coxa(cx, 'coxote', lambda p: np.maximum(faixa(per(p) - 1.5, p[..., 2], 56 + .5 * (p[..., 1] > 0), 90), p[..., 1] - 5), 'couro', 4.1, z0=52, z1=93)]
    P += na_coxa(cx, 'costura', lambda p: np.maximum(faixa(per(p) - 2.8, p[..., 2], 54, 88), np.maximum(np.abs(p[..., 0] - hx - 1.0 - 2.4 * np.arcsin(np.sin(p[..., 2] * .34)) / 1.57) - 1.35, p[..., 1])), 'ambar', 3.9, .1, 'costura', z0=50, z1=90)
    def juba(p):
        q = p - v(hx, -4, 47.5); a = np.arctan2(q[..., 2], q[..., 0]); R_ = 8.9 + 1.5 * np.cos(a * 9); return np.maximum(np.hypot(q[..., 0], q[..., 2]) - R_ + .5 * np.abs(q[..., 1] + 1.5), np.abs(q[..., 1] + 1.0) - 3.2) * .8
    P += [q.pinta(lambda V, c: c * (1 + .16 * np.cos(np.arctan2(V[:, 2] - 47.5, np.abs(V[:, 0]) - hx) * 9))[:, None]) for q in joelho(cx, 'juba', juba, 'ouro', 2.9)]
    P += joelho(cx, 'leao', lambda p: sune(1.2, elip(p, (hx, -7.6, 48.6), (5.7, 4.6, 5.4)), elip(p, (hx, -11.2, 45.4), (3.0, 3.0, 2.7)), esfera(p, (hx - 4.6, -7.6, 53), 1.9), esfera(p, (hx + 4.6, -7.6, 53), 1.9)), 'ouro', 4.6)
    P += joelho(cx, 'olhar', lambda p: une(esfera(p, (hx - 2.8, -11.2, 50), 1.9), esfera(p, (hx + 2.8, -11.2, 50), 1.9)), 'rubi', 1.6, .05, 'olhar')
    P += na_coxa(cx, 'caneleira', lambda p: faixa(per(p) - .9, p[..., 2], 33, 44), 'couro', 3.8, z0=30, z1=47); P += pano_lateral(cx, 'pano_s', 3.9, 'ouro', 42, 2.6)
    cant = na_coxa(cx, 'cantil', lambda p: esfera(p, (hx + 10.5, -3.5, 67), 4.6), 'lagrima', 3.9, z0=58, z1=78)[:1]; rolo = na_coxa(cx, 'mapa', lambda p: cone(p, (hx + 9.5, -6.5, 70), (hx + 10.5, 5, 67), 2.7, 2.7), 'papel', 4, z0=58, z1=78)[1:]; return P + cant + rolo

def passos_do_andarilho(cx):
    """botas gastas de estrada com asas de vento no tornozelo"""
    hx = cx.hx; P = [suja(q, 0, 0, 38, .78, 1.14) for q in no_pe(cx, 'couro_b', lambda p: bota(p, cx) + .4 * np.sin(p[..., 2] * .75 + 1.6 * np.sin(ang(p, hx, 0))) * ss(10, 16, p[..., 2]), 'couro', 4.1)] + [q.pinta(lambda V, c: mix(c, hexc(cor('couro2', 2.4)), V[:, 2] < .7)) for q in solado(cx, 'ouro', 3.5, 1.9)]
    barra = lambda a: 27.5 + 2.0 * np.sin(a * 5 + .5)
    P += no_pe(cx, 'barra_a', lambda p: faixa(cano(p, cx, 2.0), p[..., 2], barra(ang(p, hx, 0)), ZC), 'pano_a', 4.2, lo=(-14, -14, 22)); P += no_pe(cx, 'boca', lambda p: faixa(cano(p, cx, 2.8), p[..., 2], ZC - 1.4, ZC + 1.2), 'ouro', 4.1, lo=(-14, -14, 35))
    def pena(p, i):      # três penas em leque, da raiz no tornozelo para trás e para cima
        a = np.array((hx + 7.6, 1.5, 18.)); d = nzv(((.50, .45, .80), (.52, .66, .58), (.50, .84, .26))[i]); c = (28, 25, 19)[i]; q = p - a.astype(F); u = q @ d; n = nzv(np.cross(d, (0, .6, -.8))); w = q - u[..., None] * d; h = np.abs(w @ n); l = np.sqrt(np.maximum((w * w).sum(-1) - h * h, 0)); t = np.clip(u / c, 0, 1)
        return np.maximum(np.maximum(h - 1.3, l - (1.8 + 3.4 * np.sin(np.pi * np.minimum(t * .85 + .12, 1)))), np.maximum(-u, u - c)) * .85
    for i, (m, tm) in enumerate((('pano_a', 5.1), ('lagrima', 4.6), ('lagrima', 3.8))): P += no_pe(cx, f'pena{i}', lambda p: pena(p, i), m, tm, .2, lo=(2, -5, 6), hi=(28, 30, 50))
    return P + no_pe(cx, 'engaste_b', lambda p: elip(p, (hx + 7.6, -2, 19), (3.0, 4.2, 4.2)), 'ouro', 4.3, lo=(0, -10, 11), hi=(14, 8, 28)) + no_pe(cx, 'gema', lambda p: esfera(p, (hx + 9.2, -3.2, 19.3), 2.7), 'lagrima', 5, .5, 'olho_gema_b', lo=(2, -10, 11), hi=(16, 8, 28))
LENDARIOS = {'maos-do-oleiro': maos_do_oleiro, 'marcha-longa': marcha_longa, 'passos-do-andarilho': passos_do_andarilho}
