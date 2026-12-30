"""Folha de contato: folha.py <quadros> <id> <clipe,...> <dir,...> <zoom> <saida.png>"""
import sys, glob, numpy as np
from PIL import Image
sys.dont_write_bytecode = True
def compoe(c, a, fundo):
    c, a = c / 255., a / 255.; o = c[..., :3] * c[..., 3:] + np.asarray(fundo) * (1 - c[..., 3:]); o = a[..., :3] * a[..., 3:] + o * (1 - a[..., 3:]); return (o * 255).clip(0, 255).astype(np.uint8)
def linha(q, id, c, d, fundo=(.42, .47, .36)):
    fs = sorted(glob.glob(f'{q}/{id}/body/{c}_{d}_*.png')); r = []
    for f in fs:
        b = np.asarray(Image.open(f)).astype(float); s = f.replace('/body/', '/sword/')
        try: w = np.asarray(Image.open(s)).astype(float)
        except FileNotFoundError: w = np.zeros_like(b)
        r.append(compoe(b, w, fundo))
    return r
if __name__ == '__main__':
    q, id, cs, ds, z, out = sys.argv[1:7]; z = float(z); L = [linha(q, id, c, d) for c in cs.split(',') for d in ds.split(',')]
    A = np.stack([f for l in L for f in l]); m = (np.abs(A.astype(int) - A[0, 0, 0]).max(-1) > 6).any(0); ys, xs = np.flatnonzero(m.any(1)), np.flatnonzero(m.any(0))
    n = max(map(len, L)); W = []
    for l in L:
        l = [f[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1].copy() for f in l]
        for f in l: f[:, 0] = (80, 90, 70)
        l += [np.full_like(l[0], 60)] * (n - len(l)); W.append(np.hstack(l))
    im = Image.fromarray(np.vstack(W)); im.resize((int(im.width * z), int(im.height * z)), Image.LANCZOS).save(out); print(im.size)
