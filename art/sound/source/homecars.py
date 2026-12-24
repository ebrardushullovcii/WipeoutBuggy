"""The five cars that are at home on one map, and not one of them sounds like a car: a cat, a tractor full of popcorn, a grand piano, a suitcase and a flying tea cup.
Same loops, names and rules as in cars.py and newcars.py."""
from effects import *
from effects import _thunk, _pop, _flap
from band import kick, string
from cars import RPM, SPEED, LEVEL, WHO, SAYS, MAKE, LAND, GEARS, fires, exhaust, rattle, whine
from newcars import QUIRK, glass
from voice import say
from weapons import whistle

CAT, CORN, KEYS, CASE, CUP = "Car: snow cat", "Car: popcorn harvester", "Car: runaway piano", "Car: lost luggage", "Car: flying saucer"

SPEED.update(snow_cat=(21, 17), popcorn_harvester=(17, 38), runaway_piano=(1.3, 4.6), lost_luggage=(70, 120), flying_saucer=(90, 130))
LEVEL.update(snow_cat=(-31, -27.5, -26), popcorn_harvester=(-30, -26.5, -25), runaway_piano=(-33, -28.5, -26.5), lost_luggage=(-34, -28.5, -26.5), flying_saucer=(-34, -29.5, -27.5))
WHO.update(snow_cat=(CAT, "The cat"), popcorn_harvester=(CORN, "The harvester"), runaway_piano=(KEYS, "The piano"), lost_luggage=(CASE, "The suitcase"), flying_saucer=(CUP, "The saucer"))
GEARS.update(snow_cat=0, runaway_piano=0, lost_luggage=0, flying_saucer=0)


def meow(r, d, f, v="iau", trill=0.0):
    x = say(r, [(0, "m"), (.12 * d, v[0]), (.45 * d, v[1]), (d, v[2])], [(0, f * .8), (.3 * d, f * 1.45), (.6 * d, f * 1.3), (d, f * .8)], [(0, 0), (.1 * d, .8), (.5 * d, 1), (d, 0)], d, .92, .16, .012, trill=trill, trill_hz=24)
    return lp(peak_eq(x, 1100, 5, 1.4) + .3 * lp(x, 350), 3400, 1)


def keys(n, d, v=.8, soft=.5):
    """One piano string with a felt hammer on it."""
    return string([dict(t=.002, dur=d * .8, n=n, v=v)], d, soft=soft, seed=n, ring=2.2)


def castor(r, f=1.0):
    """A hard little wheel runs over the gap between two tiles."""
    return modes(np.array([410, 760, 1330]) * f * r.uniform(.94, 1.06), [.022, .016, .009], [1, .7, .35], .05, .0006)


# ================================================================ how each car sounds at a given Rpm

def snow_cat(r, rpm, d):
    """It purrs. In, and out, and faster the faster it runs. Below that are four paws the size of a dustbin lid."""
    n = int(round(fires("snow_cat", rpm) * d / 2)) * 2
    x = np.zeros(secs(d))
    breaths = 2 if rpm < .3 else 4
    for k in range(n):
        inward = (k * 2 * breaths // n) % 2 == 0                   # breathing in is a little higher and softer
        q = 1.12 if inward else 1.0
        add_wrapped(x, modes(np.array([88, 176, 300, 470]) * q, [.026, .024, .020, .014], [.7, .9, 1, .8], .06, .0016), k * d / n + r.uniform(0, .004), r.uniform(.75, 1.1) * (.72 if inward else 1))
    air = loop_of(lambda s: bp(pink(r, secs(s), -.8), 260, 1300), d, .3)
    x = x / np.sqrt(np.mean(x ** 2)) + (.25 + .7 * rpm) * air * (1 + .5 * np.sin(TAU * breaths / d * tline(d)))
    if rpm < .3: return x
    for k in range(int(round(d * (2 + 4.5 * rpm)))):               # pat, pat, pat
        add_wrapped(x, lp(_thunk(r, .16, 1.5), 620, 1), (k + .5 * r.uniform(.9, 1.1)) * d / int(round(d * (2 + 4.5 * rpm))), .55)
    return x


def popcorn_harvester(r, rpm, d):
    """Two cylinders from 1952, a reel that goes round and round, and a pan of popcorn that never stops."""
    x, f = exhaust(r, d, fires("popcorn_harvester", rpm), (1, .62), (0, .10), 2.0, .42, 1300 + 1300 * rpm, .4, 1.9, 1.3)
    x = loop_filter(x, lambda y: hp(y, 62))
    x += 1.0 * loop_filter(x, lambda y: svf(y, 420 + 160 * rpm, 2.2)[1])
    slats = int(round(d * (2.5 + 7 * rpm)))
    for k in range(slats): add_wrapped(x, metal(r, 330, 1500, 4, .04, .1, .0009), (k + .5) * d / slats, .34)      # the reel
    return x + rattle(r, d, int(d * (3.5 + 10 * rpm)), lambda k: _pop(r, r.uniform(1.5, 2.6)), .95) * .5


def runaway_piano(r, rpm, d):
    """The strings are the engine: a left hand plays boogie by itself, and the wheels of a stage rumble below."""
    bars = {.18: 1, .55: 2}.get(rpm, 3)                            # bars of eight in four seconds: slow, walking, running
    walk = (36, 40, 43, 45, 46, 45, 43, 40)
    x = np.zeros(secs(d))
    step = d / (bars * 8)
    for k in range(bars * 8):
        up = (0, 5, 7)[(k // 8) % 3] if bars > 1 else 0
        at = k * step + (.12 * step if k % 2 else 0) + .01
        add_wrapped(x, keys(walk[k % 8] + up, .55), at, .9 if k % 2 == 0 else .62)
        if k % 4 == 2 and rpm > .3:
            for m in (60, 64, 67): add_wrapped(x, keys(m + up, .3, .5, .35), at, .30)
    x = x / np.sqrt(np.mean(x ** 2))
    x += (.35 + .6 * rpm) * loop_of(lambda s: bp(pink(r, secs(s), -1), 90, 520), d, .3)
    if rpm < .3: return x
    return x + rattle(r, d, int(d * (3 + 8 * rpm)), lambda k: modes([r.uniform(900, 1500)], [.02], [1], .05, .0005)) * .3            # the pedals


def lost_luggage(r, rpm, d):
    """The sound of every airport at six in the morning: four little wheels on tiles, tuck-tuck, tuck-tuck. Something hums inside."""
    f = round(fires("lost_luggage", rpm) * d) / d
    x = .55 * whine(d, f, .4, 5, (1, .45, .3, .12))
    x = loop_filter(x, lambda y: lp(y, 700 + 500 * rpm))
    x += (.35 + 1.1 * rpm) * loop_of(lambda s: bp(pink(r, secs(s), -.7), 240, 1500), d, .3)
    tiles = int(round(d * (1 if rpm < .3 else 2.5 + 6 * rpm)))
    if rpm > .3:
        for k in range(tiles):
            for late, v in ((0, 1), (.28, .8)): add_wrapped(x, castor(r), (k + .1 + late) * d / tiles, 1.15 * v)
    return x + rattle(r, d, int(d * (2 + 7 * rpm)), lambda k: modes([r.uniform(2400, 3300), r.uniform(3600, 4300)], [.02, .012], [1, .5], .04, .0002)) * .22     # zip


def flying_saucer(r, rpm, d):
    """What flying saucers have sounded like since 1953, only this one has a tea spoon in it."""
    t = tline(d)
    f = round(fires("flying_saucer", rpm) * 2 * d) / d
    slow = round((1.0 + 2.2 * rpm) * d) / d
    ph = TAU * f * t + (f * .055 / slow) * np.sin(TAU * slow * t)
    x = np.sin(ph) + .32 * np.sin(2 * ph) + .16 * np.sin(3 * ph) + .55 * np.sin(ph / 2 * 2 * 1.0 + 1) * np.sin(TAU * round(6 * d) / d * t)
    ph5 = TAU * (round(f * 1.5 * d) / d) * t + (f * .06 / slow) * np.sin(TAU * slow * t + 1.4)
    x += .35 * np.sin(ph5)
    x *= 1 + .22 * np.sin(TAU * round((5 + 5 * rpm) * d) / d * t)
    x += (.12 + .5 * rpm) * loop_of(lambda s: svf(pink(r, secs(s), -.5), 700 + 500 * rpm, 1.4)[1], d, .3)
    for k in range(int(round(d * (.5 + 1.6 * rpm)))): add_wrapped(x, glass(r), r.uniform(0, d), .16)      # the cup on its saucer
    return x


for _c, _f in (("snow_cat", snow_cat), ("popcorn_harvester", popcorn_harvester), ("runaway_piano", runaway_piano), ("lost_luggage", lost_luggage), ("flying_saucer", flying_saucer)):
    MAKE[_c] = _f
    for _i, _s in enumerate(RPM):
        fx(f"{_c}_{_s}_loop", WHO[_c][0], f"{WHO[_c][1]} {SAYS[_s]}", 1, LEVEL[_c][_i], 1, loop=True, prio="high",
           note="How to mix the three: see Engines")(lambda r, i, c=_c, s=_s: MAKE[c](r, RPM[s], 4.0))


# ================================================================ the snow cat

@fx("snow_cat_boost_start", CAT, "Boost: somebody stepped on its tail.", 3, -20.5, 1, 200, 4, prio="high",
    real=((.4, 1.1), (300, 2600), (0, .5), (.05, .9), "a cat that has just seen a cucumber"))
def _(r, i):
    d = (.62, .5, .72)[i]
    x = np.zeros(secs(d + .25))
    add(x, meow(r, d, (430, 520, 370)[i], ("iaa", "eai", "iau")[i], (.15, 0, .3)[i]), 0, 1.0)
    add(x, bp(white(r, secs(.4)), 1500, 4800, 1) * env([(0, 0), (.04, 1), (.4, 0)], .4), .02, .35)               # hsss
    return x


@fx("snow_cat_boost_loop", CAT, "Boost: four paws at full gallop.", 1, -25, 1, loop=True, prio="high", note="On top of the purring while boosting. In 0.06 s, out 0.3 s")
def _(r, i):
    d = 3.0
    x = .8 * loop_of(lambda s: bp(pink(r, secs(s), -.5), 420, 3000), d, .4)
    for k in range(24):
        at = (k // 4 + (0, .16, .42, .58)[k % 4]) * d / 6          # a gallop has a limp in it
        add_wrapped(x, lp(_thunk(r, .14, 1.7), 800, 1), at, .95)
        add_wrapped(x, crunch(r, .07, 500, 900, 3000), at, .5)     # snow, or whatever lies there
    return x


@fx("snow_cat_land", CAT, "The cat lands on its feet. Of course it does.", 5, -20.5, 1, 130, 6, prio="high",
    real=((.3, 1.0), (90, 1400), (0, .12), (.04, .8), "a large cat jumping off a wardrobe"), note=LAND)
def _(r, i):
    x = np.zeros(secs(.95))
    f = (1, 1.13, .9, 1.22, 1.05)[i]
    for k in range(4): add(x, lp(_thunk(r, .3, 1.2 * f), 900, 1), (0, .02, .055, .085)[k], .8)
    add(x, meow(r, (.22, .3, .18, .26, .34)[i], (300, 260, 340, 280, 240)[i] * f, "uoa", (.5, .7, .4, .6, .8)[i]), .08, .5)
    return x


@fx("snow_cat_pop", CAT, "Prrt?", 6, -27.5, 1, 260, 7,
    real=((.1, .6), (250, 2200), (0, .3), (.03, .5), "a cat that wants to know why we're stopping"), note=QUIRK)
def _(r, i):
    d = (.24, .3, .2, .36, .27, .22)[i]
    return meow(r, d, (330, 280, 390, 300, 360, 250)[i], ("uii", "iia", "uei", "uia", "iai", "uuo")[i], (.8, .7, .9, .5, .6, .85)[i])


# ================================================================ the popcorn harvester

@fx("popcorn_harvester_boost_start", CORN, "Boost: the whole pan goes off at once.", 3, -20, 1, 200, 4, prio="high",
    real=((.4, 1.2), (250, 3000), (0, .6), (.04, .9), "popcorn when somebody lifts the lid"))
def _(r, i):
    x = np.zeros(secs(.95))
    add(x, _thunk(r, .35, .9), 0, .8)
    for k in range(26): add(x, _pop(r, r.uniform(1.1, 2.7)), r.exponential((.12, .16, .10)[i]), r.uniform(.4, 1) * .7)
    f = glide([(0, 70), (.5, (170, 150, 190)[i]), (.9, 120)], .9)
    add(x, np.tanh(2 * np.sin(phase(f))) * env([(0, 0), (.1, 1), (.9, 0)], .9), .02, .45)
    return lp(x, 5200, 1)


@fx("popcorn_harvester_boost_loop", CORN, "Boost: it rains popcorn.", 1, -24.5, 1, loop=True, prio="high", note="On top of the engine while boosting. In 0.06 s, out 0.3 s")
def _(r, i):
    d = 3.0
    x = .9 * loop_of(lambda s: svf(pink(r, secs(s), -.6), 640, 1.1)[1], d, .4)
    x += rattle(r, d, 90, lambda k: lp(_pop(r, r.uniform(1.3, 2.7)), 6000, 1), 1.0) * .75
    return x + .16 * whine(d, 150, .8, 5, (1, .7, .5))


@fx("popcorn_harvester_land", CORN, "The harvester lands: a farm shed falls over, and popcorn rains on the roof.", 5, -19.5, 1, 140, 6, prio="high",
    real=((.45, 1.2), (90, 1900), (0, .06), (.05, 1.0), "a trailer full of rakes"), note=LAND)
def _(r, i):
    x = np.zeros(secs(1.05))
    f = (1, 1.12, .9, 1.2, 1.06)[i]
    add(x, _thunk(r, .45, .85 * f), 0, 1.3)
    add(x, metal(r, 210 * f, 1500, 11, .22, .7, .0012), .004, .8)
    for k in range(9): add(x, _pop(r, r.uniform(1.6, 2.8)), .10 + r.exponential(.16), r.uniform(.25, .5))
    return x


@fx("popcorn_harvester_pop", CORN, "Three late ones: pop, pop. Pop.", 6, -26.5, 1, 200, 8,
    real=((.05, .7), (300, 3000), (0, .6), (.01, .6), "the last corn in the pan"), note=QUIRK)
def _(r, i):
    x = np.zeros(secs(.75))
    for k, at in enumerate(((0, .11, .34), (0, .2), (0, .07, .15, .4), (0,), (0, .16, .24), (0, .3))[i]): add(x, _pop(r, r.uniform(1.0, 1.9)), at, .9 ** k)
    return lp(x, 5200, 2)


# ================================================================ the runaway piano

@fx("runaway_piano_boost_start", KEYS, "Boost: one thumb from the lowest key to the highest.", 3, -20.5, 1, 200, 4, prio="high",
    real=((.5, 1.3), (200, 3200), (0, .8), (.1, 1.2), "a glissando"))
def _(r, i):
    x = np.zeros(secs(1.15))
    white_keys = [n for n in range(43, 92) if n % 12 in (0, 2, 4, 5, 7, 9, 11)]
    run = white_keys[(0, 4, 7)[i]:]
    for k, n in enumerate(run): add(x, keys(n, .35, .6, .3), .5 * (k / len(run)) ** .85, .5 + .3 * k / len(run))
    add(x, lp(_thunk(r, .3, 1), 500, 1), 0, .5)
    return x


@fx("runaway_piano_boost_loop", KEYS, "Boost: the left hand gives up and hammers.", 1, -24.5, 1, loop=True, prio="high", note="On top of the boogie while boosting. In 0.06 s, out 0.3 s")
def _(r, i):
    d = 3.0
    x = np.zeros(secs(d))
    for k in range(24):                                            # a tremolo, as in every silent film with a train in it
        for n in ((36, 48), (43, 55))[k % 2]: add_wrapped(x, keys(n + (0, 0, 1, 1)[k // 6], .4, .7, .4), k * d / 24 + .005, .6)
    x = x / np.sqrt(np.mean(x ** 2))
    return x + .7 * loop_of(lambda s: bp(pink(r, secs(s), -.6), 300, 2400), d, .4)


@fx("runaway_piano_land", KEYS, "The piano lands. All 88 keys have something to say about it.", 5, -19, 1, 150, 5, prio="high",
    real=((.6, 1.8), (70, 1800), (0, .06), (.1, 1.6), "a piano that was dropped, in every film ever"), note=LAND)
def _(r, i):
    x = np.zeros(secs(1.5))
    add(x, _thunk(r, .5, (.8, .9, .72, .95, .85)[i]), 0, 1.2)
    root = (31, 33, 29, 34, 30)[i]
    for k, n in enumerate((0, 1, 7, 13, 18, 25, 31)): add(x, keys(root + n, 1.3, .8, .6), .004 * k + .003, .5)
    add(x, modes(np.array([230, 410, 690]) * r.uniform(.9, 1.1), [.09, .06, .04], [1, .7, .4], .2, .001), 0, .5)
    return x


@fx("runaway_piano_pop", KEYS, "A wrong note. She heard it.", 6, -27.5, 1, 260, 7,
    real=((.2, .9), (200, 2600), (0, .3), (.05, .8), "a cat walking over the keys"), note=QUIRK)
def _(r, i):
    x = np.zeros(secs(.7))
    for k, n in enumerate(((59, 60), (66,), (54, 61, 60), (71, 70), (57, 58), (64, 63, 62))[i]): add(x, keys(n, .5, .8, .35), .085 * k, .8)
    return x


# ================================================================ the lost luggage

def zipper(r, d, up=True):
    n = secs(d)
    f = glide([(0, 60), (d, 190)] if up else [(0, 190), (d, 70)], d)
    return lp(bp(white(r, n), 600, 2600, 2) * (np.sin(phase(f)) > .1) * env([(0, .4), (.1 * d, 1), (d, .5)], d) + .5 * svf(white(r, n), f * 12, 3)[1] * (np.sin(phase(f)) > .1), 4200, 2)


@fx("lost_luggage_boost_start", CASE, "Boost: the zip flies open and something pushes from inside.", 3, -21, 1, 200, 4, prio="high",
    real=((.3, 1.0), (500, 3800), (0, .65), (.05, .8), "a suitcase that somebody sat on to close"))
def _(r, i):
    d = (.38, .3, .46)[i]
    x = np.zeros(secs(.95))
    add(x, zipper(r, d), 0, .8)
    add(x, _pop(r, .7), d, .9)
    add(x, whoosh(r, .5, 300, 1900, .3), d - .02, .9)
    add(x, _flap(r, .9, .2), d + .06, .6)
    return x


@fx("lost_luggage_boost_loop", CASE, "Boost: all four wheels wobble, as they always do.", 1, -24.5, 1, loop=True, prio="high", note="On top of the wheels while boosting. In 0.05 s, out 0.3 s")
def _(r, i):
    d = 3.0
    x = 1.0 * loop_of(lambda s: svf(pink(r, secs(s), -.5), 900, 1.2)[1], d, .4)
    for k in range(66): add_wrapped(x, castor(r, (1, 1.25)[k % 2]), (k + .2 * r.random()) * d / 66, .75)
    return x + rattle(r, d, 14, lambda k: _flap(r, 1.2, .1), .8) * .5                                             # a sleeve hangs out


@fx("lost_luggage_land", CASE, "The suitcase lands the way every suitcase lands.", 5, -20, 1, 130, 6, prio="high",
    real=((.35, 1.0), (110, 1700), (0, .06), (.04, .8), "a suitcase coming down the chute"), note=LAND)
def _(r, i):
    x = np.zeros(secs(.9))
    f = (1, 1.13, .9, 1.22, 1.05)[i]
    add(x, _thunk(r, .4, 1.15 * f), 0, 1.3)
    add(x, modes(np.array([170, 330, 520]) * f, [.08, .05, .03], [1, .8, .4], .2, .0012), 0, .8)                    # a hard shell with air in it
    for k in range(6): add(x, castor(r, 1.1), (.05, .13, .20, .26, .31, .35)[k] * r.uniform(.9, 1.2), .95 * .88 ** k)
    add(x, metal(r, 900, 2600, 5, .06, .2, .0004), .05, .3)                                                      # the handle
    return x


@fx("lost_luggage_pop", CASE, "Zzip. Something was looking out.", 6, -28.5, 1, 200, 8,
    real=((.05, .5), (700, 4200), (0, .4), (.005, .4), "a zip"), note=QUIRK)
def _(r, i):
    return zipper(r, (.16, .24, .12, .3, .2, .14)[i], i % 2 == 0)


# ================================================================ the flying saucer

@fx("flying_saucer_boost_start", CUP, "Boost: up, up and a little tea over the edge.", 3, -21, 1, 200, 4, prio="high",
    real=((.4, 1.2), (300, 2800), (0, .7), (.05, 1.0), "a saucer leaving in a film from 1953"))
def _(r, i):
    d = .95
    f = glide([(0, 260), (.12, 220), (.6, (900, 1050, 780)[i]), (d, (1250, 1400, 1100)[i])], d)
    wob = 1 + .05 * np.sin(phase(glide([(0, 6), (d, 17)], d)))
    x = (np.sin(phase(f * wob)) + .35 * np.sin(phase(2 * f * wob))) * env([(0, 0), (.08, .8), (.6, 1), (d, 0)], d)
    add(x, whoosh(r, .8, 400, 2200, .5), .05, .7)
    for k in range(3): add(x, glass(r), .03 + .09 * k, .35)
    add(x, plop(r, 420, .13, 1.7), .2, .5)
    return x


@fx("flying_saucer_boost_loop", CUP, "Boost: the wobble turns into a warble.", 1, -25.5, 1, loop=True, prio="high", note="On top of the hum while boosting. In 0.06 s, out 0.3 s")
def _(r, i):
    d = 3.0
    t = tline(d)
    ph = TAU * 620 * t + (620 * .09 / 9) * np.sin(TAU * 9 * t)
    x = .55 * np.sin(ph) + .2 * np.sin(2 * ph) + .3 * np.sin(TAU * 930 * t + 6 * np.sin(TAU * 9 * t + 1))
    x += 1.0 * loop_of(lambda s: svf(pink(r, secs(s), -.5), 1150, 1.2)[1], d, .4)
    return x + rattle(r, d, 9, lambda k: glass(r), .8) * .35


@fx("flying_saucer_land", CUP, "The best china lands. Nothing broke. Nearly nothing.", 5, -21, 1, 140, 6, prio="high",
    real=((.4, 1.2), (200, 3400), (0, .06), (.05, 1.0), "a tray put down too fast"), note=LAND)
def _(r, i):
    x = np.zeros(secs(1.0))
    f = (1, 1.1, .92, 1.16, 1.04)[i]
    add(x, _thunk(r, .35, 1.1 * f), 0, 1.0)
    for k in range(6): add(x, glass(r), .01 + r.exponential(.07), .5 * r.uniform(.5, 1))
    b = 720 * f                                                    # the saucer rings, and the cup dances on it until it's quiet
    add(x, modes(b * np.array([1, 2.3, 3.9]), [.3, .16, .08], [1, .4, .2], .6, .0005), .01, .5)
    for k in range(9): add(x, glass(r), .18 + .42 * (1 - .8 ** k), .3 * .85 ** k)
    add(x, plop(r, 360, .14, 1.6), .09, .4)
    return x


@fx("flying_saucer_pop", CUP, "The spoon goes once around the cup.", 6, -29, 1, 260, 6,
    real=((.05, .7), (1200, 4200), (0, .5), (.02, .6), "somebody stirring tea"), note=QUIRK)
def _(r, i):
    x = np.zeros(secs(.7))
    for k in range((2, 3, 1, 4, 2, 3)[i]): add(x, glass(r), k * (.10, .08, 0, .07, .16, .12)[i], .85 ** k)
    return x
