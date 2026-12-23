"""The band. Strings are simulated as waves running along a string, the spring reverb as real springs that
smear high notes, drums as ringing skins plus wires. Nothing is sampled."""
import functools, zlib
import numpy as np
from numba import njit
from core import *


def hz(m):
    return 440 * 2 ** ((np.asarray(m, float) - 69) / 12)


NOTE = {"c": 0, "d": 2, "e": 4, "f": 5, "g": 7, "a": 9, "b": 11}


def midi(s):
    """'e4', 'f#4', 'bb3' to a note number."""
    n = NOTE[s[0]]
    k = 1
    while s[k] in "#b":
        n += 1 if s[k] == "#" else -1
        k += 1
    return n + 12 * (int(s[k:]) + 1)


# ---------------------------------------------------------------- strings

@njit(cache=True)
def _string(freq, exc, d, t60, pickup, sr):
    size = 4096
    buf = np.zeros(size)
    out = np.empty(len(freq))
    s = 0.0
    for n in range(len(freq)):
        f = freq[n]
        k = d[n]
        L = sr / f - k / (1 - k)
        i = int(L) - 1
        x = L - i                                    # between 1 and 2: the safest place to read
        a, b, c, e = buf[(n - i) % size], buf[(n - i - 1) % size], buf[(n - i - 2) % size], buf[(n - i - 3) % size]
        y = (-(x - 1) * (x - 2) * (x - 3) / 6 * a + x * (x - 2) * (x - 3) / 2 * b
             - x * (x - 1) * (x - 3) / 2 * c + x * (x - 1) * (x - 2) / 6 * e)
        s = (1 - k) * y + k * s
        v = s * 10 ** (-3 / (f * t60[n])) + exc[n]
        buf[n % size] = v
        p = pickup * L
        j = int(p)
        q = p - j
        out[n] = v - ((1 - q) * buf[(n - j) % size] + q * buf[(n - j - 1) % size])
    return out


def string(notes, dur, soft=.35, ring=3.0, damp=.22, pick=.13, pickup=.18, noise=.12, seed=0, start=0.0):
    """One string played by one finger. Each note is a dict:
    t, dur (seconds), n (midi), v (0 to 1), and optionally slide (semitones it comes from), slide_t,
    vib (semitones), mute (0 to 1, palm on the string), ring, bend=[(seconds, semitones)...].
    soft: width of the pick's push in ms. start: time of the first sample."""
    n = secs(dur)
    f = np.full(n, 110.0)
    ex = np.zeros(n + 4000)
    dd = np.full(n, damp)
    tt = np.full(n, .05)
    notes = sorted(notes, key=lambda e: e["t"])
    for k, e in enumerate(notes):
        a = secs(e["t"] - start)
        nxt = secs(notes[k + 1]["t"] - start) if k + 1 < len(notes) else n
        b = min(a + secs(e["dur"]), nxt, n)
        if a < 0 or a >= n:
            continue
        m = min(max(nxt, b), n)
        t = np.arange(m - a) / SR
        off = np.zeros(m - a)
        if e.get("slide"):
            off += e["slide"] * (1 - np.clip(t / e.get("slide_t", .07), 0, 1)) ** 1.5
        if e.get("bend"):
            off += np.interp(t, *zip(*e["bend"]))
        if e.get("vib"):
            off += e["vib"] * np.sin(TAU * 5.6 * t) * np.clip((t - .12) / .25, 0, 1)
        f[a:m] = hz(e["n"] + off)
        mute = e.get("mute", 0)
        tt[a:b] = e.get("ring", ring) * (1 - mute) ** 3 + .09 * mute
        dd[a:b] = damp + (.62 - damp) * mute
        tt[b:m] = .07
        dd[b:m] = .5
        if e.get("tie"):
            continue
        q = np.random.default_rng((seed * 7919 + int(e.get("id", k)) * 104729) % 2 ** 32)
        v = e.get("v", .8) * q.uniform(.93, 1.05)
        w = max(4, int(SR * soft / 1000 * (1.45 - .6 * v) * q.uniform(.9, 1.12)))
        push = np.hanning(w + 2)[1:-1]
        push = push / push.sum() * 6
        push = push + noise * q.standard_normal(w) * np.hanning(w + 2)[1:-1]
        back = int(pick * SR / f[a] * q.uniform(.9, 1.1))
        ex[a:a + w] += push * v
        ex[a + back:a + back + w] -= push * v
    return _string(f, ex[:n], dd, tt, pickup, SR)


def amp(x, drive=1.4, bright=3.0, cab=5200):
    """A clean tube amp turned up a little: pickup ring, soft clipping, speaker."""
    x = hp(x, 85)
    x = peak_eq(x, 3100, bright, 1.3)
    ref = np.sqrt(np.mean(np.sort(x ** 2)[-len(x) // 10:])) + 1e-9
    x = x / ref * .32
    up = signal.resample_poly(x, 2, 1)
    up = np.tanh(drive * up + .18) - np.tanh(.18)
    x = signal.resample_poly(up, 1, 2)[:len(x)]
    x = peak_eq(x, 480, -2.5, .8)
    return hp(lp(peak_eq(x, 2300, 2.0, 1.0), cab, 3), 70)


@njit(cache=True)
def _chain(x, a, k, m):
    for _ in range(m):
        xb, yb = np.zeros(k), np.zeros(k)
        for n in range(len(x)):
            i = n % k
            y = a * x[n] + xb[i] - a * yb[i]
            xb[i], yb[i] = x[n], y
            x[n] = y
    return x


@functools.lru_cache(None)
def spring(seed=0, decay=2.0):
    """A spring tank. Low notes run through the wire faster than high ones, which gives the wet 'drip'."""
    r = rng(f"spring{seed}")
    n = secs(2.4)
    out = np.zeros(n)
    for _ in range(3):
        trip = r.uniform(.031, .043)
        g = 10 ** (-3 * 2 * trip / decay)
        a = r.uniform(.58, .66)
        x = np.zeros(n)
        x[secs(trip * .5)] = 1
        sign = 1
        for e in range(int(2.2 / (2 * trip))):
            x = _chain(x, a, 5, 60 if e == 0 else 45)
            out += sign * x
            y = np.zeros(n)
            y[secs(2 * trip):] = x[:-secs(2 * trip)]
            x = lp(y, 4300, 1) * g
            sign = -sign
    out = bp(out, 180, 4600)
    out[-secs(.3):] *= np.linspace(1, 0, secs(.3)) ** 2
    return out / np.sqrt(np.sum(out ** 2))


@functools.lru_cache(None)
def hall(name="room", size=.45, bright=6500):
    return np.stack([room(rng(name + s), size, bright) for s in "lr"], axis=1)


def place(x, pan=0.0, wet=0.0, ir=None, gain=1.0):
    """Mono to stereo at a position (-1 left, 1 right), with a stereo reverb around it."""
    a = (pan + 1) * np.pi / 4
    y = np.stack([x * np.cos(a), x * np.sin(a)], axis=1)
    if wet:
        y = y + wet * np.stack([signal.fftconvolve(x, ir[:, c])[:len(x)] for c in range(2)], axis=1)
    return y * gain


def springs(decay=2.0):
    return np.stack([spring(1, decay), spring(2, decay)], axis=1)


# ---------------------------------------------------------------- drums

def _v(name, i):
    return rng(f"{name}{i % 6}")


@functools.lru_cache(None)
def kick(i=0, v=1.0):
    r = _v("kick", i)
    t = tline(.42)
    f = 51 + 75 * np.exp(-t / .018) + 26 * np.exp(-t / .07)
    x = np.sin(phase(f)) * np.exp(-t / .10) * np.clip(t / .0015, 0, 1)
    x += .30 * lp(white(r, len(t)), 2800) * np.exp(-t / .006)
    return np.tanh(1.5 * x * v) * .8


@functools.lru_cache(None)
def snare(i=0, v=1.0):
    r = _v("snare", i)
    n = secs(.38)
    t = tline(.38)
    skin = modes([182 * r.uniform(.99, 1.01), 287, 331, 455, 520], [.20, .14, .13, .09, .08], [1, .5, .5, .3, .22], .38, .0009, .12, .02)
    wires = bp(white(r, n), 1300, 8200, 1) * (np.exp(-t / .055) * .8 + np.exp(-t / .012) * .7)
    return (.62 * skin + (.30 + .16 * v) * wires) * v


def tom(note=0, i=0, v=1.0):
    r = _v("tom", i + int(note))
    f = 98 * 2 ** (note / 12)
    x = modes(f * np.array([1, 1.59, 2.14, 2.30, 2.65, 2.92]), [.5, .3, .22, .18, .14, .12],
              [1, .42, .22, .16, .12, .1], .6, .0011, .22, .03)
    x += .22 * lp(white(r, len(x)), 3500) * np.exp(-tline(.6) / .009)
    return x * v * .75


@functools.lru_cache(None)
def _plate(name, count, lo, hi, dur, t60):
    r = rng(name)
    f = lo * (hi / lo) ** r.random(count)
    x = modes(f, t60 * r.uniform(.5, 1.3, count) * (lo / f) ** .35, r.uniform(.3, 1, count), dur, .00006)
    return x / np.abs(x).max()


def hat(i=0, v=1.0, open_=0.0):
    r = _v("hat", i)
    dur = .07 + .3 * open_
    n = secs(dur)
    t = tline(dur)
    x = _plate(f"hat{i % 4}", 130, 3200, 14500, .4, .5)[:n] * .6 + .16 * hp(white(r, n), 6500)
    return hp(x, 4200) * np.exp(-t / (.016 + .12 * open_)) * v * .55


def ride(i=0, v=1.0, bell=0.0):
    x = _plate(f"ride{i % 3}", 170, 420, 12500, 1.1, 1.5)
    t = tline(1.1)
    ping = modes([523, 1180, 2140, 3260, 4480], [.7, .6, .5, .35, .3], [.5, .8, .7, .5, .3], 1.1, .0001)
    return hp(x * .5 * np.exp(-t / .33) + ping * (.05 + .16 * bell), 500) * v * .4


@functools.lru_cache(None)
def crash(i=0, v=1.0):
    x = _plate(f"crash{i % 2}", 420, 330, 13000, 2.2, 2.6)
    r = _v("crash", i)
    t = tline(2.2)
    e = np.exp(-t / .55) * np.clip(t / .004, 0, 1)
    return hp(x + .16 * bp(white(r, len(t)), 2500, 11000, 1) * np.exp(-t / .22), 300) * e * v * .7


def clap(i=0, v=1.0, people=5):
    """A few people clapping almost together."""
    r = _v("clap", i)
    n = secs(.2)
    out = np.zeros(n)
    for _ in range(people):
        d = r.uniform(.05, .09)
        c = r.uniform(950, 1900)
        t = tline(d)
        one = svf(white(r, len(t)), c, 2.2)[1] * np.exp(-t / r.uniform(.006, .012)) + \
            .10 * bp(white(r, len(t)), 2200, 7000) * np.exp(-t / .003)
        add(out, one, abs(r.normal(0, .009)), r.uniform(.6, 1))
    return out * v * .55


def shaker(i=0, v=1.0, dur=.09):
    r = _v("shake", i)
    x = bp(white(r, secs(dur)), 4200, 10500, 2)
    g = np.abs(lp(white(r, len(x)), 700))
    return x * g / (g.mean() + 1e-9) * np.sin(np.linspace(0, np.pi, len(x))) ** 1.6 * v * .32


def tambourine(i=0, v=1.0):
    r = _v("tamb", i)
    out = np.zeros(secs(.22))
    for _ in range(9):
        f = r.uniform(4200, 10500, 5)
        add(out, modes(f, r.uniform(.05, .16, 5), r.uniform(.3, 1, 5), .2, .0001), abs(r.normal(0, .011)), .16)
    return out * v


def rim(i=0, v=1.0):
    return modes([495, 1130, 1720, 2550], [.06, .045, .035, .03], [.6, 1, .6, .35], .1, .0003) * v * .5


# ---------------------------------------------------------------- keys and mallets

def vibes(n, dur=1.6, v=.8, motor=5.3, t0=0.0):
    """Vibraphone: metal bars tuned to 1 : 4 : 10 with a slowly spinning fan."""
    f = float(hz(n))
    x = modes([f, 4 * f, 10 * f], [2.2, .7, .18], [1, .20 * v, .07 * v], dur, .0012)
    t = tline(dur) + t0
    x = x * (1 - .22 * (.5 + .5 * np.sin(TAU * motor * t)))
    x[-secs(.08):] *= np.linspace(1, 0, secs(.08))
    return x * v * .5


def marimba(n, dur=.5, v=.8):
    f = float(hz(n))
    x = modes([f, 3.95 * f, 9.2 * f], [.42 * (440 / f) ** .3, .11, .05], [1, .28 * v, .10 * v], dur, .0009)
    return x * v * .6


def organ(n, dur, v=.8, vib=.12, rate=6.2):
    """Cheap sixties combo organ: hollow reeds with a nervous vibrato."""
    t = tline(dur + .03)
    ph = phase(hz(n) * 2 ** (vib * np.sin(TAU * rate * t) / 12))
    x = sum(a * np.sin(k * ph) for k, a in ((1, 1), (2, .55), (3, .5), (4, .28), (5, .2), (6, .16), (8, .12), (10, .05)) if hz(n) * k < 14000)
    e = np.clip(t / .006, 0, 1) * np.clip((dur + .03 - t) / .03, 0, 1)
    return x * e * v * .22


def conch(points, dur, v=1.0, seed=0):
    """A conch shell horn: soft at first, brassy when blown hard, with some spit in it."""
    r = rng(f"conch{seed}")
    f = glide(points, dur) * 2 ** (wobble(r, secs(dur), 5, .10) / 12)
    ph = phase(f)
    e = env([(0, 0), (.06, .55), (dur * .55, 1), (dur - .16, .85), (dur, 0)], dur)
    x = sum(np.sin(k * ph + k) * e ** (.8 + .42 * k) / k ** .75 for k in range(1, 15))
    x = peak_eq(x, 720, 6, 1.6)
    air = svf(white(r, len(x)), f * 2, 3)[1] * e * .10
    return lp(x + air, 4200, 1) * v * .3


# ---------------------------------------------------------------- playing in time

class Song:
    """A loop with a tempo. Everything in its last bars is also played before the start,
    so reverb and ringing strings are already there when the loop comes around."""

    def __init__(self, name, bpm, bars, pre_bars=3, loop=True, tail=0.0):
        self.name, self.beat = name, 60 / bpm
        self.beats = bars * 4
        self.loop = loop
        self.pre = pre_bars * 4 if loop else 0
        self.n = secs(self.beats * self.beat)
        self.dur = (self.beats + self.pre) * self.beat + (.05 if loop else tail)
        self.start = -self.pre * self.beat
        self.len = secs(self.dur)

    def times(self, events):
        """events: dicts with b (beat). Adds the time, a stable id, tiny human timing and the run-up."""
        out = []
        for k, e in enumerate(events):
            human = np.random.default_rng(zlib.crc32(f"{self.name}{k}{e['b']}".encode())).normal(0, .0028)
            for shift in ((0, -self.beats, self.beats) if self.loop else (0,)):
                b = e["b"] + shift
                if b < -self.pre or b > self.beats or (b == self.beats and not self.loop):
                    continue                          # the next round's first beat may come a hair early
                t = max(b * self.beat + human + e.get("late", 0), self.start)
                out.append({**e, "t": t, "id": k})
        return sorted(out, key=lambda e: e["t"])

    def strings(self, events, **kw):
        ev = [{**e, "dur": e.get("len", .5) * self.beat} for e in self.times(events)]
        return string(ev, self.dur, start=self.start, seed=zlib.crc32(self.name.encode()) % 9973, **kw)

    def hits(self, events, play):
        """play(event) returns the sound of one hit."""
        out = np.zeros(self.len)
        for e in self.times(events):
            add(out, play(e), e["t"] - self.start)
        return out

    def cut(self, y):
        """Drops the run-up."""
        if not self.loop:
            return y
        a = secs(self.pre * self.beat)
        return y[a:a + self.n]


def tune(text, step=.5, at=0.0, v=.8, **more):
    """Notes from text, one token per step: a note name, '-' to hold, '.' for silence, '|' is only for reading.
    A '!' after a note is an accent, '~' vibrato, '/' slides up into it, '*' mutes with the palm."""
    out, b = [], at
    for w in text.split():
        if w == "|":
            continue
        if w == "-":
            out[-1]["len"] += step
        elif w != ".":
            name = w.rstrip("!~/*")
            marks = w[len(name):]
            e = dict(b=b, n=midi(name), v=v * (1.2 if "!" in marks else 1), len=step * .97, **more)
            if "~" in marks:
                e["vib"] = .22
            if "/" in marks:
                e["slide"], e["slide_t"] = -2, .09
            if "*" in marks:
                e["mute"] = .55
            out.append(e)
        b += step
    return out


def grid(text, step=.25, at=0.0, bars=1, **more):
    """Drum hits from text: digits 1 to 9 are strength, anything else is a rest. Repeats for `bars` bars."""
    text = text.replace(" ", "").replace("|", "")
    out = []
    span = len(text) * step
    k = 0
    while k * span < bars * 4 - 1e-9:
        for i, c in enumerate(text):
            if c.isdigit() and c != "0" and k * span + i * step < bars * 4:
                out.append(dict(b=at + k * span + i * step, v=int(c) / 9, **more))
        k += 1
    return out


SHAPES = {   # six strings, low to high, None is not played
    "em": (40, 47, 52, 55, 59, 64), "e": (40, 47, 52, 56, 59, 64), "g": (43, 47, 50, 55, 59, 67),
    "d": (None, None, 50, 57, 62, 66), "c": (None, 48, 52, 55, 60, 64), "am": (None, 45, 52, 57, 60, 64),
    "a": (None, 45, 52, 57, 61, 64), "b7": (None, 47, 51, 57, 59, 66), "f": (41, 48, 53, 57, 60, 65),
    "bm": (None, 47, 54, 59, 62, 66), "dm": (None, None, 50, 57, 62, 65), "e7": (40, 47, 50, 56, 59, 64),
    "gmaj7": (43, 47, 50, 55, 59, 66), "cmaj7": (None, 48, 52, 55, 59, 64), "em7": (40, 47, 50, 55, 59, 64),
    "am7": (None, 45, 52, 55, 60, 64), "d6": (None, None, 50, 57, 59, 66), "d7": (None, None, 50, 57, 60, 66),
    "f#m": (42, 49, 54, 57, 61, 66), "c#m": (None, 49, 56, 61, 64, 68), "b": (None, 47, 54, 59, 63, 66),
}


def strum(chord, b, length=.4, v=.7, up=False, gap=.011, pick=(0, 6), **more):
    """One stroke across the strings. Returns events per string."""
    s = [(k, n) for k, n in enumerate(SHAPES[chord]) if n is not None and pick[0] <= k < pick[1]]
    s = s[::-1] if up else s
    return [dict(b=b, n=n, v=v * (1 - .05 * k), len=length, late=k * gap, on=i, **more) for k, (i, n) in enumerate(s)]


def chords(song, events, **kw):
    """Six strings played together."""
    out = np.zeros(song.len)
    for i in range(6):
        ev = [e for e in events if e["on"] == i]
        if ev:
            out += song.strings(ev, **kw)
    return out
