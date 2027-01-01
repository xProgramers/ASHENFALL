"""Cores das peças vestidas: as mesmas rampas dos itens da mochila (tools/itens/forja.py), reduzidas ao tom médio que a pintura 3D espera."""
import importlib.util, os, sys
_d = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../itens/forja.py'); _e = importlib.util.spec_from_file_location('forja', _d); _f = importlib.util.module_from_spec(_e); _e.loader.exec_module(_f)
def cor(mat, tom=4):
    """'#rrggbb' do material no tom 0 (quase preto) a 6 (quase branco). 4 é o tom base de uma superfície; 3 a sombra pintada, 5 o realce. A luz do motor ainda escurece e clareia."""
    i = int(tom); a = _f.R[mat][i]; b = _f.R[mat][min(i + 1, 6)]; q = tom - i; return '#%02x%02x%02x' % tuple(round(x + (y - x) * q) for x, y in zip(a, b))
class Tema(_f.Tema):
    """t 1 a 5, r 0 a 3. Nomes de material em .metal .orla .pano .gema (None no comum) .cabo; .c('metal', 5) já devolve a cor."""
    def __init__(s, t, r): super().__init__(t, r)
    def c(s, qual, tom=4): return cor(getattr(s, qual) or s.orla, tom)
MATERIAIS = sorted(_f.R)
