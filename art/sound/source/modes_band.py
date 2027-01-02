"""What the bands of Tower Defense and Road Trip share: drum patterns written as text, a few more instruments, and the calm pieces.
Same frame as the maps' music (places_band.py), so the game plays these by the same rules. Nothing is sampled."""
from places_band import *
from dam import recorder, timpani
from redwater import anvil, whistler


def grooves(p, kick_, snare_, cym="hat", c8="7.5.7.5.7.5.7.5.", stop=None, ghost=True):
    """Sixteenths as text. Every eighth bar ends in a fill, every part starts with a crash, and nobody plays where the band holds its breath."""
    def bar(l, k, c, o):
        ev = [dict(b=o, on="crash", v=.72)] if k == 0 else []
        if p.hold(l, k): return ev
        if stop and l == "C" and k < 5: return ev + [dict(b=o + q, on=w, v=.95) for q, w in stop]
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
        if skip and p.hold(l, k): return []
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
        if p.hold(l, k) or not when(l, k): return []
        n = top(c, 3) + [top(c, 3)[0] + 12]
        return [dict(b=o + q * step, n=n[pattern[q % len(pattern)]] + up, len=step * .9, v=v * (1 if q % 4 == 0 else .68)) for q in range(int(4 / step))]
    return p.bars(bar)


def answers(p, ev):
    """What fills the bars where the band stops. ev: (beat, anything)"""
    return p.bars(lambda l, k, c, o: [dict(b=o + q, w=w, c=c, k=k) for q, w in ev] if p.hold(l, k) else [])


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
