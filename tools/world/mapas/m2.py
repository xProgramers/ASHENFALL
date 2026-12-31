"""Campos e Mata do Norte: lavoura, toca dos lobos, covil dos bandidos e a boca da gruta. Níveis 7 a 14."""
ID, NOME, AMBIENTE = "greenfall-02", "Campos e Mata do Norte", "mata"
COLS, LINS = 64, 50
INICIO = (1000, 1490)
PONTE, LAJES, RIACHO = None, None, None
LAGOS = [(1330, 1240, 96, 52)]
CAMINHOS = {
    "sul": ([(1000, 1660), (1000, 1560), (985, 1430), (1000, 1290), (1015, 1130), (1000, 960), (980, 800), (1005, 640), (1000, 470)], 24),
    "forte": ([(1000, 480), (985, 330), (1010, 190), (1000, 60), (1000, -40)], 22),
    "toca": ([(1000, 960), (850, 930), (690, 960), (540, 930), (430, 850), (380, 720), (350, 600)], 17),
    "covil": ([(1010, 1010), (1160, 980), (1320, 960), (1480, 930), (1640, 900)], 20),
    "gruta": ([(1005, 480), (1150, 470), (1310, 430), (1450, 400), (1560, 380)], 18),
}
ABERTOS = [(1000, 1440, 200, 120), (1010, 1010, 340, 235), (450, 900, 215, 165), (350, 560, 200, 170), (1650, 900, 270, 210), (1000, 480, 230, 160), (1570, 400, 180, 130), (1330, 1230, 180, 120)]
SALAS, ZONA = [], None
SAIDAS = [(1000, 0), (1000, 1600)]
BORDO = 0.06
SOIS = ((960, 980, 1.2), (1120, 1060, 1.0), (420, 860, 0.9), (1620, 880, 1.0), (1000, 480, 0.9), (1010, 1430, 0.9))
INIMIGOS = [
    ("campos", "boar", 1060, 1080, 150, 4, (7, 9), 14), ("campos-oeste", "boar", 830, 1000, 90, 2, (8, 10), 14),
    ("mata", "wolf", 470, 910, 130, 4, (9, 11), 14), ("toca-lobos", "wolf", 380, 640, 80, 2, (10, 12), 16), ("toca", "wolf-alpha", 345, 540, 70, 1, (12, 12), 300),
    ("covil", "bandit", 1620, 930, 130, 4, (11, 13), 14), ("covil-arco", "bandit-archer", 1700, 880, 110, 2, (11, 13), 16), ("covil-chefe", "bandit-collector", 1740, 800, 60, 1, (14, 14), 300),
    ("encruzilhada", "bandit", 1000, 470, 120, 2, (11, 13), 16), ("encruzilhada-arco", "bandit-archer", 1040, 420, 90, 1, (12, 13), 16), ("lagoa", "slime-spitter", 1330, 1310, 70, 2, (8, 10), 16)]
MORADORES = [("rowan", 1090, 1440, 180)]
PAPEIS = [("d-cacador", 520, 1010), ("d-ordens", 1690, 770)]
PASSAGENS = [("sul", 950, 1570, 100, 30, "greenfall-01", "norte", (1000, 1520)), ("norte", 950, 0, 100, 30, "greenfall-04", "sul", (1000, 86)),
             ("gruta", 1568, 292, 44, 22, "greenfall-03", "saida", (1590, 372))]
LUGARES = [("posto", "Posto da Estrada", 1000, 1440, 150), ("campos", "Campos Dourados", 1010, 1020, 260), ("toca", "Toca do Presa-Cinza", 350, 570, 160), ("covil", "Covil do Selo Rubro", 1650, 880, 220), ("boca", "Boca da Gruta", 1575, 390, 120)]


def povoar(s):
    # posto do guarda
    for nome, x, y in (("tenda2", 1140, 1390), ("fogueira", 1130, 1470), ("tronco", 1100, 1520), ("placa", 940, 1330), ("cavalete", 1180, 1430), ("lampiao", 1050, 1350), ("caixote1", 880, 1420), ("barril", 910, 1408)):
        s.por(nome, x, y)
    # lavoura: canteiros de trigo entre cercas, com ruas largas para lutar
    for x0, y0, n, m in ((760, 856, 9, 5), (1130, 852, 9, 4), (1130, 1130, 8, 4), (760, 1140, 8, 4)):
        for j in range(m):
            for i in range(n):
                x, y = x0 + i * 20 + (j % 2) * 9, y0 + j * 17
                if s.c["mata"][y, x] < -10 and s.c["cam"][y, x] > 14:
                    s.por(f"trigo{1 + (i * 7 + j * 3) % 3}", x, y)
    for x, y in ((790, 836), (856, 836), (1160, 832), (1226, 832), (1150, 1218), (1216, 1218)):
        s.por("cerca1", x, y)
    s.por("cerca2", 922, 836)
    for nome, x, y in (("espantalho", 850, 1130), ("espantalho", 1218, 945), ("feno", 1240, 1030), ("feno", 1282, 1046), ("feno", 730, 1080), ("carvalho2", 1290, 860)):
        s.por(nome, x, y)
    # toca
    for nome, x, y in (("rochedo1", 340, 440), ("rochedo2", 236, 500), ("rochedo2", 462, 470), ("ossos", 300, 520), ("ossos", 420, 560), ("ossos", 280, 640), ("tronco", 470, 640), ("pedra3", 210, 610)):
        s.por(nome, x, y)
    for nome, x, y in (("tenda1", 560, 1000), ("toco", 500, 1000), ("pedra1", 360, 960), ("pedra5", 610, 850)):
        s.por(nome, x, y)
    # covil
    for nome, x, y in (("tenda1", 1590, 740), ("tenda2", 1720, 728), ("tenda1", 1846, 820), ("fogueira", 1660, 800), ("palicada", 1470, 830), ("palicada", 1470, 1020), ("caixote1", 1770, 752), ("caixote2", 1794, 762),
                       ("barril", 1640, 742), ("saco", 1656, 750), ("cavalete", 1850, 960), ("estandarte", 1540, 780), ("estandarte", 1812, 770), ("tronco", 1610, 1050)):
        s.por(nome, x, y)
    # encruzilhada e gruta
    for nome, x, y in (("placa", 1070, 520), ("muro2", 860, 420), ("coluna1", 1150, 390), ("pedra5", 880, 560)):
        s.por(nome, x, y)
    for nome, x, y in (("boca_gruta", 1590, 300), ("rochedo1", 1450, 290), ("rochedo2", 1722, 306), ("cristal2", 1500, 330), ("lampiao", 1520, 372), ("caixote2", 1680, 372), ("pedra2", 1690, 440)):
        s.por(nome, x, y)
