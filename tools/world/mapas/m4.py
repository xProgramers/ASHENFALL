"""Forte da Ordem da Brasa: acampamento cercado, pátio, alas e o salão de Sir Aldric. Níveis 14 a 20."""
ID, NOME, AMBIENTE = "greenfall-04", "Forte da Ordem da Brasa", "ruinas"
COLS, LINS = 56, 60
INICIO = (896, 1810)
PONTE, RIACHO = None, None
LAJES = (896, 372, 176)
LAGOS = []
CAMINHOS = {
    "sul": ([(896, 1980), (896, 1860), (880, 1740), (905, 1600), (896, 1480), (896, 1340)], 26),
    "oeste": ([(880, 1700), (740, 1680), (610, 1640)], 18),
}
ABERTOS = [(896, 1530, 420, 110), (896, 1660, 340, 180), (580, 1640, 170, 120)]
# salas do forte: x0, y0, x1, y1
SALAS = [(810, 1290, 982, 1470), (520, 990, 1272, 1310), (200, 1010, 440, 1270), (430, 1100, 530, 1180), (1352, 1010, 1592, 1270), (1262, 1100, 1362, 1180),
         (820, 860, 972, 1000), (640, 680, 1152, 870), (840, 590, 952, 700), (610, 170, 1182, 600)]
ZONA = ("tijolo", 0, 0, 1e9, 1440)
SAIDAS = [(896, 1920)]
BORDO = 0.22
SOIS = ((900, 1640, 1.0), (600, 1620, 0.9), (760, 1140, 0.9), (1080, 1180, 0.9))
INIMIGOS = [
    ("cerco", "bandit", 860, 1545, 75, 4, (14, 16), 14), ("cerco-arco", "bandit-archer", 1040, 1565, 70, 2, (14, 16), 16), ("cerco-oeste", "bandit", 580, 1640, 90, 2, (14, 16), 16),
    ("patio", "bandit-shield", 800, 1150, 130, 3, (16, 17), 16), ("patio-leste", "bandit-shield", 1080, 1150, 110, 2, (16, 17), 16), ("patio-arco", "bandit-archer", 940, 1060, 120, 2, (16, 17), 16),
    ("ala-oeste", "bandit", 320, 1150, 80, 2, (16, 18), 16), ("ala-oeste-guarda", "oathbound", 320, 1090, 40, 1, (17, 17), 240),
    ("ala-leste", "bandit-shield", 1470, 1150, 80, 3, (16, 18), 16), ("antessala-guarda", "oathbound", 896, 770, 130, 2, (18, 19), 240), ("salao", "aldric", 896, 400, 30, 1, (20, 20), 600)]
MORADORES = []
PAPEIS = [("d-cronica", 250, 1060), ("d-carta", 1010, 226)]
PASSAGENS = [("sul", 846, 1890, 100, 30, "greenfall-02", "norte", (896, 1838)), ("norte", 700, 166, 52, 26, "mourning-01", "sul", (726, 262))]
LUGARES = [("cerco", "Acampamento do Cerco", 880, 1650, 230), ("portao", "Portão do Forte", 896, 1330, 130), ("patio", "Pátio de Armas", 896, 1130, 170), ("salao", "Salão do Juramento", 896, 380, 260)]


def povoar(s):
    for nome, x, y in (("tenda1", 1100, 1540), ("tenda2", 700, 1540), ("fogueira", 1010, 1560), ("palicada", 620, 1500), ("palicada", 1200, 1510), ("caixote1", 1150, 1570), ("barril", 1176, 1580), ("cavalete", 1180, 1680), ("saco", 670, 1570),
                       ("tenda2", 540, 1570), ("tronco", 520, 1680), ("ossos", 640, 1700), ("placa", 960, 1770), ("rochedo2", 1130, 1770)):
        s.por(nome, x, y)
    for x in (786, 1002):
        s.por("estandarte", x, 1462)
        s.por("braseiro", x + (-60 if x < 896 else 66), 1476)
    # pátio
    for nome, x, y in (("braseiro", 700, 1050), ("braseiro", 1090, 1050), ("coluna1", 600, 1230), ("coluna2", 1190, 1230), ("coluna3", 600, 1070), ("coluna3", 1190, 1070), ("muro2", 700, 1246), ("coluna_caida", 1070, 1250), ("caixote1", 548, 1030), ("barril", 1246, 1030), ("cavalete", 1220, 1290),
                       ("caixote2", 230, 1050), ("caixote1", 400, 1050), ("barril", 226, 1240), ("braseiro", 320, 1046), ("coluna2", 400, 1230),
                       ("tenda1", 1540, 1070), ("cavalete", 1390, 1070), ("braseiro", 1470, 1046), ("caixote1", 1560, 1240), ("barril", 1530, 1250), ("saco", 1390, 1240)):
        s.por(nome, x, y)
    # antessala e salão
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
    s.espalhar(["pedra2", "pedra4"], 26, -30, -8, 90)
