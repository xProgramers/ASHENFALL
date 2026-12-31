"""Cais do Pranto: a lagoa grande, o último posto habitado e o arquipélago de brejo em volta. Níveis 20 a 30.

A água manda no mapa: as estradas correm entre as lagoas e cada vão entre duas delas é um caminho. Fácil no sul, em volta do cais;
cada vez mais perigoso para o norte e para o leste. A travessia da Ilha do Enforcado corta a lagoa grande ao meio."""
import math

import numpy as np

from .comum import anel

ID, NOME, AMBIENTE = "mourning-01", "Cais do Pranto", "pantano"
COLS, LINS = 160, 128
LARG, ALT = COLS * 32, LINS * 32
INICIO = (1590, 3800)

CAMINHOS = {
    "sul": ([(1560, 4140), (1560, 3950), (1600, 3720), (1545, 3450), (1600, 3200), (1700, 2950), (1780, 2740), (1800, 2600)], 24),
    "cais": ([(1290, 2590), (1560, 2600), (1800, 2600), (2060, 2610)], 24),
    "travessia": ([(1545, 2600), (1540, 2400), (1530, 2180), (1535, 2000), (1560, 1810), (1545, 1620), (1530, 1420), (1500, 1260), (1480, 1130)], 20),
    "poente": ([(1290, 2590), (1040, 2560), (700, 2480), (450, 2290), (330, 1980), (330, 1620), (420, 1330), (680, 1150), (1080, 1090), (1480, 1130), (1880, 1110), (2240, 1130), (2520, 1160)], 18),
    "norte": ([(2060, 2610), (2420, 2580), (2720, 2370), (2790, 2060), (2760, 1720), (2700, 1420), (2520, 1160), (2380, 900), (2300, 620), (2320, 320), (2300, 80), (2300, -40)], 22),
    "leste": ([(2780, 2150), (3050, 2060), (3400, 1960), (3750, 1890), (4150, 1960), (4500, 1880), (4820, 1900), (5000, 1900), (5180, 1900)], 22),
    "brejo": ([(1600, 3200), (1320, 3130), (1060, 2990), (880, 2830), (800, 2660), (700, 2480)], 18),
    "turfa": ([(1060, 2990), (790, 3150), (600, 3380), (660, 3640), (980, 3780), (1330, 3740), (1600, 3720)], 18),
    "costado": ([(2060, 2610), (2300, 2840), (2520, 3050), (2570, 3340), (2460, 3600), (2150, 3770), (1850, 3770), (1600, 3720)], 18),
    "juncal": ([(2720, 2370), (3050, 2580), (3400, 2760), (3500, 3060), (3480, 3350), (3620, 3620), (3850, 3740)], 18),
    "areal": ([(2460, 3600), (2880, 3790), (3300, 3800), (3620, 3620)], 18),
    "farol": ([(3850, 3740), (4260, 3680), (4600, 3500), (4720, 3160), (4600, 2820), (4640, 2440), (4600, 2120), (4500, 1880)], 18),
    "lanternas": ([(3400, 2760), (3760, 2650), (4180, 2730), (4600, 2820)], 18),
    "cinzas": ([(2380, 900), (2780, 740), (3150, 800), (3500, 780), (3900, 680), (4300, 560), (4620, 520)], 18),
    "seda": ([(4620, 520), (4740, 860), (4620, 1200), (4680, 1550), (4500, 1880)], 18),
    "fios": ([(3500, 780), (3580, 1130), (3480, 1520), (3400, 1960)], 18),
    "ermida": ([(2300, 620), (1900, 500), (1500, 580), (1100, 480), (740, 560), (480, 860), (420, 1330)], 18),
    "pranto": ([(1480, 1130), (1510, 850), (1500, 580)], 18),
}
# clareiras dos lugares: ficam sem lagoa sorteada em cima
PRACAS = [
    (1800, 2620, 420, 170), (1590, 3800, 230, 150), (1300, 3110, 260, 150), (860, 2830, 270, 200), (330, 1900, 210, 260), (620, 3480, 300, 250), (1560, 1830, 180, 200),
    (2560, 3140, 260, 210), (2480, 3640, 290, 200), (3850, 3740, 330, 210), (4660, 3480, 280, 250), (3440, 2820, 270, 230), (3560, 1920, 350, 230), (4620, 500, 340, 270),
    (3420, 760, 330, 220), (2310, 480, 300, 240), (720, 560, 320, 250), (4590, 2700, 240, 200),
]


def lagoa(semente, *margens, alto=85, passo=55):
    """Lagoa de margem irregular, dita por linhas (y, margem oeste, margem leste). Sai como elipses achatadas, uma sobre a outra."""
    r = np.random.default_rng(semente)
    ys, oeste, lado = zip(*margens)
    saida = []
    for y in np.linspace(ys[0], ys[-1], max(2, round((ys[-1] - ys[0]) / passo) + 1)):
        a, b = np.interp(y, ys, oeste) + r.uniform(-14, 14), np.interp(y, ys, lado) + r.uniform(-14, 14)
        saida.append((round((a + b) / 2), round(y), round((b - a) / 2), alto))
    return saida


FUNDAS = [
    # lagoa do Pranto: duas metades, com a travessia e a ilha no meio
    *lagoa(1, (1400, 880, 1390), (1520, 640, 1445), (1660, 545, 1370), (1800, 520, 1310), (1940, 560, 1340), (2060, 620, 1420), (2160, 760, 1455), (2290, 930, 1455)),
    *lagoa(2, (1400, 1640, 2330), (1500, 1635, 2480), (1640, 1745, 2540), (1790, 1790, 2575), (1930, 1740, 2520), (2060, 1625, 2500), (2170, 1618, 2380), (2285, 1622, 2200)),
    # entre a estrada do sul e o naufrágio
    *lagoa(3, (2960, 1930, 2230), (3060, 1870, 2370), (3180, 1850, 2420), (3310, 1880, 2360), (3430, 1790, 2280), (3550, 1750, 2150)),
    # lagoa do Casco
    *lagoa(4, (2880, 2800, 3170), (3000, 2720, 3290), (3120, 2690, 3340), (3240, 2760, 3340), (3350, 2700, 3300), (3460, 2720, 3280), (3560, 2790, 3160)),
    # canais do leste
    *lagoa(5, (2270, 2900, 3290), (2370, 2930, 3330), (2450, 3010, 3390)),
    *lagoa(6, (2130, 3690, 4250), (2230, 3660, 4330), (2330, 3640, 4430), (2420, 3560, 4420), (2510, 4040, 4440)),
    *lagoa(7, (2880, 3760, 4320), (2980, 3800, 4460), (3090, 3750, 4540), (3210, 3770, 4530), (3320, 3830, 4430), (3420, 3740, 4380)),
    # ao norte
    *lagoa(8, (1060, 2810, 3370), (1160, 2830, 3420), (1270, 2870, 3400)),
    *lagoa(9, (960, 3770, 4390), (1060, 3790, 4470), (1160, 3870, 4510), (1270, 3830, 4440), (1350, 3860, 4360)),
    *lagoa(10, (770, 740, 1370), (860, 700, 1390), (950, 730, 1240)),
    *lagoa(11, (750, 1670, 2220), (840, 1760, 2210), (920, 1770, 2110)),
]
LAGOS = [
    *FUNDAS,
    # brejo: poças largas dos dois lados da estrada
    (1330, 3340, 150, 62), (1070, 3240, 170, 70), (1230, 3530, 200, 80), (880, 3400, 130, 56), (930, 3590, 180, 72), (1380, 2880, 200, 74), (1130, 2760, 130, 52),
    (3060, 1500, 180, 72), (3130, 1700, 210, 80), (4020, 1610, 300, 95), (1900, 210, 260, 80), (1330, 230, 300, 90), (2900, 330, 330, 110), (3700, 330, 260, 90),
    # água encostada na borda do mapa: não pode sair dele por cima nem pelos lados
    (260, 2660, 260, 105), (230, 3000, 230, 105), (4770, 3960, 350, 150), (4930, 3060, 190, 85), (4905, 1240, 215, 95), (4940, 2420, 180, 80), (2900, 4060, 420, 90), (900, 4060, 380, 90), (205, 1080, 205, 85),
]


def _longe_da_agua(x, y, rx, ry, folga, lagos):
    """A elipse, crescida de `folga`, não toca nenhuma outra?"""
    a, b, c, d = np.array(lagos, float).T
    t = np.linspace(0, 2 * math.pi, 20, endpoint=False)[:, None]
    px, py = x + np.cos(t) * (rx + folga), y + np.sin(t) * (ry + folga)
    return bool((np.hypot((px - a) / c, (py - b) / d) > 1).all() and (np.hypot((a - x) / (rx + folga), (b - y) / (ry + folga)) > 1).all())


def _pocas():
    """Enche o que sobrou de terra com lagoas menores, sempre com faixa larga entre uma e outra."""
    r = np.random.default_rng(58)
    trilhas = []
    for pts, meia in CAMINHOS.values():
        for (a, b), (c, d) in zip(pts, pts[1:]):
            n = int(math.hypot(c - a, d - b) / 20) + 1
            trilhas += [(a + (c - a) * i / n, b + (d - b) * i / n) for i in range(n + 1)]
    trilhas = np.array(trilhas)
    feitas = []
    for vez in range(9000):
        rx = r.uniform(105, 175) if vez < 3000 else r.uniform(58, 105)
        ry = rx * r.uniform(0.40, 0.52)
        x, y = r.uniform(150, LARG - 150), r.uniform(150, ALT - 150)
        if np.hypot((trilhas[:, 0] - x) / (rx + 82), (trilhas[:, 1] - y) / (ry + 82)).min() < 1:
            continue
        if _longe_da_agua(x, y, rx, ry, 30, PRACAS) and _longe_da_agua(x, y, rx, ry, 145 if vez < 3000 else 118, LAGOS + feitas):
            feitas.append((round(x), round(y), round(rx), round(ry)))
    return feitas


LAGOS += _pocas()
# em volta de toda água há margem para andar
ABERTOS = [*PRACAS, (2160, 1300, 360, 75), *((x, y, rx + 105, ry + 100) for x, y, rx, ry in (*FUNDAS[::2], *LAGOS[len(FUNDAS):]))]
CAMPO, BOSQUES = 0.30, 330
FECHADOS = []
SALAS, ZONA = [], None
PASSAGENS = [("sul", 1510, 4066, 100, 30, "greenfall-04", "norte", (1560, 4006)), ("norte", 2250, 0, 100, 30, "mourning-02", "sul", (2300, 86)),
             ("leste", 5090, 1850, 30, 100, "mourning-03", "oeste", (5026, 1900))]
SAIDAS = [(1560, ALT), (2300, 0), (LARG, 1900)]
BORDO = 0
SOIS = ()
MORADORES = [("nessa", 1690, 2560, 90), ("osmar", 1880, 2540, 90), ("dalva", 1960, 2680, 180)]
PAPEIS = [("d-cais", 1770, 2510), ("d-fundo", 460, 2060)]
MARCOS = [("marco-cais", "Marco do Cais", 2170, 2700), ("marco-estacas", "Marco das Estacas", 2440, 220), ("marco-fios", "Marco da Estrada dos Fios", 4760, 2090),
          ("marco-poente", "Marco do Poente", 560, 1330), ("marco-junco", "Marco do Junco", 3300, 3560)]
LUGARES = [
    ("cais", "Cais do Pranto", 1800, 2600, 300), ("brejo", "Brejo Bexiguento", 1300, 3110, 280), ("estacas", "Estacas do Norte", 2310, 480, 250), ("fios", "Mata dos Fios", 3560, 1920, 300),
    ("fiandeira", "Teia da Fiandeira", 4620, 480, 290), ("papo", "Poço do Papo-Velho", 860, 2830, 220), ("enforcado", "Ilha do Enforcado", 1560, 1810, 190), ("jangadas", "Jangadas dos Pescadores", 330, 1900, 230),
    ("moinho", "Moinho de Turfa", 620, 3470, 250), ("naufragio", "Naufrágio da Boa Hora", 2570, 3130, 230), ("viveiro", "Viveiro de Sapos", 2480, 3650, 240), ("barcos", "Cemitério de Barcos", 3850, 3740, 280),
    ("farol", "Farol Caído", 4660, 3470, 250), ("juncal", "Juncal Cego", 3440, 2810, 240), ("ermida", "Ermida Afogada", 720, 560, 260), ("fogueiras", "Fogueiras Frias", 3420, 760, 260), ("tres-casas", "Três Casas Fundas", 4590, 2690, 210),
]
INIMIGOS = [
    # em volta do cais: a primeira caça
    ("brejo-estrada", "bog-toad", 1400, 3110, 110, 4, (20, 22), 14), ("brejo-fundo", "bog-toad", 1130, 3080, 110, 4, (21, 23), 14),
    ("sapo-rei", "toad-king", 820, 2850, 50, 1, (24, 24), 300), ("papo-corte", "bog-toad", 980, 2790, 90, 3, (22, 24), 14),
    ("jangadas", "drowned", 340, 1800, 120, 4, (22, 24), 16), ("jangadas-sul", "drowned", 330, 2030, 90, 2, (22, 24), 16),
    ("enforcado", "drowned", 1560, 1880, 90, 3, (23, 25), 16), ("enforcado-ossos", "bonewalker", 1550, 1740, 80, 2, (24, 25), 16),
    ("moinho", "bonewalker", 640, 3520, 120, 4, (22, 24), 16), ("moinho-turfeiro", "drowned", 700, 3740, 90, 3, (22, 24), 16),
    ("viveiro", "toad-bloated", 2510, 3680, 120, 4, (24, 25), 16), ("viveiro-crias", "bog-toad", 2300, 3640, 100, 4, (22, 24), 12),
    # segunda volta: lagoa do casco, juncal e mata dos fios
    ("naufragio", "drowned", 2560, 3190, 120, 5, (23, 25), 16), ("naufragio-arco", "bone-archer", 2540, 2940, 80, 2, (24, 25), 16),
    ("juncal", "bog-spider", 3430, 2880, 130, 5, (25, 27), 14), ("juncal-sapo", "toad-bloated", 3300, 2720, 90, 2, (25, 27), 16),
    ("fios", "bog-spider", 3480, 1900, 130, 5, (24, 26), 14), ("fios-pedra", "web-spinner", 3700, 1980, 100, 3, (25, 26), 16),
    # os cantos distantes
    ("barcos", "drowned", 3780, 3780, 130, 5, (26, 28), 16), ("barcos-colosso", "drowned-hulk", 4010, 3700, 80, 1, (27, 28), 24),
    ("farol", "drowned-hulk", 4620, 3540, 110, 2, (28, 29), 24), ("farol-arco", "bone-archer", 4720, 3350, 90, 3, (27, 29), 16), ("farol-ossos", "bonewalker", 4520, 3620, 100, 3, (27, 29), 16),
    ("tres-casas", "drowned", 4560, 2730, 120, 4, (26, 28), 16), ("tres-casas-bruxa", "bog-witch", 4690, 2620, 60, 1, (28, 28), 28),
    ("estacas", "drowned", 2260, 520, 130, 5, (25, 27), 16), ("estacas-colosso", "drowned-hulk", 2450, 560, 80, 1, (27, 27), 24),
    ("ermida", "bonewalker", 720, 640, 130, 5, (27, 29), 16), ("ermida-arco", "bone-archer", 900, 540, 90, 3, (27, 29), 16), ("ermida-bruxa", "bog-witch", 540, 660, 70, 1, (29, 29), 28),
    ("fogueiras", "bog-witch", 3420, 820, 120, 2, (28, 30), 28), ("fogueiras-ossos", "bonewalker", 3250, 740, 100, 4, (27, 29), 16), ("fogueiras-arco", "bone-archer", 3640, 740, 90, 2, (28, 29), 16),
    ("fiandeira", "pale-weaver", 4630, 470, 60, 1, (28, 28), 300), ("fiandeira-ninhada", "web-spinner", 4460, 640, 100, 4, (28, 30), 16), ("fiandeira-cria", "bog-spider", 4780, 660, 100, 4, (28, 30), 14),
]
# quem anda solto entre as lagoas: vale a região de centro mais próximo
REGIOES = [
    (1800, 2640, []),
    (1500, 3500, [("bog-toad", 3, (20, 22)), ("bog-toad", 2, (20, 22)), ("drowned", 2, (21, 22))]),
    (900, 3300, [("bog-toad", 3, (21, 23)), ("drowned", 2, (21, 23))]),
    (600, 3850, [("drowned", 3, (22, 24)), ("bog-toad", 3, (22, 24))]),
    (500, 2500, [("bog-toad", 3, (21, 23)), ("drowned", 2, (22, 24))]),
    (450, 1300, [("drowned", 2, (24, 26)), ("bog-toad", 3, (23, 25)), ("bone-archer", 2, (24, 26))]),
    (1500, 1700, [("drowned", 2, (23, 25))]),
    (1100, 1000, [("drowned", 3, (25, 27)), ("bonewalker", 3, (25, 27)), ("bog-toad", 3, (24, 26))]),
    (900, 400, [("bonewalker", 3, (27, 29)), ("bone-archer", 2, (27, 29)), ("drowned", 3, (26, 28))]),
    (1700, 400, [("bonewalker", 2, (26, 28)), ("drowned", 3, (26, 28)), ("toad-bloated", 2, (25, 27))]),
    (2300, 1100, [("drowned", 3, (24, 26)), ("bog-spider", 2, (24, 26)), ("toad-bloated", 2, (24, 26))]),
    (2700, 1900, [("bog-spider", 3, (23, 25)), ("bog-toad", 3, (23, 25))]),
    (2200, 3300, [("bog-toad", 3, (21, 23)), ("drowned", 2, (22, 24))]),
    (2900, 3300, [("drowned", 3, (23, 25)), ("bog-toad", 3, (23, 25)), ("bog-spider", 2, (24, 25))]),
    (3300, 2400, [("bog-spider", 3, (24, 26)), ("web-spinner", 2, (25, 26)), ("toad-bloated", 2, (24, 26))]),
    (3000, 1400, [("bog-spider", 3, (25, 27)), ("drowned", 2, (25, 27)), ("web-spinner", 2, (25, 27))]),
    (2900, 500, [("bonewalker", 3, (26, 28)), ("drowned", 2, (26, 28)), ("bone-archer", 2, (26, 28))]),
    (3800, 500, [("bonewalker", 2, (28, 30)), ("bog-spider", 3, (28, 30)), ("bone-archer", 2, (28, 30))]),
    (4200, 1300, [("bog-spider", 3, (26, 28)), ("web-spinner", 2, (27, 29))]),
    (4600, 900, [("bog-spider", 3, (28, 30)), ("web-spinner", 3, (28, 30))]),
    (4300, 2300, [("drowned", 3, (25, 27)), ("bog-spider", 2, (25, 27)), ("toad-bloated", 2, (25, 27))]),
    (4200, 3100, [("drowned", 3, (26, 28)), ("toad-bloated", 3, (26, 28)), ("drowned-hulk", 1, (26, 28))]),
    (4600, 3800, [("bonewalker", 3, (28, 30)), ("drowned", 3, (27, 29)), ("drowned-hulk", 1, (28, 30))]),
    (3400, 3700, [("drowned", 3, (25, 27)), ("toad-bloated", 2, (25, 27)), ("bog-toad", 3, (24, 26))]),
]


JUNCOS = ["m5_juncal1", "m5_juncal2"]


def juncos(s, cx, cy, rx, ry, n, semente, folga=30):
    """Touceiras de junco espalhadas numa elipse, fora da estrada e da água."""
    r = np.random.default_rng(semente)
    feitos = []
    for _ in range(n * 30):
        a, d = r.uniform(0, 2 * math.pi), math.sqrt(r.uniform())
        x, y = cx + math.cos(a) * d * rx, cy + math.sin(a) * d * ry
        if s.em("cam", x, y) < 6 or s.em("rio", x, y) < 6 or s.em("mata", x, y) > -10 or any(math.hypot(x - u, (y - v) * 1.6) < folga for u, v in feitos):
            continue
        feitos.append((x, y))
        s.por(JUNCOS[len(feitos) % 2], x, y)
        if len(feitos) == n:
            break


def beira(s, quantos, semente=5):
    """Touceiras na margem das lagoas, em grupos de duas ou três: é o que marca de longe onde a terra acaba."""
    r = np.random.default_rng(semente)
    feitos = []
    for _ in range(quantos * 40):
        cx, cy, rx, ry = LAGOS[int(r.integers(len(LAGOS)))]
        a = r.uniform(0, 2 * math.pi)
        x, y = cx + math.cos(a) * (rx + 4), cy + math.sin(a) * (ry + 4)
        if not (80 < x < LARG - 80 and 80 < y < ALT - 80) or not (-6 < s.em("rio", x, y) < 14) or s.em("mata", x, y) > 0:
            continue
        if any(math.hypot(x - u, y - v) < 210 for u, v in feitos) or any(math.hypot((x - px) / qx, (y - py) / qy) < 0.8 for px, py, qx, qy in PRACAS):
            continue
        feitos.append((x, y))
        for k in range(int(r.integers(2, 4))):
            s.por(JUNCOS[k % 2], x + (k - 1) * 46 + r.uniform(-8, 8), y + r.uniform(-9, 9))
        if len(feitos) == quantos:
            return


def cais(s):
    for nome, x, y in (
            ("casa1", 1690, 2500), ("casa2", 1940, 2480), ("tenda2", 2085, 2510), ("fogueira", 1822, 2556), ("lanterna", 1600, 2545), ("lanterna", 2030, 2560), ("lanterna", 1730, 2690),
            ("barril", 1800, 2470), ("caixote1", 2160, 2560), ("caixote2", 2186, 2572), ("saco", 2140, 2520), ("barril", 2016, 2470), ("poco", 1590, 2700), ("placa", 1650, 2655),
            # a oficina de Dalva
            ("tenda1", 2020, 2790), ("braseiro", 1900, 2740), ("cavalete", 2100, 2790), ("caixote2", 1930, 2776), ("barril", 1920, 2800),
            ("cerca1", 1440, 2690), ("cerca2", 1506, 2690), ("cerca1", 1440, 2760), ("m5_rede", 1380, 2510), ("m5_barco_virado2", 1290, 2470),
            # o que ainda flutua
            ("barco", 1750, 2340), ("barco", 1900, 2358), ("barco", 2150, 2230), ("m5_jangada", 2040, 2325), ("m5_estacas1", 1660, 2330), ("m5_estacas2", 1830, 2310), ("m5_estacas1", 1980, 2250), ("m5_estacas2", 1350, 2350)):
        s.por(nome, x, y)
    # a travessia da lagoa: tablado nos dois estreitos
    for i in range(4):
        s.por("m5_estrado_v", 1535, 2060 + i * 124)
    for i in range(3):
        s.por("m5_estrado_v", 1532, 1330 + i * 124)
    for x, y in ((1470, 2440), (1602, 2440), (1470, 1270)):
        s.por("lanterna", x, y)


def sul(s):
    # brejo: desova e barcos perdidos
    for nome, x, y in (("m5_ovas", 1450, 3020), ("m5_ovas", 1110, 3180), ("m5_barco_virado1", 1240, 2990), ("tronco", 1400, 3230), ("ossos", 1200, 3060), ("placa", 1640, 3260), ("lanterna", 1650, 3090),
                       ("lanterna", 1500, 3560), ("lanterna", 1660, 3830), ("placa", 1500, 3880), ("ovos2", 1500, 3170), ("m5_barco_virado2", 1740, 3890), ("seca2", 1420, 3860), ("lanterna", 1640, 2830)):
        s.por(nome, x, y)
    juncos(s, 1300, 3100, 270, 170, 16, 11, 44)
    # poço do Papo-Velho: o que ele cospe fica em volta
    for nome, x, y in (("rochedo2", 660, 2760), ("m5_ovas", 1020, 2690), ("m5_ovas", 690, 2950), ("m5_ovas", 900, 2670), ("ossos", 760, 2790), ("ossos", 930, 2890), ("ossos", 840, 2940), ("cavalete", 1060, 2860), ("barril", 660, 2850), ("tronco", 830, 3000), ("pedra3", 1090, 2920)):
        s.por(nome, x, y)
    # moinho de turfa
    for nome, x, y in (("m5_moinho", 490, 3390), ("m5_turfa1", 700, 3330), ("m5_turfa2", 790, 3360), ("m5_turfa1", 420, 3520), ("m5_turfa2", 400, 3590), ("m5_turfa1", 480, 3650), ("m5_turfa2", 770, 3490), ("cavalete", 560, 3650),
                       ("caixote1", 580, 3370), ("saco", 392, 3390), ("saco", 412, 3400), ("placa", 720, 3190), ("casa_ruina1", 380, 3800), ("tronco", 800, 3680), ("lanterna", 610, 3290)):
        s.por(nome, x, y)
    # viveiro: cercados de alguém que criava, até deixar de criar
    for nome, x, y in (("m5_ovas", 2350, 3560), ("m5_ovas", 2620, 3560), ("m5_ovas", 2680, 3660), ("m5_ovas", 2560, 3820), ("m5_ovas", 2360, 3840), ("cerca1", 2220, 3560), ("cerca2", 2286, 3560), ("cerca1", 2600, 3500), ("cerca2", 2666, 3500),
                       ("cerca1", 2440, 3850), ("cerca_v", 2720, 3740), ("tenda1", 2230, 3830), ("caldeirao", 2140, 3830), ("ovos1", 2470, 3540), ("ossos", 2550, 3700), ("lanterna", 2420, 3530)):
        s.por(nome, x, y)


def lagoa_grande(s):
    # ilha do enforcado
    for nome, x, y in (("m5_forca", 1650, 1690), ("lapide1", 1430, 1720), ("lapide2", 1400, 1800), ("lapide3", 1450, 1890), ("lapide1", 1690, 1850), ("carpideira", 1420, 1650), ("velas", 1480, 1640), ("velas", 1590, 1720), ("seca3", 1700, 1960), ("seca2", 1390, 1960), ("barco", 1770, 1800), ("ossos", 1620, 1930)):
        s.por(nome, x, y)
    # jangadas: a margem de quem não volta
    for nome, x, y in (("m5_jangada", 640, 1810), ("m5_jangada", 640, 1950), ("m5_jangada", 760, 1880), ("m5_estacas2", 600, 1880), ("m5_estacas1", 640, 1730), ("m5_rede", 220, 1730), ("m5_rede", 210, 2010), ("tenda2", 215, 1860), ("m5_fogueira_fria", 250, 1930),
                       ("m5_barco_virado1", 440, 1660), ("m5_barco_virado2", 470, 2180), ("barril", 130, 1890), ("caixote1", 270, 1700), ("saco", 290, 1712), ("ossos", 420, 1950), ("lanterna", 400, 1770), ("lanterna", 420, 2090), ("tenda1", 200, 1620)):
        s.por(nome, x, y)
    # restos dentro da água: vistos da margem, nunca alcançados
    for nome, x, y in (("m5_mastro", 900, 1720), ("m5_barco_virado1", 1010, 1950), ("m5_mastro", 2240, 1700), ("m5_barco_virado2", 2160, 1900), ("m5_estacas1", 1120, 1480), ("m5_estacas1", 2380, 1620), ("barco", 1180, 2260), ("m5_estacas2", 780, 1580), ("m5_estacas1", 2380, 1980)):
        s.por(nome, x, y)


def leste(s):
    # naufrágio: a proa na margem, o resto na lagoa
    for nome, x, y in (("m5_naufragio", 2800, 3020), ("m5_mastro", 2430, 3090), ("m5_mastro", 2960, 3250), ("m5_barco_virado2", 2480, 3330), ("caixote1", 2640, 3080), ("caixote2", 2662, 3092), ("barril", 2630, 3010), ("barril", 2610, 3024), ("saco", 2620, 3130), ("ossos", 2540, 3080), ("ossos", 2600, 3290),
                       ("tenda1", 2490, 2880), ("m5_fogueira_fria", 2580, 2850), ("m5_estacas1", 2920, 3400), ("lanterna", 2640, 3350), ("lanterna", 2280, 2760)):
        s.por(nome, x, y)
    # juncal cego
    juncos(s, 3440, 2820, 290, 230, 62, 23, 34)
    juncos(s, 3180, 2670, 150, 90, 12, 24, 36)
    for nome, x, y in (("lanterna", 3330, 2670), ("lanterna", 3560, 2960), ("m5_barco_virado1", 3600, 2790), ("casulo2", 3290, 2900), ("ossos", 3520, 2850)):
        s.por(nome, x, y)
    # mata dos fios
    for nome, x, y in (("m5_teia_grande", 3560, 1730), ("teia1", 3300, 1830), ("teia2", 3690, 1840), ("teia1", 3820, 1820), ("teia_chao1", 3500, 1890), ("teia_chao2", 3620, 1970), ("teia_chao1", 3760, 1970), ("casulo1", 3560, 1800), ("casulo2", 3350, 2060), ("casulo1", 3820, 2030), ("ovos1", 3560, 2060),
                       ("ovos2", 3270, 1950), ("seca1", 3200, 1900), ("seca4", 3700, 1770), ("seca3", 3470, 2090), ("seca2", 3880, 1800), ("teia2", 3640, 2070), ("placa", 3180, 2090)):
        s.por(nome, x, y)
    # três casas fundas
    for nome, x, y in (("casa_ruina1", 4450, 2610), ("casa_ruina2", 4770, 2600), ("casa_ruina1", 4430, 2930), ("cerca2", 4560, 2590), ("cerca1", 4720, 2860), ("cerca2", 4786, 2860), ("poco", 4720, 2720), ("barril", 4550, 2620), ("m5_barco_virado1", 4560, 2920), ("lanterna", 4660, 2560), ("lanterna", 4540, 2790), ("caldeirao", 4800, 2660)):
        s.por(nome, x, y)
    # cemitério de barcos
    for nome, x, y in (("m5_barco_virado1", 3620, 3790), ("m5_barco_virado2", 3700, 3900), ("m5_barco_virado1", 3900, 3910), ("m5_barco_virado2", 4080, 3840), ("m5_barco_virado1", 4120, 3780), ("m5_mastro", 3800, 3640), ("m5_mastro", 4020, 3610), ("m5_mastro", 3560, 3870), ("m5_mastro", 4000, 3930),
                       ("barco", 3930, 3620), ("barco", 3560, 3720), ("ossos", 3860, 3830), ("ossos", 3960, 3790), ("m5_estacas1", 3960, 3440), ("m5_estacas2", 3820, 3390), ("m5_barco_virado2", 4060, 3380), ("lanterna", 3750, 3780), ("caixote2", 3980, 3640), ("m5_rede", 4170, 3620)):
        s.por(nome, x, y)
    # farol caído
    for nome, x, y in (("m5_farol", 4850, 3380), ("m5_farol_caido", 4520, 3380), ("pedra3", 4760, 3420), ("pedra4", 4700, 3280), ("pedra1", 4930, 3420), ("pedra4", 4600, 3410), ("muro2", 4850, 3560), ("coluna_caida", 4460, 3700), ("ossos", 4640, 3620), ("caixote1", 4930, 3470), ("barril", 4790, 3390), ("m5_barco_virado1", 4640, 3730),
                       ("rochedo2", 4390, 3560), ("lanterna", 4740, 3230), ("m5_mastro", 4700, 3930), ("m5_estacas1", 4850, 3900)):
        s.por(nome, x, y)


def norte(s):
    # estacas do norte: o caminho que afundou
    for nome, x, y in (("m5_estacas1", 2160, 420), ("m5_estacas2", 2130, 560), ("m5_estacas1", 2470, 440), ("m5_estacas2", 2500, 640), ("m5_estacas1", 2010, 230), ("m5_estacas2", 1860, 190), ("m5_estacas1", 2720, 330), ("m5_estacas2", 2860, 300), ("m5_estacas1", 2060, 760), ("m5_estacas2", 1900, 740), ("m5_barco_virado2", 2190, 660),
                       ("muro2", 2110, 340), ("coluna1", 2210, 300), ("lanterna", 2260, 260), ("lanterna", 2370, 700), ("placa", 2370, 160), ("ossos", 2350, 590), ("barco", 2830, 390), ("passarela_v", 2318, 330), ("passarela_v", 2304, 540)):
        s.por(nome, x, y)
    # ermida afogada
    for nome, x, y in (("m5_ermida", 600, 480), ("carpideira", 860, 420), ("lapide1", 760, 440), ("lapide2", 810, 480), ("lapide3", 940, 440), ("lapide2", 990, 640), ("lapide1", 940, 680), ("lapide3", 450, 560), ("lapide1", 440, 640), ("lapide2", 500, 760), ("velas", 700, 490), ("velas", 500, 500), ("muro1", 330, 700), ("coluna2", 960, 600), ("coluna1", 620, 790), ("sarcofago2", 440, 470), ("cerca2", 1040, 560)):
        s.por(nome, x, y)
    # fogueiras frias
    for nome, x, y in (("m5_fogueira_fria", 3420, 740), ("m5_fogueira_fria", 3230, 640), ("m5_fogueira_fria", 3600, 640), ("m5_fogueira_fria", 3290, 900), ("m5_fogueira_fria", 3630, 880), ("tenda1", 3320, 620), ("tenda2", 3480, 610), ("tenda1", 3700, 640), ("tenda2", 3150, 690), ("caldeirao", 3410, 630), ("totem", 3560, 690), ("totem", 3180, 880),
                       ("ossos", 3350, 860), ("ossos", 3480, 910), ("tronco", 3400, 960), ("saco", 3620, 600), ("caixote2", 3250, 590), ("cavalete", 3720, 830)):
        s.por(nome, x, y)
    # teia da fiandeira
    anel(s, ["m5_teia_grande", "teia1"], 4620, 520, 290, 190, 160, 255)
    s.por("teia1", 4860, 410)
    for nome, x, y in (("m5_ninho", 4620, 330), ("teia_chao1", 4560, 430), ("teia_chao1", 4700, 440), ("teia_chao2", 4640, 560), ("teia_chao1", 4460, 620), ("teia_chao2", 4780, 620), ("teia_chao1", 4640, 720), ("casulo1", 4480, 370), ("casulo2", 4510, 340), ("casulo1", 4760, 360), ("casulo2", 4350, 560), ("casulo1", 4860, 620), ("casulo2", 4830, 560),
                       ("ovos1", 4730, 320), ("ovos1", 4500, 300), ("ovos2", 4400, 680), ("ovos1", 4860, 700), ("seca1", 4380, 330), ("seca3", 4900, 340), ("seca2", 4330, 640), ("seca4", 4990, 520), ("ossos", 4560, 610), ("ossos", 4700, 540)):
        s.por(nome, x, y)
    # a estrada da seda: as teias aumentam para o norte
    for nome, x, y in (("teia2", 4800, 1560), ("casulo2", 4760, 1400), ("teia1", 4740, 1080), ("teia_chao2", 4640, 1300), ("teia_chao1", 4700, 1000), ("casulo1", 4600, 980), ("teia_chao2", 4720, 830), ("casulo2", 4840, 860), ("teia2", 3700, 1090), ("teia_chao2", 3560, 1300), ("casulo2", 3630, 1480), ("teia_chao2", 3480, 1650)):
        s.por(nome, x, y)


def povoar(s):
    cais(s)
    sul(s)
    lagoa_grande(s)
    leste(s)
    norte(s)
    for x, y in ((760, 2540), (2400, 2520), (2840, 2180), (3060, 2010), (4180, 1890), (4560, 1830), (2830, 1500), (2440, 1090), (1420, 1080), (900, 1040), (480, 1200), (1560, 900), (1440, 520), (2880, 700), (2900, 3720), (3420, 3280), (4200, 3610), (4780, 3000), (3900, 2620), (4980, 1960), (1100, 3820)):
        s.por("lanterna", x, y)
    beira(s, 70)
