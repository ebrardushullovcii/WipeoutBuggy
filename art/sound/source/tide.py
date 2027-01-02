"""Tower Defense. Music for people who build walls out of sand and mean it.
  tide        the guard of the sandcastle: a toy march in G with a tuba, hammers, a recorder and a proud trumpet
  tide_b      the bucket brigade: ska in E minor, an organ on the offbeat and two trombones carrying water
  tide_king   the king dances: a tango in E minor with castanets, an accordion, a choir and far too many trumpets
  tide_build  the plan on the back of a napkin: marimba, electric piano, a hammer that isn't in a hurry
  tide_win, tide_lose"""
from modes_band import *

ONE = lambda: Piece("tide", "A A B C A B", dict(A="g g c g em am d d7", B="c d g em c am d d7", C="g g c c em em am d7"), dict(
    A=("""g4! - b4 d5 - . b4 .    | d5! - b4 g4 - . d4 .     | e4! - g4 c5 - . e5 -    | d5 c5 b4 . g4 - . .
          e5! - g5 e5 - . b4 .    | c5 - e5 a5 - . g5 -      | f#5! . d5 . e5 . f#5 .  | a5 - f#5 - d5 - c5 a4""",
       """g4! - b4 d5 - . b4 .    | d5! - b4 g4 - . d4 .     | e4! - g4 c5 - . e5 -    | d5 c5 b4 . g4 - . .
          e5! - g5 e5 - . b4 .    | c5 - e5 a5 - . g5 -      | f#5! . a5 . f#5 . d5 .  | g5! - . g5 g5! - . ."""),
    B=("""e5~ - - - g5 - - -      | f#5 - - e5 d5 - - -      | b4~ - - - d5 - - -      | g5 - - f#5 e5 - - -
          c5~ - - - e5 - g5 -     | a5~ - - - g5 - e5 -      | d5 - e5 - f#5 - a5 -    | c6! - a5 - f#5 - d5 -""",),
    C=("""g4! . d4 . g4 b4 d5! .  | . . . . . . . .          | e4! . g4 . c5 e5 g5! .  | . . . . . . . .
          e5! . b4 . g4 . b4 .    | e5 - g5 - b5 - g5 -      | a5! . e5 . c5 . e5 .    | d5 e5 f#5 a5 c6! - . .""",)), {"C1": "", "C3": "d"}, (0, 2))
TWO = lambda: Piece("tide_b", "A B A C A B", dict(A="em em am am em em d b7", B="c g d em c g b7 b7", C="em em g g am am b7 b7"), dict(
    A=(""". . e5! - . g5 e5 .     | b4 - - . . b4 d5 -       | . . e5! - . a5 e5 .     | c5 - - . . a4 b4 c5
          . . e5! - . g5 e5 .     | b5 - - . . a5 g5 -       | f#5! - d5 - a4 - d5 -   | d#5 - f#5 - b4 - . .""",
       """. . e5! - . g5 e5 .     | b4 - - . . b4 d5 -       | . . e5! - . a5 e5 .     | c5 - - . . a4 b4 c5
          . . e5! - . g5 b5 .     | e6 - - . . b5 g5 -       | f#5! - a5 - f#5 - d5 -  | e5! . e5 . e5! . . ."""),
    B=("""g5~ - - - - e5 c5 -     | d5~ - - - - - b4 -       | a4 - - d5 - - f#5 -     | g5~ - - - e5 - - -
          e5~ - - - - g5 c6 -     | b5~ - - - - - g5 -       | f#5 - - a5 - - f#5 -    | d#5 - f#5 - b5! - - -""",),
    C=("""e5! . . e5 . g5 . .     | b5 - g5 - e5 - . .        | d5! . . d5 . g5 . .     | . . . . . . . .
          c5 . e5 . a5 . e5 .     | c6 - a5 - e5 - c5 -      | b4 . d#5 . f#5 . b5! .  | . . . . . . . .""",)), {"C3": "b", "C7": "d"}, (0, 2))
KING = lambda: Piece("tide_king", "A A B A C B", dict(A="em em am em am em b7 em", B="g d c g am em b7 b7", C="em em c c am am b7 b7"), dict(
    A=("""b4! - - - c5 b4 c5 b4  | e5 - - - b4 - - .        | a4! - - - b4 a4 b4 a4 | g4 - - - e4 - - .
          c5! - - - b4 c5 e5 c5   | b4 - - - e5 - g5 -       | f#5! - - e5 d#5 - c5 -  | b4! . b4 . e5! - . .""",
       """b4! - - - c5 b4 a4 b4   | e5 - - - b4 - - .        | a4! - - - b4 a4 g4 a4  | g4 - - - e4 - - .
          c5! - - - e5 c5 a4 c5   | b4 - - - e5 - g5 -       | a5! - - g5 f#5 - d#5 -  | e5! . b4 . e5! - . ."""),
    B=("""d5 - g5 - - - b5 -      | a5~ - - - f#5 - d5 -     | e5 - g5 - - - c6 -      | b5~ - - - g5 - - -
          a5 - e5 - - - c5 -      | g5~ - - - e5 - b4 -      | d#5! - f#5 - a5 - c6 -  | b5! - - - f#5 d#5 b4 -""",),
    C=("""e5! . . . b4 . e5! .    | . . . . . . . .          | g5! . . . e5 . g5! .    | . . . . . . . .
          a5! - g5 e5 c5 - e5 -   | a5 - g5 e5 c5 - a4 -     | f#5! . d#5 . b4 . d#5 . | f#5 - a5 - b5! - - -""",)))

yard = lambda: hall("the yard", .8, 4600)
throne = lambda: hall("throne room", 1.9, 3400)


@functools.lru_cache(None)
def bucket(i=0, v=1.0, big=False):
    """An empty bucket, upside down. Every beach has a drummer."""
    r = rng(f"bucket{i % 6}{big}"); f = (172 if big else 268) * r.uniform(.985, 1.015)
    return (modes([f, 1.52 * f, 2.31 * f, 3.4 * f], [.16, .10, .06, .03], [1, .6, .4, .25], .34, .0006, .08, .02) + .25 * bp(white(r, secs(.34)), 700, 3200) * np.exp(-tline(.34) / .008)) * v * .6


def works(p, gain=1.0, every=2, shouts=True):
    """The building site never stops: a hammer on the offbeats, and it does the talking where the band holds its breath."""
    ev = p.bars(lambda l, k, c, o: [] if p.hold(l, k) or k % every != every - 1 else [dict(b=o + q, v=v, nail=i == 2) for i, (q, v) in enumerate(((2.5, .6), (3, .7), (3.5, .95)))])
    ev += [dict(b=e["b"], v=.95, nail=e["w"]) for e in answers(p, ((0, 0), (.5, 0), (1, 1)), ()) if shouts]
    shout = [dict(b=e["b"], w=e["w"]) for e in answers(p, ((2, "hey"), (3, "hup"), (3.5, "hup")), ())]
    if not shouts: return [p.play(ev, lambda e: hammer(e["id"], e["v"], bool(e["nail"])), .45, .35, yard(), 1.0 * gain)]
    return [p.play(ev, lambda e: hammer(e["id"], e["v"], bool(e["nail"])), .45, .35, yard(), 1.0 * gain), p.play(shout, lambda e: hup(e["id"], 1.0, e["w"]), -.2, .5, yard(), .85 * gain)]


def one1(p):
    low = each(p, ((0, 0), (1, 1), (2, 0), (3, 1)), lambda c, b, w: dict(b=b, n=root(c) + (0 if not w else 7 if root(c) < 44 else -5), len=.55, v=.95 if not w else .75))
    pah = stabs(p, ((.5, .3), (1.5, .3), (2.5, .3), (3.5, .3, .8)), 0, 2, .7)
    return [p.tuned(low, tuba, -.05, .2, yard(), 1.5), p.bass([(0, 0, .9, .4), (4, 0, .9, .4)], .55), p.tuned(pah, lambda n, d, v, i: reed(n, d, v, i, (-6.0, 5.0), .05, 1.0), .35, .25, yard(), .85),
            p.play(grid("7.43 7.43 7.43 7656", .25, bars=48), lambda e: snare(e["id"], round(e["v"] * .5, 2)), .1, .3, None, .55),
            p.play(grid("9...|....|7...|....", bars=48), lambda e: kick(e["id"], .5 + .4 * e["v"]), 0, .1, None, .65), *works(p),
            p.tuned([dict(b=e["b"], n=e["w"][0], len=e["w"][1], v=1) for e in answers(p, (), ((0, (48, .3)), (.5, (47, .3)), (1, (48, .8)), (2, (43, .3)), (2.5, (40, .3)), (3, (36, .9))))], lambda n, d, v, i: mix(tuba(n, d, v, i), .8 * trombone(n, d, v, i, 2.5)), -.3, .35, yard(), 1.5)]


def one2(p):
    march = grooves(p, "9.......9.....5.", "..5.9.55..5.9.77", "tamb", "....7.......7...", ((0, "kick"), (1, "snare"), (2, "kick"), (3, "snare")))
    horn = stabs(p, ((0, .5), (1.5, .3), (2, .7)), 0, 3, .75)
    bell = each(p, ((0, 0, .8), (1.5, 1, .6), (2, 2, .75), (3, 1, .6)), lambda c, b, j, v: dict(b=b, n=top(c, 3)[j] + 24, len=.5, v=v))
    return [*march, p.ringing([(0, .8, .8), (1, .4, .6), (2, .8, .8), (3, .4, .7)], .5, .30), p.tuned(horn, lambda n, d, v, i: trombone(n, d, v, i, .4), -.4, .4, yard(), .62),
            p.tuned(bell, glock, .3, .45, yard(), .8), p.play(each(p, ((1,), (3,)), lambda c, b: dict(b=b, v=.85)), lambda e: clap(e["id"], e["v"], 8), -.45, .6, yard(), .8)]


def one3(p):
    return [p.tuned(p.lead(), lambda n, d, v, i: brass(n, d, v, i), -.1, .4, yard(), 1.5), p.tuned(p.lead("A", "C", up=12), lambda n, d, v, i: recorder(n, d, i, v * .7), .35, .5, yard(), .9),
            place(whistler(p.s, p.lead("B")), .25, .6, yard(), .55), p.guitar(p.lead(up=-12), .1, .35)]


def one4(p):
    return [p.tuned(arps(p, (0, 1, 2, 3, 2, 1, 2, 1), 12), lambda n, d, v, i: mix(marimba(n, .4, v), .3 * glock(n + 12, 0, v)), .4, .35, yard(), 1.1), p.tuned(stabs(p, ((.5, .25), (1.5, .25), (2.5, .25), (3, .2), (3.5, .25)), 12), brass, -.5, .4, yard(), .55),
            p.picking(.1, .4, 0), *p.rolls(), p.play(grid("9..9..9. 9.9.9999", .25, bars=48), lambda e: hammer(e["id"], e["v"] * .8, e["id"] % 4 == 3), .6, .3, yard(), .65)]


def one5(p):
    hoo = each(p, ((0, 1.3), (2, 1.3)), lambda c, b, d: dict(b=b, c=c, d=d))
    return [*p.boss(lambda n, d, v, i: tuba(n, d, v, i) + .7 * trombone(n - 12, d, v, i), ((0, 0, .8), (1, 0, .35), (1.5, 1, .4), (2, 1, 1.6)), ((0, 1), (1, .5), (1.5, .55), (2, .95), (3, .6)), True, wide=throne()),
            p.play(hoo, lambda e: choir(tuple(x - 12 for x in top(e["c"], 3)), e["d"] * p.s.beat, 1, "o", e["id"], .84), .1, .8, throne(), 1.1),
            p.play(answers(p, ((0, 0), (1, 0), (2, 0), (2.5, 0), (3, 0))), lambda e: anvil(e["id"], .9), .4, .5, throne(), .6)]


def two1(p):
    skank = stabs(p, ((.5, .22), (1.5, .22), (2.5, .22), (3.5, .22)), 12, 3, .8)
    bubble = each(p, ((.25, .5), (.75, .6), (1.25, .5), (1.75, .6), (2.25, .5), (2.75, .6), (3.25, .5), (3.75, .6)), lambda c, b, v: dict(b=b, n=top(c, 3)[1], len=.16, v=v))
    return [p.bass([(0, 0, .9, .15), (2, 7, .8, .2), (3, 12, .8, .2), (4, 10, .8, .2), (6, 7, .8, .2), (7, 3, .7, .3)], 1.5), p.tuned(skank, organ, .4, .35, yard(), .6), p.tuned(bubble, organ, .15, .2, yard(), .6),
            p.play(grid("....8.......8...", .25, bars=48), lambda e: rim(e["id"], e["v"]), -.3, .5, yard(), 1.0), p.play(grid("....6.......6...", .25, bars=48), lambda e: hat(e["id"], e["v"]), .5, .15, None, 1.0),
            p.play(grid("....|....|9...|....", bars=48), lambda e: kick(e["id"], .5 + .4 * e["v"]), 0, .1, None, .8), *works(p, .8, 4, False),
            p.play(answers(p, ((0, 1), (.5, 0), (.75, 0), (1, 1), (1.5, 0), (2, 0), (2.25, 0), (2.5, 1), (3, 0), (3.5, 1)), ((0, 0), (.25, 0), (.5, 1), (1, 0), (2, 1), (2.5, 1), (2.75, 0), (3, 1))), lambda e: bucket(e["id"], 1, bool(e["w"])), -.25, .4, yard(), 1.6),
            p.tuned([dict(b=e["b"], n=x, len=e["w"], v=.9) for e in answers(p, (), ((1.25, .2), (1.5, .4), (3.25, .2), (3.5, .45))) for x in (75, 78)], organ, .35, .3, yard(), 1.1)]


def two2(p):
    guitar = p.bars(lambda l, k, c, o: [] if p.hold(l, k) else [e for q in ((2.5, 3.5) if k % 2 else ()) for e in strum(c, o + q, .16, .85, True, .005, (2, 6), mute=.25)])
    return [*grooves(p, "9...9...9...9...", "....9.......9..4", "hat", "..6...6...6...6.", ((0, "kick"), (.75, "snare"), (1.5, "kick"), (2, "snare"))), place(amp(chords(p.s, guitar, soft=.2, damp=.16), 1.3), .5, .4, p.sp, .24),
            p.tuned(p.bars(lambda l, k, c, o: [dict(b=o + q, n=x, len=d, v=.7) for q, d in ((2.5, .2), (3, .2), (3.5, .3)) for x in top(c, 3)] if k % 4 == 1 else []), lambda n, d, v, i: trombone(n, d, v, i, .3), -.45, .35, yard(), .55)]


def two3(p):
    under = [{**e, "n": e["n"] - (3 if (e["n"] - 3) % 12 in (4, 7, 9, 11, 0, 2, 6) else 4)} for e in p.lead("A", "B", up=-12)]
    return [p.tuned(p.lead(up=-12), trombone, -.2, .4, yard(), 1.5), p.tuned(under, trombone, .25, .4, yard(), .75), p.tuned(p.lead("B"), lambda n, d, v, i: organ(n, d, v), .4, .4, yard(), .55), p.guitar(p.lead("A", "C"), .05, .45)]


def two4(p):
    run_ = arps(p, (3, 2, 1, 2, 0, 1, 2, 1), 12)
    return [p.tuned(run_, lambda n, d, v, i: organ(n, d, v, .2, 7), .4, .3, yard(), .9), p.picking(-.1, .25, 0), *p.rolls(), p.tuned(stabs(p, ((0, .3), (1.5, .6)), 12), brass, -.5, .4, yard(), .6),
            p.play(grid("9.6.9.66", .25, bars=48), lambda e: cowbell(e["id"], e["v"], 620), .6, .25, None, .45)]


def two5(p):
    drag = each(p, ((0, .9), (1.5, .4), (2, 1.6)), lambda c, b, d: dict(b=b, n=root(c) + 12, len=d, v=.9))
    return [*p.boss(lambda n, d, v, i: trombone(n - 12, d, v, i, 3) + .6 * tuba(n, d, v, i), ((0, 0, 1.3), (1.5, 0, .4), (2, 1, 1.7)), ((0, 1), (.75, .5), (1.5, .8), (2, 1), (3, .6)), wide=throne()),
            p.tuned(drag, lambda n, d, v, i: fiddle(n, d, v, i, 2, n + 7), .45, .5, throne(), .6), p.play(answers(p, ((0, "ho"), (1, "ho"), (2, "hey"), (3, "hey"))), lambda e: hup(e["id"], 1, e["w"], 9), 0, .7, throne(), 1.2)]


def king1(p):
    """The band is small because he wants to be seen."""
    low = each(p, ((0, 0, .9), (1.5, 7, .7), (2, 0, .9), (3, 7, .8)), lambda c, b, up, v: dict(b=b, n=root(c) + (up if root(c) < 44 or not up else -5), len=.5, v=v))
    chop = stabs(p, ((0, .3), (1, .22, .7), (2, .3, .9), (3, .22, .7), (3.5, .2, .9)), 0, 3, .75)
    steps = answers(p, ((0, 0), (.5, 0), (1, 0), (1.5, 1), (2, 1), (2.75, 0), (3, 1)))
    return [place(bass(p.s, [{**e, "mute": .3} for e in low]), 0, gain=1.3), p.tuned(chop, lambda n, d, v, i: fiddle(n, d, v, i), .35, .35, throne(), .85), p.tuned(chop, lambda n, d, v, i: accordion(n - 12, d, v, i), -.35, .3, throne(), .5),
            p.play(grid("9..98.8.9.8.8888", .25, bars=48), lambda e: castanet(e["id"], e["v"]), .5, .4, throne(), .9), p.play(grid("9.....6.9...6...", .25, bars=48), lambda e: kick(e["id"], .5 + .4 * e["v"]), 0, .1, None, .75),
            p.play(steps, lambda e: hammer(e["id"], 1, e["w"]), -.1, .6, throne(), .9), p.play(answers(p, ((3.5, "ole"),)), lambda e: hup(e["id"], 1, "ole", 8), 0, .7, throne(), .9)]


def king2(p):
    return [*grooves(p, "9.....7.9...7...", "....7..79...7..8", "shake", "7.5.7.5.7.5.7.5.", ((0, "kick"), (1.5, "snare"), (2, "kick"), (3, "snare"))), p.ringing([(0, 1.3, .9), (1.5, .4, .7), (2, .9, .9), (3, .8, .8)], .55, .36),
            p.tuned(stabs(p, ((0, .4), (1.5, .25, .8), (2, .4), (3, .5)), 0, 3, .8), lambda n, d, v, i: brass(n, d, v, i) + .6 * trombone(n - 12, d, v, i, .3), -.4, .5, throne(), .6),
            p.play(each(p, ((0,), (1.5,), (2,), (3,)), lambda c, b: dict(b=b, n=root(c), v=.7)), lambda e: timpani(e["n"], e["id"], e["v"]), .2, .4, throne(), .55)]


def king3(p):
    sob = lambda n, d, v, i: accordion(n, d, v, i) + .55 * accordion(n - 12, d, v, i + 1)
    return [p.tuned(p.lead(), sob, -.1, .45, throne(), 1.5), p.tuned(p.lead("A", "C"), lambda n, d, v, i: fiddle(n, d, v, i, 1.5), .35, .5, throne(), .9), p.tuned(p.lead("B"), lambda n, d, v, i: brass(n, d, v, i), .3, .5, throne(), 1.1), p.guitar(p.lead(up=-12), .1, .35)]


def king4(p):
    return [p.tuned(arps(p, (0, 1, 2, 3, 2, 3, 1, 2), 12), lambda n, d, v, i: fiddle(n, d, v, i), -.5, .35, throne(), .85), p.tuned(arps(p, (3, 2, 1, 0, 1, 2, 3, 2), 12), lambda n, d, v, i: marimba(n, .35, v), .45, .35, throne(), .9), p.picking(.1, .4, 0), *p.rolls(),
            p.tuned(stabs(p, ((.5, .2), (1, .2), (2.5, .2), (3, .2), (3.5, .2)), 12), brass, .3, .4, throne(), .6), p.play(grid("9666 9666 9696 9999", .25, bars=48), lambda e: castanet(e["id"], e["v"]), .6, .3, None, .55)]


def king5(p):
    """The court has to sing. Nobody asked the court."""
    ah = p.bars(lambda l, k, c, o: [dict(b=o + q, c=c, d=d, w="a") for q, d in (((0, .5), (1, .5), (2, 1.6)) if p.hold(l, k) else ((0, 2.9),))])
    return [*p.boss(lambda n, d, v, i: brass(n - 12, d, v, i) + .8 * trombone(n - 12, d, v, i, .6), ((0, 0, 1.2), (1.5, 0, .4), (2, 1, .9), (3, 1, .8)), ((0, 1), (1.5, .6), (2, .9), (3, .75), (3.5, .6)), True, wide=throne()),
            p.play(ah, lambda e: choir(tuple(top(e["c"], 3)), e["d"] * p.s.beat, 1, "a", e["id"], .95), 0, .9, throne(), 1.0),
            p.play(p.over(lambda l, at, n: [dict(b=at + q) for q in (0, 16)]), lambda e: ship_bell(e["id"], 1, 71), .4, .9, throne(), .8),
            p.tuned([dict(b=e["b"], n=e["w"][0], len=e["w"][1], v=1) for e in answers(p, ((0, (40, 1.4)), (1.5, (43, .4)), (2, (47, .4)), (2.5, (45, 1.2))), ())], lambda n, d, v, i: mix(trombone(n, d, v, i, 4), .8 * tuba(n - 12 * (n > 45), d, v, i)), -.3, .6, throne(), 2.0)]


CALM_ = "g em c d g em am d7 c g am em c d g g em bm c g am d g d7"
LEAD = """b4 - - - d5 - b4 - | g4 - - - - - - - | e4 - g4 - c5 - b4 - | a4 - - - - - - . | b4 - - - d5 - g5 - | e5 - - - b4 - - - | c5 - b4 - a4 - g4 - | f#4 - - - a4 - - .
          e5 - - - g5 - e5 - | d5 - - - b4 - - - | c5 - - - e5 - c5 - | b4 - - - g4 - - . | e4 - g4 - c5 - e5 - | f#5 - - - d5 - - - | b4 - - - - - - - | . . . . . . . .
          g5 - - - e5 - b4 - | f#5 - - - d5 - - - | e5 - - - c5 - g4 - | b4 - - - d5 - - . | c5 - - - a4 - e4 - | f#4 - a4 - d5 - - - | g4 - - - - - - - | . . . . a4 - c5 -"""


def build(gain=-25.0):
    """Exactly as long as a battle, half as fast and on the same beat, so the game can cross over at any moment."""
    s = Song("tide_build", 80, 24, pre_bars=2)
    ir, far_ = hall("veranda", .7, 4800), yard()
    low, keys, mar, tap = [], [], [], []
    for k, c in enumerate(CALM_.split()):
        o, n = 4 * k, root(c)
        low += [dict(b=o, n=n, len=1.3, v=.9), dict(b=o + 1.5, n=n + (7 if n < 44 else -5), len=.45, v=.6), dict(b=o + 2, n=n, len=1.1, v=.75), dict(b=o + 3.5, n=n + (7 if n < 44 else -5), len=.45, v=.6)]
        keys += [dict(b=o + q, n=x, len=d, v=v) for q, d, v in ((0, 1.4, .5), (1.5, 1.9, .42)) for x in top(c, 4)]
        t = top(c, 3)
        mar += [dict(b=o + q * .5, n=t[(0, 1, 2, 1, 0, 2, 1, 2)[q]] + 12, len=.4, v=(.55 if q % 4 == 0 else .36)) for q in range(8) if (q + k) % 8 != 5]
        if k % 4 == 3: tap += [dict(b=o + q, v=v, w=w) for q, v, w in ((2, .45, 0), (2.5, .5, 0), (3, .65, k == 15))]
        if k % 8 == 5: tap += [dict(b=o + q, v=.3, w=0) for q in (1.5, 2, 3.5)]
    ld = tune(LEAD, v=.62)
    x = [place(bass(s, low, 2.5), 0, gain=.62), calls(keys, s, epiano, -.2, .35, ir, .75), calls(mar, s, lambda n, d, v, i: marimba(n, .5, v), .4, .4, ir, 1.1), calls(ld, s, lambda n, d, v, i: mix(recorder(n - 12 * (n > 74), d, i, v) * .6, .7 * vibes(n, min(2.4, d + .8), v, 3.6)), .05, .6, far_, .95),
         place(s.hits(tap, lambda e: hammer(e["id"], e["v"], bool(e["w"]))), .55, .7, far_, .7), place(s.hits(grid("5.2.4.3. 5.2.4.33", .25, bars=24), lambda e: shaker(e["id"], e["v"], .10)), -.5, .2, ir, .7),
         place(s.hits(grid("....|5...|....|5...", bars=24), lambda e: block(e["id"], e["v"], 74)), .3, .6, ir, .5), place(s.hits(grid("6...|....|5..3|....", bars=24), lambda e: lp(kick(e["id"], .6), 900)), 0, .1, ir, .5)]
    return {"tide_build": bus(s, x, gain)}


def win(gain=-17.0):
    """The guard's march comes home, and everybody who built something may hit it once more."""
    def make_(s, ir, sp):
        ld = tune("g4! - b4 d5 - . b4 . | e5! - g5 e5 - . d5 . | c5! - e5 g5 - . a5 - | f#5! . a5 . c6 . d6 . | b5!~ - - - - - - - ", v=.9)
        pah = [dict(b=4 * k + q, n=x, len=.3, v=.7) for k, c in enumerate(("g", "em", "c", "d7")) for q in (.5, 1.5, 2.5, 3.5) for x in top(c, 3)] + [dict(b=16, n=x, len=3, v=.9) for x in (55, 59, 62, 67)]
        low = [dict(b=4 * k + q, n=root(c) + (0 if q % 2 == 0 else 7 if root(c) < 44 else -5), len=.6, v=.95) for k, c in enumerate(("g", "em", "c", "d7")) for q in range(4)] + [dict(b=16, n=43, len=3, v=1)]
        dr = [dict(b=4 * k + q * .25, on="snare", v=int(x) / 9) for k in range(4) for q, x in enumerate("5.449.445.449.88") if x != "."] + [dict(b=4 * k + q, on="kick", v=.95) for k in range(4) for q in (0, 2)]
        dr += [dict(b=0, on="crash", v=.8), dict(b=16, on="crash", v=1), dict(b=16, on="kick", v=1)]
        bang = [dict(b=17 + q, v=1, w=q == 1) for q in (0, .5, 1)]
        return [calls(ld, s, lambda n, d, v, i: mix(brass(n, d, v, i), .5 * recorder(n, d, i, v)), -.1, .45, yard(), 1.4), calls([{**e, "n": e["n"] - 12} for e in ld], s, trombone, .3, .4, yard(), .8), calls(pah, s, lambda n, d, v, i: reed(n, d, v, i, (-6.0, 5.0), .05), .35, .3, yard(), .8),
                calls(low, s, tuba, 0, .2, yard(), 1.3), *kit(s, dr, ir, SEATS), place(s.hits(bang, lambda e: hammer(e["id"], 1, bool(e["w"]))), .3, .6, yard(), 1.3), place(s.hits([dict(b=18.5)], lambda e: hup(1, 1, "hey", 10)), 0, .7, yard(), 1.2)]
    return ending("tide_win", 160, 5, make_, gain, 2.2)


def lose(gain=-19.0):
    """The tuba sees it first. Then the trumpet does. The recorder finishes its line anyway."""
    def make_(s, ir, sp):
        low = [dict(b=0, n=43, len=.6, v=.9), dict(b=1, n=42, len=.6, v=.8), dict(b=2, n=40, len=.6, v=.8), dict(b=3, n=38, len=.7, v=.7), dict(b=4, n=36, len=2.6, v=.9)]
        ld = [dict(b=0, n=71, len=.45, v=.9), dict(b=.5, n=74, len=.45, v=.8), dict(b=1, n=71, len=.9, v=.8), dict(b=2, n=69, len=.45, v=.75), dict(b=2.5, n=67, len=.45, v=.7), dict(b=3, n=66, len=.9, v=.7)]
        rec = [dict(b=5, n=79, len=.4, v=.55), dict(b=5.5, n=78, len=.4, v=.5), dict(b=6, n=76, len=.4, v=.5), dict(b=7, n=75, len=.3, v=.4), dict(b=7.5, n=76, len=1.8, v=.5)]
        sad = lambda n, d, v, i: trombone(n, d, v, i, 1.5)
        return [calls(low, s, tuba, 0, .4, yard(), 1.3), calls(ld, s, lambda n, d, v, i: brass(n, d, v, i, True), -.15, .5, yard(), 1.5), calls([dict(b=4, n=x, len=2.4, v=.7) for x in (55, 60, 64)], s, sad, .3, .5, yard(), .8), calls(rec, s, lambda n, d, v, i: recorder(n, d, i, v, -.2), .2, .7, yard(), 1.4),
                place(s.hits([dict(b=0, v=.8), dict(b=2, v=.7), dict(b=4, v=1)], lambda e: kick(e["id"], e["v"])), 0, .3, ir, .8), place(s.hits([dict(b=8.6), dict(b=8.95), dict(b=9.2)], lambda e: hammer(e["id"], .35)), .5, .8, yard(), 1.0)]
    return ending("tide_lose", 104, 3, make_, gain, 2.4)


SET = {"tide": (ONE, (one1, one2, one3, one4, one5)), "tide_b": (TWO, (two1, two2, two3, two4, two5)), "tide_king": (KING, (king1, king2, king3, king4, king5))}
run(SET, {"tide_build": build, "tide_win": win, "tide_lose": lose})
if __name__ == "__main__":
    main()
