"""Floresta dos Antigos refeita no estilo da arte de referência do Léo (16/12/2026):
céu claro com nuvens, penhascos distantes com cachoeiras, copa e cipós pendurados, raios de luz,
pedras cobertas de musgo e cipós caindo das bordas. Também gera a cachoeira animada, o fragmento
de luz (missão), a fadinha companheira e a planta que cospe sementes.

Roda depois de gen_regions.py, gen_props.py e gen_slime.py (acrescenta entradas em data/sprites.json).
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageFilter

sys.path.insert(0, os.path.dirname(__file__))
from pixel import new, poly, rect, ellipse, line, px, hexc, mix, noise_rng, outline, limb  # noqa: E402
from anim import render_fn, hold, polish  # noqa: E402
from gen_enemies2 import save as save_sheet, fade_out  # noqa: E402

ROOT = os.path.join(os.path.dirname(__file__), '..')
BG = os.path.join(ROOT, 'assets', 'backgrounds')
BW, BH = 512, 288
T = 16


def wrap_draw(fn, x, *a, **k):
    """Desenha em x e x±BW para o fundo repetir sem emenda."""
    for dx in (-BW, 0, BW):
        fn(x + dx, *a, **k)


def vgrad(cols, w, h, stops=None):
    arr = np.zeros((h, w, 4), np.uint8)
    cs = [np.array(hexc(c), np.float32) for c in cols]
    n = len(cs) - 1
    for y in range(h):
        t = y / (h - 1) * n
        i = min(n - 1, int(t))
        u = t - i
        arr[y, :] = (cs[i] * (1 - u) + cs[i + 1] * u).astype(np.uint8)
    return Image.fromarray(arr, 'RGBA')


def dither_band(img, y0, y1, col, density, rng):
    """Faixa pontilhada (névoa/brilho) com transparência."""
    for y in range(y0, y1):
        k = density * (1 - abs((y - (y0 + y1) / 2) / max(1, (y1 - y0) / 2)))
        for x in range(BW):
            if rng.random() < k:
                px(img, x, y, col)


# ------------------------------------------------------------------ céu
def sky_layer():
    rng = noise_rng(101)
    img = vgrad(['#123a4e', '#21607c', '#4b97b4', '#94d0de', '#d4f0ee', '#e8f8f2'], BW, BH)
    # nuvens lilases/brancas (montinhos)
    def cloud(x, y, s, base, light):
        for k in range(7):
            cx = x + (k - 3) * 9 * s + rng.integers(-3, 4)
            cy = y - abs(k - 3) * -2 * s - (3 - abs(k - 3)) * 4 * s
            r = (10 - abs(k - 3) * 1.6) * s
            ellipse(img, cx, cy, r * 1.3, r, base)
            ellipse(img, cx - r * 0.3, cy - r * 0.35, r * 0.9, r * 0.6, light)
    for (x, y, s) in ((40, 150, 1.4), (170, 120, 1.0), (300, 160, 1.6), (430, 130, 1.1), (250, 90, 0.7)):
        for dx in (-BW, 0, BW):
            cloud(x + dx, y, s, (176, 196, 226, 255), (230, 240, 250, 255))
    # ilhas de pedra flutuando ao longe, com cachoeiras finas
    def island(x, y, w, h):
        poly(img, [(x - w, y), (x + w, y), (x + w * 0.6, y + h * 0.5), (x + w * 0.1, y + h), (x - w * 0.5, y + h * 0.6)], (92, 132, 150, 255))
        poly(img, [(x - w, y - 3), (x + w, y - 3), (x + w * 0.9, y + 2), (x - w * 0.9, y + 2)], (110, 160, 128, 255))
        for k in range(2):
            fx = x - w * 0.4 + k * w * 0.7
            line(img, (fx, y + 2), (fx, y + h * 2.4), (225, 245, 255, 200))
    for (x, y, w, h) in ((90, 70, 26, 26), (360, 52, 34, 30), (470, 96, 16, 18)):
        wrap_draw(lambda xx: island(xx, y, w, h), x)
    # raios de luz descendo na diagonal
    lay = new(BW, BH)
    for k in range(6):
        x = 30 + k * 86
        for dx in (-BW, 0, BW):
            poly(lay, [(x + dx, 0), (x + dx + 22, 0), (x + dx + 90, BH), (x + dx + 56, BH)], (255, 255, 230, 26))
    img.alpha_composite(lay)
    return img


# ------------------------------------------------------------------ penhascos com cachoeiras
def far_layer():
    rng = noise_rng(102)
    img = new(BW, BH)
    rock_d, rock_m, rock_l = (36, 74, 86, 255), (50, 98, 108, 255), (74, 128, 132, 255)
    moss, moss_l = (52, 112, 72, 255), (86, 150, 88, 255)
    water, water_l = (190, 232, 250, 255), (245, 252, 255, 255)
    cliffs = [(10, 66, 86), (130, 34, 64), (236, 88, 96), (352, 50, 74), (452, 78, 62)]
    for ci, (x, top, w) in enumerate(cliffs):
        crng = noise_rng(300 + ci)
        ledges = []
        for k in range(7):
            ua = crng.uniform(0.0, 0.5)
            ledges.append((top + 24 + crng.integers(0, 20) + k * (26 + crng.integers(0, 14)), ua, ua + crng.uniform(0.25, 0.5)))
        cracks = [crng.uniform(0.15, 0.85) for _ in range(3)]
        wfu = crng.uniform(0.3, 0.7)
        ww = 5 + crng.integers(0, 4)

        def draw_cliff(cx):
            x0 = int(cx - w / 2)
            for xx in range(x0, int(cx + w / 2)):
                u = (xx - x0) / w
                t = top + math.sin(u * 7 + ci) * 6 + abs(u - 0.5) * 18
                for yy in range(int(t), BH):
                    shade = 0.15 + 0.85 * u - 0.12 * math.sin(yy * 0.08 + u * 9)
                    col = rock_d if shade < 0.35 else (rock_m if shade < 0.75 else rock_l)
                    for c in cracks:
                        if abs(u - c - math.sin(yy * 0.05) * 0.03) < 0.012:
                            col = rock_d
                    for (lg, ua, ub) in ledges:
                        if ua <= u <= ub:
                            ly = lg + int(3 * math.sin(u * 11 + lg))
                            if yy == ly:
                                col = rock_l
                            elif yy == ly + 1:
                                col = rock_d
                    px(img, xx, yy, col)
                # musgo no topo e nos degraus
                if crng.random() < 0.9:
                    ellipse(img, xx, t, 2.5, 2, moss)
                    if (xx % 3) == 0:
                        px(img, xx, t - 1.5, moss_l)
            for (lg, ua, ub) in ledges:
                for k in range(3):
                    uu = crng.uniform(ua, ub)
                    mx = x0 + uu * w
                    ly = lg + int(3 * math.sin(uu * 11 + lg))
                    ellipse(img, mx, ly - 1, 3, 1.5, moss)
                    px(img, mx, ly - 2, moss_l)
            # cachoeira que desce do topo
            wx = x0 + wfu * w
            wt = top + 6
            rect(img, wx - ww / 2, wt, wx + ww / 2, BH, water)
            for k in range(int(wt), BH, 2):
                if crng.random() < 0.55:
                    px(img, wx - ww / 2 + crng.integers(0, ww + 1), k, water_l)
            line(img, (wx - ww / 2, wt), (wx - ww / 2, BH), water_l)
        wrap_draw(lambda xx: draw_cliff(xx), x)
    # névoa clara na base das cachoeiras
    mist = new(BW, BH)
    for y in range(200, BH):
        a = int(150 * (y - 200) / (BH - 200))
        rect(mist, 0, y, BW, y, (220, 244, 246, a))
    img.alpha_composite(mist)
    return img


# ------------------------------------------------------------------ copa e cipós (perto)
def mid_layer():
    rng = noise_rng(103)
    img = new(BW, BH)
    leaf_d, leaf_m, leaf_l = (14, 44, 34, 255), (26, 70, 44, 255), (52, 110, 58, 255)
    trunk_d, trunk_m = (22, 38, 32, 255), (36, 58, 44, 255)
    # troncos grandes
    for x in (60, 300):
        def trunk(cx):
            poly(img, [(cx - 16, BH), (cx - 12, 40), (cx + 12, 40), (cx + 18, BH)], trunk_m)
            poly(img, [(cx - 16, BH), (cx - 12, 40), (cx - 4, 40), (cx - 6, BH)], trunk_d)
            for k in range(8):
                yy = 60 + k * 28
                line(img, (cx - 6, yy), (cx + 8, yy + 6), trunk_d)
            # raízes
            poly(img, [(cx - 16, BH - 30), (cx - 34, BH), (cx - 10, BH)], trunk_m)
            poly(img, [(cx + 16, BH - 30), (cx + 36, BH), (cx + 12, BH)], trunk_d)
        wrap_draw(trunk, x)
    # copa no alto (moita contínua com bordas recortadas)
    for i in range(0, BW, 10):
        def canopy(cx):
            h = 34 + 10 * math.sin(cx * 0.05) + rng.integers(0, 8)
            ellipse(img, cx, h - 14, 16, 18, leaf_d)
            ellipse(img, cx + 3, h - 18, 12, 12, leaf_m)
            ellipse(img, cx + 5, h - 22, 6, 5, leaf_l)
        wrap_draw(canopy, i)
    rect(img, 0, 0, BW, 18, leaf_d)
    # cipós pendurados com folhinhas
    for k in range(14):
        x0 = rng.integers(0, BW)
        ln = rng.integers(60, 190)
        sw = rng.uniform(-6, 6)

        def vine(cx):
            prev = None
            for j in range(0, ln, 3):
                u = j / ln
                xx = cx + math.sin(u * 3.0) * sw
                yy = 30 + j
                if prev:
                    line(img, prev, (xx, yy), leaf_m)
                if j % 9 == 0:
                    side = 1 if (j // 9) % 2 else -1
                    ellipse(img, xx + side * 2.5, yy, 2.2, 1.3, leaf_l if j % 18 else leaf_m)
                prev = (xx, yy)
        wrap_draw(vine, x0)
    # moitas embaixo (silhueta)
    for i in range(0, BW, 18):
        def bush(cx):
            for k in range(4):
                ellipse(img, cx + (k - 1.5) * 8, BH - 6 - (k % 2) * 4, 9, 8, leaf_d)
            ellipse(img, cx, BH - 14, 6, 4, leaf_m)
        wrap_draw(bush, i + rng.integers(0, 6))
    return img


def fog_layer():
    rng = noise_rng(104)
    img = new(BW, 80)
    for k in range(10):
        x = rng.integers(0, BW)
        for dx in (-BW, 0, BW):
            ellipse(img, x + dx, 50 + rng.integers(-8, 8), rng.integers(50, 90), rng.integers(8, 14), (220, 246, 244, 46))
    return img


# ------------------------------------------------------------------ cachoeira animada e luz
def waterfall_tex():
    """Faixa de água de 28x64 que se repete na vertical (o jogo rola a textura para baixo)."""
    rng = noise_rng(105)
    img = new(28, 64)
    for y in range(64):
        for x in range(28):
            edge = min(x, 27 - x)
            if edge < 1:
                continue
            v = rng.random()
            if edge < 3:
                col = (150, 210, 236, 200)
            elif v < 0.12:
                col = (255, 255, 255, 235)
            elif v < 0.5:
                col = (196, 236, 252, 215)
            else:
                col = (156, 214, 240, 205)
            img.putpixel((x, y), col)
    # riscos verticais contínuos (dão a sensação de queda)
    for k in range(6):
        x = 3 + k * 4
        y0 = rng.integers(0, 64)
        for j in range(18):
            img.putpixel((x, (y0 + j) % 64), (255, 255, 255, 245))
    return img


def foam_frames(n=6, w=56, h=22):
    out = []
    for i in range(n):
        img = new(w, h)
        rng = noise_rng(200 + i)
        for k in range(16):
            x = w / 2 + rng.normal(0, 9)
            y = h - 4 - abs(rng.normal(0, 4)) - (i % 3)
            r = rng.uniform(2, 5)
            ellipse(img, x, y, r, r * 0.8, (240, 252, 255, 220))
        for k in range(8):
            x = w / 2 + rng.normal(0, 12)
            y = h - 8 - rng.uniform(0, 10)
            px(img, x, y, (255, 255, 255, 255))
        out.append(img)
    return out


def light_ray():
    img = new(48, 220)
    for y in range(220):
        a = int(40 * (1 - y / 220) + 8)
        x0 = 10 + y * 0.12
        rect(img, x0, y, x0 + 18 + y * 0.05, y, (255, 250, 210, a))
    return img.filter(ImageFilter.BoxBlur(2))


# ------------------------------------------------------------------ fragmento, fadinha e planta
def fragment_frames(n=8):
    out = []
    for i in range(n):
        img = new(16, 20)
        k = math.cos(i / n * 2 * math.pi)
        w = 2 + 3.5 * abs(k)
        cx, cy = 8, 10
        poly(img, [(cx, cy - 8), (cx + w, cy), (cx, cy + 8), (cx - w, cy)], (90, 190, 255, 255))
        poly(img, [(cx, cy - 8), (cx + w * (1 if k > 0 else 0.3), cy), (cx, cy)], (200, 240, 255, 255))
        px(img, cx, cy - 5, (255, 255, 255, 255))
        img = outline(img, (20, 40, 80, 255))
        out.append(img)
    return out


def fairy_frames(n=4):
    out = []
    for i in range(n):
        img = new(16, 16)
        flap = math.sin(i / n * 2 * math.pi)
        # asas
        for side in (-1, 1):
            poly(img, [(8, 8), (8 + side * (5 + 2 * flap), 3), (8 + side * 6, 8 + flap)], (200, 240, 255, 190))
            poly(img, [(8, 9), (8 + side * 4, 12 + flap), (8 + side * 2, 9)], (170, 225, 255, 170))
        ellipse(img, 8, 9, 2, 3, (255, 236, 190, 255))      # corpo
        ellipse(img, 8, 5, 2, 2, (255, 226, 200, 255))      # cabeça
        line(img, (6, 4), (10, 4), (255, 245, 170, 255))    # cabelo
        px(img, 8, 5, (60, 40, 40, 255))
        out.append(img)
    return out


def draw_plant(open_=0.0, swell=0.0, sway=0.0, hurt=False, t=0.0):
    """Bulbo verde pendurado por um cipó, com um olho e boca que cospe sementes."""
    W, H = 40, 56
    img = new(W, H)
    g_d, g_m, g_l = hexc('#1e5a28'), hexc('#3a9a3a'), hexc('#8ad860')
    if hurt:
        g_d, g_m, g_l = [mix(c, (255, 255, 255, 255), 0.5) for c in (g_d, g_m, g_l)]
    cx = 20 + sway * 2
    cy = 34 + sway * 0.5
    # cipó até o teto
    line(img, (20, 0), (cx, cy - 12), hexc('#2a5a20'), w=2)
    for k in range(3):
        ellipse(img, 20 + (cx - 20) * k / 3 + (2 if k % 2 else -2), 4 + k * 7, 2.5, 1.5, g_m)
    r = 10 + swell * 2
    ellipse(img, cx, cy, r, r * 0.95, g_m)
    ellipse(img, cx - 3, cy - 4, r * 0.55, r * 0.45, g_l)
    poly(img, [(cx - r, cy + 2), (cx - r - 4, cy + 8), (cx - r + 3, cy + 6)], g_d)   # folhas
    poly(img, [(cx + r, cy + 2), (cx + r + 4, cy + 8), (cx + r - 3, cy + 6)], g_d)
    # olho
    ellipse(img, cx + 3, cy - 2, 3.2, 3.2, (250, 250, 230, 255))
    ellipse(img, cx + 4, cy - 2, 1.6, 2, (30, 20, 20, 255))
    # boca
    if open_ > 0.2:
        ellipse(img, cx + 6, cy + 4, 2 + open_ * 2, 1 + open_ * 2.5, (60, 10, 20, 255))
    else:
        line(img, (cx + 3, cy + 5), (cx + 8, cy + 4), g_d)
    img = polish(img, outline_col=(10, 24, 12))
    return img


def plant_sheet():
    D = dict(open_=0.0, swell=0.0, sway=0.0, hurt=False, t=0.0)
    K = {
        'idle': [dict(D, sway=math.sin(i / 6 * 6.28)) for i in range(6)],
        'windup': [dict(D, swell=0.4, sway=-0.5), dict(D, swell=0.9, open_=0.3, sway=-0.8), dict(D, swell=1.0, open_=0.5, sway=-0.9)],
        'shoot': [dict(D, swell=0.2, open_=1.0, sway=0.8), dict(D, open_=0.6, sway=0.5), dict(D, open_=0.1)],
        'hurt': [dict(D, hurt=True, sway=1.0), dict(D, sway=0.5)],
        'death': [dict(D, hurt=True, swell=0.5), dict(D, swell=-0.6, open_=0.8), dict(D, swell=-1.2)],
    }
    A = {k: render_fn(draw_plant, v, k == 'idle') for k, v in K.items()}
    A['death'] += hold(fade_out(A['death'][-1], 4))
    save_sheet('enemies', 'planta', A, 40, 56, [20, 50], dict(idle=6, windup=8, shoot=12, hurt=12, death=8), ('idle',))


def seed_frames():
    out = []
    for i in range(4):
        img = new(10, 10)
        ellipse(img, 5, 5, 3, 2.5, hexc('#5a3a1a'))
        ellipse(img, 4, 4, 1.5, 1, hexc('#b08040'))
        out.append(outline(img.rotate(i * 90), (20, 12, 6, 255)))
    return out


# ------------------------------------------------------------------ musgo e cipós nas pedras
def moss_tileset():
    """Acrescenta musgo grosso nas bordas de cima e cipós caindo das bordas de baixo
    (pedras e plataformas) na folha da frente da Floresta já gerada por gen_regions.py."""
    path = os.path.join(ROOT, 'assets', 'tilesets', 'floresta_front.png')
    front = Image.open(path).convert('RGBA')
    rows = open(os.path.join(ROOT, 'data', 'levels', 'floresta.txt')).read().rstrip('\n').split('\n')
    Wm = max(len(r) for r in rows)
    rows = [r.ljust(Wm) for r in rows]
    Hm = len(rows)
    rng = noise_rng(107)
    m_d, m_m, m_l, m_h = hexc('#1e4a1e'), hexc('#3a7a2a'), hexc('#6aae3a'), hexc('#a8dc5a')
    vine_c, leaf_c = hexc('#2e6a26'), hexc('#5aa040')

    def solid(x, y):
        return 0 <= y < Hm and 0 <= x < Wm and rows[y][x] in '#='

    for y in range(Hm):
        for x in range(Wm):
            ch = rows[y][x]
            if ch not in '#=':
                continue
            x0, y0 = x * T, y * T
            # musgo em cima
            if y > 0 and rows[y - 1][x] not in '#z=':
                for k in range(T):
                    hh = 3 + int(2 * math.sin((x0 + k) * 0.7)) + (1 if rng.random() < 0.3 else 0)
                    for j in range(hh):
                        c = m_l if j == 0 else (m_m if j < hh - 1 else m_d)
                        front.putpixel((x0 + k, y0 + j), c)
                    if rng.random() < 0.18:
                        front.putpixel((x0 + k, y0), m_h)
                # musgo escorrendo pelas laterais
                for side, nx in ((-1, x - 1), (1, x + 1)):
                    if 0 <= nx < Wm and rows[y][nx] not in '#z=' and ch == '#':
                        xx = x0 if side < 0 else x0 + T - 1
                        for j in range(3 + rng.integers(0, 6)):
                            front.putpixel((xx, y0 + j), m_m)
            # cipós caindo da borda de baixo
            if y < Hm - 1 and rows[y + 1][x] == ' ' and rng.random() < (0.45 if ch == '=' else 0.35):
                vx = x0 + rng.integers(2, T - 2)
                ln = rng.integers(8, 30 if ch == '=' else 40)
                for j in range(ln):
                    yy = y0 + T + j
                    if yy >= Hm * T or solid(x, yy // T):
                        break
                    xx = vx + int(math.sin(j * 0.25) * 1.5)
                    front.putpixel((xx, yy), vine_c)
                    if j % 5 == 2:
                        sd = 1 if (j // 5) % 2 else -1
                        for q in range(2):
                            if 0 <= xx + sd * (q + 1) < Wm * T:
                                front.putpixel((xx + sd * (q + 1), yy), leaf_c)
    front.save(path)


# ------------------------------------------------------------------ main
def _save_strip(folder, name, frames, fps, loop):
    d = os.path.join(ROOT, 'assets', folder)
    os.makedirs(d, exist_ok=True)
    w, h = frames[0].size
    st = new(w * len(frames), h)
    for i, f in enumerate(frames):
        st.alpha_composite(f, (i * w, 0))
    st.save(os.path.join(d, name + '.png'))
    return f'{folder}/{name}', dict(w=w, h=h, frames=len(frames), fps=fps, loop=loop)


def main():
    sky_layer().save(os.path.join(BG, 'floresta_sky.png'))
    far_layer().save(os.path.join(BG, 'floresta_far.png'))
    mid_layer().save(os.path.join(BG, 'floresta_mid.png'))
    fog_layer().save(os.path.join(BG, 'floresta_fog.png'))
    meta_path = os.path.join(ROOT, 'data', 'sprites.json')
    meta = json.load(open(meta_path))
    for folder, name, frames, fps, loop in (
            ('props', 'waterfall', [waterfall_tex()], 1, True),
            ('props', 'waterfall_foam', foam_frames(), 12, True),
            ('effects', 'light_ray', [light_ray()], 1, True),
            ('props', 'fragment', fragment_frames(), 12, True),
            ('props', 'fada', fairy_frames(), 16, True),
            ('effects', 'seed', seed_frames(), 14, True)):
        k, m = _save_strip(folder, name, frames, fps, loop)
        meta[k] = m
    json.dump(meta, open(meta_path, 'w'), indent=1, ensure_ascii=False)
    plant_sheet()
    moss_tileset()
    print('floresta nova ok')


if __name__ == '__main__':
    main()
