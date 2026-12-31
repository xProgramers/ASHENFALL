"""Compõe, com a arte do próprio jogo, o fundo do título (fundo.png) e os retratos da lista de personagens (retratos.png).

Uso: python tools/ui/fundo.py   (precisa só de numpy e Pillow)
Um ponto da imagem é um ponto da arte, a mesma densidade das molduras. Sai igual a cada execução.
"""
import json
from pathlib import Path
import numpy as np
from PIL import Image

MUNDO = Path(__file__).parents[2] / 'public/assets/world'
GENTE = MUNDO.parent / 'characters'
SAIDA = MUNDO.parent / 'ui'
ESPELHO, NUMERO = 0x80000000, 0x1fffffff
FOGO = (872, 455)  # Scene.tsx solta as brasas daqui


def props(o): return {p['name']: p['value'] for p in o.get('properties', [])}


class Cena:
    """Um recorte do mapa, na ordem em que o jogo o desenha."""
    def __init__(self, mapa, x, y, w, h):
        self.x, self.y, self.w, self.h = x, y, w, h
        self.im = Image.new('RGBA', (w, h)); self.itens = []; self.luzes = []
        bioma = '' if mapa.startswith('greenfall') else '-pantano'
        self.folha = Image.open(MUNDO / f'props{bioma}.png').convert('RGBA')
        self.quadros = json.loads((MUNDO / f'props{bioma}.json').read_text())['frames']
        t = json.loads((MUNDO / f'{mapa}.tmj').read_text())
        cam = {c['name']: c for c in t['layers']}
        for f in MUNDO.glob(f'ground-{mapa}-*.png'):
            i, j = map(int, f.stem.split('-')[-2:])
            self.cola(Image.open(f).convert('RGBA'), i * 1024 - x, j * 1024 - y)
        det = Image.open(MUNDO / f'details{bioma}.png').convert('RGBA')
        for n, g in enumerate(cam['details']['data']):
            cx, cy = n % t['width'] * 32 - x, n // t['width'] * 32 - y
            if not g or not (-32 < cx < w and -32 < cy < h): continue
            k = (g & NUMERO) - 1; q = det.crop((k % 8 * 32, k // 8 * 32, k % 8 * 32 + 32, k // 8 * 32 + 32))
            self.cola(q.transpose(Image.FLIP_LEFT_RIGHT) if g & ESPELHO else q, cx, cy)
        tipos = {}
        for s in t['tilesets']:
            if s['name'] == 'props': tipos = {s['firstgid'] + q['id']: (q['type'], props(q)) for q in s['tiles']}
        for o in cam['effects']['objects']:
            if o['type'] == 'agua' and (MUNDO / f'agua-{mapa}.png').exists():
                a = json.loads((MUNDO / f'agua-{mapa}.json').read_text())['frames'].get(f"{o['name']}_0")
                if a:
                    r = a['frame']; folha = Image.open(MUNDO / f'agua-{mapa}.png').convert('RGBA')
                    self.cola(folha.crop((r['x'], r['y'], r['x'] + r['w'], r['y'] + r['h'])), round(o['x']) - x, round(o['y']) - y)
            if o['type'] == 'luz':
                p = props(o); self.luz(o['x'] - x, o['y'] - y, p.get('raio', 40), p.get('cor', '#ffffff'), p.get('forca', 0.3))
        for o in cam['props']['objects']:
            tipo, p = tipos[o['gid'] & NUMERO]
            self.poe(p['nome'], o['x'] + p['ancoraX'] * o['width'] - x, o['y'] - (1 - p['ancoraY']) * o['height'] - y, tipo, 0 if p.get('quadros') else None)

    def cola(self, im, x, y):
        x, y = round(x), round(y)
        if x < self.w and y < self.h and x + im.width > 0 and y + im.height > 0:
            self.im.alpha_composite(im.crop((max(0, -x), max(0, -y), im.width, im.height)), (max(0, x), max(0, y)))

    def luz(self, x, y, raio, cor, forca): self.luzes.append((x, y, raio, cor, forca))

    def poe(self, nome, x, y, tipo='', quadro=None):
        """Põe um objeto pelo pé, em pontos do recorte."""
        partes = [f'{nome}_tronco', f'{nome}_copa'] if tipo == 'arvore' else [nome if quadro is None else f'{nome}_{quadro}']
        self.itens.append((-1e9 if tipo == 'plano' else y, partes, x, y))

    def monta(self):
        for _, partes, x, y in sorted(self.itens, key=lambda i: i[0]):
            if isinstance(partes, Image.Image): self.cola(partes, x, y); continue
            for n in partes:
                q = self.quadros[n]; r, s, t, p = q['frame'], q['spriteSourceSize'], q['sourceSize'], q['pivot']
                self.cola(self.folha.crop((r['x'], r['y'], r['x'] + r['w'], r['y'] + r['h'])), x - p['x'] * t['w'] + s['x'], y - p['y'] * t['h'] + s['y'])
        return np.asarray(self.im.convert('RGB')).astype(np.float32) / 255

    def gente(self, nome, pose, x, y, arma):
        im, (ax, ay) = personagem(nome, pose, arma)
        self.itens.append((y, im, x - ax, y - ay))


def personagem(nome, pose, arma):
    """Um quadro montado das mesmas camadas do jogo, e o ponto onde ficam os pés."""
    m = json.loads((GENTE / f'{nome}.json').read_text()); lado = m['frameSize']; im = Image.new('RGBA', (lado, lado))
    for c in (m['legs'], m['body'], m['weapons'][arma]):
        q = json.loads((GENTE / c['atlas']).read_text())['frames'].get(pose)
        if not q: continue
        r, s = q['frame'], q['spriteSourceSize']; w, h = (r['h'], r['w']) if q['rotated'] else (r['w'], r['h'])
        p = Image.open(GENTE / c['image']).convert('RGBA').crop((r['x'], r['y'], r['x'] + w, r['y'] + h))
        im.alpha_composite(p.rotate(90, expand=True) if q['rotated'] else p, (s['x'], s['y']))
    return im, (m['anchor']['x'] * lado, m['anchor']['y'] * lado)


def anoitece(a, luzes, noite=(0.30, 0.31, 0.46), degraus=22):
    """Escurece o recorte e devolve a cor perto de cada luz, em degraus como no resto da arte."""
    h, w = a.shape[:2]; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    # Trama 4x4: desfaz a borda dura entre um degrau e outro.
    trama = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], np.float32)[np.ix_(np.arange(h) % 4, np.arange(w) % 4)] / 16
    fica = np.ones((h, w, 3), np.float32) * noite; brilho = np.zeros_like(a)
    for x, y, raio, cor, forca in luzes:
        d = np.hypot(xx - x, (yy - y) * 1.35) / raio   # o chão é visto de cima, inclinado
        k = np.clip(1 - d, 0, 1) ** 1.6
        k = np.floor(k * degraus + trama) / degraus * forca
        c = np.array([int(cor[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255
        fica += k[..., None] * c; brilho += k[..., None] * c * 0.05
    return np.clip(a * fica + brilho, 0, 1)


def grava(im, nome, cores=255, raras=None):
    """Paleta sem mistura de alfa: cada ponto é inteiro ou vazio. `raras`: pontos que ganham 16 cores só deles."""
    a = np.array(im.convert('RGBA')); vazio = a[..., 3] < 128; im = im.convert('RGB')
    def tons(q, n): return (q.quantize(n, dither=0).getpalette() + [0] * 768)[:n * 3]
    def casa(q, pal):
        base = Image.new('P', (1, 1)); base.putpalette((pal * (256 * 3 // len(pal) + 1))[:768])
        return np.array(q.quantize(palette=base, dither=0)) % (len(pal) // 3)
    pal = tons(im, cores - 16 if raras is not None else cores); i = casa(im, pal)
    if raras is not None: so = Image.fromarray(a[raras][None, :, :3]); pal += tons(so, 16); i[raras] = casa(so, pal)[0]
    i = i.astype(np.uint8); i[vazio] = cores
    f = Image.fromarray(i, 'P'); f.putpalette(pal + [0, 0, 0])
    f.save(SAIDA / nome, optimize=True, **({'transparency': cores} if vazio.any() else {}))
    print(nome, im.size, (SAIDA / nome).stat().st_size // 1024, 'KB')


def aceso(a, cena, nome, x, y):
    """A chama não recebe luz: volta à cor cheia por cima da noite."""
    q = cena.quadros[nome]; r, p = q['frame'], q['pivot']
    f = np.asarray(cena.folha.crop((r['x'], r['y'], r['x'] + r['w'], r['y'] + r['h']))).astype(np.float32) / 255
    x0, y0 = round(x - p['x'] * r['w']), round(y - p['y'] * r['h']); chama = (f[..., 3] > 0.5) & (f[..., 0] - f[..., 2] > 0.35)
    a[y0:y0 + r['h'], x0:x0 + r['w']][chama] = f[..., :3][chama]
    onde = np.zeros(a.shape[:2], bool); onde[y0:y0 + r['h'], x0:x0 + r['w']] = chama
    return a, onde


ARMAS = ['sword', 'dagger', 'hammer', 'spear', 'bow', 'crossbow', 'staff', 'book']


def retratos(w=40, h=34):
    """Da cabeça à cintura: homem em cima, mulher embaixo, uma coluna por arma."""
    im = Image.new('RGBA', (w * len(ARMAS), h * 2))
    for j, g in enumerate('mf'):
        for i, arma in enumerate(ARMAS):
            p, (ax, ay) = personagem(f'hero-{g}', 'idle/SE/00', arma)
            im.paste(p.crop((round(ax - w / 2), round(ay - 51), round(ax + w / 2), round(ay - 51 + h))), (i * w, j * h))
    return im


if __name__ == '__main__':
    # Roda dos Menires ao cair da noite. O círculo fica a 2/3 da largura: o nome do jogo ocupa a esquerda.
    c = Cena('greenfall-02', 1675, 958, 1280, 720)
    c.poe('fogueira', *FOGO, quadro=2)
    c.gente('hero-m', 'idle/NE/00', 822, 466, 'sword')
    c.luzes = [(872, 446, 340, '#ff8a34', 1.05), (872, 450, 150, '#ffc268', 0.45), (845, 300, 140, '#5fd8d0', 0.65)]
    a, chama = aceso(anoitece(c.monta(), c.luzes), c, 'fogueira_2', *FOGO)
    grava(Image.fromarray((a * 255).round().astype(np.uint8)), 'fundo.png', raras=chama)
    grava(retratos(), 'retratos.png', 120)
