"""Ferramentas de desenho: ruído, carimbos, contorno e tela indexada por rampa."""
import math

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

from paleta import RAMPAS

ARR = {k: np.array(v, np.uint8) for k, v in RAMPAS.items()}
LUZ = np.array([-0.52, -0.62, 0.59])  # x direita, y baixo, z para a câmera


def rng(semente):
    return np.random.default_rng(semente)


def ruido(h, w, escala, r, oitavas=1):
    """Ruído suave em 0..1, sem malha visível: uma grade miúda ampliada por curva cúbica."""
    total = np.zeros((h, w), np.float32)
    amp = 1.0
    for _ in range(oitavas):
        k = 3 / escala
        ph, pw = int(h * k) + 8, int(w * k) + 8
        g = ndi.gaussian_filter(r.standard_normal((ph, pw)), 1.5, mode="wrap").astype(np.float32)
        am = np.asarray(Image.fromarray(g).resize((w, h), Image.BICUBIC, box=(2.5, 2.5, 2.5 + w * k, 2.5 + h * k)))
        total += (am - am.mean()) / (am.std() + 1e-9) * amp
        amp *= 0.5
        escala = max(2.0, escala / 2)
    total /= total.std() + 1e-9
    return np.clip(0.5 + total * 0.2, 0, 1)


class Postos:
    """Pontos já ocupados, em grade: procurar vizinhos não olha o mapa inteiro. `lado`: maior distância que interessa."""

    def __init__(self, lado):
        self.lado, self.cel = lado, {}

    def por(self, x, y, q=0):
        self.cel.setdefault((x // self.lado, y // self.lado), []).append((x, y, q))

    def perto(self, x, y):
        i, j = x // self.lado, y // self.lado
        for a in (i - 1, i, i + 1):
            for b in (j - 1, j, j + 1):
                yield from self.cel.get((a, b), ())


class Tela:
    """Tela RGBA em que só se pinta com cores da paleta."""

    def __init__(self, w, h):
        self.w, self.h = w, h
        self.rgb = np.zeros((h, w, 3), np.uint8)
        self.a = np.zeros((h, w), bool)

    def ponto(self, x, y, rampa, tom):
        x, y = int(x), int(y)
        if 0 <= x < self.w and 0 <= y < self.h:
            c = ARR[rampa]
            self.rgb[y, x] = c[max(0, min(len(c) - 1, int(tom)))]
            self.a[y, x] = True

    def ret(self, x, y, w, h, rampa, tom):
        x0, y0 = max(0, int(x)), max(0, int(y))
        x1, y1 = min(self.w, int(x + w)), min(self.h, int(y + h))
        if x1 > x0 and y1 > y0:
            c = ARR[rampa]
            self.rgb[y0:y1, x0:x1] = c[max(0, min(len(c) - 1, int(tom)))]
            self.a[y0:y1, x0:x1] = True

    def linha(self, x0, y0, x1, y1, rampa, tom, esp=1):
        n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
        for i in range(n + 1):
            t = i / n
            x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            if esp <= 1:
                self.ponto(round(x), round(y), rampa, tom)
            else:
                self.ret(round(x - esp / 2), round(y - esp / 2), esp, esp, rampa, tom)

    def campo(self, x, y, mascara, rampa, tons):
        """Pinta um recorte: `tons` são índices (float) da rampa."""
        h, w = mascara.shape
        x, y = int(x), int(y)
        x0, y0, x1, y1 = max(0, x), max(0, y), min(self.w, x + w), min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        m = mascara[y0 - y:y1 - y, x0 - x:x1 - x]
        t = np.broadcast_to(tons, mascara.shape)[y0 - y:y1 - y, x0 - x:x1 - x]
        c = ARR[rampa]
        idx = np.clip(np.rint(t), 0, len(c) - 1).astype(int)
        self.rgb[y0:y1, x0:x1][m] = c[idx][m]
        self.a[y0:y1, x0:x1][m] = True

    def colar(self, outra, x, y):
        x, y = int(x), int(y)
        x0, y0, x1, y1 = max(0, x), max(0, y), min(self.w, x + outra.w), min(self.h, y + outra.h)
        if x1 <= x0 or y1 <= y0:
            return
        m = outra.a[y0 - y:y1 - y, x0 - x:x1 - x]
        self.rgb[y0:y1, x0:x1][m] = outra.rgb[y0 - y:y1 - y, x0 - x:x1 - x][m]
        self.a[y0:y1, x0:x1] |= m

    def contorno(self, rampa, tom=0, tom_luz=None):
        """Contorno externo de 1 px; no lado da luz pode ser mais claro."""
        a = self.a
        viz = ndi.binary_dilation(a, np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]], bool)) & ~a
        c = ARR[rampa]
        self.rgb[viz] = c[tom]
        if tom_luz is not None:
            abaixo = np.zeros_like(a)
            abaixo[:-1, :-1] = a[1:, 1:]
            direita = np.zeros_like(a)
            direita[:, :-1] = a[:, 1:]
            sobe = np.zeros_like(a)
            sobe[:-1] = a[1:]
            self.rgb[viz & (abaixo | direita | sobe) & ~np.roll(a, 1, 0)] = c[tom_luz]
        self.a = a | viz

    def copia(self):
        t = Tela(self.w, self.h)
        t.rgb, t.a = self.rgb.copy(), self.a.copy()
        return t

    def imagem(self):
        return Image.fromarray(np.dstack([self.rgb, self.a.astype(np.uint8) * 255]), "RGBA")


def _m(*linhas):
    return np.array([[c != "." for c in ln] for ln in linhas])


FOLHAS = [
    _m(".##.", "####", ".##."), _m("##..", "###.", ".###"), _m("..##", ".###", "###."),
    _m(".#.", "###", "###", ".#."), _m("###", "###"), _m(".###", "####", "##.."),
    _m("##.", "###", ".##"), _m(".##", "###", "##."),
]
FOLHINHAS = [_m("##", "##"), _m("##.", ".##"), _m(".##", "##."), _m("#.", "##"), _m("###", ".#."), _m(".#", "##")]


def folhagem(tela, tufos, rampa, r, copa, folhas=None, dens=0.30, base=0.6, faixa=6.4, contraste=0.5):
    """Copa feita de tufos sobrepostos, cada um com miolo escuro e folhas carimbadas até a luz.

    tufos: (x, y, raio). copa: (cx, cy, rx, ry), usada para a luz geral.
    """
    folhas = folhas or FOLHAS
    cx, cy, rx, ry = copa
    for tx, ty, tr in sorted(tufos, key=lambda t: t[1] + r.normal(0, 3)):
        nx, ny = (tx - cx) / rx, (ty - cy) / ry
        geral = -nx * 0.42 - ny * 0.62  # -1..1
        s = int(tr) + 3
        yy, xx = np.mgrid[-s:s + 1, -s:s + 1]
        ang = np.arctan2(yy, xx)
        borda = tr * (0.86 + 0.07 * np.sin(ang * 5 + r.uniform(0, 6)) + 0.05 * np.sin(ang * 9 + r.uniform(0, 6)))
        m = xx ** 2 + (yy * 1.12) ** 2 < borda ** 2
        tela.campo(tx - s, ty - s, m, rampa, base + 1.3 + geral * 0.8 + (yy < 0) * 0.7)
        n = int(tr * tr * dens * 3.1)
        a = r.uniform(0, 2 * math.pi, n)
        d = np.sqrt(r.uniform(0, 1, n)) * tr * 1.02
        px, py = np.cos(a) * d, np.sin(a) * d * 0.92
        z = np.sqrt(np.clip(1 - (d / (tr * 1.05)) ** 2, 0, 1))
        local = px / tr * LUZ[0] + py / tr * LUZ[1] + z * LUZ[2]
        luz = np.clip(0.34 + local * contraste + geral * 0.27 + r.normal(0, 0.07, n), 0, 1)
        for i in np.argsort(luz):
            f = folhas[int(r.integers(len(folhas)))]
            t = base + luz[i] ** 1.25 * faixa
            tons = np.full(f.shape, t)
            if f.shape[0] > 2:
                tons[-1] -= 0.8
            tela.campo(tx + px[i] - f.shape[1] / 2, ty + py[i] - f.shape[0] / 2, f, rampa, tons)


def poliedro(w, h, r, planos=16, achat=0.8):
    """Rocha facetada: envoltória de planos aleatórios. Devolve máscara, luz por faceta e id."""
    yy, xx = np.mgrid[0:h, 0:w]
    x = (xx - w / 2 + 0.5) / (w / 2)
    y = (yy - h / 2 + 0.5) / (h / 2)
    melhor = np.full((h, w), 1e9)
    ident = np.zeros((h, w), int)
    normais = []
    for i in range(planos):
        a = (i + r.uniform(-0.35, 0.35)) / planos * 2 * math.pi * 2.0
        incl = r.uniform(0.15, 0.95) if i < planos * 0.6 else r.uniform(0.9, 1.0)
        n = np.array([math.cos(a) * incl, math.sin(a) * incl, math.sqrt(max(0.02, 1 - incl ** 2))])
        dist = r.uniform(0.74, 0.93)
        zp = (dist - n[0] * x - n[1] * y) / n[2]
        troca = zp < melhor
        melhor = np.where(troca, zp, melhor)
        ident = np.where(troca, i, ident)
        normais.append(n)
    m = melhor > 0
    luz = np.array([float(n @ LUZ) for n in normais])[ident]
    return m, luz, ident, np.clip(melhor, 0, 1.5) * achat


def recortar(*telas):
    """Recorta telas do mesmo tamanho pela caixa comum."""
    a = np.any([t.a for t in telas], axis=0)
    ys, xs = np.where(a)
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    saida = []
    for t in telas:
        n = Tela(int(x1 - x0), int(y1 - y0))
        n.rgb, n.a = t.rgb[y0:y1, x0:x1].copy(), t.a[y0:y1, x0:x1].copy()
        saida.append(n)
    return saida, int(x0), int(y0)
