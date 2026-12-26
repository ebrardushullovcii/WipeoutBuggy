"""The ski valley. The hut is open, and the band has been in there since breakfast.
  ski     stamping and slapping in G: an accordion, cow bells, an alphorn, and somebody who yodels because nobody stopped them
  ski_b   the black run: a gallop in E minor with sleigh bells, a glockenspiel and brass. Don't look down"""
from places_band import *

ONE = lambda: Piece("ski", "A A B C A B", dict(A="g d g c g d d g", B="c g d g c g d d7", C="g g d d em em c d"), dict(
    A=("""d5! b4 d5 g5 - d5 b4 .     | c5! a4 c5 f#5 - c5 a4 .    | b4 d5 g5 b5 - g5 d5 .      | e5 - c5 - g4 - e5 -
          d5! b4 d5 g5 - d5 b4 .     | a4 d5 f#5 a5 - f#5 d5 .    | c5 - a4 - f#4 - a4 -       | g4! - b4 - g4! . . .""",
       """d5! b4 d5 g5 - d5 b4 .     | c5! a4 c5 f#5 - c5 a4 .    | b4 d5 g5 b5 - g5 d5 .      | e5 - c5 - g4 - e5 -
          d5! b4 d5 g5 - d5 b4 .     | a4 d5 f#5 a5 - f#5 d5 .    | c5 - a4 - f#4 - a4 -       | g5! . d5 . g4! . . ."""),
    B=("""g4 e5 c5 e5 g5 - e5 -      | d5 b4 d5 g5 b4 - - -       | a4 f#5 d5 f#5 a5 - f#5 -   | g5 d5 b4 d5 g4 - - -
          g4 e5 c5 e5 g5 - c6 -      | b5 g5 d5 g5 b4 - - -       | a4 f#5 d5 f#5 a5 - c6 -    | a5 - f#5 - d5 - - -""",),
    C=("""g4! - d4 - g4 - b4 -       | . . . . . . . .            | a4! - d4 - f#4 - a4 -      | . . . . . . . .
          b4! - e4 - g4 - b4 -       | e5 - - - b4 - g4 -         | c5 - g4 - e5 - c5 -        | d5! - a4 - f#4 - d4 -""",)))
TWO = lambda: Piece("ski_b", "A A B C A B", dict(A="em b7 em b7 am em b7 em", B="g d c g am em b7 b7", C="em em am am d d b7 b7"), dict(
    A=("""e5! g5 b5 g5 e5 - b4 -     | d#5! f#5 a5 f#5 d#5 - b4 - | e5! g5 b5 g5 e5 - g5 -     | f#5 a5 f#5 d#5 b4 - - -
          c5! e5 a5 e5 c5 - a4 -     | b4! e5 g5 e5 b4 - g4 -     | a4 b4 d#5 f#5 a5 - f#5 -   | g5! - e5 - e4! - . .""",
       """e5! g5 b5 g5 e5 - b4 -     | d#5! f#5 a5 f#5 d#5 - b4 - | e5! g5 b5 g5 e5 - g5 -     | f#5 a5 f#5 d#5 b4 - - -
          c5! e5 a5 e5 c5 - a4 -     | b4! e5 g5 e5 b4 - g4 -     | a4 b4 d#5 f#5 a5 - f#5 -   | e5! . b4 . e5! - . ."""),
    B=("""b4 - d5 - g5~ - - -        | a5 - f#5 - d5 - - -        | g5 - e5 - c5 - e5 -        | d5~ - - - b4 - - -
          c5 - e5 - a5~ - - -        | g5 - e5 - b4 - - -         | d#5 - - f#5 - - b5 -       | a5! - f#5 - d#5 - b4 -""",),
    C=("""e4! . e4 g4 b4! - . .      | . . . . . . . .            | a4! . a4 c5 e5! - . .      | . . . . . . . .
          d5! . d5 f#5 a5! - . .     | . . . . . . . .            | b5 - a5 - f#5 - d#5 -      | b4 - d#5 - f#5! - - -""",)))

hut = lambda: hall("the hut", .6, 4400)
valley = lambda: hall("the valley", 2.2, 3000)
BELLS = (67, 74, 71, 79)


def far(x):
    """The mountain on the other side answers, quieter and later."""
    out = np.zeros(len(x) + secs(1.6))
    for t, g in ((0, 1), (.75, .38), (1.5, .16)): add(out, x if t == 0 else lp(x, 2200, 1), t, g)
    return out


def herd(p, gain):
    ev = p.bars(lambda l, k, c, o: [dict(b=o + q, n=BELLS[j], len=1, v=v) for q, j, v in (((0, 0, .8), (1.75, 1, .5), (2.5, 2, .6)) if k % 2 == 0 else ((.5, 3, .5), (2, 0, .7), (3.25, 1, .5)))])
    return p.tuned(ev, lambda n, d, v, i: alp_bell(n, round(v, 2), i % 5), .5, .5, valley(), gain)


def one1(p):
    calls = p.bars(lambda l, k, c, o: [dict(b=o + q, n=n, len=d, v=.8) for q, n, d in ((0, 67, .22), (.25, 76, .22), (.5, 71, .22), (.75, 79, .9), (2, 74, .22), (2.25, 79, 1.0))] if p.hold(l, k) else [dict(b=o + q, n=n, len=d, v=.7) for q, n, d in ((2, 67, .24), (2.25, 74, .24), (2.5, 71, .24), (2.75, 79, 1.0))] if l == "A" and k in (3, 7) else [])
    hello = p.over(lambda l, at, n: [dict(b=at + q, n=m, len=d, v=.8) for q, m, d in ((0, 55, .45), (.5, 62, .45), (1, 67, 2.6))] if l == "A" else [])
    boots = p.bars(lambda l, k, c, o: [dict(b=o + q, v=v) for q, v in ((1, .8), (3, .8), (3.5, .7))] if k % 2 else [dict(b=o + q, v=v) for q, v in ((1, .8), (2.5, .5), (3, .9))])
    return [p.bass([(0, 0, .9, .3), (4, 7, .9, .35)], 1.5), p.tuned(p.bars(lambda l, k, c, o: [] if p.hold(l, k) else [dict(b=o + q, n=x, len=.32, v=v) for q, v in ((1, .8), (3, .8), (3.5, .5)) for x in top(c, 3)]), accordion, .35, .3, hut(), 1.0),
            p.tuned(hello, alphorn, -.35, .8, valley(), .26), p.tuned(calls, lambda n, d, v, i: far(yodel(n, d, v, i)), -.2, .5, valley(), .62), herd(p, .55), p.play(boots, lambda e: slap(e["id"], e["v"]), -.4, .4, hut(), 1.5),
            p.play(grid("9...|....|8...|....", bars=48), lambda e: kick(e["id"], .5 + .4 * e["v"]), 0, .1, None, .7), p.play(grid("..5...5...5...55", .25, bars=48), lambda e: shaker(e["id"], e["v"]), .55, .2, None, .8)]


def one2(p):
    def beat(l, k, c, o):
        ev = [dict(b=o, on="crash", v=.75)] if k == 0 else []
        if p.hold(l, k): return ev
        ev += [dict(b=o + q, on="kick", v=v) for q, v in ((0, 1), (1, .7), (2, 1), (3, .7))] + [dict(b=o + q, on="snare", v=v) for q, v in ((1, .9), (3, 1), (3.5, .5))]
        return ev + p.fill(o) if k == 7 else ev + [dict(b=o + q * .5, on="hat", v=.45 if q % 2 == 0 else .8) for q in range(8)]
    dance = p.bars(lambda l, k, c, o: [dict(b=o + q * .25, v=.6 + .4 * (q % 4 == 0)) for q in (0, 1, 2, 4, 6, 8, 9, 10, 12, 14)] if p.hold(l, k) else [dict(b=o + q, v=.8) for q in (1, 1.5, 3)] if k % 2 else [])
    return [*p.kit(p.bars(beat)), p.ringing([(0, .6, .7), (1, .4, .8), (2, .6, .7), (3, .4, .8)]), p.play(dance, lambda e: clap(e["id"], e["v"], 7), -.45, .6, hut(), .75), p.play(dance, lambda e: slap(e["id"], e["v"]), .2, .5, hut(), 1.0),
            p.tuned(p.bars(lambda l, k, c, o: [] if p.hold(l, k) else [dict(b=o, n=root(c), len=.7, v=.9), dict(b=o + 2, n=root(c) + (7 if root(c) < 44 else -5), len=.7, v=.8)]), jug, 0, .2, hut(), .75), p.play(grid("..6...6...6...6.", .25, bars=48), lambda e: sleigh(e["id"], e["v"]), .6, .2, None, .5)]


def one3(p):
    box = p.lead("A")
    third = [{**e, "n": e["n"] - (3 if (e["n"] - 3) % 12 in (0, 2, 4, 6, 7, 9, 11) else 4), "v": .55} for e in p.lead("A")]
    return [p.tuned(box, accordion, -.15, .45, hut(), 1.15), p.tuned(third, accordion, .3, .45, hut(), .8), p.tuned(p.lead("B"), lambda n, d, v, i: yodel(n, d, v, i), -.05, .6, valley(), .85),
            p.tuned(p.lead("B", up=-12), accordion, .35, .4, hut(), .6), p.tuned(p.lead("C"), alphorn, -.1, .7, valley(), .48), p.guitar(p.lead(up=-12), .4, .30)]


def one4(p):
    run = p.bars(lambda l, k, c, o: [] if p.hold(l, k) else [dict(b=o + q * .25, n=(top(c, 3) + [top(c, 3)[0] + 12])[(0, 1, 2, 3, 2, 1, 2, 3)[q % 8]] + 12, len=.24, v=.8 if q % 4 == 0 else .55) for q in range(16)])
    juchu = p.over(lambda l, at, n: [dict(b=at + 30, n=74, len=.4, v=1), dict(b=at + 30.5, n=83, len=1.2, v=1)])
    return [p.tuned(run, accordion, .4, .35, hut(), .9), p.tuned(run[::2], lambda n, d, v, i: glock(n, d, v, i), -.4, .4, hut(), .7), p.tuned(juchu, lambda n, d, v, i: far(yodel(n, d, v, i)), -.2, .6, valley(), .6), p.picking(.1, .40, 0), *p.rolls(),
            p.play(grid("7.7.7.7.", .5, bars=48), lambda e: sleigh(e["id"], e["v"]), .6, .2, None, .9)]


def clockwork(p, gain):
    """Tick, tock, and on the last bar the door flies open"""
    t = p.bars(lambda l, k, c, o: [dict(b=o + q, w=q % 2 == 0, v=.9) for q in range(4)] + ([dict(b=o + q, w=q % 1 == 0, v=.6) for q in (2.5, 3.5)] if k % 4 == 3 else []))
    c_ = p.bars(lambda l, k, c, o: [dict(b=o + q) for q in ((0, 2) if p.hold(l, k) else (2,))] if p.hold(l, k) or k == 7 else [])
    return [p.play(t, lambda e: tock(e["id"], e["v"], bool(e["w"])), .45, .5, hut(), 2 * gain), p.play(c_, lambda e: cuckoo(e["id"], .9), .1, .5, hut(), .9)]


def hoo(p):
    ev = p.bars(lambda l, k, c, o: [dict(b=o + q, c=c, d=d, w=w) for q, d, w in ((1, .25, "o"), (3, .25, "o"))] if p.hold(l, k) else [dict(b=o + q, c=c, d=.24, w="o") for q in (2, 3)] if k % 2 else [])
    return p.play(ev, lambda e: choir(tuple(x - 12 for x in top(e["c"], 4)), e["d"], 1, e["w"], e["id"], .82), -.1, .6, hut(), 1.3)


def one5(p):
    return [*p.boss(alphorn, ((0, 0, 1.8), (2, 1, 1.8)), ((0, 1), (1, .55), (2, .95), (3, .55)), kettle=True, wide=valley()), hoo(p), *clockwork(p, .9),
            p.tuned(p.bars(lambda l, k, c, o: [] if p.hold(l, k) else [dict(b=o + q, n=root(c) + u, len=.8, v=.9) for q, u in ((0, 12), (1, 12), (2, 7))]), lambda n, d, v, i: brass(n, d, v, i), .3, .5, hut(), .8)]


def two1(p):
    gallop = [(0, 0, .9, .3), (1, 0, .45, .6), (1.5, 0, .45, .6), (2, 7, .9, .4), (3, 0, .45, .6), (3.5, 0, .45, .6), (4, 0, .9, .3), (5, 0, .45, .6), (5.5, 0, .45, .6), (6, 7, .9, .4), (7, 12, .9, .4)]
    ice = p.bars(lambda l, k, c, o: [] if p.hold(l, k) else [dict(b=o + q, n=top(c, 3)[j] + 24, len=1, v=v) for q, j, v in ((0, 2, .8), (.75, 1, .5), (1.5, 0, .7), (2.5, 1, .55), (3, 2, .7))])
    wind = p.over(lambda l, at, n: [dict(b=at + 24, v=.8)])

    def gust(e):
        d = 4.0
        t = tline(d)
        return svf(pink(rng(f"gust{e['id'] % 3}"), len(t), -1), 500 + 900 * np.sin(np.pi * t / d) ** 2 + 120 * np.sin(TAU * .9 * t), 3.5)[1] * np.sin(np.pi * t / d) ** 2 * .5
    echo_ = p.bars(lambda l, k, c, o: [dict(b=o + q, n=n, len=d, v=.8) for q, n, d in ((0, 71, .3), (.375, 79, .7), (1.5, 76, .3), (1.875, 83, 1.0))] if p.hold(l, k) else [])
    return [p.bass(gallop, 1.5), p.play(grid("9.67 9.67", .25, bars=48), lambda e: sleigh(e["id"], e["v"]), .5, .25, None, 1.0), p.tuned(ice, glock, -.35, .5, valley(), .62), herd(p, .38), p.play(wind, gust, -.1, .3, valley(), .7), p.tuned(echo_, lambda n, d, v, i: far(yodel(n, d, v, i)), .1, .5, valley(), .7),
            p.tuned(p.bars(lambda l, k, c, o: [] if p.hold(l, k) else [dict(b=o + q, n=x, len=.25, v=.7) for q in (.5, 1.5, 2.5, 3.5) for x in top(c, 3)]), accordion, .4, .3, hut(), .36),
            p.play(grid("9...|....|8...|..5.", bars=48), lambda e: kick(e["id"], .5 + .4 * e["v"]), 0, .1, None, .7)]


def two2(p):
    def beat(l, k, c, o):
        ev = [dict(b=o, on="crash", v=.8)] if k == 0 else []
        if p.hold(l, k): return ev + [dict(b=o + q * .25, on="snare", v=.35 + .04 * q) for q in range(16)]
        ev += [dict(b=o + q, on="kick", v=v) for q, v in ((0, 1), (.75, .45), (1.5, .55), (2, .95), (2.75, .45))]
        return ev + p.fill(o) + [dict(b=o + 1, on="snare", v=.9)] if k == 7 else ev + [dict(b=o + q, on="snare", v=v) for q, v in ((1, .95), (1.75, .4), (2.5, .35), (3, 1), (3.5, .45), (3.75, .5))] + [dict(b=o + q * .5, on="ride" if l == "B" else "hat", v=.8 if q % 2 == 0 else .5) for q in range(8)]
    pah = p.bars(lambda l, k, c, o: [] if p.hold(l, k) else [dict(b=o + q, n=x, len=d, v=.65) for q, d in ((0, .5), (1.5, .3), (3, .5)) for x in top(c, 3)] if k % 2 else [])
    return [*p.kit(p.bars(beat)), p.ringing([(0, .8, .8), (1.5, .4, .6), (2, .8, .8), (3.5, .4, .6)]), p.tuned(pah, brass, -.5, .45, valley(), .7), p.play(p.bars(lambda l, k, c, o: [dict(b=o + q, v=.8) for q in (1, 2.5, 3)] if k % 2 else []), lambda e: clap(e["id"], e["v"], 6), -.45, .7, hut(), .8)]


def two3(p):
    return [p.tuned(p.lead("A", "C"), accordion, -.15, .45, hut(), 1.1), p.tuned(p.lead("A"), glock, .3, .5, valley(), .75), p.tuned(p.lead("B"), brass, -.1, .55, valley(), 1.0), p.tuned(p.lead("B", up=0), lambda n, d, v, i: yodel(n, d, .7 * v, i), .3, .6, valley(), .8),
            p.guitar(p.lead(up=-12), .4, .42)]


def two4(p):
    run = p.bars(lambda l, k, c, o: [] if p.hold(l, k) else [dict(b=o + q * .25, n=(top(c, 3) + [top(c, 3)[0] + 12])[(3, 2, 1, 0, 1, 2, 3, 2)[q % 8]] + 12, len=.24, v=.8 if q % 4 == 0 else .55) for q in range(16)])
    slide = p.over(lambda l, at, n: [dict(b=at + 14, v=1), dict(b=at + 30, v=1)])

    def whee(e):                                                    # somebody passes on the left, not quite on purpose
        r = rng(f"whee{e['id'] % 4}")
        return far(say(r, [(0, "w"), (.06, "i"), (.7, "i")], [(0, 420), (.2, 900), (.7, 380)], [(0, 0), (.04, 1), (.5, .8), (.7, 0)], .7, 1.2, .15))
    return [p.tuned(run, glock, .4, .4, hut(), 1.0), p.tuned(run, accordion, -.45, .35, hut(), .6), p.picking(.1, .55, 0), p.play(slide, whee, -.4, .6, valley(), .35), *p.rolls(), p.play(grid("7575 7575", .25, bars=48), lambda e: sleigh(e["id"], e["v"]), .6, .2, None, .8)]


def two5(p):
    deep = lambda n, d, v, i: add(alphorn(n, d, v, i), brass(n, d, .6 * v, i), 0)
    return [*p.boss(deep, ((0, 0, .9), (1, 0, .4), (1.5, 0, .4), (2, 1, 1.8)), ((0, 1), (.75, .5), (1.5, .6), (2, .95), (3, .6)), kettle=True, wide=valley()), hoo(p), *clockwork(p, .9)]


SET = {"ski": (ONE, (one1, one2, one3, one4, one5)), "ski_b": (TWO, (two1, two2, two3, two4, two5))}
register(SET)
if __name__ == "__main__":
    main()
