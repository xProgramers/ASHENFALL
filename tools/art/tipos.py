"""Quem é quem na arte: que esqueleto, câmera, clipes e camadas cada personagem usa."""
HEROIS = ('hero-m', 'hero-f')
BICHOS = ('slime', 'lobo', 'javali', 'aranha', 'sapo')
# Gente que não é o jogador: mesmo corpo do herói, mas desenhada inteira numa camada só (pernas e arma incluídas).
GENTE = {
    'bandido': dict(arma='espada', clipes=('idle', 'walk', 'run', 'attack1', 'attack2', 'hit', 'death')),
    'bandido-arco': dict(arma='arco', clipes=('idle', 'walk', 'run', 'shoot', 'hit', 'death')),
    'bandido-escudo': dict(arma='espada', clipes=('idle', 'walk', 'run', 'thrust', 'block', 'hit', 'death')),
    'cavaleiro': dict(arma='espada', clipes=('idle', 'walk', 'run', 'attack1', 'attack2', 'thrust', 'cast', 'staff2', 'hit', 'death')),
    'npc-maeve': dict(arma=None, clipes=('idle',)), 'npc-bram': dict(arma=None, clipes=('idle',)), 'npc-ilda': dict(arma=None, clipes=('idle',)),
    'npc-tobin': dict(arma=None, clipes=('idle',)), 'npc-rowan': dict(arma=None, clipes=('idle',)),
    # Mourning
    'afogado': dict(arma=None, clipes=('idle', 'walk', 'run', 'dagger1', 'dagger2', 'cast', 'hit', 'death')),
    'ossada': dict(arma='espada', clipes=('idle', 'walk', 'run', 'attack1', 'attack2', 'thrust', 'hit', 'death')),
    'ossada-arco': dict(arma='arco', clipes=('idle', 'walk', 'run', 'shoot', 'hit', 'death')),
    'bruxa': dict(arma='cajado', clipes=('idle', 'walk', 'run', 'cast', 'staff1', 'staff2', 'hit', 'death')),
    'morvana': dict(arma='cajado', clipes=('idle', 'walk', 'run', 'cast', 'staff1', 'staff2', 'hit', 'death')),
    'npc-nessa': dict(arma=None, clipes=('idle',)), 'npc-osmar': dict(arma=None, clipes=('idle',)), 'npc-dalva': dict(arma=None, clipes=('idle',)),
}
QUADRO = {'cavaleiro': 160, 'morvana': 160}      # lado do quadro; o padrão é 96
def rig(id): return 'goblin' if id == 'goblin' else 'bicho' if id in BICHOS else 'heroi'
def inteiro(id): return id not in HEROIS
