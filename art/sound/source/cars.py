"""Engines of the four new cars. An engine is a row of small explosions blown through a pipe: how many, how even, how long the pipe
and what rattles along decides who it is. Every loop holds whole explosions, so it repeats without a seam.

The loops run on the values the game already has: Rpm (0.18 standing, 1.0 flat out), Load and Boost. Table: engines.csv"""
from numba import njit
from effects import *
from effects import _thunk, _pop
from weapons import rubber, whistle
from bosses import quake
from voice import say

TRUCK, BIKE, TOW, ICE = "Car: monster truck", "Car: motorcycle", "Car: tow truck", "Car: ice cream truck"

# explosions per second = base + slope * Rpm. The three loops were made at these Rpm.
RPM = dict(idle=.18, drive=.55, full=1.0)
SPEED = dict(monster_truck=(21, 66), motorcycle=(24, 118), tow_truck=(25, 44), ice_cream_truck=(23, 70))

GEARS = {}                                                         # how many gears you hear, 3 if a car isn't in here. 0: none, the pitch just follows the speed


def fires(car, rpm):
    a, b = SPEED[car]
    return a + b * rpm


@njit(cache=True)
def _pipe(x, length, back, soft):
    """A pipe that is closed at the engine and open at the end: the pressure comes back upside down."""
    n = len(x)
    size = int(length) + 2
    buf = np.zeros(size)
    out = np.empty(n)
    s = 0.0
    k = int(length)
    f = length - k
    for i in range(n):
        a = buf[(i - k) % size]
        b = buf[(i - k - 1) % size]
        s += soft * ((1 - f) * a + f * b - s)
        y = x[i] - back * s
        buf[i % size] = y
        out[i] = y
    return out


def exhaust(r, d, hz_, cyl=(1,), shift=(0,), pipe=2.4, back=.55, tone=1400, hiss=.35, push=1.6, second=None):
    """cyl: how strong each explosion in a row is. shift: how late, in parts of the gap. pipe: metres. tone: how open the muffler is."""
    n = secs(d)
    count = max(len(cyl), int(round(hz_ * d / len(cyl))) * len(cyl))
    p = tline(.03)
    pulse = np.exp(-p / .0022) - .55 * np.exp(-p / .0065)
    x = np.zeros(n)
    noise = np.zeros(n)
    blow = np.exp(-tline(.03) / .006)
    for k in range(count):
        at = (k + .5 + shift[k % len(shift)] + r.normal(0, .012)) * d / count      # none on the loop point
        v = cyl[k % len(cyl)] * r.uniform(.92, 1.08)
        add_wrapped(x, pulse, at, v)
        add_wrapped(noise, blow, at, v)
    x = x + hiss * loop_of(lambda s: bp(white(r, secs(s)), 250, 4200, 1), d, .2) * noise * .5
    y = np.tile(x, 3)                                              # let the pipe fill up, then keep one steady round
    a = _pipe(y, SR * pipe * 2 / 343 / 2, back, .45)
    if second:
        a = a + _pipe(y, SR * second / 343, back, .45)
    a = np.tanh(a * push / (np.sqrt(np.mean(a ** 2)) * 2.2))
    a = hp(lp(a, tone, 2), 32)
    return a[n:2 * n] / np.sqrt(np.mean(a[n:2 * n] ** 2)), count / d


def rattle(r, d, count, make, jitter=.4):
    """Loose things, spread over a loop."""
    x = np.zeros(secs(d))
    for k in range(count):
        add_wrapped(x, make(k), (k + jitter * r.random()) * d / count, r.uniform(.4, 1))
    return x


def whine(d, hz_, wob=0.0, wob_hz=5, shape=(1, .5, .3)):
    """A blower or turbo. Whole cycles, so it loops."""
    t = tline(d)
    f = round(hz_ * d) / d
    ph = TAU * f * t + wob * np.sin(TAU * round(wob_hz * d) / d * t)
    return sum(a * np.sin((k + 1) * ph) for k, a in enumerate(shape))


def lid(r, v=1.0):
    """The hinged lid on an exhaust stack: tink-clap."""
    f = r.uniform(1750, 2150)
    x = modes([f, f * 1.52, f * 2.3, f * .42], [.055, .04, .025, .05], [1, .6, .3, .5], .12, .0002)
    return x * v


def link(r, v=1.0):
    f = r.uniform(2500, 3900)
    return modes([f, f * 1.38, f * .43], [.05, .035, .05], [1, .4, .5], .08, .0001) * v


# ================================================================ how each car sounds at a given Rpm

def monster_truck(r, rpm, d):
    """A lazy V8 with a cam that is much too wild: it gallops when it stands and growls when it runs. Two lids clap on the stacks."""
    lope = (1, .55, .9, .35, 1.1, .7, .45, .85)
    late = (0, .16, -.05, .10, 0, -.14, .12, .02)
    calm = np.clip((rpm - .18) / .6, 0, 1)
    x, f = exhaust(r, d, fires("monster_truck", rpm), tuple(np.array(lope) * (1 - calm) + .85 * calm + .15 * calm * np.array(lope)), tuple(np.array(late) * (1 - .8 * calm)),
                   4.6, .62, 900 + 900 * rpm, .55, 2.6, 2.9)
    x = loop_filter(x, lambda y: hp(y, 45))
    throat = loop_filter(x, lambda y: svf(y, 235 + 110 * rpm, 2.4)[1] + .55 * svf(y, 520 + 190 * rpm, 2.8)[1])
    x = .75 * x + 1.5 * np.tanh(1.4 * throat)
    x += .035 * (.4 + rpm) * whine(d, 7.1 * f, .8, 4)              # blower belt
    n = int(round(f * d / 8)) * (1 if rpm < .4 else 2)
    x += rattle(r, d, n, lambda k: lid(r), .15) * (.42 if rpm < .4 else .30)
    return x


def motorcycle(r, rpm, d):
    """A big V-twin: two explosions close together, then a gap. Short open pipes, so it barks and snarls."""
    f0 = fires("motorcycle", rpm)
    x, f = exhaust(r, d, f0, (1, .82), (0, -.24), 1.05, .58, 2300 + 2600 * rpm, .75, 2.6, .74)
    x = loop_filter(x, lambda y: hp(y, 70))
    x += .05 * (.3 + rpm) * whine(d, 9.3 * f, 1.2, 7, (1, .6, .5))                    # chain and teeth
    crack = rattle(r, d, int(round(f * d / 2)), lambda k: bp(white(r, secs(.02)), 1400, 5200, 1) * np.exp(-tline(.02) / .0018), .03)
    return x + .55 * (.35 + .65 * rpm) * crack


def tow_truck(r, rpm, d):
    """An old six-cylinder diesel: every explosion is also a knock with a hammer. Hooks and chains sing along."""
    x, f = exhaust(r, d, fires("tow_truck", rpm), (1, .86, .94, .8, .97, .88), (0, .03, -.02, .02, 0, -.03), 2.0, .35, 420 + 480 * rpm, .22, 1.4)
    x = loop_filter(x, lambda y: hp(y, 60)) * .55
    knock = np.zeros(secs(d))
    n = int(round(f * d))
    for k in range(n):
        q = (1180, 1420, 1060, 1330, 1250, 1500)[k % 6]
        add_wrapped(knock, modes([q, q * 1.61, q * 2.4], [.026, .018, .012], [1, .7, .45], .04, .00012), (k + .06 + r.normal(0, .015)) * d / n, r.uniform(.6, 1))
    tin = loop_filter(knock, lambda y: svf(y, 540, 1.8)[1])        # the bonnet shakes with it
    x = x + (2.3 - .5 * rpm) * knock + 1.5 * tin
    x += .09 * (.2 + rpm) * whine(d, 23 * f, 1.5, 3, (1, .3))      # turbo
    x += rattle(r, d, int(d * (5 + 14 * rpm)), lambda k: link(r)) * .55
    return x


def ice_cream_truck(r, rpm, d):
    """A cheerful little three-cylinder that would rather be a sewing machine, with a freezer humming and cones that knock."""
    x, f = exhaust(r, d, fires("ice_cream_truck", rpm), (1, .72, .86), (0, .05, -.04), 1.5, .40, 900 + 700 * rpm, .25, 1.2)
    x = loop_filter(x, lambda y: hp(y, 85)) * .8
    n = int(round(f * d / 3))
    for k in range(n):                                             # a leaky gasket: fip, fip, fip
        q = 640 * (1, 1.09, .95, 1.05)[k % 4]
        t = tline(.04)
        add_wrapped(x, np.sin(phase(q * (1 + .5 * t / .04))) * np.exp(-t / .009), (k + .5) * d / n, 1.25)
    x += .10 * whine(d, 100, .3, 2, (1, .7, .4, .3))               # freezer
    x += rattle(r, d, int(d * (3 + 6 * rpm)), lambda k: modes([720 * r.uniform(.9, 1.2), 1180, 1900], [.05, .035, .02], [1, .6, .3], .08, .0008)) * .40      # waffles
    return x


MAKE = dict(monster_truck=monster_truck, motorcycle=motorcycle, tow_truck=tow_truck, ice_cream_truck=ice_cream_truck)
LEVEL = dict(monster_truck=(-29, -25.5, -23.5), motorcycle=(-30, -26, -24), tow_truck=(-29.5, -26, -24), ice_cream_truck=(-31, -27, -25))
WHO = dict(monster_truck=(TRUCK, "Cannonball"), motorcycle=(BIKE, "Scorchfin"), tow_truck=(TOW, "The tow truck"), ice_cream_truck=(ICE, "The ice cream truck"))
SAYS = dict(idle="stands and waits.", drive="drives.", full="goes flat out.")
for _c in MAKE:
    for _i, _s in enumerate(RPM):
        fx(f"{_c}_{_s}_loop", WHO[_c][0], f"{WHO[_c][1]} {SAYS[_s]}", 1, LEVEL[_c][_i], 1, loop=True, prio="high",
           note="How to mix the three: see Engines")(lambda r, i, c=_c, s=_s: MAKE[c](r, RPM[s], 4.0))


# ================================================================ boost

def burner(r, d, lo, hi, flutter=14, depth=.35):
    """A flame that stands in a pipe: low roar with a fast flutter."""
    x = loop_of(lambda s: svf(pink(r, secs(s), -.9), lo, .8)[0] + .6 * bp(pink(r, secs(s), -.4), lo * 1.5, hi, 1), d, .4)
    t = tline(d)
    return x * (1 + depth * np.sin(TAU * round(flutter * d) / d * t) + .5 * depth * np.sin(TAU * round(flutter * 1.61 * d) / d * t + 1))


def whoomp(r, d=.5, f=1.0, v=1.0):
    t = tline(d)
    x = 1.2 * np.sin(phase(f * (62 + 110 * np.exp(-t / .03)))) * ad(d, .006, .24)
    return (x + 1.6 * svf(pink(r, len(t), -.9), 250 + 1500 * np.exp(-t / .07), .8)[0] * ad(d, .012, .32)) * v


@fx("monster_truck_boost_start", TRUCK, "Boost: both lids fly open and fire comes out.", 3, -20, 1, 200, 4, prio="high",
    real=((.5, 1.1), (80, 1100), (0, .3), (.05, .9), "a gas flame catching"))
def _(r, i):
    x = np.zeros(secs(.85))
    add(x, whoomp(r, .7, (1, .9, 1.12)[i], 1.2), .03)
    add(x, lid(r), 0, .8); add(x, lid(r), .035, .8)
    add(x, metal(r, 300, 1700, 7, .10, .3, .001), .01, .45)
    f = glide([(0, 260), (.6, (560, 620, 520)[i])], .6)
    add(x, (np.sin(phase(f)) + .4 * np.sin(2 * phase(f))) * env([(0, 0), (.4, 1), (.6, 0)], .6), .05, .16)
    return x


@fx("monster_truck_boost_loop", TRUCK, "Boost: flames in two stacks, the blower screams, the lids chatter.", 1, -23.5, 1, loop=True, prio="high", note="On top of the engine while boosting. In 0.08 s, out 0.25 s")
def _(r, i):
    d = 3.0
    x = loop_filter(burner(r, d, 330, 1700, 11, .4), lambda y: hp(y, 70)) * 1.2
    x += .10 * whine(d, 612, 2.0, 6, (1, .5, .35))
    return x + rattle(r, d, 33, lambda k: lid(r), .3) * .30


@fx("motorcycle_boost_start", BIKE, "Boost: the twin burners light up, one after the other.", 3, -20, 1, 200, 4, prio="high",
    real=((.4, 1.0), (200, 2300), (0, .3), (.05, .8), "two gas burners catching"))
def _(r, i):
    x = np.zeros(secs(.75))
    add(x, whoomp(r, .45, (1.7, 1.55, 1.85)[i]), 0)
    add(x, whoomp(r, .55, (1.95, 1.8, 2.1)[i]), .07)
    f = glide([(0, 420), (.5, (1500, 1650, 1380)[i])], .5)
    add(x, svf(pink(r, secs(.6), -.4), np.append(f, np.full(secs(.6) - len(f), f[-1])), 4)[1] * env([(0, 0), (.3, 1), (.6, 0)], .6), .03, .9)
    return x


@fx("motorcycle_boost_loop", BIKE, "Boost: twin burners, a tearing jet.", 1, -23.5, 1, loop=True, prio="high", note="On top of the engine while boosting. In 0.05 s, out 0.2 s")
def _(r, i):
    d = 3.0
    a, b = burner(r, d, 520, 3000, 19, .30), burner(r, d, 700, 3400, 23, .30)
    howl = loop_of(lambda s: svf(pink(r, secs(s), -.4), 1480, 11)[1] + .8 * svf(pink(r, secs(s), -.4), 1790, 11)[1], d, .3)
    return loop_filter(a + .8 * b + 1.3 * howl, lambda y: hp(y, 110))


@fx("tow_truck_boost_start", TOW, "Boost: the air brake lets go and the turbo spools up.", 3, -21, 1, 200, 4, prio="high",
    real=((.5, 1.2), (200, 2300), (0, .7), (.05, 1), "a lorry pulling away"))
def _(r, i):
    x = np.zeros(secs(.95))
    add(x, svf(pink(r, secs(.35), -.2), glide([(0, 2300), (.35, 1100)], .35), 1.3)[1] * env([(0, .3), (.02, 1), (.35, 0)], .35, 1.3), 0, .9)
    add(x, _thunk(r, .3, 1.3), .02, .7)
    f = glide([(0, 380), (.75, (1250, 1350, 1160)[i])], .75)
    add(x, (np.sin(phase(f)) + .25 * np.sin(2 * phase(f))) * env([(0, 0), (.6, 1), (.75, 0)], .75), .12, .24)
    for k in range(7): add(x, link(r), .10 + .055 * k + r.uniform(0, .02), .35)
    return x


@fx("tow_truck_boost_loop", TOW, "Boost: turbo whistle, and every chain stands straight out.", 1, -24, 1, loop=True, prio="high", note="On top of the engine while boosting. In 0.1 s, out 0.3 s")
def _(r, i):
    d = 3.0
    x = loop_filter(burner(r, d, 260, 1100, 9, .3), lambda y: hp(y, 90)) * .7
    x += .17 * whine(d, 1240, 2.5, 5, (1, .25)) + .10 * whine(d, 1254, 2.5, 4, (1,))
    return x + rattle(r, d, 60, lambda k: link(r), .6) * .48


@fx("ice_cream_truck_boost_start", ICE, "Boost: somebody leans on the whipped cream.", 3, -21.5, 1, 200, 4, prio="high",
    real=((.4, 1.0), (500, 3000), (0, .5), (.03, .8), "a can of whipped cream"))
def _(r, i):
    x = np.zeros(secs(.75))
    n = secs(.6)
    add(x, svf(foam(r, n, 160, .6, -.2), glide([(0, 1200), (.08, (2500, 2700, 2300)[i]), (.6, 1700)], .6), 1.6)[1] * env([(0, 0), (.03, 1), (.4, .7), (.6, 0)], .6), 0, .9)
    for k, m in enumerate((("g5", "b5", "d6"), ("a5", "d6", "e6"), ("e5", "g5", "b5"))[i]):
        add(x, squeak(r, [(0, float(hz(midi(m))) * .9), (.05, float(hz(midi(m)))), (.12, float(hz(midi(m))))], .13, .1, 1900), .06 + .07 * k, .30)
    return x


@fx("ice_cream_truck_boost_loop", ICE, "Boost: whipped cream at full pressure.", 1, -25, 1, loop=True, prio="high", note="On top of the engine while boosting. In 0.06 s, out 0.25 s")
def _(r, i):
    d = 3.0
    x = loop_of(lambda s: svf(foam(r, secs(s), 220, .55, -.4), 1900, 1.4)[1], d, .3)
    t = tline(d)
    x = x * (1 + .3 * np.sin(TAU * 7 * t))
    x += rattle(r, d, 12, lambda k: plop(r, r.uniform(420, 800), .08, 1.7), .7) * .7
    return x + burner(r, d, 260, 900, 12, .3) * .25


# ================================================================ landings and quirks

LAND = "Instead of the thump from the game's code. Volume 0.25 to 1.0 with the power of the landing"


@fx("monster_truck_land", TRUCK, "Cannonball lands on four fat tires.", 5, -19, 1, 150, 5, prio="high",
    real=((.5, 1.2), (45, 500), (0, .06), (.08, .9), "a lorry dropped from a metre"), note=LAND + ". Then monster_truck_weight")
def _(r, i):
    d = .95
    f = (1, 1.18, .88, 1.32, 1.08)[i]
    x = quake(r, d, 1.05 * f) * 1.2
    add(x, rubber(r, 78 * f, .5, .05, .25, .5), 0, (.9, .5, 1.2, .7, 1.0)[i])
    add(x, bp(white(r, secs(.2)), 250 * f, 1300 * f, 1) * np.exp(-tline(.2) / .03), 0, (.7, 1.1, .5, .9, .6)[i])        # fat rubber on sand
    add(x, boing(r, 92 * f, .5, 8, .35), .03, .28)                 # springs
    add(x, metal(r, 210, 1500, 9, .12, .35, .0014), .02, .40)
    return x


@fx("monster_truck_weight", TRUCK, "The ten-ton weight in the bed slams down after the wheels.", 5, -18.5, 1, 150, 4, prio="high",
    real=((.6, 1.5), (55, 900), (0, .06), (.08, 1.1), "an anvil in a steel box"), note="0.12 s after a small landing, up to 0.28 s after a big one, when the TenTon hits the bed. Same volume as the landing")
def _(r, i):
    d = 1.1
    f = (1, 1.16, .95, 1.28, 1.08)[i]
    x = modes(f * np.array([71, 118, 187, 296, 431, 655, 980]), [.55, .45, .40, .32, .24, .16, .10], [1, .9, .8, .6, .5, .35, .2], d, .0011)
    x += 1.3 * np.sin(phase(f * (46 + 90 * np.exp(-tline(d) / .02)))) * np.exp(-tline(d) / .12)
    x += .5 * lp(white(r, len(x)), 1800) * np.exp(-tline(d) / .008)
    add(x, modes(f * np.array([187, 296, 431]), [.2, .15, .1], [1, .7, .4], .4, .0012), (.13, .10, .16, .09, .19)[i], (.45, .7, .3, .55, .4)[i])       # and once more
    return x


@fx("monster_truck_lid", TRUCK, "The exhaust lids clap: when you let go of the gas, and on bumps.", 6, -28, 2, 90, 8,
    real=((.05, .4), (700, 2900), (0, .15), (.01, .3), "a tin lid"))
def _(r, i):
    x = np.zeros(secs(.4))
    for k, at in enumerate(((0, .05), (0, .09, .14), (0, .035), (0, .07, .11, .14), (0,), (0, .12))[i]):
        add(x, lid(r), at, .85 ** k)
    return verb(x, room(rng("stack"), .15, 3000, 4), .2)


@fx("motorcycle_land", BIKE, "Scorchfin lands: light, hard, and the back wheel skips.", 5, -20.5, 1, 120, 6, prio="high",
    real=((.3, .8), (90, 1300), (0, .05), (.04, .6), "a motorcycle off a kerb"), note=LAND)
def _(r, i):
    d = .55
    f = (1, 1.1, .92, 1.2, 1.05)[i]
    x = np.zeros(secs(d))
    add(x, _thunk(r, .4, 1.25 * f), 0, 1.2)
    add(x, metal(r, 480 * f, 2600, 8, .07, .2, .0007), .004, .45)
    add(x, squeak(r, [(0, 900), (.06, 1300), (.11, 800)], .11, .4, 1700), .09, .25)
    add(x, _thunk(r, .25, 1.7 * f), .11, .5)
    return x


@fx("motorcycle_pop", BIKE, "Pops and bangs in the pipes when you let go of the gas.", 6, -25.5, 2, 120, 8,
    real=((.05, .6), (250, 2100), (0, .3), (.01, .4), "a hot exhaust"), note="After at least 1 s of full gas, now and then. Always when boost ends")
def _(r, i):
    x = np.zeros(secs(.6))
    for k, at in enumerate(((0, .07, .16), (0, .11), (0, .05, .09, .21), (0, .16, .20), (0,), (0, .06, .19, .24))[i]):
        t = tline(.09)
        f = r.uniform(.7, 1.6)
        p = (1.3, .8, 1.9, 1.1, 1.6, .6)[i] * bp(white(r, len(t)), 350, 2600, 1) * np.exp(-t / (.004 + .0015 * i)) + np.sin(phase(f * (150 + 220 * np.exp(-t / .006)))) * np.exp(-t / .020)
        add(x, p, at, r.uniform(.5, 1) * (1 if k else .9))
    return x


@fx("tow_truck_land", TOW, "The tow truck lands, and then its whole toolbox does.", 5, -19.5, 1, 150, 5, prio="high",
    real=((.6, 1.3), (60, 1100), (0, .06), (.08, 1), "a lorry full of tools on a speed bump"), note=LAND)
def _(r, i):
    d = 1.05
    f = (1, 1.12, .9, 1.2, 1.05)[i]
    x = quake(r, d, 1.2 * f)
    add(x, metal(r, 230 * f, 1800, 12, .16, .5, .001), .01, .7)
    for k in range(9):                                             # wrenches
        q = r.uniform(900, 2300)
        add(x, modes([q, q * 1.5, q * 2.2], [.06, .04, .025], [1, .5, .3], .1, .0003), .07 + r.exponential(.13), .4 * .9 ** k)
    for k in range(8): add(x, link(r), .05 + r.exponential(.16), .35)
    return x


@fx("tow_truck_chain", TOW, "Hooks and chains swing in bends and over bumps.", 6, -28, 2, 160, 8,
    real=((.15, .7), (900, 3900), (0, .4), (.01, .6), "a dog chain on a gate"))
def _(r, i):
    x = np.zeros(secs(.75))
    for k in range((5, 8, 4, 10, 6, 7)[i]):
        u = r.random() ** 1.3
        add(x, link(r), .45 * u, r.uniform(.4, 1) * (1 - .7 * u))
    q = r.uniform(700, 950)
    add(x, modes([q, q * 1.6], [.10, .07], [1, .5], .15, .0004), .02, .5)          # the hook
    return x


@fx("tow_truck_winch_loop", TOW, "The winch pulls: while surfers hang on the chain.", 1, -28, 1, loop=True, note="Together with harpoon_drag_loop. Pitch 0.9 with one surfer, 1.2 when the chain is full")
def _(r, i):
    d = 2.0
    x = .30 * whine(d, 176, .8, 9, (1, .7, .55, .4, .25))
    x += .10 * whine(d, 704, 1.6, 9, (1, .4))
    n = 22
    for k in range(n):                                             # the pawl clicks over the teeth
        q = (1500, 1350)[k % 2]
        add_wrapped(x, modes([q, q * 1.6], [.02, .012], [1, .5], .04, .0002), k * d / n, .75)
    return x + rattle(r, d, 12, lambda k: link(r)) * .3


@fx("ice_cream_truck_land", ICE, "The ice cream truck lands: a wobble, and every cone hops.", 5, -20.5, 1, 150, 5, prio="high",
    real=((.5, 1.2), (80, 1300), (0, .06), (.06, .9), "a wedding cake on a trolley"), note=LAND)
def _(r, i):
    d = .95
    f = (1, 1.12, .9, 1.22, 1.05)[i]
    x = np.zeros(secs(d))
    add(x, _thunk(r, .5, 1.1 * f), 0, 1.2)
    for k in range(4):                                             # jelly
        add(x, rubber(r, 120 * f * (1 + .06 * k), .22, .1, .10, .4), .03 + .10 * k, .6 * .62 ** k)
    for k in range(8):                                             # waffle cones drop back into their holders
        q = (620, 700, 780, 880, 980, 1100, 1230, 1380)[k]
        add(x, modes([q, q * 1.55, q * 2.4], [.05, .035, .02], [1, .5, .25], .08, .0008), .16 + .028 * ((k * 5) % 8) + r.uniform(0, .015), .32)
    add(x, plop(r, 360, .10, .6), .42, .4)                         # a scoop
    return x


@fx("surfer_voice_icecream", ICE, "A surfer hears the jingle and drops everything: 'ooh!'", 6, -26, 2, 450, 9,
    real=((.25, .9), (400, 2300), (0, .7), (.02, .8), "a child who hears the ice cream van"), note="When somebody starts to follow. About 1 in 3")
def _(r, i):
    d = (.5, .62, .42, .7, .55, .6)[i]
    f = (400, 450, 480, 380, 520, 430)[i]
    v = ("ou", "ua", "oi", "mo", "uu", "@m")[i]
    up = (1.7, 1.4, 1.5, 1.35, 1.8, 1.25)[i]
    x = say(r, [(0, v[0]), (d * .35, v[1]), (d, v[1])], [(0, f), (d * .45, f * up), (d, f * up * .85)], [(0, 0), (.04, 1), (d * .75, .8), (d, 0)], d, 1.38, .14, .01)
    return lp(x, 5600, 1)


# ================================================================ the jingle

# The score is on the drum of the cone organ in art/ice-cream-truck: (step, pipe), 32 steps, pipe 0 low to 7 high.
# It is the bell tune of pick_car plus an answer. One step is half a beat of the battle music, so a round takes 6 s, four bars.
DRUM = [(0, 3), (1, 1), (2, 2), (3, 5), (4.5, 4), (5.5, 3), (8, 4), (9, 2), (10, 3), (11, 6), (12.5, 5), (13.5, 4), (16, 3), (17, 1), (18, 2), (19, 5),
        (20.5, 7), (21.5, 6), (23, 5), (24, 4), (25, 5), (26, 4), (27, 2), (28.5, 1), (29, 0), (30.5, 3)]
PIPES = (71, 74, 76, 79, 81, 83, 86, 88)                           # B D E G A B D E: fits the battle and the building music
UNDER = (67, 71, 71, 74, 76, 79, 83, 83)                           # second voice


def cone(r, m, dur, v=1.0):
    """A waffle cone as an organ pipe: hollow, with a little puff at the start, and nobody ever tuned it properly."""
    d = dur + .05
    t = tline(d)
    f = float(hz(m)) * 2 ** (r.normal(0, .05) / 12) * (1 - .035 * np.exp(-t / .018)) * (1 + .005 * np.sin(TAU * 6.1 * t))
    ph = phase(f)
    x = np.sin(ph) + .28 * np.sin(3 * ph) + .10 * np.sin(5 * ph) + .10 * np.sin(2 * ph)
    e = np.clip(t / .022, 0, 1) * np.clip((d - t) / .05, 0, 1)
    puff = svf(white(r, len(t)), 2.0 * f, 3)[1] * (np.exp(-t / .020) * .5 + .035)
    return (x * .8 + puff) * e * v


def music_box(m, v=1.0):
    f = float(hz(m)) * 2
    return modes([f, f * 2.76, f * 5.4], [.9, .25, .10], [1, .20, .08], 1.0, .0003) * v


@fx("ice_cream_truck_jingle_loop", ICE, "The jingle that lures surfers. It always plays.", 1, -30, 1, loop=True, prio="high",
    note="72 s, as long as the battle and the building music. Start it together with them, at the same position. Every 6 s the drum has turned once and the tune comes back in other clothes. Louder by 4 dB for 3 s when somebody starts to follow. Organ clip at speed 0.889")
def _(r, i):
    from band import Song, organ, rim, shaker
    s = Song("jingle", 160, 48)
    beat = s.beat

    def line(e):
        q = rng(f"cone{e['id']}")
        k, m, l = e["how"], PIPES[e["pipe"]], e["len"] * beat
        if k == "organ": return cone(q, m, l, .95)
        if k == "two": return np.sum([cone(q, m, l, .85), cone(q, UNDER[e["pipe"]], l, .55)], axis=0)
        if k == "low": return cone(q, m - 12, l, .75)
        if k == "box": return music_box(m, .78)
        if k == "waffle":
            f = float(hz(m - 12))
            return modes([f, f * 1.55, f * 2.4], [.09, .05, .03], [1, .5, .25], .2, .0007) * 1.7
        if k == "duck":
            f = float(hz(m))
            return squeak(q, [(0, f * .92), (.03, f), (max(l * .8, .06), f)], max(l * .8, .06) + .02, .10, 1500) * .75
        return tuba(m - 24, min(l, .28), .8, .3) * .8

    from weapons import tuba
    rounds = ("organ", "box", "waffle", "two", "box", "duck", "box", "organ", "waffle", "box", "tuba", "box")
    ends = [st for st, _ in DRUM[1:]] + [32]
    ev = [dict(b=16 * k + st / 2, pipe=p, how=how, len=min(e - st, 2.2) / 2 * .85) for k, how in enumerate(rounds) for (st, p), e in zip(DRUM, ends)]
    x = s.hits(ev, line)
    oom = []
    for k, how in enumerate(rounds):                               # oom-pah, only when the organ is awake
        if how in ("organ", "two", "duck"):
            for bar, (root, up) in enumerate(((43, 7), (40, 7), (43, 7), (38, 7))):
                oom += [dict(b=16 * k + 4 * bar + q, m=root + (up if q == 2 else 0), on="oom", v=.9) for q in (0, 2)]
                oom += [dict(b=16 * k + 4 * bar + q, on="pah", v=.7) for q in (1, 3)]
    x += s.hits(oom, lambda e: tuba(e["m"], .20, .7, .15) * .38 if e["on"] == "oom" else rim(e["id"], .5) * .35)
    # a scoop hops now and then
    x += s.hits([dict(b=16 * k + 13.6) for k in (2, 5, 8, 10)], lambda e: plop(rng(str(e["id"])), 520, .10, 1.8) * .30)
    y = s.cut(lp(hp(x, 60), 5200, 1))
    return loop_filter(y, lambda z: verb(z, room(rng("van"), .22, 3200, 5), .18)[:len(z)])
