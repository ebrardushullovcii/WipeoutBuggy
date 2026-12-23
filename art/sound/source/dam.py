"""The giant dam: the coast's band has been hired by the king, and has to play court music now. Same tempo, same 48 bars and the same five
layers as the other two maps, so the game plays it with the same rules. E minor, walking down the stairs like everybody important does.

The tune struts in dotted steps. In the middle the title theme peeks through, because the band can't help it. Every melody was written for this game."""
import sys
from music import *
import band

FORM_D = "A A B C A B"
CHORDS = dict(A="em d c b7 em am b7 em", B="g em c d em c am b7", C="em em c c em em am b7")

# sixteenth notes: long, short, long, short. He practises this walk in front of a mirror
STRUT = ("""e4! - - f#4 g4 - - a4 b4 - - - e5! - - -   | d5 - - c5 b4 - - a4 f#4 - - - d4 - - -   | e4 - - g4 c5 - - b4 a4 - - g4 a4 - - -  | b4~ - - c5 b4 - a4 - f#4 - - - d#4 - - -
            e4! - - f#4 g4 - - a4 b4 - - - g5! - - -   | e5 - - d5 c5 - - b4 a4 - - - c5 - - -    | b4 - - a4 f#4 - - d#4 f#4 - a4 - d#5 - - - | e5~ - - - - - - - - - - - . . . .""",
         """e4! - - f#4 g4 - - a4 b4 - - - e5! - - -   | d5 - - c5 b4 - - a4 f#4 - - - d4 - - -   | e4 - - g4 c5 - - b4 a4 - - g4 a4 - - -  | b4~ - - c5 b4 - a4 - f#4 - - - d#4 - - -
            e4! - - f#4 g4 - - a4 b4 - - - g5! - - -   | e5 - - d5 c5 - - b4 a4 - - - c5 - - -    | b4 - - d#5 f#5 - - a5 g5 - f#5 - d#5 - b4 - | e5! - - - . . b4 - e4 - - - . . . .""")
# the first two bars belong to the title theme
SUNNY = """g4! . . b4 . . d5 -  | e5~ - - d5 - b4 - -  | c5 - - e5 - - g5 -   | f#5~ - - - - - a4 -
           b4 - - e5 - - g5 -   | e5 - c5 - g4 - c5 -  | a4 - - c5 - - e5 -   | d#5/ - - - b4 - f#4 -"""
# he announces himself, and leaves a gap for the applause
HERALD = """e4! . e4* b4 . b4* e5! - | . . . . . . . . | c4! . c4* g4 . g4* e5! - | . . . . . . . .
            e4! . e4* b4 . b4* g5! - | . . . . . . . . | a4 - c5 - e5! - c5 -     | b4 - d#5 - f#5! - - -"""


def over(part):
    out, seen = [], {}
    for k, l in enumerate(FORM_D.split()):
        out += part(l, k * 32, seen.get(l, 0))
        seen[l] = seen.get(l, 0) + 1
    return out


def lead(l, at, n, v=.85):
    return tune(STRUT[min(n % 2, 1)], .25, at=at, v=v) if l == "A" else tune(SUNNY if l == "B" else HERALD, at=at, v=v)


def drip(i, m, v=1.0):
    """A drop falls into a puddle under forty metres of concrete, and is in tune."""
    d = .16
    t = tline(d)
    f = float(hz(m)) * (1 + .22 * np.clip(t / .05, 0, 1) + .02 * (i % 3 - 1))
    return np.sin(phase(f)) * np.exp(-t / .035) * np.clip(t / .001, 0, 1) * v * .5


def timpani(m, i=0, v=1.0):
    """A kettle drum, tuned by somebody in a hurry."""
    f = float(hz(m)) * (1 + .006 * (i % 3 - 1))
    d = .95
    x = modes([f, 1.5 * f, 1.98 * f, 2.44 * f, 3.1 * f], [.42, .34, .22, .14, .08], [1, .7, .45, .3, .2], d, .0022)
    r = rng(f"timp{i % 5}")
    x += .5 * lp(white(r, len(x)), 420) * np.exp(-tline(d) / .025) + .35 * np.sin(phase(f * (1 + .25 * np.exp(-tline(d) / .02)))) * np.exp(-tline(d) / .2)
    return x * v * .55


def recorder(n, d, i=0, v=1.0, off=0.0):
    """The king's nephew plays the recorder."""
    t = tline(d + .03)
    f = float(hz(n)) * 2 ** (off / 12)
    p = f * (1 - .035 * np.exp(-t / .018)) * (1 + .006 * np.clip((t - .12) / .15, 0, 1) * np.sin(TAU * 5.2 * t + i))
    e = np.clip(t / .012, 0, 1) * np.clip((d + .03 - t) / .03, 0, 1)
    q = phase(p)
    r = rng(f"rec{i % 7}")
    air = svf(white(r, len(t)), f * 2, 3)[1]
    return (np.sin(q) + .05 * np.sin(2 * q) + .14 * np.sin(3 * q) + .10 * air + .5 * air * np.exp(-t / .014)) * e * v * .30


def layers(gain, only=None):
    s = Song("dam", 160, 48)
    ir, sp = STEREO_ROOM(), springs()
    wall = hall("under the dam", 1.7, 2600)
    court = hall("throne room", 1.0, 3600)
    roots = lambda l: " ".join(ROOTS[c] for c in CHORDS[l].split())

    def spinet(ev, **kw):
        """A harpsichord, built from what a surf band has."""
        a = s.strings(ev, soft=.10, ring=1.5, damp=.16, pick=.07, pickup=.09, noise=.10, **kw)
        b = s.strings([{**e, "n": e["n"] + 12, "v": e["v"] * .6} for e in ev], soft=.10, ring=1.0, damp=.14, pick=.07, pickup=.09, noise=.05, **kw)
        return peak_eq(hp(a + .7 * b, 260), 2300, 3, 1.0)

    def layer1():
        stairs = [(0, 0, 1.4, .2), (3, 0, .45, .5), (4, 7, .9, .35), (6, 12, .9, .3), (7, 7, .45, .45)]

        def b_part(l, at, n):
            if l != "C": return bassline(roots(l), stairs, at)
            return [e for k, c in enumerate("e2 e2 c2 c2 e2 e2 a1 b1".split()) for e in bassline(c, [(0, 0, .8, .3), (3, 0, .45, .6), (4, 7, .8, .4), (6, 12, 1.4, .2)] if k % 2 == 0 or k > 5 else [(4, 0, .4, .7), (6, 0, .4, .7), (7, -1 if k < 5 else 2, .4, .6)], at + 4 * k)]

        def pluck(l, at, n):                                       # broken chords, very polite
            ev = []
            for k, c in enumerate(CHORDS[l].split()):
                x = [q for q in SHAPES[c] if q][-4:]
                if l == "C" and k in (1, 3, 5): continue
                ev += [dict(b=at + 4 * k + q * .5, n=x[(0, 2, 1, 3, 2, 1, 3, 2)[q]] + (12 if x[0] < 52 else 0), len=.45, v=.62 if q % 4 == 0 else .45) for q in range(1, 8)]
            return ev

        def drops(l, at, n):
            notes = dict(em=(88, 83, 79), d=(86, 81, 78), c=(84, 88, 79), b7=(87, 83, 78), am=(84, 81, 88), g=(86, 83, 79))
            return [dict(b=at + 4 * k + q, m=notes[c][j % 3], v=v) for k, c in enumerate(CHORDS[l].split()) for j, (q, v) in enumerate(((.75, .6), (1.5, .9), (2.75, .5), (3.25, .8)) if k % 2 == 0 else ((1.5, .9), (1.75, .5), (3.5, .7)))]
        d1 = s.hits(grid("9...|....|7..5|....", bars=48), lambda e: kick(e["id"], .5 + .4 * e["v"])) * .7
        return bus(s, [
            place(bass(s, over(b_part)), 0, gain=1.7), place(d1, 0, .1, ir), place(spinet(over(pluck)), .42, .45, court, .50),
            place(s.hits(over(drops), lambda e: drip(e["id"], e["m"], e["v"])), -.45, 1.0, wall, .85),
            place(s.hits(grid("....|7..3|....|7.4.", bars=48), lambda e: rim(e["id"], e["v"])), -.25, .7, court, .7),
            place(s.hits(grid("3353 3363", .25, bars=48), lambda e: shaker(e["id"], e["v"])), .5, .15, ir, .6)], gain[0])

    def layer2():
        def beat(l, at, n):
            ev = [dict(b=at, on="crash", v=.75)]
            for k in range(8):
                o = at + 4 * k
                if l == "C" and k < 6:
                    if k % 2 == 0: ev += [dict(b=o + q, on="kick", v=v) for q, v in ((0, 1), (1.5, .7), (3, .9))] + [dict(b=o + 3, on="snare", v=.9)]
                    continue
                ev += [dict(b=o + q, on="kick", v=v) for q, v in ((0, 1), (1.5, .5), (2, .85))]
                if k == 7: ev += [dict(b=o + 1, on="snare", v=.9)] + [dict(b=o + 2 + q * .25, on="snare", v=.35 + .08 * q) for q in range(8)]
                else: ev += [dict(b=o + q, on="snare", v=v) for q, v in ((1, .95), (1.75, .4), (2.5, .35), (3, 1), (3.75, .45))]      # a guard of honour, in flip-flops
                ev += [dict(b=o + q * .5, on="ride" if l == "B" else "hat", v=.75 if q % 2 == 0 else .45) for q in range(8)]
            return ev

        def ringing(l, at, n):
            ev = []
            for k, c in enumerate(CHORDS[l].split()):
                o = at + 4 * k
                if l == "C" and k < 6:
                    if k % 2 == 0: ev += strum(c, o + 3, 1.2, .85)
                    continue
                ev += strum(c, o, 1.3, .8) + strum(c, o + 1.75, .5, .55, True) + strum(c, o + 2.5, 1.2, .75)
            return ev

        def kettles(l, at, n):
            ev = []
            for k, c in enumerate(ROOTS[c] for c in CHORDS[l].split()):
                m = midi(c) + (0 if midi(c) >= 40 else 12)
                if l == "C" and k in (1, 3, 5): ev += [dict(b=at + 4 * k + 2 + q * .25, m=m, v=.35 + .07 * q) for q in range(8)]; continue
                ev += [dict(b=at + 4 * k, m=m, v=.9)] + ([dict(b=at + 4 * k + 3 + q * .5, m=m + 7 - 12 * (m > 44), v=.6) for q in range(2)] if k % 2 else [])
            return ev

        def applause(l, at, n):
            if l == "C": return [dict(b=at + 4 * k + q, v=v) for k in (1, 3, 5) for q, v in ((0, .9), (.5, .7), (1, 1))]
            return [dict(b=at + 4 * k + q, v=.8) for k in (3, 7) for q in (1, 1.5, 3)]
        return bus(s, [*kit(s, over(beat), ir, SEATS), place(amp(chords(s, over(ringing), soft=.3, ring=2.1), 1.5), .55, .55, sp, .40),
                       place(s.hits(over(kettles), lambda e: timpani(e["m"], e["id"], e["v"])), -.15, .5, court, .75),
                       place(s.hits(over(applause), lambda e: clap(e["id"], e["v"], 6)), -.45, .8, court, .95)], gain[1])

    def layer3():
        g = amp(s.strings(over(lead), soft=.34, ring=3.0, damp=.26, pick=.13, pickup=.17), 1.6, 1.4, 4300)
        flutes = over(lambda l, at, n: [e for e in lead(l, at, n) if l == "B"])
        two = [place(s.hits(flutes, lambda e, o=o, k=k: recorder(e["n"] + 12, e["len"] * s.beat, e["id"] + 3 * k, .9, o)), p, .7, court, .55) for k, (o, p) in enumerate(((.0, .35), (.14, .55)))]
        return bus(s, [place(g, -.12, .85, sp), *two], gain[2])

    def layer4():
        def runs(l, at, n):                                        # everything the harpsichord teacher warned about
            ev = []
            for k, c in enumerate(CHORDS[l].split()):
                if l == "C" and k in (0, 2, 4): continue
                x = [q for q in SHAPES[c] if q][-3:]
                x = x + [x[0] + 12]
                pat = (0, 1, 2, 3, 2, 1, 2, 3) if k % 2 == 0 else (3, 2, 1, 0, 1, 2, 3, 2)
                ev += [dict(b=at + 4 * k + q * .25, n=x[pat[q % 8]] + 12, len=.24, v=.80 if q % 4 == 0 else .58) for q in range(16)]
            return ev

        def stabs(l, at, n):
            ev = []
            for k, c in enumerate(CHORDS[l].split()):
                top = [x for x in SHAPES[c] if x][-3:]
                h = [(0, 3.7)] if l == "B" else ([(0, .3), (1.5, .3), (3, .6)] if k % 2 == 0 else []) if l == "C" and k < 6 else [(.5, .3), (1.5, .3), (2.5, .3), (3.5, .3)]
                ev += [dict(b=at + 4 * k + q, n=x, len=d, v=.7) for q, d in h for x in top]
            return ev

        def rolls(l, at, n):
            ev = [dict(b=at, on="crash", v=.9), dict(b=at + 16, on="crash", v=.8)]
            for k in range(8):
                if l == "B" or k % 4 == 3 or (l == "C" and k % 2):
                    ev += [dict(b=at + 4 * k + q * .25, on="tom", m=[0, 0, 0, 5, 5, 0, 0, 5, 0, 0, 7, 7, 9, 9, 5, 2][q], v=.42 + .3 * (q % 4 == 0)) for q in range(16)]
            return ev
        return bus(s, [place(spinet(over(runs)), .40, .45, court, 1.0), place(s.hits(over(stabs), lambda e: organ(e["n"], e["len"] * s.beat, e["v"])), -.55, .25, ir, .5),
                       *kit(s, over(rolls), ir, SEATS), place(s.hits(grid("7.7.7.7.", .5, bars=48), lambda e: tambourine(e["id"], e["v"])), .6, .2, ir, .75)], gain[3])

    def layer5():
        horn = dict(
            A="""e3 - - - - - b3 -  | d3 - - - - - a3 -   | c3 - - - - - g3 -   | b2 - - - d#3 - f#3 -
                 e3 - - - - - g3 -  | a3 - - - - - c4 -   | b3 - - - f#3 - d#3 - | e3 - - - - - - -""",
            B="""g3 - - - - - b3 -  | e3 - - - - - - -    | c3 - - - e3 - g3 -  | d3 - - - - - - -
                 e3 - - - g3 - b3 - | c4 - - - - - - -    | a3 - - - e3 - c3 -  | b2 - - - d#3 - f#3 -""",
            C="""e3! . . e3 . . b3! - | . . . . . . . . | c3! . . c3 . . g3! - | . . . . . . . .
                 e3! . . e3 . . b3! - | . . . . . . . . | a2 - - - c3 - e3 -   | b2 - - - d#3 - f#3 -""")

        def shell(e):
            f, d = float(hz(e["n"])), e["len"] * s.beat + .06
            return conch([(0, f * .93), (.05, f), (d, f)], d, e["v"], int(e["n"]))

        def court_(l, at, n):                                      # his subjects say 'aah', because they were told to
            ev = []
            for k, c in enumerate(CHORDS[l].split()):
                o = at + 4 * k
                if l == "C":
                    if k in (1, 3, 5): ev += [dict(b=o + q, on=w, v=1, c=c) for q, w in ((0, "ha"), (.5, "ha"), (1, "hoo"), (3, "ha"))]
                    continue
                if k % 2 == 0: ev += [dict(b=o, on="aah", v=.8, c=c)]
            return ev

        def voice(e):
            long = e["on"] == "aah"
            l = 1.45 if long else .24
            out = np.zeros(secs(l + .1))
            q = rng(e["on"] + str(e["id"] % 6))
            top = [x for x in SHAPES[e["c"]] if x][:4]
            for k, m in enumerate(top):
                f = float(hz(m)) * q.uniform(.985, 1.015)
                v = "u" if e["on"] == "hoo" else "a"
                a = [(0, 0), (.18, .8), (l * .8, 1), (l, 0)] if long else [(0, 0), (.02, 1), (.14, .7), (l, 0)]
                add(out, say(q, [(0, v), (l, v)], [(0, f * (.95 if long else 1.1)), (.12, f), (l, f * (1 if long else .92))], a, l, q.uniform(.78, 1), .2), q.uniform(0, .03), .28)
            return lp(out, 2600)

        def boom(l, at, n):
            ev = []
            for k, c in enumerate(ROOTS[c] for c in CHORDS[l].split()):
                m = midi(c) - (12 if midi(c) > 40 else 0)
                o = at + 4 * k
                if l == "C" and k in (1, 3, 5): ev += [dict(b=o + 2 + q * .25, m=m + 12, v=.4 + .08 * q) for q in range(8)]; continue
                ev += [dict(b=o + q, m=m + 12, v=v) for q, v in ((0, 1), (1.5, .55), (2, .85))] + ([dict(b=o + 3 + q * .25, m=m + 12, v=.45 + .1 * q) for q in range(4)] if k % 4 == 3 else [])
            return ev
        low = over(lambda l, at, n: [dict(b=at + 4 * k + q * .25, n=midi(ROOTS[c]) + (0 if midi(ROOTS[c]) >= 40 else 12), len=.25, v=.9 if q % 4 == 0 else .55, mute=.35)
                                     for k, c in enumerate(CHORDS[l].split()) if not (l == "C" and k in (1, 3, 5)) for q in range(16) if q % 4 != 1])
        bm = over(boom)

        def big(e):
            x = .8 * timpani(e["m"], e["id"], e["v"])
            add(x, tom(-9, e["id"], e["v"]), 0)
            return x
        return bus(s, [place(s.hits(over(lambda l, at, n: tune(horn[l], at=at, v=.8)), shell), -.25, .5, court, 1.25),
                       place(amp(s.strings(low, soft=.5, ring=1.6, damp=.34, pick=.2), 1.8, 0, 2600), .45, .45, sp, .48),
                       place(s.hits(bm, big), .1, .4, court, .60),
                       place(s.hits(over(court_), voice), -.1, .7, court, 1.3)], gain[4])

    names = ("1_groove", "2_drive", "3_tune", "4_wild", "5_boss")
    make_layer = (layer1, layer2, layer3, layer4, layer5)
    return {f"dam_{names[k]}": make_layer[k]() for k in range(5) if only in (None, k + 1)}


GAIN = (-25.0, -23.0, -23.5, -25.5, -24.0)                         # the same as on the other maps
TRACKS.clear()
TRACKS.update({f"dam_{k}": (lambda k=k: layers(GAIN, k)) for k in (1, 2, 3, 4, 5)})

if __name__ == "__main__":
    for t in TRACKS:
        if not sys.argv[1:] or any(t.startswith(w) for w in sys.argv[1:]):
            print(make(t), flush=True)
