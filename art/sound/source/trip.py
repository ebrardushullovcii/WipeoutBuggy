"""Road Trip. Music for a car that doesn't stop, and for a driver who would like it to.
  trip         windows down: road rock in G, a bass that runs, a bottle neck guitar and a horn with two notes that don't love each other
  trip_b       the night shift: disco on a surf board in E minor, a rubber bass, an electric piano, two clapping passengers
  trip_last    the last exit: half as fast and twice as heavy, for the boss at the end of the road
  trip_garage  the radio in the garage: a lazy funk with an electric piano, a clavinet, a ratchet and somebody under the car
  trip_win, trip_lose"""
from modes_band import *

ONE = lambda: Piece("trip", "A A B C D B", dict(A="g g c g em d c d", B="em c g d em c am d7", C="g g c c g g c d", D="em em c c g g am d7"), dict(
    A=("""d5! - d5 b4 - g4 a4 b4     | - - g4 - . d4 g4 a4       | c5! - c5 e5 - c5 a4 g4     | b4~ - - - - - . .
          e5! - e5 g5 - e5 d5 b4     | a4 - - d5 - - f#5 -       | g5! - e5 c5 - g4 a4 c5     | d5 - f#5 - a5 - f#5 d5""",
       """d5! - d5 b4 - g4 a4 b4     | - - g4 - . d4 g4 a4       | c5! - c5 e5 - c5 a4 g4     | b4~ - - - - - . .
          e5! - e5 g5 - e5 d5 b4     | a4 - - d5 - - f#5 -       | e5! - g5 a5 - g5 e5 c5     | d5! - - - . a4 b4 d5"""),
    B=("""b5~ - - - g5 - e5 -        | g5~ - - - e5 - c5 -       | d5~ - - - b4 - g4 -        | a4 - d5 - f#5 - - -
          b5~ - - - g5 - e5 -        | c6~ - - - g5 - e5 -       | a5 - - e5 - - c5 -         | f#5 - a5 - c6 - a5 f#5""",),
    C=("""g4! g4 b4 d5 . . g5! .     | . . . . . . . .           | c5! c5 e5 g5 . . c6! .     | . . . . . . . .
          b4! - d5 g5 - d5 b4 -      | g4 - b4 d5 - b4 g4 -      | e5! - g5 c6 - g5 e5 -      | f#5 - a5 - d5 e5 f#5 a5""",),
    D=("""e4! . e4 g4 . a4 b4! .     | - . b4 a4 g4! - e4 .      | c5! . c5 b4 . a4 g4! .     | - . e4 g4 a4! - g4 .
          b4! . b4 d5 . b4 g4! .     | - . g4 a4 b4! - d5 .      | c5! . a4 . e4 . a4 b4      | c5! - a4 - f#4 - d4 -""",)), {"C1": "", "C3": "bdrc"}, (0, 1, 2), low="D")
TWO = lambda: Piece("trip_b", "A B A B C A", dict(A="em em c d em em am b7", B="c d g em am c d b7", C="em em d d c c am b7"), dict(
    A=("""b4! - - e5 - - g5 -        | f#5~ - - - . . . .        | g5! - - e5 - - c5 -        | a5~ - - - . . . .
          b5! - - g5 - - e5 -        | b4~ - - - . . . .         | c5 - - e5 - - a5 -         | f#5~ - - - d#5 - b4 -""",
       """b4! - - e5 - - g5 -        | f#5~ - - - . . . .        | g5! - - e5 - - c5 -        | a5~ - - - . . . .
          b5! - - g5 - - e5 -        | b5~ - - - . . . .         | c6! - - a5 - - e5 -        | b5~ - - - - - . ."""),
    B=("""g5~ - - - - - e5 -         | f#5~ - - - - - a5 -       | g5~ - - - b5 - - -         | e5~ - - - - - b4 -
          c5 - - e5 - - a5 -         | g5~ - - - e5 - c5 -       | d5 - - f#5 - - a5 -        | b5! - - - f#5 - d#5 -""",),
    C=("""e5! . e5 . . g5 . e5       | b4 . b4 . . e5 . b4       | d5! . d5 . . f#5 . d5      | . . . . . . . .
          c5 . e5 . g5 . c6 .        | b5 . g5 . e5 . g5 .       | a5 . e5 . c5 . e5 .        | d#5 . f#5 . a5 . b5 .""",)), {"C3": "d"}, (0, 2))
LAST = lambda: Piece("trip_last", "A A B C A B", dict(A="em em c d em em c b7", B="am c g d am c b7 b7", C="em em em em c d c b7"), dict(
    A=("""e4! - - - b4 - - -         | g4 - - f#4 - - e4 -       | g4! - - - c5 - - -         | d5 - - c5 - - b4 -
          e5! - - - b4 - - -         | g5 - - f#5 - - e5 -       | c5! - - e5 - - g5 -        | f#5 - - d#5 - - b4 -""",
       """e4! - - - b4 - - -         | g4 - - f#4 - - e4 -       | g4! - - - c5 - - -         | d5 - - c5 - - b4 -
          e5! - - - b4 - - -         | g5 - - a5 - - b5 -        | c6! - - g5 - - e5 -        | d#5 - f#5 - b5! - - -"""),
    B=("""a4~ - - - c5 - e5 -        | g5~ - - - - - e5 -        | d5~ - - - b4 - d5 -        | f#5~ - - - - - a5 -
          c6~ - - - a5 - e5 -        | g5~ - - - - - c5 -        | d#5~ - - - f#5 - - -       | b5! - a5 - f#5 - d#5 -""",),
    C=("""e4! e4 . e4 g4 . b4! .     | g4 - - e4 - . b4 -        | e4! e4 . e4 b4 . e5! .     | . . . . . . . .
          e5! - c5 - g4 - c5 -       | f#5! - d5 - a4 - d5 -     | g5! - e5 - c5 - e5 -       | f#5 - a5 - b5! - - -""",)), {"C3": "bdcrx"}, ())

lot = lambda: hall("the car park", .9, 4800)
garage = lambda: hall("the garage", .75, 5200)
tunnel = lambda: hall("the tunnel", 2.0, 3600)


def horns(p, gain=.8):
    """Where the band holds its breath, the traffic has something to say."""
    ev = answers(p, ((0, .35), (.5, .35), (1, 1.1), (2.5, .9)))
    return p.play(ev, lambda e: honk((62, 66) if e["w"] != .9 else (45, 50, 54), e["w"] * p.s.beat, .9, e["id"], e["w"] == .9), .25, .45, lot(), gain)


def blinker(p, gain=.5):
    """Somebody has been turning left since Tuesday."""
    return p.play(p.bars(lambda l, k, c, o: [dict(b=o + q, hi=q % 2 == 0, v=.6) for q in range(4)] if k >= 6 or p.hold(l, k) else []), lambda e: block(e["id"] % 2, e["v"], 91 if e["hi"] else 86), -.55, .15, lot(), gain)


def one1(p):
    palm = p.bars(lambda l, k, c, o: [] if p.hold(l, k) else [dict(b=o + q * .5, n=root(c) + 12 + (7 if q in (3, 6) else 0), len=.45, v=.85 if q % 4 == 0 else .6, mute=.5) for q in range(8)])
    return [p.bass([(q, 0 if q not in (3, 7) else 7 if q == 3 else 10, .9, .2) for q in range(8)], 1.5), place(amp(p.s.strings(palm, soft=.3, ring=2, damp=.24), 1.8, 1.5, 4200), .4, .3, p.sp, .62),
            p.play(grid("7.5.9.5.7.5.9.57", .25, bars=48), lambda e: shaker(e["id"], e["v"]), -.5, .2, None, 1.5), p.play(grid("9...|..6.|9...|....", bars=48), lambda e: kick(e["id"], .5 + .4 * e["v"]), 0, .1, None, .75),
            p.play(grid("....|8...|....|8...", bars=48), lambda e: rim(e["id"], e["v"]), -.25, .5, lot(), .9), horns(p), blinker(p)]


def one2(p):
    return [*grooves(p, "9.....6.9.9.....", "....9.......9...", "ride", "8.5.8.5.8.5.8.5.", ((0, "kick"), (1, "snare"), (1.5, "snare"), (2, "kick"), (3, "snare"))), p.ringing([(0, 1.4, .9), (1.5, .4, .6), (2, .9, .85), (3, .4, .7), (3.5, .4, .6)], .5, .44, 2.0),
            p.play(each(p, ((1,), (3,)), lambda c, b: dict(b=b, v=.85)), lambda e: clap(e["id"], e["v"], 7), -.45, .6, lot(), .8), p.play(grid("5.9.5.9.", .5, bars=48), lambda e: tambourine(e["id"], e["v"]), .6, .2, None, .7)]


def one3(p):
    return [place(slide_guitar(p.s, p.lead()), -.1, .6, p.sp, 1.0), p.guitar(p.lead("A", "C", up=-12), .35, .45), p.tuned(p.lead("B"), lambda n, d, v, i: reed(n, d, v, i, (0.0, 3.0), .5, .85, True), .35, .5, lot(), .9),
            p.tuned(p.lead("D", up=-12), lambda n, d, v, i: mix(trombone(n, d, v, i, .8), .7 * tuba(n - 12, d, v, i)), -.15, .45, lot(), 2.2), p.tuned(p.lead("D"), lambda n, d, v, i: reed(n, d, v, i, (0.0, 3.0), .5, .85, True), .35, .5, lot(), .35)]


def one4(p):
    return [p.tuned(stabs(p, ((0, .9), (1.5, .4), (2, .4), (2.5, .4), (3, .8)), 12, 3, .8), lambda n, d, v, i: organ(n, d, v, .2, 6.8), -.5, .4, lot(), .8), place(banjo(p.s, arps(p, (0, 2, 3, 1, 2, 3, 0, 3), 12), 4), .45, .3, lot(), .75),
            p.picking(.1, .5, 0), *p.rolls(), p.play(grid("8.6.8.66", .25, bars=48), lambda e: cowbell(e["id"], e["v"], 590), .6, .2, None, .4)]


def one5(p):
    rig = each(p, ((0, 1.6),), lambda c, b, d: dict(b=b, c=c, d=d))
    rig = [e for e in rig if int(e["b"] // 4) % 4 == 0]
    return [*p.boss(lambda n, d, v, i: trombone(n - 12, d, v, i, 2) + .7 * tuba(n, d, v, i), ((0, 0, .8), (1, 0, .4), (1.5, 1, .4), (2, 1, 1.7)), ((0, 1), (1, .5), (2, .95), (2.5, .5), (3, .7)), wide=lot()),
            p.play(rig, lambda e: honk(tuple(root(e["c"]) + x for x in (0, 7, 12)), e["d"] * p.s.beat, 1, e["id"], True), -.3, .7, tunnel(), .8), p.play(p.bars(lambda l, k, c, o: [dict(b=o + 2)] if k % 2 else []), lambda e: ratchet(e["id"], 1, .5), .5, .4, lot(), .6)]


def talks(l, k): return l == "A" and k in (1, 3, 5)              # the guitar lets a note ring, and the bass has an opinion


def two1(p):
    octaves = p.bars(lambda l, k, c, o: [] if p.hold(l, k) else [dict(b=o + q * .5, n=root(c) + (12 if q % 2 else 0) + (10 - 12 if q == 7 and root(c) > 41 else 0), len=.34, v=.95 if q % 2 == 0 else .75) for q in range(8) if not talks(l, k) or q < 4])
    talk = p.bars(lambda l, k, c, o: [dict(b=o + 2 + q, n=root(c) + u, len=d, v=v) for q, u, d, v in ((0, 12, .3, 1), (.5, 12, .2, .8), (.75, 7, .2, .8), (1, 12, .4, 1), (1.5, 7, .4, .95))] if talks(l, k) else [])
    keys = stabs(p, ((0, .9, .8), (1.75, .3, .7), (2.5, 1.2, .8)), 0, 4, .6)
    return [p.tuned(octaves, lambda n, d, v, i: rubber(n, d, v, 1.1), 0, .05, None, 1.1), p.tuned(talk, lambda n, d, v, i: rubber(n, d, v, 1.9), 0, .12, None, 1.25), p.tuned(keys, epiano, .35, .4, lot(), 1.0), p.play(grid("9...9...9...9...", .25, bars=48), lambda e: kick(e["id"], .5 + .35 * e["v"]), 0, .08, None, .62),
            p.play(grid("..7...7...7...75", .25, bars=48), lambda e: hat(e["id"], e["v"], .45), .45, .2, None, 1.9), p.play(grid("6.46.46.6.46.464", .25, bars=48), lambda e: conga(e["id"], e["v"], e["id"] % 3 == 0, e["id"] % 5 == 0), -.45, .3, lot(), .6), horns(p, .7), blinker(p, .45)]


def two2(p):
    funk = p.bars(lambda l, k, c, o: [] if p.hold(l, k) else [e for q, v in ((.5, .8), (.75, .6), (2.5, .8), (3.5, .7)) for e in strum(c, o + q, .14, v, up=q % 1 > .5, gap=.004, pick=(3, 6), mute=.3)])
    return [*grooves(p, "9...9...9...9...", "....9.......9..5", "hat", "5396 5396 5396 5398".replace(" ", ""), ((0, "kick"), (1, "snare"), (2.5, "kick"), (3, "snare"))), place(amp(chords(p.s, funk, soft=.2, damp=.16), 1.3), .5, .4, p.sp, .42),
            p.play(p.bars(lambda l, k, c, o: [dict(b=o + q, v=.9) for q in ((0, .75, 1.5, 2, 3) if p.hold(l, k) else (1, 3))]), lambda e: clap(e["id"], e["v"], 8), -.45, .7, lot(), .85), p.tuned(stabs(p, ((0, 3.6),), 12, 3, .5), lambda n, d, v, i: fiddle(n, d, v, i), .1, .7, lot(), .42)]


def two3(p):
    return [place(slide_guitar(p.s, p.lead("A")), -.12, .6, p.sp, 1.0), p.guitar(p.lead("A", up=-12), .2, .5), p.guitar(p.lead("C"), -.12, 1.0), p.tuned(p.lead("A", "C"), lambda n, d, v, i: vibes(n, min(1.6, d + .5), v, 5.0), .3, .5, lot(), .45), p.tuned(p.lead("B"), lambda n, d, v, i: scat(n - 12 * (n > 78), d, v, i, "u"), .15, .6, lot(), 1.1), place(slide_guitar(p.s, p.lead("B")), -.2, .6, p.sp, .8)]


def two4(p):
    clav = [dict(b=e["b"], n=e["n"], len=.2, v=e["v"]) for e in arps(p, (0, 3, 1, 2), 0, .5)]
    return [place(clavinet(p.s, clav), .4, .3, lot(), 1.0), p.tuned(stabs(p, ((1.5, .2), (3.25, .2), (3.75, .3)), 12), brass, -.5, .4, lot(), .6), *p.rolls(), p.play(grid("8.8.8.88", .25, bars=48), lambda e: cowbell(e["id"], e["v"], 540), .6, .2, None, .4)]


def two5(p):
    siren = p.bars(lambda l, k, c, o: [dict(b=o + q, n=n, len=.95, v=.7) for q, n in ((0, 76), (1, 71), (2, 76), (3, 71))] if k % 4 == 3 and not p.hold(l, k) else [])
    return [*p.boss(lambda n, d, v, i: trombone(n - 12, d, v, i, .8) + .8 * brass(n - 12, d, v, i), ((0, 0, .5), (.75, 0, .4), (1.5, 0, .4), (2, 1, 1.6)), ((0, 1), (1, .6), (2, 1), (3, .7)), wide=tunnel()),
            p.tuned(siren, lambda n, d, v, i: reed(n, d, v, i, (0.0, 9.0), 0, .7), .45, .6, tunnel(), .6), p.play(answers(p, ((0, 0), (1, 0), (2, 0), (3, 0))), lambda e: timpani(40, e["id"], 1), 0, .5, tunnel(), .9)]


def last1(p):
    """A long tunnel, slow drums, and a low string that is late for something. It never stops, not even for the jokes."""
    riff = [(0, 0, .5, .3), (1.5, 0, .5, .3), (3, 12, .5, .3), (4, 0, .5, .3), (5.5, 0, .5, .3), (7, 7, .8, .3)]
    push = p.bars(lambda l, k, c, o: [dict(b=o + q * .25, n=root(c) + u, len=.24, v=.95 if u or q in (0, 8) else .7, mute=.15 if u else .5) for q, u in ((0, 0), (1, 0), (3, 0), (4, 0), (6, 12), (7, 12 if k % 2 else 7), (8, 0), (9, 0), (11, 0), (12, 0), (14, 7), (15, 12 if k % 4 == 3 else 7))])
    return [p.bass(riff, 1.3), place(amp(p.s.strings(push, soft=.34, ring=1.5, damp=.26, pick=.14), 2.6, 2.0, 3800), .15, .25, p.sp, .95),
            p.play(grid("9.......6.......", .25, bars=48), lambda e: timpani(40, e["id"], e["v"]), .1, .4, tunnel(), .75), p.play(grid("7.3.5.3.7.3.5.35", .25, bars=48), lambda e: hat(e["id"], e["v"]), .5, .2, None, 2.0), p.play(grid("....|....|8...|....", bars=48), lambda e: rim(e["id"], e["v"]), -.3, .9, tunnel(), .9),
            p.tuned(each(p, ((0, 3.7),), lambda c, b, d: dict(b=b, n=top(c, 2)[0], len=d, v=.5)), lambda n, d, v, i: reed(n, d, v, i, (-5.0, 4.0), 0, 1.2), .3, .8, tunnel(), .3), p.play(answers(p, ((2, 0),)), lambda e: honk((40, 47, 52), .7, .9, 0, True), .25, .6, tunnel(), .8)]


def last2(p):
    wall = p.bars(lambda l, k, c, o: [] if p.hold(l, k) else [e for q, d, v in ((0, 1.4, 1), (1.5, .4, .7), (2, .9, .9), (3, .4, .7), (3.5, .4, .8)) for e in strum(c, o + q, d, v, gap=.006, pick=(0, 4))])
    jabs = p.bars(lambda l, k, c, o: [dict(b=o + q, n=root(c) + 12) for q in (3, 3.5)] if k % 4 == 3 or 128 <= o < 160 else [])
    run_ = p.bars(lambda l, k, c, o: [] if o < 160 else [dict(b=o + q, on="snare", v=.85) for q in (1, 3)] + [dict(b=o + q * .5, on="kick", v=.8 if q % 2 == 0 else .5) for q in range(8)] + [dict(b=o + q * .25, on="snare", v=.16 + .045 * k) for q in range(16) if k > 3 and q % 4])
    run_ += [dict(b=80 + q * .5, on="kick", v=.8 if q % 2 == 0 else .5) for q in range(16)] + [dict(b=80 + q * .25, on="snare", v=.85 if q % 8 == 4 else .2 + .012 * q) for q in range(32) if q % 4 or q % 8 == 4]   # half a minute in, a short taste of the end
    return [*grooves(p, "9.....6...7.....", "........9......4", "hat", "9.5.9.5.9.5.9.5.", None), *p.kit(run_), place(crunch(p.s, wall), .5, .4, p.sp, .34), place(crunch(p.s, [{**e, "v": e["v"] * .95, "late": e.get("late", 0) + .012} for e in wall], 2.6), -.5, .4, p.sp, .26),
            p.play(each(p, ((2,),), lambda c, b: dict(b=b, v=1)), lambda e: clap(e["id"], 1, 10), -.2, .9, tunnel(), .6),
            p.play(jabs, lambda e: mix(brass(e["n"], .2, .9, e["id"]), trombone(e["n"] - 12, .2, 1, e["id"]), .5 * anvil(e["id"], .8)), .1, .5, tunnel(), .8)]


def last3(p):
    return [p.guitar(p.lead(), -.12, 1.0), p.tuned(p.lead("A", "C"), lambda n, d, v, i: trombone(n, d, v, i), .3, .6, tunnel(), .9), p.tuned(p.lead("B"), lambda n, d, v, i: brass(n, d, v, i), .25, .6, tunnel(), 1.1), place(theremin(p.s, p.lead("B")), -.3, .7, tunnel(), .4)]


def last4(p):
    return [p.tuned(arps(p, (0, 1, 3, 1, 2, 1, 3, 2), 12), lambda n, d, v, i: organ(n, d, v, .15, 7), .45, .4, tunnel(), .8), p.picking(-.1, .5, 0), *p.rolls(), p.tuned(stabs(p, ((0, .6), (1.5, .3), (2, .6), (3, .3), (3.5, .3)), 12), brass, -.5, .5, tunnel(), .55), p.play(grid("9.7.9.7.", .25, bars=48), lambda e: tambourine(e["id"], e["v"]), .6, .2, None, .6)]


def last5(p):
    ah = p.bars(lambda l, k, c, o: [dict(b=o, c=c, d=3.6 if not p.hold(l, k) else 1.8)])
    def higher(l, k, c, o):                                         # the strings climb for eight bars, and then they start again a bit more worried
        pool = [n for n in range(64, 89) if n % 12 in {x % 12 for x in top(c, 3)}]
        n = pool[min(len(pool) - 1, k)]
        return [dict(b=o + q * .25, n=n, len=.22, v=.5 + .05 * k + (.12 if q % 4 == 0 else 0)) for q in range(16)]
    chase = p.bars(lambda l, k, c, o: [] if l == "A" and k < 4 and o < 128 or p.hold(l, k) else [dict(b=o + q, on="snare", v=.8) for q in (1, 3)] + [dict(b=o + q, on="kick", v=v) for q, v in ((0, .9), (.5, .55), (1.5, .6), (2, .9), (2.5, .55), (3.5, .7))])   # this lap he doesn't walk
    climb = p.bars(higher)
    return [*p.kit(chase), *p.boss(lambda n, d, v, i: brass(n - 12, d, v, i) + .9 * trombone(n - 12, d, v, i, 2), ((0, 0, .5), (.75, 0, .3), (1.5, 1, .4), (2, 0, .5), (2.75, 0, .3), (3.25, 1, .7)), ((0, 1), (.75, .6), (1.5, .8), (2, 1), (2.5, .5), (3, .7), (3.5, .7)), True, wide=tunnel()),
            p.play(ah, lambda e: choir(tuple(top(e["c"], 3)), e["d"] * p.s.beat, 1, "o", e["id"], .88), 0, .9, tunnel(), .3), p.tuned(climb, lambda n, d, v, i: fiddle(n, d, v, i), -.35, .6, tunnel(), .75), p.play(grid("9.5.7.5.9.5.7.57", .25, bars=48), lambda e: timpani(40, e["id"], e["v"]), .1, .4, tunnel(), .5), p.play(answers(p, ((0, 0), (.5, 0), (1, 0), (2, 0), (3, 0))), lambda e: anvil(e["id"], .9), .4, .6, tunnel(), .6)]


GCH = "em7 em7 am7 d7 em7 em7 cmaj7 b7 g6 g6 cmaj7 cmaj7 am7 d7 gmaj7 b7 em7 em7 am7 d7 cmaj7 am7 b7 b7"
GLD = """. . b4 d5 - e5 - . | . . . . g4 a4 b4 . | c5 - - a4 - e4 - . | . . f#4 a4 - c5 - . | . . b4 d5 - e5 g5 . | - - e5 - d5 b4 - . | g4 - b4 - e5 - d5 - | d#5 - - - . . . .
         d5 - - b4 - g4 - . | . . . . d4 g4 a4 b4 | c5 - - - b4 - g4 - | e4 - - - . . . . | c5 - - e5 - - g5 - | f#5 - d5 - c5 - a4 - | b4 - - - d5 - f#5 - | b4 - - - . . . .
         . . b4 d5 - e5 - . | g5 - e5 - d5 b4 - . | c5 - - a4 - e5 - . | d5 - c5 - a4 - f#4 - | g4 - b4 - e5 - g5 - | a5 - g5 - e5 - c5 - | d#5 - f#5 - a5 - f#5 - | b4 - - - . . . ."""


def garage_radio(gain=-25.0):
    s = Song("trip_garage", 80, 24, pre_bars=2)
    ir = garage()
    low, keys, clv, dr, tools = [], [], [], [], []
    for k, c in enumerate(GCH.split()):
        o, n = 4 * k, root(c)
        up = 12 if n < 46 else 7
        low += [dict(b=o + q, n=n + u, len=d, v=v, mute=m) for q, u, d, v, m in ((0, 0, .7, .95, .1), (.75, 0, .2, .6, .4), (1.5, up, .3, .7, .3), (1.75, 10 if up == 12 else 3, .4, .65, .3), (2.5, 0, .5, .8, .2), (3.25, 7 if n < 44 else -5, .25, .6, .3), (3.5, 10 if up == 12 else -2, .4, .7, .3))]
        keys += [dict(b=o + q, n=x, len=d, v=v) for q, d, v in ((0, 1.2, .55), (1.75, .6, .42), (2.75, 1.0, .48)) for x in top(c, 4)]
        t = top(c, 3)
        if 8 <= k < 12:                                             # the clavinet goes and looks for a sandwich, the keys take over
            keys += [dict(b=o + q, n=t[j] + 12, len=d, v=v) for q, j, d, v in (((.5, 0, .9, .5), (1.5, 1, .9, .5), (2.5, 2, 1.4, .6)) if k % 2 == 0 else ((0, 2, 1.8, .55),))]
        else: clv += [dict(b=o + q, n=t[j], len=.18, v=v) for q, j, v in (((.75, 1, .7), (2.25, 2, .7), (3.25, 1, .55)) if k % 2 == 0 else ((.75, 1, .7), (1.25, 2, .5), (2.5, 0, .55), (3.75, 2, .5)))]
        dr += [dict(b=o + q, on="kick", v=v) for q, v in ((0, .85), (1.75, .5), (2.5, .7))] + [dict(b=o + q, on="snare", v=v) for q, v in ((1, .6), (3, .65), (3.75, .2), (2.25, .16))] + [dict(b=o + q * .25 + (.035 if q % 2 else 0), on="hat", v=(.55, .22, .4, .28)[q % 4]) for q in range(16)]
        if k % 8 == 3: tools += [dict(b=o + q, w="ratchet") for q in (1.5, 2.5)]
        if k % 8 == 7: tools += [dict(b=o + q, w="hammer", v=v) for q, v in ((2, .5), (2.5, .5), (3, .8))]
        if k % 12 == 9: tools += [dict(b=o + 3.5, w="drop")]
    def tool(e):
        if e["w"] == "ratchet": return ratchet(e["id"], .8, .45)
        if e["w"] == "hammer": return hammer(e["id"], e["v"], True)
        out = np.zeros(secs(1.0))                                   # a spanner falls, and nobody says what it fell on
        for q, v in ((0, 1), (.14, .6), (.235, .4), (.30, .25), (.34, .15)): add(out, modes([1730, 2810, 4240, 5900], [.22, .16, .1, .06], [1, .7, .5, .3], .5, .0002), q, v)
        return out * .35
    x = [place(bass(s, low, 2.2), 0, gain=.75), calls(keys, s, epiano, -.25, .4, ir, .85), place(clavinet(s, clv), .5, .3, ir, .36), *kit(s, dr, ir, {**SEATS, "kick": (0, .1, .6), "snare": (.06, .3, .55), "hat": (.35, .2, .9)}),
         calls(tune(GLD, v=.62), s, lambda n, d, v, i: mix(vibes(n, min(2.2, d + .7), v, 4.4), .35 * reed(n, d, v, i, (0.0, 3.0), .4, 1.0, True)), .1, .55, ir, 1.1), place(s.hits(tools, tool), .6, .8, ir, .7)]
    return {"trip_garage": bus(s, x, gain)}


def win(gain=-17.0):
    """Handbrake, horn, applause."""
    def make_(s, ir, sp):
        cs = ("g", "c", "em", "d")
        ld = tune("d5! - d5 b4 - g4 a4 b4 | c5! - c5 e5 - c5 e5 g5 | b5! - b5 g5 - e5 g5 b5 | a5! - f#5 a5 - f#5 a5 c6 | b5!~ - - - - - - -", v=.9)
        rh = [e for k, c in enumerate(cs) for q, d, v, u in ((0, 1.3, .9, 0), (1.5, .8, .6, 1), (2.5, 1.3, .85, 0)) for e in strum(c, 4 * k + q, d, v, bool(u))] + strum("g", 16, 4, 1, gap=.022)
        lo = [dict(b=4 * k + q * .5, n=root(c), len=.45, v=.95 if q % 4 == 0 else .75) for k, c in enumerate(cs) for q in range(8)] + [dict(b=16, n=43, len=4, v=1)]
        dr = [dict(b=4 * k + q, on=w, v=v) for k in range(4) for q, w, v in ((0, "kick", 1), (1, "snare", .95), (1.5, "kick", .6), (2, "kick", .9), (3, "snare", 1))] + [dict(b=14 + .25 * q, on="tom", m=(9, 9, 7, 7, 5, 5, 0, 0)[q], v=.6 + .05 * q) for q in range(8)] + [dict(b=b, on="crash", v=1) for b in (0, 16)] + [dict(b=16, on="kick", v=1)]
        hk = [dict(b=17 + q, d=d) for q, d in ((0, .25), (.5, .25), (1, .8))]
        return [place(slide_guitar(s, ld), -.1, .6, sp, .95), calls(ld, s, lambda n, d, v, i: brass(n - 12 * (n > 76), d, v, i), .3, .5, lot(), .9), place(amp(chords(s, rh, soft=.3, ring=2.6), 1.8), .5, .5, sp, .5), place(bass(s, lo), 0, gain=.5), *kit(s, dr, ir, SEATS),
                place(s.hits([dict(b=4 * k + q) for k in range(4) for q in (1, 3)], lambda e: clap(e["id"], .95, 9)), -.4, .8, lot(), .9), place(s.hits(hk, lambda e: honk((62, 66), e["d"] * s.beat, 1, e["id"])), .25, .6, lot(), .8)]
    return ending("trip_win", 160, 5, make_, gain, 2.2)


def lose(gain=-19.0):
    """The engine gives up first, the guitar a bit later. The blinker keeps going."""
    def make_(s, ir, sp):
        ld = [dict(b=0, n=74, len=.6, v=.9), dict(b=.75, n=71, len=.6, v=.85), dict(b=1.5, n=67, len=.45, v=.8), dict(b=2, n=69, len=.9, v=.8), dict(b=3, n=64, len=.9, v=.8), dict(b=4, n=67, len=4.4, v=1, bend=[(0, 0), (.4, 0), (.8, -2), (1.1, -1), (1.8, -4), (2.8, -12)])]
        lo = [dict(b=q * .5, n=n, len=.4, v=.9 - q * .03) for q, n in enumerate((43, 43, 43, 42, 40, 40, 38))] + [dict(b=4, n=40, len=4, v=.9)]
        put = [dict(b=b, v=v) for b, v in ((4.5, .7), (5.1, .6), (5.9, .45), (7.0, .3))]
        return [place(amp(s.strings(ld, soft=.4, damp=.22, ring=4.5), 2.0, 1.5, 4300), -.1, .8, sp, .95), place(bass(s, lo), 0, gain=.5), place(amp(chords(s, strum("c", 0, 1.8, .7) + strum("am", 2, 1.8, .6) + strum("em", 4, 5, .9, gap=.05), soft=.34, ring=3), 1.3), .45, .6, sp, .5),
                place(s.hits([dict(b=0, v=.9), dict(b=2, v=.8), dict(b=4, v=1)] + put, lambda e: kick(e["id"], e["v"])), 0, .3, lot(), .8), place(s.hits([dict(b=4 + q, h=q % 2 == 0) for q in range(5)], lambda e: block(0, .7, 91 if e["h"] else 86)), .5, .4, lot(), .8), place(s.hits([dict(b=6.2)], lambda e: honk((62, 65), .5, .45)), .2, .7, lot(), .8)]
    return ending("trip_lose", 104, 3, make_, gain, 2.4)


SET = {"trip": (ONE, (one1, one2, one3, one4, one5)), "trip_b": (TWO, (two1, two2, two3, two4, two5)), "trip_last": (LAST, (last1, last2, last3, last4, last5))}
run(SET, {"trip_garage": garage_radio, "trip_win": win, "trip_lose": lose})
if __name__ == "__main__":
    main()
