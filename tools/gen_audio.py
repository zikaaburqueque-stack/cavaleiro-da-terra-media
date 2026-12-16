"""Sintetiza todos os efeitos sonoros e músicas originais do jogo (versão 2: timbres mais naturais).

Efeitos: WAV 44 kHz mono em assets/audio/sfx.  Músicas: OGG (Vorbis) em assets/audio/music.
Tudo é gerado matematicamente (osciladores, ruído e envelopes) — sem amostras externas.
"""
import os
import subprocess
import sys
import wave

import numpy as np

SR = 44100
ROOT = os.path.join(os.path.dirname(__file__), '..')
SFX = os.path.join(ROOT, 'assets', 'audio', 'sfx')
MUS = os.path.join(ROOT, 'assets', 'audio', 'music')
rng = np.random.default_rng(1)


class S(np.ndarray):
    """Sinal de áudio: somar/multiplicar sinais de durações diferentes completa com silêncio."""

    def _pad(self, other):
        if isinstance(other, np.ndarray) and other.ndim == 1 and self.ndim == 1 and other.shape != self.shape:
            n = max(len(self), len(other))
            a = np.zeros(n)
            a[:len(self)] = self
            b = np.zeros(n)
            b[:len(other)] = other
            return a.view(S), b
        return self, other

    def __add__(self, o):
        a, b = self._pad(o)
        return np.add(np.asarray(a), np.asarray(b)).view(S)

    __radd__ = __add__

    def __mul__(self, o):
        a, b = self._pad(o)
        return np.multiply(np.asarray(a), np.asarray(b)).view(S)

    __rmul__ = __mul__


def _s(x):
    return np.asarray(x, dtype=float).view(S)


def t_(d):
    return np.arange(int(SR * d)) / SR


def env(n, a=0.005, d=0.1, s=0.0, r=0.05, sus_len=0.0):
    a_n, d_n, s_n, r_n = int(a * SR), int(d * SR), int(sus_len * SR), int(r * SR)
    e = np.concatenate([np.linspace(0, 1, max(1, a_n)), np.linspace(1, s, max(1, d_n)), np.full(s_n, s), np.linspace(s, 0, max(1, r_n))])
    if len(e) < n:
        e = np.concatenate([e, np.zeros(n - len(e))])
    return _s(e[:n])


def expdec(n, k):
    return _s(np.exp(-np.arange(n) / SR * k))


def noise(d):
    return _s(rng.uniform(-1, 1, int(SR * d)))


def lowpass(x, cutoff):
    """Filtro passa-baixa de um polo; cutoff pode ser array (varredura)."""
    cutoff = np.broadcast_to(np.asarray(cutoff, dtype=float), x.shape)
    a = 1 - np.exp(-2 * np.pi * cutoff / SR)
    x = np.asarray(x)
    y = np.zeros_like(x)
    acc = 0.0
    for i in range(len(x)):
        acc += a[i] * (x[i] - acc)
        y[i] = acc
    return _s(y)


def lp_fast(x, cutoff):
    a = 1 - np.exp(-2 * np.pi * cutoff / SR)
    # aproximação vetorizada: filtro IIR via convolução com resposta exponencial truncada
    n = min(len(x), int(SR * 0.05))
    h = a * (1 - a) ** np.arange(n)
    return _s(np.convolve(np.asarray(x), h)[:len(x)])


def hp_fast(x, cutoff):
    return x - lp_fast(x, cutoff)


def osc(freq, d, kind='sine', phase=0.0):
    t = t_(d)
    f = np.broadcast_to(np.asarray(freq, dtype=float), t.shape)
    ph = np.cumsum(f) / SR + phase
    if kind == 'sine':
        return _s(np.sin(2 * np.pi * ph))
    if kind == 'square':
        return _s(np.sign(np.sin(2 * np.pi * ph)))
    if kind == 'saw':
        return _s(2 * (ph % 1) - 1)
    if kind == 'tri':
        return _s(2 * np.abs(2 * (ph % 1) - 1) - 1)
    raise ValueError(kind)


def sweep(f0, f1, d, curve=1.0):
    u = np.linspace(0, 1, int(SR * d)) ** curve
    return f0 * (f1 / f0) ** u


def norm(x, peak=0.9):
    x = np.asarray(x)
    m = np.max(np.abs(x)) or 1
    return x / m * peak


def mixin(dst, src, at=0.0, gain=1.0):
    i = int(at * SR)
    if i >= len(dst):
        return dst
    end = min(len(dst), i + len(src))
    dst[i:end] += np.asarray(src)[:end - i] * gain
    return dst


def silence(d):
    return _s(np.zeros(int(SR * d)))


def write_wav(path, x):
    x = np.clip(x, -1, 1)
    data = (x * 32767).astype(np.int16)
    with wave.open(path, 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(data.tobytes())


def sfx(name, x, peak=0.85):
    os.makedirs(SFX, exist_ok=True)
    fade = min(len(x), 200)
    x = np.array(norm(x, peak))
    x[-fade:] *= np.linspace(1, 0, fade)
    write_wav(os.path.join(SFX, name + '.wav'), x)


# ------------------------------------------------------------------ efeitos
def fft_conv(x, h):
    n = len(x) + len(h) - 1
    m = 1 << (n - 1).bit_length()
    return np.fft.irfft(np.fft.rfft(x, m) * np.fft.rfft(h, m), m)[:n]


def make_ir(t60=1.4, bright=5000, seed=7):
    r = np.random.default_rng(seed)
    n = int(SR * t60)
    tt = np.arange(n) / SR
    ir = r.uniform(-1, 1, n) * np.exp(-tt * 6.9 / t60)
    ir = np.asarray(lp_fast(_s(ir), bright))
    ir[:int(SR * 0.012)] = 0          # pré-atraso
    return ir / np.sqrt(np.sum(ir ** 2))


IR_SMALL = None


def verb(x, mix=0.16, t60=0.8, bright=4500):
    """Reverberação de sala (deixa o som menos 'seco' e eletrônico)."""
    ir = make_ir(t60, bright)
    x = np.asarray(x, dtype=float)
    wet = fft_conv(x, ir)
    out = np.zeros(len(wet))
    out[:len(x)] = x
    return _s(out * (1 - mix * 0.5) + wet * mix)


def bandnoise(d, lo, hi):
    n = noise(d)
    return lp_fast(n, hi) - lp_fast(n, lo)


def smooth_env(n, a=0.3):
    """Envelope em forma de sino (sobe e desce suave)."""
    u = np.linspace(0, 1, n)
    e = np.where(u < a, np.sin(u / a * np.pi / 2) ** 2, np.cos((u - a) / (1 - a) * np.pi / 2) ** 2)
    return _s(e)


def whoosh(d, f0, f1, gain=1.0, bright=1.0):
    """Corte no ar: ruído filtrado que varre de f0 a f1, com subida e descida suaves."""
    n = noise(d)
    c = sweep(f0, f1, d) * bright
    y = lowpass(n, c) - lowpass(n, c * 0.25)
    return y * smooth_env(len(y), 0.45) * gain


def thud(f0, d, f1=None, k=18):
    f1 = f1 or f0 * 0.5
    return osc(sweep(f0, f1, d, 0.5), d) * expdec(int(SR * d), k)


def metal(d, base=900, k=9):
    t = t_(d)
    y = _s(np.zeros_like(t))
    for m, a in [(1, 1), (2.76, 0.5), (5.4, 0.3), (8.9, 0.15)]:
        y += a * np.sin(2 * np.pi * base * m * t + rng.random() * 6) * np.exp(-t * k * (1 + m * 0.15))
    return y


def bell(f, d, k=4.0, idx=2.0, ratio=1.4):
    """Sino/carrilhão suave (síntese FM) — substitui os 'bips'."""
    t = t_(d)
    mod = idx * np.exp(-t * k * 1.5) * np.sin(2 * np.pi * f * ratio * t)
    y = np.sin(2 * np.pi * f * t + mod) * np.exp(-t * k)
    y += 0.25 * np.sin(2 * np.pi * f * 2.01 * t) * np.exp(-t * k * 2.2)
    atk = np.clip(t / 0.003, 0, 1)
    return _s(y * atk)


def bloop(f0, f1, d, wob=9.0, k=6.0):
    """Som gelatinoso do slime: tom que escorrega com um 'tremido' de gelatina."""
    t = t_(d)
    f = sweep(f0, f1, d, 0.6) * (1 + 0.06 * np.sin(2 * np.pi * wob * t) * np.exp(-t * 4))
    y = osc(f, d) + osc(f * 2, d) * 0.25
    return y * env(len(t), 0.006, d, 0.0, 0.01) * expdec(len(t), k)


def squish(d, bright=1400, k=14):
    """Respingo molhado (gosma)."""
    n = bandnoise(d, 250, bright)
    t = t_(d)
    am = 0.6 + 0.4 * np.sin(2 * np.pi * 38 * t + rng.random() * 6)
    return n * am * expdec(len(n), k)


def growl(f, d, rough=0.3):
    """Rosnado: grave filtrado com tremor e ar, sem o 'zumbido' de onda quadrada."""
    t = t_(d)
    ff = f * (1 + 0.03 * np.sin(2 * np.pi * 6 * t) + 0.02 * rng.standard_normal(len(t)).cumsum() / np.sqrt(len(t)))
    y = lp_fast(osc(ff, d, 'saw') * (1 + rough * np.sin(2 * np.pi * 27 * t)), 500)
    y = y + bandnoise(d, 150, 900) * 0.5
    return y * smooth_env(len(t), 0.25)


def sfx(name, x, peak=0.85, rv=0.12):
    os.makedirs(SFX, exist_ok=True)
    x = np.asarray(x, dtype=float)
    x = x - lp_fast(_s(x), 35)          # tira o DC/estrondo inaudível
    if rv > 0:
        x = np.asarray(verb(x, rv, 0.7))
    x = np.array(norm(x, peak))
    # corta o fim quase silencioso da reverberação
    loud = np.where(np.abs(x) > peak * 0.004)[0]
    if len(loud):
        x = x[:min(len(x), loud[-1] + int(SR * 0.02))]
    fade = min(len(x), int(SR * 0.03))
    x[-fade:] *= np.linspace(1, 0, fade)
    write_wav(os.path.join(SFX, name + '.wav'), x)


def make_sfx():
    D = lambda d: int(SR * d)
    # passos: toque macio e molhado (o herói é um slime)
    for k, f in enumerate([170, 200]):
        sfx('step_stone_%d' % k, squish(0.09, 1100, 45) * 0.7 + thud(f, 0.08, f * 0.7, 45) * 0.5, 0.35, 0.05)
    sfx('step_wood', squish(0.1, 900, 40) * 0.5 + thud(240, 0.1, 160, 35) * 0.7 + metal(0.1, 420, 60) * 0.08, 0.35, 0.05)
    sfx('jump', bloop(260, 620, 0.22, 11, 7) + squish(0.08, 1600, 40) * 0.35, 0.5)
    sfx('land', squish(0.2, 1200, 22) + bloop(220, 120, 0.18, 14, 12) * 0.6 + thud(90, 0.15, 55, 25) * 0.5, 0.55)
    sfx('dodge', whoosh(0.3, 400, 2600, 1) * 0.8 + squish(0.3, 900, 9) * 0.5, 0.5)
    sfx('hurt', bloop(420, 190, 0.3, 16, 7) + squish(0.22, 1800, 18) * 0.6 + thud(150, 0.15, 80, 25) * 0.5, 0.7)
    y = bloop(380, 90, 1.0, 7, 2.5) + squish(0.9, 1300, 4) * 0.7
    mixin(y, squish(0.4, 900, 10) * 0.8, 0.55)
    sfx('player_death', y, 0.7, 0.2)

    # espadão: lâmina pesada cortando o ar
    sfx('espadao_swing', whoosh(0.3, 200, 1500, 1) + whoosh(0.3, 900, 3200, 0.35), 0.7)
    sfx('espadao_heavy', whoosh(0.42, 140, 1300, 1) + thud(70, 0.42, 45, 6) * smooth_env(D(0.42), 0.6) * 0.35, 0.8)
    y = thud(80, 0.9, 32, 5) + lp_fast(noise(0.9), 1600) * expdec(D(0.9), 6) * 0.9 + metal(0.4, 260, 14) * 0.15
    sfx('espadao_slam', y, 0.9, 0.22)
    sfx('adaga_swing', whoosh(0.13, 1500, 5000, 1), 0.45)
    sfx('adaga_stab', whoosh(0.1, 2500, 6000) + metal(0.12, 1800, 40) * 0.2, 0.45)
    # magias (energia verde)
    y = _s(np.zeros(D(0.45)))
    for i, f in enumerate([660, 880, 1320]):
        mixin(y, bell(f, 0.35, 9, 1.2), i * 0.04, 0.5)
    sfx('orb_cast', y + whoosh(0.3, 800, 4000, 0.3), 0.5, 0.25)
    t = t_(0.9)
    y = osc(220 * (1 + t * 0.9), 0.9) * 0.5 + osc(331 * (1 + t * 0.9), 0.9) * 0.3
    sfx('orb_charge', y * smooth_env(len(t), 0.85) * (0.75 + 0.25 * np.sin(2 * np.pi * 9 * t)), 0.4, 0.3)
    y = thud(120, 0.8, 40, 6) + lp_fast(noise(0.8), 3000) * expdec(D(0.8), 7) * 0.7 + bell(520, 0.8, 5, 3) * 0.25
    sfx('orb_explode', y, 0.85, 0.25)
    sfx('orb_pulse', thud(160, 0.6, 50, 6) + whoosh(0.6, 3000, 300, 0.6) + bell(330, 0.6, 6, 2) * 0.2, 0.8, 0.25)
    y = _s(np.zeros(D(1.0)))
    for i in range(5):
        mixin(y, bell(1568 - i * 110, 0.35, 9, 1.5), i * 0.13, 0.6)
    sfx('rune_rain', y, 0.5, 0.3)
    # escudo e metal
    sfx('shield_bash', thud(160, 0.25, 80, 14) + metal(0.25, 420, 16) * 0.4 + whoosh(0.15, 600, 200, 0.5), 0.75)
    sfx('shield_block', metal(0.35, 560, 12) * 0.7 + thud(140, 0.2, 90, 20) * 0.6, 0.7)
    sfx('shield_parry', metal(0.7, 1250, 5) + metal(0.7, 1870, 6) * 0.5 + bell(2490, 0.7, 5, 1) * 0.3, 0.75, 0.25)
    sfx('shockwave', thud(65, 1.0, 30, 4) + lp_fast(noise(1.0), 900) * smooth_env(D(1.0), 0.1) * 0.8, 0.9, 0.25)
    # impactos: pancada encorpada + estalo curto (sem chiado)
    sfx('hit_flesh', thud(180, 0.18, 70, 22) + bandnoise(0.12, 300, 2500) * expdec(D(0.12), 35) * 0.7 + squish(0.12, 1400, 30) * 0.4, 0.75)
    sfx('hit_metal', metal(0.3, 680, 12) * 0.7 + thud(170, 0.15, 90, 25) * 0.6 + bandnoise(0.06, 2000, 7000) * expdec(D(0.06), 60) * 0.4, 0.7)
    sfx('hit_crit', thud(210, 0.32, 55, 11) + metal(0.35, 1400, 9) * 0.45 + bandnoise(0.2, 800, 6000) * expdec(D(0.2), 20) * 0.6, 0.85, 0.2)
    sfx('enemy_hurt', growl(150, 0.22, 0.2) * 0.6 + thud(170, 0.16, 80, 22) * 0.7 + bandnoise(0.1, 300, 2000) * expdec(D(0.1), 35) * 0.4, 0.65)
    y = growl(120, 0.8, 0.4) * np.asarray(expdec(D(0.8), 2.5)) + squish(0.6, 1000, 6) * 0.6
    mixin(y, thud(90, 0.3, 45, 10) * 0.7, 0.35)
    sfx('enemy_death', y, 0.7, 0.2)
    sfx('arrow_shoot', whoosh(0.22, 3000, 900, 1) + metal(0.12, 380, 30) * 0.25, 0.55)
    t = t_(0.5)
    sfx('bow_draw', lp_fast(noise(0.5), 1100) * smooth_env(len(t), 0.8) * 0.5 + metal(0.5, 210, 4) * smooth_env(len(t), 0.8) * 0.15, 0.4)
    y = osc(sweep(900, 1600, 0.22) * (1 + 0.04 * np.sin(2 * np.pi * 35 * t_(0.22))), 0.22, 'tri') * smooth_env(D(0.22), 0.3)
    sfx('jumper_screech', lp_fast(y, 2600) + bandnoise(0.22, 1500, 4000) * smooth_env(D(0.22), 0.3) * 0.3, 0.45)
    sfx('soldier_growl', growl(80, 0.6, 0.35), 0.55)
    t = t_(1.6)
    y = growl(60, 1.6, 0.5) + growl(91, 1.6, 0.4) * 0.6 + lp_fast(noise(1.6), 600) * smooth_env(len(t), 0.3) * 0.5
    sfx('boss_roar', y, 0.9, 0.3)
    sfx('boss_slam', thud(55, 1.1, 24, 3) + lp_fast(noise(1.1), 1300) * expdec(D(1.1), 4) + metal(0.5, 240, 9) * 0.12, 0.9, 0.28)
    sfx('boss_swing', whoosh(0.55, 90, 900, 1) + thud(55, 0.55, 40, 3) * smooth_env(D(0.55), 0.5) * 0.3, 0.8)
    y = _s(np.zeros(D(1.3)))
    for i in range(7):
        mixin(y, metal(0.16, 300 + (i % 2) * 40, 22) * 0.4 + thud(120, 0.12, 80, 35) * 0.4, i * 0.13)
    mixin(y, thud(85, 0.5, 40, 7), 1.0)
    sfx('gate_open', y, 0.65, 0.25)
    # recompensas: sinos e carrilhões
    y = _s(np.zeros(D(1.4)))
    mixin(y, thud(140, 0.3, 90, 12) * 0.5 + lp_fast(noise(0.35), 700) * smooth_env(D(0.35), 0.3) * 0.4)
    for i, f in enumerate([784, 988, 1175, 1568]):
        mixin(y, bell(f, 0.8, 4, 1.5), 0.22 + i * 0.07, 0.35)
    sfx('chest_open', y, 0.65, 0.25)
    y = _s(np.zeros(D(0.5)))
    mixin(y, bell(1976, 0.3, 12, 1.2), 0, 0.6)
    mixin(y, bell(2637, 0.4, 9, 1.2), 0.07, 0.6)
    sfx('coin', y, 0.4, 0.15)
    y = _s(np.zeros(D(1.0)))
    for i, f in enumerate([784, 988, 1175, 1568]):
        mixin(y, bell(f, 0.7, 5, 1.8), i * 0.08)
    sfx('key', y, 0.5, 0.25)
    y = _s(np.zeros(D(1.8)))
    for i, f in enumerate([523, 659, 784, 1047, 1319]):
        mixin(y, bell(f, 1.2, 3, 1.5) + bell(f * 2, 1.0, 5, 0.8) * 0.2, i * 0.1)
    sfx('heart', y, 0.55, 0.3)
    t = t_(1.8)
    y = (osc(392, 1.8) + osc(587, 1.8) * 0.6 + osc(784, 1.8) * 0.35) * smooth_env(len(t), 0.35)
    for i, f in enumerate([1175, 1568, 1976]):
        mixin(y, bell(f, 1.0, 4, 1), 0.2 + i * 0.12, 0.25)
    sfx('checkpoint', y, 0.5, 0.35)
    y = _s(np.zeros(D(1.0)))
    for i in range(4):
        mixin(y, bloop(300 + i * 70, 520 + i * 70, 0.1, 18, 18), i * 0.1, 0.7)
    mixin(y, bell(1320, 0.5, 6, 1.5), 0.42, 0.5)
    sfx('potion', y, 0.5, 0.2)
    # menus: toques suaves de madeira/sino (sem bip)
    sfx('ui_move', bell(1320, 0.08, 45, 0.6) * 0.6 + thud(600, 0.05, 500, 70) * 0.3, 0.22, 0.05)
    y = _s(np.zeros(D(0.3)))
    mixin(y, bell(1047, 0.2, 18, 1))
    mixin(y, bell(1568, 0.25, 14, 1), 0.05)
    sfx('ui_select', y, 0.28, 0.1)
    sfx('ui_back', bell(880, 0.15, 25, 1) + bell(660, 0.18, 20, 1) * 0.7, 0.24, 0.08)
    sfx('telegraph', bell(1760, 0.22, 12, 2) * 0.8, 0.32, 0.1)
    y = _s(np.zeros(D(1.8)))
    for i, f in enumerate([392, 494, 587, 740, 784, 988]):
        mixin(y, bell(f, 0.9, 4, 1.4), i * 0.11)
    sfx('secret', y, 0.5, 0.35)
    y = _s(np.zeros(D(1.4)))
    for i, f in enumerate([523, 659, 784, 1047]):
        mixin(y, bell(f, 0.8, 4, 1.4), i * 0.07)
    t = t_(1.0)
    mixin(y, osc(1047, 1.0) * smooth_env(len(t), 0.2) * 0.25, 0.25)
    sfx('level_up', y, 0.5, 0.3)
    sfx('debris', thud(120, 0.4, 50, 10) + lp_fast(noise(0.4), 1300) * expdec(D(0.4), 12), 0.6, 0.15)
    print('sfx ok')


# ------------------------------------------------------------------ música
NOTE = {'C': 0, 'C#': 1, 'Db': 1, 'D': 2, 'D#': 3, 'Eb': 3, 'E': 4, 'F': 5, 'F#': 6, 'Gb': 6, 'G': 7, 'G#': 8, 'Ab': 8, 'A': 9,
        'A#': 10, 'Bb': 10, 'B': 11}


def hz(n):
    """'D4' -> frequência."""
    name, octv = n[:-1], int(n[-1])
    m = NOTE[name] + (octv + 1) * 12
    return 440.0 * 2 ** ((m - 69) / 12)


_KS = {}


def pluck(f, d, bright=1.0):
    """Corda dedilhada (harpa/alaúde) pelo método Karplus-Strong — som de corda de verdade."""
    key = (round(f, 2), round(d, 3), bright)
    if key in _KS:
        return _KS[key]
    n = int(SR * d)
    N = max(2, int(round(SR / f)))
    r = np.random.default_rng(int(f * 10) % 9973)
    exc = r.uniform(-1, 1, N)
    exc = np.asarray(lp_fast(_s(exc), 1200 + 2600 * bright))
    exc -= exc.mean()
    t60 = 1.6 + 220.0 / f
    g = 10 ** (-3.0 / (t60 * f))
    y = np.zeros(n + N + 1)
    y[:N] = exc
    prev2 = 0.0
    k = 1
    while k * N < n:
        prev = y[(k - 1) * N:k * N]
        shifted = np.concatenate([[prev2], prev[:-1]])
        y[k * N:(k + 1) * N] = g * 0.5 * (prev + shifted)
        prev2 = prev[-1]
        k += 1
    y = y[:n]
    y += np.sin(2 * np.pi * f * np.arange(n) / SR) * np.exp(-np.arange(n) / SR * 3) * 0.15  # corpo
    out = _s(y * np.asarray(env(n, 0.006, d, 1.0, 0.05)))
    _KS[key] = out
    return out


def pad(f, d):
    """Cordas suaves (ensemble): três vozes levemente desafinadas, filtradas, com entrada lenta."""
    t = t_(d)
    vib = 1 + 0.003 * np.sin(2 * np.pi * 4.8 * t)
    y = (osc(f * vib, d, 'saw') + osc(f * 1.003 * vib, d, 'saw') + osc(f * 0.997, d, 'saw')) / 3
    y = lp_fast(lp_fast(y, 1100), 1800) + osc(f, d) * 0.3
    return y * env(len(t), min(0.8, d * 0.35), d * 0.3, 0.75, min(0.8, d * 0.3))


def flute(f, d):
    """Flauta/ocarina: sopro com vibrato que entra devagar e um pouco de ar."""
    t = t_(d)
    vib = 1 + 0.007 * np.sin(2 * np.pi * 5.0 * t) * np.clip(t * 2.5 - 0.2, 0, 1)
    y = osc(f * vib, d) + osc(f * 2 * vib, d) * 0.12 + osc(f * 3 * vib, d) * 0.04
    y = y + bandnoise(d, f * 0.8, f * 3) * 0.06
    return y * env(len(t), 0.07, 0.1, 0.85, 0.15, max(0, d - 0.32))


def brass(f, d):
    """Metais (trompa) para as batalhas: brilho que abre no ataque, sem som de 'videogame'."""
    t = t_(d)
    vib = 1 + 0.004 * np.sin(2 * np.pi * 5.5 * t) * np.clip(t * 3 - 0.3, 0, 1)
    raw = osc(f * vib, d, 'saw') + osc(f * 1.004 * vib, d, 'saw') * 0.7
    soft = lp_fast(lp_fast(raw, 700), 900)
    bright = lp_fast(raw, 2600)
    opening = np.clip(t / 0.06, 0, 1) * np.exp(-t * 3)
    y = soft * (1 - opening * 0.6) + bright * opening * 0.6
    return y * env(len(t), 0.03, 0.15, 0.8, 0.12, max(0, d - 0.3))


def drum(kind, d=0.4):
    if kind == 'kick':
        y = osc(sweep(150, 42, 0.45, 0.35), 0.45) * expdec(int(SR * 0.45), 7)
        return y + bandnoise(0.01, 1000, 5000) * 0.3
    if kind == 'tom':   # tambor grande (taiko)
        return osc(sweep(110, 70, 0.6, 0.5), 0.6) * expdec(int(SR * 0.6), 6) + lp_fast(noise(0.3), 700) * expdec(int(SR * 0.3), 14) * 0.6
    if kind == 'snare':
        return bandnoise(0.25, 1200, 7000) * expdec(int(SR * 0.25), 20) * 0.6 + osc(190, 0.12) * expdec(int(SR * 0.12), 35) * 0.4
    if kind == 'hat':
        return hp_fast(noise(0.05), 7000) * expdec(int(SR * 0.05), 80) * 0.25


def bass(f, d):
    """Baixo dedilhado redondo."""
    return lp_fast(pluck(f, d, 0.2), 600) * 1.6


def render_track(bpm, bars, chords, melody, beats_per_bar=4, style='explore'):
    beat = 60.0 / bpm
    total = bars * beats_per_bar * beat
    y = silence(total + 3.0)
    for i, ch in enumerate(chords):
        start = i * beats_per_bar * beat
        bar_d = beats_per_bar * beat
        root = ch[0]
        low_root = root[:-1] + str(int(root[-1]) - 1)
        if style in ('explore', 'menu'):
            for n in ch:
                mixin(y, pad(hz(n), bar_d + 0.6), start, 0.09 if style == 'explore' else 0.12)
            mixin(y, bass(hz(low_root), bar_d), start, 0.3)
            # harpa dedilhando o acorde
            pat = [0, 1, 2, 3, 2, 1, 2, 3] if style == 'explore' else [0, 2, 3, 1]
            sub = beat / 2 if style == 'explore' else beat
            notes = ch + [ch[0][:-1] + str(int(ch[0][-1]) + 1)]
            k = 0
            while k * sub < bar_d - 1e-6:
                mixin(y, pluck(hz(notes[pat[k % len(pat)] % len(notes)]), 1.6, 0.8), start + k * sub, 0.22)
                k += 1
        else:
            # batalha: cordas em ostinato, baixo, metais e tambores grandes
            for k in range(beats_per_bar * 2):
                mixin(y, bass(hz(low_root), beat / 2 * 1.5), start + k * beat / 2, 0.32)
                n = ch[(k // 2) % len(ch)]
                mixin(y, pluck(hz(n), 0.5, 0.6), start + k * beat / 2, 0.12)
            for n in ch:
                mixin(y, pad(hz(n), bar_d + 0.3), start, 0.08)
            for bt in range(beats_per_bar):
                mixin(y, drum('tom' if bt == 0 else 'kick'), start + bt * beat, 0.45 if bt % 2 == 0 else 0.3)
                if bt % 2 == 1:
                    mixin(y, drum('snare'), start + bt * beat, 0.3)
                mixin(y, drum('hat'), start + bt * beat + beat / 2, 0.4)
            mixin(y, drum('tom'), start + (beats_per_bar - 0.5) * beat, 0.3)
    tpos = 0.0
    for n, dur in melody:
        if n != '-':
            d = dur * beat
            if style == 'battle':
                mixin(y, brass(hz(n), d), tpos, 0.2)
                mixin(y, brass(hz(n) / 2, d), tpos, 0.08)
            else:
                mixin(y, flute(hz(n), d + 0.05), tpos, 0.26)
        tpos += dur * beat
    n_total = int(total * SR)
    y = np.asarray(y)
    # reverberação de salão e emenda do loop (o que passa do fim volta para o começo)
    wet = fft_conv(y, make_ir(2.2 if style != 'battle' else 1.4, 5000, 3))
    mixw = 0.28 if style != 'battle' else 0.18
    out = np.zeros(len(wet))
    out[:len(y)] = y
    out = out * (1 - mixw * 0.4) + wet * mixw
    loop = out[:n_total].copy()
    tail = out[n_total:]
    pos = 0
    while pos < len(tail):
        seg = tail[pos:pos + n_total]
        loop[:len(seg)] += seg
        pos += n_total
    loop -= np.asarray(lp_fast(_s(loop), 30))
    return norm(loop, 0.8)


def save_ogg(name, x):
    os.makedirs(MUS, exist_ok=True)
    tmp = os.path.join(MUS, name + '.tmp.wav')
    write_wav(tmp, x)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', tmp, '-c:a', 'libvorbis', '-q:a', '4', os.path.join(MUS, name + '.ogg')], check=True)
    os.remove(tmp)


def make_music():
    # Vila em Ruínas — ré menor dórico, melancólico e aventureiro (composição original)
    ch = [['D4', 'F4', 'A4'], ['C4', 'E4', 'G4'], ['Bb3', 'D4', 'F4'], ['C4', 'E4', 'G4'],
          ['D4', 'F4', 'A4'], ['F4', 'A4', 'C5'], ['G3', 'Bb3', 'D4'], ['A3', 'C#4', 'E4']] * 2
    mel = [('A4', 1.5), ('G4', 0.5), ('F4', 1), ('E4', 1), ('D4', 2), ('E4', 1), ('C4', 1),
           ('D4', 1), ('F4', 1), ('Bb4', 1.5), ('A4', 0.5), ('G4', 3), ('-', 1),
           ('A4', 1), ('C5', 1), ('D5', 1.5), ('C5', 0.5), ('A4', 2), ('F4', 1), ('G4', 1),
           ('Bb4', 1), ('A4', 1), ('G4', 1), ('F4', 1), ('E4', 3), ('-', 1),
           ('-', 4), ('D5', 1), ('C5', 1), ('A4', 2),
           ('Bb4', 1.5), ('A4', 0.5), ('G4', 2), ('A4', 1), ('F4', 1), ('E4', 2),
           ('F4', 1), ('G4', 1), ('A4', 2), ('C5', 1), ('Bb4', 1), ('G4', 2),
           ('A4', 1.5), ('G4', 0.5), ('F4', 1), ('E4', 1), ('D4', 4)]
    save_ogg('vila', render_track(84, 16, ch, mel, style='explore'))
    # Menu — lento, solene
    ch2 = [['D4', 'F4', 'A4'], ['Bb3', 'D4', 'F4'], ['G3', 'Bb3', 'D4'], ['A3', 'C#4', 'E4']] * 2
    mel2 = [('-', 4), ('A4', 2), ('F4', 1), ('G4', 1), ('D4', 4), ('E4', 2), ('C#4', 2),
            ('-', 2), ('D5', 2), ('A4', 2), ('Bb4', 1), ('C5', 1), ('D5', 3), ('Bb4', 1), ('A4', 4)]
    save_ogg('menu', render_track(66, 8, ch2, mel2, style='menu'))
    # Chefe — Sentinela do Portão
    ch3 = [['D4', 'F4', 'A4'], ['D4', 'F4', 'A4'], ['Bb3', 'D4', 'F4'], ['C4', 'E4', 'G4'],
           ['D4', 'F4', 'A4'], ['Eb4', 'G4', 'Bb4'], ['C4', 'E4', 'G4'], ['A3', 'C#4', 'E4']] * 2
    mel3 = [('D5', 0.5), ('D5', 0.5), ('A4', 0.5), ('D5', 0.5), ('F5', 1), ('E5', 1),
            ('D5', 0.5), ('C5', 0.5), ('A4', 1), ('-', 2), ('Bb4', 0.5), ('A4', 0.5), ('G4', 1), ('F4', 1), ('G4', 1),
            ('A4', 2), ('E4', 2), ('D5', 0.5), ('D5', 0.5), ('A4', 0.5), ('D5', 0.5), ('G5', 1), ('F5', 1),
            ('Eb5', 1), ('D5', 1), ('Bb4', 2), ('C5', 1), ('Bb4', 0.5), ('A4', 0.5), ('G4', 2), ('A4', 2), ('C#5', 2)] * 2
    save_ogg('chefe', render_track(138, 16, ch3, mel3, style='battle'))
    # Vitória — fanfarra curta
    y = silence(4.0)
    for i, (n, d) in enumerate([('D5', 0.25), ('F5', 0.25), ('A5', 0.25), ('D6', 1.2)]):
        mixin(y, flute(hz(n), d + 0.3) * 0.5 + pluck(hz(n), 1.5) * 0.4, sum([0.25, 0.25, 0.25][:i]))
    for n in ['D4', 'F#4', 'A4']:
        mixin(y, pad(hz(n), 3.0), 0.75, 0.3)
    save_ogg('vitoria', norm(y, 0.8))
    print('music ok')


def make_region_music():
    """Trilhas próprias de cada região e de cada chefe (composições originais)."""
    # Floresta dos Antigos — sol maior com quarta aumentada (clima de mistério luminoso)
    ch = [['G3', 'B3', 'D4'], ['A3', 'C#4', 'E4'], ['E3', 'G3', 'B3'], ['C4', 'E4', 'G4']] * 4
    mel = [('D5', 1), ('C#5', 0.5), ('B4', 0.5), ('A4', 2), ('B4', 1), ('G4', 1), ('E4', 2), ('F#4', 1), ('G4', 1),
           ('A4', 1.5), ('B4', 0.5), ('C#5', 2), ('E5', 2), ('D5', 1), ('B4', 1), ('G4', 2), ('A4', 2),
           ('-', 2), ('G5', 1), ('F#5', 1), ('E5', 2), ('D5', 2), ('C#5', 1), ('B4', 1), ('A4', 2), ('G4', 4),
           ('B4', 1), ('D5', 1), ('E5', 2), ('D5', 1), ('B4', 1), ('G4', 4)]
    save_ogg('floresta', render_track(92, 16, ch, mel, style='explore'))
    # Minas Profundas — lá menor, lento e cavernoso
    ch = [['A3', 'C4', 'E4'], ['F3', 'A3', 'C4'], ['D3', 'F3', 'A3'], ['E3', 'G#3', 'B3']] * 3
    mel = [('-', 4), ('E4', 3), ('F4', 1), ('E4', 2), ('C4', 2), ('-', 4), ('A4', 3), ('G#4', 1), ('E4', 4),
           ('-', 4), ('C5', 2), ('B4', 2), ('A4', 4), ('-', 2), ('E4', 1), ('F4', 1), ('G#4', 2), ('A4', 6)]
    save_ogg('minas', render_track(66, 12, ch, mel, style='menu'))
    # Fortaleza Caída — mi menor marcial
    ch = [['E4', 'G4', 'B4'], ['C4', 'E4', 'G4'], ['D4', 'F#4', 'A4'], ['B3', 'D#4', 'F#4']] * 4
    mel = [('E5', 1), ('E5', 0.5), ('F#5', 0.5), ('G5', 2), ('F#5', 1), ('E5', 1), ('D5', 2), ('B4', 2), ('-', 2), ('E5', 1), ('G5', 1),
           ('A5', 2), ('G5', 1), ('F#5', 1), ('D#5', 4), ('E5', 2), ('B4', 2), ('C5', 2), ('A4', 2), ('B4', 4), ('-', 4),
           ('G5', 1), ('F#5', 1), ('E5', 1), ('D5', 1), ('E5', 4)]
    save_ogg('fortaleza', render_track(100, 16, ch, mel, style='battle'))
    # Terras Cinzentas — dó menor, árido
    ch = [['C4', 'Eb4', 'G4'], ['Ab3', 'C4', 'Eb4'], ['Bb3', 'D4', 'F4'], ['G3', 'B3', 'D4']] * 4
    mel = [('-', 2), ('G4', 2), ('Ab4', 1), ('G4', 1), ('Eb4', 2), ('-', 2), ('C5', 2), ('Bb4', 2), ('G4', 2),
           ('-', 2), ('F4', 1), ('G4', 1), ('Ab4', 2), ('Bb4', 2), ('B4', 4), ('-', 4), ('C5', 3), ('D5', 1), ('Eb5', 2), ('D5', 2),
           ('C5', 4), ('G4', 4)]
    save_ogg('terras', render_track(76, 16, ch, mel, style='explore'))
    # Santuário Final — solene, quase coral
    ch = [['D4', 'F4', 'A4'], ['Bb3', 'D4', 'F4'], ['C4', 'E4', 'G4'], ['A3', 'C#4', 'E4']] * 2
    mel = [('A4', 4), ('Bb4', 2), ('A4', 2), ('G4', 4), ('E4', 4), ('F4', 2), ('G4', 2), ('A4', 4), ('D5', 4), ('C#5', 4)]
    save_ogg('santuario', render_track(58, 8, ch, mel, style='menu'))
    # Chefes
    ch = [['A3', 'C4', 'E4'], ['A3', 'C4', 'E4'], ['F3', 'A3', 'C4'], ['G3', 'B3', 'D4']] * 4
    mel = [('A4', 0.5), ('A4', 0.5), ('C5', 0.5), ('A4', 0.5), ('E5', 1), ('D5', 1), ('C5', 1), ('B4', 1), ('A4', 2),
           ('-', 2), ('F4', 0.5), ('G4', 0.5), ('A4', 1), ('C5', 1), ('D5', 1), ('E5', 2), ('G#4', 2)] * 2
    save_ogg('chefe_fera', render_track(132, 16, ch, mel, style='battle'))
    ch = [['E3', 'G3', 'B3'], ['E3', 'G3', 'B3'], ['C3', 'E3', 'G3'], ['B2', 'D#3', 'F#3']] * 4
    mel = [('E4', 1), ('-', 0.5), ('E4', 0.5), ('G4', 1), ('B4', 1), ('C5', 2), ('B4', 2), ('E4', 1), ('-', 0.5), ('E4', 0.5),
           ('F#4', 1), ('G4', 1), ('D#4', 4)] * 2
    save_ogg('chefe_guardiao', render_track(112, 16, ch, mel, style='battle'))
    ch = [['D4', 'F4', 'A4'], ['Bb3', 'D4', 'F4'], ['G3', 'Bb3', 'D4'], ['A3', 'C#4', 'E4']] * 4
    mel = [('D5', 0.5), ('E5', 0.5), ('F5', 0.5), ('A5', 0.5), ('G5', 1), ('F5', 1), ('E5', 0.5), ('D5', 0.5), ('C#5', 1), ('A4', 2),
           ('Bb4', 0.5), ('A4', 0.5), ('G4', 0.5), ('F4', 0.5), ('E4', 1), ('G4', 1), ('A4', 4),
           ('D6', 1), ('C6', 1), ('Bb5', 1), ('A5', 1), ('G5', 2), ('E5', 2), ('F5', 2), ('C#5', 2), ('D5', 4)]
    save_ogg('chefe_final', render_track(148, 16, ch, mel, style='battle'))
    # Final do jogo
    ch = [['D4', 'F#4', 'A4'], ['G3', 'B3', 'D4'], ['E4', 'G4', 'B4'], ['A3', 'C#4', 'E4']] * 2
    mel = [('A4', 2), ('D5', 2), ('F#5', 3), ('E5', 1), ('D5', 2), ('B4', 2), ('A4', 4), ('B4', 2), ('C#5', 2), ('D5', 4), ('E5', 4), ('D5', 4)]
    save_ogg('final', render_track(70, 8, ch, mel, style='menu'))
    print('region music ok')


if __name__ == '__main__':
    if '--regioes' in sys.argv:
        make_region_music()
    else:
        make_sfx()
        make_music()
        make_region_music()
