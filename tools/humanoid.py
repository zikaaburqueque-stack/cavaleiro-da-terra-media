"""Renderizador de humanoides em pixel art a partir de poses (esqueleto 2D).

Cada quadro de animação é uma pose: ângulos de pernas, braços, tronco,
capa e arma. O personagem olha para a direita; o jogo espelha quando precisa.
Ângulos: 0 = apontando para baixo, 90 = para frente, 180 = para cima, -90 = para trás.
"""
import math
from pixel import *

BASE = dict(hip=(31.0, 42.0), lean=4.0, lf=(8.0, 4.0), lb=(-6.0, 4.0),
            af=(12.0, 30.0), ab=(-8.0, 25.0), cape=15.0, wpn=150.0,
            shield=0.0, glow=0.0, head=0.0, crouch=0.0)


def P(**kw):
    p = dict(BASE)
    p.update(kw)
    return p


def lerp_pose(a, b, t):
    out = {}
    for k in a:
        va, vb = a[k], b.get(k, a[k])
        if k == 'smear' or isinstance(va, str) or va is None:
            out[k] = va
            continue
        if isinstance(va, tuple):
            out[k] = tuple(lerp(va[i], vb[i], t) for i in range(len(va)))
        else:
            out[k] = lerp(va, vb, t)
    return out


def tween(keys, n):
    """keys: lista de poses; gera n quadros distribuídos de forma linear."""
    if n == 1:
        return [keys[0]]
    frames = []
    seg = len(keys) - 1
    for i in range(n):
        t = i / (n - 1) * seg
        k = min(int(t), seg - 1)
        frames.append(lerp_pose(keys[k], keys[k + 1], t - k))
    return frames


def highlight(img, p0, p1, w, col):
    """Linha de luz no lado do membro voltado para cima/esquerda (luz vem de cima)."""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    ln = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / ln, dx / ln
    if ny > 0 or (abs(ny) < 0.2 and nx > 0):
        nx, ny = -nx, -ny
    o = w * 0.28
    line(img, (p0[0] + nx * o, p0[1] + ny * o), (p1[0] + nx * o, p1[1] + ny * o), col)


class Humanoid:
    def __init__(self, pal, s=1.0, fw=64, fh=64, helmet='knight', cape=True, plume=True,
                 weapon='none', shield_kind=None, bulk=1.0, eyes=None, hood=False, cape_len=1.0):
        self.pal = {k: hexc(v) for k, v in pal.items()}
        self.s = s
        self.fw, self.fh = fw, fh
        self.helmet = helmet
        self.has_cape = cape
        self.plume = plume
        self.weapon = weapon
        self.shield_kind = shield_kind
        self.bulk = bulk
        self.eyes = eyes
        self.hood = hood
        # cor do borrão do golpe: o herói usa branco; os inimigos usam tons escuros
        self.smear_col = None
        self.smear_r = (6, 29)  # raio interno/externo do borrão (antes da escala)
        self.cape_len = cape_len

    # ---------------------------------------------------------------- joints
    def joints(self, p):
        s = self.s
        hip = (p['hip'][0] * s / 1.0 if False else p['hip'][0], p['hip'][1])
        up = (math.sin(math.radians(p['lean'])), -math.cos(math.radians(p['lean'])))
        torso = 11 * s
        neck = add(hip, up, torso)
        sh = add(hip, up, torso - 2 * s)
        j = dict(hip=hip, neck=neck, sh=sh, up=up)
        for side in ('f', 'b'):
            th, kn = p['l' + side]
            off = (1.0 * s if side == 'f' else -1.0 * s, 0)
            h = add(hip, off)
            knee = add(h, vec(th, 7 * s))
            foot = add(knee, vec(th - kn, 7 * s))
            j['hip' + side] = h
            j['knee' + side] = knee
            j['foot' + side] = foot
            a, e = p['a' + side]
            s0 = add(sh, (0.5 * s if side == 'f' else -1.5 * s, 0))
            elbow = add(s0, vec(a, 6 * s))
            hand = add(elbow, vec(a + e, 6 * s))
            j['sh' + side] = s0
            j['elbow' + side] = elbow
            j['hand' + side] = hand
        return j

    # ----------------------------------------------------------------- parts
    def draw_leg(self, img, j, side):
        pal, s = self.pal, self.s
        dark = side == 'b'
        c_m = pal['armor_d'] if dark else pal['armor_m']
        c_l = pal['armor_m'] if dark else pal['armor_l']
        boot = pal['leather_d'] if dark else pal['leather']
        b = self.bulk
        limb(img, j['hip' + side], j['knee' + side], 4.2 * s * b, 3.6 * s * b, c_m)
        limb(img, j['knee' + side], j['foot' + side], 3.6 * s * b, 3.2 * s * b, c_l)
        if not dark:
            highlight(img, j['hip' + side], j['knee' + side], 4.2 * s * b, pal['armor_l'])
        # bota alta de couro
        k0, f = j['knee' + side], j['foot' + side]
        mid = ((k0[0] + f[0] * 1.4) / 2.4, (k0[1] + f[1] * 1.4) / 2.4)
        limb(img, mid, f, 3.4 * s * b, 3.4 * s * b, boot)
        poly(img, [(f[0] - 1.5 * s, f[1] - 2 * s), (f[0] + 2.8 * s, f[1] - 1 * s),
                   (f[0] + 3.0 * s, f[1] + 0.9 * s), (f[0] - 1.6 * s, f[1] + 0.9 * s)], boot)
        if not dark:
            highlight(img, mid, f, 3.4 * s * b, pal['leather'] if 'leather_l' not in pal else pal['leather_l'])
            px(img, f[0] + 2 * s, f[1] - 1 * s, hexc('#c89a6a'))
        # joelheira
        k = j['knee' + side]
        ellipse(img, k[0] + 0.5 * s, k[1], 1.6 * s * b, 1.6 * s * b, pal['armor_l'] if not dark else pal['armor_m'])

    def draw_arm(self, img, j, side):
        pal, s = self.pal, self.s
        dark = side == 'b'
        c_m = pal['armor_d'] if dark else pal['armor_m']
        c_l = pal['armor_m'] if dark else pal['armor_l']
        b = self.bulk
        limb(img, j['sh' + side], j['elbow' + side], 3.4 * s * b, 3.0 * s * b, c_m)
        limb(img, j['elbow' + side], j['hand' + side], 3.0 * s * b, 3.0 * s * b, c_l)
        # braçadeira
        e0, h0 = j['elbow' + side], j['hand' + side]
        br = ((e0[0] + h0[0] * 2) / 3, (e0[1] + h0[1] * 2) / 3)
        ellipse(img, br[0], br[1], 1.7 * s * b, 1.7 * s * b, pal['leather_d'] if dark else pal['leather'])
        if not dark:
            highlight(img, j['sh' + side], e0, 3.4 * s * b, pal['armor_l'])
            px(img, br[0], br[1] - 1, pal['gold'])
        # ombreira
        sp = j['sh' + side]
        ellipse(img, sp[0], sp[1] + 0.5 * s, 2.6 * s * b, 2.2 * s * b, pal['armor_l'] if not dark else pal['armor_m'])
        h = j['hand' + side]
        ellipse(img, h[0], h[1], 1.6 * s * b, 1.6 * s * b, pal['leather_d'] if dark else pal['leather'])

    def draw_torso(self, img, j, p):
        pal, s, b = self.pal, self.s, self.bulk
        hip, neck, up = j['hip'], j['neck'], j['up']
        rt = (-up[1], up[0])  # perpendicular (frente)
        w_hip, w_chest = 3.2 * s * b, 4.0 * s * b
        chest = add(hip, up, 8 * s)
        pts = [add(hip, rt, w_hip), add(chest, rt, w_chest + 0.3), add(neck, rt, 2.5 * s),
               add(neck, rt, -2.5 * s), add(chest, rt, -w_chest), add(hip, rt, -w_hip)]
        poly(img, pts, pal['armor_m'])
        # peito iluminado (lado da frente)
        pts2 = [add(add(hip, up, 3 * s), rt, 0.5), add(chest, rt, w_chest - 0.5), add(neck, rt, 2 * s),
                add(add(neck, up, -1.5 * s), rt, 0)]
        poly(img, pts2, pal['armor_l'])
        # cinto
        b0 = add(hip, up, 1.5 * s)
        limb(img, add(b0, rt, -w_hip), add(b0, rt, w_hip), 1.6 * s, 1.6 * s, pal['leather'])
        px(img, *add(b0, rt, 0.8 * s), pal['gold'])
        # bolsa no cinto e sombra das costas
        pch = add(add(b0, rt, -w_hip * 0.6), up, -1.2 * s)
        rect(img, pch[0] - 1.2 * s, pch[1] - 0.6 * s, pch[0] + 1.0 * s, pch[1] + 1.6 * s, pal['leather_d'])
        line(img, add(add(hip, rt, -w_hip + 0.5), up, 2 * s), add(add(chest, rt, -w_chest + 0.6), up, 0), pal['armor_d'])
        # tabardo / saiote
        sk = [add(hip, rt, -w_hip - 0.5), add(hip, rt, w_hip + 0.5),
              add(add(hip, rt, w_hip + 1), up, -4 * s), add(add(hip, rt, -w_hip - 1), up, -4 * s)]
        poly(img, sk, pal['cloth'])
        if 'emblem' in pal:
            e = add(chest, up, -1.5 * s)
            px(img, *e, pal['emblem'])
            px(img, e[0], e[1] - 1, pal['emblem'])
            px(img, e[0], e[1] + 1, pal['emblem'])

    def draw_head(self, img, j, p):
        pal, s = self.pal, self.s
        neck, up = j['neck'], j['up']
        c = add(neck, up, 4.2 * s)
        c = (c[0] + p['head'], c[1])
        r = 4.2 * s
        if self.hood:
            poly(img, [(c[0] - r - 1, c[1] + r), (c[0] - r, c[1] - r + 1), (c[0] - 1, c[1] - r - 1.5),
                       (c[0] + r, c[1] - r + 1), (c[0] + r + 1, c[1] + r * 0.3), (c[0] + r - 1, c[1] + r)],
                 pal['cloth'])
            ellipse(img, c[0] + 1.6 * s, c[1] + 0.5, 2.2 * s, 2.6 * s, pal['visor'])
        elif self.helmet == 'hero':
            # capuz fundo com bico caído para trás, rosto na sombra e olhos brilhando
            hood_m, hood_d, hood_l = pal['cape_m'], pal['cape_d'], pal['cape_l']
            poly(img, [(c[0] - r - 0.5, c[1] + r * 0.9), (c[0] - r - 1, c[1] - r * 0.4), (c[0] - r * 0.6, c[1] - r - 1),
                       (c[0] + r * 0.5, c[1] - r - 1.2), (c[0] + r + 1, c[1] - r * 0.2), (c[0] + r + 1.2, c[1] + r * 0.8),
                       (c[0] + r * 0.3, c[1] + r + 0.6)], hood_m)
            # bico do capuz
            poly(img, [(c[0] - r * 0.6, c[1] - r - 1), (c[0] - r - 4 * s, c[1] - r + 2 * s), (c[0] - r - 0.5, c[1] - r * 0.1)], hood_d)
            line(img, (c[0] - r * 0.4, c[1] - r - 0.6), (c[0] + r * 0.4, c[1] - r - 0.8), hood_l)
            # abertura do rosto
            poly(img, [(c[0] + 0.2 * s, c[1] - r * 0.45), (c[0] + r + 0.6, c[1] - r * 0.3), (c[0] + r + 0.8, c[1] + r * 0.6),
                       (c[0] + 0.8 * s, c[1] + r * 0.7)], pal['visor'])
            e = pal.get('eye', hexc('#ffe8a0'))
            px(img, c[0] + 2.2 * s, c[1] - 0.2, e)
            px(img, c[0] + 3.6 * s, c[1] - 0.2, e)
            line(img, (c[0] - r + 0.5, c[1] + r * 0.2), (c[0] - r + 0.5, c[1] + r * 0.8), hood_d)
        elif self.helmet == 'knight':
            ellipse(img, c[0], c[1], r, r, pal['armor_m'])
            ellipse(img, c[0] - 0.6, c[1] - 0.8, r - 1.2, r - 1.4, pal['armor_l'])
            # viseira em T
            rect(img, c[0] - 0.5 * s, c[1] - 0.6 * s, c[0] + r, c[1] + 0.3 * s, pal['visor'])
            rect(img, c[0] + 1.6 * s, c[1] - 0.6 * s, c[0] + 2.4 * s, c[1] + 2.6 * s, pal['visor'])
            # crista
            if self.plume:
                sw = p['cape'] * 0.15
                for i in range(int(6 * s)):
                    px(img, c[0] - 1 - i * 0.9, c[1] - r - 0.5 + i * 0.45 + abs(math.sin(i + sw)) * 0.6, pal['plume'])
                    px(img, c[0] - 1 - i * 0.9, c[1] - r + 0.5 + i * 0.45, pal['plume_d'])
            rect(img, c[0] - 0.5, c[1] - r - 0.5, c[0] + 0.5, c[1] - r + 1, pal['gold'])
        elif self.helmet == 'open':
            ellipse(img, c[0], c[1], r, r, pal['armor_m'])
            ellipse(img, c[0] - 0.6, c[1] - 1, r - 1.3, r - 1.8, pal['armor_l'])
            rect(img, c[0] - 0.2, c[1] - 1 * s, c[0] + r, c[1] + 2 * s, pal['skin'])
            # chifres quebrados
            poly(img, [(c[0] - 2 * s, c[1] - r + 1), (c[0] - 4 * s, c[1] - r - 3 * s), (c[0] - 1 * s, c[1] - r)], pal['armor_d'])
        elif self.helmet == 'great':
            rect(img, c[0] - r, c[1] - r, c[0] + r, c[1] + r, pal['armor_m'])
            rect(img, c[0] - r + 1, c[1] - r + 1, c[0] + r - 2, c[1] - 1, pal['armor_l'])
            rect(img, c[0] - 0.5, c[1] - 0.5 * s, c[0] + r, c[1] + 0.8 * s, pal['visor'])
            poly(img, [(c[0] - r, c[1] - r), (c[0] - r - 3 * s, c[1] - r - 5 * s), (c[0] - r + 3 * s, c[1] - r)], pal['armor_d'])
            poly(img, [(c[0] + r - 2, c[1] - r), (c[0] + r + 1 * s, c[1] - r - 5 * s), (c[0] + r + 1, c[1] - r)], pal['armor_d'])
        if self.eyes:
            e = hexc(self.eyes)
            px(img, c[0] + 2 * s, c[1], e)
            px(img, c[0] + 3 * s, c[1], e)
            if s > 1.5:
                px(img, c[0] + 2 * s, c[1] + 1, e)
        return c

    def draw_cape(self, img, j, p):
        if not self.has_cape:
            return
        pal, s = self.pal, self.s
        sh, up = j['sh'], j['up']
        a = p['cape']
        top_f = add(sh, (1.0 * s, -1 * s))
        top_b = add(sh, (-3.0 * s, -0.5 * s))
        ln = 15 * s * self.cape_len
        bot_f = add(top_f, vec(-a * 0.6, ln))
        bot_b = add(top_b, vec(-a - 10, ln * 0.93))
        mid = ((bot_f[0] + bot_b[0]) / 2 - 1, (bot_f[1] + bot_b[1]) / 2 - 2 * s)
        poly(img, [top_f, top_b, bot_b, mid, bot_f], pal['cape_m'])
        poly(img, [top_f, add(top_b, (1, 1)), add(bot_b, (1.5, -2)), mid], pal['cape_d'])
        if self.cape_len > 1.0:
            # barra rasgada
            for k in range(3):
                t = (k + 1) / 4
                q = (bot_b[0] + (bot_f[0] - bot_b[0]) * t, bot_b[1] + (bot_f[1] - bot_b[1]) * t)
                poly(img, [(q[0] - 1, q[1] - 1), (q[0] + 1, q[1] - 1), (q[0], q[1] + 2 * s)], pal['cape_m'])
        line(img, top_b, bot_b, pal['cape_l'])
        line(img, bot_b, (bot_b[0] + 1, bot_b[1]), pal['gold'])

    def draw_scarf(self, img, j, p, knot_only=False):
        """Cachecol longo que tremula atrás do herói (movimento secundário)."""
        if 'scarf_m' not in self.pal:
            return
        pal, s = self.pal, self.s
        neck = add(j['neck'], j['up'], -1.0 * s)
        if knot_only:
            ellipse(img, neck[0] + 0.5, neck[1] + 0.5, 2.4 * s, 1.8 * s, pal['scarf_m'])
            px(img, neck[0] + 1.2, neck[1], pal['scarf_l'])
            return
        base = -(p['cape'] * 0.9 + 25)
        ph = p.get('t', 0.0)
        for tail, (length, amp, off) in enumerate([(12, 2.2, 0.0), (9, 1.6, 1.7)]):
            pts = [neck]
            cur = neck
            for i in range(1, length + 1):
                a = base + math.sin(i * 0.75 + ph * 1.3 + off) * (8 + i * 2.2) + tail * 10
                cur = add(cur, vec(a, 2.2 * s))
                pts.append(cur)
            for i, (a0, b0) in enumerate(zip(pts, pts[1:])):
                w = max(1.4, (3.0 - i * 0.12) * s) * (0.85 if tail else 1.0)
                limb(img, a0, b0, w, w, pal['scarf_d'] if tail else pal['scarf_m'])
            for i in range(0, len(pts) - 2, 2):
                px(img, *pts[i], pal['scarf_l'] if not tail else pal['scarf_m'])

    # --------------------------------------------------------------- armas
    def draw_weapon(self, img, j, p):
        w = self.weapon
        s = self.s
        pal = self.pal
        hand = j['handf']
        ang = p['wpn']
        if w == 'greatsword':
            self._blade(img, hand, ang, 25 * s, 3.4 * s, 5 * s, guard=8 * s)
        elif w == 'dagger':
            self._blade(img, hand, ang, 8 * s, 2.2 * s, 2 * s, guard=4 * s)
        elif w == 'dagger2':
            self._blade(img, hand, ang, 8 * s, 2.2 * s, 2 * s, guard=4 * s)
            self._blade(img, j['handb'], ang - 20, 7 * s, 2.0 * s, 2 * s, guard=3 * s, dark=True)
        elif w == 'saber':
            self._blade(img, hand, ang, 13 * s, 2.6 * s, 3 * s, guard=5 * s, curve=2.0, rust=True)
        elif w == 'halberd':
            d = vec(ang, 1)
            back = add(hand, d, -14 * s)
            tip = add(hand, d, 30 * s)
            limb(img, back, tip, 2.0 * s, 2.0 * s, pal['leather_d'])
            n = (-d[1], d[0])
            head = add(hand, d, 22 * s)
            blade = [add(head, n, 1 * s), add(add(head, n, 7 * s), d, -2 * s), add(add(head, n, 8 * s), d, 5 * s),
                     add(add(head, n, 1 * s), d, 7 * s)]
            poly(img, blade, pal['steel_m'])
            line(img, add(add(head, n, 7 * s), d, -1 * s), add(add(head, n, 8 * s), d, 4 * s), pal['steel_l'], max(1, int(s)))
            poly(img, [add(tip, n, -1.5 * s), add(tip, d, 5 * s), add(tip, n, 1.5 * s)], pal['steel_l'])
            poly(img, [add(head, n, -1 * s), add(add(head, n, -5 * s), d, 3 * s), add(head, d, 4 * s)], pal['steel_m'])
        elif w == 'club':
            d = vec(ang, 1)
            n = (-d[1], d[0])
            limb(img, add(hand, d, -3 * s), add(hand, d, 12 * s), 2.2 * s, 2.2 * s, pal['leather_d'])
            head = add(hand, d, 15 * s)
            ellipse(img, head[0], head[1], 5.5 * s, 5.5 * s, pal['steel_m'])
            ellipse(img, head[0] - 1, head[1] - 1, 3 * s, 3 * s, pal['steel_l'])
            for k in range(6):
                a = k * 1.05
                px(img, head[0] + math.cos(a) * 6 * s, head[1] + math.sin(a) * 6 * s, pal['armor_d'])
        elif w == 'mace':
            d = vec(ang, 1)
            limb(img, add(hand, d, -4 * s), add(hand, d, 11 * s), 1.8 * s, 1.8 * s, pal['leather_d'])
            head = add(hand, d, 13 * s)
            ellipse(img, head[0], head[1], 4.2 * s, 4.2 * s, pal['steel_m'])
            for k in range(8):
                a = k * 0.785
                line(img, head, (head[0] + math.cos(a) * 6 * s, head[1] + math.sin(a) * 6 * s), pal['steel_l'])
            ellipse(img, head[0] - 1, head[1] - 1, 2 * s, 2 * s, pal['steel_l'])
        elif w == 'spear':
            hb = j['handb']
            d = vec(p['wpn'], 1)
            back = add(hb, d, -12 * s)
            tip = add(hb, d, 22 * s)
            limb(img, back, tip, 1.6 * s, 1.6 * s, pal['leather'])
            n = (-d[1], d[0])
            poly(img, [add(tip, n, -2 * s), add(tip, d, 7 * s), add(tip, n, 2 * s)], pal['steel_l'])
        elif w == 'bow':
            d = vec(ang, 1)
            n = (-d[1], d[0])
            pts = []
            for i in range(13):
                t = (i - 6) / 6
                pts.append(add(add(hand, n, t * 8 * s), d, (1 - t * t) * 3.5 * s - 1))
            for a0, b0 in zip(pts, pts[1:]):
                line(img, a0, b0, pal['leather'], 2 if s > 1 else 1)
            pull = p.get('draw', 0.0)
            mid = add(hand, d, -pull * 6 * s - 1)
            line(img, pts[0], mid, pal['plume'])
            line(img, mid, pts[-1], pal['plume'])
            if pull > 0.3:
                line(img, mid, add(hand, d, 5 * s), pal['steel_l'])

    def draw_sheathed(self, img, j, p):
        """Arma guardada nas costas: cabo acima do ombro, lâmina na diagonal para trás."""
        s = self.s
        sh = j['shb']
        grip = add(sh, (-2.0 * s, -3.0 * s))
        d = vec(-38.0, 1)  # direção da bainha: para baixo e para trás
        n = (-d[1], d[0])
        end = add(grip, d, 22 * s)
        limb(img, add(grip, d, 1.5 * s), end, 2.6 * s, 2.0 * s, self.pal['leather_d'])
        line(img, add(add(grip, d, 3 * s), n, 1.0 * s), add(add(end, d, -2 * s), n, 1.0 * s), self.pal['leather'])
        ellipse(img, end[0], end[1], 1.5 * s, 1.5 * s, self.pal['steel_m'])
        # cabo e guarda à mostra acima do ombro
        pom = add(grip, d, -6 * s)
        limb(img, grip, pom, 1.8 * s, 1.8 * s, self.pal['leather_d'])
        ellipse(img, pom[0], pom[1], 1.3 * s, 1.3 * s, self.pal['gold'])
        limb(img, add(grip, n, -4 * s), add(grip, n, 4 * s), 1.4 * s, 1.4 * s, self.pal['gold'])

    def _blade(self, img, hand, ang, length, width, grip, guard, curve=0.0, dark=False, rust=False):
        pal, s = self.pal, self.s
        d = vec(ang, 1)
        n = (-d[1], d[0])
        steel_l = pal['steel_l'] if not rust else pal['rust_l']
        steel_m = pal['steel_m'] if not rust else pal['rust_m']
        if dark:
            steel_l, steel_m = steel_m, pal['armor_d']
        pom = add(hand, d, -grip)
        limb(img, pom, add(hand, d, 1), 1.8 * s, 1.8 * s, pal['leather_d'])
        ellipse(img, pom[0], pom[1], 1.2 * s, 1.2 * s, pal['gold'])
        base = add(hand, d, 1.5 * s)
        tip = add(add(base, d, length), n, curve)
        mid = add(add(base, d, length * 0.6), n, curve * 0.7)
        pts = [add(base, n, width / 2), add(mid, n, width / 2), tip, add(mid, n, -width / 2), add(base, n, -width / 2)]
        poly(img, pts, steel_m)
        line(img, add(base, n, width / 2 - 0.6), add(mid, n, width / 2 - 0.6), steel_l)
        line(img, add(mid, n, width / 2 - 0.6), tip, steel_l)
        if length > 15:
            line(img, add(base, d, 2), add(base, d, length * 0.55), pal['armor_d'])
        g0, g1 = add(base, n, guard / 2), add(base, n, -guard / 2)
        limb(img, g0, g1, 1.8 * s, 1.8 * s, pal['gold_d'])
        px(img, *g0, pal['gold'])

    def draw_shield(self, img, j, p):
        if not self.shield_kind:
            return
        pal, s = self.pal, self.s
        up_amt = p['shield']
        e, h = j['elbowf'], j['handf']
        c = ((e[0] + h[0]) / 2 + 2.5 * s + up_amt * 1.5, (e[1] + h[1]) / 2 - up_amt * 1.0)
        w, hh = (4.5 * s, 8 * s) if self.shield_kind != 'tower' else (6 * s, 12 * s)
        pts = [(c[0] - w, c[1] - hh), (c[0] + w, c[1] - hh), (c[0] + w, c[1] + hh * 0.3), (c[0], c[1] + hh * 1.05),
               (c[0] - w, c[1] + hh * 0.3)]
        poly(img, pts, pal['shield_m'])
        pts2 = [(c[0] - w + 1.2, c[1] - hh + 1.2), (c[0] + w - 1.2, c[1] - hh + 1.2), (c[0] + w - 1.2, c[1] + hh * 0.25),
                (c[0], c[1] + hh * 0.9), (c[0] - w + 1.2, c[1] + hh * 0.25)]
        poly(img, pts2, pal['shield_f'])
        # emblema: sol de Valdora (losango com raio)
        ellipse(img, c[0], c[1] - 1.5 * s, 1.6 * s, 2.2 * s, pal['gold'])
        px(img, c[0], c[1] - 5 * s, pal['gold'])
        px(img, c[0], c[1] + 2.5 * s, pal['gold'])
        line(img, (c[0] - w + 0.5, c[1] - hh), (c[0] + w - 0.5, c[1] - hh), pal['steel_l'])

    def draw_glow(self, img, j, p):
        g = p['glow']
        if g <= 0.05:
            return
        pal = self.pal
        h = j['handf']
        r = 1.5 + g * 3
        ellipse(img, h[0] + 1.5, h[1] - 0.5, r, r, pal['magic_d'])
        ellipse(img, h[0] + 1.5, h[1] - 0.5, r * 0.6, r * 0.6, pal['magic_l'])
        px(img, h[0] + 1.5, h[1] - 0.5, (255, 255, 255, 255))

    # --------------------------------------------------------------- frame
    def draw_smear(self, j, p):
        """Borrão de movimento da lâmina entre dois ângulos (quadros intermediários de golpes rápidos)."""
        a0, a1 = p['smear']
        layer = new(self.fw, self.fh)
        hand = j['handf']
        s = self.s
        steps = max(4, int(abs(a1 - a0) / 6))
        r_in, r_out = self.smear_r[0] * s, self.smear_r[1] * s
        pts_out, pts_in = [], []
        for k in range(steps + 1):
            a = a0 + (a1 - a0) * k / steps
            pts_out.append(add(hand, vec(a, r_out)))
            pts_in.append(add(hand, vec(a, r_in)))
        body_c, edge_c = (235, 240, 255, 150), (255, 255, 255, 230)
        if self.smear_col is not None:
            body_c, edge_c = self.smear_col
        poly(layer, pts_out + pts_in[::-1], body_c)
        # borda mais clara no fim do movimento
        for k in range(steps // 2, steps + 1):
            a = a0 + (a1 - a0) * k / steps
            px(layer, *add(hand, vec(a, r_out)), edge_c)
            px(layer, *add(hand, vec(a, r_out - 1)), edge_c[:3] + (int(edge_c[3] * 0.85),))
        return layer

    def render(self, p, weapon_behind=False):
        img = new(self.fw, self.fh)
        j = self.joints(p)
        self.draw_cape(img, j, p)
        sheath = p.get('sheath', 0) > 0.5
        if sheath:
            self.draw_sheathed(img, j, p)
        self.draw_scarf(img, j, p)
        self.draw_leg(img, j, 'b')
        self.draw_arm(img, j, 'b')
        self.draw_torso(img, j, p)
        self.draw_leg(img, j, 'f')
        self.draw_head(img, j, p)
        self.draw_scarf(img, j, p, knot_only=True)
        if not sheath and (weapon_behind or p.get('wb', 0) > 0.5):
            self.draw_weapon(img, j, p)
        self.draw_arm(img, j, 'f')
        if not sheath and not (weapon_behind or p.get('wb', 0) > 0.5):
            self.draw_weapon(img, j, p)
        self.draw_shield(img, j, p)
        self.draw_glow(img, j, p)
        if p.get('flask', 0) > 0.5:
            h = j['handf']
            rect(img, h[0] - 1, h[1] - 4, h[0] + 1, h[1] - 1, hexc('#d8364a'))
            rect(img, h[0] - 0.5, h[1] - 5.5, h[0] + 0.5, h[1] - 4.5, hexc('#c9b08a'))
            px(img, h[0] - 1, h[1] - 3, hexc('#ff8a8a'))
        img = outline(img, self.pal.get('outline', (22, 17, 28, 255)))
        if p.get('smear'):
            sm = self.draw_smear(j, p)
            sm.alpha_composite(img)
            img = sm
        return img


class StickHero(Humanoid):
    """Herói em estilo boneco palito: corpo de traços finos em neon, com capacete,
    peitoral, ombreiras e braçadeiras de armadura e capa. Pernas e pés sem armadura."""

    def __init__(self, pal, **kw):
        super().__init__(pal, **kw)
        n = self.pal.get('neon', hexc('#5ff6ff'))
        self.neon = n
        self.neon_l = pal.get('neon_l', mix(n, (255, 255, 255, 255), 0.6))
        self.neon_d = pal.get('neon_d', mix(n, (20, 30, 60, 255), 0.45))

    def _stroke(self, img, a, b, dark, w=1.7):
        s = self.s
        limb(img, a, b, w * s, w * s * 0.9, self.neon_d if dark else self.neon)
        if not dark:
            line(img, a, b, self.neon_l)

    def draw_scarf(self, img, j, p, knot_only=False):
        return

    def draw_leg(self, img, j, side):
        s = self.s
        dark = side == 'b'
        self._stroke(img, j['hip' + side], j['knee' + side], dark)
        self._stroke(img, j['knee' + side], j['foot' + side], dark, 1.5)
        f = j['foot' + side]
        ellipse(img, f[0] + 0.8 * s, f[1], 1.5 * s, 0.9 * s, self.neon_d if dark else self.neon)

    def draw_arm(self, img, j, side):
        pal, s = self.pal, self.s
        dark = side == 'b'
        sp, e0, h0 = j['sh' + side], j['elbow' + side], j['hand' + side]
        self._stroke(img, sp, e0, dark, 1.6)
        self._stroke(img, e0, h0, dark, 1.5)
        # braçadeira de armadura no antebraço
        a = ((e0[0] * 2 + h0[0]) / 3, (e0[1] * 2 + h0[1]) / 3)
        b = ((e0[0] + h0[0] * 4) / 5, (e0[1] + h0[1] * 4) / 5)
        limb(img, a, b, 3.0 * s, 2.6 * s, pal['armor_d'] if dark else pal['armor_m'])
        if not dark:
            line(img, a, b, pal['armor_l'])
        # manopla
        ellipse(img, h0[0], h0[1], 1.5 * s, 1.5 * s, pal['armor_d'] if dark else pal['armor_l'])
        # ombreira
        ellipse(img, sp[0], sp[1] + 0.3 * s, 2.8 * s, 2.2 * s, pal['armor_m'] if dark else pal['armor_l'])
        if not dark:
            line(img, (sp[0] - 2 * s, sp[1] + 1.6 * s), (sp[0] + 2 * s, sp[1] + 1.6 * s), pal['gold'])

    def draw_torso(self, img, j, p):
        pal, s = self.pal, self.s
        hip, neck, up = j['hip'], j['neck'], j['up']
        rt = (-up[1], up[0])
        # coluna em neon (aparece abaixo do peitoral)
        self._stroke(img, hip, neck, False, 1.8)
        chest = add(hip, up, 7.5 * s)
        top = add(neck, up, -1.0 * s)
        bot = add(hip, up, 3.2 * s)
        w = 3.4 * s
        pts = [add(bot, rt, w * 0.7), add(chest, rt, w + 0.4), add(top, rt, 2.4 * s),
               add(top, rt, -2.4 * s), add(chest, rt, -w), add(bot, rt, -w * 0.7)]
        poly(img, pts, pal['armor_m'])
        poly(img, [add(bot, rt, 0.4), add(chest, rt, w - 0.6), add(top, rt, 1.8 * s), add(add(top, up, -1.5 * s), rt, 0)], pal['armor_l'])
        # emblema no peito, brilhando na cor neon
        e = add(chest, up, -1.0 * s)
        px(img, *e, self.neon_l)
        px(img, e[0], e[1] - 1, self.neon)
        px(img, e[0], e[1] + 1, self.neon)
        # cinto
        b0 = add(hip, up, 1.4 * s)
        limb(img, add(b0, rt, -2.4 * s), add(b0, rt, 2.4 * s), 1.4 * s, 1.4 * s, pal['leather'])
        px(img, *add(b0, rt, 0.6 * s), pal['gold'])

    def draw_head(self, img, j, p):
        pal, s = self.pal, self.s
        neck, up = j['neck'], j['up']
        c = add(neck, up, 4.0 * s)
        c = (c[0] + p['head'], c[1])
        r = 3.9 * s
        # pescoço neon
        self._stroke(img, neck, add(neck, up, 1.5 * s), False, 1.4)
        # elmo arredondado com viseira em fenda que brilha
        ellipse(img, c[0], c[1], r, r, pal['armor_m'])
        ellipse(img, c[0] - 0.6, c[1] - 0.9, r - 1.1, r - 1.5, pal['armor_l'])
        rect(img, c[0] - 0.2 * s, c[1] - 0.2 * s, c[0] + r + 0.3, c[1] + 1.1 * s, pal['visor'])
        line(img, (c[0] + 0.6 * s, c[1] + 0.4 * s), (c[0] + r - 0.4, c[1] + 0.4 * s), self.neon_l)
        # protetor da nuca e crista de metal
        poly(img, [(c[0] - r + 0.2, c[1] - 0.5), (c[0] - r - 1.2 * s, c[1] + r * 0.9), (c[0] - r * 0.3, c[1] + r * 0.7)], pal['armor_d'])
        sw = p['cape'] * 0.12
        for i in range(int(5 * s)):
            px(img, c[0] - 0.5 - i * 0.8, c[1] - r - 0.4 + i * 0.4 + abs(math.sin(i + sw)) * 0.5, self.neon if i < 2 else pal['cape_l'])
        rect(img, c[0] - 0.5, c[1] - r - 0.6, c[0] + 0.5, c[1] - r + 0.8, pal['gold'])
        return c

    def render(self, p, weapon_behind=False):
        img = super().render(p, weapon_behind)
        # brilho neon em volta dos traços do corpo
        import numpy as np
        from PIL import ImageFilter
        a = np.asarray(img).astype(np.int16)
        n = np.array(self.neon[:3], dtype=np.int16)
        nl = np.array(self.neon_l[:3], dtype=np.int16)
        m = ((np.abs(a[..., :3] - n).sum(-1) < 30) | (np.abs(a[..., :3] - nl).sum(-1) < 30)) & (a[..., 3] > 0)
        if not m.any():
            return img
        mask = Image.fromarray((m * 255).astype(np.uint8), 'L').filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.BoxBlur(1.5))
        glow = Image.new('RGBA', img.size, tuple(self.neon[:3]) + (0,))
        glow.putalpha(mask.point(lambda v: int(v * 0.45)))
        glow.alpha_composite(img)
        return glow
