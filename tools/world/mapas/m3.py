"""Gruta da Nascente: mina abandonada, salão de cristais e o lago da Mãe Musgo. Níveis 11 a 16."""
ID, NOME, AMBIENTE = "greenfall-03", "Gruta da Nascente", "gruta"
COLS, LINS = 56, 46
INICIO = (380, 1370)
PONTE, LAJES, RIACHO = None, None, None
LAGOS = [(1400, 300, 190, 74), (420, 560, 74, 34)]
CAMINHOS = {
    "entrada": ([(380, 1520), (380, 1400), (400, 1260), (520, 1160), (680, 1120), (860, 1100)], 26),
    "oeste": ([(400, 1240), (360, 1080), (330, 920), (380, 740)], 22),
    "centro": ([(880, 1090), (960, 960), (940, 800), (960, 640)], 24),
    "atalho": ([(390, 720), (560, 640), (740, 620), (950, 630)], 20),
    "lago": ([(980, 640), (1130, 620), (1290, 580), (1390, 480)], 26),
    "leste": ([(900, 1090), (1080, 1140), (1250, 1080), (1380, 960)], 20),
}
ABERTOS = [(390, 1260, 190, 125), (890, 1110, 235, 150), (370, 690, 215, 190), (950, 640, 235, 175), (1400, 400, 310, 235), (1400, 930, 170, 135)]
SALAS = []
ZONA = ("rocha", 0, 0, 1e9, 1e9)
SAIDAS = [(380, 1472)]
BORDO, SOIS = 0, ()
INIMIGOS = [
    ("entrada", "slime", 560, 1150, 70, 2, (10, 12), 14), ("galeria", "slime", 900, 1110, 130, 4, (11, 13), 14), ("galeria-cuspe", "slime-spitter", 960, 1050, 110, 1, (12, 13), 16),
    ("poco", "goblin", 370, 740, 120, 4, (11, 13), 14), ("cristais", "slime-spitter", 950, 660, 130, 3, (12, 14), 16), ("cristais-geleia", "slime", 940, 620, 120, 2, (12, 14), 14),
    ("fundo", "goblin", 1400, 940, 90, 2, (12, 14), 14), ("lago", "slime-mother", 1390, 480, 70, 1, (15, 15), 360), ("lago-geleia", "slime", 1250, 470, 80, 2, (13, 15), 16)]
MORADORES = []
PAPEIS = [("d-mineiro", 1010, 1160)]
PASSAGENS = [("saida", 330, 1442, 100, 30, "greenfall-02", "gruta", (380, 1390))]
LUGARES = [("galeria", "Galeria dos Mineiros", 890, 1110, 190), ("cristais", "Salão dos Cristais", 950, 640, 190), ("lago", "A Nascente", 1400, 430, 250)]


def povoar(s):
    for nome, x, y in (("lampiao", 300, 1200), ("lampiao", 480, 1300), ("caixote1", 260, 1230), ("barril", 288, 1238), ("escora", 600, 1090), ("escora", 780, 1010), ("escora", 1020, 1010),
                       ("lampiao", 700, 1060), ("lampiao", 1080, 1070), ("caixote1", 1040, 1050), ("caixote2", 1066, 1062), ("saco", 1000, 1040), ("barril", 730, 1180), ("ossos", 820, 1190), ("caixote2", 760, 1196),
                       ("tenda1", 300, 600), ("fogueira", 380, 680), ("ossos", 470, 760), ("totem", 520, 600), ("totem", 230, 720),
                       ("tenda2", 1440, 850), ("lampiao", 1340, 870), ("caixote1", 1500, 880), ("ossos", 1330, 990)):
        s.por(nome, x, y)
    for nome, x, y in (("cristal1", 800, 560), ("cristal3", 850, 530), ("cristal2", 1080, 540), ("cristal1", 1120, 700), ("cristal2", 790, 730), ("cristal3", 950, 510), ("cristal1", 1180, 330), ("cristal2", 1650, 340), ("cristal3", 1620, 500),
                       ("cristal2", 1240, 230), ("cristal1", 1560, 240), ("cristal3", 290, 860), ("cristal2", 1530, 1000)):
        s.por(nome, x, y)
    for nome, x, y in (("cogumelo1", 340, 575), ("cogumelo2", 500, 585), ("cogumelo1", 1210, 380), ("cogumelo2", 1590, 410), ("cogumelo3", 1300, 390), ("cogumelo3", 1520, 385), ("cogumelo2", 560, 1230), ("cogumelo1", 1180, 1150), ("cogumelo3", 700, 610)):
        s.por(nome, x, y)
    s.espalhar(["estalagmite1", "estalagmite2", "estalagmite3", "rocha1", "rocha2", "cogumelo1", "cogumelo3"], 90, -46, -8, 58)
    s.espalhar(["rocha2", "rocha3"], 16, -200, -60, 120)
