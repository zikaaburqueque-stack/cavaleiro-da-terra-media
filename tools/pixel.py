"""Ferramentas de pixel art usadas pelos geradores de assets.

Tudo é desenhado em resolução nativa (1 pixel = 1 pixel do jogo),
sem antialiasing, e depois recebe contorno escuro automático.
"""
import math
import numpy as np
from PIL import Image, ImageDraw


def hexc(h, a=255):
    h = h.lstrip('#')
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def new(w, h):
    return Image.new('RGBA', (w, h), (0, 0, 0, 0))


def poly(img, pts, col):
    d = ImageDraw.Draw(img)
    d.polygon([(round(x), round(y)) for x, y in pts], fill=col)


def rect(img, x0, y0, x1, y1, col):
    d = ImageDraw.Draw(img)
    d.rectangle([round(x0), round(y0), round(x1), round(y1)], fill=col)


def ellipse(img, cx, cy, rx, ry, col):
    d = ImageDraw.Draw(img)
    d.ellipse([round(cx - rx), round(cy - ry), round(cx + rx), round(cy + ry)], fill=col)


def line(img, p0, p1, col, w=1):
    d = ImageDraw.Draw(img)
    d.line([(round(p0[0]), round(p0[1])), (round(p1[0]), round(p1[1]))], fill=col, width=w)


def px(img, x, y, col):
    x, y = int(round(x)), int(round(y))
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def limb(img, p0, p1, w0, w1, col):
    """Segmento grosso (membro) entre dois pontos."""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    ln = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / ln, dx / ln
    pts = [(p0[0] + nx * w0 / 2, p0[1] + ny * w0 / 2), (p1[0] + nx * w1 / 2, p1[1] + ny * w1 / 2),
           (p1[0] - nx * w1 / 2, p1[1] - ny * w1 / 2), (p0[0] - nx * w0 / 2, p0[1] - ny * w0 / 2)]
    poly(img, pts, col)
    ellipse(img, p0[0] - 0.3, p0[1] - 0.3, w0 / 2 - 0.2, w0 / 2 - 0.2, col)
    ellipse(img, p1[0] - 0.3, p1[1] - 0.3, w1 / 2 - 0.2, w1 / 2 - 0.2, col)


def outline(img, col=(22, 17, 28, 255), diag=False):
    a = np.array(img)
    alpha = a[:, :, 3] > 0
    m = np.zeros_like(alpha)
    m[1:, :] |= alpha[:-1, :]
    m[:-1, :] |= alpha[1:, :]
    m[:, 1:] |= alpha[:, :-1]
    m[:, :-1] |= alpha[:, 1:]
    if diag:
        m[1:, 1:] |= alpha[:-1, :-1]
        m[:-1, :-1] |= alpha[1:, 1:]
        m[1:, :-1] |= alpha[:-1, 1:]
        m[:-1, 1:] |= alpha[1:, :-1]
    edge = m & ~alpha
    a[edge] = col
    return Image.fromarray(a)


def shade_top(img, light, dark, region=None):
    """Clareia pixels opacos que têm vazio acima e escurece os que têm vazio abaixo."""
    a = np.array(img)
    alpha = a[:, :, 3] > 0
    up = np.zeros_like(alpha)
    up[1:, :] = alpha[:-1, :]
    dn = np.zeros_like(alpha)
    dn[:-1, :] = alpha[1:, :]
    return a, alpha, up, dn


def vec(a_deg, length):
    """Ângulo medido a partir de 'para baixo', positivo = para frente (+x)."""
    r = math.radians(a_deg)
    return (math.sin(r) * length, math.cos(r) * length)


def add(p, v, k=1.0):
    return (p[0] + v[0] * k, p[1] + v[1] * k)


def lerp(a, b, t):
    return a + (b - a) * t


def mix(c0, c1, t):
    return tuple(int(round(lerp(c0[i], c1[i], t))) for i in range(4))


def sheet(frames_rows, fw, fh):
    """frames_rows: lista de listas de imagens -> imagem de spritesheet."""
    cols = max(len(r) for r in frames_rows)
    out = new(cols * fw, len(frames_rows) * fh)
    for ri, row in enumerate(frames_rows):
        for ci, fr in enumerate(row):
            out.alpha_composite(fr, (ci * fw, ri * fh))
    return out


def flash_white(img):
    a = np.array(img)
    m = a[:, :, 3] > 0
    a[m, 0:3] = 255
    return Image.fromarray(a)


def recolor_alpha(img, k):
    a = np.array(img).astype(np.float32)
    a[:, :, 3] *= k
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


def noise_rng(seed):
    return np.random.default_rng(seed)
