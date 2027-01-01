s=open('cara.py').read()
a=s.index("def mechas(id):"); b=s.index("def cabelo(id):")
s=s[:a]+'''def mechas(id):
    rg = np.random.default_rng(4); M = []
    if id == 'hero-m':
        # nuca: fios compridos que descem do topo; por cima, uma camada mais curta que vira a ponta
        for az in np.linspace(-100, 100, 7): M.append((geo(az * .55, az, 62, -44 + 12 * abs(az) / 100, .07, .07, 20), 5.9, 2.5))
        for az in np.linspace(-118, 118, 8): M.append((geo(az * .5 - 6, az + 5, 84, -20 + 14 * (abs(az) > 90) + rg.uniform(-6, 6), .12, .17, 20), 5.6, 2.8))
        for az in (-96, -48, 2, 50, 98): M.append((geo(az * .5 - 14, az + 10, 90, 20 + rg.uniform(-6, 6), .18, .21, 18), 5.2, 2.7))
        for g in (1, -1): M.append((bez4([(g * 12, -4, 9), (g * 15.6, -5, 5), (g * 15.2, -5.5, -2), (g * 13.0, -7.4, -9)], 14), 2.7, 1.5))
        r = (-3.0, 2, 19.4)      # franja nasce perto do topo e cai para a esquerda do personagem
        for a, b, c, w in (((-12, -6, 22), (-17.5, -11, 14), (-15.4, -12.6, 3.5), 4.2), ((-8, -12, 24), (-13, -16.5, 17), (-11.0, -16.6, 6.5), 4.0), ((0, -14, 25.5), (3, -19, 19), (0.2, -18.0, 8.2), 4.4), ((6, -11, 25.5), (12, -17, 19.5), (9.0, -17.0, 6.4), 4.6), ((10, -4, 24.5), (17.8, -10.5, 18), (16.4, -12.6, 4.0), 4.4)): M.append((bez4([r, a, b, c], 18), w, 2.5))
        M.append((bez4([(-1, 5, 19), (2, -3, 26.5), (8, -9, 25.5), (14.5, -9, 18)], 16), 4.0, 2.4)); M.append((bez4([(1, 6, 19), (-5, 1, 26), (-12, -4, 24.5), (-17, -4, 15)], 16), 4.0, 2.4))
    else:
        nuca = np.array([0, 18.6, -4.0]); ris = lambda s: np.array([2.5 - 2.5 * s, -11 + 20 * s, 16.4 + 3.4 * np.sin(np.pi * (.25 + .6 * s))])      # risca do cabelo, um pouco para o lado
        for g in (1, -1):
            for s, zz, w in ((.02, -5, 4.6), (.22, -1, 4.8), (.42, 3.5, 4.8), (.62, 8, 4.8), (.82, 12, 4.6)):      # da risca para a trança, contornando a cabeça
                a = ris(s); M.append((bez4([a, a + (g * 10, 0, 2.2), (g * (19.5 - 4 * s), 4 + 9 * s, zz), nuca + (g * 1.6, -.6, (zz + 5) * .28)], 20), w, 2.4))
            M.append((bez4([(g * 10, -4, 11), (g * 18, -2, 3), (g * 17, 10, -10), nuca + (g * 1, -.5, -3)], 16), 4.4, 2.2))
        M.append((bez4([(0, 6, 19.5), (0, 15, 21), (0, 21.5, 10), nuca], 18), 5.4, 2.3))
        r = (2.5, -7, 18.0)
        M += [(bez4([r, (11, -14, 19.5), (17.2, -12.5, 6), (13.4, -13.6, -12)], 20), 3.4, 2.0), (bez4([r, (-9, -15, 20.5), (-17.6, -12.5, 7), (-13.8, -13.2, -15)], 20), 3.6, 2.0),
              (bez4([r, (8, -16, 21), (15, -15.8, 13), (12.6, -15.8, 1.5)], 18), 3.7, 2.1), (bez4([r, (-3, -17, 21.5), (-11, -17.8, 15), (-11.8, -16.4, 2.6)], 18), 4.1, 2.2), (bez4([r, (-1, -15.5, 21.5), (-6, -18.4, 17), (-5.8, -17.6, 6.6)], 16), 3.3, 2.0)]
    return M
'''+s[b:]
s=s.replace("rosto em","rosto em")
s=s.replace("z + 11.6 - .10 * np.maximum(ax - 1.5, 0) ** 1.5","z + 11.7 - .16 * np.maximum(ax - .8, 0) ** 1.5")
s=s.replace("(.20 if not fem else .13)","(.11 if not fem else .07)").replace("(3.1 if not fem else 4.0)","(3.5 if not fem else 4.3)").replace("+ .12; k = ss(es","; k = ss(11.2, 10.4, ax) * ss(-6, -8, y) * ss(es")
s=s.replace("(ex < 5.0) * fr; cor","(ex < 4.9) * ss(-6.5, -8, y); cor")
s+='''
# ------------------------------------------------------------ mãos, cachecol e acertos na roupa de viajante
def mao(id, lado, c, zw, ox, oy):
    """punho de luva: palma arredondada, quatro dedos fechados e polegar por cima. O cabo passa pelo eixo Y."""
    x0 = lado * ox; s = lado; z = zw - 6.2; k = 1 if id == 'hero-m' else .9
    def palma(p): return sune(2, elip(p, (x0 + s * 1.2, oy, z + .4), (3.2 * k, 4.9 * k, 4.9 * k)), cone(p, (x0, oy, zw + 1.5), (x0, oy, z + 3), 3.9 * k, 3.7 * k))
    ps = [(palma, None)]
    for i in range(4):
        y = oy + (-3.9 + i * 2.55) * k; r = (1.55, 1.65, 1.6, 1.4)[i] * k
        ps.append((lambda p, y=y, r=r: sune(.5, cone(p, (x0 + s * 2.2, y, z - 3.2), (x0 - s * 1.2, y, z - 4.9), r, r), cone(p, (x0 - s * 1.2, y, z - 4.9), (x0 - s * 3.4, y, z - 2.2), r, r * .95), cone(p, (x0 - s * 3.4, y, z - 2.2), (x0 - s * 2.4, y, z + .6), r * .95, r * .85)), i))
    ps.append((lambda p: sune(.5, cone(p, (x0 - s * .6, oy - 4.2 * k, z + 3), (x0 - s * 3.6, oy - 4.6 * k, z + 1.0), 1.7 * k, 1.6 * k), cone(p, (x0 - s * 3.6, oy - 4.6 * k, z + 1.0), (x0 - s * 4.0, oy - 2.2 * k, z - 1.4), 1.6 * k, 1.35 * k)), 9))
    V, T, C, G, n = [], [], [], [], 0; lu = H(c['luva'])
    for j, (f, q) in enumerate(ps):
        m = esculpe('maoL' if lado > 0 else 'maoR', f, (x0 - 9, oy - 9, z - 9), (x0 + 9, oy + 9, zw + 4), .45, lu, 'maoL' if lado > 0 else 'maoR', .12, 'mao'); V.append(m.V); T.append(m.T + n); n += len(m.V); G.append(np.full(len(m.V), 0 if q is None else 1)); C.append(np.broadcast_to(lu * (1.0 if q is None else 1.10), m.V.shape))
    nm = 'maoL' if lado > 0 else 'maoR'; P = Peca(nm, np.concatenate(V), np.concatenate(T), np.concatenate(C).clip(0, 1), nm, .12, 'mao'); P.cor = np.concatenate(C).clip(0, 1).astype('f4'); P.grupo = np.concatenate(G); return P
def cachecol(id, c):
    """duas voltas de pano grosso, com dobras em diagonal, e o nó com a ponta caída"""
    k = 1 if id == 'hero-m' else .88; out = []
    def volta(nome, ce, R0, r0, ax, esc, n, tor, fo):
        def f(p):
            q = p - v(*ce); a = np.arctan2(q[..., 1], q[..., 0]); rr = np.hypot(q[..., 0], q[..., 1]) - R0; th = np.arctan2(q[..., 2] - q[..., 1] * ax[1], rr); w = a * n + th * tor + .6 * np.sin(a * 2 + fo); d = toro(p, ce, R0, r0, 1.0, ax, esc)
            return (d - .85 * (np.abs(np.sin(w * .5)) ** .7 - .55)) * .8
        m = esculpe(nome, f, (-26, -25, 122), (26, 26, 153), .6, H(c['capa']), 'peito', .02, 'capa')
        q = m.V - v(*ce); a = np.arctan2(q[:, 1], q[:, 0]); th = np.arctan2(q[:, 2] - q[:, 1] * ax[1], np.hypot(q[:, 0], q[:, 1]) - R0); w = a * n + th * tor + .6 * np.sin(a * 2 + fo)
        m.cor = (m.cor * (.80 + .34 * np.abs(np.sin(w * .5)) ** .6)[:, None]).clip(0, 1).astype('f4'); return m
    out.append(volta('cachecol2', (0, .6, 136.4), 15.2 * k, 4.3, (.10, .20, 1), (1.10, 1), 5, 1.6, .5)); out.append(volta('cachecol1', (0, 1.0, 141.6), 11.6 * k, 4.0, (-.10, .26, 1), (1.05, 1), 4, -1.5, 2.)); return out
def veste_nova(id, ps, c, sk):
    zw = sk.ombz - sk.bra - sk.ante; ox, oy = sk.ombx, sk.omby; ps = [p for p in ps if p.nome not in ('capuz', 'maoL', 'maoR')]; ze = sk.ombz - sk.bra
    for p in ps:
        if p.nome in ('mangaL', 'mangaR'):      # a manga some por dentro do braçal
            x0 = ox if p.nome[-1] == 'L' else -ox; t = ss(ze - 2, ze - 5, p.V[:, 2])[:, None]; e = v(x0, oy, 0); q = p.V - e; q[:, :2] *= 1 - .22 * t; p.V = (q + e).astype('f4')
        if p.nome == 'broche': p.V = (p.V + v(-1.5, -4.2, -4.0)).astype('f4')
    return ps + cachecol(id, c)
'''
open('cara.py','w').write(s)
t=open('t1.py').read()
t=t.replace("""    nm = [x""","""    import heroi, estilo; c = heroi.CORES[id]; sk = motor_sk(id)
    if cj == '0': ps = cara.veste_nova(id, ps, c, sk); zw = sk.ombz - sk.bra - sk.ante; ps += [cara.mao(id, l, c, zw, sk.ombx, sk.omby) for l in (1, -1)]
    nm = [x""").replace("def monta","def motor_sk(id):\n    import base; return base.modelo(id)['sk']\ndef monta")
open('t1.py','w').write(t)
