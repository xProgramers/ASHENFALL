"""Transforma os glifos vetoriais (glifos.json, grade de 24) em ícones de pixel art com luz e contorno."""
import json, math, re
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

AQUI = Path(__file__).parent
CONTORNO = (28, 19, 24)
# Rampas de cinco tons, do escuro ao claro, na paleta do cenário.
R = {
    'aco': ['#39404b', '#5d6875', '#8b98a3', '#b9c4c6', '#eef2e6'],
    'ferro': ['#2c2f38', '#474c57', '#69707a', '#8f9799', '#c0c6bd'],
    'madeira': ['#43292a', '#6a4435', '#936242', '#b98755', '#dcb27a'],
    'couro': ['#3f2723', '#653d2d', '#8f5b39', '#b57f4d', '#dcae76'],
    'ouro': ['#5d3518', '#96601f', '#cf9634', '#eec462', '#fdedb0'],
    'fogo': ['#7a241b', '#b8421f', '#e4722a', '#f7ab42', '#ffe794'],
    'gelo': ['#22508a', '#3a80b8', '#69b3da', '#a6ddee', '#eefcfb'],
    'raio': ['#5b4a1c', '#a8862a', '#e3c743', '#f8ea80', '#fffbd6'],
    'vento': ['#2c5e57', '#4b8c7d', '#7dbca3', '#b3dfc2', '#edfae4'],
    'arcano': ['#3c2f75', '#6048ab', '#8f75d8', '#bda6f1', '#ece0ff'],
    'sombra': ['#332a45', '#51456a', '#776791', '#a393b7', '#d6c9dd'],
    'sangue': ['#5a1826', '#8d2830', '#c4443d', '#e67861', '#fdc4a4'],
    'veneno': ['#2f4a1f', '#507a2a', '#7ead3b', '#b2d464', '#e8f5ab'],
    'osso': ['#5b4a3d', '#8c7759', '#bfa97f', '#e2d3a8', '#fbf5da'],
    'agua': ['#1f4a57', '#2e7180', '#4b9fa6', '#86cbc4', '#d8f3e2'],
}
MATERIAL = {
    'madeira': 'trap net grasp',
    'couro': 'leather',
    'ferro': 'lock shield smash slam breaker ironSpin colossus mountain quake turret caltrops',
    'fogo': 'bolt fireArrow flames meteor bomb charge',
    'gelo': 'iceLance nova frostArrow',
    'raio': 'chain storm stun roar flurry',
    'vento': 'gale leap falcon vault slide dance whirl',
    'arcano': 'blink barrier missiles orb vortex timeSeal forbidden eclipse',
    'sombra': 'shadowStep smoke ambush shadows curse devour',
    'sangue': 'rend throat drain rupture execution frenzy cross bandit-seal',
    'veneno': 'poison goblin-ear slime-gel toad-gland witch-herb',
    'agua': 'mourning-tear drowned-coin',
    'ouro': 'coin dragon phalanx counter',
    'osso': 'boar-tusk old-bone spider-silk scroll',
}
MATERIAL = {i: m for m, ids in MATERIAL.items() for i in ids.split()}
# Armas, armaduras e poções: peças de materiais diferentes, uma sobre a outra.
COMPOSTOS = {
    'sword': [('aco', 'M22 2 21.5 6.5 11 17 7 13 17.5 2.5z'), ('ouro', 'M5 11 7 9.5 14.5 17 13 19z'), ('couro', 'M7 14.5 9.5 17 5 21.5 2.5 19z'), ('ouro', 'M1.5 19.5 4.5 22.5 2 23 1 22z')],
    'dagger': [('aco', 'M21.5 2 22 5 11.5 15.5 8.5 12.5 18.5 2.5z'), ('ouro', 'M6.5 12 8 10.5 13.5 16 12 17.5z'), ('couro', 'M7.5 14 10 16.5 5 21.5 2.5 19z'),
               ('aco', 'M2.5 2 2 5 12.5 15.5 15.5 12.5 5.5 2.5z'), ('ouro', 'M17.5 12 16 10.5 10.5 16 12 17.5z'), ('couro', 'M16.5 14 14 16.5 19 21.5 21.5 19z')],
    'hammer': [('madeira', 'M1.5 20 4 22.5 16 10.5 13.5 8z'), ('ferro', 'M7.5 6.5 13 1 23 11 17.5 16.5z'), ('ouro', 'M11.5 2.5 13 1 23 11 21.5 12.5z')],
    'spear': [('madeira', 'M1.5 20.5 3.5 22.5 17 9 15 7z'), ('aco', 'M12.5 6 22.5 1.5 18 11.5 15.5 8.5z'), ('sangue', 'M11.5 8.5 15.5 12.5 13.5 14.5 9.5 10.5z')],
    'bow': [('osso', 'M7 3H8.4V21H7z'), ('madeira', 'M8.5 0.5C21 5 21 19 8.5 23.5L6.5 20.5C15.5 16.5 15.5 7.5 6.5 3.5z'), ('madeira', 'M1 11.2H18V13H1z'), ('aco', 'M17 8.5 23.5 12 17 15.5z'), ('sangue', 'M.5 9 4.5 11V13L.5 15z')],
    'crossbow': [('madeira', 'M10 4H14V20L13 23H11L10 20z'), ('ferro', 'M1 12C3 5 8 3 12 3S21 5 23 12L20 12.5C18.5 8 15 6.5 12 6.5S5.5 8 4 12.5z'), ('osso', 'M3 10.5 12 13 21 10.5V12.5L12 15 3 12.5z'), ('aco', 'M12 0 14.5 4 13 5V13H11V5L9.5 4z')],
    'staff': [('madeira', 'M2 20.5 4 22.5 16 10.5 14 8.5z'), ('ouro', 'M12.5 10.5 10 7 12 2.5 17 1 21.5 2.5 23 7 21.5 12 17 14 13.5 11.5 18.5 10 19 6 16 5 14 7 15 9z'), ('gelo', 'M17 4.5 20 7 17 10.5 14 7.5z')],
    'book': [('osso', 'M5 17H20V22H5z'), ('arcano', 'M3 2H20V18H6L5 21 6 22H4L3 20z'), ('sombra', 'M3 2H6.5V18L4 20 3 19z'), ('ouro', 'M13 5 17 10 13 15 9 10z'), ('arcano', 'M13 8 14.5 10 13 12 11.5 10z')],
    'helmet': [('ferro', 'M12 2C18.5 2 21 6 21 12V20L15 22.5V15H9V22.5L3 20V12C3 6 5.5 2 12 2z'), ('fundo', 'M6 11H18V14.5H15V17H9V14.5H6z'), ('ferro', 'M10.5 9H13.5V17L12 18 10.5 17z'), ('ouro', 'M10.5 1H13.5V9.5H10.5z')],
    'chest': [('ferro', 'M7.5 2 10 4.5H14L16.5 2 22.5 5 21 11.5 18 11V22H6V11L3 11.5 1.5 5z'), ('aco', 'M8 7 12 5.5 16 7V12.5L12 15 8 12.5z'), ('couro', 'M6 16.5H18V19.5H6z'), ('ouro', 'M10.5 15.5H13.5V20H10.5z')],
    'gloves': [('couro', 'M7 16V12L2.5 9.5 3.5 7 7 8.5V3H9.5V8H10V1.5H12.5V8H13V2.5H15.5V8.5H16V5H18.5V12.5L17 16z'), ('ferro', 'M5 15H18.5L20 22H4z'), ('ouro', 'M5 17.5H19V19H5z')],
    'pants': [('couro', 'M5 2H19L21 22H14L12 11 10 22H3z'), ('sombra', 'M5 2H19L19.5 5.5H4.5z'), ('ouro', 'M10.5 2H13.5V6H10.5z'), ('ferro', 'M4.5 12H10V17.5H4z'), ('ferro', 'M14 12H19.5L20 17.5H14z')],
    'boots': [('couro', 'M6 2H14V13L20 16C21.5 17 22 18.5 22 20H5V13z'), ('sombra', 'M5 19.5H22V22.5H5z'), ('ferro', 'M15.5 14 20 16C21.5 17 22 18.5 22 20H16.5z'), ('ouro', 'M5.5 8H14V10H5.5z')],
    'ring': [('ouro', 'M12 7.5a7.5 7.5 0 1 1 0 15 7.5 7.5 0 0 1 0-15zM12 10.5a4.5 4.5 0 1 0 0 9 4.5 4.5 0 0 0 0-9z'), ('sangue', 'M8 4 10 1H14L16 4 12 9.5z')],
    'amulet': [('ouro', 'M2.5 2H5C5.5 7 8 10 12 10S18.5 7 19 2H21.5C21 8 18 12 14 13H10C6 12 3 8 2.5 2z'), ('ouro', 'M12 10 17 16 12 23 7 16z'), ('gelo', 'M12 13 14.5 16 12 20 9.5 16z')],
    'potion-health': [('vidro', 'M9.5 3H14.5V8C18 9 20 11.5 20 15 20 19.5 16.5 23 12 23S4 19.5 4 15C4 11.5 6 9 9.5 8z'), ('sangue', 'M5.5 13H18.5C19.5 18 16 21.5 12 21.5S4.5 18 5.5 13z'), ('madeira', 'M9 1H15V4.5H9z')],
    'potion-mana': [('vidro', 'M9.5 3H14.5V9L20.5 21 19 23H5L3.5 21 9.5 9z'), ('mana', 'M8 14H16L19 20.5 18 21.5H6L5 20.5z'), ('madeira', 'M9 1H15V4.5H9z')],
}
R |= {'fundo': ['#14100f'] * 5, 'vidro': ['#4b6a70', '#7fa3a3', '#aecbc4', '#d3e6da', '#ffffff'], 'mana': ['#1d3f86', '#2f62b8', '#4a8fdc', '#86bff0', '#dcf3fb']}


def curva(d):
    """Contornos de um caminho SVG (M L H V C S Q A Z) como listas de pontos."""
    tok = re.findall(r'[a-zA-Z]|[-+]?(?:\d*\.\d+|\d+\.?)', d)
    i, cmd, x, y, sx, sy, cx, cy, out, cur = 0, '', 0., 0., 0., 0., 0., 0., [], []
    arco = re.compile(r'\s*,?\s*([-+]?(?:\d*\.\d+|\d+\.?))')
    # Bandeiras de arco vêm coladas ("a5 5 0 0110 0"): separa antes de ler.
    def limpa(m):
        s, n, o = m.group(2), 0, []
        while s.strip(' ,'):
            if n % 7 in (3, 4):
                s = s.lstrip(' ,'); o.append(s[0]); s = s[1:]
            else:
                k = arco.match(s)
                if not k: break
                o.append(k.group(1)); s = s[k.end():]
            n += 1
        return m.group(1) + ' ' + ' '.join(o) + ' '
    d = re.sub(r'([aA])([^a-zA-Z]*)', limpa, d)
    tok = re.findall(r'[a-zA-Z]|[-+]?(?:\d*\.\d+|\d+\.?)', d)
    def n():
        nonlocal i
        v = float(tok[i]); i += 1
        return v
    while i < len(tok):
        if tok[i].isalpha(): cmd = tok[i]; i += 1
        c, rel = cmd.upper(), cmd.islower()
        ox, oy = (x, y) if rel else (0., 0.)
        if c == 'Z':
            out.append(cur); cur = []; x, y = sx, sy
            if i < len(tok) and not tok[i].isalpha(): break
            continue
        if c == 'M':
            if cur: out.append(cur)
            x, y = ox + n(), oy + n(); sx, sy = x, y; cur = [(x, y)]; cmd = 'l' if rel else 'L'; cx, cy = x, y; continue
        if not cur: cur = [(x, y)]
        if c == 'L': x, y = ox + n(), oy + n(); cur.append((x, y))
        elif c == 'H': x = ox + n(); cur.append((x, y))
        elif c == 'V': y = oy + n(); cur.append((x, y))
        elif c in 'CS':
            if c == 'C': x1, y1 = ox + n(), oy + n()
            else: x1, y1 = 2 * x - cx, 2 * y - cy
            x2, y2, x3, y3 = ox + n(), oy + n(), ox + n(), oy + n()
            for k in range(1, 13):
                t = k / 12; u = 1 - t
                cur.append((u**3 * x + 3 * u * u * t * x1 + 3 * u * t * t * x2 + t**3 * x3, u**3 * y + 3 * u * u * t * y1 + 3 * u * t * t * y2 + t**3 * y3))
            x, y, cx, cy = x3, y3, x2, y2; continue
        elif c == 'A':
            rx, ry, phi, big, sweep, x3, y3 = n(), n(), math.radians(n()), n(), n(), 0, 0
            x3, y3 = ox + n(), oy + n()
            dx, dy = (x - x3) / 2, (y - y3) / 2
            px, py = math.cos(phi) * dx + math.sin(phi) * dy, -math.sin(phi) * dx + math.cos(phi) * dy
            lam = px * px / rx / rx + py * py / ry / ry
            if lam > 1: rx *= math.sqrt(lam); ry *= math.sqrt(lam)
            q = max(0, (rx * rx * ry * ry - rx * rx * py * py - ry * ry * px * px) / ((rx * rx * py * py + ry * ry * px * px) or 1))
            q = math.sqrt(q) * (-1 if big == sweep else 1)
            ux, uy = q * rx * py / ry, -q * ry * px / rx
            mx, my = math.cos(phi) * ux - math.sin(phi) * uy + (x + x3) / 2, math.sin(phi) * ux + math.cos(phi) * uy + (y + y3) / 2
            a = math.atan2((py - uy) / ry, (px - ux) / rx); b = math.atan2((-py - uy) / ry, (-px - ux) / rx) - a
            if sweep and b < 0: b += 2 * math.pi
            if not sweep and b > 0: b -= 2 * math.pi
            for k in range(1, 25):
                t = a + b * k / 24
                cur.append((mx + rx * math.cos(t) * math.cos(phi) - ry * math.sin(t) * math.sin(phi), my + rx * math.cos(t) * math.sin(phi) + ry * math.sin(t) * math.cos(phi)))
            x, y = x3, y3
        else: raise ValueError(cmd)
        cx, cy = x, y
    if cur: out.append(cur)
    return [c for c in out if len(c) > 2]


def cobertura(d, vazado, lado):
    """Quanto de cada ponto o desenho cobre, de 0 a 1."""
    k = 8; n = lado * k; soma = np.zeros((n, n), np.int16)
    for c in curva(d):
        im = Image.new('1', (n, n)); pts = [(x * n / 24 - .5, y * n / 24 - .5) for x, y in c]
        ImageDraw.Draw(im).polygon(pts, fill=1)
        area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1]))
        soma += np.array(im).astype(np.int16) * (1 if vazado or area > 0 else -1)
    cheio = soma % 2 == 1 if vazado else soma != 0
    return cheio.reshape(lado, k, lado, k).mean((1, 3))


def hexa(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def luz(cheia, larga):
    """Tom de cada ponto: claro nas bordas de cima e da esquerda, escuro nas de baixo e da direita."""
    lado = len(cheia); m = np.pad(cheia, 1)
    a, b, l, r = m[:-2, 1:-1], m[2:, 1:-1], m[1:-1, :-2], m[1:-1, 2:]
    tom = 2 + (~a).astype(int) + (~l).astype(int) - (~b).astype(int) - (~r).astype(int)
    if larga:
        yy, xx = np.mgrid[0:lado, 0:lado]; dentro = a & b & l & r; onde = np.argwhere(cheia)
        if len(onde):
            (y0, x0), (y1, x1) = onde.min(0), onde.max(0)
            t = (xx - x0 + yy - y0) / max(1, x1 - x0 + y1 - y0)
            tom += (dentro & (t < .36)).astype(int) - (dentro & (t > .68)).astype(int)
    return np.clip(tom, 0, 4)


def icone(nome, camadas, celula):
    lado = celula - 2; corte = .46
    cor = np.zeros((lado, lado, 3)); tudo = np.zeros((lado, lado), bool)
    if nome in COMPOSTOS:
        for material, d in COMPOSTOS[nome]:
            c = cobertura(d, material == 'ouro' and d.count('z') > 1, lado) > corte
            tom = luz(c, material != 'fundo'); tudo |= c
            cor[c] = np.array([hexa(h) for h in R[material]])[tom][c]
    else:
        forte = np.zeros((lado, lado)); fraca = np.zeros((lado, lado))
        for d, vazado, op in camadas:
            c = cobertura(d, vazado, lado)
            if op < 1: fraca = np.maximum(fraca, c)
            else: forte = np.maximum(forte, c)
        F, S = forte > corte, (fraca > corte) & ~(forte > corte)
        tudo = F | S
        tom = np.clip(luz(tudo, True) - S, 0, 4)
        cor = np.array([hexa(h) for h in R[MATERIAL.get(nome, 'aco')]])[tom]
    img = np.zeros((celula, celula, 4), np.uint8); m = np.pad(tudo, 1); borda = np.zeros_like(m)
    borda[1:] |= m[:-1]; borda[:-1] |= m[1:]; borda[:, 1:] |= m[:, :-1]; borda[:, :-1] |= m[:, 1:]
    img[borda & ~m] = (*CONTORNO, 255)
    img[1:-1, 1:-1][tudo] = np.concatenate([cor, np.full((lado, lado, 1), 255)], 2)[tudo]
    return img


def folha(celula, colunas=12):
    g = json.loads((AQUI / 'glifos.json').read_text())
    ids = list(g)
    im = np.zeros(((len(ids) + colunas - 1) // colunas * celula, colunas * celula, 4), np.uint8)
    for i, k in enumerate(ids):
        im[i // colunas * celula:][:celula, i % colunas * celula:][:, :celula] = icone(k, g[k], celula)
    return ids, Image.fromarray(im)

