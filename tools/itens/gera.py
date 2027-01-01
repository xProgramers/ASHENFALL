"""Arte dos equipamentos: 15 tipos e a roupa de mago, 5 modelos, 4 acabamentos, mais um desenho por lendário.

Uso: python tools/itens/gera.py   (precisa de numpy, scipy e Pillow; leva uns 20 s)
Saída: public/assets/ui/itens.png, lida pela interface e pelo cenário, e src/data/items/arte.json, que diz onde está cada um.
"""
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from PIL import Image
from armas import ARMAS
from armaduras import ARMADURAS
from forja import N
from lendarios import LENDARIOS
from magia import MAGIA
TIPOS = {**ARMAS, **ARMADURAS, **MAGIA}
COLUNAS, CASA = 20, N + 2  # um ponto livre em volta, para um desenho não vazar no vizinho
def desenha(tipo, t, r): return TIPOS[tipo](t, r).imagem()
def _um(a): return LENDARIOS[a]().imagem() if isinstance(a, str) else desenha(*a)
if __name__ == '__main__':
    raiz = Path(__file__).resolve().parents[2]; jobs = [(k, t, r) for k in TIPOS for t in range(1, 6) for r in range(4)] + list(LENDARIOS)
    with ProcessPoolExecutor() as ex: ims = list(ex.map(_um, jobs, chunksize=8))
    folha = Image.new('RGBA', (COLUNAS * CASA, -(-len(ims) // COLUNAS) * CASA))
    for i, im in enumerate(ims): folha.paste(im, (i % COLUNAS * CASA + 1, i // COLUNAS * CASA + 1))
    folha.save(raiz / 'public/assets/ui/itens.png', optimize=True)
    (raiz / 'src/data/items/arte.json').write_text(json.dumps({'casa': CASA, 'colunas': COLUNAS, 'tipos': list(TIPOS), 'lendarios': list(LENDARIOS)}, separators=(',', ':')) + '\n')
    print(len(ims), 'desenhos,', (raiz / 'public/assets/ui/itens.png').stat().st_size // 1024, 'KB')
