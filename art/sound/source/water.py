"""Water from physics: every bubble that closes rings like a tiny bell (Minnaert), and its pitch rises as it
comes up. Thousands of them make a stream, a few big ones make a plop. Foam is noise broken up into fizz."""
import numpy as np
from numba import njit
from core import *


@njit(cache=True)
def _bubbles(out, at, rad, amp, rise, sr):
    for i in range(len(at)):
        r = rad[i]
        f = 3.0 / r                                  # Hz, radius in metres
        d = 0.13 / r + 0.0072 * r ** -1.5            # damping per second
        s = rise[i] * d
        p, a = 0.0, amp[i]
        n0 = at[i]
        life = int(min(6.9 / d, 0.5) * sr)
        att = int(max(sr / f * 0.5, 8))
        for k in range(life):
            n = n0 + k
            if n >= len(out):
                break
            t = k / sr
            g = a * np.exp(-d * t)
            if k < att:
                g *= k / att
            out[n] += g * np.sin(p)
            p += 2 * np.pi * f * (1 + s * t) / sr


def bubbles(r, dur, rate, lo=.0008, hi=.006, tilt=2.1, rise=.1, loud=.75):
    """rate: bubbles per second (number or curve). lo and hi: radius in metres (3 mm rings at 1 kHz).
    tilt: how much rarer big bubbles are than small ones."""
    n = secs(dur)
    lo = lo * .55
    rate = np.broadcast_to(np.asarray(rate, float), (n,)) * 4.5
    c = np.cumsum(rate) / SR
    k = r.poisson(c[-1])
    at = np.searchsorted(c, np.sort(r.uniform(0, c[-1], k)))
    u = r.random(k)
    e = 1 - tilt
    rad = (lo ** e + u * (hi ** e - lo ** e)) ** (1 / e)
    amp = .55 * (rad / hi) ** loud * r.random(k) ** 2 * r.choice([-1, 1], k)
    amp *= (.25 + .75 * rate[np.minimum(at, n - 1)] / (rate.max() + 1e-9))      # fewer bubbles are also quieter ones
    out = np.zeros(n)
    _bubbles(out, at.astype(np.int64), rad, amp, r.uniform(0, 2 * rise, k), SR)
    return out


def foam(r, n, grain=90, depth=.8, slope=-.6):
    """Hiss that fizzes. Plain noise sounds like a radio, foam comes in small uneven bursts."""
    x = pink(r, n, slope)
    g = lp(np.abs(r.standard_normal(n + secs(.1))) ** 3, grain)[secs(.1):]
    g = g / g.mean()
    s = lp(np.abs(r.standard_normal(n + secs(.4))), 7)[secs(.4):]
    s = np.clip(1 + 5 * (s / s.mean() - 1), .3, 2)
    return x * ((1 - depth) + depth * g) * s


def plop(r, f=320, dur=.22, rise=1.9):
    """The hole behind something that falls into water snaps shut: one big rising bubble."""
    t = tline(dur)
    fr = f * (1 + (rise - 1) * np.clip(t / dur, 0, 1) ** 1.3)
    e = ad(dur, .006, dur * .95)
    return (np.sin(phase(fr)) + .25 * np.sin(2 * phase(fr))) * e


def splash(r, size=1.0, dur=.8, bright=1.0, body=1.0, drops=1.0):
    """Slap, plop, a crown of drops, then fizz. size 1 is one surfer, 3 is a cannon blast."""
    n = secs(dur)
    s = size ** .5
    slap = bp(white(r, n), 260 / s, 2600 * bright / s ** .5) * ad(dur, .0025 * s, .11 * s)
    low = lp(white(r, n), 230 / s) * ad(dur, .006 * s, .2 * s) * 2.4
    sheet = svf(foam(r, n), glide([(0, 3800 * bright), (dur, 1100)], dur), .6)[0]
    sheet = hp(sheet, 350 / s) * ad(dur, .02 * s, .62 * dur * 1.2)
    crown = bubbles(r, dur, 1500 * s * env([(0, 0), (.03 * s, .25), (.1 * s, 1), (dur * .5, .35), (dur, 0)], dur),
                    .0009, .0042 * s)
    crown *= np.exp(-tline(dur) / (dur * .34))
    out = slap * 1.25 + low * .35 * body + sheet * .85 + crown * 1.3 * drops
    for _ in range(int(round(1 + size))):
        add(out, plop(r, r.uniform(240, 420) / s, r.uniform(.12, .22) * s, r.uniform(1.5, 2.2)),
            r.uniform(.015, .07) * s, .5 * body * r.uniform(.6, 1))
    return out


def surge(r, dur, swell, top=1500, bottom=350, deep=.6, fizz=.5, gurgle=.5):
    """A wave running past. swell is a curve from 0 to 1: it opens the filter as well as the volume."""
    n = secs(dur)
    s = np.asarray(swell)
    body = svf(pink(r, n, -1.1), bottom + (top - bottom) * s ** 1.4, .55)[0] * s
    under = lp(white(r, n), 170) * s ** 1.5 * 3.0
    hiss = hp(foam(r, n, 70, .85, -.7), 900) * np.roll(s, secs(.05 * dur)) ** 1.8
    gl = bubbles(r, dur, 900 * s + 25, .0011, .006)
    return body + deep * under + fizz * hiss * .5 + gurgle * gl * 1.6
