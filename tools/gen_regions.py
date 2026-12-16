"""Arte das regiões 2 a 6: paletas, decoração própria e camadas de parallax de cada região.
Usa o mesmo renderizador de tiles da Vila (gen_level.py) com paletas e estilos diferentes."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import gen_level as GL
from pixel import *

ROOT = os.path.join(os.path.dirname(__file__), '..')
BG = os.path.join(ROOT, 'assets', 'backgrounds')

PALS = {
    'floresta': dict(GL.VILA, stone_l='#7d8a6c', stone_m='#5c6a50', stone_d='#3d4a36', stone_dd='#26301f', mortar='#2f3a28',
                     grass_l='#9ed05a', grass_m='#5e9a3a', grass_d='#365e22', dirt_l='#5e4a34', dirt_m='#3f3224', dirt_d='#2a2118',
                     plaster_l='#5a4632', plaster_m='#463626', plaster_d='#2e2318', beam='#241a12', window='#b0f070', window_d='#4a8a30',
                     cave_l='#1e2a1c', cave_m='#162014', cave_d='#0e160c'),
    'minas': dict(GL.VILA, stone_l='#6e6a7a', stone_m='#4e4a5a', stone_d='#34303e', stone_dd='#201d28', mortar='#2a2632',
                  grass_l='#6e6a7a', grass_m='#4e4a5a', grass_d='#34303e', dirt_l='#4a4256', dirt_m='#332d3e', dirt_d='#221e2a',
                  plaster_l='#4a3a2a', plaster_m='#38291c', plaster_d='#241a12', beam='#1a120c', window='#7ae0ff', window_d='#2a6a9a',
                  cave_l='#231f2c', cave_m='#1a1722', cave_d='#110f17'),
    'fortaleza': dict(GL.VILA, stone_l='#8a8fa0', stone_m='#636878', stone_d='#43475a', stone_dd='#2a2d3a', mortar='#33364a',
                      grass_l='#8a8fa0', grass_m='#636878', grass_d='#43475a', dirt_l='#4c4f60', dirt_m='#363948', dirt_d='#242632',
                      plaster_l='#4a4d62', plaster_m='#3a3c50', plaster_d='#282a3a', beam='#1e2030', window='#ffcf6a', window_d='#a0602a',
                      cave_l='#202230', cave_m='#181a26', cave_d='#10121a'),
    'terras': dict(GL.VILA, stone_l='#8c7c72', stone_m='#66574f', stone_d='#463a35', stone_dd='#2c2422', mortar='#3a302c',
                   grass_l='#a8a09a', grass_m='#7e7670', grass_d='#56504c', dirt_l='#5a4a42', dirt_m='#3e332e', dirt_d='#2a2220',
                   plaster_l='#4e3e38', plaster_m='#3c2e2a', plaster_d='#281e1c', beam='#1a1210', window='#ff7a3a', window_d='#a03a1a',
                   cave_l='#2a201e', cave_m='#201816', cave_d='#160f0e'),
    'santuario': dict(GL.VILA, stone_l='#b8b0d0', stone_m='#8a80a8', stone_d='#5e5680', stone_dd='#3a3456', mortar='#4a4268',
                      grass_l='#d0c0ff', grass_m='#a090d8', grass_d='#6a5aa0', dirt_l='#4e4670', dirt_m='#383256', dirt_d='#26213c',
                      plaster_l='#cfc6e6', plaster_m='#a89ec8', plaster_d='#7a70a0', beam='#5a5080', window='#ffe9a0', window_d='#d8a040',
                      cave_l='#2a2440', cave_m='#201b34', cave_d='#161226'),
}


# ------------------------------------------------------------ paredes de fundo
def wall_bark(img, x0, y0, pal, ch, rng, top_open, left_open, right_open):
    c = {k: hexc(v) for k, v in pal.items()}
    rect(img, x0, y0, x0 + 15, y0 + 15, c['plaster_m'])
    for k in range(4):
        xx = x0 + k * 4 + int(rng.integers(0, 2))
        line(img, (xx, y0), (xx + int(rng.integers(-1, 2)), y0 + 15), c['plaster_d'])
        line(img, (xx + 1, y0), (xx + 1, y0 + 15), c['plaster_l'] if k % 2 else c['plaster_m'])
    if ch == 'v':  # musgo luminoso
        for _ in range(5):
            px(img, x0 + rng.integers(2, 14), y0 + rng.integers(2, 14), c['window'])
    if left_open:
        line(img, (x0, y0), (x0, y0 + 15), c['beam'])
    if right_open:
        line(img, (x0 + 15, y0), (x0 + 15, y0 + 15), c['beam'])


def wall_brick(img, x0, y0, pal, ch, rng, top_open, left_open, right_open):
    c = {k: hexc(v) for k, v in pal.items()}
    rect(img, x0, y0, x0 + 15, y0 + 15, c['plaster_d'])
    for r in range(4):
        off = 0 if r % 2 == 0 else 4
        for b in range(-4, 16, 8):
            xa = x0 + max(0, b + off)
            xb = x0 + min(15, b + off + 6)
            if xb > xa:
                rect(img, xa, y0 + r * 4, xb, y0 + r * 4 + 2, c['plaster_m'] if rng.random() < 0.8 else c['plaster_l'])
    if ch == 'v':  # janela em arco
        rect(img, x0 + 4, y0 + 5, x0 + 11, y0 + 15, c['beam'])
        ellipse(img, x0 + 7.5, y0 + 5, 3.5, 3, c['beam'])
        rect(img, x0 + 5, y0 + 6, x0 + 10, y0 + 15, c['window_d'])
        rect(img, x0 + 5, y0 + 6, x0 + 10, y0 + 9, c['window'])
    if left_open:
        line(img, (x0, y0), (x0, y0 + 15), c['beam'])
    if right_open:
        line(img, (x0 + 15, y0), (x0 + 15, y0 + 15), c['beam'])


def wall_marble(img, x0, y0, pal, ch, rng, top_open, left_open, right_open):
    c = {k: hexc(v) for k, v in pal.items()}
    rect(img, x0, y0, x0 + 15, y0 + 15, c['plaster_m'])
    # caneluras de coluna
    for xx in (2, 6, 10, 14):
        line(img, (x0 + xx, y0), (x0 + xx, y0 + 15), c['plaster_d'])
        line(img, (x0 + xx - 1, y0), (x0 + xx - 1, y0 + 15), c['plaster_l'])
    if ch == 'v':  # runa brilhante
        ellipse(img, x0 + 7.5, y0 + 7.5, 3.5, 3.5, c['window'])
        ellipse(img, x0 + 7.5, y0 + 7.5, 1.5, 1.5, c['plaster_m'])
    if left_open:
        line(img, (x0, y0), (x0, y0 + 15), c['beam'])
    if right_open:
        line(img, (x0 + 15, y0), (x0 + 15, y0 + 15), c['beam'])


GL.WALL_HOOKS.update({'bark': wall_bark, 'brick': wall_brick, 'marble': wall_marble})


# ------------------------------------------------------------ decoração
def _place(img, small, x0, y0):
    img.alpha_composite(outline(small), (int(x0 + 8 - small.width / 2), int(y0 + 16 - small.height)))


def deco_mushroom(img, x0, y0, pal, rng):
    s = new(16, 14)
    for (cx, h, r, col) in [(5, 7, 3.5, '#d0503a'), (11, 5, 2.5, '#e8a04a')]:
        rect(s, cx - 0.5, 13 - h, cx + 0.5, 12, hexc('#e8dcc0'))
        ellipse(s, cx, 13 - h, r, r * 0.6, hexc(col))
        px(s, cx - 1, 12 - h, hexc('#fff0d0'))
    _place(img, s, x0, y0)


def deco_fern(img, x0, y0, pal, rng):
    s = new(20, 14)
    col = hexc(pal['grass_m'])
    for k in range(5):
        a = -60 + k * 30
        line(s, (10, 13), (10 + math.sin(math.radians(a)) * 9, 13 - math.cos(math.radians(a)) * 10), col)
        line(s, (10, 13), (10 + math.sin(math.radians(a)) * 6, 13 - math.cos(math.radians(a)) * 7), hexc(pal['grass_l']))
    _place(img, s, x0, y0)


def deco_crystal(img, x0, y0, pal, rng):
    s = new(16, 16)
    for (cx, h, w) in [(5, 9, 2.5), (9, 13, 3), (12, 7, 2)]:
        poly(s, [(cx - w, 15), (cx, 15 - h), (cx + w, 15)], hexc('#5ab8e8'))
        line(s, (cx, 15 - h), (cx - w + 1, 15), hexc('#c8f4ff'))
    _place(img, s, x0, y0)


def deco_banner(img, x0, y0, pal, rng):
    m, x, y = GL.CTX['m'], GL.CTX['x'], GL.CTX['y']
    wall_behind = any(0 <= yy < len(m) and 0 <= xx < len(m[0]) and m[yy][xx] in 'wv#'
                      for xx in (x - 1, x, x + 1) for yy in (y, y + 1))
    if not wall_behind:
        # sem parede: o estandarte fica preso num mastro de madeira que vai até o chão
        yy = y + 1
        while yy < len(m) and m[yy][x] not in '#=':
            yy += 1
        c = {k: hexc(v) for k, v in pal.items()}
        rect(img, x0 + 6, y0 - 4, x0 + 8, yy * 16 - 1, c['wood_d'])
        line(img, (x0 + 6, y0 - 4), (x0 + 6, yy * 16 - 1), c['wood_m'])
        rect(img, x0 + 1, y0 - 3, x0 + 14, y0 - 1, c['wood_m'])
        ellipse(img, x0 + 7, y0 - 6, 2, 2, c['iron_l'])
    s = new(14, 26)
    rect(s, 0, 0, 13, 1, hexc('#3a2a20'))
    poly(s, [(2, 2), (11, 2), (11, 22), (6.5, 18), (2, 24)], hexc('#6a1e28'))
    ellipse(s, 6.5, 9, 2.5, 2.5, hexc('#c09a4a'))
    for k in range(4):
        px(s, 3 + k * 2, 20 + (k % 2) * 2, (0, 0, 0, 0))
    img.alpha_composite(outline(s), (x0 + 1, y0))


def deco_bones(img, x0, y0, pal, rng):
    s = new(18, 8)
    bone = hexc('#d8cfb8')
    ellipse(s, 4, 4, 3, 2.5, bone)
    px(s, 3, 4, hexc('#3a3030'))
    px(s, 5, 4, hexc('#3a3030'))
    line(s, (8, 6), (16, 5), bone, 2)
    line(s, (10, 7), (15, 3), bone, 1)
    _place(img, s, x0, y0)


def deco_stump(img, x0, y0, pal, rng):
    s = new(22, 30)
    col = hexc(pal['plaster_m'])
    poly(s, [(7, 29), (8, 10), (6, 4), (10, 8), (12, 1), (13, 9), (15, 29)], col)
    line(s, (11, 12), (18, 6), col, 2)
    line(s, (9, 16), (3, 11), col, 1)
    line(s, (9, 12), (10, 28), hexc(pal['plaster_l']))
    _place(img, s, x0, y0)


GL.DECOR_HOOKS.update({'m': deco_mushroom, 'g': deco_fern, 'o': deco_crystal, 'n': deco_banner, 'u': deco_bones, 'a': deco_stump})


# ------------------------------------------------------------ parallax
def gradient_sky(cols, W=512, H=288):
    bayer = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0
    a = np.zeros((H, W, 4), dtype=np.uint8)
    cc = [hexc(c) for c in cols]
    yy = np.arange(H)[:, None]
    t = np.minimum(0.999, (yy / (H * 0.9))) * (len(cc) - 1)
    i = t.astype(int)
    f = t - i
    thr = np.tile(bayer, (H // 4 + 1, W // 4 + 1))[:H, :W]
    choose = f > thr
    for k in range(len(cc) - 1):
        m0 = (i == k) & ~choose
        m1 = (i == k) & choose
        a[np.broadcast_to(m0, (H, W))] = cc[k]
        a[np.broadcast_to(m1, (H, W))] = cc[k + 1]
    return Image.fromarray(a)


def ridge(img, base, amp, freqs, col, rng, W=512, H=288, step=4, jitter=3):
    pts = [(0, H)]
    for x in range(0, W + 1, step):
        y = base + sum(a * math.sin(x / W * 2 * math.pi * f + p) for a, f, p in zip(amp, freqs, [0.3, 1.1, 2.0, 0.7])) + rng.integers(-jitter, jitter + 1)
        pts.append((x, y))
    pts.append((W, H))
    poly(img, pts, hexc(col))


def fog_layer(col, rng, W=512):
    fog = new(W, 64)
    rgb = hexc(col)[:3]
    for k in range(18):
        cx = rng.integers(0, W)
        for dx in (-W, 0, W):
            ellipse(fog, cx + dx, rng.integers(28, 48), rng.integers(30, 70), rng.integers(6, 12), rgb + (26,))
    return fog


def save_bg(region, sky, far, mid, fog):
    os.makedirs(BG, exist_ok=True)
    sky.save(os.path.join(BG, f'{region}_sky.png'))
    far.save(os.path.join(BG, f'{region}_far.png'))
    mid.save(os.path.join(BG, f'{region}_mid.png'))
    fog.save(os.path.join(BG, f'{region}_fog.png'))


def bg_floresta():
    rng = noise_rng(21)
    sky = gradient_sky(['#0e2a2a', '#1a4a40', '#3a7a5a', '#8ac08a', '#d8f0b0'])
    # raios de luz
    for k in range(5):
        x = 60 + k * 100
        poly(sky, [(x, 0), (x + 18, 0), (x + 70, 288), (x + 40, 288)], (255, 255, 210, 22))
    far = new(512, 288)
    for k in range(7):
        x = k * 76 + rng.integers(-10, 10)
        w = rng.integers(26, 40)
        rect(far, x, 40, x + w, 288, hexc('#1c3a30'))
        for j in range(5):
            ellipse(far, x + w / 2 + rng.integers(-40, 40), 40 + rng.integers(-30, 20), rng.integers(30, 55), rng.integers(14, 24), hexc('#1c3a30'))
    ridge(far, 230, [8, 4], [3, 7], '#1c3a30', rng)
    mid = new(512, 288)
    ridge(mid, 236, [6, 5, 3], [4, 9, 15], '#10241c', rng)
    for k in range(6):
        x = k * 90 + rng.integers(0, 30)
        rect(mid, x, 160, x + 18, 288, hexc('#10241c'))
        for j in range(4):
            ellipse(mid, x + 9 + rng.integers(-30, 30), 160 + rng.integers(-20, 10), rng.integers(20, 34), rng.integers(10, 16), hexc('#10241c'))
    # arco de ruína coberto de raízes
    for i in range(30):
        a = i / 29 * math.pi
        rect(mid, 300 - math.cos(a) * 30, 200 - math.sin(a) * 24, 300 - math.cos(a) * 30 + 4, 200 - math.sin(a) * 24 + 5, hexc('#10241c'))
    save_bg('floresta', sky, far, mid, fog_layer('#c8f0d0', rng))


def bg_minas():
    rng = noise_rng(31)
    sky = gradient_sky(['#08070c', '#120f1a', '#1a1626', '#221c30', '#2a2238'])
    for k in range(40):
        px(sky, rng.integers(0, 512), rng.integers(0, 288), (110, 210, 255, int(rng.integers(80, 200))))
    far = new(512, 288)
    for k in range(18):
        x = rng.integers(0, 512)
        h = rng.integers(30, 110)
        poly(far, [(x - 10, 0), (x, h), (x + 10, 0)], hexc('#1a1624'))
        poly(far, [(x + 20, 288), (x + 28, 288 - h * 0.8), (x + 36, 288)], hexc('#1a1624'))
    rect(far, 0, 0, 512, 16, hexc('#1a1624'))
    mid = new(512, 288)
    for k in range(5):
        x = k * 110 + 20
        rect(mid, x, 120, x + 6, 288, hexc('#2a1c12'))
        rect(mid, x + 60, 120, x + 66, 288, hexc('#2a1c12'))
        rect(mid, x - 4, 116, x + 70, 124, hexc('#2a1c12'))
        ellipse(mid, x + 33, 132, 3, 4, hexc('#ffb040'))
    for k in range(3):
        ellipse(mid, rng.integers(0, 512), rng.integers(200, 260), 6, 3, hexc('#3ad0ff'))
    save_bg('minas', sky, far, mid, fog_layer('#a090b0', rng))


def bg_fortaleza():
    rng = noise_rng(41)
    sky = gradient_sky(['#06081a', '#0e1430', '#1c2650', '#34406e', '#5a5a80'])
    for k in range(80):
        px(sky, rng.integers(0, 512), rng.integers(0, 180), (230, 230, 255, int(rng.integers(90, 255))))
    ellipse(sky, 400, 70, 20, 20, hexc('#e8ecff'))
    ellipse(sky, 406, 66, 17, 17, hexc('#34406e'))
    for k in range(7):
        cx, cy = rng.integers(0, 512), rng.integers(80, 180)
        for j in range(4):
            ellipse(sky, (cx + j * 16) % 512, cy, rng.integers(14, 26), rng.integers(3, 6), hexc('#26305a'))
    far = new(512, 288)
    ridge(far, 220, [10, 5], [2, 6], '#161c38', rng)
    for k in range(5):
        x = k * 104 + 10
        h = rng.integers(60, 120)
        rect(far, x, 220 - h, x + 26, 288, hexc('#161c38'))
        for j in range(0, 26, 7):
            rect(far, x + j, 214 - h, x + j + 4, 220 - h, hexc('#161c38'))
        rect(far, x + 26, 190, x + 104, 288, hexc('#161c38'))
        for j in range(26, 104, 9):
            rect(far, x + j, 184, x + j + 5, 190, hexc('#161c38'))
        rect(far, x + 10, 230 - h, x + 13, 236 - h, hexc('#ffcf6a'))
    mid = new(512, 288)
    ridge(mid, 240, [4, 3], [5, 11], '#0c1024', rng)
    for k in range(4):
        x = k * 130 + 40
        rect(mid, x, 200, x + 40, 288, hexc('#0c1024'))
        for j in range(0, 40, 8):
            rect(mid, x + j, 194, x + j + 5, 200, hexc('#0c1024'))
        poly(mid, [(x + 40, 200), (x + 56, 214), (x + 40, 230)], (0, 0, 0, 0))
    save_bg('fortaleza', sky, far, mid, fog_layer('#9aa4d0', rng))


def bg_terras():
    rng = noise_rng(51)
    sky = gradient_sky(['#2a1a18', '#4a2a22', '#7a4632', '#a8704a', '#c8a070'])
    ellipse(sky, 150, 150, 26, 26, hexc('#ffb070'))
    ellipse(sky, 150, 150, 20, 20, hexc('#ffd0a0'))
    for k in range(8):
        cx, cy = rng.integers(0, 512), rng.integers(40, 180)
        for j in range(5):
            ellipse(sky, (cx + j * 18) % 512, cy, rng.integers(16, 30), rng.integers(4, 8), hexc('#5a3a32'))
    far = new(512, 288)
    pts = [(0, 288)]
    for x in range(0, 513, 16):
        pts.append((x, 170 + (rng.integers(0, 50) if x % 32 == 0 else rng.integers(30, 70))))
    pts.append((512, 288))
    poly(far, pts, hexc('#3a2622'))
    mid = new(512, 288)
    ridge(mid, 238, [5, 3], [4, 9], '#1e1412', rng)
    for k in range(7):
        x = rng.integers(0, 512)
        base = 236
        line(mid, (x, base), (x + 2, base - 50), hexc('#1e1412'), 3)
        for b in range(5):
            by = base - 18 - b * 7
            line(mid, (x + 1, by), (x + 1 + (10 - b) * (1 if b % 2 else -1), by - 8), hexc('#1e1412'), 1)
    save_bg('terras', sky, far, mid, fog_layer('#c0a8a0', rng))


def bg_santuario():
    rng = noise_rng(61)
    sky = gradient_sky(['#0a0618', '#1a0e36', '#36205e', '#5a3488', '#8a5ab0'])
    for k in range(120):
        px(sky, rng.integers(0, 512), rng.integers(0, 288), (255, 240, 255, int(rng.integers(80, 255))))
    # anel do sol partido
    for i in range(140):
        a = i / 140 * 2 * math.pi
        if 0.6 < a < 1.1:
            continue
        x, y = 256 + math.cos(a) * 70, 120 + math.sin(a) * 70
        ellipse(sky, x, y, 3, 3, hexc('#ffe9a0'))
    ellipse(sky, 256, 120, 40, 40, hexc('#ffd060'))
    ellipse(sky, 256, 120, 30, 30, hexc('#fff2c0'))
    poly(sky, [(256, 80), (262, 120), (256, 160), (250, 120)], hexc('#36205e'))
    far = new(512, 288)
    for k in range(5):
        x = k * 105 + rng.integers(0, 30)
        y = rng.integers(150, 200)
        poly(far, [(x, y), (x + 60, y), (x + 50, y + 18), (x + 10, y + 18)], hexc('#2a1a48'))
        for j in range(3):
            rect(far, x + 8 + j * 18, y - 30, x + 14 + j * 18, y, hexc('#2a1a48'))
        rect(far, x + 4, y - 34, x + 56, y - 30, hexc('#2a1a48'))
    mid = new(512, 288)
    ridge(mid, 246, [4, 2], [3, 8], '#160e2a', rng)
    for k in range(6):
        x = k * 88 + 20
        h = rng.integers(40, 90)
        rect(mid, x, 246 - h, x + 12, 288, hexc('#160e2a'))
        rect(mid, x - 3, 246 - h, x + 15, 250 - h, hexc('#160e2a'))
    save_bg('santuario', sky, far, mid, fog_layer('#d8c0ff', rng))


if __name__ == '__main__':
    GL.render_region('floresta', PALS['floresta'], seed=11, wall_style='bark')
    GL.render_region('minas', PALS['minas'], seed=12, cave_all=True, wall_style='brick')
    GL.render_region('fortaleza', PALS['fortaleza'], seed=13, wall_style='brick')
    GL.render_region('terras', PALS['terras'], seed=14, wall_style='brick')
    GL.render_region('santuario', PALS['santuario'], seed=15, wall_style='marble')
    GL.render_region('arena', PALS['fortaleza'], seed=16, wall_style='brick')
    bg_floresta()
    bg_minas()
    bg_fortaleza()
    bg_terras()
    bg_santuario()
    # a arena usa o céu e as montanhas da Fortaleza
    import shutil
    for f in os.listdir(os.path.join(ROOT, 'assets', 'backgrounds')):
        if f.startswith('fortaleza_'):
            shutil.copy(os.path.join(ROOT, 'assets', 'backgrounds', f),
                        os.path.join(ROOT, 'assets', 'backgrounds', f.replace('fortaleza_', 'arena_')))
    print('regions ok')
