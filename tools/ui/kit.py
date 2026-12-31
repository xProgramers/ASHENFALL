"""Gera o kit de interface em public/assets/ui: molduras de 9 fatias, botões, abas, papéis, pinos e ícones.

Uso: python tools/ui/kit.py   (precisa só de numpy e Pillow)
Tudo é desenhado aqui, sem imagens de fora, e sai igual a cada execução. Cada ponto vale `--px` na tela
(2 px em 1080p, 3 px em 1440p), a mesma densidade dos cenários e personagens.
"""
from pathlib import Path
import numpy as np
from PIL import Image
from icones import CONTORNO, R, cobertura, folha, hexa, luz

RAIZ = Path(__file__).parents[2]
SAIDA = RAIZ / 'public/assets/ui'
CARVALHO = [hexa(h) for h in ['#1f1519', '#33211f', '#4a3029', '#664434', '#835a40', '#a57750', '#c79a68']]
FERRO = [hexa(h) for h in ['#15151b', '#25272f', '#3a3e47', '#555b63', '#777e83', '#a0a6a3', '#d0d3c8']]
LATAO = [hexa(h) for h in ['#3a2015', '#6e431d', '#a56f2a', '#d79f45', '#f3cd79', '#fdf0b9']]
BRASA = [hexa(h) for h in ['#5a1f16', '#9c3c1a', '#d5691f', '#f2a13c', '#ffd07a', '#fff0c0']]
PAPEL = [hexa(h) for h in ['#4a3122', '#7d5a3c', '#b18f61', '#d3ba8b', '#e2d1a8', '#eaddb6']]
FUNDO = (24, 18, 21)      # recuo: atrás de textos e listas
PRETO = CONTORNO


class Tela:
    def __init__(self, w, h, cor=None):
        self.a = np.zeros((h, w, 4), np.uint8)
        if cor: self.ret(0, 0, w, h, cor)

    def ret(self, x, y, w, h, cor):
        if w > 0 and h > 0: self.a[max(0, y):y + h, max(0, x):x + w] = (*cor, 255)

    def aro(self, x, y, w, h, cima, baixo, e=1):
        """Contorno de um retângulo com luz vinda do alto, à esquerda."""
        self.ret(x, y, w, e, cima); self.ret(x, y, e, h, cima)
        self.ret(x, y + h - e, w, e, baixo); self.ret(x + w - e, y, e, h, baixo)

    def furo(self, *pontos):
        for x, y in pontos: self.a[y, x] = 0

    def cantos(self, n=1):
        h, w = self.a.shape[:2]
        for i in range(n):
            for j in range(n - i):
                self.furo((i, j), (w - 1 - i, j), (i, h - 1 - j), (w - 1 - i, h - 1 - j))

    def salva(self, nome, cores=48):
        grava(Image.fromarray(self.a), nome, cores)


def grava(im, nome, cores=200):
    """Paleta sem mistura de alfa: cada ponto é inteiro ou vazio, então não sobra franja."""
    a = np.array(im); vazio = a[..., 3] < 128
    p = Image.fromarray(a[..., :3]).quantize(min(cores, 255), dither=0)
    i = np.array(p); n = int(i.max()) + 1; i[vazio] = n
    f = Image.fromarray(i.astype(np.uint8), 'P'); f.putpalette(p.getpalette()[:n * 3] + [0, 0, 0])
    f.save(SAIDA / f'{nome}.png', transparency=n, optimize=True)


def tabua(w, h, tons, semente, veio='h'):
    """Madeira: riscos compridos no sentido do veio; repete sem emenda."""
    if veio == 'v': return tabua(h, w, tons, semente).transpose(1, 0, 2)
    r = np.random.default_rng(semente); t = np.ones((h, w), int)
    for y in range(h):
        for _ in range(max(1, w // 26)):
            x, n = int(r.integers(w)), int(r.integers(w // 6, w // 2))
            t[y, np.arange(x, x + n) % w] = int(r.choice([0, 0, 2, 1]))
    return np.array(tons, np.uint8)[t]


def cravo(t, x, y, tons=FERRO):
    """Cabeça de cravo de 4 pontos."""
    t.ret(x, y, 4, 4, tons[1]); t.ret(x, y, 3, 3, tons[4]); t.ret(x, y, 2, 2, tons[-1]); t.ret(x + 2, y + 2, 1, 1, tons[3])
    t.ret(x + 3, y, 1, 1, PRETO); t.ret(x, y + 3, 1, 1, PRETO)


def moldura(nome, lado, e, ferro, semente, latao=False):
    """Quatro vigas de carvalho com cantoneiras de ferro. `e` é a grossura da viga; `ferro`, o braço da cantoneira."""
    t = Tela(lado, lado); L = lado
    h = tabua(L, e, CARVALHO[2:5], semente); v = tabua(e, L, CARVALHO[2:5], semente + 1, 'v')
    t.a[:e, :, :3] = h; t.a[L - e:, :, :3] = h[::-1]; t.a[:, :e, :3] = v; t.a[:, L - e:, :3] = v[:, ::-1]
    t.a[:e][..., 3] = t.a[L - e:][..., 3] = 255; t.a[:, :e, 3] = t.a[:, L - e:, 3] = 255
    t.aro(1, 1, L - 2, L - 2, CARVALHO[5], CARVALHO[1])
    t.aro(e - 2, e - 2, L - 2 * e + 4, L - 2 * e + 4, CARVALHO[1], CARVALHO[5])
    t.aro(e - 1, e - 1, L - 2 * e + 2, L - 2 * e + 2, PRETO, PRETO)
    t.aro(0, 0, L, L, PRETO, PRETO)
    tons = LATAO if latao else FERRO
    f = Tela(ferro + 1, ferro + 1); n = ferro + 1
    for x, y, w, hh in ((0, 0, n, e + 1), (0, 0, e + 1, n)):
        f.ret(x, y, w, hh, PRETO)
    for x, y, w, hh in ((1, 1, n - 2, e - 1), (1, 1, e - 1, n - 2)):
        f.ret(x, y, w, hh, FERRO[3])
    f.ret(1, 1, n - 2, 1, FERRO[5]); f.ret(1, 1, 1, n - 2, FERRO[5])
    f.ret(e, e - 1, n - e - 1, 1, FERRO[2]); f.ret(e - 1, e, 1, n - e - 1, FERRO[2])
    f.ret(n - 2, 1, 1, e - 1, FERRO[2]); f.ret(1, n - 2, e - 1, 1, FERRO[2])
    r = np.random.default_rng(semente + 9)
    for _ in range(ferro):                       # marcas de martelo
        x, y = int(r.integers(2, n - 2)), int(r.integers(2, e - 1))
        c = FERRO[2] if r.random() < .6 else FERRO[4]
        f.ret(x, y, 1, 1, c); f.ret(y, x, 1, 1, c)
    if e >= 7:
        m = (e - 4) // 2 + 1
        cravo(f, m, m, tons); cravo(f, n - 6, m, tons); cravo(f, m, n - 6, tons)
    a = f.a; b = a[..., 3] > 0
    for sy, sx in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        alvo = t.a[:n, :] if sy > 0 else t.a[L - n:, :]
        alvo = alvo[:, :n] if sx > 0 else alvo[:, L - n:]
        # A forma é espelhada, mas a luz continua vindo do alto, à esquerda.
        alvo[b[::sy, ::sx]] = a[::sy, ::sx][b[::sy, ::sx]]
        if sy < 0: t.ret(1 if sx > 0 else L - n + 1, L - 2, n - 2, 1, FERRO[2])
        if sx < 0: t.ret(L - 2, 1 if sy > 0 else L - n + 1, 1, n - 2, FERRO[2])
    t.cantos(2 if e > 5 else 1)
    t.salva(nome)


def casa(nome, aro, fundo, dentro=None):
    """Casa de item ou habilidade: buraco quadrado com beira de ferro. Fatia 6."""
    t = Tela(24, 24, PRETO)
    t.aro(1, 1, 22, 22, aro[2], aro[0]); t.aro(2, 2, 20, 20, aro[1], aro[1]); t.aro(3, 3, 18, 18, PRETO, aro[2])
    t.ret(4, 4, 16, 16, fundo)
    sombra = tuple(int(c * .62) for c in fundo); t.ret(4, 4, 16, 2, sombra); t.ret(4, 4, 2, 16, sombra)
    if dentro: t.aro(4, 4, 16, 16, dentro, dentro)
    for x, y in ((1, 1), (22, 1), (1, 22), (22, 22)): t.ret(x, y, 1, 1, aro[2])
    t.cantos(1); t.salva(nome)


def botao(nome, tons, luz_, fundo_, semente, baixo=False):
    """Placa de madeira ou metal com dois pontos de grossura embaixo; apertada, desce. Fatia 6."""
    t = Tela(36, 24); d = 2 if baixo else 0
    t.ret(0, d, 36, 24 - d, PRETO)
    m = np.tile(tabua(24, 20, tons, semente), (1, 3, 1))[:, 19:53]   # a fatia do meio (24 pontos) repete sem emenda
    t.a[1 + d:21 + d, 1:35, :3] = m
    if not baixo: t.ret(1, 21, 34, 2, fundo_)
    t.aro(1, 1 + d, 34, 20, luz_, fundo_)
    for x in (0, 35):
        for y in (d, 23): t.a[y, x] = 0
    t.salva(nome)


def aba(nome, ativa):
    t = Tela(36, 26); y0 = 0 if ativa else 3
    t.ret(0, y0, 36, 26 - y0, PRETO)
    m = tabua(34, 26, CARVALHO[2:5] if ativa else CARVALHO[1:4], 41)
    t.a[y0 + 1:, 1:35, :3] = m[:25 - y0]
    t.ret(1, y0 + 1, 34, 1, CARVALHO[6 if ativa else 4]); t.ret(1, y0 + 1, 1, 26, CARVALHO[5 if ativa else 3]); t.ret(34, y0 + 1, 1, 26, CARVALHO[1])
    if ativa: t.ret(1, 1, 34, 1, BRASA[4]); t.ret(1, 2, 34, 1, BRASA[2]); t.ret(1, 3, 34, 1, CARVALHO[1])
    else: t.ret(1, 23, 34, 1, CARVALHO[1]); t.ret(1, 24, 34, 2, PRETO)
    for x in (0, 35): t.a[y0, x] = 0
    t.salva(nome)


def papel():
    """Pergaminho de beira roída; por dentro, manchas que repetem sem emenda."""
    L = 128; r = np.random.default_rng(5)
    def ruido(n, passo):
        g = r.random((n // passo, n // passo)); g = np.kron(g, np.ones((passo, passo)))
        for _ in range(2): g = sum(np.roll(g, k, a) for k in range(-passo // 2, passo // 2 + 1) for a in (0, 1)) / (2 * (passo // 2 * 2 + 1))
        return (g - g.min()) / (g.max() - g.min())
    f = ruido(96, 12) * .7 + ruido(96, 4) * .3
    tons = np.array([(219, 201, 158), (225, 208, 167), (230, 215, 176), (234, 220, 184)], np.uint8)
    grava(Image.fromarray(np.dstack([tons[np.clip((f * 4).astype(int), 0, 3)], np.full((96, 96), 255, np.uint8)])), 'papel-fundo', 8)
    beira = np.zeros((4, L), int)
    for k in range(4):
        v = 2
        for x in range(L):
            if r.random() < .34: v = int(np.clip(v + r.choice([-1, 1]), 0, 4))
            beira[k, x] = v
        beira[k, 109:113] = beira[k, 16]         # a fatia do meio (16 a 111) emenda com ela mesma
    y, x = np.mgrid[0:L, 0:L]
    d = np.minimum.reduce([y - beira[0][x], L - 1 - y - beira[1][x], x - beira[2][y], L - 1 - x - beira[3][y]])
    canto = np.minimum.reduce([np.hypot(x - cx, y - cy) for cx in (0, L) for cy in (0, L)]); d = np.minimum(d, (canto - 5).astype(int))
    a = np.zeros((L, L, 4), np.uint8)
    cor = np.select([d == 0, d == 1, d <= 3, d <= 6], [0, 1, 2, 3], 4)
    pal = np.array(PAPEL, np.uint8)
    sal = r.random((L, L)); cor = np.where((d > 3) & (d <= 9) & (sal < .22), np.maximum(cor - 1, 2), cor)
    a[..., :3] = pal[cor]; a[..., 3] = np.where(d >= 0, 255, 0)
    a[16:-16, 16:-16] = 0
    grava(Image.fromarray(a), 'papel', 12)


def medalhao():
    """Aro do nível, 48 pontos: ferro batido com cinco engastes, um por Santuário."""
    n = 48; y, x = np.mgrid[0:n, 0:n] - (n - 1) / 2; d = np.hypot(x, y); lum = -(x + y) / (d + .1)
    a = np.zeros((n, n, 4), np.uint8); f = np.array(FERRO, np.uint8); c = np.array(CARVALHO, np.uint8)
    t = np.clip(np.round(3.2 + lum * 1.3), 1, 5).astype(int)
    a[d < 23.6] = (*PRETO, 255); m = d < 22.6; a[m, :3] = f[t][m]
    m = d < 18.4; a[m, :3] = PRETO
    m = (d < 17.4); a[m, :3] = f[np.clip(np.round(2 - lum), 1, 3).astype(int)][m]
    m = d < 16.2; a[m, :3] = FUNDO
    T = Tela(n, n); T.a = a
    T.salva('medalhao')


def tira(nome, desenhos, lado, cores=60):
    im = np.zeros((lado, lado * len(desenhos), 4), np.uint8)
    for i, d in enumerate(desenhos): im[:, i * lado:(i + 1) * lado] = d
    grava(Image.fromarray(im), nome, cores)


CORES = {'k': PRETO, 'w': hexa('#f6efd8'), 'y': hexa('#f3cd79'), 'o': hexa('#d5862f'), 'g': hexa('#a9d86a'), 'G': hexa('#5f8f36'), 'r': hexa('#ff9f85'), 'R': hexa('#bf3f31'),
         's': hexa('#b7bdb8'), 'm': hexa('#6f767d'), 'b': hexa('#7fd0ff'), 'B': hexa('#2f7fb8'), 't': hexa('#8a5b3b'), 'l': hexa('#dfb57c'), 'v': hexa('#d9a7ff'), 'V': hexa('#8450b5'), 'c': hexa('#8ff0d8'), 'C': hexa('#2f8f86')}


def pontos(linhas, lado):
    a = np.zeros((lado, lado, 4), np.uint8); h, w = len(linhas), max(map(len, linhas)); y0, x0 = (lado - h) // 2, (lado - w) // 2
    for y, l in enumerate(linhas):
        for x, ch in enumerate(l):
            if ch in CORES: a[y0 + y, x0 + x] = (*CORES[ch], 255)
    return a


MIUDOS = {
    'sobe': ['.....k.....', '....kgk....', '...kgggk...', '..kgggggk..', '.kgggggggk.', '.kkkgggkkk.', '...kgggk...', '...kGGGk...', '...kkkkk...'],
    'desce': ['...kkkkk...', '...krrrk...', '...krrrk...', '.kkkrrrkkk.', '.krrrrrrrk.', '..krrrrrk..', '...krrrk...', '....kRk....', '.....k.....'],
    'igual': ['.kkkkkkkkk.', '.kssssssmk.', '.kkkkkkkkk.', '...........', '.kkkkkkkkk.', '.kssssssmk.', '.kkkkkkkkk.'],
    'moeda': ['...kkkkk...', '..kyyyyyk..', '.kywyyyyok.', '.kyyokyyok.', '.kyyokyyok.', '.kyyokyyok.', '.kyyyyyook.', '..koooook..', '...kkkkk...'],
    'fechar': ['.kk.....kk.', 'kwwk...kwwk', 'kwwwk.kwwwk', '.kwwwkwwwk.', '..kwwwwwk..', '...kwwwk...', '..kwwwwwk..', '.kwwwkwwwk.', 'kwwwk.kwwwk', 'kwwk...kwwk', '.kk.....kk.'],
    'mais': ['...kkkkk...', '...kwwwk...', '...kwwwk...', 'kkkkwwwkkkk', 'kwwwwwwwwwk', 'kwwwwwwwwwk', 'kwwwwwwwwwk', 'kkkkwwwkkkk', '...kwwwk...', '...kwwwk...', '...kkkkk...'],
    'menos': ['kkkkkkkkkkk', 'kwwwwwwwwwk', 'kwwwwwwwwwk', 'kwwwwwwwwwk', 'kkkkkkkkkkk'],
    'centro': ['....kkk....', '....kwk....', '..kkkwkkk..', '.kkwwwwwkk.', 'kkkwkkkwkkk', 'kwwwkykwwwk', 'kkkwkkkwkkk', '.kkwwwwwkk.', '..kkkwkkk..', '....kwk....', '....kkk....'],
    'seguir': ['.kk........', '.kykk......', '..kyykk....', '..kyyyykk..', '...kyyyyykk', '...kooooook', '...kooookk.', '..koookk...', '..kokk.....', '.kkk.......'],
    'tirar': ['...kkkkk...', '.kkksssKkk.', 'ksssssssssk', '.kkkkkkkkk.', '.kmsmsmsmk.', '.kmsmsmsmk.', '.kmsmsmsmk.', '.kmsmsmsmk.', '.kmmmmmmmk.', '..kkkkkkk..'],
    'certo': ['.........kk', '........kwk', '.......kwwk', '.kk...kwwk.', 'kwwk.kwwk..', 'kwwwkwwk...', '.kwwwwk....', '..kwwk.....', '...kk......'],
    'missao': ['...kkkk...', '..kyyyok..', '..kyyyok..', '..kyyyok..', '...kyok...', '...kyok...', '...kkkk...', '...kyok...', '...kyok...', '...kkkk...'],
    'cadeado': ['...kkkkk...', '..ksssssk..', '..kskkksk..', '.kkskkkskk.', '.kssssssmk.', '.kssskssmk.', '.kssskssmk.', '.kmmmmmmmk.', '.kkkkkkkkk.'],
}
# Um desenho por raridade, para não depender da cor: ponto, losango vazado, losango cheio, estrela, coroa.
RARIDADES = [['www', 'www', 'www'], ['...w...', '..www..', '.ww.ww.', 'ww...ww', '.ww.ww.', '..www..', '...w...'], ['...w...', '..www..', '.wwwww.', 'wwwwwww', '.wwwww.', '..www..', '...w...'],
             ['....w....', '....w....', '...www...', '..wwwww..', 'wwwwwwwww', '..wwwww..', '...www...', '....w....', '....w....'], ['w...w...w', 'ww.www.ww', 'wwwwwwwww', 'wwwwwwwww', '.wwwwwww.', '.........', '.wwwwwww.']]
SINAIS = {
    'flag': ['.t.......', '.tRRR....', '.tRRRRRR.', '.tRRRRRRR', '.tRRRRRR.', '.tRRR....', '.t.......', '.t.......', '.t.......'],
    'treasure': ['.........', '.ttttttt.', 'tllllllkt', 'ttttttttt', 'tooyyyoot', 'tllyoyllt', 'tllllllkt', 'ttttttttt', '.........'],
    'danger': ['.kkkkkkk.', 'kkkkkkkkk', 'k..kkk..k', 'k..kkk..k', 'kkkk.kkkk', '.kkkkkkk.', '.k.k.k.k.', '.kkkkkkk.', '..k.k.k..'],
    'herb': ['......GG.', '....GGGG.', '..GGGGgG.', '.GGGGgGG.', '.GGGgGGG.', '.GGgGGG..', '..gGG....', '.g.......', 'g........'],
    'camp': ['....t....', '....t....', '...ttt...', '...tlt...', '..ttltt..', '..tlkltt.', '.ttlkltt.', '.tlkkklt.', 'ttlkkkltt'],
    'star': ['....o....', '....o....', '...oyo...', 'oooyyyooo', '.oyyyyyo.', '..oyyyo..', '..oyyyo..', '.oyo.oyo.', '.oo...oo.'],
}


def pinos():
    """Sinais do mapa, 19 pontos. Os do mundo são formas soltas; os do jogador ficam numa plaquinha de osso com ponta."""
    lado = 19
    def solto(camadas):
        a = np.zeros((lado, lado, 4), np.uint8); tudo = np.zeros((17, 17), bool); cor = np.zeros((17, 17, 3))
        for tons, d in camadas:
            c = cobertura(d, True, 17) > .5; tudo |= c; cor[c] = np.array(tons)[luz(c, False)][c]
        m = np.pad(tudo, 1); b = m.copy()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)): b |= np.roll(m, (dy, dx), (0, 1))
        a[b] = (*PRETO, 255); a[1:-1, 1:-1][tudo] = np.dstack([cor, np.full((17, 17), 255)])[tudo]
        return a
    def tons(*h): return [hexa(x) for x in h]
    azul, lilas, brasa, agua, osso = tons('#2f7fb8', '#4fa9de', '#7fd0ff', '#c4ebff', '#ffffff'), tons('#6a3a99', '#a06fd0', '#cf9bf6', '#ecd2ff', '#ffffff'), tons('#a34b17', '#d5792a', '#f2ab4e', '#ffd58a', '#fff6d8'), tons('#1f6f6a', '#3fae9f', '#7fe3cd', '#c9fbee', '#ffffff'), tons('#5d6b4d', '#94a878', '#cfe6c4', '#eef8e4', '#ffffff')
    frio = tons('#3f4a50', '#6b797b', '#98a7a3', '#c0cbc2', '#e2e8dc')
    arco = 'M3 23V11C3 5 7 1 12 1S21 5 21 11V23H15.500V11.500C15.500 9 14 7.500 12 7.500S8.500 9 8.500 11.500V23z'
    disco = 'M12 4a8 8 0 1 1 0 16 8 8 0 0 1 0-16z'
    d = [solto([(azul, 'M12 0 21.500 23 12 18 2.500 23z')]), solto([(osso, 'M12 7a5.500 5.500 0 1 1 0 11 5.500 5.500 0 0 1 0-11z')]),
         solto([(lilas, 'M12 1 23 12 12 23 1 12z')]), solto([(brasa, 'M9 0H15.500V14H9zM9 17H15.500V23.500H9z')]),
         solto([(frio, arco)]), solto([(agua, arco), (tons(*['#eafff8'] * 5), 'M9.500 12H14.500V22H9.500z')]), solto([(brasa, 'M12 0a12 12 0 1 1 0 24 12 12 0 0 1 0-24zM12 5a7 7 0 1 0 0 14 7 7 0 0 0 0-14z')])]
    for s in SINAIS.values():
        a = np.zeros((lado, lado, 4), np.uint8)
        for y in range(lado):
            m = 7 if 1 <= y <= 11 else 6 if y in (0, 12) else {13: 5, 14: 4, 15: 3, 16: 2, 17: 1, 18: 0}[y]
            a[y, 9 - m:10 + m] = (*PRETO, 255)
            if 0 < y < 18 and m > 1: a[y, 10 - m:9 + m] = (*(PAPEL[5] if y < 12 else PAPEL[3]), 255)
        for y, l in enumerate(s):
            for x, ch in enumerate(l):
                if ch in CORES: a[2 + y, 5 + x] = (*CORES[ch], 255)
        d.append(a)
    tira('pinos', d, lado)


def main():
    SAIDA.mkdir(parents=True, exist_ok=True)
    moldura('painel', 96, 10, 22, 11)            # telas inteiras; fatia 23
    moldura('quadro', 64, 7, 13, 23)             # barra de baixo, minimapa, avisos; fatia 14
    # Fundo das telas: tábuas largas e escuras. Contraste baixo de propósito: há texto em cima.
    t = Tela(128, 96)
    for i in range(3):
        t.a[i * 32:i * 32 + 32, :, :3] = tabua(128, 32, [(41, 29, 28), (44, 31, 30), (47, 34, 32)], 60 + i); t.ret(0, i * 32, 128, 1, (31, 22, 23)); t.ret(0, i * 32 + 1, 128, 1, (52, 38, 35))
    t.a[..., 3] = 255; t.salva('tabuas', 8)
    # Recuo: rebaixo na madeira onde ficam listas e textos. Fatia 4.
    t = Tela(16, 16, FUNDO); t.aro(0, 0, 16, 16, (15, 10, 13), (66, 47, 42)); t.aro(1, 1, 14, 14, (18, 13, 16), FUNDO); t.salva('recuo', 8)
    # Dica: chapa fina de ferro. Fatia 5.
    t = Tela(20, 20, PRETO); t.aro(1, 1, 18, 18, FERRO[5], FERRO[2]); t.aro(2, 2, 16, 16, FERRO[3], FERRO[3]); t.aro(3, 3, 14, 14, PRETO, PRETO); t.ret(4, 4, 12, 12, (27, 21, 24)); t.cantos(1); t.salva('dica', 8)
    casa('casa', (FERRO[2], FERRO[3], FERRO[5]), (33, 26, 29))
    casa('casa-foco', (FERRO[4], FERRO[5], FERRO[6]), (55, 42, 41))
    casa('casa-brasa', (BRASA[1], BRASA[3], BRASA[4]), (66, 41, 31), BRASA[1])
    casa('casa-apagada', (CARVALHO[1], CARVALHO[2], CARVALHO[3]), (27, 20, 23))
    botao('botao', CARVALHO[2:5], CARVALHO[5], CARVALHO[1], 31); botao('botao-foco', CARVALHO[3:6], CARVALHO[6], CARVALHO[2], 31); botao('botao-baixo', CARVALHO[1:4], CARVALHO[2], CARVALHO[1], 31, True)
    botao('botao-apagado', [hexa('#33231f'), hexa('#382622'), hexa('#3d2a25')], hexa('#4b352e'), CARVALHO[0], 31)
    ouro = [hexa('#dc9438'), hexa('#e39c3e'), hexa('#eaa747')]; vivo = [hexa('#f0b050'), hexa('#f6ba5c'), hexa('#fbc76c')]
    botao('botao-brasa', ouro, BRASA[4], BRASA[1], 32); botao('botao-brasa-foco', vivo, BRASA[5], BRASA[2], 32); botao('botao-brasa-baixo', ouro, BRASA[2], BRASA[1], 32, True)
    aba('aba', False); aba('aba-ativa', True)
    t = Tela(16, 12, PRETO); t.aro(1, 1, 14, 10, FERRO[5], FERRO[2]); t.aro(2, 2, 12, 8, PRETO, PRETO); t.ret(3, 3, 10, 6, (20, 14, 17)); t.cantos(1); t.salva('barra', 8)
    # Barra do chefe: ponteiras de ferro. Fatia 5 em cima e embaixo, 18 nos lados.
    t = Tela(64, 18)
    t.ret(14, 2, 36, 14, PRETO); t.ret(14, 3, 36, 12, FERRO[3]); t.ret(14, 3, 36, 1, FERRO[5]); t.ret(14, 14, 36, 1, FERRO[1]); t.ret(16, 4, 32, 10, PRETO); t.ret(17, 5, 30, 8, (20, 14, 17))
    for x in range(17):
        m = min(8, 1 + x // 2) if x < 14 else 8; c = FERRO[4] if x % 5 else FERRO[2]
        for lado in (0, 1):
            X = x if lado == 0 else 63 - x
            t.ret(X, 9 - m, 1, 2 * m, PRETO)
            if m > 1: t.ret(X, 10 - m, 1, 2 * m - 2, c); t.ret(X, 10 - m, 1, 1, FERRO[6]); t.ret(X, 7 + m, 1, 1, FERRO[2])
    cravo(t, 10, 7, LATAO); cravo(t, 50, 7, LATAO); t.salva('chefe', 16)
    t = Tela(12, 13, PRETO); t.ret(1, 1, 10, 8, hexa('#e6dcc0')); t.ret(1, 1, 10, 1, hexa('#fbf5e0')); t.ret(1, 9, 10, 3, hexa('#a08c69')); t.cantos(1); t.salva('tecla', 8)
    medalhao(); papel(); pinos()
    # Engaste apagado e aceso.
    a = pontos(['.kkkkk.', 'kmmmmmk', 'kmkkkmk', 'kmkkkmk', 'kmkkkmk', 'kmmmmmk', '.kkkkk.'], 7); b = pontos(['.kkkkk.', 'kooyook', 'koywyok', 'kywwwyk', 'koywyok', 'kooyook', '.kkkkk.'], 7)
    tira('engaste', [a, b], 7)
    # Corrente da placa de pausa, repete na vertical.
    t = Tela(6, 12)
    for y, l in enumerate(['.kkkk.', 'kssmmk', 'ks..mk', 'ks..mk', 'ks..mk', 'kssmmk', '.kkkk.', '..sk..', '..sk..', '..sk..', '..sk..', '..sk..']):
        for x, ch in enumerate(l):
            if ch in CORES: t.a[y, x] = (*CORES[ch], 255)
    t.salva('corrente', 8)
    tira('miudos', [pontos(l, 11) for l in MIUDOS.values()], 11); tira('raridades', [pontos(l, 9) for l in RARIDADES], 9, 4)
    ids, grande = folha(24); _, pequeno = folha(16); grava(grande, 'icones', 200); grava(pequeno, 'icones-16', 200)
    linhas = ['/* Gerado por tools/ui/kit.py. Não editar. Posição de cada desenho nas tiras de public/assets/ui. */']
    linhas += [f'.ico[data-ico="{k}"] {{ --c: {i % 12}; --l: {i // 12}; }}' for i, k in enumerate(ids)]
    linhas += [f'.miudo.{k} {{ --c: {i}; }}' for i, k in enumerate(MIUDOS)]
    linhas += [f'.pino.{k} {{ --c: {i}; }}' for i, k in enumerate(['jogador', 'morador', 'passagem', 'missao', 'marco', 'marco-aceso', 'destino', *SINAIS])]
    linhas += [f'.joia.{k} {{ --c: {i}; }}' for i, k in enumerate(['common', 'uncommon', 'rare', 'epic', 'legendary'])]
    (RAIZ / 'src/ui/theme-icones.css').write_text('\n'.join(linhas) + '\n')
    print(sum(f.stat().st_size for f in SAIDA.glob('*.png')), 'bytes em', len(list(SAIDA.glob('*.png'))), 'imagens;', len(ids), 'ícones')


if __name__ == '__main__':
    main()
