"""Efeitos das habilidades em pixel art, todos calculados: efeitos.py <destino> [previa.png]
Mesma escala dos personagens (1 px de arte = 2 unidades do mundo). O que aponta para algum lado aponta para +X.
Áreas no chão são achatadas por CHAO, igual a src/shared/math.ts."""
import sys, os, json, numpy as np
from PIL import Image, ImageDraw
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scipy.ndimage import gaussian_filter
from atlas import empacota
CHAO = .72; PI = np.pi
rgb = lambda h: (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), int(h[7:9], 16) if len(h) > 7 else 255)
P = dict(
    fogo=['#3a1220', '#7c1d18', '#c43b17', '#f27c1e', '#ffc445', '#fff4bd'], gelo=['#1d3f78', '#2f74b8', '#57b2e2', '#9be0f5', '#d8f8ff', '#ffffff'],
    raio=['#2a2a7c', '#3c5bd0', '#5b9cf5', '#9fd6ff', '#e0f6ff', '#ffffff'], arcano=['#35195e', '#6a2ba8', '#a04be0', '#cf86f7', '#f0c6ff', '#ffffff'],
    ouro=['#5a2c10', '#a8591a', '#e39a2b', '#ffce55', '#fff0a8', '#ffffff'], aco=['#3b4a6b', '#6d83ad', '#a3b9d9', '#d3e2f5', '#f3f8ff', '#ffffff'],
    vento=['#2f6b62', '#4f9f8c', '#83cdb2', '#b9ecd2', '#e6fff2', '#ffffff'], sangue=['#3d0d18', '#7d1722', '#bf2b2c', '#ee5a3f', '#ffa883', '#fff0e0'],
    sombra=['#0f0a1c', '#241640', '#43276e', '#6c45a6', '#a583d8', '#e2d2ff'], fumo=['#23262e', '#3a3f4b', '#565d6c', '#7b8494', '#a5aebb', '#d0d6de'],
    veneno=['#16301c', '#2f6b26', '#5fa82c', '#9bd63f', '#d6f57c', '#fbffdc'], agua=['#0f2f3a', '#1d5a63', '#3a938f', '#74c9b8', '#bfeedd', '#ffffff'],
    terra=['#2c2119', '#4a3627', '#6d533a', '#937453', '#bb9c74', '#e0c9a0'])
RNG = np.random.default_rng(7)
def tecido(e):
    n = sum(gaussian_filter(RNG.standard_normal((256, 256)), s, mode='wrap') * s for s in (e, e / 2)); r = np.argsort(np.argsort(n.ravel())).reshape(n.shape); return r / r.max()
N1, N2, N3 = tecido(3.2), tecido(5), tecido(2)
def rd(n, X, Y): return n[np.floor(Y).astype(int) % 256, np.floor(X).astype(int) % 256]
def grade(w, h): y, x = np.mgrid[:h, :w]; return x - w / 2 + .5, y - h / 2 + .5
def rampa(v, pal, mask=None):
    """valor 0..1 -> cor chapada; abaixo de 0, transparente"""
    C = np.array([rgb(c) for c in P[pal]] if isinstance(pal, str) else [rgb(c) for c in pal], np.uint8); i = np.clip((v * len(C)).astype(int), 0, len(C) - 1); o = C[i]; o[(v <= 0) if mask is None else ~mask | (v <= 0)] = 0; return o
def suave(t): t = np.clip(t, 0, 1); return 1 - (1 - t) ** 3
def tela(w, h): im = Image.new('RGBA', (w, h)); return im, ImageDraw.Draw(im)
F = {}
def poe(nome, quadros): F[nome] = [np.asarray(q, np.uint8) for q in quadros]

# ---------- fogo ----------
def cometa(w, h, hx, R, L, i, n, pal, rocha=0):
    X, Y = grade(w, h); s = (hx - X) / L; f = i / n * 256
    yy = Y + np.sin(X * .22 + i / n * 2 * PI) * 2.2 * np.clip(s, 0, 1)
    larg = R * np.clip(1 - s, 0, 1) ** .75; cauda = np.where((s > 0) & (s < 1), 1 - np.abs(yy) / np.maximum(larg, .5), -1); r = np.hypot(X - hx, Y)
    n1 = rd(N1, X + f, Y * 1.3 + 40); v = np.maximum(1.25 - r / R, cauda * (1 - .55 * np.clip(s, 0, 1))) + (n1 - .5) * (.35 + 1.15 * np.clip(s, 0, 1)); v = np.where((v > .06) & (r < R * 1.12 + np.clip(s, 0, 1) * 99), v, 0)
    o = rampa(np.clip(v * .95, 0, 1), pal)
    if rocha:
        q = rd(N2, X * 1.5 + 90, Y * 1.5 + 11); k = r - rocha - (q - .5) * 5 < 0; m = np.clip(.62 - (X - hx) * .02 - Y * .025 + (q - .5) * .5, .02, .99); o[k] = rampa(m, ['#1f1418', '#3a2628', '#5a3c38', '#8a5a48', '#e07a2c'])[k]; o[k & (np.abs(rd(N3, X + 30, Y) - .5) < .055)] = rgb('#ffb340')
    return o
poe('fireball', [cometa(64, 34, 16, 11, 42, i, 8, 'fogo') for i in range(8)])
poe('spark', [cometa(34, 18, 8, 5.2, 20, i, 6, 'ouro') for i in range(6)])
poe('meteor', [cometa(140, 72, 36, 27, 98, i, 8, 'fogo', 18) for i in range(8)])
def explosao(R, n, pal, fumaca=True):
    S = int(R * 2 + 14); X, Y = grade(S, S); r = np.hypot(X, Y); L = []; c = P[pal]; cores = (['#221a22', '#3b2c30'] if fumaca else []) + c
    for i in range(n):
        t = (i + .6) / n; Rt = R * (.35 + .65 * suave(t * 1.5)); a, b = rd(N2, X + 17, Y - t * 22), rd(N1, X * 1.2 + 70, Y - t * 34)
        corpo = (Rt - r) / R * 2.4 + (a - .5) * 1.15; quente = (1.22 if fumaca else .98) - t * 1.35 + (b - .5) * .55 + (Rt - r) / R * .45; m = (corpo > 0) & (b > (t - .42) * 1.75)
        if t > .3: m &= r > Rt * (t - .3) * .9 - 4 + (a - .5) * 12
        L.append(rampa(np.clip(quente, .02, .999), cores, m))
    return L
for nome, R, n, pal, f in (('blast-fire', 46, 12, 'fogo', 1), ('blast-meteor', 92, 14, 'fogo', 1), ('blast-arcane', 52, 11, 'arcano', 0), ('pop-fire', 17, 8, 'fogo', 1), ('pop-gold', 14, 7, 'ouro', 0), ('pop-storm', 17, 7, 'raio', 0), ('pop-arcane', 17, 8, 'arcano', 0), ('pop-wind', 15, 7, 'vento', 0)): poe(nome, explosao(R, n, pal, f))
def chama(w, h, i, n, pal, sem):
    X, Y = grade(w, h); b = h / 2 - 1; s = (b - Y) / (h - 3); d = np.sin(s * 5 - i / n * 2 * PI) * 1.8 * s; larg = w * .42 * np.clip(1 - s, 0, 1) ** .7 * np.clip(s * 9 + .45, 0, 1)
    v = 1 - np.abs(X + d) / np.maximum(larg, .4) + (rd(N1, X + sem, Y + i / n * 256) - .5) * (.4 + .9 * s); return rampa(np.clip(v * (1.08 - s * .55), 0, 1), pal, (v > .1) & (s > 0) & (s < 1))
poe('flame', [chama(20, 30, i, 8, 'fogo', 10) for i in range(8)])
poe('flame-big', [chama(30, 44, i, 8, 'fogo', 90) for i in range(8)])

# ---------- gelo ----------
def cristal(d, x, y, alt, larg, inc, pal='gelo', k=1):
    tx, ty = x + inc, y - alt; c = [rgb(q) for q in P[pal]]; d.polygon([(x - larg, y), (x - larg * .8 + inc * .5, y - alt * .62), (tx, ty), (x + larg * .8 + inc * .5, y - alt * .55), (x + larg, y)], fill=c[2], outline=c[0])
    d.polygon([(x - larg * .1, y - 1), (x + inc * .5, y - alt * .55), (tx, ty + 2), (x + larg * .7 + inc * .5, y - alt * .5), (x + larg * .7, y - 1)], fill=c[1]); d.line([(x - larg * .45, y - 2), (x - larg * .35 + inc * .5, y - alt * .6), (tx, ty + 1)], fill=c[4 if k else 3])
def some(im, k, sem=0):
    a = np.asarray(im).copy(); X, Y = grade(a.shape[1], a.shape[0]); a[rd(N3, X + sem, Y) < k] = 0; return a
def nova(R, n):
    g = np.random.default_rng(3); it = []
    for anel, q in ((.32, 7), (.62, 13), (.92, 20)):
        for j in range(q): a = (j + g.uniform(-.25, .25) + anel) / q * 2 * PI; r = R * anel * g.uniform(.94, 1.04); it.append((np.sin(a) * r * CHAO, np.cos(a) * r, anel, g.uniform(14, 22) * (.8 + .45 * anel), g.uniform(3, 4.6), np.cos(a) * 7))
    W, H = int(2 * R + 30), int(2 * R * CHAO + 50); L = []
    for i in range(n):
        t = i / (n - 1); im, d = tela(W, H); X, Y = grade(W, H); cy = 14
        for y, x, anel, alt, larg, inc in sorted(it):
            k = suave((t - anel * .28) * 6)
            if k > .05: cristal(d, W / 2 + x, H / 2 + cy + y, alt * k, larg, inc * k)
        o = some(im, max(0, (t - .55) / .45) * 1.02); rr = np.hypot(X, (Y - cy) / CHAO); f = R * suave(t * 2.2)
        an = (np.abs(rr - f) < 3.4 * (1 - t) + .6) & (t < .5); base = np.zeros_like(o); base[an] = rgb('#d8f8ff'); base[(rr < f) & (rd(N1, X, Y) > .62 + t * .4)] = rgb('#57b2e2a0'); m = o[..., 3] == 0; o[m] = base[m]; L.append(o)
    return L
poe('nova', nova(75, 14))
def estilhaco(R, n, pal, q=11):
    g = np.random.default_rng(5); L = []; A = [(2 * PI * (j + g.uniform(-.3, .3)) / q, g.uniform(.65, 1), g.uniform(3, 5.5)) for j in range(q)]; S = int(2 * R + 10); c = [rgb(x) for x in P[pal]]
    for i in range(n):
        t = (i + .5) / n; im, d = tela(S, S); e = suave(t * 1.3); m = S / 2
        for a, k, l in A:
            r1, r0 = R * k * e, R * k * max(0, e * 1.5 - .75); w = l * (1 - t) + .5; u, v = np.array([np.cos(a), np.sin(a)]), np.array([-np.sin(a), np.cos(a)]); pt = lambda r, s: tuple(m + u * r + v * s)
            d.polygon([pt(r0, 0), pt((r0 + r1) * .55, w), pt(r1, 0), pt((r0 + r1) * .55, -w)], fill=c[3], outline=c[1]); d.line([pt(r0, 0), pt(r1, 0)], fill=c[5])
        if t < .35: rr = R * .4 * (1 - t * 2); d.ellipse([m - rr, m - rr, m + rr, m + rr], fill=c[5])
        L.append(some(im, max(0, t - .6) * 1.6))
    return L
poe('blast-frost', estilhaco(50, 10, 'gelo', 15)); poe('pop-frost', estilhaco(18, 8, 'gelo', 9)); poe('hit', estilhaco(19, 6, 'aco', 7)); poe('crit', estilhaco(32, 7, 'ouro', 10))
def lanca(i, n):
    im, d = tela(58, 22); c = [rgb(x) for x in P['gelo']]; m = 11; X, Y = grade(58, 22)
    d.polygon([(8, m), (30, m - 5), (55, m), (30, m + 5)], fill=c[2], outline=c[0]); d.polygon([(10, m), (31, m - 4), (53, m)], fill=c[4]); d.line([(12, m), (52, m)], fill=c[5]); d.polygon([(16, m - 2), (22, m - 8), (30, m - 4)], fill=c[3], outline=c[1]); d.polygon([(16, m + 2), (24, m + 8), (31, m + 4)], fill=c[1], outline=c[0])
    o = np.asarray(im).copy(); s = (X < -12) & (np.abs(Y) < 6) & (rd(N3, X + i / n * 256, Y) > .74) & (o[..., 3] == 0); o[s] = c[4]; return o
poe('iceLance', [lanca(i, 6) for i in range(6)])
im, d = tela(34, 16)
for x, a, k in ((6, 7, -2), (27, 8, 3), (12, 10, -2), (21, 11, 2), (16, 6, 0)): cristal(d, x, 14, a, 3, k)
poe('frost-feet', [im])

# ---------- raio ----------
def ziguezague(g, a, b, amp, n):
    a, b = np.array(a, float), np.array(b, float); u = b - a; v = np.array([-u[1], u[0]]) / np.linalg.norm(u); return [tuple(a + u * k / n + v * (g.uniform(-amp, amp) if 0 < k < n else 0)) for k in range(n + 1)]
def traco(d, pts, pal, w): c = [rgb(x) for x in P[pal]]; [d.line(pts, fill=c[q], width=l, joint='curve') for q, l in ((1, w + 4), (2, w + 2), (5, w)) if l > 0]
def queda(i, n, sem):
    g = np.random.default_rng(sem + i // 2); im, d = tela(64, 190); t = i / n; p = ziguezague(g, (32 + g.uniform(-16, 16), 0), (32, 176), 9, 11); w = [3, 3, 2, 1, 1, 1][min(i, 5)]
    for k in (4, 7): traco(d, ziguezague(g, p[k], (p[k][0] + g.choice([-1, 1]) * g.uniform(12, 22), p[k][1] + 34), 4, 4), 'raio', 1 if i < 3 else 0)
    traco(d, p, 'raio', w); e = 14 * (1 - t * .6); d.ellipse([32 - e, 176 - e * .5, 32 + e, 176 + e * .5], fill=rgb('#9fd6ff')); d.ellipse([32 - e * .6, 176 - e * .3, 32 + e * .6, 176 + e * .3], fill=rgb('#ffffff')); return some(im, max(0, t - .35) * 1.4, sem)
poe('strike', [queda(i, 7, 20) for i in range(7)]); poe('strike2', [queda(i, 7, 60) for i in range(7)])
def elo(i):
    g = np.random.default_rng(100 + i); im, d = tela(64, 26); traco(d, ziguezague(g, (0, 13), (63, 13), 6, 7), 'raio', 2); return im
poe('arc', [elo(i) for i in range(6)])
def esferaraio(i):
    g = np.random.default_rng(200 + i); im, d = tela(44, 30); [traco(d, ziguezague(g, (30, 15), (30 + 13 * np.cos(a), 15 + 12 * np.sin(a)), 3, 3), 'raio', 1) for a in g.uniform(0, 2 * PI, 4)]; traco(d, ziguezague(g, (30, 15), (2, 15), 5, 5), 'raio', 1); d.ellipse([25, 10, 35, 20], fill=rgb('#e0f6ff'), outline=rgb('#5b9cf5')); return im
poe('lightning', [esferaraio(i) for i in range(6)])
def nuvem(i, n):
    X, Y = grade(116, 50); f = i / n * 2 * PI; b = [(-32, 5, 17), (-12, -3, 21), (12, -5, 22), (34, 4, 17), (0, 8, 22)]; v = np.max([1 - np.hypot(X - x - np.sin(f + x) * 1.6, (Y - y) * 1.35) / r for x, y, r in b], 0) + (rd(N2, X + i * 256 / n, Y) - .5) * .28
    o = rampa(np.clip(.95 - (Y + 20) / 46 + v * .25, .02, .99), ['#1d1f3d', '#2c3059', '#43497c', '#646ea6', '#94a2d0'], v > 0)
    if i in (2, 3, 6): m = (v > .25) & (rd(N1, X + 9 * i, Y) > .72); o[m] = rgb('#e0f6ff')
    return o
poe('cloud', [nuvem(i, 8) for i in range(8)])

# ---------- runas ----------
GLIFOS = [[[(0, 0), (0, 1)], [(0, 0), (.6, .3)], [(0, .35), (.6, .65)]], [[(0, 0), (0, 1)], [(0, .2), (.6, .5), (0, .8)]], [[(.3, 0), (.3, 1)], [(0, 0), (.3, .35), (.6, 0)]], [[(0, 1), (0, 0), (.6, .4), (0, .55), (.6, 1)]], [[(0, 0), (.6, 1)], [(.6, 0), (0, 1)]], [[(.6, 0), (0, .5), (.6, 1)], [(0, .5), (.6, .5)]], [[(0, 0), (0, 1)], [(.6, 0), (.6, 1)], [(0, .3), (.6, .7)]], [[(.3, 0), (.6, .3), (.3, .6), (0, .3), (.3, 0)], [(.3, .6), (.3, 1)]]]
def runas(R, i, n, pal, forma, claro=0):
    z = 4; S = int(R * 2 + 6); im = Image.new('L', (S * z, S * z)); d = ImageDraw.Draw(im); c = S * z / 2; g = i / n * 2 * PI / 3; lw = int(z * (1.5 if R > 34 else 1.2))
    circ = lambda r, w: d.ellipse([c - r * z, c - r * z, c + r * z, c + r * z], outline=255, width=int(w)); pt = lambda a, r: (c + np.cos(a) * r * z, c + np.sin(a) * r * z); band = max(7, R * .17); r1 = R - band
    circ(R, lw * 1.5); circ(r1, lw); q = 12 if R > 34 else 9; gl = GLIFOS[:q // 3]
    for k in range(q):
        a = g + k * 2 * PI / q; h = band * .56; r0 = r1 + band * .22; u, v = np.array([np.cos(a), np.sin(a)]), np.array([-np.sin(a), np.cos(a)])
        for l in gl[k % len(gl)]: d.line([tuple(c + z * (u * (r0 + h * (1 - y)) + v * (x - .3) * h * 1.1)) for x, y in l], fill=255, width=lw)
    for rot, m in ((-g, forma), (-g + PI / forma, forma) if forma == 3 else (-g, 0)):
        if m: ps = [pt(rot + k * 2 * PI / m, r1) for k in range(m)]; d.line(ps + ps[:2], fill=255, width=lw)
    if forma == 6: d.line([p for k in range(7) for p in [pt(-g + k * PI / 3 * 2, r1 * .98)]], fill=255, width=lw); d.line([pt(-g + PI / 3 + k * PI / 3 * 2, r1 * .98) for k in range(5)], fill=255, width=lw)
    circ(r1 * .48, lw); circ(r1 * .14, lw)
    A = np.asarray(im.resize((S, int(S * CHAO)), Image.BOX), float) / 255; cor = [rgb(x) for x in P[pal]]; H = A.shape[0]; X, Y = grade(S, H); rr = np.hypot(X, Y / CHAO); o = np.zeros((H, S, 4), np.uint8)
    o[rr < R] = (*cor[1][:3], 58); o[(rr < R) & (rr > r1)] = (*cor[0][:3], 120); o[A > .16] = (*cor[2][:3], 235); o[A > .36] = cor[3]; o[A > .62] = cor[4]; return o
for nome, R, pal, forma in (('rune-flames', 55, 'fogo', 3), ('rune-rain', 65, 'vento', 4), ('rune-storm', 52, 'raio', 6), ('rune-meteor', 88, 'fogo', 6), ('rune-trap', 41, 'ouro', 3), ('rune-nova', 75, 'gelo', 6), ('cast-fire', 26, 'fogo', 3), ('cast-ice', 26, 'gelo', 6), ('cast-storm', 26, 'raio', 3), ('cast-arcane', 26, 'arcano', 6), ('cast-wind', 26, 'vento', 3), ('cast-gold', 30, 'ouro', 6)):
    n = 12 if forma != 4 else 12; poe(nome, [runas(R, i, n, pal, 3 if forma == 4 else forma) for i in range(n)])

# ---------- cortes ----------
def corte(R, meio, T, n, pal, volta=False):
    S = int(R * 2 + 8); X, Y = grade(S, S); r = np.hypot(X, Y); a = np.arctan2(Y, X); L = []
    for i in range(n):
        t = (i + 1) / n; cab = -meio + 2 * meio * suave(t * 2.3); cau = -meio + 2 * meio * suave(t * 1.1 - .55); b = a
        if volta: cab = 2 * PI * suave(t * 1.5); cau = cab - min(cab, 5.2 * (1 - t) ** .6); b = cau + np.mod(a - cau, 2 * PI)
        u = (b - cau) / max(cab - cau, 1e-3); th = T * np.sin(PI * np.clip(u, 0, 1) ** 1.5 * .93 + .03) * (1 - t * .45); m = (u > 0) & (u < 1) & (r < R) & (r > R - th); v = np.clip(u, 0, 1) * .55 + (r - R + th) / np.maximum(th, .5) * .55 - t * .22 + (rd(N3, b * 26, r * .5) - .5) * .25
        m &= rd(N3, b * 30, r) > (t - .6) * 1.9; L.append(rampa(np.clip(v, .02, .99), pal, m))
    return L
for nome, pal, T in (('slash', 'aco', 17), ('slash-gold', 'ouro', 24), ('slash-cyan', 'gelo', 22), ('slash-red', 'sangue', 19)): poe(nome, corte(48, 1.15, T, 7, pal))
poe('whirl', corte(57, PI, 20, 10, 'aco', True))
def ponta(w, h, n, pal):
    X, Y = grade(w, h); L = []
    for i in range(n):
        t = (i + 1) / n; f = w * min(1, .45 + t * 1.2); c = w * max(0, t * 1.15 - .3); x = X + w / 2; u = (x - c) / max(f - c, 1); larg = h * .46 * np.clip(u, 0, 1) ** .8 * np.clip((1 - u) * 3.2, 0, 1) * (1.1 - t * .7); v = 1 - np.abs(Y) / np.maximum(larg, .3); L.append(rampa(np.clip(v * .9 + .1 + (rd(N3, X * .5 - i * 9, Y) - .5) * .3, .02, .99), pal, (v > 0) & (u > 0) & (u < 1)))
    return L
poe('thrust', ponta(74, 26, 7, 'aco')); poe('thrust-gold', ponta(82, 18, 7, 'ouro')); poe('thrust-red', ponta(76, 34, 8, 'sangue'))
def rajada(R, n):
    S = R * 2 + 6; X, Y = grade(S, S); r = np.hypot(X, Y); a = np.arctan2(Y, X); L = []
    for i in range(n):
        t = (i + .5) / n; v = np.zeros((S, S))
        for k in range(5): f = R * (t * 1.55 - k * .17); th = 7 - k * .6; m = np.clip(1 - np.abs(r - f + np.abs(a) * 9) / th, 0, 1) * (np.abs(a) < .74 - .05 * (k % 2)) * (f > 8) * (r < R); v = np.maximum(v, m * (1 - k * .1))
        v += (rd(N1, r * .6 - i * 14, a * 40) - .5) * .7 * (v > 0); L.append(rampa(np.clip(v * 1.05 - t * .3, 0, .99), 'vento', v > .22 + t * .3)[:, S // 2:])
    return L
poe('gale', rajada(105, 11))
def fenda(w, h, n):
    g = np.random.default_rng(11); p = ziguezague(g, (0, h / 2), (w - 2, h / 2), 7, 9); ram = [ziguezague(g, p[k], (p[k][0] + 20, h / 2 + s * g.uniform(12, h * .45)), 3, 3) for k, s in ((1, 1), (3, -1), (4, 1), (6, -1), (7, 1))]; L = []
    for i in range(n):
        t = i / (n - 1); im, d = tela(w, h); q = suave(t * 3)
        for pts, l in [(p, 4)] + [(r, 2) for r in ram]:
            pts = [x for x in pts if x[0] <= w * q + 2]
            if len(pts) > 1: d.line(pts, fill=rgb('#241a18'), width=l + 3); d.line(pts, fill=rgb(['#fff0a8', '#ffce55', '#f27c1e', '#c43b17', '#7c1d18', '#3a1220'][min(5, int(t * 6))]), width=l)
        L.append(some(im, max(0, t - .7) * 3.2))
    return L
poe('crack', fenda(106, 54, 10))
def pedras(n):
    g = np.random.default_rng(13); it = [(g.uniform(-12, 12), g.uniform(-1, 1) * 22, g.uniform(26, 46), g.integers(2, 6)) for _ in range(11)]; L = []; X, Y = grade(64, 60)
    for i in range(n):
        t = (i + .5) / n; im, d = tela(64, 60); r = np.hypot(X, (Y - 20) * 1.8); po = rampa(np.clip(.75 - t * .5, 0, 1) * np.ones_like(X), 'terra', (np.abs(r - 26 * suave(t * 1.4)) < 7 * (1 - t)) & (rd(N1, X, Y) > .35 + t * .4)); im.alpha_composite(Image.fromarray(po))
        for x, vx, vy, s in it: px, py = 32 + x + vx * t, 50 - vy * t * 1.9 + 58 * t * t; d.polygon([(px - s, py), (px - s * .3, py - s), (px + s, py - s * .4), (px + s * .6, py + s * .7), (px - s * .5, py + s * .7)], fill=rgb('#937453'), outline=rgb('#2c2119')); d.line([(px - s * .6, py - s * .2), (px + s * .4, py - s * .5)], fill=rgb('#e0c9a0'))
        L.append(some(im, max(0, t - .65) * 2.6))
    return L
poe('rocks', pedras(9))
im, d = tela(34, 96); o = [rgb(x) for x in P['ouro']]
d.polygon([(11, 24), (23, 24), (22, 82), (17, 95), (12, 82)], fill=o[3], outline=o[1]); d.polygon([(17, 25), (22, 25), (21, 81), (17, 92)], fill=o[2]); d.line([(14, 26), (14, 80)], fill=o[5], width=2); d.polygon([(3, 19), (31, 19), (28, 25), (6, 25)], fill=o[2], outline=o[0]); d.line([(6, 21), (28, 21)], fill=o[4]); d.rectangle([14, 6, 19, 19], fill=o[1], outline=o[0]); d.ellipse([12, 0, 21, 8], fill=o[4], outline=o[1]); poe('judge', [im])
def pilar(w, h, n, pal):
    X, Y = grade(w, h); L = []
    for i in range(n): t = (i + .5) / n; larg = w * .46 * np.sin(PI * min(1, t * 1.15 + .12)) * np.clip((Y + h / 2) / (h * .4) + (rd(N3, X * 1.5, i * 9 + Y * .2) - .5) * .5, 0, 1) ** .7; v = 1 - np.abs(X) / np.maximum(larg, .4) + (rd(N3, X, Y * .3 + i * 21) - .5) * .5; m = (v > .08) & (Y + h / 2 > h * (t - .5) * .9); o = rampa(np.clip(v, .02, .99), pal, m); o[..., 3] = np.where(o[..., 3] > 0, np.where(v < .45, 130, 235), 0); L.append(o)
    return L
poe('pillar-gold', pilar(44, 120, 9, 'ouro')); poe('pillar-arcane', pilar(38, 84, 9, 'arcano'))

# ---------- flechas ----------
def flecha(w=34, h=9, haste='#c98f4e', pt='#e8f1f6', pena='#f1ead8', borda='#2b1d1c'):
    im, d = tela(w, h); m = h // 2; d.line([(3, m), (w - 6, m)], fill=rgb(borda), width=3); d.line([(3, m), (w - 6, m)], fill=rgb(haste)); d.polygon([(w - 9, m - 3), (w - 1, m), (w - 9, m + 3)], fill=rgb(pt), outline=rgb(borda)); d.polygon([(1, m - 3), (6, m - 3), (9, m), (6, m + 3), (1, m + 3), (3, m)], fill=rgb(pena), outline=rgb(borda)); return im
def sobre(fundo, frente, x, y): im = Image.fromarray(fundo); im.alpha_composite(frente, (x, y)); return im
poe('arrow', [flecha()]); im, d = tela(9, 20); d.line([(4, 5), (4, 19)], fill=rgb('#2b1d1c'), width=3); d.line([(4, 5), (4, 18)], fill=rgb('#c98f4e')); d.polygon([(1, 0), (4, 3), (7, 0), (7, 5), (4, 9), (1, 5)], fill=rgb('#f1ead8'), outline=rgb('#2b1d1c')); poe('stuck', [im])
poe('fireArrow', [sobre(cometa(64, 26, 17, 7.5, 40, i, 6, 'fogo'), flecha(), 24, 8) for i in range(6)]); poe('frostArrow', [sobre(cometa(64, 24, 17, 6.5, 40, i, 6, 'gelo'), flecha(pt='#ffffff', haste='#9be0f5'), 24, 7) for i in range(6)])
def feixe(w, h, i, n, pal): X, Y = grade(w, h); s = (X + w / 2) / w; larg = h * .48 * s ** 1.4 * np.clip((1 - s) * 7, 0, 1); v = 1 - np.abs(Y) / np.maximum(larg, .4) + (rd(N3, X * .5 + i * 256 / n, Y) - .5) * .5; return rampa(np.clip(v, .02, .99), pal, (v > .1) & (s > .02))
poe('pierceArrow', [sobre(feixe(76, 20, i, 6, 'vento'), flecha(pt='#ffffff'), 40, 6) for i in range(6)]); poe('snipeArrow', [sobre(feixe(110, 22, i, 6, 'ouro'), flecha(pt='#ffffff', haste='#fff0a8'), 74, 7) for i in range(6)])
def falcao(i):
    im, d = tela(36, 34); a = [15, 8, -6, -12, -6, 8][i]; c = [rgb(x) for x in P['ouro']]; m = 17
    for s in (-1, 1): e = s * max(3, abs(a)) if a > 0 else s * abs(a) * .8; d.polygon([(22, m), (13, m + e), (5, m + e * 1.05), (12, m + e * .35), (10, m)], fill=c[3], outline=c[1]); d.line([(21, m + s), (12, m + e * .8)], fill=c[5])
    d.polygon([(33, m), (26, m - 3), (12, m - 2), (2, m - 4), (5, m), (2, m + 4), (12, m + 2), (26, m + 3)], fill=c[4], outline=c[1]); d.point((28, m - 1), fill=c[0]); return im
poe('falconArrow', [falcao(i) for i in range(6)])

# ---------- estados e preparação ----------
def reune(n, pal):
    g = np.random.default_rng(17); it = [(g.uniform(0, 2 * PI), g.uniform(16, 26), g.uniform(0, 1)) for _ in range(20)]; c = [rgb(x) for x in P[pal]]; L = []
    for i in range(n):
        im, d = tela(56, 56); t = i / n; b = 3 + 5 * t; d.ellipse([28 - b, 28 - b, 28 + b, 28 + b], fill=c[4], outline=c[2]); d.ellipse([28 - b * .5, 28 - b * .5, 28 + b * .5, 28 + b * .5], fill=c[5])
        for a, r, f in it: k = 1 - (t * 1.6 + f) % 1; x, y = 28 + np.cos(a + k) * r * k, 28 + np.sin(a + k) * r * k; x2, y2 = 28 + np.cos(a + k + .12) * r * (k + .16), 28 + np.sin(a + k + .12) * r * (k + .16); d.line([(x, y), (x2, y2)], fill=c[3 if k > .4 else 5])
        L.append(im)
    return L
for q, pal in (('fire', 'fogo'), ('ice', 'gelo'), ('storm', 'raio'), ('arcane', 'arcano'), ('wind', 'vento'), ('gold', 'ouro')): poe('gather-' + q, reune(10, pal))
def tonto(i, n):
    im, d = tela(36, 18); it = sorted((np.sin(a), np.cos(a)) for a in (i / n * 2 * PI / 3 + k * 2 * PI / 3 for k in range(3)))
    for s, c in it: x, y = 18 + c * 13, 9 + s * 4.5; r = 3.6 if s > 0 else 2.7; d.polygon([(x + np.cos(k * PI / 4 - PI / 2) * (r if k % 2 == 0 else r * .42), y + np.sin(k * PI / 4 - PI / 2) * (r if k % 2 == 0 else r * .42)) for k in range(8)], fill=rgb('#ffe27a'), outline=rgb('#a8591a'))
    return im
poe('stun', [tonto(i, 8) for i in range(8)])
def bolha(i, n):
    X, Y = grade(66, 78); r = np.hypot(X / 31, Y / 37); g = (np.mod(X + Y, 14) < 1) | (np.mod(X - Y, 14) < 1); br = np.mod(np.arctan2(Y, X) / (2 * PI) - i / n, 1); o = np.zeros((78, 66, 4), np.uint8)
    o[r < 1] = rgb('#6a2ba838'); o[(r < 1) & (r > .45) & g] = rgb('#cf86f770'); o[(r < 1) & (r > .87)] = rgb('#a04be0c8'); o[(r < 1) & (r > .94)] = rgb('#f0c6ff'); o[(r < 1) & (r > .84) & (br < .16)] = rgb('#ffffff'); o[(np.hypot(X + 13, (Y + 19) * 1.4) < 6)] = rgb('#ffffffa0'); return o
poe('barrier', [bolha(i, 10) for i in range(10)])
def queimado(R): X, Y = grade(int(R * 2), int(R * 2 * CHAO)); r = np.hypot(X, Y / CHAO) / R + (rd(N2, X, Y) - .5) * .5; o = np.zeros((*X.shape, 4), np.uint8); o[r < .95] = rgb('#2a1a1890'); o[r < .72] = rgb('#1d1215c0'); o[(r < .72) & (np.abs(rd(N3, X, Y) - .5) < .05)] = rgb('#c43b17'); return o
poe('scorch', [queimado(80)])

# ---------- adagas, martelo, lança, besta e livro ----------
TR = '#2b1d1c'
def gira(im, graus, lado):
    """gira em passos, com reamostragem por vizinho para não borrar"""
    q = Image.new('RGBA', (lado, lado)); q.alpha_composite(im, ((lado - im.width) // 2, (lado - im.height) // 2)); g = q.resize((lado * 4, lado * 4), Image.NEAREST).rotate(-graus, Image.BICUBIC); o = np.asarray(g.resize((lado, lado), Image.NEAREST)).copy(); o[..., 3] = np.where(o[..., 3] > 127, 255, 0); return o
def punhal():
    im, d = tela(24, 11); d.polygon([(8, 2), (18, 3), (23, 5), (18, 7), (8, 8)], fill=rgb('#d3e2f5'), outline=rgb(TR)); d.line([(9, 6), (19, 6)], fill=rgb('#8ba0c4')); d.line([(7, 1), (7, 9)], fill=rgb('#e39a2b'), width=2); d.line([(1, 5), (6, 5)], fill=rgb(TR), width=4); d.line([(1, 5), (5, 5)], fill=rgb('#7a3b2c'), width=2); return im
poe('knife', [punhal()])
def marreta():
    im, d = tela(42, 24); d.line([(2, 12), (28, 12)], fill=rgb(TR), width=5); d.line([(3, 12), (28, 12)], fill=rgb('#8a5a38'), width=3); d.rectangle([24, 2, 38, 21], fill=rgb('#8d9bb5'), outline=rgb(TR)); d.rectangle([25, 3, 37, 6], fill=rgb('#d3e2f5')); d.rectangle([25, 17, 37, 20], fill=rgb('#55627d')); d.line([(31, 3), (31, 20)], fill=rgb('#e39a2b'), width=2); return im
poe('hammer', [gira(marreta(), k * 45, 46) for k in range(8)])
def azagaia():
    im, d = tela(74, 13); d.line([(2, 6), (56, 6)], fill=rgb(TR), width=4); d.line([(3, 6), (56, 6)], fill=rgb('#b07a45'), width=2); d.polygon([(52, 2), (60, 1), (73, 6), (60, 11), (52, 10), (56, 6)], fill=rgb('#d3e2f5'), outline=rgb(TR)); d.line([(57, 6), (70, 6)], fill=rgb('#ffffff')); d.line([(48, 4), (48, 8)], fill=rgb('#c43b2f'), width=3); return im
poe('javelin', [sobre(feixe(110, 24, i, 6, 'aco'), azagaia(), 34, 6) for i in range(6)])
def virote(w=28, h=11, pt='#c3cfdf', e=3):
    im, d = tela(w, h); m = h // 2; d.line([(3, m), (w - 8, m)], fill=rgb(TR), width=e + 2); d.line([(3, m), (w - 8, m)], fill=rgb('#8f6238'), width=e); d.polygon([(w - 11, m - 4), (w - 1, m), (w - 11, m + 4)], fill=rgb(pt), outline=rgb(TR)); d.polygon([(1, m - 4), (8, m - 1), (8, m + 1), (1, m + 4)], fill=rgb('#b5392f'), outline=rgb(TR)); return im
poe('quarrel', [virote()]); poe('heavyQuarrel', [sobre(feixe(84, 26, i, 6, 'aco'), virote(36, 15, '#ffffff', 5), 46, 5) for i in range(6)]); poe('ricochet', [sobre(feixe(76, 20, i, 6, 'raio'), virote(pt='#e0f6ff'), 46, 4) for i in range(6)])
poe('ballista', [sobre(feixe(170, 52, i, 6, 'fogo'), virote(74, 27, '#fff0a8', 9), 92, 12) for i in range(6)])
im, d = tela(15, 9); d.polygon([(1, 5), (6, 1), (14, 4), (8, 8)], fill=rgb('#c3cfdf'), outline=rgb(TR)); poe('shard', [im])
def rede(R, t, giro=0):
    im, d = tela(int(2 * R + 6), int(2 * R * CHAO + 6)); cx, cy = im.width / 2, im.height / 2; pt = lambda a, r: (cx + np.cos(a) * r, cy + np.sin(a) * r * CHAO); n = 10
    for q, w in ((TR, 3), ('#d9c08c', 1)):
        for k in range(n): a = giro + k * 2 * PI / n; d.line([pt(a, 0), pt(a, R * t)], fill=rgb(q), width=w)
        for r in (.3, .55, .8, 1): d.line([pt(giro + k * 2 * PI / n, R * t * r * (1 if k % 2 else .93)) for k in range(n + 1)], fill=rgb(q), width=w)
    for k in range(n): x, y = pt(giro + k * 2 * PI / n, R * t); d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=rgb('#8d9bb5'), outline=rgb(TR))
    return im
poe('net', [rede(13, 1, k * PI / 15) for k in range(6)]); poe('net-open', [rede(50, suave((k + 1) / 5)) for k in range(7)])
def glifo(i, n):
    im, d = tela(26, 26); g = GLIFOS[(i // 2) % len(GLIFOS)]; c = [rgb(x) for x in P['arcano']]; r = 11 + (i % 2); d.polygon([(13, 13 - r), (13 + r, 13), (13, 13 + r), (13 - r, 13)], fill=(*c[1][:3], 200), outline=c[3])
    for w, q in ((4, c[2]), (2, c[5])):
        for l in g: d.line([(9.5 + x * 10, 8 + y * 10) for x, y in l], fill=q, width=w)
    return im
poe('glyph', [glifo(i, 8) for i in range(8)]); poe('drain', [cometa(60, 30, 16, 9, 38, i, 8, 'sangue') for i in range(8)])
def esfera(R, i, n, pal):
    S = int(2 * R + 16); X, Y = grade(S, S); r = np.hypot(X, Y) / R; a = np.arctan2(Y, X); v = rd(N1, a * 40.7 + 300 - i / n * 256, r * 60 + 5) ; o = np.zeros((S, S, 4), np.uint8); c = [rgb(x) for x in P[pal]]
    o[r < 1.16] = 0; m = (r > .7) & (r < 1.05 + v * .2); o[m] = rampa(np.clip(1.25 - np.abs(r - .84) * 3 + (v - .5) * .9, .02, .99), pal)[m]; o[r < .72] = c[0]; e = (r < .72) & (np.mod(a * 3 / (2 * PI) + r * 1.6 - i / n, 1) < .22); o[e] = c[2]; o[np.hypot(X + R * .25, Y + R * .3) < R * .1] = c[5]; return o
poe('devourer', [esfera(26, i, 10, 'arcano') for i in range(10)]); poe('wisp', [esfera(10, i, 8, 'raio') for i in range(8)])
def _ondas():
    g = np.random.default_rng(23); L = []; it = [(g.uniform(-24, 24), g.uniform(0, 1), g.uniform(5, 10)) for _ in range(16)]
    for i in range(6):
        im, d = tela(56, 66); X, Y = grade(56, 66); q = rd(N1, X + i * 40, Y); v = np.clip(1 - np.abs(X - 6 + np.abs(Y) * .22) / 13, 0, 1); o = rampa(np.clip(v * .9 + (q - .5) * .5, 0, .99), 'terra', v + (q - .5) * .8 > .3); im = Image.fromarray(o); d = ImageDraw.Draw(im)
        for y, f, s in it: k = (f + i / 6) % 1; x = 36 - k * 34 - abs(y) * .2; yy = 33 + y - np.sin(k * PI) * 12; s *= 1 - k * .5; d.polygon([(x - s * .6, yy), (x, yy - s), (x + s * .6, yy - s * .2), (x + s * .3, yy + s * .5)], fill=rgb('#937453'), outline=rgb('#2c2119')); d.line([(x - s * .3, yy - s * .3), (x, yy - s * .8)], fill=rgb('#e0c9a0'))
        L.append(im)
    return L
poe('shockwave', _ondas())
def fumaca(i, n):
    # Rolos somados e só depois iluminados: sem emendas retas entre um e outro.
    g = np.random.default_rng(31); W, H = 150, 104; X, Y = grade(W, H); f = i / n * 2 * PI; v = np.zeros((H, W))
    for _ in range(42):
        a, r, R, ph = g.uniform(0, 2 * PI), np.sqrt(g.uniform(0, 1)), g.uniform(12, 22), g.uniform(0, 2 * PI); x, y = np.cos(a) * r * 58 + np.sin(f + ph) * 3, np.sin(a) * r * 34 + np.cos(f + ph) * 2
        v += np.exp(-((X - x) ** 2 + (Y - y) ** 2) / (R * .55) ** 2)
    v += (rd(N2, X, Y) - .5) * .5 * (v > .1); gy, gx = np.gradient(v); luz = .5 + np.clip(gy * 2.6 + gx * 1.3, -.32, .34) + (np.clip(v, 0, 2) - 1) * .1
    o = rampa(np.clip(luz, .02, .99), 'fumo', v > .28); o[..., 3] = np.where(o[..., 3] > 0, np.where(v > .7, 190, np.where(v > .45, 130, 70)), 0); return o
poe('smoke', [fumaca(i, 10) for i in range(10)])
def espigao(i, n, pedra):
    W, H = (46, 100) if pedra else (20, 74); im, d = tela(W, H); t = i / (n - 1); k = suave(t * 5) if t < .7 else 1 - ((t - .7) / .3) ** 2; b = H - 6; cx = W / 2
    if pedra:
        c = [rgb(x) for x in P['terra']]
        for x, a, l, inc in ((-12, 46, 8, -7), (11, 56, 9, 6), (0, 88, 13, 2)):
            y = b - a * k; d.polygon([(cx + x - l, b), (cx + x - l * .7 + inc * .5, (b + y) / 2), (cx + x + inc, y), (cx + x + l * .7 + inc * .5, (b + y) / 2 + 3), (cx + x + l, b)], fill=c[2], outline=c[0]); d.polygon([(cx + x - l + 2, b - 1), (cx + x - l * .5 + inc * .5, (b + y) / 2), (cx + x + inc, y + 2), (cx + x, b - 1)], fill=c[4])
    else:
        y = b - 62 * k; d.line([(cx, b), (cx, y + 14)], fill=rgb(TR), width=5); d.line([(cx, b), (cx, y + 14)], fill=rgb('#b07a45'), width=3); d.polygon([(cx - 5, y + 16), (cx - 4, y + 9), (cx, y), (cx + 4, y + 9), (cx + 5, y + 16), (cx, y + 13)], fill=rgb('#d3e2f5'), outline=rgb(TR)); d.line([(cx - 3, y + 19), (cx + 3, y + 19)], fill=rgb('#c43b2f'), width=3)
    d.ellipse([cx - W * .42, b - 3, cx + W * .42, b + 5], fill=rgb('#4a3627'), outline=rgb('#2c2119')); return im
poe('spire', [espigao(i, 11, 1) for i in range(11)]); poe('spear-up', [espigao(i, 9, 0) for i in range(9)])
def bomba(i):
    im, d = tela(26, 30); d.ellipse([3, 9, 23, 28], fill=rgb('#39404f'), outline=rgb('#14161d')); d.arc([6, 12, 17, 23], 170, 280, fill=rgb('#a3b9d9'), width=2); d.line([(13, 9), (15, 4)], fill=rgb('#d9c08c'), width=2); r = 3 + i % 2; d.ellipse([15 - r, 4 - r, 15 + r, 4 + r], fill=rgb('#ffc445' if i % 2 else '#f27c1e')); d.point((15, 4), fill=rgb('#ffffff')); return im
poe('bomb', [bomba(i) for i in range(4)])
def estrepe():
    g = np.random.default_rng(41); im, d = tela(96, 70)
    for y, x in sorted((np.sin(a) * r * 29, np.cos(a) * r * 42) for a, r in ((g.uniform(0, 2 * PI), np.sqrt(g.uniform(.02, 1))) for _ in range(17))):
        x, y = 48 + x, 38 + y
        for ex, ey in ((-5, 2), (5, 2), (1, 4), (0, -6)): d.line([(x, y), (x + ex, y + ey)], fill=rgb('#14161d'), width=3); d.line([(x, y), (x + ex, y + ey)], fill=rgb('#a3b9d9'))
    return im
poe('caltrops', [estrepe()])
def sentinela(i):
    im, d = tela(52, 56); r = [0, 4, 2][i]
    for x in (10, 26, 42): d.line([(26, 32), (x, 53)], fill=rgb(TR), width=5); d.line([(26, 32), (x, 52)], fill=rgb('#8f6238'), width=3)
    d.rectangle([20, 26, 32, 36], fill=rgb('#55627d'), outline=rgb(TR)); d.arc([4, 8 + r, 48, 36 + r], 190, 350, fill=rgb(TR), width=6); d.arc([5, 9 + r, 47, 35 + r], 192, 348, fill=rgb('#b07a45'), width=3); d.line([(5, 20 + r), (26, 27 - r * 2), (47, 20 + r)], fill=rgb('#e8dcc0')); d.line([(26, 6), (26, 28)], fill=rgb(TR), width=6); d.line([(26, 7), (26, 28)], fill=rgb('#c98f4e'), width=3); d.polygon([(26, 1), (31, 9), (21, 9)], fill=rgb('#d3e2f5'), outline=rgb(TR)); return im
poe('turret', [sentinela(i) for i in range(3)])
def mao(i, n):
    im, d = tela(34, 52); t = i / (n - 1); k = suave(t * 3.5); s = np.sin(t * 9) * 2.5; b = 48; c = [rgb(x) for x in P['sombra']]; y = b - 26 * k
    for w, q in ((13, c[0]), (10, c[2]), (4, c[3])): d.line([(17, b), (17 + s, y)], fill=q, width=w)
    f = .35 + .65 * min(1, max(0, 1.4 - t * 1.6))
    for a, l in ((-1.15, 11), (-.55, 16), (0, 18), (.5, 16), (1.1, 11)):
        p0 = (17 + s + np.sin(a) * 5, y); p1 = (17 + s + np.sin(a) * l * .8 * f, y - np.cos(a) * l * k * .7); p2 = (p1[0] - np.sin(a) * 4 * (1 - f), p1[1] - 6 * k)
        for w, q in ((5, c[0]), (3, c[2])): d.line([p0, p1, p2], fill=q, width=w)
        d.point(p2, fill=c[5])
    d.ellipse([7, b - 3, 27, b + 3], fill=c[0], outline=c[2]); return im
poe('grasp', [mao(i, 10) for i in range(10)])
def turbilhao(R, i, n, pal, bracos=3):
    W, H = int(2 * R + 6), int(2 * R * CHAO + 6); X, Y = grade(W, H); Y = Y / CHAO; r = np.hypot(X, Y) / R; a = np.arctan2(Y, X); u = np.mod((a + 7 * r ** .6) / (2 * PI) * bracos + i / n, 1); q = rd(N1, a * 40.7 + 200, r * 70)
    v = (1 - np.abs(u - .5) * 2) * 1.1 + (q - .5) * .5 - r * .35 + .15; o = rampa(np.clip(v, .02, .99), pal, (v > .42) & (r < 1 - (1 - q) * .12)); o[(r < 1) & (o[..., 3] == 0)] = (*rgb(P[pal][0])[:3], 96); o[r < .16] = rgb(P['sombra'][0]); return o
poe('vortex', [turbilhao(76, i, 10, 'arcano') for i in range(10)])
def eclipse(R, i, n):
    W, H = int(2 * R + 8), int(2 * R * CHAO + 8); X, Y = grade(W, H); Y = Y / CHAO; r = np.hypot(X, Y) / R; a = np.arctan2(Y, X); q = rd(N1, a * 40.7 + 300 + i / n * 256, r * 44); o = np.zeros((H, W, 4), np.uint8); c = [rgb(x) for x in P['sombra']]
    o[r < .97] = (*c[0][:3], 150); m = (r < .97) & (q > .7) & (r > .25); o[m] = (*c[1][:3], 175); cor = 1 - np.abs(r - .93) / (.05 + q * .06); k = (cor > 0) & (r < 1); o[k] = rampa(np.clip(cor, .02, .99), ['#6a2ba8', '#c43b17', '#f27c1e', '#ffce55', '#fff4bd'])[k]; return o
poe('eclipse', [eclipse(106, i, 10) for i in range(10)])
for nome, R, pal, forma in (('rune-curse', 58, 'sombra', 6), ('rune-time', 72, 'gelo', 6), ('rune-abyss', 48, 'sombra', 3), ('cast-shadow', 26, 'sombra', 3), ('cast-blood', 26, 'sangue', 3)): poe(nome, [runas(R, i, 12, pal, forma) for i in range(12)])
def relogio(i, n):
    S = 88; H = int(S * CHAO); im, d = tela(S, H); c = [rgb(x) for x in P['gelo']]; pt = lambda a, r: (S / 2 + np.cos(a) * r, H / 2 + np.sin(a) * r * CHAO)
    for a, r, w in ((i / n * 2 * PI - PI / 2, 38, 3), (i / n * PI / 6 - PI / 2, 24, 5)): d.line([pt(a, 0), pt(a, r)], fill=c[1], width=w + 2); d.line([pt(a, 0), pt(a, r)], fill=c[5], width=w)
    return im
poe('clock', [relogio(i, 24) for i in range(24)])
def gota(i, n):
    g = np.random.default_rng(51); im, d = tela(34, 44)
    for _ in range(6): x, f = g.uniform(6, 28), g.uniform(0, 1); k = (f + i / n) % 1; y = 6 + k * k * 34; d.line([(x, y), (x, y + 3 + 3 * k)], fill=rgb('#7d1722'), width=3); d.line([(x, y + 1), (x, y + 3 + 2 * k)], fill=rgb('#ee5a3f'))
    return im
poe('bleed', [gota(i, 8) for i in range(8)])
def fraco(i, n):
    im, d = tela(22, 24); y = 2 + (i % n) * 5 / n; c = [rgb(x) for x in P['sombra']]
    for k in (0, 8): d.polygon([(4, y + k), (11, y + k + 7), (18, y + k), (18, y + k + 4), (11, y + k + 11), (4, y + k + 4)], fill=c[4], outline=c[0])
    return im
poe('weak', [fraco(i, 6) for i in range(6)])
im, d = tela(24, 26); d.polygon([(3, 3), (12, 1), (21, 3), (20, 15), (12, 24), (4, 15)], fill=rgb('#a3b9d9'), outline=rgb(TR)); d.line([(13, 2), (9, 9), (15, 13), (11, 23)], fill=rgb(TR), width=2); d.line([(15, 13), (19, 15)], fill=rgb('#c43b2f'), width=2); poe('exposed', [im])
def corrente():
    im, d = tela(64, 9)
    for x in range(0, 64, 8): d.ellipse([x, 1, x + 7, 7], outline=rgb(TR), width=3); d.ellipse([x + 1, 2, x + 6, 6], outline=rgb('#a3b9d9'))
    return im
poe('chain', [corrente()])
for nome, pal, T in (('slash-shadow', 'sombra', 18), ('slash-earth', 'terra', 28), ('slash-red2', 'sangue', 13)): poe(nome, corte(48, 1.15, T, 7, pal))
poe('whirl-gold', corte(57, PI, 16, 10, 'ouro', True)); poe('thrust-long', ponta(120, 20, 7, 'aco')); poe('thrust-dragon', ponta(150, 58, 9, 'fogo')); poe('pop-shadow', explosao(20, 8, 'sombra', False)); poe('pop-blood', estilhaco(17, 7, 'sangue', 9)); poe('blast-earth', explosao(60, 10, 'terra', False))

# ---------- Mourning: veneno, teias, água e ossos ----------
def poca(R, i, n, pal):
    W, H = int(R * 2 + 8), int(R * 2 * CHAO + 8); X, Y = grade(W, H); r = np.hypot(X, Y / CHAO) / R; f = i / n * 2 * PI
    q = rd(N2, X + 40 + np.cos(f) * 5, Y + np.sin(f) * 5); b = rd(N1, X - np.sin(f) * 6, Y + 70 + np.cos(f) * 6); m = r < 1 - (rd(N2, X + 11, Y) - .5) * .28 - .04
    o = rampa(np.clip(.16 + (q - .5) * .42 + (b > .8) * .34 + np.clip(r - .72, 0, 1) * .9, .02, .8), pal, m); o[..., 3] = np.where(m, np.where(b > .8, 235, 178), 0)
    g = np.random.default_rng(61); im = Image.fromarray(o); d = ImageDraw.Draw(im); c = [rgb(x) for x in P[pal]]
    for _ in range(int(R / 5)):
        a, k, fase = g.uniform(0, 2 * PI), np.sqrt(g.uniform(0, .75)), g.uniform(0, 1); t = (i / n + fase) % 1; x, y = W / 2 + np.cos(a) * k * R, H / 2 + np.sin(a) * k * R * CHAO; z = 1 + 3.2 * t
        if t < .86: d.ellipse([x - z, y - z, x + z, y + z], fill=c[3], outline=c[1]); d.point([(x - z / 2, y - z / 2)], fill=c[5])
        else: d.ellipse([x - z - 1, y - z * .6, x + z + 1, y + z * .6], outline=c[4])
    return im
def bolhas(i, n):
    g = np.random.default_rng(67); im, d = tela(38, 50); c = [rgb(x) for x in P['veneno']]
    for _ in range(9):
        x, fase, z = g.uniform(6, 32), g.uniform(0, 1), g.uniform(1.6, 3.4); t = (i / n + fase) % 1; y = 46 - 40 * t; z *= 1 - t * .5; x += np.sin(t * 9 + fase * 7) * 2.5
        d.ellipse([x - z, y - z, x + z, y + z], fill=c[3 if t < .6 else 2], outline=c[0]); d.point([(x - z / 2, y - z / 2)], fill=c[5])
    return im
def osso():
    im, d = tela(26, 26); c, b = rgb('#e9e2c8'), rgb('#4a4136')
    d.line([(6, 13), (19, 13)], fill=b, width=6)
    for x, y in ((5, 10), (5, 16), (20, 10), (20, 16)): d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=c, outline=b)
    d.line([(6, 13), (19, 13)], fill=c, width=4); return im
def lagrima(i, n):
    im, d = tela(18, 40); c = [rgb(x) for x in P['agua']]; y = 28 + (i % 2); d.polygon([(9, 2 + i % 3), (15, y), (9, 38), (3, y)], fill=c[2], outline=c[0]); d.ellipse([3, 24, 15, 37], fill=c[3], outline=c[1]); d.ellipse([5, 27, 9, 32], fill=c[5]); return im
poe('venom', [cometa(46, 24, 12, 7, 28, i, 8, 'veneno') for i in range(8)]); poe('hex', [cometa(56, 30, 14, 8.6, 36, i, 8, 'sombra') for i in range(8)]); poe('tide', [cometa(60, 36, 14, 11, 40, i, 8, 'agua') for i in range(8)])
for nome, R, n, pal in (('pop-venom', 17, 8, 'veneno'), ('blast-venom', 46, 11, 'veneno'), ('pop-tide', 17, 8, 'agua'), ('blast-tide', 50, 11, 'agua')): poe(nome, explosao(R, n, pal, 0))
poe('pool', [poca(62, i, 12, 'veneno') for i in range(12)]); poe('puddle', [poca(50, i, 12, 'agua') for i in range(12)]); poe('poisoned', [bolhas(i, 10) for i in range(10)])
poe('bone', [gira(osso(), k * 45, 30) for k in range(8)]); poe('tear', [lagrima(i, 4) for i in range(4)]); poe('webbed', [rede(17, 1)])
for nome, R, pal, forma in (('rune-venom', 62, 'veneno', 6), ('rune-tide', 60, 'agua', 6), ('cast-venom', 26, 'veneno', 3), ('cast-tide', 34, 'agua', 3)): poe(nome, [runas(R, i, 12, pal, forma) for i in range(12)])
poe('gather-venom', reune(10, 'veneno')); poe('gather-shadow', reune(10, 'sombra')); poe('gather-tide', reune(10, 'agua'))

if __name__ == '__main__':
    dest = sys.argv[1]; os.makedirs(dest, exist_ok=True); fr = []
    for n, l in F.items():
        for i, im in enumerate(l):
            a = im[..., 3] > 0; ys, xs = np.flatnonzero(a.any(1)), np.flatnonzero(a.any(0)); x0, x1, y0, y1 = (xs[0], xs[-1] + 1, ys[0], ys[-1] + 1) if a.any() else (0, 1, 0, 1); fr.append((f'{n}/{i:02d}', int(x0), int(y0), im[y0:y1, x0:x1], im.shape))
    tam = [(f[3].shape[1], f[3].shape[0]) for f in fr]; pos, H = empacota(tam, 2048); H = (H + 3) // 4 * 4; A = np.zeros((H, 2048, 4), np.uint8); J = {}
    for (n, sx, sy, im, tot), (x, y) in zip(fr, pos): h, w = im.shape[:2]; A[y:y + h, x:x + w] = im; J[n] = dict(frame=dict(x=x, y=y, w=w, h=h), rotated=False, trimmed=True, spriteSourceSize=dict(x=sx, y=sy, w=w, h=h), sourceSize=dict(w=tot[1], h=tot[0]))
    Image.fromarray(A).quantize(256, method=Image.Quantize.FASTOCTREE, dither=0).save(f'{dest}/fx.png', optimize=True); json.dump(dict(frames=J, meta=dict(app='ashenfall/tools/art', image='fx.png', format='RGBA8888', size=dict(w=2048, h=H), scale='1')), open(f'{dest}/fx.json', 'w'), separators=(',', ':'))
    print(len(J), 'quadros', H, os.path.getsize(f'{dest}/fx.png') // 1024, 'KB')
    if len(sys.argv) > 2:
        x = y = alt = 0; T = Image.new('RGBA', (1900, 1900), (92, 122, 70, 255))
        for n, l in F.items():
            for im in [l[k] for k in sorted({min(len(l) - 1, int(f * len(l))) for f in (.1, .35, .6, .85)})]:
                if x + im.shape[1] > 1900: x, y, alt = 0, y + alt + 3, 0
                T.alpha_composite(Image.fromarray(im), (x, y)); x += im.shape[1] + 3; alt = max(alt, im.shape[0])
        T.crop((0, 0, 1900, min(1900, y + alt))).convert('RGB').save(sys.argv[2])
