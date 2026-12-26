"""The cruise ship. The band plays on the pool deck and is paid in cocktails.
  ship     calypso in G: steel pans, hand drums, and a ship's horn that thinks it's part of the band
  ship_b   the captain's dinner: a mambo in E minor, with a trumpet behind a plunger and a bosun's pipe"""
from places_band import *

ONE = lambda: Piece("ship", "A A B C A B", dict(A="g c d g em am d g", B="c c g g am d g d7", C="em em c c am am d d7"), dict(
    A=("""d5! . b4 . d5 g5 - e5    | - e5 . c5 e5 - g4 .      | a4! . f#4 a4 . d5 - c5   | - b4 . g4 b4 - d5 .
          g5! . e5 . g5 b5 - a5    | - g5 e5 c5 - e5 a4 .     | f#5 . f#5 e5 . d5 c5 a4  | b4 - g4! . . d5 e5 f#5""",
       """d5! . b4 . d5 g5 - e5    | - e5 . c5 e5 - g4 .      | a4! . f#4 a4 . d5 - c5   | - b4 . g4 b4 - d5 .
          g5! . e5 . g5 b5 - a5    | - g5 e5 c5 - e5 a4 .     | f#5 . f#5 e5 . d5 c5 a4  | g5! . d5 . g4! - . ."""),
    B=("""e5 - - g5 - - c5 -       | e5~ - - - - - d5 c5      | b4 - - d5 - - g5 -       | d5~ - - - - - b4 d5
          c5 - - e5 - - a5 -       | f#5 - - e5 - - d5 -      | b4 . d5 . g5 . b5 .      | a5! - f#5 - d5 - c5 -""",),
    C=("""e4! . g4 . b4 . e5! -    | . . . . . . . .          | e4! . g4 . c5 . e5! -    | . . . . . . . .
          c5! . a4 . c5 . e5 -     | g5 - e5 - c5 - a4 -      | d5! . f#5 . a5 . f#5 .   | c5 - a4 - f#4 - d4 -""",)))
TWO = lambda: Piece("ship_b", "A A B C A B", dict(A="em am b7 em em am b7 em", B="c d g em c d b7 b7", C="em em em em am am b7 b7"), dict(
    A=(""". e5 g5 . b5! - a5 g5    | a5 . e5 . c5 - - .       | . b4 d#5 . f#5! - a5 f#5 | g5 . e5 . b4 - - .
          . e5 g5 . b5! - a5 g5    | c6 - a5 - e5 - c5 -      | b4 . d#5 . f#5 . a5 .    | g5 f#5 e5! . . . . .""",
       """. e5 g5 . b5! - a5 g5    | a5 . e5 . c5 - - .       | . b4 d#5 . f#5! - a5 f#5 | g5 . e5 . b4 - - .
          . e5 g5 . b5! - a5 g5    | c6 - a5 - e5 - c5 -      | b4 . d#5 . f#5 . a5 .    | e5! . e5 . e5! - . ."""),
    B=("""g5 - - - e5 - c5 -       | f#5~ - - - - - d5 e5     | d5 - - - b4 - g4 -       | e5~ - - - - - - -
          c5 - - - e5 - g5 -       | a5~ - - - f#5 - d5 -     | d#5 - f#5 - a5 - f#5 -   | b5! - a5 - f#5 - d#5 -""",),
    C=("""e4! e4 . g4 . b4 . .     | . . . . . . . .          | e4! e4 . g4 . e5 . .     | . . . . . . . .
          a4! a4 . c5 . e5 . .     | a5 - g5 - e5 - c5 -      | b4! b4 . d#5 . f#5 . .   | b5 - a5 - f#5 - d#5 -""",)))

deck = lambda: hall("pool deck", .8, 4600)
sea = lambda: hall("open sea", 1.7, 3000)


def horn_calls(p, every=8):
    """toot, TOOOT at the start of a part, and in the bars where the band stops"""
    ev = p.over(lambda l, at, n: [dict(b=at, n=43, len=.55, v=.7), dict(b=at + 1, n=43, len=1.9, v=.85)] if l == "A" else [])
    ev += p.bars(lambda l, k, c, o: [dict(b=o, n=root(c), len=.5, v=.8), dict(b=o + 1, n=root(c), len=2.0, v=1)] if p.hold(l, k) else [])
    return p.tuned(ev, ship_horn, .1, .6, sea(), .48)


def one1(p):
    pans = p.bars(lambda l, k, c, o: [] if p.hold(l, k) else [dict(b=o + q, n=x + 12, v=v, len=.5) for q, v in ((.5, .5), (1.5, .75), (2.0, .45), (3.0, .7), (3.5, .5)) for x in top(c, 2)])
    riff = p.bars(lambda l, k, c, o: [dict(b=o + q, n=top(c, 3)[j] + 12, v=v, len=.5) for q, j, v in ((0, 0, .9), (.75, 1, .7), (1.5, 2, .85), (2.25, 1, .6), (3, 2, .7))] if k % 2 == 0 and l != "C" else [])
    drums_ = p.bars(lambda l, k, c, o: [dict(b=o + q, h=h, s=s, v=v) for q, h, s, v in ((0, 0, 0, .8), (.75, 1, 0, .5), (1, 1, 1, .7), (1.5, 0, 0, .8), (2, 1, 0, .5), (2.5, 1, 0, .6), (3, 1, 1, .8), (3.5, 0, 0, .75))])
    return [p.bass([(0, 0, 1.3, .2), (3, 7, 1.2, .25), (6, 12, 1.3, .3)]), horn_calls(p),
            p.tuned(pans, lambda n, d, v, i: steelpan(n, round(v, 2), i), .45, .5, deck(), .50), p.tuned(riff, lambda n, d, v, i: steelpan(n, v, i), .1, .5, deck(), .62),
            p.play(drums_, lambda e: conga(e["id"], e["v"], bool(e["h"]), bool(e["s"])), -.4, .35, None, 1.05),
            p.play(grid("9...|....|7...|..5.", bars=48), lambda e: kick(e["id"], .5 + .4 * e["v"]), 0, .1, None, .7),
            p.play(grid("7363 7364", .25, bars=48), lambda e: shaker(e["id"], e["v"]), .55, .15, None, .7),
            p.play(p.over(lambda l, at, n: [dict(b=at + 30, v=.7), dict(b=at + 30.5, v=.9)]), lambda e: ship_bell(e["id"], e["v"]), -.55, .7, deck(), .6)]


def one2(p):
    def beat(l, k, c, o):
        ev = [dict(b=o, on="crash", v=.75)] if k == 0 else []
        if p.hold(l, k): return ev
        if l == "C" and k < 4: return ev + [dict(b=o + q, on="tom", m=m, v=.85) for q, m in ((0, 5), (1, 5), (2, 9), (3, 0))]
        ev += [dict(b=o + q, on="kick", v=v) for q, v in ((0, 1), (1, .8), (2, 1), (3, .8))]                       # four on the floor of the pool
        ev += [dict(b=o + q, on="snare", v=v) for q, v in ((.75, .55), (1.5, .95), (2.75, .55), (3.5, .95))]
        ev += [dict(b=o + q * .5, on="ride" if l == "B" else "hat", v=.45 if q % 2 == 0 else .8) for q in range(8)]
        return ev[:-8] + p.fill(o) if k == 7 else ev
    hands = p.bars(lambda l, k, c, o: [dict(b=o + q, v=v) for q, v in ((.5, .8), (1.5, .8), (3, .9), (3.5, 1))] if p.hold(l, k) else [dict(b=o + q, v=.8) for q in (1.5, 3, 3.5)] if k % 2 else [])
    return [*p.kit(p.bars(beat)), p.ringing([(0, .6, .8), (1.5, .6, .75), (3, .8, .8)]), p.play(hands, lambda e: clap(e["id"], e["v"], 8), -.45, .8, deck(), .95),
            p.play(grid("8..5 ..7. 8.6. ..7.", .25, bars=48), lambda e: cowbell(e["id"], e["v"]), .5, .25, None, .55),
            p.play(grid("..7. ..7.", .5, bars=48), lambda e: timbale(e["id"], e["v"], e["id"] % 2 == 0), -.25, .3, None, .55)]


def one3(p):
    ev = p.lead()
    chorus = [{**e, "n": e["n"] - 12, "v": .55} for e in p.lead("B")]
    roll = [dict(b=e["b"] + q * .25, n=e["n"], v=.55, len=.25) for e in p.lead("B") if e["len"] > 1.4 for q in range(1, int(e["len"] * 4))]      # long notes are rolled, a pan can't hold them
    return [p.tuned(ev, lambda n, d, v, i: steelpan(n, round(v, 3), i), -.1, .55, deck(), 1.0), p.tuned(roll, lambda n, d, v, i: steelpan(n, v, i), .15, .6, deck(), .75), p.guitar(p.lead("A", "C", up=-12) + chorus, .3, .42)]


def one4(p):
    pans = p.bars(lambda l, k, c, o: [] if p.hold(l, k) else [dict(b=o + q * .25, n=(top(c, 3) + [top(c, 3)[0] + 12])[(0, 1, 2, 3, 2, 1, 2, 3, 1, 2, 3, 2, 1, 2, 3, 2)[q]] + 12, v=.8 if q % 3 == 0 else .55, len=.25) for q in range(16)])
    shouts = p.bars(lambda l, k, c, o: [dict(b=o + q, n=x + 12, len=d, v=.8) for q, d in ((0, .3), (.75, .3), (1.5, .8)) for x in top(c, 3)] if k % 2 else [])
    return [p.tuned(pans, lambda n, d, v, i: steelpan(n, v, i % 2), .4, .4, deck(), .85), p.tuned(shouts, brass, -.5, .4, deck(), .85), p.picking(.1, .4),
            *p.rolls(), p.play(grid("7.7.7.7.", .5, bars=48), lambda e: tambourine(e["id"], e["v"]), .6, .2, None, .7)]


def waiters(p):
    """The kitchen crew with its pots, and HEY"""
    ev = p.bars(lambda l, k, c, o: [dict(b=o + q, c=c, w=w) for q, w in ((0, "a"), (1, "a"), (2, "u"), (2.5, "a"), (3, "a"))] if p.hold(l, k) else [dict(b=o + q, c=c, w="a") for q in (2, 3)] if k % 4 == 3 else [])
    return p.play(ev, lambda e: choir(tuple(x - 12 for x in top(e["c"], 4)), .26, 1, e["w"], e["id"], .85), -.1, .6, deck(), 1.4)


def one5(p):
    pots = p.bars(lambda l, k, c, o: [dict(b=o + q, v=v) for q, v in ((1, .9), (2.5, .5), (3, .9))])
    return [*p.boss(lambda n, d, v, i: ship_horn(n - 12 if n > 52 else n, d, v, i), ((0, 0, 1.4), (1.5, 0, .4), (2, 1, 1.7)), ((0, 1), (1.5, .6), (2, .9), (3, .5)), wide=deck()), waiters(p),
            p.tuned(p.bars(lambda l, k, c, o: [] if p.hold(l, k) else [dict(b=o, n=root(c) + 12, len=1.4, v=.8), dict(b=o + 2, n=root(c) + 19, len=1.6, v=.8)]), brass, .3, .5, deck(), .7),
            p.play(pots, lambda e: cowbell(e["id"], e["v"], 410), .5, .5, deck(), .6)]


def two1(p):
    montuno = p.bars(lambda l, k, c, o: [] if p.hold(l, k) else [dict(b=o + q, n=x + 12, len=.4, v=v) for q, j, v in ((0, 2, .7), (.5, 0, .5), (1, 1, .55), (1.5, 2, .75), (2, 0, .45), (2.5, 1, .7), (3, 0, .45), (3.5, 2, .75)) for x in ([top(c, 3)[j]] if j < 2 else [top(c, 3)[j], top(c, 3)[j] - 12])])
    pipes = p.over(lambda l, at, n: [dict(b=at + 14, w=0), dict(b=at + 30, w=1)] if l != "C" else [dict(b=at + 4, w=2), dict(b=at + 12, w=2)])
    calls = (([(0, 1319), (.3, 1319), (.36, 1976), (.7, 1976)], .7, 0), ([(0, 1976), (.45, 1976), (.6, 1319), (.75, 1319)], .75, 1), ([(0, 1319), (.15, 1976), (1.0, 1976), (1.2, 1319), (1.4, 1319)], 1.4, 1))
    drums_ = p.bars(lambda l, k, c, o: [dict(b=o + q, h=h, s=s, v=v) for q, h, s, v in ((0, 1, 0, .5), (.5, 1, 0, .4), (1, 1, 1, .85), (1.5, 1, 0, .4), (2, 1, 0, .5), (2.5, 1, 0, .4), (3, 0, 0, .9), (3.5, 0, 0, .8))])
    clave = p.bars(lambda l, k, c, o: [dict(b=o + q, v=.8) for q in ((0, 1.5, 3) if k % 2 == 0 else (1, 2))])
    return [p.bass([(0, 0, 1.4, .2), (3, 7, 1.4, .25), (6, 0, 1.6, .25)]), p.tuned(montuno, lambda n, d, v, i: add(marimba(n, .4, v), .22 * organ(n, d * .8, v), 0), .4, .35, deck(), 1.0),
            p.play(pipes, lambda e: bosun(*calls[e["w"]][:2], .8, calls[e["w"]][2]), -.45, .8, deck(), .40), p.play(drums_, lambda e: conga(e["id"], e["v"], bool(e["h"]), bool(e["s"])), -.4, .35, None, .8),
            p.play(clave, lambda e: claves(e["id"], e["v"]), .25, .6, deck(), .9), p.play(p.bars(lambda l, k, c, o: [dict(b=o + q, l=w) for q, w in ((0, 1), (1, 0), (1.5, 0), (2, 1), (3, 0), (3.5, 0))]), lambda e: guiro(e["id"], .8, bool(e["l"])), .6, .25, None, 1.2),
            p.play(grid("9...|....|..6.|....", bars=48), lambda e: kick(e["id"], .5 + .4 * e["v"]), 0, .1, None, .68),
            p.play(grid("5373 5374", .25, bars=48), lambda e: shaker(e["id"], e["v"]), .5, .15, None, .6)]


def two2(p):
    def beat(l, k, c, o):
        ev = [dict(b=o, on="crash", v=.75)] if k == 0 else []
        if p.hold(l, k): return ev
        ev += [dict(b=o + q, on="kick", v=v) for q, v in ((0, 1), (1.5, .7), (3, .9))] + [dict(b=o + 1, on="snare", v=.9), dict(b=o + 3, on="snare", v=.75)]
        if k == 7: return ev + p.fill(o)
        return ev + [dict(b=o + q, on="ride", v=v) for q, v in ((0, .8), (1, .8), (1.5, .5), (2, .8), (3, .8), (3.5, .5))]
    fills = p.bars(lambda l, k, c, o: [dict(b=o + q * .25, h=q < 6, v=.45 + .05 * q) for q in range(10)] if p.hold(l, k) else [dict(b=o + 3 + q * .25, h=q < 2, v=.7) for q in range(4)] if k % 4 == 3 else [])
    shouts = p.bars(lambda l, k, c, o: [] if p.hold(l, k) or k % 2 == 0 else [dict(b=o + q, n=x + 12, len=d, v=.7) for q, d in ((0, .3), (1.5, .3), (2.5, .9)) for x in top(c, 3)])
    return [*p.kit(p.bars(beat)), p.ringing([(0, .9, .8), (1.5, .5, .7), (2.5, 1.0, .8)]), p.play(fills, lambda e: timbale(e["id"], e["v"], bool(e["h"])), -.3, .4, None, .8), p.tuned(shouts, brass, -.5, .45, deck(), .70),
            p.play(grid("8.5. 8.55", .5, bars=48), lambda e: cowbell(e["id"], e["v"], 620), .5, .25, None, .6), p.play(p.bars(lambda l, k, c, o: [dict(b=o + q, v=.8) for q in (1, 3)] if k % 2 else []), lambda e: clap(e["id"], e["v"], 7), -.45, .7, deck(), .8)]


def two3(p):
    chorus = p.lead("B")
    return [p.tuned(p.lead("A", "C"), lambda n, d, v, i: brass(n, d, v, i, True), -.1, .5, deck(), 1.25), p.tuned(chorus, brass, -.1, .5, deck(), .85), p.tuned([{**e, "n": e["n"] - 12} for e in chorus], lambda n, d, v, i: steelpan(n + 12, .6, i), .35, .5, deck(), .7),
            p.guitar(p.lead(up=-12), .3, .38)]


def two4(p):
    run = p.bars(lambda l, k, c, o: [] if p.hold(l, k) else [dict(b=o + q * .25, n=(top(c, 3) + [top(c, 3)[0] + 12])[(3, 2, 1, 2, 3, 2, 0, 1, 2, 3, 1, 2, 3, 1, 2, 0)[q]] + 12, v=.8 if q % 3 == 0 else .55, len=.25) for q in range(16)])
    stab = p.bars(lambda l, k, c, o: [dict(b=o + q, n=x + 12, len=d, v=.8) for q, d in ((.5, .3), (1.5, .3), (2, .3), (3.5, .4)) for x in top(c, 3)])
    return [p.tuned(run, lambda n, d, v, i: marimba(n, .35, v), .4, .4, deck(), 1.0), p.tuned(stab, brass, -.5, .4, deck(), .75), p.picking(.1, .45, 0), *p.rolls(),
            p.play(grid("8.68 6.86 8.68 6886", .25, bars=48), lambda e: timbale(e["id"], .7 * e["v"], e["id"] % 3 > 0), .3, .3, None, .5), p.play(grid("7.7.7.7.", .5, bars=48), lambda e: tambourine(e["id"], e["v"]), .6, .2, None, .65)]


def two5(p):
    return [*p.boss(lambda n, d, v, i: ship_horn(n - 12 if n > 52 else n, d, v, i), ((0, 0, .9), (1, 0, .4), (1.5, 1, 2.2)), ((0, 1), (1, .5), (1.5, .8), (3, .8)), wide=deck()), waiters(p),
            p.tuned(p.bars(lambda l, k, c, o: [] if p.hold(l, k) else [dict(b=o + q, n=root(c) + 12 + u, len=d, v=.85) for q, u, d in ((0, 0, .9), (1.5, 7, .4), (2, 12, 1.6))]), brass, .3, .5, deck(), .75),
            p.play(p.bars(lambda l, k, c, o: [dict(b=o, v=.8)] if k % 2 == 0 else []), lambda e: ship_bell(e["id"], e["v"], 71), .5, .7, deck(), .7)]


SET = {"ship": (ONE, (one1, one2, one3, one4, one5)), "ship_b": (TWO, (two1, two2, two3, two4, two5))}
register(SET)
if __name__ == "__main__":
    main()
