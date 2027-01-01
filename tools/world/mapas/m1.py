"""Vale de Greenfall: a vila, o riacho e o campo aberto até as serras. Níveis 1 a 10.

Fácil perto da vila, a sudoeste; cada vez mais perigoso para o norte e para o leste. O riacho corta o vale e tem três pontes."""
from .comum import Afastada, anel, desloca, trilha

ID, NOME, AMBIENTE = "greenfall-01", "Vale de Greenfall", "vale"
COLS, LINS = 160, 128
INICIO = (336, 1118)
PONTES = [(914, 640)]
RUINA = (480, 330)
CLAREIRA = (1430, 590)
BOSQUE = (1440, 1130)
LAJES = (480, 356, 138)
CAMINHOS = {
    "principal": ([(150, 1085), (300, 1082), (430, 1060), (560, 955), (655, 800), (770, 668), (914, 641), (1060, 648), (1190, 600), (1340, 585)], 25),
    "ruina": ([(655, 805), (612, 680), (545, 560), (488, 450), (480, 390)], 18),
    "bosque": ([(1360, 590), (1440, 700), (1492, 840), (1470, 980), (1440, 1090)], 18),
    "norte": ([(1350, 580), (1290, 470), (1236, 330), (1228, 180), (1240, 60), (1240, -40)], 20),
    "porta1": ([(222, 1000), (228, 1040), (262, 1080)], 15),
    "porta2": ([(436, 985), (432, 1020), (420, 1062)], 13),
}
RIACHO = [(1015, -60), (1000, 100), (945, 270), (900, 430), (913, 560), (914, 640), (912, 730), (862, 880), (828, 1030), (870, 1180), (905, 1320), (900, 1470)]
LAGOS = []
ABERTOS = [(300, 1085, 232, 178), (600, 1090, 200, 120), (RUINA[0], RUINA[1] + 10, 222, 172), (CLAREIRA[0], CLAREIRA[1], 350, 292),
           (BOSQUE[0], BOSQUE[1], 235, 168), (700, 790, 120, 110)]
SALAS, ZONA = [], None
SAIDAS = [(1240, 0)]
BORDO = 0.015
SOIS = ((520, 300, 1.0), (640, 1000, 0.9), (1290, 520, 1.15), (1560, 640, 1.0), (1420, 1050, 1.0), (760, 640, 0.8), (250, 1110, 0.8))
# nome, inimigo, x, y, raio, quantos, (nível mín., máx.), volta em s
INIMIGOS = [
    ("santuario", "slime", 486, 418, 112, 3, (1, 3), 12), ("margem", "slime", 704, 790, 84, 2, (1, 2), 12), ("margem-cuspe", "slime-spitter", 700, 840, 58, 1, (2, 4), 16),
    ("acampamento", "goblin", 1440, 610, 130, 4, (3, 6), 12), ("trilha-norte", "goblin", 1250, 345, 60, 1, (5, 7), 16),
    ("bosque", "goblin", 1440, 1164, 90, 3, (5, 8), 12), ("bosque-chefe", "goblin-captain", 1450, 1150, 60, 1, (8, 8), 240)]
MORADORES = [("maeve", 380, 1082, 180), ("bram", 268, 1022, 90), ("ilda", 506, 1036, 120), ("tobin", 604, 1062, 170)]
PAPEIS = [("d-marco", 512, 372), ("d-goblin", 1476, 468)]
PASSAGENS = []
LUGARES = [("vila", "Vila de Greenfall", 390, 1085, 230), ("santuario", "Santuário Esquecido", 480, 356, 140), ("acampamento", "Acampamento Goblin", 1430, 590, 220), ("bosque", "Bosque da Lenha", 1440, 1130, 150)]


# --- o vale inteiro: o núcleo antigo fica a sudoeste; o resto é novo
DX, DY = 420, 2060
desloca(globals(), DX, DY)
CAMPO, BOSQUES = 0.46, 430
RIACHO = [(1760, -60), (1745, 180), (1640, 460), (1560, 760), (1575, 960), (1500, 1240), (1330, 1560), (1290, 1840), (1390, 2100), (1370, 2330), (1320, 2490), (1334, 2700), (1332, 2790),
          (1282, 2940), (1248, 3090), (1290, 3240), (1360, 3480), (1330, 3700), (1300, 4160)]
PONTES = [*PONTES, (1566, 860), (1292, 1780)]
LAGOS = [(3560, 3290, 260, 130), (560, 980, 200, 110)]
CAMINHOS.pop("norte")
CAMINHOS.update({
    "estrada-real": ([(1760, 2640), (1900, 2420), (2080, 2150), (2200, 1880), (2380, 1600), (2520, 1300), (2560, 980), (2540, 640), (2560, 320), (2560, 60), (2560, -40)], 24),
    "leste": (trilha((1850, 2650), (3360, 2560), 110, 3), 20),
    "serra": (trilha((3360, 2560), (4420, 2200), 120, 4), 18),
    "pasto": (trilha((1860, 3190), (2700, 3420), 90, 5), 18),
    "lago": (trilha((2700, 3420), (3500, 3060), 90, 6), 18),
    "sul": (trilha((3500, 3060), (4400, 3440), 110, 7), 16),
    "oeste": ([(900, 2450), (760, 2200), (640, 1960), (700, 1700), (900, 1600)], 16),
    "travessia": ([(900, 1600), (1080, 1720), (1292, 1782), (1560, 1770), (1840, 1820), (2200, 1880)], 18),
    "moinho": (trilha((900, 1600), (760, 1180), 70, 9), 16),
    "ponte-alta": ([(760, 1180), (1000, 960), (1300, 868), (1566, 861), (1840, 850), (2180, 940), (2550, 990)], 18),
    "colina": (trilha((2550, 980), (3500, 820), 120, 10), 18),
    "torre": (trilha((3500, 820), (4440, 700), 110, 11), 16),
    "descida": (trilha((3500, 820), (3700, 1640), 100, 12), 16),
    "volta": (trilha((3700, 1640), (4420, 2200), 100, 13), 16),
    "corte": (trilha((2380, 1600), (3700, 1640), 110, 14), 16),
    "noroeste": (trilha((760, 1180), (640, 560), 80, 15), 14),
    "horta": ([(980, 3170), (1010, 3320), (960, 3480), (1000, 3660), (920, 3830)], 14),
    "baixada": ([(4060, 2400), (3960, 2620), (3980, 2840), (4120, 3060), (4390, 3180)], 14),
    "nordeste": (trilha((4420, 2200), (4400, 3440), 110, 16), 14),
})
ABERTOS += [(2700, 3420, 420, 290), (3520, 3060, 330, 190), (3370, 2540, 380, 280), (4400, 2200, 330, 300), (4380, 3440, 330, 260), (3700, 1640, 360, 260), (3500, 820, 380, 260), (4440, 690, 330, 260),
            (2550, 980, 250, 180), (2560, 300, 220, 200), (860, 1620, 300, 210), (700, 1160, 330, 230), (640, 560, 330, 240), (2200, 1880, 240, 180), (1960, 820, 220, 150), (420, 1960, 180, 160), (1220, 1500, 170, 130), (3990, 2820, 200, 180), (1190, 3330, 150, 200), (2180, 3340, 190, 130), (860, 3440, 260, 150), (1010, 3300, 130, 160), (900, 3830, 260, 140), (600, 3290, 150, 130)]
SAIDAS = [(2560, 0)]
SOIS = [*SOIS, (2700, 3380, 1.2), (3400, 2500, 1.1), (860, 1600, 1.0), (2200, 1860, 1.1), (3520, 800, 1.2), (2560, 360, 1.0), (700, 1140, 1.0), (3700, 1600, 1.0), (4380, 3400, 0.9), (2900, 1600, 1.1)]
INIMIGOS = [i for i in INIMIGOS if i[0] not in ("trilha-norte", "margem-cuspe")] + [
    ("pasto", "boar", 2620, 3380, 150, 4, (3, 5), 14), ("pasto-sul", "boar", 2860, 3500, 120, 3, (4, 6), 14),
    ("margem-lago", "slime", 3400, 3060, 130, 5, (4, 6), 12), ("margem-lago-cuspe", "slime-spitter", 3640, 3050, 110, 3, (5, 7), 16),
    ("pedreira", "goblin", 3300, 2500, 150, 5, (5, 7), 12), ("pedreira-leste", "goblin", 3520, 2640, 110, 3, (6, 8), 12),
    ("toca-velha", "boar", 4300, 3380, 130, 3, (6, 8), 14), ("casco-rachado", "boar-old", 4460, 3480, 60, 1, (8, 8), 300),
    ("serra", "wolf", 4320, 2180, 150, 4, (7, 9), 14), ("serra-alta", "wolf", 4520, 2300, 110, 3, (8, 10), 14),
    ("arvoredo", "wolf", 3640, 1600, 140, 4, (7, 9), 14), ("arvoredo-goblin", "goblin", 3860, 1720, 110, 3, (7, 9), 12),
    ("colina", "goblin", 3440, 800, 150, 5, (7, 9), 12), ("torre", "bandit", 4420, 700, 140, 4, (8, 10), 14), ("torre-arco", "bandit-archer", 4540, 600, 90, 2, (9, 10), 16),
    ("moinho", "slime", 640, 1150, 130, 4, (4, 6), 12), ("roda", "slime-spitter", 860, 1240, 90, 2, (5, 7), 16), ("nascente", "slime", 600, 540, 140, 4, (6, 8), 12), ("nascente-cuspe", "slime-spitter", 760, 640, 90, 3, (7, 9), 16),
    ("pomar", "boar", 780, 1640, 130, 3, (3, 5), 14)]
# quem anda solto em cada canto do vale: vale a região de centro mais próximo
REGIOES = [
    (800, 3140, []),
    (900, 3860, [("slime", 3, (1, 3))]),
    (900, 2300, [("slime", 2, (2, 4)), ("boar", 2, (3, 4))]),
    (600, 1500, [("boar", 2, (4, 6)), ("slime", 3, (4, 6))]),
    (900, 700, [("slime", 3, (6, 8)), ("wolf", 2, (7, 9)), ("boar", 2, (6, 8))]),
    (1900, 1500, [("goblin", 2, (5, 7)), ("boar", 2, (5, 7)), ("wolf", 1, (6, 8))]),
    (2000, 3300, [("slime", 3, (2, 4)), ("boar", 2, (3, 5))]),
    (2700, 2600, [("goblin", 3, (4, 6)), ("boar", 2, (4, 6))]),
    (3100, 3500, [("boar", 3, (4, 6)), ("slime", 3, (4, 6)), ("goblin", 2, (5, 7))]),
    (4300, 2900, [("wolf", 2, (7, 9)), ("boar", 2, (7, 8))]),
    (3700, 1900, [("wolf", 3, (7, 9)), ("goblin", 3, (7, 9))]),
    (2900, 900, [("goblin", 3, (7, 9)), ("wolf", 2, (7, 9))]),
    (4300, 900, [("bandit", 2, (8, 10)), ("wolf", 3, (8, 10))]),
]
# Papéis postos depois de o cenário estar pronto: não reservam chão, e por isso não mudam nada em volta (ids no fim do arquivo). Precisam cair em lugar já livre.
PAPEIS_DEPOIS = [("d-pomar", 930, 1615), ("d-moinho", 800, 1085), ("d-pedreira", 3420, 2460), ("d-nascente", 660, 560), ("d-casco", 4340, 3400), ("d-torre", 4480, 640), ("d-rastro", 1625, 1255)]
PASSAGENS = [("norte", 2510, 0, 100, 30, "greenfall-02", "sul", (2560, 86))]
MARCOS = [("marco-vila", "Marco da Vila", 850, 3440), ("marco-estrada", "Marco da Estrada Real", 2350, 420), ("marco-pasto", "Marco do Pasto", 2200, 3330), ("marco-serra", "Marco da Serra", 4040, 2420), ("marco-moinho", "Marco do Moinho", 1180, 1500)]
LUGARES += [("pasto", "Pasto Revirado", 2720, 3420, 280), ("lagoa", "Lagoa das Garças", 3500, 3090, 260), ("pedreira", "Pedreira Tomada", 3380, 2540, 260), ("casco", "Lamaçal do Casco-Rachado", 4400, 3440, 230),
            ("serra", "Pé da Serra", 4400, 2220, 250), ("arvoredo", "Arvoredo Partido", 3700, 1640, 250), ("colina", "Colina das Lanças", 3500, 820, 260), ("torre", "Torre Caída", 4440, 680, 230),
            ("moinho", "Moinho Afogado", 700, 1160, 240), ("nascente", "Olho d'Água", 640, 560, 240), ("pomar", "Pomar de Tobin", 860, 1620, 210)]


def nucleo(s):
    s.por("casa1", 226, 984)
    s.por("casa2", 452, 968)
    s.por("poco", 338, 1024)
    for x, y in ((143, 996), (150, 1016)):
        s.por("barril", x, y)
    s.por("caixote1", 330, 966)
    s.por("caixote2", 548, 976)
    s.por("barril", 566, 990)
    s.por("saco", 532, 992)
    s.por("lampiao", 296, 1048)
    s.por("lampiao", 516, 1006)
    s.por("placa", 604, 868)
    s.por("toco", 560, 1096)
    s.por("tronco", 598, 1150)
    for i in range(3):  # horta cercada ao sul do vilarejo
        s.por("cerca1" if i != 1 else "cerca2", 172 + i * 66, 1226)
    s.por("cerca1", 172, 1156)
    s.por("cerca_v", 137, 1222)
    s.por("cerca1", 640, 1034)
    s.por("cerca2", 706, 1034)
    s.por("carvalho2", 486, 1232)
    s.por("betula1", 108, 1068)
    s.por("betula2", 690, 1138)
    s.ponte()
    s.por("placa", 1036, 602)
    # ruínas do Santuário
    rx, ry = RUINA[0], RUINA[1] + 26
    s.por("obelisco", rx, ry - 14)
    for nome, dx, dy in (("coluna3", -118, -40), ("coluna1", 116, -48), ("coluna2", -134, 34), ("coluna1", 138, 28), ("coluna3", -52, -94), ("coluna2", 58, -92)):
        s.por(nome, rx + dx, ry + dy)
    s.por("muro3", rx - 128, ry - 112)
    s.por("muro1", rx + 126, ry - 118)
    s.por("muro2", rx - 176, ry + 92)
    s.por("coluna_caida", rx + 108, ry + 84)
    s.por("pedra4", rx - 84, ry + 86)
    s.por("pedra2", rx + 176, ry - 14)
    s.por("bordo1", rx + 196, ry - 66)
    s.por("bordo1", rx - 196, ry - 24)
    s.marca(rx, ry, 120, 84)
    # acampamento goblin: tudo no arco norte/leste, miolo livre para lutar
    cx, cy = CLAREIRA
    s.por("tenda1", cx - 14, cy - 182)
    s.por("tenda2", cx + 190, cy - 176)
    s.por("fogueira", cx + 88, cy - 160)
    s.por("tronco", cx + 2, cy - 150)
    s.por("cavalete", cx + 262, cy - 116)
    s.por("totem", cx - 246, cy - 60)
    s.por("totem", cx + 282, cy + 30)
    s.por("palicada", cx + 268, cy - 172)
    s.por("ossos", cx + 142, cy - 138)
    s.por("caixote1", cx + 112, cy - 196)
    s.por("caixote2", cx + 134, cy - 188)
    s.por("barril", cx - 74, cy - 184)
    s.por("saco", cx - 62, cy - 168)
    s.por("placa", 1290, 400)
    s.marca(cx + 60, cy - 170, 170, 40)
    # bosque do sudeste: posto de lenha dos goblins
    bx, by = BOSQUE
    s.por("tenda1", bx + 74, by - 82)
    s.por("tronco", bx - 104, by - 58)
    s.por("toco", bx - 40, by - 84)
    s.por("toco", bx + 156, by + 22)
    s.por("totem", bx - 6, by - 112)
    s.por("rochedo2", bx + 168, by - 48)
    s.por("ossos", bx + 14, by - 30)
    for nome, x, y in (("rochedo1", 1130, 792), ("rochedo2", 770, 560), ("pedra3", 748, 900), ("pedra5", 1120, 566), ("pedra1", 560, 700), ("pedra4", 1716, 716)):
        s.por(nome, x, y)


def povoar(s):
    nucleo(Afastada(s, DX, DY))
    for x, y in ((1688, 822), (1414, 1742)):
        s.por("placa", x, y)
    # pasto: cercas partidas e feno
    for i in range(4):
        s.por("cerca1" if i % 3 else "cerca2", 2520 + i * 66, 3210)
        s.por("cerca2" if i % 3 else "cerca1", 2560 + i * 66, 3640)
    for nome, x, y in (("feno", 2470, 3300), ("feno", 2500, 3324), ("feno", 2960, 3300), ("espantalho", 2790, 3290), ("tronco", 2860, 3600), ("casa2", 2990, 3250), ("barril", 3090, 3270), ("carvalho2", 2420, 3560)):
        s.por(nome, x, y)
    # lagoa
    for nome, x, y in (("tenda1", 3270, 2930), ("tronco", 3420, 2950), ("rochedo2", 3790, 3010), ("toco", 3330, 3130), ("betula1", 3600, 2900), ("betula2", 3700, 2880)):
        s.por(nome, x, y)
    # pedreira: rochas nas bordas, trabalho largado no meio
    anel(s, ["rochedo1", "pedra3", "rochedo2", "pedra4", "rochedo1", "pedra3", "rochedo2"], 3370, 2540, 330, 235, 190, 350)
    for nome, x, y in (("tenda1", 3180, 2430), ("tenda2", 3560, 2400), ("fogueira", 3400, 2420), ("caixote1", 3250, 2410), ("caixote2", 3276, 2420), ("cavalete", 3620, 2520), ("totem", 3120, 2560), ("totem", 3650, 2600), ("palicada", 3240, 2740), ("palicada", 3500, 2760), ("ossos", 3420, 2620), ("saco", 3330, 2400)):
        s.por(nome, x, y)
    # lamaçal do Casco-Rachado
    for nome, x, y in (("rochedo1", 4560, 3330), ("rochedo2", 4240, 3290), ("ossos", 4380, 3400), ("ossos", 4500, 3540), ("tronco", 4300, 3540), ("toco", 4420, 3300), ("pedra3", 4620, 3480)):
        s.por(nome, x, y)
    # pé da serra
    anel(s, ["rochedo1", "rochedo2", "pedra3", "rochedo1", "pinheiro1", "rochedo2", "pinheiro3"], 4420, 2200, 290, 250, 250, 440)
    for nome, x, y in (("ossos", 4350, 2100), ("ossos", 4480, 2260), ("tronco", 4240, 2300)):
        s.por(nome, x, y)
    # arvoredo partido por raio: tocos e troncos
    for nome, x, y in (("toco", 3560, 1530), ("toco", 3760, 1500), ("toco", 3880, 1600), ("toco", 3600, 1740), ("tronco", 3680, 1510), ("tronco", 3820, 1800), ("tronco", 3520, 1640), ("bordo1", 3480, 1480), ("bordo1", 3940, 1520), ("tenda1", 3930, 1660)):
        s.por(nome, x, y)
    # colina das lanças
    for nome, x, y in (("tenda1", 3300, 690), ("tenda2", 3480, 640), ("tenda1", 3680, 700), ("fogueira", 3420, 720), ("totem", 3220, 820), ("totem", 3760, 860), ("palicada", 3340, 980), ("palicada", 3600, 1000), ("cavalete", 3640, 760), ("ossos", 3560, 720), ("barril", 3240, 720)):
        s.por(nome, x, y)
    # torre caída da Ordem: ruína com bandidos dentro
    for nome, x, y in (("muro1", 4330, 520), ("muro3", 4440, 500), ("muro2", 4570, 520), ("coluna1", 4260, 600), ("coluna3", 4640, 620), ("coluna2", 4260, 780), ("coluna_caida", 4580, 800), ("estandarte", 4390, 530), ("fogueira", 4460, 580), ("tenda2", 4640, 760), ("caixote1", 4330, 560), ("cavalete", 4300, 860), ("pedra4", 4500, 860)):
        s.por(nome, x, y)
    # moinho: casa vazia à beira da água
    for nome, x, y in (("casa1", 860, 1060), ("caixote2", 760, 1050), ("barril", 740, 1060), ("saco", 960, 1070), ("cerca2", 520, 1300), ("cerca1", 590, 1310), ("tronco", 800, 1330), ("poco", 480, 1180)):
        s.por(nome, x, y)
    # olho d'água: pedras antigas em círculo
    anel(s, ["coluna2", "coluna3", "pedra4", "coluna1", "coluna3", "coluna2"], 640, 540, 220, 150, 190, 350)
    s.por("muro2", 420, 640)
    # pomar
    for j in range(3):
        for i in range(4):
            s.por("betula1" if (i + j) % 2 else "muda1", 680 + i * 120, 1490 + j * 110) if j != 1 else None
    for nome, x, y in (("cerca1", 700, 1420), ("cerca1", 766, 1420), ("cerca2", 832, 1420), ("caixote1", 1060, 1580)):
        s.por(nome, x, y)
    # estrada real
    for nome, x, y in (("placa", 2640, 420), ("lampiao", 2500, 640), ("lampiao", 2470, 1080), ("placa", 2290, 1800), ("lampiao", 2130, 2020), ("muro2", 2720, 900), ("coluna_caida", 2400, 900), ("placa", 1960, 2560), ("lampiao", 2620, 180)):
        s.por(nome, x, y)
