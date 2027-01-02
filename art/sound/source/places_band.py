"""The band of the five newer maps: more instruments, and the frame every piece shares.

Every piece keeps to what the first three maps do, so the game plays it with the same rules: 160 beats a minute, 48 bars, 72.0 s, the notes
of E minor or G major, five layers. Nothing is sampled, and every melody was written for this game."""
import functools
from music import *
import band
from dam import timpani

band.SHAPES.update({"cmaj7": (None, 48, 52, 55, 59, 64), "g6": (43, 47, 50, 55, 59, 64), "a7": (None, 45, 52, 55, 61, 64)})
ROOT = {**ROOTS, "gmaj7": "g2", "g6": "g2", "cmaj7": "c2", "am7": "a1", "em7": "e2", "d6": "d2", "a7": "a1"}
GAIN = (-25.0, -23.0, -23.5, -25.5, -24.0)                         # the same as on the first three maps
NAMES = ("1_groove", "2_drive", "3_tune", "4_wild", "5_boss")
REST = ". . . . . . . ."


def root(c):
    """The root of a chord, never below the lowest string of a guitar."""
    m = midi(ROOT[c])
    return m if m >= 40 else m + 12


def top(c, k=3):
    return [x for x in band.SHAPES[c] if x][-k:]


class Piece:
    """form: letters, eight bars each. chords and tune: text for each letter. A letter with two tunes ends differently the second time."""

    def __init__(self, name, form, chords, tune_):
        self.name, self.form, self.ch, self.text = name, form.split(), {l: c.split() for l, c in chords.items()}, tune_
        for l in self.ch:                                           # eight bars of eight steps each, or the band falls apart
            assert len(self.ch[l]) == 8, (name, l)
            for t in tune_[l]:
                b = [len(q.split()) for q in t.replace("\n", "|").split("|") if q.strip()]
                assert b == [8] * 8, (name, l, b)
        assert len(self.form) == 6
        self.s = Song(name, 160, 48)
        self.ir, self.sp = STEREO_ROOM(), springs()

    def over(self, part):
        """part(letter, first beat, how often this letter came before)"""
        out, seen = [], {}
        for k, l in enumerate(self.form):
            out += part(l, k * 32, seen.get(l, 0))
            seen[l] = seen.get(l, 0) + 1
        return out

    def bars(self, part):
        """part(letter, bar in the section, chord, first beat)"""
        return self.over(lambda l, at, n: [e for k, c in enumerate(self.ch[l]) for e in part(l, k, c, at + 4 * k)])

    def lead(self, *letters, up=0, v=.85):
        ev = self.over(lambda l, at, n: tune(self.text[l][min(n % 2, len(self.text[l]) - 1)], at=at, v=v) if not letters or l in letters else [])
        return [{**e, "n": e["n"] + up} for e in ev]

    def hold(self, l, k):
        """In these bars the band stops, and somebody else has the word."""
        return l == "C" and self.text["C"][0].replace("\n", "|").split("|")[k].split() == REST.split()

    def bass(self, line, gain=1.7, stop=((0, 0, .9, .25), (3, 0, .5, .5), (6, 0, .9, .3))):
        ev = self.bars(lambda l, k, c, o: [] if self.hold(l, k) else bassline(ROOT[c], stop if l == "C" and k < 4 else line, o))
        return place(bass(self.s, ev), 0, gain=gain)

    def play(self, ev, how, pan=0.0, wet=0.0, ir=None, gain=1.0):
        return place(self.s.hits(ev, how), pan, wet, self.ir if ir is None else ir, gain)

    def tuned(self, ev, how, *a, **k):
        """how(note, seconds, strength, number)"""
        return self.play(ev, lambda e: how(e["n"], e["len"] * self.s.beat, e["v"], e["id"]), *a, **k)

    def kit(self, ev):
        return kit(self.s, ev, self.ir, SEATS)

    def ringing(self, hits, pan=.55, gain=.42, drive=1.5):
        """hits: (beat, length, strength)"""
        ev = self.bars(lambda l, k, c, o: [] if self.hold(l, k) else strum(c, o, 1.6, .85) if l == "C" and k < 4 else [e for q, d, v in hits for e in strum(c, o + q, d, v, up=q % 1 > 0)])
        return place(amp(chords(self.s, ev, soft=.3, ring=2.1), drive), pan, .55, self.sp, gain)

    def guitar(self, ev, pan=-.12, gain=1.0, **k):
        return place(amp(self.s.strings(sorted(ev, key=lambda e: e["b"]), **{**dict(soft=.34, ring=3.2, damp=.26, pick=.13, pickup=.17), **k}), 1.6, 1.4, 4300), pan, .8, self.sp, gain)

    def picking(self, pan=.4, gain=.75, up=12):
        """The tune in sixteenths, an octave up where there's room."""
        ev = [dict(b=e["b"] + q * .25, n=e["n"] + (up if e["n"] + up <= 88 else 0), len=.25, v=.78 if q % 2 == 0 else .6) for e in self.lead() for q in range(max(1, int(round(e["len"] / .97 * 4))))]
        return place(amp(self.s.strings(ev, soft=.3, ring=2.0, damp=.26, pick=.11), 1.5, 1.0, 4300), pan, .6, self.sp, gain)

    def rolls(self, crash=True):
        ev = self.over(lambda l, at, n: [dict(b=at, on="crash", v=.9), dict(b=at + 16, on="crash", v=.8)] if crash else [])
        ev += self.bars(lambda l, k, c, o: [dict(b=o + q * .25, on="tom", m=(0, 0, 0, 5, 0, 0, 5, 0, 0, 2, 7, 7, 9, 9, 5, 2)[q], v=.42 + .3 * (q % 4 == 0)) for q in range(16)] if k % 4 == 3 or (l == "B" and k % 2) else [])
        return self.kit(ev)

    def fill(self, o):
        return [dict(b=o + 2 + q * .25, on="tom" if q > 1 else "snare", m=(9, 9, 9, 7, 5, 2, 0, -3)[q], v=.55 + .05 * q) for q in range(8)]

    # ---- what every boss brings along: low horns that follow the chords, a trembling low guitar and giant drums
    def boss(self, blow, steps, thump, kettle=False, low=True, wide=None):
        """blow(note, seconds, strength, number). steps: (beat, 0 for the first note of the bar or 1 for the second, length)"""
        out, last = [], 52
        def near(c, want):
            pcs = [x % 12 for x in band.SHAPES[c] if x]
            return min((x for x in range(43, 63) if x % 12 in pcs), key=lambda x: (abs(x - want), x))
        for i, l in enumerate(self.form):
            for k, c in enumerate(self.ch[l]):
                o = 4 * (8 * i + k)
                a = near(c, last + (3 if k % 4 == 1 else -2 if k % 4 == 3 else 0))
                b = near(c, a + (7 if k % 4 == 3 else 4))
                if not self.hold(l, k): out += [dict(b=o + q, n=(a, b)[w], len=d, v=.85) for q, w, d in steps]
                last = min(max(a, 47), 57)
        parts = [self.tuned(out, blow, -.25, .5, wide, 1.3)]
        if low:
            ev = self.bars(lambda l, k, c, o: [] if self.hold(l, k) else [dict(b=o + q * .25, n=root(c), len=.25, v=.9 if q % 4 == 0 else .55, mute=.35) for q in range(16) if q % 4 != 1])
            parts.append(place(amp(self.s.strings(ev, soft=.5, ring=1.6, damp=.34, pick=.2), 1.8, 0, 2600), .45, .45, self.sp, .48))
        def drum(e):
            x = tom(-9, e["id"], e["v"])
            return add(x, .8 * timpani(e["n"], e["id"], e["v"]) if kettle else .6 * tom(-4, e["id"], e["v"]), 0)
        ev = self.bars(lambda l, k, c, o: [] if self.hold(l, k) else [dict(b=o + q, n=root(c), v=v) for q, v in thump] + ([dict(b=o + 3 + q * .25, n=root(c), v=.45 + .12 * q) for q in range(4)] if k % 4 == 3 else []))
        return parts + [self.play(ev, drum, .1, .35, None, .56)]


def tracks(piece, layers, extra=()):
    """The five jobs of a piece. layers: five functions that give the parts of a layer."""
    p = []

    def one(k):
        if not p: p.append(piece())
        return {f"{p[0].name}_{NAMES[k]}": bus(p[0].s, layers[k](p[0]), getattr(p[0], "gain", GAIN)[k])}
    return [lambda k=k: one(k) for k in range(5)]


def register(names):
    """names: name of the piece: (function that makes the Piece, five layers)"""
    TRACKS.clear()
    for n, (piece, layers) in names.items():
        for k, f in enumerate(tracks(piece, layers)): TRACKS[f"{n}_{k + 1}"] = f


def main():
    """Without arguments everything, or: ship_1 corn_b"""
    import time
    from concurrent.futures import ProcessPoolExecutor
    t = time.time()
    todo = [t_ for t_ in TRACKS if not sys.argv[1:] or any(t_.startswith(w) for w in sys.argv[1:])]
    with ProcessPoolExecutor(int(os.environ.get("WORKERS", 2))) as p:
        for q in p.map(make, todo, chunksize=1): print(q, f"{time.time() - t:.0f} s", flush=True)


# ================================================================ instruments

def _fade(x, d=.03):
    m = min(secs(d), len(x))
    x[-m:] *= np.linspace(1, 0, m)
    return x


def rich(ph, f, tilt=1.0, most=16, odd=False):
    """A bright wave made of overtones, none of them too high for the file."""
    f = float(np.max(f))
    return sum(np.sin(k * ph) / k ** tilt for k in range(1, most + 1, 2 if odd else 1) if k * f < 15000)


def held(d, rise=.012, fall=.04):
    t = tline(d + fall)
    return np.sin(np.clip(t / rise, 0, 1) * np.pi / 2) ** 2 * np.clip((d + fall - t) / fall, 0, 1)


# ---- the ship

@functools.lru_cache(None)
def steelpan(n, v=.8, i=0):
    """An oil drum somebody hammered until it could sing. The octave blooms a moment after the stick."""
    t = tline(1.0)
    f = float(hz(n)) * (1 + .003 * np.exp(-t / .03))
    p = phase(f)
    x = np.sin(p) * np.exp(-t / .26) + .75 * np.sin(2.004 * p + .4) * (1 - np.exp(-t / .010)) * np.exp(-t / .22)
    x += .26 * np.sin(3.01 * p) * np.exp(-t / .10) + .20 * v * np.sin(4.03 * p) * np.exp(-t / .07) + .07 * np.sin(5.9 * p) * np.exp(-t / .03)
    x += .10 * lp(white(rng(f"pan{n}{i % 3}"), len(t)), 3000) * np.exp(-t / .004)
    return _fade(x * np.clip(t / .0012, 0, 1), .1) * v * .42


def ship_horn(n, d, v=1.0, i=0):
    """Three hundred metres of ship say hello. Two pipes that almost agree."""
    t = tline(d + .25)
    f = float(hz(n)) * (1 - .05 * np.exp(-t / .05)) * (1 - .04 * np.clip((t - d) / .25, 0, 1))
    e = np.clip(t / .07, 0, 1) * np.clip((d + .25 - t) / .25, 0, 1) ** 1.5
    x = rich(phase(f), f, .75, 22) + .8 * rich(phase(f * 1.4983), f * 1.5, .85, 16) + .5 * rich(phase(f * 1.006), f, .8, 20)
    x = x * (1 + .16 * np.sin(phase(np.full(len(t), 27.0))))
    return lp(peak_eq(x, 420, 5, 1.2), 1500, 1) * e * v * .16


def ship_bell(i=0, v=1.0, n=83):
    f = float(hz(n))
    return modes([f, 2.0 * f, 2.41 * f, 3.02 * f, 4.12 * f, 5.4 * f], [1.5, 1.1, .8, .6, .4, .25], [1, .6, .5, .4, .3, .2], 1.4, .0002) * v * .34


def conga(i=0, v=1.0, high=False, slap=False):
    r = rng(f"conga{i % 7}{high}{slap}")
    f = (262 if high else 196) * r.uniform(.99, 1.01)
    x = modes([f, 1.58 * f, 2.2 * f, 2.9 * f], [.09, .07, .05, .04] if slap else [.26, .13, .08, .05], [.6, 1, .9, .7] if slap else [1, .35, .2, .1], .34, .0005 if slap else .0012, .04, .02)
    return (x + (.6 if slap else .16) * bp(white(r, len(x)), 900, 5200) * np.exp(-tline(.34) / (.012 if slap else .005))) * v * .6


def timbale(i=0, v=1.0, high=False):
    r = rng(f"timbale{i % 5}{high}")
    f = (420 if high else 300) * r.uniform(.99, 1.01)
    return (modes([f, 1.6 * f, 2.14 * f, 2.65 * f, 3.6 * f], [.24, .16, .13, .1, .08], [1, .6, .5, .4, .3], .34, .0004, .05, .02) + .12 * hp(white(r, secs(.34)), 2500) * np.exp(-tline(.34) / .02)) * v * .5


def cowbell(i=0, v=1.0, f=562):
    t = tline(.26)
    x = sum(a * rich(phase(np.full(len(t), f * q)), f * q, 1.1, 9, True) for q, a in ((1, 1), (1.503, .8)))
    return bp(x, 450, 6500, 1) * (np.exp(-t / .02) * .7 + np.exp(-t / .07) * .4) * np.clip(t / .0006, 0, 1) * _fade(np.ones(len(t))) * v * .30


def claves(i=0, v=1.0):
    return modes([2480, 2510, 5100], [.05, .04, .02], [1, .5, .2], .1, .0002) * v * .42


def guiro(i=0, v=1.0, long=True):
    """A stick along a gourd."""
    r = rng(f"guiro{i % 5}{long}")
    d = .24 if long else .07
    out = np.zeros(secs(d + .04))
    k = int(d * 95)
    for q in range(k):
        add(out, modes([2300 * r.uniform(.96, 1.04), 3900, 5600], [.012, .008, .006], [1, .6, .4], .03, .0002), d * (q / k) ** .85 + r.uniform(0, .001), .25 + .75 * q / k)
    return out * v * .34


def bosun(points, d, v=1.0, trill=0.0):
    """The bosun's pipe: a very small whistle with a very high opinion of itself."""
    t = tline(d)
    f = glide(points, d) * (1 + trill * .035 * np.sign(np.sin(TAU * 21 * t)))
    f = lp(np.concatenate([np.full(2000, f[0]), f]), 90, 1)[2000:]
    r = rng(f"bosun{len(points)}")
    e = np.clip(t / .02, 0, 1) * np.clip((d - t) / .04, 0, 1)
    return (np.sin(phase(f)) + .10 * np.sin(2 * phase(f)) + .22 * svf(white(r, len(t)), f, 6)[1]) * e * v * .26


def brass(n, d, v=.8, i=0, mute=False):
    """A trumpet, with or without a rubber plunger in front of it."""
    r = rng(f"brass{i % 7}")
    t = tline(d + .05)
    f = float(hz(n)) * 2 ** ((-1.1 * np.exp(-t / .022) + .16 * np.clip((t - .16) / .2, 0, 1) * np.sin(TAU * 5.5 * t + i)) / 12) * r.uniform(.998, 1.002)
    e = held(d, .018, .05) * (.72 + .28 * np.exp(-t / .09))
    p = phase(f)
    x = sum(np.sin(k * p) * (e * v) ** (.35 + .16 * k) / k ** .55 for k in range(1, 15) if k * hz(n) < 13000) * (e > 0)
    x = peak_eq(peak_eq(x, 1250, 2, 1.0), 2400, 1, 1.2)
    if mute:
        x = svf(x, np.interp(t, [0, .05, max(.12, d * .8), d + .05], [900, 1900, 1500, 800]), 2.4)[1] * 1.7 + .18 * x
    return lp(x, 7500, 1) * v * .17


# ---- the farm

def lanes(song, ev, k=3, **kw):
    """Notes shared between k strings, so that they ring into each other."""
    ev = sorted(ev, key=lambda e: e["b"])
    return sum(song.strings(ev[j::k], **kw) for j in range(k))


def banjo(song, ev, k=3):
    """A drum with strings on it. That's really all it is."""
    x = lanes(song, ev, k, soft=.07, ring=.95, damp=.10, pick=.055, pickup=.07, noise=.16)
    x = peak_eq(peak_eq(hp(x, 210), 760, 6, 1.6), 2700, 5, 1.1)
    return lp(x, 8500, 1) * .8


def fiddle(n, d, v=.8, i=0, slide=0.0, double=None):
    r = rng(f"fiddle{i % 11}")
    t = tline(d + .04)
    out = np.zeros(len(t))
    for m in (n,) if double is None else (n, double):
        f = float(hz(m)) * 2 ** ((-(slide or .5) * np.exp(-t / (.05 if slide else .015)) + .15 * np.clip((t - .14) / .2, 0, 1) * np.sin(TAU * 5.9 * t + i)) / 12) * r.uniform(.998, 1.002)
        out += rich(phase(f), f, .85, 22) * (1 if m == n else .6)
    out += .35 * bp(white(r, len(t)), 1800, 7000) * (np.exp(-t / .02) + .18)
    for f_, g, q in ((290, 4, 2), (470, 5, 2.5), (1150, 3, 1.5), (2700, 6, 1.2)): out = peak_eq(out, f_, g, q)
    return lp(hp(out, 190), 7800, 1) * held(d, .022, .04) * (.75 + .25 * np.exp(-t / .07)) * v * .13


def jug(n, d, v=1.0, i=0):
    """Somebody blows across an empty bottle and calls it a tuba."""
    r = rng(f"jug{i % 6}")
    d = min(d, .55)
    t = tline(d + .05)
    f = float(hz(n)) * (1 + .10 * np.exp(-t / .025) - .03 * np.clip(t / d, 0, 1))
    p = phase(f)
    x = np.sin(p) + .5 * np.sin(2 * p) + .28 * np.sin(3 * p) + .14 * np.sin(4 * p) + .5 * svf(white(r, len(t)), f * 3, 1.6)[1] * (.3 + np.exp(-t / .03))
    return np.tanh(1.4 * x) * held(d, .02, .05) * np.exp(-t / .5) * v * .5


def washboard(i=0, v=1.0, up=False):
    r = rng(f"wash{i % 6}{up}")
    out = np.zeros(secs(.11))
    k = 8 if up else 11
    for q in range(k):
        add(out, hp(white(r, secs(.006)), 2600 + 160 * (q if up else -q)) * np.exp(-tline(.006) / .0016), (.052 if up else .07) * q / k, r.uniform(.6, 1))
    return peak_eq(out, 3300, 5, 1.5) * v * .20


@functools.lru_cache(None)
def moo(i=0, v=1.0, d=1.05):
    r = rng(f"moo{i % 4}")
    b = (98, 110, 87, 104)[i % 4]
    x = say(r, [(0, "m"), (.16, "m"), (.34, "u"), (d * .75, "o"), (d, "m")], [(0, b * .95), (.35, b * 1.5), (d * .7, b * 1.35), (d, b * .8)], [(0, 0), (.1, .5), (.4, 1), (d * .8, .8), (d, 0)], d, .74, .10, .02)
    return peak_eq(lp(x, 3200), 330, 5, 1.2) * v * .55


@functools.lru_cache(None)
def cluck(i=0, v=1.0, big=False):
    """bok. With big it's: bagAWK."""
    r = rng(f"cluck{i % 6}{big}")
    b = 430 * r.uniform(.92, 1.08)
    if not big: return say(r, [(0, "o"), (.08, "@")], [(0, b * .8), (.03, b * 1.25), (.08, b * .8)], [(0, 0), (.008, 1), (.05, .6), (.08, 0)], .08, 1.25, .3, .03) * v * .5
    return say(r, [(0, "@"), (.09, "a"), (.34, "a")], [(0, b * .8), (.08, b), (.12, b * 2.1), (.22, b * 1.8), (.34, b * 1.1)], [(0, 0), (.02, .5), (.08, .3), (.12, 1), (.26, .7), (.34, 0)], .34, 1.25, .3, .04) * v * .55


def reed(n, d, v=.8, i=0, cents=(0.0,), bend=0.0, bright=1.0, wah=False):
    """Metal tongues in moving air. One of them is a harmonica, three that disagree are an accordion."""
    t = tline(d + .04)
    f = float(hz(n)) * 2 ** ((-bend * np.exp(-t / .06)) / 12)
    x = sum(rich(phase(f * 2 ** (c / 1200)) + 2.1 * j, f, bright, 16) for j, c in enumerate(cents)) / len(cents) ** .6
    if wah: x = svf(x, 900 + 900 * np.sin(TAU * 5.3 * t + i) * np.clip((t - .1) / .15, 0, 1) + 500, 1.1)[1] * 1.5
    return lp(hp(peak_eq(x, 1600, 3, 1.0), 160), 6200, 1) * held(d, .016, .04) * v * .17


# ---- the airport

def flute(n, d, v=.8, i=0):
    r = rng(f"flute{i % 9}")
    t = tline(d + .06)
    vib = np.clip((t - .16) / .25, 0, 1) * np.sin(TAU * 5.0 * t + i)
    f = float(hz(n)) * (1 - .02 * np.exp(-t / .02)) * (1 + .0045 * vib)
    p = phase(f)
    air = svf(white(r, len(t)), f, 2.5)[1]
    return (np.sin(p) + .34 * np.sin(2 * p) + .12 * np.sin(3 * p) + .05 * np.sin(4 * p) + air * (.13 + .5 * np.exp(-t / .02))) * (1 + .14 * vib) * held(d, .03, .06) * v * .36


def nylon(song, ev):
    """The six soft strings of somebody who has been waiting at the gate since Tuesday."""
    x = chords(song, ev, soft=.75, ring=1.5, damp=.40, pick=.24, pickup=.30, noise=.06)
    return lp(peak_eq(peak_eq(hp(x, 90), 210, 3, 1.4), 1500, 3, .9), 5200, 1)


def loudspeaker(x):
    """Everything from the ceiling sounds like this."""
    return np.tanh(2.2 * peak_eq(bp(x, 480, 3000, 2), 1300, 6, 1.4)) * .6


@functools.lru_cache(None)
def gate_chime(n, v=1.0):
    t = tline(1.5)
    f = float(hz(n))
    x = (np.sin(TAU * f * t) + .32 * np.sin(TAU * 2 * f * t) + .10 * np.sin(TAU * 3.01 * f * t)) * np.exp(-t / .36) * np.clip(t / .004, 0, 1)
    return _fade(x, .2) * v * .34


@functools.lru_cache(None)
def announcer(i=0, d=2.1, v=1.0):
    """The important part of the message, as everybody hears it."""
    r = rng(f"gate{i % 6}")
    k = int(d / .15)
    vs, am, pi = [], [(0, 0)], []
    for q in range(k):
        t = q * d / k
        vs += [(t, "mrw@"[r.integers(4)]), (t + .06, "aoiue@"[r.integers(6)])]
        am += [(t + .015, .25), (t + .06, r.uniform(.7, 1)), (t + d / k * .9, .35 if r.random() < .8 else .02)]
        pi.append((t, 215 * r.uniform(.88, 1.16) * (1 - .18 * q / k)))
    return loudspeaker(say(r, vs, pi, am[:-1] + [(d, 0)], d, 1.1, .1, .02)) * v * .5


def scat(n, d, v=.8, i=0, sound="a"):
    """ba, da and doo, very elegant."""
    r = rng(f"scat{i % 8}{sound}")
    d = max(.10, d)
    out = np.zeros(secs(d + .08))
    for k in range(2):
        f = float(hz(n)) * r.uniform(.996, 1.004)
        add(out, say(r, [(0, "w"), (.05, sound), (d, sound)], [(0, f * .97), (.04, f), (d, f)], [(0, 0), (.018, 1), (d * .7, .8), (d, 0)], d, 1.05 + .1 * k, .10), .008 * k + r.uniform(0, .006), .5)
    return lp(out, 5200) * v * .55


@functools.lru_cache(None)
def jet(i=0, d=5.0, v=1.0):
    """One takes off behind the window."""
    r = rng(f"jet{i % 3}")
    t = tline(d)
    c = np.interp(t, [0, d * .45, d], [350, 1500, 260])
    x = svf(pink(r, len(t), -1), c, .9)[1] + .16 * np.sin(phase(np.interp(t, [0, d * .45, d], [1500, 2500, 1200]))) + .08 * np.sin(phase(np.interp(t, [0, d * .45, d], [2260, 3700, 1810])))
    return x * np.sin(np.clip(t / d, 0, 1) ** .8 * np.pi) ** 2 * v * .34


def stamp(i=0, v=1.0):
    """Passport, thump, next please."""
    r = rng(f"stamp{i % 5}")
    x = modes([118, 187, 340, 610], [.09, .06, .04, .03], [1, .6, .4, .3], .16, .0012, .15, .02)
    return (x + .4 * bp(white(r, len(x)), 700, 4200) * np.exp(-tline(.16) / .008)) * v * .7


# ---- the mountains

@functools.lru_cache(None)
def alp_bell(n, v=1.0, i=0):
    """A bell with a cow under it. Hammered from sheet metal, so it's only almost in tune."""
    r = rng(f"alp{i % 5}{n}")
    f = float(hz(n))
    q = np.array([1, 1.52, 2.03, 2.74, 3.61, 4.9]) * r.uniform(.995, 1.005, 6)
    x = modes(f * q, [.42, .30, .22, .16, .10, .06], [1, .55, .7, .4, .3, .2], .7, .0004)
    add(x, x[:-secs(.055)].copy(), .055, .35)                       # the clapper comes back
    return x * v * .40


def sleigh(i=0, v=1.0):
    r = rng(f"sleigh{i % 6}")
    out = np.zeros(secs(.3))
    for _ in range(12): add(out, modes(r.uniform(3600, 8200, 4), r.uniform(.08, .22, 4), r.uniform(.4, 1, 4), .26, .0001), abs(r.normal(0, .012)), .12)
    return out * v


def slap(i=0, v=1.0):
    """Leather trousers, slapped by their owner."""
    r = rng(f"slap{i % 7}")
    x = modes([210 * r.uniform(.9, 1.1), 390, 640], [.05, .04, .03], [1, .7, .4], .12, .0006)
    return (x + .9 * bp(white(r, len(x)), 700, 4200) * np.exp(-tline(.12) / .010)) * v * .5


ACCORDION = (-9.0, 0.0, 8.0)


def accordion(n, d, v=.8, i=0):
    return reed(n, d, v, i, ACCORDION, .15, .95)


def alphorn(n, d, v=1.0, i=0):
    """Four metres of wood. It takes a moment."""
    t = tline(d + .12)
    f = float(hz(n)) * 2 ** ((-1.6 * np.exp(-t / .035) + .06 * np.sin(TAU * 4.6 * t)) / 12)
    e = held(d, .06, .12)
    p = phase(f)
    x = sum(np.sin(k * p) * e ** (.7 + .3 * k) / k ** 1.15 for k in range(1, 11) if k * hz(n) < 9000)
    return lp(peak_eq(x, 480, 4, 1.2), 2600, 1) * v * .30


def yodel(n, d, v=.8, i=0):
    """The voice breaks on purpose. High notes come from the head, low ones from the breakfast."""
    r = rng(f"yodel{i % 9}")
    d = max(.10, d)
    f = float(hz(n))
    high = n >= 74
    a, b = ("o", "i") if high else ("w", "o")
    x = say(r, [(0, a), (.035, b), (d, "u" if high else "a")], [(0, f * (.72 if high else 1.05)), (.022, f * (.75 if high else 1.0)), (.034, f), (max(.05, d * .5), f * 1.004), (d, f * .996)],
            [(0, 0), (.012, .8), (.028, .55), (.045, 1), (d * .8, .85), (d, 0)], d, 1.08, .08, .008)
    return lp(x, 5200) * v * .5


def glock(n, d=0, v=.8, i=0):
    f = float(hz(n))
    return _fade(modes([f, 2.756 * f, 5.404 * f], [1.1, .4, .15], [1, .35 * v, .15 * v], 1.0, .0003), .1) * v * .34


def cuckoo(i=0, v=1.0, beat=.375):
    """He's punctual, and he wants you to know."""
    out = np.zeros(secs(beat * 2 + .2))
    for k, n in enumerate((79, 76)): add(out, flute(n, beat * (.6 if k == 0 else 1.0), 1.0, i + k), k * beat)
    return out * v


def tock(i=0, v=1.0, tick=True):
    f = 1180 if tick else 860
    return modes([f, f * 1.47, f * 2.6], [.05, .035, .02], [1, .6, .3], .1, .0004) * v * .55


# ---- the moon

def theremin(song, notes, v=1.0, slide=.0011, wobble_=.014, up=0):
    """One hand in the air, one note, no edges. The whole round is one line, so the loop closes without a seam."""
    ev = song.times(notes)
    n = song.len
    f, a = np.full(n, float(hz(ev[0]["n"] + up))), np.zeros(n)
    for k, e in enumerate(ev):
        i, j = secs(e["t"] - song.start), secs(ev[k + 1]["t"] - song.start) if k + 1 < len(ev) else n
        f[i:j] = float(hz(e["n"] + up))
        stop = min(i + secs(e["len"] * song.beat), n)
        a[i:stop] = np.maximum(a[i:stop], e["v"])
    lf = signal.lfilter([slide], [1, slide - 1], np.log2(f), zi=[np.log2(f[0]) * (1 - slide)])[0]
    a = signal.lfilter([.0007], [1, -.9993], a)
    t = np.arange(n) / SR + song.start
    whole = song.beats * song.beat
    p = phase(2 ** lf * (1 + wobble_ * np.sin(TAU * round(6.1 * whole) / whole * t)))
    i0, nn = secs(song.pre * song.beat), song.n
    if i0 + nn < n:                                                # a whole number of waves in every round
        turns = (p[i0 + nn] - p[i0]) / TAU
        p = p + TAU * (round(turns) - turns) * (np.arange(n) - i0) / nn
    return (np.sin(p) + .30 * np.sin(2 * p) + .12 * np.sin(3 * p) + .04 * np.sin(4 * p)) * a * v * .34


@functools.lru_cache(None)
def rubber(n, d=.3, v=.8, open_=1.0):
    """A synthesizer bass with its mouth closing."""
    t = tline(d + .03)
    f = float(hz(n))
    p = TAU * f * t
    x = sum(np.sin(k * p) / k * np.exp(-t * k * 3.2 / open_) for k in range(1, 26) if k * f < 9000) + .5 * np.sin(p)
    return np.tanh(1.3 * x) * held(d, .003, .03) * v * .5


@functools.lru_cache(None)
def bleep(n, d=.09, v=.8, soft=False):
    """A satellite, or a kitchen timer."""
    t = tline(d + .05)
    p = TAU * float(hz(n)) * t
    x = np.sin(p) if soft else rich(p, hz(n), 1.5, 7, True)
    return x * held(d, .003, .05) * v * .30


@functools.lru_cache(None)
def hop(i=0, v=1.0, d=.75):
    """A jump at one sixth of the weight. Coming down takes a while."""
    t = tline(d)
    f = 150 * 2 ** (1.6 * np.sin(np.pi * np.clip(t / d, 0, 1)) + .12 * np.sin(TAU * 13 * t) * np.exp(-t / .3) + (i % 3) * .12)
    return (np.sin(phase(f)) + .35 * np.sin(2 * phase(f))) * np.sin(np.pi * np.clip(t / d, 0, 1) ** .6) * v * .30


@functools.lru_cache(None)
def helmet(i=0, v=1.0):
    """Breathing in, breathing out, thinking about cheese."""
    r = rng(f"helmet{i % 3}")
    d = 1.3
    t = tline(d)
    e = np.sin(np.pi * np.clip(t / .55, 0, 1)) ** 2 + .8 * np.sin(np.pi * np.clip((t - .65) / .65, 0, 1)) ** 2
    return svf(white(r, len(t)), np.interp(t, [0, .5, .65, d], [900, 1500, 1000, 600]), 3)[1] * e * v * .30


def radio_click(i=0, v=1.0):
    r = rng(f"radio{i % 5}")
    x = bp(white(r, secs(.09)), 1200, 4800) * np.exp(-tline(.09) / .03)
    return x * v * .28


@functools.lru_cache(None)
def choir(notes, d=1.45, v=1.0, vowel="u", i=0, small=.9):
    """notes: a tuple. Four people in one spacesuit."""
    r = rng(f"choir{notes}{vowel}{i % 3}")
    out = np.zeros(secs(d + .06))
    for m in notes:
        f = float(hz(m)) * r.uniform(.992, 1.008)
        a = [(0, 0), (min(.16, d * .3), .85), (d * .8, 1), (d, 0)]
        add(out, say(r, [(0, vowel), (d, vowel)], [(0, f * .97), (min(.1, d * .3), f), (d, f)], a, d, small * r.uniform(.92, 1.08), .18), r.uniform(0, .02), .3)
    return lp(out, 3000) * v
