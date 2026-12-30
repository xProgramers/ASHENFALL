"""Esqueleto, cinemática inversa e curvas de pose. Frente = -Y, cima = +Z, esquerda do personagem = +X."""
import numpy as np
D2R = np.pi / 180
def Rx(a): c, s = np.cos(a), np.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def Ry(a): c, s = np.cos(a), np.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def Rz(a): c, s = np.cos(a), np.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
def nz(a): return a / max(np.linalg.norm(a), 1e-9)
def dirAE(az, el):
    """azimute (0 = frente, + = direita do personagem) e elevação, em graus"""
    az, el = az * D2R, el * D2R
    return np.array([-np.sin(az) * np.cos(el), -np.cos(az) * np.cos(el), np.sin(el)])

OSSOS = ['pelvis', 'peito', 'cabeca', 'mecha', 'bracoL', 'antebL', 'maoL', 'bracoR', 'antebR', 'maoR',
         'coxaL', 'canelaL', 'peL', 'coxaR', 'canelaR', 'peR', 'orelhaL', 'orelhaR']
IDX = {n: i for i, n in enumerate(OSSOS)}

class Esqueleto:
    def __init__(s, **k):
        s.__dict__.update(dict(hipx=8.5, hipz=78, coxa=36, canela=33, torn=9, cinz=88, ombx=21, ombz=121, omby=1,
                               bra=25, ante=23, mao=7, pescz=130, pescy=0, passo_larg=8.5, bola=13), **k)
        s.rest = {'pelvis': (0, 0, s.cinz), 'peito': (0, 0, s.cinz + 10), 'cabeca': (0, s.pescy, s.pescz), 'mecha': (0, s.pescy, s.pescz),
                  'orelhaL': (0, s.pescy, s.pescz), 'orelhaR': (0, s.pescy, s.pescz)}
        for L, g in (('L', 1), ('R', -1)):
            s.rest['braco' + L] = (g * s.ombx, s.omby, s.ombz)
            s.rest['anteb' + L] = (g * s.ombx, s.omby, s.ombz - s.bra)
            s.rest['mao' + L] = (g * s.ombx, s.omby, s.ombz - s.bra - s.ante)
            s.rest['coxa' + L] = (g * s.hipx, 0, s.hipz)
            s.rest['canela' + L] = (g * s.hipx, 0, s.hipz - s.coxa)
            s.rest['pe' + L] = (g * s.hipx, 0, s.torn)
        s.rest = {k: np.array(v, float) for k, v in s.rest.items()}
        s.P0 = np.array([s.rest[b] for b in OSSOS])

    def ik(s, a, alvo, l1, l2, polo):
        d = alvo - a; L = np.linalg.norm(d); Lm = min(max(L, abs(l1 - l2) + 1), (l1 + l2) * .998)
        u = d / max(L, 1e-6); fim = a + u * Lm
        c = (l1 * l1 + Lm * Lm - l2 * l2) / (2 * l1 * Lm); c = np.clip(c, -1, 1)
        p = polo - u * (polo @ u); p = nz(p)
        m = a + u * l1 * c + p * l1 * np.sqrt(1 - c * c)
        return m, fim, L - Lm

    def pose(s, q):
        """q: dicionário de pose -> {osso: (R, P)}"""
        R, P = {}, {}
        g = lambda k: np.asarray(q[k], float)
        pel = g('pel'); rp = g('rpel') * D2R; rc = g('rche') * D2R; rh = g('rcab') * D2R
        R['pelvis'] = Rz(rp[0]) @ Rx(rp[1]) @ Ry(rp[2]); P['pelvis'] = s.rest['pelvis'] + pel
        R['peito'] = Rz(rc[0]) @ Rx(rc[1]) @ Ry(rc[2])
        P['peito'] = P['pelvis'] + R['pelvis'] @ (s.rest['peito'] - s.rest['pelvis'])
        esc = float(q.get('resp', 0.0))
        P['cabeca'] = P['peito'] + R['peito'] @ (s.rest['cabeca'] - s.rest['peito'] + np.array([0, 0, esc]))
        R['cabeca'] = Rz(rh[0]) @ Rx(rh[1]) @ Ry(rh[2])
        for b in ('mecha', 'orelhaL', 'orelhaR'): R[b], P[b] = R['cabeca'], P['cabeca']
        if q.get('baixa', 1): P = s._baixa(q, R, P, rp)
        for L, sg in (('L', 1), ('R', -1)):
            o = P['peito'] + R['peito'] @ (s.rest['braco' + L] - s.rest['peito'] + np.array([0, 0, esc * .7]) + g('omb' + L))
            az, el, r = g('m' + L); dirm = dirAE(az, el)
            # membros podem ser dados no referencial do peito (padrão) ou do mundo
            base = R['peito'] if q.get('ref' + L, 0) else np.eye(3)
            alvo = o + base @ (dirm * r + np.array([sg * q.get('ab' + L, 0.0), 0, 0]))
            pa = g('cot' + L); polo = base @ dirAE(pa[0], pa[1])
            m, f, _ = s.ik(o, alvo, s.bra, s.ante + s.mao, polo)
            u, w = nz(m - o), nz(f - m); h = np.cross(u, w)
            h = nz(h) if np.linalg.norm(h) > .02 else nz(np.cross(u, -polo))
            x = -h
            R['braco' + L] = np.stack([x, np.cross(-u, x), -u], 1); P['braco' + L] = o
            R['anteb' + L] = np.stack([x, np.cross(-w, x), -w], 1); P['anteb' + L] = m
            ga = g('g' + L); b = base @ dirAE(ga[0], ga[1])
            hd = w * .9 + np.array([0, -.12, -.25]); hd = nz(hd - b * (hd @ b))
            fio = float(q.get('fio' + L, 0))    # 1/-1: fio da lâmina no plano horizontal, para cortes laterais
            if fio: tg = np.array([np.cos(ga[0] * D2R), -np.sin(ga[0] * D2R), 0]) * np.sign(fio); hd = nz(hd * (1 - abs(fio)) + tg * abs(fio) + b * 1e-4); hd = nz(hd - b * (hd @ b))
            R['mao' + L] = np.stack([np.cross(-b, -hd), -b, -hd], 1)
            P['mao' + L] = m + w * s.ante
            # perna
            hp = P['pelvis'] + R['pelvis'] @ (s.rest['coxa' + L] - s.rest['pelvis'])
            fyaw = float(np.asarray(q['p' + L])[4]); tor, Rf = s._tornozelo(q, L, sg)
            kp = Rz((rp[0] * .5 + fyaw * D2R * .5)) @ np.array([sg * (.12 + q.get('joelho', 0)), -1, .1])
            m, f, _ = s.ik(hp, tor, s.coxa, s.canela, kp)
            u, w = nz(m - hp), nz(f - m); h = np.cross(u, w); x = nz(h) if np.linalg.norm(h) > .02 else nz(np.cross(u, -kp))
            R['coxa' + L] = np.stack([x, np.cross(-u, x), -u], 1); P['coxa' + L] = hp
            R['canela' + L] = np.stack([x, np.cross(-w, x), -w], 1); P['canela' + L] = m
            R['pe' + L] = Rf; P['pe' + L] = f
        if 'rolo' in q: s._rola(q, R, P)
        return R, P
    def _tornozelo(s, q, L, sg):
        fx, fy, fz, fp, fyaw = np.asarray(q['p' + L], float); Rf = Rz(fyaw * D2R) @ Rx(fp * D2R)
        # fp>0 = calcanhar no ar, gira na bola do pé; fp<0 = ponta no ar, gira no calcanhar
        piv = np.array([0, -s.bola if fp > 0 else 5.0, -s.torn])
        return np.array([sg * s.hipx + fx, fy, s.torn + fz]) + Rz(fyaw * D2R) @ piv - Rf @ piv, Rf
    def _baixa(s, q, R, P, rp):
        """desce o quadril quando a passada é maior que a perna, em vez de arrancar o pé do chão"""
        lim = (s.coxa + s.canela) * .985; cai = 0.0
        for L, sg in (('L', 1), ('R', -1)):
            hp = P['pelvis'] + R['pelvis'] @ (s.rest['coxa' + L] - s.rest['pelvis']); t, _ = s._tornozelo(q, L, sg)
            h = min(np.hypot(*(hp - t)[:2]), lim * .95); cai = max(cai, (hp[2] - t[2]) - np.sqrt(lim ** 2 - h * h))
        if cai > 0: P = {k: v - np.array([0, 0, cai]) for k, v in P.items()}
        return P
    def _rola(s, q, R, P):
        """cambalhota: gira o corpo inteiro em torno do centro e encosta no chão"""
        a, peso = np.asarray(q['rolo'], float); c = (P['pelvis'] + P['peito'] + P['cabeca']) / 3; M = Rx(a * D2R)
        for b in P: P[b] = c + M @ (P[b] - c); R[b] = M @ R[b]
        raio = dict(pelvis=13, peito=15, cabeca=0, canelaL=8, canelaR=8, antebL=7, antebR=7)
        base = min([P[b][2] - r for b, r in raio.items()] + [(P['cabeca'] + R['cabeca'] @ np.array([0, 2, 16]))[2] - 16] + [(P['pe' + L] + R['pe' + L] @ np.array([0, y, -s.torn]))[2] for L in 'LR' for y in (5, -16)])
        for b in P: P[b] = P[b] - np.array([0, 0, base * peso])
    def arr(s, RP):
        return np.array([RP[0][b] for b in OSSOS]), np.array([RP[1][b] for b in OSSOS])

# ---------- curvas ----------
def pchip(ts, ys, t, ciclo=None):
    from scipy.interpolate import PchipInterpolator, CubicSpline
    ts, ys = np.asarray(ts, float), np.asarray(ys, float)
    if ciclo: return CubicSpline(np.r_[ts, ciclo], np.concatenate([ys, ys[:1]]), bc_type='periodic')(np.mod(t, ciclo))
    if len(ts) == 1: return ys[0]
    return PchipInterpolator(ts, ys, axis=0)(np.clip(t, ts[0], ts[-1]))
def anima(chaves, base):
    """chaves: [(t_ms, {canal: valor})]; canal ausente numa chave não é fixado nela. Devolve f(t)->pose"""
    canais = {}
    for t, d in chaves:
        for k, y in d.items(): canais.setdefault(k, []).append((t, np.asarray(y, float)))
    def f(t):
        q = dict(base)
        for k, l in canais.items():
            q[k] = pchip([a for a, _ in l], [b for _, b in l], t)
        return q
    return f
