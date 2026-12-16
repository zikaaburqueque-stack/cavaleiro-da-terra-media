"""Sintetiza todos os efeitos sonoros e músicas originais do jogo.

Efeitos: WAV 22 kHz mono em assets/audio/sfx.  Músicas: OGG (Vorbis) em assets/audio/music.
Tudo é gerado matematicamente (osciladores, ruído e envelopes) — sem amostras externas.
"""
import os
import subprocess
import sys
import wave

import numpy as np

SR = 22050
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
def whoosh(d, f0, f1, gain=1.0, bright=1.0):
    n = noise(d)
    c = sweep(f0, f1, d)
    y = lowpass(n, c * bright)
    return y * env(len(y), a=d * 0.35, d=d * 0.6, s=0, r=0.01) * gain


def thud(f0, d, f1=None, k=18):
    f1 = f1 or f0 * 0.5
    y = osc(sweep(f0, f1, d), d) * expdec(int(SR * d), k)
    return y


def metal(d, base=900, k=9):
    t = t_(d)
    y = _s(np.zeros_like(t))
    for m, a in [(1, 1), (2.76, 0.6), (5.4, 0.4), (8.9, 0.25), (13.3, 0.15)]:
        y += a * np.sin(2 * np.pi * base * m * t + rng.random() * 6)
    return y * expdec(len(t), k)


def make_sfx():
    # passos
    for k, (c, kk) in enumerate([(900, 60), (1300, 70)]):
        y = lowpass(noise(0.09), c) * expdec(int(SR * 0.09), kk) + thud(120, 0.09, 70, 40) * 0.5
        sfx('step_stone_%d' % k, y, 0.5)
    sfx('step_wood', lowpass(noise(0.1), 600) * expdec(int(SR * 0.1), 50) + thud(220, 0.1, 150, 35) * 0.8, 0.5)
    sfx('jump', whoosh(0.18, 400, 1800, 1) + thud(160, 0.08, 240, 40) * 0.3, 0.55)
    sfx('land', lowpass(noise(0.16), 700) * expdec(int(SR * 0.16), 30) + thud(110, 0.16, 50, 25), 0.65)
    sfx('dodge', whoosh(0.28, 300, 2400) + lowpass(noise(0.28), 500) * env(int(SR * 0.28), 0.05, 0.2) * 0.4, 0.6)
    sfx('hurt', thud(300, 0.25, 90, 12) * 0.8 + lowpass(noise(0.25), 1500) * expdec(int(SR * 0.25), 20) * 0.5 + metal(0.25, 520, 20) * 0.3, 0.8)
    y = thud(200, 1.2, 40, 3) + lowpass(noise(1.2), sweep(2000, 200, 1.2)) * expdec(int(SR * 1.2), 3) * 0.5
    sfx('player_death', y, 0.8)

    # espadão
    sfx('espadao_swing', whoosh(0.32, 150, 900, 1, 0.9) + osc(sweep(90, 60, 0.32), 0.32) * env(int(SR * 0.32), 0.08, 0.2) * 0.3, 0.8)
    sfx('espadao_heavy', whoosh(0.45, 100, 1200) + osc(sweep(80, 45, 0.45), 0.45, 'tri') * env(int(SR * 0.45), 0.1, 0.3) * 0.5, 0.85)
    y = thud(90, 0.8, 30, 4) + lowpass(noise(0.8), sweep(3000, 150, 0.8)) * expdec(int(SR * 0.8), 5) * 0.8
    sfx('espadao_slam', y, 0.95)
    # adaga
    sfx('adaga_swing', whoosh(0.12, 1200, 4500, 1), 0.55)
    sfx('adaga_stab', whoosh(0.1, 2500, 6000) + metal(0.12, 1800, 40) * 0.25, 0.55)
    # orbe
    y = osc(sweep(400, 1400, 0.22), 0.22, 'tri') * env(int(SR * 0.22), 0.005, 0.2) * 0.6 + osc(sweep(800, 2600, 0.22), 0.22) * expdec(int(SR * 0.22), 15) * 0.4
    sfx('orb_cast', y, 0.55)
    t = t_(0.8)
    y = (np.sin(2 * np.pi * (220 + 300 * t) * t) * 0.5 + np.sin(2 * np.pi * (330 + 500 * t) * t) * 0.3) * (0.5 + 0.5 * np.sin(2 * np.pi * 14 * t)) * env(len(t), 0.2, 0.6, 0.0)
    sfx('orb_charge', y, 0.45)
    y = thud(140, 0.7, 40, 6) + lowpass(noise(0.7), sweep(5000, 300, 0.7)) * expdec(int(SR * 0.7), 6) * 0.7 + osc(sweep(1200, 200, 0.7), 0.7) * expdec(int(SR * 0.7), 8) * 0.3
    sfx('orb_explode', y, 0.9)
    y = osc(sweep(200, 60, 0.6), 0.6) * expdec(int(SR * 0.6), 6) + osc(sweep(900, 300, 0.6), 0.6, 'tri') * expdec(int(SR * 0.6), 9) * 0.4 + whoosh(0.6, 3000, 400) * 0.5
    sfx('orb_pulse', y, 0.85)
    y = silence(0.9)
    for i in range(5):
        mixin(y, osc(sweep(1800 - i * 120, 700, 0.2), 0.2, 'tri') * expdec(int(SR * 0.2), 18), at=i * 0.13)
    sfx('rune_rain', y, 0.55)
    # escudo
    sfx('shield_bash', thud(180, 0.25, 80, 14) + metal(0.25, 420, 16) * 0.5 + whoosh(0.15, 600, 200) * 0.5, 0.8)
    sfx('shield_block', metal(0.35, 600, 12) * 0.8 + thud(150, 0.2, 90, 20) * 0.6, 0.75)
    y = metal(0.6, 1250, 6) + metal(0.6, 1870, 7) * 0.6 + osc(sweep(2400, 3200, 0.6), 0.6) * expdec(int(SR * 0.6), 7) * 0.3
    sfx('shield_parry', y, 0.8)
    sfx('shockwave', thud(70, 0.9, 30, 4) + lowpass(noise(0.9), sweep(1500, 100, 0.9)) * expdec(int(SR * 0.9), 4) * 0.8, 0.95)
    # impactos
    sfx('hit_flesh', thud(220, 0.16, 70, 25) + lowpass(noise(0.16), 2200) * expdec(int(SR * 0.16), 30) * 0.8, 0.8)
    sfx('hit_metal', metal(0.25, 700, 14) + thud(200, 0.15, 90, 25) * 0.5 + lowpass(noise(0.1), 4000) * expdec(int(SR * 0.1), 40) * 0.4, 0.75)
    sfx('hit_crit', thud(260, 0.3, 60, 12) + metal(0.3, 1500, 10) * 0.6 + lowpass(noise(0.3), 5000) * expdec(int(SR * 0.3), 18) * 0.6, 0.85)
    y = osc(sweep(260, 120, 0.25), 0.25, 'saw') * env(int(SR * 0.25), 0.01, 0.2) * 0.4
    sfx('enemy_hurt', lp_fast(y, 1400) + thud(180, 0.2, 80, 20) * 0.6, 0.7)
    y = osc(sweep(320, 60, 0.9), 0.9, 'saw') * env(int(SR * 0.9), 0.02, 0.85) * 0.5 + lowpass(noise(0.9), sweep(2500, 200, 0.9)) * expdec(int(SR * 0.9), 4) * 0.5
    sfx('enemy_death', lp_fast(y, 2000), 0.75)
    sfx('arrow_shoot', whoosh(0.22, 2500, 700) + osc(sweep(600, 300, 0.1), 0.1, 'tri') * expdec(int(SR * 0.1), 30) * 0.4, 0.6)
    t = t_(0.5)
    sfx('bow_draw', lowpass(noise(0.5), 900) * env(len(t), 0.3, 0.2) * (0.6 + 0.4 * np.sin(2 * np.pi * 30 * t)) + osc(sweep(180, 260, 0.5), 0.5, 'tri') * env(len(t), 0.3, 0.2) * 0.2, 0.45)
    y = osc(sweep(700, 1800, 0.25) * (1 + 0.05 * np.sin(2 * np.pi * 40 * t_(0.25))), 0.25, 'saw') * env(int(SR * 0.25), 0.02, 0.2)
    sfx('jumper_screech', lp_fast(y, 3000), 0.5)
    y = osc(70 + 8 * np.sin(2 * np.pi * 5 * t_(0.6)), 0.6, 'saw') * env(int(SR * 0.6), 0.08, 0.5)
    sfx('soldier_growl', lp_fast(y, 600) + lowpass(noise(0.6), 400) * env(int(SR * 0.6), 0.1, 0.5) * 0.5, 0.6)
    t = t_(1.6)
    y = (osc(sweep(90, 55, 1.6), 1.6, 'saw') + osc(sweep(93, 57, 1.6), 1.6, 'saw')) * env(len(t), 0.15, 1.4) * (0.7 + 0.3 * np.sin(2 * np.pi * 11 * t))
    sfx('boss_roar', lp_fast(y, 900) + lowpass(noise(1.6), 700) * env(len(t), 0.2, 1.3) * 0.6, 0.95)
    sfx('boss_slam', thud(60, 1.0, 25, 3) + lowpass(noise(1.0), sweep(2500, 80, 1.0)) * expdec(int(SR * 1.0), 3.5) + metal(0.5, 300, 8) * 0.2, 0.95)
    sfx('boss_swing', whoosh(0.55, 80, 700) + osc(sweep(60, 40, 0.55), 0.55) * env(int(SR * 0.55), 0.2, 0.3) * 0.4, 0.85)
    y = silence(1.2)
    for i in range(7):
        mixin(y, metal(0.15, 300 + (i % 2) * 40, 25) * 0.5 + thud(120, 0.1, 80, 40) * 0.4, at=i * 0.13)
    mixin(y, thud(90, 0.4, 40, 8), at=1.0)
    sfx('gate_open', y, 0.7)
    y = thud(150, 0.3, 100, 10) * 0.5 + lowpass(noise(0.5), 800) * env(int(SR * 0.5), 0.1, 0.3) * 0.4
    for i, f in enumerate([660, 880, 1320]):
        mixin(y, osc(f, 0.3, 'tri') * expdec(int(SR * 0.3), 8) * 0.4, at=0.25 + i * 0.07)
    sfx('chest_open', y, 0.7)
    y = silence(0.25)
    mixin(y, osc(1568, 0.1, 'square') * expdec(int(SR * 0.1), 30) * 0.3)
    mixin(y, osc(2093, 0.18, 'square') * expdec(int(SR * 0.18), 20) * 0.3, at=0.06)
    sfx('coin', lp_fast(y, 6000), 0.45)
    y = silence(0.7)
    for i, f in enumerate([784, 988, 1175, 1568]):
        mixin(y, osc(f, 0.4, 'tri') * expdec(int(SR * 0.4), 6), at=i * 0.08)
    sfx('key', y, 0.55)
    y = silence(1.4)
    for i, f in enumerate([523, 659, 784, 1047, 1319]):
        mixin(y, osc(f, 0.9, 'tri') * expdec(int(SR * 0.9), 3) + osc(f * 2, 0.9) * expdec(int(SR * 0.9), 5) * 0.3, at=i * 0.1)
    sfx('heart', y, 0.6)
    t = t_(1.6)
    y = (osc(392, 1.6, 'tri') + osc(587, 1.6, 'tri') * 0.7 + osc(784, 1.6) * 0.4) * env(len(t), 0.3, 1.3) + lowpass(noise(1.6), sweep(500, 3000, 1.6)) * env(len(t), 0.6, 1.0) * 0.3
    sfx('checkpoint', y, 0.6)
    y = silence(0.6)
    for i in range(4):
        mixin(y, osc(sweep(300 + i * 60, 500 + i * 60, 0.08), 0.08) * expdec(int(SR * 0.08), 30), at=i * 0.11)
    mixin(y, osc(sweep(600, 1200, 0.3), 0.3, 'tri') * expdec(int(SR * 0.3), 8) * 0.5, at=0.3)
    sfx('potion', y, 0.55)
    sfx('ui_move', osc(880, 0.05, 'square') * expdec(int(SR * 0.05), 60), 0.25)
    y = silence(0.18)
    mixin(y, osc(988, 0.08, 'square') * expdec(int(SR * 0.08), 40))
    mixin(y, osc(1319, 0.12, 'square') * expdec(int(SR * 0.12), 30), at=0.05)
    sfx('ui_select', lp_fast(y, 5000), 0.3)
    sfx('ui_back', lp_fast(osc(sweep(700, 400, 0.12), 0.12, 'square') * expdec(int(SR * 0.12), 25), 4000), 0.3)
    sfx('telegraph', osc(1760, 0.12, 'tri') * env(int(SR * 0.12), 0.005, 0.11) + osc(2637, 0.12) * expdec(int(SR * 0.12), 30) * 0.4, 0.4)
    y = silence(1.5)
    for i, f in enumerate([392, 466, 587, 698, 784]):
        mixin(y, osc(f, 0.8, 'tri') * expdec(int(SR * 0.8), 4), at=i * 0.12)
    sfx('secret', y, 0.55)
    y = silence(0.5)
    mixin(y, osc(sweep(300, 900, 0.4), 0.4, 'tri') * env(int(SR * 0.4), 0.05, 0.35) * 0.6)
    mixin(y, osc(sweep(450, 1350, 0.4), 0.4) * env(int(SR * 0.4), 0.05, 0.35) * 0.3)
    sfx('level_up', y, 0.55)
    sfx('debris', thud(130, 0.4, 50, 10) + lowpass(noise(0.4), 1500) * expdec(int(SR * 0.4), 12), 0.7)
    print('sfx ok')


# ------------------------------------------------------------------ música
NOTE = {'C': 0, 'C#': 1, 'Db': 1, 'D': 2, 'D#': 3, 'Eb': 3, 'E': 4, 'F': 5, 'F#': 6, 'Gb': 6, 'G': 7, 'G#': 8, 'Ab': 8, 'A': 9,
        'A#': 10, 'Bb': 10, 'B': 11}


def hz(n):
    """'D4' -> frequência."""
    name, octv = n[:-1], int(n[-1])
    m = NOTE[name] + (octv + 1) * 12
    return 440.0 * 2 ** ((m - 69) / 12)


def pluck(f, d, bright=1.0):
    t = t_(d)
    y = _s(np.zeros_like(t))
    for h in range(1, 9):
        y += np.sin(2 * np.pi * f * h * t + h) / h ** (1.3 / bright) * np.exp(-t * (2.5 + h * 1.6))
    return y * env(len(t), 0.002, d, 1.0, 0.02)[:len(t)]


def pad(f, d):
    t = t_(d)
    y = (osc(f, d, 'saw') + osc(f * 1.004, d, 'saw') + osc(f * 0.5, d, 'tri') * 0.8) / 3
    y = lp_fast(y, 900)
    return y * env(len(t), d * 0.3, d * 0.4, 0.6, d * 0.3)


def flute(f, d):
    t = t_(d)
    vib = 1 + 0.006 * np.sin(2 * np.pi * 5.2 * t) * np.clip(t * 3, 0, 1)
    y = osc(f * vib, d, 'sine') + osc(f * 2 * vib, d, 'sine') * 0.15 + lowpass(noise(d), 2500) * 0.04
    return y * env(len(t), 0.06, 0.1, 0.8, 0.12, max(0, d - 0.3))


def drum(kind, d=0.4):
    if kind == 'kick':
        return thud(120, d, 40, 10)
    if kind == 'tom':
        return thud(180, d, 90, 9) * 0.8
    if kind == 'snare':
        return lowpass(noise(d), 3500) * expdec(int(SR * d), 18) * 0.7 + thud(200, d, 150, 25) * 0.3
    if kind == 'hat':
        return hp_fast(noise(0.06), 5000) * expdec(int(SR * 0.06), 60) * 0.4


def render_track(bpm, bars, chords, melody, beats_per_bar=4, style='explore'):
    beat = 60.0 / bpm
    total = bars * beats_per_bar * beat
    y = silence(total + 2.0)
    # acordes
    for i, ch in enumerate(chords):
        start = i * beats_per_bar * beat
        root = ch[0]
        if style in ('explore', 'menu'):
            mixin(y, pad(hz(root[:-1] + str(int(root[-1]) - 1)), beats_per_bar * beat + 0.4), start, 0.22)
            for n in ch[1:]:
                mixin(y, pad(hz(n), beats_per_bar * beat + 0.4), start, 0.1)
            # arpejo de alaúde
            pat = [0, 1, 2, 1, 3, 2, 1, 2] if style == 'explore' else [0, 2, 1, 3]
            sub = beat / 2 if style == 'explore' else beat
            notes = ch + [ch[1][:-1] + str(int(ch[1][-1]) + 1)]
            for k, idx in enumerate(pat * (beats_per_bar * beat // (sub * len(pat)) and 1 or 1)):
                if k * sub >= beats_per_bar * beat:
                    break
                mixin(y, pluck(hz(notes[idx % len(notes)]), 1.2), start + k * sub, 0.28)
        else:
            # batalha: baixo pulsante + metais graves
            for k in range(beats_per_bar * 2):
                mixin(y, lp_fast(osc(hz(root[:-1] + str(int(root[-1]) - 1)), beat / 2 * 0.9, 'saw'), 700) * env(int(SR * beat / 2 * 0.9), 0.005, beat / 2 * 0.8, 0.3),
                      start + k * beat / 2, 0.3)
            for n in ch:
                mixin(y, lp_fast(osc(hz(n), beats_per_bar * beat, 'saw') + osc(hz(n) * 1.005, beats_per_bar * beat, 'saw'), 1100) *
                      env(int(SR * beats_per_bar * beat), 0.05, 0.5, 0.5, 0.2), start, 0.09)
            for b in range(beats_per_bar):
                mixin(y, drum('kick'), start + b * beat, 0.5 if b % 2 == 0 else 0.3)
                if b % 2 == 1:
                    mixin(y, drum('snare'), start + b * beat, 0.4)
                mixin(y, drum('hat'), start + b * beat + beat / 2, 0.5)
            mixin(y, drum('tom'), start + (beats_per_bar - 0.5) * beat, 0.35)
    # melodia
    tpos = 0.0
    for n, dur in melody:
        if n != '-':
            d = dur * beat
            if style == 'battle':
                v = lp_fast(osc(hz(n), d, 'square') * 0.6 + osc(hz(n) * 2, d, 'saw') * 0.2, 2600) * env(int(SR * d), 0.01, 0.1, 0.7, 0.05, max(0, d - 0.2))
                mixin(y, v, tpos, 0.22)
            else:
                mixin(y, flute(hz(n), d), tpos, 0.3)
        tpos += dur * beat
    # cauda do loop: dobra o final sobre o início para emendar sem estalo
    n_total = int(total * SR)
    tail = y[n_total:]
    y = y[:n_total]
    y[:len(tail)] += tail
    # reverberação simples (ecos)
    out = y.copy()
    for dly, g in [(0.11, 0.25), (0.23, 0.15), (0.37, 0.08)]:
        k = int(dly * SR)
        out[k:] += y[:-k] * g
        out[:k] += y[-k:] * g
    return norm(out, 0.8)


def save_ogg(name, x):
    os.makedirs(MUS, exist_ok=True)
    tmp = os.path.join(MUS, name + '.tmp.wav')
    write_wav(tmp, x)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', tmp, '-c:a', 'libvorbis', '-q:a', '3', os.path.join(MUS, name + '.ogg')], check=True)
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
