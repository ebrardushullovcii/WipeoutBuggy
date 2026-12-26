"""The moon. The band had to leave the drums' weight at home.
  moon     half as fast, although the clock says otherwise: a theremin, a rubber bass, a satellite, and jumps that take a while to land
  moon_b   low-gravity disco in E minor. The dance floor is dusty, and somebody's helmet has steamed up"""
from places_band import *

band.SHAPES.update({"a": (None, 45, 52, 57, 61, 64)})
ONE = lambda: Piece("moon", "A A B C A B", dict(A="em em a a cmaj7 cmaj7 b7 b7", B="g bm c am g bm c b7", C="em em em em cmaj7 cmaj7 b7 b7"), dict(
    A=("""e5 - - - - - b4 -         | e5 - - - g5 - - -          | e5 - - - c#5 - - -         | a4 - - - - - - -
          g5 - - - - - e5 -         | c5 - - - e5 - - -          | d#5 - - - f#5 - - -        | b4 - - - - - - -""",
       """e5 - - - - - b4 -         | e5 - - - g5 - - -          | e5 - - - c#5 - - -         | a4 - - - - - - -
          g5 - - - - - e5 -         | c5 - - - e5 - - -          | d#5 - - - f#5 - a5 -       | b5 - - - - - - -"""),
    B=("""d5 - - - - - g5 -         | f#5 - - - d5 - - -         | e5 - - - - - g5 -          | e5 - - - c5 - - -
          d5 - - - g5 - b5 -        | a5 - f#5 - d5 - - -        | e5 - - - g5 - c6 -         | b5 - - - - - a5 -""",),
    C=("""e5! . . . b4 . . .        | . . . . . . . .            | e5! . . . g5 . . .         | . . . . . . . .
          c5 - - - e5 - - -         | g5 - - - b5 - - -          | a5 - - - f#5 - - -         | d#5 - - - b4 - - -""",)))
TWO = lambda: Piece("moon_b", "A A B C A B", dict(A="em g d a em g c b7", B="c d em em c d g b7", C="em em em em am am c b7"), dict(
    A=("""e5! . e5 . . b4 d5 .      | g5! . g5 . . d5 b4 .       | a5! . f#5 . . d5 f#5 .     | e5! . c#5 . . a4 c#5 .
          b4 . e5 . . g5 b5 .       | d5 . g5 . . b5 g5 .        | e5 . g5 . c5 . e5 .        | d#5 - f#5 - b4! - . .""",
       """e5! . e5 . . b4 d5 .      | g5! . g5 . . d5 b4 .       | a5! . f#5 . . d5 f#5 .     | e5! . c#5 . . a4 c#5 .
          b4 . e5 . . g5 b5 .       | d5 . g5 . . b5 g5 .        | e5 . g5 . c5 . e5 .        | b5! - a5 - f#5 - d#5 -"""),
    B=("""g5 - - - e5 - - -         | f#5 - - - a5 - - -         | b5 - - - - - g5 -          | e5 - - - - - - -
          e5 - - - g5 - - -         | a5 - - - f#5 - d5 -        | g5 - - - b5 - - -          | a5 - - - f#5 - d#5 -""",),
    C=("""e4 e4 e5 . e4 e4 g5! .    | . . . . . . . .            | e4 e4 e5 . e4 e4 b5! .     | . . . . . . . .
          a4 . c5 . e5 . a5 .       | g5 . e5 . c5 . a4 .        | c5 . e5 . g5 . c6 .        | b5! - - - . . . .""",)))

crater = lambda: hall("crater", 2.4, 3600)
capsule = lambda: hall("capsule", .5, 5600)


def far(x, step=.5625, times=3):
    """There's no echo on the moon. Nobody told the band."""
    out = np.zeros(len(x) + secs(step * times))
    for k in range(times + 1): add(out, x, k * step, .5 ** k)
    return out


def ground_control(p, gain):
    """Four bleeps at the start of every part, an answer in the breaks, and a sentence full of static"""
    ev = p.over(lambda l, at, n: [dict(b=at + q, n=m, len=.22, v=v) for q, m, v in ((0, 88, .9), (.5, 88, .7), (.75, 83, .8), (1.5, 91, .9))] if l != "C" else [])
    ev += p.bars(lambda l, k, c, o: [dict(b=o + q * .25, n=(76, 83, 79, 88, 83, 91, 88, 95)[q] - 12 * (k == 3), len=.2, v=.8) for q in range(8)] if p.hold(l, k) else [])
    talk = p.bars(lambda l, k, c, o: [dict(b=o + 2.25, i=k)] if p.hold(l, k) else [])
    return [p.tuned(ev, lambda n, d, v, i: far(bleep(n, d, v)), .35, .3, capsule(), gain), p.play(talk, lambda e: np.concatenate([radio_click(1), announcer(e["i"] + 2, .5), radio_click(2)]), -.3, .2, capsule(), gain * 1.4)]


def pad(p, gain, vowel="u"):
    ev = p.bars(lambda l, k, c, o: [] if p.hold(l, k) or k % 2 else [dict(b=o, c=c)])
    return p.play(ev, lambda e: choir(tuple(top(e["c"], 3)), 2.9, 1.0, vowel, e["id"], 1.0), -.15, .9, crater(), gain)


def one1(p):
    line = p.bars(lambda l, k, c, o: [] if p.hold(l, k) else [dict(b=o + q, n=root(c) + u, len=d, v=v) for q, u, d, v in (((0, 0, 1.2, 1), (1.5, 0, .3, .7), (2.5, 7, .6, .8), (3.5, 10 if c[-1] != "7" or c == "b7" else 7, .4, .7)) if k % 2 == 0 else ((0, 0, .8, 1), (1.5, 12, .4, .8), (2, 0, .9, .75)))])
    sigh = p.over(lambda l, at, n: [dict(b=at + q, n=m, len=d, v=.8) for q, m, d in ((2, 76, 1.0), (3, 83, 2.6), (18, 79, 1.0), (19, 76, 2.6))] if l == "A" else [])
    glass = p.bars(lambda l, k, c, o: [] if p.hold(l, k) else [dict(b=o + q, n=top(c, 4)[j] + 12, len=1.5, v=v) for q, j, v in ((.5, 3, .6), (1.25, 2, .45), (2.75, 1, .5), (3.5, 3, .4))])
    return [p.tuned(line, lambda n, d, v, i: rubber(n, d, v, 1.4), 0, .05, None, 1.1), *ground_control(p, .75), place(theremin(p.s, sigh), .1, .8, crater(), .28), p.tuned(glass, lambda n, d, v, i: vibes(n, 1.5, v, 3.1), -.4, .7, crater(), .60),
            p.play(p.bars(lambda l, k, c, o: [dict(b=o + 2, v=.9)] if k % 4 == 1 else []), lambda e: hop(e["id"], e["v"]), .3, .5, crater(), .6), p.play(p.over(lambda l, at, n: [dict(b=at + 12), dict(b=at + 28)]), lambda e: helmet(e["id"]), 0, .1, capsule(), 1.6),
            p.play(grid("9...|....|..6.|....", bars=48), lambda e: kick(e["id"], .5 + .4 * e["v"]), 0, .1, None, .75), p.play(grid("....|....|8...|....", bars=48), lambda e: rim(e["id"], e["v"]), -.25, .9, crater(), .9), p.play(grid("5.3.5.36", .25, bars=48), lambda e: hat(e["id"], e["v"]), .5, .2, None, 2.4)]


def one2(p):
    def beat(l, k, c, o):
        ev = [dict(b=o, on="crash", v=.7)] if k == 0 else []
        if p.hold(l, k): return ev
        ev += [dict(b=o + q, on="kick", v=v) for q, v in ((0, 1), (1.5, .75), (2.5, .5), (3.5, .55))] + [dict(b=o + 2, on="snare", v=1)]
        return ev + p.fill(o) if k == 7 else ev + [dict(b=o + 3.25, on="snare", v=.3)] + [dict(b=o + q * .5, on="ride", v=.8 if q % 2 == 0 else .45) for q in range(8)]
    up = p.bars(lambda l, k, c, o: [dict(b=o, v=.8), dict(b=o + 2, v=1)] if p.hold(l, k) else [dict(b=o + 2, v=.6)] if k % 2 else [])
    return [*p.kit(p.bars(beat)), p.ringing([(0, 1.9, .85), (2.5, 1.2, .7)]), p.play(up, lambda e: hop(e["id"] + 1, e["v"]), -.4, .6, crater(), .7), p.play(p.bars(lambda l, k, c, o: [dict(b=o + 2, v=.9)]), lambda e: clap(e["id"], e["v"], 6), -.4, .9, crater(), .7), pad(p, .19)]


def one3(p):
    return [place(theremin(p.s, p.lead()), -.08, .6, crater(), 1.0), p.guitar(p.lead(up=-12), .35, .5, ring=4.5), p.tuned(p.lead("B"), lambda n, d, v, i: vibes(n, min(2.0, d + .6), .8 * v, 3.1), .3, .6, crater(), .6)]


def arp(p, pattern, up, v=1.0):
    return p.bars(lambda l, k, c, o: [] if p.hold(l, k) else [dict(b=o + q * .25, n=(top(c, 3) + [top(c, 3)[0] + 12])[pattern[q % 8]] + up, len=.2, v=v * (.8 if q % 3 == 0 else .5)) for q in range(16)])


def one4(p):
    stab = p.bars(lambda l, k, c, o: [dict(b=o + q, n=x, len=d, v=.7) for q, d in ((0, .4), (1.5, .3), (2.5, 1.2)) for x in top(c, 3)])
    zap = p.bars(lambda l, k, c, o: [dict(b=o + 3.5)] if k % 4 == 3 else [])

    def laser(e):
        t = tline(.4)
        return np.sin(phase(300 + 2600 * np.exp(-t / .07))) * np.exp(-t / .13) * np.clip(t / .002, 0, 1) * .3
    return [p.tuned(arp(p, (0, 1, 2, 3, 1, 2, 3, 2), 12), lambda n, d, v, i: bleep(n, d, v), .4, .4, capsule(), 1.0), p.tuned(stab, organ, -.55, .4, capsule(), .5), p.picking(.1, .40, 0), *p.rolls(), p.play(zap, lambda e: far(laser(e)), -.3, .4, crater(), .7),
            p.play(grid("7.7.7.7.", .5, bars=48), lambda e: tambourine(e["id"], e["v"]), .6, .2, None, .7)]


def cheese(p):
    """The planet has a stomach, and it can be heard"""
    ev = p.bars(lambda l, k, c, o: [dict(b=o + q, c=c, d=d) for q, d in ((0, .3), (.75, .3), (1.5, .9))] if p.hold(l, k) else [dict(b=o, c=c, d=1.4)] if k % 2 == 0 else [])
    return p.play(ev, lambda e: choir(tuple(x - 12 for x in top(e["c"], 4)), e["d"], 1, "o", e["id"], .78), -.1, .8, crater(), 1.2)


def growl(n, d, v, i):
    """A bass with its mouth opening and closing"""
    t = tline(d + .05)
    f = float(hz(n))
    x = rich(phase(f * (1 + .004 * np.sin(TAU * 5 * t))), f, .8, 26) + rich(phase(np.full(len(t), f * 1.007)), f, .8, 26)
    return svf(x, 350 + 900 * np.sin(np.pi * np.clip(t / d, 0, 1)) ** 2, 2.2)[0] * held(d, .02, .05) * v * .16


def boss_(p, steps, thump, every):
    alarm = p.bars(lambda l, k, c, o: [dict(b=o + q * .5, n=(71, 76)[q % 2], len=.4, v=.8) for q in range(8)] if k % every == every - 1 and not p.hold(l, k) else [])
    wail = p.bars(lambda l, k, c, o: [] if p.hold(l, k) or k % 2 else [dict(b=o, n=top(c, 1)[0] + 12, len=3, v=.7), dict(b=o + 4, n=top(c, 2)[0] + 12, len=2.5, v=.7)])
    return [*p.boss(growl, steps, thump, wide=crater()), cheese(p), p.tuned(alarm, lambda n, d, v, i: bleep(n, d, v), .5, .5, capsule(), .55), place(theremin(p.s, [e for e in wail if e["b"] < 192], 1.0, .0004, .02), .3, .8, crater(), .45)]


def one5(p): return boss_(p, ((0, 0, 1.8), (2, 1, 1.8)), ((0, 1), (1.5, .6), (2, .9)), 4)


def two1(p):
    octaves = p.bars(lambda l, k, c, o: [] if p.hold(l, k) else [dict(b=o + q * .5, n=root(c) + 12 * (q % 2), len=.36, v=.95 if q % 2 == 0 else .75) for q in range(8)])
    return [p.tuned(octaves, lambda n, d, v, i: rubber(n, d, v, .9), 0, .05, None, 1.1), *ground_control(p, .75), p.tuned(arp(p, (0, 3, 1, 2, 3, 0, 2, 1), 12, .9), lambda n, d, v, i: bleep(n, d, round(v, 2), True), .4, .5, crater(), .55),
            p.play(p.over(lambda l, at, n: [dict(b=at + 14, v=.9), dict(b=at + 30, v=.9)]), lambda e: hop(e["id"], e["v"]), -.3, .5, crater(), .7), p.play(p.over(lambda l, at, n: [dict(b=at + 20)]), lambda e: helmet(e["id"]), 0, .1, capsule(), 1.7),
            p.play(grid("9...9...9...9...", .25, bars=48), lambda e: kick(e["id"], .5 + .35 * e["v"]), 0, .08, None, .62), p.play(grid("..6...6...6...65", .25, bars=48), lambda e: hat(e["id"], e["v"], .5), .45, .2, None, 2.2),
            p.play(p.bars(lambda l, k, c, o: [] if p.hold(l, k) else [dict(b=o + 1, v=.7), dict(b=o + 3, v=.8)]), lambda e: rim(e["id"], e["v"]), -.3, .7, crater(), .7)]


def two2(p):
    def beat(l, k, c, o):
        ev = [dict(b=o, on="crash", v=.75)] if k == 0 else []
        if p.hold(l, k): return ev
        ev += [dict(b=o + q, on="kick", v=1) for q in range(4)] + [dict(b=o + 1, on="snare", v=.95), dict(b=o + 3, on="snare", v=1)]
        return ev + p.fill(o) if k == 7 else ev + [dict(b=o + q * .25, on="hat", v=(.5, .3, .9, .35)[q % 4]) for q in range(16)]
    funk = p.bars(lambda l, k, c, o: [] if p.hold(l, k) else [e for q, v in ((.5, .7), (.75, .5), (1.5, .8), (2.25, .5), (2.5, .7), (3.5, .8)) for e in strum(c, o + q, .15, v, up=q % 1 > .5, gap=.004, pick=(3, 6), mute=.3)])
    return [*p.kit(p.bars(beat)), place(amp(chords(p.s, funk, soft=.2, damp=.16), 1.2), .5, .4, p.sp, .5), p.play(p.bars(lambda l, k, c, o: [dict(b=o + q, v=.85) for q in ((0, .75, 1.5, 2.5, 3) if p.hold(l, k) else (1, 3))]), lambda e: clap(e["id"], e["v"], 8), -.45, .7, capsule(), .85), pad(p, .16, "a")]


def two3(p):
    lead_ = lambda n, d, v, i: bleep(n, d, v) + .6 * bleep(n - 12, d, v, True)
    return [p.tuned(p.lead("A", "C"), lambda n, d, v, i: far(lead_(n, d, v, i), .28125, 1), -.1, .4, capsule(), 1.0), place(theremin(p.s, p.lead("B")), .05, .6, crater(), .52), p.guitar(p.lead("A", "C", up=-12) + p.lead("B", up=-12), .35, .5)]


def two4(p):
    stab = p.bars(lambda l, k, c, o: [dict(b=o + q, n=x + 12, len=.25, v=.75) for q in (.5, 1.5, 2.5, 3.25, 3.75) for x in top(c, 3)])
    return [p.tuned(arp(p, (3, 1, 2, 0, 3, 2, 1, 2), 12), lambda n, d, v, i: bleep(n, d, v), .4, .4, capsule(), 1.0), p.tuned(stab, organ, -.55, .3, capsule(), .45), p.picking(.1, .40, 0), *p.rolls(),
            p.play(p.bars(lambda l, k, c, o: [dict(b=o + 2, v=1)] if k % 2 else []), lambda e: hop(e["id"], e["v"]), -.3, .6, crater(), .7), p.play(grid("7.7.7.7.", .5, bars=48), lambda e: tambourine(e["id"], e["v"]), .6, .2, None, .7)]


def two5(p): return boss_(p, ((0, 0, .9), (1, 0, .4), (1.5, 1, 2.2)), ((0, 1), (1, .6), (2, .95), (3, .6)), 2)


SET = {"moon": (ONE, (one1, one2, one3, one4, one5)), "moon_b": (TWO, (two1, two2, two3, two4, two5))}
register(SET)
if __name__ == "__main__":
    main()
