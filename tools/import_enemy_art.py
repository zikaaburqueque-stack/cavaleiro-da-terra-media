"""Importa a arte dos inimigos feita pelo Léo (gerada no ChatGPT, 16/12/2026).

Cada inimigo vem numa folha com fundo branco: uma animação por linha, com o nome escrito
pequeno em cima. Este script:
1. Apaga o fundo branco (região clara ligada à borda) e limpa a franja.
2. Acha as linhas de animação (faixas altas; os títulos são faixas baixas e são ignorados) e
   os quadros de cada linha (colunas vazias entre eles).
3. Acha o pé de cada quadro (fundo da figura, centro da parte de baixo).
4. Monta um atlas em alta definição (3x o tamanho do jogo) para cada inimigo.
5. Liga cada quadro de cada animação do jogo a um quadro da arte, respeitando os quadros em que
   o golpe acerta (a IA e o combate não mudam).
Saídas: assets/enemies/art_<nome>.png e scripts/data/enemy_art.gd
"""
import json
import os

import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = os.path.join(os.path.dirname(__file__), '..')
HD = 3

# nome: folha de origem, chave do sprite no jogo, altura da figura parada no jogo (unidades),
# quadros esperados por linha e, para cada animação do jogo, o quadro da arte por quadro-chave
# (linha, quadro). Os quadros-chave seguem as folhas antigas (assets/enemies/*.json).
ENEMIES = {
    'soldado': {
        'src': 'inimigo_soldado.png', 'key': 'enemies/soldado', 'height': 36.0,
        'rows': [4, 6, 3, 4, 2, 5],   # parado, andar, preparar, atacar, dano, morrer
        'map': {
            'idle': [(0, 0), (0, 1), (0, 2), (0, 3)],
            'walk': [(1, i) for i in range(6)],
            'windup': [(2, 0), (2, 1), (2, 2), (2, 2)],
            'attack': [(3, 0), (3, 1), (3, 2), (3, 3), (3, 3)],   # golpe nos quadros-chave 1-2
            'hurt': [(4, 0), (4, 1)],
            'death': [(5, 0), (5, 1), (5, 2), (5, 3), (5, 4), (5, 4), (5, 4)],
        },
    },
    'arqueiro': {
        'src': 'inimigo_arqueiro.png', 'key': 'enemies/arqueiro', 'height': 36.0,
        'rows': [4, 6, 3, 3, 2, 5],   # parado, andar, puxar o arco, atirar, dano, morrer (+ flecha)
        'arrow': 'effects/arrow',     # a flecha (última linha) vira o projétil
        'map': {
            'idle': [(0, 0), (0, 1), (0, 2), (0, 3)],
            'walk': [(1, i) for i in range(6)],
            'draw': [(2, 0), (2, 1), (2, 2), (2, 2), (2, 2)],
            'shoot': [(3, 1), (3, 2), (3, 2)],   # a flecha sai no começo do "atirar"
            'hurt': [(4, 0), (4, 1)],
            'death': [(5, 0), (5, 1), (5, 2), (5, 3), (5, 4), (5, 4), (5, 4)],
        },
    },
    'saltador': {
        'src': 'inimigo_saltador.png', 'key': 'enemies/saltador', 'height': 21.0,
        'rows': [4, 4, 3, 3, 2, 4],   # parado, pulinhos, agachar, salto com mordida, dano, morrer
        'map': {
            'idle': [(0, i) for i in range(4)],
            'hop': [(1, i) for i in range(4)],
            'crouch': [(2, i) for i in range(3)],
            'leap': [(3, i) for i in range(3)],
            'hurt': [(4, 0), (4, 1)],
            'death': [(5, i) for i in range(4)],
        },
    },
    'bruto': {
        'src': 'inimigo_bruto.png', 'key': 'enemies/bruto', 'height': 50.0,
        'rows': [4, 7, 4, 5, 2, 6],   # parado, andar (veio com 7), preparar, atacar, dano, morrer
        'map': {
            'idle': [(0, i) for i in range(4)],
            'walk': [(1, i) for i in (0, 1, 2, 4, 5, 6)],
            'windup': [(2, i) for i in range(4)],
            'attack': [(3, 2), (3, 3), (3, 3), (3, 4), (3, 4)],   # a pancada é no quadro-chave 1
            'hurt': [(4, 0), (4, 1)],
            'death': [(5, i) for i in (0, 1, 2, 3, 4, 5, 5)],
        },
    },
    'corvo': {
        'src': 'inimigo_corvo.png', 'key': 'enemies/voador', 'height': 26.0,
        'rows': [6, 3, 2, 2, 5],   # voar, preparar mergulho, mergulho, dano, morrer
        'map': {
            'fly': [(0, i) for i in range(6)],
            'windup': [(1, i) for i in range(3)],
            'dive': [(2, 0), (2, 1)],
            'hurt': [(3, 0), (3, 1)],
            'death': [(4, i) for i in range(5)],
        },
    },
    'guardiao': {
        'src': 'inimigo_guardiao.png', 'key': 'enemies/guardiao', 'height': 38.0,
        'rows': [4, 7, 4, 4, 1, 2, 6],   # parado, andar (veio com 7), preparar, atacar, bloquear, dano, morrer
        'map': {
            'idle': [(0, i) for i in range(4)],
            'walk': [(1, i) for i in (0, 1, 2, 4, 5, 6)],
            'windup': [(2, i) for i in range(4)],
            'attack': [(3, 0), (3, 1), (3, 2), (3, 3)],
            'block': [(4, 0)],
            'hurt': [(5, 0), (5, 1)],
            'death': [(6, i) for i in (0, 1, 2, 3, 4, 5, 5)],
        },
    },
    'verme': {
        'src': 'inimigo_verme.png', 'key': 'enemies/verme', 'height': 38.0, 'ref': (2, 0),
        'rows': [2, 5, 4, 3, 4, 4, 2, 5],   # escondido, sair, parado, preparar, atacar, entrar, dano, morrer
        'map': {
            'hidden': [(0, 0), (0, 1)],
            'emerge': [(1, i) for i in range(5)],
            'idle': [(2, i) for i in range(4)],
            'windup': [(3, i) for i in range(3)],
            'attack': [(4, i) for i in range(4)],
            'burrow': [(5, i) for i in range(4)],
            'hurt': [(6, 0), (6, 1)],
            'death': [(7, i) for i in range(5)],
        },
    },
    'arvore': {
        'src': 'inimigo_arvore.png', 'key': 'enemies/arvore', 'height': 54.0,
        'rows': [4, 7, 2, 4, 4, 2, 6],   # parado, andar (veio com 7), preparar, atacar, conjurar raízes, dano, sumir
        'map': {
            'idle': [(0, i) for i in range(4)],
            'walk': [(1, i) for i in (0, 1, 2, 4, 5, 6)],
            'windup': [(2, 0), (2, 1)],
            'attack': [(3, i) for i in range(4)],
            'cast': [(4, i) for i in range(4)],
            'hurt': [(5, 0), (5, 1)],
            'death': [(6, i) for i in range(6)],
        },
    },
    'lobinho': {
        'src': 'inimigo_lobinho.png', 'key': 'enemies/lobinho', 'height': 22.0,
        'rows': [4, 4, 3, 3, 2, 4],   # parado, correr, agachar, bote, dano, sumir
        'map': {
            'idle': [(0, i) for i in range(4)],
            'hop': [(1, i) for i in range(4)],
            'crouch': [(2, i) for i in range(3)],
            'leap': [(3, i) for i in range(3)],
            'hurt': [(4, 0), (4, 1)],
            'death': [(5, i) for i in range(4)],
        },
    },
    'planta': {
        'src': 'inimigo_planta.png', 'key': 'enemies/planta', 'height': 50.0,
        'rows': [6, 3, 3, 2, 6],   # balançar, inchar, cuspir, dano, sumir (+ semente)
        'arrow': 'effects/seed', 'arrow_len': 14.0,
        'map': {
            'idle': [(0, i) for i in range(6)],
            'windup': [(1, i) for i in range(3)],
            'shoot': [(2, 0), (2, 1), (2, 2)],
            'hurt': [(3, 0), (3, 1)],
            'death': [(4, i) for i in (0, 1, 2, 3, 4, 5, 5)],
        },
    },
}


def background(c):
    mn, mx = c.min(2), c.max(2)
    bg = (mn >= 228) & (mx - mn <= 14)
    lab, _ = ndimage.label(bg)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    return np.isin(lab, list(border))


def runs_of(v, gap):
    runs, s = [], None
    for i, on in enumerate(v):
        if on and s is None:
            s = i
        if not on and s is not None:
            runs.append([s, i])
            s = None
    if s is not None:
        runs.append([s, len(v)])
    out = []
    for r in runs:
        if out and r[0] - out[-1][1] < gap:
            out[-1][1] = r[1]
        else:
            out.append(r)
    return out


def defringe(rgba):
    a = rgba.astype(np.float32)
    al = a[..., 3] > 0
    inner = ndimage.binary_erosion(al, iterations=2)
    edge = al & ~inner
    white = np.clip((a[..., :3].min(2) - 170) / 70.0, 0, 1)
    alpha = np.where(edge, 255 * (1 - white * 0.95), a[..., 3])
    alpha = np.where(al, alpha, 0)
    return np.dstack([a[..., :3], alpha]).astype(np.uint8)


def cut_sheet(path, expected):
    im = np.asarray(Image.open(path).convert('RGB')).astype(int)
    fg = ~background(im)
    fg = ndimage.binary_opening(fg, iterations=1)
    lab, k = ndimage.label(fg, structure=np.ones((3, 3)))
    sizes = ndimage.sum(fg, lab, range(1, k + 1))
    fg = fg & np.isin(lab, [i + 1 for i in range(k) if sizes[i] > 8])
    big = fg & np.isin(lab, [i + 1 for i in range(k) if sizes[i] > 400])
    all_bands = runs_of(fg.any(1), 6)
    bands = [b for b in runs_of(big.any(1), 6) if b[1] - b[0] > 40]
    extra = None
    if len(bands) == len(expected) + 1 and bands[-1][1] - bands[-1][0] < 60:
        bands = bands[:-1]
    tail = [b for b in all_bands if b[0] > bands[-1][1] + 4] if bands else []
    if tail:
        y0, y1 = tail[-1]
        m = fg[y0:y1]
        rgba = np.dstack([im[y0:y1], np.where(m, 255, 0)]).astype(np.uint8)
        img = Image.fromarray(defringe(rgba), 'RGBA')
        bb = img.getbbox()
        # só o maior pedaço (o título fica de fora)
        if bb:
            lab2, k2 = ndimage.label(np.asarray(img)[..., 3] > 0, structure=np.ones((3, 3)))
            if k2:
                sz = ndimage.sum(lab2 > 0, lab2, range(1, k2 + 1))
                keep = lab2 == (int(np.argmax(sz)) + 1)
                a2 = np.asarray(img).copy()
                a2[..., 3] = np.where(keep, a2[..., 3], 0)
                img = Image.fromarray(a2, 'RGBA')
                extra = img.crop(img.getbbox())
    if len(bands) != len(expected):
        raise SystemExit(f'{path}: achei {len(bands)} linhas de animação, esperava {len(expected)}')
    rows = []
    for (y0, y1), n in zip(bands, expected):
        sub_big = big[y0:y1]
        cols = runs_of(sub_big.any(0), 10)
        dens = sub_big.sum(0)
        while len(cols) < n:   # quadros grudados: divide o mais largo no vale de menor densidade
            i = int(np.argmax([c[1] - c[0] for c in cols]))
            a, b = cols[i]
            lo, hi = a + (b - a) // 4, b - (b - a) // 4
            cut = lo + int(np.argmin(dens[lo:hi]))
            cols[i:i + 1] = [[a, cut], [cut, b]]
        while len(cols) > n:   # pedaço solto a mais: junta com o vizinho mais perto
            gaps = [cols[i + 1][0] - cols[i][1] for i in range(len(cols) - 1)]
            i = int(np.argmin(gaps))
            cols[i:i + 2] = [[cols[i][0], cols[i + 1][1]]]
        frames = []
        sub_fg = fg[y0 - 8:y1 + 8]
        for j, (a, b) in enumerate(cols):
            lim_a = (cols[j - 1][1] + a) // 2 if j > 0 else 0
            lim_b = (b + cols[j + 1][0]) // 2 if j + 1 < len(cols) else im.shape[1]
            mask = np.zeros_like(sub_fg)
            mask[:, lim_a:lim_b] = sub_fg[:, lim_a:lim_b]
            rgba = np.dstack([im[y0 - 8:y1 + 8], np.where(mask, 255, 0)]).astype(np.uint8)
            img = Image.fromarray(defringe(rgba), 'RGBA')
            frames.append(img.crop(img.getbbox()))
        rows.append(frames)
    return rows, extra


def anchor(img):
    """Pé: fundo da figura (ignora névoa rosa clara) e centro da parte de baixo."""
    a = np.asarray(img).astype(int)
    r, g, b, al = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
    pink = (r > 170) & (b > 150) & (g < 170)
    solid = (al > 160) & ~pink
    if solid.sum() < 80:
        solid = al > 160
    ys, xs = np.where(solid)
    bottom = ys.max()
    h = bottom - ys.min()
    band = solid[max(0, int(bottom - h * 0.12)):bottom + 1]
    bx = np.where(band.any(0))[0]
    return (bx.min() + bx.max()) / 2.0, float(bottom), float(h)


def shelf_pack(sizes, width=2048, pad=2):
    x = y = row_h = 0
    rects = []
    for (w, h) in sizes:
        if x + w + pad > width:
            x, y, row_h = 0, y + row_h + pad, 0
        rects.append((x, y))
        x += w + pad
        row_h = max(row_h, h)
    return rects, y + row_h


def main():
    data = {}
    for name, cfg in ENEMIES.items():
        src = os.path.join(ROOT, 'assets', 'source', cfg['src'])
        if not os.path.exists(src):
            continue
        rows, extra = cut_sheet(src, cfg['rows'])
        if cfg.get('arrow') and extra is not None:
            # projétil em alta definição: 18 unidades de comprimento no jogo
            ka = cfg.get('arrow_len', 18.0) * HD / extra.width
            arr = extra.resize((max(1, round(extra.width * ka)), max(1, round(extra.height * ka))), Image.LANCZOS)
            arr.save(os.path.join(ROOT, 'assets', cfg['arrow'] + '.png'))
            sp_path = os.path.join(ROOT, 'data', 'sprites.json')
            sp = json.load(open(sp_path))
            sp[cfg['arrow']] = dict(w=arr.width, h=arr.height, frames=1, fps=1, loop=True, hd=HD)
            json.dump(sp, open(sp_path, 'w'), indent=1, ensure_ascii=False)
            print('flecha', arr.size)
        rr, ri = cfg.get('ref', (0, 0))   # quadro que define a escala (o "parado")
        _, _, h0 = anchor(rows[rr][ri])
        k = cfg['height'] * HD / h0
        order = [(r, i) for r in range(len(rows)) for i in range(len(rows[r]))]
        index = {key: j for j, key in enumerate(order)}
        scaled, anchors = [], []
        for (r, i) in order:
            f = rows[r][i]
            ax, ay, _ = anchor(f)
            fs = f.resize((max(1, round(f.width * k)), max(1, round(f.height * k))), Image.LANCZOS)
            scaled.append(fs)
            anchors.append((ax * k, ay * k))
        rects, total_h = shelf_pack([s.size for s in scaled], width=1024)
        H = 1
        while H < total_h:
            H *= 2
        atlas = Image.new('RGBA', (1024, H), (0, 0, 0, 0))
        frames = []
        for s, (x, y), (ax, ay) in zip(scaled, rects, anchors):
            atlas.alpha_composite(s, (x, y))
            frames.append([x, y, s.width, s.height, round(ax, 1), round(ay, 1)])
        out = os.path.join(ROOT, 'assets', 'enemies', f'art_{name}.png')
        atlas.save(out)
        meta = json.load(open(os.path.join(ROOT, 'assets', cfg['key'] + '.json')))
        sub = meta.get('sub', 1)
        amap = {}
        for an, info in meta['anims'].items():
            keys = cfg['map'].get(an)
            if keys is None:
                raise SystemExit(f'{name}: falta a animação "{an}" no mapa')
            nk = len(keys)
            amap[an] = [index[keys[min(nk - 1, f // sub)]] for f in range(info['frames'])]
        data[cfg['key']] = {'atlas': f'res://assets/enemies/art_{name}.png', 'frames': frames, 'map': amap}
        print(name, 'linhas', [len(r) for r in rows], 'escala', round(k, 3), 'atlas', atlas.size)
    lines = ['# ARQUIVO GERADO por tools/import_enemy_art.py — não editar à mão.',
             '# Arte dos inimigos feita pelo Léo: atlas em alta definição, retângulo de cada quadro',
             '# [x, y, largura, altura, pé_x, pé_y] e o quadro da arte de cada quadro de cada animação.',
             'extends RefCounted', '',
             'const HD = %d' % HD, '',
             'const ART = ' + json.dumps(data, separators=(',', ':'), ensure_ascii=False), '']
    open(os.path.join(ROOT, 'scripts', 'data', 'enemy_art.gd'), 'w').write('\n'.join(lines))


if __name__ == '__main__':
    main()
