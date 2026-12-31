"""Cripta do Segundo Santuário: galerias, ossário e o altar de Morvana. Níveis 34 a 40."""
ID, NOME, AMBIENTE = "mourning-04", "Cripta do Segundo Santuário", "cripta"
COLS, LINS = 58, 62
INICIO = (928, 1880)
PONTE, RIACHO = None, None
LAJES = (928, 372, 188)
LAGOS = [(450, 1120, 78, 46), (1420, 1130, 84, 48)]
CAMINHOS = {"sul": ([(928, 2060), (928, 1960), (915, 1840), (935, 1730), (928, 1620)], 26)}
ABERTOS = [(928, 1780, 300, 150), (928, 1880, 200, 110)]
# x0, y0, x1, y1
SALAS = [(840, 1500, 1016, 1680), (560, 1300, 1296, 1520), (400, 1370, 580, 1450), (200, 1260, 420, 1540), (1280, 1370, 1460, 1450), (1440, 1260, 1660, 1540),
         (870, 1130, 986, 1320), (270, 980, 640, 1190), (1230, 980, 1590, 1190), (630, 1040, 1240, 1150), (290, 1180, 370, 1270), (1510, 1180, 1590, 1270),
         (870, 850, 986, 1050), (650, 690, 1206, 860), (870, 600, 986, 700), (620, 170, 1236, 610)]
ZONA = ("tijolo", 0, 0, 1e9, 1650)
SAIDAS = [(928, 1984)]
BORDO = 0
SOIS = ()
INIMIGOS = [
    ("degraus", "bonewalker", 928, 1560, 100, 3, (34, 35), 16), ("nave", "bonewalker", 760, 1410, 130, 3, (34, 36), 16), ("nave-arco", "bone-archer", 1120, 1400, 120, 3, (34, 36), 18),
    ("ossario", "drowned", 310, 1400, 90, 4, (35, 37), 16), ("tumbas", "bonewalker", 1550, 1400, 90, 3, (35, 37), 16), ("tumbas-guarda", "bone-captain", 1550, 1310, 40, 1, (37, 37), 300),
    ("cisterna-oeste", "bog-witch", 560, 1090, 60, 2, (36, 38), 20), ("cisterna-leste", "web-spinner", 1300, 1070, 60, 3, (36, 38), 16), ("corredor", "drowned", 928, 1095, 120, 3, (36, 38), 16),
    ("antecamara-guarda", "bone-guard", 928, 770, 130, 2, (38, 39), 300), ("altar", "morvana", 928, 320, 30, 1, (40, 40), 600)]
MORADORES = []
PAPEIS = [("d-ordem", 250, 1300), ("d-ruptura", 1050, 240)]
PASSAGENS = [("sul", 878, 1954, 100, 30, "mourning-02", "norte", (928, 1900))]
LUGARES = [("degraus", "Entrada da Cripta", 928, 1740, 200), ("nave", "Nave dos Ossos", 928, 1410, 260), ("ossario", "Ossário", 310, 1400, 160), ("altar", "Altar do Pranto", 928, 390, 270)]


def povoar(s):
    for nome, x, y in (("carpideira", 760, 1700), ("carpideira", 1096, 1700), ("velas", 800, 1720), ("velas", 1056, 1720), ("lanterna", 700, 1800), ("lanterna", 1160, 1800), ("lapide1", 640, 1760), ("lapide2", 720, 1870), ("lapide3", 1190, 1870), ("lapide1", 1220, 1760), ("muro2", 1080, 1880)):
        s.por(nome, x, y)
    # nave
    for x in (640, 1216):
        s.por("coluna3", x, 1360)
        s.por("coluna1", x, 1500)
    for x in (760, 1096):
        s.por("braseiro", x, 1340)
    for nome, x, y in (("coluna_caida", 700, 1480), ("ossos", 900, 1380), ("ossos", 1060, 1470), ("ossos", 820, 1450),
                       ("velas", 260, 1300), ("ossos", 260, 1360), ("ossos", 340, 1330), ("ossos", 290, 1440), ("ossos", 380, 1500), ("ossos", 240, 1500), ("velas", 380, 1290), ("sarcofago2", 240, 1430),
                       ("sarcofago1", 1500, 1530), ("sarcofago2", 1600, 1530), ("velas", 1480, 1300), ("velas", 1620, 1300), ("sarcofago1", 1620, 1410)):
        s.por(nome, x, y)
    # cisternas e corredor
    for nome, x, y in (("velas", 310, 1020), ("caldeirao", 590, 1030), ("coluna2", 330, 1160), ("teia1", 1330, 1020), ("casulo1", 1260, 1030), ("casulo2", 1550, 1040), ("ovos1", 1540, 1160), ("teia_chao2", 1310, 1120), ("braseiro", 720, 1066), ("braseiro", 1140, 1066)):
        s.por(nome, x, y)
    # antecâmara e altar
    for x in (700, 1156):
        s.por("coluna3", x, 750)
        s.por("carpideira", x + (60 if x < 928 else -60), 742)
        s.por("coluna1", x, 850)
    for dx, dy in ((-250, -110), (-262, 40), (-240, 176), (250, -110), (262, 40), (240, 176)):
        s.por("coluna3" if dy != 40 else "coluna1", 928 + dx, 372 + dy)
    for x in (770, 1086):
        s.por("carpideira", x, 236)
    for x in (830, 1026):
        s.por("velas", x, 226)
    for x in (690, 1166):
        s.por("braseiro", x, 420)
    s.por("obelisco", 928, 208)
    s.marca(928, 372, 200, 146)
    s.espalhar(["pedra2", "ossos", "pedra4"], 26, -30, -8, 90)
