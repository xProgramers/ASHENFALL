"""Empacota os quadros em atlas do Phaser (JSON hash) e escreve o manifesto. atlas.py <quadros> <id> <destino>"""
import sys, os, json, glob, numpy as np
from PIL import Image
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from clipes import clipes
from render3d import Q, ANC
from gera import DIRS

def empacota(tam, W, m=2):
    """skyline: lista de (w,h) -> posições e altura"""
    ordem = sorted(range(len(tam)), key=lambda i: (-tam[i][1], -tam[i][0])); ceu = np.zeros(W, int); pos = [None] * len(tam)
    for i in ordem:
        w, h = tam[i][0] + m, tam[i][1] + m
        jan = np.lib.stride_tricks.sliding_window_view(ceu, w)[::4].max(1); k = int(jan.argmin()); x, y = k * 4, int(jan[k])
        pos[i] = (x, y); ceu[x:x + w] = y + h
    return pos, int(ceu.max())

def camada(q, id, nome, dest, C, avisos):
    fr = []
    for c, cl in C.items():
        for d in DIRS:
            for i in range(len(cl.tempos)):
                im = np.asarray(Image.open(f'{q}/{id}/{nome}/{c}_{d}_{i:02d}.png')); a = im[..., 3] > 0
                if a.any():
                    ys, xs = np.flatnonzero(a.any(1)), np.flatnonzero(a.any(0)); x0, x1, y0, y1 = xs[0], xs[-1] + 1, ys[0], ys[-1] + 1
                    if x0 == 0 or y0 == 0 or x1 == Q or y1 == Q: avisos.append(f'{nome} {c}/{d}/{i:02d} encosta na borda')
                else: x0, x1, y0, y1 = 0, 1, 0, 1
                fr.append((f'{c}/{d}/{i:02d}', int(x0), int(y0), im[y0:y1, x0:x1]))
    tam = [(f[3].shape[1], f[3].shape[0]) for f in fr]
    for W in (1024, 2048, 3072, 4096):
        pos, H = empacota(tam, W)
        if H <= max(W, 2048) or W == 4096: break
    assert H <= 4096, H
    H = (H + 3) // 4 * 4; A = np.zeros((H, W, 4), np.uint8); J = {}
    for (n, sx, sy, im), (x, y) in zip(fr, pos):
        h, w = im.shape[:2]; A[y:y + h, x:x + w] = im
        J[n] = dict(frame=dict(x=x, y=y, w=w, h=h), rotated=False, trimmed=True, spriteSourceSize=dict(x=sx, y=sy, w=w, h=h), sourceSize=dict(w=Q, h=Q))
    base = f'{id}-{nome}'; Image.fromarray(A).save(f'{dest}/{base}.webp', quality=94, alpha_quality=100, method=4)
    json.dump(dict(frames=J, meta=dict(app='ashenfall/tools/art', image=f'{base}.webp', format='RGBA8888', size=dict(w=W, h=H), scale='1')), open(f'{dest}/{base}.json', 'w'), separators=(',', ':'))
    print(base, W, H, len(J), 'quadros', os.path.getsize(f'{dest}/{base}.webp') // 1024, 'KB'); return dict(image=f'{base}.webp', atlas=f'{base}.json')

if __name__ == '__main__':
    q, id, dest = sys.argv[1:4]; C = clipes(id); av = []; os.makedirs(dest, exist_ok=True)
    m = dict(id=id, frameSize=Q, anchor=dict(x=ANC[0], y=ANC[1]), dirs=DIRS, clips={c: cl.meta() for c, cl in C.items()}, body=camada(q, id, 'body', dest, C, av))
    if glob.glob(f'{q}/{id}/sword/*.png'): m['weapon'] = camada(q, id, 'sword', dest, C, av)
    json.dump(m, open(f'{dest}/{id}.json', 'w'), indent=2); print('\n'.join(av))
