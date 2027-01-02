"""Road Trip's eleven lands. The car brings its band, and each land lends it one musician too many.
Every piece has a tune, chords, a bass and instruments of its own. The bones are the same: what runs runs through, and where the band
holds its breath the land answers, not the traffic."""
from trip import *
from airport import gate
from ski import valley
from places_band import _fade


class Land:
    """What makes a land's song: bass, comping, small drums, answers, drums, tune for the verse and the bridge, runs, stabs and the boss's extras.
    Every part is a function of the piece that gives a list."""
    def __init__(self, make_piece, one, two, three, four, five): self.piece, self.layers = make_piece, (one, two, three, four, five)


def tap(p, text, how, pan, gain, step=.25, wet=.2, ir=None): return p.play(grid(text, step, bars=48), lambda e: how(e["id"], e["v"]), pan, wet, ir, gain)
def thud(p, text="9...|....|7...|....", gain=.7): return tap(p, text, lambda i, v: kick(i, .5 + .4 * v), 0, gain, .25, .1)
def runs(p, pattern, how, gain=1.0, up=12, pan=.45, ir=None): return p.tuned(arps(p, pattern, up), how, pan, .35, ir, gain)
def round_off(x):
    """Takes the sharp tips off plucked strings, so that five layers fit on top of each other."""
    k = 3.5 * np.sqrt(np.mean(x ** 2)) + 1e-9
    return k * np.tanh(x / k)


def low_blow(f, g): return lambda n, d, v, i: mix(f(n - 12, d, v, i), .8 * g(n - 12, d, v, i))


# ---- Sunburn Beach: ukulele, steel pan, a cooler full of ice
coast = Land(lambda: Piece("trip_coast", "A A C B A B", dict(A="g em c d g em am d", B="c d g g c d em d7", C="g g c c am am d d7"), dict(
    A=("""b4! . d5 . g5 . d5 b4      | - - e5 . d5 . b4 .        | c5! . e5 . g5 . e5 c5     | - - a4 . d5 . . .
          b4! . d5 . g5 . b5 g5      | - - e5 . g5 . e5 .        | c5! - a4 - c5 e5 a5 -     | f#5 - d5 - a4 - . .""",
       """b4! . d5 . g5 . d5 b4      | - - e5 . d5 . b4 .        | c5! . e5 . g5 . e5 c5     | - - a4 . d5 . . .
          b4! . d5 . g5 . b5 g5      | - - e5 . g5 . e5 .        | a5! - g5 - e5 c5 a4 -     | d5! - f#5 - g5! - . ."""),
    B=("""e5~ - - - g5 - c6 -        | a5~ - - - - - f#5 -       | b5~ - - - g5 - d5 -       | b4~ - - - - - - -
          c5 - e5 - g5 - e5 -        | f#5 - a5 - - - d5 -       | g5~ - - - b5 - e5 -       | f#5 - a5 - c6 - a5 -""",),
    C=("""g5! . g5 d5 . b4 g5! .     | d5 . b4 . g4 . b4 .       | e5! . e5 c5 . g4 e5! .    | . . . . . . . .
          a5! . e5 . c5 . e5 .       | a5 g5 e5 c5 a4 - c5 -     | d5! . f#5 . a5 . f#5 .    | c6 - a5 - f#5 - d5 -""",)), {"C3": "b"}, (0, 2)),
    lambda p: [p.bass([(0, 0, 1.3, .2), (3, 7, .8, .3), (4, 0, .9, .2), (6, 7, .9, .3), (7, 9, .8, .3)], 1.4), place(nylon(p.s, [{**e, "n": e["n"] + 12} for e in p.bars(lambda l, k, c, o: [] if p.hold(l, k) else [x for q, v, u in ((0, .7, 0), (1, .5, 0), (1.5, .6, 1), (2.5, .6, 1), (3, .5, 0), (3.5, .5, 1)) for x in strum(c, o + q, .4, v, bool(u), .01, (2, 6))])]), .4, .3, lot(), .75),
               tap(p, "7363736473637364", shaker, -.5, 1.4), thud(p), p.play(answers(p, ((0, 0), (.5, 1), (1, 0), (2, 1), (2.5, 0), (3, 1))), lambda e: conga(e["id"], 1, bool(e["w"]), e["id"] % 3 == 0), -.2, .5, lot(), 1.1), blinker(p, .4)],
    lambda p: [*grooves(p, "9.....7.9.......", "....9..5....9...", "hat", "7.5.7.5.7.5.7.5."), p.ringing([(0, 1.2, .8), (2.5, .4, .6)], .5, .26), tap(p, "9..9..9...9.9...", claves, .6, .7), p.play(each(p, ((1,), (3,)), lambda c, b: dict(b=b, v=.8)), lambda e: clap(e["id"], e["v"], 6), -.45, .6, lot(), .7)],
    lambda p: [p.tuned(p.lead(), lambda n, d, v, i: steelpan(n, round(v, 2), i), -.1, .5, lot(), 1.5), p.guitar(p.lead(up=-12), .3, .6), p.tuned(p.lead("B"), flute, .3, .5, lot(), .6)],
    lambda p: [runs(p, (0, 2, 1, 3, 2, 1, 3, 1), lambda n, d, v, i: marimba(n, .35, v)), p.tuned(stabs(p, ((2, .25), (3.5, .25)), 12), brass, -.5, .4, lot(), .5), p.picking(.1, .45, 0), *p.rolls(), tap(p, "7.7.7.79", tambourine, .6, .6)],
    lambda p: [*p.boss(lambda n, d, v, i: conch([(0, hz(n) * .9), (.08, float(hz(n))), (d + .06, float(hz(n)))], d + .06, v, int(n)), ((0, 0, .8), (1, 0, .4), (2, 1, 1.8)), ((0, 1), (1.5, .6), (2, .9), (3, .6)), wide=lot()), p.tuned(each(p, ((0, 1.5), (2, 1.5)), lambda c, b, d: dict(b=b, n=root(c) + 12, len=d, v=.8)), trombone, .4, .5, lot(), .5)])

# ---- Redwater Canyon: horses, a jaw harp and somebody whistling because of the quiet
redwater = Land(lambda: Piece("trip_redwater", "A A B C A B", dict(A="em em d em c g b7 em", B="g d am em g d b7 b7", C="em em am am c d b7 b7"), dict(
    A=("""e5! - - b4 - - g4 a4      | b4~ - - - - - . .         | a4! - - d5 - - f#5 -      | e5~ - - - - - . .
          g5! - - e5 - - c5 -        | d5 - - b4 - - g4 -        | f#4 - a4 - b4 - d#5 -     | e5! - - - . . g4 a4""",
       """e5! - - b4 - - g4 a4      | b4~ - - - - - . .         | a4! - - d5 - - f#5 -      | e5~ - - - - - . .
          g5! - - e5 - - c5 -        | b5 - - a5 - - g5 -        | f#5 - d#5 - b4 - d#5 -    | e5! - . e5 e5! - . ."""),
    B=("""d5~ - - - - - g5 -         | f#5~ - - - - - d5 -       | c5~ - - - - - e5 -        | b4~ - - - - - - -
          d5~ - - - - - b5 -         | a5~ - - - - - f#5 -       | d#5 - - - f#5 - a5 -      | b5! - - - - - b4 -""",),
    C=("""e5! . e5 e5 . b4 e5! .     | . . . . . . . .           | a5! . a5 a5 . e5 a5! .    | c5 - e5 - a5 - . .
          g5! . g5 g5 . e5 g5! .     | . . . . . . . .           | b4! - d#5 - f#5 - a5 -    | b5 - a5 - f#5 - d#5 -""",)), {"C1": "", "C5": "d"}, (0, 2, 4)),
    lambda p: [p.bass([(0, 0, .9, .2), (2, 0, .4, .4), (3, 0, .8, .3), (4, 7, .9, .2), (6, 7, .4, .4), (7, 0, .8, .3)], 1.5), p.play(grid("9.679.67", .25, bars=48), lambda e: cocos(e["id"], e["v"]), .4, .4, lot(), .9),
               p.tuned(p.bars(lambda l, k, c, o: [dict(b=o + q, n=40, len=d, v=v) for q, d, v in (((0, .9, 1), (1, .9, 1), (2, 1.8, 1)) if p.hold(l, k) else ((.5, .4, .6), (1.5, .4, .7), (3, .8, .7)))]), lambda n, d, v, i: jaw(n, d, v), -.4, .4, lot(), .8), thud(p), place(amp(chords(p.s, each(p, ((1,), (3,)), lambda c, b: strum(c, b, .2, .7, gap=.006, mute=.4)), soft=.25, damp=.2), 1.3), -.5, .5, p.sp, .5), blinker(p, .4)],
    lambda p: [*grooves(p, "9..59...9..59...", "..5.9.55..5.9.55", "ride", "7...7...7...7..."), p.ringing([(0, .9, .9), (1, .4, .6), (1.5, .4, .7), (2, .9, .9), (3, .4, .6), (3.5, .4, .7)], .5, .42, 1.8), tap(p, "....9.......9...", anvil, .4, .28, wet=.6, ir=lot()), p.play(each(p, ((1,), (3,)), lambda c, b: dict(b=b, v=.8)), lambda e: slap(e["id"], e["v"]), -.45, .5, lot(), .8)],
    lambda p: [p.guitar(p.lead(), -.15, 1.0), p.guitar([dict(b=e["b"], n=e["w"][0], len=e["w"][1], v=.95) for e in answers(p, (), ((0, (50, .9)), (1, (50, .4)), (1.5, (50, .4)), (2, (45, .4)), (2.5, (47, .4)), (3, (50, .9))))], .3, 1.2), place(whistler(p.s, p.lead("A", "C")), .3, .7, lot(), .45), p.tuned(p.lead("B"), lambda n, d, v, i: brass(n, d, v, i), .15, .6, lot(), .95)],
    lambda p: [place(banjo(p.s, arps(p, (0, 1, 2, 3, 0, 1, 2, 3), 12), 4), .45, .3, lot(), 1.0), runs(p, (3, 2, 1, 0, 1, 2, 3, 2), lambda n, d, v, i: marimba(n, .3, v), .7, 12, -.45), p.picking(.1, .5, 0), *p.rolls(), tap(p, "9666966696669696", castanet, .6, .5)],
    lambda p: [*p.boss(low_blow(trombone, brass), ((0, 0, .9), (1, 0, .4), (1.5, 0, .4), (2, 1, 1.7)), ((0, 1), (1, .5), (1.5, .6), (2, 1), (3, .6)), wide=tunnel()), p.play(each(p, ((0, 1.5), (2, 1.5)), lambda c, b, d: dict(b=b, c=c, d=d)), lambda e: choir(tuple(x - 12 for x in top(e["c"], 3)), e["d"] * p.s.beat, 1, "o", e["id"], .8), 0, .8, tunnel(), .8)])

# ---- Spillway: a harpsichord in a wig, and water that keeps time
@functools.lru_cache(None)
def drip(n, v=.8, i=0):
    """A drop falls a long way, and the whole dam hears it."""
    t = tline(.9); f = float(hz(n)) * (1 - .16 * np.exp(-t / .012))
    x = np.sin(phase(f)) * np.exp(-t / .20) + .30 * np.sin(2 * phase(f)) * np.exp(-t / .08) + .5 * np.sin(.5 * phase(f)) * np.exp(-t / .16)
    return _fade(x * np.clip(t / .002, 0, 1), .1) * v * .4


@functools.lru_cache(None)
def pump(i=0, v=1.0):
    """Down goes the piston, and something gets away through a gap in the seal."""
    r = rng(f"pump{i % 6}"); t = tline(.34)
    thump = np.sin(TAU * np.cumsum(58 + 60 * np.exp(-t / .025)) / SR) * np.exp(-t / .09)
    return (thump + .22 * bp(white(r, len(t)), 600, 2400, 1) * np.clip((t - .06) / .03, 0, 1) * np.exp(-np.maximum(t - .09, 0) / .05)) * v * .7


@functools.lru_cache(None)
def gear(i=0, v=1.0):
    """One tooth of a very big wheel."""
    f = 310 * (1, 1.19, .89)[i % 3]
    return (modes([f, 2.3 * f, 3.9 * f], [.10, .06, .03], [1, .5, .25], .3, .0006, .05, .01)) * v * .45


KEYS = lambda: tune("a5 . e5 c5 . e5 a5 . | c6 . a5 e5 . c5 e5 . | d#5 . f#5 b5 . f#5 d#5 . | b4 d#5 f#5 a5 b5! - . .", at=48, v=.85)   # the end of the second round, where the big riff has a drink


@functools.lru_cache(None)
def breach(i=0):
    """The wall thought about it for a long time. Now it lets go: a crack, something very deep, and all the water at once."""
    d = 5.5; t = tline(d); r = rng(f"breach{i}"); x = np.zeros(len(t))
    for q, v in ((0, 1), (.07, .6), (.19, .8), (.24, .5), (.42, .7)): add(x, bp(white(r, secs(.12)), 300, 2800, 1) * np.exp(-tline(.12) / .02), q, v * .5)
    x += np.sin(TAU * np.cumsum(38 + 60 * np.exp(-t / .25)) / SR) * np.exp(-t / .9) * 1.1
    c = np.interp(t, [0, .8, 2.2, d], [250, 700, 1300, 350]); return (x + svf(pink(r, len(t), -.7), c, .8)[1] * np.interp(t, [0, .3, 1.2, 3, d], [0, .5, 1, .55, 0]) * 1.6) * .5


dam = Land(lambda: Piece("trip_dam", "A A B D C B", dict(A="em em c c am am b7 b7", B="c d g em am d b7 b7", C="em em b7 b7 c am b7 b7", D="am am em em c d b7 b7"), dict(
    A=("""e6! b5 g5 - e5 - b4 -      | . . . . . . . .           | e6! c6 g5 - e5 - c5 -     | . . . . . . . .
          e6! c6 a5 - e5 - c5 -      | a5 - e5 - c5 - . .        | d#6! b5 f#5 - d#5 - b4 -  | b4 - d#5 - f#5 - . .""",
       """e6! b5 g5 - e5 - b4 -      | . . . . . . . .           | e6! c6 g5 - e5 - c5 -     | . . . . . . . .
          e6! c6 a5 - e5 - c5 -      | a5 - e5 - c5 - . .        | d#6! b5 a5 - f#5 - d#5 -  | b4! - d#5 f#5 b5! - . ."""),
    B=("""c5 e5 g5 c6 - - - -        | d5 f#5 a5 d6 - - - -      | g5 b5 d6 - - b5 g5 -      | e5 g5 b5 e6 - - - -
          a5 c6 e6 - - c6 a5 -       | f#5 a5 d6 - - a5 f#5 -    | d#5 f#5 a5 b5 - - - -     | b5! - a5 - f#5 - d#5 -""",),
    C=("""b4! . e5 . g5 . b5! .      | e5 - g5 - b5 - . .        | b4! . d#5 . f#5 . a5! .   | d#5 - f#5 - a5 - . .
          g5 e5 c5 e5 g5 e5 c5 e5    | . . . . . . . .           | b5 f#5 d#5 f#5 b5 f#5 d#5 f#5 | a5 - f#5 - d#5 - b4 -""",),
    D=("""c5 . e5 a5 . e5 c5 .       | e5 . a5 c6! - - . .        | b4 . e5 g5 . e5 b4 .       | e5 . g5 b5! - - . .
          c5 . e5 g5 . c6 g5 .       | d5 . f#5 a5 . d6 a5 .      | b5! a5 f#5 d#5 b4 - d#5 f#5 | a5! - f#5 - b5! - . .""",)),
    {"A1": "bdcrx", "A3": "bdcrx", "C5": "d"}, (0, 2), low="D"),
    lambda p: [p.bass([(0, 0, 1.6, .2), (3, 0, .6, .4), (4, 0, 1.2, .2), (6, 7, .9, .3)], 1.5), tap(p, "9...7...9...7...", pump, 0, .9, wet=.25, ir=tunnel()), tap(p, "..5...5...5...55", lambda i, v: gear(i, v), .45, .6, wet=.5, ir=tunnel()),
               p.play(answers(p, ((0, 1.), (.5, .7), (1, 1.), (1.75, .6), (2, 1.), (2.5, .8), (3, 1.))), lambda e: mix(hammer(e["id"], e["w"], True), .6 * gear(e["id"] % 3, e["w"])), -.3, .6, tunnel(), .9), p.play(p.bars(lambda l, k, c, o: [dict(b=o + q, n=n) for q, n in ((0, 88), (.25, 83), (.5, 79), (.75, 76), (1, 71), (1.25, 67), (1.5, 64), (1.75, 59))] if f"{l}{k}" == "C5" else []), lambda e: drip(e["n"], .9), .2, 1.0, tunnel(), .9),
               p.tuned(each(p, ((0, 3.6),), lambda c, b, d: [dict(b=b, n=x, len=d, v=.4) for x in top(c, 3)]), lambda n, d, v, i: organ(n, d, v, .1, 3), -.35, .6, tunnel(), .5), blinker(p, .4)],
    lambda p: [*grooves(p, "9.......9.9.....", "....9.......9..4", "ride", "8...6...8...6..."), p.ringing([(0, 1.8, .9), (2, .9, .8), (3, .9, .7)], .5, .4), p.play(each(p, ((1,), (3,)), lambda c, b: dict(b=b, v=.6)), lambda e: clap(e["id"], e["v"], 9), -.45, .9, tunnel(), .6), tap(p, "........9.......", anvil, -.3, .35, wet=.8, ir=tunnel())],
    lambda p: [p.tuned(p.lead("A"), lambda n, d, v, i: drip(n, round(v, 2)), -.1, .9, tunnel(), 1.7), p.tuned(p.lead("A"), lambda n, d, v, i: glock(n - 12, 0, v), .25, .7, tunnel(), .6), p.guitar([e for e in p.lead("A", "B", up=-12) if not 48 <= e["b"] < 64], .1, .55), place(clavinet(p.s, p.lead("C", "D") + KEYS()), -.25, .4, lot(), 1.1), p.tuned(p.lead("D") + KEYS(), lambda n, d, v, i: marimba(n, .5, v), .2, .4, lot(), .8), p.guitar(p.lead("C"), .05, .7),
               p.tuned(p.lead("B"), lambda n, d, v, i: recorder(n - 12, d, i + 1, v), .25, .6, lot(), 1.1), p.tuned(p.lead("B"), lambda n, d, v, i: drip(n, round(v, 2)), -.2, .9, tunnel(), 1.0)],
    lambda p: [p.tuned(arps(p, (0, 1, 2, 3, 1, 2, 3, 2), 0), lambda n, d, v, i: marimba(n, .3, v), .45, .4, lot(), 1.0), p.tuned(stabs(p, ((0, .4), (1.5, .4), (2.5, .4)), 12), organ, -.5, .4, lot(), .5), p.picking(.1, .3, 0), *p.rolls()],
    lambda p: [*p.boss(low_blow(brass, trombone), ((0, 0, 1.3), (1.5, 0, .4), (2, 1, 1.7)), ((0, 1), (.5, .5), (2, .95), (3, .7)), True, wide=tunnel()), p.play(each(p, ((0, 3.4),), lambda c, b, d: dict(b=b, c=c, d=d)), lambda e: choir(tuple(top(e["c"], 3)), e["d"] * p.s.beat, 1, "a", e["id"], .95), 0, .9, tunnel(), .6),
               p.play(p.over(lambda l, at, n: [dict(b=at)] if at in (0, 64, 128) else []), lambda e: breach(e["id"]), 0, .6, tunnel(), 1.0)])

# ---- All Aboard: the pool band chases the car
ship = Land(lambda: Piece("trip_ship", "A A B A C B", dict(A="g g am d c d g d", B="em c g d em c am d7", C="g g d d c c d d7"), dict(
    A=("""d5! . g5 d5 . b4 . d5      | - b4 . g4 - . . .         | c5! . e5 c5 . a4 . c5     | - a4 . f#4 - . . .
          e5! . g5 e5 . c5 . e5      | f#5 . a5 f#5 . d5 . f#5   | g5! . b5 . g5 . d5 .      | a4 - c5 - f#5 - . .""",
       """d5! . g5 d5 . b4 . d5      | - b4 . g4 - . . .         | c5! . e5 c5 . a4 . c5     | - a4 . f#4 - . . .
          e5! . g5 e5 . c5 . e5      | f#5 . a5 f#5 . d5 . f#5   | g5! . b5 . d6 . b5 .      | a5 f#5 d5 c5 b4! - . ."""),
    B=("""b5~ - - - g5 - - -         | e5 - g5 - c6 - g5 -       | b5~ - - - d5 - - -        | a5 - - f#5 - - d5 -
          g5~ - - - e5 - - -         | c5 - e5 - g5 - e5 -       | a5~ - - - e5 - c5 -       | d5 - f#5 - a5 - c6 -""",),
    C=("""g4! b4 d5 . g5 . g5! .     | . . . . . . . .           | f#4! a4 d5 . f#5 . f#5! . | . . . . . . . .
          e5 . g5 . c6 . g5 .        | e5 - c5 - g4 - c5 -       | d5! . a5 . f#5 . a5 .     | c6 a5 f#5 d5 a4 - d5 -""",))),
    lambda p: [p.bass([(0, 0, 1.2, .2), (3, 7, .9, .3), (5, 7, .5, .3), (6, 12, .9, .3)], 1.5), p.tuned(stabs(p, ((.5, .4, .7), (1.5, .4), (2, .4, .6), (3, .4, .9), (3.5, .4, .7)), 12, 2, .7), lambda n, d, v, i: steelpan(n, round(v, 1), i), .45, .5, lot(), .6),
               p.tuned(p.bars(lambda l, k, c, o: [dict(b=o, n=root(c), len=.5, v=.8), dict(b=o + 1, n=root(c), len=2.2, v=1)] if p.hold(l, k) else []), ship_horn, .1, .7, tunnel(), .5), p.play(grid("8.46.846.8.46.86", .25, bars=48), lambda e: conga(e["id"], e["v"], e["id"] % 2 == 0, e["id"] % 5 == 2), -.4, .35, lot(), .9), thud(p), tap(p, "7.5.7.5.", guiro, .5, .35), blinker(p, .4)],
    lambda p: [*grooves(p, "9..5..9.9..5....", "....9.......9.6.", "hat", "..9...9...9...9."), p.ringing([(.5, .4, .8), (1.5, .4, .8), (2.5, .4, .8), (3.5, .4, .8)], .5, .4), p.tuned(stabs(p, ((0, .3), (1.5, .3), (3, .5)), 0, 3, .8), brass, -.45, .4, lot(), .55), p.play(grid("7.9.77.97.9.7.99", .25, bars=48), lambda e: timbale(e["id"], e["v"], e["id"] % 3 == 1), .35, .35, lot(), .45)],
    lambda p: [p.tuned(p.lead("A", "C"), lambda n, d, v, i: brass(n, d, v, i, True), -.1, .45, lot(), 1.4), p.tuned(p.lead("A", "C"), lambda n, d, v, i: steelpan(n, round(v, 2), i), .3, .5, lot(), .6), p.tuned(p.lead("B"), lambda n, d, v, i: mix(brass(n, d, v, i), .7 * trombone(n - 12, d, v, i)), -.05, .5, lot(), 1.2), p.guitar(p.lead(up=-12), .2, .4)],
    lambda p: [runs(p, (3, 1, 2, 0, 2, 1, 3, 2), lambda n, d, v, i: steelpan(n, round(v, 1), i), 1.0), p.tuned(stabs(p, ((0, .2), (.5, .2), (1.5, .2), (2.5, .2), (3, .4)), 12), brass, -.5, .4, lot(), .6), p.picking(.1, .45, 0), *p.rolls(), tap(p, "9.6.9.69", lambda i, v: cowbell(i, v, 610), .6, .45)],
    lambda p: [*p.boss(lambda n, d, v, i: mix(ship_horn(n - 12, d, v, i), .7 * trombone(n - 12, d, v, i)), ((0, 0, 1.3), (1.5, 0, .4), (2, 1, 1.8)), ((0, 1), (1.5, .6), (2, .9), (3.5, .6)), wide=tunnel()), p.play(p.over(lambda l, at, n: [dict(b=at + q) for q in (0, 1, 16, 17)]), lambda e: ship_bell(e["id"], 1, 79), .4, .8, tunnel(), .7), p.play(answers(p, ((0, "hey"), (1, "hey"), (2, "ho"), (3, "ho"))), lambda e: hup(e["id"], 1, e["w"], 9), 0, .6, lot(), 1.0),
               p.play(answers(p, (), ((2.25, .35), (2.75, .35), (3.25, 1.0))), lambda e: ship_horn(31, e["w"] * p.s.beat, 1), -.2, .8, tunnel(), 1.0)])

# ---- Popcorn County: bluegrass with an engine
@functools.lru_cache(None)
def mock(i=0, v=1.0):
    """A fiddle that heard the cow and thinks it can do that too."""
    d = 1.15; t = tline(d); r = rng("mock")
    f = np.interp(t, [0, .16, .5, .8, 1.0, d], [205, 196, 318, 285, 300, 148]) * (1 + .012 * np.sin(TAU * 5 * t) * np.clip(t - .4, 0, 1))
    x = rich(phase(f), f, .8, 20) + .8 * rich(phase(f * 1.045), f, .9, 16) + .6 * bp(white(r, len(t)), 1500, 6000)
    for f_, g, q in ((290, 4, 2), (470, 6, 2.5), (1150, 4, 1.5), (2700, 4, 1.2)): x = peak_eq(x, f_, g, q)
    return lp(hp(x, 170), 6500, 1) * np.interp(t, [0, .08, .4, .9, d], [0, .5, 1, .8, 0]) * v * .16


corn = Land(lambda: Piece("trip_corn", "A C A B A B", dict(A="g c g d g c d g", B="em d c g em d c d7", C="g g g g c c d d7"), dict(
    A=("""g4! b4 d5 g5 - e5 d5 b4    | c5 e5 g5 e5 - c5 a4 -     | b4! d5 g5 b5 - a5 g5 d5   | a4 b4 a4 f#4 d4 - . .
          g4! b4 d5 g5 - e5 d5 b4    | c5 e5 g5 c6 - g5 e5 -     | f#5! a5 f#5 d5 - c5 a4 f#4 | g4 - g4 b4 g4! - . .""",
       """g4! b4 d5 g5 - e5 d5 b4    | c5 e5 g5 e5 - c5 a4 -     | b4! d5 g5 b5 - a5 g5 d5   | a4 b4 a4 f#4 d4 - . .
          g4! b4 d5 g5 - e5 d5 b4    | c5 e5 g5 c6 - g5 e5 -     | d5! f#5 a5 c6 - a5 f#5 d5 | g5! - g5 - g5! - . ."""),
    B=("""g5~ - - - e5 - b4 -        | f#5~ - - - d5 - a4 -      | e5~ - - - c5 - g4 -       | d5~ - - - b4 - - -
          g5~ - - - b5 - g5 -        | a5~ - - - f#5 - d5 -      | e5 - g5 - c6 - g5 -       | f#5! a5 f#5 d5 c5 a4 f#4 d4""",),
    C=("""g5! . d5 b4 . d5 g5! .     | . . . . . . . .           | b5! . g5 d5 . g5 b5! .    | . . . . . . . .
          c6 g5 e5 g5 c6 g5 e5 g5    | e5 c5 g4 c5 e5 c5 g4 c5   | d5! a4 f#4 a4 d5 f#5 a5 f#5 | c6! - a5 - f#5 - d5 -""",))),
    lambda p: [p.tuned(each(p, ((0, 0), (1, 1), (2, 0), (3, 1)), lambda c, b, w: dict(b=b, n=root(c) + (0 if not w else 7 if root(c) < 44 else -5), len=.5, v=.95)), jug, 0, .15, lot(), 1.1), p.bass([(0, 0, .8, .3), (4, 7, .8, .3)], .8), place(round_off(banjo(p.s, arps(p, (0, 2, 3, 1, 2, 3, 0, 3), 12, .5))), .35, .3, lot(), 1.0), tap(p, "7.5.7.575.5.7.57", washboard, -.45, 1.6), thud(p),
               p.play(answers(p, ((0, "moo"), (3, "cluck")), ((0, "mock"), (3.25, "cluck"))), lambda e: moo(0) if e["w"] == "moo" else mock() if e["w"] == "mock" else cluck(e["id"], 1, True), -.1, .5, lot(), .7), blinker(p, .4)],
    lambda p: [*grooves(p, "9.......9.......", "5.457.455.457.45", "tamb", "....7.......7..."), p.ringing([(0, .8, .8), (1, .4, .7), (2, .8, .8), (3, .4, .7)], .5, .36), p.tuned(stabs(p, ((.5, .25), (1.5, .25), (2.5, .25), (3.5, .25)), 0, 2, .7), fiddle, -.5, .35, lot(), .7), p.play(each(p, ((1,), (3,)), lambda c, b: dict(b=b, v=.9)), lambda e: clap(e["id"], e["v"], 8), -.3, .6, lot(), .8)],
    lambda p: [place(round_off(banjo(p.s, p.lead("A", "C"))), -.15, .35, lot(), .6), p.tuned(p.lead(), lambda n, d, v, i: fiddle(n, d, v, i, 1.0), .2, .5, lot(), 1.2), p.tuned(p.lead("B", up=-12), lambda n, d, v, i: reed(n, d, v, i, (0.0, 3.0), .8, .85, True), .1, .5, lot(), 1.1)],
    lambda p: [place(round_off(banjo(p.s, arps(p, (0, 2, 3, 1, 3, 2, 0, 3), 12), 4)), .45, .35, lot(), .65), p.tuned(arps(p, (0, 1, 2, 1, 0, 1, 2, 1), 12), fiddle, -.5, .35, lot(), .95), p.picking(.1, .4), *p.rolls(), tap(p, "9.6.9.66", lambda i, v: cowbell(i, v, 650), .6, .4)],
    lambda p: [*p.boss(lambda n, d, v, i: mix(tuba(n, d, v, i), .7 * trombone(n - 12, d, v, i, 3)), ((0, 0, .8), (1, 0, .4), (2, 1, 1.8)), ((0, 1), (1, .5), (2, .9), (3, .6)), wide=lot()), p.tuned(p.bars(lambda l, k, c, o: [dict(b=o, n=root(c) + 12, len=3.6, v=.8)]), lambda n, d, v, i: fiddle(n, d, v, i, 2, n + 7), .5, .5, lot(), .55)])

# ---- Last Call: the lounge band misses its plane and takes the car
def rolling(l, k):
    """The bass on the runway: two steps a bar, then four, then eight."""
    if l not in "AD": return [(0, 0, 1.3, .2), (3, 7, .8, .3), (4, 7, 1.3, .2), (7, 0, .8, .3)]
    return [(0, 0, 1.8, .1), (4, 0, 1.8, .1)] if k < 2 else [(q, 0, .9, .2) for q in (0, 2, 4, 6)] if k < 4 else [(q, 12 if k > 5 and q % 2 else 0, .8, .3) for q in range(8)]


@functools.lru_cache(None)
def turbine(d=12.0):
    """Two hundred tons think about it, and then they do it."""
    t = tline(d); u = t / d; f = 70 * 2 ** (1.6 * u ** 1.5)
    x = .5 * rich(phase(f), f, 1.3, 8) + .8 * svf(white(rng("turbine"), len(t)), 220 + 900 * u ** 2, 1.2)[1]
    return lp(x, 1800, 1) * u ** 1.6 * np.clip((d - t) / .25, 0, 1) * .3


def but_chime(p, text, how, pan, gain):
    """Nobody shakes anything while the gate is called."""
    return p.play([e for e in grid(text, .25, bars=48) if not 76 <= e["b"] < 80], lambda e: how(e["id"], e["v"]), pan, .2, None, gain)


airport = Land(lambda: Piece("trip_airport", "A B C A B D", dict(D="am7 d7 gmaj7 cmaj7 am7 b7 em7 d7", A="gmaj7 gmaj7 em7 em7 am7 cmaj7 d7 d7", B="am7 d7 gmaj7 cmaj7 am7 b7 em7 d7", C="em7 em7 am7 am7 cmaj7 cmaj7 d7 d7"), dict(
    A=("""d5! - - - b4 - - -         | g5 - - - d5 - - -         | e5! - b4 - g5 - e5 -      | b5 - g5 - d6 - b5 -
          a5! e5 c5 e5 a5 e5 c6 a5   | b5! g5 e5 g5 b5 g5 c6 b5  | d6! a5 f#5 a5 d6 a5 f#5 a5 | d6! a5 c6 d6 f#6 - - -""",),
    B=("""e6~ - - - - - - -          | d6~ - - - - - a5 -        | b5~ - - - - - d6 -        | c6~ - - - - - g5 -
          a5~ - - - c6 - e6 -        | d#6~ - - - - - b5 -       | g5~ - - - b5 - e6 -       | d6~ - - - - - . .""",
       """e6~ - - - - - - -          | d6~ - - - - - a5 -        | b5~ - - - - - d6 -        | c6~ - - - - - g5 -
          a5~ - - - c6 - e6 -        | d#6~ - - - - - f#6 -      | e6~ - - - b5 - g5 -       | a5~ - - - d5 - . ."""),
    C=("""b4! . e5 . g5 . b5! .      | b5 - g5 - e5 - . .        | c5! . e5 . a5 . c6! .     | . . . . . . . .
          b5 - g5 - e5 - g5 -        | c6 - b5 - g5 - e5 -       | d5! . f#5 . a5 . c6 .     | a5 - f#5 - c5 - d5 -""",),
    D=("""c6~ - - - - - e6 -         | f#6~ - - - - - d6 -       | d6~ - - - - - b5 -        | e6~ - - - - - - -
          e6~ - - - c6 - a5 -        | b5~ - - - - - d#6 -       | e6~ - - - - - g6 -        | f#6~ - - - - - . .""",)), {"C3": "b"}, (0, 2)),
    lambda p: [p.bass(rolling, 1.5), p.play(p.bars(lambda l, k, c, o: [dict(b=o + q, v=.9 if q % 2 == 0 else .7) for q in ((0, 2) if l not in "AD" or k < 2 else (0, 1, 2, 3) if k < 4 else (0, .5, 1, 1.5, 2, 2.5, 3, 3.5))]), lambda e: kick(e["id"], e["v"]), 0, .1, None, .7),
               p.play(p.over(lambda l, at, n: [dict(b=at)] if l in "AD" else []), lambda e: turbine(32 * p.s.beat), 0, .4, tunnel(), .8), place(nylon(p.s, p.bars(lambda l, k, c, o: [] if l in "AD" or p.hold(l, k) else [x for q, v in ((0, .8), (1.5, .8), (2.5, .7)) for x in strum(c, o + q, .9, v, gap=.008, pick=(2, 6))])), .4, .35, lot(), 1.2),
               p.tuned(each(p, ((0, 1.9, .55), (2.5, 1.2, .5)), lambda c, b, d, v: [dict(b=b, n=x, len=d, v=v) for x in top(c, 3)]), epiano, -.35, .45, lot(), .9), p.play(answers(p, ((0, 76), (.75, 71), (1.5, 74), (2.25, 79))), lambda e: gate_chime(e["w"]), .1, .9, gate(), 1.5), blinker(p, .4)],
    lambda p: [*grooves(p, "9.....5.9.....5.", "........8.......", "ride", "9.6.8.6.9.6.8.6."), *p.kit(p.bars(lambda l, k, c, o: [] if l != "D" else [dict(b=o + q / n, on="snare", v=.22 + .07 * k + (.14 if q % n == 0 else 0)) for n in [(1, 1, 2, 2, 4, 4, 4, 4)[k]] for q in range(4 * n if k < 7 else 3 * n)])), p.ringing([(0, 1.8, .8)], .5, .42, 1.1), but_chime(p, "4.6.5.7.4.6.5.75", shaker, -.5, 1.5), p.tuned(p.bars(lambda l, k, c, o: [dict(b=o, n=x, len=3.6, v=.6) for x in top(c, 3)] if l != "A" else []), lambda n, d, v, i: trombone(n, d, v, i, .2), -.45, .6, lot(), .5)],
    lambda p: [p.play(p.lead("A"), lambda e: gate_chime(e["n"], round(e["v"], 2)), .05, .8, gate(), 2.1), p.tuned(p.lead("A", "C"), lambda n, d, v, i: vibes(n, min(1.6, d + .6), v, 4.8), .3, .5, lot(), .8), p.tuned(p.lead("B", "D"), flute, -.1, .5, lot(), 1.5), p.tuned(p.lead("B", "D"), lambda n, d, v, i: scat(n - 12, d, v, i, "u"), .2, .6, lot(), .8), p.tuned(p.lead("C"), lambda n, d, v, i: scat(n - 12 * (n > 76), d, v, i, "u"), 0, .6, lot(), 1.3)],
    lambda p: [p.tuned(arps(p, (0, 1, 2, 3, 2, 3, 1, 2), 12, .5), lambda n, d, v, i: vibes(n, .6, v, 6), .45, .35, None, .9), p.tuned(stabs(p, ((0, .9), (1.5, .9), (3, .9)), 12), organ, -.5, .4, lot(), .5), p.guitar(p.lead("B", up=-12), .1, .6), *p.rolls(), but_chime(p, "7...7...7...7.5.", tambourine, .6, .8)],
    lambda p: [*p.boss(low_blow(trombone, brass), ((0, 0, .5), (.75, 0, .4), (1.5, 1, .4), (2, 1, 1.7)), ((0, 1), (.75, .6), (2, .95), (3, .6)), True, wide=tunnel()), p.play(p.bars(lambda l, k, c, o: [dict(b=o)] if k % 8 in (1, 5) else []), lambda e: jet(e["id"], 3.0), -.3, .5, tunnel(), .7)])


# ---- Powder Pass: an accordion on snow chains
ski = Land(lambda: Piece("trip_ski", "A B C A A B", dict(A="g d g c g d am d", B="c g d g c g a7 d7", C="g g d d em em d d7"), dict(
    A=("""g5! . d5 . b4 d5 g5 .      | f#5 . d5 . a4 - . .       | g5! . d5 . b4 d5 g5 b5    | - - g5 . e5 - . .
          d5! . g5 . b5 a5 g5 .      | a5 . f#5 . d5 - . .       | c5! . e5 . a5 g5 e5 .     | f#5 . e5 . d5 - . .""",
       """g5! . d5 . b4 d5 g5 .      | f#5 . d5 . a4 - . .       | g5! . d5 . b4 d5 g5 b5    | - - g5 . e5 - . .
          d5! . g5 . b5 a5 g5 .      | a5 . f#5 . d5 - . .       | e5! . a5 . c6 b5 a5 .     | f#5 . a5 . g5! - . ."""),
    B=("""g5~ - - - c6 - g5 -        | b5~ - - - g5 - - -        | a5~ - - - f#5 - d5 -      | g5~ - - - d5 - b4 -
          e5~ - - - g5 - c6 -        | b5~ - - - d5 - - -        | c#5~ - - - e5 - a5 -      | c6! - a5 - f#5 - d5 -""",),
    C=("""d5! d5 g5 . b5 . d6! .     | . . . . . . . .           | d5! d5 f#5 . a5 . d6! .   | . . . . . . . .
          b5 - g5 - e5 - g5 -        | b5 - e5 - g5 - b5 -       | a5! . f#5 . d5 . f#5 .    | c6 - a5 - f#5 - d5 -""",))),
    lambda p: [p.tuned(each(p, ((0, 0), (1, 1), (2, 0), (3, 1)), lambda c, b, w: dict(b=b, n=root(c) + (0 if not w else 7 if root(c) < 44 else -5), len=.5, v=.95)), tuba, -.05, .2, lot(), 1.4), p.bass([(0, 0, .8, .3), (4, 0, .8, .3)], .6), p.tuned(stabs(p, ((.5, .25), (1.5, .25), (2.5, .25), (3.5, .25)), 0, 3, .7), accordion, .4, .3, lot(), .75),
               tap(p, "7.5.7.5.7.5.7.55", sleigh, -.5, 1.0), thud(p, "9.......9......."), p.tuned(p.bars(lambda l, k, c, o: [dict(b=o + q, n=n, len=d, v=1) for q, n, d in ((0, 67, .5), (.5, 74, .5), (1, 79, 1.4))] if f"{l}{k}" == "C1" else []), lambda n, d, v, i: yodel(n, d, v, i), -.35, 1.0, valley(), 1.0), p.tuned([dict(b=e["b"], n=e["w"][0], len=e["w"][1], v=1) for e in answers(p, (), ((0, (50, .7)), (.75, (57, .7)), (1.5, (50, 1.8))))], lambda n, d, v, i: alphorn(n, d, v, i), .55, 1.0, valley(), 1.3), blinker(p, .4)],
    lambda p: [*grooves(p, "9...9...9...9...", "....9.......9.55", "hat", "..9...9...9...9."), p.ringing([(.5, .3, .8), (1.5, .3, .8), (2.5, .3, .8), (3.5, .3, .8)], .5, .4), p.play(each(p, ((1, .8), (2.5, .5), (3, .9)), lambda c, b, v: dict(b=b, v=v)), lambda e: slap(e["id"], e["v"]), -.45, .5, lot(), .9), p.tuned(each(p, ((0, 0), (1.5, 1), (2, 2)), lambda c, b, j: dict(b=b, n=top(c, 3)[j] + 12, len=.5, v=.6)), lambda n, d, v, i: alp_bell(n, v, i), .35, .5, lot(), .6)],
    lambda p: [p.tuned(p.lead(), accordion, -.1, .45, lot(), 1.5), p.tuned(p.lead("B"), lambda n, d, v, i: yodel(n, d, v, i), .25, .7, valley(), .7), p.tuned(p.lead("A", "C"), lambda n, d, v, i: glock(n, 0, v), .35, .5, lot(), .6), p.guitar(p.lead(up=-12), .1, .4)],
    lambda p: [runs(p, (0, 1, 2, 3, 2, 1, 3, 1), accordion, .7), runs(p, (3, 2, 1, 2, 3, 1, 0, 1), lambda n, d, v, i: glock(n, 0, v), .7, 12, -.45), p.picking(.1, .5, 0), *p.rolls(), p.tuned(stabs(p, ((0, .3), (1.5, .3), (3, .5)), 12), brass, -.3, .5, lot(), .5)],
    lambda p: [*p.boss(lambda n, d, v, i: mix(alphorn(n - 12, d, v, i), .6 * trombone(n - 12, d, v, i)), ((0, 0, 1.4), (1.5, 1, .4), (2, 1, 1.8)), ((0, 1), (1, .5), (2, .95), (3, .6)), True, wide=valley()), p.play(answers(p, ((0, 0), (1, 0), (2, 0), (3, 0))), lambda e: cuckoo(e["id"], 1), .4, .5, lot(), .7), p.play(grid("9...7...", .25, bars=48), lambda e: tock(e["id"], e["v"], e["id"] % 2 == 0), .5, .4, lot(), .5)])

# ---- Cheddar Moon: the same car, a sixth of the weight
moon = Land(lambda: Piece("trip_moon", "A A B A B C", dict(A="em em c c g g b7 b7", B="am em c g am em b7 b7", C="em em c c g d b7 b7"), dict(
    A=("""b4~ - - - e5 - - -         | g5~ - - - - - f#5 e5      | g5~ - - - e5 - - -         | c5~ - - - - - . .
          d5~ - - - g5 - - -         | b5~ - - - - - a5 g5       | f#5~ - - - d#5 - - -       | b4~ - - - - - . .""",
       """b4~ - - - e5 - - -         | g5~ - - - - - f#5 e5      | g5~ - - - e5 - - -         | c5~ - - - - - . .
          d5~ - - - g5 - - -         | b5~ - - - - - a5 g5       | f#5~ - - - a5 - - -        | b5~ - - - - - . ."""),
    B=("""c6 - a5 - e5 - c5 -        | b5 - g5 - e5 - b4 -       | g5 - e5 - c5 - g4 -        | b4 - d5 - g5 - - -
          c6 - a5 - e5 - a5 -        | b5 - g5 - e5 - g5 -       | a5~ - - - f#5 - - -        | d#5~ - - - b4 - - -""",),
    C=("""e5! . . b4 . . e5 .        | . . . . . . . .           | g5! . . c5 . . g5 .        | . . . . . . . .
          b5 - - g5 - - d5 -         | a5 - - f#5 - - d5 -       | b4! - - d#5 - - f#5 -      | a5 - - f#5 - - d#5 -""",))),
    lambda p: [p.tuned(each(p, ((0, 0, 1.3), (1.5, 12, .4), (2.5, 7, .4), (3, 0, .8)), lambda c, b, u, d: dict(b=b, n=root(c) + (u if root(c) < 44 or u != 7 else -5), len=d, v=.9)), lambda n, d, v, i: rubber(n, d, v, 1.3), 0, .1, None, 1.1), p.tuned(arps(p, (0, 2, 3, 1, 2, 0, 3, 1), 12, .5), lambda n, d, v, i: bleep(n, d, round(v, 2), True), .4, .7, tunnel(), .6),
               p.tuned(each(p, ((0, 3.4),), lambda c, b, d: [dict(b=b, n=x, len=d, v=.45) for x in top(c, 3)]), epiano, -.3, .7, tunnel(), .8), p.play(p.bars(lambda l, k, c, o: [dict(b=o + q, v=.9) for q in ((0, 1, 2) if p.hold(l, k) else (2,))] if k % 2 or p.hold(l, k) else []), lambda e: hop(e["id"], e["v"]), .3, .6, tunnel(), .7), thud(p, "9.........6....."), tap(p, "........8.......", rim, -.25, .9, wet=.9, ir=tunnel()), tap(p, "5.3.5.36", hat, .5, 2.2), p.play(answers(p, ((1, 0), (2.5, 0))), lambda e: radio_click(e["id"]), -.4, .4, lot(), 1.2), blinker(p, .4)],
    lambda p: [*grooves(p, "9.....6...6.....", "........9.......", "ride", "8.4.8.4.8.4.8.4."), p.ringing([(0, 1.9, .85), (2.5, 1.2, .7)], .5, .42), p.play(each(p, ((0, 3.5),), lambda c, b, d: dict(b=b, c=c, d=d)), lambda e: choir(tuple(top(e["c"], 3)), e["d"] * p.s.beat, 1, "u", e["id"], .9), 0, .8, tunnel(), .32), p.play(each(p, ((2,),), lambda c, b: dict(b=b, v=.9)), lambda e: clap(e["id"], e["v"], 6), -.4, .9, tunnel(), .7)],
    lambda p: [place(theremin(p.s, p.lead("A", "C")), -.1, .6, tunnel(), 1.0), place(slide_guitar(p.s, p.lead(up=-12)), .3, .6, p.sp, .5), p.tuned(p.lead("B"), lambda n, d, v, i: vibes(n, min(2.0, d + .7), v, 3.1), .05, .6, tunnel(), 1.5)],
    lambda p: [runs(p, (0, 1, 2, 3, 1, 2, 3, 2), lambda n, d, v, i: bleep(n, d, v), 1.0), p.tuned(stabs(p, ((0, .5), (1.5, .4), (2.5, 1.2)), 12), organ, -.5, .5, tunnel(), .5), p.picking(.1, .45, 0), *p.rolls(), tap(p, "7.7.7.7.", tambourine, .6, .6)],
    lambda p: [*p.boss(lambda n, d, v, i: mix(trombone(n - 12, d, v, i, 9 if i == 0 else 1.2), .8 * brass(n - 12, d, v, i) * (np.clip(tline(d + .05)[:len(brass(n - 12, d, v, i))] / .25, 0, 1) if i == 0 else 1)), ((0, 0, 1.8), (2, 1, 1.8)), ((0, 1), (1.5, .6), (2, .9), (3.5, .5)), wide=tunnel()), place(theremin(p.s, p.bars(lambda l, k, c, o: [dict(b=o, n=top(c, 1)[0] + (12 if k % 2 else 0), len=3.4, v=.6)]), 1.0, .0004, .02), .3, .8, tunnel(), .45)])


# ---- Lunatic Park: the carousel organ got loose, and the brake of the roller coaster with it
def calliope(n, d, v=.8, i=0): return mix(recorder(n, d, i, v), .55 * recorder(n + 12, d, i + 1, v), .25 * organ(n, d, v, .3, 7.1))


@functools.lru_cache(None)
def riders(i=0, v=1.0):
    """Four people on a roller coaster who had all said they weren't afraid."""
    from voice import say
    r = rng(f"riders{i}")
    x = np.zeros(int(1.9 * SR))
    for k in range(4):
        l, f, at = r.uniform(.9, 1.4), r.uniform(330, 610), int(r.uniform(0, .25) * SR)
        y = say(r, [(0, "a"), (l, "i")], [(0, f), (.25, f * 1.3), (l, f * .7)], [(0, 0), (.06, 1), (l * .7, .8), (l, 0)], l, 1.1, .2)[:len(x) - at]
        x[at:at + len(y)] += .3 * v * y
    return x


park = Land(lambda: Piece("trip_park", "A B A B C A", dict(A="em em b7 b7 em g am b7", B="c d g em am b7 em b7", C="em em am am c b7 em b7"), dict(
    A=("""b5! - . g5 - . e5 f#5      | g5 - . e5 - . b4 .        | a5! - . f#5 - . d#5 e5    | f#5 - d#5 - b4 - . .
          b5! - . g5 - . e5 f#5      | g5 - b5 - d6 - b5 .       | c6! b5 a5 g5 - e5 c5 -    | b4 - d#5 - f#5 - . .""",
       """b5! - . g5 - . e5 f#5      | g5 - . e5 - . b4 .        | a5! - . f#5 - . d#5 e5    | f#5 - d#5 - b4 - . .
          b5! - . g5 - . e5 f#5      | g5 - b5 - d6 - b5 .       | c6! b5 a5 g5 - e5 a5 -    | b5! . b5 . b5! - . ."""),
    B=("""g5~ - - - e5 - c5 -        | f#5~ - - - a5 - f#5 -     | b5~ - - - g5 - d5 -       | g5~ - - - e5 - - -
          c6~ - - - a5 - e5 -        | d#5 - f#5 - a5 - f#5 -    | g5~ - - - b5 - g5 -       | a5 - f#5 - d#5 - b4 -""",),
    C=("""e5! . e5 g5 . b5 e5! .     | b5 - g5 - e5 - . .        | a5! . a5 c6 . e5 a5! .    | . . . . . . . .
          g5 - c6 - g5 - e5 -        | f#5 - a5 - f#5 - d#5 -    | e5! - g5 - b5 - g5 -      | . . . . . . . .""",)), {"C3": "", "C7": "bd"}, (0, 2), 8),
    lambda p: [p.tuned(each(p, ((0, 0), (1, 1), (2, 0), (3, 1)), lambda c, b, w: dict(b=b, n=root(c) + (0 if not w else 7 if root(c) < 44 else -5), len=.45, v=.9)), tuba, 0, .2, lot(), 1.3), p.bass([(0, 0, .8, .3), (3, 7, .5, .4), (4, 0, .8, .3), (7, 7, .5, .4)], .9),
               p.tuned(stabs(p, ((.5, .2), (1.5, .2), (2.5, .2), (3.5, .2)), 0, 3, .7), accordion, .4, .35, lot(), .7), tap(p, "7.77", lambda i, v: click_chain(i, v), -.5, .7), thud(p), tap(p, "....8.......8...", rim, -.25, .8),
               p.play(answers(p, ((1, 0),)), lambda e: riders(e["id"] % 6), .2, .8, tunnel(), .9), p.play(p.bars(lambda l, k, c, o: [dict(b=o + 3.5)] if k % 4 == 3 else []), lambda e: ship_bell(e["id"], .7, 86), .45, .6, lot(), .5), blinker(p, .4)],
    lambda p: [*grooves(p, "9.......9.......", "....9.......9...", "hat", "9.5.9.5.9.5.9.5."), p.ringing([(0, .8, .9), (1.5, .4, .6), (2, .8, .9), (3, .4, .7)], .5, .4), p.tuned(stabs(p, ((0, .25), (.75, .25), (1.5, .4), (3, .3)), 0, 3, .7), brass, -.45, .4, lot(), .55), p.play(each(p, ((1,), (3,)), lambda c, b: dict(b=b, v=.8)), lambda e: clap(e["id"], e["v"], 9), -.4, .6, lot(), .8)],
    lambda p: [p.tuned(p.lead("A", "C"), calliope, -.1, .5, lot(), 1.3), p.tuned(p.lead("B"), accordion, .1, .6, lot(), 1.4), p.guitar(p.lead(up=-12), .25, .5), p.tuned(p.lead("A"), lambda n, d, v, i: glock(n, 0, v), .4, .5, lot(), .45)],
    lambda p: [runs(p, (0, 1, 2, 3, 2, 1, 2, 3), lambda n, d, v, i: glock(n, 0, v), .7), runs(p, (3, 1, 2, 0, 3, 1, 2, 0), lambda n, d, v, i: marimba(n, .3, v), .7, 12, -.45), p.tuned(stabs(p, ((0, .25), (.75, .25), (1.5, .25), (2.5, .25), (3, .4)), 12), organ, -.5, .4, lot(), .6), p.picking(.1, .45, 0), *p.rolls(), tap(p, "9.7.9.77", tambourine, .6, .55)],
    lambda p: [*p.boss(low_blow(trombone, tuba), ((0, 0, .6), (.75, 0, .5), (1.5, 1, .4), (2, 1, 1.7)), ((0, 1), (.75, .6), (1.5, .7), (2, .95), (3, .6)), True, wide=tunnel()), p.play(p.bars(lambda l, k, c, o: [dict(b=o + .125 * q, v=.5 + .04 * q) for q in range(8)] if k % 4 == 3 else []), lambda e: ship_bell(e["id"], e["v"], 91), .5, .4, lot(), .35), p.play(each(p, ((0, 3.4),), lambda c, b, d: dict(b=b, c=c, d=d)), lambda e: choir(tuple(x - 12 for x in top(e["c"], 3)), e["d"] * p.s.beat, 1, "a", e["id"], .85), 0, .8, tunnel(), .5)])


@functools.lru_cache(None)
def click_chain(i=0, v=1.0):
    """One link of the chain that pulls the cars up."""
    return .5 * ratchet(i % 4, v, .06)


@functools.lru_cache(None)
def cocos(i=0, v=1.0):
    from redwater import coconut
    return coconut(i, i % 2 == 0, v)


def jaw(n, d, v):
    from redwater import jaw_harp
    return jaw_harp(n, d, v)


# ---- Rush Hour: a city in the evening sun, stuck in traffic since 1987
def walk(p, how, gain=1.2):
    """Four steps a bar: up the stairs in one, down again in the next."""
    def bar(l, k, c, o):
        if p.hold(l, k): return []
        a, third = root(c), 3 if "m" in c else 4
        up = [a, a + third, a + 7, a + 12] if k % 2 == 0 else [a + 12, a + 7, a + third, a + 7]
        return [dict(b=o + q, n=n, len=.92, v=.95 if q % 2 == 0 else .8) for q, n in enumerate(up)]
    return p.tuned(p.bars(bar), how, 0, .08, None, gain)


def upright(n, d, v=.9, i=0):
    """A double bass, played with two fingers and a lot of patience."""
    h = held(d, .004, .07); t = np.arange(len(h)) / SR; f = float(hz(n)) * (1 + .012 * np.exp(-t / .03))
    x = sum(a * np.sin(k * phase(f) + .3 * k) * np.exp(-t * (1.6 + 1.5 * k)) for k, a in ((1, 1), (2, .75), (3, .42), (4, .2), (5, .12), (6, .07)))
    x += .25 * bp(white(rng(f"upright{i % 8}"), len(t)), 500, 1800, 1) * np.exp(-t / .008)
    return x * h * v * .55


@functools.lru_cache(None)
def quarrel(i=0, v=1.0):
    """Two drivers who both had right of way."""
    x = np.zeros(int(1.9 * SR))
    for at, ns, d, truck in (((0, (66, 71), .12, 0), (.2, (66, 71), .34, 0), (.72, (59, 62), .2, 0), (1.0, (59, 62), .5, 0)), ((0, (52, 56, 59), .5, 1), (.68, (69, 74), .1, 0), (.84, (69, 74), .1, 0), (1.0, (69, 74), .5, 0)), ((0, (64, 67), .25, 0), (.375, (64, 67), .12, 0), (.56, (55, 59), .6, 0), (1.25, (71, 76), .1, 0)))[i % 3]:
        y = honk(ns, d, v, i, bool(truck)); a = int(at * SR); y = y[:len(x) - a]; x[a:a + len(y)] += y
    return x


city = Land(lambda: Piece("trip_city", "A A B C A B", dict(A="em a7 em b7 em a7 c b7", B="c d g em am d g b7", C="em em a7 a7 c d em b7"), dict(
    A=("""e5! . g5 a5 - b5 . e5      | - - . g5 a5 g5 e5 -       | b5! . a5 g5 - e5 . f#5    | d#5 - - f#5 - . . .
          e5! . g5 a5 - b5 . d6      | c#6 - - a5 - g5 e5 .       | g5 - e5 c5 - e5 g5 -      | f#5 d#5 b4 - a4 - b4 -""",
       """e5! . g5 a5 - b5 . e5      | - - . g5 a5 g5 e5 -       | b5! . a5 g5 - e5 . f#5    | d#5 - - f#5 - . . .
          e5! . g5 a5 - b5 . d6      | c#6 - - a5 - g5 e5 .       | g5 - e5 c5 - e5 g5 -      | f#5! . f#5 . b5! - . ."""),
    B=("""e5~ - - - - - g5 -         | f#5~ - - - a5 - - -       | b5~ - - - - a5 g5 -       | e5~ - - - - - . .
          c6 - b5 a5 - - e5 -        | a5 - f#5 d5 - - f#5 -     | g5~ - - - b5 - d6 -       | b5 - a5 f#5 - d#5 - b4""",),
    C=("""e5! . g5 . b5 . e5! .      | . . . . . . . .           | a5! . c#6 . e5 . a5! .    | . . . . . . . .
          g5 - e5 - c5 - e5 -        | f#5 - a5 - d6 - a5 -      | g5! - b5 - e6 - b5 -      | a5 f#5 d#5 b4 - f#5 a5 -""",)), clear=("C5",)),
    lambda p: [walk(p, upright, 2.0), p.tuned(stabs(p, ((.5, .3), (2.5, .2), (3.5, .3)), 0, 3, .6), lambda n, d, v, i: epiano(n, d, v), .4, .4, lot(), 1.1), tap(p, "....9.......9...", rim, .3, .9), tap(p, "7..37..37..37..3", shaker, -.5, 1.2), thud(p, "9.......7......."),
               p.play(answers(p, ((0, 0),)), lambda e: quarrel(e["id"] % 3), -.15, .6, lot(), 1.3), p.play(p.bars(lambda l, k, c, o: [dict(b=o + 3, v=.5), dict(b=o + 3.5, v=.6)] if k == 3 else [dict(b=o + q, v=.7) for q in (1.5, 2, 3.5)] if f"{l}{k}" == "C5" else []), lambda e: honk((71, 76), .13, e["v"], e["id"]), .6, .7, lot(), .6), blinker(p, .8)],
    lambda p: [*grooves(p, "9.....6.9.......", "....9..3....9.3.", "ride", "9...9.599...9.59"), p.ringing([(0, .3, .8), (1.5, .3, .7), (2.5, .3, .8)], .5, .4), p.tuned(stabs(p, ((.5, .2), (1.75, .2), (3.5, .25)), 0, 3, .7), lambda n, d, v, i: brass(n, d, v, i, True), -.45, .4, lot(), .8), p.play(each(p, ((1,), (3,)), lambda c, b: dict(b=b, v=.7)), lambda e: clap(e["id"], e["v"], 3), -.4, .5, lot(), .8)],
    lambda p: [p.tuned(p.lead("A", "C"), lambda n, d, v, i: reed(n - 12, d, v, i, (-5, 5), .3, 1.1), -.1, .5, lot(), 1.3), p.tuned(p.lead("A", "C"), lambda n, d, v, i: brass(n, d, v, i, True), .35, .5, lot(), .7), p.tuned(p.lead("B"), lambda n, d, v, i: vibes(n, min(1.8, d + .6), v, 4.6), .15, .6, lot(), 1.3), p.tuned(p.lead("B"), lambda n, d, v, i: reed(n - 12, d, v, i, (0,), .15, .8), -.15, .6, lot(), .9), p.guitar(p.lead(up=-12), .2, .4)],
    lambda p: [runs(p, (0, 2, 3, 1, 2, 0, 1, 3), lambda n, d, v, i: vibes(n, .3, v), .8), p.picking(.1, .5, 0), p.tuned(stabs(p, ((0, .25), (.75, .2), (1.5, .3), (2.75, .2), (3.25, .4)), 12), brass, -.5, .4, lot(), .55), *p.rolls(), tap(p, "7.7.9.7.7.7.9.77", tambourine, .6, .55), tap(p, "9..9..9.....9...", lambda i, v: cowbell(i, v, 700), .35, .35)],
    lambda p: [*p.boss(low_blow(trombone, tuba), ((0, 0, .4), (1.5, 0, .3), (2, 1, 1.7)), ((0, 1), (1.5, .7), (2, .95), (3.5, .5)), True, wide=lot()), p.play(p.bars(lambda l, k, c, o: [] if k % 2 else [dict(b=o + 3, n=(root(c) + 12, root(c) + 19, root(c) + 24))]), lambda e: honk(e["n"], .55, .8, e["id"], True), -.35, .6, lot(), .8),
               p.play(p.bars(lambda l, k, c, o: [dict(b=o + 2)] if k % 4 == 1 else []), lambda e: bosun([(0, 2100), (.5, 2150)], .5, .7, .05), .5, .6, lot(), .35)])


# ---- The Big Nap: a bed as large as a country. A lullaby that has to drive anyway
def musicbox(n, d=0, v=.8, i=0):
    """A comb with one tooth that is a bit late."""
    t = tline(1.3); f = float(hz(n + 12)) * (1 + .0015 * ((i * 7) % 5 - 2))
    return (np.sin(TAU * f * t) * np.exp(-t / .34) + .35 * np.sin(TAU * f * 2.003 * t) * np.exp(-t / .16) + .16 * np.sin(TAU * f * 5.4 * t) * np.exp(-t / .03) + .12 * bp(white(rng(f"tooth{i % 6}"), len(t)), 1500, 3800, 1) * np.exp(-t / .004)) * v * .3


@functools.lru_cache(None)
def sleeper(i=0, v=1.0):
    """In, out, and something about Tuesday."""
    from voice import say
    r, x = rng(f"sleeper{i}"), np.zeros(int(1.6 * SR))
    f = (95, 130, 78, 160)[i % 4]
    for at, l, a, b, f0, f1, br in ((0, .62, "a", "o", f, f * .85, .7), (.72, .7, "o", "u", f * 1.5, f * 1.1, .5)):
        y = say(r, [(0, a), (l, b)], [(0, f0), (l, f1)], [(0, 0), (l * .4, 1), (l, 0)], l, .9, br); t = tline(len(y) / SR)[:len(y)]
        y = y * (1 + .6 * np.sin(TAU * 24 * t)) if at == 0 else y
        k = int(at * SR); y = y[:len(x) - k]; x[k:k + len(y)] += v * y
    return .7 * x


@functools.lru_cache(None)
def pillow(i=0, v=1.0):
    r = rng(f"pillow{i % 6}"); t = tline(.28)
    return (np.sin(TAU * np.cumsum(95 + 90 * np.exp(-t / .03)) / SR) * np.exp(-t / .07) + 1.4 * bp(white(r, len(t)), 220, 1300, 1) * np.exp(-t / .035)) * v * .6


nap = Land(lambda: Piece("trip_nap", "A A B A C B", dict(A="g em c d g em am d", B="em b7 c g am d g d7", C="g g c c em em am d7"), dict(
    A=("""d5~ - - - b4 - d5 -        | g5~ - - - e5 - - -        | e5~ - - - c5 - e5 -       | d5~ - - - - - . .
          g5~ - - - d5 - g5 -        | b5~ - - - g5 - - -        | a5~ - - - e5 - c5 -       | d5 - f#5 - a5 - . .""",
       """d5~ - - - b4 - d5 -        | g5~ - - - e5 - - -        | e5~ - - - c5 - e5 -       | d5~ - - - - - . .
          g5~ - - - d5 - g5 -        | b5~ - - - g5 - - -        | a5~ - - - c6 - a5 -       | f#5 - a5 - d5! - . ."""),
    B=("""b5~ - - - g5 - e5 -        | a5~ - - - f#5 - d#5 -     | g5~ - - - e5 - c5 -       | b4~ - d5 - g5 - - -
          c6~ - - - a5 - e5 -        | f#5 - a5 - d6 - a5 -      | b5~ - - - - - g5 -        | a5 - f#5 - d5 - - -""",),
    C=("""d5! . g5 . b5 . g5! .      | b5 - g5 - d5 - . .        | e5! . g5 . c6 . g5! .     | . . . . . . . .
          b5 - g5 - e5 - g5 -        | e5 g5 b5 - g5 e5 b4 -     | c6 - a5 - e5 - a5 -       | f#5 - a5 - c6 - d6! -""",)), {"C3": "bd"}, (0, 2)),
    lambda p: [p.tuned(each(p, ((0, 0, 1.6), (2, 7, .9), (3, 12, .8)), lambda c, b, u, d: dict(b=b, n=root(c) + (u if u != 7 or root(c) < 46 else -5), len=d, v=.9)), upright, 0, .1, None, 2.0), place(nylon(p.s, [{**e, "n": e["n"] + 12, "on": j % 4} for j, e in enumerate(arps(p, (0, 1, 2, 1, 3, 1, 2, 1), 0, .5, .6))]), .4, .4, lot(), 1.3),
               p.play(p.bars(lambda l, k, c, o: [dict(b=o, k=(k // 2) % 2)] if k % 2 == 0 and not p.hold(l, k) else []), lambda e: sleeper(2 * e["k"], .7), -.35, .6, lot(), .8), tap(p, "5...3...5...3...", shaker, -.5, 1.3), thud(p, "9...|5...|7...|5...", .7), tap(p, "....8.......8...", pillow, -.2, .8), p.play(answers(p, ((0, 0), (2, 1))), lambda e: sleeper(e["id"] % 4), .15, .6, lot(), 1.4),
               p.tuned(each(p, ((1.5, .4), (3.5, .4)), lambda c, b, d: [dict(b=b, n=x + 12, len=d, v=.45) for x in top(c, 2)]), musicbox, -.35, .5, lot(), .7), blinker(p, .4)],
    lambda p: [*grooves(p, "9...9...9...9...", "....9.......9..5", "hat", "5.8.5.8.5.8.5.8."), p.ringing([(.5, .4, .8), (1.5, .4, .8), (2.5, .4, .8), (3.5, .4, .8)], .5, .4), p.play(each(p, ((0, 3.5),), lambda c, b, d: dict(b=b, c=c, d=d)), lambda e: choir(tuple(top(e["c"], 3)), e["d"] * p.s.beat, 1, "u", e["id"], 1.0), 0, .7, lot(), .35), p.play(each(p, ((1, .9), (3, .9)), lambda c, b, v: dict(b=b, v=v)), lambda e: pillow(e["id"], e["v"]), -.45, .5, lot(), .9)],
    lambda p: [p.tuned(p.lead(), lambda n, d, v, i: musicbox(n, d, v, i), .1, .5, lot(), 1.9), p.tuned(p.lead("A", "C"), flute, -.25, .5, lot(), .7), p.tuned(p.lead("B"), lambda n, d, v, i: fiddle(n - 12, d, v, i, .1), -.2, .6, lot(), .9), p.guitar(p.lead(up=-12), .2, .6)],
    lambda p: [runs(p, (0, 1, 2, 3, 2, 3, 1, 2), lambda n, d, v, i: glock(n, 0, v), .7), runs(p, (3, 2, 1, 0, 1, 2, 3, 1), lambda n, d, v, i: marimba(n, .3, v), .8, 12, -.45), p.picking(.1, .5, 0), *p.rolls(), tap(p, "6...6...6...6...", tambourine, .6, 1.1), p.tuned(stabs(p, ((0, .4), (1.5, .4), (3, .5)), 12), accordion, -.5, .4, lot(), .5)],
    lambda p: [*p.boss(low_blow(trombone, tuba), ((0, 0, 1.3), (1.5, 1, .4), (2, 1, 1.8)), ((0, 1), (1.5, .6), (2, .95), (3, .6)), True, wide=lot()), p.tuned(each(p, ((0, 0), (.75, 0), (1.5, 7), (2.5, 0), (3.25, 12)), lambda c, b, u: dict(b=b, n=root(c) + (u if u != 7 or root(c) < 44 else -5), len=.5, v=.9)), lambda n, d, v, i: rubber(n, d, v, 1.5), .2, .3, lot(), .8),
               p.play(p.bars(lambda l, k, c, o: [dict(b=o + 2)] if k % 4 == 3 else []), lambda e: sleeper(e["id"] % 4, 1.1), -.3, .7, lot(), .8)])


LANDS = dict(coast=coast, redwater=redwater, dam=dam, ship=ship, corn=corn, airport=airport, ski=ski, moon=moon, park=park, city=city, nap=nap)
SET = {"trip_" + n: (l.piece, l.layers) for n, l in LANDS.items()}
run(SET, {})
if __name__ == "__main__":
    main()
