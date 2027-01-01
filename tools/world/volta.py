"""Cenário em volta de cada mapa, só para o mapa e o minimapa não mostrarem vazio.

Planta, do lado de fora, as árvores que já existem na beira mais próxima; prolonga os rios; e, onde a beira é
parede de caverna ou de castelo, continua a rocha. Não muda o jogo: ninguém chega lá.

    python3 tools/world/volta.py [mapa ...]

Lê `<mapa>.tmj`, `mini-<mapa>.png` e o atlas dos props; grava `volta-<mapa>.png`, que se desenha por cima da
miniatura: o meio é transparente, menos onde a copa de uma árvore de fora passa da beira.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

PASTA = Path(__file__).resolve().parents[2] / "public/assets/world"
# Pontos da miniatura a mais de cada lado. Iguais a VOLTA em src/ui/map/view.ts.
LADO, ALTO = 700, 330
RIOS = ("greenfall-01", "mourning-02")  # mapas com um rio de norte a sul
PASSO = 62  # distância entre árvores, em unidades do mundo
ARVORES = ("betula", "bordo", "carvalho", "pinheiro", "cipreste", "seca", "salgueiro", "m2_bordo", "m2_dourado", "m2_rubro")


def sprites(sufixo, escala):
    atlas = json.loads((PASTA / f"props{sufixo}.json").read_text())["frames"]
    folha = Image.open(PASTA / f"props{sufixo}.png").convert("RGBA")
    out = {}
    for nome in {n.removesuffix("_tronco").removesuffix("_copa") for n in atlas}:
        if not nome.startswith(ARVORES):
            continue
        partes = [atlas[n] for n in (nome + "_tronco", nome + "_copa", nome) if n in atlas]
        tam, pivo = partes[0]["sourceSize"], partes[0]["pivot"]
        im = Image.new("RGBA", (tam["w"], tam["h"]))
        for p in partes:
            f, s = p["frame"], p["spriteSourceSize"]
            q = folha.crop((f["x"], f["y"], f["x"] + f["w"], f["y"] + f["h"]))
            im.alpha_composite(q, (s["x"], s["y"]))
        w, h = max(1, round(im.width * escala)), max(1, round(im.height * escala))
        out[nome] = (im.resize((w, h), Image.LANCZOS), round(w * pivo["x"]), round(h * pivo["y"]))
    return out


def rocha(mini, A, L, rng):
    """Cobre a área com pedaços sorteados das partes mais escuras e lisas da miniatura."""
    lum, n = mini.astype(float).mean(2), 24
    pico = ndi.maximum_filter(lum, n + 1)[n:-n, n:-n]
    ys, xs = np.where(pico <= np.percentile(pico, 1))
    out = np.zeros((A + n, L + n, 3), np.uint8)
    for y in range(0, A, n):
        for x in range(0, L, n):
            k = rng.integers(len(ys))
            a, b = ys[k] + n // 2, xs[k] + n // 2
            q = mini[a:a + n, b:b + n]
            out[y:y + n, x:x + n] = q[:, ::-1] if rng.random() < 0.5 else q
    return out[:A, :L]


def gerar(mapa):
    m = json.loads((PASTA / f"{mapa}.tmj").read_text())
    W, H = m["width"] * m["tilewidth"], m["height"] * m["tileheight"]
    mini = np.array(Image.open(PASTA / f"mini-{mapa}.png").convert("RGB"))
    h, w = mini.shape[:2]
    escala, rng = w / W, np.random.default_rng(sum(map(ord, mapa)))
    arte = sprites("-pantano" if mapa.startswith("mourning") else "", escala)
    camadas = {c["name"]: c.get("objects", []) for c in m["layers"]}
    # No Tiled, o objeto com imagem é ancorado embaixo, no meio do pé.
    dentro = [(o["x"] * escala, o["y"] * escala, o["name"]) for o in camadas["props"] if o["name"] in arte]

    A, L = h + 2 * ALTO, w + 2 * LADO
    yy, xx = np.mgrid[0:A, 0:L]
    my, mx = np.clip(yy - ALTO, 0, h - 1), np.clip(xx - LADO, 0, w - 1)
    fora = (yy - ALTO != my) | (xx - LADO != mx)

    # Onde a beira é rocha escura, o lado de fora também é.
    lum = mini.astype(float).mean(2)
    escuro = ndi.uniform_filter((lum < 42).astype(float), 41, mode="nearest") > 0.6
    em_volta = np.concatenate([escuro[0], escuro[-1], escuro[:, 0], escuro[:, -1]]).mean()
    so_rocha = em_volta > 0.9
    longe = np.hypot(yy - ALTO - my, xx - LADO - mx)
    # A divisa entre mata e rocha ondula, e a rocha de um mapa aberto acaba logo adiante.
    onda = ndi.gaussian_filter(rng.normal(0, 1, (A, L)), 22)
    onda *= 45 / onda.std()
    solta = np.minimum(1, longe / 60)
    oy = np.where(yy - ALTO == my, np.clip(my + onda * solta, 0, h - 1), my).astype(int)
    ox = np.where(xx - LADO == mx, np.clip(mx + np.roll(onda, 211, 1) * solta, 0, w - 1), mx).astype(int)
    pedra = np.ones((A, L), bool) if so_rocha else escuro[oy, ox] & ((em_volta > 0.5) | (longe < 95 + onda * 0.6))

    base = np.zeros((A, L, 3), np.uint8)
    beira = np.ones((h, w), bool)
    beira[60:-60, 60:-60] = False
    chao = np.median(mini[beira & (lum < np.percentile(lum[beira & ~escuro], 45) if (beira & ~escuro).any() else beira) & ~escuro], axis=0) if (beira & ~escuro).any() else np.zeros(3)
    grao = ndi.gaussian_filter(rng.normal(0, 1, (A, L)), 1.2)[..., None] * 14
    base[:] = np.clip(chao * 0.82 + grao, 0, 255)
    if pedra.any():
        base[pedra] = rocha(mini, A, L, rng)[pedra]

    # Rios e lagos cortados pela beira continuam, espelhados.
    desenho = Image.new("L", (w, h), 0)
    traco = ImageDraw.Draw(desenho)
    for o in camadas["collision"]:
        if o["name"] == "agua":
            caixa = [v * escala for v in (o["x"], o["y"], o["x"] + o["width"], o["y"] + o["height"])]
            (traco.ellipse if o.get("ellipse") else traco.rectangle)(caixa, fill=255)
    agua = ndi.binary_closing(np.pad(np.array(desenho) > 0, 12, mode="edge"), iterations=8)[12:-12, 12:-12]
    if mapa in RIOS:  # uma ponte corta a água; o rio continua por baixo dela
        agua |= ndi.binary_closing(np.pad(agua, 40), np.ones((45, 1)))[40:-40, 40:-40]
    borda = np.zeros((h, w), bool)
    borda[:4] = borda[-4:] = borda[:, :4] = borda[:, -4:] = True
    grosso = ndi.binary_dilation(agua, iterations=7)
    espelho = np.zeros((A, L), bool)
    ey, ex = yy - ALTO, xx - LADO
    ry, rx = np.where(ey < 0, -ey - 1, np.where(ey >= h, 2 * h - ey - 1, ey)), np.where(ex < 0, -ex - 1, np.where(ex >= w, 2 * w - ex - 1, ex))
    # Só em frente de cada lado; nos cantos, mata.
    frente = fora & ((ey == np.clip(ey, 0, h - 1)) | (ex == np.clip(ex, 0, w - 1))) & ~pedra
    lab, n = ndi.label(grosso)
    toca = np.unique(lab[borda & agua])
    if len(toca):
        vale = np.isin(lab, toca)
        espelho[frente] = vale[ry[frente], rx[frente]]
        # Só o que começa na beira: o espelho não pode repetir mais adiante um rio do meio do mapa.
        pedacos, _ = ndi.label(espelho)
        espelho = np.isin(pedacos, np.unique(pedacos[espelho & (longe <= 1.5)]))
        base[espelho] = mini[ry[espelho], rx[espelho]]
    livre = ndi.binary_dilation(espelho, iterations=5)

    # Passagens: a copa não pode tapar a entrada.
    portas = [((o["x"] - 60) * escala, (o["y"] - 60) * escala, (o["x"] + o["width"] + 60) * escala, (o["y"] + o["height"] + 60) * escala) for o in camadas.get("portals", [])]

    plantas = []
    perto = [(x, y, n) for x, y, n in dentro if min(x, y, w - x, h - y) < 130]
    if perto and not so_rocha:
        P = np.array([(x, y) for x, y, _ in perto])
        passo = PASSO * escala
        for j in range(int(A / passo) + 4):
            for i in range(int(L / passo) + 2):
                x = (i + (j % 2) * 0.5 + rng.uniform(-0.38, 0.38)) * passo - LADO
                y = (j + rng.uniform(-0.38, 0.38)) * passo - ALTO
                if 0 <= x < w and 0 <= y < h:
                    continue
                # Junto da beira, as árvores dali; quanto mais longe, mais misturadas.
                px, py = min(w - 1, max(0, x)), min(h - 1, max(0, y))
                solto = min(1.0, max(abs(x - px), abs(y - py)) / 260)
                if rng.random() < solto:
                    px, py = P[rng.integers(len(P))]
                else:
                    px, py = px + rng.normal(0, 30 + 300 * solto), py + rng.normal(0, 30 + 300 * solto)
                if pedra[int(np.clip(y + ALTO, 0, A - 1)), int(np.clip(x + LADO, 0, L - 1))]:
                    continue
                d = np.hypot(P[:, 0] - px, P[:, 1] - py)
                k = np.argpartition(d, min(14, len(d) - 1))[:14]
                nome = perto[int(rng.choice(k))][2]
                im, ax, ay = arte[nome]
                x0, y0 = round(x) - ax, round(y) - ay
                if any(x0 < c and x0 + im.width > a and y0 < d2 and y0 + im.height > b for a, b, c, d2 in portas):
                    continue
                q = livre[max(0, y0 + ALTO):max(0, y0 + im.height + ALTO), max(0, x0 + LADO + im.width // 4):max(0, x0 + LADO + im.width * 3 // 4)]
                if q.any():
                    continue
                plantas.append((y, x0, y0, nome, True))
        plantas += [(y, round(x) - arte[n][1], round(y) - arte[n][2], n, False) for x, y, n in perto]
    plantas.sort()

    tela = Image.fromarray(base).convert("RGBA")
    tela.paste(Image.fromarray(mini), (LADO, ALTO))
    dono = Image.new("L", (L, A), 0)  # no meio do mapa, só vale o que é de uma árvore de fora
    for _, x0, y0, nome, nova in plantas:
        im = arte[nome][0]
        tela.paste(im, (x0 + LADO, y0 + ALTO), im)
        dono.paste(255 if nova else 0, (x0 + LADO, y0 + ALTO), im.getchannel("A"))
    alfa = np.where(fora, 255, np.where(np.array(dono) > 127, 255, 0)).astype(np.uint8)
    # Escurece aos poucos para fora, para se ver onde o mapa acaba sem uma linha reta.
    cor = (np.array(tela.convert("RGB")) * (1 - 0.34 * np.minimum(1, longe / 120))[..., None]).astype(np.uint8)
    cor[alfa == 0] = cor[fora].mean(0)
    p = Image.fromarray(cor).quantize(95, dither=Image.Dither.NONE)
    idx = np.array(p)
    idx[alfa == 0] = 95
    q = Image.fromarray(idx, "P")
    q.putpalette((p.getpalette()[:95 * 3] + [0] * (95 * 3))[:95 * 3] + [0, 0, 0])
    q.save(PASTA / f"volta-{mapa}.png", optimize=True, transparency=95)
    print(mapa, L, A, len(plantas), "plantas", (PASTA / f"volta-{mapa}.png").stat().st_size // 1024, "KB")


if __name__ == "__main__":
    for nome in sys.argv[1:] or sorted(p.stem for p in PASTA.glob("*.tmj")):
        gerar(nome)
