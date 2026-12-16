"""Gera objetos de cenário, efeitos visuais, projéteis e ícones de interface.

Cada arquivo é uma tira horizontal de quadros; o JSON assets/props.json registra
tamanho de quadro, número de quadros e velocidade para o jogo montar as animações.
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from pixel import *

ROOT = os.path.join(os.path.dirname(__file__), '..')
META = {}


def save_strip(folder, name, frames, fps=10, loop=True):
    d = os.path.join(ROOT, 'assets', folder)
    os.makedirs(d, exist_ok=True)
    w, h = frames[0].size
    s = new(w * len(frames), h)
    for i, f in enumerate(frames):
        s.alpha_composite(f, (i * w, 0))
    s.save(os.path.join(d, name + '.png'))
    META[f'{folder}/{name}'] = dict(w=w, h=h, frames=len(frames), fps=fps, loop=loop)


C = {k: hexc(v) for k, v in dict(
    wood_l='#a57a4c', wood_m='#7a5636', wood_d='#4e3622', iron_l='#c4c4cf', iron_m='#7d7d89', iron_d='#45454f',
    gold='#e8b84e', gold_l='#fff0a8', gold_d='#9c6f25', red='#b8303e', red_l='#e0566a', red_d='#6e1824',
    stone_l='#9a9aa4', stone_m='#6e6e7a', stone_d='#45454f', rune='#7fe8ff', rune_d='#2f8ab8',
    corrupt='#b0307a', corrupt_l='#ff6ab8', corrupt_d='#4a1238', white=('#ffffff'), fire1='#fff2a8', fire2='#ffb03a',
    fire3='#e0562a', fire4='#8a2a1a', magic_l='#d4f6ff', magic_m='#6cc4ff', magic_d='#2a6ad0', leaf='#617a3c', cloth='#2f5470',
    potion='#d8364a').items()}


# ------------------------------------------------------------------ objetos
def banner_frames():
    frames = []
    for i in range(9):
        img = new(24, 48)
        rect(img, 11, 2, 12, 47, C['wood_d'])
        line(img, (11, 2), (11, 47), C['wood_m'])
        rect(img, 5, 3, 18, 4, C['wood_m'])
        lit = i >= 1
        sway = math.sin(i * 0.9) * (1 if i >= 5 else 0)
        col = C['red'] if lit else C['stone_d']
        col_d = C['red_d'] if lit else hexc('#2a2a30')
        pts = [(6, 5), (17, 5), (17 + sway, 26), (11.5 + sway, 22), (6 + sway, 26)]
        poly(img, pts, col)
        poly(img, [(6, 5), (9, 5), (9 + sway, 24), (6 + sway, 26)], col_d)
        # emblema do sol de Valdora
        ec = C['gold'] if lit else hexc('#55555f')
        ellipse(img, 11.5 + sway * 0.5, 12, 2.5, 2.5, ec)
        for a in range(0, 360, 45):
            px(img, 11.5 + sway * 0.5 + math.cos(math.radians(a)) * 4.2, 12 + math.sin(math.radians(a)) * 4.2, ec)
        rect(img, 8, 44, 15, 47, C['stone_m'])
        if lit:
            k = min(1.0, i / 4)
            ellipse(img, 11.5, 2, 2 + k, 2.5 + k, C['fire2'])
            ellipse(img, 11.5, 2.5, 1, 1.5, C['fire1'])
        frames.append(outline(img))
    return frames


def chest_frames():
    frames = []
    for i in range(5):
        img = new(24, 20)
        rect(img, 3, 9, 20, 19, C['wood_m'])
        rect(img, 3, 9, 20, 10, C['wood_l'])
        rect(img, 3, 14, 20, 14, C['iron_m'])
        rect(img, 5, 9, 6, 19, C['iron_m'])
        rect(img, 17, 9, 18, 19, C['iron_m'])
        lift = [0, 2, 4, 6, 6][i]
        poly(img, [(3, 9 - lift), (20, 9 - lift), (20, 5 - lift), (11.5, 3 - lift), (3, 5 - lift)], C['wood_m'])
        line(img, (3, 5 - lift), (20, 5 - lift), C['wood_l'])
        rect(img, 10, 8 - lift, 13, 11 - lift if lift < 2 else 9 - lift, C['gold'])
        if i >= 2:
            rect(img, 4, 7, 19, 9, hexc('#2a1a10'))
            for k in range(3):
                px(img, 7 + k * 4, 7, C['gold_l'])
        frames.append(outline(img))
    return frames


def gate_frames(height=48):
    frames = []
    for i in range(6):
        img = new(16, height)
        rise = int(i / 5 * (height - 6))
        for x in (2, 7, 12):
            rect(img, x, 0, x + 1, height - 1 - rise, C['iron_m'])
            line(img, (x, 0), (x, height - 1 - rise), C['iron_l'])
            if height - 1 - rise > 4:
                poly(img, [(x - 0.5, height - 2 - rise), (x + 0.75, height + 1 - rise), (x + 2, height - 2 - rise)], C['iron_l'])
        for y in range(4, height - rise, 10):
            rect(img, 1, y, 14, y + 1, C['iron_d'])
        if height == 48 and i == 0:
            # cadeado
            rect(img, 5, 22, 10, 28, C['gold'])
            rect(img, 6, 19, 9, 22, C['gold_d'])
            px(img, 7, 25, C['wood_d'])
        frames.append(outline(img))
    return frames


def coin_frames():
    frames = []
    for i in range(6):
        img = new(10, 10)
        w = abs(math.cos(i / 6 * math.pi)) * 3.5 + 0.6
        ellipse(img, 4.5, 4.5, w, 4, C['gold'])
        if w > 1.5:
            ellipse(img, 4.5, 4.5, w - 1.3, 2.6, C['gold_d'])
            px(img, 4.5, 4.5, C['gold_l'])
        px(img, 4.5 - w * 0.5, 2, C['gold_l'])
        frames.append(outline(img))
    return frames


def key_frames():
    frames = []
    for i in range(6):
        img = new(16, 16)
        y = 7 + math.sin(i / 6 * 6.28) * 1.2
        ellipse(img, 5, y, 3, 3, C['gold'])
        ellipse(img, 5, y, 1, 1, (0, 0, 0, 0))
        rect(img, 7, y - 0.5, 13, y + 0.5, C['gold'])
        rect(img, 11, y + 1, 11, y + 3, C['gold'])
        rect(img, 13, y + 1, 13, y + 2, C['gold'])
        if i in (1, 2):
            px(img, 3 + i * 3, y - 2, C['gold_l'])
        frames.append(outline(img))
    return frames


def heart_frames():
    frames = []
    for i in range(6):
        img = new(16, 16)
        k = 1 + 0.12 * math.sin(i / 6 * 6.28)
        cx, cy = 7.5, 8
        ellipse(img, cx - 2.3 * k, cy - 1.5 * k, 2.6 * k, 2.6 * k, C['red'])
        ellipse(img, cx + 2.3 * k, cy - 1.5 * k, 2.6 * k, 2.6 * k, C['red'])
        poly(img, [(cx - 4.8 * k, cy - 1), (cx + 4.8 * k, cy - 1), (cx, cy + 5 * k)], C['red'])
        px(img, cx - 2.5, cy - 2.5, C['red_l'])
        px(img, cx - 3, cy - 1.5, C['red_l'])
        # rachadura (é um fragmento)
        line(img, (cx + 1, cy - 3), (cx - 0.5, cy + 1), C['red_d'])
        frames.append(outline(img))
    return frames


def sign_frame():
    img = new(16, 20)
    rect(img, 7, 8, 8, 19, C['wood_d'])
    rect(img, 1, 2, 14, 10, C['wood_m'])
    line(img, (1, 2), (14, 2), C['wood_l'])
    for y in (4, 6, 8):
        line(img, (3, y), (12, y), C['wood_d'])
    return [outline(img)]


def lore_frames():
    frames = []
    for i in range(6):
        img = new(20, 28)
        poly(img, [(3, 27), (2, 8), (6, 2), (14, 1), (18, 7), (17, 27)], C['stone_m'])
        poly(img, [(4, 26), (4, 9), (7, 4), (10, 3), (9, 26)], C['stone_l'])
        g = 0.5 + 0.5 * math.sin(i / 6 * 6.28)
        col = mix(C['rune_d'], C['rune'], g)
        # runa original de Valdora: sol partido
        ellipse(img, 10, 12, 3, 3, col)
        ellipse(img, 10, 12, 1.5, 1.5, C['stone_m'])
        line(img, (10, 6), (10, 18), col)
        line(img, (7, 20), (13, 20), col)
        frames.append(outline(img))
    return frames


def arch_frame():
    img = new(48, 64)
    rect(img, 2, 10, 9, 63, C['stone_m'])
    rect(img, 38, 10, 45, 63, C['stone_m'])
    rect(img, 2, 10, 4, 63, C['stone_l'])
    rect(img, 38, 10, 40, 63, C['stone_l'])
    for k in range(0, 48, 1):
        a = k / 47 * math.pi
        x = 24 - math.cos(a) * 20
        y = 16 - math.sin(a) * 12
        rect(img, x - 1, y - 2, x + 1, y + 3, C['stone_m'])
    for y in range(14, 63, 8):
        line(img, (2, y), (9, y), C['stone_d'])
        line(img, (38, y + 4), (45, y + 4), C['stone_d'])
    # folhagem da floresta adiante
    for k in range(12):
        ellipse(img, 10 + k * 2.4, 20 + (k % 3) * 3, 3, 2, C['leaf'])
    return [outline(img)]


def torch_frames():
    frames = []
    rng = noise_rng(4)
    for i in range(6):
        img = new(12, 16)
        h = 9 + rng.integers(-1, 2)
        sway = math.sin(i * 1.3) * 1.2
        poly(img, [(2.5, 14), (6 + sway, 14 - h), (9.5, 14)], C['fire3'])
        poly(img, [(3.5, 14), (6 + sway * 0.8, 15 - h + 2), (8.5, 14)], C['fire2'])
        poly(img, [(4.5, 14), (6 + sway * 0.5, 15 - h + 5), (7.5, 14)], C['fire1'])
        frames.append(img)
    return frames


def glow(r=32, col=(255, 170, 80)):
    img = new(r * 2, r * 2)
    a = np.zeros((r * 2, r * 2, 4), dtype=np.uint8)
    yy, xx = np.mgrid[0:r * 2, 0:r * 2]
    d = np.sqrt((xx - r + 0.5) ** 2 + (yy - r + 0.5) ** 2) / r
    k = np.clip(1 - d, 0, 1) ** 2
    # bandas discretas (estilo pixel)
    k = np.floor(k * 5) / 5
    a[:, :, 0], a[:, :, 1], a[:, :, 2] = col
    a[:, :, 3] = (k * 255).astype(np.uint8)
    return Image.fromarray(a)


# ------------------------------------------------------------------ armas/projéteis
def orb_frames():
    frames = []
    for i in range(8):
        img = new(16, 16)
        ellipse(img, 7.5, 7.5, 5, 5, C['magic_d'])
        ellipse(img, 7, 7, 3.6, 3.6, C['magic_m'])
        ellipse(img, 6, 6, 1.5, 1.5, C['magic_l'])
        a = i / 8 * 6.28
        px(img, 7.5 + math.cos(a) * 7, 7.5 + math.sin(a) * 2.5, C['rune'])
        px(img, 7.5 - math.cos(a) * 7, 7.5 - math.sin(a) * 2.5, C['rune'])
        # anel rúnico
        for k in range(3):
            b = a + k * 2.09
            px(img, 7.5 + math.cos(b) * 3.5, 7.5 + math.sin(b) * 3.5, C['white'] if k == 0 else C['magic_l'])
        frames.append(outline(img, hexc('#10204a')))
    return frames


def bolt_frames():
    frames = []
    for i in range(4):
        img = new(16, 10)
        for k in range(4):
            px(img, 2 + k * 2 - i % 2, 5 + math.sin(k + i) * 1.5, C['magic_m'])
        ellipse(img, 11, 5, 3.5, 2.6, C['magic_m'])
        ellipse(img, 11.5, 4.6, 2, 1.5, C['magic_l'])
        px(img, 12, 4, C['white'])
        frames.append(img)
    return frames


def sphere_frames():
    frames = []
    for i in range(4):
        img = new(24, 24)
        r = 7 + (i % 2)
        ellipse(img, 11.5, 11.5, r, r, C['magic_d'])
        ellipse(img, 11.5, 11.5, r - 2, r - 2, C['magic_m'])
        ellipse(img, 10, 10, 3, 3, C['magic_l'])
        for k in range(4):
            a = i * 0.7 + k * 1.57
            px(img, 11.5 + math.cos(a) * (r + 2), 11.5 + math.sin(a) * (r + 2), C['rune'])
        frames.append(img)
    return frames


def rune_frames():
    frames = []
    for i in range(4):
        img = new(12, 12)
        col = C['rune'] if i % 2 == 0 else C['magic_l']
        line(img, (6, 1), (6, 10), col)
        line(img, (2, 4), (10, 7), col)
        line(img, (2, 7), (10, 4), col)
        ellipse(img, 6, 5.5, 1.5, 1.5, C['white'])
        frames.append(img)
    return frames


def explosion_frames(col_l, col_m, col_d, n=7, size=48):
    frames = []
    rng = noise_rng(9)
    r0 = size / 2
    for i in range(n):
        img = new(size, size)
        t = i / (n - 1)
        r = 4 + t * (r0 - 4)
        if t < 0.8:
            ellipse(img, r0, r0, r, r, col_d)
            ellipse(img, r0, r0, r * (0.8 - t * 0.5), r * (0.8 - t * 0.5), col_m)
            if t < 0.5:
                ellipse(img, r0, r0, r * 0.45, r * 0.45, col_l)
            ellipse(img, r0, r0, max(0, r * (t * 1.2 - 0.1)), max(0, r * (t * 1.2 - 0.1)), (0, 0, 0, 0))
        for k in range(10):
            a = k * 0.628 + rng.random() * 0.3
            d = r * (0.6 + t * 0.6)
            if t < 0.95:
                px(img, r0 + math.cos(a) * d, r0 + math.sin(a) * d, col_l)
        frames.append(img)
    return frames


def root_frames():
    frames = []
    for i in range(7):
        img = new(24, 48)
        h = [6, 18, 34, 44, 44, 30, 12][i]
        poly(img, [(4, 47), (12, 47 - h), (20, 47)], hexc('#5a4430'))
        poly(img, [(8, 47), (12, 47 - h), (13, 47)], hexc('#7e6448'))
        for k in range(3):
            y = 47 - h * (0.3 + k * 0.2)
            line(img, (12, y), (12 + (6 if k % 2 else -6), y - 5), hexc('#3a2a1c'), 2)
        if h > 20:
            ellipse(img, 12, 47 - h + 6, 2, 2, hexc('#7aae4a'))
        frames.append(outline(img, hexc('#120a06')))
    return frames


def thorn_frame():
    img = new(16, 8)
    poly(img, [(0, 2), (15, 4), (0, 6)], hexc('#5a3a26'))
    poly(img, [(2, 3), (14, 4), (2, 4.6)], hexc('#9a7050'))
    for k in range(3):  # farpas
        px(img, 3 + k * 4, 2 - (k % 2), hexc('#3a2418'))
        px(img, 4 + k * 4, 6 + (k % 2), hexc('#3a2418'))
    px(img, 15, 4, hexc('#e8d0a0'))
    return [outline(img, hexc('#120a06'))]


def dark_orb_frames():
    """Esfera sombria: núcleo rosado, anel escuro pulsando e fiapos girando."""
    frames = []
    for i in range(6):
        img = new(20, 20)
        c = 9.5
        pulse = math.sin(i / 6 * 6.28) * 0.6
        ellipse(img, c, c, 7.5 + pulse, 7.5 + pulse, (40, 8, 34, 200))
        ellipse(img, c, c, 6 + pulse * 0.5, 6 + pulse * 0.5, hexc('#4a1238'))
        ellipse(img, c, c, 4.5, 4.5, hexc('#b0307a'))
        ellipse(img, c - 0.5, c - 0.5, 2.6, 2.6, hexc('#ff9ad0'))
        px(img, c - 1, c - 1.5, hexc('#ffffff'))
        for k in range(4):
            a = i * 0.9 + k * 1.57
            for r in (7.0, 8.5):
                px(img, c + math.cos(a + r * 0.12) * r, c + math.sin(a + r * 0.12) * r, hexc('#ff6ab8') if r < 8 else hexc('#a03070'))
        frames.append(img)
    return frames


def arrow_frame():
    """Flecha corrompida: haste escura, penas vermelhas e ponta com brilho rosado."""
    frames = []
    for i in range(2):
        img = new(18, 7)
        line(img, (2, 3), (13, 3), hexc('#4a3424'))
        line(img, (3, 3), (12, 3), hexc('#7a5636'))
        poly(img, [(12, 1), (17, 3), (12, 5)], C['iron_l'])
        px(img, 16, 3, hexc('#ffffff'))
        px(img, 14, 2, hexc('#ff9ad0') if i == 0 else hexc('#ff6ab8'))
        poly(img, [(0, 0), (4, 3), (1, 3)], hexc('#a83a4a'))
        poly(img, [(0, 6), (4, 3), (1, 3)], hexc('#7a1e2a'))
        frames.append(img)
    return frames


def enemy_streak_frames(w=60, h=16):
    """Estocada do soldado: risco reto vermelho-escuro que corre para a frente."""
    frames = []
    for i in range(6):
        img = new(w, h)
        t = i / 5
        x0 = 4 + t * 22
        x1 = min(w - 2, 22 + t * 60)
        th = max(0.6, 3.2 * (1 - t))
        if x1 > x0:
            poly(img, [(x0, h / 2), (x0 + 6, h / 2 - th), (x1, h / 2 - 0.5), (x1, h / 2 + 0.5), (x0 + 6, h / 2 + th)], (120, 20, 50, int(230 * (1 - t * 0.6))))
            line(img, (x0 + 6, h / 2), (x1, h / 2), (255, 120, 150, int(255 * (1 - t))))
        for k in range(3):
            px(img, x1 - 6 - k * 7, h / 2 + (k - 1) * 4 * t, (200, 60, 110, int(200 * (1 - t))))
        frames.append(img)
    return frames


def claw_frames(size=36):
    """Garras: três arranhões vermelho-escuros que rasgam na diagonal."""
    frames = []
    for i in range(6):
        img = new(size, size)
        t = (i + 1) / 6
        for k in range(3):
            ox = 6 + k * 8
            a = (ox, 4 + k * 2)
            b = (ox + 14, size - 6 - (2 - k) * 2)
            end = (a[0] + (b[0] - a[0]) * min(1, t * 1.6), a[1] + (b[1] - a[1]) * min(1, t * 1.6))
            fade = 1 - max(0, t - 0.55) * 2.2
            if fade <= 0:
                continue
            line(img, a, end, (110, 20, 60, int(230 * fade)), 3)
            line(img, a, end, (255, 110, 150, int(255 * fade)), 1)
        frames.append(img)
    return frames


def dirt_burst_frames(w=48, h=44, cols=('#6a5038', '#8a6a4a', '#3a2a1c')):
    """Terra voando quando algo sai do chão (verme) ou uma pancada pesada (bruto)."""
    frames = []
    rng = noise_rng(31)
    parts = [(-1.4 + rng.random() * 2.8, 60 + rng.random() * 70, 1 + rng.random() * 2.5) for _ in range(16)]
    cs = [hexc(c) for c in cols]
    for i in range(8):
        img = new(w, h)
        t = i / 7
        for k, (a, sp, r) in enumerate(parts):
            x = w / 2 + math.sin(a) * sp * t * 0.32
            y = h - 4 - (math.cos(a) * sp * t * 0.55 - 70 * t * t * 0.55)
            rr = max(0.6, r * (1 - t * 0.5))
            col = cs[k % 3]
            ellipse(img, x, y, rr, rr, col[:3] + (int(255 * (1 - max(0, t - 0.6) * 2.5)),))
        if t < 0.5:
            ellipse(img, w / 2, h - 3, 10 + t * 20, 3, (90, 70, 50, int(200 * (1 - t * 2))))
        frames.append(img)
    return frames


def smoke_trail_frames(size=24, col=(70, 40, 90)):
    """Fumaça de névoa (rastro do corvo e dos projéteis sombrios)."""
    frames = []
    for i in range(6):
        img = new(size, size)
        t = i / 5
        for k in range(3):
            r = 2 + t * 4 - k * 0.6
            ellipse(img, size / 2 + (k - 1) * 3, size / 2 - t * 4 + (k % 2) * 2, r, r * 0.8, col + (int(170 * (1 - t)),))
        if i < 3:  # pena caindo
            line(img, (size / 2 - 3, size / 2 + 2 + i * 2), (size / 2 + 2, size / 2 + 4 + i * 2), (40, 34, 56, 230), 1)
        frames.append(img)
    return frames


def shard_burst_frames(size=56, cols=('#ffffff', '#ff9ad0', '#c0307a', '#4a1238')):
    """Estilhaços (cristais do Guardião, sombra do Cavaleiro): lascas pontudas que se espalham."""
    frames = []
    rng = noise_rng(41)
    parts = [(rng.random() * 6.28, 0.6 + rng.random() * 0.7) for _ in range(10)]
    cs = [hexc(c) for c in cols]
    for i in range(7):
        img = new(size, size)
        t = i / 6
        c = size / 2
        if t < 0.35:
            ellipse(img, c, c, 5 + t * 20, 5 + t * 20, cs[1][:3] + (int(200 * (1 - t * 2.5)),))
        for a, sp in parts:
            d = 3 + t * c * 0.9 * sp
            p0 = (c + math.cos(a) * d, c + math.sin(a) * d)
            L = 6 * (1 - t * 0.6)
            p1 = (p0[0] + math.cos(a) * L, p0[1] + math.sin(a) * L)
            n = (-math.sin(a) * 1.5, math.cos(a) * 1.5)
            if t < 0.95:
                poly(img, [(p0[0] + n[0], p0[1] + n[1]), p1, (p0[0] - n[0], p0[1] - n[1])], cs[2] if t > 0.5 else cs[1])
                px(img, p1[0], p1[1], cs[0])
        frames.append(img)
    return frames


def glint_frames(size=16, col=(255, 90, 130)):
    """Brilho na arma quando o inimigo prepara o golpe (hora de esquivar)."""
    frames = []
    for i in range(6):
        img = new(size, size)
        c = size / 2
        k = [0.4, 1.0, 0.85, 0.6, 0.35, 0.15][i]
        L = 2 + k * 5
        a = int(255 * min(1, k + 0.2))
        line(img, (c - L, c), (c + L, c), col + (a,))
        line(img, (c, c - L), (c, c + L), col + (a,))
        line(img, (c - L * 0.4, c - L * 0.4), (c + L * 0.4, c + L * 0.4), col + (int(a * 0.6),))
        line(img, (c - L * 0.4, c + L * 0.4), (c + L * 0.4, c - L * 0.4), col + (int(a * 0.6),))
        ellipse(img, c, c, 1.2, 1.2, (255, 255, 255, a))
        frames.append(img)
    return frames


def wave_spiky_frames(w, h, cols, n=6):
    """Onda de chão dos inimigos: pedras pontudas e escuras (diferente das ondas do herói)."""
    frames = []
    for i in range(n):
        img = new(w, h)
        t = i / (n - 1)
        hh = h * (1 - t * 0.55)
        x = w * 0.25 + t * w * 0.3
        for k, (dx, sc) in enumerate([(-6, 0.55), (0, 1.0), (7, 0.75), (13, 0.45)]):
            top = h - hh * sc
            poly(img, [(x + dx - 4, h), (x + dx, top), (x + dx + 4, h)], cols[1] if k % 2 else cols[2])
            line(img, (x + dx, top + 1), (x + dx - 1, h - 2), cols[0])
        for k in range(3):
            px(img, x + k * 5 - 3, h - hh - 3 - k * 2, cols[3])
        frames.append(outline(img, hexc('#120a10')))
    return frames


# ------------------------------------------------------------------ rastros de golpe
def whirlwind_frames(n=8, w=112, h=80):
    """Vendaval de Aço: faixas de vento girando em volta do herói, com faíscas de aço."""
    frames = []
    rng = noise_rng(21)
    sparks = [(rng.random() * 6.28, rng.random(), rng.random()) for _ in range(16)]
    cx = w / 2
    # (altura, raio x, raio y): funil mais largo em cima, como um redemoinho
    bands = [(h - 8, 26, 4), (h - 20, 32, 5), (h - 33, 38, 6), (h - 46, 44, 6), (h - 60, 50, 7)]
    for i in range(n):
        img = new(w, h)
        ph = i / n * 2 * math.pi
        for k, (y, rx, ry) in enumerate(bands):
            for arc in range(3):
                a0 = ph * (1.0 + k * 0.12) + k * 0.9 + arc * 2.094
                pts = []
                for t in range(14):
                    a = a0 + t * 0.085
                    pts.append((a, cx + math.cos(a) * rx, y + math.sin(a) * ry))
                for (aa, x0, y0), (ab, x1, y1) in zip(pts, pts[1:]):
                    front = math.sin((aa + ab) / 2)
                    if front > 0.25:
                        line(img, (x0, y0), (x1, y1), (255, 255, 255, 235), 2)
                    elif front > -0.35:
                        line(img, (x0, y0), (x1, y1), (196, 210, 236, 190), 2)
                    else:
                        line(img, (x0, y0), (x1, y1), (140, 150, 185, 110), 1)
        for (a0, r, hy) in sparks:
            a = a0 + ph * 1.6
            if math.sin(a) > 0:
                x = cx + math.cos(a) * (12 + r * 40)
                y = h - 8 - hy * 62 + math.sin(a) * 3
                line(img, (x, y), (x - math.sin(a) * 4, y), C['iron_l'])
                px(img, x, y, C['white'])
        frames.append(img)
    return frames


def sun_ray_frames(w=28, h=176):
    """Raio de sol que cai do céu sobre um inimigo (a base fica no fim da imagem)."""
    frames = []
    for i in range(9):
        img = new(w, h)
        cx = w / 2
        if i < 3:
            # o raio desce
            y1 = h * (i + 1) / 3
            rect(img, cx - 1, 0, cx + 1, y1, C['gold_l'])
            px(img, cx, y1, C['white'])
        else:
            k = i - 3
            half = [6, 9, 8, 6, 4, 2][k]
            core = max(1, half - 3)
            a = [255, 255, 230, 190, 140, 80][k]
            rect(img, cx - half, 0, cx + half, h - 1, (232, 184, 78, a))
            rect(img, cx - core, 0, cx + core, h - 1, (255, 240, 168, a))
            rect(img, cx - max(0, core - 2), 0, cx + max(0, core - 2), h - 1, (255, 255, 255, a))
            if k < 4:
                # clarão no chão
                ellipse(img, cx, h - 3, half + 5, 3, (255, 240, 168, a))
                for j in range(6):
                    ang = j * 1.05 + k
                    px(img, cx + math.cos(ang) * (half + 4 + k * 2), h - 4 - abs(math.sin(ang)) * (4 + k * 3), C['gold_l'])
        frames.append(img)
    return frames


def arc_frames(w, h, r_out, r_in, a0, a1, cols, n, cx=None, cy=None, sweep=True):
    """Arco de golpe desenhado como faixa crescente; cols = (claro, médio, escuro)."""
    frames = []
    cx = w * 0.3 if cx is None else cx
    cy = h * 0.5 if cy is None else cy
    for i in range(n):
        img = new(w, h)
        t = (i + 1) / n
        a_end = a0 + (a1 - a0) * min(1, t * 1.4)
        a_start = a0 + (a1 - a0) * max(0, t * 1.4 - 0.7)
        steps = 40
        prev = None
        for k in range(steps):
            u = k / (steps - 1)
            a = math.radians(a_start + (a_end - a_start) * u)
            thick = (r_out - r_in) * (0.3 + 0.7 * u) * (1 - max(0, t - 0.7) * 2)
            if thick <= 0.5:
                prev = None
                continue
            ro = r_out
            ri = r_out - thick
            p0 = (cx + math.cos(a) * ri, cy + math.sin(a) * ri)
            p1 = (cx + math.cos(a) * ro, cy + math.sin(a) * ro)
            col = cols[2] if u < 0.35 else (cols[1] if u < 0.8 else cols[0])
            if prev is not None:
                poly(img, [prev[0], prev[1], p1, p0], col)
            prev = (p0, p1)
        # borda externa brilhante
        for k in range(steps):
            u = k / (steps - 1)
            if u < 0.5:
                continue
            a = math.radians(a_start + (a_end - a_start) * u)
            px(img, cx + math.cos(a) * r_out, cy + math.sin(a) * r_out, cols[0])
        frames.append(img)
    return frames


def thrust_frames(w, h, cols, n=3):
    frames = []
    for i in range(n):
        img = new(w, h)
        t = (i + 1) / n
        x1 = w * min(1, 0.4 + t)
        x0 = w * max(0, t - 0.5) * 0.8
        poly(img, [(x0, h / 2 - 1), (x1 - 4, h / 2 - 2.5), (x1, h / 2), (x1 - 4, h / 2 + 2.5), (x0, h / 2 + 1)], cols[1])
        line(img, (x0 + 2, h / 2), (x1 - 2, h / 2), cols[0])
        frames.append(img)
    return frames


def wave_frames(w, h, cols, n=6):
    frames = []
    for i in range(n):
        img = new(w, h)
        t = i / (n - 1)
        hh = h * (1 - t * 0.6)
        x = w * 0.2 + t * w * 0.3
        poly(img, [(x - 6, h), (x, h - hh), (x + 8, h - hh * 0.7), (x + 14, h)], cols[1])
        poly(img, [(x - 2, h), (x + 1, h - hh * 0.7), (x + 6, h - hh * 0.5), (x + 9, h)], cols[0])
        for k in range(4):
            px(img, x + k * 4 - 4, h - hh - 2 - k, cols[2])
        frames.append(img)
    return frames


def ring_frames(size, cols, n=6):
    frames = []
    for i in range(n):
        img = new(size, size)
        t = (i + 1) / n
        r = size / 2 * t - 1
        th = max(1, 6 * (1 - t))
        ellipse(img, size / 2, size / 2, r, r, cols[1])
        ellipse(img, size / 2, size / 2, max(0, r - th), max(0, r - th), (0, 0, 0, 0))
        for k in range(12):
            a = k / 12 * 6.28 + t
            px(img, size / 2 + math.cos(a) * (r + 2), size / 2 + math.sin(a) * (r + 2), cols[0])
        frames.append(img)
    return frames


def spark_frames(size, cols, n=4, rays=6, seed=2):
    frames = []
    rng = noise_rng(seed)
    angs = [rng.random() * 6.28 for _ in range(rays)]
    for i in range(n):
        img = new(size, size)
        c = size / 2
        t = (i + 1) / n
        for a in angs:
            r0, r1 = c * t * 0.3, c * (0.4 + t * 0.6)
            line(img, (c + math.cos(a) * r0, c + math.sin(a) * r0), (c + math.cos(a) * r1, c + math.sin(a) * r1), cols[0] if i < 2 else cols[1])
        if i == 0:
            ellipse(img, c, c, c * 0.4, c * 0.4, cols[0])
        frames.append(img)
    return frames


def dust_frames():
    frames = []
    for i in range(5):
        img = new(16, 16)
        t = i / 4
        col = (170, 150, 130, int(220 * (1 - t)))
        for k in range(3):
            ellipse(img, 4 + k * 4, 12 - t * 4 - (k % 2) * 2, 2 + t * 2, 1.5 + t * 1.5, col)
        frames.append(img)
    return frames


def corruption_burst():
    frames = []
    rng = noise_rng(11)
    parts = [(rng.random() * 6.28, 0.5 + rng.random() * 0.8) for _ in range(14)]
    for i in range(8):
        img = new(48, 48)
        t = i / 7
        for a, sp in parts:
            d = 4 + t * 20 * sp
            r = max(0.5, 3.5 * (1 - t))
            ellipse(img, 24 + math.cos(a) * d, 24 + math.sin(a) * d - t * 6, r, r, C['corrupt'] if t < 0.5 else C['corrupt_d'])
            if t < 0.4:
                px(img, 24 + math.cos(a) * d, 24 + math.sin(a) * d, C['corrupt_l'])
        if t < 0.3:
            ellipse(img, 24, 24, 8 * (1 - t), 8 * (1 - t), C['corrupt_l'])
        frames.append(img)
    return frames


def flare_frames():
    frames = []
    for i in range(7):
        img = new(48, 64)
        t = i / 6
        h = 60 * (1 - abs(t - 0.4))
        w = 10 * (1 - t)
        if w > 0.5:
            rect(img, 24 - w, 62 - h, 24 + w, 62, (255, 200, 120, 120))
            rect(img, 24 - w * 0.4, 62 - h, 24 + w * 0.4, 62, (255, 240, 200, 200))
        for k in range(8):
            px(img, 24 + math.cos(k * 0.8 + t * 4) * 14 * t, 60 - t * 50 - (k % 3) * 4, C['gold_l'])
        frames.append(img)
    return frames


def warn_frames():
    """Aviso acima do inimigo antes do golpe: losango vermelho com "!" que pisca."""
    frames = []
    for i in range(4):
        img = new(14, 16)
        k = [1.0, 0.8, 0.6, 0.8][i]
        poly(img, [(7, 0), (13.5, 7.5), (7, 15), (0.5, 7.5)], (110, 16, 40, 255))
        poly(img, [(7, 1.5), (12, 7.5), (7, 13.5), (2, 7.5)], mix(C['red'], C['red_l'], k))
        rect(img, 6, 3.5, 8, 8.5, C['white'] if i % 2 == 0 else C['gold_l'])
        rect(img, 6, 10, 8, 11.5, C['white'] if i % 2 == 0 else C['gold_l'])
        frames.append(outline(img))
    return frames


def debris_frames():
    frames = []
    for i in range(4):
        img = new(16, 16)
        poly(img, [(3, 4), (10, 2), (14, 8), (11, 14), (4, 13), (2, 9)], C['stone_m'])
        poly(img, [(3, 4), (10, 2), (9, 7), (4, 8)], C['stone_l'])
        frames.append(outline(img).rotate(i * 90))
    return frames


def telegraph_frames():
    frames = []
    for i in range(4):
        img = new(32, 8)
        a = 90 + i * 40
        ellipse(img, 15.5, 4, 14, 3, (255, 80, 110, a))
        ellipse(img, 15.5, 4, 8, 1.5, (255, 180, 200, a))
        frames.append(img)
    return frames


# ------------------------------------------------------------------ interface
def icon_weapon(kind):
    img = new(32, 32)
    rect(img, 1, 1, 30, 30, hexc('#241c2a'))
    rect(img, 2, 2, 29, 29, hexc('#33283b'))
    if kind == 'espadao':
        poly(img, [(8, 25), (22, 6), (25, 4), (24, 8), (10, 27)], C['iron_l'])
        line(img, (9, 25), (22, 7), C['iron_m'])
        line(img, (5, 21), (13, 29), C['gold_d'], 3)
        line(img, (6, 27), (3, 30), C['wood_d'], 3)
        ellipse(img, 3, 29, 1.5, 1.5, C['gold'])
    elif kind == 'orbe':
        ellipse(img, 16, 15, 9, 9, C['magic_d'])
        ellipse(img, 15, 14, 7, 7, C['magic_m'])
        ellipse(img, 12, 11, 3, 3, C['magic_l'])
        for k in range(6):
            a = k * 1.05
            px(img, 16 + math.cos(a) * 12, 15 + math.sin(a) * 12, C['rune'])
    elif kind == 'adaga':
        poly(img, [(11, 21), (22, 8), (24, 7), (23, 10), (13, 23)], C['iron_l'])
        line(img, (12, 21), (22, 9), C['iron_m'])
        line(img, (8, 18), (15, 25), C['gold_d'], 2)
        line(img, (10, 23), (6, 27), C['wood_d'], 2)
        poly(img, [(18, 24), (25, 18), (26, 19), (20, 26)], C['iron_m'])
    elif kind == 'escudo':
        pts = [(7, 5), (25, 5), (25, 16), (16, 28), (7, 16)]
        poly(img, pts, C['iron_m'])
        poly(img, [(9, 7), (23, 7), (23, 15), (16, 25), (9, 15)], C['cloth'])
        ellipse(img, 16, 13, 3, 3.5, C['gold'])
        px(img, 16, 8, C['gold'])
        px(img, 16, 19, C['gold'])
    return outline(img, hexc('#0c0810'))


def icon_ability(kind):
    img = new(20, 20)
    rect(img, 0, 0, 19, 19, hexc('#241c2a'))
    rect(img, 1, 1, 18, 18, hexc('#382c42'))
    if kind == 'sismico':
        line(img, (10, 2), (10, 12), C['iron_l'], 2)
        for k in range(-2, 3):
            line(img, (10, 13), (10 + k * 4, 17), C['gold'])
        rect(img, 3, 16, 16, 17, C['stone_m'])
    elif kind == 'devastador':
        for k in range(4):
            a = 3.6 + k * 0.4
            line(img, (10 + math.cos(a) * 3, 12 + math.sin(a) * 3), (10 + math.cos(a) * 9, 12 + math.sin(a) * 9), C['red_l'] if k % 2 else C['iron_l'], 2)
    elif kind == 'pulso':
        ellipse(img, 10, 10, 7, 7, C['magic_m'])
        ellipse(img, 10, 10, 5, 5, hexc('#382c42'))
        ellipse(img, 10, 10, 2, 2, C['magic_l'])
    elif kind == 'chuva':
        for k in range(4):
            x = 4 + k * 4
            line(img, (x + 2, 3 + k % 2 * 2), (x, 15 + k % 2 * 2), C['rune'])
            px(img, x, 16 + k % 2 * 2, C['white'])
    elif kind == 'investida':
        poly(img, [(3, 10), (15, 6), (17, 10), (15, 14)], C['iron_l'])
        for k in range(3):
            line(img, (2, 5 + k * 5), (7, 5 + k * 5), C['magic_l'])
    elif kind == 'tempestade':
        for k in range(5):
            a = k * 1.256
            line(img, (10, 10), (10 + math.cos(a) * 8, 10 + math.sin(a) * 8), C['iron_l'])
        ellipse(img, 10, 10, 2, 2, C['red_l'])
    elif kind == 'carga':
        poly(img, [(8, 3), (16, 3), (16, 11), (12, 17), (8, 11)], C['cloth'])
        for k in range(3):
            line(img, (2, 6 + k * 4), (6, 6 + k * 4), C['gold'])
    elif kind == 'giratoria':
        # Vendaval de Aço: funil de vento com a lâmina cortando no meio
        for k, (y, rx) in enumerate([(4, 7.5), (8, 6.5), (12, 5), (16, 3.5)]):
            for t in range(0, 360, 12):
                a = math.radians(t + k * 50)
                if math.sin(a) > -0.2:
                    px(img, 10 + math.cos(a) * rx, y + math.sin(a) * 1.6, C['white'] if math.sin(a) > 0.6 else C['iron_l'])
        line(img, (4, 13), (16, 7), C['iron_l'], 2)
        line(img, (4, 13), (6, 12), C['gold'], 2)
        px(img, 16, 7, C['white'])
    elif kind == 'furia':
        # Queda do Sol: espada cravada no chão e raios de sol caindo
        for x in (4, 10, 16):
            line(img, (x, 1), (x, 8 if x != 10 else 5), C['gold_l'] if x == 10 else C['gold'])
            px(img, x, 1, C['white'])
        ellipse(img, 10, 9, 3, 3, C['gold'])
        ellipse(img, 10, 9, 1.5, 1.5, C['white'])
        line(img, (10, 9), (10, 17), C['iron_l'], 2)
        line(img, (7, 11), (13, 11), C['gold'], 1)
        rect(img, 3, 17, 17, 18, C['stone_m'])
        px(img, 6, 16, C['gold_l'])
        px(img, 14, 16, C['gold_l'])
    elif kind == 'onda':
        poly(img, [(2, 17), (6, 8), (10, 13), (14, 6), (18, 17)], C['gold'])
        poly(img, [(5, 17), (7, 12), (10, 15), (13, 11), (15, 17)], C['gold_l'])
    return outline(img, hexc('#0c0810'))


def icon_relic(kind):
    img = new(18, 18)
    if kind == 'brasa':
        ellipse(img, 9, 10, 5, 5, C['fire3'])
        ellipse(img, 9, 10, 3, 3, C['fire2'])
        poly(img, [(6, 8), (9, 1), (12, 8)], C['fire2'])
        px(img, 9, 10, C['fire1'])
    elif kind == 'pena':
        poly(img, [(4, 16), (13, 2), (15, 4), (6, 16)], hexc('#d8d8e8'))
        line(img, (4, 16), (14, 3), hexc('#8a8aa0'))
        for k in range(4):
            px(img, 8 + k * 1.5, 12 - k * 2.5, hexc('#6a6488'))
    elif kind == 'presa':
        poly(img, [(6, 2), (12, 2), (9, 16)], hexc('#efe6cc'))
        line(img, (7, 3), (9, 14), hexc('#b8ac8a'))
        rect(img, 5, 1, 13, 3, hexc('#7a5636'))
    elif kind == 'olho':
        ellipse(img, 9, 9, 7, 4.5, hexc('#e8e0d0'))
        ellipse(img, 9, 9, 3.5, 3.5, hexc('#c0408a'))
        ellipse(img, 9, 9, 1.5, 1.5, hexc('#200818'))
    elif kind == 'eco':
        ellipse(img, 9, 9, 7, 7, C['rune_d'])
        ellipse(img, 9, 9, 5, 5, hexc('#1a2030'))
        line(img, (9, 4), (9, 14), C['rune'])
        line(img, (5, 9), (13, 9), C['rune'])
    elif kind == 'escama':
        for k, (x, y) in enumerate([(5, 6), (11, 6), (8, 11), (3, 12), (14, 12)]):
            ellipse(img, x, y, 3.5, 3, C['stone_m'] if k % 2 else C['stone_l'])
    elif kind == 'sino':
        poly(img, [(5, 14), (6, 6), (9, 3), (12, 6), (13, 14)], C['gold'])
        line(img, (5, 14), (13, 14), C['gold_d'], 2)
        line(img, (12, 6), (13, 13), C['gold_l'])
        px(img, 9, 16, C['gold_d'])
        line(img, (9, 6), (9, 15), C['gold_d'])
    elif kind == 'faminta':
        poly(img, [(3, 15), (13, 3), (15, 4), (5, 16)], C['iron_l'])
        line(img, (3, 15), (14, 4), C['red'])
        ellipse(img, 4, 14, 2, 2, C['red_d'])
    return outline(img, hexc('#0c0810'))


def ui_misc():
    out = {}
    h = new(9, 8)
    ellipse(h, 2, 2, 2, 2, C['red'])
    ellipse(h, 6, 2, 2, 2, C['red'])
    poly(h, [(0, 3), (8, 3), (4, 7)], C['red'])
    px(h, 2, 1, C['red_l'])
    out['heart_full'] = outline(h)
    h2 = new(9, 8)
    ellipse(h2, 2, 2, 2, 2, hexc('#3a2a30'))
    ellipse(h2, 6, 2, 2, 2, hexc('#3a2a30'))
    poly(h2, [(0, 3), (8, 3), (4, 7)], hexc('#3a2a30'))
    out['heart_empty'] = outline(h2)
    c = new(10, 10)
    ellipse(c, 4.5, 4.5, 4, 4, C['gold'])
    ellipse(c, 4.5, 4.5, 2.5, 2.5, C['gold_d'])
    px(c, 3, 3, C['gold_l'])
    out['coin'] = outline(c)
    p = new(10, 14)
    ellipse(p, 4.5, 9, 4, 4, C['potion'])
    rect(p, 3, 2, 6, 5, C['potion'])
    rect(p, 3, 0, 6, 1, C['wood_l'])
    px(p, 3, 8, hexc('#ff9a9a'))
    out['potion'] = outline(p)
    p2 = new(10, 14)
    ellipse(p2, 4.5, 9, 4, 4, hexc('#3a2a30'))
    rect(p2, 3, 2, 6, 5, hexc('#3a2a30'))
    out['potion_empty'] = outline(p2)
    k = new(14, 8)
    ellipse(k, 3, 4, 2.5, 2.5, C['gold'])
    rect(k, 5, 3.5, 12, 4.5, C['gold'])
    rect(k, 10, 5, 10, 7, C['gold'])
    out['key'] = outline(k)
    # painel 9-slice
    pn = new(24, 24)
    rect(pn, 0, 0, 23, 23, hexc('#120d16'))
    rect(pn, 1, 1, 22, 22, hexc('#6b5440'))
    rect(pn, 2, 2, 21, 21, hexc('#1f1824'))
    rect(pn, 3, 3, 20, 20, hexc('#271e2e'))
    for (x, y) in ((1, 1), (21, 1), (1, 21), (21, 21)):
        rect(pn, x, y, x + 1, y + 1, C['gold'])
    out['panel'] = pn
    sel = new(24, 24)
    rect(sel, 0, 0, 23, 23, C['gold'])
    rect(sel, 2, 2, 21, 21, (0, 0, 0, 0))
    out['select'] = sel
    return out


def main():
    save_strip('props', 'banner', banner_frames(), fps=10)
    save_strip('props', 'chest', chest_frames(), fps=12, loop=False)
    save_strip('props', 'gate', gate_frames(48), fps=10, loop=False)
    save_strip('props', 'arena_gate', gate_frames(64), fps=12, loop=False)
    save_strip('props', 'coin', coin_frames(), fps=10)
    save_strip('props', 'key', key_frames(), fps=8)
    save_strip('props', 'heart_piece', heart_frames(), fps=8)
    save_strip('props', 'sign', sign_frame(), fps=1)
    save_strip('props', 'lore_stone', lore_frames(), fps=6)
    save_strip('props', 'exit_arch', arch_frame(), fps=1)
    save_strip('props', 'torch_flame', torch_frames(), fps=12)
    save_strip('props', 'debris', debris_frames(), fps=12)
    save_strip('effects', 'glow_warm', [glow(32, (255, 170, 80))], fps=1)
    save_strip('effects', 'glow_magic', [glow(24, (110, 200, 255))], fps=1)
    save_strip('effects', 'glow_corrupt', [glow(24, (230, 80, 160))], fps=1)
    save_strip('effects', 'arrow', arrow_frame(), fps=8)
    save_strip('effects', 'root', root_frames(), fps=10, loop=False)
    save_strip('effects', 'thorn', thorn_frame(), fps=1)
    save_strip('effects', 'dark_orb', dark_orb_frames(), fps=14)
    save_strip('effects', 'explosion_corrupt', explosion_frames(C['corrupt_l'], C['corrupt'], C['corrupt_d'], n=7, size=64), fps=16, loop=False)
    save_strip('effects', 'sun_burst', explosion_frames(C['white'], C['gold_l'], C['gold'], n=8, size=112), fps=16, loop=False)
    steel = (C['white'], C['iron_l'], hexc('#8a90a8'))
    save_strip('effects', 'slash_espadao', arc_frames(96, 80, 46, 30, -110, 60, steel, 5, cx=30, cy=44), fps=22, loop=False)
    save_strip('effects', 'slash_espadao_v', arc_frames(96, 80, 46, 30, -100, 80, steel, 5, cx=30, cy=40), fps=22, loop=False)
    save_strip('effects', 'slash_espadao_up', arc_frames(96, 80, 46, 30, 70, -100, steel, 5, cx=30, cy=40), fps=22, loop=False)
    save_strip('effects', 'slash_spin', arc_frames(112, 72, 46, 32, -180, 180, steel, 6, cx=56, cy=36), fps=24, loop=False)
    save_strip('effects', 'vendaval', whirlwind_frames(), fps=20, loop=False)
    # ataques dos inimigos (cores escuras: vermelho, roxo e preto)
    save_strip('effects', 'enemy_streak', enemy_streak_frames(), fps=24, loop=False)
    save_strip('effects', 'enemy_slash', arc_frames(80, 64, 34, 22, -110, 70, (hexc('#ff7aa0'), hexc('#a8204a'), hexc('#4a0e24')), 5, cx=26, cy=34), fps=22, loop=False)
    save_strip('effects', 'shadow_slash', arc_frames(112, 88, 50, 34, -110, 70, (hexc('#ffc0ec'), hexc('#8a2a8a'), hexc('#24102e')), 6, cx=34, cy=46), fps=22, loop=False)
    save_strip('effects', 'claw', claw_frames(), fps=22, loop=False)
    save_strip('effects', 'claw_big', [im.resize((72, 72), Image.NEAREST) for im in claw_frames()], fps=20, loop=False)
    save_strip('effects', 'dirt_burst', dirt_burst_frames(), fps=18, loop=False)
    save_strip('effects', 'rock_burst', dirt_burst_frames(64, 52, ('#7a7480', '#a09aa6', '#4a4450')), fps=18, loop=False)
    save_strip('effects', 'smoke_trail', smoke_trail_frames(), fps=16, loop=False)
    save_strip('effects', 'shard_burst', shard_burst_frames(), fps=18, loop=False)
    save_strip('effects', 'crystal_burst', shard_burst_frames(64, ('#ffffff', '#a8f0ff', '#4ab0e0', '#1a3a6a')), fps=18, loop=False)
    save_strip('effects', 'shield_wave', wave_frames(48, 30, (hexc('#e0a0ff'), hexc('#8a3ab0'), hexc('#ffffff'))), fps=18, loop=False)
    save_strip('effects', 'wave_enemy', wave_spiky_frames(48, 28, (hexc('#c0a0a0'), hexc('#6a3a42'), hexc('#4a2630'), hexc('#ff6a9a'))), fps=18, loop=False)
    save_strip('effects', 'wave_shadow', wave_spiky_frames(52, 32, (hexc('#ffb0e0'), hexc('#5a1a5a'), hexc('#2a0a2e'), hexc('#ff6ab8'))), fps=18, loop=False)
    save_strip('effects', 'glint', glint_frames(), fps=20, loop=False)
    # vida no cenário (partículas)
    bird = new(9, 5)
    for (x, y) in [(0, 0), (1, 1), (2, 2), (3, 2), (4, 3), (5, 2), (6, 2), (7, 1), (8, 0)]:
        px(bird, x, y, hexc('#2a2030'))
    px(bird, 4, 4, hexc('#2a2030'))
    save_strip('ambient', 'bird', [bird], fps=1)
    bat = new(9, 5)
    poly(bat, [(0, 0), (3, 2), (4, 1), (5, 2), (8, 0), (7, 3), (5, 4), (3, 4), (1, 3)], hexc('#1a1220'))
    px(bat, 4, 2, hexc('#ff6a8a'))
    save_strip('ambient', 'bat', [bat], fps=1)
    gl = new(7, 7)
    ellipse(gl, 3, 3, 3, 3, (255, 255, 255, 70))
    ellipse(gl, 3, 3, 1.6, 1.6, (255, 255, 255, 170))
    px(gl, 3, 3, (255, 255, 255, 255))
    save_strip("ambient", "glow", [gl], fps=1)
    wing = new(6, 5)
    poly(wing, [(0, 0), (3, 2), (0, 4)], (255, 255, 255, 255))
    poly(wing, [(5, 0), (3, 2), (5, 4)], (230, 230, 230, 255))
    save_strip('ambient', 'butterfly', [wing], fps=1)
    save_strip('effects', 'wave_root', wave_spiky_frames(52, 32, (hexc('#a08060'), hexc('#5a4430'), hexc('#3a2a1c'), hexc('#7aae4a'))), fps=18, loop=False)
    save_strip('effects', 'wave_crystal', wave_spiky_frames(52, 32, (hexc('#ffffff'), hexc('#4ab0e0'), hexc('#1a5a8a'), hexc('#a8f0ff'))), fps=18, loop=False)
    save_strip('effects', 'sun_ray', sun_ray_frames(), fps=18, loop=False)
    save_strip('effects', 'shockwave', wave_frames(48, 28, (C['gold_l'], C['gold'], C['white'])), fps=18, loop=False)
    save_strip('effects', 'shockwave_stone', wave_frames(48, 28, (C['stone_l'], C['stone_m'], C['iron_l'])), fps=18, loop=False)
    save_strip('effects', 'spark_hit', spark_frames(24, (C['white'], C['gold'])), fps=24, loop=False)
    save_strip('effects', 'spark_metal', spark_frames(20, (C['white'], C['iron_l']), rays=8, seed=5), fps=24, loop=False)
    save_strip('effects', 'spark_magic', spark_frames(24, (C['magic_l'], C['magic_m']), seed=8), fps=24, loop=False)
    save_strip('effects', 'dust', dust_frames(), fps=16, loop=False)
    save_strip('effects', 'corruption_burst', corruption_burst(), fps=16, loop=False)
    save_strip('effects', 'flare', flare_frames(), fps=14, loop=False)
    save_strip('effects', 'warn', warn_frames(), fps=8)
    save_strip('effects', 'telegraph', telegraph_frames(), fps=10)
    save_strip('ui', 'weapon_espadao', [icon_weapon('espadao')], fps=1)
    for k in ('sismico', 'devastador', 'giratoria', 'furia'):
        save_strip('ui', 'ability_' + k, [icon_ability(k)], fps=1)
    for k in ('brasa', 'pena', 'presa', 'olho', 'eco', 'escama', 'sino', 'faminta'):
        save_strip('ui', 'relic_' + k, [icon_relic(k)], fps=1)
    for k, im in ui_misc().items():
        save_strip('ui', k, [im], fps=1)
    # ícone do jogo
    ic = new(64, 64)
    rect(ic, 0, 0, 63, 63, hexc('#1d1630'))
    ellipse(ic, 32, 34, 24, 24, hexc('#6b3350'))
    big = icon_weapon('espadao').resize((48, 48), Image.NEAREST)
    ic.alpha_composite(big, (8, 8))
    ic.save(os.path.join(ROOT, 'assets', 'ui', 'icon.png'))
    json.dump(META, open(os.path.join(ROOT, 'data', 'sprites.json'), 'w'), indent=1)
    print('props', len(META))


if __name__ == '__main__':
    main()
