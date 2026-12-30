"""Folha de contato: folha.py <quadros> <id> <clipe,...> <dir,...> <zoom> <saida.png>"""
import sys, os, glob, numpy as np
ARMA = os.environ.get('ARMA', 'sword')
from PIL import Image
def linha(q, id, c, d, fundo=(92, 122, 70)):
    r = []
    for f in sorted(glob.glob(f'{q}/{id}/body/{c}_{d}_*.png')):
        o = Image.new('RGBA', Image.open(f).size, (*fundo, 255))
        for cam in ('legs', 'body', ARMA):
            try: o.alpha_composite(Image.open(f.replace('/body/', f'/{cam}/')))
            except FileNotFoundError: pass
        r.append(np.asarray(o.convert('RGB')))
    return r
if __name__ == '__main__':
    q, id, cs, ds, z, out = sys.argv[1:7]; L = [linha(q, id, c, d) for c in cs.split(',') for d in ds.split(',')]; L = [l for l in L if l]
    A = np.stack([f for l in L for f in l]); m = (A != A[0, 0, 0]).any(-1).any(0); ys, xs = np.flatnonzero(m.any(1)), np.flatnonzero(m.any(0)); n = max(map(len, L))
    W = [np.hstack([f[ys[0]:ys[-1] + 2, xs[0]:xs[-1] + 2] for f in l + [np.full_like(l[0], 60)] * (n - len(l))]) for l in L]
    im = Image.fromarray(np.vstack(W)); im.resize((im.width * int(z), im.height * int(z)), 0).save(out); print(im.size)
