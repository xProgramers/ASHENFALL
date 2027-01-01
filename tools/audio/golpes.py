"""Monta os sons de golpe e de magia do jogo: um arquivo só, com todas as variações em fila, e um índice.

Uso: python tools/audio/golpes.py   (precisa de numpy, scipy e ffmpeg)
As fontes em tools/audio/fontes vieram do ElevenLabs. Cada golpe junta um corpo grave-médio,
um estalo de couro e um pouco da fonte com o agudo cortado, para não cansar em luta longa.
As magias usam gravações livres, escolhidas em ESCOLHA.
"""
import json, subprocess
from pathlib import Path
import numpy as np
from scipy.signal import butter, sosfilt

AQUI = Path(__file__).parent
SAIDA = AQUI.parent.parent / 'public/assets/audio'
SR = 44100
r = np.random.default_rng(7)


def ler(nome, tipo='mp3'):
    cru = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(AQUI / f'fontes/{nome}.{tipo}'), '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    x = np.frombuffer(cru, 'f4').astype(float)
    return norm(x[max(0, int(np.argmax(abs(x) > abs(x).max() * .1)) - 40):])


def amostras(ms): return int(SR * ms / 1000)
def norm(x): return x / abs(x).max()
def filtro(x, tipo, f): return sosfilt(butter(2, np.array(f) / (SR / 2), tipo, output='sos'), x)
def tom(x, v): return np.interp(np.arange(0, len(x) - 1, v), np.arange(len(x)), x)


def env(ms, ataque=2, queda=5):
    t = np.arange(amostras(ms)) / SR
    return np.minimum(1, t / (ataque / 1000)) * np.exp(-queda * t / (ms / 1000))


def grave(f0, f1, ms, ataque=2, queda=5):
    t = np.arange(amostras(ms)) / SR
    return np.sin(2 * np.pi * np.cumsum(f0 * (f1 / f0) ** (t / t[-1])) / SR) * env(ms, ataque, queda)


def ruido(ms, baixo, alto, ataque=2, queda=5): return norm(filtro(r.standard_normal(amostras(ms)), 'band', [baixo, alto]) * env(ms, ataque, queda))


def junta(*camadas):
    fim = np.zeros(max(amostras(em) + len(x) for x, _, em in camadas))
    for x, g, em in camadas: fim[amostras(em):amostras(em) + len(x)] += x * g
    return fim


def graos(ms, n, baixo, alto):
    fim = np.zeros(amostras(ms) + amostras(25))
    for em in r.uniform(2, ms - 20, n): i = amostras(em); g = ruido(22, baixo, alto, 1, 4); fim[i:i + len(g)] += g * r.uniform(.5, 1)
    return norm(fim)


def sopro(f0, f1, ms):
    n = amostras(ms); x = r.standard_normal(n); pos = np.arange(n) / n * 7; fim = np.zeros(n)
    for k in range(8): c = f0 * (f1 / f0) ** (k / 7); fim += filtro(x, 'band', [c * .75, c * 1.25]) * np.maximum(0, 1 - abs(pos - k))
    return norm(fim * np.hanning(n))


def sinos(fs, ms):
    t = np.arange(amostras(ms)) / SR
    return norm(sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t / d) for f, a, d in fs) * np.minimum(1, t / .0015))


CORTE = [ler(f'acerto{i}') for i in (1, 2, 4)]
METAL = [ler(f'metal{i}') for i in (2, 3, 4)]


def pega(lista, v, ms, tipo, f):
    x = tom(lista[r.integers(len(lista))], v)[:amostras(ms)]
    return norm(filtro(x, tipo, f) * env(ms, 2, 4)[:len(x)])


def acerto(f0, f1, ms, meio, couro, corte, teto):
    """Corpo de f0 a f1 Hz; `meio`, `couro` e `corte` dizem quanto entra de cada camada."""
    v = r.uniform(.92, 1.08)
    return junta((grave(f0 * v, f1, ms), 1, 0), (ruido(ms * .6, 180, 650, 2, 6), meio, 0), (graos(60, 4, 500, 1700), couro, 2), (pega(CORTE, v * .85, 120, 'low', teto), corte, 0))


RECEITAS = {
    'ar-leve': (4, lambda: sopro(480 * r.uniform(.9, 1.1), 1150, 95)),
    'ar-medio': (4, lambda: sopro(320 * r.uniform(.9, 1.1), 850, 125)),
    'ar-pesado': (4, lambda: sopro(170 * r.uniform(.9, 1.1), 520, 190)),
    'espada': (6, lambda: acerto(230, 88, 120, .75, .32, .30, 2600)),
    'adaga': (6, lambda: acerto(300, 130, 75, .6, .40, .36, 3000)),
    'lanca': (6, lambda: acerto(250, 105, 95, .85, .25, .34, 2400)),
    'martelo': (6, lambda: acerto(165, 52, 210, 1.0, .38, .14, 1600)),
    'flecha': (6, lambda: acerto(290, 120, 70, .95, .18, .22, 2200)),
    'armadura': (4, lambda: filtro(pega(METAL, r.uniform(.66, .82), 160, 'band', [350, 1900]), 'low', 1700)),
    'osso': (4, lambda: junta((graos(70, 5, 700, 2100), .8, 0), (sinos([(610 * r.uniform(.9, 1.1), 1, .018), (1130, .5, .012)], 90), 1, 0))),
    'bloqueio': (4, lambda: junta((sinos([(523 * (v := r.uniform(.92, 1.08)), 1, .06), (1187 * v, .6, .045), (1763 * v, .35, .035), (2590 * v, .15, .02)], 230), .7, 0), (grave(220, 95, 90), .8, 0))),
    'objeto': (4, lambda: junta((grave(200 * r.uniform(.9, 1.1), 110, 80), 1, 0), (ruido(60, 250, 900, 2, 6), .8, 0))),
    'critico': (3, lambda: junta((grave(140 * r.uniform(.95, 1.05), 44, 260), 1, 0), (ruido(90, 150, 800, 2, 5), .6, 0))),
    'corda': (4, lambda: junta((grave(260 * r.uniform(.92, 1.08), 150, 80, 1), 1, 0), (sopro(500, 1300, 90), .4, 8))),
}

# ---- magias: gravações livres (CC0) em fontes/magias, já recortadas. Autores em docs/09-som.md.
# Cada elemento tem kits numerados; ESCOLHA diz qual vale no jogo. `a` é o lançamento, as outras letras são acertos.
ESCOLHA = {'fogo': 2, 'gelo': 2, 'raio': 2}


def magia(elemento, letras):
    """uma das gravações do kit, com tom e brilho um pouco diferentes a cada variação"""
    kit = f'{elemento}-{ESCOLHA[elemento]}'; tem = [l for l in letras if (AQUI / f'fontes/magias/{kit}{l}.ogg').exists()] or ['a']
    x = ler(f'magias/{kit}{r.choice(tem)}', 'ogg'); v = r.uniform(.93, 1.07)
    return filtro(np.interp(np.arange(0, len(x) - 1, v), np.arange(len(x)), x), 'low', 7000)


# ---- Mixkit: grátis e liberado em jogos, mas os originais não podem ser redistribuídos. Por isso ficam fora do Git e são baixados aqui.
def mixkit(num, dur, antes=.12, passa=(160, 5000), ataque=.06, semitons=0):
    """um sopro em volta do ponto mais forte, sem pancada no começo e com cauda longa"""
    arq = AQUI / f'fontes/mixkit/{num}.mp3'
    if not arq.exists():
        arq.parent.mkdir(exist_ok=True)
        subprocess.run(['curl', '-sfL', '-o', str(arq), f'https://assets.mixkit.co/active_storage/sfx/{num}/{num}-preview.mp3'], check=True)
    x = tom(filtro(filtro(ler(f'mixkit/{num}'), 'high', passa[0]), 'low', passa[1]), 2 ** ((semitons + r.uniform(-1, 1)) / 12))
    x = x[max(0, int(np.convolve(x ** 2, np.ones(2205) / 2205, 'same').argmax() - antes * SR)):][:int(dur * SR)].copy()
    a, q = int(ataque * SR), int(len(x) * .65)
    x[:a] *= np.sin(np.linspace(0, np.pi / 2, a)) ** 2; x[-q:] *= np.cos(np.linspace(0, np.pi / 2, q)) ** 2
    return x


# ---- Ataques básicos: gravações mandadas pelo usuário, um som por arma. Só corta o silêncio, encurta a cauda e varia o tom de leve.
def basico(nome, ini, dur, ataque=.002, semitons=0):
    cru = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(AQUI / f'fontes/basicos/{nome}.ogg'), '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    x = np.frombuffer(cru, 'f4').astype(float)[int(ini * SR):]; x = tom(x, 2 ** ((semitons + r.uniform(-.7, .7)) / 12))[:int(dur * SR)].copy()
    a, q = max(1, int(ataque * SR)), int(len(x) * .5); x[:a] *= np.linspace(0, 1, a); x[-q:] *= np.cos(np.linspace(0, np.pi / 2, q)) ** 2
    return filtro(x, 'low', 11000)


# Começo e duração medidos em cada gravação: do instante do golpe até ele cair 20 dB.
BASICOS = {
    'basico-espada': (6, lambda: basico('espada', .054, .42), .25), 'basico-adaga': (6, lambda: basico('adaga', .208, .15), .25), 'basico-lanca': (6, lambda: basico('lanca', .15, .32, .006), .25),
    'basico-martelo': (6, lambda: basico('martelo', 0, .32), .3), 'basico-arco': (6, lambda: basico('arco', .5, .2), .22),
    'basico-cajado': (6, lambda: basico('magia', 0, .5, .004), .2), 'basico-livro': (6, lambda: basico('magia', 0, .45, .004, 2), .2),
}


# nome: variações, receita, volume médio do trecho mais forte
MAGIAS = {
    'centelha': (6, lambda: mixkit(1345, .55), .22),
    'fogo': (4, lambda: magia('fogo', 'a'), .17), 'fogo-acerto': (5, lambda: magia('fogo', 'b'), .20),
    'gelo': (4, lambda: magia('gelo', 'a'), .13), 'gelo-acerto': (5, lambda: magia('gelo', 'b'), .16),
    'raio': (5, lambda: magia('raio', 'ab'), .15),
    'arcano': (6, lambda: mixkit(1348, .42, semitons=4), .18),
    'sombra': (3, lambda: mixkit(1346, 1.4, .3, (260, 5000), semitons=-1), .22),
    'vento': (3, lambda: mixkit(2343, 1.5, .2, (130, 5000)), .26),
    'meteoro-queda': (2, lambda: mixkit(1344, 1.3, .5, (90, 5000)), .22), 'meteoro': (2, lambda: mixkit(1327, 1.6, .05, (80, 5000), .015), .34),
}

fila, indice, pos = [], {}, 0
def espectro(x): p = abs(np.fft.rfft(x)) ** 2; f = np.fft.rfftfreq(len(x), 1 / SR); return lambda a, b: p[(f >= a) & (f < b)].sum() / p.sum()


for nome, (n, faz, *forca) in {**RECEITAS, **MAGIAS, **BASICOS}.items():
    indice[nome] = []
    for _ in range(n):
        x = faz()
        if forca:
            j = amostras(50); x = x * forca[0] / np.sqrt(np.convolve(x ** 2, np.ones(j) / j, 'same').max()); x = np.tanh(x / .9) * .9
        else: x = x / abs(x).max() * .8
        x[-amostras(4):] *= np.linspace(1, 0, amostras(4)); parte = espectro(x)
        if nome in BASICOS:  # tem de bater na hora e acabar junto com o golpe
            k = amostras(5); nivel = np.sqrt(np.convolve(x ** 2, np.ones(k) / k, 'same')); forte = np.flatnonzero(nivel > nivel.max() * .2)
            assert forte[0] < amostras(12) and len(x) - forte[-1] < amostras(250), f'{nome}: silêncio sobrando ({forte[0] / SR:.3f} s antes, {(len(x) - forte[-1]) / SR:.3f} s depois)'
        if nome not in BASICOS: assert parte(4000, SR) < (.7 if forca else .05), f'{nome}: agudo demais'
        assert not forca or nome in BASICOS or parte(0, 200) < (.8 if nome in ('meteoro', 'meteoro-queda', 'centelha', 'vento') else .35), f'{nome}: grave demais, soa como tambor'
        indice[nome].append([round(pos / SR, 4), round(len(x) / SR, 4)])
        vao = np.zeros(amostras(40)); fila += [x, vao]; pos += len(x) + len(vao)
    print(f'{nome:16s} {n} variações, abaixo de 200 Hz: {parte(0, 200):5.1%}, acima de 3 kHz: {parte(3000, SR):5.1%}')
SAIDA.mkdir(parents=True, exist_ok=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'libvorbis', '-q:a', '6', '-map_metadata', '-1', str(SAIDA / 'golpes.ogg')], input=np.concatenate(fila).astype('f4').tobytes(), check=True)
(SAIDA / 'golpes.json').write_text(json.dumps(indice, separators=(',', ':')) + '\n')
print(f'{pos / SR:.1f} s, {(SAIDA / "golpes.ogg").stat().st_size // 1024} KB')
