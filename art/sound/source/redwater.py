"""Redwater, the red desert canyon: the coast's band has driven too far inland. Same tempo, same 48 bars and the same five layers as the
battle music, so the game plays it with the same rules. The key is E with F right above it, which sounds like dust and noon.
Every melody was written for this game."""
import sys
from music import *
import band
from weapons import tuba

band.SHAPES["e5"] = (40, 47, 52, None, 59, 64)                     # E without a third: neither happy nor sad
band.SHAPES["g5"] = (43, 50, 55, 59, None, 67)
CHORDS = dict(A="em em f em am g f em", B="am am g g f f e5 e5", C="e5 e5 e5 e5 am g f e5")
ROOT = dict(em="e2", e5="e2", f="f2", am="a1", g="g2")
FORM_R = "A A B C A B"

# The tune leans on the F and falls back to E, like somebody who keeps slipping off a warm rock.
TUNE = dict(
    A=("""e4! - - f4 e4 - b3 -  | e4~ - - - g4 - f4 -   | a4! - - g4 f4 - a4 -  | g4 - e4~ - - - . .
          c5! - - b4 a4 - e4 -  | b4~ - - - d5 - b4 -   | c5 - a4 - f4 - a4 -   | g4 f4 e4~ - - - - -""",
       """e4! - - f4 e4 - b3 -  | e4~ - - - g4 - f4 -   | a4! - - g4 f4 - a4 -  | g4 - e4~ - - - . .
          c5! - - b4 a4 - e4 -  | b4~ - - - d5 - b4 -   | c5 - d5 - c5 - a4 -   | b4 - - - e5/ - - -"""),
    B=("""e5 - - - - - d5 c5    | a4~ - - - - - - -     | d5 - - - - - c5 b4    | g4~ - - - - - b4 -
          c5 - - - - - a4 c5    | f5 - - e5 - - c5 -    | b4~ - - - - - - -     | e5 - d5 - b4 - g4 -""",),
    C=("""e3! . e3* f3 . e3* b3! . | . . . . . . . .    | e3! . e3* f3 . e3* g3! . | . . . . . . . .
          a3 - c4 - e4! - c4 -  | b3 - d4 - g4! - d4 -  | c4 - f4 - a4! - f4 -  | e4 - b3 - e4! - - -""",))


def over(part):
    out, seen = [], {}
    for k, l in enumerate(FORM_R.split()):
        out += part(l, k * 32, seen.get(l, 0))
        seen[l] = seen.get(l, 0) + 1
    return out


def coconut(i, low=False, v=1.0):
    """Half a coconut on a tray: the oldest horse in show business."""
    r = rng(f"hoof{i % 7}{low}")
    f = (610 if low else 860) * r.uniform(.96, 1.04)
    return modes([f, f * 1.72, f * 2.6], [.055, .035, .02], [1, .45, .2], .1, .0009) * v * .55


def jaw_harp(m, d, v=1.0, wah=(500, 1900, 700)):
    """A steel tongue between the teeth. The mouth plays the tune, the tongue only goes boing."""
    t = tline(d)
    f = float(hz(m))
    x = np.tanh(3 * np.sin(phase(np.full(len(t), f)))) * np.exp(-t / .30)
    x = x + .5 * np.sin(phase(np.full(len(t), f * 5.03))) * np.exp(-t / .12)
    w = np.interp(t, [0, d * .35, d], wah)
    y = svf(x, w, 7)[1] * 1.6 + .25 * x
    return y * np.clip((d - t) / .03, 0, 1) * v * .5


def whistler(song, notes, v=1.0):
    """One person whistling the whole line in one go: every note slides into the next."""
    ev = song.times(notes)
    n = song.len
    f = np.full(n, float(hz(76)))
    a = np.zeros(n)
    for k, e in enumerate(ev):
        i = secs(e["t"] - song.start)
        j = secs(ev[k + 1]["t"] - song.start) if k + 1 < len(ev) else n
        f[i:j] = float(hz(e["n"] + 12))
        stop = min(i + secs(e["len"] * song.beat), n)
        a[i:stop] = np.maximum(a[i:stop], e["v"])
    lf = signal.lfilter([.0016], [1, -.9984], np.log2(f), zi=[np.log2(f[0]) * .9984])[0]
    a = signal.lfilter([.0011], [1, -.9989], a)
    t = np.arange(n) / SR
    beat_t = (t + song.start) % (song.beats * song.beat)            # the same wobble in every round, so the loop closes
    vib = 1 + .010 * np.sin(TAU * round(5.4 * 72) / 72 * beat_t)
    ph = phase(2 ** lf * vib)
    r = rng("breath")
    nn = song.n
    i0 = secs(song.pre * song.beat)
    if i0 + nn < n:                                                # the whole round is a whole number of waves, or the loop clicks
        turns = (ph[i0 + nn] - ph[i0]) / TAU
        ph = ph + TAU * (round(turns) - turns) * (np.arange(n) - i0) / nn
    air = np.resize(np.roll(r.standard_normal(nn), 0), n + nn)[nn - secs(song.pre * song.beat) % nn:][:n]
    return (np.sin(ph) + .06 * np.sin(2 * ph) + .8 * svf(air, 2 ** lf, 9)[1] * .16) * a * v * .4


def anvil(i, v=1.0):
    """Somebody down in the mine is still working."""
    r = rng(f"anvil{i % 5}")
    f = 742 * r.uniform(.985, 1.015)
    return modes([f, f * 1.51, f * 2.32, f * 3.47, f * 4.4], [.8, .6, .4, .25, .15], [1, .7, .5, .35, .2], 1.0, .0002) * v * .5


def layers(gain, only=None):
    s = Song("redwater", 160, 48)
    ir, sp = STEREO_ROOM(), springs()
    far = hall("canyon", 1.3, 3400)
    roots = lambda l: " ".join(ROOT[c] for c in CHORDS[l].split())

    def layer1():
        gallop = [(0, 0, .9, .25), (1, 0, .45, .55), (1.5, 0, .45, .55), (2, 7, .9, .35), (3, 0, .45, .55), (3.5, 0, .45, .55),
                  (4, 0, .9, .25), (5, 0, .45, .55), (5.5, 0, .45, .55), (6, 7, .9, .35), (7, 5, .9, .45)]

        def b_part(l, at, n):
            if l != "C":
                return bassline(roots(l), gallop, at)
            ev = []
            for k in range(4):
                ev += bassline("e2", [(0, 0, .9, .2), (2, 0, .5, .6), (3, 1, .9, .3), (5, 0, .5, .6), (6, (7, 0, 3, 0)[k], 1.6, .15)] if k % 2 == 0 else [(4, 0, .5, .65), (6, 0, .5, .65), (7, -2, .8, .5)], at + 4 * k)
            return ev + bassline("a1 g2 f2 e2", gallop, at + 16)

        def horse(l, at, n):                                       # clip, clop-a clip, clop-a
            return [dict(b=at + 4 * k + q, low=w, v=v) for k in range(8) for q, w, v in ((0, 1, .9), (.75, 0, .5), (1, 0, .8), (2, 1, .85), (2.75, 0, .5), (3, 0, .8))]

        def scratch(l, at, n):
            ev = []
            for k, c in enumerate(CHORDS[l].split()):
                for q, v in ((1, .55), (3, .6), (5, .55), (7, .6)):
                    ev += strum(c, at + 4 * k + q * .5, .16, v, up=True, gap=.005, pick=(2, 6), mute=.5)
            return ev

        def boings(l, at, n):
            if l == "C":
                return [dict(b=at + 4 * k + q, m=40, w=w) for k in (1, 3) for q, w in ((0, (400, 1500, 600)), (.5, (600, 2100, 900)), (1, (1500, 500, 400)), (2, (400, 2300, 700)), (3, (900, 500, 1700)))]
            return [dict(b=at + 4 * k + 3, m=40, w=((500, 1900, 700), (1600, 600, 400))[k // 4]) for k in (3, 7)]
        d1 = s.hits(grid("8...|....|6..4|....", bars=48), lambda e: kick(e["id"], .5 + .4 * e["v"])) * .7
        return bus(s, [
            place(bass(s, over(b_part)), 0, gain=1.7), place(d1, 0, .1, ir),
            place(s.hits(over(horse), lambda e: coconut(e["id"], bool(e["low"]), e["v"])), -.4, .35, ir, .75),
            place(s.hits(grid("3353 3363", .25, bars=48), lambda e: shaker(e["id"], e["v"])), .5, .15, ir, .7),
            place(amp(chords(s, over(scratch), soft=.28, damp=.22), 1.2), .45, .45, sp, .26),
            place(s.hits(over(boings), lambda e: jaw_harp(e["m"], .5, 1, e["w"])), .15, .35, ir, .95)], gain[0])

    def layer2():
        def train(l, at, n):                                       # brushes going like a small steam engine
            ev = [dict(b=at, on="crash", v=.75)]
            for k in range(8):
                o = at + 4 * k
                if l == "C" and k < 4:
                    if k % 2 == 0: ev += [dict(b=o + q, on="tom", m=m, v=.8) for q, m in ((0, 5), (1.5, 5), (3, 9))]
                    continue
                ev += [dict(b=o + q, on="kick", v=v) for q, v in ((0, 1), (1.5, .5), (2, .9), (3.5, .45))]
                if k == 7:
                    ev += [dict(b=o + 2 + q * .25, on="tom" if q > 2 else "snare", m=[9, 9, 9, 9, 5, 5, 0, -3][q], v=.55 + .05 * q) for q in range(8)]
                    ev += [dict(b=o + 1, on="snare", v=.9)]
                else:
                    ev += [dict(b=o + q * .25, on="snare", v=(.95 if q in (4, 12) else .34 if q % 2 == 0 else .20)) for q in range(16) if q % 4 or q in (4, 12)]
            return ev

        def ringing(l, at, n):
            ev = []
            for k, c in enumerate(CHORDS[l].split()):
                o = at + 4 * k
                if l == "C" and k < 4:
                    if k % 2 == 0: ev += strum("e5", o + 3, 1.0, .85)
                    continue
                ev += strum(c, o, .9, .85) + strum(c, o + 1.5, .4, .6, True) + strum(c, o + 2, .9, .8) + strum(c, o + 3.5, .4, .6, True)
            return ev

        def hands(l, at, n):
            if l == "C":
                return [dict(b=at + 4 * k + q, v=v) for k in (1, 3) for q, v in ((0, .9), (.75, .7), (1.5, .9), (2.5, .8), (3, 1))]
            return [dict(b=at + 4 * k + q, v=.8) for k in (1, 3, 5) for q in (1, 2.5, 3)]
        ev = over(train)
        return bus(s, [*kit(s, ev, ir, SEATS), place(amp(chords(s, over(ringing), soft=.32, ring=1.9), 1.5), .5, .6, sp, .42),
                       place(s.hits(over(hands), lambda e: clap(e["id"], e["v"], 7)), -.45, .7, far, .9),
                       place(s.hits(grid(".5.5.5.7", .5, bars=48), lambda e: tambourine(e["id"], e["v"])), .6, .2, ir, .6)], gain[1])

    def layer3():
        def lead(l, at, n):
            t = TUNE[l]
            return tune(t[min(n % 2, len(t) - 1)], at=at, v=.85)
        low = over(lambda l, at, n: [] if l == "B" else lead(l, at, n))
        high = over(lambda l, at, n: lead(l, at, n) if l == "B" else [])
        under = [{**e, "n": e["n"] - 12, "v": .7} for e in high]
        g = amp(s.strings(sorted(low + under, key=lambda e: e["b"]), soft=.46, ring=3.8, damp=.28, pick=.16, pickup=.2), 1.6, 1.0, 3900)
        w = whistler(s, high)
        return bus(s, [place(g, -.12, .95, sp), place(w, .15, .75, far, 1.15)], gain[2])

    def layer4():
        def tremolo(l, at, n):
            ev = []
            t = TUNE[l]
            for e in tune(t[min(n % 2, len(t) - 1)], at=at):
                up = {"A": 12, "B": 0, "C": 12}[l]
                for q in range(int(round(e["len"] / .97 * 4))):
                    ev.append(dict(b=e["b"] + q * .25, n=e["n"] + up, len=.25, v=.8 if q % 2 == 0 else .6))
            return ev

        def stabs(l, at, n):
            ev = []
            for k, c in enumerate(CHORDS[l].split()):
                top = [x for x in band.SHAPES[c] if x][-3:]
                hits_ = [(2, .4), (2.75, .3), (3.5, .4)] if l == "C" and k < 4 else [(0, 3.7)] if l == "B" else [(.5, .3), (1.5, .3), (2.5, .3), (3.25, .3), (3.5, .4)]
                ev += [dict(b=at + 4 * k + q, n=x, len=d, v=.7) for q, d in hits_ for x in top]
            return ev

        def rolls(l, at, n):
            ev = [dict(b=at, on="crash", v=.9), dict(b=at + 16, on="crash", v=.8)]
            for k in range(8):
                if l == "B" or k % 4 == 3:
                    ev += [dict(b=at + 4 * k + q * .25, on="tom", m=[0, 0, 0, 5, 0, 0, 0, 5, 0, 0, 0, 7, 9, 9, 5, 2][q], v=.42 + .3 * (q % 4 == 0)) for q in range(16)]
            return ev

        def clack(e):                                              # castanets
            r = rng(f"cast{e['id'] % 9}")
            q = 1450 * r.uniform(.95, 1.05)
            return modes([q, q * 1.5, q * 2.3], [.028, .02, .014], [1, .7, .5], .06, .0002) * e["v"] * .5
        cast = grid("8..68.6. 8.6868.6", .25, bars=48)
        return bus(s, [place(amp(s.strings(over(tremolo), soft=.32, ring=2.0, damp=.28, pick=.12), 1.5, 1.0, 4200), .4, .65, sp, .75),
                       place(s.hits(over(stabs), lambda e: organ(e["n"], e["len"] * s.beat, e["v"])), -.55, .25, ir, .5),
                       *kit(s, over(rolls), ir, SEATS), place(s.hits(cast, clack), .65, .3, ir, .8)], gain[3])

    def layer5():
        horn = dict(
            A="""e3 - - - - - f3 -  | e3 - - - b2 - - -   | f3 - - - - - a3 -   | e3 - - - - - - -
                 a3 - - - - - c4 -  | b3 - - - g3 - - -   | f3 - - - a3 - f3 -  | e3 - - - - - - -""",
            B="""a3 - - - e3 - a3 - | c4 - - - - - - -    | g3 - - - d3 - g3 -  | b3 - - - - - - -
                 f3 - - - c3 - f3 - | a3 - - - - - - -    | e3 - - - f3 - - -   | e3 - - - - - - -""",
            C="""e3! . . f3! . . e3! - | . . . . . . . . | e3! . . f3! . . g3! - | . . . . . . . .
                 a3 - - - - - e3 -  | g3 - - - - - d3 -   | f3 - - - a3 - c4 -  | b3 - - - e3 - - -""")

        def shell(e):
            f, d = float(hz(e["n"])), e["len"] * s.beat + .06
            return conch([(0, f * .93), (.05, f), (d, f)], d, e["v"], int(e["n"]))

        def boom(l, at, n):
            ev = []
            for k in range(8):
                o = at + 4 * k
                if l == "C" and k in (1, 3):
                    ev += [dict(b=o + q, on=w, v=1) for q, w in ((0, "hoo"), (.75, "ha"), (1.5, "hoo"), (2.5, "ha"), (3, "ha"))]
                    continue
                ev += [dict(b=o + q, on="big", v=v) for q, v in ((0, 1), (1.5, .6), (2, .85))]
                ev += [dict(b=o + 3, on="anvil", v=.9)] + ([dict(b=o + 3.5, on="anvil", v=.55)] if k % 2 else [])
            return ev

        def voice(e):
            out = np.zeros(secs(.34))
            q = rng(e["on"] + str(e["id"] % 5))
            for k in range(5):
                f = (82, 98, 123, 165, 196)[k] * q.uniform(.98, 1.02) * (1 if e["on"] == "hoo" else 1.12)
                v = "u" if e["on"] == "hoo" else "a"
                add(out, say(q, [(0, v), (.24, v)], [(0, f * 1.15), (.24, f * .9)], [(0, 0), (.02, 1), (.14, .7), (.24, 0)], .24, q.uniform(.78, 1), .25), q.uniform(0, .02), .3)
            return lp(out, 2600)
        ev = over(boom)
        pick_ = lambda *w: [e for e in ev if e["on"] in w]
        low = over(lambda l, at, n: [dict(b=at + 4 * k + q * .25, n=midi(ROOT[c]) + (0 if midi(ROOT[c]) >= 40 else 12), len=.25, v=.9 if q % 4 == 0 else .55, mute=.35)
                                     for k, c in enumerate(CHORDS[l].split()) if not (l == "C" and k in (1, 3)) for q in range(16) if q % 4 != 1])
        return bus(s, [place(s.hits(over(lambda l, at, n: tune(horn[l], at=at, v=.8)), shell), -.25, .5, far, 1.3),
                       place(amp(s.strings(low, soft=.5, ring=1.6, damp=.34, pick=.2), 1.8, 0, 2600), .45, .45, sp, .5),
                       place(s.hits(pick_("big"), lambda e: tom(-9, e["id"], e["v"]) + .6 * tom(-4, e["id"], e["v"])), .1, .35, ir, .55),
                       place(s.hits(pick_("anvil"), lambda e: anvil(e["id"], e["v"])), .5, .6, far, .55),
                       place(s.hits(pick_("hoo", "ha"), voice), -.1, .7, ir, 1.4)], gain[4])

    names = ("1_groove", "2_drive", "3_tune", "4_wild", "5_boss")
    make_layer = (layer1, layer2, layer3, layer4, layer5)
    return {f"redwater_{names[k]}": make_layer[k]() for k in range(5) if only in (None, k + 1)}


GAIN = (-25.0, -23.0, -23.5, -25.5, -24.0)                         # the same as on the coast
TRACKS.clear()
TRACKS.update({f"redwater_{k}": (lambda k=k: layers(GAIN, k)) for k in (1, 2, 3, 4, 5)})

if __name__ == "__main__":
    for t in TRACKS:
        if not sys.argv[1:] or any(t.startswith(w) for w in sys.argv[1:]):
            print(make(t), flush=True)
