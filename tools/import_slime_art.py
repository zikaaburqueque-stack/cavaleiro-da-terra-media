"""Importa a arte do Slime Guerreiro feita pelo Léo (gerada no ChatGPT, 16/12/2026) para o jogo.

Entrada: assets/source/slime_perfil_1..3.png — três folhas do slime de perfil (fundo branco, uma animação por linha).
com fundo quadriculado desenhado (não transparente), títulos e linhas divisórias.

O que este script faz:
1. Apaga o fundo quadriculado (região clara ligada à borda de cada painel) e limpa a franja branca.
2. Separa os quadros de cada painel (colunas vazias entre eles).
3. Acha o "pé" de cada quadro: o fundo do corpo verde e o centro dele — é o ponto que fica no chão.
4. Monta um atlas em alta definição (3x o tamanho do jogo) para cada manto da loja
   (o manto acrescenta um enfeite na cabeça: diadema, elmo ou coroa).
5. Liga cada quadro de cada animação do jogo a um quadro da arte, respeitando os quadros em que
   o golpe acerta (a lógica de combate não muda).
6. Refaz as folhas pequenas (knight_espadao*.png), usadas pelo rastro, pela loja e pelos testes.

Saídas: assets/characters/slime_art*.png, scripts/data/slime_art.gd e assets/characters/knight_espadao*.png
"""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

ROOT = os.path.join(os.path.dirname(__file__), '..')
# Três folhas do Slime Guerreiro DE PERFIL (olhando para a direita), fundo branco,
# uma animação por linha. Cada linha: (nome do painel, quadros).
SHEETS = [
    ('slime_perfil_1.png', [('parado', 3), ('correr', 7), ('leve', 6), ('dano', 2), ('derrotado', 6)]),
    ('slime_perfil_2.png', [('pular', 4), ('esquiva', 4), ('pesado', 6), ('combo', 6), ('carregado', 5)]),
    ('slime_perfil_3.png', [('cima', 4), ('impacto', 5), ('investida', 4), ('redemoinho', 6), ('colossal', 5)]),
]
HD = 3                 # o atlas é 3x maior que o jogo (fica nítido no celular)
BODY_W = 30.0          # largura do corpo do slime no jogo (unidades do jogo)

# Cada animação do jogo: quadro da arte para cada quadro-chave (a lógica conta quadros-chave).
# Os golpes caem nos quadros-chave ativos de weapons_data.gd / espadao.gd.
KEYMAP = {
    'idle': [('parado', i) for i in (0, 0, 1, 1, 2, 2, 1, 1)],
    'run': [('correr', i) for i in (0, 1, 2, 3, 4, 5, 6, 6)],
    'run_start': [('correr', 0), ('correr', 1), ('correr', 2)],
    'run_stop': [('correr', 6), ('parado', 0), ('parado', 0)],
    'jump': [('pular', 0), ('pular', 1)],
    'fall': [('pular', 2), ('pular', 2)],
    'land': [('pular', 3), ('parado', 0), ('parado', 0)],
    'hurt': [('dano', 0), ('dano', 1), ('dano', 1)],
    'death': [('derrotado', i) for i in (0, 1, 2, 3, 4, 5, 5, 5)],
    'interact': [('parado', 1), ('parado', 2), ('parado', 2), ('parado', 0)],
    'use_item': [('parado', 0), ('pular', 0), ('pular', 1), ('pular', 3), ('parado', 0)],
    'climb': [('pular', 1), ('pular', 2), ('pular', 1), ('pular', 2)],
    'atk1': [('leve', i) for i in (0, 1, 1, 2, 3, 4, 5)],          # acerta nos quadros-chave 3-4
    'atk2': [('combo', i) for i in (0, 1, 1, 2, 2, 3, 3)],         # acerta nos 2-3
    'atk3': [('combo', i) for i in (3, 3, 4, 4, 4, 5, 5, 5)],      # acerta nos 3-4
    'heavy': [('pesado', i) for i in (0, 1, 2, 3, 4, 4, 5, 5, 5)],  # pancada nos 4-5
    'counter': [('investida', 0), ('investida', 1), ('investida', 1), ('investida', 2), ('investida', 3), ('parado', 0)],
    'uppercut': [('cima', i) for i in (0, 0, 1, 2, 2, 3, 3)],      # acerta nos 2-3
    'charge': [('carregado', 0), ('carregado', 0), ('carregado', 1), ('carregado', 2)],
    'charge_rel': [('carregado', i) for i in (2, 3, 3, 3, 4, 4, 4)],
    'ab1': [('impacto', i) for i in (0, 0, 1, 1, 2, 3, 3, 4, 4)],  # pancada no quadro-chave 4
    'ab2': [('investida', i) for i in (0, 0, 1, 1, 1, 2, 2, 3, 3, 3)],
    'ab3': [('redemoinho', i) for i in (0, 1, 2, 3, 4, 1, 2, 3, 4, 5)],
    'ab4': [('colossal', i) for i in (0, 0, 1, 1, 2, 2, 2, 3, 3, 3, 3, 4, 4, 4)],
    'dodge': [('esquiva', i) for i in (0, 1, 1, 2, 2, 3, 3)],
}

# Cada espadão da loja pinta a lâmina e a guarda de uma cor (o slime continua igual).
ARMORS = {'': None, '_bronze': 'bronze', '_negra': 'negra', '_real': 'real'}


# ------------------------------------------------------------------ recorte
def background(c):
    mn, mx = c.min(2), c.max(2)
    bg = (mn >= 232) & (mx - mn <= 12)
    lab, _ = ndimage.label(bg)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    return np.isin(lab, list(border))


def runs_of(cols, gap=6):
    runs, s = [], None
    for x, v in enumerate(cols):
        if v and s is None:
            s = x
        if not v and s is not None:
            runs.append([s, x])
            s = None
    if s is not None:
        runs.append([s, len(cols)])
    merged = []
    for r in runs:
        if merged and r[0] - merged[-1][1] < gap:
            merged[-1][1] = r[1]
        else:
            merged.append(r)
    return merged


def cut_panel(im, x0, x1, y0, y1, n):
    c = im[y0 + 30:y1 - 3, x0 + 3:x1 - 3].astype(int)
    fg = ~background(c)
    fg = ndimage.binary_opening(fg, iterations=1)
    lab, k = ndimage.label(fg, structure=np.ones((3, 3)))
    sizes = ndimage.sum(fg, lab, range(1, k + 1))
    keep = np.isin(lab, [i + 1 for i in range(k) if sizes[i] > 6])
    fg = fg & keep
    big = fg & np.isin(lab, [i + 1 for i in range(k) if sizes[i] > 150])
    runs = runs_of(big.any(0))
    # quadros grudados: divide o mais largo no vale de menor densidade
    dens = big.sum(0)
    while len(runs) < n:
        i = int(np.argmax([r[1] - r[0] for r in runs]))
        a, b = runs[i]
        mid = (a + b) // 2
        lo, hi = a + (b - a) // 4, b - (b - a) // 4
        cut = lo + int(np.argmin(dens[lo:hi]))
        runs[i:i + 1] = [[a, cut], [cut, b]]
    # quadro = colunas do pedaço grande, mais os respingos pequenos mais perto dele
    centers = [(r[0] + r[1]) / 2 for r in runs]
    owner = np.full(fg.shape, -1)
    lab2, k2 = ndimage.label(fg, structure=np.ones((3, 3)))
    for comp in range(1, k2 + 1):
        ys, xs = np.where(lab2 == comp)
        # pedaço grande que atravessa dois quadros: corta pela coluna de divisão
        for j, r in enumerate(runs):
            sel = (xs >= r[0] - 4) & (xs < r[1] + 4)
            if sel.any():
                pass
        cx = xs.mean()
        owner[ys, xs] = int(np.argmin([abs(cx - m) for m in centers]))
    frames = []
    for j, r in enumerate(runs):
        mask = (owner == j)
        # pedaços que passam muito do limite do quadro (efeitos colados) ficam cortados na divisa
        lim_a = runs[j - 1][1] if j > 0 else 0
        lim_b = runs[j + 1][0] if j + 1 < len(runs) else mask.shape[1]
        mask[:, :lim_a] = False
        mask[:, lim_b:] = False
        rgba = np.dstack([c, np.where(mask, 255, 0)]).astype(np.uint8)
        frames.append(Image.fromarray(rgba, 'RGBA'))
    return frames


def defringe(img):
    """Tira a franja branca da borda (resto do fundo branco) e suaviza o contorno."""
    a = np.asarray(img).astype(np.float32)
    al = a[..., 3] > 0
    # gotinhas soltas em volta do slime (pareciam um "olho" do lado): pedaços pequenos
    # separados do corpo saem; rastros grandes dos golpes ficam
    solid = a[..., 3] > 100
    lab, k = ndimage.label(solid)
    if k > 1:
        sizes = ndimage.sum(solid, lab, range(1, k + 1))
        keep = np.isin(lab, [i + 1 for i, sz in enumerate(sizes) if sz >= sizes.max() * 0.06])
        al = al & ndimage.binary_dilation(keep, iterations=2)
        a[..., 3] = np.where(al, a[..., 3], 0)
    inner = ndimage.binary_erosion(al, iterations=2)
    edge = al & ~inner
    white = np.clip((a[..., :3].min(2) - 170) / 70.0, 0, 1)
    alpha = np.where(edge, 255 * (1 - white * 0.95), a[..., 3])
    alpha = np.where(al, alpha, 0)
    out = np.dstack([a[..., :3], alpha]).astype(np.uint8)
    im = Image.fromarray(out, 'RGBA')
    bb = im.getbbox()
    return im.crop(bb) if bb else im


def body_anchor(img):
    """Pé do slime: o fundo do corpo verde (sem efeitos claros) e o centro da parte de baixo dele."""
    a = np.asarray(img).astype(int)
    r, g, b, al = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
    green = (al > 128) & (g > r + 15) & (g > b + 40) & (g < 225) & (r + g + b < 560)
    if green.sum() < 50:
        green = al > 128
    lab, k = ndimage.label(green)
    if k > 1:
        sizes = ndimage.sum(green, lab, range(1, k + 1))
        green = lab == (int(np.argmax(sizes)) + 1)
    ys, xs = np.where(green)
    bottom = ys.max()
    h = bottom - ys.min()
    band = green[max(0, int(bottom - h * 0.35)):bottom + 1]
    bx = np.where(band.any(0))[0]
    return (bx.min() + bx.max()) / 2.0, float(bottom), float(bx.max() - bx.min())


# ------------------------------------------------------------------ enfeites dos mantos
def headgear(img, anchor, kind, scale):
    if kind is None:
        return img
    a = np.asarray(img).astype(int)
    r, g, b, al = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
    green = (al > 128) & (g > r + 15) & (g > b + 40) & (g < 225)
    if green.sum() < 50:
        return img
    lab, k = ndimage.label(green)
    sizes = ndimage.sum(green, lab, range(1, k + 1))
    green = lab == (int(np.argmax(sizes)) + 1)
    ys, xs = np.where(green)
    top = ys.min()
    cx = xs[ys < top + 4].mean()
    im = img.copy()
    d = ImageDraw.Draw(im)
    s = scale * 1.4
    if kind == 'crown':
        base = top + 2 * s
        d.polygon([(cx - 6 * s, base), (cx + 6 * s, base), (cx + 6 * s, base - 2.5 * s), (cx - 6 * s, base - 2.5 * s)], fill=(218, 168, 67))
        for kx in (-5, 0, 5):
            d.polygon([(cx + (kx - 2) * s, base - 2.5 * s), (cx + (kx + 2) * s, base - 2.5 * s), (cx + kx * s, base - 6.5 * s)], fill=(236, 190, 80))
            d.ellipse([cx + kx * s - s, base - 7.5 * s, cx + kx * s + s, base - 5.5 * s], fill=(255, 230, 150))
        d.ellipse([cx - 1.2 * s, base - 2.2 * s, cx + 1.2 * s, base - 0.2 * s], fill=(224, 48, 80))
        d.line([(cx - 6 * s, base), (cx + 6 * s, base)], fill=(120, 80, 20), width=max(1, int(s)))
    elif kind == 'circlet':
        base = top + 5 * s
        d.line([(cx - 9 * s, base + s), (cx + 9 * s, base - s)], fill=(160, 110, 30), width=max(2, int(1.6 * s)))
        d.line([(cx - 9 * s, base), (cx + 9 * s, base - 2 * s)], fill=(230, 180, 60), width=max(1, int(s)))
        d.ellipse([cx - 2 * s, base - 3.5 * s, cx + 2 * s, base + 0.5 * s], fill=(255, 106, 42))
        d.ellipse([cx - 1 * s, base - 3 * s, cx, base - 2 * s], fill=(255, 240, 160))
    elif kind == 'helm':
        h = 9 * s
        sel = green & (np.arange(green.shape[0])[:, None] < top + h)
        helm = np.zeros_like(a)
        helm[..., :3] = (58, 62, 76)
        shade = np.clip(1.0 - (xs.mean() - np.arange(green.shape[1])[None, :]) * 0.0, 0, 1)
        helm[..., 3] = np.where(sel, 255, 0)
        hl = Image.fromarray(helm.astype(np.uint8), 'RGBA')
        im.alpha_composite(hl)
        d = ImageDraw.Draw(im)
        d.line([(cx - 14 * s, top + h), (cx + 14 * s, top + h)], fill=(20, 21, 26), width=max(1, int(s)))
        d.polygon([(cx, top - 5 * s), (cx + 2.5 * s, top + s), (cx - 2.5 * s, top + s)], fill=(98, 255, 160))
        del shade
    return im


# cores de cada espadão: (escuro, médio, claro) da lâmina e da guarda
SWORDS = {
    'bronze': {'blade': [(70, 34, 12), (196, 112, 44), (255, 214, 150)], 'guard': [(90, 40, 12), (214, 120, 50), (255, 200, 120)]},
    'negra': {'blade': [(12, 8, 22), (70, 36, 120), (190, 140, 255)], 'guard': [(20, 40, 30), (60, 150, 100), (170, 255, 200)]},
    'real': {'blade': [(60, 74, 104), (190, 206, 230), (255, 255, 255)], 'guard': [(120, 80, 10), (236, 186, 60), (255, 240, 170)]},
}


def _ramp(lum, cols):
    c = np.array(cols, dtype=float)
    l = np.clip(lum, 0, 1)[..., None]
    lo = c[0] + (c[1] - c[0]) * np.clip(l * 2, 0, 1)
    hi = c[1] + (c[2] - c[1]) * np.clip(l * 2 - 1, 0, 1)
    return np.where(l < 0.5, lo, hi)


def paint_sword(img, kind):
    """Pinta o espadão (lâmina cinza-escura e guarda dourada) com as cores do espadão da loja.
    Os olhos (pretos e brancos, cercados pelo corpo verde) ficam como estão."""
    if kind is None:
        return img
    a = np.asarray(img).astype(float)
    rgb, al = a[..., :3], a[..., 3]
    mx, mn = rgb.max(2), rgb.min(2)
    sat = mx - mn
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    green = (al > 60) & (g > r + 12) & (g > b + 25)
    body = ndimage.binary_fill_holes(ndimage.binary_closing(green, iterations=2))
    grey = (al > 30) & (sat < 38) & ~body
    gold = (al > 30) & (r > g + 8) & (g > b + 15) & ~green & ~body
    # só pedaços grandes de cinza (a lâmina), não respingos
    lab, k = ndimage.label(grey)
    if k:
        sz = ndimage.sum(grey, lab, range(1, k + 1))
        grey = np.isin(lab, [i + 1 for i, v in enumerate(sz) if v > 40])
    lum = (0.3 * r + 0.59 * g + 0.11 * b) / 255.0
    pal = SWORDS[kind]
    out = rgb.copy()
    out[grey] = _ramp(lum[grey] * 1.25, pal['blade'])
    out[gold] = _ramp(lum[gold], pal['guard'])
    return Image.fromarray(np.dstack([np.clip(out, 0, 255), al]).astype(np.uint8), 'RGBA')


# ------------------------------------------------------------------ montagem
def shelf_pack(sizes, width=2048, pad=2):
    x = y = row_h = 0
    rects = []
    for (w, h) in sizes:
        if x + w + pad > width:
            x = 0
            y += row_h + pad
            row_h = 0
        rects.append((x, y))
        x += w + pad
        row_h = max(row_h, h)
    return rects, y + row_h


def _sem_letras(path):
    """Apaga os nomes das animações (letras pretas soltas, longe de qualquer cor)."""
    im = np.asarray(Image.open(path).convert('RGB')).astype(int)
    mx, mn = im.max(2), im.min(2)
    dark = mx < 110
    colour = (mx - mn) > 60
    near_colour = ndimage.binary_dilation(colour, iterations=4)
    lab, k = ndimage.label(ndimage.binary_dilation(dark, iterations=2))
    hit = set(np.unique(lab[near_colour & (lab > 0)]))
    letters = (lab > 0) & ~np.isin(lab, list(hit))
    letters = ndimage.binary_dilation(letters, iterations=2)
    out = im.copy()
    out[letters] = 255
    tmp = os.path.join('/tmp', 'limpo_' + os.path.basename(path))
    Image.fromarray(out.astype(np.uint8)).save(tmp)
    return tmp


def portrait(f):
    """Retrato do HUD (78x78 = 3x de 26x26): o rosto do slime de perfil numa moldura."""
    a = np.asarray(f)
    ax, ay, bw = body_anchor(f)
    # o rosto fica na parte da frente (direita) do corpo
    x1 = int(min(f.width, ax + bw * 0.52))
    x0 = int(max(0, x1 - bw * 0.62))
    y1 = int(ay + 2)
    y0 = int(max(0, y1 - bw * 0.62))
    face = f.crop((x0, y0, x1, y1))
    S = 78
    out = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(out)
    d.rounded_rectangle([0, 0, S - 1, S - 1], radius=10, fill=(16, 22, 28, 255), outline=(218, 168, 67, 255), width=4)
    d.rounded_rectangle([6, 6, S - 7, S - 7], radius=7, fill=(30, 52, 66, 255))
    fw = S - 10
    fh = int(face.height * fw / face.width)
    face = face.resize((fw, fh), Image.LANCZOS)
    inner = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    inner.alpha_composite(face, (5, S - 6 - fh))
    mask = Image.new('L', (S, S), 0)
    ImageDraw.Draw(mask).rounded_rectangle([6, 6, S - 7, S - 7], radius=7, fill=255)
    inner.putalpha(Image.fromarray(np.minimum(np.asarray(inner)[..., 3], np.asarray(mask))))
    out.alpha_composite(inner)
    out.save(os.path.join(ROOT, 'assets', 'ui', 'slime_portrait_hd.png'))


def main():
    sys.path.insert(0, os.path.dirname(__file__))
    from import_enemy_art import cut_sheet   # mesmo recorte das folhas dos inimigos
    art = {}   # painel -> lista de quadros
    PANELS = []
    for fname, rows in SHEETS:
        clean = _sem_letras(os.path.join(ROOT, 'assets', 'source', fname))
        cut, _ = cut_sheet(clean, [n for _, n in rows])
        for (name, n), frs in zip(rows, cut):
            art[name] = [defringe(f) for f in frs]
            PANELS.append((name, n))
            print(name, len(art[name]))
    # escala: o corpo parado tem BODY_W unidades de largura no jogo
    _, _, w0 = body_anchor(art['parado'][0])
    k = BODY_W * HD / w0
    print('escala', round(k, 3), 'largura do corpo na arte', w0)
    order = [(p, i) for p, n in PANELS for i in range(len(art[p]))]
    index = {key: j for j, key in enumerate(order)}
    meta = json.load(open(os.path.join(ROOT, 'assets', 'characters', 'knight_espadao.json')))
    game_anims = meta['anims']
    SUB = meta['sub']
    # quadro da arte para cada quadro do jogo
    amap = {}
    for an, info in game_anims.items():
        keys = KEYMAP[an]
        nf = info['frames']
        nk = len(keys)
        amap[an] = [index[keys[min(nk - 1, f // SUB)]] for f in range(nf)]
    frames_out = {}
    for suffix, kind in ARMORS.items():
        scaled, anchors = [], []
        for (p, i) in order:
            f = art[p][i]
            ax, ay, _ = body_anchor(f)
            fw, fh = max(1, round(f.width * k)), max(1, round(f.height * k))
            fs = f.resize((fw, fh), Image.LANCZOS)
            fs = paint_sword(fs, kind)
            scaled.append(fs)
            anchors.append((ax * k, ay * k))
        rects, total_h = shelf_pack([s.size for s in scaled])
        H = 1
        while H < total_h:
            H *= 2
        atlas = Image.new('RGBA', (2048, H), (0, 0, 0, 0))
        rows = []
        for s, (x, y), (ax, ay) in zip(scaled, rects, anchors):
            atlas.alpha_composite(s, (x, y))
            rows.append([x, y, s.width, s.height, round(ax, 1), round(ay, 1)])
        atlas.save(os.path.join(ROOT, 'assets', 'characters', f'slime_art{suffix}.png'))
        frames_out[suffix] = rows
        print('atlas', suffix or '(andarilho)', atlas.size)
        # folha pequena (rastro, loja, título): mesmo layout de quadros do jogo
        FW, FH = meta['frame_w'], meta['frame_h']
        OX, OY = meta['origin']
        WRAP = meta['wrap']
        total = sum(v['frames'] for v in game_anims.values())
        sheet = Image.new('RGBA', (WRAP * FW, ((total + WRAP - 1) // WRAP) * FH), (0, 0, 0, 0))
        small = {}
        for an, info in game_anims.items():
            for f in range(info['frames']):
                j = amap[an][f]
                if j not in small:
                    s = scaled[j]
                    small[j] = (s.resize((max(1, s.width // HD), max(1, s.height // HD)), Image.LANCZOS), anchors[j])
                img, (ax, ay) = small[j]
                idx = info['start'] + f
                cell = Image.new('RGBA', (FW, FH), (0, 0, 0, 0))
                cell.alpha_composite(img, (int(round(OX - ax / HD)), int(round(OY - ay / HD))) if True else (0, 0))
                sheet.alpha_composite(cell, ((idx % WRAP) * FW, (idx // WRAP) * FH))
        sheet.save(os.path.join(ROOT, 'assets', 'characters', f'knight_espadao{suffix}.png'))
    lines = ['# ARQUIVO GERADO por tools/import_slime_art.py — não editar à mão.',
             '# Arte do Slime Guerreiro (feita pelo Léo): retângulo de cada quadro no atlas',
             '# [x, y, largura, altura, pé_x, pé_y] e, para cada animação do jogo, o quadro da arte usado.',
             'extends RefCounted', '',
             'const HD = %d' % HD, '',
             'const FRAMES = ' + json.dumps(frames_out), '',
             'const MAP = ' + json.dumps(amap, separators=(',', ':')), '']
    open(os.path.join(ROOT, 'scripts', 'data', 'slime_art.gd'), 'w').write('\n'.join(lines))
    portrait(art['parado'][0])
    print('ok', len(order), 'quadros da arte')


if __name__ == '__main__':
    main()
