"""Junta modelo + esqueleto + pano + render + pintura e gera um quadro."""
import numpy as np
from escultura import ruido
from esqueleto import IDX, Rz
import armas, modelos, pixel
from render3d import Cena, camera, Q, VQ, ANC
from tipos import HEROIS, inteiro, rig

class Malhao:
    """várias peças numa malha só"""
    def __init__(s, pecas, panos, mats):
        s.pecas, s.panos = pecas, panos; V, T, c, d = [], [], [], []; n = 0; s.bi, s.bw = [], []
        def add(v, t, cor, br, mat, rr):
            nonlocal n
            i = mats.setdefault(mat, len(mats) + 1); V.append(v); T.append(t + n); c.append(cor); n += len(v)
            r = ruido(rr, 5.5, 5) * .65 + ruido(rr, 2.6, 9) * .35
            d.append(np.stack([np.full(len(v), i / 64), np.broadcast_to(br, len(v)), r], 1))
        for p in pecas:
            add(p.V, p.T, p.cor, p.brilho, p.mat, p.V); s.bi.append(np.tile([IDX[p.ossos[0]], IDX[p.ossos[1]]], (len(p.V), 1))); s.bw.append(p.w)
        s.nr = n
        for p in panos: add(p.Vrest, p.T, p.cor, p.brilho, p.mat, p.Vrest)
        s.V, s.T, s.cor, s.dados = map(np.concatenate, (V, T, c, d)); s.bi = np.concatenate(s.bi) if s.bi else None; s.bw = np.concatenate(s.bw)
    def posa(s, RR, PP, P0, X):
        V = s.V[:s.nr]; out = 0
        for k in (0, 1):
            b = s.bi[:, k]; out = out + s.bw[:, k:k + 1] * (np.einsum('nij,nj->ni', RR[b], V - P0[b]) + PP[b])
        return np.concatenate([out] + [p.malha(x) for p, x in zip(s.panos, X)])

PERNAS = ('coxaL', 'coxaR', 'canelaL', 'canelaR', 'peL', 'peR')
# Em pixels, cabeça, mãos e botas precisam de volume para ler: fator de cada osso em torno da própria junta.
VOLUME = dict(heroi=dict(cabeca=1.56, mecha=1.56, maoL=1.4, maoR=1.4, peL=1.22, peR=1.22), goblin=dict(cabeca=1.10, mecha=1.10, orelhaL=1.10, orelhaR=1.10, maoL=1.15, maoR=1.15), bicho={})

class Personagem:
    """camadas: pernas (só nos heróis, para correr numa direção e golpear em outra), corpo e arma"""
    def __init__(s, id, threads=1, arma='espada'):
        s.m = modelos.constroi(id); s.nome_arma = arma; s.sk = s.m['sk']; mats = {}; vol = VOLUME[rig(id)]; P0 = s.sk.P0
        for p in s.m['pecas']:
            f = np.stack([np.full(len(p.V), vol.get(b, 1.0)) for b in p.ossos[:2]], 1); f = (f * p.w).sum(1, keepdims=True); p.V = P0[IDX[p.ossos[0]]] + (p.V - P0[IDX[p.ossos[0]]]) * f
        if arma not in ('espada', None): s.m['arma'] = armas.ARMAS[arma](s.sk, s.m.get('cores'))
        for p in (s.m['arma'] or []) if arma == 'espada' else []: c = P0[IDX['maoR']] + (0, 0, -s.sk.mao); p.V = c + (p.V - c) * (2.0, 1.12, 1.75)
        if arma == 'espada' and id in HEROIS:     # o escudo vai na camada da espada: some quando o herói troca de arma
            c = P0[IDX['maoL']]; es = armas.escudo(s.sk, '#3f6d86', '#c9d3dc')
            for p in es: p.V = c + (p.V - c) * 1.3
            s.m['arma'] = s.m['arma'] + es
        perna = [p for p in s.m['pecas'] if p.ossos[0] in PERNAS] if rig(id) == 'heroi' else []; resto = [p for p in s.m['pecas'] if not any(p is q for q in perna)]
        s.partes = dict(corpo=Malhao(resto, s.m['panos'], mats))
        if perna: s.partes['pernas'] = Malhao(perna, [], mats)
        if s.m['arma']: s.partes['arma'] = Malhao(s.m['arma'], [], mats)
        s.humano = rig(id) == 'heroi'; s.junto = inteiro(id) and s.humano; s.cam = camera(id); s.bicho = rig(id) == 'bicho'; s.mats = mats; s.pele = [i for n, i in mats.items() if n.startswith(('pele', 'rosto', 'mao', 'cabeca', 'braco', 'perna')) and not n.startswith('pele_animal')]
        s.olhos = [i for n, i in mats.items() if 'olho' in n]; s.cena = Cena(s.cam, threads)
        for n, m in s.partes.items(): s.cena.malha(n, m.V, m.T, m.cor, m.dados)
    def quadro(s, RR, PP, X, giro, um_so=False, tensa=0.0, flecha=0.0):
        """devolve {corpo, pernas, arma: RGBA} e a posição do quadril no quadro. um_so: as pernas vão desenhadas no corpo (rolamento, morte)"""
        G = Rz(np.radians(giro)); P0 = s.sk.P0; t = {}
        for n, m in s.partes.items():
            V = m.posa(RR, PP, P0, X if n == 'corpo' else [])
            if n == 'arma' and s.nome_arma == 'arco': V = armas.puxa(m, V, RR, PP, P0, s.sk, tensa, flecha)
            s.cena.atualiza(n, V @ G.T); t[n] = pixel.pinta(s.cena.tira(n), s.pele, {i: 3.0 for i in s.olhos}, s.humano)
        if (um_so or s.junto) and 'pernas' in t:
            c, q = t['corpo'], t['pernas']; f = q['z'] < c['z']
            for k in ('cor', 'a', 'z', 'mat'): c[k] = np.where(f[..., None] if k == 'cor' else f, q[k], c[k])
            t['pernas'] = dict(cor=c['cor'] * 0, a=c['a'] & False, z=c['z'] * 0 + 1e4, mat=c['mat'] * 0)
        if s.junto and 'arma' in t:
            c, q = t['corpo'], t.pop('arma'); f = q['z'] < c['z']
            for k in ('cor', 'a', 'z', 'mat'): c[k] = np.where(f[..., None] if k == 'cor' else f, q[k], c[k])
        if s.junto: t.pop('pernas', None)
        out, z = {}, 1e4
        for n in ('corpo', 'pernas', 'arma'):
            if n not in t: continue
            im, zi = pixel.traca(t[n], olhos=s.olhos)
            if n == 'arma': im[zi > z + 1] = 0      # o que o corpo cobre já sai recortado
            out[n] = im; z = np.minimum(z, zi)
        h = G @ PP[IDX['pelvis']]; k = s.cam.escala * Q / VQ
        return out, (h[0] * k + ANC[0] * Q, ANC[1] * Q - (h[1] * s.cam.seno + h[2] * s.cam.alto * s.cam.cosseno) * k)

