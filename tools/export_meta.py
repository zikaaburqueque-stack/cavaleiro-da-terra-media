"""Converte metadados de sprites e mapas em um script GDScript (scripts/data/meta.gd).

Assim o jogo não precisa ler JSON/TXT em tempo de execução: tudo vira constante compilada.
"""
import glob
import json
import os

ROOT = os.path.join(os.path.dirname(__file__), '..')


def main():
    sprites = json.load(open(os.path.join(ROOT, 'data', 'sprites.json')))
    chars = {}
    for f in sorted(glob.glob(os.path.join(ROOT, 'assets', '*', '*.json'))):
        rel = os.path.relpath(f, os.path.join(ROOT, 'assets')).replace('\\', '/')[:-5]
        chars[rel] = json.load(open(f))
    levels = {}
    for f in sorted(glob.glob(os.path.join(ROOT, 'data', 'levels', '*.txt'))):
        name = os.path.basename(f)[:-4]
        rows = open(f).read().rstrip('\n').split('\n')
        w = max(len(r) for r in rows)
        levels[name] = [r.ljust(w) for r in rows]
    out = ['# ARQUIVO GERADO por tools/export_meta.py — não editar à mão.',
           '# Metadados das spritesheets e mapas das regiões (desenhados à mão em data/levels).',
           'extends RefCounted', '',
           'const SPRITES = ' + json.dumps(sprites, ensure_ascii=False), '',
           'const SHEETS = ' + json.dumps(chars, ensure_ascii=False), '',
           'const LEVELS = ' + json.dumps(levels, ensure_ascii=False), '']
    os.makedirs(os.path.join(ROOT, 'scripts', 'data'), exist_ok=True)
    open(os.path.join(ROOT, 'scripts', 'data', 'meta.gd'), 'w').write('\n'.join(out))
    print('meta ok', len(sprites), len(chars), list(levels))


if __name__ == '__main__':
    main()
