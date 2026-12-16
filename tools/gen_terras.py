"""Terras Cinzentas refeitas (pedido do Léo, 16/12/2026): fundo novo em camadas largas (1024 px,
um sol só), vulcões com lava e fumaça ao longe, ruínas queimadas e árvores mortas mais perto,
névoa de cinzas, e na frente do cenário: cinza assentada no topo das pedras, rachaduras com brasa
e capim seco queimado.

Roda depois de build_maps.py e gen_regions.py (refaz a folha da frente com o mapa novo).
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(__file__))
import gen_level as GL  # noqa: E402
from gen_regions import PALS  # noqa: E402

ROOT = os.path.join(os.path.dirname(__file__), '..')
BG = os.path.join(ROOT, 'assets', 'backgrounds')
W, H = 1024, 288
rng = np.random.default_rng(2026)


def hexc(h, a=255):
    h = h.lstrip('#')
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def vgrad(stops):
    """stops: [(y, '#cor'), ...] -> imagem RGBA com degradê vertical."""
    arr = np.zeros((H, W, 4), np.float32)
    ys = [s[0] for s in stops]
    cs = [np.array(hexc(s[1]), np.float32) for s in stops]
    for y in range(H):
        if y <= ys[0]:
            c = cs[0]
        elif y >= ys[-1]:
            c = cs[-1]
        else:
            i = max(k for k in range(len(ys)) if ys[k] <= y)
            u = (y - ys[i]) / (ys[i + 1] - ys[i])
            c = cs[i] * (1 - u) + cs[i + 1] * u
        arr[y, :] = c
    return Image.fromarray(arr.astype(np.uint8), 'RGBA')


def wrap(draw_fn):
    """Desenha em x, x-W e x+W para a camada repetir sem emenda."""
    for dx in (-W, 0, W):
        draw_fn(dx)


def soft(layer, radius):
    return layer.filter(ImageFilter.GaussianBlur(radius))


def pixelize(img, colors=40):
    """Deixa com cara de pixel art: reduz as cores com pontilhado, mantendo a transparência."""
    a = img.getchannel('A')
    rgb = img.convert('RGB').quantize(colors=colors, dither=Image.Dither.FLOYDSTEINBERG).convert('RGB')
    out = rgb.convert('RGBA')
    out.putalpha(a.point(lambda v: 255 if v > 110 else (0 if v < 30 else v)))
    return out


# ------------------------------------------------------------------ céu
def sky_layer():
    img = vgrad([(0, '#1a0c1a'), (70, '#3a1420'), (140, '#7a2a24'), (200, '#c0582c'), (240, '#e89a58'), (288, '#f0b878')])
    # sol enorme e enfumaçado (um só: a camada tem 1024 de largura)
    halo = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(halo)
    sx, sy = 700, 118
    d.ellipse([sx - 95, sy - 95, sx + 95, sy + 95], fill=(255, 140, 70, 70))
    d.ellipse([sx - 60, sy - 60, sx + 60, sy + 60], fill=(255, 170, 90, 90))
    img.alpha_composite(soft(halo, 28))
    d = ImageDraw.Draw(img)
    d.ellipse([sx - 38, sy - 38, sx + 38, sy + 38], fill=hexc('#ffb878'))
    d.ellipse([sx - 31, sy - 31, sx + 31, sy + 31], fill=hexc('#ffd6a4'))
    # faixas de fumaça na frente do sol e nuvens de cinza
    smoke = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ds = ImageDraw.Draw(smoke)
    for k in range(26):
        cx = rng.integers(0, W)
        cy = rng.integers(20, 190)
        col = (60, 26, 30, int(rng.integers(90, 170))) if cy < 120 else (110, 50, 40, int(rng.integers(80, 150)))
        for j in range(rng.integers(4, 9)):
            rx, ry = rng.integers(30, 80), rng.integers(6, 14)
            ox = j * rng.integers(25, 45)

            def blob(dx, cx=cx, cy=cy, ox=ox, rx=rx, ry=ry, j=j, col=col):
                ds.ellipse([cx + ox + dx - rx, cy - ry + (j % 2) * 4, cx + ox + dx + rx, cy + ry + (j % 2) * 4], fill=col)
            wrap(blob)
    img.alpha_composite(soft(smoke, 6))
    # brasas no ar
    d = ImageDraw.Draw(img)
    for k in range(70):
        x, y = rng.integers(0, W), rng.integers(10, 260)
        c = (255, int(rng.integers(120, 200)), 80, 255)
        d.point((x, y), fill=c)
    return pixelize(img, 48)


# ------------------------------------------------------------------ vulcões ao longe
def ridge_pts(base, amp, seed, step=8, peaks=()):
    r = np.random.default_rng(seed)
    pts = []
    n = W // step
    noise = np.cumsum(r.normal(0, 1, n + 1))
    noise = noise - np.linspace(noise[0], noise[-1], n + 1)  # emenda nas pontas
    for i in range(n + 1):
        x = i * step
        y = base - amp * (noise[i] / (np.abs(noise).max() + 1e-6))
        for (px, ph, pw) in peaks:
            dxp = min(abs(x - px), W - abs(x - px))
            y -= ph * max(0.0, 1 - dxp / pw) ** 1.4
        pts.append((x, y))
    return pts


def far_layer():
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # cordilheira mais distante (bem apagada pela névoa)
    pts = ridge_pts(190, 18, 5, peaks=[(120, 40, 90), (560, 55, 120), (900, 35, 80)])
    d.polygon([(0, H)] + pts + [(W, H)], fill=hexc('#6a2e2c'))
    # vulcão principal com cratera
    vx, vy = 330, 96
    pts2 = ridge_pts(214, 10, 9, peaks=[(vx, 112, 210), (820, 60, 110)])
    pts2 = [(x, max(y, vy + 6) if abs(x - vx) < 18 else y) for (x, y) in pts2]
    d.polygon([(0, H)] + pts2 + [(W, H)], fill=hexc('#4a1e22'))
    # brilho da cratera e rios de lava
    glow = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    dg = ImageDraw.Draw(glow)
    dg.ellipse([vx - 26, vy - 6, vx + 26, vy + 16], fill=(255, 120, 40, 130))
    img.alpha_composite(soft(glow, 10))
    d = ImageDraw.Draw(img)
    for k, (dx, ln) in enumerate([(-6, 70), (4, 95), (12, 55), (-14, 40)]):
        x, y = vx + dx, vy + 6
        path = [(x, y)]
        for s in range(ln // 4):
            x += (1 if dx > 0 else -1) * (0.6 + 0.5 * math.sin(s * 0.7 + k)) + (dx / 30)
            y += 4
            path.append((x, y))
        d.line(path, fill=hexc('#ff7a2a'), width=2)
        d.line(path[::2], fill=hexc('#ffd070'), width=1)
    # fumaça subindo da cratera
    sm = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ds = ImageDraw.Draw(sm)
    for i in range(40):
        t = i / 39
        cx = vx + 50 * t + 90 * t * t + rng.normal(0, 6 + 14 * t)
        cy = vy - 4 - 90 * t + rng.normal(0, 4)
        r = 8 + 34 * t
        ds.ellipse([cx - r, cy - r * 0.6, cx + r, cy + r * 0.6], fill=(80, 42, 40, int(120 - 80 * t)))
    img.alpha_composite(soft(sm, 9))
    # névoa quente na base
    haze = vgrad([(0, '#000000'), (200, '#000000'), (288, '#c05a30')])
    ha = np.asarray(haze).copy()
    ha[..., 3] = (np.clip((np.arange(H) - 190) / 98.0, 0, 1) * 120).astype(np.uint8)[:, None]
    base_a = np.asarray(img)[..., 3]
    ha[..., 3] = np.minimum(ha[..., 3], base_a)
    img.alpha_composite(Image.fromarray(ha, 'RGBA'))
    return pixelize(img, 32)


# ------------------------------------------------------------------ ruínas e árvores mortas
def mid_layer():
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    dark = hexc('#22100f')
    pts = ridge_pts(236, 14, 21, step=6, peaks=[(80, 30, 40), (470, 44, 60), (760, 26, 50)])
    d.polygon([(0, H)] + pts + [(W, H)], fill=dark)
    # rochas pontudas
    for k in range(22):
        x = rng.integers(0, W)
        h = rng.integers(14, 46)
        w = rng.integers(8, 20)

        def spike(dx, x=x, h=h, w=w):
            d.polygon([(x + dx - w, 250), (x + dx - 2, 250 - h), (x + dx + 3, 250 - h + 6), (x + dx + w, 250)], fill=dark)
        wrap(spike)
    # ruínas: torres quebradas e arcos
    for (x, tw, th) in [(160, 26, 92), (205, 18, 60), (600, 30, 104), (648, 20, 70), (930, 24, 80)]:
        def tower(dx, x=x, tw=tw, th=th):
            top = 240 - th
            d.rectangle([x + dx, top + 8, x + dx + tw, 260], fill=dark)
            # topo quebrado (ameias irregulares)
            for j in range(0, tw, 6):
                hj = rng.integers(0, 9)
                d.rectangle([x + dx + j, top + hj, x + dx + j + 4, top + 10], fill=dark)
            # janela com brasa
            d.rectangle([x + dx + tw // 2 - 2, top + 26, x + dx + tw // 2 + 2, top + 34], fill=hexc('#ff8a3a'))
        wrap(tower)
    for (x, aw) in [(300, 60), (820, 46)]:
        def arch(dx, x=x, aw=aw):
            # arco inteiro de pedra, com um pedaço caído no alto
            d.rectangle([x + dx, 200, x + dx + 8, 260], fill=dark)
            d.rectangle([x + dx + aw, 200, x + dx + aw + 8, 260], fill=dark)
            d.arc([x + dx, 172, x + dx + aw + 8, 228], 180, 252, fill=dark, width=8)
            d.arc([x + dx, 172, x + dx + aw + 8, 228], 268, 360, fill=dark, width=8)
            d.rectangle([x + dx + aw // 2 - 6, 252, x + dx + aw // 2 + 4, 260], fill=dark)
        wrap(arch)
    # árvores mortas
    for k in range(9):
        x = rng.integers(0, W)
        h = rng.integers(40, 70)

        def tree(dx, x=x, h=h):
            base = 246
            d.line([(x + dx, base), (x + dx + 2, base - h)], fill=dark, width=3)
            for b in range(5):
                by = base - h * 0.4 - b * h * 0.12
                sd = 1 if b % 2 else -1
                d.line([(x + dx + 1, by), (x + dx + 1 + sd * (14 - b * 2), by - 9)], fill=dark, width=2)
                d.line([(x + dx + 1 + sd * (14 - b * 2), by - 9), (x + dx + 1 + sd * (18 - b * 2), by - 14)], fill=dark, width=1)
        wrap(tree)
    # brasas acesas no chão
    glow = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    dg = ImageDraw.Draw(glow)
    for k in range(18):
        x, y = rng.integers(0, W), rng.integers(250, 280)
        dg.ellipse([x - 10, y - 4, x + 10, y + 4], fill=(255, 110, 40, 120))
    img.alpha_composite(soft(glow, 5))
    d = ImageDraw.Draw(img)
    for k in range(60):
        x, y = rng.integers(0, W), rng.integers(248, 286)
        d.point((x, y), fill=hexc('#ffb050'))
    return pixelize(img, 24)


def fog_layer():
    img = Image.new('RGBA', (W, 64), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for k in range(40):
        x, y = rng.integers(0, W), rng.integers(14, 56)
        rx, ry = rng.integers(40, 110), rng.integers(6, 14)

        def blob(dx, x=x, y=y, rx=rx, ry=ry):
            d.ellipse([x + dx - rx, y - ry, x + dx + rx, y + ry], fill=(200, 160, 140, int(rng.integers(40, 90))))
        wrap(blob)
    return soft(img, 7)


# ------------------------------------------------------------------ frente do cenário
def ash_front():
    """Cinza no topo das pedras, rachaduras com brasa e capim queimado na folha da frente."""
    path = os.path.join(ROOT, 'assets', 'tilesets', 'terras_front.png')
    front = Image.open(path).convert('RGBA')
    px = front.load()
    rows = open(os.path.join(ROOT, 'data', 'levels', 'terras.txt')).read().rstrip('\n').split('\n')
    Wm = max(len(r) for r in rows)
    rows = [r.ljust(Wm) for r in rows]
    Hm = len(rows)
    T = 16
    r = np.random.default_rng(77)
    ash = [hexc('#d2c4ba'), hexc('#a8988e'), hexc('#7a6a62')]
    ember = [hexc('#ff6a20'), hexc('#ffb040'), hexc('#ffe28a')]
    grass = [hexc('#3a2620'), hexc('#5a3a2c'), hexc('#8a5a3a')]

    def put(x, y, c):
        if 0 <= x < Wm * T and 0 <= y < Hm * T:
            px[x, y] = c

    for y in range(Hm):
        for x in range(Wm):
            ch = rows[y][x]
            if ch not in '#=':
                continue
            x0, y0 = x * T, y * T
            top = y > 0 and rows[y - 1][x] not in '#=z'
            if top:
                # cinza assentada (2-3 pixels, pontilhada)
                for k in range(T):
                    hh = 2 + (1 if r.random() < 0.35 else 0)
                    for j in range(hh):
                        if r.random() < 0.85:
                            put(x0 + k, y0 + j, ash[min(2, j)] if r.random() < 0.8 else ash[0])
                # capim queimado e gravetos
                if ch == '#' and r.random() < 0.45:
                    for q in range(r.integers(1, 4)):
                        gx = x0 + r.integers(1, T - 1)
                        gh = r.integers(2, 6)
                        lean = r.choice([-1, 0, 1])
                        for j in range(gh):
                            put(gx + (lean if j > gh // 2 else 0), y0 - 1 - j, grass[min(2, j // 2)])
                # pedrinhas de brasa
                if r.random() < 0.08:
                    put(x0 + r.integers(2, T - 2), y0 - 1, ember[1])
            # rachaduras com brasa nas pedras logo abaixo da superfície
            if ch == '#' and y > 0 and rows[y - 1][x] == '#' and (y < 2 or rows[y - 2][x] != '#') and r.random() < 0.18:
                cx, cy = x0 + r.integers(3, T - 3), y0 + r.integers(2, 6)
                for s in range(r.integers(5, 10)):
                    put(cx, cy, ember[0])
                    if r.random() < 0.4:
                        put(cx, cy - 1, ember[1])
                    cx += r.choice([-1, 0, 1])
                    cy += 1
                put(cx, cy, ember[2])
            # plataformas de madeira chamuscadas por baixo
            if ch == '=' and y < Hm - 1 and rows[y + 1][x] == ' ':
                for k in range(0, T, 2):
                    if r.random() < 0.5:
                        put(x0 + k, y0 + T - 1, hexc('#1c100c'))
    front.save(path)


def main():
    GL.render_region('terras', PALS['terras'], seed=14, wall_style='brick')
    sky_layer().save(os.path.join(BG, 'terras_sky.png'))
    far_layer().save(os.path.join(BG, 'terras_far.png'))
    mid_layer().save(os.path.join(BG, 'terras_mid.png'))
    fog_layer().save(os.path.join(BG, 'terras_fog.png'))
    ash_front()
    print('terras nova ok')


if __name__ == '__main__':
    main()
