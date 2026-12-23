"""The second piece for each map. One piece of 72 seconds has to fill twenty minutes otherwise.

Same tempo, 48 bars, key and five layers as the first piece, so the game can go from one to the other on any 48-bar line, and every weapon
that's in tune stays in tune. What's different is the mood:
  coast      the band's second set: rolling toms, a riff that jumps, and a chorus with its feet in the water
  redwater   half as fast, although the clock says otherwise: the skeletons play the xylophone, guess on what
  dam        a polka. The king finds it beneath him, and his foot disagrees
Every melody was written for this game."""
import sys
from music import *
import band
from dam import drip, recorder, timpani
from redwater import anvil, coconut, jaw_harp, whistler

SET = dict(
    battle=dict(form="A A B C A B", chords=dict(A="em g a c em g a b7", B="g d em c g d c d", C="em em em em am am c d"),
        A=("""e5! - b4 - g4 a4 b4 -  | d5! - b4 - g4 - a4 b4  | c#5! - a4 - e4 - a4 c#5 | e5~ - - - d5 - c5 -
              b4! - e5 - g5! - f#5 e5 | d5 - b4 - d5 - g5 -   | a5! - - g5 e5 - c#5 -   | d#5 - f#5 - b4 - - -""",
           """e5! - b4 - g4 a4 b4 -  | d5! - b4 - g4 - a4 b4  | c#5! - a4 - e4 - a4 c#5 | e5~ - - - d5 - c5 -
              b4! - e5 - g5! - f#5 e5 | d5 - b4 - d5 - g5 -   | a5! - g5 e5 - c#5 a4 -  | b4 - d#5 - f#5/ - - -"""),
        B=("""b4 - - d5 - - g5 -     | f#5~ - - - - - a4 -    | g4 - - b4 - - e5 -      | d5 - c5 - g4 - - -
              b4 - - d5 - - g5 -     | a5~ - - - f#5 - d5 -   | e5 - - g5 - - e5 -      | f#5 - - - d5 - a4 -""",),
        C=("""e3! . e3* g3 . a3 - .  | . . . . . . . .        | e3! . e3* g3 . b3 - .   | . . . . . . . .
              a3! - c4 - e4 - a4 -   | g4 - e4 - c4 - a3 -    | c4! - e4 - g4 - c5 -    | d5! - - c5 a4 - f#4 -""",)),
    redwater=dict(form="A A B A C B", chords=dict(A="em em f f em em dm em", B="c c g g am am f e5", C="e5 e5 f f e5 e5 am f"),
        A=("""e5! e5 - b4 c5 b4 a4 g4 | b4! - - g4 a4 b4 - .   | c5! c5 - a4 f4 a4 c5 a4 | a4! - - f4 g4 a4 - .
              e5! e5 - b4 c5 b4 a4 g4 | b4 - d5 - e5 - g5 -    | f5! - e5 d5 - a4 d5 -   | e5! . b4 . e4! - . .""",
           """e5! e5 - b4 c5 b4 a4 g4 | b4! - - g4 a4 b4 - .   | c5! c5 - a4 f4 a4 c5 a4 | a4! - - c5 d5 c5 - .
              e5! - g5 - e5 - b4 -   | d5 - b4 - g4 - b4 -     | a4! - d5 - f5 - d5 -    | e5! . e5 . e5! - . ."""),
        B=("""e5 - - - g5 - e5 -     | c5~ - - - - - d5 e5    | d5 - - - b4 - g4 -      | b4~ - - - - - c5 d5
              c5 - - - e5 - a4 -     | e5~ - - - - - d5 c5    | a4 - - c5 - - f5 -      | e5~ - - - - - - -""",),
        C=("""e4! . e4 f4 . e4 . .   | . . b4! . b4! . . .    | f4! . f4 g4 . f4 . .    | . . c5! . c5! . . .
              e4! . e4 f4 . g4 . .   | . . b4! . d5! . . .    | a4! - c5 - e5 - c5 -    | f4! - a4 - c5 - a4 -""",)),
    dam=dict(form="A A B C A B", chords=dict(A="em b7 em am em b7 c b7", B="g d g c am em b7 b7", C="c c g g am am b7 b7"),
        A=("""e5! b4 e5 - g5 - f#5 e5 | d#5 - f#5 - b4 - - -   | e5! b4 e5 - g5 - b5 -   | a5 - g5 f#5 e5 - c5 -
              b4! - e5 - g5 - e5 -   | f#5 - d#5 - b4 - a4 -  | g4 - c5 - e5 - g5 -     | f#5! - d#5 - b4 - . .""",
           """e5! b4 e5 - g5 - f#5 e5 | d#5 - f#5 - b4 - - -   | e5! b4 e5 - g5 - b5 -   | a5 - g5 f#5 e5 - c5 -
              b4! - e5 - g5 - e5 -   | f#5 - d#5 - b4 - d#5 - | e5 - g5 - c5 - e5 -     | d#5! . f#5 . b5! - . ."""),
        B=("""b4 - d5 - g5 - d5 -    | a4 - d5 - f#5 - d5 -   | b4 - d5 - g5 - b5 -     | a5~ - - g5 e5 - c5 -
              c5 - e5 - a5 - e5 -    | b4 - e5 - g5 - e5 -    | d#5 - f#5 - a5 - f#5 -  | b5! - a5 - f#5 - d#5 -""",),
        C=("""g4 - - - c5 - - -      | e5~ - - - - - d5 c5    | b4 - - - d5 - - -       | g5~ - - - - - f#5 e5
              a4 - - - c5 - - -      | e5~ - - - - - - -      | d#5 - - - f#5 - - -     | a5/ - - - b4 - - -""",)))
for k_, m_ in SET.items():                                          # eight bars of eight steps each, or the band falls apart
    for l_ in "ABC":
        assert len(m_["chords"][l_].split()) == 8, (k_, l_)
        for t_ in m_[l_]:
            assert all(len(b_.split()) == 8 for b_ in t_.replace("\n", "|").split("|") if b_.strip()), (k_, l_, [len(b_.split()) for b_ in t_.replace("\n", "|").split("|")])
            assert len([b_ for b_ in t_.replace("\n", "|").split("|") if b_.strip()]) == 8, (k_, l_)

band.SHAPES["e5"] = (40, 47, 52, None, 59, 64)
R2 = {**ROOTS, "e5": "e2"}


def layers(where, gain, only):
    m = SET[where]
    s = Song(where + "_b", 160, 48)
    ir, sp = STEREO_ROOM(), springs()
    big = {"battle": lambda: hall("the bay", 1.0, 4200), "redwater": lambda: hall("canyon", 1.3, 3400), "dam": lambda: hall("throne room", 1.0, 3600)}[where]()
    form, ch = m["form"].split(), {l: c.split() for l, c in m["chords"].items()}
    stop = lambda l, k: l == "C" and k < 4 and where != "dam"        # the bars where the band holds its breath
    gap = lambda l, k: stop(l, k) and k % 2 == 1

    def over(part):
        out, seen = [], {}
        for k, l in enumerate(form):
            out += part(l, k * 32, seen.get(l, 0))
            seen[l] = seen.get(l, 0) + 1
        return out

    def bars(part):
        """part(letter, bar in the section, chord, first beat)"""
        return over(lambda l, at, n: [e for k, c in enumerate(ch[l]) for e in part(l, k, c, at + 4 * k)])
    lead = lambda l, at, n: tune(m[l][min(n % 2, len(m[l]) - 1)], at=at, v=.85)
    low_ = lambda c: midi(R2[c]) + (0 if midi(R2[c]) >= 40 else 12)
    drums_ = lambda ev: kit(s, ev, ir, SEATS)

    def spinet(ev, **kw):
        a = s.strings(ev, soft=.10, ring=1.5, damp=.16, pick=.07, pickup=.09, noise=.10, **kw)
        return peak_eq(hp(a, 260), 2300, 3, 1.0)

    def layer1():
        line = dict(
            battle=[(0, 0, 1.9, .15), (3, 0, .9, .40), (4, 12, .9, .35), (5, 7, .9, .45), (6, 0, .9, .40), (7, 7, .9, .45)],
            redwater=[(0, 0, 2.6, .10), (3, 0, .9, .40), (4, 7, 1.8, .20), (6, 12, 1.6, .25)],
            dam=[(0, 0, .8, .35), (2, 7, .8, .40), (4, 0, .8, .35), (6, 7, .8, .40), (7, 5, .45, .5)])[where]
        held = [(0, 0, .9, .25), (2, 0, .5, .60), (3, 3 if where == "battle" else 1, .9, .30)]
        b = bars(lambda l, k, c, o: [] if gap(l, k) else bassline(R2[c], held if stop(l, k) else line, o))
        off = {"battle": ((1, .5), (3, .65), (5, .5), (7, .6)), "redwater": ((2, .6), (6, .7), (7, .4)), "dam": ((1, .7), (3, .7), (5, .7), (7, .7))}[where]
        gt = bars(lambda l, k, c, o: [] if stop(l, k) else [e for q, v in off for e in strum(c, o + q * .5, .16, v, up=q % 2 == 1, gap=.005, pick=(2, 6), mute=.5)])
        parts = [place(bass(s, b), 0, gain=1.7), place(amp(chords(s, gt, soft=.27, damp=.2), 1.2), .45, .4, sp, .32)]
        if where == "battle":                                       # hand drums, and a vibraphone looking out to sea
            parts += [place(s.hits(grid("9...|..5.|7...|..6.", bars=48), lambda e: kick(e["id"], .5 + .4 * e["v"])) * .72, 0, .1, ir),
                      place(s.hits(grid("7..5 ..6. 7..5 .686", .25, bars=48), lambda e: tom((14, 14, 9, 14)[e["id"] % 4], e["id"], .55 * e["v"])), -.4, .3, ir, .8),
                      place(s.hits(grid("3353 3363", .25, bars=48), lambda e: shaker(e["id"], e["v"])), .5, .15, ir, .7),
                      place(s.hits(bars(lambda l, k, c, o: [] if stop(l, k) else [dict(b=o + q, m=[x for x in SHAPES[c] if x][j] + 12, v=v) for q, j, v in ((.5, -1, .8), (1.5, -2, .6), (2.0, -3, .7))] if k % 2 else []), lambda e: vibes(e["m"], 1.4, e["v"])), -.25, .5, big, .30)]
        elif where == "redwater":                                   # a slow walk, a rattlesnake and somebody with a steel tongue
            parts += [place(s.hits(grid("9...|....|..6.|....", bars=48), lambda e: kick(e["id"], .5 + .4 * e["v"])) * .72, 0, .1, ir),
                      place(s.hits(bars(lambda l, k, c, o: [dict(b=o + q, low=w, v=v) for q, w, v in ((0, 1, .9), (1.5, 0, .6), (2, 1, .85), (3, 0, .7), (3.5, 0, .5))]), lambda e: coconut(e["id"], bool(e["low"]), e["v"])), -.4, .35, ir, .75),
                      place(s.hits(bars(lambda l, k, c, o: [dict(b=o + 2 + q * .125, v=.25 + .04 * q) for q in range(12)] if k % 4 == 1 else []), lambda e: shaker(e["id"], e["v"])), .55, .3, ir, 1.0),
                      place(s.hits(bars(lambda l, k, c, o: [dict(b=o + q, w=w) for q, w in (((0, (400, 1500, 600)), (.5, (600, 2100, 900)), (2, (1500, 500, 400)), (3, (400, 2300, 700))) if gap(l, k) else ((3, (500, 1900, 700)),) if k % 2 else ())]), lambda e: jaw_harp(40, .5, 1, e["w"])), .15, .35, ir, .95)]
        else:                                                       # oom, pah, drip
            parts += [place(s.hits(grid("9...|....|8...|....", bars=48), lambda e: kick(e["id"], .5 + .4 * e["v"])) * .7, 0, .1, ir),
                      place(s.hits(grid("..6...6...6...66", .25, bars=48), lambda e: rim(e["id"], e["v"])), -.3, .5, ir, .7),
                      place(s.hits(bars(lambda l, k, c, o: [dict(b=o + q, m=[x for x in SHAPES[c] if x][-1 - j] + 24, v=v) for q, j, v in (((.5, 0, .9), (1.75, 1, .5), (2.5, 2, .8)) if k % 2 == 0 else ((.5, 0, .9), (3, 1, .6)))]), lambda e: drip(e["id"], e["m"], e["v"])), -.45, 1.0, big, .85),
                      place(spinet(bars(lambda l, k, c, o: [dict(b=o + q + .5, n=x + 12, len=.4, v=.5) for q in (0, 1, 2, 3) for x in [y for y in SHAPES[c] if y][-3:]])), .42, .45, big, .42)]
        return bus(s, parts, gain[0])

    def layer2():
        def beat(l, k, c, o):
            ev = [dict(b=o, on="crash", v=.75)] if k == 0 else []
            if stop(l, k):
                if gap(l, k): return ev
                return ev + [dict(b=o + q, on="tom", m=t, v=.85) for q, t in ((0, 5), (1, 5), (1.5, 9), (2.5, 0))]
            if where == "battle":                                   # everything on the toms, like somebody falling downstairs in time
                ev += [dict(b=o + q * .5, on="tom", m=(0, 0, 5, 0, 0, 5, 0, 5)[q], v=(.85, .45, .6, .75, .45, .6, .8, .5)[q]) for q in range(8)]
                ev += [dict(b=o + q, on="kick", v=v) for q, v in ((0, 1), (1.5, .5), (2, .85))] + [dict(b=o + q, on="snare", v=v) for q, v in ((1, .95), (3, 1), (3.5, .4))]
            elif where == "redwater":                               # half as fast, twice as cool
                ev += [dict(b=o + q, on="kick", v=v) for q, v in ((0, 1), (1.5, .7), (3.5, .5))] + [dict(b=o + 2, on="snare", v=1), dict(b=o + 3.25, on="snare", v=.3)]
                ev += [dict(b=o + q * .5, on="ride" if l == "B" else "hat", v=.75 if q % 2 == 0 else .4) for q in range(8)]
            else:
                ev += [dict(b=o + q, on="kick", v=v) for q, v in ((0, 1), (2, .9))] + [dict(b=o + q + .5, on="snare", v=(.75, .9, .75, .95)[q]) for q in range(4)] + [dict(b=o + 3.25, on="snare", v=.4)]
                ev += [dict(b=o + q, on="hat", v=.6) for q in range(4)]
            if k == 7: ev += [dict(b=o + 2 + q * .25, on="tom" if q > 1 else "snare", m=(9, 9, 9, 7, 5, 2, 0, -3)[q], v=.55 + .05 * q) for q in range(8)]
            return ev
        hits_ = {"battle": ((0, 1.2, .8), (1.5, .8, .6), (3, .9, .75)), "redwater": ((0, 1.8, .85), (2, 1.6, .8)), "dam": ((0, .8, .75), (1.5, .4, .55), (2, .8, .75), (3.5, .4, .6))}[where]
        ring = bars(lambda l, k, c, o: ([] if gap(l, k) else strum(c, o + 3, .9, .8)) if stop(l, k) else [e for q, d, v in hits_ for e in strum(c, o + q, d, v, up=q % 1 > 0)])
        hands = bars(lambda l, k, c, o: [dict(b=o + q, v=v) for q, v in ((0, .9), (1, .8), (1.5, .8), (2.5, 1))] if gap(l, k) else [dict(b=o + q, v=.8) for q in {"battle": (1, 3), "redwater": (2, 2.75), "dam": (3, 3.5)}[where]] if k % 2 else [])
        parts = [*drums_(bars(beat)), place(amp(chords(s, ring, soft=.3, ring=2.1), 1.5), .55, .55, sp, .42), place(s.hits(hands, lambda e: clap(e["id"], e["v"], 7)), -.45, .8, big, .9)]
        if where == "dam": parts.append(place(s.hits(bars(lambda l, k, c, o: [dict(b=o + q, m=low_(c) + u, v=v) for q, u, v in ((0, 0, .9), (2, 7 if low_(c) < 44 else -5, .7))]), lambda e: timpani(e["m"], e["id"], e["v"])), -.15, .5, big, .7))
        if where == "battle": parts.append(place(s.hits(grid(".5.7.5.7", .5, bars=48), lambda e: tambourine(e["id"], e["v"])), .6, .2, ir, .6))
        return bus(s, parts, gain[1])

    def layer3():
        ev = over(lead)
        part = lambda *w: over(lambda l, at, n: lead(l, at, n) if l in w else [])
        gtr = lambda e, **k: amp(s.strings(e, **{**dict(soft=.34, ring=3.2, damp=.26, pick=.13, pickup=.17), **k}), 1.6, 1.4, 4300)
        if where == "battle":                                       # two guitars, and in the chorus the second one sings along
            third = {c: [x % 12 for x in SHAPES[c] if x] for c in SHAPES}

            def below(l, at, n):                                    # the next chord note under the tune
                return [{**e, "n": next(x for x in range(e["n"] - 3, e["n"] - 13, -1) if x % 12 in third[ch[l][int((e["b"] - at) // 4)]]), "v": e["v"] * .8} for e in lead(l, at, n)] if l == "B" else []
            return bus(s, [place(gtr(ev), -.12, .85, sp), place(gtr(over(below)), .35, .85, sp, .36)], gain[2])
        if where == "redwater":
            bones = s.hits(part("A", "C"), lambda e: marimba(e["n"] + 12, .45, e["v"]) + .5 * marimba(e["n"], .45, e["v"]))
            rattle = s.hits(part("A", "C"), lambda e: coconut(e["id"], False, .25 * e["v"]))
            under = [{**e, "n": e["n"] - 12, "v": .7} for e in part("B")] + [{**e, "n": e["n"] - 12, "v": .5} for e in part("A") if e["b"] % 32 >= 16]
            return bus(s, [place(bones, .10, .55, big, 1.3), place(rattle, .10, .3, ir, .6), place(gtr(sorted(under, key=lambda e: e["b"]), soft=.46), -.25, .95, sp, .8), place(whistler(s, part("B")), .15, .75, big, 1.0)], gain[2])
        flute = lambda e_, o, k: s.hits(e_, lambda e: recorder(e["n"], e["len"] * s.beat, e["id"] + 3 * k, 1.0, o))
        return bus(s, [place(flute(part("A", "B"), 0.0, 0), .25, .7, big, .85), place(flute(part("B"), .12, 1), .5, .7, big, .5),
                       place(gtr([{**e, "n": e["n"] - 12, "v": e["v"] * (1 if e["b"] % 192 // 32 == 3 else .75)} for e in ev]), -.2, .85, sp, .9)], gain[2])

    def layer4():
        fast = []
        for e in over(lead):
            up = 12 if e["n"] < 72 else 0
            fast += [dict(b=e["b"] + q * .25, n=e["n"] + up, len=.25, v=.8 if q % 2 == 0 else .6) for q in range(int(round(e["len"] / .97 * 4)) or 1)]
        stab = {"battle": ((0, .3), (1.5, .3), (3, .6)), "redwater": ((1, .3), (1.5, .3), (3, .3), (3.5, .3)), "dam": ((.5, .25), (1.5, .25), (2.5, .25), (3.5, .25))}[where]
        st = bars(lambda l, k, c, o: [dict(b=o + q, n=x, len=d, v=.7) for q, d in (((2, .4), (2.5, .4), (3.5, .4)) if gap(l, k) else () if stop(l, k) else ((0, 3.7),) if l == "B" else stab) for x in [y for y in SHAPES[c] if y][-3:]])
        fill = bars(lambda l, k, c, o: ([dict(b=o, on="crash", v=.9)] if k in (0, 4) else []) + ([dict(b=o + q * .25, on="tom", m=(0, 0, 7, 0, 0, 7, 0, 0, 5, 5, 9, 5, 9, 7, 5, 2)[q], v=.42 + .3 * (q % 4 == 0)) for q in range(16)] if k % 4 == 3 or (l == "B" and k % 2) else []))
        if where == "dam":
            runs = bars(lambda l, k, c, o: [dict(b=o + q * .25, n=([y for y in SHAPES[c] if y][-3:] * 2)[(0, 1, 2, 1, 2, 0, 1, 2)[q % 8]] + 12 + 12 * (q % 8 in (4, 6)), len=.24, late=.004, v=.8 if q % 4 == 0 else .55) for q in range(16)])
            fast = [e for e in fast if e["b"] % 192 // 32 == 3]
            parts = [place(spinet(runs), .40, .45, big, 1.0), place(amp(s.strings(fast, soft=.32, ring=2.0, damp=.28, pick=.12), 1.5, 1.0, 4200), -.35, .6, sp, .5)]
        else: parts = [place(amp(s.strings(fast, soft=.32, ring=2.0, damp=.27, pick=.12), 1.5, 1.0, 4200), .4, .6, sp, .75)]
        if where == "redwater": parts.append(place(s.hits(bars(lambda l, k, c, o: [dict(b=o + q * .25, m=([y for y in SHAPES[c] if y][-4:] * 2)[(0, 2, 1, 3)[q % 4]] + 12, v=.7 if q % 4 == 0 else .45) for q in range(16)] if not stop(l, k) else []), lambda e: marimba(e["m"], .3, e["v"])), -.35, .4, big, .55))
        return bus(s, parts + [place(s.hits(st, lambda e: organ(e["n"], e["len"] * s.beat, e["v"])), -.55, .25, ir, .5), *drums_(fill),
                               place(s.hits(grid("7.7.7.7.", .5, bars=48), lambda e: tambourine(e["id"], e["v"])), .6, .2, ir, .75)], gain[3])

    def layer5():
        def horns(l, at, n):                                        # from chord to chord by the shortest way, and up in the last bars
            ev, last = [], 52
            for k, c in enumerate(ch[l]):
                tones = sorted({x % 12 for x in SHAPES[c] if x})
                near = lambda want: min((x for x in range(45, 65) if x % 12 in tones), key=lambda x: abs(x - want))
                a, b = near(last + (3 if k % 4 == 1 else -2 if k % 4 == 3 else 0)), near(last + (7 if k % 4 == 3 else 4))
                o = at + 4 * k
                if gap(l, k): continue
                if stop(l, k): ev += [dict(b=o + q, n=x, len=d, v=.95) for q, x, d in ((0, a, .45), (1.5, a, .45), (3, b, .95))]
                elif where == "battle": ev += [dict(b=o, n=a, len=2.9, v=.8), dict(b=o + 3, n=b, len=.95, v=.8)]
                elif where == "redwater": ev += [dict(b=o, n=a, len=3.8, v=.8)] if k % 2 == 0 else [dict(b=o, n=a, len=1.9, v=.8), dict(b=o + 2, n=b, len=1.9, v=.8)]
                else: ev += [dict(b=o, n=a, len=.8, v=.9), dict(b=o + 1, n=a, len=.8, v=.7), dict(b=o + 2, n=b, len=1.9, v=.85)]
                last = a
            return ev

        def shell(e):
            f, d = float(hz(e["n"])), e["len"] * s.beat + .06
            return conch([(0, f * .93), (.05, f), (d, f)], d, e["v"], int(e["n"]))
        low = bars(lambda l, k, c, o: [] if gap(l, k) else [dict(b=o + q * .25, n=low_(c), len=.25, v=.9 if q % 4 == 0 else .55, mute=.35) for q in range(16) if where == "battle" or q % 4 != 1])
        thump = {"battle": ((0, 1), (1.5, .6), (3, .85)), "redwater": ((0, 1), (.5, .5), (2, .95)), "dam": ((0, 1), (1, .55), (2, .9), (3, .55))}[where]
        boom = bars(lambda l, k, c, o: [] if gap(l, k) else [dict(b=o + q, m=low_(c), v=v) for q, v in thump] + ([dict(b=o + 3 + q * .25, m=low_(c), v=.45 + .12 * q) for q in range(4)] if k % 4 == 3 else []))
        choir = bars(lambda l, k, c, o: [dict(b=o + q, on=w, v=1) for q, w in ((0, "hoo"), (1, "ha"), (1.5, "ha"), (2.5, "hoo"), (3, "ha"))] if gap(l, k) else [dict(b=o + q, on="ha", v=.8) for q in (2, 3)] if k % 4 == 3 else [])

        def voice(e):
            out, q = np.zeros(secs(.34)), rng(e["on"] + str(e["id"] % 5))
            for k in range(5):
                f = (82, 98, 123, 165, 196)[k] * q.uniform(.98, 1.02) * (1 if e["on"] == "hoo" else 1.12)
                v = "u" if e["on"] == "hoo" else "a"
                add(out, say(q, [(0, v), (.24, v)], [(0, f * 1.15), (.24, f * .9)], [(0, 0), (.02, 1), (.14, .7), (.24, 0)], .24, q.uniform(.78, 1), .25), q.uniform(0, .02), .3)
            return lp(out, 2600)

        def drum(e):
            x = tom(-9, e["id"], e["v"])
            add(x, timpani(e["m"], e["id"], .8 * e["v"])[:len(x)] if where == "dam" else .6 * tom(-4, e["id"], e["v"]), 0)
            return x
        parts = [place(s.hits(over(horns), shell), -.25, .45, big, 1.3), place(amp(s.strings(low, soft=.5, ring=1.6, damp=.34, pick=.2), 1.8, 0, 2600), .45, .45, sp, .5),
                 place(s.hits(boom, drum), .1, .35, ir, .58), place(s.hits(choir, voice), -.1, .7, ir, 1.4)]
        if where == "redwater": parts.append(place(s.hits(bars(lambda l, k, c, o: [dict(b=o + q, v=v) for q, v in ((2, .9), (3.5, .5))]), lambda e: anvil(e["id"], e["v"])), .5, .6, big, .5))
        return bus(s, parts, gain[4])

    names = ("1_groove", "2_drive", "3_tune", "4_wild", "5_boss")
    return {f"{where}_b_{names[only - 1]}": (layer1, layer2, layer3, layer4, layer5)[only - 1]()}


GAIN = (-25.0, -23.0, -23.5, -25.5, -24.0)                         # the same as the first pieces
TRACKS.clear()
TRACKS.update({f"{w}_b_{k}": (lambda w=w, k=k: layers(w, GAIN, k)) for w in SET for k in (1, 2, 3, 4, 5)})

if __name__ == "__main__":
    import time
    from concurrent.futures import ProcessPoolExecutor
    t = time.time()
    with ProcessPoolExecutor(int(os.environ.get("WORKERS", 2))) as p:
        for q in p.map(make, [t for t in TRACKS if not sys.argv[1:] or any(t.startswith(w) for w in sys.argv[1:])], chunksize=1): print(q, f"{time.time() - t:.0f} s", flush=True)
