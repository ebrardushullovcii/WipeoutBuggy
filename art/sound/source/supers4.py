"""The last two super weapons. Times come from their READMEs and clips, 30 frames a second. Their places in the mix:

  crab bombers    tin propellers, 250 to 600 Hz, spanners at 1.5 to 3 kHz, and very small racing engines
  slip and slide  a coffin full of bottles on ice, 700 Hz to 1.6 kHz, and a sneeze"""
from effects import *
from effects import _thunk, _pop, _flap, _caw
from bosses import quake
from cars import rattle
from loot import coins
from racing import creak
from screens import rev
from weapons import rubber, whistle
from weapons2 import ratchet

S = "Super weapons"


def crab_voice(r, f, d, v="ae"):
    """A crab with a headset. Nobody has ever understood the tower."""
    return lp(say(r, [(0, v[0]), (d * .5, v[1]), (d, v[0])], [(0, f), (d * .4, f * 1.35), (d, f * .95)], [(0, 0), (.012, 1), (d * .7, .8), (d, 0)], d, 1.75, .2, trill=.7, trill_hz=31), 4300)


def prop(r, d, f, wob=6.0):
    """A tin propeller on a rubber band."""
    t = tline(d)
    q = phase(np.broadcast_to(np.asarray(f, float), (len(t),)) * (1 + .02 * np.sin(TAU * wob * t)))
    return np.tanh(2.2 * np.sin(q)) * (.7 + .3 * np.sin(q / 3)) + .35 * np.sin(2 * q)


# ================================================================ Crab bombers

@fx("bomber_tower", S, "Crab bombers: the tower talks to the planes, into a french fry.", 5, -30, 1, 6000, 4,
    real=((.6, 1.5), (600, 2700), (0, 1.2), (.03, 1.3), "an airport announcement"), note="Now and then, with Tower_Idle")
def _(r, i):
    n = (5, 7, 4, 6, 8)[i]
    x = np.zeros(secs(.42 + .105 * n))
    add(x, bp(white(r, secs(.06)), 900, 3000) * env([(0, 0), (.01, 1), (.06, 0)], .06), 0, .5)
    for k, m in enumerate(((79, 76), (83, 79), (76, 83), (81, 76), (79, 86))[i]): add(x, vibes(m, .3), .03 + .10 * k, .35)          # bing bong
    y = np.zeros(secs(.11 * n + .1))
    for k in range(n): add(y, crab_voice(r, 430 * r.uniform(.85, 1.3), .085, ("ae", "ei", "oa", "ua")[k % 4]), .105 * k)
    add(x, np.tanh(2.2 * bp(y, 700, 2600)) * .5, .24, 1.2)
    add(x, bp(white(r, secs(.05)), 900, 3000) * env([(0, 1), (.05, 0)], .05), .26 + .105 * n, .5)                                    # krk
    return x


@fx("bomber_launch", S, "Crab bombers: WAIT turns to GO, and the next plane leaves the drawer.", 5, -27, 1, 500, 5, often=True,
    real=((.6, 1.3), (350, 2500), (.1, .7), (.05, 1.0), "a toy airport"), note="On frame 1 of Tower_Launch. The board turns on frame 6, the plane takes off from 9 to 16", hits=(.17,))
def _(r, i):
    x = np.zeros(secs(1.05))
    f = (1, 1.1, .92, 1.18, 1.04)[i]
    add(x, _flap(r, 1.2, .07), .09, .5)
    add(x, modes([1175 * f, 2350 * f, 3300 * f], [.25, .12, .06], [1, .4, .2], .35, .0002), .17, 1.0); add(x, crab_voice(r, 520 * f, (.12, .20, .08, .16, .25)[i], ("eo", "ao", "io", "ea", "uo")[i]), .19, (.7, 1.1, .5, .9, .3)[i])
    d = .62
    add(x, bp(prop(r, d, glide([(0, 170 * f), (.25, 330 * f), (d, 560 * f)], d), 9), 200, 2600) * env([(0, 0), (.2, 1), (.32, .8), (d, 0)], d), (.20, .24, .18, .28, .22)[i], (.60, .45, .8, .5, .7)[i])
    add(x, metal(r, 700 * f, 2600, 6, .06, .12, .0006), .66, .45)                                            # the drawer shuts
    return x


@fx("bomber_fly_loop", S, "Crab bombers: a seagull with tin propellers, and one fry just out of reach.", 1, -31, 2, loop=True, prio="high", note="In 3D on a bomber, for the two closest. The second one at pitch 1.09. Two flaps per 0.8 s, like Bomber_Fly")
def _(r, i):
    d = 4.8
    t = tline(d)
    f = round(294 * d) / d                                         # D, and it wobbles with the wings
    q = TAU * f * t + 2.2 * np.sin(TAU * 2.5 * t)
    x = .34 * np.tanh(2 * np.sin(q)) * (.7 + .3 * np.sin(TAU * 470 / d * t)) + .16 * np.sin(2 * q + .6) + .10 * np.sin(TAU * round(441.5 * d) / d * t)
    x *= .75 + .25 * np.sin(TAU * 2.5 * t)
    for k in range(12): add_wrapped(x, _flap(r, .75, .13), .4 * k, .55)
    for k, at in enumerate((.35, .62, 1.55, 2.30, 2.52, 2.74, 3.70, 4.30)): add_wrapped(x, _caw(r, (690, 760, 640, 720, 780, 840, 660, 700)[k], .09, .5), at, .42)      # so close
    for at in (1.0, 3.3): add_wrapped(x, crab_voice(r, 470, .14, "ea"), at, .30)
    return x


@fx("bomber_drop", S, "Crab bombers: the feet let go, the gull shoots up, and a mechanic is on his way down.", 7, -26.5, 3, 130, 7, often=True,
    real=((.7, 1.4), (400, 2500), (.15, .8), (.05, 1.1), "a crab without a parachute"), note="On frame 1 of Bomber_Drop, the feet open on frame 8", hits=(.23,))
def _(r, i):
    x = np.zeros(secs(1.15))
    f = 2 ** ((i * 3 % 7) / 9 - .3)
    add(x, _flap(r, .8, .13), .01, .6); add(x, creak(r, .16, [(0, 60), (.16, 110)], (520, 1100, 1900)), .06, .30)
    add(x, metal(r, 620 * f, 2700, 6, .06, .12, .0005), .23, 1.3); add(x, _pop(r, 1.2 * f), .23, .8)
    add(x, _caw(r, 880 * f, .13, .35), .30, .55)                   # ack!
    d = .78
    t = tline(d)
    add(x, whistle([(0, 1650 * f), (d, 620 * f)], d, .06, .02, r) * env([(0, 0), (.08, 1), (d - .05, .8), (d, 0)], d), .30, .42)
    if i % 2: add(x, crab_voice(r, 610 * f, .55, "ie") * env([(0, .3), (.3, 1), (.55, .3)], .55), .38, .40)          # he loves it
    return x


@fx("bomber_land", S, "Crab bombers: he lands, the helmet pops off, four wheels, a whirl of spanners. GO!", 8, -25.5, 3, 180, 6, often=True, prio="high",
    real=((1.2, 1.9), (250, 3000), (0, 1.3), (.03, 1.6), "a pit stop in one second"), note="On frame 1 of Bomb_Land, that is the hit. The helmet flies on frame 3, the spanners whirl from 7 to 31, GO is on frame 34")
def _(r, i):
    x = np.zeros(secs(1.6))
    f = 2 ** ((i * 3 % 8) / 9 - .35)
    add(x, _thunk(r, .35, 1.0 * f), 0, 1.5); add(x, bp(white(r, secs(.09)), 300, 2300, 1) * np.exp(-tline(.09) / .012), 0, 1.4); add(x, quake(r, .4, 1.4 * f), 0, .6)
    add(x, modes(np.array([1050, 1720, 2600]) * f, [.12, .08, .05], [1, .6, .3], .2, .0003), .07, .60)       # the helmet
    for k in range(4):                                             # one gun, four wheels: zzip zzip zzip zzip
        at = .22 + (.19, .17, .205, .18, .195, .165, .185, .2)[i] * k
        add(x, ratchet(r, .12, 9, 1900 * f * 1.06 ** k), at, .75)
        t = tline(.12)
        add(x, np.tanh(2 * np.sin(phase(glide([(0, 230 * f), (.12, 420 * f)], .12)))) * np.sin(np.pi * t / .12) ** .6, at, .20)
        add(x, rubber(r, 240 * f, .12, .1, .04), at + .11, .55)
    m = (71, 74, 76, 67, 79, 69, 74, 71)[i]
    for q, v in ((m, 1), (m + 4, .7)):                             # GO! on a horn as big as the crab
        t = tline(.20)
        add(x, bp(np.tanh(3 * np.sin(phase(np.full(len(t), float(hz(q)))))), 400, 2900) * np.clip(t / .006, 0, 1) * np.clip((.20 - t) / .03, 0, 1), 1.10, .42 * v)
    return x


@fx("bomber_kart", S, "Crab bombers: too fast! A surfer leaves as a racing car.", 8, -27.5, 3, 130, 9, often=True,
    real=((.7, 1.5), (300, 2300), (.05, .7), (.05, 1.3), "a lawnmower with a dream"), note="On GO, with Surfer_Kart. He is gone after 1.5 s")
def _(r, i):
    d = 1.25
    f = 2 ** ((i * 3 % 8) / 10 - .3)
    x = np.zeros(secs(d + .02))
    g1, g2 = (.18, .26, .14, .22, .30, .16, .24, .20)[i], (.50, .62, .44, .70, .58, .52, .66, .40)[i]      # he is not good at changing gears
    p = [(0, 60 * f), (g1, 150 * f), (g1 + .04, 105 * f), (g2, 205 * f), (g2 + .05, 145 * f), (d, 235 * f)]
    y = rev(r, d, p, (1, .7), (260 * f, 520 * f, 900 * f), 2300, .5)[:secs(d)]
    y = y / (np.abs(y).max() + 1e-9)
    add(x, y * env([(0, .4), (.1, 1), (.5, .7), (d, 0)], d, 1.2), 0, 1.0)
    add(x, squeak(r, [(0, 1100 * f), (.16, 1500 * f)], .18, .12, 2100), .01, .35)                            # tyres
    if i % 2 == 0: add(x, lp(say(r, [(0, "w"), (.06, "u"), (.5, "u")], [(0, 260 * f), (.2, 480 * f), (.5, 400 * f)], [(0, 0), (.08, 1), (.5, 0)], .5, 1.25, .2), 3000), .12, .50)
    return x


@fx("bomber_tips", S, "Crab bombers: a gull brings the XP home in a bucket. Tips!", 4, -26, 1, 600, 5, real=((.5, 1.2), (900, 4200), (0, .5), (.03, 1.0), "a tip jar"), note="When a gull with CrabBomber_Tips is over the car")
def _(r, i):
    x = np.zeros(secs(.95))
    f = (1, 1.12, .92, 1.06)[i]
    add(x, modes(np.array([430, 760, 1240]) * f, [.10, .06, .04], [1, .6, .3], .2, .0008), 0, 1.0); add(x, squeak(r, [(0, 900 * f), (.1, 1250 * f)], .11, .25, 1700), .0, .25)
    for k in range(9): add(x, modes(np.array([1, 1.51, 2.27]) * r.uniform(1500, 2300) * f, [.09, .06, .03], [1, .5, .3], .14, .0002), .05 + .045 * k * r.uniform(.8, 1.2), .40)
    for k, m in enumerate(((79, 83), (76, 83), (83, 86), (81, 88))[i]): add(x, vibes(m, .5), .46 + .10 * k, .55)
    return x


@fx("bomber_snack", S, "Crab bombers: a seagull finally gets the fry. Now nobody is steering.", 4, -21, 1, 900, 4, prio="high",
    real=((1.4, 2.6), (300, 2300), (.4, 1.7), (.05, 2.2), "a plane whose autopilot has just been eaten"), note="On frame 1 of Bomber_Snack. The beak snaps shut on frame 16", hits=(.5,))
def _(r, i):
    d = 2.1
    x = np.zeros(secs(d))
    f = (1, 1.1, .92, 1.16)[i]
    add(x, _flap(r, .8, .13), .01, .7); add(x, _caw(r, 620 * f, .10, .5), .05, .5)
    add(x, _caw(r, 700 * f, .20, .3), .20, .40)                    # he stretches
    add(x, modes(np.array([900, 1500, 2350]) * f, [.05, .03, .02], [1, .7, .4], .1, .0002), .495, 3.4); add(x, crunch(r, .10, env([(0, 1500), (.1, 500)], .1), 700, 2600), .51, .7)
    add(x, plop(r, 260 * f, .12, .5), .72, .9)                     # gulp
    add(x, crab_voice(r, 520 * f, .10, "eo"), .88, .7); add(x, crab_voice(r, 400 * f, .14, "oe"), 1.01, .8)      # uh-oh
    n = .95
    add(x, bp(prop(r, n, glide([(0, 330 * f), (.3, 470 * f), (n, 130 * f)], n), 7), 200, 2400) * env([(0, 0), (.15, 1), (n, .3)], n), .92, .50)
    for k in range(3): add(x, _caw(r, 980 * f * .88 ** k, .15, .4), 1.12 + .21 * k, .55 * .85 ** k)
    return x


# ================================================================ Slip and slide

def achoo(r, f, d=.5, v=1.0):
    """The burst of it."""
    x = np.zeros(secs(d))
    b = svf(white(r, secs(d)), glide([(0, 2100), (.1, 1400), (d, 750)], d), 1.4)[1] * env([(0, 0), (.010, 1), (.12, .5), (d, 0)], d, 1.2)
    add(x, b, 0, .9)
    add(x, lp(say(r, [(0, "i"), (.08, "u"), (.2, "u")], [(0, f * 1.8), (.05, f * 2.2), (.2, f * 1.2)], [(0, 0), (.008, 1), (.13, .7), (.2, 0)], .2, 1.12, .4), 3800), 0, .8)
    return x * v


def bottles(r, d, n):
    return rattle(r, d, n, lambda k: modes(np.array([1, 1.62, 2.4]) * r.choice((740, 930, 1180, 1390)), [.030, .02, .012], [1, .5, .25], .05, .0004))


def count(r, vowels, f, d, v=1.0):
    """He's four hundred years old and has seen better runs."""
    x = say(r, vowels, [(0, f), (d * .3, f * 1.45), (d * .7, f * 1.2), (d, f * .8)], [(0, 0), (.04, 1), (d * .8, .8), (d, 0)], d, .92, .14, .02, trill=.35, trill_hz=22, open_q=.55)
    return lp(peak_eq(x, 1000, 5, 1.5), 3500, 1) * v


@fx("slide_freeze", S, "Slip and slide: sunscreen on the road, a sneeze on top, and there's your bob run.", 8, -27, 1, 600, 7, often=True,
    real=((.6, 1.2), (500, 3000), (.2, .6), (.04, 1.0), "a snow cannon with a cold"), note="On frame 1 of IceRun_Freeze, the sneeze is on frame 9. One for each new stretch, not for each tile", hits=(.27,))
def _(r, i):
    x = np.zeros(secs(.95))
    f = 2 ** ((i * 3 % 8) / 10 - .3)
    add(x, squeak(r, [(0, 330 * f), (.05, 250 * f)], .06, .4, 800), .01, .30); add(x, plop(r, 360 * f, .10, .5), .06, .8); add(x, bp(foam(r, secs(.16), 200), 350, 2000) * np.sin(np.pi * tline(.16) / .16), .06, .5)
    add(x, achoo(r, 270 * f, (.42, .30, .50, .36, .46, .28, .40, .33)[i]), .27, (.8, 1.0, 1.0, .9, .85, 1.05, .8, .9)[i])
    for k in range(9): add(x, modes(np.array([1, 1.47]) * r.uniform(1300, 2700) * f, [.06, .03], [1, .4], .1, .0002), .33 + .016 * k + r.uniform(0, .02), .35)      # the walls shoot up
    add(x, modes([523 * f, 1160 * f, 1930 * f], [.10, .07, .04], [1, .6, .3], .2, .0006), .46, (.65, .4, .9, .5, .75, .35, 1.0, .55)[i])          # and stand
    return x


@fx("slide_spin", S, "Slip and slide: nobody can stand on it. A surfer discovers figure skating.", 9, -26.5, 3, 110, 8, often=True,
    real=((.4, 1.0), (500, 2700), (0, .6), (.03, .8), "a first time on ice skates"), note="On frame 1 of Surfer_CamelSpin or Surfer_Slide")
def _(r, i):
    d = .66
    x = np.zeros(secs(d + .08))
    f = 2 ** ((i * 4 % 9) / 11 - .3)
    turn = .5 + .5 * np.sin(phase(glide([(0, 4), (d, 9)], d)))
    add(x, svf(white(r, secs(d)), 1900 * f, 3)[1] * turn ** 2 * env([(0, .6), (.1, 1), (d, 0)], d), 0, .7)       # skrr skrr skrr
    add(x, squeak(r, [(0, 900 * f), (.07, 1350 * f), (.13, 1050 * f)], .14, .15, 1900), 0, .6)
    if i % 3 != 2: add(x, lp(say(r, [(0, "w"), (.06, "o"), (.5, "a")], [(0, 280 * f), (.2, 460 * f), (.5, 350 * f)], [(0, 0), (.06, 1), (.5, 0)], .5, 1.25, .2, trill=.5, trill_hz=9), 3200), .08, .75)
    else: add(x, whistle([(0, 700 * f), (.3, 1200 * f), (.5, 900 * f)], .5, .06, .01, r) * env([(0, 0), (.1, 1), (.5, 0)], .5), .06, .4)
    return x


@fx("slide_bob_loop", S, "Slip and slide: three surfers in a coffin marked JUST BURIED, with bottles rattling behind it.", 1, -27.5, 2, loop=True, prio="high", note="In 3D on the coffin, for the two closest. The second one at pitch 1.1. It leans over every 0.8 s, like Bob_Ride")
def _(r, i):
    d = 4.8
    t = tline(d)
    lean = np.sin(TAU * t / .8)
    x = .85 * loop_of(lambda s: svf(white(r, secs(s)), 1250, 1.6)[1], d, .4) * (.55 + .45 * lean ** 2)
    x += .60 * loop_of(lambda s: bp(pink(r, secs(s), -1.0), 140, 480), d, .4)
    x += 1.0 * bottles(r, d, 62)
    for k in range(12): add_wrapped(x, plank_(r, (1, 1.12)[k % 2]), .4 * k + .08, .55)
    for k, (at, v, h) in enumerate(((.3, "u", 1.0), (1.9, "i", 1.25), (3.4, "a", 1.1))):
        add_wrapped(x, lp(say(r, [(0, "w"), (.08, v), (.7, v)], [(0, 270 * h), (.25, 500 * h), (.7, 430 * h)], [(0, 0), (.1, 1), (.7, 0)], .7, 1.22, .2, trill=.3, trill_hz=7), 3000), at, .40)
    return x


def plank_(r, f):
    return modes(np.array([170, 330, 610]) * f, [.05, .035, .02], [1, .6, .3], .1, .0012)


@fx("slide_bob_start", S, "Slip and slide: a coffin climbs out of the snow like its owner out of bed, and the count gives it a push.", 5, -24, 2, 400, 5,
    real=((.8, 1.6), (200, 2100), (.3, .9), (.05, 1.4), "a crypt with a starting gate"), note="On frame 1 of Bob_Appear, it flops down on frame 15", hits=(.47,))
def _(r, i):
    x = np.zeros(secs(1.3))
    f = (1, 1.12, .9, 1.2, 1.05)[i]
    add(x, creak(r, .42, [(0, 26), (.25, 60), (.42, 90)], (360 * f, 780, 1500)), 0, .40); add(x, crunch(r, .3, env([(0, 500), (.2, 1500), (.3, 300)], .3), 500, 2300), .02, .28)
    add(x, _thunk(r, .35, 1.2 * f), .47, 2.0); add(x, plank_(r, .9 * f), .47, 1.8); add(x, bottles(r, .35, 9)[:secs(.35)] * np.exp(-tline(.35) / .1), .48, 1.2)
    add(x, count(r, [(0, "o"), (.2, "a")], 185 * f, (.20, .24, .18, .26, .22)[i]), .68, .85)                 # hopp!
    add(x, svf(white(r, secs(.4)), glide([(0, 700), (.4, 1700)], .4), 1.8)[1] * env([(0, 0), (.1, 1), (.4, 0)], .4), .86, .55)
    return x


@fx("slide_bob_jump", S, "Slip and slide: over the end of the run. For a moment nobody is sitting on anything.", 5, -24, 2, 400, 5,
    real=((1.0, 1.6), (250, 2100), (.2, 1.1), (.05, 1.4), "three people, one coffin, no plan"), note="On frame 1 of Bob_Jump, it takes off on frame 6 and lands on frame 29", hits=(.93,))
def _(r, i):
    x = np.zeros(secs(1.4))
    f = (1, 1.1, .92, 1.16, 1.04)[i]
    add(x, plank_(r, 1.2 * f), .02, .5); add(x, whoosh(r, .5, 400, 1700, .3, 1.4, -.6), .12, .7)
    for k in range(6): add(x, _flap(r, 1.0, .06), .24 + .10 * k, .5)
    for k in range(3): h = f * (1, 1.2, .84)[k]; add(x, lp(say(r, [(0, "w"), (.05, "ai"[k % 2]), (.6, "a")], [(0, 300 * h), (.25, 560 * h), (.6, 400 * h)], [(0, 0), (.07, 1), (.6, .1)], .62, 1.25, .2), 3200), .22 + .04 * k, .50)
    add(x, _thunk(r, .4, 1.1 * f), .93, 1.7); add(x, plank_(r, .85 * f), .93, 1.4); add(x, bottles(r, .4, 13)[:secs(.4)] * np.exp(-tline(.4) / .12), .94, 1.4)
    return x


@fx("slide_bob_crash", S, "Slip and slide: nose into the snow, three surfers out, and the coffin stands there like a tombstone. Number 13.", 5, -20.5, 2, 500, 4, prio="high",
    real=((1.2, 2.2), (150, 1900), (.1, 1.2), (.05, 1.9), "a funeral at 60 km an hour"), note="On frame 1 of Bob_Crash. The nose digs in on frame 9, the surfers land around frame 28", hits=(.27,))
def _(r, i):
    d = 1.9
    x = np.zeros(secs(d))
    f = (1, 1.1, .92, 1.16, 1.04)[i]
    add(x, svf(white(r, secs(.27)), 1200, 1.8)[1] * env([(0, .7), (.27, 1)], .27), 0, .9); add(x, bottles(r, .3, 6)[:secs(.27)], 0, .8)
    add(x, quake(r, .8, 1.2 * f), .27, 1.2); add(x, _thunk(r, .4, .95 * f), .27, 1.3); add(x, crunch(r, .35, env([(0, 1900), (.35, 200)], .35), 300, 2100), .27, 1.2)
    add(x, bottles(r, .5, 18)[:secs(.5)] * np.exp(-tline(.5) / .15), .30, 1.3)
    for k in range(3):
        h = f * (1, 1.18, .86)[k]; at = .30 + .04 * k; l = .60 + .03 * k
        add(x, lp(say(r, [(0, "@"), (.1, "a"), (l, "u")], [(0, 300 * h), (.2, 540 * h), (l, 300 * h)], [(0, 0), (.05, 1), (l, .1)], l, 1.2, .2), 3000), at, .42)
        add(x, _thunk(r, .2, 1.7 * h), .90 + .055 * k, .6); add(x, bp(white(r, secs(.07)), 350, 1500, 1) * np.exp(-tline(.07) / .012), .90 + .055 * k, .7)      # pff, pff, pff
    m = (43, 45, 40, 47, 43)[i] + 12                               # and a small, badly timed bell
    add(x, modes(float(hz(m)) * np.array([1, 2, 2.4, 3.0, 4.2]), [.55, .4, .3, .2, .12], [1, .7, .5, .4, .2], .75, .0012), 1.12, .60)
    return x


@fx("slide_score", S, "Slip and slide: the vampire pumps, and gives it a 13. Like everything else.", 5, -25, 1, 5000, 4,
    real=((1.7, 2.5), (250, 1900), (.05, 1.9), (.03, 2.2), "a judge who only owns one card"), note="On frame 1 of Judges_Score. Pumps on frames 4, 16 and 28, the 13 is up on frame 44", hits=(1.43,))
def _(r, i):
    x = np.zeros(secs(2.25))
    f = (1, 1.08, .93, 1.14, 1.03)[i]
    for k in range(3): add(x, squeak(r, [(0, 330 * f), (.06, 240 * f)], .07, .4, 800), .07 + .4 * k, .35); add(x, plop(r, 400 * f * 1.05 ** k, .08, .5), .13 + .4 * k, .55)
    add(x, _flap(r, 1.3, .06), 1.33, .5); add(x, bp(white(r, secs(.05)), 600, 2800, 1) * np.exp(-tline(.05) / .006), 1.43, 1.6); add(x, vibes((83, 79, 86, 81, 88)[i], .7), 1.43, .9)
    add(x, count(r, [(0, "e"), (.18, "e"), (.24, "i"), (.5, "i")], 170 * f, .52), 1.55, 1.25)                # thirrr-teen
    return x


@fx("slide_judge_sneeze", S, "Slip and slide: aah... aaah... CHOO. The snowman's cards fly up, and all three come back.", 5, -21.5, 1, 4000, 4, prio="high",
    real=((1.3, 2.2), (400, 2700), (.4, .8), (.05, 1.8), "the end of a fair competition"), note="On frame 1 of Judges_Sneeze, the sneeze is on frame 17. Sometimes instead of slide_freeze", hits=(.53,))
def _(r, i):
    x = np.zeros(secs(1.75))
    f = (260, 290, 235, 275, 310)[i]
    for k, (at, l, v) in enumerate((((.02, .15, .4), (.22, .27, .65)), ((.0, .42, .7), (.45, .05, .3)), ((.02, .08, .5), (.16, .34, .6)), ((.0, .20, .3), (.24, .20, .8)), ((.02, .11, .6), (.30, .20, .7)))[i]): add(x, lp(say(r, [(0, "a"), (l, "a")], [(0, f * (1, 1.2)[k]), (l, f * (1.3, 1.95)[k])], [(0, 0), (l * .5, .8), (l, .15)], l, 1.12, .65), 3800), at, v)
    add(x, achoo(r, f, (.7, .5, .85, .6, .75)[i]), .53, 1.4); add(x, _thunk(r, .25, 1.4), .53, .6)
    for k in range(7): add(x, _flap(r, 1.4, .06), .66 + .085 * k, .55 * (1 - .06 * k))                       # the cards are up there somewhere
    for k in range(3): at = 1.33 + .067 * k; add(x, bp(white(r, secs(.05)), 600, 2600, 1) * np.exp(-tline(.05) / .006), at, 1.3); add(x, modes([420 * 1.12 ** k, 730], [.05, .03], [1, .5], .1, .0008), at, 1.1)      # tock, tock, tock
    return x


@fx("slide_melt", S, "Slip and slide: the run sags and sinks into the road.", 4, -30, 1, 1500, 5, real=((.7, 1.4), (300, 2100), (0, .7), (.05, 1.2), "a snowman in July"), note="On frame 1 of IceRun_Melt, for a whole stretch")
def _(r, i):
    x = np.zeros(secs(1.15))
    f = (1, 1.12, .9, 1.06)[i]
    add(x, svf(foam(r, secs(.95), 150, .5, -.7), glide([(0, 1500 * f), (.95, 420 * f)], .95), 1.4)[0] * env([(0, .2), (.2, 1), (.95, 0)], .95), 0, .8)
    for k in range(5): add(x, plop(r, r.uniform(420, 820) * f, .08, 1.7), .12 + .17 * k * r.uniform(.8, 1.1), .45)
    return x
