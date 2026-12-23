"""The three steady weapons, with their mini evolutions. All of them fire all the time, so they are short, dry and quiet. Their places in the mix:

  popcorn cannon      a hollow cob, 350 to 900 Hz, and dry little pops on top
  Movie Night         cardboard, a deep thud and a whole pan of corn at once
  squirt gun          a thin stream, 700 Hz to 2.4 kHz, and a fish who blubs once a second
  Fire Drill          a small brass bell and a hose that swings around once
  flip-flop launcher  a flick of rubber, 300 to 900 Hz, and slaps that go up from surfer to surfer
  Sole Mates          two big soles: a long breath, and one flat clap"""
from effects import *
from effects import _thunk, _pop, _flap
from evolutions import EVO
from weapons import rubber

W = "Weapons"


def corn(r, f=1.0, v=1.0):
    """One kernel pops: a dry tick and a tiny hollow puff."""
    t = tline(.07)
    x = np.sin(phase(f * (520 + 900 * np.exp(-t / .004)))) * np.exp(-t / .011)
    return v * (x + .8 * bp(white(r, len(t)), 700 * f, 3000 * f, 1) * np.exp(-t / .005))


def slap(r, f=1.0, d=.2):
    """A wet flip-flop on a wet back."""
    t = tline(d)
    x = bp(white(r, len(t)), 420 * f, 2300 * f, 1) * (np.exp(-t / .010) + .30 * np.exp(-np.abs(t - .021) / .004))
    return 1.3 * x + .9 * np.sin(phase(f * (230 + 260 * np.exp(-t / .012)))) * np.exp(-t / .030)


# ================================================================ popcorn cannon

@fx("popcorn_fire", W, "Popcorn cannon: the cob spits a handful of kernels.", 9, -31, 2, 90, 7, often=True,
    real=((.12, .45), (300, 2300), (0, .08), (.02, .35), "a lid that jumps on a pan of popcorn"), note="Once per shot, however many kernels fly. Every 0.4 to 0.55 s for the whole round, so it stays soft")
def _(r, i):
    x = np.zeros(secs(.36))
    q = 2 ** ((i * 4 % 9) / 11 - .35)
    t = tline(.14)
    add(x, np.sin(phase(q * (300 + 330 * np.exp(-t / .018)))) * np.exp(-t / .035), 0, .9)
    add(x, bp(pink(r, secs(.10), -.4), 500, 2200, 1) * np.exp(-tline(.10) / .020), 0, 1.1)
    for k in range((3, 4, 2, 5, 3, 4, 2, 3, 5)[i]): add(x, corn(r, q * r.uniform(.8, 1.35)), .022 + .034 * k + r.uniform(0, .012), .42 * (1 - .12 * k))
    return x


@fx("popcorn_pop", W, "Popcorn cannon: a kernel pops open on a surfer.", 12, -32, 5, 28, 9, often=True,
    real=((.04, .3), (500, 3000), (0, .04), (.01, .2), "popcorn in a pan with the lid on"), note="On frame 1 of Pop_Burst. Eight kernels a shot make a crackle, never a machine gun")
def _(r, i):
    x = np.zeros(secs(.16))
    q = 2 ** ((i * 5 % 12) / 12 - .45)
    add(x, corn(r, q), 0)
    if i % 3 == 1: add(x, corn(r, q * 1.3), (.035, .05, .042, .06)[i // 3], .5)
    add(x, bp(pink(r, secs(.09), -.3), 500, 1700, 1) * np.sin(np.pi * tline(.09) / .09), .01, .25)       # it lands softly
    return x


@fx("movie_tub_fall", EVO, "Movie Night: a tub of popcorn as big as a van is on its way down.", 2, -28, 1, 1500, 4, real=((.4, 1.2), (250, 2000), (.1, 1.0), (.02, .9), "a slide whistle and a falling box"), note="When the tub appears in the sky")
def _(r, i):
    d = .78
    t = tline(d)
    f = glide([(0, (980, 1090)[i]), (d, (430, 480)[i])], d) * (1 + .012 * np.sin(TAU * 7 * t))
    x = .55 * np.sin(phase(f)) * env([(0, 0), (.08, 1), (.66, .8), (d, 0)], d)
    return x + .8 * whoosh(r, d, 300, 1100, .85, 1.1)


@fx("movie_tub_land", EVO, "Movie Night: the tub lands. The film can start.", 3, -23.5, 1, 1500, 4, real=((.4, 1.3), (90, 1300), (0, .08), (.05, 1.0), "a full cardboard box dropped on sand"), note="On frame 1 of Tub_Land")
def _(r, i):
    d = .95
    x = np.zeros(secs(d))
    t = tline(.5)
    q = (1, 1.1, .92)[i]
    add(x, 1.5 * np.sin(phase(q * (62 + 70 * np.exp(-t / .03)))) * np.exp(-t / .10), 0)
    add(x, _thunk(r, .4, .8 * q), .004, 1.2)
    add(x, bp(pink(r, secs(.3), -.5), 250, 1400, 1) * np.exp(-tline(.3) / .05), 0, 1.2)
    for k in range(13): add(x, corn(r, r.uniform(.65, 1.2)), .10 + r.exponential(.16), .34)              # some fall out
    return x


@fx("movie_tub_burst", EVO, "Movie Night: the end. The whole tub pops at once.", 3, -21.5, 1, 1200, 4, prio="high", real=((.7, 1.7), (150, 2000), (0, .25), (.1, 1.4), "a whole pan of popcorn under one lid"), note="On the moment the popcorn leaves, a third into Tub_Burst")
def _(r, i):
    d = 1.35
    x = np.zeros(secs(d))
    t = tline(.6)
    q = (1, .92, 1.1)[i]
    add(x, 1.7 * np.sin(phase(q * (55 + 105 * np.exp(-t / .04)))) * np.exp(-t / .13), 0)
    add(x, _pop(r, .8 * q), 0, 1.3)
    add(x, bp(white(r, secs(.5)), 300, 1900, 1) * np.exp(-tline(.5) / .07), 0, .9)
    for k in range(64): add(x, corn(r, q * r.uniform(.6, 1.3)), .015 + min(r.exponential(.24), 1.2), r.uniform(.25, .75))
    return x


# ================================================================ squirt gun

@fx("squirt_loop", W, "Squirt gun: the stream while it's on, and a goldfish who has opinions.", 1, -33, 1, loop=True, often=True, note="One loop however many jets there are. Fade in 0.08 s, out 0.15 s. It's on for most of the round, so it hides under everything")
def _(r, i):
    d = 4.0
    t = tline(d)
    s = loop_of(lambda s: svf(pink(r, secs(s), -.35), 1500, .9)[1], d, .3) * (.82 + .10 * np.sin(TAU * 9 * t) + .08 * np.sin(TAU * 5.25 * t))
    x = s + .45 * loop_of(lambda s: bubbles(r, s, 420, .0010, .0032), d, .3)
    for k, at in enumerate((.4, 1.5, 2.35, 3.4)):                  # blub
        f = (240, 290, 220, 270)[k]
        u = tline(.13)
        add_wrapped(x, np.sin(phase(f * (1 + 1.1 * u / .13))) * np.sin(np.pi * u / .13) ** .8, at, .55)
        add_wrapped(x, plop(r, f * 2.2, .06, 2.2), at + .12, .30)
    return x


@fx("squirt_refill", W, "Squirt gun: the bowl fills up again, glug by glug.", 4, -31, 1, 1500, 5, real=((.5, 1.3), (200, 1800), (.05, 1.1), (.05, 1.1), "a bottle held under a tap"), note="Every few seconds. The fish is relieved")
def _(r, i):
    d = .95
    x = np.zeros(secs(d))
    q = (1, 1.12, .9, 1.2)[i]
    for k in range(5):
        u = tline(.15)
        f = q * 210 * 1.17 ** k
        add(x, np.sin(phase(f * (1 + .8 * u / .15))) * np.sin(np.pi * u / .15) ** .8, .02 + .155 * k + r.uniform(0, .02), .5 + .1 * k)
    add(x, lp(bubbles(r, .85, 520, .0012, .004), 2400), 0, .7)
    add(x, plop(r, 640 * q, .08, 2.2), .84, .8)
    return x


@fx("drill_bell", EVO, "Fire Drill: the fish chief rings the bell. Everybody out of the way, please.", 3, -27, 1, 1500, 3, real=((.4, 1.3), (900, 3200), (0, .4), (.05, 1.1), "a small brass hand bell"), note="Together with drill_whip")
def _(r, i):
    d = .95
    x = np.zeros(secs(d))
    f = (1180, 1250, 1110)[i]
    for k in range(6): add(x, modes([f, f * 1.5, f * 2.02, f * 2.74], [.16, .09, .05, .03], [1, .45, .3, .12], .35, .0006), .075 * k, (1, .8, .95, .75, .9, .7)[k])
    return lp(x, 4200)


@fx("drill_whip", EVO, "Fire Drill: the hose swings once around the car.", 3, -23.5, 1, 1500, 4, prio="high", real=((.9, 1.7), (250, 1900), (.1, 1.2), (.1, 1.3), "a fire hose that got away"), note="1.1 s for one turn, with the jet")
def _(r, i):
    d = 1.4
    t = tline(d)
    e = env([(0, 0), (.10, .8), (.55, 1), (1.05, .8), (d, 0)], d, 1.3)
    c = 700 + 520 * np.sin(TAU * t / 1.1 - 1.2 + .3 * i)                                             # it comes past
    x = svf(pink(r, len(t), -.5), c, 1.0)[1] * e
    x += .55 * lp(white(r, len(t)), 420) * e * (.7 + .3 * np.sin(TAU * 6 * t))
    x += .45 * bubbles(r, d, 700 * e, .0012, .005)
    add(x, squeak(r, [(0, 260), (.10, 420), (.22, 300)], .22, .2, 900), .05, .35)
    return x


# ================================================================ flip-flop launcher

@fx("flop_throw", W, "Flip-flop launcher: the centipede kicks one off.", 9, -31, 3, 80, 8, often=True,
    real=((.12, .5), (250, 1900), (0, .2), (.02, .4), "a flip-flop flicked off a toe"), note="When it leaves the foot, frame 5 of Pede_Throw")
def _(r, i):
    x = np.zeros(secs(.34))
    q = 2 ** ((i * 4 % 9) / 10 - .4)
    add(x, rubber(r, 300 * q, .13, .15, .05), 0, 1.0)
    add(x, _flap(r, 1.2 * q, .07), .02, .8)
    for k in range(2 + i % 2): add(x, _flap(r, (1.6 - .15 * k) * q, .05), .09 + .062 * k, .34 - .07 * k)   # it turns in the air
    return x


@fx("flop_slap", W, "Flip-flop launcher: slap. And the next one. And the next one.", 10, -29.5, 4, 35, 5, often=True,
    real=((.05, .35), (350, 2300), (0, .04), (.02, .25), "a wet flip-flop on a wet back"), note="The game raises the pitch with every surfer it jumps to")
def _(r, i):
    x = np.zeros(secs(.24))
    q = 2 ** ((i * 3 % 10) / 14 - .3)
    add(x, slap(r, q), 0)
    if i % 2: add(x, rubber(r, 420 * q, .09, .12, .03), .02, .45)
    return x


@fx("mates_whoosh", EVO, "Sole Mates: two flip-flops as big as surfboards open up.", 3, -27.5, 1, 1000, 4, real=((.3, .9), (200, 1500), (.1, .65), (.02, .6), "two mattresses swung through the air"), note="On frame 1 of Mates_Clap, the clap comes 0.54 s later")
def _(r, i):
    d = .58
    x = 1.2 * whoosh(r, d, 240, (950, 1050, 870)[i], .82, 1.1)
    add(x, rubber(r, (150, 165, 140)[i], .3, .10, .12), .03, .55)
    return x


@fx("mates_clap", EVO, "Sole Mates: they meet. There was somebody in between.", 4, -22, 1, 800, 4, prio="high", real=((.3, 1.1), (120, 1500), (0, .06), (.05, .8), "two mattresses clapped together"), note="On frame 14 of Mates_Clap")
def _(r, i):
    d = .8
    x = np.zeros(secs(d))
    q = (1, 1.1, .92, 1.05)[i]
    t = tline(.5)
    add(x, 1.5 * np.sin(phase(q * (68 + 110 * np.exp(-t / .025)))) * np.exp(-t / .09), 0)
    add(x, slap(r, .62 * q, .4), 0, 1.9)
    add(x, rubber(r, 120 * q, .4, .10, .10), .03, .7)
    add(x, squeak(r, [(0, 480 * q), (.08, 700 * q), (.16, 420 * q)], .16, .12, 1100), .20, .40)          # smooch
    return x
