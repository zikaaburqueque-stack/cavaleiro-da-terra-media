"""Gera ASSETS.md (ficha técnica: tamanho de quadro, número de quadros e velocidade de cada animação)."""
import glob, json, os
os.chdir(os.path.join(os.path.dirname(__file__), '..'))
L = ["# Ficha técnica dos assets", "", "Toda a arte e todo o áudio são **originais**, gerados pelos scripts em `tools/` (nada foi extraído de outros jogos).",
     "Para regerar tudo: `sh tools/build_assets.sh` (Python 3 com Pillow e NumPy, e ffmpeg para as músicas).", "",
     "## Personagens (spritesheets com várias animações)", "", "Pivô = ponto entre os pés. Uma linha por animação.", ""]
for f in sorted(glob.glob('assets/*/*.json')):
    m = json.load(open(f))
    L += [f"### `{f[:-5]}.png` — quadro {m['frame_w']}×{m['frame_h']} px, pivô {m['origin']}", "", "| Animação | Quadros | fps | Repete |", "|---|---|---|---|"]
    L += [f"| {k} | {a['frames']} | {a['fps']} | {'sim' if a['loop'] else 'não'} |" for k, a in m['anims'].items()] + [""]
L += ["## Objetos, efeitos e interface (tiras horizontais)", "", "| Arquivo | Quadro (px) | Quadros | fps | Repete |", "|---|---|---|---|---|"]
L += [f"| `assets/{k}.png` | {m['w']}×{m['h']} | {m['frames']} | {m['fps']} | {'sim' if m['loop'] else 'não'} |" for k, m in json.load(open('data/sprites.json')).items()]
L += ["", "## Cenário", "", "- `assets/tilesets/vila_*.png`: arte da Vila desenhada a partir do mapa feito à mão `data/levels/vila.txt` (blocos de 16×16 px).",
      "- `assets/backgrounds/vila_*.png`: camadas de parallax 512×288 px.", "", "## Áudio", "",
      f"- `assets/audio/sfx/*.wav`: {len(glob.glob('assets/audio/sfx/*.wav'))} efeitos (22 kHz, mono).",
      "- `assets/audio/music/*.ogg`: `menu`, `vila`, `chefe`, `vitoria` (originais).", ""]
open('ASSETS.md', 'w').write('\n'.join(L))
print('ASSETS.md ok')
