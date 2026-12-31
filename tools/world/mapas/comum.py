"""Ajudas para escrever um mapa: deslocar um núcleo já pronto, ligar pontos por trilhas e montar zonas."""
import math

import numpy as np


def desloca(g, dx, dy):
    """Leva tudo o que o módulo já declarou para outro canto do mapa maior. Chamar uma vez, antes de somar o que é novo."""
    def par(p):
        return (p[0] + dx, p[1] + dy)
    g["INICIO"] = par(g["INICIO"])
    if g.get("PONTES"):
        g["PONTES"] = [par(p) for p in g["PONTES"]]
    if g.get("LAJES"):
        g["LAJES"] = (*par(g["LAJES"]), g["LAJES"][2])
    if g.get("RIACHO"):
        g["RIACHO"] = [par(p) for p in g["RIACHO"]]
    for k in ("LAGOS", "ABERTOS", "FECHADOS", "PAPEIS_", "SOIS"):
        if g.get(k):
            g[k] = [(*par(p), *p[2:]) for p in g[k]]
    g["CAMINHOS"] = {n: ([par(p) for p in pts], meia) for n, (pts, meia) in g["CAMINHOS"].items()}
    if g.get("SALAS"):
        g["SALAS"] = [(a + dx, b + dy, c + dx, d + dy) for a, b, c, d in g["SALAS"]]
    for k in ("MORADORES", "PAPEIS"):
        g[k] = [(p[0], p[1] + dx, p[2] + dy, *p[3:]) for p in g.get(k, [])]
    g["INIMIGOS"] = [(a, b, x + dx, y + dy, *r) for a, b, x, y, *r in g["INIMIGOS"]]
    g["LUGARES"] = [(a, b, x + dx, y + dy, r) for a, b, x, y, r in g["LUGARES"]]
    g["PASSAGENS"] = [(n, x + dx, y + dy, w, h, m, p, par(s)) for n, x, y, w, h, m, p, s in g["PASSAGENS"]]


class Afastada:
    """A mesma cena com a origem em outro lugar: o `povoar` antigo continua valendo."""

    def __init__(self, s, dx, dy):
        self.s, self.dx, self.dy = s, dx, dy

    def por(self, nome, x, y, **kw):
        self.s.por(nome, x + self.dx, y + self.dy, **kw)

    def marca(self, x, y, rx, ry):
        self.s.marca(x + self.dx, y + self.dy, rx, ry)

    def ponte(self):
        self.s.ponte()

    def espalhar(self, *a):
        self.s.espalhar(*a)

    def em(self, campo, x, y):
        return self.s.em(campo, x + self.dx, y + self.dy)


def trilha(a, b, balanco=70, semente=1):
    """Pontos de uma estrada entre dois lugares, com curvas suaves. Serve em CAMINHOS."""
    r = np.random.default_rng(semente)
    d = math.hypot(b[0] - a[0], b[1] - a[1])
    n = max(2, int(d / 320))
    nx, ny = -(b[1] - a[1]) / d, (b[0] - a[0]) / d
    pts = [a]
    for i in range(1, n):
        t, q = i / n, r.uniform(-1, 1) * balanco
        pts.append((a[0] + (b[0] - a[0]) * t + nx * q, a[1] + (b[1] - a[1]) * t + ny * q))
    return [*pts, b]


def anel(s, itens, cx, cy, rx, ry, de=0, ate=360):
    """Distribui objetos num arco em volta de um centro, deixando o miolo livre para lutar. Graus: 0 = leste, 90 = sul."""
    for i, nome in enumerate(itens):
        a = math.radians(de + (ate - de) * (i + 0.5) / len(itens))
        s.por(nome, cx + math.cos(a) * rx, cy + math.sin(a) * ry)
