"""Cripta do Segundo Santuário: uma catedral debaixo da terra, erguida em volta do Santuário partido. Níveis 34 a 40.

A planta é a de uma igreja: escadaria ao sul, nave, descida, antecâmara e, no fundo, o altar redondo dentro de um deambulatório.
A oeste ficam os mortos comuns (ossário, catacumbas, columbário, capela dos berços); a leste, a água e os que tinham nome (sarcófagos, cisternas, seda, arquivo).
Cada ala dá a volta e torna ao eixo; do ossário e dos sarcófagos também se sobe sem passar pelo Capitão."""
import math

ID, NOME, AMBIENTE = "mourning-04", "Cripta do Segundo Santuário", "cripta"
COLS, LINS = 136, 136
CX = 2176  # eixo da igreja
INICIO = (CX, 4190)
ALTAR = (CX, 760)


def redondo(cx, cy, rx, ry, furo=None, passo=28):
    """Sala redonda em fatias retas; com `furo` (rx, ry), um corredor em anel."""
    fatias = []
    n = math.ceil(ry / passo)
    for i in range(-n, n):
        y0, y1 = max(-ry, i * passo), min(ry, (i + 1) * passo)
        meio = (y0 + y1) / 2
        fora = rx * math.sqrt(max(0, 1 - (meio / ry) ** 2))
        dentro = furo[0] * math.sqrt(max(0, 1 - (meio / furo[1]) ** 2)) if furo and abs(meio) < furo[1] else 0
        # as fatias se sobrepõem um pouco, para não sobrar parede entre elas
        if dentro:
            fatias += [(cx - fora, cy + y0 - 8, cx - dentro, cy + y1 + 8), (cx + dentro, cy + y0 - 8, cx + fora, cy + y1 + 8)]
        else:
            fatias.append((cx - fora, cy + y0 - 8, cx + fora, cy + y1 + 8))
    return [f for f in fatias if f[2] - f[0] > 40]


# catacumbas: ruas cruzadas
RUAS_X, RUAS_Y, RUA = (300, 617, 933, 1250), (1900, 2183, 2467, 2750), 150
VESTIBULO, NAVE, DESCIDA, ANTECAMARA = (1836, 3500, 2516, 3760), (1716, 2520, 2636, 3400), (1896, 2020, 2456, 2400), (1856, 1500, 2496, 1880)
OSSARIO, SARCOFAGOS = (300, 3060, 1120, 3740), (3230, 3060, 4050, 3740)
CISTERNA, COLUMBARIO, CAPELA, OFICINA = (2960, 1840, 4060, 2900), (760, 1240, 1260, 1640), (620, 480, 1260, 1040), (200, 1180, 600, 1660)
SEDA, ARQUIVO, SELADA, CAPELINHA = (3060, 1230, 3660, 1640), (3092, 480, 3700, 1040), (3780, 1120, 4150, 1660), (2590, 2020, 2850, 2330)
SALAS = [
    (2076, 3740, 2276, 4010), VESTIBULO, (2096, 3390, 2256, 3510), NAVE,
    (1110, 3560, 1846, 3690), (2506, 3560, 3240, 3690), OSSARIO, SARCOFAGOS, (1110, 3160, 1726, 3290), (2626, 3160, 3240, 3290),  # alas do sul
    *[(x, RUAS_Y[0], x + RUA, RUAS_Y[-1] + RUA) for x in RUAS_X], *[(RUAS_X[0], y, RUAS_X[-1] + RUA, y + RUA) for y in RUAS_Y], (617, 2183, 1083, 2617),
    (617, 2890, 767, 3070), (1390, 2750, 1726, 2900), (1390, 2183, 1906, 2333),
    CISTERNA, (2626, 2740, 2970, 2890), (3435, 2890, 3585, 3070),
    (2096, 2390, 2256, 2530), DESCIDA, (2446, 2130, 2600, 2260), CAPELINHA, (2840, 2130, 2970, 2260),
    (2096, 1870, 2256, 2030), ANTECAMARA, (2096, 1370, 2256, 1510),
    COLUMBARIO, (933, 1630, 1083, 1910), (933, 1030, 1083, 1250), (1250, 1500, 1866, 1630), CAPELA, (1250, 690, 1490, 830),
    OFICINA, (300, 1650, 450, 1910), (300, 780, 450, 1190), (300, 780, 630, 920),
    SEDA, (3300, 1630, 3450, 1850), (3300, 1030, 3450, 1240), (2486, 1500, 3070, 1630), ARQUIVO, (2862, 690, 3102, 830),
    SELADA, (3880, 1650, 4030, 1850), (3880, 700, 4030, 1130), (3690, 700, 4030, 850),
    *redondo(*ALTAR, 720, 640, (560, 480)), *redondo(*ALTAR, 440, 360), (2096, 1080, 2256, 1300), (1560, 690, 1780, 830), (2572, 690, 2792, 830),
]
ZONA = ("tijolo", 0, 0, 1e9, 3960)
CAMINHOS = {"sul": ([(CX, 4440), (CX, 4340), (CX - 6, 4180), (CX + 4, 4060), (CX, 3930)], 40),
            "covas": ([(CX, 4170), (1950, 4200), (1800, 4150)], 22), "covas-leste": ([(CX, 4170), (2400, 4190), (2550, 4140)], 22)}
ABERTOS = [(CX, 4140, 480, 175), (1760, 4140, 230, 130), (2592, 4140, 230, 130)]
LAJES = (ALTAR[0], ALTAR[1] + 30, 330)
LAGOS = [(3510 + dx, 2370 + dy, 175, 150) for dx in (-250, 250) for dy in (-255, 255)]
SAIDAS = [(CX, 4352)]
BORDO = 0
SOIS = ()
# nome, inimigo, x, y, raio, quantos, (nível mín., máx.), volta em s
INIMIGOS = [
    # alas do sul
    ("corredor-oeste", "bonewalker", 1430, 3625, 70, 3, (34, 35), 16), ("corredor-leste", "bonewalker", 2920, 3625, 70, 3, (34, 35), 16),
    ("nave", "bonewalker", 2176, 3180, 130, 4, (34, 35), 14), ("nave-oeste", "bonewalker", 1960, 2920, 110, 3, (34, 36), 14), ("nave-leste", "bone-archer", 2400, 2920, 110, 3, (34, 36), 18),
    ("nave-fundo", "bone-raider", 2176, 2690, 110, 3, (35, 36), 16),
    ("ossario", "bonewalker", 540, 3560, 120, 4, (35, 36), 14), ("ossario-morto", "drowned", 900, 3420, 110, 3, (35, 36), 16), ("ossario-fundo", "bone-raider", 480, 3220, 110, 3, (35, 37), 16),
    ("tumbas", "bonewalker", 3500, 3560, 120, 4, (35, 36), 14), ("tumbas-arco", "bone-archer", 3860, 3420, 110, 3, (35, 37), 18), ("tumbas-fundo", "bone-raider", 3420, 3200, 100, 3, (35, 37), 16),
    # catacumbas
    ("catacumba-praca", "bone-raider", 850, 2400, 150, 4, (35, 37), 14), ("catacumba-1", "bonewalker", 375, 2825, 80, 3, (35, 36), 14), ("catacumba-2", "drowned", 1250, 2660, 80, 3, (35, 36), 16),
    ("catacumba-3", "bonewalker", 375, 2380, 80, 3, (35, 37), 14), ("catacumba-4", "bog-witch", 1325, 2060, 80, 2, (36, 37), 20), ("catacumba-5", "bone-archer", 692, 1975, 90, 3, (36, 37), 18),
    ("catacumba-6", "web-spinner", 375, 2030, 80, 2, (36, 37), 16),
    # cisternas
    ("cisterna", "drowned", 3510, 2370, 110, 4, (35, 37), 14), ("cisterna-colosso", "drowned-hulk", 3890, 2370, 80, 2, (36, 38), 24), ("cisterna-sul", "drowned", 3250, 2820, 70, 3, (35, 37), 14),
    ("cisterna-norte", "drowned", 3480, 1920, 80, 3, (36, 37), 14), ("cisterna-bruxa", "bog-witch", 3860, 2820, 70, 2, (36, 37), 20), ("cisterna-oeste", "drowned-hulk", 3190, 2370, 60, 1, (36, 37), 24),
    # passagens entre as alas
    ("passagem-ossario", "bonewalker", 1420, 3225, 65, 3, (34, 36), 16), ("passagem-tumbas", "bone-archer", 2930, 3225, 65, 2, (34, 36), 18), ("passagem-catacumba", "drowned", 1540, 2825, 70, 3, (35, 36), 16),
    ("passagem-capitao", "bonewalker", 1620, 2258, 70, 3, (36, 37), 16), ("passagem-tanques", "drowned", 2800, 2815, 70, 2, (35, 36), 16), ("passagem-carpideiras", "bone-raider", 1560, 1565, 65, 2, (37, 38), 16),
    # o Capitão guarda a descida
    ("capitao", "bone-captain", 2176, 2170, 50, 1, (37, 37), 300), ("capitao-escolta", "bone-archer", 2010, 2260, 80, 2, (36, 37), 20),
    # em volta do Santuário
    ("capela", "bog-witch", 940, 700, 120, 3, (37, 38), 18), ("capela-morto", "drowned", 780, 900, 100, 3, (37, 38), 16),
    ("seda", "spider-black", 3400, 1440, 130, 4, (37, 38), 14), ("seda-fio", "web-spinner", 3180, 1380, 80, 3, (37, 38), 16),
    ("arquivo", "bone-raider", 3280, 880, 100, 3, (37, 39), 16), ("arquivo-arco", "bone-archer", 3560, 680, 90, 3, (37, 39), 18),
    ("selada", "drowned-hulk", 3960, 1400, 110, 3, (38, 39), 24), ("selada-porta", "bone-raider", 3955, 920, 70, 2, (38, 39), 16),
    ("coveiro", "grave-warden", 390, 1430, 60, 1, (39, 39), 300), ("coveiro-passagem", "bonewalker", 375, 950, 70, 3, (37, 38), 16),
    ("antecamara-guarda", "bone-guard", 2176, 1700, 130, 2, (38, 39), 300), ("antecamara-leste", "bone-archer", 2700, 1565, 65, 2, (37, 38), 18),
    ("anel-sul-oeste", "bonewalker", 1700, 1160, 80, 3, (38, 40), 16), ("anel-sul-leste", "bonewalker", 2652, 1160, 80, 3, (38, 40), 16),
    ("anel-oeste", "bone-raider", 1560, 480, 75, 3, (38, 40), 16), ("anel-leste", "bone-raider", 2792, 480, 75, 3, (38, 40), 16),
    ("anel-norte-oeste", "bog-witch", 1960, 225, 75, 2, (39, 40), 20), ("anel-norte-leste", "spider-black", 2392, 225, 75, 3, (39, 40), 16),
    ("altar", "morvana", ALTAR[0], ALTAR[1] - 60, 30, 1, (40, 40), 600),
]
MORADORES = []
PAPEIS = [("d-ordem", 440, 3150), ("d-ruptura", 2380, 620)]
PASSAGENS = [("sul", 2126, 4322, 100, 30, "mourning-02", "norte", (CX, 4262))]
MARCOS = [("marco-cripta", "Marco da Cripta", 1950, 3610), ("marco-descida", "Marco da Descida", 2720, 2120), ("marco-columbario", "Marco do Columbário", 860, 1400)]
LUGARES = [("degraus", "Entrada da Cripta", CX, 3900, 220), ("nave", "Nave dos Ossos", CX, 2960, 420), ("ossario", "Ossário", 710, 3400, 350), ("altar", "Altar do Pranto", *ALTAR, 380),
           ("sarcofagos", "Ala dos Sarcófagos", 3640, 3400, 350), ("catacumbas", "Catacumbas", 850, 2400, 420), ("cisternas", "Cisternas Mudas", 3510, 2370, 460), ("descida", "A Descida", CX, 2210, 240),
           ("columbario", "Columbário", 1010, 1440, 230), ("capela", "Capela dos Berços", 940, 760, 280), ("oficina", "Oficina do Coveiro", 400, 1420, 220), ("seda", "Câmara da Seda", 3360, 1435, 250),
           ("arquivo", "Arquivo dos Nomes", 3396, 760, 280), ("selada", "Tumba Selada", 3965, 1390, 230), ("antecamara", "Antecâmara das Carpideiras", CX, 1690, 260), ("anel", "Deambulatório", CX, 1310, 150)]


def varios(s, *itens):
    for nome, x, y in itens:
        s.por(nome, x, y)


def parede(s, sala, nomes, passo, fora=()):
    """Enfeita a face da parede do fundo de uma sala, pulando as portas (`fora`: trechos de x)."""
    x0, y0, x1, _ = sala
    n = int((x1 - x0 - 40) // passo)
    for i in range(n):
        x = (x0 + x1) / 2 + (i - (n - 1) / 2) * passo
        if not any(a - 66 < x < b + 66 for a, b in fora):
            s.por(nomes[i % len(nomes)], x, y0 - 1)


def patio(s):
    # do lado de fora: as covas novas e a boca da escada
    varios(s, ("carpideira", 2030, 4050), ("carpideira", 2322, 4050), ("velas", 2060, 4082), ("velas", 2292, 4082), ("lanterna", 2070, 4240), ("lanterna", 2290, 4240),
           ("m8_cova", 1730, 4180), ("m8_cova", 2610, 4180), ("m8_caixao1", 1830, 4070), ("placa", 2360, 4130))
    for i, (x, y) in enumerate(((1590, 4110), (1650, 4064), (1900, 4060), (1850, 4236), (1630, 4200), (2470, 4060), (2550, 4056), (2700, 4070), (2750, 4150), (2490, 4240))):
        s.por(f"lapide{i % 3 + 1}", x, y)
    s.por("m8_escada", CX, 3860)


def nave(s):
    x0, y0, x1, y1 = NAVE
    # vestíbulo
    parede(s, VESTIBULO, ["m8_relevo", "m8_nichos1"], 150, [(2096, 2256)])
    varios(s, ("braseiro", 2070, 3540), ("braseiro", 2282, 3540), ("carpideira", 2440, 3560), ("m8_caixao1", 1880, 3570), ("velas", 2380, 3570), ("velas", 2490, 3740))
    # nave: duas filas de colunas, passadeira de luto e bancos de ossos nas laterais
    for i, y in enumerate((2720, 2930, 3140, 3350)):
        for x in (x0 + 210, x1 - 210):
            s.por(f"m8_coluna{1 + (i + (x > CX)) % 2}", x, y)
    for y in (2620, 2820, 3020, 3220):
        s.por("m8_tapete", CX, y)
    parede(s, NAVE, ["m8_nichos1", "m8_nichos2", "m8_nichos3"], 140, [(2096, 2256)])
    varios(s, ("braseiro", 2060, 2560), ("braseiro", 2292, 2560), ("m8_ossario2", 1790, 2990), ("m8_ossario2", 2562, 2990), ("m8_ossario2", 1790, 3080), ("m8_ossario2", 2562, 3080),
           ("coluna_caida", 2030, 3350), ("m8_caixao2", 1800, 2640), ("m8_caixao2", 2552, 2640), ("ossos", 2080, 2800), ("ossos", 2290, 3040), ("ossos", 1840, 3340), ("ossos", 2520, 3350), ("braseiro", 1760, 3370), ("braseiro", 2592, 3370))
    for sala, fora in (((1110, 3560, 1846, 3690), ()), ((2506, 3560, 3240, 3690), ()), ((1110, 3160, 1726, 3290), ()), ((2626, 3160, 3240, 3290), ())):
        parede(s, sala, ["m8_nichos2", "m8_nichos3", "m8_nichos1"], 176, fora)


def alas(s):
    # ossário: muros de ossos em fileiras desencontradas, com passagem larga entre eles
    parede(s, OSSARIO, ["m8_nichos1", "m8_nichos2"], 140, [(617, 767)])
    for y, xs in ((3330, (370, 502, 634, 1010)), (3480, (640, 772, 1050)), (3650, (366, 700, 832))):
        for x in xs:
            s.por("m8_ossario1", x, y)
    varios(s, ("velas", 400, 3110), ("velas", 480, 3120), ("ossos", 560, 3260), ("ossos", 860, 3180), ("ossos", 960, 3580), ("ossos", 460, 3440), ("m8_ossario2", 900, 3110), ("m8_ossario2", 1000, 3110), ("lanterna", 340, 3120), ("lanterna", 1098, 3560), ("m8_caixao1", 1080, 3110))
    # ala dos sarcófagos: três fileiras alinhadas, alguns abertos por dentro
    parede(s, SARCOFAGOS, ["m8_relevo", "m8_nichos3"], 140, [(3435, 3585)])
    for j, y in enumerate((3310, 3500, 3700)):
        for i, x in enumerate((3350, 3510, 3670, 3830, 3980)):
            if (i, j) not in ((1, 1), (3, 0), (2, 2), (0, 0)):
                s.por("sarcofago2" if (i * 3 + j * 5) % 4 == 1 else "sarcofago1", x, y)
    varios(s, ("carpideira", 3300, 3130), ("carpideira", 4000, 3130), ("velas", 3680, 3100), ("velas", 3760, 3100), ("ossos", 3520, 3480), ("ossos", 3830, 3250), ("braseiro", 3280, 3710), ("braseiro", 4020, 3560))


def catacumbas(s):
    # nichos em todas as faces de parede das ruas
    k = 0
    for y in RUAS_Y:
        for a, b in zip(RUAS_X, RUAS_X[1:]):
            if y == 2467 and a == 617:
                continue
            k += 1
            s.por(f"m8_nichos{k % 3 + 1}", (a + RUA + b) / 2, y - 1)
    s.por("m8_nichos1", 692, 1899)
    s.por("m8_nichos2", 1325, 1899)
    # praça: um altar pobre, de velas e caixões
    varios(s, ("m8_ossario1", 850, 2420), ("velas", 756, 2430), ("velas", 944, 2430), ("m8_caixao2", 700, 2560), ("m8_caixao1", 1040, 2240), ("braseiro", 640, 2215), ("braseiro", 1060, 2600), ("ossos", 740, 2320), ("ossos", 980, 2500),
           ("lanterna", 312, 2850), ("lanterna", 1385, 2180), ("ossos", 400, 2660), ("ossos", 1330, 2420), ("ossos", 1000, 2830), ("m8_caixao1", 1376, 1960), ("velas", 330, 1925), ("velas", 1372, 2560),
           ("teia_chao1", 390, 2060), ("casulo2", 322, 2140), ("ossos", 560, 1980), ("m8_caixao1", 322, 2520))


def cisternas(s):
    # quatro tanques; tábuas no cruzamento
    parede(s, CISTERNA, ["m8_nichos3", "m8_relevo"], 158, [(3300, 3450), (3880, 4030)])
    for y in (2085, 2189, 2293, 2447, 2551, 2655):
        s.por("passarela_v", 3510, y)
    for x in (3180, 3298, 3416, 3604, 3722, 3840):
        s.por("passarela", x, 2370)
    varios(s, ("m8_coluna1", 3020, 1920), ("m8_coluna2", 4010, 2060), ("m8_coluna1", 3020, 2800), ("lanterna", 3450, 2160), ("lanterna", 3570, 2600), ("lanterna", 3590, 2310), ("barco", 3024, 2250), ("m8_caixao2", 3370, 2870),
           ("ossos", 3380, 1910), ("ossos", 3980, 2500), ("caldeirao", 4020, 2840), ("velas", 3976, 2870), ("carpideira", 3000, 2060), ("ossos", 3000, 2560))


def eixo(s):
    # a descida: degraus, estandartes e os braseiros do Capitão
    parede(s, DESCIDA, ["m8_relevo", "m8_nichos2"], 140, [(2096, 2256)])
    s.por("m8_escada", CX, 1950)
    s.por("m8_tapete", CX, 2310)
    s.por("m8_tapete", CX, 2160)
    varios(s, ("braseiro", 2070, 2062), ("braseiro", 2282, 2062), ("estandarte", 1950, 2090), ("estandarte", 2394, 2090), ("m8_coluna1", 1950, 2380), ("m8_coluna2", 2402, 2380), ("ossos", 2300, 2340), ("ossos", 2070, 2200))
    parede(s, CAPELINHA, ["m8_relevo"], 140)
    varios(s, ("velas", 2630, 2060), ("velas", 2820, 2060), ("m8_berco2", 2630, 2310), ("lanterna", 2820, 2300))
    # antecâmara: as carpideiras em fila, viradas para quem passa
    parede(s, ANTECAMARA, ["m8_nichos1", "m8_relevo"], 140, [(2096, 2256)])
    for x, y in ((2030, 1572), (2322, 1572), (1910, 1720), (2442, 1720), (1910, 1860), (2442, 1860)):
        s.por("carpideira", x, y)
    varios(s, ("braseiro", 2050, 1850), ("braseiro", 2302, 1850), ("velas", 1960, 1560), ("velas", 2390, 1560), ("ossos", 2260, 1790))
    for y in (1760, 1560, 1410):
        s.por("m8_tapete", CX, y)
    parede(s, (1250, 1500, 1866, 1630), ["m8_nichos3", "m8_nichos2"], 170)
    parede(s, (2486, 1500, 3070, 1630), ["m8_nichos2", "m8_nichos1"], 170)


def alas_do_norte(s):
    parede(s, COLUMBARIO, ["m8_nichos1", "m8_nichos3", "m8_nichos2"], 134, [(933, 1083)])
    varios(s, ("m8_ossario2", 1180, 1330), ("lanterna", 1220, 1440), ("velas", 790, 1290), ("lapide1", 800, 1610), ("lapide3", 870, 1616), ("lapide2", 1140, 1610), ("m8_caixao1", 1210, 1620))
    # capela dos berços: fileiras de berços de pedra diante de uma carpideira
    parede(s, CAPELA, ["m8_relevo", "m8_nichos2"], 140)
    for j, y in enumerate((620, 740, 860, 980)):
        for i, x in enumerate((680, 780, 1100, 1200)):
            if not (x == 1200 and y in (740, 860)):
                s.por("m8_berco2" if (i + j * 3) % 5 == 0 else "m8_berco1", x, y)
    varios(s, ("carpideira", 940, 570), ("velas", 880, 566), ("velas", 1000, 566), ("braseiro", 650, 530), ("braseiro", 1230, 530), ("ossos", 960, 900))
    # oficina do coveiro
    parede(s, OFICINA, ["m8_nichos2"], 140, [(300, 450)])
    varios(s, ("m8_bancada", 510, 1290), ("m8_caixao1", 232, 1280), ("m8_caixao1", 270, 1270), ("m8_caixao2", 540, 1500), ("m8_caixao2", 530, 1570), ("m8_cova", 262, 1520), ("lapide1", 560, 1370), ("lapide2", 530, 1390), ("lanterna", 220, 1620), ("barril", 570, 1640), ("caixote1", 540, 1646), ("ossos", 420, 1590))
    # câmara da seda: a mata desceu até aqui
    parede(s, SEDA, ["m8_nichos3"], 140, [(3300, 3450)])
    varios(s, ("teia_chao1", 3360, 1440), ("teia_chao2", 3560, 1380), ("teia_chao1", 3160, 1560), ("teia1", 3190, 1290), ("teia2", 3560, 1290), ("casulo1", 3090, 1420), ("casulo2", 3110, 1290), ("casulo1", 3630, 1400), ("casulo2", 3620, 1480), ("ovos1", 3600, 1610), ("ovos2", 3230, 1625), ("ovos2", 3520, 1620), ("casulo1", 3640, 1300), ("ossos", 3440, 1520))
    # arquivo: estantes em duas fileiras
    parede(s, ARQUIVO, ["m8_nichos1", "m8_relevo"], 140)
    for x in (3220, 3342, 3464, 3586):
        s.por(f"m8_estante{1 + x % 4 // 2}", x, 590)
    for x in (3190, 3312, 3520, 3642):
        if x != 3190:
            s.por(f"m8_estante{1 + x % 3 % 2}", x, 990 if x != 3312 else 780)
    s.por("m8_estante1", 3434, 780)
    varios(s, ("m8_estante2", 3190, 990), ("velas", 3130, 540), ("lanterna", 3670, 640), ("caixote2", 3120, 640), ("ossos", 3580, 860), ("saco", 3660, 900))
    # tumba selada: um sarcófago só, e o que restou de quem o guardava
    parede(s, SELADA, ["m8_relevo"], 122, [(3880, 4030)])
    varios(s, ("sarcofago2", 3830, 1330), ("sarcofago1", 4110, 1330), ("m8_ossario2", 3840, 1480), ("m8_ossario2", 4100, 1600), ("braseiro", 3810, 1170), ("braseiro", 4120, 1170), ("velas", 3820, 1630), ("ossos", 3990, 1300), ("ossos", 3900, 1560))


def altar(s):
    x, y = ALTAR
    s.por("m8_santuario", x, y - 210)
    s.marca(x, y + 30, 240, 165)
    for g in (150, 122, 58, 30, 212, 328, 188, 352):  # colunas na volta da sala, fora das três portas
        a = math.radians(g)
        if g not in (188, 352):
            s.por(f"m8_coluna{1 + g // 10 % 2}", x + math.cos(a) * 386, y + math.sin(a) * 308 + 16)
    for i, (dx, dy) in enumerate(((-268, -196), (-200, -240), (200, -240), (268, -196))):
        s.por("m8_berco2" if i % 2 else "m8_berco1", x + dx, y + dy)
    varios(s, ("braseiro", x - 130, y - 190), ("braseiro", x + 130, y - 190), ("braseiro", x - 112, y + 318), ("braseiro", x + 112, y + 318))
    # deambulatório: velas junto da parede de dentro, relevos ao norte
    for i, g in enumerate(range(8, 360, 16)):
        a = math.radians(g)
        if abs(g - 90) < 14 or min(g, 360 - g) < 12 or abs(g - 180) < 12:
            continue
        s.por(("velas", "lapide1", "velas", "ossos", "m8_caixao1")[i % 5] if g > 180 or i % 2 else "velas", x + math.cos(a) * 592, y + math.sin(a) * 512 + 8)
    s.por("m8_relevo", x, 111)
    s.por("m8_relevo", x - 200, 135)
    s.por("m8_relevo", x + 200, 135)


def povoar(s):
    patio(s)
    nave(s)
    alas(s)
    catacumbas(s)
    cisternas(s)
    eixo(s)
    alas_do_norte(s)
    altar(s)
    for it in list(s.itens):  # nada cresce em cima de tábua, degrau e passadeira
        if it["nome"].startswith(("m8_tapete", "m8_escada", "passarela")):
            rx, ry = {"m8_tapete": (62, 106), "m8_escada": (104, 94), "passarela": (66, 38), "passarela_v": (40, 60)}[it["nome"]]
            s.marca(it["x"], it["y"], rx, ry)
    s.espalhar(["pedra2", "ossos", "pedra4"], 60, -26, -8, 190)
