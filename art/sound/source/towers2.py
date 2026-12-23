"""The five new towers. Every one is somebody: a ham actor, a coach with a megaphone, a toilet with manners, a lighthouse that has seen
everything, and a walrus who takes the rules seriously. Times come from their moves.json. The Group is the tower's DisplayName."""
from effects import *
from effects import _thunk, _pop, _flap, CHEER
from bosses import giant, quake, plank, diesel
from breakers import planks, ship_bell, bruiser
from cars import whoomp, burner
from enemies import cloth
from racing import people, creak
from screens import rev
from weapons import rubber, tuba, whistle
from weapons2 import gurgle
from loot import coins

DECOY, RAMP, POOL, LIGHT, GUARD = "Decoy", "Ramp tower", "Whirlpool", "Lighthouse", "Lifeguard post"
INSTEAD = "Instead of tower_knocked"


# ================================================================ Big Phony, who thinks he is a movie star

def ham(r, vowels, pitch, d, amps=None, vib=.0, v=1.0):
    """A plywood baritone with opera lessons."""
    a = amps or [(0, 0), (.06, 1), (d * .8, .9), (d, 0)]
    wob = [(t, f) for t, f in pitch]
    x = say(r, vowels, wob, a, d, .84, .10, .008, trill=.0, open_q=.6)
    if vib:
        t = tline(d)
        x = np.interp(np.arange(len(x)) + vib * SR * .0011 * np.sin(TAU * 5.8 * t) * np.clip(t / .3, 0, 1), np.arange(len(x)), x)
    box = svf(x, 420, 3)[1] * .5                                   # he is hollow
    return lp(x + box, 3600, 1) * v


def plywood(r, f=1.0, v=1.0):
    """Four millimetres of him."""
    x = modes(f * np.array([128, 207, 318, 466, 690]), [.16, .13, .10, .07, .05], [1, .9, .7, .5, .3], .4, .0014)
    wob = 1 + .35 * np.sin(TAU * 11 * tline(.4))
    return x * wob * v


@fx("decoy_wave", DECOY, "Big Phony calls his fans: 'yoo-hoo, over here!'", 6, -24, 1, 4000, 4,
    real=((.6, 1.5), (250, 1700), (0, 1.0), (.05, 1.3), "an actor who sees a camera"), note="With Wave, when surfers come into reach")
def _(r, i):
    d = (1.0, .85, 1.15, .95, 1.2, .8)[i]
    f = (165, 185, 150, 175, 158, 196)[i]
    v = (("u", "u", "a"), ("o", "a", "o"), ("a", "o", "a"), ("e", "o", "u"), ("a", "i", "a"), ("o", "e", "o"))[i]
    x = ham(r, [(0, v[0]), (.3, v[1]), (d * .6, v[2]), (d, v[2])], [(0, f), (.12, f * 1.6), (.32, f * 1.25), (d * .6, f * 2.0), (d, f * 1.5)], d,
            [(0, 0), (.05, .9), (.28, .8), (.34, .3), (.42, 1), (d * .85, .9), (d, 0)], .8)
    return verb(x, room(rng("stage"), .5, 3000), .2)


@fx("decoy_throw", DECOY, "Big Phony throws a tomato back.", 5, -26, 2, 200, 6, often=True,
    real=((.7, 1.3), (200, 1700), (.4, .9), (.03, 1.0), "an insulted actor and a tomato"), note="On second 0 of Throw, it leaves his hand at 0.62 s", hits=(.62,))
def _(r, i):
    x = np.zeros(secs(1.0))
    f = (170, 190, 155, 180, 205)[i]
    add(x, ham(r, [(0, "@"), (.4, "a")], [(0, f), (.45, f * 1.7)], .5, [(0, .2), (.4, 1), (.5, 0)]), .06, .55)
    add(x, plywood(r, 1.2), 0, .4)
    add(x, whoosh(r, .34, 260, (1500, 1700, 1300, 1600, 1850)[i], .25, 1.5, -.7), .61, .9)
    add(x, _pop(r, .9), .62, 1.3)
    return x


@fx("decoy_tomato", DECOY, "A tomato lands: splat.", 7, -25.5, 3, 90, 9, often=True,
    real=((.12, .6), (200, 1900), (0, .05), (.02, .45), "a ripe tomato on a wall"))
def _(r, i):
    x = np.zeros(secs(.42))
    f = 2 ** ((i * 3 % 7) / 7 - .3)
    add(x, bp(white(r, secs(.12)), 260 * f, 1900 * f, 1) * np.exp(-tline(.12) / .018), 0, 1.4)
    add(x, plop(r, 260 * f, .10, .5), 0, 1.0)
    add(x, bubbles(r, .35, 700 * env([(0, 1), (.35, 0)], .35), .0014, .005), .02, 1.0)
    return x


@fx("decoy_sweat", DECOY, "Somebody pokes him: nervous giggles and wobbling plywood.", 5, -25, 1, 900, 6,
    real=((.4, 1.1), (200, 1700), (0, .8), (.03, .9), "a finger on a stage set"), note="With Sweat, about every second poke")
def _(r, i):
    x = np.zeros(secs(.95))
    f = (215, 240, 200, 228, 255)[i]
    add(x, plywood(r, (1, 1.2, .85, 1.1, 1.3)[i]), 0, .9)
    for k in range(3 + i % 2):
        add(x, ham(r, [(0, "i"), (.1, "e")], [(0, f * 1.06 ** k), (.03, f * 1.35), (.1, f)], .10), .10 + .125 * k, .45)
    add(x, squeak(r, [(0, 420), (.1, 520)], .1, .3, 800), .62, .3)
    return x


@fx("decoy_punch", DECOY, "Stuntman 1: both boxing gloves, left and right.", 5, -23, 2, 200, 5, often=True,
    real=((.45, .9), (120, 1300), (.1, .4), (.03, .7), "two boxing gloves on springs"), note="On second 0 of Punch, hits at 0.16 and 0.34 s", hits=(.16, .34))
def _(r, i):
    x = np.zeros(secs(.72))
    f = (1, 1.2, .82, 1.34, 1.1)[i]
    for k, at in enumerate((.16, .34)):
        add(x, boing(r, (210, 260, 170, 230, 300)[i] * (1, 1.15)[k], .2, (19, 24, 15, 28, 21)[i], .3), at - .13, (.3, .5, .4, .25, .45)[i])
        add(x, rubber(r, 125 * f * (1, 1.2)[k], .25, .1, .09, .4), at, 1.0)
        add(x, bp(white(r, secs(.06)), 350, 1700, 1) * np.exp(-tline(.06) / .008), at, 1.2)
    return x


@fx("decoy_topple", DECOY, "Stuntman 3: he topples onto the crowd and bounces back up.", 4, -18.5, 1, 800, 4, prio="high",
    real=((3, 4), (90, 1100), (.6, 2.2), (.05, 3), "a wardrobe that falls over and stands up again"), note="On second 0 of Topple, he hits the ground at 0.72 s and comes up from 1.95 s", hits=(.72,))
def _(r, i):
    d = 3.4
    x = np.zeros(secs(d))
    f = (165, 185, 150, 175)[i]
    add(x, ham(r, [(0, "w"), (.1, "o"), (.65, "a")], [(0, f), (.3, f * 1.8), (.7, f * 1.1)], .70, None, .5), .02, .7)
    add(x, creak(r, .6, [(0, 60), (.6, 170)]), .08, .35)
    add(x, quake(r, .9, (1.2, 1.35, 1.1, 1.25)[i]), .72, 1.4)
    add(x, plywood(r, (.8, .95, .7, .88)[i]), .72, 2.2); add(x, plank(r, 140, .5), .73, .8)
    for k in range(3): add(x, plywood(r, 1.1 + .1 * k), .98 + .16 * k, .6 * .6 ** k)
    add(x, boing(r, (96, 118, 82, 106)[i], 1.0, (6, 8, 5, 7)[i], .4), 1.95, .8)                     # and up
    add(x, whistle([(0, 260), (.4, 700)], .42, .06, .01, r) * env([(0, 0), (.1, 1), (.42, 0)], .42), 1.96, .18)
    add(x, ham(r, [(0, "o"), (.15, "a"), (.5, "a")], [(0, f * 1.2), (.2, f * (1.9, 1.5, 2.2, 1.7)[i]), (.55, f * (1.6, 1.9, 1.3, 1.7)[i])], .55, None, .8), (2.55, 2.45, 2.62, 2.5)[i], .65)      # ta-daa
    return x


@fx("decoy_flash", DECOY, "Superstar 3: the paparazzi. Flashes pop on all sides.", 5, -24, 1, 500, 4, often=True,
    real=((.5, 1.1), (900, 3700), (0, .8), (.02, .9), "old press cameras"), note="Every 3 s")
def _(r, i):
    x = np.zeros(secs(.85))
    at = 0
    for k in range(5 + i % 3):
        add(x, click(r, 1500 * r.uniform(.85, 1.2)), at, .9)
        t = tline(.16)
        add(x, bp(white(r, len(t)), 900, 3600, 1) * np.exp(-t / .022), at + .012, r.uniform(.7, 1.1))      # poof
        at += r.uniform(.05, .13)
    f = glide([(0, 1500), (.3, 3300)], .3)
    add(x, np.sin(phase(f)) * env([(0, 0), (.2, 1), (.3, 0)], .3), at + .02, .10)                          # the flash charges again
    return x


@fx("decoy_premiere", DECOY, "Superstar 6: World Premiere. Lights, trumpets, and a whole road walks off to see it.", 1, -14.5, 1, 0, 0, prio="high",
    real=((5.5, 7.4), (250, 1900), (.6, 3.5), (.4, 6), "a film opening in a very small town"), note="Every 20 s, the show lasts 7 s. Turn the music down by 5 dB for 5 s")
def _(r, i):
    d = 6.8
    x = np.zeros(secs(d))
    for k in range(16): add(x, snare(k, .3 + .035 * k), .05 * k, .5)
    b, q = .85, .1875
    from bosses import horns
    for at, l, n in ((0, 1, (55, 62, 67)), (1, 1, (55, 62, 67)), (2, 3, (60, 67, 72)), (5, 1, (59, 66, 71)), (6, 6, (62, 69, 74)), (12, 9, (67, 71, 74))):
        add(x, horns(n, l * q * .95, r), b + at * q, .36)
    add(x, chord("g", 1.0, .9, .01, .5), b, .8); add(x, chord("d", 1.2, .9, .01, .5), b + 6 * q, .8); add(x, chord("g", 3.0, 1, .02, .7), b + 12 * q, 1.4)
    for at in (0, 6, 12): add(x, crash(int(at)), b + at * q, .55); add(x, _thunk(r, .5, 1), b + at * q, .8)
    add(x, ham(r, [(0, "w"), (.1, "e"), (.6, "o"), (1.6, "a")], [(0, 170), (.2, 262), (.7, 330), (1.0, 392), (1.7, 392)], 1.75, None, 1.2), b + 13 * q, .9)
    add(x, people(r, 3.0, 26, lambda p: p.uniform(0, 1.6)), 3.4, .30)
    for k in range(26): add(x, clap(k, 1, 5), 3.6 + 2.4 * r.random(), r.uniform(.2, .5))
    for k in range(9): add(x, bp(white(r, secs(.12)), 900, 3600, 1) * np.exp(-tline(.12) / .02), 3.3 + 2.6 * r.random(), .5)
    return x


@fx("decoy_rocket", DECOY, "Stuntman 6: the fuse burns, he regrets it, he flies.", 1, -14.5, 1, 0, 0, prio="high",
    real=((3, 4.2), (100, 1500), (.5, 2.2), (.3, 3.2), "a firework that is much too big"), note="On second 0 of BlastLaunch, ignites at 0.45 s, leaves the pad at 1.35 s", hits=(.45,))
def _(r, i):
    d = 3.6
    x = np.zeros(secs(d))
    for k in range(7): add(x, plywood(r, 1 + .05 * k), .06 * k, .45)
    add(x, bp(white(r, secs(.45)), 1500, 4200) * np.abs(wobble(r, secs(.45), 60)), 0, .22)                 # fssss
    add(x, whoomp(r, .9, .9, 1.2), .45, 1.3)
    roar = burner(r, 2.9, 300, 2100, 17, .4) * env([(0, .4), (.85, .8), (1.0, 1), (2.9, 0)], 2.9, 1.2)
    add(x, roar, .5, 1.0)
    add(x, _thunk(r, .7, .9), 1.35, 1.1)
    add(x, whistle([(0, 300), (.6, 1100), (1.8, 1900)], 1.8, .1, .02, r) * env([(0, 0), (.15, 1), (1.8, 0)], 1.8), 1.36, .28)
    add(x, ham(r, [(0, "m"), (.35, "a"), (1.9, "a"), (2.4, "o")], [(0, 170), (.6, 210), (1.0, 330), (1.8, 470), (2.4, 520)], 2.4, [(0, 0), (.3, .5), (.9, 1), (1.6, .7), (2.4, 0)], 1.0), .75, .7)
    return x


@fx("decoy_rocket_land", DECOY, "Stuntman 6: he lands on the X, on the biggest crowd on the map.", 2, -13.5, 1, 0, 0, prio="high",
    real=((2.6, 3.8), (80, 1200), (0, .1), (.1, 3), "a theatre set dropped from an aeroplane"), note="On second 0 of BlastLand, up again from 1.23 s. The fall before it: mortar_fall at pitch 0.7", hits=(0,))
def _(r, i):
    d = 3.2
    x = np.zeros(secs(d))
    add(x, quake(r, 1.4, (.9, 1.05)[i]), 0, 2.1)
    add(x, plywood(r, .6), 0, 2.2); add(x, plank(r, 105, .8), .01, 1.4)
    add(x, bp(white(r, secs(.4)), 250, 2100, 1) * np.exp(-tline(.4) / .05), 0, 1.3)
    for k in range(12): add(x, planks(r, .2, r.uniform(1.4, 3)), .12 + r.exponential(.25), .35 * np.exp(-k / 9))
    add(x, boing(r, 88, 1.0, 6, .4), 1.23, .8)
    add(x, ham(r, [(0, "a"), (.2, "a"), (.7, "a")], [(0, 175), (.12, 262), (.7, 262)], .72, None, 1.1), 2.0, .8)
    for k in range(8): add(x, clap(k, 1, 4), 2.35 + .09 * k, .35)
    return x


@fx("decoy_fireworks", DECOY, "Stuntman 5: the rockets in his shorts go off.", 4, -22, 2, 300, 6,
    real=((.7, 1.9), (300, 2600), (.1, 1.4), (.03, 1.6), "firecrackers in a trouser pocket"), note="On every landing")
def _(r, i):
    x = np.zeros(secs(1.5))
    for k in range(5 + i % 3):
        at = .04 + r.uniform(0, .75)
        f = glide([(0, r.uniform(700, 1100)), (.22, r.uniform(1800, 2600))], .22)
        add(x, np.sin(phase(f)) * env([(0, .3), (.2, 1), (.22, 0)], .22), at, .16)
        add(x, _pop(r, r.uniform(.7, 1.3)), at + .22, .9)
        for j in range(6): add(x, modes([r.uniform(2600, 4200)], [.05], [1], .07, .0001), at + .25 + r.exponential(.08), .20)
    return x


@fx("decoy_death", DECOY, "Big Phony is knocked out. He dies like in an opera, and checks if you are watching.", 1, -14.5, 1, 0, 0, prio="high",
    real=((5.8, 7.2), (120, 1300), (.5, 5.0), (.1, 6), "the last scene, on a stage made of plywood"), note=INSTEAD + ", 2D. On second 0 of KnockedOut, he falls at 4.65 s. Turn the music down by 6 dB for 5 s", hits=(4.65,))
def _(r, i):
    d = 6.6
    x = np.zeros(secs(d))
    add(x, planks(r, .6, .85), 0, .9); add(x, _thunk(r, .5, .95), 0, .8)
    G = lambda m: float(hz(m))
    y = np.zeros(secs(d))
    # an aria of our own: up in despair, a long high note, down in steps
    a = ham(r, [(0, "o"), (.5, "a"), (1.2, "a"), (1.9, "o"), (2.3, "o")],
            [(0, G(52)), (.35, G(52)), (.45, G(55)), (.8, G(55)), (.92, G(60)), (1.75, G(60)), (1.85, G(59)), (2.35, G(57))], 2.4, [(0, 0), (.1, .8), (1.0, 1), (2.1, .9), (2.4, 0)], 1.8)
    add(y, a, .40, 1.2)
    add(y, ham(r, [(0, "@"), (.12, "m")], [(0, 150), (.14, 175)], .15), 3.02, .45)                         # ...is anybody looking?
    b = ham(r, [(0, "a"), (.6, "a"), (.95, "o")], [(0, G(57)), (.12, G(64)), (.6, G(64)), (.95, G(52))], .98, None, 1.8)
    add(y, b, 3.55, 1.25)
    x += verb(y, room(rng("opera"), 1.5, 3000, 14), .35)[:len(x)]
    for at, n in ((.40, (40, 47, 52, 55)), (1.32, (45, 52, 57, 60)), (2.25, (47, 54, 57, 63)), (3.60, (40, 47, 55, 59))):                 # the orchestra pit: one guitar
        add(x, chord(n, 1.2, .55, .05, .5, .5, 2, .9), at, .55)
    add(x, creak(r, .5, [(0, 70), (.5, 200)]), 4.15, .4)
    add(x, quake(r, 1.0, 1.15), 4.65, 1.3); add(x, plywood(r, .75), 4.65, 2.2); add(x, plank(r, 125, .6), 4.66, .9)
    for k in range(3): add(x, plywood(r, 1.1), 4.95 + .15 * k, .5 * .55 ** k)
    add(x, clap(1, 1, 1), 5.75, .30); add(x, clap(2, 1, 1), 6.02, .26)                                     # one person claps
    return x


# ================================================================ Kicker, the coach

def coach(r, vowels, pitch, d, amps=None, v=1.0):
    """A kangaroo with a megaphone. The horn cuts off everything that is pleasant."""
    a = amps or [(0, 0), (.02, 1), (d * .75, .9), (d, 0)]
    x = say(r, vowels, pitch, a, d, 1.06, .15, .016, open_q=.55)
    x = np.tanh(3.2 * bp(x, 520, 2900, 2) * 1.6)
    return peak_eq(hp(lp(x, 3600, 2), 420), 1250, 5, 1.6) * .5 * v


def sneaker(r, f=1.0, v=1.0):
    q = 1150 * f
    return squeak(r, [(0, q), (.04, q * 1.5), (.09, q * 1.2)], .09, .2, 2100) * v


SHOUTS = [([(0, "a"), (.12, "e"), (.3, "e")], [(0, 330), (.08, 470), (.3, 390)], .32), ([(0, "u"), (.1, "a"), (.42, "a")], [(0, 300), (.15, 520), (.42, 340)], .44),
          ([(0, "e"), (.14, "a"), (.2, "e"), (.4, "o")], [(0, 360), (.1, 440), (.2, 400), (.28, 560), (.42, 420)], .44), ([(0, "o"), (.2, "e")], [(0, 420), (.06, 540), (.2, 450)], .22),
          ([(0, "a"), (.1, "a"), (.2, "a"), (.5, "a")], [(0, 340), (.1, 380), (.2, 430), (.32, 580), (.5, 420)], .52), ([(0, "e"), (.3, "i")], [(0, 390), (.3, 610)], .34),
          ([(0, "o"), (.12, "o"), (.24, "a"), (.5, "a")], [(0, 370), (.12, 330), (.24, 480), (.5, 360)], .52)]


@fx("ramp_coach", RAMP, "Kicker shouts through her megaphone: 'Faster! Again! That was a six!'", 7, -23, 1, 4000, 4,
    real=((.25, .9), (700, 2300), (0, .6), (.03, .8), "a sports teacher across a field"), note="When you drive towards the ramp, about every 8 s")
def _(r, i):
    v, p, d = SHOUTS[i]
    x = np.zeros(secs(d + .25))
    add(x, click(r, 1300), 0, .35)
    add(x, coach(r, v, p, d), .03)
    return verb(x, room(rng("stadium"), .7, 3000), .22)[:len(x)]


@fx("ramp_shoot", RAMP, "The kid in the pouch shoots a coconut.", 7, -26, 2, 100, 6, often=True,
    real=((.3, .9), (300, 2300), (0, .15), (.03, .7), "a slingshot"), note="On second 0 of shoot, it leaves at 0.10 s. Kickboxer 2 and up: pitch 0.8", hits=(.10,))
def _(r, i):
    x = np.zeros(secs(.7))
    f = 2 ** ((i * 3 % 7) / 9 - .2)
    t = tline(.25)
    add(x, squeak(r, [(0, 260 * f), (.1, 420 * f)], .10, .2, 900), 0, .30)
    add(x, np.sin(phase(f * 330 * (1 + .16 * np.sin(TAU * 34 * t) * np.exp(-t / .06)))) * np.exp(-t / .06), .10, .9)      # twang
    add(x, _pop(r, 1.2 * f), .10, .55)
    add(x, whoosh(r, .3, 400, 1800 * f, .2, 1.7, -.6), .10, .6)
    if i % 3 == 0: add(x, lp(say(r, [(0, "i"), (.14, "i")], [(0, 700), (.05, 950), (.14, 800)], [(0, 0), (.01, 1), (.14, 0)], .14, 1.7, .15), 5500), .24, .35)
    return x


@fx("ramp_coconut", RAMP, "The coconut hits.", 6, -26, 3, 90, 8, often=True, real=((.1, .5), (250, 1600), (0, .04), (.02, .35), "a coconut on a head"))
def _(r, i):
    f = 560 * 2 ** ((i * 5 % 6) / 7 - .2)
    x = modes(f * np.array([1, 1.62, 2.5]), [.08, .05, .03], [1, .6, .3], .3, .0007)
    return x + .8 * np.sin(phase(90 + 120 * np.exp(-tline(.3) / .014))) * np.exp(-tline(.3) / .04)


@fx("ramp_launch", RAMP, "Your car flies off the ramp.", 5, -19, 1, 400, 4, prio="high",
    real=((.7, 1.5), (150, 1700), (0, .7), (.05, 1.3), "a springboard for cars, and somebody shouting hup"), note="When the wheels leave the ramp. Stunt show 1 and up: pitch 0.92")
def _(r, i):
    x = np.zeros(secs(1.2))
    f = (1, 1.16, .84, 1.32, 1.08)[i]
    add(x, plank(r, 150 * f, .4), 0, (.9, 1.3, .7, 1.1, .5)[i])
    add(x, boing(r, 112 * f, .9, 9, .42), .01, .8)
    add(x, whoosh(r, .9, 200, 1300 * f, (.3, .45, .2, .35, .55)[i], (1.2, 1.9, 1.0, 2.4, 1.5)[i], -.8), .04, 1.5)
    add(x, coach(r, [(0, "@"), (.16, "a")], [(0, 330 * f), (.05, 560 * f), (.18, 430 * f)], .2), .05, .50)
    return x


@fx("ramp_score", RAMP, "Stunt show 2: a flip counts. The judges hold up their cards.", 4, -20.5, 1, 600, 0, per="by score",
    real=((.8, 1.8), (400, 2300), (0, 1.0), (.05, 1.5), "two cards and a bell"), note="1 one flip, 2 two, 3 three, 4 more. On second 0 of score, the card shows at 0.22 s", hits=(.22,))
def _(r, i):
    x = np.zeros(secs(1.5))
    add(x, whoosh(r, .2, 300, 1500, .8, 1.4, -.6), .02, .5)
    for at, v in ((.22, 1), (.30, .35)): add(x, bp(white(r, secs(.05)), 700, 3300, 1) * np.exp(-tline(.05) / .005), at, 3.2 * v); add(x, modes([420, 720], [.05, .03], [1, .5], .08, .0008), at, 2.2 * v)
    for k in range(i + 1):
        add(x, ship_bell(float(hz((79, 83, 86, 91)[k])), .55), .40 + .11 * k)
        add(x, marimba((67, 71, 74, 79)[k], .4), .40 + .11 * k, .7)
    if i == 3: add(x, people(r, 1.0, 10, lambda q: q.uniform(0, .3)), .5, .35)
    return x


@fx("ramp_cover_eyes", RAMP, "Kicker can't look: that landing was a disgrace. One careful peek.", 4, -23, 1, 1500, 4,
    real=((1.6, 2.5), (400, 2100), (.03, 2.0), (.05, 2.2), "a coach who has seen enough"), note="After a bad landing. On second 0 of cover_eyes, she peeks at 1.55 s")
def _(r, i):
    x = np.zeros(secs(2.2))
    f = (1, 1.1, .92, 1.05)[i]
    add(x, coach(r, [(0, "o"), (.3, "u"), (.75, "u")], [(0, 480 * f), (.12, 540 * f), (.75, 260 * f)], .78), .02, .8)
    add(x, rubber(r, 170, .2, .1, .06), .16, .6)                   # paw on face
    add(x, sneaker(r, .8), 1.0, .3)
    add(x, coach(r, [(0, "m"), (.18, "@")], [(0, 300 * f), (.2, 440 * f)], .22), 1.58, .45)
    return x


@fx("ramp_ooh", RAMP, "Stunt show 4: the grandstand on her back goes 'Ooooh!'", 3, -21, 1, 1500, 4,
    real=((1, 2.2), (300, 1700), (.1, 1.0), (.2, 1.8), "a small crowd at a big jump"), note="While you fly over surfers")
def _(r, i):
    d = 1.7
    x = np.zeros(secs(d))
    for k in range(20):
        f = r.uniform(230, 470) * (1, 1.08, .94)[i]
        l = r.uniform(.85, 1.2)
        y = say(r, [(0, "o"), (.35, "o"), (l, "u")], [(0, f * .8), (l * .5, f * 1.5), (l, f * 1.7)], [(0, 0), (.15, 1), (l * .7, .9), (l, 0)], l, r.uniform(1.15, 1.45), .15)
        add(x, lp(y, 3000, 1), abs(r.normal(0, .08)), r.uniform(.4, 1))
    return verb(x, room(rng("grandstand"), .8, 3200, 12), .3)[:secs(d)]


@fx("ramp_hoop", RAMP, "Stunt show 3: through the ring of fire.", 4, -20, 1, 300, 5, prio="high",
    real=((.6, 1.4), (150, 1700), (.1, .7), (.05, 1.2), "a car through a curtain of flames"))
def _(r, i):
    x = np.zeros(secs(1.1))
    f = (1, 1.12, .9, 1.2)[i]
    add(x, svf(pink(r, secs(.9), -.9), glide([(0, 300), (.25, 1500 * f), (.9, 350)], .9), .9)[0] * env([(0, .1), (.25, 1), (.9, 0)], .9, 1.4), 0, 2.4)
    add(x, whoomp(r, .6, 1.2 * f), .20, .9)
    for k in range(9): add(x, modes([r.uniform(1500, 3900)], [.03], [1], .05, .0001), .2 + r.exponential(.15), .4)
    return x


@fx("ramp_fire_land", RAMP, "Stunt show 3: a landing with a fiery blast.", 4, -18, 1, 300, 4, prio="high",
    real=((.8, 1.8), (70, 1100), (0, .1), (.08, 1.5), "a car landing in a bonfire"), note="After the car's own landing. Perfect Ten: louder by 1 dB for every flip, up to 5", hits=(0,))
def _(r, i):
    x = np.zeros(secs(1.5))
    f = (1, 1.12, .9, 1.22)[i]
    add(x, quake(r, 1.0, 1.1 * f), 0, 1.4); add(x, whoomp(r, 1.0, .8 * f, 1.4), .01, 1.2)
    for k in range(16): add(x, modes([r.uniform(1300, 3600)], [.03], [1], .05, .0001), .05 + r.exponential(.3), .5 * r.random())
    return x


@fx("ramp_team", RAMP, "Stunt show 5: three little stunt buggies jump along.", 3, -21, 1, 800, 5,
    real=((1.1, 2.2), (150, 1900), (.1, 1.6), (.05, 1.9), "three toy cars that mean it"))
def _(r, i):
    x = np.zeros(secs(1.8))
    for k in range(3):
        f = (1.5, 1.8, 2.1)[(k + i) % 3] * (1, 1.15, .85)[i]
        add(x, rev(r, 1.1, [(0, 60 * f), (.4, 130 * f), (1.1, 90 * f)], (1, .7), (210 * f, 400 * f, 760 * f), 2400, .6) * env([(0, .3), (.15, 1), (1.1, 0)], 1.1), .16 * k, .5)
        add(x, squeak(r, [(0, 620 * f / 1.5), (.08, 900)], .12, .1, 1600), .05 + .16 * k, .30)
    for k in range(3): add(x, _thunk(r, .2, 1.8), (1.15, 1.25, 1.05)[i] + (.13, .09, .17)[i] * k, .6)
    return x


@fx("ramp_perfect", RAMP, "Stunt show 6: a Perfect Ten. She has never said that before.", 1, -14.5, 1, 0, 0, prio="high",
    real=((3.6, 5.2), (300, 2300), (.3, 2.6), (.3, 4.4), "a stadium with fireworks"), note="After a landing through all three hoops, or with 3 flips. Turn the music down by 6 dB for 3 s")
def _(r, i):
    d = 4.6
    x = np.zeros(secs(d))
    for k in range(3): add(x, ship_bell(float(hz((79, 86, 91)[k])), .8, 1.0), .12 * k)
    b = .42
    add(x, chord("g", 1.0, .95, .008, .5), b, 1.2); add(x, chord("c", .8, .9, .008, .5), b + .75, 1.1); add(x, chord("g", 2.6, 1, .012, .7), b + 1.125, 1.6)
    for at in (b, b + 1.125): add(x, crash(int(at * 3)), at, .55); add(x, _thunk(r, .6, 1), at, .9)
    add(x, coach(r, [(0, "e"), (.3, "e"), (.8, "e")], [(0, 430), (.12, 640), (.8, 720)], .85), b + .1, .8)
    add(x, people(r, 3.0, 34, lambda q: q.uniform(0, 1.2)), b, .6)
    for k in range(6):
        at = b + .4 + .42 * k
        fr = glide([(0, 700), (.3, r.uniform(1700, 2600))], .3)
        add(x, np.sin(phase(fr)) * env([(0, .2), (.28, 1), (.3, 0)], .3), at, .12); add(x, _pop(r, r.uniform(.5, .8)), at + .3, .9)
        for j in range(8): add(x, modes([r.uniform(2500, 4300)], [.06], [1], .08, .0001), at + .33 + r.exponential(.12), .22)
    for k in range(5): add(x, clap(k, 1, 10), b + 1.5 + .1875 * k, .7)
    return x


def pins(r, count, f=1.0):
    x = np.zeros(secs(.8))
    for k in range(count):
        q = 780 * f * r.uniform(.85, 1.3)
        add(x, modes([q, q * 1.7, q * 2.6], [.07, .05, .03], [1, .5, .3], .12, .0005), .01 + r.exponential(.10), r.uniform(.4, 1))
    return x


@fx("ramp_kick", RAMP, "Kickboxer 3: a surfer is kicked into everybody behind him. Strike.", 6, -21, 2, 250, 5, often=True,
    real=((.8, 1.6), (200, 1800), (.25, .8), (.03, 1.2), "a football, a sneaker and a bowling alley"), note="On second 0 of kick, hits at 0.34 s", hits=(.34,))
def _(r, i):
    x = np.zeros(secs(1.3))
    f = (1, 1.1, .9, 1.18, .95, 1.05)[i]
    add(x, sneaker(r, f), .05, .45)
    add(x, whoosh(r, .3, 300, 1500, .9, 1.4, -.7), .06, .6)
    add(x, rubber(r, 140 * f, .3, .2, .10, .5), .34, 1.3); add(x, _thunk(r, .3, 1.3), .34, .9)
    add(x, boing(r, 170 * f, .4, 13, .3), .35, .30)
    add(x, pins(r, 9, f), .62, .8)
    return x


@fx("ramp_one_two", RAMP, "Kickboxer 4: one, two.", 4, -20.5, 1, 400, 5,
    real=((1, 1.9), (200, 1800), (.25, 1.0), (.03, 1.5), "two footballs and a bowling alley"), note="On second 0 of one_two, hits at 0.34 and 0.60 s. Then coach and team are proud", hits=(.34, .60))
def _(r, i):
    x = np.zeros(secs(1.6))
    f = (1, 1.12, .9, 1.06)[i]
    for k, at in enumerate((.34, .60)):
        add(x, sneaker(r, f * (1, 1.2)[k]), at - .24, .40)
        add(x, rubber(r, 140 * f * (1, 1.2)[k], .3, .2, .10, .5), at, 1.3); add(x, _thunk(r, .3, 1.3), at, .9)
        add(x, pins(r, 7, f), at + .28, .7)
    return x


@fx("ramp_golden", RAMP, "Kickboxer 6: the Golden Boot. The strongest one flies down the whole road.", 2, -15.5, 1, 0, 0, prio="high",
    real=((2.2, 3.6), (150, 1800), (.4, 1.6), (.1, 2.8), "a goal in the last minute"), note="Every 12 s, hits at 0.55 s. Turn the music down by 3 dB for 1.5 s", hits=(.55,))
def _(r, i):
    d = 3.0
    x = np.zeros(secs(d))
    f = (1, 1.1)[i]
    for k in range(5): add(x, vibes((79, 83, 86, 91, 95)[k], .8), .09 * k, .35)
    add(x, whoosh(r, .5, 160, 1500, .92, 1.3, -.8), .06, 1.6)
    add(x, quake(r, .9, 1.2 * f), .55, 1.3); add(x, rubber(r, 105 * f, .5, .3, .16, .5), .55, 1.8)
    add(x, modes([1175 * f, 2350 * f, 3530 * f], [.9, .5, .3], [1, .4, .3], 1.0, .0004), .55, .7)            # gold
    add(x, whistle([(0, 1100 * f), (.25, 1500 * f), (1.6, 420 * f)], 1.6, .08, .02, r) * env([(0, .5), (.2, 1), (1.6, 0)], 1.6), .6, .28)
    add(x, coach(r, [(0, "o"), (.2, "o"), (1.1, "o")], [(0, 400 * f), (.2, 560 * f), (1.1, 520 * f)], 1.15), .95, .7)
    add(x, pins(r, 16, .8), 2.0, .9)
    return x


@fx("ramp_knocked", RAMP, "Kicker is knocked out: the megaphone dies first.", 1, -15.5, 1, 0, 0, prio="high",
    real=((2, 3.2), (100, 1600), (0, 1.2), (.1, 2.7), "a coach running out of air"), note=INSTEAD + ", 2D. On second 0 of knocked_out", hits=(0,))
def _(r, i):
    d = 2.7
    x = np.zeros(secs(d))
    add(x, planks(r, .6, .85), 0, 1.0); add(x, _thunk(r, .5, .9), 0, 1.0)
    add(x, coach(r, [(0, "a"), (.5, "o"), (1.1, "u")], [(0, 520), (.4, 430), (1.1, 130)], 1.15), .15, .9)
    t = tline(.5)
    add(x, np.sin(TAU * 2300 * t) * env([(0, 0), (.1, 1), (.4, .5), (.5, 0)], .5), 1.2, .10)               # feedback
    add(x, quake(r, .8, 1.3), 1.05, .8)
    add(x, lp(say(r, [(0, "u"), (.3, "o")], [(0, 700), (.1, 820), (.3, 560)], [(0, 0), (.03, 1), (.3, 0)], .3, 1.7, .15), 1300), 1.75, .4)       # the kid, from inside the pouch
    return x


# ================================================================ Gurgle, a toilet with manners

def lord(r, vowels, pitch, d, amps=None, v=1.0):
    """Nose up, vowels long, and always a little water in the bowl."""
    a = amps or [(0, 0), (.05, 1), (d * .75, .85), (d, 0)]
    x = say(r, vowels, pitch, a, d, .95, .10, .006, open_q=.66)
    nose = svf(x, 950, 4)[1] * .7 - svf(x, 480, 3)[1] * .25
    bowl = svf(x, 255, 5)[1] * .55
    return lp(x * .7 + nose + bowl, 3400, 1) * v


def pull_chain(r, v=1.0):
    x = np.zeros(secs(.3))
    for k in range(6):
        f = r.uniform(2300, 3500)
        add(x, modes([f, f * 1.4, f * .45], [.05, .03, .06], [1, .4, .6], .08, .0001), .028 * k, r.uniform(.4, .9))
    add(x, modes([820, 1290, 2050], [.10, .07, .05], [1, .6, .4], .15, .0005), .19, .9)
    return x * v


@fx("whirlpool_flush", POOL, "Gurgle pulls his own chain, and a whirlpool opens on the road.", 5, -21, 2, 400, 4,
    real=((1.5, 2.7), (180, 1500), (.35, 1.4), (.1, 2.2), "a very old, very expensive toilet"), note="On second 0 of Flush, the pool opens at 0.45 s", hits=(.45,))
def _(r, i):
    d = 2.2
    x = np.zeros(secs(d))
    f = (1, 1.1, .92, 1.16, .96)[i]
    add(x, pull_chain(r), .10, .7)
    add(x, _thunk(r, .4, 1.2 * f), .45, .9); add(x, plop(r, 170 * f, .2, 2.2), .45, 1.0)
    e = env([(0, 0), (.08, 1), (.6, .8), (1.7, 0)], 1.7, 1.3)
    add(x, svf(foam(r, secs(1.7), 130, .5, -.9), f * glide([(0, 700), (.3, 1400), (1.7, 380)], 1.7), 1.2)[0] * e, .45, 1.3)
    add(x, gurgle(r, .7, 230 * f, 420 * f, 13), 1.35, .7)
    return x


@fx("whirlpool_loop", POOL, "His whirlpool turns and pulls. One loop per pool.", 1, -27, 2, loop=True, often=True, note="In 3D on the pool, 3 s. The bigger the pool, the lower: pitch 1.0 at 5 m, 0.7 at 18 m. Stirred by your drifting: up to 1.35")
def _(r, i):
    d = 4.0
    n = secs(d)
    a = np.sin(TAU * .5 * tline(d))
    w = loop_of(lambda s: pink(r, secs(s), -.9), d, .5)
    f = 420 + 190 * a
    x = 1.1 * loop_filter(w, lambda y: svf(y, np.concatenate([f[-(len(y) - n):], f]) if len(y) > n else f, 2.2)[1]) * (.75 + .25 * a)
    x += .8 * loop_of(lambda s: bubbles(r, s, 420, .0016, .0065), d, .4)
    x += .5 * loop_of(lambda s: gurgle(r, s, 200, 200, 6), d, .4)
    for k in range(4): add_wrapped(x, rubber(r, 330, .2, .3, .06), k * 1.0 + .3 + r.uniform(0, .2), .22)                                    # a rubber fish goes round
    return x


@fx("whirlpool_close", POOL, "The whirlpool runs dry.", 4, -25, 2, 300, 5, real=((.7, 1.5), (180, 1300), (0, .9), (.03, 1.2), "the last of the bath water"), note="On second 0 of WhirlClose")
def _(r, i):
    x = np.zeros(secs(1.2))
    f = (1, 1.12, .9, 1.2)[i]
    add(x, gurgle(r, .8, 260 * f, 640 * f, 15) * env([(0, 1), (.8, .4)], .8), 0, 1.1)
    add(x, svf(pink(r, secs(.35), -.4), glide([(0, 500), (.35, 1300 * f)], .35), 5)[1] * (.5 + .5 * np.sin(TAU * 24 * tline(.35))) * np.sin(np.pi * tline(.35) / .35), .70, .9)
    return x


@fx("whirlpool_dab", POOL, "Gurgle dabs his mouth: 'mm-hm'. After every flush.", 5, -27, 1, 2500, 4,
    real=((.7, 1.7), (250, 2300), (0, 1.3), (.03, 1.5), "a napkin at a dinner with candles"), note="On second 0 of Dab")
def _(r, i):
    x = np.zeros(secs(1.45))
    for k in range(3): add(x, bp(white(r, secs(.11)), 1100, 4300, 1) * np.sin(np.pi * tline(.11) / .11) ** 1.5, .06 + .22 * k, .20)       # paper
    f = (150, 165, 140, 158, 172)[i]
    add(x, lord(r, [(0, "m"), (.18, "m")], [(0, f), (.18, f * 1.15)], .19), .72, .7)
    add(x, lord(r, [(0, "m"), (.3, "m")], [(0, f * 1.45), (.3, f * 1.1)], .32), .96, .8)
    return x


@fx("whirlpool_swallow", POOL, "Plughole 3: a surfer goes down in the finest way.", 5, -23, 2, 300, 6,
    real=((.6, 1.5), (150, 1500), (.1, 1.0), (.03, 1.2), "one big polite gulp"), note="On second 0 of Swallow, gone at 0.6 s", hits=(.6,))
def _(r, i):
    x = np.zeros(secs(1.15))
    f = (1, 1.12, .9, 1.2, 1.05)[i]
    add(x, gurgle(r, .55, 300 * f, 480 * f, 14), 0, .4)
    t = tline(.3)
    add(x, np.sin(phase(f * (320 - 190 * np.clip(t / .16, 0, 1)))) * np.sin(np.pi * np.clip(t / .3, 0, 1)) ** .4, .595, 1.4)                   # GLUCK
    add(x, plop(r, 150 * f, .16, 1.6), .62, 1.0)
    add(x, lord(r, [(0, "a"), (.2, "a")], [(0, 190 * f), (.2, 140 * f)], .22), .88, .45)
    return x


@fx("whirlpool_burp", POOL, "One small burp. He is terribly sorry.", 4, -23.5, 1, 5000, 4,
    real=((1.1, 2.0), (180, 1500), (.3, 1.4), (.03, 1.6), "a lord at breakfast"), note="On second 0 of Burp, the burp is at 0.34 s. About 1 meal in 4", hits=(.34,))
def _(r, i):
    x = np.zeros(secs(1.7))
    f = (170, 200, 150, 185)[i]
    add(x, gurgle(r, .32, 180, 230, 10), 0, .35)
    add(x, giant(r, [(0, "@"), (.13, "e")], [(0, f), (.05, f * 1.4), (.14, f * .9)], [(0, 0), (.015, 1), (.10, .8), (.14, 0)], .14, .12, .05, .7, 34), .34, 1.5)
    q = (1, 1.12, .9, 1.2)[i]
    add(x, lord(r, ([(0, "o"), (.3, "o"), (.42, "a"), (.7, "@")], [(0, "a"), (.3, "e"), (.42, "o"), (.7, "o")], [(0, "e"), (.3, "@"), (.42, "u"), (.7, "@")], [(0, "o"), (.3, "i"), (.42, "e"), (.7, "a")])[i], [(0, 210 * q), (.12, 300 * q), (.4, 230 * q), (.5, 260), (.72, 170)], .74, [(0, 0), (.04, 1), (.32, .8), (.38, .3), (.46, .9), (.74, 0)]), .72, .75)
    return x


@fx("whirlpool_offended", POOL, "Somebody hit him. 'Hmpf!' The lid shuts.", 5, -22.5, 1, 1200, 5,
    real=((.5, 1.3), (200, 1900), (0, .7), (.03, 1.0), "porcelain and hurt pride"), note="On second 0 of Offended")
def _(r, i):
    x = np.zeros(secs(1.0))
    f = (180, 205, 165, 192, 215)[i]
    q = (620, 700, 560, 660, 750)[i]
    add(x, modes([q, q * 1.53, q * 2.4, q * 3.3], [.20, .15, .10, .06], [1, .7, .5, .3], .3, .0005), 0, 1.2)      # clonk
    add(x, lord(r, [(0, "@"), (.08, "m"), (.34, "m")], [(0, f), (.06, f * 1.5), (.34, f * .85)], .36, [(0, 0), (.015, 1), (.10, .5), (.28, .7), (.36, 0)]), .22, 1.0)
    return x


@fx("whirlpool_gulp", POOL, "Plughole 4: he swallows the strongest one. Whole.", 3, -19.5, 1, 800, 4, prio="high",
    real=((1, 2), (120, 1300), (.4, 1.2), (.03, 1.6), "a python in a dinner jacket"), note="On second 0 of Gulp, bites at 0.5 s", hits=(.5,))
def _(r, i):
    x = np.zeros(secs(1.6))
    f = (1, 1.12, .9)[i]
    add(x, whoosh(r, .5, 160, 900, .9, 1.3, -.8), 0, 1.2)
    add(x, modes(np.array([520, 800, 1250, 1720]) * f, [.18, .14, .09, .06], [1, .8, .5, .3], .3, .0005), .5, 1.6); add(x, _thunk(r, .4, 1.1), .5, 1.2)
    t = tline(.42)
    add(x, np.sin(phase(f * (240 - 150 * np.clip(t / .25, 0, 1)))) * np.sin(np.pi * t / .42) ** .6, .80, 1.3)
    add(x, lord(r, [(0, "m"), (.35, "m")], [(0, 130 * f), (.12, 180 * f), (.35, 130 * f)], .36), 1.18, .7)
    return x


@fx("whirlpool_laugh", POOL, "Gurgle laughs, and his lid claps.", 4, -24, 1, 3000, 4, real=((.7, 1.5), (250, 1900), (0, 1.0), (.03, 1.3), "a duke at the theatre"), note="With Laugh, when the pool is full")
def _(r, i):
    x = np.zeros(secs(1.2))
    f = (175, 195, 160, 186)[i]
    for k in range(4 + i % 2):
        add(x, lord(r, [(0, "o"), (.14, "a")], [(0, f * 1.05 ** k), (.05, f * 1.35), (.15, f)], .16), .20 * k, .8)
        add(x, modes([690, 1060, 1650], [.08, .06, .04], [1, .6, .3], .12, .0005), .20 * k + .09, .5)
    return verb(x, room(rng("tiles"), .3, 3000), .2)[:secs(1.35)]


@fx("whirlpool_geyser", POOL, "Plughole 5: everybody who went down comes back up.", 4, -19.5, 2, 300, 6,
    real=((1, 2.2), (120, 1700), (.1, .7), (.1, 1.8), "a burst pipe with people in it"))
def _(r, i):
    d = 1.8
    x = np.zeros(secs(d))
    f = (1, 1.1, .9, 1.18)[i]
    add(x, gurgle(r, .3, 160, 420, 16), 0, .9)
    add(x, quake(r, .7, 1.3 * f), .26, 1.0)
    e = env([(0, 0), (.05, 1), (.6, .7), (1.4, 0)], 1.4, 1.2)
    add(x, svf(foam(r, secs(1.4), 170, .5, -.7), 500 + 1700 * f * e, .9)[0] * e, .26, 1.6)
    add(x, people(r, 1.2, 6, lambda q: q.uniform(0, .3)), .35, .30)
    for k in range(4): add(x, splash(r, .8, .4, .8), 1.05 + .13 * k, .30)
    return x


@fx("whirlpool_maelstrom", POOL, "Spin cycle 6: the Maelstrom. The sea comes to him.", 1, -15, 1, 0, 0, prio="high",
    real=((6, 7.4), (90, 1000), (.8, 4.5), (.6, 6), "a harbour going down the drain, with a ship's bell in it"), note="Every 16 s, lasts 6 s. Turn the music down by 4 dB for 4 s")
def _(r, i):
    d = 6.9
    n = secs(d)
    x = np.zeros(n)
    e = env([(0, .05), (1.0, .7), (2.5, 1), (4.8, .8), (d, 0)], d, 1.2)
    turn = np.sin(phase(glide([(0, .5), (3, 1.3), (6, 2.6), (d, 2.6)], d)))
    add(x, pull_chain(r), 0, .8)
    x += 1.5 * svf(foam(r, n, 80, .5, -1.0), 330 + 750 * e * (.7 + .3 * turn), 1.2)[0] * e * (.75 + .25 * turn)
    x += 1.0 * svf(pink(r, n, -.9), 190 + 160 * e * (1 + .5 * turn), 6)[1] * e
    x += lp(white(r, n), 85, 3) * 5 * e
    x += .7 * bubbles(r, d, 900 * e, .0014, .007)
    for k in range(7): add(x, ship_bell(880, .5), .9 + .72 * k * (1 - .03 * k), .30 * (.5 + .5 * np.sin(k * 1.9) ** 2))                       # the little ship
    add(x, gurgle(r, 1.0, 200, 520, 14), 5.7, 1.4)
    add(x, lord(r, [(0, "a"), (.35, "a")], [(0, 190), (.12, 240), (.35, 150)], .38), 6.45, .8)
    return x


@fx("whirlpool_royal", POOL, "Plughole 6: the Royal Flush. Even a boss goes back to the start.", 2, -14.5, 1, 0, 0, prio="high",
    real=((3, 4.6), (120, 1500), (.9, 2.4), (.2, 3.8), "a royal fanfare in a bathroom"), note="On second 0 of RoyalFlush, he pulls twice and the flush leaves at 1.0 s. Turn the music down by 4 dB for 3 s", hits=(1.0,))
def _(r, i):
    d = 4.0
    x = np.zeros(secs(d))
    f = (1, 1.25)[i]
    add(x, pull_chain(r), .02, .9); add(x, pull_chain(r), .50, 1.1)
    from bosses import horns
    for at, l, m in ((.20, .13, (59, 62)), (.36, .13, (59, 62)), (.52, .4, (62, 67))): add(x, horns([q + (0, 2)[i] for q in m], l, r), at, .28)
    add(x, quake(r, 1.2, 1.1 * f), 1.0, 1.4); add(x, plop(r, 120, .3, 2.2), 1.0, 1.3)
    e = env([(0, 0), (.1, 1), (1.4, .8), (2.8, 0)], 2.8, 1.2)
    add(x, svf(foam(r, secs(2.8), 120, .5, -.9), 350 + 1500 * e, .9)[0] * e, 1.0, 1.9)
    for k in range(4): add(x, lord(r, [(0, "o"), (.15, "o")], [(0, 170 * f * 1.05 ** k), (.05, 230 * f), (.16, 165 * f)], .17), 1.75 + (.20, .16)[i] * k, .8)
    add(x, gurgle(r, .8, 230, 600, 14), 3.05, .9)
    return x


@fx("whirlpool_knocked", POOL, "Gurgle faints, peeks, and waves the paper as a white flag.", 1, -15.5, 1, 0, 0, prio="high",
    real=((4.4, 6), (150, 1500), (0, 2.5), (.1, 5), "a lord on a chaise longue"), note=INSTEAD + ", 2D. On second 0 of KnockedOut", hits=(0,))
def _(r, i):
    d = 5.1
    x = np.zeros(secs(d))
    add(x, modes([430, 670, 1040, 1590, 2280], [.5, .4, .3, .2, .12], [1, .8, .6, .4, .3], .7, .0007), 0, 1.5); add(x, _thunk(r, .6, .85), 0, 1.4)      # a crack in the porcelain
    add(x, lord(r, [(0, "o"), (.4, "o"), (1.2, "a")], [(0, 200), (.25, 330), (.8, 260), (1.25, 130)], 1.3), .30, 1.1)
    add(x, quake(r, .8, 1.25), 1.55, .9); add(x, modes([690, 1060, 1650], [.12, .08, .05], [1, .6, .3], .2, .0005), 1.6, .9)
    add(x, gurgle(r, .9, 420, 180, 9), 1.75, .7)
    add(x, lord(r, [(0, "@"), (.12, "m")], [(0, 180), (.14, 240)], .15), 2.95, .5)
    for k in range(5): add(x, bp(white(r, secs(.13)), 900, 3600, 1) * np.sin(np.pi * tline(.13) / .13) ** 1.5, 3.35 + .2 * k, .35)
    add(x, lord(r, [(0, "a"), (.5, "@")], [(0, 220), (.5, 120)], .55), 4.40, .6)
    return x


# ================================================================ Glare, who has won every staring contest since 1887

def watcher(r, vowels, pitch, d, v=1.0, breath=.2):
    """An old lady, high up, who saw that."""
    x = say(r, vowels, pitch, [(0, 0), (.06, 1), (d * .8, .85), (d, 0)], d, 1.0, breath, .016, open_q=.6)
    return verb(lp(svf(x, 1500, 1.4)[1] * .8 + x * .5, 3600, 1), room(rng("lantern room"), .45, 3000), .25) * v


@fx("lighthouse_voice", LIGHT, "Glare saw that. 'Mm-hm.'", 5, -24.5, 1, 6000, 4, real=((.4, 1.3), (300, 1900), (0, .9), (.04, 1.1), "a neighbour behind a curtain"), note="Now and then, when the beam finds you")
def _(r, i):
    v, p, d = (([(0, "m"), (.2, "m"), (.5, "m")], [(0, 230), (.18, 210), (.26, 330), (.5, 250)], .52), ([(0, "a"), (.5, "a")], [(0, 260), (.5, 380)], .52), ([(0, "@"), (.12, "@"), (.24, "@")], [(0, 300), (.24, 240)], .26),
               ([(0, "o"), (.6, "o")], [(0, 340), (.2, 300), (.6, 220)], .62), ([(0, "m"), (.35, "m")], [(0, 210), (.35, 390)], .37))[i]
    return watcher(r, v, p, d)


@fx("lighthouse_sweep_loop", LIGHT, "The lamp turns. For the closest lighthouse only.", 1, -35, 1, loop=True, often=True, note="6 s, one turn")
def _(r, i):
    d = 6.0
    t = tline(d)
    x = .3 * sum(np.sin(TAU * round(f * d) / d * t + p) * a for f, a, p in ((87, 1, 0), (174, .5, 1), (261, .3, 2), (348, .15, 0)))
    x *= .8 + .2 * np.sin(TAU * t / d)
    for k in range(24): add_wrapped(x, modes([1700 * (1, 1.08)[k % 2], 2900], [.012, .008], [1, .4], .02, .0002), k * d / 24, .30)          # old clockwork
    add_wrapped(x, squeak(r, [(0, 900), (.3, 1150), (.5, 950)], .5, .2, 1500), 2.4, .10)
    return x


def sizzle(r, d, dense=900):
    """Something in a very hot pan."""
    n = secs(d)
    x = bp(foam(r, n, 260, .75, -.3), 1500, 4300, 1) * .7
    hits = (r.random(n) < dense / SR) * r.exponential(1, n)
    return x + signal.fftconvolve(hits, modes([1500, 2300, 3300], [.008, .006, .005], [1, .9, .35], .015, .0001))[:n] * .8


@fx("lighthouse_burn", LIGHT, "The beam sets somebody on fire: a hiss, smoke, and flapping hands.", 6, -25.5, 3, 130, 7, often=True,
    real=((.4, 1.1), (500, 3300), (0, .3), (.04, .9), "a sausage on a grill"))
def _(r, i):
    d = .8
    x = np.zeros(secs(d))
    f = (1, 1.25, .8, 1.45, .9, 1.12)[i]
    add(x, whoomp(r, .35, 2.0 * f), 0, (.55, .9, .7, 1.1, .5, .8)[i])
    add(x, sizzle(r, .7) * env([(0, 0), (.03, 1), (.7, 0)], .7, 1.4), .01, .6)
    for k in range(4): add(x, _flap(r, 1.5, .06), .18 + (.085, .07, .10, .06, .12, .09)[i] * k, .55)
    return x


@fx("lighthouse_spot_loop", LIGHT, "Searchlight 3: the hot spot under the magnifying glass.", 1, -28, 1, loop=True, often=True, note="In 3D on the spot. Second eye: a second one at pitch 1.1")
def _(r, i):
    d = 4.0
    x = .8 * loop_of(lambda s: sizzle(r, s, 700), d, .4)
    x += 1.4 * loop_filter(burner(r, d, 260, 900, 9, .3), lambda y: hp(y, 90))
    t = tline(d)
    return x + .12 * np.sin(TAU * 1175 * t + 2 * np.sin(TAU * 1.5 * t)) * (.6 + .4 * np.sin(TAU * .5 * t))


@fx("lighthouse_lit", LIGHT, "Lookout 3: caught in the light. Clunk.", 5, -24.5, 2, 250, 4, often=True,
    real=((.25, .8), (250, 2300), (0, .05), (.03, .6), "a prison searchlight"), hits=(0,))
def _(r, i):
    x = np.zeros(secs(.6))
    f = (1, 1.12, .9, 1.2, 1.05)[i]
    add(x, metal(r, 330 * f, 2100, 8, .10, .25, .0006), 0, .9); add(x, _thunk(r, .25, 1.6 * f), 0, .8)
    t = tline(.5)
    add(x, (np.sin(TAU * 220 * f * t) + .5 * np.sin(TAU * 440 * f * t) + .4 * np.sin(TAU * 3300 * t)) * env([(0, 0), (.04, 1), (.5, 0)], .5, 1.5), .02, .22)
    return x


@fx("lighthouse_horn", LIGHT, "Lookout 5: the foghorn. Every tower nearby jumps and shoots.", 4, -20.5, 1, 1500, 0, prio="high",
    real=((1.2, 2.6), (90, 900), (.05, 1.3), (.2, 2.2), "a foghorn, one valley away"), note="Every 7 s, so it is short and round. No random pitch, the notes fit the music")
def _(r, i):
    d = 1.15
    t = tline(d)
    m = (40, 43, 45, 38)[i]
    e = env([(0, 0), (.07, 1), (.8, .9), (1.0, .5), (d, 0)], d)
    x = np.zeros(len(t))
    for k, (q, v) in enumerate(((m, 1), (m + 7, .55), (m + 12.06, .4))):
        f = float(hz(q)) * (1 - .06 * np.exp(-t / .05)) * (1 - .05 * np.clip((t - .85) / .3, 0, 1))
        x += v * sum(np.sin(j * phase(f) + j * k) * e ** (.8 + .25 * j) / j ** .8 for j in range(1, 11))
    x = np.tanh(x * .55)
    x = lp(peak_eq(x, 430, 5, 1.4), 1900)
    return verb(x, room(rng("bay"), 1.4, 1800), .30)[:secs(1.9)]


@fx("lighthouse_noon", LIGHT, "Searchlight 6: High Noon. She opens her eye all the way.", 1, -15, 1, 0, 0, prio="high",
    real=((5.6, 7.4), (150, 1900), (.8, 4), (.5, 6), "a small sun in a cowboy hat"), note="Every 16 s, lasts 6 s. Turn the music down by 5 dB for 4 s")
def _(r, i):
    d = 6.8
    x = np.zeros(secs(d))
    add(x, modes([660, 1325, 1990, 2710], [2.2, 1.4, .9, .6], [1, .5, .35, .2], 2.4, .0006), 0, .9); add(x, modes([660, 1325, 1990, 2710], [2.2, 1.4, .9, .6], [1, .5, .35, .2], 2.4, .0006), .95, .8)       # the town clock
    for k in range(6): add(x, modes([3300, 4500], [.12, .07], [1, .5], .15, .0001), .5 + .23 * k, .14)                                      # spurs
    add(x, creak(r, .8, [(0, 40), (.5, 80), (.8, 55)]), .9, .30)                                                                            # her eyelid
    b = 1.8
    add(x, whoomp(r, 1.2, .7, 1.6), b, 1.4); add(x, quake(r, 1.2, 1.0), b, .9)
    e = env([(0, 0), (.15, 1), (3.6, .8), (4.8, 0)], 4.8, 1.2)
    add(x, burner(r, 4.8, 330, 1700, 8, .3) * e, b, 1.1); add(x, sizzle(r, 4.8) * e, b, .55)
    t = tline(4.8)
    add(x, sum(np.sin(TAU * f * t + p) for f, p in ((392, 0), (587, 1), (784, 2), (1175, 0))) * e * (1 + .3 * np.sin(TAU * 5 * t)), b, .10)
    add(x, chord((40, 47, 52, 59, 64), 2.6, .9, .012, .8, bend=[(0, 0), (1.2, 0), (1.6, -1), (2.2, 0)]), b, .9)
    add(x, people(r, 2.4, 12, lambda q: q.uniform(0, 1.6)), 2.3, .28)
    return x


@fx("lighthouse_knocked", LIGHT, "Glare is knocked out. She blinked first.", 1, -15.5, 1, 0, 0, prio="high",
    real=((2.6, 4), (120, 1700), (0, 1.6), (.08, 3.4), "a lamp going out in a tall room"), note=INSTEAD + ", 2D", hits=(0,))
def _(r, i):
    d = 3.4
    x = np.zeros(secs(d))
    add(x, _thunk(r, .7, .85), 0, 1.4); add(x, planks(r, .6, .8), 0, 1.0)
    for k in range(9):                                             # flicker
        add(x, modes([2900 * r.uniform(.9, 1.1), 4100], [.05, .03], [1, .5], .08, .0001), .3 + .09 * k + r.uniform(0, .04), .30)
        add(x, click(r, 900), .3 + .09 * k, .35)
    t = tline(1.5)
    f = glide([(0, 392), (.6, 370), (1.5, 60)], 1.5)
    add(x, (np.sin(phase(f)) + .4 * np.sin(phase(2 * f))) * env([(0, .8), (1.2, .5), (1.5, 0)], 1.5), .4, .35)
    add(x, watcher(r, [(0, "o"), (.4, "o"), (1.0, "u")], [(0, 420), (.3, 480), (1.0, 170)], 1.05), .9, .8)
    add(x, creak(r, .7, [(0, 90), (.7, 30)]), 2.0, .5)
    add(x, metal(r, 420, 2100, 8, .2, .5, .0008), 2.72, .55); add(x, _thunk(r, .4, 1.3), 2.72, .7)                                        # clap, the lid is shut
    return x


# ================================================================ Whistler, and his sea lions

def walrus(r, vowels, pitch, d, amps=None, v=1.0):
    """A sergeant with a moustache."""
    a = amps or [(0, 0), (.03, 1), (d * .75, .9), (d, 0)]
    x = say(r, vowels, pitch, a, d, .80, .22, .02, trill=.18, trill_hz=27, open_q=.6)
    flub = lp(white(r, len(x)), 900) * np.interp(np.arange(len(x)), np.arange(len(x)), np.abs(x)) * .5                                     # the moustache flutters
    return lp(x + flub, 3300, 1) * v


def pea_whistle(r, d, f=2050, v=1.0):
    """A referee's whistle, half a mile lower than a real one, with a pea in it."""
    t = tline(d)
    pea = np.sin(TAU * 31 * t + .6 * np.sin(TAU * 3.1 * t))
    fr = f * (1 + .022 * pea) * (1 - .10 * np.exp(-t / .02))
    x = np.sin(phase(fr)) + .35 * np.sin(phase(fr * 1.075)) + .10 * np.sin(phase(2 * fr))
    x = x * (.70 + .30 * pea) + .30 * svf(white(r, len(t)), fr, 6)[1]
    return x * np.clip(t / .012, 0, 1) * np.clip((d - t) / .03, 0, 1) * v


def ork(r, f=300, v=1.0):
    """A sea lion says yes."""
    d = r.uniform(.16, .22)
    x = say(r, [(0, "o"), (.04, "a"), (d, "o")], [(0, f), (.05, f * 1.3), (d, f * .85)], [(0, 0), (.012, 1), (d * .7, .8), (d, 0)], d, .98, .45, .04, trill=.5, trill_hz=44)
    return lp(peak_eq(x, 900, 5, 1.5), 3400, 1) * v


@fx("lifeguard_whistle", GUARD, "Whistler blows his whistle. No running!", 6, -25, 1, 1800, 3,
    real=((.25, 1.4), (1500, 2900), (0, .8), (.03, .9), "a referee, but friendlier"), note="At 0.42 s of whistle. Every shot has one, but not more often than every 1.8 s")
def _(r, i):
    x = np.zeros(secs(.85))
    f = (2050, 1900, 2180, 1980, 2100, 1850)[i]
    for at, l in (((0, .5),), ((0, .12), (.18, .42)), ((0, .7),), ((0, .1), (.15, .1), (.30, .35)), ((0, .3), (.38, .3)), ((0, .6),))[i]: add(x, pea_whistle(r, l, f), at)
    return verb(x, room(rng("beach front"), .4, 3000), .16)


@fx("lifeguard_voice", GUARD, "Whistler reminds everybody of the rules.", 5, -22.5, 1, 5000, 4, real=((.35, 1.3), (200, 1700), (0, .9), (.04, 1.1), "a sergeant who loves children"), note="With point, now and then")
def _(r, i):
    v, p, d = (([(0, "o"), (.2, "o"), (.32, "@"), (.45, "i"), (.6, "@")], [(0, 130), (.1, 190), (.25, 150), (.34, 165), (.6, 125)], .62), ([(0, "e"), (.35, "e")], [(0, 150), (.08, 215), (.35, 150)], .37),
               ([(0, "a"), (.15, "a"), (.3, "o"), (.7, "o")], [(0, 140), (.12, 180), (.3, 205), (.7, 120)], .72), ([(0, "@"), (.12, "@"), (.24, "a"), (.5, "a")], [(0, 135), (.12, 150), (.26, 210), (.5, 140)], .52),
               ([(0, "u"), (.2, "o"), (.8, "o")], [(0, 120), (.2, 185), (.8, 130)], .82))[i]
    return walrus(r, v, p, d)


@fx("lifeguard_guard", GUARD, "A sea lion in red shorts comes down the slide: ork!", 6, -23, 2, 250, 6,
    real=((.9, 1.8), (200, 1900), (.03, 1.4), (.03, 1.5), "a playground slide and a very eager sea lion"), note="When a lifeguard leaves the tower, he lands after 0.75 s")
def _(r, i):
    x = np.zeros(secs(1.45))
    f = (300, 345, 255, 320, 390, 280)[i]
    add(x, ork(r, f), (0, 0, .02, 0, .01, 0)[i], (.8, .5, 1.0, .7, .4, .9)[i])
    add(x, squeak(r, [(0, 380), (.35, 700), (.6, 900)], .62, .5, 1100) * env([(0, .3), (.5, 1), (.62, 0)], .62), .12, .35)
    add(x, bp(foam(r, secs(.62), 130), 350, 2100) * env([(0, .2), (.55, 1), (.62, 0)], .62), .12, .45)
    add(x, rubber(r, 130, .3, .1, .1), .75, 1.0); add(x, lp(white(r, secs(.2)), 900) * np.exp(-tline(.2) / .04), .75, .8)
    for k in range(1 + i % 3): add(x, ork(r, f * 1.08), .92 + .17 * k, .8)
    return verb(x, room(rng("beach front"), .3, 3000), .12)[:secs(1.6)]


@fx("lifeguard_slowmo", GUARD, "The lifeguards run in slow motion. The world follows.", 3, -25, 1, 5000, 3,
    real=((1.8, 3.2), (80, 900), (.2, 2.2), (.2, 3), "a heroic scene at a quarter of the speed"), note="When a lifeguard starts to run, about 1 in 3")
def _(r, i):
    d = 2.6
    x = np.zeros(secs(d))
    f = (1, 1.25, .82)[i]
    y = say(r, ([(0, "o"), (.8, "a"), (2.2, "o")], [(0, "a"), (.8, "o"), (2.2, "u")], [(0, "u"), (.8, "o"), (2.2, "a")])[i], [(0, 62 * f), (.7, 92 * f), (1.4, 80 * f), (2.2, 55 * f)], [(0, 0), (.4, 1), (1.7, .8), (2.2, 0)], 2.2, .62, .35, .02, trill=.55, trill_hz=11)
    add(x, lp(y, 1500), .1, 1.0)
    for k in range(4):                                             # his feet: boooom ... booom
        t = tline(.5)
        add(x, np.sin(phase(f * (48 + 35 * np.exp(-t / .08)))) * np.exp(-t / .16), .15 + .6 * k, .9)
    add(x, sum(vibes(m, 2.4, .6, 2.0) for m in ((67, 74, 71), (64, 71, 76), (69, 74, 79))[i]), 0, .35)
    return x


@fx("lifeguard_flop", GUARD, "Beach patrol 4: he arrives with a belly flop.", 4, -19, 2, 300, 5, prio="high",
    real=((.8, 1.8), (100, 1300), (.3, .8), (.05, 1.4), "a round sea lion from the ten-metre board"), note="On second 0 of board_bounce, he lands after 0.7 s. In the game cut or delay it to the flight", hits=(.7,))
def _(r, i):
    x = np.zeros(secs(1.6))
    f = (1, 1.12, .9, 1.06)[i]
    add(x, boing(r, 118 * f, .6, 8, .4), 0, .7); add(x, plank(r, 190, .3), 0, .5)
    add(x, ork(r, 330 * f), .2, .7)
    add(x, quake(r, .8, 1.25 * f), .7, 1.4); add(x, bp(white(r, secs(.2)), 250, 1900, 1) * np.exp(-tline(.2) / .022), .7, 1.7)
    add(x, rubber(r, 92 * f, .4, .05, .14, .4), .72, .9); add(x, splash(r, 1.6, .7, .8), .71, .4)
    return x


@fx("lifeguard_ring", GUARD, "Whistler throws a life ring.", 5, -26, 2, 150, 6, often=True,
    real=((.35, .9), (200, 1600), (0, .4), (.04, .7), "a rubber ring through the air"), note="At 0.36 s of throw_ring. Pit stop: pitch 0.75")
def _(r, i):
    d = .65
    f = (1, 1.25, .8, 1.45, 1.1)[i]
    t = tline(d)
    x = whoosh(r, d, 220, 1200 * f, (.25, .4, .2, .3, .5)[i], (1.4, 2.2, 1.1, 1.7, 2.6)[i], -.8) * 1.4 * (.7 + .3 * np.sin(TAU * 9 * t))
    add(x, walrus(r, [(0, "u"), (.14, "a")], [(0, 150 * f), (.05, 200 * f), (.15, 150 * f)], .16), 0, .45)
    return x


@fx("lifeguard_ring_hit", GUARD, "A life ring lands around somebody: boing, stuck.", 6, -25.5, 3, 100, 7, often=True, real=((.2, .7), (150, 1500), (0, .06), (.03, .5), "a rubber ring on a bottle"))
def _(r, i):
    f = 2 ** ((i * 5 % 6) / 7 - .3)
    x = np.zeros(secs(.5))
    add(x, rubber(r, 165 * f, .4, .3, .13, .5), 0, 1.0); add(x, squeak(r, [(0, 420 * f), (.06, 640 * f), (.15, 480 * f)], .15, .15, 1300), .05, .45)
    return x


@fx("lifeguard_repair", GUARD, "Tape, a hammer and a plaster: a tower or your car is patched up.", 4, -20.5, 1, 500, 4,
    real=((.9, 1.7), (300, 2300), (.1, 1.2), (.05, 1.4), "first aid with a toolbox"), note="On second 0 of pit_stop, fixed at 0.75 s. Same sound for towers", hits=(.75,))
def _(r, i):
    x = np.zeros(secs(1.5))
    t = bp(white(r, secs(.3)), 900, 4200, 1) * (.4 + .6 * (np.sin(TAU * 90 * tline(.3)) > 0)) * env([(0, .2), (.26, 1), (.3, 0)], .3)
    add(x, t, 0, .5)
    for at in (.36, .50, .62): add(x, modes([590, 1480, 2550], [.12, .08, .05], [1, .6, .3], .2, .0005), at, .6)
    add(x, bp(white(r, secs(.08)), 400, 2200, 1) * np.exp(-tline(.08) / .009), .75, 1.6); add(x, _thunk(r, .3, 1.5), .75, .8)                  # the plaster
    for k, m in enumerate(((67, 74), (71, 76), (69, 74), (74, 79))[i]): add(x, marimba(m, .4), .80 + .10 * k, 1.0); add(x, vibes(m + 12, .5), .80 + .10 * k, .4)
    add(x, ork(r, 320), 1.08, .5)
    return x


@fx("lifeguard_taxi", GUARD, "Rescue 2: two lifeguards hop onto your car.", 3, -21, 1, 1500, 4, real=((.8, 1.7), (250, 1900), (0, 1.0), (.03, 1.4), "a taxi with fins"))
def _(r, i):
    x = np.zeros(secs(1.3))
    t = tline(.12)
    for at in (0, .17): add(x, lp(sum(np.tanh(1.5 * np.sin(TAU * q * t)) for q in (415, 523)) * np.sin(np.pi * t / .12) ** .4, 2600), at, .45)
    for k, at in enumerate((.38, .58)): add(x, rubber(r, 150 * (1, 1.2)[k], .25, .1, .09), at, .9); add(x, ork(r, (300, 350)[k] * (1, 1.08, .94)[i]), at + .08, .8)
    add(x, ork(r, 330), .92, .7)
    return x


@fx("lifeguard_helicopter_loop", GUARD, "Rescue 5: a round little helicopter.", 1, -28, 1, loop=True, prio="high", note="In 3D on the helicopter")
def _(r, i):
    d = 3.0
    x = np.zeros(secs(d))
    n = 33
    for k in range(n):
        p = np.sin(np.pi * tline(.07) / .07) ** 2 * bp(pink(r, secs(.07), -.8), 120, 1300)
        add_wrapped(x, p, k * d / n, (1, .8)[k % 2] * 1.6); add_wrapped(x, modes([92, 184], [.05, .03], [1, .5], .07, .003), k * d / n, .8)
    t = tline(d)
    f = round(430 * d) / d
    x += .10 * (np.sin(TAU * f * t) + .5 * np.sin(TAU * 2 * f * t) + .4 * np.sin(TAU * 7 * f * t))
    for k in range(3): add_wrapped(x, squeak(r, [(0, 1100), (.05, 1300)], .06, .2, 1900), k * 1.0 + .4, .20)
    return x


@fx("lifeguard_hunk", GUARD, "Beach patrol 6: the Big Hunk stands up. The road is closed.", 1, -14.5, 1, 0, 0, prio="high",
    real=((3.4, 5), (100, 1900), (.4, 3), (.3, 4.4), "a superhero with a moustache"), note="Every 14 s. Turn the music down by 5 dB for 3 s")
def _(r, i):
    d = 4.4
    x = np.zeros(secs(d))
    add(x, creak(r, .8, [(0, 40), (.8, 120)]), 0, .5)
    add(x, walrus(r, [(0, "m"), (.5, "a"), (1.0, "a")], [(0, 80), (.5, 120), (1.0, 165)], 1.05, [(0, .2), (.8, 1), (1.05, 0)]), .05, .8)
    for at in (1.05, 1.75): add(x, quake(r, 1.1, 1.0), at, 1.4)
    add(x, chord("g", 2.6, 1, .012, .7), 1.75, 1.4); add(x, crash(1), 1.75, .6)
    add(x, pea_whistle(r, .16, 2050), 2.15, .30); add(x, pea_whistle(r, .75, 2050), 2.38, .34)
    for k in range(3): add(x, rubber(r, 105 * 1.15 ** k, .3, .1, .12), 3.2 + .2 * k, .55)                                                      # left, right, both
    add(x, people(r, 1.8, 14, lambda q: q.uniform(0, .7)), 2.3, .30)
    return x


@fx("lifeguard_rescue", GUARD, "Rescue 6: nobody gets left behind. The helicopter brings you back.", 1, -15, 1, 0, 0, prio="high",
    real=((4, 5.8), (150, 1700), (.5, 3.8), (.3, 5), "a rescue with a happy end"), note="Instead of car_wrecked's end, while the car hangs on the rope. It lands after 3.6 s")
def _(r, i):
    d = 5.0
    x = np.zeros(secs(d))
    n = 40
    for k in range(n):
        at = .02 + k * 3.7 / n
        p = np.sin(np.pi * tline(.07) / .07) ** 2 * bp(pink(r, secs(.07), -.8), 120, 1300)
        add(x, p, at, 2.0 * np.interp(at, [0, .8, 3.2, 3.8], [.2, 1, 1, .4])); add(x, modes([92, 184], [.05, .03], [1, .5], .07, .003), at, 1.0)
    add(x, pea_whistle(r, .3), .3, .22)
    for k, (at, m, l) in enumerate(((.9, 67, .3), (1.275, 71, .3), (1.65, 74, .3), (2.02, 76, .6), (2.77, 74, .3), (3.15, 79, 1.2))):
        add(x, tuba(m - 12, l, .8, .7), at, .35); add(x, vibes(m, l + .6, .8), at, .5)
    add(x, _thunk(r, .6, 1.0), 3.6, 1.2); add(x, boing(r, 130, .5, 10, .3), 3.62, .3)
    add(x, ork(r, 320), 4.05, .8); add(x, ork(r, 350), 4.27, .8)
    return x


@fx("lifeguard_knocked", GUARD, "Whistler is knocked out. The whistle goes down with him.", 1, -15.5, 1, 0, 0, prio="high",
    real=((2.4, 3.8), (120, 1700), (0, 1.6), (.1, 3.2), "a heavy man leaving a tall chair"), note=INSTEAD + ", 2D. On second 0 of knocked_out", hits=(0,))
def _(r, i):
    d = 3.2
    x = np.zeros(secs(d))
    add(x, planks(r, .6, .85), 0, 1.0); add(x, _thunk(r, .5, .9), 0, 1.0)
    add(x, walrus(r, [(0, "o"), (.4, "a"), (1.1, "u")], [(0, 170), (.3, 220), (1.1, 75)], 1.15), .1, 1.0)
    w = pea_whistle(r, 1.2)                                        # one long breath out
    t = tline(1.2)
    f = 2050 * 2 ** (-1.5 * (t / 1.2) ** 1.5)
    add(x, np.sin(phase(f * (1 + .03 * np.sin(TAU * (26 - 14 * t / 1.2) * t)))) * env([(0, .8), (.8, .5), (1.2, 0)], 1.2), .55, .22)
    add(x, creak(r, .5, [(0, 80), (.5, 160)]), 1.0, .5)
    add(x, quake(r, .9, 1.2), 1.45, 1.2); add(x, rubber(r, 88, .4, .05, .15, .4), 1.47, .9)
    for k in range(3): add(x, modes([2300, 3500], [.06, .04], [1, .5], .1, .0002), 1.95 + .14 * k, .4 * .6 ** k)                               # clink, clink
    add(x, ork(r, 250, .8), 2.55, .55)
    return x
