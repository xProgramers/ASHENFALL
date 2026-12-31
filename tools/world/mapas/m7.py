"""Ninho da Viúva: mata fechada cortada em forma de teia. Níveis 28 a 38.

As trilhas são os fios: raios que saem do ninho, a nordeste, e anéis que cedem no meio, como numa teia de verdade. Cada nó é uma clareira.
Fácil junto das duas entradas, a oeste e a noroeste; mais forte rumo ao ninho, à margem leste e ao charco escondido no canto sudeste."""
import math

import numpy as np

ID, NOME, AMBIENTE = "mourning-03", "Ninho da Viúva", "brenha"
COLS, LINS = 160, 128
NINHO = (3900, 1020)
R1, R2, R3, R4, R5 = 680, 1300, 1980, 2700, 3450


def no(graus, raio):
    """Ponto da teia. Graus a partir do ninho: 90 = sul, 180 = oeste."""
    a = math.radians(graus)
    return round(NINHO[0] + math.cos(a) * raio), round(NINHO[1] + math.sin(a) * raio)


def fio(a, b, cede=0.075):
    """Trecho de anel entre dois nós: o meio cede na direção do ninho."""
    d = math.hypot(b[0] - a[0], b[1] - a[1])
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    n = max(3, int(d / 130))
    pts = []
    for i in range(n + 1):
        t = i / n
        q = 4 * t * (1 - t) * cede
        pts.append((a[0] + (b[0] - a[0]) * t + (NINHO[0] - mx) * q, a[1] + (b[1] - a[1]) * t + (NINHO[1] - my) * q))
    return pts


# --- os lugares
POUSO, COVAS, MUDA = no(164, R5), no(183, R4), (490, 440)
TEIAS, RODA, RAIZ = no(164, R3), no(144, R5), no(144, R4)
CHOUPANAS, AFOGADOS, CABANA = (1560, 3590), no(124, R4), (3070, 3560)
BERCARIO, TECELAGEM, EMBOSCADA = no(164, R2), no(124, R2), no(103, R3)
VARAL, NEGRA, NOIVA = no(55, R2), (4720, 500), (4480, 3460)
SOLEIRA, ALTO, SAPOS, SUL = (1400, 330), no(202, R2), (540, 3480), (1971, 3820)
DOBRA, LESTE, CURVA = (4790, 1640), (4780, 2640), (3660, 3590)

RAIO, ANEL = 31, 27
CAMINHOS = {
    # raios
    "norte": ([(1400, -40), (1400, 60), (1420, 210), (1690, 190), no(202, R3), no(202, 1650), ALTO, no(202, 1000), no(201, R1), no(200, 330), NINHO], RAIO),
    "oeste": ([(-60, 2150), (40, 2140), (300, 2058), POUSO, no(164, 3080), no(164, R4), no(165, 2350), TEIAS, no(163, 1650), BERCARIO, no(164, 1000), no(164, R1), no(164, 330), NINHO], RAIO),
    "sudoeste": ([no(124, R1), no(125, 1000), TECELAGEM, no(123, 1650), no(124, R3), no(125, 2350), AFOGADOS, no(124.5, 2920), no(124, 3160), SUL], RAIO),
    "sul": ([NINHO, no(80, 330), no(80, R1), no(81, 1000), no(80, R2), no(81, 1650), no(80, R3)], RAIO),
    "ninho-so": ([NINHO, no(124, 330), no(124, R1)], RAIO),
    "leste": ([NINHO, no(30, 330), no(30, R1), DOBRA], RAIO),
    "nordeste": ([NINHO, no(312, 330), no(312, R1), NEGRA], RAIO),
    "brejo": ([no(183, R2), no(184, 1650), no(183, R3), no(182, 2350), COVAS, no(184, 3080), no(183, R5)], ANEL),
    "bruxas": ([no(144, R2), no(143, 1650), no(144, R3), no(145, 2350), RAIZ, no(143, 3080), RODA, no(144.5, 3800), SAPOS], ANEL),
    "ossos": ([no(103, R2), no(104, 1650), EMBOSCADA, (3560, 3240), CURVA], ANEL),
    "caldo": ([no(113, R3), (3120, 3060), (3040, 3300), CABANA], ANEL),
    "corte": ([no(154, R3), no(153, 2350), no(154, R4), no(155, 3080), no(154, R5)], ANEL),
    # as bordas, onde a teia se prende
    "muda": ([no(183, R5), (690, 720), (800, 560), (860, 390), (1100, 300), SOLEIRA], ANEL),
    "soleira": ([SOLEIRA, (1310, 600), COVAS], ANEL),
    "sapos": ([SAPOS, (640, 3720), (900, 3840), (1220, 3800), CHOUPANAS], ANEL),
    "choupanas": ([RODA, (1190, 3260), (1250, 3440), (1370, 3570), CHOUPANAS, (1760, 3730), SUL, (2260, 3850), (2620, 3790), CABANA], ANEL),
    "margem": ([NEGRA, (4840, 820), (4790, 1200), DOBRA, (4760, 1870), VARAL, (4800, 2350), LESTE], ANEL),
    "charco": ([LESTE, (4880, 2840), (4760, 3000), (4800, 3190)], ANEL),
    "charco-oeste": ([CURVA, (3860, 3700), (4080, 3660), (4300, 3730), (4480, 3730)], ANEL),
}
_ANEIS = {
    "a1": (R1, (201, 164, 124, 80, 30, -48, -103, 201 - 360)),
    "a2": (R2, (202, 183, 164, 144, 124, 103, 80, 55)),
    "a3": (R3, (202, 183, 164, 154, 144, 124, 113, 103, 80)),
    "a4": (R4, (183, 164, 154, 144)),
    "a5": (R5, (183, 164, 154, 144)),
}
for _nome, (_r, _gs) in _ANEIS.items():
    for _i, (_a, _b) in enumerate(zip(_gs, _gs[1:])):
        CAMINHOS[f"{_nome}-{_i}"] = (fio(no(_a, _r), no(_b, _r), 0.04 if _r == R1 else 0.075), ANEL)
CAMINHOS["a3-fim"] = (fio(no(80, R3), LESTE, 0.05), ANEL)
CAMINHOS["a4-raiz"] = (fio(RAIZ, AFOGADOS), ANEL)
CAMINHOS["a4-caldo"] = (fio(AFOGADOS, CABANA, 0.06), ANEL)
CAMINHOS["a4-ossos"] = (fio(CABANA, CURVA, 0.05), ANEL)

INICIO = (190, 2100)
ABERTOS = [
    (*NINHO, 390, 310), (*TEIAS, 340, 260), (*CABANA, 330, 240), (NOIVA[0], NOIVA[1], 460, 400),
    (POUSO[0], POUSO[1] - 10, 280, 210), (*COVAS, 310, 230), (MUDA[0], MUDA[1] + 30, 420, 340), (*RODA, 320, 260), (RAIZ[0], RAIZ[1] - 30, 320, 260), (*CHOUPANAS, 330, 230),
    (AFOGADOS[0] + 40, AFOGADOS[1] + 110, 400, 330), (*BERCARIO, 290, 230), (*TECELAGEM, 300, 220), (*EMBOSCADA, 310, 220), (VARAL[0] - 10, VARAL[1], 300, 230), (4680, 510, 330, 260),
    # nós sem nome
    (SOLEIRA[0], SOLEIRA[1], 270, 190), (*ALTO, 230, 180), (SAPOS[0] + 10, SAPOS[1], 330, 260), (*SUL, 230, 140), (*DOBRA, 210, 180), (4760, 2640, 230, 190), (*CURVA, 230, 180),
    (*no(202, R3), 210, 150), (*no(183, R3), 220, 170), (*no(183, R2), 190, 150), (*no(183, R5), 230, 170), (*no(164, R4), 230, 180), (*no(154, R4), 200, 150), (*no(154, R5), 250, 190),
    (*no(144, R3), 220, 170), (*no(144, R2), 200, 150), (*no(124, R3), 220, 170), (*no(113, R3), 180, 140), (*no(103, R2), 200, 150), (*no(80, R2), 220, 180), (*no(80, R3), 230, 180), (900, 3800, 220, 150),
    (*no(164, R1), 130, 100), (*no(124, R1), 130, 110), (*no(80, R1), 140, 110), (*no(30, R1), 130, 110), (*no(312, R1), 130, 100),
]
SALAS, ZONA = [], None
CAMPO = 0
LAGOS = [(MUDA[0] - 20, MUDA[1] + 10, 215, 115), (AFOGADOS[0] + 130, AFOGADOS[1] + 200, 170, 92),
         (NOIVA[0], NOIVA[1] - 130, 265, 88), (NOIVA[0] - 205, NOIVA[1] - 15, 112, 108), (NOIVA[0] + 205, NOIVA[1] - 15, 112, 108),
         (SAPOS[0] - 90, SAPOS[1] - 60, 110, 62),
         # poças no meio da mata, vistas da trilha
         (1060, 1400, 130, 70), (1660, 1240, 120, 66), (1720, 3080, 110, 64), (2380, 1730, 110, 62), (3260, 3230, 80, 56), (3920, 3180, 90, 58), (1230, 2010, 90, 56), (3150, 1420, 100, 60)]
SAIDAS = [(0, 2140), (1400, 0)]
BORDO = 0
SOIS = ()
# nome, inimigo, x, y, raio, quantos, (nível mín., máx.), volta em s
INIMIGOS = [
    ("pouso", "bog-spider", POUSO[0] + 60, POUSO[1] - 40, 120, 4, (28, 29), 14),
    ("muda", "bog-toad", 760, 560, 110, 3, (28, 30), 14), ("muda-morto", "drowned", 420, 690, 110, 3, (28, 30), 16),
    ("covas", "bonewalker", COVAS[0] - 60, COVAS[1] + 20, 130, 4, (28, 30), 16), ("covas-arco", "bone-archer", COVAS[0] + 170, COVAS[1] - 50, 80, 2, (29, 30), 18),
    ("teias", "bog-spider", TEIAS[0] - 80, TEIAS[1] + 50, 140, 5, (29, 31), 12), ("teias-fio", "web-spinner", TEIAS[0] + 160, TEIAS[1] - 70, 90, 3, (30, 31), 16),
    ("roda", "bog-witch", RODA[0], RODA[1] + 90, 130, 4, (30, 32), 18), ("roda-osso", "bonewalker", RODA[0] + 60, RODA[1] - 150, 80, 2, (30, 31), 16),
    ("raiz", "bog-toad", RAIZ[0] - 90, RAIZ[1] + 50, 120, 4, (30, 32), 14), ("raiz-teia", "web-spinner", RAIZ[0] + 160, RAIZ[1] - 60, 90, 2, (30, 32), 16),
    ("sapos", "bog-toad", SAPOS[0] + 90, SAPOS[1] + 90, 130, 5, (31, 32), 14), ("sapos-colosso", "drowned-hulk", SAPOS[0] + 170, SAPOS[1] - 100, 70, 1, (32, 33), 24),
    ("choupanas", "bog-witch", CHOUPANAS[0] - 60, CHOUPANAS[1] + 40, 130, 3, (31, 33), 18), ("choupanas-morto", "drowned", CHOUPANAS[0] + 180, CHOUPANAS[1] + 20, 90, 3, (31, 32), 16),
    ("afogados", "drowned", AFOGADOS[0] - 80, AFOGADOS[1] - 20, 120, 4, (32, 33), 16), ("afogados-colosso", "drowned-hulk", AFOGADOS[0] + 130, AFOGADOS[1] + 330, 80, 2, (33, 34), 24),
    ("cabana", "bog-witch", CABANA[0] - 150, CABANA[1] + 60, 100, 3, (32, 34), 18), ("cabana-sapo", "bog-toad", CABANA[0] - 60, CABANA[1] - 170, 90, 2, (32, 33), 14), ("urda", "urda", CABANA[0] + 20, CABANA[1] + 110, 40, 1, (32, 32), 300),
    ("bercario", "bog-spider", BERCARIO[0] - 40, BERCARIO[1] + 30, 130, 6, (32, 33), 12), ("bercario-negra", "spider-black", BERCARIO[0] + 170, BERCARIO[1] - 60, 70, 1, (33, 33), 18),
    ("tecelagem", "web-spinner", TECELAGEM[0] - 40, TECELAGEM[1] + 20, 120, 4, (32, 34), 16), ("tecelagem-negra", "spider-black", TECELAGEM[0] + 170, TECELAGEM[1] - 60, 80, 2, (33, 34), 16),
    ("ninho-filhotes", "bog-spider", NINHO[0] + 20, NINHO[1] + 170, 110, 4, (33, 34), 20), ("ninho-negras", "spider-black", NINHO[0] - 240, NINHO[1] + 10, 80, 2, (33, 34), 20),
    ("matriarca", "widow", NINHO[0], NINHO[1] - 70, 50, 1, (34, 34), 300),
    ("negra", "spider-black", NEGRA[0] - 90, NEGRA[1] + 30, 130, 4, (34, 36), 16), ("negra-fio", "web-spinner", NEGRA[0] + 80, NEGRA[1] - 120, 80, 2, (34, 35), 16),
    ("varal", "spider-black", VARAL[0] - 60, VARAL[1] + 40, 120, 3, (34, 36), 16), ("varal-fio", "web-spinner", VARAL[0] + 110, VARAL[1] - 70, 90, 3, (34, 35), 16),
    ("emboscada", "bone-raider", EMBOSCADA[0] - 70, EMBOSCADA[1] + 50, 130, 4, (33, 35), 16), ("emboscada-arco", "bone-archer", EMBOSCADA[0] + 170, EMBOSCADA[1] - 40, 90, 3, (33, 35), 18),
    ("charco", "drowned", NOIVA[0] - 260, NOIVA[1] + 230, 100, 3, (35, 37), 16), ("charco-colosso", "drowned-hulk", NOIVA[0] + 260, NOIVA[1] + 220, 90, 2, (36, 38), 24),
    ("charco-norte", "drowned", NOIVA[0] + 40, NOIVA[1] - 300, 90, 3, (35, 37), 16), ("noiva", "drowned-bride", NOIVA[0], NOIVA[1] + 90, 45, 1, (37, 37), 300),
]
# quem anda solto pelos fios: vale a região de centro mais próximo
REGIOES = [
    (300, 2150, []),
    (1450, 280, []),
    (ALTO[0], ALTO[1], []),
    (600, 1500, [("bog-spider", 4, (28, 30)), ("bog-toad", 3, (28, 29)), ("bonewalker", 3, (28, 30))]),
    (1500, 800, [("bonewalker", 4, (28, 30)), ("bog-spider", 4, (28, 30)), ("bone-archer", 2, (29, 30))]),
    (1900, 500, [("bonewalker", 3, (29, 31)), ("bog-spider", 4, (29, 31)), ("web-spinner", 2, (29, 31))]),
    (1350, 1900, [("bog-spider", 4, (29, 31)), ("web-spinner", 2, (29, 31)), ("drowned", 3, (29, 31))]),
    (800, 2700, [("bog-toad", 4, (29, 31)), ("bonewalker", 3, (29, 31)), ("bog-witch", 2, (30, 31))]),
    (700, 3700, [("bog-toad", 4, (31, 32)), ("drowned", 3, (31, 32))]),
    (1700, 3400, [("bog-witch", 2, (31, 33)), ("drowned", 4, (31, 33)), ("bonewalker", 4, (31, 33))]),
    (2300, 2400, [("bog-spider", 4, (30, 32)), ("bog-witch", 2, (31, 32)), ("web-spinner", 2, (31, 32))]),
    (2600, 3000, [("drowned", 4, (32, 33)), ("bone-raider", 3, (32, 34)), ("bog-witch", 2, (32, 33))]),
    (2700, 1200, [("bog-spider", 4, (31, 33)), ("web-spinner", 2, (32, 33))]),
    (3200, 800, [("spider-black", 3, (32, 34)), ("bog-spider", 4, (32, 34))]),
    (3600, 2300, [("web-spinner", 2, (33, 34)), ("bone-raider", 3, (33, 34)), ("bog-spider", 4, (33, 34))]),
    (4200, 1500, [("spider-black", 3, (33, 35)), ("web-spinner", 2, (33, 35))]),
    (4700, 1300, [("spider-black", 4, (34, 36)), ("web-spinner", 2, (34, 36))]),
    (4600, 2700, [("bone-raider", 4, (34, 36)), ("drowned-hulk", 1, (35, 36)), ("bone-archer", 2, (34, 36))]),
    (3700, 3500, [("bone-raider", 3, (34, 35)), ("drowned", 4, (34, 35))]),
]
MORADORES = []
PAPEIS = [("d-receita", CABANA[0] + 180, CABANA[1] + 50), ("d-cacada", POUSO[0] - 120, POUSO[1] - 90)]
PASSAGENS = [("oeste", 0, 2090, 30, 100, "mourning-01", "leste", (92, 2130)), ("norte", 1350, 0, 100, 30, "mourning-02", "leste", (1400, 86))]
MARCOS = [("marco-porta", "Marco da Porta da Mata", 330, 2190), ("marco-soleira", "Marco da Soleira", 1560, 400), ("marco-alto", "Marco do Fio Alto", ALTO[0] - 60, ALTO[1] - 70),
          ("marco-raiz", "Marco da Raiz", 2090, 2870), ("marco-leste", "Marco do Fio do Leste", 4256, 2366)]
LUGARES = [("teias", "Clareira das Teias", *TEIAS, 270), ("ninho", "Ninho da Viúva", *NINHO, 320), ("cabana", "Cabana de Urda", *CABANA, 250), ("noiva", "Charco da Noiva", NOIVA[0], NOIVA[1] + 60, 330),
           ("pouso", "Pouso dos Lenhadores", *POUSO, 220), ("covas", "Covas Rasas", *COVAS, 250), ("muda", "Lagoa Muda", MUDA[0], MUDA[1] + 60, 300), ("roda", "Roda do Fogo Frio", *RODA, 250),
           ("raiz", "Raiz-Mãe", *RAIZ, 250), ("choupanas", "Choupanas Tortas", *CHOUPANAS, 250), ("afogados", "Poço dos Afogados", AFOGADOS[0] + 40, AFOGADOS[1] + 80, 280), ("bercario", "Berçário", *BERCARIO, 220),
           ("tecelagem", "Tear das Fiandeiras", *TECELAGEM, 230), ("emboscada", "Carroça do Dote", *EMBOSCADA, 230), ("varal", "Varal dos Casulos", *VARAL, 230), ("negra", "Toca das Negras", 4690, 510, 250)]


def _pontos_das_trilhas():
    from tracado import curva
    return np.concatenate([curva(p, 12) for p, _ in CAMINHOS.values()])


class Clareira:
    """Põe a cena de cada lugar sem fechar a boca de nenhuma trilha."""

    def __init__(self, s):
        self.s, self.fios = s, _pontos_das_trilhas()

    def folga(self, x, y):
        return float(np.hypot(self.fios[:, 0] - x, self.fios[:, 1] - y).min())

    def cabe(self, nome):
        p = self.s.cat[nome]
        return (p["ret"][0] / 2 if "ret" in p else p.get("colisao", 0)) + 48

    def roda(self, itens, cx, cy, rx, ry, de=0, ate=360):
        """Reparte os objetos em volta do centro, só onde não passa trilha."""
        livres = []
        for g in range(int(de), int(ate), 4):
            a = math.radians(g)
            x, y = cx + math.cos(a) * rx, cy + math.sin(a) * ry
            livres.append((x, y, self.folga(x, y)))
        usados = []
        for i, nome in enumerate(itens):
            k = (i + 0.5) / len(itens) * len(livres)
            quer = self.cabe(nome)
            for x, y, f in sorted(livres, key=lambda q: abs(livres.index(q) - k)):
                if f > quer and all(math.hypot(x - a, (y - b) * 1.4) > quer + r - 40 for a, b, r in usados):
                    self.s.por(nome, x, y)
                    usados.append((x, y, quer))
                    break

    def por(self, nome, x, y):
        self.s.por(nome, x, y)

    def varios(self, cx, cy, *itens):
        for nome, dx, dy in itens:
            self.s.por(nome, cx + dx, cy + dy)


def beiras(s, c):
    """Veste a beira das trilhas: teias, casulos e ovos perto do ninho; raízes, fetiches e covas ao longe."""
    r = np.random.default_rng(70)
    postos = []
    perto = ["m7_arvore_teia1", "m7_arvore_teia2", "m7_arvore_teia3", "casulo1", "casulo2", "ovos1", "ovos2", "teia1", "teia2"]
    p_perto = np.array([5, 5, 4, 5, 4, 2.4, 2.4, 2, 2])
    longe = ["m7_raiz1", "m7_raiz2", "cogumelo1", "cogumelo2", "cogumelo3", "m7_boneca", "lapide1", "lapide2", "lapide3", "tronco", "toco", "m7_arvore_teia2", "casulo2", "lanterna", "ossos"]
    p_longe = np.array([3, 4, 4, 4, 3, 1.6, 0.8, 0.8, 0.8, 2, 2, 1.4, 1.2, 1.2, 1])
    for _ in range(60000):
        x, y = int(r.integers(110, COLS * 32 - 110)), int(r.integers(130, LINS * 32 - 100))
        m = s.em("mata", x, y)
        if not 5 < m < 22 or s.em("rio", x, y) < 34 or s.ocup[y, x]:
            continue
        d = math.hypot(x - NINHO[0], y - NINHO[1])
        chance = np.clip((2500 - d) / 1500, 0.04, 1)  # quanto de teia há aqui
        espaco = 95 + 85 * (1 - chance)
        if any(abs(x - a) < espaco and abs(y - b) < espaco * 0.8 for a, b in postos):
            continue
        nomes, pesos = (perto, p_perto) if r.uniform() < chance else (longe, p_longe)
        nome = nomes[int(r.choice(len(nomes), p=pesos / pesos.sum()))]
        if s.cat[nome]["tipo"] == "arvore" and s.cobre_aberto(nome, x, y) > 0.16:
            continue
        if c.folga(x, y) < c.cabe(nome) - 8:
            continue
        postos.append((x, y))
        s.por(nome, x, y)
    # fios no chão: um ou outro ao longe, muitos junto do ninho
    postos = []
    for _ in range(9000):
        x, y = int(r.integers(120, COLS * 32 - 120)), int(r.integers(120, LINS * 32 - 120))
        if s.em("mata", x, y) > -46 or s.em("rio", x, y) < 70 or s.ocup[y, x]:
            continue
        d = math.hypot(x - NINHO[0], y - NINHO[1])
        if d < 480 or r.uniform() > np.clip((2300 - d) / 1300, 0.012, 0.8) or any(math.hypot(x - a, y - b) < 230 for a, b in postos):
            continue
        postos.append((x, y))
        s.por(f"teia_chao{int(r.integers(1, 3))}", x, y)


def povoar(s):
    c = Clareira(s)
    # Ninho da Viúva: a teia-mãe cobre o chão; a toca em funil ao fundo, ovos e casulos em volta
    x, y = NINHO
    c.por("m7_teia_mae", x, y + 20)
    c.por("m7_funil", x - 20, y - 215)
    c.roda(["casulo1", "ovos1", "m7_arvore_teia1", "casulo2", "ovos2", "casulo1", "ovos1", "m7_arvore_teia2", "casulo2", "ovos2", "casulo1", "ovos1"], x, y + 6, 352, 262, -60, 236)
    c.varios(x, y, ("ovos2", -130, -200), ("ovos1", 104, -206), ("casulo1", 160, -190), ("ossos", -120, 120), ("ossos", 170, 60))
    # Clareira das Teias: teias armadas em círculo, a primeira que se encontra
    x, y = TEIAS
    c.por("m7_teia_media", x, y)
    c.roda(["teia1", "m7_arvore_teia1", "teia2", "casulo1", "teia1", "casulo2", "teia2", "m7_arvore_teia2", "teia1"], x, y, 292, 214)
    c.varios(x, y, ("ossos", 90, 90), ("casulo2", -200, -130))
    # Berçário: ovos por toda a roda
    x, y = BERCARIO
    c.por("teia_chao1", x - 60, y - 40)
    c.por("teia_chao1", x + 70, y + 50)
    c.roda(["ovos1", "ovos2", "ovos1", "casulo2", "ovos2", "ovos1", "ovos2", "casulo2", "ovos1", "ovos2"], x, y, 246, 190)
    c.varios(x, y, ("ovos1", -70, -128), ("ovos2", 96, -96), ("ovos2", -120, 100))
    # Tear das Fiandeiras: teias esticadas em fileiras, como urdume num tear
    x, y = TECELAGEM
    for dx, dy in ((-214, -84), (-214, 10), (-214, 104), (60, 128), (174, 128), (60, 214), (174, 214)):
        c.por("teia1", x + dx, y + dy)
        s.marca(x + dx, y + dy, 84, 50)
    c.roda(["m7_arvore_teia3", "casulo1", "casulo2"], x, y, 250, 176, -70, 0)
    c.varios(x, y, ("casulo2", -130, -120), ("casulo1", -96, -132), ("ossos", 120, 60))
    c.por("m7_teia_media", x, y)
    # Varal dos Casulos: árvores amortalhadas dos dois lados
    x, y = VARAL
    c.roda(["m7_arvore_teia3", "casulo1", "m7_arvore_teia1", "casulo2", "casulo1", "m7_arvore_teia2", "casulo2", "m7_arvore_teia3", "casulo1", "casulo2"], x - 10, y, 258, 190)
    c.varios(x, y, ("casulo1", -120, -90), ("casulo2", -84, -84), ("casulo1", -48, -92), ("casulo1", -150, 100), ("casulo2", -112, 110), ("ossos", 60, 90))
    # Toca das Negras: rochas escuras, funis e carcaças
    x, y = 4680, 510
    c.por("m7_funil", x + 120, y - 160)
    c.por("m7_teia_media", x - 30, y + 40)
    c.roda(["rochedo2", "casulo1", "ovos2", "rochedo1", "casulo2", "m7_arvore_teia2", "rochedo2", "ossos"], x, y, 290, 215, -20, 270)
    c.varios(x, y, ("ossos", -40, 120), ("ossos", 130, 60), ("ovos1", 10, -170))
    # Pouso dos Lenhadores: lenha empilhada e tendas largadas às pressas
    x, y = POUSO
    c.varios(x, y, ("tenda1", -50, -150), ("tenda2", -196, -112), ("fogueira", 20, -110), ("tronco", -10, 100), ("tronco", 40, 122), ("tronco", 0, 144), ("toco", -110, 110), ("toco", 180, 70), ("toco", -160, 60), ("caixote1", -122, -160), ("caixote2", -262, -84), ("cavalete", 190, -126), ("casulo2", 236, 10), ("placa", -200, 130))
    # Lagoa Muda: barco preso, taboas, nenhum som
    x, y = MUDA
    c.varios(x, y, ("barco", 130, 170), ("passarela_v", -40, 150), ("carpideira", -120, -170), ("lanterna", 250, -110), ("m7_raiz1", 60, -180), ("tronco", -260, 170), ("lanterna", -110, 190))
    # Covas Rasas: lápides tortas em fileiras, sem igreja por perto
    x, y = COVAS
    for i, (dx, dy) in enumerate(((-230, -90), (-170, -110), (-110, -130), (-40, -150), (60, -160), (-220, 90), (-160, 110), (-90, 130), (100, 140), (170, 120), (230, 80), (240, -60))):
        if c.folga(x + dx, y + dy) > 56:
            c.por(f"lapide{i % 3 + 1}", x + dx, y + dy)
    c.varios(x, y, ("carpideira", 150, -150), ("coluna1", -276, 10), ("ossos", -60, 90), ("ossos", 60, 80), ("velas", 100, -120), ("lanterna", 0, 130))
    # Roda do Fogo Frio: fogueira sem lenha no meio, pedras e bonecas em volta
    x, y = RODA
    c.por("m7_fogo_frio", x, y - 10)
    c.roda(["coluna2", "m7_boneca", "pedra4", "coluna2", "velas", "coluna2", "m7_boneca", "pedra4", "velas", "coluna2", "velas"], x, y - 6, 206, 146)
    c.roda(["m7_raiz2", "totem", "ossos", "cogumelo1", "totem", "cogumelo2"], x, y, 286, 226)
    # Raiz-Mãe: três árvores mortas coladas e raízes por todo lado
    x, y = RAIZ
    c.varios(x, y, ("seca3", -40, -170), ("seca1", 30, -186), ("cipreste3", -4, -150), ("m7_raiz1", -128, -128), ("m7_raiz2", -190, -84))
    c.roda(["m7_raiz2", "cogumelo1", "m7_raiz1", "cogumelo2", "m7_raiz2", "cogumelo3", "m7_raiz1", "cogumelo1"], x, y - 20, 276, 214, -10, 190)
    # Choupanas Tortas: três casebres e um caldeirão que ainda ferve
    x, y = CHOUPANAS
    c.varios(x, y, ("casa_ruina1", -170, -110), ("casa_ruina2", 70, -130), ("caldeirao", -40, -60), ("m7_boneca", 190, -60), ("m7_boneca", -270, -20), ("velas", 0, -76), ("cerca1", -100, 160), ("cerca2", 60, 176), ("poco", 250, 50), ("barril", -72, -108), ("lanterna", 150, -110))
    # Poço dos Afogados: água parada com estacas e barcos virados
    x, y = AFOGADOS
    c.varios(x, y, ("barco", -250, 130), ("barco", 60, 340), ("lanterna", -40, 160), ("lanterna", 330, 210), ("cipreste2", 330, 60), ("lapide3", -250, 20), ("seca2", 200, 0), ("passarela", 130, 96), ("ossos", 0, 90))
    # Cabana de Urda
    x, y = CABANA
    c.varios(x, y, ("casa_ruina1", 60, -110), ("caldeirao", 124, 40), ("velas", -94, 24), ("velas", -50, -90), ("totem", -240, -60), ("totem", 260, 60), ("m7_boneca", -190, -110), ("m7_boneca", 200, 110), ("cogumelo1", -230, 120), ("cogumelo2", 220, 140), ("cogumelo3", -130, 180), ("ossos", -80, 60), ("barril", 166, -110), ("lanterna", -110, -130), ("lapide2", 60, 190), ("lapide1", 120, 180))
    # Carroça do Dote: o enxoval da Noiva nunca chegou
    x, y = EMBOSCADA
    c.varios(x, y, ("m7_carroca", -150, -90), ("caixote1", -50, -110), ("caixote2", -20, -96), ("saco", -70, -76), ("barril", 150, 110), ("palicada", 160, -130), ("palicada", -190, 130), ("ossos", -40, 110), ("ossos", 90, -70), ("estandarte", 220, -60), ("caixote2", 184, 100), ("casulo1", -250, -20))
    # Charco da Noiva: a língua de terra no meio da água, com o arco do casamento
    x, y = NOIVA
    c.varios(x, y, ("m7_arco_noiva", 0, 20), ("velas", -84, 40), ("velas", 84, 40), ("carpideira", -330, 130), ("carpideira", 330, 130), ("barco", -120, 200), ("lapide2", 140, 290), ("lapide1", 190, 280), ("lanterna", -60, 300), ("lanterna", -360, -110), ("lanterna", 350, -180), ("m7_raiz1", -160, -320), ("cipreste1", 230, -330))
    # nós sem nome, cada um com a sua marca
    x, y = SOLEIRA
    c.varios(x, y, ("lanterna", -60, -200), ("lanterna", 70, -190), ("placa", 96, 40), ("coluna1", -190, -60), ("coluna3", -210, 80), ("m7_raiz2", 70, 170))
    x, y = ALTO
    c.roda(["coluna3", "pedra4", "coluna2", "coluna1", "pedra4"], x, y, 196, 142, 20, 200)
    x, y = SAPOS
    c.varios(x, y, ("cogumelo1", -230, 90), ("cogumelo2", 60, -190), ("tronco", -80, 200), ("m7_raiz2", 250, -40), ("ossos", -140, 80), ("cogumelo3", 260, 130))
    x, y = SUL
    c.varios(x, y, ("barco", -60, 86), ("m7_boneca", -130, -60), ("cogumelo2", 160, 70))
    x, y = DOBRA
    c.varios(x, y, ("m7_arvore_teia1", 130, 30), ("ovos1", -120, 90), ("casulo1", 110, 110), ("casulo2", 140, 124))
    x, y = LESTE
    c.varios(x, y, ("coluna1", -170, 90), ("coluna_caida", 0, 130), ("lapide1", -90, -130), ("estandarte", -200, -60))
    x, y = CURVA
    c.varios(x, y, ("palicada", 40, 130), ("lapide2", -110, 120), ("m7_raiz1", 110, -110), ("lanterna", -140, -80))
    for (x, y), itens in (
        (no(202, R3), (("lapide1", -90, 90), ("lapide3", 60, 100), ("m7_raiz2", 110, -80))),
        (no(183, R3), (("m7_raiz1", 110, -110), ("cogumelo1", -140, -90), ("tronco", 110, 110))),
        (no(183, R5), (("m7_boneca", -120, -90), ("tronco", -110, 90), ("cogumelo2", 150, 90))),
        (no(164, R4), (("teia2", -130, -110), ("casulo2", 130, -110), ("m7_raiz2", 110, 120))),
        (no(154, R5), (("totem", -150, -90), ("totem", 160, 90), ("m7_boneca", 120, -120), ("ossos", -60, 100))),
        (no(144, R3), (("tenda2", -110, -110), ("casulo1", 0, -120), ("caixote2", -40, -104), ("lanterna", 130, 110))),
        (no(124, R3), (("lapide1", 120, -90), ("lapide2", 150, 50), ("carpideira", -140, -60))),
        (no(80, R3), (("coluna2", 140, -110), ("lapide3", -140, 100), ("muro2", 90, 130), ("ossos", -90, 70))),
        (no(103, R2), (("ovos1", 110, -90), ("casulo1", -120, 90), ("m7_arvore_teia2", -110, -100))),
        ((900, 3800), (("m7_raiz1", -100, -100), ("cogumelo1", 110, 90), ("totem", 120, -90))),
    ):
        for nome, dx, dy in itens:
            if c.folga(x + dx, y + dy) > c.cabe(nome) - 6:
                c.por(nome, x + dx, y + dy)
    for it in list(s.itens):
        if it["nome"].startswith("m7_teia"):
            s.marca(it["x"], it["y"], *((230, 140) if it["nome"] == "m7_teia_mae" else (140, 88)))
    beiras(s, c)
