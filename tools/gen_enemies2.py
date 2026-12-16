"""Inimigos e chefes das regiões 2 a 6:
  bruto (Bruto de Pedra), guardiao (Guardião Blindado), voador (Corvo de Névoa), verme (Verme das Profundezas),
  fera (Fera das Raízes Antigas), guardiao_fortaleza (Guardião da Fortaleza Caída), cavaleiro_corrompido (chefe final).
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from humanoid import *
from gen_characters import seq, U, rotate, shift, SOLDIER, CORRUPT_AURA, ENEMY_SMEAR, BOSS_SMEAR
from anim import render_poses, render_fn, hold, polish, SUB

ROOT = os.path.join(os.path.dirname(__file__), '..')


def save(folder, name, A, fw, fh, origin, fps, loops):
    """A: animações já com quadros intermediários (SUB quadros por quadro-chave)."""
    rows, meta = [], {}
    for k, fr in A.items():
        rows.append(fr)
        meta[k] = dict(row=len(rows) - 1, frames=len(fr), fps=fps.get(k, 10) * SUB, loop=k in loops)
    d = os.path.join(ROOT, 'assets', folder)
    os.makedirs(d, exist_ok=True)
    sheet(rows, fw, fh).save(os.path.join(d, name + '.png'))
    json.dump(dict(frame_w=fw, frame_h=fh, origin=origin, sub=SUB, anims=meta), open(os.path.join(d, name + '.json'), 'w'), indent=1)
    print(name, len(meta))


def fade_out(img, n=4):
    return [recolor_alpha(img, 1.0 - (k + 1) / (n + 1)) for k in range(n)]


def humanoid_set(H, B, extra, death_lie=True, hipx=None, loops=('idle', 'walk'), post=None):
    """Conjunto básico (idle/walk/hurt/death) + animações extras."""
    hx, hy = B['hip']
    A = {}
    A['idle'] = [U(B, hip=(hx, hy + 0.8 * math.sin(i / 4 * 6.28)), cape=B['cape'] + 3 * math.sin(i / 4 * 6.28)) for i in range(4)]
    th = [22, 8, -12, -22, -8, 12]
    A['walk'] = [U(B, lf=(th[i], 12 + abs(th[i]) * 0.5), lb=(th[(i + 3) % 6], 12 + abs(th[(i + 3) % 6]) * 0.5),
                   hip=(hx, hy - abs(math.sin(i / 6 * 6.28)) * 1.2), lean=B['lean'] + 3) for i in range(6)]
    A.update(extra)
    A['hurt'] = [U(B, lean=-16, hip=(hx - 2, hy), cape=40), U(B, lean=-6, hip=(hx - 1, hy))]
    A['death'] = [U(B, lean=-18, hip=(hx - 2, hy), cape=50), U(B, lean=0, hip=(hx - 2, hy + 4), lf=(50, 90), lb=(-30, 40)),
                  U(B, lean=18, hip=(hx - 1, hy + 9), lf=(80, 140), lb=(-20, 120), af=(20, 0))]
    out = {k: render_poses(H, v, k in loops, post) for k, v in A.items()}
    last = out['death'][-1]
    out['death'] += hold(fade_out(last, 4))
    return out


# ------------------------------------------------------------------ Bruto de Pedra
def bruto():
    pal = dict(SOLDIER, armor_l='#94866c', armor_m='#62543c', armor_d='#3a3024', cloth='#7a2a20', cape_m='#3a2a22', cape_d='#241a14',
               cape_l='#5a4232', skin='#8a6a5a', leather='#5a3424', leather_d='#2e1a12', steel_l='#b8b4c4', steel_m='#76728a',
               rust_l='#a08a72', rust_m='#64503c')
    H = Humanoid(pal, s=1.45, fw=96, fh=88, helmet='open', weapon='club', cape=False, plume=False, eyes='#ffae3a', bulk=1.45)
    B = P(hip=(46, 58), af=(30, 40), ab=(-10, 30), wpn=120, lean=14, cape=10, lf=(14, 10), lb=(-12, 10))
    wind = U(B, af=(170, 10), ab=(150, 20), wpn=200, lean=-6, hip=(44, 58))
    slam = U(B, af=(70, 0), ab=(80, 0), wpn=50, lean=30, hip=(50, 62), lf=(50, 60), lb=(-30, 30))
    extra = {'windup': [U(B, af=(100, 20), wpn=150), wind, U(wind, hip=(43.5, 58)), U(wind, hip=(44, 57.5))],
             'attack': [U(slam, af=(130, 0), ab=(130, 0), wpn=120), slam, U(slam, wpn=40), U(slam, wpn=40), U(B, lean=18)]}
    H.smear_col = ENEMY_SMEAR
    H.smear_r = (5, 21)
    A = humanoid_set(H, B, extra, post=lambda im: polish(im, aura=CORRUPT_AURA, aura_a=55))
    save('enemies', 'bruto', A, 96, 88, [46, 80], dict(idle=5, walk=7, windup=7, attack=12, hurt=10, death=9), ('idle', 'walk'))


# ------------------------------------------------------------------ Guardião Blindado
def guardiao():
    pal = dict(SOLDIER, armor_l='#a8aab8', armor_m='#72748a', armor_d='#4a4c5e', cloth='#5a1e28', shield_m='#4a4c5e',
               shield_f='#6a1e2a', steel_l='#dcdcec', steel_m='#9a9cb0', gold='#c0a050', gold_d='#7a6030', cape_m='#5a1e28',
               cape_d='#3a121a', cape_l='#8a2e3a')
    H = Humanoid(pal, weapon='spear', helmet='great', shield_kind='tower', cape=True, plume=False, eyes='#ff6a4a', bulk=1.15)
    B = P(af=(60, -20), ab=(10, 60), wpn=90, lean=6, cape=12, shield=0.8)
    wind = U(B, ab=(-40, 40), wpn=90, lean=-2, hip=(29, 42), shield=0.5)
    thrust = U(B, ab=(85, 0), wpn=90, lean=18, hip=(35, 43), lf=(50, 30), lb=(-40, 10), shield=0.6)
    extra = {'windup': [U(B, wpn=90), wind, U(wind, hip=(28.5, 42)), wind],
             'attack': [U(thrust, ab=(40, 30)), thrust, U(thrust, hip=(36, 43)), U(B, lean=10)],
             'block': [U(B, af=(80, -40), shield=1.5, lean=10, hip=(30, 43))]}
    H.smear_col = ENEMY_SMEAR
    A = humanoid_set(H, B, extra, post=lambda im: polish(im, aura=CORRUPT_AURA, aura_a=55))
    save('enemies', 'guardiao', A, 64, 64, [31, 57], dict(idle=5, walk=7, windup=8, attack=14, block=4, hurt=10, death=9), ('idle', 'walk'))


# ------------------------------------------------------------------ Corvo de Névoa (voador)
def draw_crow(flap=0.0, dive=0.0, hurt=False, beak=0.0):
    img = new(44, 36)
    body, dark, light = hexc('#3a3650'), hexc('#24202e'), hexc('#6a6488')
    eye = hexc('#ff5a8a')
    cx, cy = 22, 18
    ang = dive * 0.9
    # asas
    for side, col in ((-1, dark), (1, body)):
        w = 15 - dive * 6
        tip = (cx - 4 * side - w * 0.6, cy - 10 * math.cos(flap) - 2)
        poly(img, [(cx - 2, cy - 1), tip, (tip[0] - 6, tip[1] + 4 + 6 * math.sin(flap)), (cx - 6, cy + 3)], col)
        for k in range(3):
            px(img, tip[0] - 2 - k * 2, tip[1] + 3 + k * 1.5 + 6 * math.sin(flap) * 0.5, light)
    ellipse(img, cx, cy, 7, 4.5, body)
    ellipse(img, cx - 1, cy - 1, 4.5, 2.5, light)
    # cauda
    poly(img, [(cx - 6, cy), (cx - 13, cy - 2 + dive * 3), (cx - 12, cy + 3)], dark)
    # cabeça e bico
    ellipse(img, cx + 7, cy - 2 + dive * 2, 3.5, 3, body)
    poly(img, [(cx + 9, cy - 3 + dive * 2), (cx + 15 + dive * 2, cy - 1 + dive * 3 + beak), (cx + 9, cy + dive * 2)], hexc('#d8b060'))
    px(img, cx + 8, cy - 3 + dive * 2, eye)
    # névoa rosada nas penas
    px(img, cx - 3, cy + 4, hexc('#c0407a'))
    px(img, cx + 2, cy + 4, hexc('#c0407a'))
    img = outline(img)
    if ang:
        img = img.rotate(-ang * 35, resample=Image.NEAREST, center=(cx, cy))
    return flash_white(img) if hurt else img


def voador():
    K = {'fly': [dict(flap=i / 6 * 6.28) for i in range(6)],
         'windup': [dict(flap=0.4, beak=1), dict(flap=0.0, beak=2), dict(flap=-0.4, beak=2)],
         'dive': [dict(flap=1.4, dive=1.0, beak=2), dict(flap=1.6, dive=1.0, beak=2)],
         'hurt': [dict(flap=2.0, hurt=True), dict(flap=2.2)]}
    post = lambda im: polish(im, aura=CORRUPT_AURA, aura_a=60)
    A = {k: render_fn(draw_crow, v, k in ('fly', 'dive'), post) for k, v in K.items()}
    d = post(draw_crow(flap=2.5, dive=0.6))
    A['death'] = hold([d, shift(rotate(d, 90, 22, 18), 0, 4)] + fade_out(shift(rotate(d, 180, 22, 18), 0, 8), 3))
    save('enemies', 'voador', A, 44, 36, [22, 26], dict(fly=12, windup=8, dive=10, hurt=10, death=10), ('fly', 'dive'))


# ------------------------------------------------------------------ Verme das Profundezas
def draw_worm(height=1.0, sway=0.0, mouth=0.0, hurt=False, mound=True):
    img = new(48, 52)
    seg, seg_d, belly = hexc('#7a5a6e'), hexc('#4e3446'), hexc('#c09aa8')
    base = (24, 50)
    if mound:
        ellipse(img, 24, 50, 14, 4, hexc('#4a4256'))
        for k in range(5):
            ellipse(img, 13 + k * 5.5, 48 + (k % 2), 2.5, 1.5, hexc('#6e6a7a'))
    n = int(9 * height)
    pts = []
    for i in range(n):
        t = i / 9
        x = base[0] + math.sin(t * 2.4 + sway) * 6 * t
        y = base[1] - 4 - i * 4.6
        pts.append((x, y))
    for i, (x, y) in enumerate(pts):
        r = 7.5 - i * 0.35
        ellipse(img, x, y, r, 3.4, seg_d if i % 2 else seg)
        line(img, (x - r + 2, y + 1), (x + r - 2, y + 1), belly)
    if pts:
        hx, hy = pts[-1]
        ellipse(img, hx + 1, hy - 2, 7, 5.5, seg)
        # boca circular com dentes
        poly(img, [(hx + 2, hy - 4 - mouth * 3), (hx + 9 + mouth * 2, hy - 2), (hx + 2, hy + mouth * 3)], hexc('#2a1222'))
        for k in range(3):
            px(img, hx + 4 + k * 2, hy - 3 - mouth * 2 + k, hexc('#f0e8d0'))
            px(img, hx + 4 + k * 2, hy + mouth * 2 - k, hexc('#f0e8d0'))
        px(img, hx - 1, hy - 5, hexc('#ffd060'))
    img = outline(img)
    return flash_white(img) if hurt else img


def verme():
    K = {'hidden': [dict(height=0.0), dict(height=0.12)],
         'emerge': [dict(height=h) for h in (0.2, 0.45, 0.7, 0.9, 1.0)],
         'idle': [dict(sway=math.sin(i / 4 * 6.28) * 0.35) for i in range(4)],
         'windup': [dict(sway=-0.5, mouth=0.5), dict(sway=-0.8, mouth=1.0), dict(sway=-0.9, mouth=1.2)],
         'attack': [dict(sway=0.8, mouth=1.2), dict(sway=1.2, mouth=1.4), dict(sway=0.6, mouth=0.6), dict(sway=0.0)],
         'burrow': [dict(height=h) for h in (0.8, 0.5, 0.25, 0.05)],
         'hurt': [dict(mouth=1.0, hurt=True), dict(mouth=0.5)]}
    post = lambda im: polish(im, aura=CORRUPT_AURA, aura_a=50)
    A = {k: render_fn(draw_worm, v, k in ('idle', 'hidden'), post) for k, v in K.items()}
    A['death'] = hold([post(draw_worm(sway=1.5, mouth=1.4)), post(draw_worm(height=0.6, sway=2.0))] + fade_out(post(draw_worm(height=0.3, sway=2.5)), 3))
    save('enemies', 'verme', A, 48, 52, [24, 50], dict(hidden=3, emerge=12, idle=6, windup=9, attack=12, burrow=10, hurt=10, death=9),
         ('idle', 'hidden'))


# ------------------------------------------------------------------ Fera das Raízes Antigas (chefe)
def draw_beast(step=0.0, rear=0.0, mouth=0.0, crouch=0.0, glow=0.0, hurt=False):
    W, Hh = 176, 128
    img = new(W, Hh)
    bark, bark_d, bark_l = hexc('#5a4430'), hexc('#3a2a1c'), hexc('#7e6448')
    moss, moss_l = hexc('#4e7a34'), hexc('#7aae4a')
    eye = mix(hexc('#ffb040'), hexc('#ff4a2a'), glow)
    gy = 120
    cx = 84
    body_y = gy - 46 + crouch * 10 - rear * 10
    tilt = -rear * 22
    # patas (troncos)
    legs = [(cx - 36, 0.0, bark_d), (cx + 26, math.pi, bark_d), (cx - 28, math.pi, bark), (cx + 34, 0.0, bark)]
    for i, (lx, ph, col) in enumerate(legs):
        lift = max(0.0, math.sin(step + ph)) * 6
        front = lx > cx
        top = (lx, body_y + 10 - (rear * 18 if front else 0))
        knee = (lx + 4 + math.sin(step + ph) * 6, (top[1] + gy) / 2 - lift)
        foot = (lx + 2 + math.sin(step + ph) * 9 + (rear * 10 if front else 0), gy - lift - (rear * 26 if front else 0))
        limb(img, top, knee, 13, 11, col)
        limb(img, knee, foot, 11, 9, col)
        for k in range(3):  # garras de raiz
            line(img, foot, (foot[0] - 6 + k * 6, foot[1] + 4), bark_d, 2)
    # corpo
    pts = []
    for k in range(24):
        a = k / 24 * 2 * math.pi
        r = 1 + 0.08 * math.sin(a * 5)
        pts.append((cx + math.cos(a) * 52 * r, body_y + math.sin(a) * 28 * r + math.cos(a) * tilt * 0.6))
    poly(img, pts, bark)
    for k in range(9):  # sulcos da casca, com veios claros ao lado
        x = cx - 44 + k * 11
        line(img, (x, body_y - 18), (x + 4, body_y + 18), bark_d)
        line(img, (x + 2, body_y - 16), (x + 5, body_y + 6), bark_l)
    # barriga mais escura e rachaduras com seiva brilhante (a corrupção por dentro da Fera)
    ellipse(img, cx + 4, body_y + 16, 40, 9, bark_d)
    sap = mix(hexc('#e8902a'), hexc('#ffe08a'), glow)
    for k, (x0, y0, x1, y1) in enumerate([(-30, -6, -22, 10), (-8, -10, -2, 6), (14, -4, 22, 12), (32, -8, 38, 4)]):
        mid = (cx + (x0 + x1) / 2 + 3, body_y + (y0 + y1) / 2)
        line(img, (cx + x0, body_y + y0), mid, sap, 1)
        line(img, mid, (cx + x1, body_y + y1), sap, 1)
        if glow > 0.3:
            px(img, mid[0], mid[1], hexc('#ffffff'))
    # musgo nas costas
    for k in range(10):
        my = body_y - 22 - math.sin(k) * 3 + (k / 9) * tilt * 0.5
        ellipse(img, cx - 40 + k * 9, my, 7, 5, moss)
        ellipse(img, cx - 41 + k * 9, my - 2, 3, 2, moss_l)
        # musgo pendurado e florzinhas
        if k % 2 == 0:
            line(img, (cx - 40 + k * 9, my + 3), (cx - 41 + k * 9, my + 9 + (k % 3)), moss, 2)
        if k % 3 == 1:
            px(img, cx - 39 + k * 9, my - 4, hexc('#f0d0e8'))
            px(img, cx - 38 + k * 9, my - 4, hexc('#ffb0d8'))
    # chifres de galhos
    hx, hy = cx + 54, body_y - 6 + tilt * 0.9
    for side in (-1, 1):
        b0 = (hx - 6, hy - 14)
        b1 = (hx - 16 - side * 6, hy - 40)
        line(img, b0, b1, bark_d, 4)
        line(img, b1, (b1[0] - 10, b1[1] - 8), bark_d, 3)
        line(img, ((b0[0] + b1[0]) / 2, (b0[1] + b1[1]) / 2), (b0[0] + 6, b1[1] + 2), bark_d, 2)
    # cabeça
    ellipse(img, hx, hy, 22, 17, bark)
    ellipse(img, hx + 2, hy - 4, 14, 8, bark_l)
    poly(img, [(hx + 6, hy + 2), (hx + 30, hy + 4 + mouth * 6), (hx + 8, hy + 14 + mouth * 10)], hexc('#20140c'))
    for k in range(4):
        px(img, hx + 10 + k * 5, hy + 4 + mouth * 2 + k * 0.6, hexc('#e8dcc0'))
        px(img, hx + 10 + k * 5, hy + 11 + mouth * 8 - k, hexc('#e8dcc0'))
    ellipse(img, hx + 8, hy - 4, 3, 2.5, eye)
    if glow > 0.2:
        ellipse(img, hx + 8, hy - 4, 5, 4, mix(eye, (255, 255, 255, 255), 0.0))
        px(img, hx + 8, hy - 5, hexc('#ffffff'))
    # cauda de raízes
    tail = [(cx - 52, body_y), (cx - 70, body_y - 10 + math.sin(step) * 4), (cx - 82, body_y - 20)]
    for a0, b0 in zip(tail, tail[1:]):
        line(img, a0, b0, bark_d, 6)
    img = outline(img, hexc('#120a06'))
    return flash_white(img) if hurt else img


def fera():
    K = {}
    K['idle'] = [dict(step=0, crouch=0.15 * math.sin(i / 6 * 6.28)) for i in range(6)]
    K['walk'] = [dict(step=i / 6 * 6.28) for i in range(6)]
    K['roar'] = [dict(rear=0.3, mouth=0.5), dict(rear=0.6, mouth=1.0, glow=0.5), dict(rear=0.7, mouth=1.2, glow=1.0),
                 dict(rear=0.7, mouth=1.2, glow=1.0), dict(rear=0.5, mouth=1.0, glow=0.8), dict(rear=0.1, mouth=0.3)]
    K['charge_wind'] = [dict(crouch=0.5, glow=0.3), dict(crouch=0.8, glow=0.6, mouth=0.4), dict(crouch=0.9, glow=0.8, mouth=0.6)]
    K['charge'] = [dict(step=i / 4 * 6.28, crouch=0.3, mouth=0.8) for i in range(4)]
    K['slam_wind'] = [dict(rear=0.3), dict(rear=0.7, mouth=0.4), dict(rear=1.0, mouth=0.6, glow=0.6), dict(rear=1.0, mouth=0.8, glow=0.8)]
    K['slam'] = [dict(rear=0.2, crouch=0.6, mouth=1.0), dict(crouch=0.9, mouth=0.8), dict(crouch=0.7, mouth=0.4), dict(crouch=0.3)]
    K['spit'] = [dict(mouth=0.4, crouch=0.2), dict(mouth=1.3, crouch=0.4, glow=0.5), dict(mouth=1.0, crouch=0.3), dict(mouth=0.2)]
    K['stagger'] = [dict(crouch=1.0, hurt=True), dict(crouch=1.0, mouth=0.6), dict(crouch=0.9, mouth=0.4)]
    K['death'] = [dict(rear=0.4, mouth=1.4, glow=1.0), dict(crouch=0.8, mouth=1.0), dict(crouch=1.0, mouth=0.2)]
    loops = ('idle', 'walk', 'charge')
    # completa as chaves que faltam para a interpolação não "pular"
    defaults = dict(step=0.0, rear=0.0, mouth=0.0, crouch=0.0, glow=0.0)
    K = {k: [dict(defaults, **d) for d in v] for k, v in K.items()}
    post = lambda im: polish(im, outline_col=(18, 10, 6), aura=(120, 200, 80), aura_a=40)
    A = {k: render_fn(draw_beast, v, k in loops, post) for k, v in K.items()}
    A['death'] += hold(fade_out(A['death'][-1], 5))
    save('bosses', 'fera', A, 176, 128, [84, 120], dict(idle=6, walk=8, roar=8, charge_wind=7, charge=12, slam_wind=7, slam=12, spit=10,
                                                        stagger=8, death=7), loops)


# ------------------------------------------------------------------ Guardião da Fortaleza Caída (chefe)
def guardiao_fortaleza():
    pal = dict(armor_l='#b0b4c8', armor_m='#7a7e96', armor_d='#4e5268', leather='#4a3a30', leather_d='#2c2220',
               cape_m='#6a1e28', cape_d='#40121a', cape_l='#9a2e3a', gold='#d8b45a', gold_d='#8a6a2a', visor='#0a0810',
               plume='#e8d8b0', plume_d='#a89870', cloth='#4a1a22', steel_l='#e0e4f0', steel_m='#9094ac', skin='#555555',
               shield_m='#5e6278', shield_f='#7a1e2a', magic_l='#ffb0d8', magic_d='#c0408a', emblem='#d8b45a')
    H = Humanoid(pal, s=2.1, fw=192, fh=160, helmet='great', weapon='mace', shield_kind='tower', cape=True, plume=False,
                 eyes='#ff5ab0', bulk=1.25)
    B = P(hip=(92, 116), af=(50, -10), ab=(30, 40), wpn=140, lean=6, cape=12, lf=(10, 5), lb=(-8, 5), shield=0.8)
    A = {}
    A['idle'] = [U(B, hip=(92, 116 + math.sin(i / 6 * 6.28))) for i in range(6)]
    th = [20, 6, -12, -20, -6, 12]
    A['walk'] = [U(B, lf=(th[i], 10 + abs(th[i]) * 0.5), lb=(th[(i + 3) % 6], 10 + abs(th[(i + 3) % 6]) * 0.5),
                   hip=(92, 116 - abs(math.sin(i / 6 * 6.28)) * 1.5), lean=8) for i in range(6)]
    A['guard'] = [U(B, af=(80, -40), shield=1.6, lean=10, hip=(92, 118)), U(B, af=(80, -40), shield=1.6, lean=10, hip=(92, 118.5))]
    up = U(B, ab=(175, 0), wpn=182, lean=-8, hip=(90, 113))
    sl = U(B, ab=(75, 0), wpn=60, lean=26, hip=(98, 122), lf=(60, 80), lb=(-40, 60))
    A['slam_wind'] = [U(B, ab=(100, 20), wpn=130), U(up, ab=(150, 0), wpn=160), up, U(up, hip=(90, 112))]
    A['slam'] = [U(sl, ab=(130, 0), wpn=130), sl, U(sl, wpn=50), U(sl, wpn=50), U(sl, hip=(96, 120), lean=16), B]
    bw = U(B, af=(40, -10), shield=0.6, lean=-6, hip=(88, 118))
    bh = U(B, af=(95, -45), shield=1.8, lean=26, hip=(100, 118), lf=(55, 40), lb=(-45, 10))
    A['bash_wind'] = [bw, U(bw, hip=(87, 118)), U(bw, hip=(86.5, 118))]
    A['bash'] = [U(bh, lf=(35, 20), lb=(-20, 30)), bh, U(bh, lf=(10, 30), lb=(-45, 10)), U(bh, lf=(50, 20))]
    A['leap'] = [U(B, hip=(92, 124), lf=(60, 100), lb=(-10, 80), lean=14), U(up, hip=(92, 104), lf=(40, 80), lb=(0, 60)),
                 U(up, hip=(92, 100), lf=(50, 90), lb=(10, 70)), U(sl, hip=(96, 108), lf=(30, 40), lb=(-10, 30)), sl, B]
    A['stagger'] = [U(B, lean=-20, hip=(86, 118), af=(-20, 30), shield=0.2), U(B, lean=-14, hip=(87, 122), lf=(40, 70), lb=(-20, 40)),
                    U(B, lean=-12, hip=(87, 122), lf=(40, 70), lb=(-20, 40)), B]
    roar = U(B, ab=(160, -20), af=(140, -20), wpn=200, shield=1.2, lean=-14, hip=(92, 113), cape=60, glow=1.0)
    A['roar'] = [U(B, lean=20, hip=(92, 122)), roar, U(roar, hip=(92, 112)), roar, U(roar, hip=(92, 112)), B]
    A['death'] = [U(B, lean=-20, hip=(86, 118), cape=40), U(B, lean=-5, hip=(88, 126), lf=(60, 100), lb=(-30, 60), wpn=60),
                  U(B, lean=10, hip=(90, 132), lf=(85, 150), lb=(-20, 130), ab=(30, 0), wpn=30, cape=10)]
    H.smear_col = BOSS_SMEAR
    H.smear_r = (6, 22)
    loops = ('idle', 'walk', 'guard')
    post = lambda im: polish(im, aura=(200, 60, 150), aura_a=50)
    out = {k: render_poses(H, v, k in loops, post) for k, v in A.items()}
    out['death'] += hold(fade_out(out['death'][-1], 5))
    save('bosses', 'guardiao_fortaleza', out, 192, 160, [92, 146],
         dict(idle=6, walk=7, guard=4, slam_wind=7, slam=13, bash_wind=8, bash=12, leap=9, stagger=8, roar=8, death=7), ('idle', 'walk', 'guard'))


# ------------------------------------------------------------------ Cavaleiro Corrompido (chefe final)
def cavaleiro_corrompido():
    pal = dict(armor_l='#5a5468', armor_m='#3a3446', armor_d='#221e2c', leather='#3a2430', leather_d='#22141c',
               cape_m='#6a1a3a', cape_d='#3e0e22', cape_l='#a02a5a', gold='#c0407a', gold_d='#7a1e4a', visor='#0a0610',
               plume='#ff6ab0', plume_d='#a03a70', cloth='#2a1a2a', steel_l='#e8d0e8', steel_m='#8a6a8a', skin='#555555',
               shield_m='#333333', shield_f='#333333', magic_l='#ffc0e8', magic_d='#d04090', emblem='#ff6ab0')
    H = Humanoid(pal, s=1.35, fw=112, fh=96, helmet='knight', weapon='greatsword', cape=True, plume=True, eyes='#ff6ab0', bulk=1.1,
                 cape_len=1.3)
    B = P(hip=(54, 66), af=(30, 60), ab=(40, 50), wpn=145, lean=8, cape=20)
    A = {}
    A['idle'] = [U(B, hip=(54, 66 + 0.8 * math.sin(i / 6 * 6.28)), cape=18 + 5 * math.sin(i / 6 * 6.28), glow=0.3 * (i % 2)) for i in range(6)]
    th = [35, 20, 0, -25, -35, -15, 10, 30]
    kn = [10, 5, 25, 55, 45, 60, 40, 15]
    A['run'] = [U(B, hip=(55, 66 - (1 if i % 4 in (0, 3) else 0)), lean=14, lf=(th[i], kn[i]), lb=(th[(i + 4) % 8], kn[(i + 4) % 8]), cape=45)
                for i in range(8)]
    wind = U(B, af=(160, 15), ab=(165, 15), wpn=205, lean=-6, lf=(15, 10), lb=(-20, 10), glow=0.6)
    strike = U(B, af=(75, 0), ab=(80, 0), wpn=72, lean=18, hip=(58, 67), lf=(45, 35), lb=(-30, 15), cape=50)
    follow = U(strike, af=(40, 10), ab=(45, 10), wpn=28)
    A['slash_wind'] = [U(B, glow=0.3), wind, U(wind, glow=1.0)]
    A['slash'] = [U(strike, wpn=120), strike, follow, follow, B]
    low = U(B, af=(-50, 40), ab=(-40, 40), wpn=-110, lean=12, hip=(52, 68), lf=(45, 50), lb=(-35, 20), wb=1)
    up = U(strike, af=(150, 0), ab=(150, 0), wpn=175, lean=6, hip=(58, 64))
    A['slash2'] = [low, U(low, af=(10, 30), ab=(15, 30), wpn=10, wb=0), U(strike, af=(95, 0), ab=(95, 0), wpn=95), up, B]
    dash = U(B, af=(-70, 10), ab=(-80, 10), wpn=-95, lean=38, hip=(56, 70), lf=(70, 70), lb=(-45, 20), cape=100, wb=1)
    A['dash'] = [U(B, hip=(54, 69), lean=20), dash, U(dash, cape=110), U(strike, lean=20)]
    A['plunge'] = [U(B, af=(175, 0), ab=(175, 0), wpn=185, lf=(40, 80), lb=(0, 60), cape=60),
                   U(B, af=(20, 0), ab=(25, 0), wpn=5, lf=(30, 50), lb=(-10, 40), cape=150, lean=10),
                   U(B, af=(15, 0), ab=(20, 0), wpn=0, lf=(25, 40), lb=(-15, 30), cape=160, lean=8),
                   U(B, af=(55, 0), ab=(60, 0), wpn=35, hip=(56, 72), lf=(70, 120), lb=(-30, 110), lean=28, cape=30)]
    cast = U(B, af=(150, -20), ab=(-40, 20), wpn=200, lean=-6, glow=1.0, cape=40)
    A['cast'] = [U(B, glow=0.5), cast, U(cast, hip=(54, 65)), cast, U(cast, glow=0.6), B]
    A['stagger'] = [U(B, lean=-20, hip=(51, 66), af=(-20, 30), cape=50), U(B, lean=-12, hip=(52, 70), lf=(40, 70), lb=(-20, 40)),
                    U(B, lean=-12, hip=(52, 70), lf=(40, 70), lb=(-20, 40)), B]
    roar = U(B, af=(150, -20), ab=(-150, 20), wpn=200, lean=-14, hip=(54, 64), cape=70, glow=1.0)
    A['roar'] = [U(B, lean=20, hip=(54, 70)), roar, U(roar, hip=(54, 63)), roar, U(roar, hip=(54, 63)), B]
    A['death'] = [U(B, lean=-20, hip=(51, 66), cape=50), U(B, lean=-5, hip=(52, 72), lf=(60, 100), lb=(-30, 60), wpn=60),
                  U(B, lean=10, hip=(53, 76), lf=(85, 150), lb=(-20, 130), af=(30, 0), ab=(20, 0), wpn=30, cape=10)]
    H.smear_col = BOSS_SMEAR
    post = lambda im: polish(im, aura=(220, 60, 160), aura_a=70)
    out = {k: render_poses(H, v, k in ('idle', 'run'), post, tkey=True) for k, v in A.items()}
    out['death'] += hold(fade_out(out['death'][-1], 5))
    save('bosses', 'cavaleiro_corrompido', out, 112, 96, [54, 85],
         dict(idle=7, run=14, slash_wind=9, slash=15, slash2=15, dash=14, plunge=12, cast=9, stagger=8, roar=8, death=7),
         ('idle', 'run'))


if __name__ == '__main__':
    bruto()
    guardiao()
    voador()
    verme()
    fera()
    guardiao_fortaleza()
    cavaleiro_corrompido()
