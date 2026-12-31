"""Forte da Ordem da Brasa: o campo do cerco, a muralha externa partida e o forte inteiro por dentro. Níveis 14 a 22.

Embaixo, ao ar livre: a estrada, o cerco, a aldeia queimada, a terra de ninguém. Em cima, o forte, em anéis de salas à volta do pátio e do jardim.
Além do portão há quatro brechas: duas a oeste (quartel e ameia), a das estrebarias, ao sul, e a dos sapadores, a leste."""
from .comum import Afastada, anel, trilha

ID, NOME, AMBIENTE = "greenfall-04", "Forte da Ordem da Brasa", "ruinas"
COLS, LINS = 144, 136
INICIO = (2250, 4226)
SX, SY = 1700, 0  # o salão e a antessala vieram inteiros do mapa antigo, só mudaram de lugar
LAJES = (896 + SX, 372 + SY, 176)
CAMPO, BOSQUES = 0.6, 380
FECHADOS = [(300, 230, 460, 330), (4350, 560, 420, 560), (1500, 3420, 190, 130), (2860, 3400, 240, 90), (2960, 4130, 330, 120), (1500, 4180, 300, 110)]
CAMINHOS = {
    "sul": ([(2250, 4420), (2250, 4250), (2170, 4060), (2060, 3860), (2110, 3640), (2190, 3420), (2205, 3100), (2190, 2820), (2210, 2620), (2210, 2480)], 27),
    "aldeia": ([(2090, 3900), (1800, 3960), (1500, 3860), (1200, 3720), (900, 3700), (560, 3690)], 22),
    "aldeia-norte": ([(900, 3990), (890, 3840), (900, 3700), (925, 3560), (970, 3380), (1170, 3280), (1400, 3200), (1420, 3000), (1240, 2800), (900, 2740), (620, 2700)], 20),
    "corvos": ([(560, 3690), (330, 3540), (380, 3360), (530, 3180), (540, 2980), (600, 2700), (400, 2500), (300, 2260), (350, 2060), (640, 2046)], 19),
    "ameia": ([(350, 2060), (270, 1760), (380, 1440), (290, 1120), (380, 850), (620, 830)], 17),
    "comboio": ([(2090, 3900), (2420, 3900), (2760, 3720), (3120, 3780), (3480, 3660), (3780, 3780), (4060, 3750), (4180, 3560)], 22),
    "vala": ([(4180, 3560), (3960, 3300), (3900, 3060), (3960, 2840)], 18),
    # trincheiras: valas em ziguezague diante da muralha
    "trincheira1": ([(2230, 2860), (2420, 2790), (2560, 2900), (2720, 2800), (2880, 2900), (3040, 2800), (3200, 2910), (3380, 2820), (3560, 2920), (3740, 2820), (3960, 2840)], 21),
    "trincheira2": ([(2560, 2900), (2620, 2650), (2800, 2560), (2915, 2360)], 18),
    "trincheira3": ([(3040, 2800), (3130, 2640), (3290, 2690), (3430, 2570), (3600, 2670), (3740, 2820)], 18),
    "corte": ([(3060, 2800), (3060, 3100), (3120, 3420), (3120, 3780)], 18),
    "sapadores": ([(3960, 2840), (4180, 2620), (4260, 2360), (4200, 2080), (4250, 1880), (4170, 1700), (4200, 1575), (4040, 1560)], 20),
    "boca": ([(4230, 1880), (4330, 1810), (4390, 1740)], 16),
    "engenhos": ([(1240, 2800), (1560, 2700), (1880, 2760), (2190, 2820)], 18),
}
ABERTOS = [(2470, 3240, 190, 90), (2250, 4170, 330, 170), (2540, 4050, 220, 130), (2150, 3560, 430, 270), (880, 3700, 560, 420), (3080, 3760, 400, 250), (3980, 3860, 430, 320), (1180, 2790, 560, 230), (700, 2740, 330, 220), (2210, 2760, 330, 220),
           (3200, 2740, 780, 260), (320, 2000, 270, 330), (330, 1400, 260, 330), (360, 860, 290, 230), (330, 2500, 280, 200), (4290, 1900, 270, 330), (4280, 1500, 260, 200), (4250, 2450, 280, 260), (4000, 2820, 340, 200),
           (1420, 2550, 640, 110), (3560, 2540, 420, 110), (3960, 3350, 280, 220), (400, 3420, 220, 180), (1560, 1070, 560, 480)]
LAGOS = [(1200, 2370, 300, 88), (1610, 2370, 310, 86), (2660, 2370, 150, 86), (3165, 2370, 150, 80)]  # o que resta do fosso
# o forte: tudo o que é parede. O jardim interno é um vão deixado a céu aberto entre as partes
ZONA = ("tijolo", 600, 0, 1240, 2340)
ZONA_MAIS = [(1240, 0, 1880, 800), (1240, 1340, 1880, 2340), (1880, 0, 4060, 2340), (1900, 2340, 2520, 2560), (536, 2190, 920, 2430), (3300, 2340, 3880, 2430),
             # muralha externa: lanços e torres partidos
             (0, 3060, 410, 3150), (650, 3020, 800, 3180), (800, 3060, 1310, 3150), (1540, 3060, 1890, 3150), (1890, 3000, 2040, 3190), (2370, 3000, 2520, 3190), (2520, 3060, 2950, 3150),
             (3180, 3060, 3520, 3150), (3520, 3020, 3680, 3180), (3570, 3180, 3660, 3520), (4180, 3090, 4608, 3180)]
SALAS = [
    (2110, 2240, 2310, 2620), (1960, 2090, 2460, 2250), (2120, 1980, 2300, 2100),                       # portão e casa da guarda
    (1720, 1460, 2720, 1990),                                                                           # pátio de armas
    (1390, 1870, 1640, 2260), (1630, 1870, 1730, 1990), (1630, 2110, 1970, 2230), (1290, 2070, 1400, 2190),  # arsenal
    (700, 1860, 1300, 2260), (560, 1960, 710, 2130), (980, 1750, 1110, 1870),                           # quartel, com a brecha a oeste
    (790, 1420, 1600, 1760), (1590, 1540, 1730, 1670), (1480, 1330, 1610, 1430),                        # refeitório
    (700, 1060, 1140, 1320), (880, 1310, 1010, 1430), (1130, 1120, 1250, 1240),                         # cozinhas
    (930, 690, 1140, 980), (970, 970, 1100, 1070), (1130, 850, 1250, 970),                              # despensa
    (690, 550, 840, 1070), (560, 760, 700, 900), (690, 230, 1050, 560),                                 # ameia oeste e torre do vigia
    (1290, 230, 2130, 590), (1040, 350, 1300, 480), (1500, 580, 1640, 810), (2010, 580, 2140, 850), (2010, 710, 2350, 850),  # biblioteca
    (1980, 980, 2960, 1340), (1870, 1080, 1990, 1210), (2160, 1330, 2310, 1470), (2560, 1330, 2690, 1470),  # galeria dos onze
    (2340, 680, 2852, 870), (2520, 860, 2672, 990), (2540, 590, 2652, 700), (2310, 170, 2882, 600),     # antessala e salão
    (3060, 860, 3480, 1480), (2950, 1060, 3070, 1200), (3340, 590, 3475, 870), (3170, 1470, 3300, 1580),  # capela
    (3080, 210, 3880, 600), (3750, 590, 3900, 1270), (3600, 1260, 3960, 1850), (3950, 1480, 4080, 1640),  # ala do marechal, ameia leste, pátio do poço e a brecha
    (2830, 1570, 3380, 1960), (2710, 1690, 2840, 1820), (3370, 1660, 3610, 1790), (2960, 1950, 3090, 2070),  # forja
    (2620, 2060, 3230, 2250), (2450, 2110, 2630, 2230), (2840, 2240, 2990, 2360), (3220, 2100, 3400, 2220),  # estrebarias
    (3390, 2050, 3790, 2340), (3640, 1840, 3770, 2060),                                                 # torre sudeste
]
SAIDAS = [(2250, 4352)]
BORDO = 0.22
SOIS = ((2150, 3500, 1.1), (880, 3660, 1.0), (1560, 1060, 1.2), (2020, 1650, 1.0), (2460, 1760, 0.9), (3260, 1200, 1.0), (3780, 1500, 0.9), (330, 1400, 1.0), (4290, 1880, 0.9), (1180, 2760, 1.0), (3080, 3740, 1.0), (880, 1600, 0.8), (3960, 3820, 0.8), (1000, 2060, 0.8))

INIMIGOS = [
    # campo de cerco
    ("cerco", "bandit", 2090, 3520, 120, 4, (14, 16), 14), ("cerco-arco", "bandit-archer", 2360, 3580, 90, 2, (14, 16), 16), ("cerco-oeste", "bandit", 1840, 3620, 90, 2, (14, 16), 14),
    ("aldeia", "bandit", 860, 3690, 130, 3, (14, 16), 14), ("aldeia-leste", "bandit", 1230, 3760, 90, 2, (14, 16), 14), ("aldeia-arco", "bandit-archer", 640, 3860, 90, 2, (15, 16), 16), ("aldeia-lobos", "wolf-black", 900, 3990, 90, 2, (15, 17), 14),
    ("comboio", "goblin-brute", 3080, 3760, 140, 3, (15, 17), 16), ("comboio-oeste", "bandit", 2760, 3760, 90, 3, (15, 16), 14), ("comboio-leste", "goblin-brute", 3420, 3700, 90, 2, (15, 17), 16),
    ("vala", "wolf-black", 3930, 3800, 130, 3, (16, 18), 14), ("vala-sul", "wolf-black", 4080, 4130, 90, 2, (16, 18), 14),
    ("engenhos", "bandit", 1150, 2790, 130, 3, (16, 17), 14), ("engenhos-escudo", "bandit-shield", 1500, 2760, 90, 2, (16, 17), 16), ("engenhos-oeste", "bandit-archer", 760, 2740, 90, 2, (16, 17), 16),
    ("trincheira", "bandit", 2680, 2760, 110, 3, (16, 17), 14), ("trincheira-arco", "bandit-archer", 3060, 2660, 100, 3, (16, 18), 16), ("trincheira-escudo", "bandit-shield", 3400, 2760, 110, 3, (16, 18), 16), ("trincheira-leste", "bandit", 3760, 2700, 100, 2, (16, 18), 14),
    ("portao-fora", "bandit-shield", 2210, 2730, 100, 3, (16, 17), 16), ("muralha", "bandit", 2200, 3130, 80, 2, (15, 16), 14),
    ("corvos", "wolf-black", 320, 1980, 130, 3, (17, 19), 14), ("corvos-alto", "wolf-black", 330, 1330, 120, 3, (17, 19), 14), ("corvos-ameia", "bandit-archer", 360, 850, 110, 3, (18, 19), 16),
    ("sapadores", "goblin-brute", 4280, 1880, 130, 3, (18, 20), 16), ("sapadores-brecha", "goblin-brute", 4280, 1510, 90, 2, (18, 20), 16), ("sapadores-sul", "bandit", 4240, 2380, 110, 3, (17, 19), 14),
    # forte: frente e ala oeste
    ("portao", "bandit-shield", 2210, 2170, 80, 3, (16, 17), 16),
    ("patio", "bandit-shield", 2010, 1720, 130, 3, (16, 18), 16), ("patio-leste", "bandit-shield", 2480, 1760, 120, 3, (16, 18), 16), ("patio-arco", "bandit-archer", 2240, 1580, 100, 3, (16, 18), 16),
    ("quartel", "bandit", 860, 2080, 110, 3, (16, 18), 14), ("quartel-leste", "bandit", 1130, 2030, 90, 3, (16, 18), 14), ("quartel-guarda", "oath-guard", 1010, 2180, 60, 1, (18, 18), 240),
    ("refeitorio", "bandit", 1000, 1610, 110, 3, (17, 18), 14), ("refeitorio-leste", "bandit-shield", 1400, 1600, 100, 3, (17, 18), 16), ("cozinhas", "bandit", 900, 1210, 80, 3, (17, 18), 14),
    ("despensa", "goblin-brute", 1035, 850, 70, 2, (17, 19), 16), ("ameia-oeste", "bandit-archer", 766, 830, 60, 2, (18, 19), 16),
    ("jardim", "wolf-black", 1440, 1130, 110, 3, (17, 19), 14), ("jardim-norte", "wolf-black", 1720, 960, 90, 3, (17, 19), 14),
    ("vigia", "bandit-archer", 880, 400, 110, 3, (18, 20), 16), ("vigia-escudo", "bandit-shield", 860, 470, 80, 2, (18, 20), 16),
    ("biblioteca", "bandit", 1480, 440, 100, 3, (18, 19), 14), ("biblioteca-arco", "bandit-archer", 1950, 400, 100, 3, (18, 19), 16), ("biblioteca-guarda", "oath-guard", 1720, 430, 90, 2, (19, 19), 240),
    # forte: ala leste e fundo
    ("galeria", "bandit-shield", 2180, 1170, 110, 3, (18, 20), 16), ("galeria-leste", "bandit-shield", 2780, 1150, 100, 3, (18, 20), 16), ("galeria-guarda", "oath-guard", 2490, 1180, 90, 2, (19, 20), 240),
    ("antessala-guarda", "oath-guard", 2596, 770, 100, 2, (19, 20), 240), ("salao", "aldric", 2596, 408, 30, 1, (20, 20), 600),
    ("capela", "bandit-shield", 3270, 1330, 100, 3, (18, 20), 16), ("capela-altar", "bandit", 3250, 1080, 90, 3, (18, 20), 14), ("capela-guarda", "oath-guard", 3270, 1190, 60, 1, (20, 20), 240),
    ("forja", "goblin-brute", 3000, 1790, 100, 3, (18, 19), 16), ("forja-leste", "bandit", 3260, 1820, 80, 3, (18, 19), 14),
    ("estrebarias", "bandit", 2790, 2170, 80, 3, (17, 18), 14), ("estrebarias-lobos", "wolf-black", 3090, 2170, 70, 2, (17, 18), 14),
    ("poco", "goblin-brute", 3790, 1560, 110, 3, (18, 20), 16), ("poco-arco", "bandit-archer", 3760, 1380, 80, 2, (18, 20), 16),
    ("ameia-leste", "bandit-archer", 3825, 1000, 60, 2, (19, 20), 16), ("ameia-leste-escudo", "bandit-shield", 3825, 760, 60, 2, (19, 21), 16),
    ("marechal", "bandit-marshal", 3500, 390, 40, 1, (21, 21), 300), ("marechal-escolta", "bandit-shield", 3230, 440, 90, 3, (20, 21), 20), ("marechal-arco", "bandit-archer", 3730, 430, 90, 3, (20, 21), 20), ("marechal-guarda", "oath-guard", 3490, 510, 60, 1, (22, 22), 240),
]
_SOSSEGO = [(880, 400), (900, 850), (900, 1200), (1100, 1600), (900, 2060), (1515, 2100), (1560, 1070), (1700, 400), (2210, 2170), (2200, 1720), (2600, 1720), (2300, 1160), (2800, 1160), (2596, 500), (3480, 400), (3270, 1170), (3100, 1770), (3825, 900), (3780, 1550),
            (3590, 2190), (2920, 2150)]
REGIOES = [(x, y, []) for x, y in _SOSSEGO] + [
    (330, 1000, []), (330, 1700, [("wolf-black", 2, (17, 19))]), (330, 2500, [("wolf-black", 2, (16, 18)), ("bandit", 2, (16, 18))]),
    (4290, 1500, [("goblin-brute", 2, (18, 20))]), (4290, 2200, [("goblin-brute", 2, (17, 19)), ("wolf-black", 2, (17, 19))]),
    (1000, 2760, [("bandit-archer", 1, (16, 17)), ("bandit", 2, (16, 17))]), (2200, 2760, [("bandit", 2, (16, 17))]), (3300, 2760, [("bandit", 2, (16, 18)), ("bandit-archer", 2, (16, 18))]), (4000, 2800, [("wolf-black", 2, (16, 18)), ("goblin-brute", 1, (16, 18))]),
    (500, 3400, [("wolf-black", 2, (15, 17)), ("bandit", 2, (15, 16))]), (700, 4000, [("bandit", 2, (14, 16)), ("wolf-black", 2, (15, 16))]), (1500, 3900, [("bandit", 2, (14, 15)), ("bandit-archer", 2, (14, 15))]),
    (2200, 3900, [("bandit", 2, (14, 15))]), (2800, 3700, [("bandit", 2, (14, 16)), ("goblin-brute", 1, (15, 16))]), (3500, 4000, [("wolf-black", 2, (15, 17)), ("goblin-brute", 1, (15, 17))]), (4100, 3500, [("wolf-black", 2, (16, 18)), ("goblin-brute", 1, (16, 18))]),
]
MORADORES = []
PAPEIS = [("d-cronica", 1590, 500), ("d-carta", 1010 + SX, 226 + SY)]
PASSAGENS = [("sul", 2200, 4322, 100, 30, "greenfall-02", "norte", (2250, 4262)), ("norte", 700 + SX, 166 + SY, 52, 26, "mourning-01", "sul", (726 + SX, 262 + SY))]
MARCOS = [("marco-cerco", "Marco do Cerco", 2580, 4040), ("marco-arsenal", "Marco do Arsenal", 1515, 1960), ("marco-torre", "Marco da Torre Leste", 3590, 2150)]
LUGARES = [
    ("cerco", "Acampamento do Cerco", 2130, 3560, 240), ("aldeia", "Aldeia das Cinzas", 880, 3700, 300), ("comboio", "Comboio Saqueado", 3080, 3760, 250), ("vala", "Vala dos Mortos", 3980, 3860, 270),
    ("muralha", "Muralha Partida", 2205, 3090, 170), ("engenhos", "Bateria dos Engenhos", 1180, 2790, 280), ("trincheiras", "Trincheiras", 3180, 2760, 330), ("corvos", "Encosta dos Corvos", 330, 1960, 230), ("sapadores", "Túnel dos Sapadores", 4290, 1880, 230),
    ("portao", "Portão do Forte", 2210, 2460, 150), ("patio", "Pátio de Armas", 2220, 1720, 260), ("quartel", "Quartel", 1000, 2060, 210), ("refeitorio", "Refeitório", 1190, 1590, 220), ("jardim", "Jardim do Voto", 1560, 1070, 220), ("biblioteca", "Biblioteca da Ordem", 1710, 410, 250),
    ("galeria", "Galeria dos Onze", 2470, 1160, 260), ("capela", "Capela da Brasa", 3270, 1160, 220), ("forja", "Forja Velha", 3100, 1770, 190), ("marechal", "Ala do Marechal", 3480, 400, 240), ("salao", "Salão do Juramento", 896 + SX, 380 + SY, 260)]


def _varios(s, *itens):
    for nome, x, y in itens:
        s.por(nome, x, y)


def _trincheira(s, nome, passo):
    """Veste uma vala: estrado no fundo e parapeito do lado do forte, com um vão a cada dois para sair por cima."""
    from tracado import curva
    pts = curva(CAMINHOS[nome][0])
    for i, k in enumerate(range(40, len(pts) - 40, passo // 2)):
        x, y = pts[k]
        s.por(f"m4_estrado{1 + (i // 3) % 2}", x, y) if i % 3 != 2 else None
        if i % 6 in (1, 3) and s.em("cam", x, y - 46) > 4:
            s.por("m4_parapeito1", x, y - 32)


def _campo(s):
    # chegada: marco à direita, restos do comboio à beira da estrada
    _varios(s, ("placa", 2320, 4110), ("lampiao", 2180, 4180), ("m4_escombro2", 1990, 4100), ("m4_estacas2", 2400, 3960), ("estandarte", 2470, 4060), ("estandarte", 2690, 4060), ("lampiao", 1960, 3890))
    # acampamento do cerco: roda de tendas em volta da fogueira, paliçada ao norte
    _varios(s, ("fogueira", 2150, 3470), ("tenda1", 1900, 3440), ("tenda2", 2020, 3390), ("tenda1", 2390, 3440), ("tenda2", 2470, 3480), ("tenda1", 1790, 3530), ("tenda2", 2480, 3700),
            ("caixote1", 1850, 3480), ("barril", 1964, 3450), ("saco", 2320, 3460), ("caixote2", 2540, 3510), ("cavalete", 2540, 3580), ("cavalete", 1740, 3680), ("m4_mesa_mapa", 1960, 3740), ("estandarte", 2090, 3380), ("estandarte", 2290, 3390),
            ("palicada", 1700, 3440), ("palicada", 1910, 3350), ("palicada", 2470, 3372), ("palicada", 2590, 3440), ("m4_estacas1", 2560, 3790), ("ossos", 2250, 3800), ("tronco", 2280, 3700), ("feno", 1830, 3790), ("feno", 1806, 3810))
    # aldeia: casas ao longo da rua, o poço no cruzamento, a horta morta ao sul
    _varios(s, ("m4_casa_queimada1", 560, 3560), ("m4_casa_queimada2", 780, 3480), ("m4_casa_queimada3", 1080, 3520), ("m4_casa_queimada2", 1270, 3620), ("m4_casa_queimada3", 480, 3860), ("m4_casa_queimada1", 720, 4040), ("m4_casa_queimada3", 1090, 3960),
            ("poco", 800, 3780), ("m4_escombro2", 660, 3600), ("caixote1", 1170, 3560), ("barril", 880, 3500), ("saco", 960, 3540), ("tronco", 1000, 3800), ("espantalho", 1330, 3960), ("feno", 1200, 3980), ("ossos", 960, 3640), ("ossos", 560, 3760), ("toco", 1290, 3850),
            ("cerca2", 1260, 4030), ("cerca1", 1326, 4030), ("cerca2", 1392, 4030), ("cerca1", 540, 3940), ("cerca2", 606, 3940), ("cerca2", 940, 4090), ("cerca1", 1006, 4090), ("m4_parapeito2", 1400, 3730), ("m4_estacas2", 380, 3680), ("lampiao", 990, 3680))
    # comboio: carros tombados e carga pelo chão
    _varios(s, ("m4_carroca", 2960, 3650), ("m4_carroca", 3270, 3610), ("m4_carroca", 3250, 3930), ("m4_carroca", 2930, 3850), ("caixote1", 3030, 3690), ("caixote2", 3054, 3702), ("caixote1", 2830, 3820), ("barril", 2810, 3834), ("barril", 3330, 3850), ("saco", 3300, 3870), ("saco", 2810, 3660), ("feno", 3180, 3910), ("feno", 3010, 3930),
            ("caixote2", 3440, 3800), ("ossos", 3060, 3860), ("ossos", 3380, 3760), ("tenda2", 2760, 3620), ("totem", 2700, 3860), ("totem", 3480, 3580), ("m4_estacas1", 3140, 3970), ("tronco", 2900, 3960))
    # vala dos mortos: estandartes fincados entre ossos e terra remexida
    anel(s, ["estandarte", "ossos", "estandarte", "rochedo2", "estandarte", "ossos", "estandarte", "ossos"], 3970, 3850, 330, 225, 170, 380)
    for i, (x, y) in enumerate(((3740, 3870), (3840, 3866), (3940, 3866), (4040, 3870), (4140, 3866), (4240, 3870), (3840, 3996), (3950, 4000), (4040, 3996), (4150, 4000), (3700, 3960), (4270, 3960))):
        s.por(f"m4_cruz{1 + i % 2}", x, y)
    _varios(s, ("m4_cova1", 3790, 3930), ("m4_cova2", 3990, 3930), ("m4_cova1", 4190, 3930), ("m4_cova2", 3890, 4060), ("m4_cova1", 4090, 4060), ("ossos", 3850, 3820), ("ossos", 3920, 3990), ("ossos", 4160, 3800), ("m4_estacas1", 3700, 4060), ("rochedo1", 4400, 3960), ("toco", 4220, 4090), ("tronco", 3720, 4120), ("cavalete", 4060, 3690), ("m4_escombro2", 4320, 3760), ("coluna_caida", 4180, 3400), ("pedra3", 3800, 3420))
    # muralha externa: entulho nas falhas, o portão de fora com braseiros
    _varios(s, ("m4_escombro3", 1290, 3190), ("m4_escombro1", 1580, 3046), ("m4_escombro1", 430, 3056), ("m4_escombro2", 640, 3206), ("m4_escombro3", 2930, 3196), ("m4_escombro1", 3210, 3046), ("m4_escombro1", 3620, 3556), ("m4_escombro2", 3700, 3200), ("m4_escombro3", 4150, 3210), ("m4_escombro2", 3760, 3060),
            ("braseiro", 2070, 3210), ("braseiro", 2400, 3208), ("estandarte", 1960, 3204), ("estandarte", 2470, 3204), ("m4_estacas2", 2060, 2960), ("m4_estacas2", 2350, 2960), ("muro3", 940, 3226), ("coluna_caida", 1760, 3220), ("muro2", 3360, 3240), ("muro3", 230, 3210), ("cavalete", 2700, 3200))
    # bateria dos engenhos, voltada para o forte
    _varios(s, ("m4_catapulta", 920, 2680), ("m4_catapulta", 1240, 2650), ("m4_catapulta_partida", 1560, 2620), ("m4_catapulta_partida", 700, 2900), ("m4_ariete", 1080, 2970), ("pedra1", 1070, 2660), ("pedra5", 1100, 2680), ("pedra4", 1390, 2660), ("pedra2", 1370, 2680), ("tenda1", 1480, 2930), ("tenda2", 1620, 2910),
            ("fogueira", 1550, 2960), ("caixote1", 1680, 2880), ("barril", 1700, 2900), ("m4_parapeito1", 1300, 2950), ("m4_parapeito2", 900, 2990), ("tronco", 830, 2820), ("palicada", 1780, 2640), ("m4_estacas1", 1040, 2540), ("m4_estacas1", 1420, 2530), ("m4_estacas2", 780, 2560), ("saco", 1330, 2690), ("cavalete", 560, 2880))
    # terra de ninguém: parapeitos ao longo das valas
    _varios(s, ("m4_parapeito2", 2700, 2560), ("m4_parapeito1", 3280, 2530), ("m4_parapeito1", 3500, 2536),
            ("m4_estacas1", 2480, 2700), ("m4_estacas1", 2900, 2650), ("m4_estacas2", 3090, 2560), ("m4_estacas1", 3680, 2520), ("m4_estacas1", 3860, 2640), ("m4_catapulta_partida", 3420, 2990), ("tenda2", 2760, 2990), ("tenda1", 3820, 2960), ("fogueira", 2840, 3010), ("caixote1", 2690, 3000), ("cavalete", 3300, 2990),
            ("ossos", 3000, 2700), ("ossos", 3620, 2700), ("ossos", 2820, 2660), ("barril", 3560, 2760), ("caixote2", 3930, 2960), ("toco", 2600, 2560), ("tronco", 3420, 2740), ("m4_estacas2", 2420, 2900), ("rochedo2", 4180, 2860), ("toco", 4120, 2720))
    _trincheira(s, "trincheira1", 150)
    _trincheira(s, "trincheira3", 140)
    # diante do portão
    _varios(s, ("m4_estacas1", 2020, 2650), ("m4_estacas1", 2400, 2650), ("m4_grade", 2446, 2596), ("m4_escombro2", 1950, 2600), ("m4_ariete", 2010, 2860), ("ossos", 2330, 2820))
    for x in (2080, 2340):
        s.por("estandarte", x, 2580)
    for x in (2040, 2380):
        s.por("braseiro", x, 2576)
    # encosta dos corvos: subida de pedras com árvores secas de frio, até as brechas
    _varios(s, ("rochedo1", 180, 2160), ("rochedo2", 470, 1830), ("ossos", 260, 1920), ("ossos", 400, 2010), ("tronco", 200, 1880), ("coluna_caida", 490, 2110), ("rochedo2", 170, 1560), ("rochedo1", 490, 1250), ("ossos", 300, 1240), ("toco", 200, 1360), ("pedra3", 420, 1580), ("tenda2", 220, 780), ("fogueira", 300, 760), ("caixote2", 170, 830),
            ("cavalete", 420, 740), ("tronco", 260, 980), ("m4_escombro1", 470, 1960), ("m4_escombro2", 560, 2170), ("m4_cruz1", 180, 1970), ("m4_cruz2", 236, 2010), ("m4_cruz1", 440, 2230), ("m4_cruz2", 496, 2250), ("estandarte", 440, 1690), ("m4_cruz1", 190, 1700), ("m4_cruz2", 420, 1180), ("m4_escombro1", 520, 930), ("m4_escombro2", 560, 740), ("muro1", 200, 1040), ("rochedo1", 200, 2620), ("bordo1", 480, 1500), ("toco", 480, 2500), ("m4_estacas1", 400, 2620))
    # túnel dos sapadores
    _varios(s, ("boca_gruta", 4390, 1700), ("caixote1", 4282, 1760), ("barril", 4264, 1776), ("cavalete", 4460, 1810), ("tenda1", 4430, 1990), ("tenda2", 4160, 2010), ("fogueira", 4380, 1920), ("totem", 4470, 1900), ("totem", 4110, 1900), ("m4_escombro1", 4120, 1450), ("rochedo2", 4440, 1420), ("ossos", 4260, 2060), ("tronco", 4360, 2180),
            ("saco", 4290, 1784), ("palicada", 4160, 2260), ("palicada", 4420, 2320), ("m4_parapeito1", 4320, 2540), ("rochedo1", 4100, 2540), ("caixote2", 4350, 2060))


def _oeste(s):
    # casa da guarda e arsenal
    _varios(s, ("m4_grade", 2030, 2120), ("cavalete", 2380, 2116), ("caixote1", 1984, 2240), ("barril", 2440, 2240), ("braseiro", 2090, 2116), ("braseiro", 2336, 2116),
            ("cavalete", 1432, 2046), ("cavalete", 1600, 2060), ("caixote1", 1416, 2246), ("caixote2", 1446, 2240), ("barril", 1612, 2250), ("braseiro", 1416, 1910), ("cavalete", 1520, 2246))
    # quartel: duas fileiras de catres e a fogueira da soldadesca junto da brecha
    for i in range(7):
        if i != 4:  # onde dá a porta do refeitório
            s.por(f"m4_catre{1 + (i * 2) % 3}", 750 + i * 62 + (66 if i > 4 else 0), 1938)
    for i in range(5):
        s.por(f"m4_catre{1 + i % 3}", 960 + i * 66, 2246)
    _varios(s, ("fogueira", 790, 2180), ("caixote1", 1270, 1900), ("barril", 900, 2246), ("m4_escombro2", 736, 1950), ("m4_escombro1", 720, 2160), ("m4_mesa_papeis", 1100, 2106), ("ossos", 850, 2020), ("estandarte", 1160, 1880))
    # refeitório: mesas compridas e uma tombada de bancos
    for x, y in ((960, 1540), (1260, 1540), (960, 1700), (1290, 1700)):
        s.por("m4_mesa", x, y)
        s.por("m4_banco2", x, y + 30)
    _varios(s, ("m4_fogao", 1130, 1446), ("barril", 816, 1450), ("barril", 844, 1444), ("caixote2", 816, 1740), ("braseiro", 1570, 1740), ("estandarte", 1400, 1440), ("estandarte", 860, 1440), ("ossos", 1130, 1620), ("coluna1", 1450, 1730), ("coluna3", 1450, 1470))
    # cozinhas e despensa
    _varios(s, ("m4_fogao", 906, 1086), ("m4_mesa", 1050, 1290), ("barril", 1110, 1090), ("caixote1", 730, 1300), ("saco", 760, 1306), ("barril", 1096, 1114), ("caixote2", 726, 1270),
            ("m4_estante3", 1010, 712), ("barril", 1110, 720), ("barril", 1086, 712), ("caixote1", 956, 760), ("caixote2", 954, 790), ("saco", 950, 960), ("saco", 1120, 830), ("caixote1", 1118, 810))
    # ameia oeste e torre do vigia: teto caído, archotes, sacos nas seteiras
    _varios(s, ("caixote2", 710, 680), ("caixote1", 820, 700), ("barril", 712, 1010), ("barril", 822, 990), ("ossos", 760, 960), ("braseiro", 820, 1040),
            ("m4_escombro1", 1000, 536), ("m4_mesa_mapa", 860, 290), ("cavalete", 740, 262), ("caixote1", 1026, 260), ("barril", 1000, 256), ("braseiro", 960, 262), ("saco", 716, 330), ("m4_catre3", 1016, 350), ("caixote2", 716, 540))
    # biblioteca: estantes na parede do fundo e em dois corredores baixos
    for i, x in enumerate((1340, 1432, 1524, 1700, 1792, 1884, 1976)):
        s.por(f"m4_estante{1 + (i % 2)}", x, 250)
    _varios(s, ("m4_estante2", 2078, 250), ("m4_mesa_papeis", 1400, 370), ("m4_mesa_papeis", 1880, 500), ("m4_banco", 1400, 400), ("m4_estante1", 1360, 560), ("m4_estante2", 1455, 560), ("m4_estante1", 1730, 560), ("braseiro", 1610, 256), ("braseiro", 1312, 560), ("m4_escombro2", 2060, 480), ("coluna1", 1610, 350), ("coluna2", 1840, 350),
            ("m4_mesa_papeis", 2060, 350), ("braseiro", 2220, 728), ("m4_tapete_h", 1640, 440))


def _jardim(s):
    s.por("m4_fonte", 1560, 1120)
    for x, y in ((1300, 860), (1840, 850), (1290, 1290), (1820, 1290)):
        s.por("carvalho3" if x < 1500 else "bordo1", x, y)
    _varios(s, ("m4_sebe1", 1400, 940), ("m4_sebe1", 1400, 1262), ("m4_sebe1", 1720, 1262), ("m4_sebe2", 1720, 900), ("m4_sebe2", 1340, 1020), ("m4_estatua1", 1440, 850), ("m4_estatua2", 1700, 850), ("m4_banco", 1560, 960), ("betula1", 1800, 1020), ("lampiao", 1460, 1250), ("lampiao", 1650, 1250))


def _leste(s):
    # pátio de armas: bonecos de treino, colunata partida, barracas dos renegados encostadas
    _varios(s, ("braseiro", 1880, 1500), ("braseiro", 2430, 1500), ("coluna3", 1820, 1560), ("coluna1", 1960, 1540), ("coluna3", 2400, 1560), ("coluna2", 2520, 1540), ("coluna1", 2660, 1900), ("coluna2", 1780, 1800), ("espantalho", 1840, 1880), ("espantalho", 1920, 1910), ("espantalho", 2000, 1880), ("tenda1", 2610, 1982), ("tenda2", 2480, 1984), ("fogueira", 2540, 1870),
            ("cavalete", 2060, 1500), ("cavalete", 2380, 1980), ("caixote1", 2690, 1500), ("barril", 2700, 1530), ("m4_escombro1", 1800, 1960), ("m4_parapeito1", 2110, 1880), ("m4_parapeito1", 2330, 1840), ("coluna_caida", 2170, 1660), ("estandarte", 2120, 1484), ("estandarte", 2340, 1484), ("m4_escombro2", 2700, 1650))
    # galeria dos onze: onze cavaleiros de pedra, cinco sem cabeça
    for i in range(6):
        s.por("m4_estatua2" if i in (1, 4) else "m4_estatua1", 2030 + i * 86, 1022)
    for i in range(5):
        x = (2030, 2110, 2380, 2470, 2800)[i]
        s.por("m4_estatua2" if i in (0, 2, 4) else "m4_estatua1", x, 1320)
    _varios(s, ("braseiro", 2720, 1030), ("coluna_caida", 2850, 1040), ("braseiro", 2520, 1320), ("m4_escombro2", 2900, 1310), ("braseiro", 2010, 1230), ("estandarte", 2690, 1000), ("m4_escombro1", 2910, 1010))
    for x in (2240, 2376, 2512, 2648):
        s.por("m4_tapete_h", x, 1170)
    # capela: bancos em duas alas, altar no fundo, sob a brasa
    s.por("m4_altar", 3210, 910)
    for i in range(4):
        s.por("m4_banco2", 3130, 1090 + i * 84) if i != 1 else None
        s.por("m4_banco2", 3400, 1090 + i * 84)
    for y in (1000, 1120, 1240):
        s.por("m4_tapete", 3262, y)
    _varios(s, ("braseiro", 3100, 900), ("braseiro", 3310, 900), ("estandarte", 3130, 880), ("estandarte", 3280, 880), ("coluna3", 3090, 1010), ("coluna3", 3450, 1000), ("coluna2", 3090, 1420), ("coluna2", 3450, 1440), ("m4_escombro2", 3380, 1464))
    # forja
    _varios(s, ("m4_forja", 2920, 1596), ("m4_forja", 3090, 1596), ("m4_bigorna", 2930, 1680), ("m4_bigorna", 3080, 1690), ("cavalete", 3340, 1600), ("barril", 2850, 1600), ("caixote1", 2860, 1930), ("caixote2", 2890, 1940), ("saco", 2856, 1900), ("m4_mesa", 3190, 1930), ("cavalete", 3330, 1936), ("barril", 3360, 1890))
    # estrebarias: baias de cerca e feno
    for x in (2700, 2800, 3130, 3200):
        s.por("cerca_v", x, 2130)
    _varios(s, ("feno", 2660, 2090), ("feno", 2750, 2090), ("feno", 3165, 2096), ("feno", 2650, 2236), ("barril", 2800, 2240), ("caixote2", 2850, 2084), ("m4_escombro2", 2820, 2234), ("m4_escombro2", 3016, 2234), ("saco", 3120, 2236), ("feno", 3190, 2240))
    # pátio do poço
    _varios(s, ("poco", 3890, 1400), ("m4_escombro1", 3910, 1470), ("m4_escombro2", 3930, 1660), ("tenda1", 3680, 1330), ("fogueira", 3690, 1560), ("caixote1", 3630, 1820), ("barril", 3920, 1820), ("saco", 3890, 1826), ("totem", 3636, 1720), ("coluna2", 3640, 1630), ("ossos", 3830, 1690), ("caixote2", 3930, 1790))
    # torre leste (sossego)
    _varios(s, ("m4_catre1", 3430, 2130), ("m4_catre2", 3430, 2330), ("caixote1", 3760, 2320), ("barril", 3730, 2326), ("braseiro", 3480, 2080), ("m4_mesa_papeis", 3560, 2320), ("saco", 3700, 2320))
    # ameia leste
    _varios(s, ("caixote2", 3772, 880), ("barril", 3880, 1080), ("saco", 3866, 1096), ("caixote1", 3772, 1200), ("caixote1", 3876, 660), ("braseiro", 3770, 660), ("ossos", 3830, 940))
    # ala do marechal: mesa de guerra, tapete, estandartes do selo
    for x in (3170, 3330, 3500, 3670, 3800):
        s.por("estandarte", x, 232)
    _varios(s, ("m4_mesa_mapa", 3500, 300), ("m4_tapete_h", 3432, 400), ("m4_tapete_h", 3568, 400), ("m4_estante1", 3250, 232), ("m4_estante2", 3590, 232), ("cavalete", 3130, 250), ("cavalete", 3740, 250), ("coluna3", 3110, 380), ("coluna3", 3240, 580), ("coluna3", 3610, 580), ("coluna1", 3850, 380), ("braseiro", 3400, 250), ("braseiro", 3860, 250), ("caixote1", 3100, 570), ("caixote2", 3130, 580), ("barril", 3096, 540), ("m4_mesa_papeis", 3700, 580), ("saco", 3160, 582))


def _salao(s):
    """Antessala e salão como sempre foram: o cenário da luta do chefe."""
    for x in (690, 1102):
        s.por("coluna3", x, 740)
        s.por("coluna1", x, 840)
        s.por("braseiro", x + (50 if x < 896 else -50), 716)
    for x in (826, 966):
        s.por("estandarte", x, 696)
    for dx, dy in ((-236, -110), (-250, 40), (-226, 170), (236, -110), (250, 40), (226, 170)):
        s.por("coluna3" if dy != 40 else "coluna1", 896 + dx, 372 + dy)
    for x in (800, 992):
        s.por("estandarte", x, 190)
    s.por("braseiro", 1052, 216)
    s.por("fenda", 726, 190)
    s.marca(726, 240, 60, 60)
    s.por("obelisco", 896, 208)
    s.marca(896, 372, 190, 140)


def povoar(s):
    _salao(Afastada(s, SX, SY))
    _campo(s)
    _oeste(s)
    _jardim(s)
    _leste(s)
    for x0, y0, x1, y1 in SALAS:  # pedra solta não cai em porta nem em corredor
        if min(x1 - x0, y1 - y0) <= 150:
            s.marca((x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2 + 26, (y1 - y0) / 2 + 26)
    s.espalhar(["pedra2", "pedra4"], 90, -30, -8, 110)
