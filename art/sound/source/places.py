"""What the corn field, the airport, the ski valley and the moon sound like when nothing happens. The ship has the beach's sea."""
from effects import *
from bosses2 import captain
from cars import rattle
from racing import creak

RULES = "Instead of beach_loop on %s, with the same rules"


def gusts(r, d, make, long=(6, 10), rest=(5, 8), v=(.5, 1)):
    """Wind that comes and goes at its own pace, round the end of the loop too."""
    x = np.zeros(secs(d))
    at = 0.0
    while at < d - 4:
        w = r.uniform(*long)
        e = env([(0, 0), (w * .4, .8), (w * .58, 1), (w, 0)], w, 1.4)
        add_wrapped(x, make(secs(w), e), at, r.uniform(*v))
        at += r.uniform(*rest)
    return x


def distant(x, hall, wet, cut):
    """Everything in here comes from far away, and its echo runs on over the end of the loop."""
    y = np.concatenate([x, x])
    return lp(((1 - wet) * y + wet * signal.fftconvolve(y, hall)[:len(y)])[len(x):], cut, 1)


@fx("place_corn_loop", "Background", "The corn field: a warm wind in dry leaves, crickets, a weather vane, a cow with nothing to do.", 1, -38, 1, loop=True, note=RULES % "the corn field and in Short Cut")
def _(r, i):
    d = 60.0
    x = gusts(r, d, lambda m, e: bp(foam(r, m, 34, .9, -.4), 1500, 4600) * e ** 1.8 * .50 + svf(pink(r, m, -1.1), 260 + 330 * e, .8)[0] * e * .7)
    x += .20 * loop_of(lambda s: bp(pink(r, secs(s), -1.3), 60, 420), d, 3)
    y = np.zeros(secs(d))
    for f, start in ((3650, .4), (3980, 1.3), (3420, 2.2)):        # three crickets, each with a rhythm of its own
        at = start
        while at < d - 1.2:
            for j in range(int(r.integers(3, 6))):
                t = tline(.045)
                add_wrapped(y, np.sin(TAU * f * t) * np.sin(np.pi * t / .045) ** 2, at + j * .075, .055)
            at += r.uniform(1.1, 2.6)
    for at in (11, 34.5, 52): add_wrapped(y, creak(r, 1.1, [(0, 30), (.5, 52), (1.1, 26)], (420, 980, 1700)), at, .30)      # the weather vane
    for at, f in ((21.0, 138), (46.0, 122)):
        add_wrapped(y, lp(say(r, [(0, "m"), (.35, "u"), (1.5, "u")], [(0, f), (.5, f * 1.22), (1.5, f * .86)], [(0, 0), (.25, .8), (.9, 1), (1.5, 0)], 1.5, .72, .15), 1100), at, .55)
    return loop_filter(x, lambda z: hp(z, 60, 3)) + distant(y, room(rng("the farm"), .9, 3000, 7), .5, 5000)


@fx("place_airport_loop", "Background", "The airport: air conditioning, small wheels on tiles, planes that leave without you, and a voice nobody understands.", 1, -38, 1, loop=True, note=RULES % "the airport and in Final Boarding Call")
def _(r, i):
    d = 60.0
    t = tline(d)
    x = .55 * loop_of(lambda s: bp(pink(r, secs(s), -1.2), 70, 900), d, 3)
    x += .05 * sum(np.sin(TAU * round(f * d) / d * t) / k for k, f in enumerate((100, 200, 300, 401), 1))      # it hums, a whole number of times
    for at, w in ((4, 15), (36, 17)):                              # a plane takes off behind the hills
        m = secs(w)
        e = env([(0, 0), (w * .45, 1), (w * .6, .85), (w, 0)], w, 1.7)
        add_wrapped(x, (svf(pink(r, m, -1.2), 520 - 260 * tline(w) / w, .8)[0] + .12 * bp(white(r, m), 900, 2300)) * e, at, 1.5)
    y = np.zeros(secs(d))
    for at in (9.0, 39.5):                                         # bing, bong
        for j, f in enumerate((659.3, 523.3, 392.0)): add_wrapped(y, modes([f, 2 * f, 3.01 * f], [1.1, .6, .3], [1, .25, .08], 1.5, .004), at + .42 * j, .38)
        talk = 0.0
        while talk < 4.2:                                          # somebody lost something
            l = r.uniform(.13, .30)
            f = r.uniform(185, 255)
            add_wrapped(y, bp(say(r, [(0, "aeiou"[int(r.integers(5))]), (l, "aeiou"[int(r.integers(5))])], [(0, f), (l, f * r.uniform(.85, 1.1))], [(0, 0), (.03, 1), (l * .8, .7), (l, 0)], l, 1.05, .1), 350, 2300), at + 1.9 + talk, .42)
            talk += l + (r.uniform(.25, .5) if r.random() < .2 else r.uniform(.01, .05))
    for at in (20.0, 30.0, 54.0):                                  # a suitcase crosses the tiles
        w = r.uniform(3, 4)
        step = rattle(r, w, int(w * 9), lambda k: modes([310, 690, 1240], [.03, .02, .012], [1, .6, .3], .05, .0006), .08)
        add_wrapped(y, step * env([(0, 0), (w * .5, 1), (w, 0)], w), at, .30)
    return loop_filter(x, lambda z: hp(z, 55, 2)) + distant(y, room(rng("departures"), 2.1, 2600, 12), .72, 3400)


@fx("place_ski_loop", "Background", "The ski valley: thin cold wind, a chairlift that ticks over its pylons, cowbells far below.", 1, -38, 1, loop=True, note=RULES % "the ski valley and in Black Run")
def _(r, i):
    d = 60.0

    def cold(m, e):
        q = r.uniform(420, 620)
        return (svf(pink(r, m, -.8), q * (1 + .45 * e), 6)[1] + .4 * svf(pink(r, m, -.8), q * 1.5 * (1 + .4 * e), 8)[1]) * e * 1.2 + bp(foam(r, m, 60, .7, -.3), 2300, 5600) * e ** 2.4 * .16
    x = gusts(r, d, cold, (7, 11), (5.5, 9))
    x += .25 * loop_of(lambda s: bp(pink(r, secs(s), -1.3), 60, 480), d, 3)
    y = np.zeros(secs(d))
    for k in range(6):                                             # a chair rolls over the pylon: tick-tick-tick-tick
        for j in range(4): add_wrapped(y, modes([540, 1130, 1890], [.06, .04, .02], [1, .5, .25], .12, .0005), 3 + 10 * k + .13 * j, .20)
    for f, start in ((612, 7.0), (731, 24.0), (548, 41.0)):        # somebody left the cows outside
        at = start
        while at < start + 7:
            add_wrapped(y, modes([f, f * 1.52, f * 2.31, f * 3.4], [.5, .32, .2, .1], [1, .6, .35, .15], .8, .0008), at, r.uniform(.10, .24))
            at += r.uniform(.45, 1.3)
    for at in (17.5, 50.5): add_wrapped(y, creak(r, .9, [(0, 60), (.4, 95), (.9, 50)], (520, 1240, 2100)), at, .22)
    return loop_filter(x, lambda z: hp(z, 70, 3)) + distant(y, room(rng("the other side of the valley"), 2.3, 2400, 11), .6, 4200)


@fx("place_park_loop", "Background", "Lunatic Park: a carousel organ that never stops, a roller coaster with people on it, a shooting gallery, and a generator behind a tent.", 1, -38, 1, loop=True, note=RULES % "Lunatic Park")
def _(r, i):
    d = 60.0
    x = .30 * loop_of(lambda s: bp(pink(r, secs(s), -1.3), 60, 420), d, 3)
    t = tline(d); x += .035 * np.sin(TAU * 50 * t) * (.8 + .2 * np.sin(TAU * 3 * t)) + .02 * np.sin(TAU * 100 * t)
    y = np.zeros(secs(d))
    tune = (76, 0, 71, 72, 71, 67, 69, 0, 66, 67, 64, 0, 71, 0, 67, 69, 67, 64, 66, 0, 63, 64, 59, 0)   # the carousel, in three, far away
    for k in range(144):
        at, m = k * d / 144, tune[k % 24]
        if k % 3: add_wrapped(y, sum(np.sin(TAU * 440 * 2 ** ((n - 69) / 12) * tline(.16)) for n in ((59, 64) if k % 12 < 6 else (57, 63))) * env([(0, 0), (.01, 1), (.16, 0)], .16), at, .035)
        if m:
            q = tline(.34); f = 440 * 2 ** ((m - 69) / 12)
            add_wrapped(y, (np.sin(TAU * f * q + .25 * np.sin(TAU * 6 * q)) + .4 * np.sin(TAU * 2 * f * q) + .15 * np.sin(TAU * 3 * f * q)) * env([(0, 0), (.02, 1), (.26, .8), (.34, 0)], .34), at, .075)
    for at in (6.0, 27.0, 46.0):                                   # click click click ... and down they go
        for k in range(22): add_wrapped(y, modes([420, 980, 1700], [.03, .02, .01], [1, .5, .3], .05, .0006), at + .16 * k, .16)
        w = 3.2; add_wrapped(y, bp(pink(r, secs(w), -1), 120, 900) * env([(0, 0), (.8, 1), (2.4, .7), (w, 0)], w), at + 3.7, .5)
        for k in range(5):
            l, f = r.uniform(.8, 1.5), r.uniform(330, 560)
            add_wrapped(y, bp(say(r, [(0, "a"), (l, "i")], [(0, f), (.25, f * 1.35), (l, f * .8)], [(0, 0), (.06, 1), (l * .7, .8), (l, 0)], l, 1.1, .2), 400, 2500), at + 3.9 + r.uniform(0, .9), .17)
    for at in (17.0, 38.5, 57.0):                                  # the shooting gallery, and somebody wins something
        for k in range(4): add_wrapped(y, bp(white(r, secs(.05)), 500, 2400) * np.exp(-tline(.05) / .008), at + r.uniform(.25, .5) * k, .22)
        for k in range(7): add_wrapped(y, modes([1180, 2390], [.12, .05], [1, .3], .2, .0008), at + 2.1 + .08 * k, .07)
    return loop_filter(x, lambda z: hp(z, 50, 3)) + distant(y, room(rng("the far end of the park"), 2.0, 2600, 11), .6, 3400)


@fx("place_moon_loop", "Background", "Moon Beach: the big quiet, somebody breathing in a goldfish bowl, a radio that beeps, and cheese that settles.", 1, -38, 1, loop=True, note=RULES % "the moon")
def _(r, i):
    d = 60.0
    t = tline(d)
    x = .34 * loop_of(lambda s: bp(pink(r, secs(s), -1.5), 45, 320), d, 4)
    for k, f in enumerate((82.4, 123.5, 164.8, 247.0)):            # an E that hangs there and breathes, slowly enough to forget it
        x += .055 / (k + 1) ** .5 * np.sin(TAU * round(f * d) / d * t + k) * (.6 + .4 * np.sin(TAU * (k + 2) * t / d + 1.7 * k))
    y = np.zeros(secs(d))
    for k in range(12):                                            # in ... out
        w = 1.7
        for j, (lo, hi, v) in enumerate(((700, 2400, .10), (350, 1500, .13))):
            add_wrapped(y, bp(pink(r, secs(w), -.6), lo, hi) * np.sin(np.pi * tline(w) / w) ** 1.6, 5 * k + 2.2 * j + r.uniform(0, .2), v)
    for at in (8.0, 27.0, 43.5):                                   # beep. A few words. Beep
        b = np.sin(TAU * 1245 * tline(.16)) * np.minimum(1, np.minimum(tline(.16), .16 - tline(.16)) / .006)
        add_wrapped(y, b, at, .10)
        talk = .3
        while talk < 2.0:
            l = r.uniform(.12, .24)
            f = r.uniform(120, 165)
            add_wrapped(y, bp(np.tanh(3 * captain(r, [(0, "aou"[int(r.integers(3))]), (l, "aeo"[int(r.integers(3))])], [(0, f), (l, f * .92)], l)), 600, 2200), at + talk, .10)
            talk += l + r.uniform(.02, .12)
        add_wrapped(y, b, at + 2.35, .10)
    for at in (15.5, 21.0, 37.5, 56.0): add_wrapped(y, plop(r, r.uniform(150, 260), .30, 1.5), at, .32)      # a hole somewhere closes
    for at in (34.0, 52.5): add_wrapped(y, creak(r, 1.4, [(0, 14), (.7, 24), (1.4, 12)], (190, 430, 820)), at, .28)
    return loop_filter(x, lambda z: hp(z, 45, 2)) + distant(y, room(rng("nothing"), 1.7, 1800, 6), .45, 3000)
