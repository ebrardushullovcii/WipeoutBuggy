"""What the bands of Tower Defense and Road Trip share: drum patterns written as text, a few more instruments, and the calm pieces.
Same frame as the maps' music (places_band.py), so the game plays these by the same rules. Nothing is sampled."""
from places_band import *
from dam import recorder, timpani
from redwater import anvil, whistler


class Piece(Piece):
    """A piece that decides itself where it holds its breath, and who doesn't.
    rest: {"C1": "", "C5": "bd"}: the bars without a tune, and who plays on there: b bass, d drums, c chords and runs, r the ringing guitar, x the boss.
    low: letters whose tune belongs to the low horns, so nobody who just plays along plays it.
    stops: the bars of C where the band only plays hits. clear: bars where the ringing guitar leaves room, though the tune goes on."""

    def __init__(self, name, form, chords, tune_, rest=None, stops=(0, 1, 2, 3), rolls=4, clear=(), low=""):
        super().__init__(name, form, chords, tune_)
        self.stops, self.every, self.clear, self.who, self.low = stops, rolls, clear, "", low
        self.rest = {"C1": "", "C3": ""} if rest is None else rest
        empty = {f"{l}{k}" for l in self.text for k, b in enumerate(q for q in self.text[l][0].replace("\n", "|").split("|") if q.strip()) if b.split() == REST.split()}
        assert empty == set(self.rest), (name, empty)
        self.gaps = [q for q in sorted(self.rest)]

    def lead(self, *letters, **k): return super().lead(*(letters or [l for l in self.text if l not in self.low]), **k)

    def hold(self, l, k): return f"{l}{k}" in self.rest and not (self.who and self.who in self.rest[f"{l}{k}"])

    def quiet(self, l, k, who):
        self.who = who
        try: return self.hold(l, k)
        finally: self.who = ""

    def bass(self, line, gain=1.7, stop=((0, 0, .9, .25), (3, 0, .5, .5), (6, 0, .9, .3))):
        ev = self.bars(lambda l, k, c, o: [] if self.quiet(l, k, "b") else bassline(ROOT[c], stop if l == "C" and k in self.stops and f"C{k}" not in self.rest else line(l, k) if callable(line) else line, o))
        return place(bass(self.s, ev), 0, gain=gain)

    def ringing(self, hits, pan=.55, gain=.42, drive=1.5):
        ev = self.bars(lambda l, k, c, o: [] if self.quiet(l, k, "r") or f"{l}{k}" in self.clear else strum(c, o, 1.6, .85) if l == "C" and k in self.stops else [e for q, d, v in hits for e in strum(c, o + q, d, v, up=q % 1 > 0)])
        return place(amp(chords(self.s, ev, soft=.3, ring=2.1), drive), pan, .55, self.sp, gain)

    def rolls(self, crash=True):
        """Toms at the end of a phrase, never over the answer."""
        ev = self.over(lambda l, at, n: [dict(b=at, on="crash", v=.9), dict(b=at + 16, on="crash", v=.8)] if crash else [])
        ev += self.bars(lambda l, k, c, o: [dict(b=o + q * .25, on="tom", m=(0, 0, 0, 5, 0, 0, 5, 0, 0, 2, 7, 7, 9, 9, 5, 2)[q], v=.42 + .3 * (q % 4 == 0)) for q in range(16)] if k % self.every == self.every - 1 and not self.hold(l, k) else [])
        return self.kit(ev)

    def boss(self, *a, **k):
        self.who = "x"
        try: return super().boss(*a, **k)
        finally: self.who = ""


def grooves(p, kick_, snare_, cym="hat", c8="7.5.7.5.7.5.7.5.", stop=None, ghost=True):
    """Sixteenths as text. Every eighth bar ends in a fill, every part starts with a crash, and nobody plays where the band holds its breath."""
    def bar(l, k, c, o):
        ev = [dict(b=o, on="crash", v=.72)] if k == 0 else []
        if p.quiet(l, k, "d"): return ev
        if stop and l == "C" and p.stops and k <= max(p.stops) + 1 and f"C{k}" not in p.rest: return ev + [dict(b=o + q, on=w, v=.95) for q, w in stop]
        half = 8 if k == 7 else 16
        for name, text in (("kick", kick_), ("snare", snare_), (cym, c8)):
            ev += [dict(b=o + q * .25, on=name, v=int(x) / 9) for q, x in enumerate(text[:half]) if x != "."]
        if k == 7: ev += p.fill(o)
        elif ghost and k % 2: ev.append(dict(b=o + 3.75, on="snare", v=.28))
        return ev
    return p.kit(p.bars(bar))


def each(p, hits, make, skip=True):
    """hits: (beat, whatever make wants). make(chord, beat, rest...) gives one event or a list."""
    def bar(l, k, c, o):
        if skip and p.quiet(l, k, "c"): return []
        out = []
        for h in hits:
            e = make(c, o + h[0], *h[1:])
            out += e if isinstance(e, list) else [e]
        return out
    return p.bars(bar)


def stabs(p, hits, up=0, k=3, v=.7):
    return each(p, hits, lambda c, b, d, w=1.0: [dict(b=b, n=x + up, len=d, v=v * w) for x in top(c, k)])


def arps(p, pattern, up=12, step=.25, v=.8, when=lambda l, k: True):
    def bar(l, k, c, o):
        if p.quiet(l, k, "c") or not when(l, k): return []
        n = top(c, 3) + [top(c, 3)[0] + 12]
        return [dict(b=o + q * step, n=n[pattern[q % len(pattern)]] + up, len=step * .9, v=v * (1 if q % 4 == 0 else .68)) for q in range(int(4 / step))]
    return p.bars(bar)


def answers(p, ev, second=None):
    """What fills the bars where the band stops. ev: (beat, anything). second: what comes in the second gap, because a joke is only good once"""
    def bar(l, k, c, o):
        if not p.hold(l, k): return []
        g = p.gaps.index(f"{l}{k}")
        return [dict(b=o + q, w=w, c=c, k=k, g=g) for q, w in (ev if second is None or g % 2 == 0 else second)]
    return p.bars(bar)


def duck(x, song, deep=.45, beats=1.0):
    """Steps back on every beat, as a pump would do it."""
    t = np.arange(len(x)) / SR + song.start
    q = (t / (song.beat * beats)) % 1
    g = 1 - deep * np.exp(-q / .22)
    return x * (g[:, None] if x.ndim == 2 else g)


def mix(*x):
    """Sounds of different lengths, one on top of the other."""
    out = np.zeros(max(map(len, x)))
    for y in x: out[:len(y)] += y
    return out


# ---------------------------------------------------------------- instruments

@functools.lru_cache(None)
def hammer(i=0, v=1.0, nail=False):
    """Somebody builds. Wood, and now and then the nail."""
    r = rng(f"hammer{i % 6}{nail}")
    x = modes([318 * r.uniform(.97, 1.03), 540, 905, 1420], [.055, .04, .03, .02], [1, .7, .5, .3], .2, .0005, .06, .01)
    if nail: x = x * .7 + modes([2350 * r.uniform(.97, 1.03), 3720, 5300], [.10, .07, .04], [.5, .35, .2], .2, .0002)
    return (x + .25 * bp(white(r, len(x)), 900, 5000) * np.exp(-tline(.2) / .005)) * v * .5


@functools.lru_cache(None)
def block(i=0, v=1.0, n=76):
    f = float(hz(n)) * rng(f"block{i % 5}").uniform(.995, 1.005)
    return modes([f, 2.42 * f, 3.9 * f], [.07, .035, .02], [1, .4, .2], .16, .0004) * v * .45


def tuba(n, d, v=.9, i=0):
    """Round, fat and always a hair late."""
    t = tline(d + .05)
    f = float(hz(n)) * 2 ** (-.8 * np.exp(-t / .02) / 12)
    e = held(d, .022, .05) * (.7 + .3 * np.exp(-t / .12))
    p = phase(f)
    x = sum(np.sin(k * p) * np.maximum(e * v, 1e-6) ** (.4 + .28 * k) / k ** .8 for k in range(1, 11)) * (e > 0)
    return lp(x, 1500, 1) * v * .30


def trombone(n, d, v=.8, i=0, slide=1.2):
    t = tline(d + .05)
    f = float(hz(n)) * 2 ** ((-slide * np.exp(-t / .045) + .14 * np.clip((t - .2) / .2, 0, 1) * np.sin(TAU * 5.2 * t + i)) / 12)
    e = held(d, .025, .05) * (.75 + .25 * np.exp(-t / .1))
    p = phase(f)
    x = sum(np.sin(k * p) * np.maximum(e * v, 1e-6) ** (.35 + .18 * k) / k ** .6 for k in range(1, 15) if k * hz(n) < 11000) * (e > 0)
    return lp(peak_eq(x, 700, 3, 1.0), 4800, 1) * v * .18


@functools.lru_cache(None)
def hup(i=0, v=1.0, word="hey", people=6):
    """The crew shouts, and for once nearly together."""
    out = np.zeros(secs(.5))
    for k in range(people):
        r = rng(f"hup{i % 4}{word}{k}")
        b = r.choice([128, 155, 190, 245]) * r.uniform(.94, 1.06)
        vs, d = {"hey": ([(0, "e"), (.14, "e"), (.3, "i")], .30), "hup": ([(0, "@"), (.12, "@")], .12), "ho": ([(0, "o"), (.34, "o")], .34), "ole": ([(0, "o"), (.14, "r"), (.2, "e"), (.44, "e")], .44)}[word]
        add(out, say(r, vs, [(0, b * .9), (.05, b * 1.18), (d, b * .86)], [(0, 0), (.015, 1), (d * .6, .8), (d, 0)], d, r.uniform(.9, 1.2), .2, .02), abs(r.normal(0, .012)), .3)
    return out * v


def castanet(i=0, v=1.0):
    r = rng(f"cast{i % 6}")
    out = np.zeros(secs(.09))
    for a in (0, .011): add(out, modes([1650 * r.uniform(.96, 1.04), 2680, 4300], [.03, .02, .012], [1, .7, .4], .07, .0002), a, 1 if a else .6)
    return out * v * .5


def honk(ns, d, v=1.0, i=0, truck=False):
    """ns: the notes of the horn, a tuple. Small cars have two that don't love each other, a truck has three pipes on its roof."""
    t = tline(d + .06)
    out = np.zeros(len(t))
    for j, n in enumerate(ns):
        f = float(hz(n)) * (1 - (.03 if truck else .008) * np.exp(-t / .03)) * (1 + .002 * j)
        out += rich(phase(f), f, .55 if truck else .35, 18)
    out = peak_eq(bp(out, 180 if truck else 380, 2600 if truck else 4200, 1), 640 if truck else 1500, 5, 1.2)
    return np.tanh(out * .6) * held(d, .012 if not truck else .04, .06) * v * .24


def slide_guitar(song, notes, v=1.0):
    """A bottle neck on a string: no frets, no hurry."""
    ev = [{**e, "vib": .28 if e["len"] > .9 else 0, "slide": -2 if e["len"] > .6 else -.6, "slide_t": .10 if e["len"] > .6 else .04, "v": e["v"] * v} for e in notes]
    return amp(song.strings(sorted(ev, key=lambda e: e["b"]), soft=.42, ring=4.5, damp=.2, pick=.16, pickup=.14), 2.2, 2.2, 4600)


def crunch(song, ev, gain=3.2):
    """The guitar with its amp turned to the last number."""
    return lp(amp(chords(song, ev, soft=.34, ring=2.4, damp=.26), gain, 2.2, 4200), 5200, 1)


def clavinet(song, ev):
    x = lanes(song, ev, 3, soft=.09, ring=.7, damp=.16, pick=.07, pickup=.09, noise=.10)
    return lp(peak_eq(hp(x, 140), 1700, 6, 1.0), 6500, 1)


def epiano(n, d=1.2, v=.7, i=0):
    """A small hammer, a steel rod and a lazy afternoon."""
    t = tline(d + .08)
    f = float(hz(n))
    p = TAU * f * t
    x = np.sin(p + (1.5 * v * np.exp(-t / .25) + .15) * np.sin(p)) * np.exp(-t / (1.1 * (261 / f) ** .3)) + .16 * v * np.sin(14.02 * p / 2) * np.exp(-t / .035) * (f < 900)
    return x * (1 - .2 * (.5 + .5 * np.sin(TAU * 4.4 * t))) * held(d, .002, .08) * v * .38


def ratchet(i=0, v=1.0, d=.28):
    r = rng(f"ratchet{i % 5}")
    out = np.zeros(secs(d + .03))
    for q in range(int(d * 48)): add(out, modes([2900 * r.uniform(.97, 1.03), 4700, 6900], [.010, .007, .004], [1, .6, .4], .025, .0001), q / 48, r.uniform(.6, 1))
    return out * v * .30


# ---------------------------------------------------------------- what ends a game

def ending(name, bpm, bars, make, gain, tail=2.4):
    s = Song(name, bpm, bars, loop=False, tail=tail)
    return {name: bus(s, make(s, STEREO_ROOM(), springs()), gain)}


def calls(ev, song, how, pan, wet, ir, gain=1.0):
    return place(song.hits(ev, lambda e: how(e["n"], e.get("len", .5) * song.beat, e["v"], e["id"])), pan, wet, ir, gain)


def run(set_, extra):
    """The pieces with five layers, and the tracks that stand alone: name: function that gives {name: sound}"""
    register(set_)
    TRACKS.update(extra)
