"""Vila Submersa: casas abandonadas, a praça alagada e o cemitério. Níveis 25 a 31."""
ID, NOME, AMBIENTE = "mourning-02", "Vila Submersa", "pantano"
COLS, LINS = 64, 52
INICIO = (1000, 1540)
PONTE, LAJES, RIACHO = None, None, None
LAGOS = [(1010, 960, 130, 76), (320, 1180, 170, 100), (1660, 1240, 180, 100), (300, 380, 140, 80), (1300, 620, 110, 56)]
CAMINHOS = {
    "sul": ([(1000, 1740), (1000, 1620), (985, 1480), (1015, 1330), (1000, 1180), (1000, 1090)], 24),
    "praca-o": ([(1000, 1110), (860, 1080), (800, 960), (850, 840), (990, 810)], 22),
    "praca-l": ([(1000, 1110), (1150, 1080), (1210, 960), (1160, 850), (1000, 810)], 22),
    "norte": ([(1000, 815), (980, 680), (1015, 520), (1000, 360), (1000, 200), (1000, 60), (1000, -40)], 22),
    "cemiterio": ([(810, 960), (660, 950), (520, 900), (420, 780), (400, 640)], 18),
    "leste": ([(1210, 960), (1380, 940), (1550, 960), (1720, 930), (1880, 940), (1980, 940), (2090, 940)], 20),
    "moinho": ([(1560, 950), (1590, 800), (1620, 640), (1600, 480), (1560, 380)], 17),
}
ABERTOS = [(1000, 1490, 210, 130), (1000, 960, 340, 240), (480, 760, 250, 220), (1570, 930, 260, 160), (1590, 430, 240, 160), (1000, 460, 240, 150), (620, 1240, 180, 110), (1010, 1250, 260, 110)]
SALAS, ZONA = [], None
SAIDAS = [(1000, 1664), (1000, 0), (2048, 940)]
BORDO = 0
SOIS = ()
INIMIGOS = [
    ("vila-sul", "drowned", 1010, 1250, 110, 3, (25, 27), 16), ("praca", "drowned", 1190, 960, 100, 3, (26, 28), 16), ("praca-oeste", "bog-toad", 790, 1010, 90, 2, (25, 27), 14), ("horta", "bog-toad", 600, 1230, 100, 3, (25, 27), 14),
    ("covas", "bonewalker", 500, 800, 130, 4, (27, 29), 16), ("covas-arco", "bone-archer", 400, 660, 90, 2, (27, 29), 18),
    ("rua-leste", "bonewalker", 1560, 930, 120, 3, (28, 30), 16), ("moinho", "bog-witch", 1600, 520, 100, 2, (29, 31), 20), ("barqueiro", "ferryman", 1580, 390, 60, 1, (30, 30), 300),
    ("norte", "bonewalker", 1000, 480, 110, 3, (28, 30), 16), ("norte-arco", "bone-archer", 1060, 420, 100, 2, (29, 31), 18)]
MORADORES = []
PAPEIS = [("d-diario", 700, 830), ("d-registro", 330, 700)]
PASSAGENS = [("sul", 950, 1634, 100, 30, "mourning-01", "norte", (1000, 1572)), ("norte", 950, 0, 100, 30, "mourning-04", "sul", (1000, 86)),
             ("leste", 2018, 890, 30, 100, "mourning-03", "norte", (1956, 940))]
LUGARES = [("praca", "Praça Alagada", 1000, 960, 260), ("covas", "Cemitério das Carpideiras", 460, 740, 220), ("moinho", "Casa do Barqueiro", 1590, 430, 190), ("portal", "Degraus da Cripta", 1000, 440, 200)]


def povoar(s):
    for nome, x, y in (("casa_ruina1", 730, 760), ("casa_ruina2", 1290, 790), ("casa_ruina1", 1180, 1190), ("casa_ruina2", 790, 1200), ("casa_ruina2", 1420, 1100), ("casa_ruina1", 1730, 820), ("casa_ruina1", 1470, 330),
                       ("carpideira", 1010, 860), ("poco", 640, 1010), ("barco", 1010, 1060), ("barco", 1690, 400), ("barco", 1720, 470), ("lanterna", 900, 1090), ("lanterna", 1130, 820), ("lanterna", 1100, 1440), ("lanterna", 1500, 470), ("lanterna", 910, 380),
                       ("placa", 1080, 1500), ("cerca1", 560, 1160), ("cerca2", 626, 1160), ("cerca1", 700, 1170), ("espantalho", 620, 1300), ("caixote1", 1360, 860), ("barril", 1390, 870), ("caixote2", 1680, 850), ("saco", 1240, 1230),
                       ("cerca2", 1500, 1060), ("cerca1", 1640, 1060), ("ossos", 1160, 1010), ("ossos", 930, 1290), ("tronco", 1130, 1330)):
        s.por(nome, x, y)
    for j in range(5):
        for i in range(5):
            x, y = 330 + i * 78 + (j % 2) * 20, 610 + j * 68
            if s.c["mata"][y, x] < -24 and s.c["cam"][y, x] > 22 and (i * 3 + j * 5) % 7:
                s.por(f"lapide{1 + (i + j * 2) % 3}", x, y)
    for nome, x, y in (("carpideira", 560, 610), ("velas", 540, 650), ("carpideira", 900, 330), ("carpideira", 1104, 330), ("coluna1", 860, 460), ("coluna2", 1150, 480), ("velas", 940, 350), ("velas", 1064, 350), ("muro2", 800, 560), ("muro1", 1190, 380),
                       ("caldeirao", 1660, 560), ("velas", 1710, 580)):
        s.por(nome, x, y)
    for i in range(3):
        s.por("passarela", 1560 + i * 100, 990)
    s.por("passarela_v", 1000, 1190)
