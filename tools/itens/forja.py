"""Desenha equipamento em pixel art: peças com relevo, iluminadas do alto à esquerda, em tons de uma rampa por material."""
import math
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
N, K = 48, 6
M = N * K
def H(s): return [tuple(int(h[i:i+2], 16) for i in (0, 2, 4)) for h in s.split()]
R = {
 'ferro':  H('1e1d26 2f313c 454955 5f6570 7c838a 9da3a4 c3c6bf'),
 'aco':    H('1f2433 323c50 4b5a70 6d8093 95a8b4 c3d2d4 f3f8ee'),
 'prata':  H('2a2c42 454d68 6a7890 95a8b8 bfd0d6 e2eeea ffffff'),
 'negro':  H('0e0c14 1a1722 292433 3b3546 544d60 77707f a8a2a8'),
 'latao':  H('2e1a16 54301d 855125 b47a30 d8a548 f0cd76 fdf0b8'),
 'ouro':   H('3a1a17 6e351b a8611f d9952f f2c24a fbe184 fffbd4'),
 'couro':  H('1f1316 38211e 573527 7a4d32 9d6b42 c08e5b dfb888'),
 'couro2': H('17121a 282029 3e3139 59464a 77605d 9a8074 c0a794'),
 'pano_v': H('10201c 1b3a2b 2b5a36 438040 68a64c 98c965 d2ea9c'),
 'pano_a': H('12173a 1d2a61 2b468f 3f6cba 5f98d8 93c4ec d2eefb'),
 'pano_r': H('1f1038 371c5c 572f8a 7c49b6 a46ed6 caa0ec eed8fb'),
 'pano_s': H('240b17 4a1220 771d28 a52f30 cc4f41 e68562 f8c49a'),
 'gema_v': H('0c2b1c 14563a 1f8a4c 44bf5c 8ce87a cbfba6 ffffff'),
 'gema_a': H('0f1c52 1b3f9a 2b71d8 4aa8f4 86d8fd c8f6ff ffffff'),
 'gema_r': H('2a0c52 55199a 8a35d8 b863f4 dc9bfd f4d2ff ffffff'),
 'brasa':  H('3a0c12 7c1a14 c43a18 f0701e fca838 ffdf70 fffbd8'),
 'osso':   H('2a1d20 54403a 866c56 b59a76 d9c49a f0e4c0 fffcec'),
 'bronze': H('241418 47251f 6f3f28 96602f b98546 d8ae6c f2dca6'),
 'cobre':  H('2a1217 56231f 8a3d2a b75f3a d98a58 f0b989 fde6c8'),
 'azin':   H('12211f 1f3d38 33605a 4f8a7c 7cb39c b0d6b8 e6f4da'),
 'abismo': H('0a1118 12202b 1c3542 2c4f5c 44717a 74a09e b8d2c6'),
 'madeira':H('211418 40262a 633b2e 8a5738 ae784a cf9f69 ecca98'),
 'teixo':  H('120f16 231d28 38303a 52474d 736466 988883 c2b3a6'),
 'corda':  H('2b1e1c 54402f 7f6444 a98a5e cbae7e e4cfa2 f8ecca'),
 'pedra':  H('1b1c24 30333c 4a4e57 686d73 8b908f b1b4ab d9d8ca'),
 'papel':  H('3a2a26 6b5340 9a7f5c c4aa7c e0cb9e f2e5c0 fffbe6'),
 'cera':   H('0d1719 172a2d 234142 35595a 527a76 7ea094 b4cab4'),
 'ambar':  H('3a1410 7a2f10 bf5f12 ee961f fcc64c ffe78e fffce0'),
 'lagrima':H('10203e 1f4270 3474a6 5ba8cf 92d3e8 cdf1f5 ffffff'),
 'rubi':   H('2b0616 680c22 a81c2c dd4038 f7795c fdbb9a ffffff'),
 'capa':   H('150d1c 291a38 412b5c 5f4486 8766ae b292cd dcc8ea'),
 'alga':   H('0e1a14 1b3323 2e5230 4a7440 719b55 a3c27a d6e4b0'),
 'veu':    H('18151f 2c2836 454052 656073 8b8797 b6b3bd e2e0e0'),
 'alma':   H('0a2a2c 105250 1a8a78 3cc49a 86ecb4 c8fcd4 ffffff'),
}
LUZ = np.array([-.52, -.66, .54]); LUZ /= np.linalg.norm(LUZ)

class Peca:
    def __init__(s, lado=N):
        s.cam = []; s.brilhos = []; s.soltos = []
    def _mask(s, polis, furos=()):
        im = Image.new('L', (M, M)); d = ImageDraw.Draw(im)
        for p in polis: d.polygon([(x * K, y * K) for x, y in p], fill=255)
        for p in furos: d.polygon([(x * K, y * K) for x, y in p], fill=0)
        return np.array(im) > 0
    def forma(s, mat, polis, bisel=1.6, alto=1.0, tom=0., perfil='redondo', furos=(), sombra=1.0, ruido=0., veio=None, risco=0.):
        """bisel: largura da borda inclinada; perfil: redondo | chanfro | lamina."""
        if isinstance(polis[0][0], (int, float, np.floating)): polis = [polis]
        m = s._mask(polis, furos)
        if not m.any(): return
        d = ndi.distance_transform_edt(m) / K
        b = max(bisel, .2)
        if perfil == 'redondo': t = np.clip(d / b, 0, 1); h = np.sqrt(1 - (1 - t) ** 2) * b * alto
        elif perfil == 'chanfro': h = np.minimum(d, b) * alto
        else: h = d * alto
        h = ndi.gaussian_filter(np.where(m, h, 0), K * .28)
        gy, gx = np.gradient(h * K); n = np.dstack([-gx, -gy, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
        dif = n @ LUZ; esp = np.clip(2 * dif * n[..., 2] - LUZ[2], 0, 1) ** 9
        v = .12 + .66 * np.clip(dif, 0, 1) + .42 * esp * (mat in BRILHA) + tom
        if ruido:
            r = np.random.default_rng(len(s.cam) * 7 + 3); q = ndi.gaussian_filter(r.normal(0, 1, (M, M)), K * .9); v += ruido * q / q.std()
        if veio is not None: v += veio
        s.cam.append([mat, m, v, sombra]); return s
    def linha(s, mat, pts, larg=1., tom=0., fim=None, **k):
        """Traço de largura variável."""
        pts = np.array(pts, float); fim = larg if fim is None else fim; n = len(pts); out = []
        for i in range(n - 1):
            a, b = pts[i], pts[i + 1]; d = b - a; L = np.hypot(*d) or 1; q = np.array([-d[1], d[0]]) / L
            wa, wb = (larg + (fim - larg) * i / (n - 1)) / 2, (larg + (fim - larg) * (i + 1) / (n - 1)) / 2
            out += [[tuple(a + q * wa), tuple(b + q * wb), tuple(b - q * wb), tuple(a - q * wa)], disco(*a, wa), disco(*b, wb)]
        k.setdefault('bisel', max(larg, fim) / 2); return s.forma(mat, out, tom=tom, **k)
    def sulco(s, pts, larg=.5, forca=.3):
        """Risco escuro com um fio claro embaixo, no relevo que já está lá."""
        im = Image.new('L', (M, M)); ImageDraw.Draw(im).line([(x * K, y * K) for x, y in pts], fill=255, width=max(1, int(larg * K)), joint='curve')
        g = np.array(im) > 0; c = np.roll(g, (int(K * .8), int(K * .8)), (0, 1)) & ~g; s.cam[-1][2] = s.cam[-1][2] - forca * g + forca * .55 * c
    def brilho(s, x, y, raio, cor, forca=.8): s.brilhos.append((x, y, raio, cor, forca))
    def ponto(s, x, y, cor): s.soltos.append((x, y, cor))
    def imagem(s, contorno=(18, 12, 20), halo=True):
        area = np.zeros((N, N)); dono = np.full((N, N), -1); viz = np.zeros((M, M), bool)
        topo = np.full((M, M), -1); val = np.zeros((M, M))
        for i, (mat, m, v, so) in enumerate(s.cam):
            if so:  # a peça de cima sombreia a de baixo
                sm = ndi.gaussian_filter(np.roll(m, (int(K * 1.1), int(K * .8)), (0, 1)).astype(float), K * .5); val -= .42 * so * sm * (topo >= 0)
            topo[m] = i; val[m] = v[m]
        cob = topo >= 0; C = cob.reshape(N, K, N, K).swapaxes(1, 2).reshape(N, N, -1); T = topo.reshape(N, K, N, K).swapaxes(1, 2).reshape(N, N, -1); V = val.reshape(N, K, N, K).swapaxes(1, 2).reshape(N, N, -1)
        out = np.zeros((N, N, 4)); cheio = C.mean(2) > .42
        for y, x in np.argwhere(cheio):
            t = T[y, x][C[y, x]]; i = np.bincount(t + 0).argmax(); q = V[y, x][(T[y, x] == i)].mean(); r = R[s.cam[i][0]]
            out[y, x] = (*r[int(np.clip(round(q * 6), 0, 6))], 255)
        b = ndi.binary_dilation(cheio, [[0, 1, 0], [1, 1, 1], [0, 1, 0]]) & ~cheio; out[b] = (*contorno, 255)
        # contorno some um pouco onde a luz bate
        for x, y, cor in s.soltos:
            if 0 <= x < N and 0 <= y < N: out[int(y), int(x)] = (*cor, 255)
        im = out.copy(); yy, xx = np.mgrid[0:N, 0:N]; perto = ndi.distance_transform_edt(~(out[..., 3] > 0)); aura = np.select([perto <= 1, perto <= 2, perto <= 3.2], [.62, .34, .15], 0.)
        for x, y, r, cor, f in s.brilhos:
            g = np.clip(1 - np.hypot(xx + .5 - x, yy + .5 - y) / r, 0, 1) ** 1.7 * f; g = np.round(g * 6) / 6; a = im[..., 3:] / 255
            on = im[..., :3] + np.array(cor) * g[..., None] * .34
            fora = np.dstack([np.broadcast_to(np.array(cor, float), (N, N, 3)), np.minimum(1, g * 2.2) * aura * 255]) if halo else np.zeros((N, N, 4))
            im = np.where(a > 0, np.dstack([np.minimum(255, on), im[..., 3]]), np.where(fora[..., 3:] > im[..., 3:], fora, im))
        return Image.fromarray(np.clip(im, 0, 255).astype(np.uint8), 'RGBA')
BRILHA = {'bronze', 'cobre', 'azin', 'abismo', 'ambar', 'lagrima', 'rubi', 'ferro', 'aco', 'prata', 'negro', 'latao', 'ouro', 'gema_v', 'gema_a', 'gema_r', 'brasa', 'alma'}
def disco(x, y, r, n=20, ry=None): return [(x + r * math.cos(a * 2 * math.pi / n), y + (ry or r) * math.sin(a * 2 * math.pi / n)) for a in range(n)]
def suave(pts, n=8, fecha=False):
    """Curva que passa pelos pontos."""
    p = [np.array(q, float) for q in pts]; L = len(p); out = []
    for i in range(L if fecha else L - 1):
        a, b, c, d = (p[(i + k) % L] if fecha else p[min(max(i + k, 0), L - 1)] for k in (-1, 0, 1, 2))
        for t in np.linspace(0, 1, n, endpoint=False): out.append(tuple(.5 * (2*b + (c-a)*t + (2*a-5*b+4*c-d)*t*t + (3*b-a-3*c+d)*t**3)))
    if not fecha: out.append(tuple(p[-1]))
    return out
def gema(p, mat, x, y, r, engaste='ouro', ry=None):
    if engaste: p.forma(engaste, disco(x, y, r + .9, ry=(ry or r) + .9), bisel=.9)
    p.forma(mat, disco(x, y, r, ry=ry), bisel=r, tom=.12, sombra=0); p.forma(mat, disco(x - r * .35, y - (ry or r) * .4, r * .32), bisel=.2, tom=.6, sombra=0)
class Eixo:
    """Régua inclinada: v corre do pé à ponta, u para a direita de quem olha para a ponta."""
    def __init__(s, x, y, graus=45, u=1., v=1.): a = math.radians(graus); s.o = (x, y); s.v = (math.sin(a) * v, -math.cos(a) * v); s.u = (math.cos(a) * u, math.sin(a) * u)
    def __call__(s, pts):
        if isinstance(pts[0], (int, float)): return (s.o[0] + pts[0] * s.u[0] + pts[1] * s.v[0], s.o[1] + pts[0] * s.u[1] + pts[1] * s.v[1])
        return [s(tuple(map(float, q))) for q in pts]
DIAG = Eixo(5.6, 42.4)

class Tema:
    """Materiais de um modelo (t de 1 a 5) numa raridade (r de 0 a 3): o modelo dá a matéria, a raridade dá o acabamento."""
    def __init__(s, t, r):
        s.t, s.r = t, r
        s.metal = [['ferro', 'aco', 'prata', 'negro'], ['ferro', 'aco', 'prata', 'negro'], ['aco', 'aco', 'prata', 'aco'], ['azin', 'azin', 'azin', 'abismo'], ['negro'] * 4][t - 1][r]
        s.tom = [[-.05, -.02, 0, .08], [0, .02, .03, .1], [-.02, .05, .06, .02], [-.1, 0, .09, .12], [-.02, .03, .08, .1]][t - 1][r]
        s.gasto = [.055, .02, 0, 0][r] * (1.3 if t == 1 else 1)
        s.orla = ['ferro' if t < 4 else ('bronze' if t == 4 else 'osso'), 'latao' if t != 5 else 'osso', 'ouro', 'ouro'][r]
        s.pano = [['couro', 'couro', 'pano_s', 'cera', 'veu'][t - 1], 'pano_v', 'pano_a', 'pano_r'][r]
        s.cabo = [['couro', 'couro', 'couro2', 'corda', 'couro2'][t - 1], ['couro', 'couro', 'couro', 'corda', 'couro2'][t - 1], 'pano_a', 'pano_r'][r]
        s.pau = ['madeira', 'madeira', 'madeira', 'teixo', 'teixo'][t - 1]
        s.gema = [None, 'gema_v', 'gema_a', 'gema_r'][r]
        s.luz = [None, None, (80, 165, 255), (190, 85, 255)][r]

def espelha(pts, c=24): return [(2 * c - x, y) for x, y in pts]
