"""The race: countdown, rivals, ramming, bridges, places won and lost, the finish. Tuned to music_race: A minor, 180 beats a minute."""
from effects import *
from effects import _thunk, _pop, _flap, CHEER, FALL, _crowd
from weapons import rubber, tuba, whistle
from bosses import horns, quake, diesel
from breakers import planks, bruiser
from enemies import cloth
from screens import rev

RACE = "Race"
RIV = "Race: rivals"
BEAT = 60 / 180


def creak(r, d, points, body=(300, 720, 1350), v=1.0):
    """Wood or rope under too much load: it sticks and slips, faster when the load grows."""
    n = secs(d)
    f = glide(points, d) * (1 + .08 * wobble(r, n, 11))
    hit = np.diff(np.floor(phase(f) / TAU), prepend=0) > 0
    x = signal.fftconvolve(hit * r.uniform(.4, 1, n), modes(body, [.035, .025, .018], [1, .7, .4], .06, .0003))[:n]
    return x * env([(0, 0), (.05 * d, 1), (.85 * d, .9), (d, 0)], d) * v


def people(r, d, count, spread, low=.8, high=1.25, words=CHEER, lpf=4200):
    """Many small voices, each with its own height and timing."""
    x = np.zeros(secs(d))
    for k in range(count):
        w = words[r.integers(len(words))]
        v, p, a, l = w if len(w) == 4 else (w[0], w[1], [(0, 0), (.05, 1), (w[2] * .75, .8), (w[2], 0)], w[2])
        q = r.uniform(low, high)
        add(x, lp(say(r, v, [(t, f * q) for t, f in p], a, l, r.uniform(1.1, 1.45), .15), lpf * r.uniform(.6, 1), 1), spread(r), r.uniform(.4, 1))
    return x


# ================================================================ the three engines, all of whole cycles so they loop

def dart_engine(r, d, k=1.0):
    """Two scuba tanks blowing: a thin, slightly angry whine."""
    t = tline(d)
    x = np.zeros(len(t))
    for f, a in ((560, 1), (587, .9)):
        f = round(f * k * d) / d
        wob = 1.6 * np.sin(TAU * round(5 * d) / d * t)
        x += a * sum(np.sin(j * (TAU * f * t + .25 * wob)) / j ** 1.1 for j in range(1, 7))
    air = loop_of(lambda s: svf(pink(r, secs(s), -.3), 2900, 2.5)[1] + .5 * bp(pink(r, secs(s)), 900, 2400, 1), d, .3)
    return .5 * peak_eq(x, 1700, 5, 1.2) + .9 * air


def float_engine(r, d, k=1.0):
    """A lawn mower in a cool box, with a rubber flamingo rubbing on it."""
    x = np.zeros(secs(d))
    n = int(round(27 * k * d))
    pop = modes([205, 410, 690], [.05, .035, .02], [1, .6, .35], .1, .0014)
    for j in range(n):
        add_wrapped(x, pop, j * d / n + r.uniform(0, .002), (1, .7)[j % 2] * r.uniform(.85, 1.1))
        add_wrapped(x, lp(white(r, secs(.02)), 1600) * np.exp(-tline(.02) / .004), j * d / n, .45)
    for j in range(int(d * 2.6)):
        f = r.uniform(900, 1300)
        l = r.uniform(.07, .14)
        add_wrapped(x, squeak(r, [(0, f), (l * .5, f * r.uniform(1.15, 1.5)), (l, f)], l, .1, 1900), (j + r.uniform(0, .6)) / 2.6, .75)
    return x


def tug_engine(r, d, k=1.0):
    """A fishing boat that was given wheels: slow, deep, with water slapping in the hull."""
    x = np.zeros(secs(d))
    n = int(round(12.5 * k * d / 2)) * 2
    pipe = hp(modes([66, 131, 197, 290], [.12, .09, .06, .04], [1, .85, .6, .35], .2, .003), 50)
    for j in range(n):
        add_wrapped(x, pipe, j * d / n + r.uniform(0, .004), (1, .8)[j % 2])
        add_wrapped(x, lp(white(r, secs(.07)), 900) * np.exp(-tline(.07) / .015), j * d / n, .85)
    for j in range(int(d * 1.5)):
        add_wrapped(x, bubbles(r, .3, 420 * np.sin(np.pi * tline(.3) / .3), .002, .007), (j + r.uniform(0, .5)) / 1.5, 1.3)
        add_wrapped(x, modes([3100 * r.uniform(.94, 1.06), 4300], [.04, .02], [1, .4], .06, .0001), (j + r.uniform(0, .5)) / 1.5, .50)      # tow hooks
    return x


ENGINE = dict(dart=dart_engine, float=float_engine, tug=tug_engine)


def passing(r, kind, i):
    """It comes from behind, is next to you after 0.75 s and is gone. The bend in the note is stronger than in real life."""
    d, t0 = 1.9, .75
    q = (1, 1.08, .93)[i]
    src = ENGINE[kind](r, 2.6, q)
    t = tline(d)
    bend = {"dart": .16, "float": .13, "tug": .10}[kind]
    rate = 1 + bend * np.tanh((t0 - t) / .16)
    pos = np.cumsum(rate)
    x = np.interp(pos, np.arange(len(src)), src)
    w = {"dart": .20, "float": .26, "tug": .32}[kind]
    level = np.sqrt(uniform_filter1d(x ** 2, secs(.25)))
    x = x / (level + .3 * level.max())                              # a slap of water must not hide the pass itself
    near = 1 / (1 + ((t - t0) / w) ** 2)
    x = svf(x, 700 + 9000 * near, .7)[0] * near ** .8
    wind = svf(pink(r, len(t), -.8), 300 + 1100 * near, 1.2)[1] * near ** 1.5
    return x / np.sqrt(np.mean(x ** 2)) * .2 + .30 * wind / np.sqrt(np.mean(wind ** 2)) * .2


for _k, _use, _l in (("dart", "Rocket surfboard: thin and whiny.", -25), ("float", "Flamingo kart: a mower with a squeaky pool toy on it.", -24.5), ("tug", "Shark boat: deep, slow, with water in the hull.", -23.5)):
    fx(f"{_k}_engine_loop", RIV, _use + " In 3D on the vehicle.", 1, _l, {"dart": 3, "float": 2, "tug": 2}[_k], loop=True, prio="high",
       note="From 45 m away. Behind the camera 4 dB louder than in front, so you hear who is coming. Pitch 0.75 standing, 1.0 at 20 m/s, 1.2 with boost. Every racer 3% different")(
        lambda r, i, k=_k: ENGINE[k](r, 4.0))
    fx(f"{_k}_pass", RIV, _use.split(":")[0] + " races past you, or you past it.", 3, _l + 4, 2, 250, 5,
       real=((1.2, 2.0), (90, 2900), (.45, 1.0), (.1, 1.0), "a vehicle passing: rises, bends down, fades"),
       note="Start 0.75 s before you are side by side, when the difference in speed is more than 4 m/s. Panned from back to front or front to back")(
        lambda r, i, k=_k: passing(r, k, i))


# ================================================================ countdown

@fx("race_countdown", RACE, "3, 2, 1, GO! It leads straight into the race music.", 1, -14.5, 1, 0, 0, prio="high",
    real=((4, 5.5), (150, 1900), (2.8, 3.3), (.1, 2), "four guitar hits and a drum fill"),
    note="3, 2, 1 and GO are exactly 1.0 s apart, that is 3 beats of the music. Start music_race on the same sample as GO, 3.0 s in. The screen still counts every 0.9 s, change that to 1.0 s", hits=(0, 1.0, 2.0, 3.0))
def _(r, i):
    d = 4.8
    x = np.zeros(secs(d))
    for k in range(3):                                             # E, the chord that wants to go home
        add(x, chord((40, 47, 52, 56, 59, 64), .9, .75 + .08 * k, .006, .45, ring=1.2) * env([(0, 1), (.6, .7), (.9, 0)], .9), k, .95 + .1 * k)
        add(x, _thunk(r, .5, 1.0), k, .9)
        m = 64 + 12
        add(x, modes([float(hz(m)), float(hz(m)) * 2.0, float(hz(m)) * 3.01], [.5, .25, .12], [1, .4, .3], .6, .0003), k, .55)
        for q in (1, 2):
            add(x, tom(5 - 5 * (q == 2), k + q, .45), k + q * BEAT, .6)
    for q in range(6):                                             # engines hold their breath, drums don't
        add(x, snare(q, .35 + .11 * q), 2.0 + q * BEAT / 2, .55)
        add(x, tom([9, 9, 5, 5, 2, 0][q], q, .5 + .08 * q), 2.0 + q * BEAT / 2, .75)
    add(x, rev(r, 1.05, [(0, 50), (.9, 170), (1.05, 185)], (1, .8, .95, .7)) * env([(0, 0), (.9, 1), (1.05, 0)], 1.05, 1.4), 1.97, .35)
    add(x, chord((45, 52, 57, 60, 64, 69), 1.7, 1, .006, .6), 3.0, 1.7)                                  # home: A minor
    add(x, crash(0), 3.0, .7)
    add(x, _thunk(r, .7, .85), 3.0, 1.6)
    f = float(hz(88))
    add(x, modes([f, f * 2, f * 3.01], [.9, .4, .2], [1, .4, .3], 1.1, .0003), 3.0, .60)
    add(x, clap(1, 1, 10), 3.0, .8)
    return x


# ================================================================ ramming

DART_V, FLOAT_V, TUG_V = 1.0, 1.0, 1.0


def dart_body(r, f=1.0, v=1.0):
    """Fibreglass and thin tubes."""
    x = modes(f * np.array([395, 620, 1010, 1640, 2500]), [.24, .17, .12, .08, .05], [1, .8, .6, .4, .2], .35, .0009)
    return (x + .5 * bp(white(r, len(x)), 600, 3200, 1) * np.exp(-tline(.35) / .006)) * v


def float_body(r, f=1.0, v=1.0):
    """A pool toy: a fat bounce and the squeal of wet plastic."""
    x = np.zeros(secs(.5))
    add(x, rubber(r, 150 * f, .4, .3, .15, .5), 0, 1)
    q = 620 * f
    add(x, squeak(r, [(0, q), (.05, q * 1.7), (.13, q * 1.2), (.2, q * 1.45)], .2, .1, 1700), .015, .55)
    return x * v


def tug_body(r, f=1.0, v=1.0):
    """A steel hull on fat tyres."""
    x = modes(f * np.array([92, 148, 231, 342, 515, 760]), [.30, .25, .2, .14, .09, .06], [1, .9, .7, .5, .35, .2], .7, .0016)
    return (x + .5 * lp(white(r, len(x)), 1100) * np.exp(-tline(.7) / .012)) * v


def jet_hiccup(r, d, up=1.0):
    t = tline(d)
    f = glide([(0, 620), (d * .25, 1150 * up), (d * .6, 700), (d, 520)], d)
    return (np.sin(phase(f)) + .5 * np.sin(phase(2 * f)) + .3 * np.sin(phase(f * 1.05))) * env([(0, 0), (.02, 1), (d, 0)], d)


BUMP = ((.12, .6), (100, 2300), (0, .05), (.02, .45))


@fx("ram_dart_light", RIV, "You touch a rocket surfboard.", 5, -25, 2, 140, 7, real=BUMP + ("a skateboard kicked",), note="Difference in speed up to 5 m/s")
def _(r, i):
    return dart_body(r, 2 ** ((i * 2 % 5) / 9))


@fx("ram_dart_hit", RIV, "You ram a rocket surfboard: it's knocked aside easily.", 4, -19.5, 2, 200, 6, prio="high",
    real=((.4, 1.2), (150, 2300), (0, .06), (.04, .9), "a skateboard hit by a car"), note="5 to 12 m/s", hits=(0,))
def _(r, i):
    x = np.zeros(secs(.95))
    f = (1, 1.12, .9, 1.2)[i]
    add(x, _thunk(r, .4, 1.25), 0, 1.0)
    add(x, dart_body(r, f), 0, 1.1)
    add(x, dart_body(r, f * 1.3), .11, .4)
    add(x, jet_hiccup(r, .6, f), .03, .28)
    v, p, l = HURT_[i]
    add(x, lp(say(r, v, [(t, q * 1.15) for t, q in p], [(0, 0), (.012, 1), (l * .55, .8), (l, 0)], l, 1.3, .15), 5500, 1), .07, .50)
    return x


@fx("ram_dart_off", RIV, "A rocket surfboard spins off the road, whistling.", 3, -17, 1, 400, 4, prio="high",
    real=((1.4, 2.5), (200, 2300), (0, 1.3), (.05, 2), "a balloon let go, and a landing"), note="12 m/s or more. The landing comes after 1.1 s", hits=(0, 1.1))
def _(r, i):
    d = 2.0
    x = np.zeros(secs(d))
    add(x, _thunk(r, .5, 1.1), 0, 1.4)
    add(x, dart_body(r, (1, 1.1, .9)[i]), 0, 1.5)
    t = tline(1.05)                                                # the jets fly in circles
    turn = np.sin(phase(glide([(0, 3), (1.05, 6.5)], 1.05)))
    f = glide([(0, 700), (.35, (1250, 1400, 1100)[i]), (1.05, 560)], 1.05) * (1 + .13 * turn)
    add(x, (np.sin(phase(f)) + .45 * np.sin(phase(2 * f)) + .3 * np.sin(phase(f * 1.05))) * (.6 + .4 * turn) * env([(0, 0), (.04, 1), (1.05, .5)], 1.05), .04, .34)
    v, p, l = FALL[(i * 3 + 2) % 8]
    add(x, lp(say(r, v, [(a, q * 1.2) for a, q in p], [(0, 0), (.05, 1), (l * .75, .8), (l, 0)], l, 1.3, .15, trill=.3, trill_hz=11), 5500, 1), .12, .62)
    add(x, _thunk(r, .4, 1.4), 1.1, .9)
    add(x, dart_body(r, .85), 1.1, .9)
    add(x, dart_body(r, 1.1), 1.32, .4)
    add(x, dart_body(r, 1.25), 1.46, .2)
    s = svf(pink(r, secs(.5), -.4), glide([(0, 2600), (.5, 900)], .5), 2)[1] * env([(0, 1), (.5, 0)], .5)      # pffff
    add(x, s, 1.2, .35)
    return x


@fx("ram_float_light", RIV, "You touch a flamingo kart: it squeaks.", 5, -25, 2, 140, 7, real=BUMP + ("a pool toy sat on",), note="Difference in speed up to 5 m/s")
def _(r, i):
    return float_body(r, 2 ** ((i * 2 % 5) / 8) * 1.05)


@fx("ram_float_hit", RIV, "You ram a flamingo kart: a big rubbery squeal.", 4, -19.5, 2, 200, 6, prio="high",
    real=((.4, 1.2), (120, 1900), (0, .06), (.04, .9), "a giant pool toy hit by a car"), note="5 to 12 m/s", hits=(0,))
def _(r, i):
    x = np.zeros(secs(1.0))
    f = (1, 1.12, .9, 1.22)[i]
    add(x, _thunk(r, .4, 1.15), 0, 1.0)
    add(x, float_body(r, f * .85), 0, 1.3)
    add(x, float_body(r, f * 1.2), .20, .55)                       # it wobbles back
    q = 520 * f
    add(x, squeak(r, [(0, q), (.1, q * 2.1), (.25, q * 1.3), (.42, q * 1.6)], .42, .1, 1600), .05, .60)
    add(x, _pop(r, 1.0), 0, .35)
    return x


@fx("ram_float_off", RIV, "A flamingo kart flies off the road and loses its air.", 3, -17, 1, 400, 4, prio="high",
    real=((1.8, 3), (130, 1900), (0, 1.4), (.05, 2.4), "a pool toy flying, bouncing and going flat"), note="12 m/s or more. The landing comes after 1.0 s", hits=(0, 1.0))
def _(r, i):
    d = 2.5
    x = np.zeros(secs(d))
    f = (1, 1.12, .9)[i]
    add(x, _thunk(r, .5, 1.0), 0, 1.4)
    add(x, float_body(r, .8 * f), 0, 1.7)
    add(x, squeak(r, [(0, 480 * f), (.2, 1100 * f), (.85, 520 * f)], .85, .12, 1500), .06, .55)
    v, p, l = FALL[(i * 3 + 1) % 8]
    add(x, lp(say(r, v, p, [(0, 0), (.05, 1), (l * .75, .8), (l, 0)], l, 1.25, .15, trill=.3, trill_hz=9), 5000, 1), .14, .50)
    for k, at in enumerate((1.0, 1.28, 1.46, 1.58)):
        add(x, float_body(r, f * (.9 + .15 * k)), at, 1.2 * .55 ** k)
    t = tline(.75)                                                 # ppppffffrrrt
    fr = glide([(0, 190), (.5, 120), (.75, 60)], .75)
    rasp = np.maximum(np.sin(phase(fr * .2)), -.3) * np.tanh(2 * np.sin(phase(fr * 1.6)))
    add(x, (lp(rasp, 1700) + .5 * bp(white(r, len(t)), 700, 3200)) * env([(0, 0), (.04, 1), (.6, .6), (.75, 0)], .75), 1.62, .42)
    return x


@fx("ram_tug_light", RIV, "You touch a shark boat: you feel it more than it does.", 5, -24, 2, 140, 7, real=((.15, .8), (80, 900), (0, .05), (.03, .6), "a boat against a jetty"), note="Difference in speed up to 5 m/s")
def _(r, i):
    return tug_body(r, 2 ** ((i * 2 % 5) / 9))


@fx("ram_tug_hit", RIV, "A shark boat rams you, or you ram it: heavy steel.", 4, -18, 2, 200, 6, prio="high",
    real=((.5, 1.4), (70, 900), (0, .06), (.05, 1), "a tugboat against a harbour wall"), note="5 to 12 m/s", hits=(0,))
def _(r, i):
    x = np.zeros(secs(1.15))
    f = (1, 1.1, .9, 1.18)[i]
    add(x, quake(r, .8, 1.3 * f), 0, .9)
    add(x, tug_body(r, f), 0, 1.4)
    add(x, metal(r, 260 * f, 2100, 10, .16, .4, .0008), .01, .45)
    add(x, bubbles(r, .5, 900 * env([(0, 1), (.5, 0)], .5), .0018, .006), .06, 1.2)                      # the bilge slops over
    add(x, bruiser(r, [(0, "@"), (.22, "m")], [(0, 135), (.05, 160), (.24, 100)], .24), .10, .45)
    return x


@fx("ram_tug_off", RIV, "A shark boat goes over the edge, horn and all.", 3, -15.5, 1, 400, 4, prio="high",
    real=((2, 3.2), (70, 1100), (0, 1.4), (.05, 2.6), "a boat falling off a truck"), note="12 m/s or more. The landing comes after 1.0 s", hits=(0, 1.0))
def _(r, i):
    d = 2.7
    x = np.zeros(secs(d))
    f = (1, 1.1, .9)[i]
    add(x, quake(r, .8, 1.2), 0, 1.3)
    add(x, tug_body(r, f), 0, 1.8)
    h = horns((45, 52), .95, r, (-7, -5, -9)[i])
    add(x, h, .10, .35)
    add(x, bruiser(r, [(0, "w"), (.12, "o"), (.8, "a")], [(0, 130), (.25, 245), (.85, 120)], .85), .12, .60)
    add(x, quake(r, 1.0, 1.0), 1.0, 1.9)
    add(x, tug_body(r, .85 * f), 1.0, 1.9)
    add(x, metal(r, 180, 1900, 16, .3, .8, .001), 1.0, .7)
    add(x, splash(r, 2.6, 1.0, .75, .8, 1), 1.03, .55)
    for k, at in enumerate((1.42, 1.68)):
        add(x, tug_body(r, 1.15 + .1 * k), at, .7 * .6 ** k)
    add(x, metal(r, 1500, 3600, 4, .10, .2), 2.0, .30)             # one paddle
    add(x, metal(r, 1700, 3900, 4, .08, .2), 2.16, .20)
    return x


from effects import HURT as HURT_


# ================================================================ bridges

@fx("bridge_creak", RACE, "A bridge is about to drop: the warning.", 2, -17, 1, 400, 0, prio="high",
    real=((1.4, 2.2), (300, 2300), (0, 1.8), (.03, 1.8), "ropes and planks under load"), note="From the moment it's released until it falls, about 1.6 s. In 3D from 80 m, never below half volume for whoever is under it")
def _(r, i):
    d = 1.75
    x = np.zeros(secs(d))
    q = (1, .86)[i]
    add(x, _thunk(r, .3, 1.5), 0, .8)                              # the bolt slides out
    add(x, metal(r, 900, 3300, 5, .08, .2), 0, .40)
    add(x, creak(r, 1.6, [(0, 34 * q), (.6, 70 * q), (.9, 48 * q), (1.6, 190 * q)], (270 * q, 690 * q, 1300 * q)), .06, 1.3)
    add(x, creak(r, 1.1, [(0, 60), (1.1, 260)], (540 * q, 1250 * q, 2900)), .55, .7)
    for k, at in enumerate((.70, 1.08, 1.32, 1.48, 1.58)):         # ropes give up one by one
        add(x, bp(white(r, secs(.05)), 900, 3800, 1) * np.exp(-tline(.05) / .004), at, .9)
        add(x, modes([330 * 1.12 ** k, 780], [.09, .05], [1, .4], .12, .0004), at, .45)
    return x


@fx("bridge_fall", RACE, "The bridge comes down.", 2, -18, 1, 400, 4,
    real=((.7, 1.3), (150, 1300), (.3, 1.1), (.02, .9), "a big piece of wood falling"), note="0.9 s. Stop it when it lands and play bridge_crash", hits=(0,))
def _(r, i):
    d = 1.0
    x = np.zeros(secs(d))
    add(x, planks(r, .4, 1.1), 0, .9)
    add(x, whoosh(r, .98, 160, (1000, 1200)[i], .88, 1.1, -.9), 0, 2.4)
    add(x, whistle([(0, (760, 860)[i]), (.95, 300)], .95, .1, .01, r) * env([(0, .2), (.9, 1), (.95, 0)], .95), .02, .26)
    for k in range(5):
        add(x, planks(r, .2, r.uniform(1.4, 2.2)), .12 + .16 * k, .22)
    return x


@fx("bridge_crash", RACE, "The bridge lands on the road, and on whoever is below.", 2, -13.5, 1, 400, 0, prio="high",
    real=((2, 3.4), (70, 1100), (0, .1), (.08, 2.6), "a wooden bridge breaking on a road"), note="With at least one racer under it add bridge_flat. Turn the music down by 3 dB for 1 s", hits=(0,))
def _(r, i):
    d = 2.8
    x = np.zeros(secs(d))
    f = (1, 1.3)[i]
    add(x, quake(r, 1.2, .95 * f), 0, 2.0)
    add(x, planks(r, .8, .62 * f), 0, (1.8, .9)[i])
    add(x, planks(r, .8, (.8, 1.7)[i]), (.03, .09)[i], (1.4, 2.2)[i])
    add(x, metal(r, (150, 260)[i], 1700, 14, .3, .8, .0014), .01, (.6, 1.6)[i])
    for k in range(24):                                            # boards rain down
        at = .10 + r.exponential((.30, .50)[i])
        add(x, planks(r, .22, r.uniform(1.2, 3.2)), at, r.uniform(.2, .7) * np.exp(-at / .9))
    add(x, lp(pink(r, secs(1.8), -.8), 900) * env([(0, 0), (.08, 1), (1.8, 0)], 1.8, 1.6), .05, .9)      # dust
    add(x, creak(r, .5, [(0, 90), (.5, 40)]), 1.9, .5)
    add(x, planks(r, .25, 2.4), 2.4, .5)                           # the last board
    return x


@fx("bridge_flat", RACE, "Racers get flattened under a bridge.", 3, -20, 1, 400, 6,
    real=((.5, 1.4), (200, 2100), (0, .7), (.03, 1.1), "a rubber toy under a mattress"), note="0.1 s after bridge_crash")
def _(r, i):
    x = np.zeros(secs(1.15))
    f = (560, 640, 500)[i]
    add(x, squeak(r, [(0, f * 1.5), (.09, f * 2.2), (.28, f * .7)], .28, .15, 1300), 0, 1.0)
    add(x, rubber(r, 130, .3, .1, .14, .5), .02, .7)
    y = say(r, [(0, "u"), (.25, "o"), (.4, "u")], [(0, 300), (.12, 380), (.42, 210)], [(0, 0), (.04, 1), (.3, .7), (.42, 0)], .42, 1.15, .1)
    add(x, lp(y, 1100), .34, .9)
    for k in range(3 + i % 2):
        add(x, vibes((83, 88, 86, 91)[k], .4, .7), .55 + .11 * k, .30)
    return x


# ================================================================ places

@fx("race_overtake", RACE, "You gain a place.", 4, -21, 1, 350, 0,
    real=((.35, 1.1), (450, 2300), (0, .5), (.04, .9), "two notes up and a swish"), note="2D. Several places at once: play it once. Use 4 when you take the lead", per="1 to 3 random, 4 first place")
def _(r, i):
    d = 1.0 if i == 3 else .7
    x = np.zeros(secs(d))
    add(x, whoosh(r, .3, 400, 2000, .6, 1.5, -.6), 0, .8)
    notes = (("a4", "e5"), ("c5", "a5"), ("e5", "a5"), ("a4", "c5", "e5", "a5"))[i]
    for k, m in enumerate(notes):
        add(x, marimba(midi(m), .4), .06 + BEAT / 4 * k, 1.0)
        add(x, vibes(midi(m), .5), .06 + BEAT / 4 * k, .45)
        add(x, modes([float(hz(midi(m))) * 4], [.12], [1], .15, .0001), .06 + BEAT / 4 * k, .22)
    if i == 3:
        add(x, clap(1, 1, 8), .06 + BEAT * .75, .7)
        add(x, tambourine(2), .06 + BEAT * .75, .5)
    return x


@fx("race_overtaken", RACE, "Somebody passes you.", 3, -22, 1, 350, 0,
    real=((.3, .9), (250, 1500), (0, .4), (.04, .8), "two notes down and a rubber sigh"), note="2D. Not more often than every 0.35 s")
def _(r, i):
    x = np.zeros(secs(.65))
    for k, m in enumerate((("e4", "a3"), ("g4", "c4"), ("d4", "a3"))[i]):
        add(x, marimba(midi(m), .45), .02 + .12 * k, 1.2)
        add(x, tuba(midi(m) - 12, .16, .6, .3), .02 + .12 * k, .30)
    f = (520, 580, 470)[i]
    add(x, squeak(r, [(0, f), (.2, f * .55)], .22, .2, 900), .16, .35)
    return x


# ================================================================ the end

@fx("race_final", RACE, "The last meters start.", 1, -16.5, 1, 0, 0, prio="high",
    real=((2, 3.4), (300, 2300), (0, 2.7), (.1, 2.6), "a bell for the last lap"), note="300 m before the finish, on the next bar of music_race (every 1.333 s). race_final_loop starts 2.667 s later")
def _(r, i):
    d = 2.9
    x = np.zeros(secs(d))
    for k in range(6):                                             # the last-lap bell
        f = 1319
        add(x, modes([f, f * 2.0, f * 2.42, f * 3.02], [.5, .28, .2, .1], [1, .5, .4, .3], .6, .0003), BEAT / 2 * k, .75)
    ev = [dict(t=4 * BEAT + BEAT / 2 * k + .002, dur=BEAT / 2, n=(57, 57, 60, 57, 62, 57, 63, 64)[k], v=.8) for k in range(8)]
    g = amp(string(ev, d, soft=.3, seed=9), 1.7)
    add(x, g + .45 * signal.fftconvolve(g, spring(1))[:len(g)], 0, .75)
    for k in range(8):
        add(x, tom([0, 0, 3, 3, 5, 5, 9, 9][k], k, .5 + .06 * k), (4 + k / 2) * BEAT, .8)
    return x


@fx("race_final_loop", RACE, "Drums and claps on top of the race music until the finish.", 1, -21, 1, loop=True, prio="high",
    note="Two bars, 2.667 s, in time with music_race. Give it the same pitch as the music. Stop at the finish line")
def _(r, i):
    d = 8 * BEAT
    x = np.zeros(secs(d))
    for k in range(16):
        add_wrapped(x, tom((0, 0, 5, 0, 0, 5, 0, 7)[k % 8], k, .85 if k % 4 == 0 else .55), k * BEAT / 2, .85)
    for q in (1, 3, 5, 6, 7):
        add_wrapped(x, clap(q, 1, 9), q * BEAT, .9)
    for k in range(16):
        add_wrapped(x, tambourine(k, .8 if k % 2 else .5), k * BEAT / 2, .5)
    for q in (3, 7):                                               # hey!
        for k in range(6):
            f = 230 * 2 ** (k / 5)
            add_wrapped(x, lp(say(r, [(0, "e"), (.16, "e"), (.26, "i")], [(0, f), (.06, f * 1.35), (.26, f)], [(0, 0), (.02, 1), (.16, .8), (.26, 0)], .26, r.uniform(1, 1.35), .15), 3600, 1), q * BEAT + r.uniform(0, .02), .16)
    return x


@fx("race_finish_win", RACE, "You cross the finish line first.", 1, -13.5, 1, 0, 0, prio="high",
    real=((3.5, 6), (250, 1900), (0, 1.6), (.3, 4.5), "a surf band that hits the last chord"), note="Stop music_race in 0.06 s and play it on the line. 4 s later start music_title for the result")
def _(r, i):
    d = 5.4
    x = np.zeros(secs(d))
    b = BEAT
    add(x, crash(1), 0, .7)
    add(x, _thunk(r, .6, 1), 0, 1.0)
    add(x, chord("d", .9, .95, .008, .4), 0, 1.2)
    add(x, chord("e", .9, .95, .008, .4), 2 * b, 1.2)
    add(x, chord("a", 3.4, 1, .012, .7), 4 * b, 1.7)
    add(x, crash(0), 4 * b, .7)
    add(x, _thunk(r, .7, .9), 4 * b, 1.3)
    add(x, lick([(0, "f#4", b), (b, "a4", b / 2), (1.5 * b, "d5", b / 2), (2 * b, "g#4", b), (3 * b, "b4", b / 2), (3.5 * b, "e5", b / 2), (4 * b, "c#5", 1.5 * b, -2), (5.5 * b, "e5", b / 2), (6 * b, "a5", 5 * b, -2)], 4.6, .6), 0, 1.0)
    for q in range(8):
        add(x, snare(q, .5 + .05 * q), (2 + q / 4) * b, .5)
    for k, q in enumerate((5, 6, 6.5, 8, 9, 9.5)):
        add(x, clap(k, 1, 10), q * b, .8)
    for k, m in enumerate(("a5", "c#6", "e6", "a6")):
        add(x, vibes(midi(m), 1.6), (6 + .5 * k) * b, .45)
    return x


@fx("race_finish_lose", RACE, "You cross the finish line, but not first.", 1, -16.5, 1, 0, 0, prio="high",
    real=((3, 5), (180, 1500), (0, 2), (.2, 4), "a tired guitar and a deflating duck"), note="Stop music_race in 0.3 s. No shame in it, so it stays friendly")
def _(r, i):
    d = 4.2
    x = np.zeros(secs(d))
    add(x, chord("dm", 1.0, .7, .02, .4), 0, .9)
    add(x, chord("am", 2.6, .7, .045, .6), 1.30, 1.0)
    add(x, lick([(0, "a4", .28), (.32, "f4", .28), (.64, "g4", .20, 1), (.86, "d4", .30), (1.30, "e4", 1.5, 2)], 3.4, .6, .34, 1.2), 0, 1.0)
    for at, m in ((0, 5), (.64, 2), (1.30, -3)):
        add(x, tom(m, int(at * 9), .7), at, .8)
    add(x, squeak(r, [(0, 640), (.15, 720), (.75, 260)], .80, .3, 1100), 2.05, .55)                     # the duck on the hood sighs
    add(x, plop(r, 330, .12, 1.7), 3.05, .5)
    return x


@fx("race_crowd_loop", RACE, "The surfers at the start and the finish: chatter, clapping, whistling.", 1, -27, 1, loop=True,
    note="In 3D at the start gate and the finish. Heard from 90 m, full at 25 m")
def _(r, i):
    d = 16.0
    x = _crowd(r, d, 20, False, 3.4)
    x = x / np.sqrt(np.mean(x ** 2))
    y = np.zeros(secs(d))
    for k in range(5):                                             # small groups clap in time for a while
        at, n = r.uniform(0, d), r.integers(5, 10)
        for j in range(n):
            add_wrapped(y, lp(clap(j, 1, 6), 4200, 1), at + j * BEAT, r.uniform(.5, .9))
    for k in range(5):                                             # two-finger whistles
        f = r.uniform(1500, 2100)
        w = whistle([(0, f), (.12, f * 1.5), (.2, f * 1.35), (.42, f * 1.7), (.5, f)], .5, .06, .01, r) * env([(0, 0), (.04, 1), (.4, .8), (.5, 0)], .5)
        add_wrapped(y, w, k * d / 5 + r.uniform(0, 2), .20)
    ir = room(rng("grandstand"), .8, 3200, 12)
    return x * .5 + loop_filter(y, lambda z: verb(z, ir, .5)[:len(z)]) * 1.6


@fx("race_crowd_cheer", RACE, "The crowd goes wild: at GO and when anyone wins.", 3, -19, 1, 1500, 4,
    real=((2, 3.8), (500, 2300), (.1, 1.4), (.5, 3.2), "a school class on a beach"), note="In 3D at the start or finish. When you win, play it too: even they are impressed")
def _(r, i):
    d = 3.2
    x = people(r, 3.0, 34, lambda q: min(abs(q.normal(0, .45)), 1.9))
    for k in range(26):
        add(x, clap(k, 1, 5), .25 + 2.0 * r.random(), r.uniform(.2, .5))
    f = (1700, 1850, 1600)[i]
    for k in range(2):
        add(x, whistle([(0, f), (.14, f * 1.55), (.25, f * 1.3), (.5, f * 1.75), (.6, f)], .6, .06, .01, r) * env([(0, 0), (.04, 1), (.5, .8), (.6, 0)], .6), .35 + .8 * k, .55)
    return verb(x, room(rng("grandstand"), .8, 3200, 12), .4)[:secs(d)]


@fx("race_crowd_ooh", RACE, "The crowd goes 'ooooh' at a big hit or a falling bridge near them.", 2, -21, 1, 2500, 4,
    real=((1, 2.2), (300, 1500), (.1, .9), (.2, 1.8), "a school class at a magic show"), note="Only within 90 m of the start or finish")
def _(r, i):
    d = 1.8
    x = np.zeros(secs(d))
    for k in range(22):
        f = r.uniform(210, 430)
        l = r.uniform(.8, 1.15)
        y = say(r, [(0, "o"), (.3, "u"), (l, "u")], [(0, f * .9), (.25, f * 1.25), (l, f * .75)], [(0, 0), (.12, 1), (l * .6, .8), (l, 0)], l, r.uniform(1.1, 1.4), .15)
        add(x, lp(y, 2600, 1), abs(r.normal(0, .09)), r.uniform(.4, 1))
    return verb(x, room(rng("grandstand"), .8, 3200, 12), .4)[:secs(d)]
