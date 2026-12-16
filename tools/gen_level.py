"""Desenha a arte das fases a partir dos mapas ASCII feitos à mão.

Para cada região gera:
  assets/tilesets/<regiao>_front.png  (terreno sólido, plataformas, escadas, espinhos)
  assets/tilesets/<regiao>_back.png   (paredes de casas, fundo de caverna, decoração)
  assets/tilesets/<regiao>_secret.png (paredes falsas que somem quando o jogador entra)
  assets/backgrounds/<regiao>_sky/far/mid.png (camadas de parallax)
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from pixel import *
import numpy as np

ROOT = os.path.join(os.path.dirname(__file__), '..')
T = 16

VILA = dict(
    stone_l='#8d8378', stone_m='#6b6259', stone_d='#4a433d', stone_dd='#2f2a27', mortar='#3a3430',
    grass_l='#8fa25a', grass_m='#617a3c', grass_d='#3f5428', dirt_l='#6e5640', dirt_m='#4e3d2e', dirt_d='#33281f',
    wood_l='#a57a4c', wood_m='#7a5636', wood_d='#4e3622', iron_l='#b9b9c4', iron_m='#73737f', iron_d='#3f3f48',
    plaster_l='#5c4e4a', plaster_m='#463b39', plaster_d='#30282a', beam='#2e2220', window='#f2b04a', window_d='#b8642c',
    cave_l='#2b2430', cave_m='#211b26', cave_d='#17121b',
)


def load_map(name):
    rows = open(os.path.join(ROOT, 'data', 'levels', name + '.txt')).read().rstrip('\n').split('\n')
    w = max(len(r) for r in rows)
    return [r.ljust(w) for r in rows]


SOLID = set('#G')  # G (portão) é desenhado pelo jogo, mas conta como fechado p/ autotile


def is_solid(m, x, y):
    if y < 0:
        return False
    if y >= len(m):
        return True
    if x < 0 or x >= len(m[0]):
        return True
    return m[y][x] in '#'


def draw_stone_tile(img, x0, y0, pal, rng, top, left, right, below_open, depth):
    c = {k: hexc(v) for k, v in pal.items()}
    if depth >= 3:
        # terra profunda com pedras
        rect(img, x0, y0, x0 + 15, y0 + 15, c['dirt_d'])
        for _ in range(3):
            rx, ry = rng.integers(1, 14), rng.integers(1, 14)
            ellipse(img, x0 + rx, y0 + ry, rng.integers(1, 3), 1, c['stone_dd'])
        if rng.random() < 0.3:
            px(img, x0 + rng.integers(0, 16), y0 + rng.integers(0, 16), c['dirt_m'])
        return
    if depth >= 1:
        base = c['dirt_m']
        rect(img, x0, y0, x0 + 15, y0 + 15, base)
        for _ in range(4):
            rx, ry = rng.integers(0, 15), rng.integers(0, 15)
            px(img, x0 + rx, y0 + ry, c['dirt_l'] if rng.random() < 0.5 else c['dirt_d'])
        if rng.random() < 0.5:
            ellipse(img, x0 + rng.integers(3, 12), y0 + rng.integers(3, 12), 2, 1.5, c['stone_d'])
        return
    # blocos de pedra (superfície)
    rect(img, x0, y0, x0 + 15, y0 + 15, c['mortar'])
    rows = [(0, 7), (8, 15)]
    for ri, (ya, yb) in enumerate(rows):
        off = 0 if (ri + (x0 // 16)) % 2 == 0 else 8
        for bx in range(-8, 16, 8):
            xa, xb = x0 + max(0, bx + off), x0 + min(15, bx + off + 7)
            if xb <= xa:
                continue
            shade = [c['stone_m'], c['stone_m'], c['stone_l'], c['stone_d']][rng.integers(0, 4)]
            rect(img, xa, y0 + ya, xb - 1, y0 + yb - 1, shade)
            line(img, (xa, y0 + ya), (xb - 1, y0 + ya), c['stone_l'] if shade != c['stone_l'] else hexc('#a39a8e'))
            if rng.random() < 0.25:
                px(img, xa + rng.integers(1, 5), y0 + ya + rng.integers(2, 6), c['stone_d'])
    if top:
        # grama por cima
        rect(img, x0, y0, x0 + 15, y0 + 2, c['grass_m'])
        rect(img, x0, y0, x0 + 15, y0, c['grass_l'])
        for i in range(16):
            h = rng.integers(0, 4)
            if h > 1:
                line(img, (x0 + i, y0 - h + 1), (x0 + i, y0), c['grass_m'] if i % 3 else c['grass_l'])
            if rng.random() < 0.35:
                px(img, x0 + i, y0 + 3, c['grass_d'])
    if left:
        line(img, (x0, y0), (x0, y0 + 15), c['stone_dd'])
    if right:
        line(img, (x0 + 15, y0), (x0 + 15, y0 + 15), c['stone_dd'])
    if below_open:
        line(img, (x0, y0 + 15), (x0 + 15, y0 + 15), c['stone_dd'])
        for i in range(0, 16, 3):
            if rng.random() < 0.5:
                line(img, (x0 + i, y0 + 15), (x0 + i, y0 + 15 + rng.integers(1, 4)), c['grass_d'])


def draw_platform(img, x0, y0, pal, left_end, right_end):
    c = {k: hexc(v) for k, v in pal.items()}
    rect(img, x0, y0, x0 + 15, y0 + 4, c['wood_m'])
    line(img, (x0, y0), (x0 + 15, y0), c['wood_l'])
    line(img, (x0, y0 + 4), (x0 + 15, y0 + 4), c['wood_d'])
    px(img, x0 + 3, y0 + 2, c['wood_d'])
    px(img, x0 + 11, y0 + 2, c['wood_d'])
    line(img, (x0 + 7, y0 + 1), (x0 + 7, y0 + 3), c['wood_d'])
    if left_end:
        limb(img, (x0 + 3, y0 + 5), (x0 + 1, y0 + 11), 2, 2, c['wood_d'])
    if right_end:
        limb(img, (x0 + 12, y0 + 5), (x0 + 14, y0 + 11), 2, 2, c['wood_d'])


def draw_ladder(img, x0, y0, pal):
    c = {k: hexc(v) for k, v in pal.items()}
    rect(img, x0 + 2, y0, x0 + 3, y0 + 15, c['wood_m'])
    rect(img, x0 + 12, y0, x0 + 13, y0 + 15, c['wood_m'])
    line(img, (x0 + 2, y0), (x0 + 2, y0 + 15), c['wood_l'])
    for yy in (2, 7, 12):
        rect(img, x0 + 2, y0 + yy, x0 + 13, y0 + yy + 1, c['wood_l'])
        line(img, (x0 + 2, y0 + yy + 1), (x0 + 13, y0 + yy + 1), c['wood_d'])


def draw_spikes(img, x0, y0, pal):
    c = {k: hexc(v) for k, v in pal.items()}
    rect(img, x0, y0 + 13, x0 + 15, y0 + 15, c['iron_d'])
    for i in range(4):
        bx = x0 + i * 4
        poly(img, [(bx, y0 + 14), (bx + 2, y0 + 5 + (i % 2) * 2), (bx + 3, y0 + 14)], c['iron_m'])
        line(img, (bx + 2, y0 + 5 + (i % 2) * 2), (bx + 1, y0 + 13), c['iron_l'])
        px(img, bx + 2, y0 + 5 + (i % 2) * 2, hexc('#9a3030'))


def draw_bgwall(img, x0, y0, pal, ch, rng, top_open, left_open, right_open):
    c = {k: hexc(v) for k, v in pal.items()}
    rect(img, x0, y0, x0 + 15, y0 + 15, c['plaster_m'])
    for _ in range(3):
        px(img, x0 + rng.integers(0, 16), y0 + rng.integers(0, 16), c['plaster_l'] if rng.random() < 0.5 else c['plaster_d'])
    # enxaimel (vigas de madeira)
    if (x0 // 16) % 4 == 0:
        rect(img, x0, y0, x0 + 1, y0 + 15, c['beam'])
    if (y0 // 16) % 3 == 0:
        rect(img, x0, y0, x0 + 15, y0 + 1, c['beam'])
    if ch == 'v':
        rect(img, x0 + 3, y0 + 3, x0 + 12, y0 + 13, c['beam'])
        rect(img, x0 + 4, y0 + 4, x0 + 11, y0 + 12, c['window_d'])
        rect(img, x0 + 4, y0 + 4, x0 + 11, y0 + 8, c['window'])
        line(img, (x0 + 7, y0 + 4), (x0 + 7, y0 + 12), c['beam'])
        line(img, (x0 + 4, y0 + 8), (x0 + 11, y0 + 8), c['beam'])
    if top_open:
        # telhado quebrado/irregular
        for i in range(16):
            if rng.random() < 0.4:
                px(img, x0 + i, y0, (0, 0, 0, 0))
    if left_open:
        line(img, (x0, y0), (x0, y0 + 15), c['beam'])
    if right_open:
        line(img, (x0 + 15, y0), (x0 + 15, y0 + 15), c['beam'])


def draw_cave_bg(img, x0, y0, pal, rng):
    c = {k: hexc(v) for k, v in pal.items()}
    rect(img, x0, y0, x0 + 15, y0 + 15, c['cave_m'])
    for _ in range(2):
        ellipse(img, x0 + rng.integers(2, 14), y0 + rng.integers(2, 14), rng.integers(2, 4), rng.integers(1, 3), c['cave_l'])
    for _ in range(3):
        px(img, x0 + rng.integers(0, 16), y0 + rng.integers(0, 16), c['cave_d'])


def draw_barrel(img, x0, y0, pal):
    c = {k: hexc(v) for k, v in pal.items()}
    img2 = new(16, 16)
    ellipse(img2, 7.5, 8.5, 6, 7, c['wood_m'])
    rect(img2, 2, 4, 13, 14, c['wood_m'])
    line(img2, (4, 3), (4, 15), c['wood_l'])
    line(img2, (9, 3), (9, 15), c['wood_d'])
    rect(img2, 2, 5, 13, 5, c['iron_m'])
    rect(img2, 2, 12, 13, 12, c['iron_m'])
    img2 = outline(img2)
    img.alpha_composite(img2, (x0, y0 + 1))


def draw_crate(img, x0, y0, pal):
    c = {k: hexc(v) for k, v in pal.items()}
    img2 = new(16, 16)
    rect(img2, 1, 3, 14, 15, c['wood_m'])
    rect(img2, 1, 3, 14, 4, c['wood_l'])
    line(img2, (1, 3), (14, 15), c['wood_d'], 2)
    rect(img2, 1, 3, 2, 15, c['wood_d'])
    rect(img2, 13, 3, 14, 15, c['wood_d'])
    img2 = outline(img2)
    img.alpha_composite(img2, (x0, y0))


def draw_fence(img, x0, y0, pal):
    c = {k: hexc(v) for k, v in pal.items()}
    img2 = new(32, 16)
    for xx in (2, 12, 22, 29):
        rect(img2, xx, 4 + (xx % 3), xx + 1, 15, c['wood_m'])
    line(img2, (1, 7), (30, 8), c['wood_l'], 1)
    line(img2, (1, 11), (22, 12), c['wood_d'], 1)
    img2 = outline(img2)
    img.alpha_composite(img2, (x0 - 8, y0))


def draw_rubble(img, x0, y0, pal, rng):
    c = {k: hexc(v) for k, v in pal.items()}
    img2 = new(24, 16)
    for _ in range(6):
        cx, cy = rng.integers(3, 21), rng.integers(10, 15)
        ellipse(img2, cx, cy, rng.integers(1, 4), rng.integers(1, 3), [c['stone_m'], c['stone_l'], c['stone_d']][rng.integers(0, 3)])
    img2 = outline(img2)
    img.alpha_composite(img2, (x0 - 4, y0 + 1))


def draw_torch_pole(img, x0, y0, m, x, y, pal):
    """Poste de madeira do chão até a tocha (a chama é animada no jogo)."""
    c = {k: hexc(v) for k, v in pal.items()}
    yy = y + 1
    while yy < len(m) and m[yy][x] not in '#=':
        yy += 1
    bottom = yy * T
    if m[y][x] in 'wv' or (y < len(m) and m[min(y, len(m) - 1)][x] in 'wv'):
        # arandela na parede
        rect(img, x0 + 6, y0 + 9, x0 + 9, y0 + 11, c['iron_d'])
        return
    rect(img, x0 + 7, y0 + 8, x0 + 8, bottom - 1, c['wood_d'])
    line(img, (x0 + 7, y0 + 8), (x0 + 7, bottom - 1), c['wood_m'])
    rect(img, x0 + 5, y0 + 7, x0 + 10, y0 + 9, c['iron_m'])
    rect(img, x0 + 6, bottom - 2, x0 + 9, bottom - 1, c['stone_d'])


DECOR_HOOKS = {}
CTX = {}  # mapa e posição da decoração sendo desenhada (para saber se há parede atrás)
WALL_HOOKS = {}


def render_region(name, pal, seed=7, cave_all=False, wall_style='house'):
    m = load_map(name)
    H, W = len(m), len(m[0])
    rng = noise_rng(seed)
    front = new(W * T, H * T)
    back = new(W * T, H * T)
    secret = new(W * T, H * T)
    # profundidade de cada célula sólida (distância até a superfície acima)
    depth = np.zeros((H, W), dtype=int)
    for x in range(W):
        d = 0
        for y in range(H):
            if m[y][x] in '#z':
                depth[y, x] = d
                d += 1
            else:
                d = 0
    # fundo de caverna: células vazias com sólido acima em algum ponto próximo e abaixo da linha do chão
    for y in range(H):
        for x in range(W):
            ch = m[y][x]
            if ch in 'wv':
                fn = WALL_HOOKS.get(wall_style, draw_bgwall)
                fn(back, x * T, y * T, pal, ch, rng, y > 0 and m[y - 1][x] not in 'wv#',
                   x > 0 and m[y][x - 1] not in 'wv', x < W - 1 and m[y][x + 1] not in 'wv')
            elif (cave_all or y >= 24) and ch != '#':
                draw_cave_bg(back, x * T, y * T, pal, rng)
    for y in range(H):
        for x in range(W):
            ch = m[y][x]
            x0, y0 = x * T, y * T
            if ch == '#':
                top = y == 0 or m[y - 1][x] not in '#z'
                left = x > 0 and m[y][x - 1] not in '#zG'
                right = x < W - 1 and m[y][x + 1] not in '#zG'
                below = y < H - 1 and m[y + 1][x] not in '#z'
                draw_stone_tile(front, x0, y0, pal, rng, top, left, right, below, depth[y, x] if not (left or right or below) else min(depth[y, x], 0))
            elif ch == 'z':
                draw_stone_tile(secret, x0, y0, pal, rng, False, False, False, False, 0)
            elif ch == '=':
                draw_platform(front, x0, y0, pal, x == 0 or m[y][x - 1] != '=', x == W - 1 or m[y][x + 1] != '=')
            elif ch == 'H':
                draw_ladder(back, x0, y0, pal)
            elif ch == '^':
                draw_spikes(front, x0, y0, pal)
            elif ch == 'b':
                draw_barrel(back, x0, y0, pal)
            elif ch == 'c':
                draw_crate(back, x0, y0, pal)
            elif ch == 'f':
                draw_fence(back, x0, y0, pal)
            elif ch == 'r':
                draw_rubble(back, x0, y0, pal, rng)
            elif ch == 't':
                draw_torch_pole(back, x0, y0, m, x, y, pal)
            elif ch in DECOR_HOOKS:
                CTX.update(m=m, x=x, y=y)
                DECOR_HOOKS[ch](back, x0, y0, pal, rng)
    out = os.path.join(ROOT, 'assets', 'tilesets')
    os.makedirs(out, exist_ok=True)
    front.save(os.path.join(out, f'{name}_front.png'))
    back.save(os.path.join(out, f'{name}_back.png'))
    secret.save(os.path.join(out, f'{name}_secret.png'))
    print(name, front.size)


# ------------------------------------------------------------ parallax
def vila_backgrounds():
    out = os.path.join(ROOT, 'assets', 'backgrounds')
    os.makedirs(out, exist_ok=True)
    W, Hh = 512, 288
    rng = noise_rng(3)
    # céu ao entardecer com bandas (dithering ordenado entre cores)
    sky = new(W, Hh)
    cols = [hexc('#1d1630'), hexc('#3a2347'), hexc('#6b3350'), hexc('#a84f4e'), hexc('#e08a52'), hexc('#f2c06a')]
    bayer = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0
    a = np.zeros((Hh, W, 4), dtype=np.uint8)
    for y in range(Hh):
        t = min(0.999, (y / (Hh * 0.85)) ** 1.3) * (len(cols) - 1)
        i = int(t)
        f = t - i
        for x in range(W):
            c = cols[i + 1] if f > bayer[y % 4, x % 4] else cols[i]
            a[y, x] = c
    sky = Image.fromarray(a)
    ellipse(sky, 360, 205, 22, 22, hexc('#ffd98a'))
    ellipse(sky, 360, 205, 17, 17, hexc('#fff0c0'))
    # nuvens em faixas
    for k in range(9):
        cx, cy = rng.integers(0, W), rng.integers(40, 170)
        col = hexc('#7a3e5a') if cy < 110 else hexc('#c46a5a')
        for j in range(5):
            ellipse(sky, (cx + j * 14) % W, cy + rng.integers(-2, 3), rng.integers(10, 22), rng.integers(2, 5), col)
    sky.save(os.path.join(out, 'vila_sky.png'))
    # montanhas distantes + silhueta da Fortaleza Caída
    far = new(W, Hh)
    pts = [(0, Hh)]
    for x in range(0, W + 1, 8):
        y = 170 + 25 * math.sin(x / W * 2 * math.pi * 2) + 12 * math.sin(x / W * 2 * math.pi * 5 + 1) + rng.integers(-3, 4)
        pts.append((x, y))
    pts.append((W, Hh))
    poly(far, pts, hexc('#4a2e4f'))
    # fortaleza no pico
    fx = 120
    rect(far, fx, 120, fx + 40, 160, hexc('#3b2442'))
    rect(far, fx - 8, 100, fx + 2, 160, hexc('#3b2442'))
    rect(far, fx + 34, 92, fx + 46, 160, hexc('#3b2442'))
    for i in range(0, 40, 6):
        rect(far, fx + i, 116, fx + i + 3, 120, hexc('#3b2442'))
    poly(far, [(fx + 34, 92), (fx + 40, 80), (fx + 46, 92)], hexc('#3b2442'))
    px(far, fx + 40, 104, hexc('#e05a8a'))
    px(far, fx + 41, 104, hexc('#e05a8a'))
    far.save(os.path.join(out, 'vila_far.png'))
    # colinas com casas arruinadas e árvores secas
    mid = new(W, Hh)
    pts = [(0, Hh)]
    for x in range(0, W + 1, 4):
        y = 215 + 10 * math.sin(x / W * 2 * math.pi * 3) + 6 * math.sin(x / W * 2 * math.pi * 7)
        pts.append((x, y))
    pts.append((W, Hh))
    poly(mid, pts, hexc('#2c1f30'))
    for hx in (40, 150, 300, 420):
        base = 215 + 10 * math.sin(hx / W * 2 * math.pi * 3) + 6 * math.sin(hx / W * 2 * math.pi * 7)
        w0 = rng.integers(20, 34)
        h0 = rng.integers(18, 28)
        rect(mid, hx, base - h0, hx + w0, base + 4, hexc('#2c1f30'))
        poly(mid, [(hx - 3, base - h0), (hx + w0 // 2, base - h0 - 14), (hx + w0 + 3, base - h0)], hexc('#2c1f30'))
        # buraco no telhado
        poly(mid, [(hx + w0 // 2 + 2, base - h0 - 8), (hx + w0 // 2 + 8, base - h0 - 3), (hx + w0 // 2 + 3, base - h0 - 2)], (0, 0, 0, 0))
        if rng.random() < 0.7:
            rect(mid, hx + 5, base - h0 + 6, hx + 8, base - h0 + 10, hexc('#d88a40'))
    for tx in (95, 230, 260, 370, 480):
        base = 215 + 10 * math.sin(tx / W * 2 * math.pi * 3) + 6 * math.sin(tx / W * 2 * math.pi * 7)
        line(mid, (tx, base), (tx + 2, base - 40), hexc('#2c1f30'), 3)
        for b in range(4):
            by = base - 15 - b * 7
            line(mid, (tx + 1, by), (tx + 1 + (8 - b) * (1 if b % 2 else -1), by - 6), hexc('#2c1f30'), 1)
    mid.save(os.path.join(out, 'vila_mid.png'))
    # névoa
    fog = new(W, 64)
    for k in range(18):
        cx = rng.integers(0, W)
        for dx in (-W, 0, W):
            ellipse(fog, cx + dx, rng.integers(28, 48), rng.integers(30, 70), rng.integers(6, 12), (220, 190, 200, 28))
    fog.save(os.path.join(out, 'vila_fog.png'))
    print('bg ok')


if __name__ == '__main__':
    render_region('vila', VILA)
    vila_backgrounds()
