"""Lobo Sombrio (chefe da Floresta), lobinhos e o inimigo Árvore Corrompida.
Desenhos originais, gerados por parâmetros e suavizados com quadros intermediários."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from pixel import *
from anim import render_fn, hold, polish
from gen_enemies2 import save, fade_out
from gen_characters import rotate, shift

FUR = dict(d=hexc('#1c1a26'), m=hexc('#343046'), l=hexc('#5a5474'), hi=hexc('#8a84a8'), belly=hexc('#4a4460'))
EYE = hexc('#ff5ab0')
MIST = (190, 70, 170)


def draw_wolf(W, Hh, cx, gy, s, step=0.0, crouch=0.0, mouth=0.0, rear=0.0, stretch=0.0, claw=0.0, howl=0.0,
              glow=0.0, hurt=False):
    """Lobo de perfil virado para a direita. s = escala (1 = lobinho)."""
    img = new(W, Hh)
    c = dict(FUR)
    if hurt:
        c = {k: mix(v, (255, 255, 255, 255), 0.5) for k, v in c.items()}
    body_len = 26 * s * (1 + stretch * 0.25)
    body_y = gy - 17 * s + crouch * 5 * s - rear * 4 * s - stretch * 3 * s
    tilt = -rear * 9 * s + stretch * 2 * s       # frente mais alta quando empina
    hip = (cx - body_len * 0.45, body_y + 1 * s)
    sh = (cx + body_len * 0.45, body_y + tilt)
    leg = 11 * s
    # cauda espessa
    tail_a = -0.6 - math.sin(step) * 0.25 + howl * 0.3
    t0 = (hip[0] - 4 * s, hip[1] - 3 * s)
    t1 = (t0[0] - 9 * s, t0[1] + math.sin(tail_a) * 7 * s - 2 * s)
    t2 = (t1[0] - 6 * s, t1[1] + 4 * s)
    limb(img, t0, t1, 6 * s, 5 * s, c['m'])
    limb(img, t1, t2, 5 * s, 2 * s, c['d'])
    line(img, t0, t1, c['l'])
    # patas (trás escuras primeiro)
    def paw(base, ph, col, front):
        sw = math.sin(step + ph)
        lift = max(0.0, sw) * 3 * s
        kx = base[0] + sw * 4 * s * (1 + stretch)
        if front and claw > 0:
            # patada: a pata da frente sobe e corta para baixo
            a = -1.2 + claw * 2.0
            knee = (base[0] + 7 * s, base[1] + 3 * s - claw * 4 * s)
            foot = (knee[0] + math.cos(a) * 9 * s, knee[1] + math.sin(a) * 9 * s)
        elif front and rear > 0:
            knee = (base[0] + 6 * s, base[1] + 4 * s)
            foot = (knee[0] + 5 * s, knee[1] - 2 * s + (1 - rear) * 8 * s)
        else:
            stride = stretch * 8 * s * (1 if front else -1)
            knee = (kx + (2 * s if front else -3 * s), base[1] + leg * 0.5 - lift * 0.5)
            foot = (kx + stride + sw * 3 * s, gy - lift - stretch * 4 * s)
        limb(img, base, knee, 5 * s, 4 * s, col)
        limb(img, knee, foot, 3.6 * s, 3 * s, col)
        ellipse(img, foot[0] + 1.5 * s, foot[1] - 0.5 * s, 2.6 * s, 1.5 * s, col)
        for k in range(3):
            px(img, foot[0] + 3 * s + k * 0.8 * s, foot[1] + 0.5 * s, hexc('#d8d0e0'))
    paw((hip[0] + 2 * s, hip[1] + 2 * s), math.pi, c['d'], False)
    paw((sh[0] - 1 * s, sh[1] + 3 * s), 0.0, c['d'], True)
    # corpo
    pts = []
    for k in range(20):
        a = k / 20 * 2 * math.pi
        x = (hip[0] + sh[0]) / 2 + math.cos(a) * body_len * 0.62
        y = (hip[1] + sh[1]) / 2 + math.sin(a) * 7.5 * s + math.cos(a) * (sh[1] - hip[1]) * 0.5
        pts.append((x, y))
    poly(img, pts, c['m'])
    ellipse(img, (hip[0] + sh[0]) / 2 + 2 * s, (hip[1] + sh[1]) / 2 + 4 * s, body_len * 0.4, 3 * s, c['belly'])
    # juba / pelo eriçado no dorso
    for k in range(9):
        t = k / 8
        x = hip[0] + (sh[0] - hip[0]) * t
        y = hip[1] + (sh[1] - hip[1]) * t - 6.5 * s - (2.5 * s if t > 0.55 else 0)
        h = (3 + 2 * math.sin(k * 1.7)) * s * (1.4 if t > 0.55 else 1)
        poly(img, [(x - 2 * s, y + 2 * s), (x + 1 * s, y - h), (x + 2.5 * s, y + 2 * s)], c['d'] if k % 2 else c['m'])
        px(img, x + 0.5 * s, y - h * 0.6, c['l'])
    line(img, (hip[0], hip[1] - 5 * s), (sh[0], sh[1] - 6 * s), c['l'])
    # peito com pelo claro
    ellipse(img, sh[0] + 3 * s, sh[1] + 1.5 * s, 5 * s, 6 * s, c['m'])
    for k in range(3):
        px(img, sh[0] + 5 * s, sh[1] + 1 * s + k * 1.6 * s, c['hi'])
    # patas da frente/trás claras
    paw((hip[0] - 1 * s, hip[1] + 3 * s), 0.0, c['m'], False)
    paw((sh[0] + 2 * s, sh[1] + 4 * s), math.pi, c['m'], True)
    # cabeça
    up = howl * 1.0 + rear * 0.35
    hd = (sh[0] + 8 * s, sh[1] - 6 * s - up * 6 * s)
    ang = -up * 0.9 + crouch * 0.25
    fwd = (math.cos(ang), math.sin(ang))
    nrm = (-fwd[1], fwd[0])
    # pescoço grosso ligando o peito à cabeça
    limb(img, (sh[0] + 1 * s, sh[1] - 1 * s), hd, 9 * s, 7 * s, c['m'])
    for k in range(3):
        t = (k + 1) / 4
        x = sh[0] + (hd[0] - sh[0]) * t - 2 * s
        y = sh[1] + (hd[1] - sh[1]) * t - 4 * s
        poly(img, [(x - 1.5 * s, y + 2 * s), (x - 3 * s, y - 2.5 * s), (x + 1.5 * s, y + 1 * s)], c['d'])
    ellipse(img, hd[0], hd[1], 6 * s, 5 * s, c['m'])
    sn0 = (hd[0] + fwd[0] * 3 * s, hd[1] + fwd[1] * 3 * s)
    sn1 = (hd[0] + fwd[0] * 10 * s, hd[1] + fwd[1] * 10 * s + 0.5 * s)
    limb(img, sn0, sn1, 5 * s, 3 * s, c['m'])
    line(img, (sn0[0], sn0[1] - 1.5 * s), (sn1[0], sn1[1] - 1.2 * s), c['l'])
    ellipse(img, sn1[0], sn1[1] - 0.6 * s, 1.3 * s, 1.1 * s, hexc('#0c0a10'))
    # mandíbula aberta
    if mouth > 0.05:
        jaw0 = (sn0[0], sn0[1] + 2 * s)
        jaw1 = (sn1[0] - 1 * s + nrm[0] * mouth * 3 * s, sn1[1] + 2 * s + mouth * 3.5 * s)
        poly(img, [(sn0[0], sn0[1] + 0.5 * s), (sn1[0], sn1[1] + 1 * s), jaw1, jaw0], hexc('#5a1030'))
        limb(img, jaw0, jaw1, 2.6 * s, 1.8 * s, c['d'])
        for k in range(3):
            t = 0.35 + k * 0.22
            px(img, sn0[0] + (sn1[0] - sn0[0]) * t, sn0[1] + (sn1[1] - sn0[1]) * t + 1.5 * s, hexc('#f0e8f0'))
    # orelhas
    for k, dx in enumerate((-2.5, 0.5)):
        e0 = (hd[0] + dx * s, hd[1] - 3 * s)
        tip = (e0[0] - 2 * s - howl * 2 * s, e0[1] - 6 * s)
        poly(img, [(e0[0] - 2 * s, e0[1] + 1 * s), tip, (e0[0] + 2 * s, e0[1] + 0.5 * s)], c['d'] if k == 0 else c['m'])
    # olho brilhando
    e = mix(EYE, hexc('#ffffff'), glow * 0.5)
    ex, ey = hd[0] + fwd[0] * 2 * s + 0.5 * s, hd[1] - 1.2 * s + fwd[1] * 2 * s
    ellipse(img, ex, ey, 1.2 * s, 0.9 * s, e)
    px(img, ex + 0.5 * s, ey, hexc('#ffffff'))
    img = outline(img, hexc('#0a0810'))
    # névoa da corrupção saindo do corpo
    for k in range(int(6 + 6 * glow)):
        a = k * 2.399 + step * 0.5
        x = (hip[0] + sh[0]) / 2 + math.cos(a) * body_len * 0.6
        y = body_y - 8 * s - abs(math.sin(a * 1.3)) * 6 * s - glow * 4 * s
        ellipse(img, x, y, 1.2 * s, 1.0 * s, MIST + (int(90 + 80 * glow),))
    return img


def wolf_boss():
    W, Hh, cx, gy, s = 176, 128, 84, 120, 2.6
    D = dict(step=0.0, crouch=0.0, mouth=0.0, rear=0.0, stretch=0.0, claw=0.0, howl=0.0, glow=0.0)
    f = lambda **k: draw_wolf(W, Hh, cx, gy, s, **k)
    K = {
        'idle': [dict(D, crouch=0.15 * math.sin(i / 6 * 6.28), mouth=0.1 + 0.1 * math.sin(i / 6 * 6.28)) for i in range(6)],
        'walk': [dict(D, step=i / 6 * 6.28) for i in range(6)],
        'charge_wind': [dict(D, crouch=0.6, glow=0.3, mouth=0.4), dict(D, crouch=1.0, glow=0.7, mouth=0.8), dict(D, crouch=1.0, glow=1.0, mouth=1.0)],
        'charge': [dict(D, step=i / 4 * 6.28, stretch=0.8, mouth=0.9, glow=0.5) for i in range(4)],
        'leap_wind': [dict(D, crouch=0.8, glow=0.4), dict(D, crouch=1.2, glow=0.8, mouth=0.5), dict(D, crouch=1.3, glow=1.0, mouth=0.8)],
        'leap': [dict(D, stretch=1.0, mouth=1.2, glow=0.8), dict(D, stretch=0.8, mouth=1.3, rear=0.2), dict(D, crouch=0.6, mouth=0.6), dict(D, crouch=0.2)],
        'claw_wind': [dict(D, rear=0.5, claw=0.0), dict(D, rear=0.8, claw=0.1, mouth=0.4, glow=0.6), dict(D, rear=0.9, claw=0.15, mouth=0.6, glow=0.9)],
        'claw': [dict(D, rear=0.6, claw=0.6, mouth=0.8), dict(D, rear=0.2, claw=1.0, crouch=0.4, mouth=0.6), dict(D, crouch=0.3, claw=0.7), dict(D, crouch=0.1)],
        'howl': [dict(D, howl=0.4, glow=0.3), dict(D, howl=1.0, mouth=0.9, glow=0.8), dict(D, howl=1.0, mouth=1.0, glow=1.0), dict(D, howl=1.0, mouth=1.0, glow=1.0), dict(D, howl=0.5, mouth=0.4, glow=0.5), dict(D)],
        'stagger': [dict(D, crouch=1.2, mouth=0.6, hurt=True), dict(D, crouch=1.2, mouth=0.5), dict(D, crouch=1.0, mouth=0.3)],
        'death': [dict(D, howl=0.8, mouth=1.2, glow=1.0), dict(D, crouch=1.0, mouth=0.6), dict(D, crouch=1.4, mouth=0.2)],
    }
    loops = ('idle', 'walk', 'charge')
    post = lambda im: polish(im, outline_col=(10, 8, 16), aura=(190, 60, 170), aura_a=55)
    A = {k: render_fn(f, v, k in loops, post) for k, v in K.items()}
    A['death'] += hold(fade_out(A['death'][-1], 5))
    save('bosses', 'lobo', A, W, Hh, [cx, gy], dict(idle=6, walk=9, charge_wind=7, charge=13, leap_wind=7, leap=10, claw_wind=8,
                                                     claw=12, howl=7, stagger=8, death=7), loops)


def wolf_cub():
    """Lobinho chamado pelo uivo: usa as mesmas animações do Saltador (idle, hop, crouch, leap, hurt, death)."""
    W, Hh, cx, gy, s = 48, 32, 22, 29, 0.72
    D = dict(step=0.0, crouch=0.0, mouth=0.0, rear=0.0, stretch=0.0, claw=0.0, howl=0.0, glow=0.0)
    f = lambda **k: draw_wolf(W, Hh, cx, gy, s, **k)
    K = {
        'idle': [dict(D, crouch=0.15 * math.sin(i / 4 * 6.28)) for i in range(4)],
        'hop': [dict(D, step=i / 4 * 6.28, stretch=0.3) for i in range(4)],
        'crouch': [dict(D, crouch=0.6, mouth=0.3), dict(D, crouch=1.0, mouth=0.6, glow=0.5), dict(D, crouch=1.1, mouth=0.8, glow=0.8)],
        'leap': [dict(D, stretch=1.0, mouth=1.2), dict(D, stretch=0.8, mouth=1.0), dict(D, crouch=0.4, mouth=0.4)],
        'hurt': [dict(D, crouch=0.6, mouth=0.8, hurt=True), dict(D, crouch=0.5, mouth=0.5)],
    }
    post = lambda im: polish(im, outline_col=(10, 8, 16), aura=(190, 60, 170), aura_a=45)
    A = {k: render_fn(f, v, k in ('idle', 'hop'), post) for k, v in K.items()}
    dead = post(shift(rotate(f(**dict(D, crouch=0.5)), 180, cx, gy - 9), 0, 8))
    A['death'] = hold([post(f(**dict(D, mouth=1.0, crouch=0.5))), dead, recolor_alpha(dead, 0.6), recolor_alpha(dead, 0.3)])
    save('enemies', 'lobinho', A, W, Hh, [cx, gy], dict(idle=6, hop=12, crouch=8, leap=10, hurt=10, death=9), ('idle', 'hop'))


def draw_tree(step=0.0, arm=0.0, cast=0.0, lean=0.0, hurt=False):
    """Árvore Corrompida: tronco que anda sobre raízes, galhos como braços, copa seca com névoa rosada.
    arm: 0 = galho em repouso, 1 = erguido, 2 = golpe para a frente. cast: braços ao chão chamando raízes."""
    W, Hh = 72, 72
    img = new(W, Hh)
    bark, bark_d, bark_l = hexc('#4e3a2a'), hexc('#2e2018'), hexc('#7a5c40')
    moss = hexc('#4a6a3a')
    if hurt:
        bark, bark_d, bark_l = [mix(c, (255, 255, 255, 255), 0.5) for c in (bark, bark_d, bark_l)]
    cx, gy = 35, 66
    bob = math.sin(step * 2) * 1.0
    # raízes-pernas
    for k, ph in enumerate((0.0, math.pi)):
        sw = math.sin(step + ph)
        base = (cx - 4 + k * 8, gy - 16 + bob)
        foot = (base[0] + sw * 6, gy)
        limb(img, base, ((base[0] + foot[0]) / 2 + 2, gy - 8), 7, 5, bark_d if k == 0 else bark)
        limb(img, ((base[0] + foot[0]) / 2 + 2, gy - 8), foot, 5, 4, bark_d if k == 0 else bark)
        for j in range(3):
            line(img, foot, (foot[0] - 5 + j * 5, gy + 1), bark_d, 2)
    # tronco
    top = (cx + lean * 4, gy - 46 + bob)
    bot = (cx, gy - 14 + bob)
    limb(img, bot, top, 17, 13, bark)
    for k in range(4):
        x = cx - 5 + k * 3.5
        line(img, (x, bot[1] - 2), (x + lean * 3, top[1] + 4), bark_d)
    line(img, (cx + 6, bot[1] - 4), (cx + 5 + lean * 4, top[1] + 6), bark_l)
    # rosto: buraco escuro com olhos rosados
    fy = gy - 36 + bob
    ellipse(img, cx + 3 + lean * 3, fy, 6, 4, hexc('#120a0c'))
    px(img, cx + 1 + lean * 3, fy - 1, EYE)
    px(img, cx + 6 + lean * 3, fy - 1, EYE)
    line(img, (cx + 1 + lean * 3, fy + 2), (cx + 6 + lean * 3, fy + 2.5), hexc('#5a1030'))
    # galhos-braços
    sh_b = (cx - 6 + lean * 3, gy - 40 + bob)
    sh_f = (cx + 7 + lean * 3, gy - 40 + bob)
    if cast > 0:
        hb = (sh_b[0] - 10, sh_b[1] + 12 + cast * 10)
        hf = (sh_f[0] + 10, sh_f[1] + 12 + cast * 10)
    else:
        a = [0.6, -1.6, 0.9][0] if arm <= 0 else None
        if arm <= 1:
            ang = 0.7 - arm * 2.6        # de repouso (pra baixo) até erguido
        else:
            ang = -1.9 + (arm - 1) * 2.7  # golpe descendo à frente
        hf = (sh_f[0] + math.cos(ang) * 18, sh_f[1] + math.sin(ang) * 18)
        hb = (sh_b[0] - 8, sh_b[1] + 14)
    for sh, hnd, col in ((sh_b, hb, bark_d), (sh_f, hf, bark)):
        mid = ((sh[0] + hnd[0]) / 2, (sh[1] + hnd[1]) / 2 - 2)
        limb(img, sh, mid, 6, 5, col)
        limb(img, mid, hnd, 5, 3, col)
        for j in range(3):  # dedos de galho
            line(img, hnd, (hnd[0] + (j - 1) * 4 + (hnd[0] - mid[0]) * 0.3, hnd[1] + (hnd[1] - mid[1]) * 0.3 + (j - 1) * 2), bark_d, 1)
    # copa seca com folhas mortas e musgo
    for k in range(7):
        a = -math.pi + k / 6 * math.pi
        bx, by = top[0] + math.cos(a) * 14, top[1] - 2 + math.sin(a) * 8
        line(img, (top[0], top[1] + 2), (bx, by), bark_d, 2)
        ellipse(img, bx, by, 4, 3, hexc('#5a3a4a') if k % 2 else hexc('#6e4a3a'))
        px(img, bx, by - 1, hexc('#a0607a'))
    ellipse(img, top[0], top[1] + 3, 9, 3, moss)
    img = outline(img, hexc('#0e0808'))
    for k in range(5):  # névoa rosada na copa
        a = k * 1.3 + step
        ellipse(img, top[0] + math.cos(a) * 12, top[1] - 6 - abs(math.sin(a)) * 5, 1.4, 1.2, MIST + (120,))
    return img


def tree():
    D = dict(step=0.0, arm=0.0, cast=0.0, lean=0.0)
    K = {
        'idle': [dict(D, step=i / 4 * 1.0, lean=0.2 * math.sin(i / 4 * 6.28)) for i in range(4)],
        'walk': [dict(D, step=i / 6 * 6.28) for i in range(6)],
        'windup': [dict(D, arm=0.5, lean=-0.3), dict(D, arm=1.0, lean=-0.6)],
        'attack': [dict(D, arm=1.6, lean=0.5), dict(D, arm=2.0, lean=0.9), dict(D, arm=2.0, lean=0.6), dict(D, arm=0.5, lean=0.1)],
        'cast': [dict(D, cast=0.4), dict(D, cast=1.0, lean=0.3), dict(D, cast=1.0, lean=0.3), dict(D, cast=0.3)],
        'hurt': [dict(D, lean=-0.6, hurt=True), dict(D, lean=-0.3)],
        'death': [dict(D, lean=-0.8), dict(D, lean=-1.2, cast=0.5)],
    }
    post = lambda im: polish(im, outline_col=(14, 8, 8), aura=(190, 50, 140), aura_a=45)
    A = {k: render_fn(draw_tree, v, k in ('idle', 'walk'), post) for k, v in K.items()}
    A['death'] += hold(fade_out(A['death'][-1], 4))
    save('enemies', 'arvore', A, 72, 72, [35, 66], dict(idle=4, walk=6, windup=6, attack=12, cast=8, hurt=10, death=7), ('idle', 'walk'))


if __name__ == '__main__':
    wolf_boss()
    wolf_cub()
    tree()
    print('lobo e árvore ok')
