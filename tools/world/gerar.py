"""Gera todo o Greenfall 01: arte, atlas e mapa do Tiled. Uso: python gerar.py"""
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

import arvores as A
import props as P
from chao import ALT_SEG, QUADROS_AGUA, brilho_agua, detalhes, pintar
from tracado import BOSQUE, CLAREIRA, COLS, H, INICIO, LADO, LINS, PONTE, RUINA, W, calcular
from util import recortar, rng, ruido

SAIDA = Path(__file__).resolve().parents[2] / "public" / "assets" / "world"
ESPELHO = 0x80000000  # bit do Tiled para espelhar na horizontal
RAIO_JOGADOR = 9  # px de arte (18 unidades de mundo)


# ------------------------------------------------------------------ catálogo
def catalogo():
    c = {}
    for i, (s, l, a, t) in enumerate([(1, 150, 118, 54), (2, 172, 132, 56), (11, 132, 108, 50), (14, 158, 126, 60)]):
        c[f"carvalho{i + 1}"] = A.carvalho(s, l, a, t)
    c["bordo1"] = A.carvalho(21, 138, 112, 54, "outono")
    for i, (s, l, a, n) in enumerate([(3, 104, 196, 7), (8, 92, 172, 6), (9, 118, 214, 8)]):
        c[f"pinheiro{i + 1}"] = A.pinheiro(s, l, a, n)
    for i, (s, l, a) in enumerate([(5, 96, 120), (6, 84, 112), (17, 104, 126)]):
        c[f"betula{i + 1}"] = A.betula(s, l, a)
    c["muda1"] = A.carvalho(31, 74, 60, 34)
    c["muda2"] = A.pinheiro(33, 58, 92, 5)
    for i, (l, a, f) in enumerate([(46, 32, None), (62, 40, None), (54, 38, "flor_rosa"), (40, 28, "flor_branca"), (74, 46, None)]):
        c[f"arbusto{i + 1}"] = A.arbusto(40 + i, l, a, flores=f)
    c["arbusto6"] = A.arbusto(52, 50, 36, "betula")
    for i in range(3):
        c[f"samambaia{i + 1}"] = A.samambaia(60 + i, 40 + i * 5)
    for i, (l, a, n) in enumerate([(22, 19, 10), (28, 23, 13), (17, 14, 8), (24, 26, 11), (32, 18, 15)]):
        c[f"capim{i + 1}"] = A.capim(70 + i, l, a, n)
    for i, f in enumerate(["flor_lilas", "flor_amarela", "flor_branca", "flor_azul"]):
        c[f"florido{i + 1}"] = A.capim(80 + i, 23, 20, 11, flor=f)
    for i in range(2):
        c[f"taboa{i + 1}"] = P.taboa(90 + i)
    for i, (l, a) in enumerate([(44, 34), (30, 24), (64, 48), (36, 26), (52, 38)]):
        c[f"pedra{i + 1}"] = P.pedra(100 + i, l, a)
    c["rochedo1"], c["rochedo2"] = P.rochedo(1), P.rochedo(4, 118, 80)
    c["muro1"], c["muro2"], c["muro3"] = P.muro(1), P.muro(2, 96, 4, "vale"), P.muro(3, 112, 6, "cai")
    c["coluna1"], c["coluna2"], c["coluna3"] = P.coluna(1), P.coluna(2, 66), P.coluna(3, 104, quebrada=False)
    c["coluna_caida"] = P.coluna_caida(1)
    c["obelisco"] = P.obelisco()
    c["toco"], c["tronco"] = P.toco(), P.tronco_caido()
    c["cerca1"], c["cerca2"], c["cerca_v"] = P.cerca(1), P.cerca(2, quebrada=True), P.cerca_vertical()
    c["placa"], c["lampiao"] = P.placa(), P.lampiao()
    c["caixote1"], c["caixote2"] = P.caixote(1), P.caixote(2, 24)
    c["barril"], c["saco"], c["poco"] = P.barril(), P.saco(), P.poco()
    c["casa1"] = P.casa(1)
    c["casa2"] = P.casa(2, 142, "ardosia", 0.32, (0.74,), 0.12, False)
    c["tenda1"], c["tenda2"] = P.tenda(1), P.tenda(2, 100)
    c["palicada"], c["totem"], c["cavalete"] = P.palicada(), P.totem(), P.cavalete()
    c["fogueira"], c["ossos"] = P.fogueira(), P.ossos()
    c["ponte_piso"], c["ponte_fundo"], c["ponte_frente"] = P.ponte()
    return c


# ------------------------------------------------------------------ colocação
class Cena:
    def __init__(self, cat, c):
        self.cat, self.c = cat, c
        self.itens = []
        self.ocup = np.zeros((H, W), bool)

    def por(self, nome, x, y, **kw):
        p = self.cat[nome]
        self.itens.append({"nome": nome, "x": int(round(x)), "y": int(round(y)), "tipo": p["tipo"], "sombra": p.get("sombra"), **kw})
        rx, ry = p.get("sombra") or (10, 6)
        if p["tipo"] == "arvore":
            rx, ry = p["colisao"] + 6, p["colisao"] + 4
        if nome.startswith(("rochedo", "muro")):
            self.marca(x, y + 14, rx + 16, ry + 46)
        self.marca(x, y, rx + 4, ry + 6)

    def marca(self, x, y, rx, ry):
        x0, x1, y0, y1 = int(max(0, x - rx)), int(min(W, x + rx)), int(max(0, y - ry)), int(min(H, y + ry))
        self.ocup[y0:y1, x0:x1] = True

    def cobre_aberto(self, nome, x, y):
        """Fração da copa que taparia chão andável."""
        p = self.cat[nome]
        alt = p["pe"] - 10
        larg = p["sombra"][0] * 2
        x0, x1 = int(max(0, x - larg * 0.42)), int(min(W, x + larg * 0.42))
        y0, y1 = int(max(0, y - alt * 0.95)), int(max(1, y - alt * 0.30))
        a = self.c["mata"][y0:y1, x0:x1]
        return float((a < 0).mean()) if a.size else 0.0


def povoar(cat, c):
    r = rng(7)
    s = Cena(cat, c)
    mata, rio, cam = c["mata"], c["rio"], c["cam"]
    dens = ruido(H, W, 150, r, 2)

    # --- lugares feitos à mão
    s.por("casa1", 226, 984)
    s.por("casa2", 452, 968)
    s.por("poco", 338, 1024)
    for x, y in ((143, 996), (150, 1016)):
        s.por("barril", x, y)
    s.por("caixote1", 344 - 14, 966)
    s.por("caixote2", 548, 976)
    s.por("barril", 566, 990)
    s.por("saco", 532, 992)
    s.por("lampiao", 296, 1048)
    s.por("lampiao", 516, 1006)
    s.por("placa", 604, 868)
    s.por("toco", 560, 1096)
    s.por("tronco", 598, 1150)
    # horta cercada ao sul do vilarejo
    for i in range(3):
        s.por("cerca1" if i != 1 else "cerca2", 172 + i * 66, 1226)
    s.por("cerca1", 172, 1156)
    s.por("cerca_v", 137, 1222)
    s.por("cerca1", 640, 1034)
    s.por("cerca2", 706, 1034)
    s.por("carvalho2", 486, 1232)
    s.por("betula1", 88 + 20, 1068)
    s.por("betula2", 690, 1138)
    # ponte
    px, py = PONTE
    s.por("ponte_piso", px, py + 38)
    s.por("ponte_fundo", px, py - 34)
    s.por("ponte_frente", px, py + 42)
    s.marca(px, py, 130, 48)
    s.por("lampiao", px - 112, py - 40)
    s.por("placa", px + 122, py - 38)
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
    s.por("tenda2", cx - 136, cy - 178)
    s.por("fogueira", cx + 88, cy - 160)
    s.por("tronco", cx + 2, cy - 150)
    s.por("cavalete", cx + 262, cy - 116)
    s.por("totem", cx - 246, cy - 92)
    s.por("totem", cx + 282, cy + 30)
    s.por("palicada", cx - 218, cy - 162)
    s.por("palicada", cx + 268, cy - 172)
    s.por("ossos", cx + 142, cy - 138)
    s.por("caixote1", cx + 112, cy - 196)
    s.por("caixote2", cx + 134, cy - 188)
    s.por("barril", cx - 74, cy - 184)
    s.por("saco", cx - 62, cy - 168)
    s.marca(cx, cy - 170, 230, 40)
    # bosque do sudeste: posto de lenha dos goblins
    bx, by = BOSQUE
    s.por("tenda1", bx + 74, by - 82)
    s.por("tronco", bx - 104, by - 58)
    s.por("toco", bx - 40, by - 84)
    s.por("toco", bx + 156, by + 22)
    s.por("totem", bx - 6, by - 112)
    s.por("rochedo2", bx + 168, by - 48)
    s.por("ossos", bx + 14, by - 30)
    # pedras grandes que marcam curvas
    s.por("rochedo1", 1130, 792)
    s.por("rochedo2", 770, 560)
    s.por("pedra3", 748, 900)
    s.por("pedra5", 1120, 566)
    s.por("pedra1", 560, 700)
    s.por("pedra4", 1716, 716)

    # --- mata: amostragem com espaçamento variável, sem tapar demais as áreas abertas
    postos = [(i["x"], i["y"], 60) for i in s.itens if i["tipo"] == "arvore"]
    altas = {"carv": ["carvalho1", "carvalho2", "carvalho3", "carvalho4"], "pin": ["pinheiro1", "pinheiro2", "pinheiro3"], "bet": ["betula1", "betula2", "betula3"]}
    especie = ruido(H, W, 240, r, 1)
    for _ in range(26000):
        x, y = int(r.integers(-20, W + 20)), int(r.integers(10, H + 120))
        xi, yi = min(W - 1, max(0, x)), min(H - 1, max(0, y))
        d = mata[yi, xi] + max(0, y - H + 1)
        if d < 15 or rio[yi, xi] < 26 or s.ocup[yi, xi]:
            continue
        esp = 58 + dens[yi, xi] * 26 + (16 if d > 150 else 0)
        if any((x - a) ** 2 + ((y - b) * 1.25) ** 2 < max(esp, q) ** 2 for a, b, q in postos):
            continue
        e = especie[yi, xi] + r.normal(0, 0.09)
        fam = "pin" if e < 0.40 else ("bet" if e > 0.70 else "carv")
        if r.uniform() < 0.015:
            nome = "bordo1"
        else:
            nome = altas[fam][int(r.integers(len(altas[fam])))]
        if s.cobre_aberto(nome, x, y) > 0.20:
            nome = "muda1" if r.uniform() < 0.6 else "muda2"
            if s.cobre_aberto(nome, x, y) > 0.22:
                continue
        postos.append((x, y, 44 if nome.startswith("muda") else 0))
        s.por(nome, x, y)

    # --- sub-bosque: fecha a borda da mata, para o limite ser visível
    borda = [(int(a), int(b)) for b, a in zip(*np.where((mata > 7) & (mata < 74) & (rio > 14)))]
    ordem = r.permutation(len(borda))[:16000]
    miudos = []
    nomes = ["arbusto1", "arbusto2", "arbusto3", "arbusto4", "arbusto5", "arbusto6", "samambaia1", "samambaia2", "samambaia3", "pedra1", "pedra5", "pedra2"]
    pesos = np.array([5, 6, 1.6, 1.6, 6, 1.2, 4, 4, 4, 0.8, 0.8, 0.8])
    for k in ordem:
        x, y = borda[k]
        nome = nomes[int(r.choice(len(nomes), p=pesos / pesos.sum()))]
        raio = cat[nome]["sombra"][0]
        if s.ocup[y, x] or any(abs(x - a) < (raio + q) * 0.80 and abs(y - b) < (raio + q) * 0.42 for a, b, q in miudos):
            continue
        miudos.append((x, y, raio))
        s.por(nome, x, y)
    # interior: samambaias esparsas
    for _ in range(2600):
        x, y = int(r.integers(0, W)), int(r.integers(20, H))
        if mata[y, x] < 74 or rio[y, x] < 18 or s.ocup[y, x]:
            continue
        nome = ["samambaia1", "samambaia2", "samambaia3", "arbusto1", "arbusto2"][int(r.integers(5))]
        raio = cat[nome]["sombra"][0]
        if any(abs(x - a) < 46 and abs(y - b) < 30 for a, b, q in miudos):
            continue
        miudos.append((x, y, raio))
        s.por(nome, x, y)

    # --- margem do riacho
    for _ in range(9000):
        x, y = int(r.integers(700, 1120)), int(r.integers(16, H - 4))
        if not (-5 < rio[y, x] < 9) or s.ocup[y, x] or abs(y - PONTE[1]) < 74:
            continue
        q = r.uniform()
        if q < 0.55:
            s.por(f"taboa{int(r.integers(1, 3))}", x, y)
        elif q < 0.8:
            s.por(["pedra2", "pedra4"][int(r.integers(2))], x, y, enfeite=True)
        s.marca(x, y, 34 + r.integers(0, 30), 26 + r.integers(0, 24))

    # --- capim alto e flores nas áreas abertas, em manchas
    mancha = ruido(H, W, 95, r, 2)
    flores = ruido(H, W, 120, r, 2)
    qual = ruido(H, W, 200, r, 1)
    miolo = np.hypot((np.arange(W)[None, :] - cx) / 235, (np.arange(H)[:, None] - cy - 20) / 150) < 1
    for _ in range(16000):
        x, y = int(r.integers(10, W - 10)), int(r.integers(20, H - 6))
        if mata[y, x] > 12 or cam[y, x] < 9 or rio[y, x] < 12 or s.ocup[y, x]:
            continue
        dist_ini = math.hypot(x - INICIO[0], y - INICIO[1])
        if dist_ini < 46:
            continue
        chance = np.clip((mancha[y, x] - 0.56) * 3.6, 0.0, 0.9) * (0.22 if miolo[y, x] else 1)
        chance = max(chance, 0.30 if mata[y, x] > -20 else 0)
        if r.uniform() > chance:
            continue
        if flores[y, x] > 0.60 and r.uniform() < 0.6:
            nome = f"florido{1 + int(np.clip((qual[y, x] - 0.25) * 8, 0, 3))}"
        else:
            nome = f"capim{int(r.integers(1, 6))}"
        s.por(nome, x, y)
        s.ocup[max(0, y - 8):y + 8, max(0, x - 12):x + 12] = True
    return s


# ------------------------------------------------------------------ colisão
def colisoes(cat, c, itens):
    """Lista de formas em px de arte: (tipo, nome, x, y, a, b, bloqueia_projetil)."""
    f = []
    mata, rio = c["mata"], c["rio"]
    px, py = PONTE
    # borda da mata: círculos tangentes ao limite, para o jogador deslizar sem enroscar
    R = 34
    faixa = (mata > R - 1.5) & (mata < R + 1.5)
    faixa[:R // 2], faixa[-R // 2:], faixa[:, :R // 2], faixa[:, -R // 2:] = 0, 0, 0, 0
    ys, xs = np.where(faixa)
    pts = np.c_[xs, ys].astype(float)
    vivos = np.ones(len(pts), bool)
    i = 0
    while vivos.any():
        i = int(np.argmax(vivos))
        # percorre o contorno pelo vizinho mais próximo ainda vivo
        atual = pts[i]
        while True:
            f.append(("elipse", "mata", atual[0], atual[1], R, R, True))
            d = np.hypot(*(pts - atual).T)
            vivos &= d >= 27
            perto = np.where(vivos & (d < 40))[0]
            if len(perto) == 0:
                break
            atual = pts[perto[np.argmin(d[perto])]]
    # miolo: células cheias, fundidas em retângulos
    cel = 16
    cheio = ndi.minimum_filter(mata, cel + 1)[cel // 2::cel, cel // 2::cel] > R - 13
    ch, cw = cheio.shape
    usado = np.zeros_like(cheio)
    for j in range(ch):
        for i in range(cw):
            if not cheio[j, i] or usado[j, i]:
                continue
            w = 1
            while i + w < cw and cheio[j, i + w] and not usado[j, i + w]:
                w += 1
            h = 1
            while j + h < ch and cheio[j + h, i:i + w].all() and not usado[j + h, i:i + w].any():
                h += 1
            usado[j:j + h, i:i + w] = True
            f.append(("ret", "mata", i * cel, j * cel, w * cel, h * cel, True))
    # riacho: círculos ao longo do eixo; bloqueia passo, não projétil
    eixo = c["eixo_rio"]
    ult = None
    for x, y in eixo:
        if y < 0 or y > H or (ult and math.hypot(x - ult[0], y - ult[1]) < 20):
            continue
        yi, xi = int(min(H - 1, y)), int(min(W - 1, x))
        linha = rio[yi]
        esq, dir_ = xi, xi
        while esq > 0 and linha[esq] < 2:
            esq -= 1
        while dir_ < W - 1 and linha[dir_] < 2:
            dir_ += 1
        raio = (dir_ - esq) / 2
        cxr = (dir_ + esq) / 2
        if abs(y - py) < raio + 44:
            continue
        if mata[max(0, yi - 90):yi + 90, max(0, esq - 30):dir_ + 30].min() > 0:
            continue
        f.append(("elipse", "agua", cxr, y, raio, raio, False))
        ult = (x, y)
    for y0, y1 in ((py - 106, py - 41), (py + 43, py + 108)):
        f.append(("ret", "agua", px - 49, y0, 98, y1 - y0, False))
    # guarda-corpos: um pouco além da água, para não haver fresta
    f.append(("ret", "ponte", px - 84, py - 42, 168, 6, False))
    f.append(("ret", "ponte", px - 84, py + 38, 168, 6, False))
    # objetos
    for it in itens:
        p = cat[it["nome"]]
        if it.get("enfeite") or mata[min(H - 1, max(0, it["y"])), min(W - 1, max(0, it["x"]))] > 26:
            continue
        proj = not p.get("baixo") and p["tipo"] != "arbusto"
        if "ret" in p:
            w, h = p["ret"]
            f.append(("ret", it["nome"], it["x"] - w / 2, it["y"] - h, w, h, proj))
        elif "colisao" in p:
            q = p["colisao"]
            f.append(("elipse", it["nome"], it["x"], it["y"] - q * 0.45, q, q, proj))
    return f


def grade_livre(formas, passo=2, raio=RAIO_JOGADOR):
    """Onde o centro do jogador pode estar, em grade de `passo` px de arte."""
    g = np.ones((H // passo, W // passo), bool)
    yy, xx = np.mgrid[0:H // passo, 0:W // passo]
    yy, xx = yy * passo + passo / 2, xx * passo + passo / 2
    g &= (xx > raio) & (xx < W - raio) & (yy > raio) & (yy < H - raio)
    for t, _, x, y, a, b, _p in formas:
        if t == "elipse":
            x0, x1, y0, y1 = x - a - raio, x + a + raio, y - a - raio, y + a + raio
        else:
            x0, x1, y0, y1 = x - raio, x + a + raio, y - raio, y + b + raio
        sl = (slice(max(0, int(y0 // passo) - 1), int(y1 // passo) + 2), slice(max(0, int(x0 // passo) - 1), int(x1 // passo) + 2))
        X, Y = xx[sl], yy[sl]
        if t == "elipse":
            d = np.hypot(X - x, Y - y) - a
        else:
            d = np.hypot(np.maximum(0, np.maximum(x - X, X - x - a)), np.maximum(0, np.maximum(y - Y, Y - y - b)))
        g[sl] &= d >= raio
    return g


def tapar_bolsoes(formas):
    """Fecha cantos que ninguém alcança (ou só por frestas), para nada nascer ou enroscar lá."""
    for _ in range(6):
        lab, _n = ndi.label(grade_livre(formas, raio=RAIO_JOGADOR + 2))
        principal = lab == lab[INICIO[1] // 2, INICIO[0] // 2]
        fora = grade_livre(formas) & ~ndi.binary_dilation(principal, iterations=2)
        if not fora.any():
            return formas
        folga = ndi.distance_transform_edt(fora)
        yy, xx = np.mgrid[0:fora.shape[0], 0:fora.shape[1]]
        while folga.max() > 0:
            j, k = np.unravel_index(np.argmax(folga), folga.shape)
            q = float(max(3, folga[j, k] * 2))
            formas.append(("elipse", "bolsao", k * 2 + 1, j * 2 + 1, q, q, False))
            folga[np.hypot(yy - j, xx - k) * 2 < q + RAIO_JOGADOR - 1] = 0
    return formas


# ------------------------------------------------------------------ saída
def empacotar(quadros, larg=2048):
    """Prateleiras simples; devolve imagem e posições."""
    ordem = sorted(quadros, key=lambda n: (-quadros[n].h, n))
    x = y = lh = 0
    pos = {}
    for n in ordem:
        t = quadros[n]
        if x + t.w + 2 > larg:
            x, y, lh = 0, y + lh + 2, 0
        pos[n] = (x, y)
        x += t.w + 2
        lh = max(lh, t.h)
    im = Image.new("RGBA", (larg, y + lh))
    for n in ordem:
        im.paste(quadros[n].imagem(), pos[n])
    return im, pos


def salvar_png(im, caminho):
    """PNG com paleta: a arte usa menos de 256 cores."""
    im = im.convert("RGBA")
    a = np.array(im)
    chave = a.reshape(-1, 4)
    chave[chave[:, 3] == 0] = 0
    v = chave.view(np.uint32).ravel()
    u, inv = np.unique(v, return_inverse=True)
    if len(u) > 256:
        im.save(caminho, optimize=True)
        return
    cores = u.view(np.uint8).reshape(-1, 4)
    ordem = np.argsort(cores[:, 3], kind="stable")
    volta = np.argsort(ordem)
    cores = cores[ordem]
    p = Image.fromarray(volta[inv].reshape(a.shape[:2]).astype(np.uint8), "P")
    p.putpalette(cores[:, :3].tobytes())
    transp = int((cores[:, 3] == 0).sum())
    p.save(caminho, optimize=True, **({"transparency": bytes(cores[:, 3])} if transp else {}))


def montar_atlas(cat, agua):
    """Atlas do jogo (camadas e quadros separados, aparados) e folha composta para o Tiled."""
    quadros, meta, compostos = {}, {}, {}
    for nome, p in cat.items():
        telas = p.get("camadas") or p["quadros"]
        rec, x0, y0 = recortar(*telas)
        w, h = rec[0].w, rec[0].h
        pe = float(p["pe"]) - y0
        ancora = (round((p["cx"] - x0) / w, 4), round(pe / h, 4))
        if "camadas" in p:
            sufixos = ["_tronco", "_copa"] if len(rec) == 2 else [""]
        else:
            sufixos = [f"_{i}" for i in range(len(rec))]
        for suf, t in zip(sufixos, rec):
            (ap,), ax, ay = recortar(t)
            quadros[nome + suf] = ap
            meta[nome + suf] = (ax, ay, w, h, ancora)
        comp = rec[0].copia()
        if len(rec) == 2 and "camadas" in p:
            comp.colar(rec[1], 0, 0)
        compostos[nome] = comp
        p["ancora"], p["tam"], p["n"], p["origem"] = ancora, (w, h), len(p.get("quadros", [])), (x0, y0)
    for i, (_, _, fr) in enumerate(agua):
        for q, t in enumerate(fr):
            if not t.a.any():
                t.ponto(0, 0, "agua", 3)
            (ap,), ax, ay = recortar(t)
            quadros[f"agua{i}_{q}"] = ap
            meta[f"agua{i}_{q}"] = (ax, ay, t.w, t.h, (0, 0))
    im, pos = empacotar(quadros)
    salvar_png(im, SAIDA / "props.png")
    fr = {}
    for n in sorted(pos):
        x, y = pos[n]
        t = quadros[n]
        ax, ay, w, h, anc = meta[n]
        fr[n] = {"frame": {"x": x, "y": y, "w": t.w, "h": t.h}, "rotated": False, "trimmed": True,
                 "spriteSourceSize": {"x": ax, "y": ay, "w": t.w, "h": t.h}, "sourceSize": {"w": w, "h": h}, "pivot": {"x": anc[0], "y": anc[1]}}
    atlas = {"frames": fr, "meta": {"app": "tools/world/gerar.py", "image": "props.png", "format": "RGBA8888", "size": {"w": im.width, "h": im.height}, "scale": "1"}}
    (SAIDA / "props.json").write_text(json.dumps(atlas, separators=(",", ":")))
    im2, pos2 = empacotar(compostos)
    salvar_png(im2, SAIDA / "props-tiled.png")
    return compostos, im2, pos2, im.size


def prop(n, t, v):
    return {"name": n, "type": t, "value": v}


def main():
    SAIDA.mkdir(parents=True, exist_ok=True)
    c = calcular()
    cat = catalogo()
    cena = povoar(cat, c)
    agua = brilho_agua(c)
    compostos, im2, pos2, tam_atlas = montar_atlas(cat, agua)
    chao = pintar(c, cena.itens)
    salvar_png(Image.fromarray(np.dstack([chao, np.full((H, W), 255, np.uint8)]), "RGBA"), SAIDA / "ground.png")
    salvar_png(detalhes().imagem(), SAIDA / "details.png")

    # camada de detalhes: flores em manchas, folhas na mata, seixos na trilha
    r = rng(13)
    mfl, qual = ruido(H, W, 110, r, 2), ruido(H, W, 210, r, 1)
    det = []
    for j in range(LINS):
        for i in range(COLS):
            x, y = i * LADO + 16, j * LADO + 16
            m, cam, rio = c["mata"][y, x], c["cam"][y, x], c["rio"][y, x]
            q, u = -1, r.uniform()
            ruina = math.hypot((x - RUINA[0]) / 150, (y - RUINA[1] - 26) / 105) < 1
            if rio < 22 or ruina:
                pass
            elif m > 0:
                q = int(r.integers(49, 62)) if u < 0.45 else -1
            elif cam < 14:
                q = int(r.integers(45, 49)) if u < 0.06 and cam < -8 else -1
            elif mfl[y, x] > 0.55 and u < 0.72:
                cor = int(np.clip(qual[y, x] * 7 - 1 + r.normal(0, 0.5), 0, 4))
                q = cor * 9 + int(np.clip((mfl[y, x] - 0.55) * 14 + r.uniform(-0.5, 0.7), 0, 2)) * 3 + int(r.integers(3))
            elif u < 0.17:
                q = int(r.choice([0, 1, 9, 10, 45, 46, 52, 54, 57, 49, 59, 60, 61]))
            det.append(q)

    formas = tapar_bolsoes(colisoes(cat, c, cena.itens))

    fg_det, fg_prop = 1 + COLS * LINS, 1 + COLS * LINS + 64
    nomes = list(cat)
    gid = {n: fg_prop + i for i, n in enumerate(nomes)}
    oid = [0]

    def obj(**k):
        oid[0] += 1
        return {"id": oid[0], "name": k.pop("name", ""), "type": k.pop("type", ""), "rotation": 0, "visible": True, "width": 0, "height": 0, **k}

    o_props = []
    for it in sorted(cena.itens, key=lambda i: i["y"]):
        p = cat[it["nome"]]
        w, h = p["tam"]
        ax, ay = p["ancora"]
        # Tiled ancora o objeto-tile no canto inferior esquerdo
        o_props.append(obj(name=it["nome"], type=it["tipo"], gid=gid[it["nome"]], x=round(it["x"] - ax * w), y=round(it["y"] + (1 - ay) * h), width=w, height=h))
    VAZADOS = {"agua", "ponte", "bolsao"}
    o_col = []
    for t, n, x, y, a, b, proj in formas:
        # `proj` marca o que é alto. O que é baixo também para projéteis, mas não a visão; água, ponte e bolsões não param nada.
        pr = [prop("blocksProjectiles", "bool", bool(proj) or n not in VAZADOS), prop("blocksSight", "bool", bool(proj))]
        if t == "elipse":
            o_col.append(obj(name=n, x=round(x - a, 1), y=round(y - a, 1), width=round(2 * a, 1), height=round(2 * a, 1), ellipse=True, properties=pr))
        else:
            o_col.append(obj(name=n, x=round(x, 1), y=round(y, 1), width=round(a, 1), height=round(b, 1), properties=pr))

    def area(nome, x, y, raio, qtd, niveis):
        return obj(name=nome, type="spawn", x=x, y=y, point=True, properties=[
            prop("enemyId", "string", "goblin"), prop("maxAlive", "int", qtd), prop("respawnMs", "int", 12000), prop("radius", "float", raio),
            prop("levelMin", "int", niveis[0]), prop("levelMax", "int", niveis[1])])

    o_spawn = [area("acampamento", CLAREIRA[0] + 10, CLAREIRA[1] + 20, 130, 4, (3, 10)), area("santuario", RUINA[0] + 6, RUINA[1] + 88, 74, 1, (1, 3)), area("bosque", BOSQUE[0], BOSQUE[1] + 34, 90, 2, (1, 6))]
    o_jog = [obj(name="inicio", type="player", x=INICIO[0], y=INICIO[1], point=True)]

    # efeitos: luzes, fumaça, feixes de sol e reflexos da água
    ef = []

    def luz(nome, x, y, raio, cor, forca, pulso):
        ef.append(obj(name=nome, type="luz", x=round(x), y=round(y), point=True, properties=[
            prop("raio", "float", raio), prop("cor", "string", cor), prop("forca", "float", forca), prop("pulso", "string", pulso)]))

    for it in cena.itens:
        p = cat[it["nome"]]
        x0, y0 = it["x"] - p["cx"], it["y"] - p["pe"]
        if it["nome"] == "fogueira":
            luz("fogo", it["x"], it["y"] - 14, 110, "#ff9a4a", 0.55, "fogo")
            ef.append(obj(name="faiscas", type="faiscas", x=it["x"], y=it["y"] - 24, point=True))
        elif it["nome"] == "lampiao":
            luz("lampiao", x0 + 31, y0 + 30, 46, "#ffc870", 0.38, "vela")
        elif it["nome"] == "obelisco":
            luz("runas", it["x"] - 4, it["y"] - 82, 74, "#5fe0c4", 0.34, "runa")
        for lx, ly in p.get("luzes", []):
            luz("janela", x0 + lx, y0 + ly, 34, "#ffb25a", 0.32, "vela")
        if "fumaca" in p:
            ef.append(obj(name="chamine", type="fumaca", x=round(x0 + p["fumaca"][0]), y=round(y0 + p["fumaca"][1]), point=True))
    for x, y, esc in ((520, 300, 1.0), (640, 1000, 0.9), (1290, 520, 1.15), (1560, 640, 1.0), (1420, 1050, 1.0), (760, 640, 0.8), (250, 1110, 0.8)):
        ef.append(obj(name="sol", type="feixe", x=x, y=y, point=True, properties=[prop("escala", "float", esc)]))
    for i, (x, y, fr) in enumerate(agua):
        ef.append(obj(name=f"agua{i}", type="agua", x=x, y=y, width=fr[0].w, height=ALT_SEG, properties=[prop("quadros", "int", QUADROS_AGUA)]))

    def grupo(i, n, objs):
        return {"id": i, "name": n, "type": "objectgroup", "draworder": "topdown", "objects": objs, "opacity": 1, "visible": True, "x": 0, "y": 0}

    def tiles(i, n, dados):
        return {"id": i, "name": n, "type": "tilelayer", "width": COLS, "height": LINS, "data": dados, "opacity": 1, "visible": True, "x": 0, "y": 0}

    ts_props = {"firstgid": fg_prop, "name": "props", "columns": 0, "margin": 0, "spacing": 0, "tilewidth": max(p["tam"][0] for p in cat.values()),
                "tileheight": max(p["tam"][1] for p in cat.values()), "tilecount": len(nomes), "tiles": []}
    for i, n in enumerate(nomes):
        p = cat[n]
        ts_props["tiles"].append({
            "id": i, "type": p["tipo"], "image": "props-tiled.png", "imagewidth": im2.width, "imageheight": im2.height,
            "x": pos2[n][0], "y": pos2[n][1], "width": p["tam"][0], "height": p["tam"][1],
            "properties": [prop("nome", "string", n), prop("ancoraX", "float", p["ancora"][0]), prop("ancoraY", "float", p["ancora"][1]), prop("quadros", "int", p["n"])]})
    tmj = {
        "type": "map", "version": "1.10", "tiledversion": "1.11.2", "orientation": "orthogonal", "renderorder": "right-down", "infinite": False, "compressionlevel": -1,
        "width": COLS, "height": LINS, "tilewidth": LADO, "tileheight": LADO, "nextlayerid": 8, "nextobjectid": oid[0] + 1,
        "properties": [prop("id", "string", "greenfall-01"), prop("nome", "string", "Vale de Greenfall")],
        "tilesets": [
            {"firstgid": 1, "name": "ground", "image": "ground.png", "imagewidth": W, "imageheight": H, "tilewidth": LADO, "tileheight": LADO, "columns": COLS, "tilecount": COLS * LINS, "margin": 0, "spacing": 0},
            {"firstgid": fg_det, "name": "details", "image": "details.png", "imagewidth": 256, "imageheight": 256, "tilewidth": LADO, "tileheight": LADO, "columns": 8, "tilecount": 64, "margin": 0, "spacing": 0},
            ts_props],
        "layers": [
            tiles(1, "ground", list(range(1, COLS * LINS + 1))), tiles(2, "details", [0 if q < 0 else (fg_det + q) | (ESPELHO if r.uniform() < 0.5 else 0) for q in det]),
            grupo(3, "props", o_props), grupo(4, "collision", o_col), grupo(5, "spawns", o_spawn), grupo(6, "player", o_jog), grupo(7, "effects", ef)],
    }
    (SAIDA / "greenfall-01.tmj").write_text(json.dumps(tmj, separators=(",", ":"), ensure_ascii=False, default=lambda o: o.item()))

    g = grade_livre(formas)
    lab, n = ndi.label(g)
    print(f"props: {len(o_props)}  colisões: {len(o_col)}  atlas: {tam_atlas}  regiões andáveis: {n}  área andável: {g.mean():.0%}")


if __name__ == "__main__":
    main()
