"""Bruxa do Lamento — chefe da Floresta dos Antigos (pedido do Léo, 16/12/2026).

Feiticeira que flutua sobre a clareira: chapéu pontudo torto, cabelo prateado, manto roxo
esfarrapado que ondula, armadura escura no peito, cajado com cristal e chamas roxas nas mãos.
Desenho original, feito por parâmetros e suavizado com quadros intermediários.
Saída: assets/bosses/bruxa.png/.json
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from pixel import new, poly, ellipse, line, px, limb, hexc, mix  # noqa: E402
from anim import render_fn, hold, polish  # noqa: E402
from gen_enemies2 import save, fade_out  # noqa: E402

W, H = 136, 152
CX, GY = 68, 144

ROBE = dict(d=hexc('#1e1030'), m=hexc('#3a1f5c'), l=hexc('#5e3592'), hi=hexc('#8a5cc8'))
ARMOR = dict(d=hexc('#1a1820'), m=hexc('#34313e'), l=hexc('#5a5668'))
SKIN = dict(m=hexc('#b8a8c8'), d=hexc('#7e6e96'))
HAIR = dict(m=hexc('#c8c4dc'), d=hexc('#8884a8'), l=hexc('#f0eeff'))
MAGIC = dict(c=hexc('#ffffff'), l=hexc('#e6b0ff'), m=hexc('#b048ff'), d=hexc('#5a1a9a'))
WOOD = dict(d=hexc('#2a1a14'), m=hexc('#4a3024'))
GOLD = dict(m=hexc('#c89a3a'), l=hexc('#f0d070'))
EYE = hexc('#ff6af0')


def flame(img, x, y, size, t):
    """Chama roxa (mão ou cristal)."""
    if size <= 0.2:
        return
    for k, (col, s) in enumerate(((MAGIC['d'], 1.0), (MAGIC['m'], 0.72), (MAGIC['l'], 0.45), (MAGIC['c'], 0.22))):
        r = size * s
        tip = y - r * 2.4 - math.sin(t * 3 + k) * r * 0.4
        poly(img, [(x - r, y), (x - r * 0.6, y - r * 1.2), (x + math.sin(t * 2.3 + k) * r * 0.5, tip), (x + r * 0.6, y - r * 1.1), (x + r, y)], col)
        ellipse(img, x, y, r, r * 0.8, col)


def draw_witch(bob=0.0, arms=0.0, staff=0.0, cast=0.0, sway=0.0, scream=0.0, lean=0.0, hurt=False, t=0.0, sink=0.0):
    """arms: 0 = baixos, 1 = erguidos.  staff: 0 = de lado, 1 = erguido à frente.  cast: tamanho das chamas.
    scream: boca aberta / grito.  sink: afunda (morte).  Virada para a direita."""
    img = new(W, H)
    r, a, sk, hr = dict(ROBE), dict(ARMOR), dict(SKIN), dict(HAIR)
    if hurt:
        for dct in (r, a, sk, hr):
            for k in dct:
                dct[k] = mix(dct[k], (255, 255, 255, 255), 0.5)
    fy = GY - 22 - 5 * math.sin(bob) + sink * 18     # ela flutua: base do manto acima do chão
    cx = CX + lean * 4
    # sombra no chão
    sh = max(6.0, 20 - 4 * math.sin(bob) - sink * 6)
    ellipse(img, CX, GY - 1, sh, 2.5, (20, 8, 30, 140))
    # ---- manto (atrás e corpo): forma de sino com pontas esfarrapadas que ondulam
    top = fy - 50
    waist = fy - 30
    pts = [(cx - 7, top + 6), (cx + 7, top + 6)]
    rb = []
    n = 9
    for i in range(n + 1):
        u = i / n
        x = cx + 20 - u * 46 - sway * 6 * u
        drop = 6 + 8 * ((i % 2) == 0) + 3 * math.sin(t * 2 + i)
        rb.append((x, fy + drop * (0.6 + 0.4 * u) - (1 - u) * 4))
    body = [(cx - 8, top + 8), (cx + 9, top + 8), (cx + 14, waist), (cx + 20, fy)] + rb + [(cx - 26 - sway * 6, fy - 4), (cx - 18, waist), (cx - 8, top + 8)]
    poly(img, body, r['m'])
    # dobras e sombra do manto
    for k in range(4):
        x0 = cx - 14 + k * 8
        line(img, (cx - 4 + k * 3, waist + 2), (x0 - sway * 4, fy + 4), r['d'])
    poly(img, [(cx - 18, waist), (cx - 26 - sway * 6, fy - 4), (cx - 20 - sway * 5, fy + 6), (cx - 12, waist + 6)], r['d'])
    line(img, (cx + 14, waist), (cx + 19, fy), r['l'])
    # capa que esvoaça atrás
    cw = math.sin(t * 1.7) * 3
    poly(img, [(cx - 6, top + 6), (cx - 34 - sway * 8, top + 26 + cw), (cx - 40 - sway * 10, waist + 18 + cw), (cx - 24, waist + 10), (cx - 10, top + 14)], r['d'])
    line(img, (cx - 8, top + 8), (cx - 36 - sway * 8, top + 28 + cw), r['m'])
    # ---- peitoral de armadura escura com runa
    poly(img, [(cx - 8, top + 8), (cx + 9, top + 8), (cx + 11, waist - 2), (cx, waist + 4), (cx - 10, waist - 2)], a['m'])
    poly(img, [(cx + 2, top + 9), (cx + 9, top + 9), (cx + 10, waist - 3), (cx + 3, waist)], a['l'])
    line(img, (cx, top + 12), (cx, waist), a['d'])
    px(img, cx + 3, top + 16, MAGIC['l']); px(img, cx + 3, top + 17, MAGIC['m']); px(img, cx + 2, top + 18, MAGIC['m'])
    # cinto dourado
    line(img, (cx - 11, waist - 1), (cx + 12, waist - 1), GOLD['m'])
    px(img, cx + 1, waist - 1, GOLD['l'])
    # ombreiras com espinhos
    for side, sx in ((-1, cx - 9), (1, cx + 9)):
        ellipse(img, sx, top + 9, 5, 3.5, a['m'])
        poly(img, [(sx - 2, top + 6), (sx + side * 3, top - 1), (sx + 2, top + 6)], a['l'])
    # ---- cabeça: rosto pálido, cabelo prateado longo, olhos rosados brilhando
    hx, hy = cx + 2, top - 2
    for k in range(5):  # cabelo caindo pelas costas
        line(img, (hx - 4 + k, hy - 2), (hx - 12 - k * 1.5 - sway * 4, hy + 22 + k * 2 + math.sin(t + k) * 1.5), hr['m'] if k % 2 else hr['d'])
    ellipse(img, hx, hy, 5.5, 6.5, sk['m'])
    poly(img, [(hx - 5, hy + 1), (hx - 2, hy + 6), (hx - 5, hy + 6)], sk['d'])
    # olhos
    for ex in (hx + 1, hx + 4):
        px(img, ex, hy, EYE)
        px(img, ex, hy - 1, (255, 200, 250, 255))
    # boca (grito do lamento)
    if scream > 0.2:
        ellipse(img, hx + 3, hy + 4, 1.3, 1 + scream * 1.5, (40, 0, 40, 255))
    else:
        line(img, (hx + 2, hy + 4), (hx + 4, hy + 4), sk['d'])
    # franja
    poly(img, [(hx - 6, hy - 3), (hx + 6, hy - 4), (hx + 4, hy - 1), (hx + 1, hy - 2), (hx - 2, hy + 1), (hx - 5, hy + 2)], hr['m'])
    line(img, (hx - 5, hy - 3), (hx + 5, hy - 4), hr['l'])
    # chapéu pontudo e torto
    brim_y = hy - 5
    poly(img, [(hx - 13, brim_y + 1), (hx + 13, brim_y - 1), (hx + 10, brim_y + 2), (hx - 10, brim_y + 3)], r['d'])
    tip = (hx - 10 - sway * 3 + math.sin(t * 1.3) * 1.5, brim_y - 28)
    poly(img, [(hx - 8, brim_y), (hx + 8, brim_y - 1), (hx + 2, brim_y - 14), tip, (hx - 3, brim_y - 12)], r['m'])
    poly(img, [(hx + 2, brim_y - 1), (hx + 8, brim_y - 1), (hx + 2, brim_y - 14)], r['l'])
    line(img, (hx - 7, brim_y - 2), (hx + 7, brim_y - 3), GOLD['m'])
    px(img, hx, brim_y - 3, MAGIC['l'])
    # ---- braços e mãos (com chamas)
    sx, sy = cx + 9, top + 11
    ang_f = math.radians(30 - arms * 125)
    hand_f = (sx + math.cos(ang_f) * 17, sy + math.sin(ang_f) * 17)
    limb(img, (sx, sy), hand_f, 5, 4, r['l'])
    ellipse(img, hand_f[0], hand_f[1], 2.2, 2.2, sk['m'])
    bx, by = cx - 9, top + 11
    ang_b = math.radians(150 + arms * 120)
    hand_b = (bx + math.cos(ang_b) * 15, by + math.sin(ang_b) * 15)
    limb(img, (bx, by), hand_b, 5, 4, r['m'])
    ellipse(img, hand_b[0], hand_b[1], 2.2, 2.2, sk['d'])
    # ---- cajado: segurado pela mão da frente
    sa = math.radians(-100 + staff * 60)
    s0 = (hand_f[0] - math.cos(sa) * 22, hand_f[1] - math.sin(sa) * 22)
    s1 = (hand_f[0] + math.cos(sa) * 22, hand_f[1] + math.sin(sa) * 22)
    line(img, s0, s1, WOOD['m'], w=2)
    line(img, s0, s1, WOOD['d'])
    # garras no topo segurando o cristal
    for d in (-1, 1):
        q = (s1[0] + math.cos(sa + d * 0.8) * 5, s1[1] + math.sin(sa + d * 0.8) * 5)
        line(img, s1, q, WOOD['m'])
    cxs, cys = s1[0] + math.cos(sa) * 3, s1[1] + math.sin(sa) * 3
    poly(img, [(cxs, cys - 5), (cxs + 3, cys), (cxs, cys + 5), (cxs - 3, cys)], MAGIC['m'])
    poly(img, [(cxs, cys - 5), (cxs + 3, cys), (cxs, cys)], MAGIC['l'])
    img = polish(img, outline_col=(10, 4, 16), aura=(180, 60, 230), aura_a=70)
    # chamas e brilho por cima do contorno
    glow = 1.2 + cast * 3.5
    flame(img, hand_b[0], hand_b[1] - 1, glow, t)
    flame(img, cxs, cys - 2, 1.0 + cast * 2.5 + staff * 1.0, t + 1.3)
    if cast > 0.5:
        flame(img, hand_f[0] + 2, hand_f[1] - 2, glow * 0.7, t + 2.1)
    return img


def witch_boss():
    D = dict(bob=0.0, arms=0.0, staff=0.0, cast=0.0, sway=0.0, scream=0.0, lean=0.0, hurt=False, t=0.0, sink=0.0)
    f = draw_witch
    tau = 2 * math.pi
    K = {
        'idle': [dict(D, bob=i / 6 * tau, sway=0.3 * math.sin(i / 6 * tau), t=i * 0.8) for i in range(6)],
        'walk': [dict(D, bob=i / 6 * tau, sway=0.9 + 0.2 * math.sin(i / 6 * tau), lean=0.6, t=i * 0.8) for i in range(6)],
        'roar': [dict(D, arms=0.3, scream=0.3), dict(D, arms=1.0, scream=1.0, cast=0.8, sway=-0.4, t=1),
                 dict(D, arms=1.0, scream=1.0, cast=1.0, sway=-0.6, t=2), dict(D, arms=1.0, scream=0.9, cast=1.0, sway=-0.4, t=3),
                 dict(D, arms=0.6, scream=0.5, cast=0.5, t=4), dict(D, t=5)],
        # bolas de lamento em leque
        'orb_wind': [dict(D, arms=0.3, staff=0.3, cast=0.4, t=0), dict(D, arms=0.6, staff=0.8, cast=0.9, lean=-0.5, t=1), dict(D, arms=0.7, staff=1.0, cast=1.2, lean=-0.7, t=2)],
        'orbs': [dict(D, arms=0.4, staff=1.0, cast=1.4, lean=1.0, scream=0.4, t=0), dict(D, arms=0.2, staff=0.9, cast=0.8, lean=1.2, t=1),
                 dict(D, arms=0.1, staff=0.6, cast=0.4, lean=0.6, t=2), dict(D, staff=0.2, t=3)],
        # chuva de almas: ergue os braços
        'rain_wind': [dict(D, arms=0.5, cast=0.6, t=0), dict(D, arms=1.0, cast=1.0, scream=0.4, t=1), dict(D, arms=1.0, cast=1.3, scream=0.6, t=2)],
        'rain': [dict(D, arms=1.0, cast=1.4, scream=0.8, sway=-0.3, t=0), dict(D, arms=1.0, cast=1.2, scream=0.6, sway=-0.5, t=1),
                 dict(D, arms=0.8, cast=0.8, t=2), dict(D, arms=0.4, cast=0.3, t=3)],
        # lamento: grito que solta um anel de energia
        'lament_wind': [dict(D, arms=0.2, scream=0.3, sway=0.5, t=0), dict(D, arms=-0.2, scream=0.6, sway=0.8, lean=-0.6, cast=0.5, t=1),
                        dict(D, arms=-0.3, scream=0.8, sway=1.0, lean=-0.8, cast=0.8, t=2)],
        'lament': [dict(D, arms=1.1, scream=1.2, sway=-0.8, cast=1.5, t=0), dict(D, arms=1.1, scream=1.2, sway=-1.0, cast=1.5, t=1),
                   dict(D, arms=1.0, scream=1.0, sway=-0.8, cast=1.2, t=2), dict(D, arms=0.6, scream=0.5, cast=0.5, t=3), dict(D, t=4)],
        # teleporte: some num redemoinho
        'blink_wind': [dict(D, arms=0.4, cast=0.5, t=0), dict(D, arms=0.7, cast=1.0, sway=1.0, t=1), dict(D, arms=0.8, cast=1.3, sway=1.2, t=2)],
        'blink': [dict(D, arms=0.9, staff=1.0, cast=1.3, lean=1.2, scream=0.5, t=0), dict(D, arms=0.5, staff=0.8, cast=0.8, lean=1.0, t=1),
                  dict(D, arms=0.2, staff=0.4, cast=0.4, t=2), dict(D, t=3)],
        'stagger': [dict(D, hurt=True, sink=0.4, lean=-0.8, scream=0.5), dict(D, sink=0.5, lean=-0.6, scream=0.4, t=1), dict(D, sink=0.3, lean=-0.3, t=2)],
        'death': [dict(D, scream=1.2, arms=1.0, cast=1.2, t=0), dict(D, scream=1.0, arms=0.8, sink=0.3, cast=0.6, t=1),
                  dict(D, scream=0.6, arms=0.3, sink=0.7, t=2), dict(D, sink=1.0, t=3)],
    }
    loops = ('idle', 'walk')
    A = {k: render_fn(f, v, k in loops) for k, v in K.items()}
    A['death'] += hold(fade_out(A['death'][-1], 5))
    save('bosses', 'bruxa', A, W, H, [CX, GY], dict(idle=6, walk=7, roar=7, orb_wind=7, orbs=10, rain_wind=7, rain=8, lament_wind=7,
                                                   lament=9, blink_wind=8, blink=10, stagger=8, death=6), loops)


if __name__ == '__main__':
    witch_boss()
