"""Empacota os quadros em atlas do Phaser (JSON hash) e escreve o manifesto. atlas.py <quadros> <id> <destino>"""
import sys, os, json, glob, numpy as np
from PIL import Image
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from clipes import clipes
from render3d import Q, ANC
from gera import DIRS, INTEIROS
from armas import CLIPES, PASTA
from pixel import paleta
from tipos import HEROIS

def empacota(tam, W, m=2):
    """skyline: lista de (w,h) -> posições e altura"""
    ordem = sorted(range(len(tam)), key=lambda i: (-tam[i][1], -tam[i][0])); ceu = np.zeros(W, int); pos = [None] * len(tam)
    for i in ordem:
        w, h = tam[i][0] + m, tam[i][1] + m
        jan = np.lib.stride_tricks.sliding_window_view(ceu, w)[::4].max(1); k = int(jan.argmin()); x, y = k * 4, int(jan[k])
        pos[i] = (x, y); ceu[x:x + w] = y + h
    return pos, int(ceu.max())

def le(q, id, nome, C): return [(f'{c}/{d}/{i:02d}', np.asarray(Image.open(f'{q}/{id}/{nome}/{c}_{d}_{i:02d}.png'))) for c, cl in C.items() for d in DIRS for i in range(len(cl.tempos))]

def camada(id, nome, quadros, dest, avisos):
    fr = []
    for n, im in quadros:
        a = im[..., 3] > 0; x0, x1, y0, y1 = 0, 1, 0, 1
        if a.any():
            ys, xs = np.flatnonzero(a.any(1)), np.flatnonzero(a.any(0)); x0, x1, y0, y1 = xs[0], xs[-1] + 1, ys[0], ys[-1] + 1
            if x0 == 0 or y0 == 0 or x1 == Q or y1 == Q: avisos.append(f'{nome} {n} encosta na borda')
        fr.append((n, int(x0), int(y0), im[y0:y1, x0:x1]))
    # quadros idênticos (parado, pernas no golpe) ocupam um lugar só
    chave = [f[3].tobytes() + bytes(str(f[3].shape), 'ascii') for f in fr]; unicos = {k: f[3] for k, f in zip(chave, fr)}; ks = list(unicos); tam = [(unicos[k].shape[1], unicos[k].shape[0]) for k in ks]
    for W in (512, 1024, 2048):
        pos, H = empacota(tam, W)
        if H <= W: break
    H = (H + 3) // 4 * 4; A = np.zeros((H, W, 4), np.uint8); J = {}; onde = dict(zip(ks, pos))
    for k in ks: x, y = onde[k]; im = unicos[k]; A[y:y + im.shape[0], x:x + im.shape[1]] = im
    for (n, sx, sy, im), k in zip(fr, chave):
        h, w = im.shape[:2]; x, y = onde[k]; J[n] = dict(frame=dict(x=x, y=y, w=w, h=h), rotated=False, trimmed=True, spriteSourceSize=dict(x=sx, y=sy, w=w, h=h), sourceSize=dict(w=Q, h=Q))
    base = f'{id}-{nome}'; Image.fromarray(A).quantize(256, method=Image.Quantize.FASTOCTREE, dither=0).save(f'{dest}/{base}.png', optimize=True) if len(np.unique(A.reshape(-1, 4), axis=0)) <= 256 else Image.fromarray(A).save(f'{dest}/{base}.png', optimize=True)
    json.dump(dict(frames=J, meta=dict(app='ashenfall/tools/art', image=f'{base}.png', format='RGBA8888', size=dict(w=W, h=H), scale='1')), open(f'{dest}/{base}.json', 'w'), separators=(',', ':'))
    print(base, W, H, len(J), 'quadros', os.path.getsize(f'{dest}/{base}.png') // 1024, 'KB'); return dict(image=f'{base}.png', atlas=f'{base}.json')

if __name__ == '__main__':
    q, id, dest = sys.argv[1:4]; C = clipes(id); av = []; os.makedirs(dest, exist_ok=True); nomes = [n for n in ('body', 'legs', *PASTA.values()) if glob.glob(f'{q}/{id}/{n}/*.png')]
    # o goblin tem uma arma só, com todos os clipes; a do herói traz apenas os que ela usa
    usa = {PASTA[a]: cs for a, cs in CLIPES.items()} if id in HEROIS else {}
    if id in HEROIS: nomes = []      # o desenho do herói vem do vestuário (roupa/); daqui sai só o manifesto
    lidos = [le(q, id, n, {c: C[c] for c in usa.get(n, C)}) for n in nomes]; todos = iter(paleta([im for l in lidos for _, im in l]) if nomes else []); lidos = [[(n, next(todos)) for n, _ in l] for l in lidos]
    m = dict(id=id, frameSize=Q, anchor=dict(x=ANC[0], y=ANC[1]), dirs=DIRS, clips={c: cl.meta() for c, cl in C.items()})
    for n, l in zip(nomes, lidos): (m if n in ('body', 'legs') else m.setdefault('weapons', {}))[n] = camada(id, n, l, dest, av)
    if id in HEROIS: m['whole'] = list(INTEIROS); m['hips'] = {f'{c}/{d}': [[round(v) for v in h] for h in json.load(open(f'{q}/{id}/hips/{c}_{d}.json'))] for c in C for d in DIRS}
    json.dump(m, open(f'{dest}/{id}.json', 'w'), separators=(',', ':')); print('\n'.join(av))
