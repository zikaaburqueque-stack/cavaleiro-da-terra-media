"""Gera as spritesheets do cavaleiro (uma por categoria de arma), inimigos e chefe.

Saída: assets/characters, assets/enemies, assets/bosses (PNG + JSON com metadados).
Executar a partir da raiz do projeto:  python3 tools/gen_characters.py
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from humanoid import *
from PIL import Image

ROOT = os.path.join(os.path.dirname(__file__), '..')

KNIGHT = dict(armor_l='#9a92ac', armor_m='#655c7a', armor_d='#3e3650', leather='#7a5236', leather_d='#4a3020',
              cape_m='#4d3b78', cape_d='#2e2250', cape_l='#7560a8', gold='#d9b25a', gold_d='#8e6a2a',
              scarf_l='#ff7a6a', scarf_m='#d63a3a', scarf_d='#8a1e2a',
              visor='#0d0a14', plume='#efe4c8', plume_d='#b9a988', cloth='#3a2e52', steel_l='#eef2f8',
              steel_m='#a3abc0', shield_m='#5d627a', shield_f='#2f5470', magic_l='#fff3b8', magic_d='#e8a83a',
              emblem='#e0ae48', skin='#d9a07a', rust_l='#b07a55', rust_m='#7d5038', neon='#5ff6ff')


def seq(*items):
    """seq((pose, n), pose, ...) -> lista de quadros (pose repetida n vezes)."""
    out = []
    for it in items:
        if isinstance(it, tuple):
            out += [it[0]] * it[1]
        else:
            out.append(it)
    return out


def U(base, **kw):
    p = dict(base)
    p.update(kw)
    return p


def rotate(img, deg, cx, cy):
    return img.rotate(deg, resample=Image.NEAREST, center=(cx, cy))


def shift(img, dx, dy):
    out = new(img.width, img.height)
    out.alpha_composite(img, (int(dx), int(dy)))
    return out


# ---------------------------------------------------------------- locomoção
HOLD = {
    'espadao': dict(af=(30.0, 60.0), ab=(40.0, 50.0), wpn=145.0),
    'adaga': dict(af=(20.0, 55.0), ab=(-15.0, 40.0), wpn=115.0),
    'orbe': dict(af=(18.0, 45.0), ab=(-12.0, 30.0), wpn=0.0, glow=0.0),
    'escudo': dict(af=(28.0, 55.0), ab=(-10.0, 30.0), wpn=0.0, shield=0.3),
}


def locomotion(w):
    h = HOLD[w]
    B = P(**h)
    A = {}
    A['idle'] = [U(B, hip=(31, 42 + 0.6 * (1 - math.cos(i / 8 * 2 * math.pi))), cape=14 + 5 * math.sin(i / 8 * 2 * math.pi),
                   lean=4 + 1.2 * math.sin(i / 8 * 2 * math.pi), head=0.4 * math.sin(i / 8 * 2 * math.pi),
                   af=(h['af'][0] + math.sin(i / 8 * 2 * math.pi) * 3, h['af'][1]), ab=(h['ab'][0] + math.sin(i / 8 * 2 * math.pi) * 3, h['ab'][1]))
                 for i in range(8)]
    th = [35, 20, 0, -25, -35, -15, 10, 30]
    kn = [10, 5, 25, 55, 45, 60, 40, 15]
    bob = [42, 43, 42.5, 41.3, 42, 43, 42.5, 41.3]
    run = []
    for i in range(8):
        j = (i + 4) % 8
        sw = math.sin(i / 8 * 2 * math.pi)
        run.append(U(B, hip=(32, bob[i]), lean=12 + 2.5 * math.sin(i / 8 * 4 * math.pi), lf=(th[i], kn[i]), lb=(th[j], kn[j]), cape=40 + 8 * sw,
                     af=(h['af'][0] - sw * 8, h['af'][1]), ab=(h['ab'][0] + sw * 25, h['ab'][1])))
    A['run'] = run
    A['run_start'] = [U(B, lean=6, lf=(15, 20), lb=(-10, 10), cape=22), U(B, lean=10, lf=(30, 30), lb=(-20, 30), cape=30, hip=(32, 42.5)),
                      run[1]]
    A['run_stop'] = [U(B, lean=-8, hip=(30, 43), lf=(40, 5), lb=(-20, 45), cape=40),
                     U(B, lean=-4, hip=(30, 43), lf=(30, 10), lb=(-15, 30), cape=25), U(B, lean=2, cape=18)]
    A['jump'] = [U(B, lean=6, lf=(40, 70), lb=(-10, 40), cape=55, hip=(31, 40)), U(B, lean=4, lf=(45, 80), lb=(0, 50), cape=65, hip=(31, 39))]
    A['fall'] = [U(B, lean=2, lf=(20, 30), lb=(-20, 20), cape=115, hip=(31, 41)), U(B, lean=0, lf=(15, 25), lb=(-25, 15), cape=125, hip=(31, 41))]
    A['land'] = [U(B, hip=(31, 47), lf=(55, 100), lb=(-5, 85), lean=14, cape=40), U(B, hip=(31, 45), lf=(35, 65), lb=(-5, 50), lean=8, cape=28),
                 U(B, hip=(31, 43), lean=5, cape=18)]
    ball = U(B, hip=(31, 47), lf=(80, 150), lb=(70, 140), lean=40, af=(60, 80), ab=(70, 80), cape=60, wpn=-160, wb=1)
    A['_dodge_ball'] = ball
    A['hurt'] = [U(B, lean=-18, hip=(29, 42), af=(-30, 20), ab=(-50, 10), cape=60, head=-1), U(B, lean=-12, hip=(29, 42), af=(-15, 25), ab=(-35, 20), cape=45),
                 U(B, lean=-2, cape=25)]
    A['death'] = [U(B, lean=-18, hip=(29, 42), af=(-30, 20), cape=60), U(B, lean=-8, hip=(29, 44), lf=(40, 80), lb=(-30, 30), cape=40, af=(20, 10)),
                  U(B, lean=10, hip=(30, 48), lf=(80, 140), lb=(-20, 120), cape=20, af=(30, 0)),
                  U(B, lean=25, hip=(30, 49), lf=(85, 150), lb=(-10, 140), cape=10, af=(10, 0), ab=(10, 0))]
    A['interact'] = [U(B, lean=8, af=(60, 20)), U(B, lean=10, af=(85, 5), wb=1), U(B, lean=10, af=(88, 0), wb=1), U(B, lean=6, af=(50, 20))]
    A['use_item'] = [U(B, af=(40, 60)), U(B, af=(90, 110), flask=1, wb=1), U(B, af=(120, 120), flask=1, head=-0.5, lean=-6, wb=1),
                     U(B, af=(120, 120), flask=1, head=-0.5, lean=-6, wb=1), U(B, af=(60, 60))]
    cl = []
    for i in range(4):
        sw = math.sin(i / 4 * 2 * math.pi)
        cl.append(U(B, lean=0, af=(170 + sw * 10, 10), ab=(170 - sw * 10, 10), lf=(20 + sw * 25, 40 + sw * 20),
                    lb=(20 - sw * 25, 40 - sw * 20), wb=1, sheath=1, cape=5, glow=0, shield=0))
    A['climb'] = cl
    return B, A


# ------------------------------------------------------------- ataques
def attacks(w, B):
    A = {}
    if w == 'espadao':
        wind = U(B, af=(160, 15), ab=(165, 15), wpn=205, lean=-6, lf=(15, 10), lb=(-20, 10), cape=10)
        strike = U(B, af=(75, 0), ab=(80, 5), wpn=72, lean=16, hip=(33, 43), lf=(45, 35), lb=(-30, 15), cape=45)
        follow = U(B, af=(40, 10), ab=(45, 10), wpn=28, lean=18, hip=(33, 43), lf=(45, 35), lb=(-30, 15), cape=50)
        A['atk1'] = seq(B, wind, (U(wind, wpn=210, hip=(30, 42)), 1), U(strike, wpn=110), strike, (follow, 2))
        up = U(B, af=(178, 0), ab=(178, 0), wpn=185, lean=-8, hip=(31, 41), lf=(10, 10), lb=(-15, 10))
        down = U(B, af=(95, 0), ab=(100, 0), wpn=100, lean=20, hip=(34, 45), lf=(55, 60), lb=(-35, 30), cape=50)
        low = U(down, af=(70, 0), ab=(75, 0), wpn=60)
        A['atk2'] = seq(follow, up, (U(up, wpn=190), 1), U(down, wpn=140), down, low, (low, 1), B)
        A['air'] = seq(U(B, af=(175, 0), ab=(175, 0), wpn=185, lf=(40, 80), lb=(0, 60), cape=60),
                       U(B, af=(120, 0), ab=(120, 0), wpn=120, lf=(40, 80), lb=(0, 60), cape=80),
                       U(B, af=(20, 0), ab=(25, 0), wpn=5, lf=(30, 50), lb=(-10, 40), cape=150, lean=10),
                       U(B, af=(15, 0), ab=(20, 0), wpn=0, lf=(25, 40), lb=(-15, 30), cape=160, lean=8),
                       U(B, af=(15, 0), ab=(20, 0), wpn=0, lf=(25, 40), lb=(-15, 30), cape=165, lean=8, hip=(31, 41)),
                       U(B, af=(40, 0), ab=(40, 0), wpn=20, hip=(31, 46), lf=(55, 100), lb=(-5, 85), lean=20, cape=40))
        ch = U(B, af=(-50, 40), ab=(-40, 40), wpn=-115, lean=12, hip=(30, 44), lf=(45, 50), lb=(-35, 20), cape=30, wb=1)
        A['charge'] = [U(ch, hip=(30 + (i % 2) * 0.6, 44), cape=30 + i * 3) for i in range(4)]
        A['charge_rel'] = seq(ch, U(ch, af=(10, 30), ab=(15, 30), wpn=10, wb=0), U(strike, af=(95, 0), ab=(95, 0), wpn=95, lean=22, hip=(35, 44)),
                              U(strike, af=(130, 0), ab=(130, 0), wpn=150, lean=12, hip=(35, 43)),
                              U(strike, af=(150, 0), ab=(150, 0), wpn=175, lean=6, hip=(34, 42)), (U(B, af=(80, 40), wpn=120), 2))
        jumpup = U(B, af=(178, 0), ab=(178, 0), wpn=182, hip=(31, 36), lf=(40, 80), lb=(0, 60), cape=60)
        slam = U(B, af=(55, 0), ab=(60, 0), wpn=35, hip=(33, 48), lf=(70, 120), lb=(-30, 110), lean=28, cape=30)
        A['ab1'] = seq(U(B, hip=(31, 45), lf=(40, 70), lb=(-10, 60), lean=10), jumpup, (U(jumpup, hip=(31, 34)), 1), U(jumpup, af=(120, 0), ab=(120, 0), wpn=120, hip=(32, 40)),
                       slam, (slam, 2), U(slam, hip=(32, 46), lean=18), B)
        back = U(B, af=(-80, 20), ab=(-75, 20), wpn=-100, lean=6, hip=(29, 43), lf=(30, 40), lb=(-40, 15), cape=20, wb=1)
        lunge = U(B, af=(90, 0), ab=(92, 0), wpn=92, lean=30, hip=(37, 45), lf=(65, 60), lb=(-55, 10), cape=70)
        A['ab2'] = seq(back, (U(back, hip=(28.5, 43)), 2), U(lunge, af=(20, 20), ab=(25, 20), wpn=10, wb=0), lunge, U(lunge, af=(120, 0), ab=(120, 0), wpn=140),
                       U(lunge, af=(150, 0), ab=(150, 0), wpn=170, lean=18), (U(lunge, af=(150, 0), ab=(150, 0), wpn=175, lean=14), 2), B)
        # Lâmina Giratória: giros alternando frente e costas
        def spin(a, lean, hipx):
            return U(B, af=(a, 0), ab=(a, 8), wpn=a, lean=lean, hip=(hipx, 43), lf=(35, 25), lb=(-30, 20), cape=60 + abs(a) * 0.2,
                     wb=1 if a < 0 else 0)
        A['ab3'] = seq(U(back, af=(-60, 20), ab=(-55, 20), wpn=-75), spin(-90, 4, 30), spin(90, 12, 32), spin(115, 10, 32),
                       spin(-95, -4, 30), spin(-115, -6, 30), spin(90, 12, 32), spin(115, 10, 32), spin(-95, -4, 30), B)
        # Queda do Sol: no chão, ergue a espada para o céu e a crava no chão
        ready = U(B, hip=(31, 44), lean=6, af=(60, 40), ab=(65, 40), wpn=80, lf=(25, 20), lb=(-15, 15), cape=20)
        raise_ = U(B, af=(176, 0), ab=(178, 0), wpn=182, hip=(31, 41.5), lean=-5, lf=(10, 5), lb=(-10, 5), cape=45, glow=0.6)
        high = U(raise_, af=(180, -4), ab=(181, -4), wpn=186, hip=(31, 41), cape=55, glow=1.0, head=-0.6)
        plant = U(B, af=(28, 0), ab=(32, 0), wpn=2, hip=(32, 48), lf=(70, 115), lb=(-25, 105), lean=24, cape=35, glow=1.0)
        A['ab4'] = seq(ready, U(raise_, glow=0.3), raise_, high, U(high, hip=(31, 40.5), glow=1.0), (U(high, cape=60), 1),
                       U(plant, hip=(32, 45), lean=14, af=(60, 0), ab=(64, 0), wpn=40), plant, (U(plant, hip=(32, 48.5)), 2),
                       U(plant, glow=0.6), U(plant, glow=0.3, hip=(32, 47)), U(B, hip=(31, 45), lean=10), B)
    elif w == 'orbe':
        cast = U(B, af=(85, 5), ab=(-30, 30), lean=8, glow=1.0, cape=25)
        A['atk1'] = seq(U(B, af=(40, 70), glow=0.6), cast, U(cast, af=(88, 0), glow=0.8, hip=(30.5, 42)), U(cast, af=(70, 15), glow=0.4), B)
        cast2 = U(B, af=(115, 10), ab=(-40, 20), lean=4, glow=1.0, cape=25)
        A['atk2'] = seq(U(B, af=(60, 60), glow=0.6), cast2, U(cast2, glow=0.8, hip=(30.5, 42)), U(cast2, af=(90, 15), glow=0.4), B)
        A['air'] = seq(U(B, af=(60, 50), glow=0.6, lf=(40, 70), lb=(-10, 40), cape=60), U(B, af=(55, 0), glow=1.0, lf=(40, 70), lb=(-10, 40), cape=60),
                       U(B, af=(50, 0), glow=0.8, lf=(40, 70), lb=(-10, 40), cape=60), U(B, af=(40, 20), glow=0.4, lf=(40, 70), lb=(-10, 40), cape=60),
                       U(B, lf=(40, 70), lb=(-10, 40), cape=60))
        A['charge'] = [U(B, af=(70, 45), ab=(75, 40), glow=0.6 + 0.4 * abs(math.sin(i / 4 * math.pi)), lean=6, hip=(31, 43), lf=(25, 30), lb=(-20, 15), cape=20 + i * 4)
                       for i in range(4)]
        A['charge_rel'] = seq(U(B, af=(70, 45), ab=(75, 40), glow=1.0, hip=(31, 43)), U(B, af=(90, 0), ab=(92, 0), glow=1.0, lean=14, hip=(33, 43), cape=50),
                              U(B, af=(92, 0), ab=(94, 0), glow=0.7, lean=12, hip=(32, 43), cape=45), U(B, af=(80, 10), ab=(80, 10), glow=0.3, lean=6), (B, 2))
        spread = U(B, af=(125, 0), ab=(-125, 0), glow=1.0, hip=(31, 41), lean=-2, cape=70)
        A['ab1'] = seq(U(B, af=(40, 90), ab=(40, 90), glow=0.8, hip=(31, 45), lf=(40, 70), lb=(-10, 60), lean=10), U(B, af=(20, 120), ab=(20, 120), glow=1.0, hip=(31, 46), lf=(45, 80), lb=(-10, 70), lean=14),
                       spread, (U(spread, cape=80), 2), U(spread, af=(100, 10), ab=(-100, 10), glow=0.6), U(B, glow=0.4), B)
        rise = U(B, af=(172, 0), ab=(-20, 30), glow=1.0, lean=-6, cape=40)
        A['ab2'] = seq(U(B, af=(90, 40), glow=0.7), U(rise, af=(140, 10)), rise, (U(rise, hip=(31, 41.5)), 3), U(rise, glow=0.7), U(B, af=(90, 30), glow=0.4), B)
    elif w == 'adaga':
        jab = U(B, af=(88, 0), ab=(-20, 40), wpn=92, lean=14, hip=(34, 42.5), lf=(40, 30), lb=(-30, 15), cape=40)
        A['atk1'] = seq(U(B, af=(40, 80), wpn=140), jab, U(jab, af=(86, 5)), U(B, af=(40, 60), wpn=120))
        bh_a = U(B, af=(125, -40), ab=(-10, 30), wpn=175, lean=4, hip=(32, 42))
        bh_b = U(B, af=(55, 30), ab=(-20, 30), wpn=35, lean=16, hip=(34, 42.5), lf=(35, 20), lb=(-30, 15), cape=40)
        A['atk2'] = seq(bh_a, U(bh_b, wpn=90, af=(90, 10)), bh_b, U(B, af=(40, 50), wpn=110))
        lo_a = U(B, af=(-20, 80), wpn=-30, lean=20, hip=(31, 45), lf=(55, 70), lb=(-30, 40), wb=1)
        lo_b = U(B, af=(70, 10), wpn=60, lean=24, hip=(35, 45), lf=(60, 70), lb=(-35, 40), cape=50)
        A['atk3'] = seq(lo_a, U(lo_b, af=(40, 20), wpn=20), lo_b, U(B, hip=(32, 43)))
        up_a = U(B, af=(20, 20), wpn=10, lean=14, hip=(31, 46), lf=(55, 80), lb=(-20, 60))
        up_b = U(B, af=(165, 0), wpn=178, lean=-6, hip=(32, 38), lf=(30, 60), lb=(-10, 40), cape=90)
        A['atk4'] = seq(up_a, U(up_b, af=(100, 0), wpn=110, hip=(32, 42)), up_b, U(up_b, hip=(32, 37)), U(up_b, af=(130, 0), wpn=150, hip=(32, 40)), B)
        A['air'] = seq(U(B, af=(150, -20), wpn=170, lf=(40, 70), lb=(-10, 40), cape=60), U(B, af=(85, 10), wpn=80, lf=(40, 70), lb=(-10, 40), cape=60, lean=10),
                       U(B, af=(45, 10), wpn=30, lf=(40, 70), lb=(-10, 40), cape=70, lean=14), U(B, af=(40, 20), wpn=40, lf=(40, 70), lb=(-10, 40), cape=70),
                       U(B, lf=(40, 70), lb=(-10, 40), cape=60))
        th_a = U(B, af=(-30, 60), wpn=60, lean=6, hip=(30, 43), lf=(20, 30), lb=(-25, 20), wb=1)
        th_b = U(B, af=(90, 0), ab=(-60, 10), wpn=90, lean=26, hip=(38, 45), lf=(65, 45), lb=(-55, 5), cape=70)
        A['thrust'] = seq(th_a, (U(th_a, hip=(29.5, 43)), 1), th_b, (U(th_b, hip=(39, 45)), 1), U(th_b, af=(70, 20), hip=(36, 44)), B)
        dash = U(B, af=(-70, 10), ab=(-80, 10), wpn=-95, lean=38, hip=(33, 46), lf=(70, 70), lb=(-45, 20), cape=90, wb=1)
        A['ab1'] = seq(U(B, hip=(31, 45), lean=20, lf=(45, 60), lb=(-20, 30)), dash, U(dash, hip=(35, 46)), U(dash, hip=(36, 46), cape=100),
                       U(B, af=(100, 0), wpn=100, lean=14, hip=(33, 43), lf=(40, 30), lb=(-30, 10)), B)
        fl = []
        angs = [(140, 170), (60, 40), (110, 130), (70, 60), (150, 175), (50, 30), (100, 95), (75, 70)]
        for i, (a, wa) in enumerate(angs):
            fl.append(U(B, af=(a, 0), ab=(-20 + (i % 2) * 40, 30), wpn=wa, lean=12 + (i % 2) * 4, hip=(33 + (i % 2), 43),
                        lf=(40, 35), lb=(-30, 15), cape=40 + i * 3))
        A['ab2'] = seq(U(B, af=(40, 80), wpn=140), *fl, B)
    elif w == 'escudo':
        bash = U(B, af=(90, -25), ab=(-30, 20), shield=1.2, lean=16, hip=(35, 43), lf=(45, 30), lb=(-35, 10), cape=45)
        A['atk1'] = seq(U(B, af=(10, 70), shield=0.5, lean=-2, hip=(30, 42)), U(bash, hip=(33, 43)), bash, U(bash, af=(80, -15)), U(B, af=(40, 40)))
        up_b = U(B, af=(145, -35), ab=(-30, 20), shield=1.6, lean=4, hip=(33, 40), lf=(30, 30), lb=(-20, 20), cape=60)
        A['atk2'] = seq(U(B, af=(20, 50), shield=0.4, lean=12, hip=(32, 45), lf=(50, 70), lb=(-20, 40)), U(up_b, af=(110, -20)), up_b, (U(up_b, hip=(33, 39)), 1),
                        U(up_b, af=(100, -10), hip=(33, 41)), B)
        A['air'] = seq(U(B, af=(130, -20), shield=1.2, lf=(50, 90), lb=(10, 80), cape=60, hip=(31, 40)),
                       U(B, af=(40, -10), shield=0.6, lf=(30, 60), lb=(-10, 40), cape=140, lean=10),
                       U(B, af=(20, -10), shield=0.4, lf=(25, 50), lb=(-10, 40), cape=160, lean=12),
                       U(B, af=(20, -10), shield=0.4, lf=(25, 50), lb=(-10, 40), cape=165, lean=12, hip=(31, 41)),
                       U(B, af=(40, -10), shield=0.6, hip=(32, 47), lf=(60, 110), lb=(-10, 95), lean=22, cape=40),
                       U(B, af=(40, 10), shield=0.5, hip=(31, 44), lf=(40, 70), lb=(-5, 50), lean=10))
        blk = U(B, af=(65, -40), ab=(10, 40), shield=1.0, lean=6, hip=(30.5, 43), lf=(30, 30), lb=(-30, 20), cape=20)
        A['block'] = [blk, U(blk, hip=(30.5, 43.4))]
        A['parry'] = seq(U(blk, af=(95, -45), shield=1.6, lean=12, hip=(32, 43)), U(blk, af=(100, -45), shield=1.8, lean=14, hip=(32.5, 43)),
                         U(blk, af=(85, -40), shield=1.4, lean=10), blk)
        A['counter'] = seq(U(blk, af=(20, 40), shield=0.6, hip=(30, 44), lean=-4), U(bash, af=(95, -30), shield=1.6, lean=26, hip=(38, 44), lf=(65, 50), lb=(-50, 5)),
                           (U(bash, af=(100, -35), shield=1.8, lean=28, hip=(39, 44), lf=(65, 50), lb=(-50, 5)), 2),
                           U(bash, af=(140, -30), shield=1.6, lean=8, hip=(37, 41)), U(bash, af=(80, -10), hip=(35, 43)), B)
        chg = []
        th = [35, 0, -35, 10]
        kn = [10, 25, 45, 40]
        for i in range(4):
            j = (i + 2) % 4
            chg.append(U(B, af=(85, -45), ab=(-20, 30), shield=1.3, lean=22, hip=(33, 42.5 + (i % 2) * 0.6), lf=(th[i], kn[i]), lb=(th[j], kn[j]), cape=70))
        A['ab1'] = seq(U(blk, lean=14, hip=(31, 44)), *chg, U(B, af=(60, -10), shield=0.8, lean=6))
        raise_ = U(B, af=(170, -5), ab=(-40, 20), shield=1.0, lean=-6, hip=(31, 41), cape=50)
        slam2 = U(B, af=(40, -5), ab=(-30, 20), shield=0.8, lean=26, hip=(33, 48), lf=(70, 120), lb=(-30, 110), cape=30)
        A['ab2'] = seq(U(B, hip=(31, 44), lf=(35, 50), lb=(-15, 30)), U(raise_, af=(120, 0)), raise_, (U(raise_, hip=(31, 40.5)), 1), slam2, (slam2, 2), B)
    return A


SUB = 3  # quadros intermediários: cada quadro-chave vira 3 quadros (animação mais fluida)
KS = 1.15  # escala do herói (um pouco maior e mais detalhado)
KFW = 80  # tamanho do quadro do herói
KOFF = (8, 12)  # deslocamento das poses para o quadro maior

# Cada armadura muda manto, cachecol e placas com cores bem diferentes.
ARMORS = {
    '': {},  # Andarilho (inicial): manto roxo, cachecol vermelho
    '_bronze': dict(armor_l='#f2cf7e', armor_m='#c08a3c', armor_d='#7a5220', cape_m='#2a62a8', cape_d='#173c6e', cape_l='#58a0e8',
                    scarf_l='#fff0a0', scarf_m='#f0b428', scarf_d='#a06a10', cloth='#1e3a66', eye='#a8f0ff', neon='#ffcf5a'),
    '_negra': dict(armor_l='#6e7486', armor_m='#40444f', armor_d='#23252d', cape_m='#25262e', cape_d='#121217', cape_l='#474a58',
                   scarf_l='#9cffb8', scarf_m='#2ec46a', scarf_d='#147040', cloth='#18181e', gold='#8ae0a8', gold_d='#3a8058',
                   eye='#7dffb0', neon='#6dff9e'),
    '_real': dict(armor_l='#fffbea', armor_m='#d8cfb0', armor_d='#9a8f6e', cape_m='#ece6d6', cape_d='#b6ad96', cape_l='#ffffff',
                  scarf_l='#9ac8ff', scarf_m='#3466d8', scarf_d='#1c3480', cloth='#c8a850', gold='#ffd860', gold_d='#c08a20',
                  eye='#ffffff', neon='#8ab8ff'),
}


def _ease(t):
    """Mistura de linear com suavizado: começa e termina mais devagar, sem perder o impacto."""
    return 0.45 * t + 0.55 * t * t * (3 - 2 * t)


def smooth(poses, loop):
    """Insere quadros intermediários (com easing) entre cada par de poses.
    A capa atrasa um pouco em relação ao corpo (movimento secundário) e golpes rápidos ganham borrão."""
    out = []
    n = len(poses)
    for i in range(n):
        a = poses[i]
        out.append(dict(a))
        if i == n - 1 and not loop:
            out += [dict(a) for _ in range(SUB - 1)]  # segura o último quadro (SUB quadros por chave)
            break
        b = poses[(i + 1) % n]
        for k in range(1, SUB):
            t = _ease(k / SUB)
            mid = lerp_pose(a, b, t)
            mid['cape'] = a['cape'] + (b['cape'] - a['cape']) * (t * 0.6)  # capa atrasada
            mid['smear'] = None
            da = b['wpn'] - a['wpn']
            if abs(da) >= 40 and a.get('wb', 0) < 0.5 and b.get('wb', 0) < 0.5:
                mid['smear'] = (a['wpn'], a['wpn'] + da * t)
            out.append(mid)
    return out


def _kpose(p):
    """Converte a pose (feita para o quadro de 64 px) para o herói maior no quadro de 80 px."""
    q = dict(p)
    hx, hy = p['hip']
    q['hip'] = (31 + (hx - 31) * KS + KOFF[0], 42 + (hy - 42) * KS + KOFF[1])
    return q


def _kxy(x, y):
    return (31 + (x - 31) * KS + KOFF[0], 42 + (y - 42) * KS + KOFF[1])


def knight_sheets():
    out_dir = os.path.join(ROOT, 'assets', 'characters')
    os.makedirs(out_dir, exist_ok=True)
    weapon_map = {'espadao': ('greatsword', None)}
    fps = dict(idle=7, run=13, run_start=14, run_stop=12, jump=10, fall=10, land=16, dodge=22, hurt=12, death=9, interact=12,
               use_item=9, climb=9, atk1=18, atk2=17, atk3=20, atk4=18, air=16, charge=10, charge_rel=18, ab1=16, ab2=17,
               thrust=18, block=6, parry=20, counter=18)
    if True:
        fps_by = {'espadao': dict(atk1=14, atk2=13, air=14, charge_rel=16, ab1=14, ab2=15, ab3=16, ab4=14),
                  'adaga': dict(atk1=24, atk2=24, atk3=24, atk4=20, air=20, ab2=24, ab1=22),
                  'orbe': dict(atk1=18, atk2=18, air=18), 'escudo': dict(atk1=16, atk2=16)}
    loops = {'idle', 'run', 'fall', 'climb', 'charge', 'block'}
    for (w, (wk, sk)), (suffix, armor) in [(x, y) for x in weapon_map.items() for y in ARMORS.items()]:
        H = StickHero(dict(KNIGHT, **armor), s=KS, fw=KFW, fh=KFW, weapon=wk, shield_kind=sk, helmet='hero', plume=False, cape_len=1.25)
        B, A = locomotion(w)
        A.update(attacks(w, B))
        ball = A.pop('_dodge_ball')
        rows, meta = [], {}
        for name, poses in A.items():
            sm = smooth(poses, name in loops)
            rows.append([H.render(dict(_kpose(p), t=i * 0.6)) for i, p in enumerate(sm)])
            meta[name] = dict(row=len(rows) - 1, frames=len(sm), fps=fps_by.get(w, {}).get(name, fps.get(name, 12)) * SUB, loop=name in loops)
        # rolamento: bola girando suavemente + levantar
        R = lambda p: H.render(_kpose(p))
        bimg = R(ball)
        cx, cy = _kxy(31, 46)
        dodge = [R(U(B, hip=(31, 45), lf=(50, 80), lb=(-10, 60), lean=20)), R(U(B, hip=(31, 46), lf=(65, 115), lb=(20, 100), lean=30))]
        for k in range(1, 13):
            dodge.append(shift(rotate(bimg, -k * 27, cx, cy), k * 0.6, 0))
        for p in [U(B, hip=(33, 46), lf=(60, 100), lb=(-10, 80), lean=24), U(B, hip=(33, 45), lf=(50, 75), lb=(-10, 55), lean=17),
                  U(B, hip=(33, 44), lf=(40, 50), lb=(-10, 30), lean=10), U(B, hip=(32, 43), lf=(25, 25), lb=(-8, 15), lean=6)]:
            dodge.append(R(p))
        rows.append(dodge)
        meta['dodge'] = dict(row=len(rows) - 1, frames=len(dodge), fps=fps['dodge'] * 3, loop=False)
        # morte: cair deitado
        dimgs = rows[meta['death']['row']]
        lie = R(U(B, lean=0, hip=(31, 42), lf=(0, 0), lb=(5, 0), af=(10, 0), ab=(-10, 0), cape=0))
        lx, ly = _kxy(31, 52)
        lie = shift(rotate(lie, -90, lx, ly), 0, 5)
        dimgs += [lie] * 8 + [recolor_alpha(lie, 0.9)] * 4
        meta['death']['frames'] = len(dimgs)
        img = sheet(rows, KFW, KFW)
        img.save(os.path.join(out_dir, f'knight_{w}{suffix}.png'))
        ox, oy = _kxy(31, 57)
        json.dump(dict(frame_w=KFW, frame_h=KFW, origin=[round(ox), round(oy)], sub=SUB, anims=meta), open(os.path.join(out_dir, f'knight_{w}{suffix}.json'), 'w'), indent=1)
        print('knight', w + suffix, img.size, len(meta), 'anims')


# ------------------------------------------------------------- inimigos
from anim import render_poses, render_fn, hold, polish, SUB as ASUB
CORRUPT_AURA = (190, 50, 140)          # brilho rosado da corrupção em volta dos inimigos
ENEMY_SMEAR = ((150, 30, 60, 150), (230, 70, 110, 230))   # rastro de golpe vermelho-escuro
BOSS_SMEAR = ((90, 30, 110, 160), (200, 90, 220, 230))    # rastro roxo dos chefes
SOLDIER = dict(armor_l='#7e849c', armor_m='#4c5268', armor_d='#2c3044', leather='#4e3628', leather_d='#2e1e16',
               cape_m='#7a1e3a', cape_d='#4a1024', cape_l='#a83a5a', gold='#9a7a44', gold_d='#5e4626', visor='#120e16',
               plume='#d6c4a0', plume_d='#9a8a6a', cloth='#5a1a30', steel_l='#e2e6f0', steel_m='#9298ac', rust_l='#c4cad8',
               rust_m='#7e8498', skin='#6b5a6e', shield_m='#4a4540', shield_f='#3e2b48', magic_l='#ff9fd0', magic_d='#c0307a')
ARCHER = dict(SOLDIER, cloth='#2e4a3a', armor_l='#8a7458', armor_m='#5e4c38', armor_d='#3a2e22', leather='#6e4a2e',
              plume='#d8ccb0', cape_m='#2e4a36', cape_d='#1a2e22', cape_l='#4a6e52')


def enemy_sheets():
    out_dir = os.path.join(ROOT, 'assets', 'enemies')
    os.makedirs(out_dir, exist_ok=True)
    # ---- soldado corrompido
    H = Humanoid(SOLDIER, weapon='saber', helmet='open', cape=True, plume=False, eyes='#ff4a6a', bulk=1.05)
    B = P(af=(25, 40), ab=(-10, 30), wpn=110, lean=8, cape=20, hip=(31, 42))
    A = {}
    A['idle'] = [U(B, hip=(31, 42 + 0.6 * math.sin(i / 4 * 2 * math.pi)), cape=18 + 3 * math.sin(i / 4 * 6.28)) for i in range(4)]
    th = [25, 8, -15, -25, -10, 15]
    A['walk'] = []
    for i in range(6):
        j = (i + 3) % 6
        A['walk'].append(U(B, lf=(th[i], 15 + abs(th[i]) * 0.5), lb=(th[j], 15 + abs(th[j]) * 0.5), hip=(31, 42 - abs(math.sin(i / 6 * 6.28)) * 0.8),
                           lean=10, cape=25, ab=(-10 + th[i], 30)))
    wind = U(B, af=(165, 20), ab=(-40, 20), wpn=210, lean=-10, hip=(30, 42), lf=(15, 10), lb=(-25, 15), cape=15)
    A['windup'] = [U(B, af=(110, 20), wpn=160, lean=0), wind, U(wind, hip=(29.5, 42)), U(wind, hip=(30, 42))]
    strike = U(B, af=(70, 5), ab=(-50, 20), wpn=55, lean=22, hip=(35, 43), lf=(50, 40), lb=(-35, 10), cape=50)
    A['attack'] = [U(strike, af=(115, 0), wpn=120), strike, U(strike, af=(45, 15), wpn=25), U(strike, af=(45, 15), wpn=25), U(B, lean=10)]
    A['hurt'] = [U(B, lean=-18, hip=(29, 42), af=(-20, 30), cape=50), U(B, lean=-8, hip=(30, 42), cape=30)]
    A['death'] = [U(B, lean=-20, hip=(29, 42), af=(-30, 20), cape=60), U(B, lean=-5, hip=(29, 45), lf=(50, 90), lb=(-30, 40), af=(10, 20)),
                  U(B, lean=15, hip=(30, 48), lf=(80, 140), lb=(-20, 120), af=(20, 0), cape=10)]
    rows, meta = [], {}
    fps = dict(idle=6, walk=9, windup=10, attack=16, hurt=10, death=10)
    H.smear_col = ENEMY_SMEAR
    H.smear_r = (4, 18)
    post = lambda im: polish(im, aura=CORRUPT_AURA)
    for name, poses in A.items():
        rows.append(render_poses(H, poses, name in ('idle', 'walk'), post))
        meta[name] = dict(row=len(rows) - 1, frames=len(rows[-1]), fps=fps[name] * ASUB, loop=name in ('idle', 'walk'))
    lie = post(shift(rotate(H.render(U(B, lean=0, lf=(0, 0), lb=(5, 0), af=(10, 0), cape=0)), -90, 31, 52), 0, 4))
    rows[meta['death']['row']] += hold([lie, recolor_alpha(lie, 0.75), recolor_alpha(lie, 0.5), recolor_alpha(lie, 0.25)])
    meta['death']['frames'] = len(rows[meta['death']['row']])
    sheet(rows, 64, 64).save(os.path.join(out_dir, 'soldado.png'))
    json.dump(dict(frame_w=64, frame_h=64, origin=[31, 57], sub=ASUB, anims=meta), open(os.path.join(out_dir, 'soldado.json'), 'w'), indent=1)

    # ---- arqueiro
    H = Humanoid(ARCHER, weapon='bow', helmet='none', hood=True, cape=True, plume=False, eyes='#ffb04a')
    B = P(af=(40, 30), ab=(-10, 30), wpn=100, lean=6, cape=15)
    A = {}
    A['idle'] = [U(B, hip=(31, 42 + 0.5 * math.sin(i / 4 * 6.28)), cape=14 + 3 * math.sin(i / 4 * 6.28)) for i in range(4)]
    A['walk'] = []
    for i in range(6):
        j = (i + 3) % 6
        A['walk'].append(U(B, lf=(th[i], 15 + abs(th[i]) * 0.5), lb=(th[j], 15 + abs(th[j]) * 0.5), hip=(31, 42 - abs(math.sin(i / 6 * 6.28)) * 0.8), lean=8, cape=22))
    aim = U(B, af=(90, 0), ab=(90, -60), wpn=90, lean=2, hip=(30, 42), lf=(25, 10), lb=(-25, 10))
    A['draw'] = [U(aim, draw=i / 4.0, ab=(90, -60 - i * 10)) for i in range(5)]
    A['shoot'] = [U(aim, draw=0.0, ab=(60, -10), lean=-4, hip=(29.5, 42)), U(aim, draw=0, ab=(40, 0)), B]
    A['hurt'] = [U(B, lean=-18, hip=(29, 42), af=(-20, 30), cape=50), U(B, lean=-8, hip=(30, 42), cape=30)]
    A['death'] = [U(B, lean=-20, hip=(29, 42), af=(-30, 20), cape=60), U(B, lean=-5, hip=(29, 45), lf=(50, 90), lb=(-30, 40), af=(10, 20)),
                  U(B, lean=15, hip=(30, 48), lf=(80, 140), lb=(-20, 120), af=(20, 0), cape=10)]
    rows, meta = [], {}
    fps = dict(idle=6, walk=9, draw=8, shoot=12, hurt=10, death=10)
    post = lambda im: polish(im, aura=CORRUPT_AURA)
    for name, poses in A.items():
        rows.append(render_poses(H, poses, name in ('idle', 'walk'), post))
        meta[name] = dict(row=len(rows) - 1, frames=len(rows[-1]), fps=fps[name] * ASUB, loop=name in ('idle', 'walk'))
    lie = post(shift(rotate(H.render(U(B, lean=0, lf=(0, 0), lb=(5, 0), af=(10, 0), cape=0)), -90, 31, 52), 0, 4))
    rows[meta['death']['row']] += hold([lie, recolor_alpha(lie, 0.75), recolor_alpha(lie, 0.5), recolor_alpha(lie, 0.25)])
    meta['death']['frames'] = len(rows[meta['death']['row']])
    sheet(rows, 64, 64).save(os.path.join(out_dir, 'arqueiro.png'))
    json.dump(dict(frame_w=64, frame_h=64, origin=[31, 57], sub=ASUB, anims=meta), open(os.path.join(out_dir, 'arqueiro.json'), 'w'), indent=1)

    # ---- saltador cinzento (criatura quadrúpede)
    jumper_sheet(out_dir)
    print('enemies ok')


def draw_jumper(t_body=0.0, crouch=0.0, legs=0.0, mouth=0.0, stretch=0.0, hurt=False):
    img = new(40, 32)
    c_d, c_m, c_l = hexc('#3b3440'), hexc('#5f5566'), hexc('#8c8090')
    bone = hexc('#d9cfb8')
    eye = hexc('#ffd04a')
    cx, cy = 19, 20 + crouch * 3 - stretch * 2
    rx, ry = 9 + stretch * 3, 5.5 - crouch * 1 - stretch * 1
    # patas traseiras e dianteiras
    for k, (bx, ph) in enumerate([(cx - 6, 0), (cx + 6, math.pi)]):
        a = math.sin(legs + ph) * 25 - stretch * 50 * (1 if k == 0 else -1)
        knee = add((bx, cy + 2), vec(a + (40 if k == 0 else -20), 4 - crouch))
        foot = add(knee, vec(a - 30 * (1 if k == 0 else -1), 4.5 - crouch))
        limb(img, (bx, cy + 2), knee, 2.6, 2.2, c_d)
        limb(img, knee, foot, 2.2, 1.8, c_d)
        line(img, foot, (foot[0] + 2, foot[1]), bone)
    ellipse(img, cx, cy, rx, ry, c_m)
    ellipse(img, cx - 1, cy - 1.5, rx - 2, ry - 2.5, c_l)
    # espinhos de osso nas costas
    for i in range(4):
        x = cx - 6 + i * 3.5
        poly(img, [(x - 1, cy - ry + 1), (x - 2.5 - t_body, cy - ry - 3 - (i % 2)), (x + 1, cy - ry + 0.5)], bone)
    # cabeça
    hx, hy = cx + rx + 1, cy - 1 + crouch
    ellipse(img, hx, hy, 4, 3.4, c_m)
    poly(img, [(hx + 1, hy + 1), (hx + 6, hy + 1 + mouth * 2), (hx + 1, hy + 3 + mouth * 2)], c_d)
    poly(img, [(hx + 1, hy - 0.5), (hx + 6.5, hy + 0.8), (hx + 1, hy + 1.5)], c_l)
    if mouth > 0.3:
        px(img, hx + 3, hy + 2, bone)
        px(img, hx + 5, hy + 2, bone)
    px(img, hx + 1, hy - 1.5, eye)
    px(img, hx + 2, hy - 1.5, eye)
    # cauda
    tail = [(cx - rx + 1, cy), (cx - rx - 5, cy - 3 - t_body * 2), (cx - rx - 7, cy - 6 - t_body * 2)]
    for a0, b0 in zip(tail, tail[1:]):
        line(img, a0, b0, c_d, 2)
    img = outline(img)
    if hurt:
        img = flash_white(img)
    return img


def jumper_sheet(out_dir):
    K = {}
    K['idle'] = [dict(t_body=math.sin(i / 4 * 6.28) * 0.5, crouch=0.2 + 0.15 * math.sin(i / 4 * 6.28)) for i in range(4)]
    K['hop'] = [dict(legs=i * 1.57, crouch=[0.6, 0.0, -0.2, 0.3][i], stretch=[0, 0.4, 0.5, 0][i]) for i in range(4)]
    K['crouch'] = [dict(crouch=0.5 + i * 0.25, mouth=i * 0.4, t_body=1) for i in range(3)]
    K['leap'] = [dict(stretch=1.0, mouth=1.0, t_body=-1), dict(stretch=0.9, mouth=1.0, legs=1), dict(stretch=0.5, mouth=0.6, legs=2)]
    K['hurt'] = [dict(crouch=0.4, mouth=0.8, hurt=True), dict(crouch=0.6, mouth=0.8)]
    post = lambda im: polish(im, aura=CORRUPT_AURA, aura_a=50)
    A = {k: render_fn(draw_jumper, v, k in ('idle', 'hop'), post) for k, v in K.items()}
    base = draw_jumper(crouch=0.8)
    dead = post(shift(rotate(base, 180, 19, 20), 0, 4))
    A['death'] = hold([post(draw_jumper(crouch=0.6, mouth=1.0)), dead, recolor_alpha(dead, 0.6), recolor_alpha(dead, 0.3)])
    fps = dict(idle=6, hop=10, crouch=8, leap=10, hurt=10, death=9)
    rows, meta = [], {}
    for name, fr in A.items():
        rows.append(fr)
        meta[name] = dict(row=len(rows) - 1, frames=len(fr), fps=fps[name] * ASUB, loop=name in ('idle', 'hop'))
    sheet(rows, 40, 32).save(os.path.join(out_dir, 'saltador.png'))
    json.dump(dict(frame_w=40, frame_h=32, origin=[19, 29], sub=ASUB, anims=meta), open(os.path.join(out_dir, 'saltador.json'), 'w'), indent=1)


# ------------------------------------------------------------- chefe
BOSS = dict(armor_l='#9a9aa8', armor_m='#6a6a7c', armor_d='#40404e', leather='#4a3a40', leather_d='#2c2228',
            cape_m='#4a2a52', cape_d='#2e1a36', cape_l='#7a3f86', gold='#b48a3a', gold_d='#7a5a24', visor='#0c0810',
            plume='#d8c8a8', plume_d='#9a8a6a', cloth='#3a2e44', steel_l='#d8dce8', steel_m='#8a90a4', skin='#555555',
            shield_m='#444444', shield_f='#333333', magic_l='#ffb0d8', magic_d='#c0408a', emblem='#c0408a')


def boss_sheet():
    out_dir = os.path.join(ROOT, 'assets', 'bosses')
    os.makedirs(out_dir, exist_ok=True)
    H = Humanoid(BOSS, s=2.0, fw=176, fh=144, helmet='great', weapon='halberd', cape=True, plume=False, eyes='#ff5ab0', bulk=1.15)
    B = P(hip=(84, 108), af=(30, 50), ab=(40, 40), wpn=150, lean=6, cape=12, lf=(10, 5), lb=(-8, 5))
    A = {}
    A['idle'] = [U(B, hip=(84, 108 + math.sin(i / 6 * 6.28)), cape=10 + 4 * math.sin(i / 6 * 6.28), glow=0) for i in range(6)]
    th = [20, 6, -12, -20, -6, 12]
    A['walk'] = [U(B, lf=(th[i], 10 + abs(th[i]) * 0.5), lb=(th[(i + 3) % 6], 10 + abs(th[(i + 3) % 6]) * 0.5), hip=(84, 108 - abs(math.sin(i / 6 * 6.28)) * 1.5),
                   lean=8, cape=18) for i in range(6)]
    sw_w = U(B, af=(-60, 30), ab=(-50, 30), wpn=-80, lean=-4, hip=(81, 109), lf=(25, 15), lb=(-30, 15), cape=8, wb=1)
    A['sweep_wind'] = [U(B, af=(0, 40), ab=(10, 30), wpn=60), U(sw_w, af=(-30, 30), wpn=-30), sw_w, U(sw_w, hip=(80, 109))]
    sw = U(B, af=(85, 0), ab=(80, 0), wpn=88, lean=22, hip=(90, 110), lf=(45, 35), lb=(-35, 10), cape=40)
    A['sweep'] = [U(sw, af=(30, 10), ab=(30, 10), wpn=20, wb=0), sw, U(sw, af=(110, 0), ab=(105, 0), wpn=130), U(sw, af=(120, 0), ab=(115, 0), wpn=140), U(sw, af=(100, 10), wpn=120, lean=12), B]
    up = U(B, af=(175, 0), ab=(175, 0), wpn=182, lean=-10, hip=(82, 105), cape=25)
    A['slam_wind'] = [U(B, af=(100, 20), ab=(100, 20), wpn=120), U(up, af=(150, 0), ab=(150, 0), wpn=160), up, U(up, hip=(82, 104)), U(up, hip=(82, 104.5))]
    sl = U(B, af=(80, 0), ab=(82, 0), wpn=70, lean=26, hip=(88, 114), lf=(60, 80), lb=(-40, 60), cape=35)
    A['slam'] = [U(sl, af=(130, 0), ab=(130, 0), wpn=130), sl, U(sl, wpn=60), (U(sl, wpn=60)), U(sl, hip=(87, 112), lean=18), B]
    cw = U(B, af=(80, -20), ab=(70, 0), wpn=92, lean=20, hip=(82, 111), lf=(50, 60), lb=(-40, 30), cape=30)
    A['charge_wind'] = [U(cw, lean=10), cw, U(cw, hip=(81, 111.5))]
    A['charge'] = []
    th2 = [35, 0, -35, 10]
    for i in range(4):
        A['charge'].append(U(cw, lean=28, hip=(86, 108 + (i % 2)), lf=(th2[i], 20 + abs(th2[i]) * 0.6), lb=(th2[(i + 2) % 4], 20 + abs(th2[(i + 2) % 4]) * 0.6), cape=60))
    A['stagger'] = [U(B, lean=-20, hip=(80, 109), af=(-20, 30), ab=(-40, 20), wpn=100, cape=40), U(B, lean=-14, hip=(81, 112), lf=(40, 70), lb=(-20, 40), wpn=110),
                    U(B, lean=-10, hip=(81, 112), lf=(40, 70), lb=(-20, 40), wpn=110), U(B, lean=0)]
    roar = U(B, af=(150, -20), ab=(-150, 20), wpn=200, lean=-14, hip=(84, 106), cape=60, glow=1.0)
    A['roar'] = [U(B, lean=20, hip=(84, 112), lf=(40, 60), lb=(-20, 40)), U(B, lean=24, hip=(84, 113), lf=(45, 70), lb=(-20, 50), glow=0.5), roar,
                 U(roar, hip=(84, 105)), U(roar, cape=70), U(roar, hip=(84, 105), cape=65), U(roar, glow=0.5), B]
    sm = U(B, af=(170, 0), ab=(-30, 40), wpn=180, lean=-4, glow=1.0, cape=30)
    A['summon'] = [U(B, af=(120, 0), glow=0.4), sm, U(sm, hip=(84, 107)), U(sm, glow=0.8), U(sm, hip=(84, 107)), B]
    A['death'] = [U(B, lean=-20, hip=(80, 109), af=(-20, 30), cape=40), U(B, lean=-5, hip=(81, 116), lf=(60, 100), lb=(-30, 60), af=(20, 20), wpn=60),
                  U(B, lean=10, hip=(82, 122), lf=(85, 150), lb=(-20, 130), af=(30, 0), ab=(20, 0), wpn=30, cape=10)]
    fps = dict(idle=6, walk=7, sweep_wind=7, sweep=14, slam_wind=7, slam=14, charge_wind=8, charge=12, stagger=8, roar=9, summon=9, death=7)
    loops = ('idle', 'walk', 'charge')
    rows, meta = [], {}
    H.smear_col = BOSS_SMEAR
    H.smear_r = (8, 36)
    post = lambda im: polish(im, aura=(150, 60, 140), aura_a=55)
    for name, poses in A.items():
        rows.append(render_poses(H, poses, name in loops, post))
        meta[name] = dict(row=len(rows) - 1, frames=len(rows[-1]), fps=fps[name] * ASUB, loop=name in loops)
    kneel = rows[meta['death']['row']][-1]
    rows[meta['death']['row']] += hold([recolor_alpha(kneel, 1.0 - k * 0.17) for k in range(1, 6)])
    meta['death']['frames'] = len(rows[meta['death']['row']])
    sheet(rows, 176, 144).save(os.path.join(out_dir, 'sentinela.png'))
    json.dump(dict(frame_w=176, frame_h=144, origin=[84, 136], sub=ASUB, anims=meta), open(os.path.join(out_dir, 'sentinela.json'), 'w'), indent=1)
    print('boss ok')


if __name__ == '__main__':
    # o herói agora é o Slime: tools/gen_slime.py gera as folhas dele
    enemy_sheets()
    boss_sheet()
