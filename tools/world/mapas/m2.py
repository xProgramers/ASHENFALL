"""Campos e Mata do Norte: um mar de trigo no meio, um cinturão de mata em outono e a serra de rocha a nordeste. Níveis 7 a 16.

Fácil na lavoura, ao sul e no centro; a oeste mandam os lobos, a leste os bandidos. O pior fica nos cantos do norte: a serra e o bosque de Vesna."""
import math

import numpy as np

from util import Postos, rng

from .comum import anel, trilha

ID, NOME, AMBIENTE = "greenfall-02", "Campos e Mata do Norte", "mata"
COLS, LINS = 160, 128
INICIO = (2560, 3900)
CAMPO, BOSQUES = 0.30, 380
LAGOS = [(1560, 1130, 300, 150), (3330, 2960, 120, 60)]
LAJES = (2520, 1330, 140)

# retalhos da lavoura: x0, y0, x1, y1, o que há neles, lados com cerca (a cerca tem sempre um vão no meio)
ROCAS = [
    (1740, 2100, 2170, 2310, "trigo", "NO"), (2240, 2100, 2480, 2590, "restolho", "L"), (1740, 2390, 2170, 2590, "restolho", "S"),
    (2650, 2130, 2900, 2560, "trigo", "O"), (2980, 2130, 3390, 2330, "arado", "N"), (2980, 2400, 3390, 2590, "trigo", "SL"),
    (1740, 2780, 1980, 3260, "trigo", "O"), (2060, 2780, 2470, 2980, "restolho", "N"), (2060, 3060, 2470, 3260, "trigo", "SL"),
    (2650, 2780, 3080, 3000, "trigo", "NO"), (2650, 3080, 3080, 3260, "arado", "S"), (3150, 3080, 3390, 3260, "trigo", "L"),
    (960, 2560, 1300, 2700, "restolho", "S"), (3580, 2560, 3900, 2760, "trigo", "NL"), (3580, 3240, 3840, 3330, "restolho", ""),
    (1420, 3560, 1880, 3780, "trigo", "NL"), (1960, 3560, 2220, 3780, "aboboras", "N"), (3120, 3560, 3560, 3800, "arado", "NO"),
]
LAB = (470, 3240, 170, 155)  # labirinto: canto, largura e altura de cada casa


def _terra():
    """Cada retalho é terra batida: faixas de caminho lado a lado."""
    c = {}
    for k, (x0, y0, x1, y1, *_r) in enumerate([*ROCAS, (LAB[0] + 40, LAB[1] + 34, LAB[0] + 5 * LAB[2] - 40, LAB[1] + 4 * LAB[3] - 24)]):
        n = max(1, round((y1 - y0) / 80))
        m = (y1 - y0) / n / 2 + 8
        for i in range(n):
            y = y0 + (i + 0.5) * (y1 - y0) / n
            xa, xb = x0 + m - 8, x1 - m + 8
            c[f"roca{k}-{i}"] = ([(xa + (xb - xa) * t / 4, y) for t in range(5)], m)
    return c


CAMINHOS = {
    "estrada": ([(2560, 4150), (2560, 4000), (2566, 3800), (2556, 3560), (2562, 3340), (2558, 3000), (2562, 2690), (2556, 2350), (2566, 2050), (2600, 1820), (2560, 1590), (2520, 1420)], 26),
    "norte": ([(2520, 1240), (2500, 1060), (2440, 850), (2470, 640), (2400, 380), (2400, 100), (2400, -50)], 24),
    "lavoura-o": ([(2562, 2684), (2250, 2690), (1900, 2680), (1600, 2684), (1420, 2500), (1330, 2290)], 22),
    "lavoura-l": ([(2562, 2684), (2900, 2682), (3300, 2690), (3560, 2676), (3860, 2480), (4120, 2430), (4460, 2400)], 22),
    "sul-o": ([(2560, 3400), (2200, 3410), (1800, 3400), (1560, 3400), (1400, 3440), (1330, 3700)], 20),
    "sul-l": ([(2560, 3400), (2900, 3410), (3300, 3400), (3700, 3410), (4000, 3480), (4320, 3540)], 20),
    "azinhaga-o": ([(1650, 3400), (1650, 3150), (1644, 2900), (1650, 2690), (1652, 2400), (1560, 2220), (1360, 2160)], 18),
    "azinhaga-l": ([(3482, 3400), (3480, 3150), (3490, 2900), (3480, 2690), (3484, 2400), (3470, 2100), (3480, 1840), (3480, 1620)], 18),
    "moinho": ([(1650, 3040), (1460, 3060), (1240, 3060), (980, 2960), (820, 2760), (640, 2520), (600, 2380)], 17),
    "alto-labirinto": ([(735, 3240), (760, 3090), (880, 2950), (980, 2960)], 15),
    "toca": ([(1340, 2220), (1190, 2356), (960, 2350), (780, 2310), (600, 2360)], 18),
    "cacada": (trilha((600, 2360), (640, 1560), 80, 3), 16),
    "vesna": (trilha((640, 1560), (640, 640), 90, 4), 15),
    "aldeia-lago": ([(1340, 2160), (1290, 1900), (1360, 1640), (1420, 1420)], 16),
    "cacada-lago": ([(640, 1560), (900, 1600), (1140, 1500), (1420, 1420), (1760, 1420), (2060, 1380), (2230, 1330), (2400, 1330)], 17),
    "margem-norte": ([(640, 640), (900, 720), (1200, 800), (1600, 790), (1950, 640), (2200, 480), (2400, 420)], 15),
    "margem-leste": ([(1950, 660), (2060, 900), (2020, 1180), (2060, 1380)], 14),
    "serraria": ([(2590, 1780), (2850, 1700), (3150, 1660), (3480, 1620)], 18),
    "serra": ([(3480, 1620), (3560, 1340), (3480, 1120), (3600, 900), (3860, 760), (4120, 680), (4330, 600)], 18),
    "serra-norte": ([(2410, 420), (2700, 470), (3000, 380), (3300, 460), (3640, 470), (3960, 540), (4330, 600)], 18),
    "pedras-serra": ([(2510, 1130), (2800, 1100), (3100, 1180), (3490, 1120)], 15),
    "atalho-serra": ([(3040, 390), (3080, 600), (3040, 820), (3100, 1000), (3110, 1180)], 14),
    "covil-mirante": ([(4460, 2400), (4620, 2150), (4600, 1900), (4660, 1700), (4640, 1420)], 18),
    "mirante-o": ([(3480, 1620), (3800, 1560), (4080, 1600), (4300, 1500), (4640, 1400)], 17),
    "garganta": ([(4640, 1400), (4830, 1180), (4800, 960), (4620, 760), (4330, 620)], 17),
    "carrocas-covil": ([(4320, 3540), (4480, 3240), (4400, 2960), (4520, 2680), (4460, 2400)], 18),
    "celeiro": ([(3490, 3040), (3720, 3080), (3960, 3100), (4200, 3040), (4400, 2960)], 16),
    **_terra(),
}
ABERTOS = [
    (2560, 3700, 330, 230), (2560, 2690, 1050, 720), (1240, 3010, 400, 270), (1320, 2130, 420, 270), (600, 2350, 330, 270),
    (1420, 3560, 180, 260), (3800, 3080, 400, 260), (4330, 3560, 440, 300), (4460, 2400, 400, 310), (640, 1560, 320, 230),
    (640, 580, 440, 320), (1560, 1400, 420, 130), (1560, 850, 380, 110), (1180, 1130, 120, 300), (2010, 1100, 140, 300),
    (2520, 1330, 330, 260), (3480, 1610, 380, 240), (4330, 610, 380, 210), (4650, 1400, 330, 240), (2400, 400, 330, 210),
    (1700, 3670, 560, 200), (3340, 3680, 360, 190), (4800, 960, 170, 150), (4760, 420, 220, 160),
    (2470, 760, 210, 170), (3060, 790, 300, 210), (2820, 2060, 300, 110), (3480, 2010, 200, 170), (1080, 420, 200, 150), (640, 1130, 210, 160), (4620, 1960, 230, 150), (1960, 640, 260, 150),
]
# a serra é rocha maciça; entre a lavoura e o norte a mata não abre sozinha
FECHADOS = [(4450, 850, 1000, 1000), (1850, 1760, 420, 170), (2980, 1920, 300, 120), (260, 2900, 260, 230), (4850, 2950, 260, 260), (560, 1980, 400, 120), (4000, 2050, 300, 150), (300, 3600, 160, 420), (880, 3990, 460, 110)]
SALAS, ZONA = [], ("rocha", 3700, 0, 5120, 760)
ZONA_MAIS = [(3900, 760, 5120, 1180), (4180, 1180, 5120, 1760)]
SAIDAS = [(2400, 0), (2560, 4096)]
BORDO = 0.34
SOIS = [(2560, 3680, 1.0), (2300, 2660, 1.3), (2860, 2720, 1.2), (1230, 3040, 1.1), (1300, 2140, 0.9), (620, 2400, 0.9), (640, 1560, 1.0), (640, 640, 1.0), (1560, 1400, 1.1), (2520, 1330, 1.2),
        (3480, 1640, 1.1), (3780, 3080, 1.0), (4320, 3560, 1.0), (4460, 2400, 0.9), (2400, 420, 1.0), (900, 3560, 1.0)]
# nome, inimigo, x, y, raio, quantos, (nível mín., máx.), volta em s
INIMIGOS = [
    ("campos", "boar", 2360, 2480, 130, 4, (7, 9), 14), ("campos-leste", "boar", 3180, 2260, 130, 4, (7, 9), 14), ("campos-oeste", "boar", 1960, 2490, 120, 3, (7, 9), 14),
    ("campos-sul", "boar", 2270, 2880, 120, 3, (7, 8), 14), ("rego", "slime", 2860, 3170, 110, 4, (7, 8), 12), ("acude", "slime-spitter", 3300, 2850, 80, 2, (8, 9), 16),
    ("aboboral", "boar", 2040, 3690, 110, 3, (7, 8), 14), ("ronda-moinho", "goblin", 1180, 3090, 140, 5, (8, 10), 12), ("eira", "slime", 1130, 2640, 110, 3, (8, 9), 12),
    ("labirinto", "goblin-brute", 895, 3550, 90, 2, (10, 11), 24), ("labirinto-volta", "goblin", 555, 3560, 60, 3, (9, 10), 14), ("labirinto-leste", "goblin", 1235, 3560, 60, 3, (8, 10), 14), ("labirinto-fundo", "slime", 895, 3790, 50, 3, (8, 10), 12),
    ("celeiro", "goblin", 3800, 3160, 140, 5, (9, 10), 12), ("celeiro-bruto", "goblin-brute", 3960, 3100, 90, 2, (10, 11), 24),
    ("carrocas", "bandit", 4300, 3580, 150, 4, (10, 12), 14), ("carrocas-escudo", "bandit-shield", 4480, 3440, 90, 2, (11, 12), 18), ("carrocas-arco", "bandit-archer", 4540, 3650, 90, 2, (10, 12), 16),
    ("aldeia", "goblin", 1240, 2140, 140, 5, (9, 11), 12), ("aldeia-bruto", "goblin-brute", 1120, 2040, 90, 2, (10, 12), 24),
    ("mata", "wolf", 860, 2380, 130, 4, (9, 11), 14), ("toca-lobos", "wolf", 640, 2450, 110, 4, (10, 12), 16), ("toca", "wolf-alpha", 500, 2290, 70, 1, (12, 12), 300),
    ("covil", "bandit", 4380, 2420, 140, 5, (11, 13), 14), ("covil-arco", "bandit-archer", 4580, 2520, 110, 3, (11, 13), 16), ("covil-escudo", "bandit-shield", 4300, 2280, 90, 2, (12, 13), 18), ("covil-chefe", "bandit-collector", 4640, 2280, 60, 1, (14, 14), 300),
    ("cacada", "bandit-archer", 640, 1530, 130, 3, (12, 14), 16), ("cacada-lobos", "wolf-black", 760, 1650, 100, 2, (12, 14), 20),
    ("lago", "slime-spitter", 1440, 1400, 120, 4, (11, 13), 16), ("lago-geleia", "slime", 1720, 1400, 110, 4, (11, 12), 12), ("lago-norte", "slime-spitter", 1560, 850, 110, 3, (12, 14), 16),
    ("pedras", "wolf-black", 2480, 1370, 130, 4, (13, 14), 20), ("pedras-leste", "wolf", 2740, 1280, 100, 3, (12, 13), 14),
    ("serraria", "goblin", 3420, 1660, 140, 5, (11, 13), 12), ("serraria-bruto", "goblin-brute", 3640, 1560, 100, 3, (12, 13), 24),
    ("mirante", "bandit", 4620, 1420, 130, 4, (13, 15), 14), ("mirante-arco", "bandit-archer", 4760, 1300, 90, 3, (13, 15), 16),
    ("garganta", "wolf-black", 4800, 960, 100, 3, (14, 15), 20), ("cristais", "slime-spitter", 4760, 440, 110, 4, (14, 16), 16),
    ("barreira", "bandit", 2700, 480, 120, 3, (13, 15), 14), ("barreira-escudo", "bandit-shield", 2480, 800, 100, 2, (13, 15), 18),
    ("tocaia", "wolf-black", 3070, 800, 120, 3, (13, 15), 20), ("vereda", "wolf", 640, 1130, 110, 3, (12, 14), 14), ("vesna-arcos", "bandit-archer", 820, 660, 120, 4, (14, 16), 16), ("vesna-lobos", "wolf-black", 560, 760, 110, 3, (14, 16), 20), ("cacadora", "bandit-huntress", 560, 480, 70, 1, (16, 16), 300),
]
# quem anda solto em cada canto: vale a região de centro mais próximo
REGIOES = [
    (2560, 3750, []),
    (1750, 3650, [("boar", 2, (7, 8)), ("slime", 3, (7, 9))]),
    (3350, 3650, [("slime", 3, (7, 9)), ("boar", 2, (7, 9)), ("goblin", 2, (8, 9))]),
    (2100, 2800, [("boar", 2, (7, 9)), ("goblin", 2, (8, 9))]),
    (3000, 2800, [("boar", 2, (7, 9)), ("slime", 3, (7, 9))]),
    (2550, 2100, [("goblin", 3, (8, 10)), ("boar", 2, (8, 10))]),
    (1900, 2200, [("boar", 2, (8, 10)), ("goblin", 3, (8, 10))]),
    (1000, 2900, [("goblin", 2, (8, 10)), ("wolf", 2, (9, 11))]),
    (4200, 3200, [("bandit", 2, (10, 12)), ("goblin", 3, (9, 11))]),
    (4700, 3750, [("bandit", 2, (10, 12)), ("wolf", 2, (10, 12))]),
    (3900, 2500, [("bandit", 2, (10, 12)), ("boar", 2, (9, 11))]),
    (700, 1950, [("wolf", 3, (10, 12)), ("wolf", 2, (11, 13))]),
    (1400, 1700, [("wolf", 3, (10, 12)), ("goblin-brute", 1, (11, 13))]),
    (2100, 1700, [("wolf", 2, (10, 12)), ("goblin", 3, (10, 12))]),
    (3000, 1500, [("goblin", 3, (11, 13)), ("wolf-black", 1, (12, 13))]),
    (4500, 2000, [("bandit", 2, (12, 14)), ("bandit-archer", 1, (12, 14))]),
    (1100, 1100, [("wolf-black", 2, (13, 15)), ("slime-spitter", 2, (12, 14))]),
    (900, 300, [("wolf-black", 2, (14, 16)), ("bandit-archer", 2, (14, 15))]),
    (2000, 500, [("wolf-black", 2, (13, 15)), ("bandit", 2, (13, 15))]),
    (3200, 700, [("bandit", 2, (13, 15)), ("bandit-shield", 1, (13, 15)), ("wolf-black", 2, (13, 15))]),
    (4300, 1000, [("wolf-black", 2, (14, 16)), ("bandit", 2, (14, 16))]),
]
MORADORES = [("rowan", 2690, 3640, 180)]
PAPEIS = [("d-cacador", 720, 2220), ("d-ordens", 4560, 2200)]
PASSAGENS = [("sul", 2510, 4066, 100, 30, "greenfall-01", "norte", (2560, 4010)), ("norte", 2350, 0, 100, 30, "greenfall-04", "sul", (2400, 86)),
             ("gruta", 4308, 402, 44, 22, "greenfall-03", "saida", (4330, 482))]
MARCOS = [("marco-posto", "Marco do Posto", 2870, 3600), ("marco-aldeia", "Marco da Aldeia", 1530, 2420), ("marco-leste", "Marco das Cercas", 3680, 2330), ("marco-norte", "Marco da Estrada do Forte", 2200, 300), ("marco-serra", "Marco da Serra", 3720, 960)]
LUGARES = [
    ("posto", "Posto da Estrada", 2560, 3660, 190), ("campos", "Campos Dourados", 2560, 2690, 420), ("moinho", "Moinho das Quatro Pás", 1240, 3000, 250), ("labirinto", "Labirinto de Trigo", 895, 3550, 330),
    ("celeiro", "Celeiro Queimado", 3800, 3060, 240), ("carrocas", "Cemitério de Carroças", 4330, 3550, 280), ("aldeia", "Aldeia de Vau Seco", 1300, 2130, 280), ("toca", "Toca do Presa-Cinza", 560, 2330, 220),
    ("covil", "Covil do Selo Rubro", 4460, 2380, 270), ("cacada", "Acampamento de Caça", 640, 1560, 210), ("lago", "Lago das Bétulas", 1560, 1130, 320), ("pedras", "Roda dos Menires", 2520, 1330, 200),
    ("serraria", "Serraria Parada", 3480, 1600, 250), ("mirante", "Mirante da Serra", 4660, 1390, 220), ("boca", "Boca da Gruta", 4330, 560, 230), ("cacadora", "Bosque das Flechas", 640, 580, 300),
]


# ------------------------------------------------------------------ lavoura
def cerca(s, x0, y0, x1, y1, quebra=0):
    """Cerca reta com um vão largo no meio; uma tábua ou outra está caída."""
    deitada = y0 == y1
    a, b = (x0, x1) if deitada else (y0, y1)
    n = int((b - a) // 66)
    for i in range(n):
        c = a + (b - a - n * 66) / 2 + 33 + i * 66
        if abs(c - (a + b) / 2) < 99:
            continue
        if deitada:
            s.por("cerca2" if (i + quebra) % 4 == 1 else "cerca1", c, y0)
        else:
            s.por("cerca_v", x0, c + 32)


def lavoura(s):
    r = rng(52)
    for k, (x0, y0, x1, y1, tipo, lados) in enumerate(ROCAS):
        s.marca((x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2)  # nada mais cresce no meio
        if tipo == "trigo":
            ys = int((y1 - y0 - 20) // 18)
            for j in range(ys + 1):
                y, n = y0 + 24 + j * 18, int((x1 - x0) // 100)
                for i in range(n):
                    s.por(f"m2_trigal{1 + (i + j * 2) % 3}", x0 + (x1 - x0) * (i + 0.5) / n + r.uniform(-7, 7), y)
        elif tipo in ("restolho", "arado"):
            nx, ny = round((x1 - x0) / 126), round((y1 - y0) / 64)
            for j in range(ny):
                for i in range(nx):
                    s.por(f"m2_{tipo}{1 + (i + j) % (3 if tipo == 'restolho' else 2)}", x0 + (x1 - x0) * (i + 0.5) / nx, y0 + (y1 - y0) * (j + 0.5) / ny)
        else:
            for j in range(3):
                for i in range(3):
                    if (i, j) != (1, 1):
                        s.por(f"m2_aboboras{1 + (i + j) % 2}", x0 + 40 + i * (x1 - x0 - 80) / 2, y0 + 40 + j * (y1 - y0 - 60) / 2)
        if "N" in lados:
            cerca(s, x0 - 14, y0 - 14, x1 + 14, y0 - 14, k)
        if "S" in lados:
            cerca(s, x0 - 14, y1 + 24, x1 + 14, y1 + 24, k)
        if "O" in lados:
            cerca(s, x0 - 24, y0, x0 - 24, y1)
        if "L" in lados:
            cerca(s, x1 + 24, y0, x1 + 24, y1)


def labirinto(s):
    """Paredes de trigo alto. Casas 0 a 4 por 0 a 3; a sala do meio junta quatro delas. Não há beco: toda volta liga em outra."""
    x0, y0, lx, ly = LAB
    deitadas = [(i, 0) for i in (0, 2, 3, 4)] + [(i, 4) for i in range(5)] + [(1, 1), (2, 1), (2, 3), (3, 3)]  # (casa, linha)
    em_pe = [(0, j) for j in range(4)] + [(5, j) for j in range(3)] + [(1, 2), (2, 1), (4, 1), (4, 2)]  # (linha, casa)
    postos = set()
    for i, j in deitadas:
        for k in range(4):
            postos.add((round(x0 + i * lx + k * lx / 3), round(y0 + j * ly)))
    for i, j in em_pe:
        for k in range(6):
            postos.add((round(x0 + i * lx), round(y0 + j * ly + k * ly / 5)))
    for x, y in sorted(postos, key=lambda p: p[1]):
        s.por("m2_seto", x, y + 15)
    s.marca(x0 + 2.5 * lx, y0 + 2 * ly, 2.5 * lx, 2 * ly)
    for nome, x, y in (("espantalho", x0 + 3.0 * lx, y0 + 1.35 * ly), ("m2_carroca1", x0 + 3.1 * lx, y0 + 2.72 * ly), ("m2_meda", x0 + 2.4 * lx, y0 + 1.45 * ly), ("espantalho", x0 + 1.5 * lx - 90, y0 - 60), ("placa", x0 + 5 * lx + 70, y0 + 3.1 * ly)):
        s.por(nome, x, y)


# ------------------------------------------------------------------ mata e serra
def outono(s):
    """Copas vermelhas e douradas no meio da mata; as verdes que faltam o gerador planta depois."""
    r, postos = rng(88), Postos(110)
    mata, rio, zona = s.c["mata"], s.c["rio"], s.c["zona"]
    H, W = mata.shape
    for _ in range(26000):
        x, y = int(r.integers(0, W)), int(r.integers(30, H))
        if mata[y, x] < 16 or rio[y, x] < 30 or zona[y, x] or s.ocup[y, x] or any(math.hypot(x - a, (y - b) * 1.25) < 118 for a, b, _q in postos.perto(x, y)):
            continue
        nome = ("m2_bordo2", "m2_bordo3", "m2_dourado", "m2_rubro")[int(r.choice(4, p=(0.26, 0.26, 0.20, 0.28)))]
        if s.cobre_aberto(nome, x, y) > 0.18:
            continue
        postos.por(x, y)
        s.por(nome, x, y)


def serra(s):
    zona, feitos = s.c["zona"], []
    beira = zona ^ np.roll(zona, 1, 1) | zona ^ np.roll(zona, 1, 0)
    beira[0], beira[:, 0] = False, False
    for y, x in np.argwhere(beira & (s.c["mata"] < 14)):  # onde a relva encontra a rocha não se vê linha reta
        if s.em("cam", x, y) > 26 and all(math.hypot(x - a, y - b) > 24 for a, b in feitos):
            feitos.append((x, y))
            s.por(f"m2_cascalho{1 + len(feitos) % 2}", x - 14 if zona[y, min(x + 6, zona.shape[1] - 1)] else x, y + 10 * (len(feitos) % 3 - 1))
    s.espalhar(["muda2"], 26, -30, -12, 170)
    s.espalhar(["rocha1", "rocha2", "rocha3", "rocha1", "pedra2"], 60, -46, -12, 90)
    s.espalhar(["capim1", "capim2", "capim4", "samambaia1", "capim5"], 240, -200, -8, 36)


def povoar(s):
    lavoura(s)
    labirinto(s)
    outono(s)
    # posto do Rowan
    for nome, x, y in (("tenda2", 2760, 3560), ("fogueira", 2700, 3730), ("tronco", 2640, 3790), ("cavalete", 2800, 3680), ("caixote1", 2400, 3570), ("barril", 2430, 3560), ("saco", 2380, 3590), ("m2_carroca2", 2380, 3700),
                       ("lampiao", 2490, 3590), ("lampiao", 2630, 3860), ("placa", 2640, 3460), ("estandarte", 2490, 3850)):
        s.por(nome, x, y)
    # encruzilhada dos Campos Dourados
    for nome, x, y in (("m2_celeiro", 2790, 2010), ("placa", 2620, 2640), ("lampiao", 2500, 2640), ("espantalho", 2400, 2300), ("espantalho", 3180, 2220), ("espantalho", 1950, 2850), ("espantalho", 2870, 2860), ("espantalho", 2860, 3140),
                       ("m2_feno", 2300, 2180), ("m2_feno", 2344, 2196), ("m2_meda", 2440, 2560), ("m2_meda", 1800, 2440), ("m2_feno", 2110, 2560), ("m2_feno", 2130, 2830), ("m2_feno", 2172, 2846), ("m2_feno", 2400, 2950),
                       ("m2_carroca1", 2340, 2330), ("m2_carroca1", 3290, 2310), ("m2_carroca1", 1780, 3310), ("m2_carroca1", 2980, 3340), ("carvalho2", 2960, 2020), ("m2_dourado", 2205, 2652), ("m2_bordo2", 3440, 2420),
                       ("m2_dourado", 1700, 3270), ("m2_bordo2", 2020, 2060), ("m2_dourado", 3140, 3040), ("barril", 2895, 2020), ("caixote1", 2690, 2020), ("toco", 3420, 3060)):
        s.por(nome, x, y)
    # moinho
    for nome, x, y in (("m2_moinho", 1200, 2900), ("m2_carroca1", 1400, 2920), ("saco", 1290, 2905), ("saco", 1306, 2915), ("saco", 1280, 2922), ("barril", 1100, 2900), ("m2_feno", 1030, 3100), ("m2_meda", 1076, 3116), ("m2_roda", 1420, 3150),
                       ("m2_dourado", 1500, 2860), ("totem", 960, 3040), ("tenda1", 1480, 3200)):
        s.por(nome, x, y)
    # celeiro queimado
    for nome, x, y in (("m2_celeiro_queimado", 3800, 2990), ("ossos", 3680, 3060), ("m2_carroca3", 3980, 3000), ("tenda1", 4060, 3210), ("totem", 3650, 3180), ("totem", 4090, 3110), ("fogueira", 3910, 3240), ("cerca2", 3620, 2960), ("cerca2", 3560, 3200), ("barril", 3920, 2990), ("toco", 3690, 2920)):
        s.por(nome, x, y)
    # cemitério de carroças: cascos em volta de um pátio livre
    for nome, x, y in (("m2_carroca3", 4120, 3400), ("m2_carroca2", 4290, 3360), ("m2_carroca3", 4690, 3400), ("m2_carroca1", 4660, 3540), ("m2_carroca3", 4600, 3760), ("m2_carroca2", 4370, 3780), ("m2_carroca3", 4120, 3720), ("m2_roda", 4240, 3480), ("m2_roda", 4460, 3560),
                       ("m2_roda", 4350, 3680), ("m2_roda", 4500, 3500), ("ossos", 4230, 3660), ("caixote1", 4400, 3370), ("caixote2", 4426, 3380), ("saco", 4210, 3380), ("m2_tenda", 4570, 3310), ("fogueira", 4570, 3440), ("barril", 4650, 3300), ("m2_barreira", 4060, 3580)):
        s.por(nome, x, y)
    # aldeia de Vau Seco: ruas vazias, poço no largo
    for nome, x, y in (("m2_ruina1", 1130, 1960), ("m2_ruina2", 1420, 1960), ("m2_ruina2", 1080, 2300), ("m2_ruina1", 1590, 2110), ("poco", 1200, 2080), ("m2_carroca3", 1420, 2290), ("caixote1", 1240, 1970), ("barril", 1530, 1970), ("ossos", 1330, 2200),
                       ("totem", 990, 2090), ("fogueira", 1240, 2240), ("lampiao", 1310, 1960), ("muro2", 960, 2180)):
        s.por(nome, x, y)
    # toca
    anel(s, ["rochedo2", "rochedo1", "rochedo2", "rochedo1", "rochedo2"], 560, 2330, 265, 200, 120, 262)
    for nome, x, y in (("ossos", 450, 2370), ("ossos", 590, 2220), ("ossos", 640, 2360), ("ossos", 520, 2480), ("tronco", 760, 2500), ("toco", 700, 2200), ("m2_tenda", 790, 2170), ("pedra5", 850, 2210), ("m2_armadilha", 660, 2270)):
        s.por(nome, x, y)
    # covil
    for nome, x, y in (("tenda1", 4330, 2160), ("tenda2", 4480, 2140), ("m2_tenda", 4750, 2180), ("fogueira", 4430, 2230), ("palicada", 4160, 2330), ("palicada", 4160, 2540), ("m2_estacas", 4250, 2640), ("m2_estacas", 4640, 2640), ("caixote1", 4230, 2160), ("caixote2", 4256, 2170),
                       ("barril", 4210, 2176), ("cavalete", 4750, 2430), ("estandarte", 4400, 2150), ("estandarte", 4830, 2210), ("tronco", 4390, 2560), ("m2_carroca2", 4760, 2560), ("m2_barreira", 4080, 2350)):
        s.por(nome, x, y)
    # acampamento de caça
    for nome, x, y in (("tenda1", 520, 1430), ("tenda2", 770, 1395), ("m2_varal", 890, 1480), ("m2_varal", 450, 1540), ("fogueira", 560, 1500), ("m2_alvo", 450, 1650), ("ossos", 560, 1660), ("tronco", 700, 1720), ("m2_armadilha", 860, 1600), ("m2_armadilha", 640, 1750), ("barril", 850, 1395)):
        s.por(nome, x, y)
    # bosque das flechas, de Vesna: plataformas nas pontas, estacas e armadilhas entre elas
    for nome, x, y in (("m2_plataforma", 330, 480), ("m2_plataforma", 640, 360), ("m2_plataforma", 960, 520), ("m2_plataforma", 420, 860), ("m2_tenda", 490, 380), ("m2_varal", 800, 400), ("m2_alvo", 880, 820), ("m2_alvo", 940, 840), ("m2_estacas", 760, 820), ("m2_estacas", 560, 880), ("m2_estacas", 1010, 660),
                       ("m2_armadilha", 700, 700), ("m2_armadilha", 860, 740), ("m2_armadilha", 450, 640), ("m2_armadilha", 720, 500), ("ossos", 380, 600), ("estandarte", 560, 360), ("cavalete", 400, 420), ("fogueira", 720, 430)):
        s.por(nome, x, y)
    # lago das bétulas
    for nome, x, y in (("betula1", 1220, 1300), ("betula2", 1260, 1390), ("betula3", 1880, 1300), ("betula1", 1950, 960), ("betula2", 1300, 940), ("betula3", 1400, 900), ("betula1", 1720, 920), ("betula2", 1160, 1000), ("betula3", 1650, 1350), ("tenda1", 1880, 1520), ("tronco", 1560, 1500), ("toco", 1250, 1420), ("pedra3", 1800, 860), ("tronco", 1180, 1180), ("placa", 1380, 1470)):
        s.por(nome, x, y)
    # roda dos menires
    anel(s, ["m2_menir1", "m2_menir2", "m2_menir3", "m2_menir1", "m2_menir_caido", "m2_menir3", "m2_menir2", "m2_menir1"], 2520, 1330, 212, 158, 0, 360)
    s.por("obelisco", 2520, 1326)
    # serraria
    for nome, x, y in (("m2_serra", 3440, 1500), ("m2_toras", 3270, 1480), ("m2_toras", 3670, 1430), ("m2_toras", 3250, 1760), ("m2_toras", 3740, 1690), ("casa2", 3830, 1480), ("toco", 3330, 1800), ("toco", 3540, 1820), ("toco", 3600, 1770), ("tronco", 3160, 1570), ("tronco", 3480, 1430), ("totem", 3370, 1420), ("tenda1", 3660, 1800)):
        s.por(nome, x, y)
    # barreira do norte: pedágio do bando na estrada do forte
    for nome, x, y in (("m2_barreira", 2310, 640), ("m2_barreira", 2590, 640), ("m2_tenda", 2680, 330), ("m2_plataforma", 2560, 290), ("lampiao", 2480, 180), ("placa", 2320, 200), ("estandarte", 2620, 360), ("caixote1", 2760, 350), ("fogueira", 2720, 390)):
        s.por(nome, x, y)
    # clareira da tocaia, entre a estrada do forte e a serra
    for nome, x, y in (("ossos", 2960, 720), ("ossos", 3180, 860), ("tronco", 3240, 760), ("rochedo2", 2850, 800), ("m2_carroca3", 3180, 660), ("toco", 2940, 930), ("m2_menir2", 2900, 640)):
        s.por(nome, x, y)
    # vereda dos lobos, no caminho de Vesna
    for nome, x, y in (("m2_estacas", 530, 1010), ("m2_armadilha", 560, 1180), ("ossos", 740, 1200), ("rochedo2", 500, 1080), ("tronco", 790, 1180)):
        s.por(nome, x, y)
    # boca da gruta
    for nome, x, y in (("boca_gruta", 4330, 410), ("lampiao", 4250, 500), ("lampiao", 4420, 500), ("caixote2", 4460, 480), ("caixote1", 4490, 470), ("cristal2", 4170, 520), ("cristal1", 4560, 560), ("m2_roda", 4240, 640), ("placa", 4200, 700)):
        s.por(nome, x, y)
    # cristais e garganta
    for nome, x, y in (("cristal1", 4640, 330), ("cristal2", 4720, 300), ("cristal1", 4860, 320), ("cristal3", 4900, 440), ("cristal2", 4680, 530), ("pinheiro2", 4560, 470), ("pinheiro1", 4100, 480), ("pinheiro2", 4920, 1310), ("cristal3", 4900, 900), ("ossos", 4740, 1000), ("ossos", 4850, 880)):
        s.por(nome, x, y)
    # mirante
    for nome, x, y in (("m2_plataforma", 4480, 1290), ("m2_plataforma", 4860, 1420), ("m2_tenda", 4640, 1230), ("fogueira", 4680, 1290), ("m2_estacas", 4500, 1560), ("m2_estacas", 4770, 1570), ("estandarte", 4730, 1220), ("caixote1", 4570, 1240), ("cavalete", 4410, 1340)):
        s.por(nome, x, y)
    serra(s)
    # à beira das estradas
    for nome, x, y in (("placa", 2690, 1830), ("lampiao", 2620, 1980), ("m2_carroca3", 2700, 1880), ("placa", 3560, 1720), ("muro2", 2330, 960), ("coluna1", 2560, 940), ("lampiao", 2400, 760), ("placa", 1500, 2540), ("placa", 3560, 2610)):
        s.por(nome, x, y)
