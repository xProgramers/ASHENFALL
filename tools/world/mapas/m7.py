"""Ninho da Viúva: mata fechada de teias, cabana da bruxa e o covil da Matriarca. Níveis 28 a 34."""
ID, NOME, AMBIENTE = "mourning-03", "Ninho da Viúva", "brenha"
COLS, LINS = 60, 52
INICIO = (110, 1180)
PONTE, LAJES, RIACHO = None, None, None
LAGOS = [(900, 1330, 180, 80), (1580, 1130, 120, 74), (430, 420, 130, 80), (1000, 620, 100, 56)]
CAMINHOS = {
    "oeste": ([(-60, 1180), (40, 1180), (180, 1170), (340, 1130), (500, 1090), (660, 1040)], 20),
    "sobe": ([(650, 1040), (700, 900), (640, 760), (700, 610), (720, 460), (690, 300), (700, 160), (700, 40), (700, -40)], 18),
    "ninho": ([(670, 1040), (850, 1010), (1030, 960), (1200, 900), (1350, 800), (1450, 660), (1470, 500)], 20),
    "cabana": ([(1210, 900), (1330, 1020), (1400, 1180), (1380, 1340)], 16),
    "atalho": ([(710, 480), (860, 440), (1040, 420), (1220, 440), (1440, 470)], 15),
}
ABERTOS = [(700, 360, 150, 90), (190, 1170, 160, 110), (660, 1020, 230, 150), (1110, 940, 210, 130), (1460, 520, 270, 220), (1360, 1330, 210, 120), (690, 600, 180, 130), (700, 260, 170, 120), (1060, 430, 150, 90), (330, 1000, 130, 90)]
SALAS, ZONA = [], None
SAIDAS = [(0, 1180), (700, 0)]
BORDO = 0
SOIS = ()
INIMIGOS = [
    ("entrada", "bog-spider", 610, 1060, 120, 4, (28, 30), 14), ("entrada-fio", "web-spinner", 720, 950, 90, 2, (28, 30), 16),
    ("clareira", "bog-spider", 1110, 950, 120, 4, (30, 32), 14), ("clareira-bruxa", "bog-witch", 1180, 900, 90, 1, (30, 32), 20),
    ("cabana", "bog-witch", 1370, 1270, 80, 2, (31, 33), 20), ("urda", "urda", 1350, 1370, 40, 1, (32, 32), 300), ("cabana-sapo", "bog-toad", 1420, 1160, 70, 2, (30, 32), 14),
    ("trilha", "web-spinner", 690, 600, 100, 2, (29, 31), 16), ("trilha-morto", "drowned", 720, 700, 90, 2, (29, 31), 16),
    ("norte", "bonewalker", 700, 352, 80, 3, (30, 32), 16), ("ponte", "bog-spider", 1060, 430, 90, 3, (31, 33), 14), ("matriarca", "widow", 1470, 440, 50, 1, (34, 34), 300)]
MORADORES = []
PAPEIS = [("d-receita", 1470, 1390), ("d-cacada", 380, 980)]
PASSAGENS = [("oeste", 0, 1130, 30, 100, "mourning-01", "leste", (92, 1180)), ("norte", 650, 0, 100, 30, "mourning-02", "leste", (700, 86))]
LUGARES = [("teias", "Clareira das Teias", 650, 1020, 190), ("ninho", "Ninho da Viúva", 1460, 500, 230), ("cabana", "Cabana de Urda", 1370, 1320, 180)]


def povoar(s):
    for nome, x, y in (("teia1", 560, 930), ("teia2", 790, 1110), ("teia_chao1", 640, 1020), ("casulo1", 520, 1010), ("casulo2", 800, 960), ("casulo1", 740, 880), ("ossos", 700, 1110), ("lanterna", 260, 1100), ("placa", 220, 1240), ("tenda1", 330, 960), ("tronco", 420, 1040),
                       ("teia1", 1040, 850), ("teia2", 1230, 1010), ("teia_chao2", 1100, 960), ("casulo2", 990, 890), ("ovos2", 1010, 1030), ("casulo1", 1270, 860),
                       ("casa_ruina1", 1330, 1230), ("caldeirao", 1450, 1320), ("velas", 1260, 1330), ("velas", 1480, 1280), ("lanterna", 1310, 1130), ("ossos", 1300, 1400), ("totem", 1250, 1270), ("totem", 1500, 1360), ("cogumelo1", 1220, 1360), ("cogumelo2", 1540, 1300),
                       ("teia2", 600, 540), ("casulo1", 800, 620), ("lapide2", 610, 660), ("carpideira", 830, 270), ("coluna1", 580, 290), ("lapide1", 790, 340), ("lapide3", 610, 360), ("lanterna", 780, 180),
                       ("teia_chao2", 1060, 440), ("casulo2", 960, 380), ("casulo1", 1150, 380), ("cogumelo3", 940, 480)):
        s.por(nome, x, y)
    # covil da Matriarca: teia enorme no chão, ovos em volta
    s.por("teia_chao1", 1470, 480)
    s.por("teia_chao1", 1380, 560)
    s.por("teia_chao2", 1560, 570)
    for nome, x, y in (("ovos1", 1290, 420), ("ovos1", 1640, 430), ("ovos2", 1330, 360), ("ovos2", 1600, 360), ("ovos1", 1660, 580), ("teia1", 1400, 330), ("teia1", 1530, 326), ("casulo1", 1260, 520), ("casulo2", 1290, 590), ("casulo1", 1690, 500), ("casulo2", 1630, 650), ("casulo1", 1470, 700), ("ossos", 1420, 640), ("ossos", 1560, 470)):
        s.por(nome, x, y)
