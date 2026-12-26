"""The corn field. The band has bought dungarees.
  corn     a barn dance in G: a banjo, a jug, a washboard, a fiddle, and a cow who knows when it's her turn
  corn_b   half as fast and twice as muddy: a stomp in E minor with a harmonica. The hens are the choir"""
from places_band import *

ONE = lambda: Piece("corn", "A A B C A B", dict(A="g g c g g em d g", B="c g d g c g am d", C="g g c c d d g d"), dict(
    A=("""g4! a4 b4 d5 e5 d5 b4 g4  | a4 b4 d5 - b4 g4 e4 d4   | e4! g4 c5 - e5 d5 c5 a4  | b4 g4 d4 g4 b4 - d5 -
          g5! - e5 d5 b4 d5 e5 g5  | f#5 e5 b4 - g4 b4 e5 -   | d5 c5 a4 f#4 d4 f#4 a4 c5 | b4 - g4! - g4 . . .""",
       """g4! a4 b4 d5 e5 d5 b4 g4  | a4 b4 d5 - b4 g4 e4 d4   | e4! g4 c5 - e5 d5 c5 a4  | b4 g4 d4 g4 b4 - d5 -
          g5! - e5 d5 b4 d5 e5 g5  | f#5 e5 b4 - g4 b4 e5 -   | d5 f#5 a5 f#5 d5 c5 a4 f#4 | g4! . d5 . g5! - . ."""),
    B=("""e5 - - g5 - - e5 -       | d5~ - - - b4 - g4 -      | a4 - - d5 - - f#5 -      | g5~ - - - - - d5 -
          e5 - - g5 - - c5 -       | b4 - d5 - g5 - d5 -      | c5 - e5 - a5 - e5 -      | d5! - f#5 - a5 - - -""",),
    C=("""g4! . b4 . d5! - . .     | . . . . . . . .          | c5! . e5 . g5! - . .     | . . . . . . . .
          d5! . f#5 . a5! - . .    | . . . . . . . .          | g5 e5 d5 b4 d5 b4 a4 g4  | a4 - d4 - f#4 - a4 -""",)))
TWO = lambda: Piece("corn_b", "A A B C A B", dict(A="em em g g a a em em", B="c g d em c g b7 b7", C="em em em em g a em b7"), dict(
    A=("""e5! - - d5 b4 - - .       | g4 a4 b4 . . . . .        | d5! - - b4 g4 - - .      | a4 b4 g4 . . . . .
          c#5! - - e5 a4 - - .      | c#5 e5 g5 . . . . .       | e5! - d5 b4 a4 - g4 -    | e4! - - - . . . .""",
       """e5! - - d5 b4 - - .       | g4 a4 b4 . . . . .        | d5! - - b4 g4 - - .      | a4 b4 g4 . . . . .
          c#5! - - e5 a4 - - .      | c#5 e5 g5 . . . . .       | b4 - d5 - e5 - g5 -      | e5! - - - . . b4 d5"""),
    B=("""g5 - - - e5 - c5 -        | d5~ - - - b4 - - -        | f#5 - - - d5 - a4 -      | b4~ - - - - - d5 -
          e5 - - - c5 - e5 -        | g5~ - - - d5 - - -        | f#5 - - - d#5 - b4 -     | a5! - f#5 - d#5 - b4 -""",),
    C=("""e4! . g4 . a4 . b4! .     | . . . . . . . .           | e4! . g4 . a4 . e5! .    | . . . . . . . .
          d5 - b4 - g4 - b4 -       | c#5 - a4 - e4 - a4 -      | b4 - g4 - e4 - g4 -      | f#4 - a4 - b4! - - -""",)))

barn = lambda: hall("the barn", .7, 4200)
field = lambda: hall("the field", 1.2, 3200)
ROLL = (0, 2, 3, 1, 2, 3, 0, 3)                                    # three fingers, eight notes, never the same finger twice


def pick(c):
    """Four banjo strings in the middle of the neck, and the short high one that never changes."""
    x = [n + (12 if n < 55 else 0) for n in top(c, 3)]
    return sorted(x) + [79]


def roll(p, step=.5, v=.8, up=0, stops=False):
    return p.bars(lambda l, k, c, o: [] if p.hold(l, k) and not stops else [dict(b=o + q * step, n=pick(c)[ROLL[q % 8]] + (up if ROLL[q % 8] < 3 else 0), len=step * 1.6, v=v if q % 3 == 0 else v * .72) for q in range(int(4 / step))])


def animals(p):
    ev = p.bars(lambda l, k, c, o: [dict(b=o + .25, w=("moo", "hens", "moo")[k // 2], j=k)] if p.hold(l, k) else [dict(b=o + 3, w="cluck", j=k)] if l == "A" and k in (3, 7) else [])

    def say_(e):
        if e["w"] == "moo": return moo(e["j"] // 4, 1.0)
        out = np.zeros(secs(1.5))
        for q, g in ((0, 0), (.1875, 0), (.375, 0), (.75, 1)) if e["w"] == "hens" else ((0, 0), (.1875, 0)): add(out, cluck(e["id"] + int(q * 10), 1.0, bool(g)), q)
        return out
    return p.play(ev, say_, .2, .45, field(), .62)


def one1(p):
    chop = p.bars(lambda l, k, c, o: [] if p.hold(l, k) else [e for q in (1, 3) for e in strum(c, o + q, .16, .7, gap=.006, pick=(2, 6), mute=.45)])
    return [p.tuned(p.bars(lambda l, k, c, o: [] if p.hold(l, k) else [dict(b=o, n=root(c), len=.8, v=1), dict(b=o + 2, n=root(c) + (7 if root(c) < 44 else -5), len=.8, v=.85)] + ([dict(b=o + 3, n=root(c) + 4 - 1 * (c[-1] == "m"), len=.35, v=.7), dict(b=o + 3.5, n=root(c) + 5, len=.35, v=.75)] if k % 4 == 3 else [])),
                    jug, 0, .15, barn(), 1.1),
            p.bass([(0, 0, .9, .35), (4, 7, .9, .4)], .75), place(banjo(p.s, roll(p)), .3, .3, barn(), .80), place(amp(chords(p.s, chop, soft=.25, damp=.2), 1.1), -.5, .3, p.sp, .50),
            p.play(grid("7.36 7.36", .25, bars=48), lambda e: washboard(e["id"], e["v"], e["id"] % 3 == 1), -.45, .2, barn(), 1.7),
            p.play(grid("9...|....|7...|....", bars=48), lambda e: kick(e["id"], .5 + .4 * e["v"]), 0, .1, None, .6), animals(p)]


def one2(p):
    def beat(l, k, c, o):
        ev = [dict(b=o, on="crash", v=.7)] if k == 0 else []
        if p.hold(l, k): return ev
        if l == "C" and k < 5: return ev + [dict(b=o + q, on=w, v=.95) for q, w in ((0, "kick"), (1, "snare"), (2, "kick"))]
        ev += [dict(b=o + q, on="kick", v=v) for q, v in ((0, 1), (2, .95))]
        return ev + p.fill(o) + [dict(b=o + 1, on="snare", v=.9)] if k == 7 else ev + [dict(b=o + q * .25, on="snare", v=(.95 if q in (4, 12) else .5 if q % 4 == 2 else .22)) for q in range(16) if q % 4]  # brushes, like a train that's late
    feet = p.bars(lambda l, k, c, o: [dict(b=o + q, v=v) for q, v in ((2, .8), (2.5, .8), (3, 1))] if p.hold(l, k) else [dict(b=o + q, v=.8) for q in (1, 3)])
    return [*p.kit([e for e in p.bars(beat)] + p.bars(lambda l, k, c, o: [] if p.hold(l, k) else [dict(b=o + q, on="snare", v=.95) for q in (1, 3)] if k != 7 and not (l == "C" and k < 5) else [])),
            p.ringing([(0, .8, .8), (1, .5, .7), (2, .8, .8), (3, .5, .7)]), p.play(feet, lambda e: clap(e["id"], e["v"], 8), -.45, .6, barn(), .9),
            p.tuned(p.bars(lambda l, k, c, o: [] if p.hold(l, k) else [dict(b=o + q, n=top(c, 2)[0], j=0, len=.3, v=.6) for q in (.5, 1.5, 2.5, 3.5)]), lambda n, d, v, i: fiddle(n, d, v, i, 0, n + 4 if n % 12 in (0, 2, 7) else n + 3), .5, .35, barn(), .40),
            p.play(grid(".5.5.5.7", .5, bars=48), lambda e: tambourine(e["id"], e["v"]), .6, .2, None, .6)]


def one3(p):
    ev = p.lead()
    return [p.tuned(ev, lambda n, d, v, i: fiddle(n, d, v, i, 1.5 if v > .9 else 0), -.12, .5, barn(), 1.3), place(banjo(p.s, [{**e, "n": e["n"] - 12, "v": .7} for e in p.lead("A", "C")], 2), .3, .3, barn(), .55),
            p.tuned([{**e, "n": e["n"] - 12, "v": .6} for e in p.lead("B")], lambda n, d, v, i: reed(n, d, v, i, (0.0,), .4, .9, True), .4, .5, barn(), .75)]


def one4(p):
    saw = p.bars(lambda l, k, c, o: [] if p.hold(l, k) else [dict(b=o + q * .25, n=top(c, 3)[(0, 1, 2, 1)[q % 4]] + (12 if top(c, 3)[0] < 57 else 0), len=.24, v=.85 if q % 4 == 0 else .55) for q in range(16)] if l == "B" or k % 2 else [])
    yee = p.over(lambda l, at, n: [dict(b=at + 28, v=1)])

    def haw(e):
        r = rng(f"yee{e['id'] % 5}")
        out = np.zeros(secs(.9))
        for k in range(3): add(out, say(r, [(0, "i"), (.3, "i"), (.36, "a"), (.75, "o")], [(0, 330), (.25, 620 * r.uniform(.9, 1.1)), (.36, 560), (.75, 300)], [(0, 0), (.05, .8), (.28, 1), (.33, .4), (.42, 1), (.75, 0)], .75, r.uniform(.85, 1.1), .15), r.uniform(0, .05), .4)
        return out
    return [place(banjo(p.s, roll(p, .25, .85, 12, True), 4), .4, .35, barn(), 1.0), p.tuned(saw, fiddle, -.5, .35, barn(), .70), p.picking(.1, .35), *p.rolls(), p.play(yee, haw, -.2, .6, field(), .7),
            p.play(grid("8.5. 8.5. 8.5. 8686", .25, bars=48), lambda e: cowbell(e["id"], e["v"], 640), .6, .2, None, .4)]


def hens(p, long):
    """The whole hen house has an opinion."""
    ev = p.bars(lambda l, k, c, o: [dict(b=o + q, g=g) for q, g in ((0, 0), (.5, 0), (1, 0), (1.5, 1), (3, 0), (3.5, 0))] if p.hold(l, k) else [dict(b=o + q, g=g) for q, g in ((2, 0), (2.5, 0), (3, 1))] if k % long == long - 1 else [])

    def flock(e):
        out = np.zeros(secs(.45))
        for j in range(4): add(out, cluck(e["id"] + 2 * j, 1.0, bool(e["g"])), .014 * j * (1 + e["g"]), .6)
        return out
    return p.play(ev, flock, -.1, .6, barn(), .95)


def one5(p):
    return [*p.boss(lambda n, d, v, i: conch([(0, hz(n) * .93), (.05, float(hz(n))), (d + .06, float(hz(n)))], d + .06, v, int(n)), ((0, 0, .9), (1, 0, .4), (2, 1, 1.8)), ((0, 1), (1, .55), (2, .9), (3, .6)), wide=barn()), hens(p, 2),
            p.tuned(p.bars(lambda l, k, c, o: [] if p.hold(l, k) else [dict(b=o + q, n=root(c), len=d, v=.9) for q, d in ((0, .8), (2, .8), (3, .4), (3.5, .4))]), jug, .3, .3, barn(), .95),
            p.tuned(p.bars(lambda l, k, c, o: [] if p.hold(l, k) or k % 2 else [dict(b=o, n=root(c) + 12, len=7.5, v=.8)]), lambda n, d, v, i: fiddle(n, d, v, i, 2, n + 7), .5, .5, barn(), .6)]


def two1(p):
    answer = p.bars(lambda l, k, c, o: [dict(b=o + 1.5 + q * .25, n=pick(c)[j] - 12 * (j == 0), len=.4, v=.85) for q, j in enumerate((0, 1, 2, 3, 2, 1, 3, 2, 1, 0))] if (l == "A" and k in (1, 3, 5)) or p.hold(l, k) else [dict(b=o + q, n=pick(c)[j], len=.6, v=.55) for q, j in ((.5, 1), (1.5, 2), (2.5, 3), (3.5, 1))])
    boots = p.bars(lambda l, k, c, o: [dict(b=o, on="kick", v=1), dict(b=o + 1.5, on="kick", v=.55), dict(b=o + 2, on="clap", v=.55)])
    steps = [(0, 0, 1.8, .15), (3, 0, .8, .4), (4, 3, .8, .3), (5, 5, .8, .3), (6, 7, .9, .3), (7, 10, .8, .4)]
    return [p.bass([(s_, u, l_, m) for s_, u, l_, m in steps if u != 3], 1.2), place(banjo(p.s, answer), .3, .35, barn(), .85), *p.kit(boots), animals(p),
            p.tuned(p.bars(lambda l, k, c, o: [] if p.hold(l, k) else [dict(b=o, n=root(c), len=1.2, v=1), dict(b=o + 1.5, n=root(c), len=.4, v=.7), dict(b=o + 3, n=root(c) + 7 - 12 * (root(c) > 43), len=.8, v=.85)]), jug, 0, .2, barn(), 1.0),
            p.play(p.bars(lambda l, k, c, o: [dict(b=o + q, u=u, v=v) for q, u, v in ((0, 0, .5), (.5, 1, .4), (1, 0, .6), (1.5, 1, .5), (2, 0, .95), (2.75, 1, .4), (3, 0, .6), (3.5, 1, .6))]), lambda e: washboard(e["id"], e["v"], bool(e["u"])), -.45, .25, barn(), 2.1)]


def two2(p):
    def beat(l, k, c, o):
        ev = [dict(b=o, on="crash", v=.75)] if k == 0 else []
        if p.hold(l, k): return ev
        ev += [dict(b=o + q, on="kick", v=v) for q, v in ((0, 1), (.5, .5), (1.5, .75), (3.5, .6))] + [dict(b=o + 2, on="snare", v=1)]
        return ev + p.fill(o) if k == 7 else ev + [dict(b=o + 3.25, on="snare", v=.3)] + [dict(b=o + q * .5, on="hat", v=.75 if q % 2 == 0 else .4) for q in range(8)]
    stomp = p.bars(lambda l, k, c, o: [dict(b=o + q, v=v) for q, v in ((0, .8), (.5, .8), (2, 1))])
    return [*p.kit(p.bars(beat)), p.ringing([(0, 1.4, .85), (1.5, .4, .6), (2, 1.6, .8)]), p.play(stomp, lambda e: clap(e["id"], e["v"], 9), -.45, .7, barn(), .9),
            p.play(p.bars(lambda l, k, c, o: [dict(b=o + q, v=v) for q, v in ((0, 1), (.5, .7), (2, 1))]), lambda e: slap(e["id"], e["v"]) + lp(slap(e["id"] + 3, e["v"]), 300), .3, .5, barn(), .9),
            p.play(grid("7...5...7..55...", .25, bars=48), lambda e: cowbell(e["id"], e["v"], 480), .5, .3, None, .55)]


def two3(p):
    harp = lambda n, d, v, i: reed(n, d, v, i, (0.0, 3.0), 1.3 if v > .9 else .3, .85, True)
    return [p.tuned(p.lead(), harp, -.1, .55, barn(), 1.4), p.tuned([{**e, "n": e["n"] - 5 + (e["n"] % 12 in (0, 9)) , "v": .5} for e in p.lead("B") if (e["n"] - 5) % 12 in (0, 2, 4, 7, 9, 11)], fiddle, .4, .5, barn(), 1.1), p.guitar(p.lead(up=-12), .3, .55)]


def two4(p):
    ev = p.bars(lambda l, k, c, o: [dict(b=o + q, n=top(c, 2)[0] + 12 * (top(c, 2)[0] < 57), len=d, v=.85) for q, d in ((0, .3), (.5, .3), (1.5, .4), (2.5, .3), (3, .8))])
    return [place(banjo(p.s, roll(p, .25, .85, 0, True), 4), .4, .35, barn(), 1.0), p.tuned(ev, lambda n, d, v, i: fiddle(n, d, v, i, 1.5, n + 7), -.5, .4, barn(), .75), p.picking(.1, .45, 0), *p.rolls(),
            p.play(grid("7.7.7.7.", .5, bars=48), lambda e: tambourine(e["id"], e["v"]), .6, .2, None, .7)]


def two5(p):
    return [*p.boss(lambda n, d, v, i: conch([(0, hz(n) * .9), (.09, float(hz(n))), (d + .06, float(hz(n)))], d + .06, v, int(n)), ((0, 0, 1.4), (1.5, 0, .4), (2, 1, 1.9)), ((0, 1), (.5, .55), (2, 1)), wide=barn()), hens(p, 4),
            p.tuned(p.bars(lambda l, k, c, o: [] if p.hold(l, k) else [dict(b=o + q, n=root(c), len=d, v=.9) for q, d in ((0, .4), (.5, .4), (2, 1.2))]), jug, .3, .3, barn(), 1.0),
            p.tuned(p.bars(lambda l, k, c, o: [] if p.hold(l, k) or k % 2 else [dict(b=o, n=root(c) + 12, len=7.5, v=.8)]), lambda n, d, v, i: fiddle(n, d, v, i, 2, n + 7), .5, .5, barn(), .6)]


SET = {"corn": (ONE, (one1, one2, one3, one4, one5)), "corn_b": (TWO, (two1, two2, two3, two4, two5))}
register(SET)
if __name__ == "__main__":
    main()
