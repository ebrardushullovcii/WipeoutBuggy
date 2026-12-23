"""Kite surfers, the knight on his goose, crowd carriers and the small surfers."""
from effects import *
from effects import _thunk, _pop, _flap, HURT, FALL, CHEER
from weapons import rubber, whistle


def honk(r, f, d, v=1.0, angry=.3, breath=.12):
    """A goose: a hard reed in a long neck. The note cracks upwards at the start and the throat hardly moves."""
    n = secs(d)
    t = tline(d)
    fr = glide([(0, f * .72), (.035, f * 1.08), (d * .6, f), (d, f * .8)], d) * 2 ** (wobble(r, n, 30, .35 * angry) / 12)
    ph = phase(fr)
    src = np.tanh(3.2 * (np.sin(ph) + .55 * np.sin(2 * ph + .5) - .25)) + breath * white(r, n)
    x = svf(src, 620, 3.2)[1] + 1.5 * svf(src, 1250, 4)[1] + .9 * svf(src, 2300, 4)[1]
    e = env([(0, 0), (.012, 1), (d * .7, .85), (d, 0)], d)
    return lp(hp(x, 220), 4200) * e * v * (1 - .25 * angry * (.5 + .5 * np.sin(TAU * 42 * t)))


def cloth(r, d, f=700):
    """Something big and thin flutters."""
    n = secs(d)
    fl = np.maximum(np.sin(phase(17 * 2 ** (wobble(r, n, 4, .25)))), 0) ** 2
    return bp(pink(r, n, -.6), f * .5, f * 3) * (.15 + fl)


def small(r, spec, tiny=1.75, up=1.55, soft=.1):
    """The small surfers use the surfers' words with a much smaller head."""
    if len(spec) == 4:
        v, p, a, d = spec
    else:
        v, p, d = spec
        a = [(0, 0), (.012, 1), (d * .55, .8), (d, 0)]
    k = .82
    return say(r, [(t * k, c) for t, c in v], [(t * k, f * up) for t, f in p], [(t * k, q) for t, q in a], d * k, tiny, soft, .018)


# ================================================================ kite surfers

@fx("kite_fly_loop", "Enemies", "A kite surfer in the air: the ray flutters, the cords hum.", 1, -28, 3, loop=True, often=True,
    note="In 3D on the kite. For the 3 closest ones, the others are silent")
def _(r, i):
    d = 36 / 30 * 4                                                # four swings of the Fly clip
    n = secs(d)
    sw = .5 + .5 * np.sin(TAU * tline(d) / 1.2)
    x = loop_of(lambda s: cloth(r, s, 620), d, .4) * (.35 + .65 * sw)
    f = 392 * (1 + .03 * sw)
    f = f * round(f.mean() * d) / (f.mean() * d)                   # whole cycles
    x += .22 * (np.sin(phase(f)) + .5 * np.sin(phase(f * 1.5))) * (.3 + .7 * sw)
    return x


@fx("kite_voice", "Enemies", "A kite surfer whoops up in the sky, so you look up.", 5, -23, 1, 1800, 8,
    real=((.5, 1.2), (500, 2200), (0, .9), (.03, 1.0), "a child on a swing"), note="When kites come near, then every 4 to 7 s while any are close")
def _(r, i):
    d = (.95, .8, 1.05, .7, .9)[i]
    f = (560, 640, 500, 690, 590)[i]
    v = ("wi", "yu", "wu", "ii", "ai")[i]
    x = say(r, [(0, v[0]), (.14, v[1]), (d, v[1])], [(0, f * .8), (.2, f * 1.5), (d * .55, f * 1.15), (d * .8, f * 1.45), (d, f * 1.2)],
            [(0, 0), (.05, 1), (d * .8, .8), (d, 0)], d, 1.38, .12, .01, trill=.15, trill_hz=7)
    return verb(lp(x, 5500, 1), room(rng("sky"), .22, 2600), .20)


@fx("kite_attack", "Enemies", "A kite surfer dives and kicks.", 4, -24, 2, 200, 6,
    real=((.5, 1.1), (300, 1700), (.25, .75), (.03, .6), "a swing rushing past"), note="Start on frame 5 of Attack, the kick lands 0.4 s later", hits=(0.4,))
def _(r, i):
    d = .8
    x = np.zeros(secs(d))
    add(x, whoosh(r, .55, (260, 340, 200, 300)[i], (1200, 1700, 900, 1450)[i], (.75, .68, .8, .72)[i], (1.4, 2.2, 1.1, 1.8)[i], -.7) + .05 * cloth(r, .55), 0, 1.5)
    f = (430, 480, 390, 520)[i]
    add(x, lp(say(r, [(0, "i"), (.35, "a")], [(0, f), (.38, f * 1.5)], [(0, 0), (.1, .7), (.33, 1), (.38, 0)], .38, 1.4, .12), 5000, 1), .03, .30)
    add(x, _thunk(r, .25, 1.8), .40, .9)
    add(x, modes([560, 910, 1400], [.05, .035, .02], [1, .6, .3], .1, .0008), .40, .8)
    return x


@fx("kite_hit", "Enemies", "A kite surfer is hit and spins on the cords.", 5, -26, 2, 120, 9, often=True,
    real=((.15, .6), (250, 1700), (0, .2), (.03, .5), "a slap on canvas"))
def _(r, i):
    d = .42
    t = tline(d)
    x = 1.2 * lp(white(r, len(t)), 1500) * np.exp(-t / .018) + .5 * np.sin(phase(190 + 120 * np.exp(-t / .01))) * np.exp(-t / .04)
    f = 520 * 2 ** ((i * 2 % 5) / 8)
    tw = f * (1 + .10 * np.sin(TAU * 15 * t) * np.exp(-t / .15))
    return x + .30 * np.sin(phase(tw)) * np.exp(-t / .12) + .35 * cloth(r, d, 800) * np.exp(-t / .2)      # a cord twangs


@fx("kite_fall", "Enemies", "A kite surfer drops out of the sky, screaming happily.", 5, -23, 2, 250, 7,
    real=((1, 1.9), (400, 1900), (0, 1.2), (.05, 1.7), "a long falling scream and a flapping tent"), note="When Fall begins. Stop it with a 0.05 s fade when they reach the ground and play kite_crash")
def _(r, i):
    d = 1.6
    f = (620, 700, 560, 660, 760)[i]
    v = ("wa", "ia", "aa", "oa", "eu")[i]
    x = say(r, [(0, v[0]), (.15, v[1]), (d, "u")], [(0, f * .8), (.14, f * 1.25), (d, f * .5)], [(0, 0), (.05, 1), (1.3, .75), (d, 0)], d,
            r.uniform(1.3, 1.45), .14, .012, trill=.30, trill_hz=11)
    y = cloth(r, d, 900) * env([(0, .2), (.3, 1), (d, .8)], d)
    return lp(x, 5500, 1) + .55 * y


@fx("kite_crash", "Enemies", "Head first into the sand. Then the underpants snap back.", 4, -21, 2, 200, 5,
    real=((1.2, 2.1), (100, 1300), (0, 1.3), (.04, 1.3), "a thud in sand, then a rubber band"), note="On frame 1 of Crash. The snap comes on frame 34", keep=True, hits=(0.13, 1.1))
def _(r, i):
    d = 1.65
    x = np.zeros(secs(d))
    add(x, lp(pink(r, secs(.13), -.8), 900) * env([(0, .2), (.13, 1)], .13), 0, .5)
    add(x, _thunk(r, .5, (1.0, 1.1, .92, 1.05)[i]), .13, 1.0)
    add(x, lp(white(r, secs(.25)), 1100) * np.exp(-tline(.25) / .05), .13, .9)
    add(x, plop(r, 210, .12, .6), .15, .6)
    f = (300, 340, 280, 320)[i]                                    # a muffled voice in the sand
    m = say(r, [(0, "m"), (.4, "m")], [(0, f), (.1, f * 1.3), (.25, f), (.42, f * 1.25)], [(0, 0), (.05, 1), (.2, .5), (.3, 1), (.42, 0)], .42, 1.3, .05)
    add(x, lp(m, 900), .45, .35)
    s = 1.10
    stretch = tline(.22)
    add(x, squeak(r, [(0, 260), (.2, 560)], .22, .1, 900) * (stretch / .22), s - .22, .35)
    add(x, bp(white(r, secs(.1)), 600, 3400, 1) * np.exp(-tline(.1) / .006), s, 1.3)      # snap
    add(x, boing(r, (205, 190, 230, 215)[i], .45, 19, .3), s, .55)
    add(x, say(r, [(0, "u"), (.16, "u")], [(0, f * 1.6), (.06, f * 2.1), (.16, f * 1.7)], [(0, 0), (.02, 1), (.16, 0)], .16, 1.4, .1), s + .08, .30)
    return x


# ================================================================ the knight on the furious goose

@fx("goose_honk", "Enemies", "The furious goose is coming. This is the warning: you hear it before you see it.", 7, -18, 2, 350, 4, prio="high",
    real=((.25, .8), (600, 2100), (0, .55), (.03, .5), "a goose: one hard reedy note of 400 to 600 Hz, bright up to 2 kHz"),
    note="Every 1.2 to 2 s from 60 m away, in 3D, from the side it comes from. Full volume up to 30 m. Every 0.6 s closer than 12 m")
def _(r, i):
    d = .7
    x = np.zeros(secs(d))
    f = (470, 510, 440, 490, 530, 455, 500)[i]
    for at, l, m in (((0, .20, 1), (.27, .30, 1.06)), ((0, .36, 1),), ((0, .13, 1), (.17, .13, 1.05), (.34, .28, 1.1)), ((0, .24, 1.05), (.31, .26, .95)),
                     ((0, .15, 1), (.20, .34, 1.12)), ((0, .42, 1),), ((0, .12, 1), (.15, .12, 1), (.30, .12, 1), (.45, .2, 1.1)))[i]:
        add(x, honk(r, f * m, l, 1, .6), at)
    return x


@fx("goose_run_loop", "Enemies", "Big wet feet, a rattling bucket and a panting goose.", 1, -25, 2, loop=True, prio="high",
    note="In 3D on the goose, up to 45 m. Speed 1.0 is 13 m/s")
def _(r, i):
    d = .4 * 6                                                     # six strides of the Run clip
    x = np.zeros(secs(d))
    for k in range(12):
        at = .2 * k
        f = (1, .9)[k % 2] * r.uniform(.96, 1.04)
        slap = 1.2 * bp(white(r, secs(.09)), 260 * f, 1500 * f, 1) * np.exp(-tline(.09) / .012)
        add_wrapped(x, slap, at, .9)
        add_wrapped(x, plop(r, 210 * f, .07, 1.5), at + .01, .7)
        add_wrapped(x, metal(r, 700, 2400, 5, .05, .1, .0008), at + .06, .10 * r.uniform(.5, 1))         # bucket on a small head
        if k % 2 == 0:
            add_wrapped(x, _flap(r, 1.2, .16), at + .05, .30)
        if k % 4 == 1:
            add_wrapped(x, svf(pink(r, secs(.16), -.4), 1000, 4)[1] * np.sin(np.pi * tline(.16) / .16), at + .08, .7)     # hff
    return x


@fx("goose_bite", "Enemies", "The goose bites the buggy.", 4, -21, 2, 200, 6, prio="high",
    real=((.3, .8), (300, 2000), (.1, .5), (.02, .4), "a hiss and a wooden snap"), note="Start on frame 5 of Attack, the beak closes 0.27 s later", hits=(0.27,))
def _(r, i):
    d = .6
    x = np.zeros(secs(d))
    hiss = svf(white(r, secs(.27)), glide([(0, 1500), (.27, 2300)], .27), 2)[1] * env([(0, .2), (.22, 1), (.27, 0)], .27)
    add(x, hiss, 0, .28)
    f = (620, 690, 560, 740)[i]
    add(x, modes([f, f * 1.6, f * 2.7], [.05, .03, .02], [1, .8, .4], .12, .0005), .27, 1.4)
    add(x, _thunk(r, .25, 1.6), .27, .6)
    add(x, honk(r, (480, 520, 450, 500)[i], .16, 1, .8), .36, .30)
    return x


@fx("goose_hit", "Enemies", "The knight on the goose is hit: his bucket rings.", 5, -23, 2, 120, 7,
    real=((.15, .6), (300, 1700), (0, .2), (.03, .4), "a small tin bucket"))
def _(r, i):
    d = .42
    f = 470 * 2 ** ((i * 2 % 5) / 11)
    x = modes(f * np.array([1, 1.58, 2.24, 2.92]), [.12, .10, .07, .05], [1, .6, .4, .2], d, .0009)
    t = tline(d)
    x += .7 * np.sin(phase(150 + 100 * np.exp(-t / .012))) * np.exp(-t / .035)
    add(x, honk(r, 610, .10, 1, 1), .06, .35)
    return x


@fx("goose_wipeout", "Enemies", "The goose somersaults, the knight lands on his bucket, an egg comes out.", 2, -17.5, 1, 400, 4, prio="high",
    real=((2, 3), (200, 1500), (0, 1.0), (.05, 2.2), "a tin bucket falling and a confused bird"), note="On frame 1 of Wipeout. The knight lands on frame 22, the egg on frame 46", keep=True, hits=(0.7, 1.5))
def _(r, i):
    d = 2.6
    x = np.zeros(secs(d))
    add(x, honk(r, (560, 510)[i], .5, 1, 1) * env([(0, 1), (.5, .6)], .5), 0, .8)
    add(x, whistle([(0, 420), (.35, 900), (.68, 380)], .68, .08, .02, r) * env([(0, 0), (.2, 1), (.68, .6)], .68), .02, .20)
    b = .70
    add(x, modes(np.array([310, 488, 700, 905, 1310]) * (1, 1.08)[i], [.32, .26, .2, .14, .1], [1, .7, .6, .4, .2], .7, .0009), b, 1.0)
    add(x, _thunk(r, .5, 1.1), b, 1.0)
    for k in range(5):
        add(x, _flap(r, 1.3, .10), b + .08 + .09 * k, .45 * .85 ** k)
    e = 1.50                                                       # hnnk ... plop
    add(x, honk(r, 330, .20, 1, .2), e - .24, .35)
    add(x, _pop(r, .9), e, .5)
    add(x, plop(r, 340, .12, 1.7), e, .9)
    for k, at in enumerate((.27, .46, .58)):
        add(x, modes([820, 1420], [.05, .03], [1, .4], .1, .0008), e + at - .07, .40 * .6 ** k)            # the egg bounces
    add(x, honk(r, (400, 430)[i], .24, 1, 0, .2), e + .62, .45)                                             # honk?
    return x


# ================================================================ crowd carriers

@fx("carrier_walk_loop", "Enemies", "Nine kids in one coat pretend to be an adult. They mumble and shush each other.", 1, -28, 2, loop=True,
    note="In 3D, for the 2 closest ones")
def _(r, i):
    step = 16 / 30 / 2
    d = step * 18                                                  # nine loops of the Shuffle clip
    x = np.zeros(secs(d))
    for k in range(18):
        for j in range(3):                                         # too many feet
            add_wrapped(x, lp(white(r, secs(.06)), 1100) * np.exp(-tline(.06) / .009), k * step + j * .035 + r.uniform(0, .02), r.uniform(.2, .45))
        add_wrapped(x, cloth(r, .2, 500) * np.sin(np.pi * tline(.2) / .2), k * step + .02, .30)
    for k in range(9):                                             # a very deep, very fake adult voice, and giggles
        f = r.uniform(150, 190) if k % 3 == 0 else r.uniform(480, 640)
        l = .34 if k % 3 == 0 else .2
        c = "ouaeio"[r.integers(6)] + "aeou"[r.integers(4)]
        y = say(r, [(0, c[0]), (l, c[1])], [(0, f), (l * .4, f * r.uniform(1.05, 1.3)), (l, f * .9)], [(0, 0), (.03, 1), (l * .7, .7), (l, 0)], l, .95 if k % 3 == 0 else 1.7, .1)
        add_wrapped(x, lp(y, 1800, 1), k * d / 9 + r.uniform(0, .2), .5 if k % 3 == 0 else .3)
    for k in range(2):
        add_wrapped(x, bp(white(r, secs(.28)), 1500, 3600) * env([(0, 0), (.05, 1), (.2, .7), (.28, 0)], .28), d * (.3 + .5 * k), .10)     # shh!
    return x


@fx("carrier_attack", "Enemies", "The whole stack slams its sleeves down.", 3, -22, 2, 200, 6,
    real=((.5, 1.2), (120, 1300), (.2, .7), (.03, .6), "a heavy coat slapped on the ground"), note="Start on frame 6 of Attack, the slam comes 0.5 s later", hits=(0.5,))
def _(r, i):
    d = .95
    x = .5 * cloth(r, d, 500) * env([(0, .5), (.45, 1), (.5, 0), (d, 0)], d)
    for k in range(5):                                             # hnnng, all together
        f = (430, 560, 620, 500, 180)[k] * (1, 1.08, .94)[i]
        add(x, say(r, [(0, "@"), (.42, "e")], [(0, f), (.42, f * 1.5)], [(0, 0), (.1, .5), (.38, 1), (.42, 0)], .42, 1.0 if f < 250 else 1.65, .1), .05 + .01 * k, .12)
    add(x, _thunk(r, .4, 1.1), .50, 1.0)
    add(x, lp(white(r, secs(.2)), 1000) * np.exp(-tline(.2) / .03), .50, 1.0)
    add(x, cloth(r, .25, 600) * np.exp(-tline(.25) / .08), .50, .8)
    return x


@fx("carrier_hit", "Enemies", "The coat is hit: somebody inside says ow.", 6, -25, 2, 100, 8, often=True,
    real=((.15, .6), (300, 1900), (0, .2), (.03, .5), "a punch into a coat and a small voice"))
def _(r, i):
    d = .4
    t = tline(d)
    x = 1.3 * lp(white(r, len(t)), 700) * np.exp(-t / .022) + .6 * np.sin(phase(120 + 90 * np.exp(-t / .014))) * np.exp(-t / .045)
    add(x, lp(small(r, HURT[i], 1.75, 1.45), 5200, 1), .035, .42)
    return x


@fx("carrier_burst", "Enemies", "The coat swells, pops, and nine small surfers fly out.", 4, -18, 2, 250, 4, prio="high",
    real=((1.2, 2.1), (250, 1800), (.4, .8), (.05, 1.4), "a balloon full of children"), note="On frame 1 of Burst, the pop is on frame 15", keep=True, hits=(0.47,))
def _(r, i):
    d = 1.9
    x = np.zeros(secs(d))
    t = tline(.47)
    add(x, squeak(r, [(0, 210), (.47, (620, 560, 700, 640)[i])], .47, .15, 800) * (.3 + .7 * t / .47), 0, .55)       # a balloon is blown up
    add(x, lp(pink(r, secs(.47), -.8), 700) * (t / .47) ** 1.5, 0, .7)
    b = .47
    add(x, _pop(r, .55), b, 1.7)
    add(x, _thunk(r, .4, 1.1), b, .8)
    add(x, cloth(r, .7, 650) * np.exp(-tline(.7) / .3), b + .03, .5)
    for k in range(9):                                             # wheee
        s = CHEER[(k + i) % 6] if k % 2 else FALL[(k + i) % 8]
        add(x, lp(small(r, s, r.uniform(1.6, 1.9), r.uniform(1.3, 1.8)), 5000, 1), b + .03 + .045 * k + r.uniform(0, .03), .20)
    for k in range(4):
        add(x, plop(r, 330 * 1.12 ** k, .07, 1.5), b + .35 + .09 * k, .3)
    return x


# ================================================================ small surfers

@fx("small_voice_hurt", "Enemies", "A small surfer is hit: a tiny 'eep'. About 1 hit in 6.", 8, -28, 2, 200, 10, often=True,
    real=((.08, .3), (600, 2900), (0, .2), (.02, .3), "a very small child"))
def _(r, i):
    x = lp(small(r, HURT[i], r.uniform(1.65, 1.9), r.uniform(1.5, 1.75)), 5200, 1)
    return verb(x, room(rng("beach"), .15, 3000, 4), .08)


@fx("small_voice_wipeout", "Enemies", "A small surfer is beaten: a tumbling squeal, then a giggle. About 1 in 5.", 7, -27, 2, 300, 10, often=True,
    real=((.35, 1.0), (600, 2900), (0, .7), (.03, .8), "a very small child on a slide"))
def _(r, i):
    d = .95
    x = np.zeros(secs(d))
    y = lp(small(r, FALL[i], r.uniform(1.65, 1.85), r.uniform(1.35, 1.6)), 5000, 1)
    add(x, y[:secs(.55)] * env([(0, 1), (.45, 1), (.55, 0)], .55)[:len(y[:secs(.55)])], 0, 1)
    f = r.uniform(620, 780)
    for k in range(2 + i % 2):                                     # hee hee
        add(x, lp(say(r, [(0, "i"), (.09, "i")], [(0, f), (.03, f * 1.18), (.09, f)], [(0, 0), (.012, 1), (.05, .7), (.09, 0)], .09, 1.8, .2), 5000, 1), .58 + .115 * k, .50)
    return x


@fx("small_voice_cheer", "Enemies", "Small surfers run in: 'yiii', 'yahoo', 'nanana'.", 7, -29, 2, 500, 10, often=True,
    real=((.2, .8), (600, 2900), (0, .6), (.02, .7), "very small children on a beach"))
def _(r, i):
    if i < 6:
        return lp(small(r, CHEER[i], r.uniform(1.65, 1.9), r.uniform(1.35, 1.6)), 5000, 1)
    x = np.zeros(secs(.6))                                         # na na na-na na, but not on the notes everybody knows
    for k, m in enumerate((74, 78, 74, 79)):
        f = float(hz(m))
        add(x, lp(say(r, [(0, "e"), (.11, "a")], [(0, f), (.11, f)], [(0, 0), (.015, 1), (.08, .8), (.11, 0)], .11, 1.8, .1), 5000, 1), .13 * k, .8)
    return x


@fx("small_run_loop", "Enemies", "Lots of little feet. One loop for all small surfers.", 1, -35, 1, loop=True, often=True, note="Fade in from 3 of them, full at 15")
def _(r, i):
    d = 10 / 30 * 9
    x = np.zeros(secs(d))
    for kid in range(7):
        pace = d / round(d / (.167 * r.uniform(.92, 1.08)))
        off, f = r.uniform(0, .16), r.uniform(.8, 1.3)
        for k in range(int(round(d / pace))):
            add_wrapped(x, bp(white(r, secs(.04)), 500 * f, 2200 * f, 1) * np.exp(-tline(.04) / .006), off + k * pace, r.uniform(.2, .6))
            if k % 5 == kid % 5:
                add_wrapped(x, squeak(r, [(0, 900 * f), (.03, 1050 * f)], .035, .2, 1700), off + k * pace, .12)      # arm floaties
    return x


@fx("small_wipeout", "Enemies", "A small surfer lands on their bum, then their own board bonks them.", 7, -26, 3, 90, 9, often=True,
    real=((.3, .8), (250, 1700), (0, .5), (.02, .5), "a small splash and a wooden bonk"), note="On frame 15 of Wipeout, the bonk comes 0.37 s later", hits=(0, 0.37))
def _(r, i):
    d = .62
    x = np.zeros(secs(d))
    add(x, splash(r, .45, .34, .9, 1.0, .8), 0, .62)
    f = 640 * 2 ** ((i * 3 % 7) / 11)
    add(x, modes([f, f * 1.51, f * 2.74], [.07, .045, .03], [1, .5, .25], .2, .0008), .37, 1.0)
    return x


@fx("small_slap", "Enemies", "A small surfer slaps the ground with the board.", 5, -28, 2, 110, 8, often=True,
    real=((.05, .3), (300, 2000), (0, .04), (.01, .2), "a kickboard on wet sand"), note="On frame 13 of Attack")
def _(r, i):
    t = tline(.2)
    f = 1 + .12 * (i - 2)
    return bp(white(r, len(t)), 420 * f, 1900 * f, 1) * np.exp(-t / .013) + .8 * modes(np.array([410, 690]) * f, [.06, .04], [1, .5], .2, .001)
