"""Silly little voices without words: a glottis (buzz plus breath) through a small moving throat."""
import numpy as np
from numba import njit
from core import *

# First four resonances in Hz for an adult throat. The surfers get a smaller one.
VOWEL = {
    "a": (780, 1250, 2550, 3500), "o": (520, 880, 2500, 3400), "u": (330, 720, 2350, 3300),
    "i": (300, 2300, 3000, 3700), "e": (520, 1850, 2550, 3600), "@": (560, 1350, 2500, 3500),
    "w": (290, 610, 2200, 3200), "y": (270, 2250, 3000, 3700), "m": (250, 1000, 2200, 3200),
    "r": (420, 1250, 1650, 3200),
}
BW = (80, 95, 130, 200, 260, 320)


@njit(cache=True)
def _throat(src, form, bw, sr):
    """Resonances in a row, each following its own curve."""
    n, m = len(src), form.shape[1]
    y1, y2 = np.zeros(m), np.zeros(m)
    out = np.empty(n)
    for k in range(n):
        x = src[k]
        for j in range(m):
            r = np.exp(-np.pi * bw[j] / sr)
            c = -r * r
            b = 2 * r * np.cos(2 * np.pi * form[k, j] / sr)
            a = 1 - b - c
            y = a * x + b * y1[j] + c * y2[j]
            y2[j], y1[j] = y1[j], y
            x = y
        out[k] = x
    return out


@njit(cache=True)
def _glottis(f0, open_q, sr):
    """Air pulses. The sudden closing is what makes a voice buzz."""
    out = np.empty(len(f0))
    p = 0.0
    for k in range(len(f0)):
        p += f0[k] / sr
        if p >= 1:
            p -= 1
        if p < open_q:
            u = p / open_q
            out[k] = (2 * u - 3 * u * u)           # slope of the pulse u^2 - u^3
        else:
            out[k] = 0.0
    return out


def say(r, vowels, pitch, amp, dur, small=1.3, breath=.12, rough=.012, trill=0.0, trill_hz=26, open_q=.62):
    """vowels: [(time, letter)]. pitch: [(time, Hz)]. amp: [(time, 0 to 1)]. small: how small the head is."""
    n = secs(dur)
    f0 = glide(pitch, dur) * (1 + rough * np.interp(np.arange(n), np.arange(0, n + 200, 200),
                                                   r.standard_normal(n // 200 + 2)[:len(np.arange(0, n + 200, 200))]))
    t = [v[0] for v in vowels]
    form = np.stack([np.interp(tline(dur), t, [VOWEL[v[1]][j] for v in vowels]) for j in range(4)] + [np.full(n, 4400.0), np.full(n, 5400.0)], axis=1) * small
    form = lp(np.concatenate([np.repeat(form[:1], 2000, axis=0), form]), 18, 1)[2000:]
    form[:, 0] = np.maximum(form[:, 0], f0 * 1.02)       # singers open the mouth when the note climbs past it
    g = _glottis(f0, open_q, SR)
    air = hp(white(r, n), 900) * (.35 + .65 * (g < 0)) * breath
    a = lp(np.interp(tline(dur), *zip(*amp)), 60, 1)
    if trill:
        a = a * (1 - trill * (.5 + .5 * np.sin(phase(trill_hz * (1 + .1 * wobble(r, n, 6))))))
    x = _throat((g + air) * a, form, np.array(BW) * small ** .5 * (1.25 if trill else 1.0), SR)
    x = shelf(hp(x, 180), 1500, 9)                       # small heads are bright
    return x / (np.abs(x).max() + 1e-9)
