"""The five newest cars, and only one of them has a normal engine: a lawnmower, a bumper car, a swan with pedals, a dragster and a limousine.
Same loops, names and rules as in cars.py. Their tricks have sounds of their own here too, wherever the trick makes a noise nothing else in the game makes."""
from effects import *
from effects import _thunk, _pop, _flap
from band import kick, string
from bosses import quake
from cars import RPM, SPEED, LEVEL, WHO, SAYS, MAKE, LAND, GEARS, fires, exhaust, rattle, whine, burner, whoomp
from drivers import shutter
from enemies import honk, cloth
from newcomers import raspberry
from racing import people
from weapons import rubber

MOW, BUMP, SWAN, DRAG, LIMO = "Car: lawnmower", "Car: bumper car", "Car: swan boat", "Car: dragster", "Car: stretch limo"
QUIRK = "Whenever you let go of the gas"

# Without a gearbox the pitch climbs with the speed and never drops back: electricity, legs, and an automatic too polite to be noticed.
SPEED.update(lawnmower=(15, 42), bumper_car=(60, 95), swan_boat=(9, 17), dragster=(15, 62), stretch_limo=(58, 52))
LEVEL.update(lawnmower=(-30, -26.5, -24.5), bumper_car=(-32, -27.5, -25.5), swan_boat=(-34, -28, -26), dragster=(-26.5, -24, -22.5), stretch_limo=(-33.5, -30, -28.5))
WHO.update(lawnmower=(MOW, "The lawnmower"), bumper_car=(BUMP, "The bumper car"), swan_boat=(SWAN, "The swan"), dragster=(DRAG, "The dragster"), stretch_limo=(LIMO, "The limousine"))
GEARS.update(bumper_car=0, swan_boat=0, stretch_limo=0)


def spark(r, v=1.0):
    """The pole licks the ceiling net that isn't there: a dry little crack."""
    d = r.uniform(.012, .035)
    n = secs(d)
    return bp(white(r, n) * (r.random(n) < .25), 1100, 5200, 1) * np.exp(-tline(d) / (d * .35)) * 3.2 * v


def pedal(r, up, v=1.0, f=1.0):
    """Rust on rust, once per push. The left one says ee, the right one says oo."""
    q = (560, 820)[up] * f
    l = (.24, .19)[up]
    return squeak(r, [(0, q), (l * .4, q * (1.28, 1.42)[up]), (l, q * 1.04)], l, .06, (1150, 1700)[up], .3) * v


def glass(r, v=1.0):
    """Two good glasses touch."""
    f = r.uniform(1500, 2500)
    return modes([f, f * 2.32, f * 1.013, f * 4.1], [.30, .14, .26, .06], [1, .35, .7, .12], .4, .0002) * v


# ================================================================ how each car sounds at a given Rpm

def lawnmower(r, rpm, d):
    """One small cylinder that takes itself very seriously, bolted to a tin roof with three knives humming under it."""
    x, f = exhaust(r, d, fires("lawnmower", rpm), (1, .8, .95, .86), (0, .03, -.03, .02), .62, .52, 1900 + 900 * rpm, .5, 1.9)
    x = loop_filter(x, lambda y: hp(y, 95))
    tin = loop_filter(x, lambda y: svf(y, 410, 3.0)[1] + .8 * svf(y, 930, 4.0)[1])
    x = .7 * x + 1.0 * tin
    blades = loop_of(lambda s: svf(pink(r, secs(s), -.6), 620 + 520 * rpm, 1.6)[1], d, .4)
    chop = round(3 * f * d) / d                                    # three knives
    x += (.35 + .5 * rpm) * blades * (1 + .75 * np.sin(TAU * chop * tline(d))) + .07 * (.4 + rpm) * whine(d, chop * 3, .6, 3, (1, .4))
    x += rattle(r, d, int(d * (9 + 22 * rpm)), lambda k: modes(np.array([1, 1.7, 2.6]) * r.uniform(820, 1500), [.03, .02, .012], [1, .5, .3], .05, .0002)) * .45
    if rpm > .3: return x
    for at in (1.3, 3.1): add_wrapped(x, boing(r, 300, .35, 11, .2), at, .16)                        # the gnome on his spring
    return x


def bumper_car(r, rpm, d):
    """No engine at all: a fat transformer hums, the motor sings, and the pole crackles overhead."""
    f = round(fires("bumper_car", rpm) * d) / d
    t = tline(d)
    x = np.tanh(1.6 * sum(np.sin(TAU * f * k * t + k) / k ** .9 for k in (1, 2, 3, 4, 6)))
    x = loop_filter(x, lambda y: lp(y, 520 + 500 * rpm))
    x += .16 * (.2 + rpm) * whine(d, 6 * f, .5, 6, (1, .35, .2)) + .05 * rpm * whine(d, 13 * f, .8, 5, (1, .2))
    x *= 1 + .16 * np.sin(TAU * round(8 * d) / d * t)              # brushes
    x += (.25 + .9 * rpm) * .55 * loop_of(lambda s: bp(pink(r, secs(s), -1), 130, 700), d, .3)       # hard little wheels
    for _ in range(int(d * (2.2 + 3.5 * rpm))):                    # crackles come in bunches
        at = r.uniform(0, d)
        for _ in range(r.integers(2, 7)): add_wrapped(x, spark(r), at + r.exponential(.045), r.uniform(.4, 1) * .75)
    return x


def swan_boat(r, rpm, d):
    """Two people pedal. That is the whole engine: squeak, squeak, splash, and four castors that were made for a tea trolley."""
    calm = rpm < .3                                                # standing still they only rock, and one foot slips now and then
    turns = 1 if calm else int(round(d * (.45 + 1.5 * rpm)))       # whole turns of the pedals
    x = np.zeros(secs(d))
    step = d / turns / 2
    sw = np.zeros(secs(d))
    for k in range(2 * turns):
        at = (k + .3) * step + r.normal(0, .012)
        add_wrapped(x, pedal(r, k % 2, r.uniform(.8, 1.05), 1 + .12 * rpm), at, .4 if calm else .65)
        add_wrapped(x, modes([310, 540], [.04, .03], [1, .5], .08, .0012), at + .02, .25 if calm else .5)             # and the crank knocks
        n = 1.5 if calm else min(step * 1.5, .55)
        add_wrapped(sw, np.sin(np.pi * tline(n) / n) ** 2, at + .05, 1.0)
        for _ in range(2 if calm else 1): add_wrapped(x, plop(r, r.uniform(280, 520), .13, 1.8), at + r.uniform(.05, 1.4 if calm else .16), .4)
    x += (.5 + .5 * rpm) * .85 * loop_of(lambda s: bp(foam(r, secs(s), 110, .7, -.7), 280, 2600), d, .4) * (.18 + np.minimum(sw, 1.2))     # the water she carries around
    x += rattle(r, d, 0 if calm else int(d * (5 + 26 * rpm)), lambda k: modes([r.uniform(1500, 2100)], [.012], [1], .03, .0002)) * .28                     # chain
    return x if calm else x + .8 * rpm * loop_of(lambda s: bp(pink(r, secs(s), -.9), 160, 800), d, .3)


def dragster(r, rpm, d):
    """Eight cylinders, eight open pipes, no two of them agree. Standing still it shakes so hard that the sunglasses slide off."""
    lope = np.array((1, .32, .85, .55, 1.15, .22, .95, .48))
    late = np.array((0, .22, -.10, .14, .02, -.24, .17, -.04))
    calm = np.clip((rpm - .18) / .75, 0, 1)
    x, f = exhaust(r, d, fires("dragster", rpm), tuple(lope * (1 - .75 * calm) + .7 * calm), tuple(late * (1 - .7 * calm)), 1.45, .66, 1500 + 2100 * rpm, .8, 3.2, 1.05)
    x = loop_filter(x, lambda y: hp(y, 42))
    chest = loop_filter(x, lambda y: svf(y, 105 + 60 * rpm, 1.8)[1] + .7 * svf(y, 390 + 260 * rpm, 2.4)[1])
    x = .65 * x + 1.35 * np.tanh(1.5 * chest)
    x += .055 * (.15 + rpm) * whine(d, 11.3 * f, 1.1, 5, (1, .5, .3))                                # the blower on top
    n = max(2, int(round(f * d / 8)))
    for k in range(n):                                             # the whole car jumps once per round of eight
        add_wrapped(x, metal(r, 380, 1900, 5, .05, .12, .0006), (k + .52) * d / n, .5 * (1 - .6 * calm))
    crack = rattle(r, d, int(round(f * d / 4)), lambda k: bp(white(r, secs(.02)), 1000, 4600, 1) * np.exp(-tline(.02) / .0022), .5)
    return x + .55 * (.5 + .5 * rpm) * crack


def stretch_limo(r, rpm, d):
    """Twelve cylinders behind velvet. What you really hear is the party in the back, through a closed window."""
    x, f = exhaust(r, d, fires("stretch_limo", rpm), (1, .95, .98, .94, .99, .96), (0,), 3.2, .25, 260 + 190 * rpm, .10, .8)
    x = loop_filter(x, lambda y: hp(y, 55))
    x += .03 * whine(d, 4 * f, .3, 2, (1, .3))
    bar = np.zeros(secs(d))
    for k in range(8):                                             # eight beats, a kick on each, and the bass that belongs to them
        add_wrapped(bar, kick(k), k * d / 8 + .02, .85)
        m = (40, 40, 43, 40, 45, 40, 43, 38)[k]
        for u, on in ((.25, 1), (.375, k % 2)):
            if on: add_wrapped(bar, string([dict(t=.002, dur=.20, n=m, v=.8)], .26, soft=.6, seed=m), k * d / 8 + u * d / 4 + .02, .55)
    bar = loop_filter(bar, lambda y: lp(y, 330, 2))
    x += (.95 - .35 * rpm) * bar / np.sqrt(np.mean(bar ** 2)) * .8
    talk = np.zeros(secs(d))
    for k in range(3): add_wrapped(talk, people(r, .9, 2, lambda q: q.uniform(0, .3), .55, .9), (k + r.uniform(.1, .7)) * d / 3, .5)
    x += .85 * loop_filter(talk, lambda y: lp(y, 800, 2))
    for k in range(3): add_wrapped(x, lp(glass(r), 3200, 1), (k + r.uniform(.2, .8)) * d / 3, .24)
    return x


for _c, _f in (("lawnmower", lawnmower), ("bumper_car", bumper_car), ("swan_boat", swan_boat), ("dragster", dragster), ("stretch_limo", stretch_limo)):
    MAKE[_c] = _f
    for _i, _s in enumerate(RPM):
        fx(f"{_c}_{_s}_loop", WHO[_c][0], f"{WHO[_c][1]} {SAYS[_s]}", 1, LEVEL[_c][_i], 1, loop=True, prio="high",
           note="How to mix the three: see Engines")(lambda r, i, c=_c, s=_s: MAKE[c](r, RPM[s], 4.0))


# ================================================================ the lawnmower

@fx("lawnmower_boost_start", MOW, "Boost: somebody pulls the cord, twice, and all three knives wake up.", 3, -20.5, 1, 200, 4, prio="high",
    real=((.6, 1.2), (250, 2500), (.02, .9), (.05, 1), "a petrol lawnmower being started"))
def _(r, i):
    d = 1.0
    x = np.zeros(secs(d))
    for k, at in enumerate((0, .15)):                              # rrrip
        n = secs(.12)
        add(x, bp(white(r, n), 700, 3000, 1) * (np.sin(phase(glide([(0, 55), (.12, 130)], .12))) > 0) * env([(0, .3), (.05, 1), (.12, 0)], .12), at, .7)
        add(x, _pop(r, (.7, .6, .8)[i]), at + .11, .7)
    f = glide([(0, 60), (.6, (330, 370, 300)[i])], .7)
    add(x, (np.sign(np.sin(phase(f))) * .3 + np.sin(phase(f * 2)) * .4 + .8 * svf(pink(r, secs(.7), -.5), f * 3.5, 2)[1]) * env([(0, 0), (.45, 1), (.7, 0)], .7), .27, .55)
    return lp(x, 5200, 1)


@fx("lawnmower_boost_loop", MOW, "Boost: the knives turn into a leaf blower.", 1, -24, 1, loop=True, prio="high", note="On top of the engine while boosting. In 0.06 s, out 0.3 s")
def _(r, i):
    d = 3.0
    t = tline(d)
    x = loop_of(lambda s: svf(pink(r, secs(s), -.5), 980, 1.6)[1] + .4 * bp(pink(r, secs(s), -.5), 300, 2600), d, .4) * (1 + .5 * np.sin(TAU * 39 * t))
    x += .13 * whine(d, 412, 2.2, 5, (1, .6, .35))
    return x + rattle(r, d, 46, lambda k: bp(white(r, secs(.03)), 900, 3200) * np.exp(-tline(.03) / .007), .8) * .55         # grass


@fx("lawnmower_land", MOW, "The mower lands: a tin roof, three knives and a gnome on a spring.", 5, -20, 1, 130, 6, prio="high",
    real=((.45, 1.1), (120, 1700), (0, .06), (.04, .9), "a wheelbarrow full of tools off a kerb"), note=LAND)
def _(r, i):
    x = np.zeros(secs(.95))
    f = (1, 1.13, .9, 1.22, 1.05)[i]
    add(x, _thunk(r, .4, 1.3 * f), 0, 1.2)
    add(x, metal(r, 260 * f, 1900, 10, .24, .7, .001), .004, .85)
    add(x, boing(r, 285 * f, (.65, .58, .7, .55, .6)[i], (9, 12, 8, 13, 10)[i], .3), .06, .34)
    for k in range(4): add(x, modes(np.array([1, 1.6, 2.4]) * r.uniform(1300, 2100), [.05, .03, .02], [1, .5, .3], .08, .0003), .05 + r.exponential(.1), .35)
    return x


@fx("lawnmower_pop", MOW, "The engine coughs, and thinks about giving up.", 6, -26.5, 1, 200, 8,
    real=((.1, .8), (200, 2200), (0, .5), (.02, .6), "an old mower running out of petrol"), note=QUIRK)
def _(r, i):
    x = np.zeros(secs(.8))
    for k, at in enumerate(((0, .13, .31), (0, .19), (0, .10, .20, .42), (0, .24, .36), (0,), (0, .08, .30, .55))[i]):
        q = (1, .85, 1.15, .75, .95, 1.1)[i] * (1 - .08 * k)
        t = tline(.11)
        add(x, np.sin(phase(q * (125 + 240 * np.exp(-t / .008)))) * np.exp(-t / .024) + .8 * bp(white(r, len(t)), 500 * q, 2300 * q, 1) * np.exp(-t / .012), at, .85 ** k)
        add(x, modes([q * 940, q * 1610], [.05, .03], [1, .5], .08, .0004), at + .004, .3)
    return x


@fx("mower_blades", MOW, "Fresh cut: the mower goes down on its knees and the knives speed up.", 2, -20, 1, 500, 3, prio="high",
    real=((1.0, 1.9), (300, 2600), (.1, 1.3), (.1, 1.2), "a mower driving into tall grass"), note="The moment the trick starts")
def _(r, i):
    d = 1.6
    t = tline(d)
    f = glide([(0, 90), (.45, (300, 330)[i]), (d, (255, 280)[i])], d)
    x = svf(pink(r, len(t), -.5), f * 3.4, 1.8)[1] * (1 + .8 * np.sin(phase(f / 6))) + .20 * np.sin(phase(f * 2)) + .10 * np.sin(phase(f * 4))
    x *= env([(0, 0), (.12, .7), (.45, 1), (1.0, .8), (d, 0)], d)
    add(x, metal(r, 420, 2100, 7, .09, .25, .0008), 0, .45)
    return x + crunch(r, d, 260 * np.clip(t / .3, 0, 1) * np.clip((d - t) / .6, 0, 1), 900, 3300) * .55


@fx("mower_burp", MOW, "The grass bag has eaten too many surfers.", 3, -20, 1, 400, 5, prio="high",
    real=((.4, 1.1), (100, 1300), (0, .6), (.05, .9), "somebody who ate too fast"), note="When the bag is full and empties itself")
def _(r, i):
    d = (.62, .8, .5)[i]
    q = (118, 98, 140)[i]
    x = np.zeros(secs(d + .25))
    y = say(r, [(0, "o"), (d * .3, "a"), (d, "o")], [(0, q * .85), (d * .35, q * 1.25), (d, q * .7)], [(0, 0), (.02, 1), (d * .7, .9), (d, 0)], d, .82, .12, .05, trill=.65, trill_hz=(31, 27, 35)[i])
    add(x, y, 0, 1.0)
    add(x, _flap(r, .8, .2), d - .06, .5)                          # the bag falls back
    add(x, plop(r, 300, .12, 1.6), d + .03, .3)
    return lp(x, 3600, 1)


# ================================================================ the bumper car

@fx("bumper_car_boost_start", BUMP, "Boost: too much electricity.", 3, -20.5, 1, 200, 4, prio="high",
    real=((.4, 1.1), (300, 2800), (0, .7), (.04, .9), "a tram pulling away under a wet wire"))
def _(r, i):
    d = .85
    x = np.zeros(secs(d))
    for k in range(16): add(x, spark(r), r.exponential(.11), r.uniform(.5, 1.2))
    add(x, _thunk(r, .25, 1.8), 0, .6)
    f = glide([(0, 110), (.65, (620, 700, 560)[i])], .8)
    add(x, (np.tanh(2 * np.sin(phase(f))) + .4 * np.sin(phase(f * 3))) * env([(0, 0), (.08, .6), (.6, 1), (.8, 0)], .8), .02, .42)
    return lp(x, 5000, 1)


@fx("bumper_car_boost_loop", BUMP, "Boost: a blue arc stands on the pole.", 1, -24.5, 1, loop=True, prio="high", note="On top of the hum while boosting. In 0.04 s, out 0.2 s")
def _(r, i):
    d = 3.0
    t = tline(d)
    buzz = np.maximum(np.sin(TAU * 100 * t), 0) ** 3               # an arc dies and is born again a hundred times a second
    x = loop_of(lambda s: bp(white(r, secs(s)), 700, 3000, 1), d, .3) * buzz * 1.3 + .5 * np.tanh(2.5 * np.sin(TAU * 100 * t))
    x = loop_filter(x, lambda y: hp(lp(y, 3800, 1), 90))
    x += .22 * whine(d, 690, 2.0, 7, (1, .4, .25))
    return x + rattle(r, d, 26, lambda k: spark(r), 1.0) * .7


def _ring(r, f, d=.6, v=1.0):
    """The fat rubber ring takes the blow and gives it straight back."""
    x = np.zeros(secs(d))
    add(x, rubber(r, 98 * f, .4, .12, .22, .6), 0, 1.3)
    t = tline(d - .04)
    w = 150 * f * (1 + .45 * np.exp(-t / .10) * np.sin(TAU * 13 * t))
    add(x, (np.sin(phase(w)) + .5 * np.sin(2 * phase(w)) + .2 * np.sin(3 * phase(w))) * ad(d - .04, .008, d * .85), .03, .55)
    return x * v


@fx("bumper_car_land", BUMP, "The bumper car lands on its ring and hops once more.", 5, -20, 1, 130, 6, prio="high",
    real=((.45, 1.1), (80, 1100), (0, .06), (.05, .8), "a tractor tire dropped flat"), note=LAND)
def _(r, i):
    x = np.zeros(secs(1.0))
    f = (1, 1.12, .9, 1.2, 1.06)[i]
    add(x, _ring(r, f), 0, 1.1); add(x, _thunk(r, .3, 1.3 * f), 0, .6)
    add(x, _ring(r, f * 1.15, .4), (.30, .26, .33, .24, .29)[i], .4)
    b = 1180 * f                                                   # its little bell can't keep quiet
    add(x, modes([b, b * 2.0, b * 2.96], [.35, .18, .09], [1, .4, .25], .45, .0004), .05, .16)
    return x


@fx("bumper_car_pop", BUMP, "The pole loses the current for a moment: bzzt.", 6, -28, 1, 160, 8,
    real=((.05, .6), (400, 3600), (0, .4), (.01, .5), "a loose plug"), note=QUIRK)
def _(r, i):
    x = np.zeros(secs(.6))
    for at, l in (((0, .07),), ((0, .04), (.09, .10)), ((0, .12),), ((0, .03), (.06, .03), (.15, .08)), ((0, .05), (.20, .05)), ((0, .16),))[i]:
        t = tline(l)
        b = np.maximum(np.sin(TAU * (100, 120, 90, 110, 130, 100)[i] * t), 0) ** 2
        add(x, bp(white(r, len(t)), 500, 3300, 1) * b * np.exp(-t / (l * .8)) + .35 * np.tanh(3 * np.sin(TAU * 200 * t)) * np.exp(-t / (l * .7)), at)
    for _ in range(3 + i): add(x, spark(r), r.exponential(.10), .5)
    return x


@fx("bumper_boing", BUMP, "The rubber ring hits something and both fly apart: BOING.", 5, -19.5, 2, 90, 6, prio="high",
    real=((.3, .9), (90, 1100), (0, .06), (.05, .7), "a tractor tire against a wall"), note="Every bump, with or without the trick")
def _(r, i):
    f = (1.15, 1.38, .98, 1.6, 1.26)[i]
    x = _ring(r, f, (.55, .5, .62, .45, .55)[i])
    add(x, boing(r, 215 * f, (.42, .34, .5, .3, .46)[i], (12, 17, 9, 21, 14)[i], (.35, .25, .45, .3, .5)[i]), .02, (.6, .4, .75, .5, .9)[i])
    add(x, bp(white(r, secs(.05)), 300, 1700, 1) * np.exp(-tline(.05) / .009), 0, (.9, 1.6, .5, 1.2, .7)[i])
    return x


@fx("bumper_bell", BUMP, "Ding ding: the fairground bell starts the trick.", 2, -19, 1, 400, 2, prio="high",
    real=((.7, 1.9), (700, 3000), (0, .4), (.05, 1.5), "a brass bell on a string"), note="The moment the trick starts. One stroke of it, higher each time, would do for every bump")
def _(r, i):
    x = np.zeros(secs(1.5))
    b = (980, 1050)[i]
    for k, at in enumerate((0, .17)):
        add(x, modes(b * np.array([1, 1.006, 2.02, 2.74, 3.96]), [.9, .8, .5, .3, .15], [1, .6, .5, .35, .15], 1.3, .0003), at, 1 - .1 * k)
        add(x, click(r, 1700), at, .3)
    return x


# ================================================================ the swan

@fx("swan_boat_boost_start", SWAN, "Boost: she honks, stands up in the water and pedals for her life.", 3, -20, 1, 200, 4, prio="high",
    real=((.5, 1.3), (250, 2300), (0, .7), (.05, 1.1), "a swan starting from a lake"))
def _(r, i):
    x = np.zeros(secs(1.0))
    q, l, gap = ((205, .26, .13), (178, .36, .17), (236, .19, .105))[i]
    add(x, honk(r, q, l, 1.0, .8, .10), 0, 1.1)
    add(x, splash(r, (1.6, 2.2, 1.1)[i], .7, .9, .8, 1.2), l * .55, .55)
    for k in range((4, 3, 5)[i]): add(x, _flap(r, 1.0, .12), l - .04 + gap * k, .8); add(x, pedal(r, k % 2, 1, (1.25, 1.1, 1.4)[i]), l - .02 + gap * k, .28)
    return x


@fx("swan_boat_boost_loop", SWAN, "Boost: both wings beat the water, and nobody knew she could do that.", 1, -24.5, 1, loop=True, prio="high", note="On top of the pedals while boosting. In 0.08 s, out 0.3 s")
def _(r, i):
    d = 3.0
    x = loop_of(lambda s: bp(foam(r, secs(s), 130, .7, -.6), 350, 3000), d, .4) * .55
    for k in range(18):
        at = k * d / 18
        add_wrapped(x, _flap(r, 1.2, .14), at, 1.5)
        add_wrapped(x, bp(white(r, secs(.06)), 400, 2600) * np.exp(-tline(.06) / .014), at + .05, 1.0)       # wing on water
        add_wrapped(x, pedal(r, k % 2, 1, 1.3), at + .02, .30)
    return x + bubbles(r, d, 260, .0012, .005)[:secs(d)] * .8


@fx("swan_boat_land", SWAN, "The swan lands like a bathtub: thud, splash, and an insulted squeak.", 5, -19.5, 1, 150, 5, prio="high",
    real=((.5, 1.4), (90, 1600), (0, .12), (.06, 1.1), "a rowing boat dropped into the water"), note=LAND)
def _(r, i):
    x = np.zeros(secs(1.15))
    f = (1, 1.12, .9, 1.2, 1.06)[i]
    add(x, _thunk(r, .45, .95 * f), 0, 1.2)
    add(x, modes(f * np.array([128, 205, 318, 470]), [.28, .2, .13, .08], [1, .8, .5, .3], .5, .002), 0, .8)           # a hollow hull
    add(x, splash(r, (1.8, 1.3, 2.4, 1.1, 1.6)[i], .9, .8, .8, 1.2), .02, .6)
    add(x, pedal(r, i % 2, 1, f), (.22, .30, .18, .26, .34)[i], .30)
    return x


@fx("swan_boat_pop", SWAN, "She says what she thinks of slowing down. Short.", 6, -27, 1, 350, 7,
    real=((.06, .5), (350, 2300), (0, .3), (.02, .4), "a swan that has been fed enough"), note=QUIRK)
def _(r, i):
    x = np.zeros(secs(.5))
    for k, (at, l, q) in enumerate((((0, .11, 235),), ((0, .08, 250), (.13, .12, 215)), ((0, .17, 205),), ((0, .07, 262),), ((0, .10, 222), (.15, .07, 240)), ((0, .14, 245),))[i]):
        add(x, honk(r, q, l, 1.0, .5, .2), at, 1 - .2 * k)
    return verb(lp(x, 3000, 1), room(rng("boat hire"), .18, 2600, 5), .22)[:len(x)]


@fx("swan_honk", SWAN, "Ugly takeoff: one honk, much too deep for her neck.", 3, -18, 1, 500, 3, prio="high",
    real=((.6, 1.4), (200, 1800), (0, .9), (.05, 1.1), "a swan and a ferry at the same time"), note="At takeoff. Once more, softer, when she is down again")
def _(r, i):
    d = (.95, .85, 1.05)[i]
    q = (112, 126, 100)[i]
    x = np.zeros(secs(d + .15))
    n = secs(d)
    f = glide([(0, q * .7), (.07, q * 1.12), (d * .55, q), (d * .7, q * (1.45, 1.6, 1.3)[i]), (d, q * .75)], d) * 2 ** (wobble(r, n, 22, .5) / 12)       # her voice cracks
    ph = phase(f)
    s = np.tanh(3.5 * (np.sin(ph) + .6 * np.sin(2 * ph + .5) - .25)) + .10 * white(r, n)
    y = .8 * svf(s, 330, 2.6)[1] + 1.9 * svf(s, 690, 3.6)[1] + 1.6 * svf(s, 1350, 4)[1] + .8 * svf(s, 2350, 4)[1] + .2 * np.sin(ph)
    add(x, y * env([(0, 0), (.02, 1), (d * .8, .9), (d, 0)], d) * (1 - .3 * (.5 + .5 * np.sin(TAU * 33 * tline(d)))), 0, 1.0)
    return verb(lp(x, 3600), room(rng("beach front"), .5, 2600), .15)


@fx("swan_flap", SWAN, "One beat of two very large wings.", 5, -25, 2, 90, 7,
    real=((.12, .5), (100, 1500), (.02, .3), (.03, .4), "a wet duvet being shaken out"), note="With every beat of the wings in the trick")
def _(r, i):
    f = (1, 1.15, .88, 1.25, 1.06)[i]
    x = np.zeros(secs(.42))
    add(x, _flap(r, 1.1 * f, (.26, .22, .29, .20, .24)[i]), 0, 1.3)
    add(x, cloth(r, .2, 620 * f), .05, .30)
    add(x, bp(white(r, secs(.05)), 300 * f, 1500 * f, 1) * np.exp(-tline(.05) / .010), (.13, .11, .15, .10, .12)[i], (.7, .5, .8, .6, .4)[i])
    return x


# ================================================================ the dragster

@fx("dragster_boost_start", DRAG, "Boost: eight pipes, eight flames, and the front wheels leave the ground.", 3, -18.5, 1, 200, 4, prio="high",
    real=((.6, 1.4), (70, 1500), (0, .5), (.06, 1.2), "a drag race start, from very close"))
def _(r, i):
    d = 1.15
    x = np.zeros(secs(d))
    for k in range(4): add(x, whoomp(r, .5, (1.0, .92, 1.1)[i] * (1 + .12 * k), 1 - .12 * k), .035 * k, .8)
    add(x, quake(r, .8, 1.1), .02, .7)
    f = glide([(0, 300), (.8, (1150, 1250, 1050)[i])], .95)
    add(x, (np.sin(phase(f)) + .4 * np.sin(2 * phase(f))) * env([(0, 0), (.6, 1), (.95, 0)], .95), .05, .20)
    add(x, squeak(r, [(0, 700), (.2, 980), (.5, 820)], .5, .5, 1700), .08, .28)                       # tires
    return x


@fx("dragster_boost_loop", DRAG, "Boost: nitro. The blower screams and the pipes crackle.", 1, -22.5, 1, loop=True, prio="high", note="On top of the engine while boosting. In 0.05 s, out 0.3 s")
def _(r, i):
    d = 3.0
    x = loop_filter(burner(r, d, 300, 2300, 13, .5) + .7 * burner(r, d, 520, 2600, 27, .4), lambda y: hp(y, 65)) * 1.1
    x += .13 * whine(d, 930, 2.6, 6, (1, .55, .3)) + .07 * whine(d, 941, 2.6, 5, (1, .4))
    return x + rattle(r, d, 40, lambda k: bp(white(r, secs(.05)), 350, 2600, 1) * np.exp(-tline(.05) / .006), 1.0) * 1.1


@fx("dragster_land", DRAG, "The dragster lands: two fat tires, then two bicycle wheels.", 5, -19, 1, 150, 5, prio="high",
    real=((.5, 1.4), (55, 1300), (0, .06), (.08, 1.1), "a grand piano and a bicycle off the same truck"), note=LAND)
def _(r, i):
    d = 1.1
    f = (1, 1.14, .9, 1.24, 1.06)[i]
    x = quake(r, d, 1.15 * f) * 1.1
    add(x, rubber(r, 84 * f, .45, .05, .22, .5), 0, .9)
    add(x, metal(r, 240 * f, 1700, 9, .12, .4, .001), .015, .55)
    at = (.17, .21, .14, .19, .24)[i]
    for k in range(9):                                             # spokes
        q = 1500 * f * 2 ** (r.integers(0, 9) / 12)
        add(x, modes([q, q * 2.01], [.16, .06], [1, .25], .22, .0002), at + .014 * k + r.uniform(0, .006), .24)
    b = 2150 * f                                                   # and one bicycle bell
    add(x, modes([b, b * 1.004, b * 2.7], [.4, .35, .1], [1, .7, .2], .5, .0002), at + .03, .16)
    return x


@fx("dragster_pop", DRAG, "Fire shoots out of the pipes: BANG, bababang.", 6, -23, 2, 150, 8,
    real=((.05, 1.0), (120, 1900), (0, .4), (.02, .7), "fireworks in a bucket"), note=QUIRK)
def _(r, i):
    x = np.zeros(secs(.85))
    for k, at in enumerate(((0, .10, .15, .21), (0, .16), (0, .05, .11, .30, .36), (0, .22, .27), (0,), (0, .07, .24, .31, .35, .52))[i]):
        t = tline(.16)
        q = r.uniform(.75, 1.25)
        p = np.sin(phase(q * (72 + 230 * np.exp(-t / .010)))) * np.exp(-t / .040) + (1.1, .7, 1.4, .9, 1.2, .6)[i] * bp(white(r, len(t)), 220 * q, 2100, 1) * np.exp(-t / (.010 + .003 * (i % 3)))
        add(x, np.tanh(1.6 * p), at, (1 if k == 0 else r.uniform(.4, .8)))
    return verb(x, room(rng("strip"), .5, 2200), .15)


@fx("dragster_parasol", DRAG, "Parasol brake: the beach umbrella pops open behind the car, and the tires complain.", 2, -18.5, 1, 500, 3, prio="high",
    real=((.6, 1.5), (150, 2300), (0, .7), (.05, 1.2), "a beach umbrella opening in a storm"), note="The moment the trick starts")
def _(r, i):
    d = 1.25
    x = np.zeros(secs(d))
    f = (1, 1.1)[i]
    add(x, click(r, 1250), 0, .8); add(x, click(r, 1650), .05, .6)
    add(x, _pop(r, .42 * f), .09, 1.6); add(x, _flap(r, .8, .3), .08, 2.0)                            # FLUP
    for k in range(8): add(x, modes([1150 * f * (1 + .05 * k), 2100], [.05, .03], [1, .4], .08, .0003), .10 + .010 * k, .22)          # eight ribs
    add(x, cloth(r, .8, 600), .18, .55)
    t = tline(.75)
    q = glide([(0, 900 * f), (.15, 1120 * f), (.75, 560 * f)], .75)
    add(x, (np.tanh(2 * np.sin(phase(q * 2 ** (wobble(r, len(t), 26, .5) / 12)))) * .5 + svf(white(r, len(t)), q * 1.4, 3)[1]) * env([(0, 0), (.06, 1), (.5, .6), (.75, 0)], .75), .14, .38)
    return lp(x, 6000, 1)


# ================================================================ the limousine

def cork(r, f=1.0):
    t = tline(.12)
    return np.sin(phase(f * (330 + 420 * (t / .12) ** .5))) * np.exp(-t / .018) * 1.2 + .6 * bp(white(r, len(t)), 500, 2600, 1) * np.exp(-t / .006)


def fizz(r, d):
    return bp(foam(r, secs(d), 260, .85, -.2), 1300, 5200, 1)


@fx("stretch_limo_boost_start", LIMO, "Boost: somebody in the back opens the champagne.", 3, -21, 1, 200, 4, prio="high",
    real=((.4, 1.2), (350, 3400), (0, .2), (.02, 1), "a champagne bottle"))
def _(r, i):
    x = np.zeros(secs(1.0))
    f = (1, .9, 1.12)[i]
    add(x, cork(r, f), 0, 1.5)
    add(x, fizz(r, .8) * env([(0, 0), (.04, 1), (.8, 0)], .8, 1.4), .05, .40)
    add(x, lp(people(r, .6, 3, lambda q: q.uniform(0, .08), .75, 1.1), 1900, 1), .10, .40)            # 'wooo', in the back
    add(x, whoomp(r, .5, .8, .5), .02, .6)
    return x


@fx("stretch_limo_boost_loop", LIMO, "Boost: the bottle is used as a rocket. Very discreetly.", 1, -26, 1, loop=True, prio="high", note="On top of the engine while boosting. In 0.1 s, out 0.4 s")
def _(r, i):
    d = 3.0
    x = loop_of(lambda s: fizz(r, s), d, .4) * .5
    x += loop_filter(burner(r, d, 230, 800, 6, .2), lambda y: hp(y, 60)) * .8
    return x + bubbles(r, d, 420, .0009, .003)[:secs(d)] * .7 + .05 * whine(d, 330, .5, 3, (1, .3))


@fx("stretch_limo_land", LIMO, "The limousine lands on cushions. The glasses and the hot tub don't.", 5, -21, 1, 150, 5, prio="high",
    real=((.6, 1.5), (80, 1500), (0, .08), (.06, 1.2), "a sofa with a tray on it"), note=LAND)
def _(r, i):
    x = np.zeros(secs(1.3))
    f = (1, 1.12, .9, 1.2, 1.05)[i]
    add(x, _thunk(r, .5, .85 * f), 0, 1.2)
    add(x, lp(boing(r, 74 * f, .6, 4, .3), 500), .03, .5)
    add(x, bp(white(r, secs(.4)), 300, 1200) * env([(0, 0), (.03, 1), (.4, 0)], .4, 1.5), .04, .30)   # pffff
    for k in range((5, 7, 4, 8, 6)[i]): add(x, glass(r), .06 + r.exponential(.12), .26 * r.uniform(.5, 1))
    add(x, splash(r, .5, .5, .8, .5, 1.4), (.24, .30, .20, .27, .34)[i], .30)
    return x


@fx("stretch_limo_pop", LIMO, "Everything on the bar slides forward: clink.", 6, -29, 1, 250, 6,
    real=((.15, .9), (1100, 4200), (0, .4), (.02, .8), "a tray of glasses in a train"), note=QUIRK)
def _(r, i):
    x = np.zeros(secs(.9))
    for k, at in enumerate(((0, .06), (0,), (0, .05, .16), (0, .11), (0, .04, .09, .21), (0, .18))[i]): add(x, lp(glass(r), 5200, 1), at, .85 ** k)
    return x


@fx("limo_carpet_out", LIMO, "Red carpet: it rolls out, the photographers wake up, and somebody important waves.", 2, -18.5, 1, 800, 2, prio="high",
    real=((1.2, 2.2), (250, 2800), (0, 1.5), (.05, 1.9), "a film premiere"), note="The moment the trick starts")
def _(r, i):
    d = 1.9
    x = np.zeros(secs(d))
    add(x, _thunk(r, .3, 1.1), 0, .6)
    n = .75                                                        # flop flop flop, faster and faster
    at, gap = .02, .13
    while at < n: add(x, _flap(r, 1.1, .10), at, 1.2); add(x, bp(white(r, secs(.04)), 250, 1400, 1) * np.exp(-tline(.04) / .010), at + .05, .7); at += gap; gap *= .88
    for k in range((11, 13)[i]):
        t0 = .30 + 1.2 * r.random() ** .8
        add(x, shutter(r), t0, r.uniform(.5, 1.0) * 1.1)
        if k % 3 == 0:                                             # the flash loads: wheeee
            q = tline(.22); add(x, np.sin(phase(1900 + 2600 * q / .22)) * np.sin(np.pi * q / .22), t0 + .04, .05)
    add(x, people(r, 1.4, 9, lambda q: q.uniform(0, .5), .8, 1.25), .45, .22)
    return x


@fx("limo_carpet_rolls", LIMO, "The carpet rolls itself up, with everybody still on it.", 2, -20, 1, 500, 3, prio="high",
    real=((.7, 1.7), (150, 1700), (.05, 1.2), (.05, 1.3), "a big rug and several people"), note="When the end of the carpet starts to move")
def _(r, i):
    d = 1.4
    x = np.zeros(secs(d))
    at, gap, k = 0, .19, 0
    while at < 1.1:                                                # every turn is heavier than the one before
        w = at / 1.1
        add(x, _flap(r, 1.0 - .35 * w, .17), at, 1.1 + .5 * w)
        add(x, _thunk(r, .2, 1.5 - .5 * w), at + .07, .35 + .4 * w)
        if k % 2: add(x, lp(people(r, .4, 1, lambda q: 0, .9, 1.3), 1500, 1), at + .05, .28)
        at += gap * (1, .93)[i]; gap *= .93; k += 1
    return x + bp(pink(r, secs(d), -.7), 260, 1300) * env([(0, 0), (.1, 1), (1.05, .9), (d, 0)], d) * .28
