"""Vale de Greenfall: vila, santuário, riacho e o acampamento dos goblins. Níveis 1 a 8."""
ID, NOME, AMBIENTE = "greenfall-01", "Vale de Greenfall", "vale"
COLS, LINS = 60, 44
INICIO = (336, 1118)
PONTE = (914, 640)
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
    ("santuario", "slime", 486, 418, 84, 4, (1, 3), 12), ("margem", "slime", 704, 790, 84, 2, (1, 2), 12), ("margem-cuspe", "slime-spitter", 700, 840, 58, 1, (2, 4), 16),
    ("acampamento", "goblin", 1440, 610, 130, 4, (3, 6), 12), ("trilha-norte", "goblin", 1250, 345, 60, 1, (5, 7), 16),
    ("bosque", "goblin", 1440, 1164, 90, 3, (5, 8), 12), ("bosque-chefe", "goblin-captain", 1450, 1150, 60, 1, (8, 8), 240)]
MORADORES = [("maeve", 380, 1082, 180), ("bram", 268, 1022, 90), ("ilda", 506, 1036, 120), ("tobin", 604, 1062, 170)]
PAPEIS = [("d-marco", 512, 372), ("d-goblin", 1476, 468)]
PASSAGENS = [("norte", 1190, 0, 100, 30, "greenfall-02", "sul", (1240, 86))]
LUGARES = [("vila", "Vila de Greenfall", 390, 1085, 230), ("santuario", "Santuário Esquecido", 480, 356, 140), ("acampamento", "Acampamento Goblin", 1430, 590, 220), ("bosque", "Bosque da Lenha", 1440, 1130, 150)]


def povoar(s):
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
    s.por("placa", PONTE[0] + 122, PONTE[1] - 38)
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
