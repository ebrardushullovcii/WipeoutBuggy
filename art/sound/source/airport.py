"""The airport. Music for people who are late, played by people who aren't.
  airport     a bossa nova in the departure lounge: a nylon guitar, a flute, a vibraphone, and a gate change nobody understands
  airport_b   last call: a samba in E minor with two very elegant singers who have seen their suitcase leave without them"""
from places_band import *

ONE = lambda: Piece("airport", "A A B C A B", dict(A="gmaj7 gmaj7 em7 em7 am7 d7 gmaj7 d7", B="cmaj7 d7 bm em7 cmaj7 am7 d7 d7", C="em7 em7 cmaj7 cmaj7 am7 am7 d7 d7"), dict(
    A=("""b4 - - d5 - - f#5 -       | - - - e5 - d5 b4 -        | g4 - - b4 - - d5 -        | - - - b4~ - - - -
          c5 - - e5 - - g5 -        | - - f#5 - e5 - c5 -       | d5 - - b4~ - - - -        | - - . . a4 - c5 -""",
       """b4 - - d5 - - f#5 -       | - - - e5 - d5 b4 -        | g4 - - b4 - - d5 -        | - - - b4~ - - - -
          c5 - - e5 - - g5 -        | - - f#5 - e5 - c5 -       | d5 - - g5~ - - - -        | - - . . . . . ."""),
    B=("""e5 - - - - g5 - e5        | f#5~ - - - d5 - - -       | d5 - - - - f#5 - d5       | e5~ - - - b4 - - -
          c5 - - - - e5 - g5        | a5 - g5 - e5 - c5 -       | f#5 - - e5 - - d5 -       | a4 - c5 - d5 - f#5 -""",),
    C=("""b4 . d5 . e5! . . .       | . . . . . . . .           | g4 . b4 . c5! . . .       | . . . . . . . .
          a4 . c5 . e5! . g5 .      | e5 . c5 . a4 - - -        | d5 . f#5 . a5! . c6 .     | a5 - f#5 - d5 - c5 -""",)))
TWO = lambda: Piece("airport_b", "A A B C A B", dict(A="em em c c am am b7 b7", B="am d g c am d b7 b7", C="em em em em c c b7 b7"), dict(
    A=("""e5! . e5 g5 . e5 . b4     | - - . b4 d5 . e5 -        | g5! . g5 e5 . c5 . g4     | - - . c5 d5 . e5 -
          a5! . a5 g5 . e5 . c5     | - - . e5 g5 . a5 -        | f#5 . d#5 . b4 . d#5 .    | f#5 - a5 - b4! - . .""",
       """e5! . e5 g5 . e5 . b4     | - - . b4 d5 . e5 -        | g5! . g5 e5 . c5 . g4     | - - . c5 d5 . e5 -
          a5! . a5 g5 . e5 . c5     | - - . e5 g5 . a5 -        | f#5 . d#5 . b4 . d#5 .    | b5! - a5 f#5 d#5 - b4 -"""),
    B=("""c5 - e5 - a5 - g5 -       | f#5~ - - - d5 - - -       | b4 - d5 - g5 - f#5 -      | e5~ - - - c5 - - -
          a4 - c5 - e5 - a5 -       | f#5 - - - a5 - d5 -       | d#5 - - f#5 - - a5 -      | b5! - - a5 - f#5 d#5 -""",),
    C=("""e4 . e4 . g4! . . .       | . . . . . . . .           | e4 . e4 . b4! . . .       | . . . . . . . .
          c5 - e5 - g5 - c5 -       | e5 - g5 - c6 - g5 -       | b5! - f#5 - d#5 - f#5 -   | a5 - f#5 - d#5 - b4 -""",)))

gate = lambda: hall("departures", 1.5, 3800)
lounge = lambda: hall("lounge", .7, 5200)
CALL = (76, 71, 74, 79)                                            # bing, bong, and two for the frequent flyers


def paging(p, gain=.75):
    """At the start of every part the chime. Where the band stops, the message itself."""
    ev = p.over(lambda l, at, n: [dict(b=at + q, n=m, len=1, v=v) for q, m, v in zip((0, .75, 1.5, 2.25), CALL, (1, .9, .9, 1))] if l != "C" else [])
    ev += p.bars(lambda l, k, c, o: [dict(b=o + q, n=m, len=1, v=.9) for q, m in ((0, CALL[0]), (.5, CALL[1]))] if p.hold(l, k) else [])
    words = p.bars(lambda l, k, c, o: [dict(b=o + 1.25, i=k)] if p.hold(l, k) else [])
    return [p.tuned(ev, lambda n, d, v, i: gate_chime(n, round(v, 2)), .1, .9, gate(), gain), p.play(words, lambda e: announcer(e["i"], .95), .1, .7, gate(), gain * 1.7)]


def bossa(p, hits, gain, pan=.35):
    ev = p.bars(lambda l, k, c, o: [] if p.hold(l, k) else [e for q, d, v in hits[k % 2] for e in strum(c, o + q, d, v, gap=.003, pick=(2, 6))])
    return place(nylon(p.s, ev), pan, .4, lounge(), gain)


def one1(p):
    sticks = p.bars(lambda l, k, c, o: [dict(b=o + q, v=v) for q, v in (((0, .9), (1.5, .8), (3, .9)) if k % 2 == 0 else ((1, .8), (2.5, .9)))])
    mall = p.bars(lambda l, k, c, o: [dict(b=o + q, n=top(c, 4)[j] + 12, len=1.5, v=v) for q, j, v in ((1.5, 3, .6), (2.5, 2, .5), (3.5, 1, .55))] if k % 2 and l != "C" else [])
    feet = p.bars(lambda l, k, c, o: [dict(b=o + 2, v=.8)] if k % 4 == 3 else [])
    return [p.bass([(0, 0, 1.4, .2), (3, 0, .5, .4), (4, 7, 1.4, .2), (7, 7, .5, .4)], 1.5), bossa(p, (((0, .4, .8), (1, .4, .7), (2.5, .6, .8)), ((0, .4, .7), (1.5, .4, .8), (3, .6, .75))), 1.0),
            *paging(p, .36), p.play(sticks, lambda e: rim(e["id"], e["v"]), -.35, .5, lounge(), .9), p.tuned(mall, lambda n, d, v, i: vibes(n, 1.5, v), -.4, .5, lounge(), .55),
            p.play(grid("5363 5363", .25, bars=48), lambda e: shaker(e["id"], e["v"]), .55, .2, None, .75), p.play(feet, lambda e: stamp(e["id"], e["v"]), -.2, .5, gate(), .5),
            p.play(grid("8...|...4|7...|...4", bars=48), lambda e: kick(e["id"], .5 + .4 * e["v"]), 0, .1, None, .6)]


def one2(p):
    def beat(l, k, c, o):
        ev = [dict(b=o, on="crash", v=.7)] if k == 0 else []
        if p.hold(l, k): return ev
        ev += [dict(b=o + q, on="kick", v=v) for q, v in ((0, 1), (1.5, .6), (2, .95), (3.5, .6))] + [dict(b=o + q, on="snare", v=v) for q, v in ((1, .75), (2.5, .5), (3, .9))]
        return ev + p.fill(o) if k == 7 else ev + [dict(b=o + q * .5, on="ride", v=.8 if q % 2 == 0 else .5) for q in range(8)]
    queue = p.bars(lambda l, k, c, o: [dict(b=o + q, v=.8) for q in (0, .5)] if p.hold(l, k) else [dict(b=o + q, v=.8) for q in (1, 3)] if k % 2 else [])
    away = p.over(lambda l, at, n: [dict(b=at + 24)] if l != "C" else [])
    return [*p.kit(p.bars(beat)), p.ringing([(0, .9, .75), (1.5, .5, .65), (2.5, 1.0, .75)], .55, .40, 1.2), p.play(queue, lambda e: clap(e["id"], e["v"], 6), -.45, .8, gate(), .8), p.play(away, lambda e: jet(e["id"], 4.5), -.1, .3, gate(), .5),
            p.play(p.bars(lambda l, k, c, o: [dict(b=o + q, h=h, s=s, v=v) for q, h, s, v in ((.5, 1, 0, .6), (1, 1, 1, .7), (2.5, 0, 0, .8), (3, 0, 0, .7), (3.5, 1, 0, .6))]), lambda e: conga(e["id"], e["v"], bool(e["h"]), bool(e["s"])), -.4, .35, None, .7)]


def one3(p):
    second = [{**e, "n": e["n"] - 12, "v": .6} for e in p.lead("B")]
    return [p.tuned(p.lead(), flute, -.35, .45, lounge(), 1.35), p.tuned(p.lead("A", "C", up=-12), lambda n, d, v, i: vibes(n, min(1.6, d + .5), v), .35, .5, lounge(), .55), p.tuned(second, lambda n, d, v, i: scat(n, d, v, i, "u"), .3, .6, lounge(), .9)]


def one4(p):
    run = p.bars(lambda l, k, c, o: [] if p.hold(l, k) else [dict(b=o + q * .25, n=top(c, 4)[(0, 1, 2, 3, 2, 3, 1, 2, 3, 2, 1, 0, 1, 2, 3, 1)[q]] + 12, len=.25, v=.8 if q % 3 == 0 else .55) for q in range(16)])
    stab = p.bars(lambda l, k, c, o: [dict(b=o, n=x, len=3.6, v=.6) for x in top(c, 3)] if l == "B" else [dict(b=o + q, n=x, len=.3, v=.7) for q in (.5, 1.5, 2, 3.5) for x in top(c, 3)])
    return [p.tuned(run, lambda n, d, v, i: vibes(n, .5, v), -.1, .4, lounge(), 1.0), p.tuned(stab, organ, -.55, .25, None, .5), p.picking(.1, .45, 0), *p.rolls(),
            p.play(p.bars(lambda l, k, c, o: [dict(b=o + 1, v=.8), dict(b=o + 3, v=1)]), lambda e: stamp(e["id"], e["v"]), -.2, .4, gate(), .6), p.play(grid("7.7.7.7.", .5, bars=48), lambda e: tambourine(e["id"], e["v"]), .6, .2, None, .7)]


def security(p, bars_):
    """The chime once more, but it isn't friendly any longer, and a trolley with a bad wheel"""
    ev = p.bars(lambda l, k, c, o: [dict(b=o + q * .5, n=(64, 59)[q % 2], len=1, v=.9) for q in range(4)] if k % bars_ == bars_ - 1 and not p.hold(l, k) else [])
    trolley = p.bars(lambda l, k, c, o: [dict(b=o + q * .25, v=.4 + .3 * (q % 4 == 0)) for q in range(16)] if k % 2 else [])
    return [p.tuned(ev, lambda n, d, v, i: loudspeaker(gate_chime(n, round(v, 2)) + gate_chime(n + 6, round(v, 2))), .1, .7, gate(), .7), p.play(trolley, lambda e: rim(e["id"], e["v"]) + .5 * claves(e["id"], e["v"]), .55, .4, gate(), 1.1)]


def crowd(p):
    """Everybody in the queue sighs at once"""
    ev = p.bars(lambda l, k, c, o: [dict(b=o + q, c=c, d=d, w=w) for q, d, w in ((0, .25, "o"), (.5, .25, "o"), (1.5, .8, "a"))] if p.hold(l, k) else [dict(b=o + 2, c=c, d=.7, w="o")] if k % 2 else [])
    return p.play(ev, lambda e: choir(tuple(x - 12 for x in top(e["c"], 4)), e["d"], 1, e["w"], e["id"], .85), -.1, .7, gate(), 1.3)


def low_brass(n, d, v, i): return brass(n, d, v, i) + .7 * brass(n - 12, d, v, i + 1)


def one5(p):
    return [*p.boss(low_brass, ((0, 0, .8), (1.5, 0, .4), (2, 1, 1.8)), ((0, 1), (1.5, .6), (2, .9)), kettle=True, wide=gate()), crowd(p), *security(p, 4)]


def two1(p):
    talk = p.bars(lambda l, k, c, o: [] if p.hold(l, k) or l == "C" else [dict(b=o + q, n=top(c, 2)[j], len=d, v=.8) for q, j, d in (((0, 1, .3), (.75, 1, .3), (1.5, 0, .5)) if k % 2 == 0 else ((2, 0, .3), (2.5, 1, .3), (3, 1, .7)))])
    return [p.bass([(0, 0, .9, .3), (1.5, 0, .4, .5), (2, 7, .9, .3), (4, 12, .9, .3), (5.5, 7, .4, .5), (6, 7, .9, .35)], 1.5), bossa(p, (((0, .3, .8), (.75, .3, .6), (1.5, .3, .8), (2.5, .3, .7), (3.25, .3, .6)), ((.5, .3, .8), (1, .3, .6), (2, .3, .8), (2.75, .3, .6), (3.5, .3, .8))), 1.0), *paging(p, .34),
            p.tuned(talk, lambda n, d, v, i: scat(n, d, v, i, "a"), .1, .4, lounge(), .75), p.play(grid("8456 8456", .25, bars=48), lambda e: shaker(e["id"], e["v"]), .55, .2, None, .9),
            p.play(p.bars(lambda l, k, c, o: [dict(b=o + q, v=v) for q, v in (((0, .9), (.75, .6), (1.5, .8), (2.5, .9), (3.25, .6)) if k % 2 == 0 else ((.5, .8), (1.25, .6), (2, .9), (3, .8)))]), lambda e: claves(e["id"], .7 * e["v"]), -.35, .5, lounge(), .6),
            p.play(grid("9..5|....|8..5|....", bars=48), lambda e: kick(e["id"], .5 + .4 * e["v"]), 0, .1, None, .65), p.play(p.bars(lambda l, k, c, o: [dict(b=o + 3.5, v=.9)] if k % 2 else []), lambda e: stamp(e["id"], e["v"]), -.2, .5, gate(), .55)]


def two2(p):
    def beat(l, k, c, o):
        ev = [dict(b=o, on="crash", v=.75)] if k == 0 else []
        if p.hold(l, k): return ev
        ev += [dict(b=o + q, on="kick", v=v) for q, v in ((0, .8), (.75, .5), (1, 1), (2, .8), (2.75, .5), (3, 1))]
        return ev + p.fill(o) if k == 7 else ev + [dict(b=o + q * .25, on="snare", v=(.85, .2, .25, .75, .2, .25, .8, .25, .2, .3, .85, .25, .3, .75, .25, .3)[q]) for q in range(16)] + [dict(b=o + q * .5, on="hat", v=.75 if q % 2 else .45) for q in range(8)]
    whistle = p.bars(lambda l, k, c, o: [dict(b=o + q, d=d) for q, d in ((0, .10), (.5, .10), (1, .28), (2, .10), (2.5, .30))] if p.hold(l, k) else [])
    return [*p.kit(p.bars(beat)), p.ringing([(0, .5, .8), (.75, .3, .6), (1.5, .5, .75), (2.5, .5, .8), (3.25, .4, .6)]), p.play(whistle, lambda e: bosun([(0, 2350), (e["d"], 2350)], e["d"] + .04, .8, 1), .3, .5, gate(), .5),
            p.play(p.bars(lambda l, k, c, o: [dict(b=o + q, v=.8) for q in (1, 2.5, 3)] if k % 2 else []), lambda e: clap(e["id"], e["v"], 7), -.45, .7, gate(), .85), p.play(grid("8.6..7.6 .8.6.7..", .25, bars=48), lambda e: cowbell(e["id"], e["v"], (640, 860)[e["id"] % 2]), .5, .3, None, .55)]


def two3(p):
    third = [{**e, "n": e["n"] - (3 if (e["n"] - 3) % 12 in (0, 2, 4, 6, 7, 9, 11) else 4), "v": .55} for e in p.lead("B")]
    return [p.tuned(p.lead(), lambda n, d, v, i: scat(n, d, v, i, "a" if d < .35 else "u"), -.3, .3, lounge(), 1.3), p.tuned(third, lambda n, d, v, i: scat(n, d, v, i, "u"), .4, .35, lounge(), 1.0),
            p.tuned(p.lead(up=0), lambda n, d, v, i: flute(n, d, v * .8, i), .3, .5, lounge(), .85), p.guitar(p.lead("A", "C", up=-12), -.4, .35)]


def two4(p):
    run = p.bars(lambda l, k, c, o: [] if p.hold(l, k) else [dict(b=o + q * .25, n=(top(c, 3) + [top(c, 3)[0] + 12])[(0, 2, 1, 3, 2, 1, 0, 2, 3, 1, 2, 0, 1, 3, 2, 1)[q]], len=.24, v=.8 if q % 4 == 0 else .55) for q in range(16)])
    shout = p.bars(lambda l, k, c, o: [dict(b=o + q, n=x + 12, len=d, v=.8) for q, d in ((0, .3), (.75, .3), (1.5, .3), (2.5, .8)) for x in top(c, 3)] if k % 2 else [])
    return [p.tuned(run, organ, .4, .3, lounge(), .9), p.tuned(shout, brass, -.5, .4, gate(), .8), p.picking(.1, .45, 0), *p.rolls(), p.play(grid("7.7.7.7.", .5, bars=48), lambda e: tambourine(e["id"], e["v"]), .6, .2, None, .7),
            p.play(p.bars(lambda l, k, c, o: [dict(b=o + q, h=q % 1 > 0, v=.75) for q in (.5, 1, 1.75, 2.5, 3, 3.5)]), lambda e: timbale(e["id"], e["v"], bool(e["h"])), .3, .3, None, .5)]


def two5(p):
    return [*p.boss(low_brass, ((0, 0, .4), (.75, 0, .4), (1.5, 1, 2.2)), ((0, 1), (.75, .5), (1.5, .7), (2.5, .9)), kettle=True, wide=gate()), crowd(p), *security(p, 2)]


SET = {"airport": (ONE, (one1, one2, one3, one4, one5)), "airport_b": (TWO, (two1, two2, two3, two4, two5))}
register(SET)
if __name__ == "__main__":
    main()
