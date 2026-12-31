"""Vila Submersa: uma vila grande que a enchente esvaziou. Níveis 25 a 35.

Ruas calçadas em quarteirões dentro de um muro, com a praça alagada no meio e o Canal Grande a leste. O cemitério ocupa todo o oeste, com a igreja no alto;
o porto velho fica do outro lado do canal. Entra-se pelo sul, no nível mais baixo; a noroeste fica o Sineiro e ao norte, no fim das estátuas, a cripta."""
ID, NOME, AMBIENTE = "mourning-02", "Vila Submersa", "pantano"
COLS, LINS = 160, 128
INICIO = (2560, 3900)

# --- a vila: retângulos (x0, y0, x1, y1). O que está em RUAS é calçado; os QUINTAIS são relva de beira reta; MUROS é parede maciça
RUAS = [
    (2490, 850, 2630, 2010), (2490, 2560, 2630, 3680),                                   # Rua Direita
    (2180, 1990, 2940, 2570),                                                            # praça
    (1300, 2210, 3360, 2340), (3440, 2210, 4180, 2340),                                  # rua do portão oeste e rua do porto
    (1300, 1390, 3360, 1510), (1300, 2990, 3360, 3110),                                  # rua de cima e rua de baixo
    (1700, 1390, 1820, 3110),                                                            # Rua do Poente
    (3200, 1150, 3360, 3600), (3440, 1150, 3590, 3450),                                  # as duas margens do canal
    (1910, 1575, 2400, 1850), (3590, 2340, 4790, 2560)]                                  # mercado e esplanada do porto
MUROS = [(1400, 930, 2490, 1020), (2630, 930, 3200, 1020), (1400, 3480, 2490, 3570), (2630, 3480, 3200, 3570),
         (1400, 930, 1490, 1390), (1400, 1510, 1490, 2210), (1400, 2340, 1490, 2990), (1400, 3110, 1490, 3570)]
IGREJA = (290, 170, 1130, 930)
NAVE = [(400, 290, 1020, 830), (640, 800, 780, 1000), (1000, 440, 1200, 570)]            # salão, porta da frente e porta da sacristia
QUINTAIS = [(1490, 1020, 3210, 3480), (3190, 1020, 3600, 3600), (110, 1090, 1400, 3440), (1480, 3560, 3210, 3650), (290, 920, 1310, 1100), (1140, 790, 1310, 930)]
ZONA, ZONA_MAIS = ("tijolo", *RUAS[0]), [*RUAS[1:], *MUROS, IGREJA]
SALAS = [*RUAS, *NAVE, *QUINTAIS]

RIACHO = [(3290, -60), (3310, 120), (3330, 300), (3340, 440), (3360, 640), (3390, 860), (3400, 1100), (3400, 1450), (3400, 1860), (3400, 2275), (3400, 2660), (3400, 3050), (3396, 3350),
          (3370, 3580), (3350, 3790), (3340, 3960), (3330, 4160)]
PONTES = [(3340, 440), (3400, 1450), (3400, 2275), (3400, 3050), (3350, 3790)]


LAGOS = [(2560, 2275, 212, 112), (1972, 2682, 112, 44), (2322, 2682, 124, 44),
         *[(x, y, 236, 80) for x in (3970, 4556) for y in (2698, 2960)], (4420, 560, 345, 160), (3800, 330, 170, 70), (3840, 1640, 135, 60), (1660, 3850, 120, 54), (560, 3730, 130, 60), (4640, 3860, 150, 70)]
LAJES = (2560, 420, 165)
CAMINHOS = {
    "sul": ([(2560, 4140), (2560, 4040), (2556, 3900), (2564, 3780), (2560, 3650)], 28),
    "estatuas": ([(2560, 880), (2556, 760), (2564, 620), (2560, 480), (2560, 330), (2560, 180), (2560, -40)], 28),
    "porto": ([(4150, 2275), (4400, 2284), (4700, 2270), (4950, 2275), (5160, 2275)], 26),
    "alameda": ([(1380, 2275), (1100, 2275), (760, 2275), (440, 2275), (190, 2275)], 26),
    "avenida": ([(760, 3400), (760, 3050), (760, 2600), (760, 2275), (760, 1800), (760, 1450), (740, 1200), (712, 960)], 26),
    "cruzes": ([(1380, 1450), (1100, 1450), (760, 1450), (400, 1450)], 20),
    "coveiro": ([(1380, 3050), (1080, 3050), (760, 3050), (380, 3050)], 20),
    "sacristia": ([(1180, 505), (1320, 500), (1500, 470), (1720, 460), (1960, 440), (2180, 400), (2400, 420)], 20),
    "atalho": ([(1330, 1180), (1290, 1020), (1330, 860), (1420, 700), (1560, 560)], 18),
    "bruxas": ([(2720, 420), (2900, 470), (3110, 450), (3340, 441), (3540, 450), (3760, 510), (3960, 560)], 20),
    "margem-alta": ([(3280, 1180), (3230, 1000), (3130, 820), (3060, 640), (2960, 490)], 18),
    "travessia": ([(3960, 560), (4030, 760), (4180, 940), (4400, 1080)], 20),
    "pescadores": ([(4400, 1080), (4380, 1300), (4330, 1500), (4340, 1720), (4300, 1900), (4290, 2090), (4300, 2280)], 20),
    "pomar": ([(3560, 1450), (3740, 1440), (3940, 1470), (4140, 1540), (4330, 1560)], 18),
    "pomar-alto": ([(3520, 1180), (3640, 1040), (3790, 900), (3960, 820), (4060, 780)], 16),
    "passadico": ([(3700, 2828), (3965, 2828), (4262, 2828), (4560, 2828), (4850, 2828)], 14),
    "cais": ([(4262, 2520), (4262, 2700), (4262, 2900), (4262, 3080), (4250, 3300), (4180, 3500)], 24),
    "leste-sul": ([(4920, 2300), (4940, 2560), (4920, 2840), (4880, 3100), (4760, 3330), (4500, 3480), (4180, 3560)], 18),
    "estaleiro": ([(2590, 3760), (2800, 3810), (3060, 3780), (3350, 3791), (3640, 3790), (3900, 3700), (4180, 3560)], 20),
    "margem-baixa": ([(3510, 3420), (3550, 3560), (3640, 3680), (3660, 3790)], 18),
    "hortas": ([(2530, 3760), (2300, 3740), (2060, 3760), (1820, 3720), (1500, 3720), (1200, 3680), (980, 3560), (780, 3380)], 20),
    "vala": ([(980, 3600), (820, 3720), (640, 3860), (360, 3800), (260, 3620), (280, 3380)], 16),
}
CAMPO, BOSQUES = 0.30, 380
FECHADOS = [(2850, 80, 140, 80), (2270, 80, 130, 80)]
ABERTOS = [
    (2560, 3880, 420, 210), (2060, 3790, 420, 190), (1500, 3800, 330, 190), (860, 3700, 320, 190), (420, 3720, 280, 210), (3060, 3800, 260, 180),
    (2560, 450, 420, 265), (2560, 100, 165, 110), (2560, 760, 330, 160), (1740, 460, 450, 270), (1340, 1000, 160, 160), (3800, 480, 380, 290), (3080, 600, 180, 200),
    (4420, 700, 500, 420), (4420, 1120, 460, 230), (4420, 1660, 470, 330), (3850, 1620, 310, 320), (3900, 2080, 340, 150), (4300, 2240, 560, 190), (4780, 2210, 280, 180),
    (4260, 2830, 720, 330), (4900, 2760, 160, 330), (3680, 2900, 130, 420), (4240, 3560, 480, 350), (3960, 3400, 250, 190), (3720, 3780, 260, 180), (4640, 3760, 330, 230), (4960, 2275, 120, 110)]
SAIDAS = [(2560, 4095), (2560, 0), (5119, 2275)]
BORDO = 0
SOIS = ()

# nome, inimigo, x, y, raio, quantos, (nível mín., máx.), volta em s
INIMIGOS = [
    # chegada e hortas
    ("hortas", "bog-toad", 1880, 3790, 120, 4, (25, 26), 14), ("hortas-meio", "drowned", 2160, 3740, 90, 3, (25, 26), 16), ("hortas-oeste", "bog-toad", 1440, 3800, 120, 4, (25, 27), 14), ("hortas-inchado", "toad-bloated", 1240, 3740, 90, 2, (26, 27), 18),
    ("brejo-canal", "bog-toad", 3130, 3850, 110, 4, (25, 26), 14), ("vala", "drowned", 860, 3700, 120, 4, (26, 28), 16), ("vala-sapo", "toad-bloated", 420, 3720, 120, 3, (27, 28), 18),
    # quintais e rua de baixo
    ("quintal-oeste", "drowned", 1720, 3290, 100, 3, (25, 27), 16), ("quintal-meio", "bog-toad", 2100, 3290, 110, 4, (25, 27), 14), ("quintal-leste", "drowned", 2900, 3290, 110, 4, (25, 27), 16),
    ("rua-baixa-oeste", "drowned", 2160, 3050, 90, 3, (26, 27), 16), ("rua-baixa-leste", "drowned", 2900, 3050, 90, 3, (26, 28), 16), ("portao-sul", "drowned", 2560, 3190, 80, 3, (25, 26), 16),
    ("rua-afogada", "bog-toad", 2140, 2790, 100, 4, (26, 28), 14), ("rua-afogada-fundo", "drowned", 2010, 2590, 90, 2, (26, 28), 16),
    ("estalagem", "drowned", 2830, 2750, 110, 4, (26, 28), 16), ("estalagem-colosso", "drowned-hulk", 3040, 2690, 80, 1, (28, 28), 24),
    # praça
    ("praca", "drowned", 2270, 2420, 100, 4, (26, 28), 16), ("praca-leste", "drowned", 2850, 2140, 100, 3, (26, 28), 16), ("praca-sapo", "bog-toad", 2760, 2470, 90, 3, (26, 28), 14), ("praca-colosso", "drowned-hulk", 2340, 2100, 80, 1, (28, 28), 24),
    # ruas do poente, mercado e casa de cura
    ("poente", "bonewalker", 1760, 1900, 80, 3, (27, 29), 16), ("poente-sul", "drowned", 1760, 2640, 80, 3, (26, 28), 16), ("mercado", "bonewalker", 2110, 1720, 130, 5, (28, 29), 16), ("mercado-arco", "bone-archer", 2330, 1640, 80, 2, (28, 29), 18),
    ("cura", "bog-witch", 2920, 1690, 100, 2, (28, 30), 20), ("cura-doentes", "drowned", 2790, 1800, 90, 3, (28, 29), 16), ("rua-cima-oeste", "bonewalker", 2100, 1450, 80, 3, (28, 30), 16), ("rua-cima-leste", "bonewalker", 2920, 1450, 80, 3, (28, 30), 16),
    ("fundos-oeste", "bone-raider", 2060, 1130, 100, 3, (29, 31), 16), ("fundos-leste", "bone-raider", 2920, 1130, 90, 3, (29, 31), 16), ("fundos-canto", "bone-archer", 1590, 1180, 90, 2, (29, 31), 18),
    ("margem-norte", "bone-archer", 3275, 1800, 80, 2, (28, 30), 18), ("margem-sul", "drowned", 3275, 2720, 80, 3, (27, 28), 16), ("outra-margem-norte", "bonewalker", 3520, 1850, 80, 3, (28, 30), 16), ("outra-margem-sul", "drowned", 3520, 2740, 80, 3, (27, 29), 16), ("outra-margem-baixa", "bog-toad", 3520, 3260, 90, 3, (27, 28), 14),
    # porto, estaleiro e pescadores
    ("porto", "bonewalker", 3900, 2420, 110, 4, (28, 30), 16), ("porto-arco", "bone-archer", 4330, 2430, 90, 3, (29, 30), 18), ("porto-colosso", "drowned-hulk", 4262, 3120, 90, 2, (29, 30), 24), ("cais-leste", "drowned", 4920, 2800, 110, 4, (28, 30), 16),
    ("estaleiro", "drowned", 4080, 3560, 120, 4, (28, 29), 16), ("estaleiro-colosso", "drowned-hulk", 4350, 3680, 90, 1, (30, 30), 24), ("estaleiro-sapo", "toad-bloated", 4700, 3720, 110, 3, (28, 30), 18), ("estaleiro-entrada", "bog-toad", 3700, 3800, 110, 3, (27, 28), 14),
    ("pescadores", "drowned", 4340, 1690, 110, 4, (29, 31), 16), ("pescadores-arco", "bone-archer", 4640, 1620, 90, 2, (29, 31), 18), ("pescadores-saque", "bone-raider", 4600, 1880, 90, 3, (29, 31), 16),
    ("pomar", "toad-bloated", 3870, 1500, 100, 3, (28, 30), 18), ("pomar-sul", "bog-toad", 3860, 1800, 100, 4, (28, 30), 14),
    # casa do barqueiro e charco das bruxas
    ("barqueiro", "ferryman", 4420, 1090, 60, 1, (30, 30), 300), ("barqueiro-remadores", "drowned", 4140, 1120, 100, 3, (30, 31), 16), ("barqueiro-bruxa", "bog-witch", 4760, 1060, 100, 2, (30, 31), 20), ("lagoa-leste", "toad-bloated", 4860, 700, 70, 2, (30, 32), 18),
    ("charco", "bog-witch", 3800, 500, 110, 3, (31, 33), 20), ("charco-sapo", "toad-bloated", 3600, 600, 90, 2, (31, 32), 18), ("charco-leste", "drowned-hulk", 4010, 640, 80, 1, (32, 32), 24), ("margem-cripta", "bone-raider", 3070, 620, 100, 3, (31, 33), 16),
    # cripta e refúgio
    ("cripta", "bonewalker", 2380, 470, 100, 4, (32, 34), 16), ("cripta-arco", "bone-archer", 2740, 460, 90, 3, (32, 34), 18), ("cripta-vigia", "bone-guard", 2560, 560, 80, 2, (33, 35), 28),
    ("refugio", "bone-raider", 1840, 450, 120, 4, (31, 33), 16), ("refugio-mortos", "drowned", 1560, 430, 110, 4, (30, 32), 16), ("refugio-vigia", "bone-guard", 2060, 390, 80, 1, (32, 33), 28),
    # cemitério
    ("covas", "bonewalker", 1000, 2280, 90, 4, (27, 29), 16), ("covas-oeste", "bonewalker", 340, 2280, 90, 3, (28, 30), 16), ("covas-pequenas", "bonewalker", 398, 2660, 120, 4, (27, 29), 16), ("covas-pequenas-arco", "bone-archer", 600, 2900, 80, 2, (27, 29), 18),
    ("coveiro", "bonewalker", 1060, 2600, 110, 4, (27, 29), 16), ("coveiro-saque", "bone-raider", 1240, 2880, 80, 2, (29, 30), 16), ("cova-rasa", "drowned", 1040, 3270, 100, 4, (26, 28), 16), ("cova-rasa-oeste", "bonewalker", 420, 3260, 110, 4, (26, 28), 16),
    ("cruzes", "bonewalker", 400, 1870, 120, 5, (29, 31), 16), ("cruzes-arco", "bone-archer", 420, 1600, 80, 2, (29, 31), 18), ("nobres", "bone-guard", 1110, 1900, 100, 2, (31, 33), 28), ("nobres-saque", "bone-raider", 1100, 1640, 80, 3, (30, 32), 16),
    ("adro", "bonewalker", 420, 1230, 110, 4, (30, 32), 16), ("adro-leste", "bone-raider", 1080, 1240, 110, 3, (30, 32), 16),
    ("sineiro", "bell-ringer", 710, 480, 60, 1, (33, 33), 300), ("sineiro-coro", "bone-archer", 520, 640, 80, 2, (32, 33), 18), ("sineiro-vigia", "bone-guard", 900, 690, 80, 2, (32, 34), 28)]
# só fora da vila e do cemitério; as listas vazias deixam dentro deles apenas os grupos postos à mão
REGIOES = [(x, y, []) for x in (760, 1500, 2000, 2560, 3100) for y in (1300, 1800, 2300, 2800, 3300)] + [(x, y, []) for x in (260, 3520) for y in (1300, 1900, 2500, 3100)] + [
    (2560, 3900, []), (700, 400, []), (2560, 450, []), (4262, 2840, []),
    (1700, 3900, [("bog-toad", 3, (25, 27))]), (700, 3850, [("drowned", 3, (26, 28)), ("bog-toad", 3, (26, 28))]), (3000, 3800, [("bog-toad", 3, (25, 27))]),
    (1700, 300, [("bone-raider", 2, (31, 33)), ("bonewalker", 3, (31, 33))]), (3800, 350, [("toad-bloated", 2, (31, 33)), ("bog-witch", 1, (31, 33))]),
    (4650, 500, [("drowned", 3, (30, 32)), ("toad-bloated", 2, (30, 32))]), (4400, 1500, [("bone-raider", 2, (29, 31)), ("drowned", 3, (29, 31))]), (4400, 2300, [("bonewalker", 3, (28, 30))]),
    (4300, 3500, [("drowned", 3, (28, 30)), ("bog-toad", 3, (28, 30))])]
MORADORES = []
PAPEIS = [("d-diario", 3070, 1600), ("d-registro", 1130, 2790)]
PASSAGENS = [("sul", 2510, 4066, 100, 30, "mourning-01", "norte", (2560, 4004)), ("norte", 2510, 0, 100, 30, "mourning-04", "sul", (2560, 110)),
             ("leste", 5090, 2225, 30, 100, "mourning-03", "norte", (5028, 2275))]
MARCOS = [("marco-portao", "Marco do Portão Sul", 2790, 3700), ("marco-poente", "Marco do Poente", 1595, 2140), ("marco-porto", "Marco do Porto Velho", 4790, 2130), ("marco-estatuas", "Marco das Estátuas", 2770, 790)]
LUGARES = [("praca", "Praça Alagada", 2560, 2275, 330), ("covas", "Cemitério das Carpideiras", 760, 2275, 300), ("moinho", "Casa do Barqueiro", 4420, 1060, 260), ("portal", "Degraus da Cripta", 2560, 400, 260),
           ("sineiro", "Igreja do Sino Caído", 710, 560, 300), ("mercado", "Mercado Velho", 2150, 1710, 220), ("cura", "Casa de Cura", 2920, 1620, 220), ("afogada", "Rua Afogada", 2140, 2690, 210), ("estalagem", "Estalagem da Última Hora", 2910, 2720, 210),
           ("porto", "Porto Velho", 4262, 2560, 320), ("estaleiro", "Estaleiro Partido", 4240, 3560, 280), ("pescadores", "Beco dos Pescadores", 4440, 1690, 260), ("charco", "Charco das Bruxas", 3800, 480, 240),
           ("refugio", "Refúgio dos Últimos", 1760, 450, 280), ("pequenas", "Ala das Quarenta e Uma", 398, 2660, 240), ("nobres", "Ala dos Nobres", 1110, 1840, 240), ("hortas", "Hortas Afogadas", 1800, 3780, 280)]

LARG = {"m6_sobrado1": 172, "m6_sobrado2": 154, "m6_sobrado3": 194, "m6_casa1": 150, "m6_casa2": 176, "m6_casa3": 130, "m6_escombro1": 154, "m6_escombro2": 124}


def fila(s, x, pe, nomes):
    """Casas geminadas de frente para a rua, encostadas umas nas outras. Devolve onde a fila termina."""
    for nome in nomes:
        q = LARG[f"m6_{nome}"]
        s.por(f"m6_{nome}", x + q / 2, pe)
        x += q + 4
    return x


def cercado(s, x0, y0, x1, y1, vaos, peca="grade"):
    """Grade (ou mureta) em volta de um terreno. `vaos`: (lado, começo, fim), com lado em n, s, l, o; ali não há cerca."""
    passo = 102 if peca == "grade" else 116
    livre = lambda lado, a, b: any(v == lado and a < q and b > p for v, p, q in vaos)
    for lado, y in (("n", y0), ("s", y1)):
        n = round((x1 - x0) / passo)
        for i in range(n):
            x = x0 + (i + 0.5) * (x1 - x0) / n
            if not livre(lado, x - passo / 2 + 6, x + passo / 2 - 6):
                s.por(f"m6_{peca}{1 + (i * 7 + int(y)) % 5 // 4 if peca == 'grade' else 1 + i % 2}", x, y)
    for lado, x in (("o", x0), ("l", x1)):
        n = round((y1 - y0) / passo)
        for i in range(n):
            y = y0 + (i + 1) * (y1 - y0) / n
            if not livre(lado, y - passo + 6, y - 6):
                s.por(f"m6_{peca}_v", x, y)


def pecas(s, *itens):
    for nome, x, y in itens:
        s.por(nome, x, y)


def vila(s):
    # portões: um pilar de cada lado
    for x, y in ((2478, 3586), (2642, 3586), (2478, 1034), (2642, 1034), (1445, 1380), (1445, 1530), (1445, 2200), (1445, 2360), (1445, 2980), (1445, 3130)):
        s.por("m6_pilar", x, y)
    # rua de cima: a Casa de Cura ocupa a fila de leste
    fila(s, 1845, 1386, ["casa1", "sobrado1", "casa3", "sobrado2"])
    fila(s, 2642, 1386, ["sobrado3", "sobrado2", "sobrado1"])
    s.por("m6_casa2", 1582, 1386)
    # fundos da rua de cima: hortas de panela, varais e lenha
    pecas(s, ("m6_varal", 1920, 1060), ("m6_varal", 2780, 1070), ("m6_canteiro1", 2240, 1100), ("m6_canteiro2", 2360, 1100), ("seca2", 1510, 1080), ("barril", 1880, 1240), ("caixote1", 2440, 1230), ("m6_canteiro1", 3060, 1080), ("saco", 2412, 1240),
          ("barril", 2660, 1240), ("barril", 2684, 1250), ("caixote2", 3150, 1240))
    # mercado: três ruas de bancas
    pecas(s, ("m6_banca1", 1980, 1600), ("m6_banca2", 2120, 1604), ("m6_banca1", 2262, 1600), ("m6_banca3", 1974, 1850), ("m6_banca1", 2104, 1856), ("m6_banca2", 2400, 1740), ("m6_carroca", 1890, 1730), ("caixote1", 2400, 1600), ("caixote2", 2424, 1612), ("barril", 2408, 1630),
          ("saco", 2190, 1612), ("saco", 2040, 1864), ("ossos", 2170, 1760), ("ossos", 2020, 1700), ("lanterna", 1850, 1590), ("lanterna", 2460, 1660))
    fila(s, 1826, 2206, ["casa1", "sobrado3"])
    # praça: sobrados de frente para a água, chafariz no meio, carpideiras nos cantos
    fila(s, 2182, 1992, ["sobrado1", "casa3"])
    fila(s, 2636, 1992, ["sobrado2", "casa1"])
    pecas(s, ("m6_fonte", 2560, 2322), ("barco", 2425, 2270), ("carpideira", 2466, 2064), ("carpideira", 2654, 2064), ("carpideira", 2236, 2560), ("carpideira", 2888, 2560), ("lanterna", 2360, 2030), ("lanterna", 2770, 2030), ("lanterna", 2400, 2560), ("lanterna", 2720, 2560),
          ("m6_banco2", 2360, 2480), ("m6_banco1", 2680, 2120), ("m6_carroca", 2870, 2430), ("ossos", 2440, 2470), ("ossos", 2700, 2200), ("placa", 2390, 2140))
    fila(s, 2946, 2206, ["sobrado3"])
    fila(s, 2946, 2556, ["casa2"])
    # jardim da Casa de Cura: ervas em leiras, macas e luz acesa
    cercado(s, 2660, 1550, 3170, 1846, [("n", 2850, 2990), ("l", 1700, 1846), ("o", 1550, 1700), ("s", 2660, 3170)], "mureta")
    pecas(s, ("m6_canteiro1", 2740, 1620), ("m6_canteiro2", 2740, 1700), ("m6_canteiro2", 3080, 1710), ("m6_canteiro1", 3080, 1790), ("velas", 2830, 1572), ("velas", 3010, 1572), ("caldeirao", 2960, 1872), ("m6_banco1", 2870, 1800), ("m6_banco1", 2972, 1790), ("m6_banco1", 2852, 1620), ("m6_banco2", 2990, 1620), ("lanterna", 2690, 1850), ("lanterna", 3150, 1870), ("m6_varal", 3030, 1920))
    # quintais do poente
    pecas(s, ("m6_casa1", 1572, 1800), ("m6_escombro1", 1574, 2560), ("m6_casa2", 1584, 2960), ("m6_canteiro2", 1560, 1610), ("m6_canteiro1", 1560, 1900), ("m6_canteiro1", 1560, 1980), ("m6_mureta1", 1600, 2660), ("m6_canteiro2", 1580, 2730), ("barril", 1660, 1690), ("saco", 1520, 2400),
          ("seca4", 1530, 2010), ("m6_varal", 1590, 2830), ("lanterna", 1690, 1560), ("lanterna", 1690, 2560), ("lanterna", 1690, 2900), ("espantalho", 1640, 1610))
    # rua afogada: casas dos dois lados e uma travessia de tábuas
    fila(s, 1840, 2548, ["casa2", "casa1"])
    fila(s, 1828, 2986, ["sobrado2", "casa3"])
    fila(s, 2230, 2986, ["casa2"])
    pecas(s, ("passarela_v", 2138, 2682), ("barco", 1965, 2700), ("barco", 2330, 2690), ("lanterna", 2090, 2620), ("lanterna", 2200, 2766), ("m6_escombro2", 2420, 2976), ("barril", 1846, 2866), ("caixote1", 2400, 2590), ("caixote2", 2424, 2600), ("ossos", 2280, 2800), ("m6_banco2", 1920, 2770))
    # estalagem: pátio de carroças
    fila(s, 2645, 2986, ["sobrado3", "casa1", "sobrado1"])
    pecas(s, ("poco", 3130, 2660), ("m6_carroca", 2960, 2620), ("m6_carroca", 2700, 2860), ("barril", 2660, 2640), ("barril", 2684, 2650), ("barril", 2668, 2664), ("caixote1", 2724, 2636), ("feno", 3150, 2850), ("feno", 3120, 2866), ("cavalete", 3060, 2850), ("m6_varal", 2800, 2620), ("ossos", 2900, 2800), ("lanterna", 2648, 2780), ("placa", 2660, 3140))
    # quintais do sul, repartidos por muretas
    for x in (1880, 2290, 2860):
        s.por("m6_mureta_v", x, 3252)
        s.por("m6_mureta_v", x, 3468)
    pecas(s, ("m6_mureta1", 1560, 3160), ("m6_mureta2", 1676, 3160), ("m6_mureta1", 1960, 3160), ("m6_mureta2", 2210, 3160), ("m6_mureta1", 2370, 3160), ("m6_mureta1", 2790, 3160), ("m6_mureta2", 2930, 3160), ("m6_mureta1", 3046, 3160),
          ("m6_canteiro1", 1570, 3240), ("m6_canteiro2", 1570, 3320), ("m6_canteiro1", 1570, 3400), ("m6_canteiro2", 2000, 3420), ("m6_canteiro1", 2120, 3420), ("m6_canteiro1", 3040, 3420), ("m6_canteiro2", 3120, 3240), ("poco", 2390, 3270), ("espantalho", 1800, 3440), ("espantalho", 2210, 3430),
          ("m6_varal", 2970, 3240), ("cipreste2", 2430, 3440), ("seca4", 2690, 3440), ("m6_escombro2", 2380, 3390), ("feno", 1850, 3200), ("barril", 2700, 3240), ("caixote2", 2730, 3240), ("tronco", 2800, 3440))
    # margens do canal: postes e barcos presos
    for y in (1250, 1640, 2050, 2500, 2870, 3330):
        s.por("lanterna", 3222, y)
        s.por("lanterna", 3576, y + 60)
    for x, y in ((3392, 1300), (3410, 1700), (3396, 2060), (3408, 2520), (3394, 2830), (3404, 3260)):
        s.por("barco", x, y)
    pecas(s, ("caixote1", 3222, 1980), ("caixote2", 3246, 1990), ("barril", 3224, 2880), ("saco", 3570, 1660), ("caixote1", 3568, 2600), ("barril", 3570, 2010), ("placa", 3330, 2184), ("placa", 1850, 2380), ("ossos", 3260, 2600), ("ossos", 3520, 1600))


def cemiterio(s):
    # alameda: carpideiras de um lado e do outro
    for x in (240, 440, 620, 900, 1080, 1260):
        s.por("carpideira", x, 2206)
        s.por("carpideira", x, 2356)
    for x, y in ((676, 2206), (844, 2206), (676, 2362), (844, 2362)):
        s.por("m6_pilar", x, y)
    # quatro alas, cada uma com dois portões
    cercado(s, 130, 1540, 690, 2180, [("s", 340, 480), ("l", 1700, 1880), ("n", 340, 460)])
    cercado(s, 830, 1540, 1390, 2180, [("s", 1040, 1180), ("o", 1700, 1880), ("n", 1040, 1180), ("l", 1540, 2180)])
    cercado(s, 130, 2390, 690, 3000, [("n", 340, 480), ("l", 2600, 2760), ("s", 340, 480)])
    cercado(s, 830, 2390, 1390, 3000, [("n", 1040, 1180), ("o", 2600, 2760), ("s", 1040, 1180), ("l", 2390, 3000)])
    # Ala das Cruzes: a mais velha, em fileiras
    for j in range(6):
        for i in range(6):
            x, y = 184 + i * 80 + (i > 2) * 50, 1630 + j * 92
            if (i * 5 + j * 3) % 11 != 4:
                s.por("lapide2" if (i + j) % 4 else "lapide1", x, y)
    # Ala dos Nobres: jazigos em volta do terreiro
    for nome, x, y in (("m6_mausoleu1", 930, 1700), ("m6_mausoleu1", 1290, 1700), ("m6_mausoleu2", 920, 1980), ("m6_mausoleu2", 1300, 1980), ("sarcofago1", 1040, 2120), ("sarcofago2", 1190, 2120), ("velas", 1010, 1720), ("velas", 1210, 1720), ("cipreste1", 880, 2120), ("cipreste3", 1330, 2130), ("coluna2", 1110, 1720)):
        s.por(nome, x, y)
    # Ala das Quarenta e Uma: covas pequenas, todas abertas por dentro
    n = 0
    for j in range(7):
        for i in range(6):
            if n == 41:
                break
            x, y = 172 + i * 80 + (i > 2) * 56, 2470 + j * 80
            s.por(f"m6_cova{1 + (i + j) % 2}", x, y + 30)
            s.por("lapide3" if (i * 3 + j) % 4 == 0 else "lapide1", x, y)
            n += 1
    # casa do coveiro, com caixões por usar
    pecas(s, ("m6_casa2", 1270, 2740), ("sarcofago2", 900, 2540), ("sarcofago2", 970, 2540), ("caixote1", 1150, 2720), ("m6_cova1", 940, 2760), ("m6_cova2", 1040, 2850), ("m6_cova1", 920, 2880), ("lapide1", 1330, 2860), ("lapide3", 1330, 2930), ("lapide2", 1160, 2960), ("lanterna", 1160, 2770), ("cipreste2", 1340, 2470), ("m6_carroca", 1190, 2510))
    # cova rasa, ao sul: terra revirada, sem nome
    for i, (x, y) in enumerate(((200, 3170), (300, 3320), (520, 3180), (590, 3340), (900, 3200), (960, 3370), (1130, 3180), (1200, 3340), (1320, 3230), (430, 3390))):
        s.por(f"m6_cova{1 + i % 2}", x, y)
        s.por("ossos", x + 52, y + 24)
    pecas(s, ("lapide2", 340, 3180), ("lapide3", 660, 3240), ("lapide2", 1060, 3380), ("seca1", 160, 3400), ("cipreste1", 1350, 3400), ("carpideira", 690, 3130), ("carpideira", 830, 3130), ("lanterna", 700, 3400), ("lanterna", 1280, 3130))
    # adro da igreja
    for x in (300, 420, 560, 900, 1030, 1160):
        s.por("lapide2" if x % 3 else "lapide1", x, 1130)
        s.por("lapide1" if x % 4 else "lapide3", x + 20, 1360)
    pecas(s, ("carpideira", 610, 1010), ("carpideira", 810, 1010), ("m6_pilar", 672, 1380), ("m6_pilar", 846, 1380), ("seca3", 190, 1160), ("cipreste3", 1330, 1310), ("velas", 580, 1040), ("velas", 846, 1040), ("coluna_caida", 260, 1260), ("lanterna", 660, 1180), ("lanterna", 820, 1180))
    # a igreja: nave com bancos dos lados, o sino caído diante do altar
    s.por("m6_torre", 1216, 860)
    s.por("m6_altar", 710, 400)
    s.por("m6_sino", 580, 440)
    for j in range(4):
        y = 560 + j * 66
        s.por("m6_banco2" if j == 1 else "m6_banco1", 462, y)
        if j != 2:
            s.por("m6_banco2" if j == 3 else "m6_banco1", 958, y)
    pecas(s, ("coluna3", 440, 420), ("coluna1", 976, 420), ("velas", 820, 392), ("velas", 420, 480), ("estandarte", 500, 360), ("estandarte", 900, 360), ("ossos", 800, 560), ("ossos", 620, 700), ("velas", 990, 800), ("velas", 430, 810))


def porto(s):
    fila(s, 3606, 2206, ["sobrado3", "sobrado1", "sobrado2"])
    for i in range(4):
        s.por("passarela_v", 4262, 2620 + i * 104)
    pecas(s, ("m6_guindaste", 3760, 2580), ("m6_guindaste", 4480, 2580), ("barco", 3880, 2690), ("barco", 4070, 2730), ("barco", 3900, 2970), ("barco", 4440, 2720), ("barco", 4660, 2950), ("barco", 4500, 2990), ("passarela", 3840, 2828), ("passarela", 3965, 2828), ("passarela", 4090, 2828), ("passarela", 4435, 2828), ("passarela", 4560, 2828), ("passarela", 4685, 2828), ("lanterna", 4196, 2550), ("lanterna", 4330, 2550), ("lanterna", 3620, 2380), ("lanterna", 4760, 2380),
          ("caixote1", 3960, 2560), ("caixote2", 3990, 2566), ("caixote1", 3976, 2578), ("barril", 4030, 2570), ("barril", 4600, 2566), ("barril", 4626, 2574), ("saco", 4570, 2574), ("m6_carroca", 4060, 2380), ("ossos", 4150, 2460), ("caixote1", 4210, 2200), ("caixote2", 4236, 2206), ("placa", 4380, 2206), ("placa", 4960, 2180),
          ("tronco", 4980, 2560), ("barco", 4990, 3010), ("m6_varal", 3650, 2800), ("lanterna", 4180, 3110), ("lanterna", 4350, 3110), ("barril", 3620, 2900))
    # estaleiro: o casco nas escoras e a madeira que sobrou
    pecas(s, ("m6_casco", 4020, 3400), ("m6_casco", 4570, 3640), ("m6_guindaste", 4350, 3400), ("tronco", 3860, 3520), ("tronco", 3880, 3550), ("m6_casa2", 4130, 3850), ("cavalete", 4270, 3830), ("caixote1", 4320, 3840), ("barril", 4010, 3840), ("barco", 4420, 3800), ("toco", 4300, 3500), ("toco", 4160, 3640), ("lanterna", 3960, 3640), ("lanterna", 4400, 3560), ("ossos", 4350, 3700), ("barco", 4860, 3560), ("m6_varal", 3800, 3640))
    # beco dos pescadores: duas fileiras e as redes estendidas
    fila(s, 4090, 1560, ["casa3"])
    fila(s, 4440, 1560, ["casa1", "casa3", "escombro2"])
    fila(s, 4430, 1990, ["casa3", "casa2"])
    fila(s, 4080, 1960, ["escombro1"])
    pecas(s, ("m6_varal", 4520, 1660), ("m6_varal", 4740, 1690), ("m6_varal", 4160, 1650), ("barco", 4700, 1800), ("barco", 4130, 1780), ("caixote1", 4760, 1600), ("barril", 4420, 1600), ("lanterna", 4270, 1600), ("lanterna", 4420, 1830), ("lanterna", 4760, 1960), ("ossos", 4480, 1760), ("poco", 4640, 1740))
    # pomar que a água tomou: fileiras de árvores mortas
    for y in (1340, 1540, 1750, 1860):
        for i in range(5):
            x = 3650 + i * 108
            if s.em("rio", x, y) > 30 and s.em("mata", x, y) < -34:
                s.por("seca2" if (i * 3 + y) % 4 else "seca4", x, y)
    pecas(s, ("cerca1", 3700, 1950), ("cerca2", 3766, 1950), ("cerca1", 3900, 1950))


def norte(s):
    # estrada das estátuas e a boca da cripta
    for y in (610, 740, 870):
        s.por("carpideira", 2474, y)
        s.por("carpideira", 2646, y)
    s.por("m6_degraus", 2560, 64)
    pecas(s, ("m6_mausoleu1", 2352, 190), ("m6_mausoleu1", 2768, 190), ("m6_pilar", 2452, 150), ("m6_pilar", 2668, 150), ("carpideira", 2370, 320), ("carpideira", 2750, 320), ("velas", 2450, 220), ("velas", 2670, 220), ("coluna3", 2330, 560), ("coluna2", 2790, 560), ("coluna_caida", 2250, 460), ("sarcofago2", 2860, 390), ("sarcofago1", 2260, 380), ("ossos", 2480, 520), ("ossos", 2660, 400))
    # refúgio: quem fugiu da água acampou aqui, no alto, e aqui ficou
    pecas(s, ("tenda1", 1560, 300), ("tenda2", 1700, 270), ("tenda1", 1860, 280), ("tenda2", 2010, 300), ("tenda1", 1440, 370), ("fogueira", 1720, 400), ("m6_carroca", 1980, 560), ("m6_carroca", 1500, 600), ("m6_escombro1", 1740, 660), ("palicada", 1600, 690), ("palicada", 1890, 690), ("caixote1", 1790, 330), ("caixote2", 1814, 340), ("barril", 1630, 320),
          ("saco", 1650, 330), ("m6_varal", 2110, 510), ("lapide2", 1400, 480), ("lapide2", 1390, 560), ("lapide2", 1450, 540), ("ossos", 1640, 460), ("ossos", 1800, 520), ("ossos", 1920, 420), ("lanterna", 2190, 470), ("lanterna", 1300, 560), ("espantalho", 2140, 340))
    # charco das bruxas
    pecas(s, ("caldeirao", 3800, 460), ("caldeirao", 3690, 520), ("caldeirao", 3900, 540), ("velas", 3750, 430), ("velas", 3860, 430), ("casa_ruina1", 4066, 372), ("totem", 3600, 420), ("totem", 3960, 420), ("ossos", 3780, 590), ("ossos", 3850, 620), ("cogumelo1", 3580, 520), ("cogumelo2", 3930, 690), ("lanterna", 3480, 400), ("seca3", 3690, 700), ("ossos", 3600, 660))
    # casa do barqueiro, de costas para a lagoa
    pecas(s, ("m6_casa2", 4420, 900), ("m6_varal", 4260, 870), ("barco", 4260, 550), ("barco", 4580, 600), ("barco", 4440, 500), ("barco", 4620, 890), ("barco", 4700, 930), ("lanterna", 4310, 930), ("lanterna", 4530, 930), ("caixote1", 4550, 850), ("barril", 4576, 860), ("cerca1", 4080, 1010), ("ossos", 4300, 1120),
          ("ossos", 4500, 1180), ("cerca1", 4200, 1290), ("cerca2", 4266, 1290), ("cerca1", 4520, 1300), ("cerca2", 4586, 1300), ("velas", 4500, 960), ("seca1", 4760, 860), ("tronco", 4640, 1240), ("lapide1", 4840, 1000), ("lapide1", 4860, 1080), ("cipreste3", 4060, 900))


def chegada(s):
    pecas(s, ("lanterna", 2480, 3960), ("lanterna", 2650, 3960), ("placa", 2660, 3860), ("carpideira", 2420, 3640), ("carpideira", 2700, 3640), ("m6_carroca", 2420, 3800), ("lanterna", 3220, 3740), ("tronco", 3040, 3700), ("placa", 3190, 3840))
    # hortas afogadas: leiras entre poças, cercas caídas
    for x, y, k in ((1780, 3650, 1), (1900, 3650, 2), (2020, 3650, 1), (1960, 3870, 2), (1960, 3950, 1), (1500, 3660, 1), (1380, 3660, 2), (1520, 3890, 2), (1400, 3890, 1), (2240, 3860, 1), (2240, 3940, 2)):
        s.por(f"m6_canteiro{k}", x, y)
    pecas(s, ("espantalho", 1800, 3900), ("espantalho", 1330, 3760), ("cerca1", 1740, 3960), ("cerca2", 1806, 3960), ("cerca1", 1872, 3960), ("cerca1", 2320, 3680), ("cerca2", 2254, 3680), ("feno", 2100, 3670), ("feno", 2124, 3684), ("saco", 2140, 3676), ("m6_escombro1", 1180, 3900), ("poco", 1300, 3880), ("barril", 1560, 3650), ("tronco", 1050, 3840),
          ("ossos", 760, 3780), ("ossos", 520, 3850), ("seca3", 700, 3610), ("m6_carroca", 960, 3720), ("lanterna", 880, 3500), ("lapide2", 330, 3600), ("lapide2", 400, 3590), ("lapide3", 470, 3610), ("tronco", 300, 3860), ("cipreste2", 200, 3700))


def povoar(s):
    s.ponte()
    vila(s)
    cemiterio(s)
    porto(s)
    norte(s)
    chegada(s)
