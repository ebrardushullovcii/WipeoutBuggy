"""Shared tools: filters, envelopes, loudness, limiter and WAV files. Everything is 48 kHz."""
import os, zlib, wave
os.environ.setdefault("NUMBA_CACHE_DIR", os.path.join(os.path.dirname(__file__), "..", "work", "numba"))
import numpy as np
from numba import njit
from scipy import signal
from scipy.ndimage import minimum_filter1d, uniform_filter1d

SR = 48000
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
TAU = 2 * np.pi


def quiet():
    """Low priority, so the Mac stays free for others. Windows has no such call, so nothing changes there."""
    if hasattr(os, "getpriority") and os.getpriority(os.PRIO_PROCESS, 0) < 15:
        os.setpriority(os.PRIO_PROCESS, 0, 15)


def rng(name):
    """The same name always gives the same sound."""
    return np.random.default_rng(zlib.crc32(name.encode()))


def secs(s):
    return int(round(s * SR))


def tline(dur):
    return np.arange(secs(dur)) / SR


def db(x):
    return 10 ** (x / 20)


# ---------------------------------------------------------------- envelopes

def env(points, dur, curve=1.0):
    """Line through (time, value) points. curve > 1 bends every value towards zero."""
    t, v = zip(*points)
    return np.interp(tline(dur), t, v) ** curve


def ad(dur, attack, decay, start=0.0):
    """Smooth attack, then an exponential decay (decay = seconds to fall 60 dB)."""
    t = tline(dur) - start
    a = np.clip(t / max(attack, 1e-5), 0, 1)
    a = np.sin(a * np.pi / 2) ** 2
    return a * np.exp(-6.908 * np.maximum(t - attack, 0) / decay) * (t >= 0)


def glide(points, dur):
    """Pitch line through (time, Hz) points, straight in octaves."""
    t, f = zip(*points)
    return 2 ** np.interp(tline(dur), t, np.log2(f))


def phase(freq):
    return TAU * np.cumsum(freq) / SR


def add(dst, src, at, gain=1.0):
    """Mix src into dst at a time in seconds. Whatever falls outside is cut."""
    i = secs(at)
    a, b = max(i, 0), min(i + len(src), len(dst))
    if b > a:
        dst[a:b] += src[a - i:b - i] * gain
    return dst


def add_wrapped(dst, src, at, gain=1.0):
    """Mix src into a loop: the end runs into the start."""
    n = len(dst)
    i = secs(at) % n
    while len(src):
        k = min(n - i, len(src))
        dst[i:i + k] += src[:k] * gain
        src, i = src[k:], 0
    return dst


# ---------------------------------------------------------------- filters

def lp(x, f, order=2):
    return signal.sosfilt(signal.butter(order, min(f, SR * .49), "low", fs=SR, output="sos"), x, axis=0)


def hp(x, f, order=2):
    return signal.sosfilt(signal.butter(order, f, "high", fs=SR, output="sos"), x, axis=0)


def bp(x, lo, hi, order=2):
    return hp(lp(x, hi, order), lo, order)


def peak_eq(x, f, gain_db, q=1.0):
    a, w = 10 ** (gain_db / 40), TAU * f / SR
    al, c = np.sin(w) / (2 * q), np.cos(w)
    b = np.array([1 + al * a, -2 * c, 1 - al * a])
    d = np.array([1 + al / a, -2 * c, 1 - al / a])
    return signal.lfilter(b / d[0], d / d[0], x, axis=0)


def shelf(x, f, gain_db, high=True):
    """Raise or lower everything above (or below) f."""
    g = db(gain_db)
    part = hp(x, f, 1) if high else lp(x, f, 1)
    return x + (g - 1) * part


@njit(cache=True)
def _svf(x, fc, q, sr):
    lo, ba, hi = np.empty_like(x), np.empty_like(x), np.empty_like(x)
    a = b = 0.0
    for n in range(len(x)):
        g = np.tan(np.pi * min(fc[n], sr * 0.45) / sr)
        k = 1.0 / q[n]
        h = (x[n] - (g + k) * a - b) / (1 + g * (g + k))
        v1 = g * h + a
        a = g * h + v1
        v2 = g * v1 + b
        b = g * v1 + v2
        lo[n], ba[n], hi[n] = v2, v1 * k, h
    return lo, ba, hi


def svf(x, fc, q=0.7):
    """Moving filter. fc and q may be curves. Gives low, band and high."""
    n = len(x)
    f = np.broadcast_to(np.asarray(fc, float), (n,)).copy()
    k = np.broadcast_to(np.asarray(q, float), (n,)).copy()
    return _svf(np.asarray(x, float), f, k, SR)


# ---------------------------------------------------------------- sources

def white(r, n):
    return r.standard_normal(n)


def pink(r, n, slope=-1.0):
    """Noise with a chosen tilt: -1 is pink (-3 dB per octave), -2 is brown."""
    spec = np.fft.rfft(r.standard_normal(n))
    f = np.fft.rfftfreq(n, 1 / SR)
    f[0] = f[1]
    spec *= np.maximum(f, 20) ** (slope / 2)
    x = np.fft.irfft(spec, n)
    return x / np.std(x)


def wobble(r, n, hz, depth=1.0):
    """Slow random curve around 0, for anything that should not sound like a machine."""
    k = max(4, int(n / SR * hz * 2) + 4)
    p = r.standard_normal(k)
    x = np.interp(np.linspace(0, k - 1, max(n // 64, 8)), np.arange(k), p)
    x = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(x)), x)
    return depth * x


@njit(cache=True)
def _modes(out, f, t60, a, ph, glide_amt, glide_t, sr):
    for m in range(len(f)):
        p = ph[m]
        g = np.exp(-6.908 / (t60[m] * sr))
        gg = np.exp(-1.0 / (glide_t * sr))
        e, k = a[m], glide_amt
        for n in range(len(out)):
            out[n] += e * np.sin(p)
            p += 2 * np.pi * f[m] * (1 + k) / sr
            e *= g
            k *= gg
            if e < 1e-6 and e > -1e-6:
                break


def modes(freqs, t60s, amps, dur, contact=0.0004, bend=0.0, bend_t=0.03):
    """A struck object: ringing modes, hit by something that touches it for `contact` seconds.
    A long contact is a soft hit. bend makes the pitch start higher and settle."""
    n = secs(dur)
    f = np.asarray(freqs, float)
    out = np.zeros(n)
    keep = f < 18000
    _modes(out, f[keep], np.broadcast_to(np.asarray(t60s, float), f.shape)[keep].copy(),
           np.broadcast_to(np.asarray(amps, float), f.shape)[keep].copy(), np.zeros(keep.sum()), bend, bend_t, SR)
    w = max(3, secs(contact))
    force = np.hanning(w + 2)[1:-1]
    return signal.fftconvolve(out, force / force.sum())[:n]


def room(r, size=0.35, bright=5000, n_early=9):
    """Impulse response of a small room, or a hillside with a long size. No direct sound in it."""
    n = secs(size * 1.2)
    t = np.arange(n) / SR
    low = lp(r.standard_normal(n), bright * .35) * np.exp(-6.908 * t / size)
    high = hp(lp(r.standard_normal(n), bright), 600) * np.exp(-6.908 * t / (size * .55))
    ir = (low * 1.4 + high) * np.clip(t / .012, 0, 1)
    for _ in range(n_early):
        ir[secs(r.uniform(.004, .05) * min(1.5, size / .35))] += r.choice([-1, 1]) * r.uniform(2, 6)
    ir = hp(ir, 120)
    return ir / np.sqrt(np.sum(ir ** 2))


def verb(x, ir, wet, tail=True):
    y = signal.fftconvolve(x, ir)
    y = y if tail else y[:len(x)]
    y *= wet
    y[:len(x)] += x
    return y


# ---------------------------------------------------------------- measuring

_K1 = ([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, 0.73248077421585])
_K2 = ([1, -2, 1], [1, -1.99004745483398, 0.99007225036621])


def k_weight(x):
    return signal.lfilter(*_K2, signal.lfilter(*_K1, x, axis=0), axis=0)


def _power(x):
    y = k_weight(x) ** 2
    return y.sum(axis=1) if y.ndim == 2 else y


def momentary(x):
    """Loudest 400 ms in LUFS (ITU BS.1770). Sounds shorter than that are padded with silence."""
    w = secs(.4)
    p = np.pad(_power(np.pad(x, [(0, w)] + [(0, 0)] * (x.ndim - 1))), (w, 0))
    c = np.cumsum(p)
    m = (c[w:] - c[:-w]).max() / w
    return -0.691 + 10 * np.log10(m + 1e-12)


def integrated(x):
    """Loudness of a whole track in LUFS, with the standard gates."""
    w, h = secs(.4), secs(.1)
    if len(x) < w:
        return momentary(x)
    c = np.concatenate([[0], np.cumsum(_power(x))])
    s = np.arange(0, len(x) - w + 1, h)
    z = (c[s + w] - c[s]) / w
    l = -0.691 + 10 * np.log10(z + 1e-12)
    z = z[l > -70]
    if not len(z):
        return -99.0
    gate = -0.691 + 10 * np.log10(z.mean()) - 10
    z = z[-0.691 + 10 * np.log10(z) > gate]
    return -0.691 + 10 * np.log10(z.mean())


def true_peak(x):
    """Highest peak between the samples, in dBFS."""
    up = signal.resample_poly(x, 4, 1, axis=0)
    return 20 * np.log10(max(np.abs(up).max(), np.abs(x).max()) + 1e-12)


# ---------------------------------------------------------------- finishing

def limit(x, ceiling_db=-1.5, look=0.003, release=0.06, wrap=False):
    """Turns the loudest moments down smoothly instead of cutting them off."""
    c = db(ceiling_db)
    pad = secs(.5) if wrap else 0
    y = np.concatenate([x[-pad:], x, x[:pad]]) if wrap else x
    a = np.abs(signal.resample_poly(y, 4, 1, axis=0))
    if a.ndim == 2:
        a = a.max(axis=1)
    a = a[:len(y) * 4].reshape(-1, 4).max(axis=1)
    if a.max() <= c:
        return x
    g = np.minimum(1, c / np.maximum(a, 1e-9))
    w = secs(look)
    g = minimum_filter1d(g, 2 * w + 1)
    k = np.exp(-1 / (release * SR))
    g = _release(g, k)
    g = uniform_filter1d(g, w)
    y = y * (g[:, None] if y.ndim == 2 else g)
    return y[pad:-pad] if wrap else y


@njit(cache=True)
def _release(g, k):
    e = 1.0
    out = np.empty_like(g)
    for n in range(len(g)):
        e = g[n] if g[n] < e else 1 - (1 - e) * k
        e = min(e, g[n])
        out[n] = e
    return out


def trim(x, floor_db=-39, tail_db=-62):
    """No silence at the start, no dead air at the end."""
    a = np.abs(x).max(axis=1) if x.ndim == 2 else np.abs(x)
    pk = a.max()
    first = np.argmax(a > pk * db(floor_db))
    smooth = np.sqrt(np.maximum(uniform_filter1d(a ** 2, secs(.01)), 0))
    last = len(a) - np.argmax(smooth[::-1] > pk * db(tail_db))
    return x[max(first - secs(.0005), 0):last]


def finish(x, lufs, low=30, fade=0.02, ceiling=-1.5, loop=False, keep=False):
    """Clean, trim and set the loudness of an effect."""
    if loop:
        x = x - x.mean()
    else:
        k = secs(.012)
        x = np.concatenate([x[:-k], x[-k:] * np.linspace(1, 0, k)])       # nothing may stop with a click
        x = hp(np.pad(x, (0, secs(.05))), low)
        if not keep:
            x = trim(x)
        n = secs(.0006)
        x[:n] *= np.linspace(0, 1, n)
        m = min(secs(fade), len(x) // 3)
        x[-m:] *= np.cos(np.linspace(0, np.pi / 2, m)) ** 2
    meter = integrated if loop else momentary
    for _ in range(4):
        x = x * db(lufs - meter(x))
        x = limit(x, ceiling, wrap=loop)
    return x


def loop_of(make, dur, fade=1.0):
    """Turns any steady sound into a loop by crossfading its overlap (equal power)."""
    n, m = secs(dur), secs(fade)
    x = make(dur + fade)[:n + m]
    ramp = np.sin(np.linspace(0, np.pi / 2, m))
    out = x[:n].copy()
    out[:m] = x[:m] * ramp + x[n:n + m] * ramp[::-1]
    return out


def loop_filter(x, fn):
    """Runs a filter over a loop as if it had been playing forever."""
    n = len(x)
    pre = min(n, secs(3))
    return fn(np.concatenate([x[-pre:], x]))[pre:]


# ---------------------------------------------------------------- files

def save(path, x):
    path = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    r = np.random.default_rng(1)
    d = (r.random(x.shape) - r.random(x.shape)) / 32768
    y = np.clip(np.round((x + d) * 32767), -32768, 32767).astype("<i2")
    if x.ndim == 1:                       # dither must not hide digital silence at the very ends
        y[0] = 0 if abs(x[0]) < 1e-4 else y[0]
    with wave.open(path, "wb") as f:
        f.setnchannels(1 if x.ndim == 1 else x.shape[1])
        f.setsampwidth(2)
        f.setframerate(SR)
        f.writeframes(y.tobytes())


def load(path):
    with wave.open(os.path.join(ROOT, path), "rb") as f:
        assert f.getframerate() == SR and f.getsampwidth() == 2
        x = np.frombuffer(f.readframes(f.getnframes()), "<i2").astype(float) / 32768
        return x.reshape(-1, f.getnchannels()) if f.getnchannels() > 1 else x
