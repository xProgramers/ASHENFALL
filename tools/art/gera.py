"""Renderiza quadros: gera.py <id> <saida> [--clipes a,b] [--dirs S,E] [--threads 1] [--parte i/n]
Cada quadro vira <saida>/<id>/{body,sword}/<clipe>_<dir>_<NN>.png"""
import argparse, json, os, sys
os.environ.setdefault('OMP_NUM_THREADS', '1'); os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
from PIL import Image
from personagem import Personagem
from clipes import clipes
from esqueleto import IDX, Rx, Ry, Rz
DIRS = ['S', 'SE', 'E', 'NE', 'N']

def amostrador(P, C, d):
    """pose(t s) com molas para cabelo e orelhas, em cache"""
    G = np.radians(P.cam.giro[d]); cache = {}; dt = 1 / 240.
    def crua(n):
        t = n * dt * 1000
        q = dict(C.f(t % C.T if C.laco else min(max(t, 0), C.T), d)); rc = np.array(q['rcab'], float)
        if 'rolo' not in q and abs(rc[1]) < 40: rc[1] -= 5 * np.cos(G); rc[0] -= 15 * np.sin(G)      # leve ajuste p/ a câmera ver o rosto
        q['rcab'] = rc; return P.sk.arr(P.sk.pose(q))
    est = {}
    def am(t):
        n = int(round(t / dt))
        if n in cache: return cache[n]
        RR, PP = crua(n); h, ch = IDX['cabeca'], IDX['mecha']; topo = PP[h] + RR[h] @ np.array([0, 4, 34.]); 
        if 'x' not in est: est.update(x=topo.copy(), v=np.zeros(3))
        a = 900 * (topo - est['x']) - 26 * est['v']; est['v'] = est['v'] + a * dt; est['x'] = est['x'] + est['v'] * dt
        des = np.clip(RR[h].T @ (est['x'] - topo), -9, 9)   # atraso da ponta, no espaço da cabeça
        RR, PP = RR.copy(), PP.copy(); RR[ch] = RR[h] @ Ry(des[0] / 30) @ Rx(-des[1] / 30); PP[ch] = PP[h] + RR[h] @ (des * .18)
        for b, s in (('orelhaL', 1), ('orelhaR', -1)):
            RR[IDX[b]] = RR[h] @ Ry(-s * des[2] / 16) @ Rz(s * des[1] / 20)
        cache[n] = RR, PP; return cache[n]
    return am

def simula(P, C, d):
    am = amostrador(P, C, d); T = C.T / 1000; ts = [t / 1000 for t in C.tempos]
    n0 = int(np.floor((-C.pre * T if C.laco else -.8) * 240)); [am(n / 240) for n in range(n0, int(max(ts) * 240) + 3)]
    vel = lambda t: (0, -C.vel / P.cam.escala, 0) if C.laco or 0 <= t else (0, 0, 0)
    X, feito, m = [], {}, P.m
    for i, p in enumerate(m['panos']):
        sob = [feito[m.get('sob', {})[p.nome]]] if p.nome in m.get('sob', {}) else []
        solta = p.puxa
        if p.nome == 'capa': p.puxa = np.r_[0, np.maximum(solta[1:], C.capa)]
        X.append(p.simula(am, P.sk.P0, m.get('cols_por', {}).get(p.nome, m['cols']), T, ts, C.laco, vel, C.pre, fase=i * 1.7, sob=sob)); p.puxa = solta; feito[p.nome] = p
    return [(*am(t), [x[i] for x in X]) for i, t in enumerate(ts)]

INTEIROS = ('dodge', 'death')     # o corpo gira: não faz sentido separar as pernas
PASTA = dict(corpo='body', pernas='legs', arma='sword')
if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('id'); a.add_argument('saida'); a.add_argument('--clipes'); a.add_argument('--dirs'); a.add_argument('--threads', type=int, default=1); a.add_argument('--parte', default='0/1')
    o = a.parse_args(); P = Personagem(o.id, o.threads); Cs = clipes(o.id); i, n = map(int, o.parte.split('/')); k = 0
    for camada in [*PASTA.values(), 'hips']: os.makedirs(f'{o.saida}/{o.id}/{camada}', exist_ok=True)
    for c in (o.clipes.split(',') if o.clipes else Cs):
        for d in (o.dirs.split(',') if o.dirs else DIRS):
            k += 1
            if k % n != i: continue
            hs = []
            for f, (RR, PP, X) in enumerate(simula(P, Cs[c], d)):
                cam, h = P.quadro(RR, PP, X, P.cam.giro[d], c in INTEIROS); hs.append([round(float(v), 2) for v in h])
                for n_, im in cam.items(): Image.fromarray(im).save(f'{o.saida}/{o.id}/{PASTA[n_]}/{c}_{d}_{f:02d}.png')
            json.dump(hs, open(f'{o.saida}/{o.id}/hips/{c}_{d}.json', 'w')); print('OK', o.id, c, d, flush=True)
