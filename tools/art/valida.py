"""Confere atlas x manifesto e mede deslize do pé e alcance dos golpes. valida.py [pasta] [ids...]"""
import sys, os, json, numpy as np
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
AQ = os.path.dirname(os.path.abspath(__file__)); dest = sys.argv[1] if len(sys.argv) > 1 else os.path.join(AQ, '../../public/assets/characters'); erros = 0
def erro(*a):
    global erros; erros += 1; print('ERRO', *a)
from clipes import clipes
from render3d import camera, Q, MUNDO
from esqueleto import Rz, IDX
import modelos
from armas import CLIPES, PASTA
from tipos import HEROIS, rig
def tela(cam, p): return np.array([p[0], -(p[1] * cam.seno + p[2] * cam.alto * cam.cosseno)]) * cam.escala
for id in sys.argv[2:] or ['hero-m', 'hero-f', 'goblin']:
    m = json.load(open(f'{dest}/{id}.json')); todos = {f'{c}/{d}/{i:02d}' for c, v in m['clips'].items() for d in m['dirs'] for i in range(v['frames'])}
    armas = m.get('weapons', {})
    for cam in ('body', 'legs', *armas):
        if cam not in m and cam not in armas: continue
        ref = armas.get(cam) or m[cam]; cs = {PASTA[a]: v for a, v in CLIPES.items()}.get(cam) if id in HEROIS else None
        nomes = {n for n in todos if not cs or n.split('/')[0] in cs}
        at = json.load(open(f"{dest}/{ref['atlas']}")); im = Image.open(f"{dest}/{ref['image']}"); A = np.asarray(im.convert('RGBA'))[..., 3]
        if set(at['frames']) != nomes: erro(id, cam, 'nomes diferentes', len(set(at['frames']) ^ nomes))
        if im.size != (at['meta']['size']['w'], at['meta']['size']['h']) or max(im.size) > 4096: erro(id, cam, im.size)
        vazio = 0
        for n, f in at['frames'].items():
            r, s = f['frame'], f['spriteSourceSize']
            if r['x'] + r['w'] > im.width or r['y'] + r['h'] > im.height or s['x'] + s['w'] > Q or s['y'] + s['h'] > Q or f['sourceSize'] != {'w': Q, 'h': Q}: erro(id, cam, n, 'retângulo')
            v = A[r['y']:r['y'] + r['h'], r['x']:r['x'] + r['w']].max() < 40; vazio += v
            if v and cam == 'body': erro(id, n, 'vazio')
            if r['w'] > 1 and (s['x'] == 0 or s['y'] == 0 or s['x'] + s['w'] == Q or s['y'] + s['h'] == Q): erro(id, cam, n, 'encosta na borda do quadro')
        print(id, cam, im.size, len(at['frames']), 'quadros;', vazio, 'escondidos')
    for c, v in m['clips'].items():
        if 'activeFrame' in v and not 0 < v['activeFrame'] < v['recoveryFrame'] < v['frames']: erro(id, c, 'fases')
    # pé: posição da bola do pé na tela + deslocamento do personagem deve ser constante durante o apoio
    if rig(id) == 'bicho' or 'run' not in m['clips']: continue
    sk = modelos.constroi(id)['sk']; cm = camera(id); C = clipes(id)
    for c in ('walk', 'run'):
        pior = 0
        for d, vt in dict(S=(0, 1), SE=(.7071, .7071), E=(1, 0), NE=(.7071, -.7071), N=(0, -1)).items():
            G = Rz(np.radians(cm.giro[d])); n = 60; ant = {}
            for i in range(n + 1):
                t = i / n * C[c].T; q = C[c].f(t % C[c].T, d); RR, PP = sk.arr(sk.pose(q))
                for L in 'LR':
                    b = IDX['pe' + L]; p = G @ (PP[b] + RR[b] @ np.array([0, -sk.bola, -sk.torn])); s = tela(cm, p) + np.array(vt) * C[c].passada * i / n
                    apoio = q['p' + L][2] == 0 and q['p' + L][3] >= 0
                    if apoio and L in ant: pior = max(pior, np.linalg.norm(s - ant[L]))
                    if apoio: ant.setdefault(L, s)
                    else: ant.pop(L, None)
        print(f'  {id} {c}: passada {C[c].passada * MUNDO:.0f} unidades, deslize máx. do pé no apoio {pior * MUNDO / 2:.1f} px de arte')
print('ERROS:', erros); sys.exit(bool(erros))
