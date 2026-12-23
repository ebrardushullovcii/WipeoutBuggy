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


# ================================================================ the two merges: Drive-in (popcorn cannon and flip-flop launcher) and Fire brigade (squirt gun and fire trail)

M = "Super weapons"


@fx("drive_film_start", M, "Drive-in: a cinema screen gets up behind the crowd. Three proud notes, and everybody sits down.", 2, -24, 1, 3000, 5, prio="high",
    real=((.8, 1.9), (200, 2200), (0, .7), (.2, 1.6), "a school brass band and a projector that starts"), note="When the screen appears, on frame 1 of Screen_Up. It has to be heard from 40 m away")
def _(r, i):
    d = 1.6
    x = np.zeros(secs(d))
    base = (196, 220)[i]
    for k, (at, st, long) in enumerate(((.02, 0, .16), (.20, 4, .16), (.38, 7, .75))):              # ta, ta, taaa
        t = tline(long)
        f = base * 2 ** (st / 12) * (1 + .010 * np.sin(TAU * 5.5 * t) * np.minimum(t / .3, 1))
        e = env([(0, 0), (.025, 1), (long * .7, .75), (long, 0)], long)
        for h, v in ((1, 1), (2, .65), (3, .42), (4, .20), (5, .10)): add(x, np.sin(phase(f * h)) * e, at, v * .34)
        add(x, lp(np.sin(phase(f * 1.5)) * e, 900), at, .16)
    for k in range(18): add(x, bp(white(r, secs(.03)), 900, 2600, 1) * np.exp(-tline(.03) / .006), .55 + .055 * k - .0006 * k * k, .22)   # the projector gets going
    add(x, _thunk(r, .3, .9), .0, .7)
    return lp(x, 5200)


@fx("drive_film_loop", M, "Drive-in: the projector ticks, and the film has music.", 1, -33, 1, loop=True, often=True, note="As long as the film runs, at the screen. Fade in 0.1 s, out 0.1 s")
def _(r, i):
    d = 4.0
    x = np.zeros(secs(d))
    for k in range(72): add_wrapped(x, bp(white(r, secs(.028)), 700, 2100, 1) * np.exp(-tline(.028) / .006), k * d / 72, .30 + .10 * (k % 3 == 0))
    # a silly chase on a very old piano
    for k, st in enumerate((0, 7, 4, 7, 1, 8, 5, 8, 2, 9, 5, 9, 1, 8, 5, 8)):
        add_wrapped(x, modes([294 * 2 ** (st / 12) * m for m in (1, 2.01, 3.03)], [.10, .06, .03], [1, .4, .15], .24, .001), k * d / 16, .55)
        if k % 2 == 0: add_wrapped(x, modes([147 * 2 ** ((0, 1, 2, 1)[k // 4] / 12) * m for m in (1, 2)], [.12, .06], [1, .4], .28, .001), k * d / 16, .45)
    return lp(x, 3600)


@fx("drive_the_end", M, "Drive-in: THE END. All the popcorn of a cinema at once, and everybody is thrown out.", 3, -21.5, 1, 1500, 5, prio="high",
    real=((.8, 1.9), (130, 2000), (0, .3), (.1, 1.6), "a cinema's popcorn machine that blows its lid"), note="On frame 1 of Screen_Down")
def _(r, i):
    d = 1.6
    x = np.zeros(secs(d))
    t = tline(.6)
    q = (1, .92, 1.08)[i]
    add(x, 1.8 * np.sin(phase(q * (52 + 100 * np.exp(-t / .045)))) * np.exp(-t / .15), 0)
    add(x, _pop(r, .7 * q), 0, 1.4)
    add(x, bp(white(r, secs(.6)), 280, 1700, 1) * np.exp(-tline(.6) / .09), 0, .9)
    for k in range(80): add(x, corn(r, q * r.uniform(.55, 1.25)), .015 + min(r.exponential(.28), 1.4), r.uniform(.25, .75))
    for k, st in enumerate((7, 3, 0)): add(x, rubber(r, 210 * q * 2 ** (st / 12), .22, .12, .06), .18 + .17 * k, .55)                       # wah, wah, waah
    return x


@fx("brigade_loop", M, "Fire brigade: a stream of water and a stream of fire that can't stand each other.", 1, -32, 1, loop=True, often=True, note="One loop for all jets. Fade in 0.08 s, out 0.15 s. It's on for most of the round, so it stays quiet")
def _(r, i):
    d = 4.0
    t = tline(d)
    x = loop_of(lambda s: svf(pink(r, secs(s), -.35), 1400, .9)[1], d, .3) * (.62 + .08 * np.sin(TAU * 9 * t))
    x = x + .9 * loop_of(lambda s: svf(pink(r, secs(s), -.7), 360, .7)[1], d, .3) * (.75 + .16 * np.sin(TAU * 6.5 * t) + .09 * np.sin(TAU * 11.25 * t))
    x += .35 * loop_of(lambda s: bubbles(r, s, 420, .0010, .0032), d, .3)
    for k in range(26): add_wrapped(x, bp(white(r, secs(.03)), 600, 2400, 1) * np.exp(-tline(.03) / .005), r.uniform(0, d), r.uniform(.2, .6))   # it crackles
    return x


@fx("brigade_steam", M, "Fire brigade: fire meets water. Pshhh.", 6, -30, 2, 250, 6, often=True,
    real=((.3, .95), (600, 3000), (0, .15), (.03, .7), "water on a hot pan"), note="On frame 1 of Steam_Puff, about twice a second")
def _(r, i):
    d = .8
    q = 2 ** ((i * 5 % 6) / 6 - .4)
    t = tline(d)
    x = bp(white(r, len(t)), 700 * q, 2300 * q, 1) * np.minimum(t / .012, 1) * np.exp(-t / (.10, .19, .13, .22, .11, .16)[i])
    for k in range(3 + i): add(x, bp(white(r, secs(.09)), 500 * q, 1800 * q, 1) * np.exp(-tline(.09) / .02), .06 + r.uniform(0, .4), .6)      # drops dance on the pan
    add(x, _thunk(r, .2, 1.1 * q), 0, .8)
    return x + .4 * lp(bubbles(r, d, 700 * np.exp(-t / .12), .001, .003), 2500)


@fx("brigade_bucket", M, "Fire brigade: a full bucket takes off, a bit too proud.", 4, -27.5, 2, 400, 5,
    real=((.4, 1.2), (250, 2400), (0, .6), (.05, 1.0), "a tin bucket with a handle, and a pigeon"), note="When the bucket appears")
def _(r, i):
    d = .95
    x = np.zeros(secs(d))
    q = (1, 1.1, .92, 1.18)[i]
    add(x, modes([420 * q, 930 * q, 1490 * q], [.12, .07, .04], [1, .5, .25], .35, .001), 0, .9)                      # clonk
    add(x, plop(r, 520 * q, .08, 2.0), .05, .6)
    for k in range(6): add(x, _flap(r, (1.1 + .06 * k) * q, .07), .16 + .105 * k, .75 - .07 * k)
    return x


@fx("brigade_fill", M, "Fire brigade: a bucket goes into the tank. Glug, and a little ding.", 4, -26, 2, 400, 5, prio="high",
    real=((.5, 1.5), (200, 2600), (0, .5), (.05, 1.2), "a bucket emptied into a barrel"), note="When the bucket arrives")
def _(r, i):
    d = 1.15
    x = np.zeros(secs(d))
    q = (1, 1.08, .94, 1.14)[i]
    t = tline(.6)
    add(x, svf(pink(r, len(t), -.5), 800 * q, .8)[1] * np.minimum(t / .02, 1) * np.exp(-t / .16), 0, 1.6)
    for k in range(3):
        u = tline(.14)
        add(x, np.sin(phase(q * 230 * 1.2 ** k * (1 + .8 * u / .14))) * np.sin(np.pi * u / .14) ** .8, .10 + .13 * k, .6)
    for k, st in enumerate((0, 7)): add(x, modes([1046 * q * 2 ** (st / 12) * m for m in (1, 2.4)], [.20, .06], [1, .2], .5, .001), .50 + .10 * k, .35)
    return lp(x, 5000)
