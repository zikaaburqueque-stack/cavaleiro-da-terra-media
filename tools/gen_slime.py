"""Gera as spritesheets do herói: o Slime aventureiro com o Espadão.

Corpo gelatinoso desenhado pixel a pixel (sombreado em faixas, brilho e bolhas internas),
olhos expressivos, cachecol e capa que balançam, cinto com fivela e o espadão segurado por
um "braço" de gosma. Cada animação é feita de poses-chave com quadros intermediários
suavizados (SUB quadros por pose), com amassar e esticar em tudo.

Saída: assets/characters/knight_espadao*.png/.json (os nomes antigos continuam, para o jogo
não precisar mudar a forma de carregar o herói) — uma folha por manto da loja.
Executar a partir da raiz do projeto:  python3 tools/gen_slime.py
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageFilter

sys.path.insert(0, os.path.dirname(__file__))
from pixel import new, poly, ellipse, line, px, outline, hexc, sheet, recolor_alpha  # noqa: E402
from anim import smooth_params, pose_extra  # noqa: E402

ROOT = os.path.join(os.path.dirname(__file__), '..')
FW, FH = 144, 112         # tamanho do quadro
CX, G = 72, 100           # centro do corpo e linha do chão dentro do quadro
WRAP = 28                 # quadros por linha da folha (textura até 4096 px, boa para celular)
SUB = 3
OUTLINE = (16, 22, 34, 255)

BODY = [hexc(c) for c in ('#164a10', '#24741a', '#38a026', '#5cc43a', '#96e868', '#e0ffc0')]  # slime verde (16/12/2026)
EYE = hexc('#0b1220')
MOUTH = hexc('#0b2a10')
BLUSH = hexc('#8ad86a')
STEEL = dict(d=hexc('#4a5262'), m=hexc('#9aa3b8'), l=hexc('#e8eef8'), f=hexc('#6c7488'))
GOLD = dict(d=hexc('#8a5f22'), m=hexc('#d9a640'), l=hexc('#ffe08a'))
GRIP = dict(d=hexc('#3e2616'), m=hexc('#6e4628'))
BELT = dict(d=hexc('#3e2818'), m=hexc('#6a4428'), l=hexc('#8e623a'))

# Mantos da loja: cores bem diferentes entre si e um enfeite na cabeça.
ARMORS = {
    '': dict(cape=('#5a1418', '#a02630', '#d84a4a', '#ff9a8a'), extra=None),                       # Andarilho
    '_bronze': dict(cape=('#6a2c10', '#b0541a', '#ee8a2a', '#ffd070'), extra='circlet', scarf=('#8a5a10', '#e0a020', '#ffd050', '#fff0b0')),            # Sol Nascente
    '_negra': dict(cape=('#0c0d12', '#1e2028', '#3a3e4c', '#62ffa0'), extra='helm', scarf=('#0e4a2a', '#1fa052', '#5ae08a', '#b0ffd0')),                # Aço Negro
    '_real': dict(cape=('#8c8470', '#d8d0bc', '#f6f2e6', '#ffffff'), extra='crown', scarf=('#14286e', '#2a4cc0', '#5a86f0', '#a8c4ff')),
}


# ----------------------------------------------------------------- corpo
def body_profile(v):
    """Meia-largura relativa do corpo na altura v (0 = chão, 1 = topo)."""
    if v < 0 or v > 1:
        return 0.0
    if v >= 0.36:
        k = (v - 0.36) / 0.64
        w = math.sqrt(max(0.0, 1 - k ** 2.2))
    else:
        w = 1.0 - 0.06 * ((0.36 - v) / 0.36) ** 2
    if v < 0.1:
        w *= 0.82 + 0.18 * (v / 0.1)
    return w


def body_geom(p):
    melt = p.get('melt', 0.0)
    W = 13.0 * p.get('sx', 1.0) * (1 + 0.8 * melt)
    H = 25.0 * p.get('sy', 1.0) * (1 - 0.8 * melt)
    bx = CX + p.get('dx', 0.0)
    by = G - p.get('dy', 0.0)
    return W, H, bx, by


def body_at(p, v):
    """Centro x e meia-largura do corpo na altura v."""
    W, H, bx, by = body_geom(p)
    wob = 1 + 0.035 * math.sin(p.get('t', 0.0) * 2.0 + v * 7.0)
    return bx + p.get('lean', 0.0) * (v ** 1.4), W * body_profile(v) * wob


def draw_body(img, p):
    W, H, bx, by = body_geom(p)
    arr = np.zeros((FH, FW, 4), np.uint8)
    hl = p.get('hl', 0.0)  # clarão (golpe carregado)
    for y in range(FH):
        v = (by - y - 0.5) / H
        if v < 0 or v > 1:
            continue
        c, w = body_at(p, v)
        if w <= 0.3:
            continue
        for x in range(int(c - w - 1), int(c + w + 2)):
            if x < 0 or x >= FW:
                continue
            nx = (x + 0.5 - c) / w
            if abs(nx) > 1:
                continue
            # "normal" de uma gota: luz de cima e um pouco da esquerda
            nz = math.sqrt(max(0.0, 1 - nx * nx))
            light = 0.5 + 0.42 * (v - 0.45) - 0.22 * nx + 0.25 * nz
            rim = abs(nx) ** 3
            light -= 0.35 * rim
            if v < 0.12:
                light -= 0.25 * (1 - v / 0.12)
            # núcleo translúcido mais claro
            core = math.exp(-((nx + 0.1) ** 2 * 3 + (v - 0.4) ** 2 * 10))
            light += 0.18 * core
            light += hl * 0.35
            idx = int(np.clip(light * 5.0, 0, 4.4))
            col = BODY[idx]
            a = 238 if idx in (2, 3) else 255   # um pouco translúcido no meio
            arr[y, x] = col[:3] + (a,)
    img.alpha_composite(Image.fromarray(arr, 'RGBA'))
    # bolhas internas e brilho especular
    t = p.get('t', 0.0)
    for (u, vv, r) in ((-0.35, 0.3, 1), (0.25, 0.22, 1), (0.05, 0.12, 0)):
        c, w = body_at(p, vv)
        yy = by - vv * H + math.sin(t + u * 5) * 0.6
        x = c + u * w
        if r:
            ellipse(img, x, yy, 1.1, 1.1, BODY[4])
            px(img, x - 0.5, yy - 0.5, BODY[5])
        else:
            px(img, x, yy, BODY[4])
    if p.get('melt', 0.0) < 0.6:
        c, w = body_at(p, 0.8)
        hy = by - 0.8 * H
        ellipse(img, c - w * 0.42, hy, 2.2, 1.4, BODY[5])
        px(img, c - w * 0.42 - 1, hy - 1, (255, 255, 255, 255))
        c2, w2 = body_at(p, 0.62)
        px(img, c2 - w2 * 0.72, by - 0.62 * H, BODY[5])


def body_point(p, v, nx):
    W, H, bx, by = body_geom(p)
    c, w = body_at(p, v)
    return (c + nx * w, by - v * H)


# ----------------------------------------------------------------- rosto
def draw_face(img, p):
    W, H, bx, by = body_geom(p)
    if p.get('melt', 0.0) > 0.7:
        return
    ev = p.get('eye_v', 0.58)
    c, w = body_at(p, ev)
    look = p.get('look', 2.2)
    ey = by - ev * H
    sep = 4.6 * min(1.25, p.get('sx', 1.0))
    eyes = p.get('eyes', 'open')
    sy = p.get('sy', 1.0)
    for side in (-1, 1):
        ex = c + look + side * sep
        if eyes in ('open', 'wide', 'angry', 'focus'):
            ry = (3.4 if eyes == 'wide' else 3.0) * min(1.25, max(0.7, sy))
            rx = 2.3 if eyes != 'wide' else 2.6
            if eyes == 'focus':
                ry *= 0.7
            ellipse(img, ex, ey, rx, ry, EYE)
            px(img, ex - 1, ey - ry * 0.45, (255, 255, 255, 255))
            px(img, ex - 1, ey - ry * 0.45 + 1, (230, 245, 255, 255))
            px(img, ex + 0.6, ey + ry * 0.45, BODY[4])
            if eyes == 'angry':  # sobrancelha de determinação: corta o canto de cima do olho
                for k in range(4):
                    px(img, ex - side * (1.6 - k), ey - ry - 0.6 + k * 0.5, BODY[3])
                line(img, (ex - side * 2.8, ey - ry - 1.2), (ex + side * 1.6, ey - ry + 1.0), EYE)
        elif eyes == 'blink' or eyes == 'dead':
            line(img, (ex - 2, ey), (ex + 2, ey), EYE)
        elif eyes == 'happy':
            line(img, (ex - 2, ey + 1), (ex, ey - 1), EYE)
            line(img, (ex, ey - 1), (ex + 2, ey + 1), EYE)
        elif eyes == 'hurt':
            d = side
            line(img, (ex - 2 * d, ey - 2), (ex + 1.5 * d, ey), EYE)
            line(img, (ex + 1.5 * d, ey), (ex - 2 * d, ey + 2), EYE)
    # bochechas
    if eyes in ('open', 'happy', 'wide', 'blink'):
        for side in (-1, 1):
            px(img, c + look + side * (sep + 2.2), ey + 3.2, BLUSH)
    # boca
    mouth = p.get('mouth', 0)
    my = ey + 4.0 * min(1.2, sy)
    mx = c + look
    if mouth == 1:      # grito do golpe
        ellipse(img, mx, my + 0.5, 1.6, 1.3, MOUTH)
        px(img, mx, my + 1, hexc('#d0567a'))
    elif mouth == 2:    # dor
        line(img, (mx - 1.5, my + 1), (mx + 1.5, my + 1), MOUTH)
    elif mouth == 3:    # sorriso
        px(img, mx - 1, my, MOUTH); px(img, mx, my + 1, MOUTH); px(img, mx + 1, my, MOUTH)
    else:
        px(img, mx - 0.5, my, MOUTH); px(img, mx + 0.5, my, MOUTH)


# ----------------------------------------------------------------- roupas
def cape_colors(armor):
    return [hexc(c) for c in ARMORS[armor]['cape']]


def scarf_colors(armor):
    a = ARMORS[armor]
    return [hexc(c) for c in a.get('scarf', a['cape'])]


def draw_cape_back(img, p, armor):
    """Capa presa no cachecol, caindo atrás do corpo; 'cape' (0..1+) é o vento/balanço."""
    if p.get('melt', 0.0) > 0.5 or p.get('nocape', False):
        return
    W, H, bx, by = body_geom(p)
    cc = cape_colors(armor)
    fl = p.get('cape', 0.3)
    t = p.get('t', 0.0)
    a0 = body_point(p, 0.62, -0.55)
    a1 = body_point(p, 0.36, -1.0)
    ground = by + 1 - p.get('cape_lift', 0.0)
    tipx = bx - W * 0.9 - 4 - fl * 12
    tipy = min(ground, by - 2 - fl * 9)
    wav = math.sin(t * 1.7) * 1.5
    pts = [a0, (a0[0] - 6 - fl * 6, a0[1] + 2 + wav * 0.3), (tipx - 3 + wav, tipy - 4 + wav),
           (tipx + wav, tipy + 1), (tipx + 6, tipy + 2 - wav * 0.5), (a1[0] - 1, min(ground, a1[1] + 9)), a1]
    poly(img, pts, cc[1])
    # dobra mais escura
    poly(img, [(a0[0] - 2, a0[1] + 2), (tipx + 2 + wav, tipy - 1), (tipx + 5, tipy + 1), (a1[0] - 1, a1[1] + 4)], cc[0])
    line(img, (a0[0] - 5 - fl * 5, a0[1] + 3), (tipx - 2 + wav, tipy - 3 + wav), cc[2])


def draw_cloak(img, p, armor):
    """Manto que cobre as costas do slime (por cima do corpo), como na arte de referência."""
    if p.get('melt', 0.0) > 0.45:
        return
    cc = cape_colors(armor)
    W, H, bx, by = body_geom(p)
    for y in range(int(by - 0.95 * H), int(by - 0.36 * H) + 1):
        v = (by - y - 0.5) / H
        if v < 0.36 or v > 0.95:
            continue
        c, w = body_at(p, v)
        edge = -0.42 - 0.35 * ((v - 0.36) / 0.59) ** 1.5   # mais estreito em cima
        for x in range(int(c - w - 1), int(c + 1)):
            nx = (x + 0.5 - c) / max(0.5, w)
            if nx < -1.04 or nx > edge:
                continue
            col = cc[1]
            if nx > edge - 0.12:
                col = cc[2]
            elif nx < -0.86:
                col = cc[0]
            px(img, x, y, col)


def draw_scarf(img, p, armor):
    if p.get('melt', 0.0) > 0.45:
        return
    sc = scarf_colors(armor)
    W, H, bx, by = body_geom(p)
    v0, v1 = 0.29, 0.39
    for y in range(int(by - v1 * H), int(by - v0 * H) + 2):
        v = (by - y - 0.5) / H
        if v < v0 or v > v1:
            continue
        c, w = body_at(p, v)
        for x in range(int(c - w - 1), int(c + w + 2)):
            nx = (x + 0.5 - c) / max(0.5, w)
            if abs(nx) > 1.04:
                continue
            k = (v - v0) / (v1 - v0)
            col = sc[2] if k > 0.65 else sc[1]
            if abs(nx) > 0.82:
                col = sc[0]
            px(img, x, y, col)
    # dobra na frente
    c, w = body_at(p, 0.33)
    yb = by - 0.33 * H
    px(img, c + w * 0.35, yb, sc[0]); px(img, c + w * 0.36, yb + 1, sc[0])
    # nó atrás com duas pontas que balançam
    kx, ky = body_point(p, 0.35, -1.0)
    fl = p.get('cape', 0.3)
    t = p.get('t', 0.0)
    ellipse(img, kx - 0.5, ky, 2.0, 1.8, sc[1])
    px(img, kx - 1, ky - 1, sc[2])
    for j, (ln, ph) in enumerate(((9, 0.0), (7, 1.4))):
        wv = math.sin(t * 2.3 + ph) * 1.6
        ex = kx - 2 - ln * (0.45 + fl * 0.55)
        ey = ky + 2 + ln * (0.75 - fl * 0.55) + wv * 0.4 + j * 1.5
        poly(img, [(kx - 1, ky - 1), (ex, ey + wv * 0.3 - 1), (ex - 1, ey + 1.5), (kx, ky + 1.5)], sc[1] if j == 0 else sc[0])


def draw_belt(img, p):
    if p.get('melt', 0.0) > 0.4:
        return
    W, H, bx, by = body_geom(p)
    v0, v1 = 0.15, 0.21
    for y in range(int(by - v1 * H), int(by - v0 * H) + 2):
        v = (by - y - 0.5) / H
        if v < v0 or v > v1:
            continue
        c, w = body_at(p, v)
        for x in range(int(c - w - 1), int(c + w + 2)):
            nx = (x + 0.5 - c) / max(0.5, w)
            if abs(nx) > 1.02:
                continue
            col = BELT['l'] if (v - v0) / (v1 - v0) > 0.6 else BELT['m']
            if abs(nx) > 0.85:
                col = BELT['d']
            px(img, x, y, col)
    bxp, byp = body_point(p, 0.18, 0.42)
    poly(img, [(bxp - 1.5, byp - 1.5), (bxp + 1.5, byp - 1.5), (bxp + 1.5, byp + 1.5), (bxp - 1.5, byp + 1.5)], GOLD['m'])
    px(img, bxp, byp, GOLD['d'])
    px(img, bxp - 1, byp - 1, GOLD['l'])


def draw_headgear(img, p, armor):
    extra = ARMORS[armor]['extra']
    if not extra or p.get('melt', 0.0) > 0.3:
        return
    W, H, bx, by = body_geom(p)
    c, w = body_at(p, 0.96)
    top = by - H
    cc = cape_colors(armor)
    if extra == 'crown':
        base = top + 3
        poly(img, [(c - 5, base), (c + 5, base), (c + 5, base - 2), (c - 5, base - 2)], GOLD['m'])
        for k in (-4, 0, 4):
            poly(img, [(c + k - 1.5, base - 2), (c + k + 1.5, base - 2), (c + k, base - 5)], GOLD['m'])
            px(img, c + k, base - 4, GOLD['l'])
        px(img, c, base - 1, hexc('#e03050'))
        line(img, (c - 5, base - 2), (c + 5, base - 2), GOLD['l'])
    elif extra == 'circlet':
        base = top + 4
        line(img, (c - 7, base + 1), (c + 7, base + 1), GOLD['d'])
        line(img, (c - 7, base), (c + 7, base), GOLD['m'])
        ellipse(img, c + 2, base, 1.6, 1.6, hexc('#ff6a2a'))
        px(img, c + 1.5, base - 0.5, hexc('#fff0a0'))
    elif extra == 'helm':
        for y in range(int(top) - 1, int(top + 0.24 * H) + 1):
            v = (by - y - 0.5) / H
            if v < 0.76:
                continue
            cx2, w2 = body_at(p, v)
            for x in range(int(cx2 - w2 - 1), int(cx2 + w2 + 2)):
                nx = (x + 0.5 - cx2) / max(0.5, w2)
                if abs(nx) > 1.08 or v > 1.04:
                    continue
                col = hexc('#3a3e4c') if nx > -0.2 else hexc('#24262e')
                if y <= top + 1:
                    col = hexc('#5a6070')
                px(img, x, y, col)
        hy = top + 0.24 * H
        line(img, (c - w * 3.2, hy), (c + w * 3.2, hy), hexc('#14151a'))
        poly(img, [(c, top - 4), (c + 2, top), (c - 2, top)], cc[3])


# ----------------------------------------------------------------- espadão
def rot(pt, a):
    ca, sa = math.cos(a), math.sin(a)
    return (pt[0] * ca - pt[1] * sa, pt[0] * sa + pt[1] * ca)


def sword_tip(p):
    hx, hy = hand_pos(p)
    a = math.radians(p.get('wpn', 0.0))
    L = 40 * p.get('wscale', 1.0)
    return hx + math.cos(a) * L, hy + math.sin(a) * L


def draw_sword(img, p):
    if p.get('nosword', False):
        return
    hx, hy = hand_pos(p)
    a = math.radians(p.get('wpn', 0.0))
    s = p.get('wscale', 1.0)
    glow = p.get('glow', 0.0)

    def T(x, y):
        q = rot((x, y), a)
        return (hx + q[0], hy + q[1])

    L = 40 * s
    bw = 3.3 * (1 + (s - 1) * 0.6)
    # lâmina (com ponta) — parte de cima clara, de baixo escura
    blade = [T(5, -bw), T(L - 5, -bw), T(L, 0), T(L - 5, bw), T(5, bw)]
    if glow > 0.05:
        gm = tuple(int(STEEL['m'][i] + (GOLD['l'][i] - STEEL['m'][i]) * glow) for i in range(3)) + (255,)
        gl = (255, 255, 255, 255)
    else:
        gm, gl = STEEL['m'], STEEL['l']
    poly(img, blade, gm)
    poly(img, [T(5, -bw), T(L - 5, -bw), T(L, 0), T(5, -0.3)], gl)
    poly(img, [T(5, bw * 0.4), T(L - 5, bw * 0.4), T(L - 1, 0.4), T(L - 5, bw), T(5, bw)], STEEL['d'])
    line(img, T(7, 0), T(L - 7, 0), STEEL['f'])
    # guarda, punho e pomo
    poly(img, [T(3, -7.5), T(6, -7.5), T(6, 7.5), T(3, 7.5)], GOLD['m'])
    line(img, T(3, -7.5), T(3, 7.5), GOLD['d'])
    px(img, *T(4.5, -7), GOLD['l'])
    px(img, *T(4.5, 0), hexc('#3ad0c8'))
    poly(img, [T(-5, -1.3), T(3, -1.3), T(3, 1.3), T(-5, 1.3)], GRIP['m'])
    for k in (-3, -1, 1):
        px(img, *T(k, 0), GRIP['d'])
    ellipse(img, *T(-6.5, 0), 1.8, 1.8, GOLD['m'])
    px(img, *T(-7, -0.6), GOLD['l'])


def sword_glow(p):
    """Brilho em volta da lâmina (carga, Lâmina Colossal). Desenhado depois do contorno."""
    glow = p.get('glow', 0.0)
    if glow <= 0.05 or p.get('nosword', False):
        return None
    lay = new(FW, FH)
    hx, hy = hand_pos(p)
    tx, ty = sword_tip(p)
    line(lay, (hx, hy), (tx, ty), (255, 230, 140, 255), w=7)
    lay = lay.filter(ImageFilter.BoxBlur(3))
    a = np.asarray(lay).copy()
    a[..., 3] = (a[..., 3].astype(np.float32) * 0.75 * min(1.0, glow)).astype(np.uint8)
    return Image.fromarray(a, 'RGBA')


def draw_smear(img, p):
    sm = p.get('smear')
    if not sm or p.get('nosword', False):
        return
    hx, hy = hand_pos(p)
    a0, a1 = sm
    if abs(a1 - a0) < 8:
        return
    r_out = 42 * p.get('wscale', 1.0)
    r_in = 14
    steps = 18
    prev = None
    for k in range(steps + 1):
        u = k / steps
        aa = math.radians(a0 + (a1 - a0) * u)
        th = 10 * (0.25 + 0.75 * u)
        p_out = (hx + math.cos(aa) * r_out, hy + math.sin(aa) * r_out)
        p_in = (hx + math.cos(aa) * (r_out - th), hy + math.sin(aa) * (r_out - th))
        if prev:
            col = (150, 255, 120, int(50 + 130 * u)) if u < 0.85 else (225, 255, 200, 220)
            poly(img, [prev[0], prev[1], p_out, p_in], col)
        prev = (p_in, p_out)
    for k in range(steps + 1):
        u = k / steps
        if u < 0.4:
            continue
        aa = math.radians(a0 + (a1 - a0) * u)
        px(img, hx + math.cos(aa) * r_out, hy + math.sin(aa) * r_out, (255, 255, 255, 255))


def hand_pos(p):
    W, H, bx, by = body_geom(p)
    hx, hy = p.get('hand', (13, -10))
    return bx + hx * (0.6 + 0.4 * p.get('sx', 1.0)), by + hy * (0.6 + 0.4 * p.get('sy', 1.0))


def draw_arm(img, p):
    """Braço de gosma que sai do corpo e segura o punho."""
    if p.get('nosword', False) and not p.get('potion'):
        return
    W, H, bx, by = body_geom(p)
    hx, hy = hand_pos(p)
    # ponto de saída: lado do corpo mais perto da mão
    v = min(0.75, max(0.25, (by - hy) / max(1.0, H)))
    c, w = body_at(p, v)
    side = 1 if hx >= c else -1
    sx0, sy0 = c + side * w * 0.6, by - v * H
    n = 10
    for k in range(n + 1):
        u = k / n
        x = sx0 + (hx - sx0) * u
        y = sy0 + (hy - sy0) * u + math.sin(u * math.pi) * 1.5
        r = 3.0 - 1.4 * u
        ellipse(img, x, y, r, r, BODY[3] if u > 0.3 else BODY[2])
    ellipse(img, hx, hy, 2.6, 2.6, BODY[3])


def draw_hand_front(img, p):
    if p.get('nosword', False):
        return
    hx, hy = hand_pos(p)
    ellipse(img, hx, hy, 2.4, 2.2, BODY[3])
    px(img, hx - 1, hy - 1, BODY[4])


def draw_potion(img, p):
    if not p.get('potion'):
        return
    W, H, bx, by = body_geom(p)
    x, y = bx + p.get('lean', 0) - 1, by - H - 6 + p.get('potion_dy', 0)
    poly(img, [(x - 3, y), (x + 3, y), (x + 3, y + 5), (x - 3, y + 5)], hexc('#d8364a'))
    px(img, x - 2, y + 1, hexc('#ff9aa8'))
    poly(img, [(x - 1, y - 3), (x + 1, y - 3), (x + 1, y), (x - 1, y)], hexc('#cfe8f0'))
    px(img, x, y - 4, hexc('#8a5a32'))


def draw_drops(img, p):
    d = p.get('drops', 0.0)
    if d <= 0.05:
        return
    W, H, bx, by = body_geom(p)
    for k, (ox, oy) in enumerate(((-1.2, -0.6), (1.1, -0.9), (-0.7, -1.3), (1.4, -0.3), (0.2, -1.5))):
        x = bx + ox * W * (0.8 + d * 0.6)
        y = by - H * 0.4 + oy * 10 * d + d * d * 14
        r = 1.6 if k % 2 else 1.2
        ellipse(img, x, y, r, r * 1.2, BODY[3])
        px(img, x - 0.4, y - 0.6, BODY[5])


# ----------------------------------------------------------------- render
def render(p, armor):
    img = new(FW, FH)
    behind = p.get('wb', 0) > 0.5
    draw_cape_back(img, p, armor)
    if behind:
        draw_arm(img, p)
        draw_sword(img, p)
    draw_body(img, p)
    draw_belt(img, p)
    draw_cloak(img, p, armor)
    draw_scarf(img, p, armor)
    draw_headgear(img, p, armor)
    draw_face(img, p)
    if not behind:
        draw_arm(img, p)
        draw_sword(img, p)
        draw_hand_front(img, p)
    draw_potion(img, p)
    draw_drops(img, p)
    img = outline(img, OUTLINE)
    out = new(FW, FH)
    g = sword_glow(p)
    sm = new(FW, FH)
    draw_smear(sm, p)
    out.alpha_composite(sm)
    if g is not None:
        out.alpha_composite(g)
    out.alpha_composite(img)
    if p.get('flash', 0) > 0:
        a = np.asarray(out).copy()
        m = a[..., 3] > 0
        k = p['flash']
        a[..., :3][m] = (a[..., :3][m] * (1 - k) + 255 * k).astype(np.uint8)
        out = Image.fromarray(a, 'RGBA')
    # nada passa da linha do chão: a ponta do espadão parece cravada no chão
    a = np.asarray(out).copy()
    a[G + 3:, :, 3] = 0
    a[G + 1:G + 3, :, 3] = (a[G + 1:G + 3, :, 3] * 0.6).astype(np.uint8)
    out = Image.fromarray(a, 'RGBA')
    fade = p.get('fade', 1.0)
    if fade < 1.0:
        out = recolor_alpha(out, fade)
    return out


# ----------------------------------------------------------------- poses
def U(base, **kw):
    q = dict(base)
    q.update(kw)
    return q


REST = dict(sx=1.0, sy=1.0, lean=0.0, dy=0.0, dx=0.0, hand=(14, -9), wpn=-58.0, cape=0.25, eyes='open', mouth=0, look=2.2, glow=0.0, wscale=1.0, wb=0, drops=0.0, hl=0.0,
            flash=0.0, fade=1.0, melt=0.0, potion_dy=0.0, cape_lift=0.0)


def anims():
    A = {}
    B = REST
    # parado: respira (sobe e desce, amassa um pouquinho); pisca no fim
    idle = []
    for i in range(8):
        s = math.sin(i / 8 * 2 * math.pi)
        idle.append(U(B, sx=1.0 + 0.035 * s, sy=1.0 - 0.04 * s, hand=(14, -9 + 0.8 * s), wpn=-58 + 2 * s, cape=0.25 + 0.08 * s,
                      eyes='blink' if i == 6 else 'open'))
    A['idle'] = idle
    # corrida: o slime vai quicando (comprime no chão, estica no ar), espada para frente
    run = []
    for i in range(8):
        ph = i / 8 * 2 * math.pi
        up = max(0.0, math.sin(ph))
        down = max(0.0, -math.sin(ph))
        run.append(U(B, sx=1.0 - 0.12 * up + 0.16 * down, sy=1.0 + 0.14 * up - 0.16 * down, dy=5.0 * up, lean=3.5 + 1.5 * up,
                     hand=(15, -11 + 2 * down), wpn=-28 + 8 * math.sin(ph), cape=0.85 + 0.15 * math.sin(ph), look=3.0, eyes='focus' if i in (2, 3) else 'open'))
    A['run'] = run
    A['run_start'] = [U(B, sx=1.15, sy=0.86, lean=-1, cape=0.4), U(B, sx=0.9, sy=1.1, lean=4, dy=2, cape=0.7, wpn=-35, hand=(15, -11)), run[1]]
    A['run_stop'] = [U(B, sx=1.2, sy=0.84, lean=-4, cape=1.0, wpn=-40), U(B, sx=1.08, sy=0.92, lean=-2, cape=0.6, wpn=-50), U(B, sx=0.97, sy=1.03, lean=1, cape=0.35)]
    A['jump'] = [U(B, sx=1.25, sy=0.78, cape=0.3, eyes='focus'), U(B, sx=0.8, sy=1.28, lean=1, cape=0.9, hand=(12, -14), wpn=-75, eyes='wide')]
    A['fall'] = [U(B, sx=0.92, sy=1.12, cape=1.1, hand=(13, -16), wpn=-82, eyes='wide', look=1.5),
                 U(B, sx=0.95, sy=1.09, cape=1.25, hand=(13, -16.5), wpn=-80, eyes='wide', look=1.5)]
    A['land'] = [U(B, sx=1.38, sy=0.68, cape=0.6, drops=0.4, eyes='blink'), U(B, sx=0.9, sy=1.12, cape=0.4, drops=0.8), U(B, sx=1.05, sy=0.96, drops=0.0)]
    A['hurt'] = [U(B, sx=1.3, sy=0.75, lean=-6, eyes='hurt', mouth=2, wpn=-20, hand=(10, -6), drops=0.3, flash=0.3, cape=0.9),
                 U(B, sx=0.85, sy=1.15, lean=-3, eyes='hurt', mouth=2, wpn=-35, hand=(11, -8), drops=0.9, cape=0.7),
                 U(B, sx=1.05, sy=0.95, eyes='blink', cape=0.4)]
    A['interact'] = [U(B, lean=5, sx=1.05, sy=0.95, hand=(10, -6), wpn=-80, eyes='open'), U(B, lean=7, sx=0.95, sy=1.06, hand=(10, -6), wpn=-85, eyes='happy', mouth=3),
                     U(B, lean=5, sx=1.03, sy=0.97, hand=(10, -6), wpn=-82, eyes='happy', mouth=3), U(B)]
    A['use_item'] = [U(B, hand=(16, -4), wpn=10, potion=True, potion_dy=4), U(B, sx=0.9, sy=1.12, hand=(16, -4), wpn=10, potion=True, potion_dy=-2, eyes='happy', mouth=3),
                     U(B, sx=1.15, sy=0.88, hand=(16, -4), wpn=10, potion=True, potion_dy=3, eyes='happy', mouth=1, hl=0.4),
                     U(B, sx=0.95, sy=1.05, hand=(16, -4), wpn=10, eyes='happy', mouth=3, hl=0.25), U(B)]
    A['climb'] = [U(B, sy=1.18, sx=0.86, hand=(-6, -18), wpn=-120, wb=1, look=0, cape=0.2, eyes='focus'),
                  U(B, sy=0.92, sx=1.05, hand=(-6, -15), wpn=-118, wb=1, look=0, cape=0.15, eyes='focus'),
                  U(B, sy=1.12, sx=0.9, hand=(-6, -17), wpn=-121, wb=1, look=0, cape=0.2, eyes='focus'),
                  U(B, sy=0.95, sx=1.03, hand=(-6, -15), wpn=-119, wb=1, look=0, cape=0.15, eyes='focus')]
    # morte: derrete numa poça e some (sem nada gráfico)
    A['death'] = [U(B, eyes='hurt', mouth=2, sx=1.2, sy=0.8, wpn=-10, hand=(12, -6)),
                  U(B, eyes='dead', melt=0.25, wpn=5, hand=(14, -3)),
                  U(B, eyes='dead', melt=0.55, wpn=8, hand=(16, -2), drops=0.5),
                  U(B, eyes='dead', melt=0.85, wpn=4, hand=(18, -1.5), drops=0.8),
                  U(B, eyes='dead', melt=1.0, wpn=2, hand=(19, -1.5)),
                  U(B, eyes='dead', melt=1.0, wpn=2, hand=(19, -1.5)),
                  U(B, eyes='dead', melt=1.0, wpn=2, hand=(19, -1.5), fade=0.6),
                  U(B, eyes='dead', melt=1.0, wpn=2, hand=(19, -1.5), fade=0.3)]

    # ---------------- golpes do Espadão (frames ativos em weapons_data.gd)
    # Corte Leve (Nv1): rápido, de cima para a frente
    A['atk1'] = [U(B, sx=1.08, sy=0.94, lean=-2, hand=(6, -18), wpn=-135, eyes='angry'),
                 U(B, sx=1.12, sy=0.9, lean=-3, hand=(4, -19), wpn=-150, eyes='angry'),
                 U(B, sx=0.92, sy=1.08, lean=4, hand=(13, -15), wpn=-60, eyes='angry', mouth=1),
                 U(B, sx=1.2, sy=0.85, lean=7, hand=(18, -8), wpn=25, eyes='angry', mouth=1, smear=(-150, 25)),
                 U(B, sx=1.15, sy=0.88, lean=6, hand=(18, -6), wpn=42, eyes='angry'),
                 U(B, sx=1.05, sy=0.96, lean=3, hand=(16, -8), wpn=20, eyes='angry'),
                 U(B, lean=1, hand=(15, -9), wpn=-30)]
    # 2º golpe do combo: corte de baixo para cima
    A['atk2'] = [U(B, sx=1.15, sy=0.86, lean=4, hand=(16, -5), wpn=50, eyes='angry'),
                 U(B, sx=1.18, sy=0.84, lean=5, hand=(15, -4), wpn=65, eyes='angry'),
                 U(B, sx=0.88, sy=1.15, lean=5, hand=(16, -18), wpn=-40, eyes='angry', mouth=1, smear=(65, -40)),
                 U(B, sx=0.86, sy=1.18, lean=3, hand=(12, -22), wpn=-100, eyes='angry', mouth=1, smear=(-40, -100)),
                 U(B, sx=0.95, sy=1.06, lean=2, hand=(11, -20), wpn=-110, eyes='angry'),
                 U(B, sx=1.02, sy=0.98, hand=(13, -14), wpn=-80),
                 U(B, hand=(14, -10), wpn=-60)]
    # 3º golpe do combo (Combo Triplo, Nv3): pirueta e golpe por cima, com pulinho
    A['atk3'] = [U(B, sx=1.2, sy=0.82, lean=-4, hand=(-4, -16), wpn=-165, eyes='angry', cape=0.6),
                 U(B, sx=0.85, sy=1.2, lean=-2, dy=5, hand=(-2, -24), wpn=-120, eyes='angry', mouth=1, cape=0.9),
                 U(B, sx=0.82, sy=1.22, lean=2, dy=8, hand=(6, -26), wpn=-90, eyes='angry', mouth=1, cape=1.0),
                 U(B, sx=1.0, sy=1.0, lean=8, dy=4, hand=(18, -14), wpn=-10, eyes='angry', mouth=1, smear=(-120, -10), cape=1.1),
                 U(B, sx=1.35, sy=0.72, lean=9, dy=0, hand=(20, -4), wpn=55, eyes='angry', mouth=1, smear=(-10, 55), drops=0.5, cape=0.8),
                 U(B, sx=1.2, sy=0.84, lean=6, hand=(19, -4), wpn=58, eyes='angry', drops=0.8),
                 U(B, sx=1.05, sy=0.96, lean=3, hand=(17, -7), wpn=30),
                 U(B, hand=(15, -9), wpn=-20)]
    # Golpe Pesado (Nv2): grande preparação para trás e pancada no chão
    A['heavy'] = [U(B, sx=1.1, sy=0.92, lean=-4, hand=(2, -18), wpn=-140, eyes='angry'),
                  U(B, sx=0.88, sy=1.14, lean=-7, hand=(-6, -22), wpn=-170, eyes='angry', cape=0.5),
                  U(B, sx=0.86, sy=1.16, lean=-8, hand=(-7, -23), wpn=-178, eyes='angry', cape=0.5, hl=0.15),
                  U(B, sx=0.95, sy=1.1, lean=6, hand=(10, -24), wpn=-80, eyes='angry', mouth=1, smear=(-178, -80), cape=0.8),
                  U(B, sx=1.4, sy=0.68, lean=10, hand=(21, -5), wpn=60, eyes='angry', mouth=1, smear=(-80, 60), drops=0.6, cape=1.0),
                  U(B, sx=1.32, sy=0.74, lean=9, hand=(21, -4), wpn=64, eyes='angry', drops=0.9),
                  U(B, sx=1.15, sy=0.86, lean=6, hand=(20, -5), wpn=60, eyes='angry'),
                  U(B, sx=1.05, sy=0.95, lean=3, hand=(17, -8), wpn=20),
                  U(B, hand=(15, -9), wpn=-30)]
    # Contra-Golpe (Nv4): depois da esquiva, uma estocada rápida, esticando o corpo
    A['counter'] = [U(B, sx=1.25, sy=0.78, lean=-3, hand=(4, -8), wpn=-5, eyes='angry'),
                    U(B, sx=1.55, sy=0.72, lean=9, dx=6, hand=(24, -9), wpn=-3, eyes='angry', mouth=1, cape=1.1),
                    U(B, sx=1.6, sy=0.7, lean=10, dx=8, hand=(26, -9), wpn=-2, eyes='angry', mouth=1, cape=1.2),
                    U(B, sx=1.3, sy=0.8, lean=7, dx=6, hand=(22, -9), wpn=0, eyes='angry', cape=0.9),
                    U(B, sx=1.08, sy=0.94, lean=3, dx=2, hand=(17, -9), wpn=-20),
                    U(B, hand=(15, -9), wpn=-45)]
    # Corte Ascendente (Nv8): agacha e salta cortando para cima (joga o inimigo para o alto)
    A['uppercut'] = [U(B, sx=1.35, sy=0.68, lean=3, hand=(17, -3), wpn=70, eyes='angry'),
                     U(B, sx=1.4, sy=0.64, lean=4, hand=(18, -2), wpn=75, eyes='angry', hl=0.15),
                     U(B, sx=0.8, sy=1.3, lean=4, dy=6, hand=(16, -20), wpn=-30, eyes='angry', mouth=1, smear=(75, -30), cape=1.0),
                     U(B, sx=0.76, sy=1.34, lean=2, dy=12, hand=(10, -30), wpn=-95, eyes='angry', mouth=1, smear=(-30, -95), cape=1.2),
                     U(B, sx=0.88, sy=1.15, lean=1, dy=8, hand=(10, -27), wpn=-100, eyes='angry', cape=0.9),
                     U(B, sx=1.25, sy=0.8, dy=0, hand=(14, -14), wpn=-75, drops=0.5),
                     U(B, hand=(14, -10), wpn=-60)]
    # Ataque Carregado (Nv5): agacha com a espada para trás, brilhando
    ch = []
    for i in range(4):
        s = math.sin(i / 4 * 2 * math.pi)
        ch.append(U(B, sx=1.22 + 0.03 * s, sy=0.8 - 0.03 * s, lean=-5, hand=(-6, -14), wpn=-178 + 3 * s, eyes='focus', glow=0.55 + 0.25 * s,
                    hl=0.12 + 0.08 * s, cape=0.5 + 0.2 * s, t=i))
    A['charge'] = ch
    A['charge_rel'] = [U(B, sx=1.25, sy=0.78, lean=-5, hand=(-6, -14), wpn=-178, eyes='angry', glow=1.0),
                       U(B, sx=0.95, sy=1.08, lean=8, hand=(12, -22), wpn=-90, eyes='angry', mouth=1, glow=0.9, smear=(-178, -90), cape=1.0),
                       U(B, sx=1.45, sy=0.7, lean=12, dx=6, hand=(24, -8), wpn=20, eyes='angry', mouth=1, glow=0.7, smear=(-90, 20), cape=1.2),
                       U(B, sx=1.4, sy=0.72, lean=11, dx=8, hand=(24, -5), wpn=50, eyes='angry', glow=0.4, smear=(20, 50), drops=0.6),
                       U(B, sx=1.25, sy=0.82, lean=8, dx=7, hand=(22, -5), wpn=55, eyes='angry', drops=0.9),
                       U(B, sx=1.1, sy=0.92, lean=4, dx=4, hand=(18, -7), wpn=30),
                       U(B, hand=(15, -9), wpn=-30)]
    # Impacto no Chão (Nv6): pulinho com a espada para cima e cravada no chão
    A['ab1'] = [U(B, sx=1.3, sy=0.74, hand=(10, -12), wpn=-80, eyes='angry'),
                U(B, sx=0.8, sy=1.28, dy=10, hand=(6, -30), wpn=-92, eyes='angry', cape=1.0),
                U(B, sx=0.84, sy=1.22, dy=14, hand=(4, -32), wpn=-100, eyes='angry', mouth=1, cape=1.2, hl=0.2),
                U(B, sx=0.9, sy=1.15, dy=8, hand=(14, -22), wpn=10, eyes='angry', mouth=1, smear=(-100, 10), cape=1.1),
                U(B, sx=1.55, sy=0.62, dy=0, lean=4, hand=(20, -6), wpn=82, eyes='angry', mouth=1, smear=(10, 82), drops=0.6),
                U(B, sx=1.45, sy=0.66, lean=4, hand=(20, -6), wpn=84, eyes='angry', drops=1.0),
                U(B, sx=1.3, sy=0.74, lean=3, hand=(19, -6), wpn=82, eyes='angry'),
                U(B, sx=1.1, sy=0.9, lean=1, hand=(17, -8), wpn=40),
                U(B, hand=(15, -9), wpn=-30)]
    # Investida Gelatinosa (Nv7): o corpo se estica muito para frente atravessando os inimigos
    A['ab2'] = [U(B, sx=1.3, sy=0.76, lean=-6, hand=(2, -10), wpn=-10, eyes='angry', cape=0.4),
                U(B, sx=1.38, sy=0.72, lean=-7, hand=(0, -10), wpn=-8, eyes='angry', cape=0.4, hl=0.15),
                U(B, sx=1.1, sy=0.9, lean=4, dx=4, hand=(18, -10), wpn=-4, eyes='angry', mouth=1, cape=0.9),
                U(B, sx=1.95, sy=0.58, lean=14, dx=12, hand=(32, -9), wpn=-1, eyes='angry', mouth=1, cape=1.4),
                U(B, sx=2.0, sy=0.56, lean=15, dx=14, hand=(33, -9), wpn=0, eyes='angry', mouth=1, cape=1.5),
                U(B, sx=1.85, sy=0.6, lean=13, dx=12, hand=(31, -8), wpn=4, eyes='angry', cape=1.4),
                U(B, sx=1.3, sy=0.8, lean=6, dx=6, hand=(22, -8), wpn=20, eyes='angry', drops=0.6, cape=0.9),
                U(B, sx=0.95, sy=1.06, lean=1, dx=1, hand=(16, -9), wpn=-10, drops=1.0),
                U(B, sx=1.04, sy=0.97, hand=(15, -9), wpn=-40),
                U(B)]
    # Redemoinho (Nv9): gira com a espada à volta do corpo
    spin = [U(B, sx=1.15, sy=0.88, hand=(8, -14), wpn=-150, eyes='angry', cape=0.8)]
    for k in range(8):
        ang = -150 + (k + 1) * 45
        r = 18
        hx = math.cos(math.radians(ang)) * r * 0.45
        hy = -11 + math.sin(math.radians(ang)) * 3
        spin.append(U(B, sx=1.1 + 0.08 * (k % 2), sy=0.9 - 0.06 * (k % 2), lean=4 * math.cos(math.radians(ang)), hand=(hx, hy), wpn=ang,
                      eyes='angry', mouth=1 if k % 2 else 0, smear=(ang - 45, ang), wb=1 if math.sin(math.radians(ang)) < -0.5 and math.cos(math.radians(ang)) < 0 else 0,
                      cape=1.2, look=2.2 * math.cos(math.radians(ang)) + 0.5))
    spin.append(U(B, sx=1.15, sy=0.88, hand=(10, -12), wpn=-140, eyes='angry', cape=0.9))
    A['ab3'] = spin
    # Lâmina Colossal (Nv10): ergue a espada, ela cresce e brilha; o corte atravessa a tela
    big = [U(B, sx=1.1, sy=0.92, hand=(10, -14), wpn=-80, eyes='angry')]
    for k in range(6):
        u = (k + 1) / 6
        big.append(U(B, sx=0.92 - 0.04 * u, sy=1.1 + 0.06 * u, hand=(6, -26 - 2 * u), wpn=-92, wscale=1.0 + 0.45 * u, glow=0.4 + 0.6 * u,
                     hl=0.1 + 0.2 * u, eyes='angry' if k < 4 else 'focus', mouth=1 if k > 3 else 0, cape=0.6 + 0.4 * u, t=k))
    big += [U(B, sx=1.0, sy=1.05, lean=8, hand=(18, -18), wpn=-20, wscale=1.45, glow=1.0, eyes='angry', mouth=1, smear=(-92, -20), cape=1.2, flash=0.3),
            U(B, sx=1.5, sy=0.66, lean=12, hand=(24, -6), wpn=30, wscale=1.45, glow=1.0, eyes='angry', mouth=1, smear=(-20, 30), cape=1.3, drops=0.6),
            U(B, sx=1.45, sy=0.68, lean=11, hand=(24, -5), wpn=34, wscale=1.35, glow=0.8, eyes='angry', drops=1.0),
            U(B, sx=1.4, sy=0.7, lean=10, hand=(23, -5), wpn=34, wscale=1.25, glow=0.6, eyes='angry'),
            U(B, sx=1.3, sy=0.76, lean=8, hand=(22, -6), wpn=30, wscale=1.1, glow=0.3, eyes='angry'),
            U(B, sx=1.1, sy=0.9, lean=4, hand=(18, -8), wpn=10, wscale=1.0),
            U(B, hand=(15, -9), wpn=-30)]
    A['ab4'] = big
    # Esquiva: vira uma poça e desliza, depois volta a ser slime
    A['dodge'] = [U(B, sx=1.3, sy=0.75, lean=3, hand=(10, -6), wpn=-10, eyes='focus', cape=0.6),
                  U(B, sx=1.9, sy=0.38, lean=4, hand=(8, -3), wpn=-2, eyes='focus', cape=1.0, cape_lift=0, drops=0.2),
                  U(B, sx=2.0, sy=0.34, lean=5, hand=(6, -3), wpn=0, eyes='focus', cape=1.1),
                  U(B, sx=1.95, sy=0.36, lean=5, hand=(6, -3), wpn=0, eyes='focus', cape=1.1),
                  U(B, sx=1.6, sy=0.5, lean=4, hand=(8, -4), wpn=-4, eyes='focus', cape=0.9),
                  U(B, sx=0.88, sy=1.2, lean=2, hand=(13, -12), wpn=-40, eyes='open', cape=0.6, drops=0.5),
                  U(B, sx=1.06, sy=0.95, hand=(14, -9), wpn=-55, cape=0.35)]
    return A


FPS = dict(idle=7, run=12, run_start=14, run_stop=12, jump=10, fall=8, land=16, hurt=12, death=9, interact=12, use_item=9, climb=9,
           atk1=16, atk2=15, atk3=14, heavy=13, counter=18, uppercut=15, charge=10, charge_rel=16, ab1=14, ab2=16, ab3=16, ab4=14, dodge=22)
LOOPS = {'idle', 'run', 'fall', 'climb', 'charge'}


def build(armor):
    A = anims()
    rows, meta = [], {}
    for name, keys in A.items():
        sm = smooth_params(keys, name in LOOPS, sub=SUB, extra=pose_extra)
        frames = []
        for i, q in enumerate(sm):
            q = dict(q)
            q.setdefault('t', 0.0)
            q['t'] = q['t'] + i * 0.55
            frames.append(render(q, armor))
        # quadros em sequência, WRAP por linha (folha compacta, até ~4096 px: boa para celular)
        meta[name] = dict(start=len(rows), frames=len(frames), fps=FPS.get(name, 12) * SUB, loop=name in LOOPS)
        rows += frames
    grid = [rows[k:k + WRAP] for k in range(0, len(rows), WRAP)]
    return grid, meta


# ----------------------------------------------------------------- efeitos e ícones
def _save_strip(name, frames, fps, loop=False, folder='effects'):
    d = os.path.join(ROOT, 'assets', folder)
    w, h = frames[0].size
    st = new(w * len(frames), h)
    for i, f in enumerate(frames):
        st.alpha_composite(f, (i * w, 0))
    st.save(os.path.join(d, name + '.png'))
    return f'{folder}/{name}', dict(w=w, h=h, frames=len(frames), fps=fps, loop=loop)


def goo_splash_frames(n=6, w=40, h=28):
    """Respingos de gosma (no lugar de sangue)."""
    out = []
    drops = [(-1.0, -1.4, 2.2), (-0.5, -1.9, 1.6), (0.2, -2.1, 1.8), (0.8, -1.6, 2.0), (1.2, -1.0, 1.5), (-1.3, -0.6, 1.4), (0.0, -1.2, 2.4)]
    for i in range(n):
        t = (i + 1) / n
        img = new(w, h)
        for (vx, vy, r) in drops:
            x = w / 2 + vx * 14 * t
            y = h - 4 + vy * 16 * t + 30 * t * t * 0.7
            rr = r * (1.1 - 0.6 * t)
            if rr < 0.6 or y > h - 1:
                continue
            ellipse(img, x, y, rr, rr * 1.15, BODY[3])
            px(img, x - 0.4, y - 0.5, BODY[5])
        if i < 3:
            ellipse(img, w / 2, h - 3, 6 - i, 2, BODY[2])
        img = outline(img, OUTLINE)
        if t > 0.7:
            img = recolor_alpha(img, 1.6 - t)
        out.append(img)
    return out


def thrust_frames(n=4, w=80, h=24):
    out = []
    for i in range(n):
        t = (i + 1) / n
        img = new(w, h)
        x1 = w * min(1.0, 0.45 + t * 0.7)
        x0 = w * max(0.0, t - 0.45)
        k = 1 - max(0.0, t - 0.6) * 2
        poly(img, [(x0, h / 2 - 2 * k), (x1 - 8, h / 2 - 4 * k), (x1, h / 2), (x1 - 8, h / 2 + 4 * k), (x0, h / 2 + 2 * k)], (150, 230, 255, 170))
        line(img, (x0 + 4, h / 2), (x1 - 2, h / 2), (255, 255, 255, 230))
        for j in range(3):
            yy = h / 2 + (j - 1) * 7
            line(img, (x0 + 8 + j * 6, yy), (x0 + 22 + j * 6, yy), (190, 245, 255, 150))
        out.append(img)
    return out


def colossal_slash_frames(n=7, w=240, h=120):
    """Corte gigante da Lâmina Colossal: arco dourado-branco que cruza a tela."""
    out = []
    cx, cy = 40, 104
    for i in range(n):
        t = (i + 1) / n
        img = new(w, h)
        a0, a1 = -95, 10
        a_end = a0 + (a1 - a0) * min(1, t * 1.5)
        a_start = a0 + (a1 - a0) * max(0, t * 1.5 - 0.8)
        steps = 48
        prev = None
        for k in range(steps):
            u = k / (steps - 1)
            a = math.radians(a_start + (a_end - a_start) * u)
            ro = 190
            th = 34 * (0.25 + 0.75 * u) * (1 - max(0.0, t - 0.65) * 2.4)
            if th <= 1:
                prev = None
                continue
            p0 = (cx + math.cos(a) * (ro - th), cy + math.sin(a) * (ro - th) * 0.55)
            p1 = (cx + math.cos(a) * ro, cy + math.sin(a) * ro * 0.55)
            col = (255, 196, 90, 150) if u < 0.4 else ((255, 236, 160, 210) if u < 0.85 else (255, 255, 255, 250))
            if prev:
                poly(img, [prev[0], prev[1], p1, p0], col)
            prev = (p0, p1)
        for k in range(steps):
            u = k / (steps - 1)
            if u < 0.45:
                continue
            a = math.radians(a_start + (a_end - a_start) * u)
            px(img, cx + math.cos(a) * 190, cy + math.sin(a) * 190 * 0.55, (255, 255, 255, 255))
        glow = img.filter(ImageFilter.BoxBlur(3))
        g = new(w, h)
        g.alpha_composite(glow)
        g.alpha_composite(img)
        out.append(g)
    return out


def colossal_cut_frames(n=6, w=48, h=72):
    """Corte que acerta cada inimigo durante a Lâmina Colossal (um X dourado)."""
    out = []
    for i in range(n):
        t = (i + 1) / n
        img = new(w, h)
        k = min(1.0, t * 2)
        fade = 1 - max(0.0, t - 0.5) * 2
        for sgn in (1, -1):
            x0, y0 = w / 2 - sgn * 18, 6
            x1, y1 = w / 2 + sgn * 18, h - 6
            xe, ye = x0 + (x1 - x0) * k, y0 + (y1 - y0) * k
            line(img, (x0, y0), (xe, ye), (255, 220, 120, int(200 * fade)), w=4)
            line(img, (x0, y0), (xe, ye), (255, 255, 255, int(255 * fade)), w=2)
        g = new(w, h)
        g.alpha_composite(img.filter(ImageFilter.BoxBlur(2)))
        g.alpha_composite(img)
        out.append(g)
    return out


ICON_BG, ICON_BD = (56, 44, 66, 255), (36, 28, 42, 255)


def icon_base(size=20):
    img = Image.new('RGBA', (size, size), ICON_BD)
    poly(img, [(1, 1), (size - 2, 1), (size - 2, size - 2), (1, size - 2)], ICON_BG)
    return img


def mini_slime(p, scale_to, armor=''):
    """Renderiza uma pose do slime e recorta em volta da figura."""
    im = render(p, armor)
    bb = im.getbbox()
    im = im.crop(bb)
    im.thumbnail(scale_to, Image.NEAREST)
    return im


def icons():
    ui = os.path.join(ROOT, 'assets', 'ui')
    A = anims()
    # Investida Gelatinosa
    ic = icon_base()
    sl = mini_slime(dict(A['ab2'][4]), (18, 14))
    ic.alpha_composite(sl, ((20 - sl.width) // 2, 20 - sl.height - 3))
    for y in (6, 9, 12):
        line(ic, (2, y), (5, y), (170, 240, 255, 255))
    ic.save(os.path.join(ui, 'ability_devastador.png'))
    # Lâmina Colossal: espadão brilhante gigante
    ic = icon_base()
    lay = new(20, 20)
    line(lay, (4, 16), (16, 3), (255, 230, 130, 255), w=5)
    lay = lay.filter(ImageFilter.BoxBlur(1.5))
    ic.alpha_composite(lay)
    poly(ic, [(5, 14), (14, 3), (17, 2), (16, 5), (7, 16)], STEEL['l'])
    line(ic, (7, 15), (16, 4), STEEL['m'])
    line(ic, (3, 13), (8, 18), GOLD['m'])
    line(ic, (2, 18), (4, 16), GRIP['m'])
    ic.save(os.path.join(ui, 'ability_furia.png'))
    # retrato do slime para o HUD e ícone do jogo
    port = render(dict(REST, hand=(14, -9), wpn=-58), '')
    bb = port.getbbox()
    face = port.crop((CX - 18, G - 30, CX + 18, G + 1))
    hud = Image.new('RGBA', (26, 26), ICON_BD)
    poly(hud, [(1, 1), (24, 1), (24, 24), (1, 24)], (30, 52, 66, 255))
    f2 = face.resize((24, 21), Image.NEAREST)
    hud.alpha_composite(f2, (1, 3))
    hud.save(os.path.join(ui, 'slime_portrait.png'))
    big = Image.new('RGBA', (64, 64), (20, 18, 30, 255))
    poly(big, [(2, 2), (61, 2), (61, 61), (2, 61)], (34, 58, 74, 255))
    fig = port.crop(bb)
    fig = fig.resize((fig.width * 2 // 2 * 1, fig.height), Image.NEAREST)
    fig.thumbnail((60, 60), Image.NEAREST)
    big.alpha_composite(fig, ((64 - fig.width) // 2, 64 - fig.height - 4))
    # (o ícone do jogo é o logo do slime feito à parte: assets/ui/icon.png)


# ----------------------------------------------------------------- efeitos HD em energia verde
HD = 3      # os efeitos do herói são desenhados 3x maiores e mostrados com 1/3 do tamanho (nítidos)
SS = 4      # superamostragem: desenha 4x maior ainda e reduz, para a borda ficar lisa


def _ss_new(w, h):
    return Image.new('RGBA', (w * HD * SS, h * HD * SS), (0, 0, 0, 0))


def _ss_done(img):
    return img.resize((img.width // SS, img.height // SS), Image.LANCZOS)


def hd_arc(w, h, r_out, r_in, a0, a1, n, cx, cy, energy=True):
    """Arco do golpe em energia verde: miolo transparente, faixa verde forte e borda quase branca."""
    k = HD * SS
    out = []
    for i in range(n):
        img = _ss_new(w, h)
        t = (i + 1) / n
        a_end = a0 + (a1 - a0) * min(1, t * 1.4)
        a_start = a0 + (a1 - a0) * max(0, t * 1.4 - 0.7)
        steps = 60
        fade = 1 - max(0, t - 0.7) * 2.2
        for layer, (col, thick_k, rad_k) in enumerate((((60, 200, 60), 1.0, 1.0), ((140, 255, 110), 0.55, 1.0), ((235, 255, 220), 0.18, 1.0))):
            prev = None
            for j in range(steps):
                u = j / (steps - 1)
                a = math.radians(a_start + (a_end - a_start) * u)
                thick = (r_out - r_in) * (0.25 + 0.75 * u) * thick_k * max(0.0, fade)
                if thick <= 0.3:
                    prev = None
                    continue
                ro = r_out * rad_k
                ri = ro - thick
                p0 = ((cx + math.cos(a) * ri) * k, (cy + math.sin(a) * ri) * k)
                p1 = ((cx + math.cos(a) * ro) * k, (cy + math.sin(a) * ro) * k)
                alpha = int((90 + 150 * u) * (0.55 if layer == 0 else 1.0))
                if prev is not None:
                    poly(img, [prev[0], prev[1], p1, p0], col + (alpha,))
                prev = (p0, p1)
        img = _ss_done(img)
        glow = img.filter(ImageFilter.GaussianBlur(4))
        fin = Image.new('RGBA', img.size, (0, 0, 0, 0))
        fin.alpha_composite(glow)
        fin.alpha_composite(img)
        out.append(fin)
    return out


def hd_spark(n=5, size=28):
    """Faísca de impacto verde com raios."""
    k = HD * SS
    out = []
    for i in range(n):
        t = (i + 1) / n
        img = _ss_new(size, size)
        c = size / 2 * k
        for r in range(8):
            a = r / 8 * 2 * math.pi + 0.3
            ln = size * 0.48 * (0.4 + 0.6 * min(1, t * 1.8)) * (1 if r % 2 else 0.6) * k
            wd = 1.6 * k * (1 - t)
            p = (c + math.cos(a) * ln, c + math.sin(a) * ln)
            q1 = (c + math.cos(a + 1.57) * wd, c + math.sin(a + 1.57) * wd)
            q2 = (c - math.cos(a + 1.57) * wd, c - math.sin(a + 1.57) * wd)
            poly(img, [q1, p, q2], (200, 255, 170, int(255 * (1 - t * 0.7))))
        rr = size * 0.18 * (1 - t) * k
        ellipse(img, c, c, rr, rr, (255, 255, 240, 255))
        img = _ss_done(img)
        fin = Image.new('RGBA', img.size, (0, 0, 0, 0))
        fin.alpha_composite(img.filter(ImageFilter.GaussianBlur(3)))
        fin.alpha_composite(img)
        out.append(fin)
    return out


def hd_thrust(n=4, w=80, h=24):
    k = HD * SS
    out = []
    for i in range(n):
        t = (i + 1) / n
        img = _ss_new(w, h)
        x1 = w * min(1.0, 0.45 + t * 0.7)
        x0 = w * max(0.0, t - 0.45)
        f = 1 - max(0.0, t - 0.6) * 2
        poly(img, [(x0 * k, (h / 2 - 2 * f) * k), ((x1 - 8) * k, (h / 2 - 4.5 * f) * k), (x1 * k, h / 2 * k),
                   ((x1 - 8) * k, (h / 2 + 4.5 * f) * k), (x0 * k, (h / 2 + 2 * f) * k)], (120, 240, 100, 170))
        line(img, ((x0 + 4) * k, h / 2 * k), ((x1 - 2) * k, h / 2 * k), (240, 255, 230, 240), w=int(1.2 * k))
        img = _ss_done(img)
        fin = Image.new('RGBA', img.size, (0, 0, 0, 0))
        fin.alpha_composite(img.filter(ImageFilter.GaussianBlur(3)))
        fin.alpha_composite(img)
        out.append(fin)
    return out


def hd_effects(meta):
    """Golpes do Espadão em energia verde (substituem os cortes cinza de pixel)."""
    for name, frames, fps in (
            ('slash_espadao', hd_arc(96, 80, 46, 30, -110, 60, 5, 30, 44), 22),
            ('slash_espadao_v', hd_arc(96, 80, 46, 30, -100, 80, 5, 30, 40), 22),
            ('slash_espadao_up', hd_arc(96, 80, 46, 30, 70, -100, 5, 30, 40), 22),
            ('slash_spin', hd_arc(112, 72, 46, 32, -180, 180, 6, 56, 36), 24),
            ('thrust_slime', hd_thrust(), 22),
            ('spark_energy', hd_spark(), 24)):
        k, m = _save_strip(name, frames, fps)
        m['hd'] = HD
        meta[k] = m


def effects():
    meta_path = os.path.join(ROOT, 'data', 'sprites.json')
    meta = json.load(open(meta_path))
    for name, frames, fps in (('goo_splash', goo_splash_frames(), 18),
                              ('colossal_slash', colossal_slash_frames(), 18), ('colossal_cut', colossal_cut_frames(), 20)):
        k, m = _save_strip(name, frames, fps)
        meta[k] = m
    hd_effects(meta)
    json.dump(meta, open(meta_path, 'w'), indent=1, ensure_ascii=False)


EYES = ['open', 'wide', 'angry', 'focus', 'blink', 'dead', 'happy', 'hurt']
FIELDS = ['sx', 'sy', 'lean', 'dy', 'dx', 'hx', 'hy', 'wpn', 'cape', 'eyes', 'mouth', 'look', 'glow', 'wscale', 'wb',
          'drops', 'hl', 'flash', 'fade', 'melt', 's0', 's1', 'potion', 'potion_dy', 't']


def export_hd_params():
    """Parâmetros de cada quadro de cada animação -> scripts/data/slime_anim.gd.
    O jogo desenha o Slime em alta definição (slime_hd.gd) com esses números."""
    A = anims()
    out = {}
    for name, keys in A.items():
        sm = smooth_params(keys, name in LOOPS, sub=SUB, extra=pose_extra)
        rows = []
        for i, q in enumerate(sm):
            q = dict(REST, **q)
            hx, hy = q.get('hand', (14, -9))
            smr = q.get('smear') or (0, 0)
            vals = dict(q, hx=hx, hy=hy, eyes=EYES.index(q.get('eyes', 'open')), s0=smr[0], s1=smr[1],
                        potion=1 if q.get('potion') else 0, wb=1 if q.get('wb', 0) > 0.5 else 0,
                        t=q.get('t', 0.0) + i * 0.55)
            rows.append([round(float(vals.get(f, 0) or 0), 3) for f in FIELDS])
        out[name] = rows
    lines = ['# ARQUIVO GERADO por tools/gen_slime.py — não editar à mão.',
             '# Pose do Slime em cada quadro de cada animação (desenhado em alta definição por slime_hd.gd).',
             'extends RefCounted', '',
             'const FIELDS = ' + json.dumps(FIELDS), '',
             'const EYES = ' + json.dumps(EYES), '',
             'const ANIMS = ' + json.dumps(out, separators=(',', ':')), '']
    open(os.path.join(ROOT, 'scripts', 'data', 'slime_anim.gd'), 'w').write('\n'.join(lines))


def main():
    effects()
    icons()
    out_dir = os.path.join(ROOT, 'assets', 'characters')
    os.makedirs(out_dir, exist_ok=True)
    for suffix in ARMORS:
        rows, meta = build(suffix)
        img = sheet(rows, FW, FH)
        img.save(os.path.join(out_dir, f'knight_espadao{suffix}.png'))
        json.dump(dict(frame_w=FW, frame_h=FH, origin=[CX, G], sub=SUB, wrap=WRAP, anims=meta),
                  open(os.path.join(out_dir, f'knight_espadao{suffix}.json'), 'w'), indent=1)
        print('slime', suffix or '(andarilho)', img.size, len(meta), 'animações')


if __name__ == '__main__':
    main()
