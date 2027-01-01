"""Folha de prova: python prova.py saida.png tipo [tipo...]. Linhas: modelos; colunas: raridades."""
import sys
from concurrent.futures import ProcessPoolExecutor
from PIL import Image
def um(a):
    from gera import desenha
    return desenha(*a)
if __name__ == '__main__':
    tipos = sys.argv[2:]; jobs = [(k, t, r) for k in tipos for t in range(1, 6) for r in range(4)]
    with ProcessPoolExecutor(4) as ex: ims = dict(zip(jobs, ex.map(um, jobs, chunksize=5)))
    E = 3; C = 48 * E + 6; W = Image.new('RGBA', (len(tipos) * (4 * C + 14), 5 * C), (34, 27, 30, 255))
    for (k, t, r), im in ims.items(): W.alpha_composite(im.resize((144, 144), 0), (tipos.index(k) * (4 * C + 14) + r * C + 3, (t - 1) * C + 3))
    W.convert('RGB').save(sys.argv[1])
