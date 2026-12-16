"""Animação suave e acabamento dos inimigos e chefes.

- Quadros intermediários (com easing) entre as poses-chave, como no herói: cada quadro-chave
  vira SUB quadros. O jogo lê "sub" no JSON e continua contando os quadros-chave.
- Acabamento: luz de cima (borda clara), sombra embaixo e, nos corrompidos, uma aura rosada fraca.
"""
import math
from PIL import Image, ImageFilter
from pixel import new, lerp

SUB = 3


def ease(t):
    return t * t * (3 - 2 * t)


def _lerp_val(a, b, t):
    if isinstance(a, bool) or isinstance(b, bool) or a is None or b is None or isinstance(a, str):
        return a if t < 0.5 else b
    if isinstance(a, tuple):
        return tuple(_lerp_val(x, y, t) for x, y in zip(a, b))
    return a + (b - a) * t


def lerp_params(a, b, t):
    out = dict(a)
    for k, vb in b.items():
        va = a.get(k, vb)
        out[k] = _lerp_val(va, vb, t)
    for k, va in a.items():
        if k not in b and isinstance(va, bool):
            out[k] = va if t < 0.5 else False
    return out


def smooth_params(keys, loop, sub=SUB, extra=None):
    """Lista de dicionários de parâmetros -> lista com quadros intermediários.
    extra(a, b, t, mid) pode ajustar cada intermediário (ex.: borrão do golpe)."""
    out = []
    n = len(keys)
    for i in range(n):
        a = keys[i]
        out.append(dict(a))
        if i == n - 1 and not loop:
            out += [dict(a) for _ in range(sub - 1)]
            break
        b = keys[(i + 1) % n]
        for k in range(1, sub):
            t = ease(k / sub)
            mid = lerp_params(a, b, t)
            if extra:
                extra(a, b, t, mid)
            out.append(mid)
    return out


def pose_extra(a, b, t, mid):
    """Capa atrasada e borrão nos golpes rápidos (poses do Humanoid)."""
    if 'cape' in a and 'cape' in b:
        mid['cape'] = a['cape'] + (b['cape'] - a['cape']) * (t * 0.6)
    mid['smear'] = None
    if 'wpn' in a and 'wpn' in b:
        da = b['wpn'] - a['wpn']
        if abs(da) >= 40 and a.get('wb', 0) < 0.5 and b.get('wb', 0) < 0.5:
            mid['smear'] = (a['wpn'], a['wpn'] + da * t)


def render_poses(H, poses, loop, post=None, tkey=False):
    sm = smooth_params(poses, loop, extra=pose_extra)
    imgs = []
    for i, p in enumerate(sm):
        q = dict(p)
        if tkey:
            q['t'] = i * 0.3
        img = H.render(q)
        imgs.append(post(img) if post else img)
    return imgs


def render_fn(fn, keys, loop, post=None):
    sm = smooth_params(keys, loop)
    out = []
    for p in sm:
        img = fn(**p)
        out.append(post(img) if post else img)
    return out


def hold(imgs, sub=SUB):
    """Quadros prontos (ex.: corpo caído sumindo) repetidos para manter o tempo."""
    out = []
    for im in imgs:
        out += [im] * sub
    return out


def polish(img, outline_col=(22, 17, 28), light=0.22, shade=0.2, aura=None, aura_a=70):
    """Luz vinda de cima: pixels com o contorno logo acima ficam mais claros, com o contorno
    abaixo ficam mais escuros. aura=(r,g,b) desenha um brilho suave em volta da silhueta."""
    import numpy as np
    arr = np.asarray(img, dtype=np.int16).copy()
    rgb, al = arr[..., :3], arr[..., 3]
    ol = np.array(outline_col, dtype=np.int16)
    is_ol = (al > 0) & (np.abs(rgb - ol).sum(-1) < 24)
    edge = (al < 100) | is_ol           # fora da figura ou contorno
    body = (al >= 200) & ~is_ol
    up = np.zeros_like(edge); up[1:] = edge[:-1]
    up2 = np.zeros_like(edge); up2[2:] = edge[:-2]
    dn = np.zeros_like(edge); dn[:-1] = edge[1:]
    m_light = body & up
    m_shade = body & dn & ~up
    m_soft = body & up2 & ~up & ~dn
    f = rgb.astype(np.float32)
    f[m_light] += (255 - f[m_light]) * light
    f[m_soft] += (255 - f[m_soft]) * light * 0.35
    f[m_shade] *= (1 - shade)
    arr[..., :3] = np.clip(f, 0, 255).astype(np.int16)
    out = Image.fromarray(arr.astype(np.uint8), 'RGBA')
    if aura:
        a = out.split()[3].point(lambda v: 255 if v > 0 else 0)
        glow = a.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.BoxBlur(2))
        lay = Image.new('RGBA', out.size, aura + (0,))
        lay.putalpha(glow.point(lambda v: int(v * aura_a / 255)))
        lay.alpha_composite(out)
        out = lay
    return out
