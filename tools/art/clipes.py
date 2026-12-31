"""Animações. Tempos em ms; ângulos em graus. Azimute 0 = frente, + = direita do personagem; elevação + = para cima.
pel: deslocamento do quadril; rpel/rche/rcab: giro, inclinação para a frente, inclinação lateral (quadril, peito, cabeça);
mX: mão (azimute, elevação, distância do ombro); gX: para onde aponta a lâmina/polegar; cotX: lado do cotovelo;
pX: pé (x, y, altura, ângulo, abertura) — ângulo + levanta o calcanhar girando na bola do pé."""
import numpy as np
from esqueleto import anima
from render3d import camera, MUNDO
from tipos import GENTE, rig
CAM = camera('heroi')     # trocada por clipes(id) antes de montar os clipes

def chao(cam, d):
    """quanto o passo cresce no chão 3D para o pé cobrir a mesma distância NA TELA em cada direção"""
    k = cam.k; return {'E': 1.0, 'S': k, 'N': k}.get(d, np.sqrt(.5 + .5 * k * k))

GUARDA = dict(pel=(0, 0, -5), rpel=(-14, 3, 0), rche=(-20, 5, 0), rcab=(-4, -8, 0), ombL=(0, 0, 0), ombR=(0, 0, 0),
              mR=(42, -58, 46), gR=(48, -28), fioR=0.0, cotR=(150, -20), mL=(-28, -56, 45), gL=(10, 10), cotL=(-150, -10),
              pL=(2.5, -9, 0, 0, 8), pR=(-3, 9, 0, 0, -28))
class Clipe:
    def __init__(s, f, T, tempos, laco, fps, vel=0.0, ativo=None, recup=None, passada=None, pre=3, capa=0.0):
        """f(t_ms, dir)->pose; T e tempos em ms; vel em px/s de tela (vento no pano);
        capa: rigidez mínima da capa (no rolamento ela acompanha o corpo em vez de passar para a frente)"""
        s.__dict__.update(f=f, T=T, tempos=tempos, laco=laco, fps=fps, vel=vel, ativo=ativo, recup=recup, passada=passada, pre=pre, capa=capa)
    def meta(s):
        m = dict(frames=len(s.tempos), loop=s.laco, fps=s.fps)
        if s.ativo is not None: m.update(activeFrame=s.ativo, recoveryFrame=s.recup)
        if s.passada: m['strideLength'] = round(s.passada * MUNDO)
        return m

def laco(f, T, n, **k): return Clipe(f, T, [i * T / n for i in range(n)], True, round(n * 1000 / T, 2), **k)
def golpe(chaves, base, segs, baixa=0.0, **k):
    """segs: [(duração_ms, quadros)] x3 = preparo, ativo, recuperação. Amostra no fim de cada fatia: o 1º quadro já se mexe."""
    t0, ts = 0, []
    for i, (d, n) in enumerate(segs):
        ts += [t0 + d * ((j + (.85 if i == 0 else .5)) / n) for j in range(n)]; t0 += d
    cam = CAM; f0 = anima(chaves, base); a = segs[0][1]; r = a + segs[1][1]; ini, fim_ = segs[0][0], segs[0][0] + segs[1][0]
    def f(t, d):
        # de frente para a câmera a lâmina na altura do peito quase não passa dos pés: baixa a mira no meio do golpe
        q = f0(t); k = baixa * max(0, np.cos(np.radians(cam.giro[d]))) * np.clip((t - ini * .5) / (ini * .7), 0, 1) * np.clip((fim_ + 130 - t) / 110, 0, 1)
        if k > 0:
            m, g = np.array(q['mR'], float), np.array(q['gR'], float); fr = lambda az: max(0, np.cos(np.radians(az))) ** .7
            m[1] -= 20 * k * fr(m[0]); g[1] -= 30 * k * fr(g[0]); q['mR'], q['gR'] = m, g; q['rche'] = np.array(q['rche'], float) + (0, 6 * k, 0)
        return q
    return Clipe(f, t0, ts, False, round(len(ts) * 1000 / t0, 2), ativo=a, recup=r, **k)
def solto(chaves, base, T, n, **k):
    f = anima(chaves, base); return Clipe(lambda t, d: f(t), T, [T * (i + .5) / n for i in range(n)], False, round(n * 1000 / T, 2), **k)

def passo(base, T, S, duty, sobe, bob, lat, giroq, girop, incl, braco, corre, largura=0.0, calc=45, ponta=-16, centro=0.0, zb=-3, extra=None, fundo=(0, 0), curto=(.68, .86)):
    """andar/correr: pé cravado no chão durante o apoio (desloca exatamente na velocidade do personagem).
    fundo: em S/N a passada cresce no chão 3D; encurta o apoio e baixa o quadril nesse tanto, para a perna não esticar"""
    cam = CAM; duty0, zb0 = duty, zb
    def pe(p, L, duty):
        p = p % 1; a = L * duty / 2
        if p < duty:
            u = p / duty; y = -a + 2 * a * u
            pit = ponta * max(0, 1 - u / .18) if u < .18 else calc * max(0, (u - .62) / .38) ** 1.5
            return y, 0.0, pit
        u = (p - duty) / (1 - duty); m = L * (1 - duty) * .75   # derivada igual à do apoio nas pontas (Hermite)
        h00, h10, h01, h11 = 2 * u**3 - 3 * u**2 + 1, u**3 - 2 * u**2 + u, -2 * u**3 + 3 * u**2, u**3 - u**2
        y = h00 * a + h10 * m + h01 * -a + h11 * m
        z = sobe * np.sin(np.pi * u ** .85) ** 1.3
        k = np.clip(u / .30, 0, 1); q = np.clip((u - .30) / .62, 0, 1); q = q * q * (3 - 2 * q); pit = (calc + (22 if corre else 8) * np.sin(np.pi * k / 2)) * (1 - q) + ponta * q
        return y, z, pit
    def f(t, d):
        ph = (t / T) % 1; w = 2 * np.pi * ph; L = S / cam.escala * chao(cam, d); q = dict(base)
        if corre: L *= {'E': 1.0, 'S': curto[0], 'N': curto[0]}.get(d, curto[1])      # de frente, a passada inteira esticaria a perna na tela
        fu = np.cos(np.radians(cam.giro[d])) ** 2; duty = duty0 - fundo[0] * fu; zb = zb0 - fundo[1] * fu
        yl, zl, al = pe(ph, L, duty); yr, zr, ar = pe(ph + .5, L, duty)
        q['pL'] = (-largura, yl + centro, zl, al, 5); q['pR'] = (largura, yr + centro, zr, ar, -5)
        fase = duty / 2 if corre else duty / 2 + .25
        zz = -bob * np.cos(2 * (w - 2 * np.pi * fase)); lad = np.sin(w + (.0 if not corre else .4))
        q['pel'] = (lat * lad, -1.5 * np.sin(2 * w) if not corre else 0, zb + zz)
        q['rpel'] = (-giroq * np.cos(w), incl * .45, 3.0 * lad); q['rche'] = (girop * np.cos(w - .25), incl + (2.0 * np.cos(2 * w - .6)), -2.6 * lad)
        q['rcab'] = (.18 * girop * np.cos(w - .5), base['rcab'][1] + 2.0 * np.cos(2 * w - 1.3), -1.0 * lad)
        q['refL'] = q['refR'] = 1; amp, meio, r, rs = braco; c = np.cos(w - .22)
        q['mL'] = (-6, -90 + meio - amp * c, r + (3 if corre else 0) * c); q['mR'] = (6, -90 + meio * .6 + amp * .62 * c, rs)
        q['abL'] = 6; q['abR'] = 7; q['cotL'] = (-165, -5); q['cotR'] = (160, -5); q['gL'] = (0, meio - amp * c + 5)
        q['ombL'] = (0, 1.6 * c, 0); q['ombR'] = (0, -1.6 * c, 0)
        if extra: extra(q, w)
        return q
    return f

# ------------------------------------------------------------------ heróis
def heroi():
    G = dict(GUARDA, pel=(0, 0, -2.5), rpel=(-12, 1, 0), rche=(-17, 2, 0), rcab=(-4, -7, 0), mR=(50, -62, 46), gR=(52, -30), mL=(-34, -60, 45)); C = {}
    def idle(t, d):
        w = 2 * np.pi * t / 1500; s, a, b = np.sin(w), np.sin(w - .7), np.sin(w - 1.2); q = dict(G)
        q['pel'] = (.7 * np.sin(w - .3), 0, -2.9 + .8 * s); q['resp'] = 1.1 * s; q['rche'] = (-17 + 1.4 * a, 2 - 2.0 * s, .8 * a)
        q['rcab'] = (-4 - 1.2 * b, -7 + 1.7 * a, -.6 * b); q['mR'] = (50 + 1.5 * a, -62 + 2.2 * a, 46 - .8 * s); q['gR'] = (52 + 2 * b, -30 + 3.6 * b)
        q['mL'] = (-34 - 3 * a, -60 + 2.6 * a, 45 - .8 * s); q['ombL'] = q['ombR'] = (0, 0, .9 * s); return q
    C['idle'] = laco(idle, 1500, 12, pre=2)
    def esp_anda(q, w): q['gR'] = (74, -34 + 5 * np.cos(w - .7)); q['refR'] = 1
    C['walk'] = laco(passo(G, 800, 88, .60, 9, 2.0, 2.2, 9, 11, 5, (27, 10, 50, 49), False, .6, extra=esp_anda), 800, 12, vel=110, passada=88)
    def esp_corre(q, w):
        q['gR'] = (128 + 7 * np.cos(w - .6), -14 + 7 * np.cos(2 * w - .9)); q['mR'] = (22, -84 + 18 * np.cos(w - .2), 45); q['cotR'] = (150, 10)
    # trote ereto: quadril alto, joelho baixo e tronco quase parado. A corrida antiga, funda e com o joelho no peito, parecia agachar a cada passo.
    C['run'] = laco(passo(G, 600, 140, .42, 11, 1.8, 1.2, 10, 12, 11, (36, 22, 42, 48), True, -1.6, calc=44, ponta=-10, zb=-2.5, extra=esp_corre, fundo=(.06, 0), curto=(.46, .74)), 600, 12, vel=560, passada=140)

    fim = {k: G[k] for k in G}
    base = dict(G)
    C['attack1'] = golpe([
        (0, dict(fim)),
        (92, dict(pel=(-4, 6, -10), rpel=(-34, -2, 0), rche=(-68, -4, 7), rcab=(4, -8, 0), fioR=.55, mR=(118, 20, 42), gR=(168, 46), cotR=(120, -35), mL=(-2, -12, 44), gL=(20, 40), cotL=(-90, -50), pL=(4, -16, 5, -14, 6), pR=(-5, 11, 0, 0, -38), ombR=(0, 3, 3))),
        (138, dict(pel=(0, -11, -14), rpel=(4, 6, 0), rche=(14, 15, 0), rcab=(0, -4, 0), fioR=.95, mR=(18, -8, 55), gR=(30, 4), cotR=(90, -60), mL=(-80, -30, 42), pL=(5, -28, 0, 0, 4), pR=(-5, 11, 0, 12, -34), ombR=(0, -4, 0))),
        (178, dict(pel=(3, -15, -16), rpel=(22, 8, 0), rche=(54, 18, -5), rcab=(6, -4, 0), mR=(-52, -20, 48), gR=(-88, -10), mL=(-135, -30, 45), gL=(-60, 0), cotL=(-150, 0), pR=(-5, 11, 0, 26, -28), ombR=(0, -5, 0))),
        (222, dict(pel=(3, -16, -16), rpel=(26, 8, 0), rche=(66, 18, -6), rcab=(8, -4, 0), fioR=.9, mR=(-68, -26, 44), gR=(-128, -14), cotR=(60, -60), mL=(-140, -34, 45), pL=(5, -28, 0, 0, 4), pR=(-5, 11, 0, 28, -28))),
        (290, dict(fioR=.3, gR=(-60, -48), mR=(-20, -52, 44), pL=(4, -18, 4, 4, 6), rche=(24, 11, -2))),
        (360, dict(fim))], base, [(100, 3), (80, 4), (180, 5)], baixa=1.0)
    lunge = dict(pL=(5, -20, 0, 0, 4), pR=(-5, 11, 0, 20, -30))
    C['attack2'] = golpe([
        (0, dict(fim, **lunge, pel=(2, -8, -12), rpel=(14, 6, 0), rche=(48, 12, -4), fioR=.8, mR=(-52, -28, 44), gR=(-100, 30), cotR=(60, -60), mL=(-120, -40, 44))),
        (90, dict(pel=(4, 2, -11), rpel=(30, 2, 0), rche=(80, 2, -7), rcab=(4, -8, 0), mR=(-78, 2, 40), gR=(-100, 65), cotR=(40, -60), mL=(-105, -42, 42), pL=(5, -20, 0, 0, 2), pR=(-5, 0, 6, 10, -20), ombR=(0, -5, 3))),
        (138, dict(pel=(0, -10, -14), rpel=(-4, 7, 0), rche=(2, 14, 0), rcab=(0, -5, 0), fioR=.95, mR=(-2, -6, 55), gR=(-14, 6), cotR=(60, -70), mL=(-60, -40, 40), pR=(-3, -26, 0, 0, -6), pL=(5, -16, 0, 16, 6))),
        (178, dict(pel=(-3, -14, -15), rpel=(-26, 7, 0), rche=(-52, 12, 6), rcab=(-6, -6, 0), mR=(72, 2, 53), gR=(98, 10), cotR=(110, -50), mL=(-30, -40, 40), pL=(5, -10, 0, 28, 10), ombR=(0, 3, 2))),
        (222, dict(pel=(-3, -14, -15), rche=(-64, 10, 7), fioR=.9, mR=(92, 4, 50), gR=(142, 18), rpel=(-30, 7, 0), mL=(-22, -44, 42), pR=(-3, -26, 0, 0, -6), pL=(5, -10, 0, 28, 10))),
        (295, dict(fioR=.3, gR=(92, -30), mR=(66, -40, 46), pR=(-3, -8, 5, 4, -18), rche=(-40, 8, 3))),
        (360, dict(fim))], base, [(100, 3), (80, 4), (180, 5)], baixa=1.0)
    C['thrust'] = golpe([
        (0, dict(fim)),
        (108, dict(pel=(-2, 12, -14), rpel=(-38, 2, 0), rche=(-66, 0, 4), rcab=(2, -6, 0), mR=(158, -30, 31), gR=(2, 4), cotR=(170, 10), mL=(4, -10, 50), gL=(0, 60), cotL=(-90, -50), pL=(3, -10, 6, -14, 4), pR=(-5, 14, 0, 0, -50), ombR=(0, 4, 0))),
        (165, dict(pel=(1, -3, -21), rpel=(18, 8, 0), rche=(40, 20, -3), rcab=(2, -8, 0), mR=(4, -5, 53), gR=(0, -1), cotR=(90, -60), mL=(-140, -20, 48), gL=(-140, 0), cotL=(-150, 0), pL=(3, -30, 0, 0, 2), pR=(-5, 27, 0, 40, -32), ombR=(0, -7, 0))),
        (232, dict(pel=(1, -5, -22), rche=(46, 21, -3), rpel=(20, 8, 0), mR=(2, -5, 54), gR=(0, -2), mL=(-146, -24, 48), ombR=(0, -8, 0))),
        (285, dict(pel=(1, -4, -21), rche=(42, 18, -3), mR=(4, -8, 54), gR=(2, -4), pL=(3, -30, 0, 0, 2), pR=(-5, 27, 0, 38, -32))),
        (380, dict(pel=(0, -4, -12), pL=(3, -18, 5, 6, 5), rche=(4, 10, 0), mR=(28, -40, 48), gR=(28, -24))),
        (460, dict(fim))], base, [(120, 4), (110, 3), (230, 5)], baixa=1.0)
    C['cast'] = golpe([
        (0, dict(fim)),
        (90, dict(pel=(-2, 4, -9), rche=(6, 4, 3), mL=(-60, -30, 34), gL=(-60, 60), cotL=(-140, -30), rcab=(0, -6, 0), mR=(70, -46, 44), gR=(95, -30))),
        (200, dict(pel=(-3, 9, -13), rpel=(16, -2, 0), rche=(46, -7, 5), rcab=(-2, -10, 0), mL=(-128, 22, 38), gL=(-90, 80), cotL=(-120, -30), mR=(20, -28, 46), gR=(40, 10), cotR=(110, -50), pL=(3, -13, 5, -14, 6), pR=(-5, 11, 0, 0, -36))),
        (250, dict(pel=(1, -13, -14), rpel=(-24, 8, 0), rche=(-46, 15, -4), rcab=(0, -6, 0), mL=(-2, 2, 56), gL=(0, 85), cotL=(-90, -60), mR=(110, -36, 46), gR=(130, -18), cotR=(150, -10), pL=(3, -27, 0, 0, 4), pR=(-5, 11, 0, 24, -34), ombL=(0, -6, 1))),
        (320, dict(pel=(1, -14, -14), rche=(-50, 15, -4), mL=(4, -4, 55), gL=(10, 75), mR=(114, -38, 46), gR=(136, -20), pL=(3, -27, 0, 0, 4), pR=(-5, 11, 0, 24, -34), ombL=(0, -6, 0))),
        (415, dict(mL=(-14, -38, 48), rche=(-34, 9, -1), pL=(3, -16, 4, 4, 6), mR=(70, -52, 46), gR=(85, -28))),
        (500, dict(fim))], base, [(220, 6), (60, 2), (220, 4)])
    # arco: braço direito firme na frente, o esquerdo puxa a corda (tensa) até o rosto; a flecha some quando sai
    mira = dict(rpel=(34, 2, 0), rcab=(0, -6, 0), mR=(2, 1, 55), gR=(28, 74), cotR=(95, -40), pL=(6, 11, 0, 0, 34), pR=(-3, -15, 0, 0, -4), pel=(0, 0, -10))
    C['shoot'] = golpe([
        (0, dict(fim, tensa=0, flecha=0)),
        (60, dict(mira, rche=(44, 4, 0), mL=(20, 4, 48), gL=(60, 20), cotL=(-120, 0), tensa=0, flecha=1)),
        (85, dict(tensa=1, flecha=1, mL=(22, 6, 42))),
        (190, dict(mira, rche=(62, -1, -3), mL=(16, 12, 17), gL=(60, 20), cotL=(-165, 14), tensa=1, flecha=1, ombL=(0, 3, 0))),
        (208, dict(tensa=1, flecha=1)), (212, dict(tensa=0, flecha=0, mR=(2, 1, 56))),
        (250, dict(mira, rche=(70, -3, -5), mL=(-150, 6, 34), gL=(-120, 20), cotL=(-160, 0), mR=(0, 4, 57), gR=(20, 66), ombL=(0, 5, 0), tensa=0, flecha=0)),
        (330, dict(rche=(50, 2, -2), mL=(-120, -34, 44), mR=(8, -16, 54), gR=(24, 56))),
        (450, dict(fim, gR=(48, 24), tensa=0, flecha=0))], base, [(210, 6), (60, 2), (180, 4)])
    def inclina(f, cam=CAM):
        # de frente e de costas o arco em pé fica de perfil para a câmera e some: inclina para o lado
        def g(t, d): q = dict(f(t, d)); k = abs(np.cos(np.radians(cam.giro[d]))); q['gR'] = np.array(q['gR'], float) + (50 * k, -36 * k); return q
        return g
    C['shoot'].f = inclina(C['shoot'].f)
    # cajado: 1 aponta e dispara; 2 ergue com as duas mãos e bate no chão
    C['staff1'] = golpe([
        (0, dict(fim, gR=(35, 80))),
        (110, dict(pel=(-2, 7, -11), rpel=(-26, 0, 0), rche=(-48, -4, 5), rcab=(2, -7, 0), mR=(104, -4, 42), gR=(150, 62), cotR=(130, -30), mL=(-4, -8, 46), gL=(10, 40), cotL=(-90, -40), pL=(4, -12, 4, -12, 6), pR=(-5, 11, 0, 0, -36), ombR=(0, 3, 2))),
        (175, dict(pel=(1, -9, -14), rpel=(12, 7, 0), rche=(28, 14, -3), rcab=(2, -6, 0), mR=(6, -4, 54), gR=(0, 24), cotR=(95, -50), mL=(-100, -34, 44), gL=(-60, 20), cotL=(-150, 0), pL=(5, -24, 0, 0, 4), pR=(-5, 11, 0, 20, -32), ombR=(0, -5, 0))),
        (240, dict(pel=(1, -10, -14), rche=(32, 14, -3), mR=(4, -6, 54), gR=(0, 18), pL=(5, -24, 0, 0, 4), pR=(-5, 11, 0, 20, -32))),
        (310, dict(rche=(8, 8, 0), mR=(28, -40, 48), gR=(20, 52), pL=(4, -16, 4, 4, 6))),
        (400, dict(fim, gR=(35, 80)))], base, [(150, 4), (70, 3), (180, 4)])
    C['staff2'] = golpe([
        (0, dict(fim, gR=(35, 80))),
        (150, dict(pel=(0, 4, -7), rpel=(-6, -2, 0), rche=(-10, -8, 2), rcab=(0, -18, 0), mR=(14, 40, 48), gR=(10, 82), cotR=(120, -20), mL=(-16, 34, 48), gL=(0, 80), cotL=(-120, -20), pL=(5, -8, 0, 0, 10), pR=(-5, 10, 0, 0, -30), ombR=(0, 0, 4), ombL=(0, 0, 4))),
        (330, dict(pel=(0, 5, -2), rche=(-10, -12, 2), rcab=(0, -24, 0), mR=(10, 62, 52), gR=(30, 86), mL=(-20, 50, 52), gL=(-10, 80), pL=(5, -8, 0, 0, 10), pR=(-5, 10, 0, 14, -30))),
        (400, dict(pel=(0, 5, -2), rche=(-12, -13, 2), mR=(10, 66, 52), gR=(30, 86), mL=(-20, 54, 52))),
        (450, dict(pel=(0, -5, -20), rpel=(4, 14, 0), rche=(6, 26, 0), rcab=(0, 4, 0), mR=(8, -22, 50), gR=(20, 84), cotR=(130, 0), mL=(-60, -20, 50), gL=(-60, 30), cotL=(-140, 10), pL=(6, -20, 0, 0, 8), pR=(-6, 13, 0, 24, -28), ombR=(0, 0, -2), ombL=(0, 0, 0))),
        (560, dict(pel=(0, -5, -19), rche=(6, 24, 0), mR=(8, -21, 50), mL=(-70, -14, 52), pL=(6, -20, 0, 0, 8), pR=(-6, 13, 0, 24, -28))),
        (740, dict(fim, gR=(35, 80)))], base, [(400, 7), (120, 3), (220, 4)])
    # ---- adagas: a direita fura, a esquerda corta; o corpo quase não para
    C['dagger1'] = golpe([
        (0, dict(fim)),
        (50, dict(pel=(-1, 5, -12), rpel=(-24, 3, 0), rche=(-48, 6, 4), rcab=(2, -8, 0), mR=(130, -34, 32), gR=(14, 2), cotR=(165, 0), mL=(-8, -14, 46), gL=(24, 30), cotL=(-110, -40), pL=(3, -12, 4, -10, 6), pR=(-5, 11, 0, 0, -36))),
        (85, dict(pel=(1, -11, -18), rpel=(16, 9, 0), rche=(40, 18, -3), rcab=(2, -8, 0), mR=(2, -4, 55), gR=(0, -2), cotR=(95, -55), mL=(-120, -26, 38), gL=(-60, 30), cotL=(-150, 0), pL=(4, -26, 0, 0, 2), pR=(-5, 13, 0, 26, -32), ombR=(0, -6, 0))),
        (120, dict(pel=(1, -12, -18), rche=(44, 18, -3), mR=(0, -5, 55), gR=(0, -3), pL=(4, -26, 0, 0, 2), pR=(-5, 13, 0, 28, -32))),
        (240, dict(fim))], base, [(60, 2), (60, 3), (120, 3)], baixa=1.0)
    C['dagger2'] = golpe([
        (0, dict(fim, pel=(1, -8, -15), rche=(34, 14, -2))),
        (50, dict(pel=(2, -4, -15), rpel=(22, 6, 0), rche=(56, 10, -5), rcab=(2, -8, 0), mL=(-104, 8, 42), gL=(-150, 24), cotL=(-120, -20), mR=(30, -50, 40), gR=(60, 0), pL=(5, -20, 0, 0, 4), pR=(-4, 6, 4, 8, -26))),
        (85, dict(pel=(0, -11, -17), rpel=(-6, 9, 0), rche=(-14, 16, 2), rcab=(0, -6, 0), mL=(-6, -8, 54), gL=(6, 2), cotL=(-90, -50), mR=(80, -44, 40), gR=(110, -10), pR=(-4, -18, 0, 0, -10), pL=(5, -14, 0, 16, 8))),
        (120, dict(pel=(-2, -12, -17), rpel=(-20, 9, 0), rche=(-46, 14, 5), mL=(52, -16, 46), gL=(92, -6), cotL=(-60, -50), mR=(94, -44, 40), gR=(130, -10), pR=(-4, -18, 0, 0, -10), pL=(5, -14, 0, 20, 8))),
        (240, dict(fim))], base, [(60, 2), (60, 3), (120, 3)], baixa=.6)
    # ---- martelo: as duas mãos, o corpo inteiro atrás do golpe
    C['hammer1'] = golpe([
        (0, dict(fim, gR=(150, 50))),
        (130, dict(pel=(0, 6, -8), rpel=(-14, -4, 0), rche=(-26, -10, 3), rcab=(0, -14, 0), mR=(40, 44, 44), gR=(172, 60), cotR=(110, -30), mL=(16, 30, 44), gL=(0, 80), cotL=(-110, -30), pL=(5, -10, 6, -14, 8), pR=(-5, 12, 0, 0, -34), ombR=(0, 0, 4), ombL=(0, 0, 4))),
        (240, dict(pel=(0, 9, -3), rche=(-20, -18, 2), rcab=(0, -18, 0), mR=(16, 70, 48), gR=(176, 30), mL=(10, 60, 48), pL=(5, -12, 9, -18, 8), pR=(-5, 12, 0, 8, -34))),
        (300, dict(pel=(0, -9, -14), rpel=(4, 14, 0), rche=(4, 26, 0), rcab=(0, -4, 0), mR=(6, 10, 54), gR=(4, 24), cotR=(100, -30), mL=(24, 4, 50), pL=(6, -28, 0, 0, 6), pR=(-6, 12, 0, 22, -28), ombR=(0, -4, 0), ombL=(0, -4, 0))),
        (345, dict(pel=(0, -14, -26), rpel=(6, 24, 0), rche=(8, 42, 0), rcab=(0, 0, 0), mR=(4, -30, 50), gR=(0, -30), mL=(24, -34, 46), pL=(6, -28, 0, 0, 6), pR=(-6, 13, 0, 32, -28))),
        (440, dict(pel=(0, -14, -25), rche=(8, 40, 0), mR=(4, -30, 50), gR=(0, -30), mL=(24, -34, 46), pL=(6, -28, 0, 0, 6), pR=(-6, 13, 0, 32, -28))),
        (520, dict(pel=(0, -6, -14), rche=(0, 20, 0), mR=(30, -40, 48), gR=(60, 10), pL=(4, -16, 4, 4, 6))),
        (600, dict(fim, gR=(150, 50)))], base, [(270, 6), (90, 3), (240, 5)])
    C['hammer2'] = golpe([
        (0, dict(fim, gR=(150, 40))),
        (200, dict(pel=(-4, 6, -14), rpel=(-40, 2, 0), rche=(-78, 2, 7), rcab=(6, -8, 0), mR=(112, -8, 46), gR=(176, 6), cotR=(140, -20), mL=(64, -18, 44), gL=(90, 0), cotL=(-60, -50), pL=(4, -14, 5, -14, 6), pR=(-6, 13, 0, 0, -44))),
        (270, dict(pel=(0, -9, -17), rpel=(2, 9, 0), rche=(6, 16, 0), rcab=(0, -4, 0), mR=(18, -14, 54), gR=(24, 0), cotR=(110, -40), mL=(18, -20, 50), pL=(6, -26, 0, 0, 4), pR=(-6, 13, 0, 16, -36))),
        (330, dict(pel=(4, -14, -18), rpel=(28, 10, 0), rche=(66, 18, -6), rcab=(8, -4, 0), mR=(-48, -18, 50), gR=(-94, -2), cotR=(60, -60), mL=(-50, -24, 46), gL=(-90, 0), cotL=(-140, 0), pL=(6, -26, 0, 0, 4), pR=(-6, 13, 0, 30, -28))),
        (400, dict(pel=(4, -14, -17), rche=(74, 16, -6), gR=(-124, 4), pL=(6, -26, 0, 0, 4), pR=(-6, 13, 0, 30, -28))),
        (600, dict(fim, gR=(150, 40)))], base, [(230, 5), (110, 4), (260, 5)], baixa=.5)
    # ---- lança: a mão de trás empurra, a da frente guia
    ponta = dict(gR=(2, 0), cotR=(160, -10), gL=(0, 40), cotL=(-120, -50))
    C['spear1'] = golpe([
        (0, dict(fim, gR=(30, 40))),
        (90, dict(ponta, pel=(-2, 10, -14), rpel=(-34, 2, 0), rche=(-62, 2, 4), rcab=(2, -7, 0), mR=(140, -34, 34), mL=(20, -20, 50), pL=(3, -14, 5, -12, 4), pR=(-5, 14, 0, 0, -48))),
        (150, dict(ponta, pel=(1, -12, -20), rpel=(14, 9, 0), rche=(30, 20, -3), rcab=(2, -8, 0), mR=(6, -14, 53), gR=(0, -2), mL=(-6, -26, 46), pL=(4, -32, 0, 0, 2), pR=(-5, 20, 0, 34, -34), ombR=(0, -6, 0))),
        (205, dict(ponta, pel=(1, -14, -21), rche=(38, 21, -3), mR=(2, -13, 54), gR=(0, -2), mL=(-20, -30, 44), pL=(4, -32, 0, 0, 2), pR=(-5, 20, 0, 38, -34))),
        (290, dict(pel=(0, -5, -13), rche=(0, 12, 0), mR=(40, -40, 46), gR=(12, 10), pL=(4, -18, 4, 4, 4))),
        (370, dict(fim, gR=(30, 40)))], base, [(110, 4), (90, 3), (170, 4)], baixa=.8)
    C['spear2'] = golpe([
        (0, dict(fim, gR=(60, 30))),
        (130, dict(pel=(-4, 6, -14), rpel=(-38, 2, 0), rche=(-74, 4, 6), rcab=(6, -8, 0), mR=(104, -12, 46), gR=(158, 4), cotR=(140, -20), mL=(56, -22, 46), gL=(90, 0), cotL=(-60, -50), pL=(4, -14, 5, -14, 6), pR=(-6, 13, 0, 0, -44))),
        (200, dict(pel=(0, -9, -18), rpel=(2, 9, 0), rche=(4, 17, 0), rcab=(0, -4, 0), mR=(20, -16, 54), gR=(18, 0), cotR=(110, -40), mL=(10, -22, 50), pL=(6, -26, 0, 0, 4), pR=(-6, 13, 0, 16, -36))),
        (270, dict(pel=(4, -13, -18), rpel=(28, 9, 0), rche=(64, 17, -5), rcab=(8, -4, 0), mR=(-46, -20, 50), gR=(-96, 2), cotR=(60, -60), mL=(-60, -26, 46), gL=(-90, 0), cotL=(-140, 0), pL=(6, -26, 0, 0, 4), pR=(-6, 13, 0, 30, -28))),
        (330, dict(rche=(70, 15, -5), gR=(-118, 6), pL=(6, -26, 0, 0, 4), pR=(-6, 13, 0, 30, -28))),
        (480, dict(fim, gR=(60, 30)))], base, [(150, 4), (120, 4), (210, 4)], baixa=.5)
    # ---- besta: ao ombro, coice, e a mão esquerda arma a corda de novo
    ombro = dict(rpel=(18, 3, 0), rcab=(0, -6, 0), mR=(8, -4, 38), gR=(0, 2), cotR=(120, -40), mL=(18, -12, 48), gL=(10, 60), cotL=(-110, -50), pL=(6, -16, 0, 0, 14), pR=(-4, 11, 0, 0, -34), pel=(0, 0, -11))
    C['aim'] = golpe([
        (0, dict(fim, gR=(12, -14))),
        (80, dict(ombro, rche=(24, 6, 0))), (130, dict(ombro, rche=(24, 7, 0))),
        (150, dict(ombro, rche=(16, -4, 2), mR=(10, 2, 29), gR=(0, 16), pel=(0, 5, -11))),
        (200, dict(ombro, rche=(20, 2, 1), mR=(9, -2, 33), gR=(0, 8), pel=(0, 4, -12))),
        (270, dict(ombro, rche=(8, 16, 0), rcab=(0, 8, 0), mR=(18, -34, 40), gR=(4, -14), mL=(28, -34, 44), pel=(0, 1, -12))),
        (340, dict(ombro, rche=(10, 14, 0), rcab=(0, 8, 0), mR=(18, -34, 40), gR=(4, -14), mL=(40, -40, 28), pel=(0, 1, -12))),
        (420, dict(fim, gR=(12, -14)))], base, [(130, 4), (50, 2), (240, 6)])
    # ---- livro: a direita sustenta, a esquerda comanda
    le = dict(mR=(26, -34, 40), gR=(6, 14), cotR=(140, -30))
    C['book1'] = golpe([
        (0, dict(fim, gR=(14, 6))),
        (120, dict(le, pel=(-1, 5, -9), rpel=(8, 0, 0), rche=(26, -2, 3), rcab=(8, 4, 0), mL=(-96, 24, 36), gL=(-60, 80), cotL=(-130, -20), pL=(3, -10, 3, -10, 8), pR=(-4, 10, 0, 0, -34))),
        (185, dict(le, pel=(0, -8, -12), rpel=(-12, 6, 0), rche=(-26, 10, -2), rcab=(0, -6, 0), mL=(4, 4, 56), gL=(0, 88), cotL=(-90, -60), pL=(4, -20, 0, 0, 6), pR=(-5, 10, 0, 16, -34), ombL=(0, -6, 0))),
        (260, dict(le, pel=(0, -8, -12), rche=(-28, 10, -2), mL=(10, 0, 55), gL=(10, 80), pL=(4, -20, 0, 0, 6), pR=(-5, 10, 0, 16, -34))),
        (400, dict(fim, gR=(14, 6)))], base, [(160, 5), (60, 2), (180, 4)])
    C['book2'] = golpe([
        (0, dict(fim, gR=(14, 6))),
        (150, dict(le, pel=(0, 3, -10), rche=(0, 8, 0), rcab=(4, 10, 0), mR=(12, -20, 38), mL=(20, -16, 40), gL=(40, 40), cotL=(-90, -50), pL=(5, -8, 0, 0, 10), pR=(-5, 9, 0, 0, -30))),
        (300, dict(pel=(0, 4, -3), rche=(0, -10, 0), rcab=(0, -22, 0), mR=(20, 40, 46), gR=(10, 30), cotR=(120, -30), mL=(-24, 44, 50), gL=(0, 85), cotL=(-120, -30), pL=(5, -8, 0, 0, 10), pR=(-5, 9, 0, 10, -30), ombR=(0, 0, 3), ombL=(0, 0, 4))),
        (380, dict(pel=(0, -4, -9), rpel=(0, 5, 0), rche=(0, 8, 0), rcab=(0, -8, 0), mR=(30, 8, 46), gR=(8, 30), mL=(-52, 10, 56), gL=(-60, 80), cotL=(-130, -20), pL=(6, -16, 0, 0, 10), pR=(-6, 11, 0, 12, -30))),
        (460, dict(pel=(0, -4, -9), rche=(0, 8, 0), mR=(30, 6, 46), gR=(8, 30), mL=(-58, 6, 56), pL=(6, -16, 0, 0, 10), pR=(-6, 11, 0, 12, -30))),
        (620, dict(fim, gR=(14, 6)))], base, [(310, 6), (100, 3), (210, 4)])
    tuck = dict(pel=(0, -4, -46), rpel=(0, 40, 0), rche=(0, 78, 0), rcab=(0, 104, 0), mL=(-8, -30, 34), mR=(10, -34, 34), gR=(96, 0), gL=(40, 0), cotL=(-100, -30), cotR=(100, -30), pL=(1, -12, 0, 10, 4), pR=(-1, -9, 0, 14, -4), refL=0, refR=0)
    C['dodge'] = solto([
        (0, dict(fim, rolo=(0, 0), pel=(0, -4, -14), rche=(-8, 22, 0))),
        (70, dict(pel=(0, -16, -34), rpel=(0, 34, 0), rche=(0, 62, 0), rcab=(0, 50, 0), mL=(-8, -26, 50), mR=(14, -30, 48), gR=(90, -8), pL=(1, 4, 0, 40, 4), pR=(-1, 14, 0, 55, -4), rolo=(12, 1))),
        (125, dict(tuck, rolo=(95, 1))), (260, dict(tuck, rolo=(300, 1))),
        (310, dict(pel=(0, -6, -36), rpel=(-6, 22, 0), rche=(-10, 40, 0), rcab=(0, 10, 0), mL=(-40, -50, 46), mR=(50, -50, 46), gR=(80, -10), pL=(2, -14, 0, 0, 6), pR=(-3, 6, 0, 30, -16), rolo=(360, 1))),
        (420, dict(fim, pel=(0, -2, -12), rche=(-18, 10, 0), rolo=(360, 0)))], base, 420, 11, vel=330, capa=.4)
    def bloq(t, d):
        w = 2 * np.pi * t / 900; s, a = np.sin(w), np.sin(w - .9); q = dict(G)
        q.update(pel=(0, 2, -13 + .7 * s), rpel=(-10, 5, 0), rche=(-14 + .8 * a, 12 - 1.0 * s, 0), rcab=(0, -5 + .8 * a, 0), mR=(26, 2 + 1.2 * a, 36), gR=(-66, 30 + 1.2 * a), cotR=(80, -55),
                 mL=(10, 14 + 1.2 * a, 40), gL=(-60, 80), cotL=(-70, -60), pL=(4, -15, 0, 0, 6), pR=(-6, 13, 0, 0, -36), resp=.6 * s); return q
    C['block'] = laco(bloq, 900, 8, pre=2)
    C['hit'] = solto([
        (0, dict(fim)),
        (55, dict(pel=(-3, 9, -9), rpel=(-24, -8, -3), rche=(-44, -22, 9), rcab=(-26, -34, 10), mR=(76, -26, 50), gR=(80, 14), mL=(-72, -14, 50), gL=(-60, 40), cotL=(-140, 10), pL=(3, -8, 6, -18, 8), pR=(-6, 15, 0, 0, -30))),
        (130, dict(pel=(-3, 11, -14), rche=(-40, 6, 8), rcab=(-18, 14, 8), mR=(66, -44, 48), gR=(70, -10), mL=(-50, -36, 46), pL=(3, -6, 0, 0, 8), pR=(-6, 17, 0, 0, -30))),
        (300, dict(fim))], base, 300, 7)
    C['death'] = solto([
        (0, dict(fim)),
        (70, dict(pel=(-2, 7, -9), rpel=(-20, -6, 0), rche=(-34, -20, 6), rcab=(-10, -32, 8), mR=(80, -24, 50), gR=(90, 10), mL=(-70, -10, 50), pL=(3, -9, 0, 0, 8), pR=(-4, 12, 0, 0, -28))),
        (260, dict(pel=(0, -2, -22), rpel=(-6, 8, 0), rche=(-10, 26, 0), rcab=(8, 18, 6), mR=(40, -66, 48), gR=(60, -34), mL=(10, -30, 28), gL=(60, 0), cotL=(-80, -40), pL=(3, 4, 0, 50, 6), pR=(-4, 18, 0, 55, -10))),
        (420, dict(pel=(0, -6, -50), rpel=(0, 12, 0), rche=(-2, 34, 2), rcab=(12, 24, 6), mR=(40, -60, 46), gR=(66, -8), mL=(14, -32, 28), pL=(3, 22, -2, 78, 6), pR=(-4, 27, -2, 80, -8))),
        (560, dict(pel=(0, -12, -54), rpel=(4, 34, 0), rche=(6, 60, 0), rcab=(20, 45, 6), mR=(24, -26, 52), gR=(58, -2), mL=(-24, -30, 46), pL=(3, 30, -2, 84, 6), pR=(-4, 36, -2, 85, -10))),
        (690, dict(pel=(0, -12, -72), rpel=(6, 82, 0), rche=(10, 90, 0), rcab=(42, 92, 0), mR=(24, 3, 46), gR=(66, 3), cotR=(100, 20), mL=(-42, 4, 50), gL=(-20, 0), cotL=(-110, 20), pL=(4, 84, -1, 88, 14), pR=(-6, 88, -1, 88, -18))),
        (760, dict(pel=(0, -12, -70), rche=(10, 85, 0), rcab=(44, 86, 0), mR=(24, 5, 46), gR=(66, 2))),
        (850, dict(pel=(0, -12, -72), rpel=(6, 82, 0), rche=(10, 90, 0), rcab=(44, 94, 0), mR=(24, 2, 46), gR=(66, 2), cotR=(100, 20), mL=(-42, 2, 50), gL=(-20, 0), cotL=(-110, 20), pL=(4, 85, -1, 88, 14), pR=(-6, 89, -1, 88, -18)))],
        base, 860, 12)
    # as poses foram escritas para um corpo menor: ajusta quadril, pés e braços às proporções atuais
    def ajusta(f):
        def g(t, d):
            q = dict(f(t, d)); q['pel'] = np.array(q['pel'], float) * 1.13
            for L in 'LR': q['p' + L] = np.array(q['p' + L], float) * (1.1, 1.12, 1, 1, 1); q['m' + L] = np.array(q['m' + L], float) * (1, 1, 1.07)
            return q
        return g
    for n, cl in C.items():
        if n not in ('walk', 'run'): cl.f = ajusta(cl.f)
    return C

# ------------------------------------------------------------------ goblin
def goblin():
    G = dict(GUARDA, pel=(0, 2, -5), rpel=(-8, 14, 0), rche=(-12, 26, 0), rcab=(-2, -20, 0), mR=(40, -56, 42), gR=(46, -26), mL=(-34, -48, 42), gL=(10, 10), cotR=(130, 0), cotL=(-130, 0),
             pL=(5, -8, 0, 0, 16), pR=(-5, 7, 0, 0, -26)); C = {}
    def idle(t, d):
        w = 2 * np.pi * t / 1300; s, a, b = np.sin(w), np.sin(w - .8), np.sin(w - 1.3); q = dict(G)
        q['pel'] = (1.6 * np.sin(w - .2), 2, -5.5 + 1.1 * s); q['resp'] = 1.2 * s; q['rche'] = (-12 + 3 * a, 26 - 2.6 * s, 1.6 * a); q['rcab'] = (-2 + 5 * b, -20 + 2.4 * a, -2.2 * b)
        q['mR'] = (40 + 2 * a, -56 + 3 * a, 42); q['gR'] = (46 + 3 * b, -26 + 5 * b); q['mL'] = (-34 - 4 * a, -48 + 4 * a, 41 - 1.5 * s); return q
    C['idle'] = laco(idle, 1300, 10, pre=2)
    def ex(q, w):
        q['gR'] = (60, -20 + 6 * np.cos(w - .7)); q['rcab'] = (5 * np.cos(w - .5), -19 + 3 * np.cos(2 * w - 1.2), 3 * np.sin(w)); q['mR'] = (20, -78 + 14 * np.cos(w - .2), 41); q['cotR'] = (130, 0); q['cotL'] = (-130, 0)
    C['walk'] = laco(passo(G, 760, 46, .60, 8, 1.8, 3.6, 12, 14, 24, (30, 22, 41, 41), False, -3, zb=-5, extra=ex), 760, 10, vel=60, passada=46)
    def ex2(q, w):
        q['gR'] = (120 + 8 * np.cos(w), 14 + 9 * np.cos(2 * w - .9)); q['rcab'] = (4 * np.cos(w - .5), -24 + 3 * np.cos(2 * w - 1.2), 3 * np.sin(w)); q['mR'] = (34, -72 + 18 * np.cos(w - .2), 38); q['cotR'] = (130, 10); q['cotL'] = (-130, 10)
    C['run'] = laco(passo(G, 520, 78, .38, 12, 3.8, 2.6, 16, 20, 36, (48, 38, 36, 40), True, -1, calc=52, ponta=-6, centro=2, zb=-7, extra=ex2), 520, 8, vel=150, passada=78)
    fim = dict(G)
    C['attack1'] = golpe([
        (0, dict(fim)),
        (150, dict(pel=(-2, 6, -9), rpel=(-20, 8, 0), rche=(-34, 14, 6), rcab=(4, -16, 0), mR=(86, 0, 44), gR=(130, 20), cotR=(110, 0), mL=(-10, -14, 42), gL=(0, 60), pL=(6, -10, 0, 0, 14), pR=(-6, 11, 0, 0, -36))),
        (340, dict(pel=(-2, 9, 1), rpel=(-24, -4, 0), rche=(-42, -12, 8), rcab=(6, -14, 0), mR=(70, 72, 46), gR=(176, 40), cotR=(80, 0), mL=(-2, 6, 46), gL=(0, 80), cotL=(-80, -40), pL=(6, -15, 10, -20, 10), pR=(-6, 11, 0, 0, -36), ombR=(0, 0, 5))),
        (440, dict(pel=(-2, 11, 1), rche=(-46, -17, 9), mR=(74, 74, 45), gR=(178, 22), rcab=(6, -18, 0), pL=(6, -16, 12, -24, 10))),
        (500, dict(pel=(-1, 7, -2), rche=(-36, -8, 6), mR=(50, 78, 48), gR=(174, 48), pL=(6, -18, 9, -20, 10), rpel=(-20, 0, 0))),
        (550, dict(pel=(1, -10, -14), rpel=(4, 26, 0), rche=(8, 44, 0), rcab=(0, -14, 0), mR=(8, 6, 51), gR=(6, 20), cotR=(90, -20), mL=(-70, -30, 42), gL=(-60, 20), pL=(6, -24, 0, 0, 8), pR=(-6, 11, 0, 18, -30), ombR=(0, -4, 0))),
        (585, dict(pel=(1, -13, -19), rpel=(8, 32, 0), rche=(14, 52, 0), rcab=(0, -4, 0), mR=(2, -25, 43), gR=(0, -6), mL=(-110, -10, 44), gL=(-90, 20), cotL=(-120, 30), pR=(-6, 11, 0, 26, -28))),
        (640, dict(pel=(1, -12, -17), rche=(14, 48, 0), rcab=(0, -14, 0), mR=(2, -22, 48), gR=(0, -5), mL=(-104, -20, 44))),
        (740, dict(pel=(1, -12, -18), rpel=(8, 30, 0), rche=(14, 50, 0), rcab=(0, -14, 0), mR=(2, -24, 48), gR=(0, -8), pL=(6, -24, 0, 0, 8), pR=(-6, 11, 0, 24, -28), mL=(-96, -30, 43))),
        (880, dict(pel=(0, -3, -9), rche=(0, 34, 0), mR=(24, -48, 44), gR=(24, -30), pL=(6, -14, 5, 6, 12), rcab=(0, -18, 0))),
        (1000, dict(fim))], G, [(500, 7), (100, 3), (400, 6)])
    C['hit'] = solto([
        (0, dict(fim)),
        (50, dict(pel=(-2, 9, -6), rpel=(-20, -6, -4), rche=(-34, -12, 12), rcab=(-30, -34, 14), mR=(80, -10, 46), gR=(90, 30), mL=(-80, 4, 46), gL=(-60, 60), pL=(5, -9, 7, -20, 16), pR=(-6, 13, 0, 0, -30))),
        (130, dict(pel=(-2, 11, -11), rche=(-28, 26, 8), rcab=(-16, 16, 8), mR=(64, -36, 44), gR=(70, 0), mL=(-54, -30, 44), pL=(5, -7, 0, 0, 16), pR=(-6, 14, 0, 0, -30))),
        (300, dict(fim))], G, 300, 6)
    C['death'] = solto([
        (0, dict(fim)),
        (70, dict(pel=(-2, 10, 0), rpel=(-16, -14, 0), rche=(-26, -24, 8), rcab=(-16, -40, 10), mR=(84, 20, 46), gR=(100, 50), mL=(-84, 26, 46), gL=(-60, 60), pL=(5, -10, 6, -24, 16), pR=(-5, 8, 0, 0, -26))),
        (220, dict(pel=(-1, 15, -10), rpel=(-10, -44, 0), rche=(-16, -52, 6), rcab=(-8, -44, 8), mR=(96, 20, 48), gR=(120, 34), cotR=(100, -20), mL=(-96, 30, 48), pL=(5, -14, 14, -36, 18), pR=(-6, 2, 4, -20, -28))),
        (340, dict(pel=(0, 14, -34), rpel=(-6, -82, 0), rche=(-8, -86, 0), rcab=(-4, -70, 6), mR=(102, 8, 44), gR=(130, 6), mL=(-108, 18, 50), gL=(-90, 40), pL=(6, -20, 16, -62, 22), pR=(-7, -13, 9, -50, -30))),
        (430, dict(pel=(0, 14, -31), rpel=(-6, -86, 0), rche=(-8, -84, 0), rcab=(4, -72, 8), pL=(6, -21, 8, -60, 26), pR=(-8, -14, 3, -56, -34), mR=(104, 5, 42), gR=(142, 2))),
        (520, dict(pel=(0, 14, -34), rpel=(-6, -88, 0), rche=(-8, -88, 0), rcab=(14, -84, 14), mR=(104, -2, 41), gR=(146, -2), mL=(-110, 0, 50), gL=(-100, 10), pL=(6, -21, 3, -64, 30), pR=(-8, -14, 1, -62, -38))),
        (760, dict(pel=(0, 14, -34), rpel=(-6, -88, 0), rche=(-8, -88, 0), rcab=(20, -86, 18), mR=(104, -3, 41), gR=(146, -2), mL=(-110, -2, 50), gL=(-100, 10), pL=(7, -21, 1, -66, 34), pR=(-9, -14, 0, -64, -42)))],
        G, 700, 11)
    return C

def clipes(id):
    global CAM; CAM = camera(id)
    if rig(id) == 'bicho':
        import bichos
        return bichos.CLIPES[id]()
    if id == 'goblin': return goblin()
    C = heroi()
    if id not in GENTE: return C
    if id == 'cavaleiro':      # a pancada do cajado, com a lâmina descendo até o chão à frente
        f0 = C['staff2'].f; desce = anima([(0, dict(gR=(40, -20))), (330, dict(gR=(150, 60))), (400, dict(gR=(170, 50))), (450, dict(gR=(4, -14))), (560, dict(gR=(4, -18))), (740, dict(gR=(52, -30)))], {})
        C['staff2'].f = lambda t, d: dict(f0(t, d), gR=desce(t)['gR'])
    import mourning
    return mourning.jeito(id, {c: C[c] for c in GENTE[id]['clipes']})
