"""Lê as folhas .ves e monta um quadro do herói vestido, como o jogo faz. personagem('hero-m', 'idle/SE/00', 'sword', torso='torso-3c') -> RGBA 96x96"""
import json, os, sys, zlib
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); PASTA = os.path.join(AQUI, '../../../public/assets/wardrobe'); sys.path.insert(0, os.path.join(AQUI, '..'))

def desenho(id, nome, pose, clipes=None):
    """um quadro da folha no formato de motor.desenha: (x, y, cor[1,h,w,3], z, liso), ou None"""
    I = json.load(open(f'{PASTA}/indice.json')); quadros = [f'{c}/{d}/{i:02d}' for c, n in I['clipes'].items() if clipes is None or c in I['armas'][clipes] for d in I['dirs'] for i in range(n)]
    b = np.frombuffer(zlib.decompress(open(f'{PASTA}/{id}/{nome}.ves', 'rb').read()), 'u1'); r, n = int(b[1]), int(b[2]); F, D = (int(v) for v in b[4:8].view('<u2')); o = 8
    pal = b[o:o + n * 3].reshape(n, 3); o += r * n * 3; liso = b[o:o + n]; o += n; k = int(b[o:o + 2 * F].copy().view('<u2')[quadros.index(pose)]); o += 2 * F
    cab = b[o:o + 4 * D].reshape(D, 4).astype(int); o += 4 * D; area = cab[:, 2] * cab[:, 3]; x, y, w, h = cab[k]; p = o + int(area[:k].sum())
    if not w: return None
    ix = b[p:p + w * h].reshape(h, w); e = b[p + area.sum():p + area.sum() + w * h].reshape(h, w).astype(int); v = np.zeros((h + 1, w + 1), int)
    for j in range(h):
        for i in range(w):
            if not ix[j, i]: continue
            l, c, q = v[j + 1, i], v[j, i + 1], v[j, i]; mi, ma = min(l, c), max(l, c); v[j + 1, i + 1] = (e[j, i] + ((mi if q >= ma else ma if q <= mi else l + c - q) if mi > 0 else ma)) & 255
    c = np.maximum(ix.astype(int) - 1, 0); return x, y, pal[c][None], v[1:, 1:] * 2, liso[c] > 0

def personagem(id, pose, arma, **veste):
    from veste import junta
    f = {l: veste.get(l, f'{l}-0') for l in ('elmo', 'torso', 'maos', 'pernas', 'pes')}
    baixo, zb = junta([desenho(id, f[l], pose) for l in ('pernas', 'pes')]); cima, zc = junta([desenho(id, n, pose) for n in ('cabeca', f['elmo'], f['torso'], f['maos'])])
    mao, zm = junta([desenho(id, f'arma-{arma}-1a', pose, arma)]); im = baixo.copy()
    for a in (cima, np.where((zm <= np.minimum(zb, zc) + 1)[..., None], mao, 0)): im[a[..., 3] > 0] = a[a[..., 3] > 0]
    return im
