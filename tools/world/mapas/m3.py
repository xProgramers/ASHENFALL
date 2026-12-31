"""Gruta da Nascente: a mina abandonada, o rio que corre no escuro e, lá no fundo, o lago de onde a água do vale sai. Níveis 10 a 18.

O rio nasce no lago, ao norte, e some no sumidouro, ao sul: quem se perde acha o caminho por ele. As duas margens são livres e quatro pontes as ligam.
A oeste fica a mina (trilhos, escoras, lanternas); no meio, os cristais; a leste, os cogumelos e a vila goblin. O Coração de Cristal mora no canto nordeste, fora de qualquer passagem."""
import math

import numpy as np

from util import rng

ID, NOME, AMBIENTE = "greenfall-03", "Gruta da Nascente", "gruta"
COLS, LINS = 136, 124
INICIO = (620, 3720)
LAGOS = [(3020, 530, 320, 122), (2250, 3490, 180, 84), (480, 1900, 92, 50), (740, 2070, 84, 46), (640, 1780, 66, 36)]
RIACHO = [(2790, 560), (2700, 720), (2600, 900), (2500, 1180), (2420, 1480), (2340, 1880), (2300, 2250), (2370, 2600), (2330, 2900), (2250, 3200), (2250, 3460)]
PONTES = [(2600, 900), (2420, 1480), (2300, 2250), (2330, 2900)]
T = 40  # meia largura das galerias: corredor de uns 170 px
CAMINHOS = {
    "entrada": ([(620, 4020), (620, 3880), (620, 3740), (620, 3600)], T),
    "galeria": ([(620, 3600), (820, 3500), (1060, 3410), (1350, 3370), (1620, 3380)], T),
    "sumidouro": ([(1620, 3380), (1790, 3450), (1960, 3480)], T),
    "elevador": ([(560, 3560), (420, 3320), (510, 3060), (660, 2880)], T),
    "atalho-mina": ([(760, 2880), (980, 2960), (1170, 3130), (1290, 3300)], T),
    "desabamento": ([(1420, 3300), (1540, 3060), (1440, 2860), (1450, 2660)], T),
    "travessa": ([(800, 2760), (1000, 2640), (1200, 2590), (1450, 2620)], T),
    "ponte-velha": ([(1500, 2640), (1720, 2790), (1930, 2890), (2150, 2900), (2330, 2900), (2510, 2900), (2690, 2960), (2900, 3120)], T),
    "pocos": ([(620, 2700), (470, 2500), (500, 2290), (600, 2120)], T),
    "musgo": ([(700, 1960), (900, 2050), (1120, 1960), (1400, 1880)], T),
    "veio": ([(1500, 2540), (1640, 2320), (1560, 2110), (1500, 1960)], T),
    "ponte-funda": ([(1640, 1910), (1840, 2090), (1990, 2220), (2140, 2250), (2300, 2250), (2460, 2250), (2700, 2250), (3000, 2300)], T),
    "colunas": ([(560, 1760), (410, 1580), (500, 1320), (660, 1120)], T),
    "atalho-frio": ([(1360, 1760), (1200, 1530), (1070, 1270), (860, 1080)], T),
    "pouso": ([(1580, 1740), (1750, 1570), (1980, 1480), (2230, 1480), (2420, 1480), (2600, 1480), (2900, 1450), (3240, 1430), (3560, 1620), (3820, 1780)], T),
    "ninhada": ([(820, 960), (1050, 830), (1400, 810), (1700, 720)], T),
    "descida": ([(1820, 780), (1920, 1000), (1840, 1240), (1850, 1500)], T),
    "norte": ([(1900, 680), (2120, 500), (2380, 400), (2640, 340), (3000, 320), (3360, 380)], T),
    "ponte-nova": ([(1920, 1000), (2170, 940), (2430, 900), (2600, 900), (2770, 900), (3000, 880)], T),
    "cogumelos": ([(2480, 3500), (2720, 3440), (2920, 3340), (3080, 3260)], T),
    "contrabando": ([(3240, 3330), (3460, 3470), (3660, 3500), (3840, 3500)], T),
    "deposito": ([(3900, 3420), (3980, 3220), (3860, 3040), (3700, 2960)], T),
    "brasa": ([(3240, 3160), (3420, 3010), (3680, 2960)], T),
    "vila-sul": ([(3640, 2930), (3480, 2760), (3380, 2560), (3300, 2400)], T),
    "vila-oeste": ([(3080, 2420), (2900, 2640), (2960, 2880), (3040, 3100)], T),
    "toca": ([(3740, 2920), (3850, 2820), (3920, 2700)], T),
    "ladeira": ([(3980, 2560), (4120, 2330), (4040, 2090), (3920, 1900)], T),
    "vila-norte": ([(3420, 2220), (3580, 2040), (3780, 1880)], T),
    "coracao": ([(3960, 1720), (4140, 1570), (4110, 1370), (3980, 1180)], T),
    "fresta": ([(3960, 860), (3980, 660), (3780, 520), (3520, 520)], T),
    "margem": ([(3300, 820), (3390, 1000), (3270, 1200), (3240, 1430)], T),
}
SALOES = {
    "boca": (620, 3600, 330, 230), "galeria": (1350, 3370, 440, 235), "elevador": (720, 2790, 340, 250), "desabamento": (1450, 2600, 330, 215), "sumidouro": (2250, 3440, 420, 330),
    "cogumelos": (3070, 3250, 460, 300), "contrabando": (3860, 3500, 320, 230), "brasa": (3690, 2960, 190, 150), "cristais": (1500, 1850, 470, 300), "pocos": (610, 1950, 350, 330),
    "vila": (3280, 2310, 540, 330), "toca": (3950, 2650, 270, 250), "colunas": (720, 1000, 400, 300), "ninhada": (1800, 700, 400, 240), "lago": (3040, 620, 600, 430), "fundo": (3890, 1800, 330, 235),
    "coracao": (3930, 1030, 300, 290), "pouso": (1990, 1470, 200, 150), "ponte": (1950, 2890, 190, 140),
}
# as margens do rio: chão livre dos dois lados, do lago ao sumidouro
MARGENS = [(x0 + (x1 - x0) * k / 3, y0 + (y1 - y0) * k / 3, 262, 170) for (x0, y0), (x1, y1) in zip(RIACHO[1:-1], RIACHO[2:]) for k in range(3)]
ABERTOS = [*SALOES.values(), *MARGENS]
SALAS = []
ZONA = ("rocha", 0, 0, 1e9, 1e9)
SAIDAS = [(620, 3968)]
BORDO, SOIS = 0, ()
INIMIGOS = [
    # a mina, 10 a 13
    ("entrada", "slime", 1010, 3420, 80, 3, (10, 11), 18), ("galeria", "slime", 1260, 3400, 110, 4, (10, 11), 18), ("galeria-funda", "slime", 1570, 3340, 110, 4, (10, 12), 18), ("galeria-cuspe", "slime-spitter", 1420, 3250, 80, 1, (11, 12), 22),
    ("ladeira-mina", "slime", 450, 3190, 80, 3, (10, 11), 18), ("elevador", "goblin", 600, 2740, 110, 3, (11, 12), 20), ("elevador-sul", "goblin", 860, 2860, 100, 3, (11, 12), 20), ("elevador-geleia", "slime", 760, 2620, 80, 2, (11, 12), 18),
    ("atalho", "slime", 1080, 3040, 70, 2, (10, 12), 18), ("poeira", "slime", 1510, 3010, 70, 2, (11, 12), 18), ("desabamento", "goblin", 1350, 2580, 110, 3, (11, 13), 20), ("desabamento-geleia", "slime", 1600, 2560, 100, 3, (11, 12), 18),
    ("sumidouro", "slime", 2010, 3420, 100, 4, (11, 13), 18), ("sumidouro-cuspe", "slime-spitter", 2480, 3390, 90, 2, (12, 13), 22), ("sumidouro-sul", "slime", 2260, 3680, 80, 3, (12, 13), 18),
    # poços, colunas e cristais, 12 a 15
    ("descida-musgo", "slime", 470, 2430, 70, 3, (11, 13), 18), ("pocos", "slime", 660, 1920, 100, 4, (12, 13), 18), ("pocos-cuspe", "slime-spitter", 780, 1820, 90, 2, (12, 14), 22), ("pocos-sul", "slime", 540, 2090, 90, 3, (12, 13), 18),
    ("veio", "goblin", 1620, 2290, 70, 3, (12, 13), 20), ("cristais", "slime-spitter", 1250, 1850, 110, 3, (13, 14), 22), ("cristais-geleia", "slime", 1500, 1770, 120, 4, (13, 14), 18), ("cristais-leste", "slime-spitter", 1720, 1900, 100, 2, (13, 14), 22),
    ("cristais-sul", "slime", 1460, 2010, 100, 3, (12, 14), 18), ("frio", "wolf-black", 1130, 1400, 70, 2, (13, 14), 22), ("passo-frio", "slime", 440, 1500, 70, 3, (13, 14), 18), ("colunas", "wolf-black", 560, 960, 110, 3, (13, 15), 22),
    ("colunas-leste", "wolf-black", 880, 1040, 110, 3, (14, 15), 22), ("colunas-norte", "goblin-brute", 740, 850, 80, 1, (14, 15), 26), ("quebrada", "goblin", 1240, 810, 80, 3, (14, 15), 20),
    # as margens do rio
    ("margem-sul", "slime", 2100, 3140, 70, 2, (12, 13), 18), ("margem-cogumelo", "slime-spitter", 2420, 3120, 70, 2, (12, 13), 22), ("margem-meio", "slime", 2200, 2560, 70, 3, (12, 13), 18), ("margem-leste", "goblin", 2540, 2560, 80, 3, (13, 14), 20),
    ("margem-cristal", "slime", 2170, 1880, 80, 3, (13, 14), 18), ("margem-vila", "goblin", 2510, 1900, 80, 3, (14, 15), 20), ("margem-fria", "wolf-black", 2670, 1230, 80, 2, (15, 16), 22), ("margem-norte", "slime", 2320, 1110, 80, 3, (14, 15), 18),
    # leste: cogumelos, contrabando, vila, toca, 12 a 16
    ("cogumelos", "slime", 3050, 3380, 120, 4, (12, 14), 18), ("cogumelos-cuspe", "slime-spitter", 2830, 3240, 100, 3, (12, 14), 22), ("cogumelos-leste", "goblin", 3290, 3200, 100, 3, (13, 14), 20),
    ("contrabando", "bandit", 3780, 3560, 110, 4, (13, 14), 22), ("contrabando-arco", "bandit-archer", 4000, 3480, 90, 2, (13, 14), 24), ("trilha-vila", "goblin", 2920, 2720, 70, 2, (13, 14), 20),
    ("vila", "goblin", 3010, 2270, 110, 4, (14, 15), 20), ("vila-sul", "goblin", 3330, 2470, 110, 4, (14, 15), 20), ("vila-brutos", "goblin-brute", 3290, 2210, 90, 2, (14, 15), 26), ("vila-leste", "goblin", 3600, 2320, 110, 4, (14, 15), 20),
    ("toca", "wolf-black", 3880, 2610, 90, 3, (15, 16), 22), ("toca-funda", "wolf-black", 4050, 2700, 90, 3, (15, 16), 22), ("ladeira", "wolf-black", 4090, 2240, 70, 2, (15, 16), 22),
    # o fundo, 14 a 18
    ("ninhada", "slime", 1640, 690, 110, 4, (14, 16), 18), ("ninhada-cuspe", "slime-spitter", 1930, 660, 100, 3, (15, 16), 22), ("praia", "slime", 2420, 420, 80, 3, (15, 16), 18), ("passagem-leste", "goblin-brute", 3010, 1440, 80, 2, (15, 16), 26),
    ("lago", "slime-mother", 3110, 830, 70, 1, (15, 15), 360), ("lago-geleia", "slime", 3450, 680, 100, 4, (15, 16), 18), ("lago-margem", "slime-spitter", 3340, 1060, 80, 2, (15, 16), 22), ("lago-norte", "slime", 3180, 330, 70, 2, (15, 16), 18),
    ("fundo", "bandit", 3780, 1770, 110, 4, (16, 17), 22), ("fundo-arco", "bandit-archer", 4000, 1860, 90, 3, (16, 17), 24), ("curva", "wolf-black", 4120, 1450, 70, 3, (16, 18), 22),
    ("coracao", "crystal-heart", 3920, 1010, 60, 1, (17, 17), 300), ("coracao-cuspe", "slime-spitter", 3780, 1140, 80, 2, (17, 18), 24), ("coracao-geleia", "slime", 4070, 860, 80, 3, (16, 18), 20), ("fresta", "slime", 3790, 530, 70, 3, (16, 17), 18),
]
REGIOES, MORADORES = [], []
PAPEIS = [("d-mineiro", 1180, 3270)]
PASSAGENS = [("saida", 570, 3938, 100, 30, "greenfall-02", "gruta", (620, 3860))]
MARCOS = [("marco-mina", "Boca da Mina", 770, 3650), ("marco-ponte", "Ponte Velha", 1930, 2828), ("marco-brasa", "Brasa dos Contrabandistas", 3690, 2900), ("marco-pouso", "Pouso do Mineiro", 1990, 1430)]
LUGARES = [
    ("galeria", "Galeria dos Mineiros", 1350, 3370, 330), ("cristais", "Salão dos Cristais", 1500, 1850, 360), ("lago", "A Nascente", 3080, 760, 420), ("elevador", "Elevador Quebrado", 720, 2790, 270), ("desabamento", "O Desabamento", 1450, 2600, 240),
    ("sumidouro", "Sumidouro", 2250, 3400, 320), ("cogumelos", "Bosque de Cogumelos", 3070, 3250, 360), ("contrabando", "Depósito do Contrabando", 3860, 3500, 250), ("vila", "Vila no Escuro", 3280, 2310, 400), ("toca", "Toca dos Lobos Negros", 3950, 2650, 210),
    ("pocos", "Poços de Musgo", 610, 1950, 280), ("colunas", "Salão das Colunas", 720, 1000, 320), ("ninhada", "A Ninhada", 1800, 700, 300), ("fundo", "Veio Fundo", 3890, 1800, 250), ("coracao", "Sala do Coração", 3930, 1030, 260),
]


def _curva(nomes):
    """Emenda caminhos numa linha só. (tracado importa este módulo: só dá para chamar de volta aqui dentro.)"""
    from tracado import curva
    return np.concatenate([curva(CAMINHOS[n][0]) for n in nomes])


def trilhos(s, pontos, de=0.0, ate=1.0, falhas=0.06):
    """Deita trilhos ao longo de uma linha, uma peça a cada 50 px."""
    from tracado import curva
    r, c = rng(int(pontos[0][0])), curva(pontos)
    for k in range(int(len(c) * de), int(len(c) * ate) - 13, 25):
        (x0, y0), (x, y), (x1, y1) = c[max(0, k - 12)], c[k], c[k + 12]
        if r.uniform() > falhas:
            g = round(math.degrees(math.atan2(y1 - y0, x1 - x0)) / 15) % 12
            s.por(f"m3_trilho{g}", x, y)


def beira(s, nomes, pecas, cada, desvio=80, semente=1):
    """Peças ao pé da parede ao longo dos caminhos, ora de um lado, ora do outro."""
    r = rng(semente)
    for nome in nomes:
        c, lado = _curva([nome]), 1
        for k in range(int(cada / 4), len(c) - 20, int(cada / 2)):
            (x0, y0), (x1, y1) = c[max(0, k - 8)], c[min(len(c) - 1, k + 8)]
            d = math.hypot(x1 - x0, y1 - y0)
            lado = -lado
            for m in (lado, -lado):
                x, y = c[k][0] - (y1 - y0) / d * desvio * m, c[k][1] + (x1 - x0) / d * desvio * m
                if s.em("mata", x, y) < -2 and s.em("rio", x, y) > 40 and s.em("cam", x, y) > 26 and not s.ocup[int(y), int(x)] and all(math.hypot(x - i["x"], y - i["y"]) > 130 for i in s.itens if i["nome"] in pecas):
                    s.por(pecas[int(r.integers(len(pecas)))], x, y)
                    s.marca(x, y, 40, 30)
                    break


def salpicar(s, sala, pecas, quantos, de, ate, espaco, semente, trilha=38):
    """Espalha peças dentro de um salão, a uma distância certa da parede. `trilha`: folga até o caminho (None ignora, para o que é chão)."""
    cx, cy, rx, ry = sala
    r, feitos = rng(semente), []
    for _ in range(quantos * 60):
        a, d = r.uniform(0, 6.283), math.sqrt(r.uniform(0, 1.5))
        x, y = cx + math.cos(a) * d * rx, cy + math.sin(a) * d * ry
        if not (40 < x < COLS * 32 - 40 and 60 < y < LINS * 32 - 40) or not de < s.em("mata", x, y) < ate or s.em("rio", x, y) < (26 if trilha is not None else 66):
            continue
        if trilha is not None and (s.em("cam", x, y) < trilha or s.ocup[int(y), int(x)]):
            continue
        if any(math.hypot(x - q, (y - w) * 1.3) < espaco for q, w in feitos):
            continue
        feitos.append((x, y))
        s.por(pecas[len(feitos) % len(pecas)], x, y)
        if trilha is not None:
            s.marca(x, y, espaco * 0.42, espaco * 0.3)
        if len(feitos) == quantos:
            return


def por(s, *itens):
    for nome, x, y in itens:
        s.por(nome, x, y)
        if not nome.startswith(("m3_tabuado", "m3_musgo", "m3_limo", "m3_esporo", "m3_trilho")):
            s.marca(x, y - 10, 46, 34)


def povoar(s):
    s.ponte()
    # --- os trilhos: da boca à galeria, ao desabamento e ao elevador
    trilhos(s, [(780, 3540), (900, 3480), (1060, 3425), (1350, 3390), (1600, 3400), (1760, 3440)])
    trilhos(s, [(1330, 3370), (1470, 3210), (1535, 3050), (1450, 2860), (1450, 2690)], 0.06)
    trilhos(s, [(1250, 3370), (1150, 3120), (980, 2965), (790, 2890)], 0.08, 1, 0.12)
    trilhos(s, [(1560, 2640), (1720, 2800), (1920, 2905), (2150, 2905)], 0, 1, 0.16)
    # boca da mina: a claridade do dia entra pela saída
    s.por("m3_claridade", 620, 3944)
    por(s, ("tenda2", 390, 3570), ("fogueira", 500, 3650), ("tronco", 440, 3730), ("m3_ferramentas", 590, 3450), ("caixote1", 345, 3650), ("caixote2", 369, 3664), ("barril", 350, 3690), ("m3_vagonete1", 890, 3610), ("placa", 700, 3790), ("m3_pilar", 540, 3800), ("escora", 620, 3410), ("saco", 660, 3452))
    # galeria dos mineiros
    por(s, ("escora", 1140, 3205), ("escora", 1330, 3165), ("escora", 1580, 3195), ("m3_vagonete2", 1290, 3480), ("m3_vagonete4", 1650, 3490), ("m3_carvao", 1070, 3550), ("m3_carvao", 1480, 3540), ("m3_minerio", 1150, 3545), ("m3_ferramentas", 1345, 3225), ("caixote1", 1120, 3260),
        ("m3_pilar", 1060, 3290), ("m3_pilar", 1400, 3480), ("m3_pilar", 1690, 3260), ("barril", 1660, 3240), ("caixote2", 1630, 3250), ("ossos", 1560, 3500), ("cristal2", 1740, 3330), ("saco", 1370, 3545))
    # elevador quebrado
    por(s, ("m3_elevador", 700, 2800), ("m3_tabuado1", 880, 2700), ("m3_tabuado2", 860, 2780), ("m3_ferramentas", 950, 2840), ("m3_vagonete5", 480, 2880), ("m3_pilar", 520, 2680), ("totem", 440, 2760), ("fogueira", 520, 2800), ("tenda1", 430, 2690), ("caixote1", 850, 2600), ("barril", 880, 2606), ("m3_carvao", 430, 2950))
    # desabamento
    por(s, ("m3_entulho1", 1450, 2490), ("m3_entulho2", 1230, 2510), ("m3_entulho2", 1690, 2645), ("m3_vagonete4", 1310, 2740), ("escora", 1330, 2425), ("ossos", 1530, 2540), ("m3_pilar", 1560, 2440), ("m3_ferramentas", 1700, 2500), ("rocha2", 1370, 2510), ("totem", 1190, 2660))
    # sumidouro
    por(s, ("m3_coluna1", 1960, 3560), ("m3_coluna2", 2560, 3560), ("m3_coluna2", 1900, 3330), ("m3_cogumelao2", 2570, 3300), ("m3_cogumelao4", 2090, 3640), ("tronco", 2420, 3640), ("ossos", 2130, 3250), ("cogumelo1", 2010, 3640), ("cogumelo2", 2480, 3640), ("m3_pilar", 1880, 3410))
    # pouso da ponte velha
    por(s, ("tenda2", 1850, 2810), ("fogueira", 1870, 2990), ("tronco", 1950, 3000), ("caixote1", 2020, 3005), ("m3_pilar", 2060, 2800), ("m3_pilar", 2170, 2840), ("placa", 2080, 2990), ("m3_pilar", 2490, 2840))
    # bosque de cogumelos
    por(s, ("m3_cogumelao3", 2750, 3150), ("m3_cogumelao1", 3180, 3080), ("m3_cogumelao3", 3420, 3260), ("m3_cogumelao1", 2880, 3480), ("m3_cogumelao3", 3180, 3500), ("m3_cogumelao2", 2700, 3280), ("m3_cogumelao4", 2960, 3060), ("m3_cogumelao2", 3340, 3350), ("m3_cogumelao4", 3010, 3500),
        ("m3_cogumelao1", 3060, 3180), ("m3_cogumelao4", 3170, 3260), ("m3_choca2", 3450, 3140))
    salpicar(s, SALOES["cogumelos"], ["m3_esporo1", "m3_esporo2", "m3_musgo1"], 26, -400, -52, 100, 5, None)
    salpicar(s, SALOES["cogumelos"], ["cogumelo1", "cogumelo2", "cogumelo3", "cogumelo1"], 30, -70, -10, 60, 6)
    # depósito do contrabando
    por(s, ("tenda1", 3720, 3390), ("tenda2", 4060, 3400), ("fogueira", 3810, 3425), ("caixote1", 3600, 3410), ("caixote2", 3630, 3420), ("caixote1", 3650, 3400), ("barril", 4110, 3580), ("barril", 4086, 3590), ("caixote2", 4120, 3610), ("saco", 4060, 3610), ("cavalete", 3960, 3640), ("m3_vagonete3", 3840, 3650), ("estandarte", 3800, 3370),
        ("m3_tabuado1", 4060, 3560), ("m3_tabuado2", 3640, 3440), ("m3_pilar", 3640, 3620), ("m3_pilar", 4130, 3480), ("tronco", 3900, 3590))
    # brasa: pouso a leste
    por(s, ("fogueira", 3700, 3060), ("tenda1", 3595, 3065), ("caixote1", 3650, 3085), ("m3_pilar", 3790, 3040), ("placa", 3830, 2930))
    # salão dos cristais
    por(s, ("m3_cristalao1", 1180, 1700), ("m3_cristalao2", 1400, 1640), ("m3_cristalao1", 1480, 1610), ("m3_cristalao2", 1770, 1735), ("m3_cristalao1", 1860, 1810), ("m3_cristalao2", 1190, 2045), ("m3_cristalao1", 1330, 2090), ("m3_cristalao2", 1690, 2060), ("m3_geodo", 1450, 1920), ("m3_cristalao2", 1610, 1830),
        ("m3_ferramentas", 1100, 1840), ("cristal3", 1310, 1600), ("cristal1", 1820, 1940), ("cristal3", 1260, 2070))
    salpicar(s, SALOES["cristais"], ["m3_lascas1", "m3_lascas2"], 26, -400, -20, 90, 8, None)
    salpicar(s, SALOES["cristais"], ["cristal1", "cristal2", "cristal3", "rocha2"], 16, -50, -10, 90, 9)
    # poços de musgo
    salpicar(s, SALOES["pocos"], ["m3_musgo1", "m3_limo1", "m3_musgo2", "m3_limo2"], 30, -400, -52, 84, 10, None)
    por(s, ("m3_coluna1", 390, 2060), ("m3_coluna2", 840, 1950), ("m3_visco1", 380, 1800), ("m3_visco2", 860, 2140), ("m3_visco1", 560, 1690), ("m3_cogumelao2", 780, 1720), ("m3_cogumelao4", 660, 2220), ("ossos", 600, 1990))
    # salão das colunas
    por(s, ("m3_coluna3", 480, 1070), ("m3_coluna1", 590, 1070), ("m3_coluna3", 800, 1180), ("m3_coluna1", 1080, 970), ("m3_coluna1", 460, 880), ("m3_coluna3", 650, 860), ("m3_coluna1", 840, 830), ("m3_coluna3", 940, 1000), ("m3_coluna2", 740, 1010), ("ossos", 560, 1020), ("ossos", 900, 1100), ("braseiro", 700, 1060), ("braseiro", 900, 800), ("m3_ossada", 790, 1260))
    # vila no escuro
    por(s, ("m3_choca3", 3280, 2110), ("m3_choca1", 3040, 2130), ("m3_choca2", 2880, 2220), ("m3_choca1", 2870, 2450), ("m3_choca2", 3160, 2560), ("m3_choca1", 3530, 2570), ("m3_choca2", 3660, 2470), ("m3_choca1", 3730, 2300), ("m3_choca2", 3670, 2140), ("fogueira", 3290, 2330), ("totem", 3150, 2300), ("totem", 3440, 2310), ("totem", 3380, 2090),
        ("palicada", 2790, 2350), ("palicada", 2790, 2170), ("ossos", 3380, 2390), ("ossos", 3100, 2380), ("caixote1", 3600, 2430), ("saco", 3140, 2140), ("barril", 3390, 2130), ("m3_vagonete1", 3050, 2550), ("braseiro", 3190, 2210), ("braseiro", 3340, 2200), ("m3_cogumelao2", 3180, 2080), ("cavalete", 3760, 2210))
    # toca dos lobos negros
    por(s, ("m3_ossada", 3940, 2490), ("ossos", 3800, 2650), ("ossos", 4080, 2590), ("ossos", 3980, 2790), ("ossos", 4130, 2760), ("rochedo2", 4150, 2560), ("m3_coluna2", 3770, 2560), ("m3_coluna1", 4090, 2840), ("rocha3", 3840, 2760))
    # pouso do mineiro
    por(s, ("tenda2", 2080, 1390), ("fogueira", 1950, 1580), ("tronco", 2030, 1585), ("caixote1", 2140, 1400), ("m3_ferramentas", 2120, 1580), ("m3_pilar", 2250, 1420), ("m3_pilar", 2590, 1420))
    # a ninhada
    salpicar(s, SALOES["ninhada"], ["m3_limo1", "m3_limo2"], 24, -400, -52, 92, 12, None)
    por(s, ("m3_visco1", 1560, 590), ("m3_visco2", 1700, 540), ("m3_visco1", 1840, 540), ("m3_visco1", 2060, 760), ("m3_visco2", 1530, 880), ("m3_visco1", 1720, 860), ("m3_visco2", 2030, 850), ("m3_visco2", 1790, 660), ("ossos", 1740, 760), ("m3_vagonete4", 1500, 730), ("m3_coluna2", 2100, 680))
    # a nascente
    salpicar(s, SALOES["lago"], ["m3_limo1", "m3_musgo1", "m3_limo2", "m3_lascas1"], 40, -400, -52, 104, 13, None)
    por(s, ("m3_cascata", 3000, 432), ("m3_cristalao1", 3580, 650), ("m3_cristalao2", 3500, 830), ("m3_cristalao1", 2880, 1010), ("m3_cristalao2", 3440, 420), ("m3_coluna1", 2700, 460), ("m3_visco1", 3020, 1010), ("m3_visco2", 3190, 1020), ("m3_visco1", 3410, 640), ("m3_visco2", 2850, 740),
        ("m3_cogumelao4", 2520, 470), ("cristal3", 2770, 1010), ("ossos", 3280, 930), ("ossos", 2960, 760), ("m3_pilar", 2480, 840), ("m3_pilar", 2760, 840))
    # veio fundo
    por(s, ("m3_minerio", 4010, 1650), ("m3_vagonete3", 3625, 1905), ("m3_vagonete5", 4120, 1940), ("tenda1", 3860, 1630), ("fogueira", 3880, 1700), ("m3_ferramentas", 3740, 1660), ("m3_pilar", 3640, 1860), ("m3_pilar", 4150, 1800), ("escora", 3780, 1575), ("caixote1", 3790, 1625), ("barril", 3815, 1635), ("m3_cristalao2", 3860, 2000), ("estandarte", 3940, 1650))
    # sala do coração
    salpicar(s, SALOES["coracao"], ["m3_lascas1", "m3_lascas2"], 22, -400, -20, 84, 15, None)
    por(s, ("m3_geodo", 3850, 800), ("m3_cristalao1", 3720, 900), ("m3_cristalao1", 3680, 1060), ("m3_cristalao2", 3740, 1230), ("m3_cristalao1", 3860, 1290), ("m3_cristalao2", 4150, 1160), ("m3_cristalao1", 4190, 1010), ("m3_cristalao2", 4140, 830), ("cristal1", 3780, 830), ("cristal2", 4090, 1230), ("cristal3", 3780, 1260), ("ossos", 3960, 1090))
    # --- luz ao longo das galerias, cada região com a sua
    beira(s, ["entrada", "galeria", "elevador", "atalho-mina", "desabamento", "travessa", "sumidouro", "ponte-velha", "veio", "pouso"], ["m3_pilar"], 330, 80, 1)
    beira(s, ["pocos", "musgo", "colunas"], ["cogumelo1", "m3_visco2", "cogumelo2", "cogumelo3"], 170, 80, 2)
    beira(s, ["cogumelos", "brasa", "vila-oeste", "contrabando"], ["cogumelo1", "cogumelo2", "cogumelo1", "m3_cogumelao4"], 190, 80, 3)
    beira(s, ["vila-sul", "vila-norte", "ladeira", "toca", "ninhada", "ponte-funda"], ["totem", "braseiro", "ossos", "cogumelo1"], 260, 80, 4)
    beira(s, ["atalho-frio", "coracao", "fresta", "margem", "descida", "norte"], ["cristal1", "cristal2", "cristal3"], 200, 80, 5)
    beira(s, ["ponte-nova", "deposito"], ["m3_pilar", "cristal1"], 260, 80, 6)
    for nome in ("pocos", "musgo", "colunas", "ninhada", "norte", "margem", "fresta"):
        for x, y in _curva([nome])[20::55]:
            if s.em("rio", x, y) > 80:
                s.por("m3_limo1" if nome in ("ninhada", "norte", "margem", "fresta") else "m3_musgo2", x + (y % 40) - 20, y)
    # margens do rio
    r = rng(31)
    from tracado import curva
    for k, (x, y) in enumerate(curva(RIACHO)[120:-120:42]):
        for lado in (-1, 1):
            q = x + lado * r.uniform(150, 215)
            if -44 < s.em("mata", q, y) < -12 and s.em("cam", q, y) > 38 and s.em("rio", q, y) > 24 and not s.ocup[int(y), int(q)] and r.uniform() < 0.75:
                s.por(("cogumelo1", "rocha2", "cogumelo3", "estalagmite1", "cristal2")[(k + lado) % 5] if y > 1500 else ("cristal1", "rocha2", "estalagmite2", "cristal3")[(k + lado) % 4], q, y)
                s.marca(q, y, 40, 30)
    s.marca(PAPEIS[0][1], PAPEIS[0][2] + 20, 64, 60)  # nada tapa o papel do mineiro
    s.ocup |= s.c["cam"] < 40  # nas galerias, pedra só encostada na parede: o meio fica livre
    s.espalhar(["estalagmite1", "estalagmite2", "estalagmite3", "rocha1", "rocha2", "cogumelo3"], 420, -40, -8, 62)
    s.espalhar(["rocha2", "rocha3", "estalagmite1"], 60, -200, -60, 150)
