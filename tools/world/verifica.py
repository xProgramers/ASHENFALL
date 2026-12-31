"""Confere um mapa gerado e desenha uma vista anotada. Uso: MAPA=2 [SAIDA=pasta] python verifica.py [vista.png]

Procura o que estraga a exploração: lugar inalcançável, passagem estreita, canto em que se fica preso, vazio sem nada para fazer.
Sai com erro se houver algo a corrigir. Coordenadas em px de arte, as mesmas dos arquivos de mapas/."""
import json
import math
import os
import sys
from importlib import import_module
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra

M = import_module(f"mapas.m{os.environ.get('MAPA', '1')}")
PASTA = Path(os.environ.get("SAIDA") or Path(__file__).resolve().parents[2] / "public" / "assets" / "world")
P = 4            # lado da célula, px de arte
RAIO = 9         # corpo do jogador
FOLGA = 22       # meia largura que uma passagem precisa ter: cabe o jogador e a luta
VAZIO = 620      # distância máxima, a pé em linha reta, até algo com que se envolver
VEL = 122.5      # px de arte por segundo, correndo
ELITES = {"goblin-captain", "boar-old", "wolf-alpha", "bandit-collector", "bandit-huntress", "slime-mother", "crystal-heart", "aldric", "bandit-marshal",
          "toad-king", "pale-weaver", "ferryman", "bell-ringer", "widow", "urda", "drowned-bride", "bone-captain", "grave-warden", "morvana"}


def afastamento(formas, W, H):
    """Distância de cada célula até o obstáculo mais próximo ou a beira do mapa."""
    X, Y = np.meshgrid((np.arange(W // P) + .5) * P, (np.arange(H // P) + .5) * P)
    d = np.minimum(np.minimum(X, W - X), np.minimum(Y, H - Y))
    for o in formas:
        x, y, w, h = o["x"], o["y"], o["width"], o["height"]
        m = 70
        sl = (slice(max(0, int((y - m) // P)), int((y + h + m) // P) + 1), slice(max(0, int((x - m) // P)), int((x + w + m) // P) + 1))
        a, b = X[sl], Y[sl]
        q = np.hypot(a - x - w / 2, b - y - h / 2) - w / 2 if o.get("ellipse") else np.hypot(np.maximum(0, np.maximum(x - a, a - x - w)), np.maximum(0, np.maximum(y - b, b - y - h)))
        d[sl] = np.minimum(d[sl], q)
    return d


def caminhada(livre, pontos):
    """Distância a pé a partir de cada ponto, contornando obstáculos."""
    h, w = livre.shape
    ident = np.full(livre.shape, -1)
    ident[livre] = np.arange(livre.sum())
    linhas, colunas, pesos = [], [], []
    for dj, di, c in ((0, 1, P), (1, 0, P), (1, 1, P * 1.4142), (1, -1, P * 1.4142)):
        a = ident[: h - dj, max(0, -di): w - max(0, di)]
        b = ident[dj:, max(0, di): w - max(0, -di)]
        ok = (a >= 0) & (b >= 0)
        linhas.append(a[ok]); colunas.append(b[ok]); pesos.append(np.full(ok.sum(), c))
    n = int(livre.sum())
    g = coo_matrix((np.concatenate(pesos), (np.concatenate(linhas), np.concatenate(colunas))), shape=(n, n)).tocsr()
    fontes = [int(ident[int(y // P), int(x // P)]) for x, y in pontos]
    d = dijkstra(g, directed=False, indices=[f for f in fontes if f >= 0])
    saida = []
    k = 0
    for f in fontes:
        q = np.full(livre.shape, np.inf)
        if f >= 0:
            q[livre] = d[k]
            k += 1
        saida.append(q)
    return saida


def main():
    t = json.loads((PASTA / f"{M.ID}.tmj").read_text())
    W, H = t["width"] * t["tilewidth"], t["height"] * t["tileheight"]
    L = {l["name"]: l.get("objects", []) for l in t["layers"]}
    erros, avisos = [], []
    d = afastamento(L["collision"], W, H)
    livre = d >= RAIO
    ini = L["player"][0]
    lab, _ = ndi.label(livre, np.ones((3, 3)))
    casa = lab[int(ini["y"] // P), int(ini["x"] // P)]
    alcance = lab == casa
    for i, n in enumerate(np.bincount(lab.ravel())):
        if i and i != casa and n > 6:
            y, x = np.argwhere(lab == i)[0] * P
            erros.append(f"bolsão isolado de {n * P * P} px² perto de ({x}, {y})")

    # onde só se passa espremido
    nucleo = alcance & (d >= FOLGA)
    ll, n = ndi.label(nucleo, np.ones((3, 3)))
    if n:
        tam = np.bincount(ll.ravel()); tam[0] = 0
        maior = int(tam.argmax())
        for i in range(1, n + 1):
            if i != maior and tam[i] * P * P > 14000:
                y, x = (np.argwhere(ll == i).mean(0) * P).astype(int)
                erros.append(f"área de {tam[i] * P * P} px² em torno de ({x}, {y}) só se alcança por passagem com menos de {FOLGA * 2} px")
    # cantos fundos e estreitos: longe do miolo largo, cercados de obstáculo
    longe = alcance & (ndi.distance_transform_edt(~nucleo) * P > 75)
    ll, n = ndi.label(longe, np.ones((3, 3)))
    for i in range(1, n + 1):
        if (ll == i).sum() * P * P > 900:
            y, x = (np.argwhere(ll == i).mean(0) * P).astype(int)
            avisos.append(f"beco estreito perto de ({x}, {y})")

    def pisa(x, y, r):
        j, i = int(y // P), int(x // P)
        k = int(r // P) + 1
        q = alcance[max(0, j - k):j + k + 1, max(0, i - k):i + k + 1]
        return q.any()

    props = lambda o: {p["name"]: p["value"] for p in o.get("properties", [])}
    seguros = [("início", ini["x"], ini["y"])]
    for o in L["npcs"]:
        seguros.append((f"morador {o['name']}", o["x"], o["y"]))
        if not pisa(o["x"], o["y"], 26):
            erros.append(f"morador {o['name']} fora de alcance")
    for o in L["documents"]:
        if not pisa(o["x"], o["y"], 20):
            erros.append(f"papel {o['name']} fora de alcance")
    alvos = []
    for o in L["portals"]:
        q = props(o)
        seguros.append((f"passagem {o['name']}", q["saidaX"], q["saidaY"]))
        alvos.append((o["name"], q["saidaX"], q["saidaY"]))
        if not alcance[int(q["saidaY"] // P), int(q["saidaX"] // P)]:
            erros.append(f"saída da passagem {o['name']} fora de alcance")
        faixa = alcance[int(o["y"] // P):int((o["y"] + o["height"]) // P) + 1, int(o["x"] // P):int((o["x"] + o["width"]) // P) + 1]
        if not faixa.any():
            erros.append(f"não dá para encostar na passagem {o['name']}")
    for o in L["places"]:
        q = props(o)
        if q.get("marco"):
            seguros.append((f"marco {o['name']}", o["x"], o["y"]))
            alvos.append((o["name"], o["x"], o["y"]))
            if not alcance[int(o["y"] // P), int(o["x"] // P)]:
                erros.append(f"a chegada do marco {o['name']} está bloqueada")
        elif not pisa(o["x"], o["y"], q["radius"] * .6):
            erros.append(f"lugar {o['name']} fora de alcance")

    total, por_nivel, quem = 0, {}, {}
    X, Y = np.meshgrid((np.arange(W // P) + .5) * P, (np.arange(H // P) + .5) * P)
    interesse = np.ones(alcance.shape, bool)
    ids = set()
    for o in L["spawns"]:
        q = props(o)
        if o["name"] in ids:
            erros.append(f"duas áreas chamadas {o['name']}")
        ids.add(o["name"])
        total += q["maxAlive"]
        quem[q["enemyId"]] = quem.get(q["enemyId"], 0) + q["maxAlive"]
        por_nivel[(q["levelMin"], q["levelMax"])] = por_nivel.get((q["levelMin"], q["levelMax"]), 0) + q["maxAlive"]
        interesse[int(o["y"] // P), int(o["x"] // P)] = False
        ok = tot = 0
        for a in range(0, 360, 15):
            for k in (.3, .65, .95):
                x, y = o["x"] + math.cos(math.radians(a)) * q["radius"] * k, o["y"] + math.sin(math.radians(a)) * q["radius"] * k
                tot += 1
                j, i = int(y // P), int(x // P)
                ok += 0 <= j < alcance.shape[0] and 0 <= i < alcance.shape[1] and bool(alcance[j, i])
        if ok / tot < .45:
            erros.append(f"área {o['name']} em ({o['x']}, {o['y']}): só {ok / tot:.0%} dela é alcançável")
        for n, x, y in seguros:
            if math.hypot(o["x"] - x, o["y"] - y) - q["radius"] < 190:
                erros.append(f"área {o['name']} em cima de {n}: afaste para mais de {190 + q['radius']:.0f} px")
    for o in (*L["npcs"], *L["documents"], *L["places"], *L["portals"]):
        interesse[min(alcance.shape[0] - 1, int(o["y"] // P)), min(alcance.shape[1] - 1, int(o["x"] // P))] = False
    dist = ndi.distance_transform_edt(interesse) * P * alcance
    while dist.max() > VAZIO:
        j, i = np.unravel_index(dist.argmax(), dist.shape)
        avisos.append(f"vazio: nada a menos de {dist[j, i]:.0f} px de ({i * P}, {j * P})")
        dist[np.hypot(X - i * P, Y - j * P) < VAZIO] = 0

    print(f"{M.ID}: {W}x{H}, {alcance.mean():.0%} do mapa é andável ({alcance.sum() * P * P / 1e6:.1f} milhões de px²; o Cais antigo tinha 0,7)")
    print(f"inimigos: {total} em {len(L['spawns'])} áreas; {dict(sorted(quem.items(), key=lambda k: -k[1]))}")
    print("níveis:", ", ".join(f"{a}-{b}: {n}" for (a, b), n in sorted(por_nivel.items())))
    dd = caminhada(alcance, [(x, y) for _, x, y in alvos])
    pares = [(dd[i][int(y // P), int(x // P)] / VEL, a[0], b) for i, a in enumerate(alvos) for b, x, y in alvos[i + 1:]]
    print("a pé, em segundos:", ", ".join(f"{a}→{b} {s:.0f}" for s, a, b in sorted(pares, reverse=True)))
    fim = [x[np.isfinite(x)].max() / VEL if np.isfinite(x).any() else math.inf for x in dd]
    print(f"ponto mais distante a partir de cada chegada: {', '.join(f'{a[0]} {s:.0f} s' for a, s in zip(alvos, fim))}")
    marcos = [q for q, a in zip(dd, alvos) if a[0].startswith("marco")]
    if marcos:
        perto = np.minimum.reduce(marcos)
        print(f"até o marco mais próximo: no máximo {perto[np.isfinite(perto)].max() / VEL:.0f} s")
    for a in avisos:
        print("aviso:", a)
    for e in erros:
        print("ERRO:", e)
    print("sem erros" if not erros else f"{len(erros)} erro(s)")

    if len(sys.argv) > 1:
        im = Image.open(PASTA / f"mini-{M.ID}.png").convert("RGB").resize((1600, 1600 * H // W))
        e = 1600 / W
        m = np.asarray(Image.fromarray((alcance * 255).astype(np.uint8)).resize(im.size, 0)) > 0
        a = np.asarray(im).astype(float)
        a = np.where(m[..., None], a * .85 + np.array([255, 214, 90]) * .15, a * .5)
        b = m ^ np.roll(m, 1, 0) | m ^ np.roll(m, 1, 1)
        a[b] = (255, 226, 120)
        im = Image.fromarray(a.astype(np.uint8))
        dr = ImageDraw.Draw(im)
        fonte = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 13)
        for o in L["spawns"]:
            q = props(o)
            r = q["radius"] * e
            x, y = o["x"] * e, o["y"] * e
            cor = (255, 90, 80) if q["enemyId"] not in ELITES else (255, 60, 255)
            dr.ellipse([x - r, y - r, x + r, y + r], outline=cor, width=2)
            dr.text((x, y), f"{q['enemyId']} {q['maxAlive']}\nn{q['levelMin']}-{q['levelMax']}", font=fonte, fill="white", stroke_width=2, stroke_fill="black", anchor="mm", align="center")
        for o in L["places"]:
            q = props(o)
            dr.text((o["x"] * e, o["y"] * e - 26), q["nome"], font=ImageFont.truetype(fonte.path, 18), fill=(150, 255, 225) if q.get("marco") else (255, 236, 160), stroke_width=3, stroke_fill="black", anchor="mm")
        for o in L["portals"]:
            x, y = (o["x"] + o["width"] / 2) * e, (o["y"] + o["height"] / 2) * e
            dr.ellipse([x - 9, y - 9, x + 9, y + 9], fill=(190, 150, 255), outline="black", width=2)
        for i in range(0, W, 500):
            dr.text((i * e + 2, 2), str(i), font=fonte, fill=(200, 200, 200), stroke_width=2, stroke_fill="black")
        for j in range(500, H, 500):
            dr.text((2, j * e), str(j), font=fonte, fill=(200, 200, 200), stroke_width=2, stroke_fill="black")
        im.save(sys.argv[1])
    sys.exit(1 if erros else 0)


if __name__ == "__main__":
    main()
