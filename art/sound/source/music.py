"""All music. Every melody here was written for this game, note by note.

The battle track (E minor, 160 beats a minute) and the building track (G major, 80) have the same length, the same
beat grid and the same scale, so the game can cross between them at any moment and stay in time."""
import os, sys
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(v, "1")
from core import *
from band import *
from voice import say

STEREO_ROOM = lambda: hall("studio", .42)


def bus(song, parts, lufs, sat=1.0):
    """Adds the parts of one layer, cuts the run-up and sets the loudness."""
    x = sum(parts)
    x = song.cut(hp(x, 42))
    if not song.loop:
        x = trim(x, tail_db=-58)
        x[-secs(.25):] *= (np.cos(np.linspace(0, np.pi / 2, secs(.25))) ** 2)[:, None]
    x = np.tanh(x / np.abs(x).max() * sat) if sat > 1 else x
    x *= db(lufs - integrated(x))
    return limit(x, -3.0, wrap=song.loop)


def bassline(roots, pattern, at=0.0):
    """roots: one chord root per bar. pattern: (step in eighths, semitones above the root, length, mute)."""
    out = []
    for k, n in enumerate(roots.split()):
        for s, up, l, m in pattern:
            out.append(dict(b=at + 4 * k + s * .5, n=midi(n) + up, len=l * .5, v=.95 if s == 0 else .8, mute=m))
    return out


def bass(song, ev, ring=3.5):
    x = song.strings(ev, soft=.9, ring=ring, damp=.42, pick=.22, pickup=.28, noise=.05)
    x = lp(hp(x, 38), 1900, 2)
    x = peak_eq(x, 700, 4, 1.0)
    ref = np.sqrt(np.mean(x ** 2)) + 1e-9
    return np.tanh(x / ref * .45) * .55


# ================================================================ battle

A_CHORDS = "em em g d em em c b7"
B_CHORDS = "am am em em c d b7 b7"
C_CHORDS = "em em em em g d c b7"
ROOTS = dict(d7="d2", e7="e2", em="e2", g="g2", d="d2", c="c2", b7="b1", am="a1", e="e2", a="a1", f="f2", dm="d2", b="b1", bm="b1")
FORM = "A A B A C B"                     # 6 parts of 8 bars


# The main tune. It climbs in uneven steps (3 + 3 + 2), like a board getting bumped, and slides off at the top.
TUNE_A = """e4! . . g4 . . a4 -    | b4~ - - a4 - g4 - -   | d4! . . g4 . . b4 -    | a4~ - - f#4 - d4 - -
            e4! . . g4 . . a4 -    | b4 - - d5 - e5/ - -   | g5! - f#5 e5 - c5 - -  | b4 - f#4 a4 - d#4 - -"""
TUNE_A2 = """e4! . . g4 . . a4 -   | b4~ - - a4 - g4 - -   | d5! . . b4 . . g4 -    | a4~ - - f#4 - d4 - -
            e4! . . g4 . . a4 -    | b4 - - d5 - e5/ - -   | g5! - e5 c5 - g4 - -   | f#4 - a4 b4! - - - -"""
# The bridge sings long notes; the picking hand never stops.
TUNE_B = """a4 - - - - - c5 -      | e5~ - - - - - - -     | d5 - - - b4 - - -      | g4~ - - - - - - -
            c5 - - - - - e5 -      | f#5~ - - - d5 - - -   | d#5/ - - - - - - -     | b4 - - - a4 - f#4 -"""
# The break: low strings and space for the hands to answer.
TUNE_C = """e3! e3* b3 e3* d4! - . . | . . . . . . . .     | e3! e3* b3 e3* c#4! - b3 - | . . . . . . . .
            g3! g3* b3 g3* d4! - . . | . . . . a3 - d4 -   | c4! c4* e4 c4* g4! - e4 -  | d#4 - f#4 - a4 - b4! -"""


def over_form(part):
    """Calls part(letter, first beat, how often this letter came before)."""
    out, seen = [], {}
    for k, s in enumerate(FORM.split()):
        out += part(s, k * 32, seen.get(s, 0))
        seen[s] = seen.get(s, 0) + 1
    return out


def battle(gain, only=None):
    s = Song("battle", 160, 48)
    chords_of = dict(A=A_CHORDS, B=B_CHORDS, C=C_CHORDS)
    ir, sp = STEREO_ROOM(), springs()

    def play(e):
        v = e["v"]
        return {"kick": lambda: kick(e["id"], .6 + .4 * v), "snare": lambda: snare(e["id"], round(v, 2)),
                "tom": lambda: tom(e["m"], e["id"], v), "hat": lambda: hat(e["id"], v),
                "ride": lambda: ride(e["id"], v, .3), "crash": lambda: crash(e["id"], v)}[e["on"]]()

    # ---- 1: groove. Bass, muted guitar, soft drums. Good enough to listen to alone between fights.
    def layer1():
        walk = [(0, 0, 1.4, .25), (2, 0, .9, .45), (3, 7, .9, .45), (4, 12, 1.4, .3), (6, 7, .9, .45), (7, 0, .9, .45)]
        stop = [(0, 0, .8, .3), (1, 0, .6, .6), (2, 3, .8, .4), (3, 0, .6, .6), (4, 5, 2.2, .1)]

        def b_part(l, at, n):
            roots = " ".join(ROOTS[c] for c in chords_of[l].split())
            if l != "C":
                return bassline(roots, walk, at)
            ev = bassline("e2 e2 e2 e2", stop, at)
            ev = [e for e in ev if int((e["b"] - at) // 4) % 2 == 0]
            for k in (1, 3):
                ev += [dict(b=at + 4 * k + q * .5, n=midi("e2") + u, len=.45, v=.6, mute=.7) for q, u in ((4, 0), (6, 0), (7, 2))]
            return ev + bassline("g2 d2 c2 b1", walk, at + 16)

        def scratch(l, at, n):
            ev = []
            for k, c in enumerate(chords_of[l].split()):
                for q, v in ((1, .5), (3, .6), (5, .5), (6.5, .35), (7, .55)):
                    ev += strum(c, at + 4 * k + q * .5, .16, v, up=q % 2 == 1, gap=.005, pick=(2, 6), mute=.5)
            return ev

        # A small figure on the low strings that hints at the tune.
        hint = "e3* . e3* b3 . e3* d3 . | g3 . f#3 e3* . e3* b3 ."

        def hints(l, at, n):
            if l != "A":
                return []
            return [e for k in (0, 16) for e in tune(hint, at=at + k, v=.7)]

        d1 = s.hits(grid("9...|....|6..5|....", bars=48), lambda e: kick(e["id"], .55 + .4 * e["v"])) * .75
        d1h = s.hits(grid("5353 6353", .25, bars=48), lambda e: shaker(e["id"], e["v"]))
        d1r = s.hits(grid("....|7...|....|7...", bars=48), lambda e: rim(e["id"], e["v"]))
        gt = amp(chords(s, over_form(scratch), soft=.26, damp=.2), 1.2)
        hi = amp(s.strings(over_form(hints), soft=.34, ring=1.4), 1.4)
        return bus(s, [
            place(bass(s, over_form(b_part)), 0, gain=1.7), place(d1, 0, .10, ir), place(d1h, .45, .15, ir, .8),
            place(d1r, -.3, .5, ir, .7), place(gt, -.5, .35, sp, .30), place(hi, .3, .8, sp, .55)], gain[0])

    # ---- 2: drive. The full surf beat, ride cymbal, ringing chords, claps in the gaps.
    def layer2():
        fill = lambda k: k % 8 == 7

        def beat(l, at, n):
            ev = []
            for k in range(8):
                o = at + 4 * k
                if l == "C" and k < 4:
                    for q, m in ((0, 9), (.5, 9), (1, 5), (1.5, 5), (2, 0), (2.5, -3)) if k % 2 == 0 else ():
                        ev.append(dict(b=o + q, on="tom", m=m, v=.8 if q % 1 == 0 else .6))
                    continue
                for q, v in ((0, 1), (1.5, .5), (2, .85)):
                    ev.append(dict(b=o + q, on="kick", v=v))
                if fill(k):
                    for q in range(8):
                        ev.append(dict(b=o + 2 + q * .25, on="tom" if q > 1 else "snare", m=[9, 9, 9, 5, 5, 2, 0, -3][q], v=.6 + .05 * q))
                    ev.append(dict(b=o + 1, on="snare", v=.9))
                else:
                    for q, v in ((1, .95), (1.5, .55), (3, 1)):
                        ev.append(dict(b=o + q, on="snare", v=v))
            return ev

        def rides(l, at, n):
            ev = [dict(b=at, on="crash", v=.8)]
            for k in range(8):
                if l == "C" and k < 4:
                    continue
                ev += [dict(b=at + 4 * k + q * .5, on="ride" if l == "B" else "hat", v=.8 if q % 2 == 0 else .5) for q in range(8)]
            return ev

        def ringing(l, at, n):
            ev = []
            for k, c in enumerate(chords_of[l].split()):
                o = at + 4 * k
                if l == "C" and k < 4:
                    ev += strum("em", o + 2, 1.6, .8) if k % 2 == 0 else []
                    continue
                ev += strum(c, o, 1.3, .8) + strum(c, o + 1.5, .8, .6, True) + strum(c, o + 2.5, 1.3, .75)
            return ev

        def clapping(l, at, n):
            if l == "C":
                return [dict(b=at + 4 * k + q, v=v) for k in (1, 3) for q, v in ((0, .8), (1, .9), (1.5, .7), (2, 1))] + \
                       [dict(b=at + 28 + q, v=.8) for q in (0, 1, 2, 3)]
            return [dict(b=at + 4 * k + q, v=.8) for k in (3, 7) for q in (1, 1.5, 3)]

        bt = over_form(beat)
        k_ = s.hits([e for e in bt if e["on"] == "kick"], play)
        s_ = s.hits([e for e in bt if e["on"] == "snare"], play)
        t_ = s.hits([e for e in bt if e["on"] == "tom"], play)
        c_ = s.hits(over_form(rides), play)
        rg = amp(chords(s, over_form(ringing), soft=.3, ring=2.2), 1.5)
        cl = s.hits(over_form(clapping), lambda e: clap(e["id"], e["v"], 7))
        return bus(s, [
            place(k_, 0, .08, ir, .8), place(s_, .06, .28, ir, .85), place(t_, -.2, .35, ir, .75), place(c_, .35, .15, ir, .75),
            place(rg, .55, .55, sp, .42), place(cl, -.45, .8, ir, 1.0)], gain[1])

    # ---- 3: the tune.
    def layer3():
        def lead(l, at, n):
            text = {"A": TUNE_A if n != 1 else TUNE_A2, "B": TUNE_B, "C": TUNE_C}[l]
            return tune(text, at=at, v=.85)

        ld = amp(s.strings(over_form(lead), soft=.34, ring=3.4, damp=.26, pick=.13, pickup=.17), 1.6, 1.5, 4300)
        return bus(s, [place(ld, -.12, .85, sp)], gain[2])

    # ---- 4: wild. Fast double picking an octave up, stabs from a combo organ, rolling toms, crashes.
    def layer4():
        def picking(l, at, n):
            ev = []
            src = tune({"A": TUNE_A, "B": TUNE_B, "C": TUNE_C}[l], at=at)
            for e in src:
                up = {"A": 12, "B": -12, "C": 12}[l]
                if e["n"] + up > 88: up = 0
                k = 0
                while k * .25 < e["len"] - .05:
                    ev.append(dict(b=e["b"] + k * .25, n=e["n"] + up, len=.25, v=.78 if k % 2 == 0 else .6))
                    k += 1
            return ev

        def stabs(l, at, n):
            ev = []
            for k, c in enumerate(chords_of[l].split()):
                o = at + 4 * k
                if l == "C" and k < 4:
                    hits = [(2, .4), (2.5, .4), (3.5, .4)] if k % 2 else []
                elif l == "B":
                    hits = [(0, 3.6)]
                else:
                    hits = [(.5, .3), (1.5, .3), (2.5, .3), (3.5, .3)]
                top = [x for x in SHAPES[c] if x][-3:]
                ev += [dict(b=o + q, n=x, len=d, v=.7) for q, d in hits for x in top]
            return ev

        def rolls(l, at, n):
            ev = []
            for k in range(8):
                if l == "B" or k % 4 == 3 or (l == "C" and k % 2):
                    ev += [dict(b=at + 4 * k + q * .25, on="tom", m=[0, 0, 5, 0, 0, 5, 0, 0, 2, 2, 7, 2, 9, 9, 5, 2][q], v=.45 + .3 * (q % 4 == 0)) for q in range(16)]
            return ev + [dict(b=at + 16, on="crash", v=.9), dict(b=at, on="crash", v=.9)]

        pk = amp(s.strings(over_form(picking), soft=.3, ring=2.0, damp=.26, pick=.11), 1.5, 1.0, 4300)
        og = s.hits(over_form(stabs), lambda e: organ(e["n"], e["len"] * s.beat, e["v"]))
        rl = over_form(rolls)
        return bus(s, [
            place(pk, .4, .6, sp, .75), place(og, -.55, .25, ir, .55),
            place(s.hits([e for e in rl if e["on"] == "tom"], play), .15, .4, ir, .8),
            place(s.hits([e for e in rl if e["on"] == "crash"], play), -.3, .2, ir, .9),
            place(s.hits(grid("7.7.7.7.", .5, bars=48), lambda e: tambourine(e["id"], e["v"])), .6, .2, ir, .8)], gain[3])

    # ---- 5: a boss. Low shell horns, a trembling baritone guitar, giant drums and a grumpy choir in the gaps.
    def layer5():
        horn = dict(
            A="""e3 - - - - - f#3 - | g3 - - - f#3 - e3 -  | d3 - - - - - g3 -   | f#3 - - - - - - -
                 e3 - - - - - g3 -  | b3 - - - a3 - g3 -   | c4 - - - - - e3 -   | d#3 - - - f#3 - b2 -""",
            B="""a3 - - - - - c4 -  | e3 - - - - - - -     | g3 - - - - - b3 -   | e3 - - - - - - -
                 c3 - - - e3 - g3 - | d3 - - - f#3 - a3 -  | b2 - - - d#3 - f#3 - | b3 - - - - - - -""",
            C="""e3! . . e3! . . g3! - | . . . . . . . .   | e3! . . e3! . . b3! - | . . . . . . . .
                 g3 - - - - - b3 -  | a3 - - - f#3 - d3 -  | c3 - - - e3 - g3 -  | b2 - - - d#3 - f#3 -""")

        def shell(e):
            f, d = float(hz(e["n"])), e["len"] * s.beat + .06
            return conch([(0, f * .93), (.05, f), (d, f)], d, e["v"], int(e["n"]))
        hn = s.hits(over_form(lambda l, at, n: tune(horn[l], at=at, v=.8)), shell)

        def low(l, at, n):                                         # sixteenth notes on the lowest string
            ev = []
            for k, c in enumerate(chords_of[l].split()):
                if l == "C" and k in (1, 3):
                    continue
                root = midi(ROOTS[c]) + (0 if midi(ROOTS[c]) >= 40 else 12)
                ev += [dict(b=at + 4 * k + q * .25, n=root, len=.25, v=.9 if q % 4 == 0 else .55, mute=.35) for q in range(16)]
            return ev
        bar = amp(s.strings(over_form(low), soft=.5, ring=1.6, damp=.34, pick=.2), 1.8, 0, 2600)

        def boom(l, at, n):
            ev = [dict(b=at, on="crash", v=.7)]
            for k in range(8):
                o = at + 4 * k
                if l == "C" and k in (1, 3):
                    ev += [dict(b=o + q, on=w, v=1) for q, w in ((0, "hoo"), (1, "ha"), (2, "hoo"), (2.5, "hoo"), (3, "ha"))]
                    continue
                ev += [dict(b=o + q, on="big", v=v) for q, v in ((0, 1), (2, .8), (3.5, .5))]
                if k % 4 == 3:
                    ev += [dict(b=o + 3 + q * .25, on="big", v=.5 + .1 * q) for q in range(4)]
            return ev

        def voice(e):
            out = np.zeros(secs(.34))
            q = rng(e["on"] + str(e["id"] % 5))
            for k in range(5):
                f = (82, 98, 123, 165, 196)[k] * q.uniform(.98, 1.02) * (1 if e["on"] == "hoo" else 1.12)
                v = "u" if e["on"] == "hoo" else "a"
                add(out, say(q, [(0, v), (.24, v)], [(0, f * 1.15), (.24, f * .9)], [(0, 0), (.02, 1), (.14, .7), (.24, 0)], .24, q.uniform(.78, 1), .25), q.uniform(0, .02), .3)
            return lp(out, 2600)
        dr = over_form(boom)
        dm = s.hits([e for e in dr if e["on"] == "big"], lambda e: tom(-9, e["id"], e["v"]) + .6 * tom(-4, e["id"], e["v"]))
        vo = s.hits([e for e in dr if e["on"] in ("hoo", "ha")], voice)
        cr = s.hits([e for e in dr if e["on"] == "crash"], play)
        return bus(s, [place(hn, -.25, .35, ir, 1.3), place(bar, .45, .45, sp, .50), place(dm, .1, .35, ir, .55),
                       place(vo, -.1, .7, ir, 1.4), place(cr, .3, .2, ir, .5)], gain[4])

    names = ("1_groove", "2_drive", "3_tune", "4_wild", "5_boss")
    make_layer = (layer1, layer2, layer3, layer4, layer5)
    return {f"battle_{names[k]}": make_layer[k]() for k in range(5) if only in (None, k + 1)}


# ================================================================ building view

# The same tune, asleep in a hammock: half the speed, in major, on a steel guitar that slides between the notes.
CALM = [("g", "gmaj7"), ("em", "em7"), ("c", "cmaj7"), ("d", "d6"), ("g", "gmaj7"), ("em", "em7"), ("am", "am7"), ("d", "d7"),
        ("c", "cmaj7"), ("d", "d6"), ("g", "gmaj7"), ("em", "em7"), ("c", "cmaj7"), ("d", "d7"), ("g", "gmaj7"), ("d", "d6"),
        ("g", "gmaj7"), ("em", "em7"), ("c", "cmaj7"), ("d", "d6"), ("g", "gmaj7"), ("em", "em7"), ("am", "am7"), ("d", "d7")]
STEEL = """g4/ . . b4 - - d5/ -  | e5~ - - d5 - b4 - -   | c5/ - - - b4 - g4 -  | a4~ - - - - - . .
           g4/ . . b4 - - d5/ -  | g5~ - - e5 - d5 - -   | e5/ - - c5 - - a4 -  | d5~ - - - - - . .
           . . . . . . . .       | . . . . . . . .       | . . . . . . . .      | . . . . . . . .
           . . . . . . . .       | . . . . . . . .       | . . . . . . b4/ -    | a4~ - - - - - . .
           g4/ . . b4 - - d5/ -  | e5~ - - d5 - b4 - -   | c5/ - - - e5 - g5 -  | f#5~ - - - d5 - . .
           b4/ . . d5 - - g5/ -  | e5~ - - d5 - b4 - -   | c5/ - - a4 - - b4 -  | a4~ - - f#4 - - . ."""
VIBES = """. . . . . . . . | . . . . . . . . | . . . . . . . . | . . . . . . d5 f#5 | . . . . . . . . | . . . . . . . . | . . . . . . . . | . . . . . . f#5 a5
           g5 - e5 - c5 - e5 - | f#5 - d5 - a4 - - - | b4 - d5 - g5 - f#5 - | e5 - - - . . b4 d5 | e5 - g5 - e5 - c5 - | d5 - f#5 - a5 - - - | g5 - - - . . . . | . . . . . . d5 e5
           . . . . . . . . | . . . . . . . . | . . . . . . . . | . . . . . . a5 f#5 | . . . . . . . . | . . . . . . . . | . . . . . . . . | . . . . b4 - d5 -"""


def build_view(gain):
    s = Song("build", 80, 24, pre_bars=2)
    ir, sp = STEREO_ROOM(), springs()
    uke, low = [], []
    for k, (root, c) in enumerate(CALM):
        o = 4 * k
        for q, v, up in ((0, .7, 0), (1, .45, 0), (1.5, .5, 1), (2.5, .5, 1), (3, .5, 0), (3.5, .4, 1)):
            uke += strum(c, o + q, .9, v, bool(up), .014, (2, 6))
        n = midi(ROOTS[root])
        fifth = 7 if n + 7 < 50 else -5
        low += [dict(b=o, n=n, len=1.4, v=.9), dict(b=o + 1.5, n=n + fifth, len=.45, v=.6), dict(b=o + 2, n=n + fifth, len=1.3, v=.8),
                dict(b=o + 3.5, n=n + 12 if n < 40 else n, len=.45, v=.6)]
    uke = [{**e, "n": e["n"] + 12 if e["n"] < 55 else e["n"]} for e in uke]
    nylon = lambda ev, **kw: chords(s, ev, soft=.55, ring=.9, damp=.30, pick=.24, pickup=.31, noise=.05, **kw)
    u = nylon(uke)
    u = peak_eq(hp(lp(u, 5200), 160), 420, 3, 1.0)                 # a small wooden body
    steel = s.strings([{**e, "late": .0} for e in tune(STEEL, v=.7)], soft=.5, ring=4.5, damp=.24, pick=.2, pickup=.22, noise=.05)
    steel = amp(steel, .8, 1.5, 3800)
    vb = s.hits(tune(VIBES, v=.6), lambda e: vibes(e["n"], 1.8, e["v"], 4.0))
    sh = s.hits(grid("4.3. 5.3. 4.3. 5.34", bars=24), lambda e: shaker(e["id"], e["v"], .11))
    rm = s.hits(grid("....|5...|....|5..3", bars=24), lambda e: rim(e["id"], e["v"]))
    kk = s.hits(grid("6...|....|5...|....", bars=24), lambda e: lp(kick(e["id"], .6), 900)) * .5
    x = bus(s, [place(u, .35, .30, ir, 1.5), place(bass(s, low, 2.5), 0, gain=.62), place(steel, -.25, .7, sp, .80),
                place(vb, .1, .5, ir, .85), place(sh, -.5, .2, ir, .8), place(rm, .5, .6, ir, .45), place(kk, 0, .1, ir)], gain)
    return {"build": x}


# ================================================================ title and race

def drums(e):
    v = e["v"]
    return {"kick": lambda: kick(e["id"], .6 + .4 * v), "snare": lambda: snare(e["id"], round(v, 2)),
            "tom": lambda: tom(e["m"], e["id"], v), "hat": lambda: hat(e["id"], v), "ride": lambda: ride(e["id"], v, .3),
            "crash": lambda: crash(e["id"], v), "clap": lambda: clap(e["id"], v, 8), "tamb": lambda: tambourine(e["id"], v),
            "shake": lambda: shaker(e["id"], v), "rim": lambda: rim(e["id"], v)}[e["on"]]()


def kit(s, ev, ir, seats):
    """seats: drum: (position, room, gain)."""
    return [place(s.hits([e for e in ev if e["on"] == k], drums), p, w, ir, g) for k, (p, w, g) in seats.items() if any(e["on"] == k for e in ev)]


SEATS = dict(kick=(0, .08, .8), snare=(.06, .28, .85), tom=(-.2, .35, .8), hat=(.35, .15, .8), ride=(.35, .15, .8), crash=(-.3, .2, .8),
             clap=(-.45, .8, 1.0), tamb=(.6, .2, .7), shake=(-.5, .2, .9), rim=(.4, .5, .7))

TITLE_A = "g em c d g b7 c d"
TITLE_B = "c d g em am d g d7"
# The sunny side of the main tune: the same bumpy 3 + 3 + 2 climb, now in major.
TITLE_TUNE = """g4! . . b4 . . d5 -  | e5~ - - d5 - b4 - -   | c5! . . e5 . . g5/ - | f#5~ - - d5 - a4 - -
                g4! . . b4 . . d5 -  | d#5/ - - f#5 - b4 - - | e5! - g5 e5 - c5 a4 - | d5~ - - - - - . ."""
TITLE_MIDDLE = """e5 - - g5 - - e5 -  | f#5~ - - d5 - a4 - -   | b4 - - d5 - - g5 -   | e5~ - - b4 - g4 - -
                  a4 - - c5 - - e5 -  | d5 - f#5 - a5 - f#5 -  | g5~ - - - - d5 b4 -  | a4 - c5 - f#4 - a4 -"""


def title(gain):
    s = Song("title", 128, 32)
    ir, sp = STEREO_ROOM(), springs()
    form = [("A", 0), ("A", 1), ("B", 2), ("A", 3)]
    low, rh, ld, vb, dr, og = [], [], [], [], [], []
    for l, p in form:
        at = p * 32
        ch = (TITLE_A if l == "A" else TITLE_B).split()
        low += bassline(" ".join(ROOTS[c] for c in ch), [(0, 0, 1.4, .2), (3, 0, .8, .4), (4, 7, 1.4, .3), (6, 12, .8, .3), (7, 7, .8, .4)], at)
        for k, c in enumerate(ch):
            o = at + 4 * k
            rh += strum(c, o, 1.3, .7) + strum(c, o + 1.5, .5, .5, True) + strum(c, o + 2.5, .9, .65) + strum(c, o + 3.5, .4, .4, True)
            if p:
                for q, v in ((0, 1), (1.5, .5), (2, .85)): dr.append(dict(b=o + q, on="kick", v=v))
                for q, v in ((1, .85), (3, .9)): dr.append(dict(b=o + q, on="snare", v=v))
                if p > 1: dr.append(dict(b=o + 1.5, on="snare", v=.45))
                if k % 2: dr += [dict(b=o + q, on="clap", v=.8) for q in (1, 1.5, 3)]
            else:
                dr += [dict(b=o + q, on="kick", v=.6) for q in (0, 2)] + [dict(b=o + q, on="rim", v=.8) for q in (1, 3)]
            dr += [dict(b=o + q * .5, on="shake" if p < 1 else "hat" if p < 2 else "ride", v=.75 if q % 2 == 0 else .45) for q in range(8)]
            if l == "B" or p == 3:
                og += [dict(b=o, n=n + (12 if n < 60 else 0), len=3.8, v=.5) for n in [x for x in SHAPES[c] if x][-3:]]
        if p: dr.append(dict(b=at, on="crash", v=.7))
        dr += [dict(b=at + 30 + q * .25, on="tom", m=[9, 9, 5, 5, 2, 2, 0, -3][q], v=.5 + .05 * q) for q in range(8)]
        ld += tune(TITLE_TUNE if l == "A" else TITLE_MIDDLE, at=at, v=.85)
        if l == "B" or p == 3:
            vb += [{**e, "n": e["n"] + (0 if l == "B" else -12)} for e in tune(TITLE_MIDDLE if l == "B" else TITLE_TUNE, at=at, v=.6)]
    lead = amp(s.strings(ld, soft=.38, ring=3.8, damp=.26, pick=.15, pickup=.19), 1.3, 1.5, 4300)
    return {"title": bus(s, [
        place(lead, -.12, .8, sp, .72), place(amp(chords(s, rh, soft=.36, ring=1.8, damp=.24), 1.2), .5, .5, sp, .42), place(bass(s, low), 0, gain=.95),
        place(s.hits(vb, lambda e: vibes(e["n"], 1.6, e["v"])), .3, .5, ir, .7), place(s.hits(og, lambda e: organ(e["n"], e["len"] * s.beat, e["v"])), -.5, .3, ir, .32),
        *kit(s, dr, ir, SEATS)], gain)}


RACE_CHORDS = dict(A="am am dm am f g am e7", B="dm dm am am f f e7 e7", C="am am f f dm dm e7 e7")
RACE = dict(
    A="""a4! - c5 a4 . e4 g4 -  | a4! - c5 d5 - c5 a4 -  | f4! - a4 d5 . a4 f4 -  | e4~ - - - g4 - g#4 -
         f4! - a4 c5 . f5/ - -  | e5 - d5 b4 - g4 b4 -   | c5! - a4 e4 - a4 c5 -  | b4 - g#4 e4 - - - -""",
    B="""d5 - - - f5 - e5 -     | d5 - - - a4 - - -      | c5 - - - e5 - d5 -     | c5 - - - a4 - - -
         a4 - - - c5 - f5 -     | e5 - d5 - c5 - a4 -    | b4 - - - d5 - - -      | g#5 - - - e5 - - -""",
    C="""a3! a3 c4 a3 e4! . d4 . | . . . . . . . .       | f3! f3 a3 f3 c4! . a3 . | . . . . . . . .
         d4! d4 f4 d4 a4! . g4 . | . . . . . . . .       | e4 g#4 b4 d5 e5! - d5 - | b4 g#4 e4 g#4 b4 - - -""")


def race(gain):
    """Faster and dustier than the battle: a galloping bass and a picking hand that never rests."""
    s = Song("race", 180, 48)
    ir, sp = STEREO_ROOM(), springs()
    low, rh, ld, trem, dr, og = [], [], [], [], [], []
    for p, l in enumerate("A A B C A B".split()):
        at = 32 * p
        ch = RACE_CHORDS[l].split()
        low += bassline(" ".join(ROOTS[c] for c in ch), [(0, 0, .9, .3), (1, 0, .45, .6), (1.5, 0, .45, .6), (2, 7, .9, .4), (3, 0, .45, .6), (3.5, 0, .45, .6),
                                                         (4, 12, .9, .3), (5, 0, .45, .6), (5.5, 0, .45, .6), (6, 7, .9, .4), (7, 5, .9, .4)], at)
        for k, c in enumerate(ch):
            o = at + 4 * k
            rest = l == "C" and k % 2 == 0 and k < 6
            if not rest:
                rh += strum(c, o + .5, .35, .7) + strum(c, o + 1.5, .35, .7) + strum(c, o + 2.5, .35, .7) + strum(c, o + 3.5, .35, .7)
                for q, v in ((0, 1), (.75, .45), (1.5, .55), (2, .9), (2.75, .45)): dr.append(dict(b=o + q, on="kick", v=v))
            if l == "C" and k in (1, 3, 5):
                dr += [dict(b=o + q, on="clap", v=.9) for q in (0, .5, 1.5, 2, 3)]
                top = [x for x in SHAPES[c] if x][-3:]
                og += [dict(b=o + q, n=x + 12, len=.3, v=.7) for q in (0, .5, 1.5, 2, 3) for x in top]
            elif k == 7:
                dr += [dict(b=o + q * .25, on="snare" if q < 8 else "tom", m=[9, 9, 7, 7, 5, 5, 2, 0][q % 8], v=.45 + .035 * q) for q in range(16)]
            elif not rest:
                for q, v in ((1, .9), (1.5, .5), (3, 1), (3.75, .4)): dr.append(dict(b=o + q, on="snare", v=v))
            else:
                dr += [dict(b=o + q * .5, on="tom", m=m, v=.8) for q, m in ((0, 5), (1, 5), (2, 9), (3, 5), (4, 0), (6, -3))]
            dr += [dict(b=o + q * .5, on="ride" if l == "B" else "hat", v=.8 if q % 2 == 0 else .5) for q in range(8)]
            dr += [dict(b=o + q, on="tamb", v=.6) for q in (1, 3)]
            if l == "B":
                og += [dict(b=o, n=n, len=3.8, v=.55) for n in [x for x in SHAPES[c] if x][-3:]]
        dr.append(dict(b=at, on="crash", v=.9))
        notes = tune(RACE[l], at=at, v=.85)
        if l == "B":                                   # held notes become fast picking
            for e in notes:
                trem += [dict(b=e["b"] + q * .25, n=e["n"], len=.25, v=.82 if q % 2 == 0 else .62) for q in range(int(round(e["len"] / .97 * 4)))]
        else:
            ld += notes
    lead = amp(s.strings(sorted(ld + trem, key=lambda e: e["b"]), soft=.32, ring=3.0, damp=.26, pick=.12, pickup=.17), 1.7, 1.5, 4400)
    return {"race": bus(s, [
        place(peak_eq(lead, 1300, -3, .7), -.1, .75, sp, .60), place(peak_eq(amp(chords(s, rh, soft=.28, ring=1.2, damp=.22), 1.5), 1300, -3, .7), .55, .45, sp, .42),
        place(bass(s, low), 0, gain=1.0), place(s.hits(og, lambda e: organ(e["n"], e["len"] * s.beat, e["v"])), -.55, .25, ir, .34),
        *kit(s, dr, ir, SEATS)], gain)}


# ================================================================ endings

def win(gain):
    """The main tune, finally in major, with everybody clapping."""
    s = Song("win", 160, 5, loop=False, tail=2.2)
    ir, sp = STEREO_ROOM(), springs()
    ld = tune("g4! . . b4 . . d5 - | e5! - - d5 - b4 d5 - | g5! - f#5 e5 - c5 e5 - | d5! - a4 b4 - d5 f#5 - | g5!~ - - - - - - -", v=.9)
    rh = []
    for k, c in enumerate(("g", "em", "c", "d")):
        rh += strum(c, 4 * k, 1.3, .85) + strum(c, 4 * k + 1.5, .8, .6, True) + strum(c, 4 * k + 2.5, 1.3, .8)
    rh += strum("g", 16, 4, 1, gap=.022)
    lo = bassline("g1 e2 c2 d2", [(0, 0, 1.4, .2), (2, 0, .9, .4), (3, 7, .9, .4), (4, 12, 1.4, .3), (6, 7, .9, .4), (7, 0, .9, .4)]) + [dict(b=16, n=31, len=4, v=1)]
    dr = [dict(b=4 * k + q, on=o, v=v, m=0) for k in range(4) for q, o, v in ((0, "kick", 1), (1, "snare", .9), (1.5, "snare", .6), (2, "kick", .9), (3, "snare", 1))]
    dr += [dict(b=14 + .25 * q, on="tom", m=[9, 9, 7, 7, 5, 5, 0, 0][q], v=.6 + .05 * q) for q in range(8)]
    dr += [dict(b=0, on="crash", v=.8, m=0), dict(b=16, on="crash", v=1, m=0), dict(b=16, on="kick", v=1, m=0)]
    play = lambda e: {"kick": lambda: kick(e["id"], e["v"]), "snare": lambda: snare(e["id"], e["v"]), "tom": lambda: tom(e["m"], e["id"], e["v"]), "crash": lambda: crash(e["id"], e["v"])}[e["on"]]()
    cl = [dict(b=4 * k + q, v=.9) for k in range(4) for q in (1, 3)] + [dict(b=17 + q, v=1) for q in (0, .5, 1)]
    vb = tune(". . . . . . . . | . . . . . . . . | . . . . . . . . | . . . . . . . . | g4 b4 d5 g5 b5 - - -", .5)
    return {"win": bus(s, [
        place(amp(s.strings(ld, soft=.34, damp=.26, pick=.13), 1.6, 1.5, 4300), -.1, .8, sp, .9),
        place(amp(chords(s, rh, soft=.3, ring=2.6), 1.5), .5, .5, sp, .5), place(bass(s, lo), 0, gain=.5),
        place(s.hits(dr, play), 0, .22, ir, .85), place(s.hits(cl, lambda e: clap(e["id"], e["v"], 9)), -.4, .8, ir),
        place(s.hits(vb, lambda e: vibes(e["n"], 1.8, .8)), .3, .5, ir, .7)], gain)}


def lose(gain):
    """The tune trips over its own feet: it slows down, slides off the last note and the whammy bar gives up."""
    s = Song("lose", 100, 3, loop=False, tail=2.4)
    ir, sp = STEREO_ROOM(), springs()
    ld = [dict(b=0, n=76, len=.7, v=.9), dict(b=.75, n=74, len=.7, v=.85), dict(b=1.5, n=71, len=.45, v=.8), dict(b=2, n=70, len=.9, v=.85),
          dict(b=3, n=69, len=.9, v=.8), dict(b=4.25, n=67, len=4.6, v=1, bend=[(0, 0), (.5, 0), (.9, -1), (1.2, .2), (1.7, -2), (2.6, -9)])]
    ch = strum("am", 0, 1.8, .7) + strum("am", 2, 1.8, .6) + strum("em", 4.25, 5, .9, gap=.05)
    lo = [dict(b=0, n=45, len=1.4, v=.8), dict(b=1.5, n=43, len=.5, v=.7), dict(b=2, n=42, len=.9, v=.7), dict(b=3, n=40, len=.9, v=.8), dict(b=4.25, n=28 + 12, len=5, v=1)]
    dr = [dict(b=0, on=0, v=.8), dict(b=2, on=0, v=.7), dict(b=3, on=1, m=5, v=.6), dict(b=3.33, on=1, m=2, v=.6), dict(b=3.67, on=1, m=-2, v=.7), dict(b=4.25, on=0, v=1),
          dict(b=7.0, on=1, m=9, v=.35), dict(b=7.4, on=1, m=9, v=.28), dict(b=7.65, on=1, m=9, v=.2)]
    return {"lose": bus(s, [
        place(amp(s.strings(ld, soft=.36, damp=.26, ring=4.5), 1.4, 1, 4000), -.1, .9, sp, .9),
        place(amp(chords(s, ch, soft=.34, ring=3), 1.2), .45, .6, sp, .55), place(bass(s, lo), 0, gain=.45),
        place(s.hits(dr, lambda e: kick(e["id"], e["v"]) if e["on"] == 0 else tom(e["m"], e["id"], e["v"])), 0, .3, ir, .8)], gain)}


# Layer loudness in LUFS. All four battle layers together land near -19.
BATTLE = (-25.0, -23.0, -23.5, -25.5, -24.0)
TRACKS = {
    **{f"battle_{k}": (lambda k=k: battle(BATTLE, k)) for k in (1, 2, 3, 4, 5)},
    "build": lambda: build_view(-25.0),
    "title": lambda: title(-19.0),
    "race": lambda: race(-18.5),
    "win": lambda: win(-17.0),
    "lose": lambda: lose(-19.0),
}


def make(name):
    quiet()
    for k, x in TRACKS[name]().items():
        save(f"music/music_{k}.wav", x)
    return name


if __name__ == "__main__":
    import time
    from concurrent.futures import ProcessPoolExecutor
    t = time.time()
    with ProcessPoolExecutor(int(os.environ.get("WORKERS", 2))) as p:
        print(list(p.map(make, [t for t in TRACKS if not sys.argv[1:] or any(t.startswith(w) for w in sys.argv[1:])], chunksize=1)), f"{time.time() - t:.0f} s")
