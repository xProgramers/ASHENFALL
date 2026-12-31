"""Prepara uma música para tocar em volta sem emenda: corta, funde o fim no começo e acerta o volume.

Uso: python tools/audio/musica.py <arquivo> <ambiente|combate|chefe> <início s> <fim s>
"""
import json, re, subprocess, sys, tempfile
from pathlib import Path

SAIDA = Path(__file__).parent.parent.parent / 'public/assets/audio'
FUSAO = 1.5  # segundos do fim que se misturam com o começo
VOLUME = -20  # LUFS, igual para as três

arquivo, nome, ini, fim = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
assert nome in ('ambiente', 'combate', 'chefe'), 'nome precisa ser ambiente, combate ou chefe'
assert fim - ini > 4 * FUSAO, 'trecho curto demais'


def ffmpeg(*args): return subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-y', *args], check=True, capture_output=True, text=True).stderr


with tempfile.TemporaryDirectory() as pasta:
    volta = f'{pasta}/volta.wav'
    # O trecho começa depois da fusão e termina nela: o último instante emenda no primeiro.
    ffmpeg('-ss', str(ini + FUSAO), '-t', str(fim - ini - FUSAO), '-i', arquivo, '-ss', str(ini), '-t', str(FUSAO), '-i', arquivo,
           '-filter_complex', f'[0:a]aresample=44100,aformat=channel_layouts=stereo[a];[1:a]aresample=44100,aformat=channel_layouts=stereo,apad=whole_dur={FUSAO + .05}[b];[a][b]acrossfade=d={FUSAO}:c1=qsin:c2=qsin,atrim=0:{fim - ini - FUSAO}', volta)
    # Ganho fixo: um nivelador automático mudaria o volume bem na emenda.
    medido = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', ffmpeg('-i', volta, '-af', 'ebur128', '-f', 'null', '-'))[-1])
    ffmpeg('-i', volta, '-af', f'volume={VOLUME - medido}dB,alimiter=limit=0.8:level=0:latency=1', '-map_metadata', '-1', '-c:a', 'libvorbis', '-q:a', '4', str(SAIDA / f'{nome}.ogg'))
dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(SAIDA / f'{nome}.ogg')], check=True, capture_output=True, text=True).stdout)
assert abs(dur - (fim - ini - FUSAO)) < .1, f'saiu com {dur} s'
lista = SAIDA / 'musicas.json'
prontas = set(json.loads(lista.read_text())) if lista.exists() else set()
lista.write_text(json.dumps(sorted(prontas | {nome})) + '\n')
print(f'{nome}.ogg pronta, {dur:.1f} s, {(SAIDA / f"{nome}.ogg").stat().st_size // 1024} KB')
