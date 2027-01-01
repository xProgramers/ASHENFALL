"""Vestuário do herói. Cada folha é <herói>/<lugar>-<modelo><acabamento> ou <herói>/<id do lendário>.
  veste.py prova <saida.png> [--heroi hero-m,hero-f] [--so torso-3c,elmo-3c | conjunto 3c] [--dirs S,E] [--clipes idle:0,run:3] [--zoom 4] [--tira]
  veste.py gera [--so torso,elmo-3,arma,arma-sword-3c] [--heroi ...] [--falta: só o que ainda não existe]     grava em public/assets/wardrobe
Acabamento: a comum, b incomum, c raro, d épico."""
import argparse, importlib, json, os, sys, time
os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')   # antes do numpy: quatro processos já ocupam a máquina
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import motor, base
from motor import Q, HEROIS, DIRS, INTEIROS
DEST = os.path.join(motor.AQUI, '../../../public/assets/wardrobe')
MODULO = dict(torso='torso', elmo='elmo', maos='membros', pernas='membros', pes='membros')
LENDARIO = {'olhos-da-ruina': 'elmo', 'casca-do-rei': 'torso', 'manto-da-carpideira': 'torso', 'maos-do-oleiro': 'maos', 'marcha-longa': 'pernas', 'passos-do-andarilho': 'pes'}
MODELOS = dict(torso=range(1, 11), elmo=range(1, 11))      # 6 a 10: roupa de mago (magia.py)
_corpo = {}
def corpo(id):
    if id not in _corpo: _corpo[id] = base.Corpo(id)
    return _corpo[id]
def lugar_de(nome): return LENDARIO.get(nome) or nome.split('-')[0]
def pecas(id, nome):
    """as peças de uma folha. nome: 'cabeca', '<lugar>-0' (viajante), '<lugar>-<modelo><a..d>' ou lendário"""
    cx, l = corpo(id), lugar_de(nome)
    if nome == 'cabeca' or nome.endswith('-0'): return cx.padrao(l)
    m = importlib.import_module(MODULO[l])
    if nome in LENDARIO: return m.LENDARIOS[nome](cx)
    t, r = int(nome.split('-')[1][:-1]), 'abcd'.index(nome[-1])
    if t <= 5: return m.PECAS[l](cx, t, r)
    import magia; return magia.tunica(cx, t - 5, r) if l == 'torso' else m.acerta(cx, magia.chapeu(cx, t - 5, r))
def malha(id, nome): return motor.Malha(id, [pecas(id, nome)], fundo=4 if nome == 'cabeca' else 0, sombra=base.manequim(id, lugar_de(nome) != 'elmo') if lugar_de(nome) in ('cabeca', 'elmo', 'torso', 'maos') else None)
def todos(): return ['cabeca'] + [f'{l}-0' for l in MODULO] + [f'{l}-{t}{r}' for l in MODULO for t in MODELOS.get(l, range(1, 6)) for r in 'abcd'] + list(LENDARIO)
def feitos():
    def tem(n):
        try: return n == 'cabeca' or n.endswith('-0') or (n in importlib.import_module(MODULO[lugar_de(n)]).LENDARIOS if n in LENDARIO else lugar_de(n) in importlib.import_module(MODULO[lugar_de(n)]).PECAS)
        except ModuleNotFoundError: return False
    return [n for n in todos() if tem(n)]

def junta(camadas):
    """o que o jogo faz: fica o pixel mais perto; depois vinco e contorno"""
    from pixel import traca
    c, z, li = np.zeros((Q, Q, 3)), np.full((Q, Q), 1e4), np.zeros((Q, Q), bool)
    for f in camadas:
        if f is None: continue
        x, y, cor, zz, l = f; h, w = zz.shape; s = np.s_[y:y + h, x:x + w]; zz = np.where(zz > 0, zz.astype(float), 1e4); m = zz < z[s]; z[s] = np.where(m, zz, z[s]); c[s] = np.where(m[..., None], cor[0] / 255., c[s]); li[s] = np.where(m, l, li[s])
    return traca(dict(cor=c, a=z < 1e4, z=z, mat=np.where(li, 65, 0)))

def prova(o):
    cl = [(a.split(':')[0], int(a.split(':')[1])) for a in o.clipes.split(',')]; C = motor.clipes('hero-m')
    if o.tira: cl = [(c, i) for c, _ in cl for i in range(len(C[c].tempos))]
    L = [(c, d, i) for d in o.dirs.split(',') for c, i in cl]; linhas = []
    conj = []      # cada conjunto é uma linha
    for s in o.so or ['conjunto 0']:
        r = {l: f'{l}-0' for l in MODULO}
        for n in s.split(','):
            n = n.strip()
            if n.startswith('conjunto'): r.update({l: f'{l}-{n.split()[1]}' for l in MODULO if n.split()[1] == '0' or f'{l}-{n.split()[1]}' in feitos()})
            elif n: r[lugar_de(n)] = n
        conj.append(r)
    for id in o.heroi.split(','):
        mov = motor.movimento(id); cache = {}
        def folha(n):
            if n not in cache: cache[n] = motor.desenha(malha(id, n), L, mov=mov)
            return cache[n]
        for r in conj:
            cima = [folha('cabeca')] + [folha(r[l]) for l in ('elmo', 'torso', 'maos')]; baixo = [folha(r[l]) for l in ('pernas', 'pes')]; fila = []
            for k, (c, d, i) in enumerate(L):
                im = Image.new('RGBA', (Q, Q), (92, 122, 70, 255))
                if c in INTEIROS: cam = [junta([f[k] for f in cima + baixo])[0]]
                else: cam = [junta([f[k] for f in baixo])[0], junta([f[k] for f in cima])[0]]
                for x in cam: im.alpha_composite(Image.fromarray(x))
                fila.append(np.asarray(im.convert('RGB')))
            linhas.append(fila)
    A = np.array(linhas); m = (A != A[0, 0, 0, 0]).any(-1).any((0, 1)); ys, xs = np.flatnonzero(m.any(1)), np.flatnonzero(m.any(0)); A = A[:, :, max(ys[0] - 1, 0):ys[-1] + 2, max(xs[0] - 1, 0):xs[-1] + 2]
    n = o.por or A.shape[1]; B = np.concatenate([np.concatenate([np.concatenate(list(f[i:i + n]) + [np.full_like(f[0], 60)] * (n - len(f[i:i + n])), 1)]) for f in A for i in range(0, len(f), n)]); im = Image.fromarray(B); im = im.resize((im.width * o.zoom, im.height * o.zoom), 0); im.save(o.saida); print(o.saida, im.size)

def gera(o):
    alvo = [n for n in feitos() if not o.so or any(n == s or (n.startswith(s) and lugar_de(n) == lugar_de(s)) for s in ','.join(o.so).split(','))]; tot = 0
    for id in o.heroi.split(','):
        mov = motor.movimento(id)
        for n in alvo:
            if o.falta and os.path.exists(f'{DEST}/{id}/{n}.ves'): continue
            t = time.time(); fr = motor.desenha(malha(id, n), mov=mov); av = [q for q, f in zip(motor.quadros(id), fr) if f and (f[0] == 0 or f[1] == 0 or f[0] + f[3].shape[1] == Q or f[1] + f[3].shape[0] == Q)]
            b = motor.grava(f'{DEST}/{id}/{n}', fr, base.CORES[lugar_de(n)]); tot += b; print(f'{id} {n}: {b / 1024:.0f} KB, {time.time() - t:.1f} s' + (f', ENCOSTA NA BORDA em {len(av)} quadros, ex. {av[0]}' if av else ''), flush=True)
        import armas, arsenal
        for a, p in armas.PASTA.items():
            for n in arsenal.nomes(a):
                if o.so and not any(x in ('arma', f'arma-{p}', n) for x in ','.join(o.so).split(',')) or o.falta and os.path.exists(f'{DEST}/{id}/{n}.ves'): continue
                t = time.time(); fr = motor.desenha(arsenal.malha(id, a, n), arma=a, mov=mov); av = [q for q, f in zip(motor.quadros(id, a), fr) if f and (f[0] == 0 or f[1] == 0 or f[0] + f[3].shape[1] == Q or f[1] + f[3].shape[0] == Q)]
                b = motor.grava(f'{DEST}/{id}/{n}', fr, 40); tot += b; print(f'{id} {n}: {b / 1024:.0f} KB, {time.time() - t:.1f} s' + (f', ENCOSTA NA BORDA em {len(av)} quadros, ex. {av[0]}' if av else ''), flush=True)
    C = motor.clipes('hero-m'); json.dump(dict(quadro=Q, dirs=DIRS, clipes={c: len(v.tempos) for c, v in C.items()}, armas={p: [c for c in C if c in armas.CLIPES[a]] for a, p in armas.PASTA.items()}), open(f'{DEST}/indice.json', 'w'), separators=(',', ':'))
    print(f'{tot / 1048576:.1f} MB')

if __name__ == '__main__':
    a = argparse.ArgumentParser(); s = a.add_subparsers(dest='faz', required=True); p = s.add_parser('prova'); p.add_argument('saida'); g = s.add_parser('gera')
    g.add_argument('--falta', action='store_true')
    for q in (p, g): q.add_argument('--so', action='append', default=[]); q.add_argument('--heroi', default='hero-m' if q is p else 'hero-m,hero-f')
    p.add_argument('--dirs', default='S,SE,E,NE,N'); p.add_argument('--clipes', default='idle:0'); p.add_argument('--zoom', type=int, default=4); p.add_argument('--tira', action='store_true'); p.add_argument('--por', type=int, default=0)
    o = a.parse_args(); dict(prova=prova, gera=gera)[o.faz](o)
