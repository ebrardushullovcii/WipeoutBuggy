"""Four more weapons and four more super weapons. Their places in the mix:

  UFO               a wobbling, singing hum, 450 to 900 Hz, with toy bleeps
  black hole drain  water going down a pipe, 120 to 500 Hz, and a burp
  seagull swarm     short cries, 900 Hz to 1.6 kHz
  crab crew         ratchets and spanners, 2 to 4 kHz, tiny
  sharknado         a fairground organ in time with the battle music, over wet wind
  meteor shower     deep wooden cracks, each with a straw and an umbrella on top
  fire tornado      castanets and claps in time with the music, over a low fire
  nuclear ducks     three gulps going up, then a soft foamy boom

Notes count clip frames from 1. The normal weapons run at 24 frames a second, the super weapons at 30."""
from effects import *
from effects import _thunk, _pop, _flap, _caw
from band import organ, tune, hat
from bosses import giant, quake
from cars import burner, whoomp
from loot import coins
from pets import bark
from weapons import rubber, tuba, whistle, _wind

W, S = "Weapons", "Super weapons"
BEAT = 60 / 160


def bleep(m, d, v=1.0, bend=0.0):
    """An old arcade machine, with the corners rounded off."""
    t = tline(d)
    f = float(hz(m)) * 2 ** (bend * t / d / 12)
    x = np.tanh(2.2 * np.sin(phase(f))) + .3 * np.sin(phase(2 * f))
    return lp(x * np.clip(t / .003, 0, 1) * np.clip((d - t) / .012, 0, 1), 3200) * v


def theremin(d, points, wob=.06, rate=7.0):
    t = tline(d)
    f = glide(points, d) * 2 ** (12 * wob / 12 * np.sin(TAU * rate * t) / 1)
    return np.sin(phase(f)) + .30 * np.sin(phase(2 * f)) + .10 * np.sin(phase(3 * f))


def ratchet(r, d, count, f=2600, v=1.0):
    """A spanner on a wheel nut: krrrk."""
    x = np.zeros(secs(d))
    for k in range(count):
        q = f * r.uniform(.94, 1.06)
        add(x, modes([q, q * 1.45, q * .37], [.026, .014, .04], [.75, .25, 1], .05, .00018), k * d / count, v * r.uniform(.7, 1))
    return x


# ================================================================ UFO

@fx("ufo_fire", W, "UFO: a coin drops into the machine, the joystick jerks and the saucer is off.", 5, -27, 1, 250, 0, often=True,
    real=((.5, 1.0), (400, 2300), (0, .65), (.03, .8), "an arcade machine in a snack bar"), note="On frame 1 of Arcade_Fire, the saucer leaves on frame 13", hits=(.5,))
def _(r, i):
    d = .85
    x = np.zeros(secs(d))
    q = 2300 * r.uniform(.93, 1.07)
    for at, v in ((0, 1), (.07, .6), (.12, .35)): add(x, modes([q, q * 1.51], [.10, .06], [1, .4], .14, .0002), at, .45 * v)
    add(x, click(r, 620), .22, .8); add(x, click(r, 540), .33, .7)
    for k, m in enumerate(((76, 79), (79, 74), (81, 76), (74, 81), (83, 79))[i]): add(x, bleep(m, .06, .20), .24 + .09 * k)
    t = tline(.32)
    add(x, theremin(.32, [(0, 420), (.32, (1250, 1400, 1100, 1550, 1320)[i])], .02) * np.exp(-t / .13), .5, .85)
    add(x, _pop(r, 1.3), .5, .35)
    return x


@fx("ufo_hover_loop", W, "UFO: it hovers and looks for a good one. One loop per saucer.", 1, -32, 2, loop=True, often=True, note="In 3D on the saucer. The second one at pitch 1.12")
def _(r, i):
    d = 3.0
    t = tline(d)
    f = round(523 * d) / d
    ph = TAU * f * t + 5.2 * np.sin(TAU * 2 * t) + 1.1 * np.sin(TAU * 7 * t)
    x = (np.sin(ph) + .35 * np.sin(2 * ph) + .12 * np.sin(3 * ph)) * (.72 + .28 * np.sin(TAU * 7 * t + 1))
    for k in range(12):                                            # lamps running round the rim
        add_wrapped(x, modes([3300 * (1, 1.122, 1.26)[k % 3]], [.05], [1], .08, .0001), k * d / 12, .30)
    return x


@fx("ufo_grab", W, "UFO: the claw comes down, closes, and for a moment it looks good.", 6, -26, 3, 130, 5, often=True,
    real=((.7, 1.2), (350, 2300), (.05, .7), (.015, 1.0), "the claw machine at the fair"), note="On frame 1 of UFO_Grab, it closes on frame 14", hits=(.54,))
def _(r, i):
    d = .95
    x = np.zeros(secs(d))
    f = (300, 340, 270, 320, 360, 290)[i]
    m = glide([(0, f), (.5, f * 1.3)], .5)
    add(x, lp(np.tanh(2 * np.sin(phase(m))), 1500) * (.6 + .4 * np.sin(TAU * 31 * tline(.5))) * env([(0, .3), (.05, 1), (.48, .8), (.5, 0)], .5), 0, .22)        # little motor
    q = (900, 1010, 830, 960, 1080, 870)[i]
    add(x, modes([q, q * 1.5, q * 2.4, q * 3.3], [.07, .05, .04, .03], [1, .7, .5, .3], .12, .0003), .54, 1.2)
    v = lp(say(r, [(0, "u"), (.24, "i")], [(0, 420), (.24, 720)], [(0, 0), (.02, 1), (.2, .8), (.24, 0)], .24, 1.4, .15), 5000)
    add(x, v, .60, .40)
    add(x, bleep((79, 83, 81, 86, 76, 84)[i], .08, .16), .62)
    return x


@fx("ufo_drop", W, "UFO: the claw opens. It always does.", 6, -25, 3, 130, 6, often=True,
    real=((.7, 1.3), (200, 1900), (.1, .8), (.03, 1.0), "a toy falling back into the box"), note="On frame 1 of UFO_Drop, it opens on frame 6 and the surfer lands 0.45 s later", hits=(.66,))
def _(r, i):
    d = 1.05
    x = np.zeros(secs(d))
    add(x, lp(np.tanh(2 * np.sin(phase(glide([(0, 330), (.2, 390)], .2)))), 1500) * env([(0, .5), (.2, 1)], .2), 0, .20)      # the motor is not up to it
    add(x, click(r, 1500), .20, .8)
    a = (74, 71, 76, 69, 72, 78)[i]                                # bew, bew, beww
    for k in range(3): add(x, bleep(a - 2 * k - (k == 2), (.07, .07, .16)[k], (.20, .28, .14)[i % 3], (0, 0, -3)[k]), .23 + (.10, .12, .08)[i % 3] * k)
    add(x, whistle([(0, 880), (.43, 330)], .43, .06, .02, r) * env([(0, .3), (.4, 1), (.43, 0)], .43), .23, .20)
    add(x, _thunk(r, .3, (1.3, 1.5, 1.2, 1.6, 1.4, 1.15)[i]), .66, 1.1)
    add(x, rubber(r, 190, .2, .2, .08), .67, .5)
    return x


# ================================================================ black hole drain

def gurgle(r, d, lo, hi, rate=9, v=1.0):
    """Water that swallows air: the plughole of a full bathtub."""
    n = secs(d)
    f = glide([(0, lo), (d, hi)], d) if d else lo
    g = np.maximum(lp(white(r, n + 4800), rate)[4800:], 0)
    g = g / (g.max() + 1e-9)
    x = np.sin(phase(f * (1 + .9 * g))) * g ** .6 + .8 * svf(pink(r, n, -.7), f * 2.2, 3)[1] * g
    return x * v


@fx("drain_open", W, "Black hole drain: plop, somebody pulled the plug out of the beach.", 3, -23, 2, 400, 5,
    real=((.7, 1.4), (150, 1300), (0, .3), (.05, 1.1), "a very big bath plug"), note="On frame 1 of Drain_Open, the plug pops on frame 4", hits=(.125,))
def _(r, i):
    d = 1.1
    x = np.zeros(secs(d))
    f = (1, 1.15, .88)[i]
    add(x, squeak(r, [(0, 240 * f), (.12, 380 * f)], .12, .3, 700), 0, .4)
    add(x, plop(r, 150 * f, .22, 2.6), .125, 1.6)
    add(x, _pop(r, .5 * f), .125, 1.0)
    for k in range(4): add(x, modes([2600 * r.uniform(.9, 1.2), 3700], [.05, .03], [1, .4], .07, .0001), .15 + .05 * k, .22)       # the chain
    add(x, gurgle(r, .9, 210 * f, 330 * f, 11), .18, .9)
    return x


@fx("drain_loop", W, "Black hole drain: the beach goes down the drain. One loop per hole.", 1, -28, 2, loop=True, often=True, note="In 3D on the hole, for 3 to 4.5 s. Fade in 0.3 s, out 0.2 s")
def _(r, i):
    d = 4.0
    n = secs(d)
    t = tline(d)
    a = np.sin(TAU * 1.0 * t)
    x = loop_of(lambda s: gurgle(r, s, 235, 235, 8), d, .4) * 1.1
    w = loop_of(lambda s: pink(r, secs(s), -.9), d, .4)
    x += 1.0 * loop_filter(w, lambda y: svf(y, np.resize(330 + 110 * a, len(y)) if len(y) == n else np.concatenate([(330 + 110 * a)[-(len(y) - n):], 330 + 110 * a]), 3)[1]) * (.7 + .3 * a)
    x += .22 * (np.sin(TAU * 98 * t + 3 * a) + .5 * np.sin(TAU * 196 * t + 6 * a))       # it sings down there
    for k in range(4):
        for j in range(6):
            add_wrapped(x, modes([(2900, 3300, 3600)[(j + k) % 3]], [.05], [1], .08, .0001), k * 1.0 + .5 + .03 * j, .26 * np.sin(np.pi * (j + 1) / 7))        # a lost bracelet goes round
    return x


@fx("drain_close", W, "Black hole drain: the last things go down, a burp, and the plug is back.", 4, -22, 2, 400, 4,
    real=((1.2, 2.1), (110, 1100), (.1, 1.35), (.05, 1.6), "the end of a bath, and a big stomach"), note="On frame 1 of Drain_Close, the plug lands on frame 31", hits=(1.25,))
def _(r, i):
    d = 1.75
    x = np.zeros(secs(d))
    add(x, gurgle(r, .75, 260, (620, 720, 540, 800)[i], 16) * env([(0, .6), (.65, 1), (.75, 0)], .75), 0, 1.0)
    f = (92, 104, 82, 115)[i]                                      # buuurp
    b = giant(r, [(0, "@"), (.12, "o"), (.42, "a")], [(0, f), (.15, f * 1.25), (.45, f * .75)], [(0, 0), (.03, 1), (.35, .8), (.45, 0)], .45, .15, .05, .75, 31)
    add(x, b, .72, 1.1)
    add(x, _thunk(r, .4, 1.3), 1.25, 1.0)
    add(x, plop(r, 300, .12, .5), 1.25, .8)
    for k in range(3): add(x, plop(r, r.uniform(500, 800), .08, 1.7), 1.42 + .08 * k, .35)
    return x


# ================================================================ seagull swarm

@fx("gull_toss", W, "Seagull swarm: the spoon throws fries at the surfers.", 4, -31, 1, 200, 7, often=True,
    real=((.15, .6), (400, 2300), (0, .2), (.02, .4), "a wooden spoon and something flying"), note="On frame 5 of FryBox_Toss")
def _(r, i):
    x = np.zeros(secs(.42))
    add(x, modes(np.array([520, 860, 1390]) * (1, 1.1, .92, 1.2)[i], [.06, .04, .03], [1, .6, .3], .12, .0008), 0, 1)
    add(x, whoosh(r, .3, 500, (1900, 2200, 1700, 2400)[i], .3, 2, -.6), .01, .9)
    add(x, _caw(r, (980, 1080, 900, 1150)[i], .10, .3), .14, .35)
    return x


@fx("gull_dive", W, "Seagull swarm: a greedy gull swoops, bites and is off.", 9, -27, 3, 90, 8, often=True,
    real=((.4, .9), (600, 2600), (.05, .5), (.03, .7), "a gull that wants your fries"), note="On frame 1 of Gull_Snatch, the bite is on frame 7", hits=(.25,))
def _(r, i):
    d = .68
    x = np.zeros(secs(d))
    f = 760 * 2 ** ((i * 4 % 9) / 9)
    add(x, _caw(r, f, .17, .3), 0, .8)
    add(x, whoosh(r, .26, 400, 1700, .9, 1.5, -.7), 0, .5)
    q = f * 1.5
    q = f * (1.1, 1.5, .9, 1.3)[i % 4]
    add(x, modes([q, q * 1.5, q * 2.2], [.04, .025, .015], [1, .6, .25], .06, .0004), .25, 2.6)
    add(x, crunch(r, .09, 700, 700, 2300), .265, .16)                # crispy
    for k in range(2 + i % 2): add(x, _flap(r, 1.4, .08), .38 + .09 * k, .35)
    if i % 3 == 0: add(x, _caw(r, f * 1.12, .13, .3), .44, .55)
    return x


@fx("gull_squabble", W, "Seagull swarm: two gulls, one fry. About 1 throw in 8.", 3, -27, 1, 5000, 5,
    real=((.7, 1.5), (700, 2600), (0, 1.0), (.03, 1.2), "gulls behind a chip shop"))
def _(r, i):
    x = np.zeros(secs(1.25))
    at = 0
    for k in range(7):
        l = r.uniform(.08, .17)
        add(x, _caw(r, (820, 1010)[k % 2] * r.uniform(.94, 1.08), l, .3), at, r.uniform(.6, 1))
        at += l * r.uniform(.75, 1.05)
    return x


# ================================================================ crab crew

@fx("crab_out", W, "Crab crew: the toolbox flies open and the crew jumps out.", 4, -28, 1, 300, 5, often=True,
    real=((.35, .9), (500, 3300), (0, .4), (.01, .7), "a tool chest kicked open"), note="On frame 1 of Toolbox_Out, crabs on frames 4 and 7")
def _(r, i):
    x = np.zeros(secs(.7))
    for k in range(3):
        add(x, metal(r, 520 * 1.12 ** k * (1, 1.1, .93, 1.18)[i], 2700, 6, .07, .14, .0006), .045 * k, .65)
    for k in range(6): add(x, ratchet(r, .02, 1, r.uniform(2300, 3700)), .12 + r.exponential(.09), .55)
    for at in (.125, .25): add(x, squeak(r, [(0, 760), (.04, 1250), (.08, 1000)], .08, .15, 1900), at, .30)
    return verb(x, room(rng("toolbox"), .16, 2600, 4), .25)[:secs(.7)]


@fx("crab_run_loop", W, "Crab crew: many small feet and one loose spanner. One loop for the whole crew.", 1, -35, 1, loop=True, often=True)
def _(r, i):
    d = 9 / 24 * 8
    x = np.zeros(secs(d))
    for c in range(4):
        step = d / round(d / (.0625 * r.uniform(.93, 1.07)))
        f = r.uniform(1300, 2300)
        for k in range(int(round(d / step))):
            q = f * r.uniform(.92, 1.08)
            add_wrapped(x, modes([q, q * 1.6], [.010, .006], [1, .4], .02, .0001), k * step + c * .015, r.uniform(.3, 1))
    for k in range(5): add_wrapped(x, modes([2600, 3900], [.09, .05], [1, .5], .12, .0001), k * d / 5 + r.uniform(0, .3), .7)
    return x


@fx("crab_pinch", W, "Crab crew: got it. A quarter turn at a time. Ow.", 9, -28.5, 3, 90, 7, often=True,
    real=((.25, .7), (600, 3300), (0, .4), (.008, .5), "a ratchet spanner"), note="On frame 7 of Crab_Pinch")
def _(r, i):
    x = np.zeros(secs(.46))
    f = 2050 * 2 ** ((i * 4 % 9) / 13)
    q = 640 * 2 ** ((i * 2 % 9) / 8)
    add(x, modes([q, q * 1.5, q * 2.3], [.03, .02, .015], [1, .8, .5], .06, .0003), 0, 1.0)
    a, b = ((5, 5), (3, 6), (7, 4), (4, 4), (6, 6))[i % 5]
    add(x, ratchet(r, .02 * a, a, f), .06, .75)
    add(x, ratchet(r, .02 * b, b, f * 1.1), .10 + .02 * a + .02, .75)
    if i % 3 == 1:
        add(x, squeak(r, [(0, 1100), (.03, 1500), (.06, 1300)], .06, .15, 2100), .36, .4)
    return verb(x, room(rng("toolbox"), .16, 2600, 4), .15)[:secs(.46)]


@fx("crab_king", W, "Crab crew: the king himself. A much bigger spanner.", 3, -23, 1, 600, 5,
    real=((.5, 1.1), (300, 2500), (0, .5), (.03, .9), "a garage and a proud small king"), note="On frame 7 of King_Pinch, level 5")
def _(r, i):
    x = np.zeros(secs(.95))
    f = (1, 1.12, .9)[i]
    add(x, modes(f * np.array([330, 540, 860, 1320]), [.10, .07, .05, .03], [1, .8, .6, .4], .2, .0007), 0, 1.4)
    add(x, _thunk(r, .3, 1.5), 0, .7)
    add(x, ratchet(r, .22, 8, 1500 * f), .10, 1.0)
    for k, m in enumerate((("e4", "b4"), ("g4", "d5"), ("d4", "a4"))[i]):       # his fanfare fits in one breath
        add(x, tuba(midi(m), .14 if k == 0 else .26, .6, .9), .40 + .15 * k, .40)
    return x


# ================================================================ sharknado

@fx("sharknado_start", S, "Shark-go-round: the swing ride starts up, tickets please.", 2, -20, 1, 500, 0,
    real=((.9, 1.7), (250, 1600), (.2, 1.3), (.05, 1.4), "a fairground ride waking up"), note="On frame 1 of Sharknado_Appear. Start the loop 1.0 s later, on a beat if you can")
def _(r, i):
    d = 1.4
    x = np.zeros(secs(d))
    for k in range(3): add(x, modes([1568, 3136, 4700], [.25, .12, .06], [1, .4, .2], .3, .0002), .07 * k, .40)      # ding ding ding
    q = (1, 1.12)[i]
    for det in (0, .08):
        t = tline(.95)
        f = glide([(0, 90 * q), (.9, 392 * q), (.95, 392 * q)], .95) * 2 ** (det / 12)
        add(x, lp(np.tanh(1.5 * (np.sin(phase(f)) + .5 * np.sin(phase(2 * f)) + .4 * np.sin(phase(3 * f)))), 2600) * env([(0, .2), (.8, 1), (.95, 0)], .95), .10, .22)
    add(x, svf(pink(r, secs(d), -.8), q * glide([(0, 200), (1.0, 900), (d, 700)], d), 2.4)[1] * env([(0, .1), (1.0, 1), (d, 0)], d), 0, 1.1)
    add(x, splash(r, 1.4, .8, .8), .15, .35)
    return x


RIDE = "e4 g4 b4 e5 d5 b4 g4 b4 | a4 c5 e5 a5 g5 e5 c5 a4 | b4 d5 g5 b5 a5 g5 d5 b4 | a4 g4 f#4 a4 b4 - - -"


@fx("sharknado_loop", S, "Shark-go-round: the sharks are having the best day of their lives. One loop for all tornadoes.", 1, -23.5, 1, loop=True, prio="high",
    note="6 s, four bars of the battle music, like the ride. Fade in 0.2 s, out 0.5 s. shark_bite as before for each bite")
def _(r, i):
    d = 16 * BEAT
    x = np.zeros(secs(d))
    for e in tune(RIDE):                                           # the organ in the middle of the ride, blown by the wind
        for det, v in ((0, 1), (.09, .6)):
            add_wrapped(x, lp(organ(e["n"] + 12 + det, e["len"] * BEAT * .8, .8, .25, 5.5), 3800, 1), e["b"] * BEAT, .42 * v)
    for k, (root, up) in enumerate(((40, 7), (45, 7), (43, 7), (47, 6))):
        for q in range(4):
            add_wrapped(x, tuba(root + (up + (12 if q == 3 else 0) if q % 2 else 0), .18, .85, .2), (4 * k + q) * BEAT, .38)
    w = loop_of(lambda s: _wind(r, s, 4 / d * round(1.0 * d / 4), 300, 760), d, .5)
    x += 1.0 * w
    for k in range(5):                                             # yeah! wooo! somebody is not well
        f = (330, 270, 390, 300, 240)[k]
        v = say(r, [(0, "w"), (.12, "ouaio"[k]), (.6, "uuaou"[k])], [(0, f), (.2, f * 1.6), (.6, f * 1.1)], [(0, 0), (.05, 1), (.45, .8), (.6, 0)], .6, .95, .2, .02, trill=.3, trill_hz=8)
        add_wrapped(x, lp(v, 3200, 1), k * d / 5 + r.uniform(0, .4), .30)
    return x


@fx("sharknado_end", S, "Shark-go-round: the ride is over, please leave your shark in the seat.", 2, -23, 1, 500, 0,
    real=((.8, 1.6), (200, 1500), (0, .6), (.05, 1.3), "a fairground organ losing its air"), note="On frame 1 of Sharknado_Vanish")
def _(r, i):
    d = 1.3
    x = np.zeros(secs(d))
    for det in (0, .10):
        f = glide([(0, (392, 440)[i]), (1.0, 80)], 1.0) * 2 ** (det / 12)
        add(x, lp(np.tanh(1.5 * (np.sin(phase(f)) + .5 * np.sin(phase(2 * f)) + .4 * np.sin(phase(3 * f)))), 2300) * env([(0, 1), (.7, .6), (1.0, 0)], 1.0), 0, .24)
    add(x, svf(pink(r, secs(1.0), -.8), glide([(0, 800), (1.0, 220)], 1.0), 2.4)[1] * env([(0, 1), (1.0, 0)], 1.0), 0, .9)
    for k in range(3): add(x, splash(r, .7, .4, .8), .55 + .16 * k, .35)
    return x


# ================================================================ meteor shower

@fx("shower_fire", S, "Meteor shower: T-rex finally gets to throw them. Five coconuts.", 4, -24, 1, 500, 5, often=True,
    real=((.7, 1.3), (110, 1000), (.05, .9), (.05, 1.0), "five hands on five bamboo tubes, and a very small roar"), note="On frame 1 of RexMortar_Fire, shots on frames 5, 10, 15, 20 and 25", hits=(.13,))
def _(r, i):
    d = 1.15
    x = np.zeros(secs(d))
    v = say(r, [(0, "r"), (.1, "a"), (.42, "e")], [(0, 300), (.12, 460), (.45, 330)], [(0, .3), (.06, 1), (.38, .8), (.45, 0)], .45, 1.45, .3, .03, trill=.5, trill_hz=34)
    add(x, lp(v, 4200, 1), 0, .22)
    base = (112, 140, 98, 126)[i]
    for k in range(5):
        t = tline(.22)
        f = base * ((1, 1.12, 1.25, 1.12, 1.5), (1.5, 1.25, 1.12, 1.25, 1), (1, 1.25, 1, 1.25, 1.5), (1.25, 1, 1.12, 1.5, 1.33))[i][k]
        y = np.sin(phase(f * (1 + .8 * np.exp(-t / .013)))) * np.exp(-t / .06) + .5 * modes(f * np.array([3, 5]), [.09, .05], [1, .5], .22, .0012)
        add(x, y + .4 * lp(white(r, len(t)), 1600) * np.exp(-t / .010), .13 + .167 * k, .9)
    return x


@fx("shower_fall", S, "Meteor shower: a giant coconut comes down on a cocktail umbrella.", 4, -30, 2, 200, 6, often=True,
    real=((.6, 1.1), (300, 1700), (.2, .95), (.02, .8), "a burning paper umbrella"), note="0.8 s, ends with the landing")
def _(r, i):
    d = .85
    n = secs(d)
    x = svf(pink(r, n, -.8), (1, 1.35, .75, 1.15)[i] * glide([(0, 950), (d, 380)], d), (1.4, 2.4, 1.1, 1.8)[i])[1] * env([(0, .1), (.75, 1), (d, .1)], d, 1.4) * 1.4
    x += .30 * whistle([(0, (1100, 1250, 980, 1180)[i]), (d, 420)], d, .05, .03, r) * env([(0, 0), (.2, .6), (.8, 1), (d, 0)], d)
    fl = np.maximum(np.sin(phase(np.full(n, 26.0))), 0) ** 3
    return x + .35 * bp(white(r, n), 900, 3300) * fl * env([(0, .3), (.8, 1), (d, 0)], d)


@fx("shower_land", S, "Meteor shower: the coconut lands, and becomes a cocktail.", 8, -25, 3, 110, 6, often=True,
    real=((.7, 1.4), (90, 1100), (0, .06), (.05, 1.1), "a barrel dropped on a beach, then a straw"), note="On frame 1 of Coco_Land. Straw on frame 8, umbrella on frame 12", hits=(0,))
def _(r, i):
    d = 1.05
    x = np.zeros(secs(d))
    f = 2 ** ((i * 3 % 8) / 7 - .45)
    t = tline(.5)
    add(x, 1.7 * np.sin(phase(f * (52 + 105 * np.exp(-t / .028)))) * np.exp(-t / .11), 0)
    add(x, modes(f * np.array([210, 345, 540, 800]), [.13, .10, .07, .04], [1, .8, .5, .3], .3, .0010), 0, 1.0)
    add(x, lp(white(r, secs(.2)), 900) * np.exp(-tline(.2) / .035), 0, .9)
    add(x, plop(r, 520 * f, .08, 2.2), .235, .9)                   # the straw
    add(x, _flap(r, 1.8, .10), .36, .8)                            # the umbrella
    add(x, modes([3100 * f ** .3], [.10], [1], .12, .0001), .40, .30)
    if i % 3 == 0:                                                 # slurp
        s = tline(.3)
        add(x, svf(pink(r, len(s), -.4), glide([(0, 700), (.3, 1700)], .3), 4)[1] * (.5 + .5 * np.sin(TAU * 27 * s)) * np.sin(np.pi * s / .3), .62, .8)
    return x


# ================================================================ fire tornado

@fx("fire_tornado_start", S, "Fire tornado: she enters. Heads turn.", 2, -20, 1, 500, 0,
    real=((.9, 1.8), (150, 1900), (0, 1.4), (.05, 1.6), "a gas fire, a roll of castanets and a stamp"), note="On frame 1 of FireTornado_Appear. Start the loop 1.0 s later, on a beat if you can")
def _(r, i):
    d = 1.5
    x = np.zeros(secs(d))
    add(x, whoomp(r, .9, (1, 1.5)[i], 1.0), .05)
    at, k = (.10, .22)[i], 0
    while at < .95:                                                # a roll that gets faster
        add(x, castanet(r, (1, 1.12)[k % 2]), at, .4 + .5 * at)
        at += .085 * .93 ** k + .018
        k += 1
    for at, v in ((1.0, 1), (1.1875, .8)): add(x, _thunk(r, .25, 1.5), at, v); add(x, clap(int(at * 9), 1, 7), at, .8 * v)
    return x


def castanet(r, f=1.0):
    """A flip-flop used as a castanet: wood with some rubber in it."""
    q = 1250 * f * r.uniform(.96, 1.04)
    return modes([q, q * 1.48, q * 2.35, q * 3.0], [.030, .022, .015, .012], [1, .8, .6, .4], .06, .0002)


@fx("fire_tornado_loop", S, "Fire tornado: she dances until everybody has to dance along. One loop for all of them.", 1, -25.5, 1, loop=True, prio="high",
    note="6 s, four bars of the battle music. Fade in 0.2 s, out 0.4 s")
def _(r, i):
    d = 16 * BEAT
    x = np.zeros(secs(d))
    s = BEAT / 2
    x += 1.5 * loop_of(lambda q: hp(burner(r, q, 210, 700, 7, .35), 70), d, .4)
    # twelve steps with the accents of the south, written out over four bars: 3 + 3 + 2, 2 + 2 + 2 + 2
    for bar in range(4):
        accent = (0, 3, 6) if bar % 2 == 0 else (0, 2, 4, 6)
        for k in range(8):
            v = 1 if k in accent else .38
            add_wrapped(x, castanet(r, (1, 1.12)[k % 2]), (8 * bar + k) * s, .85 * v)
            if k % 2 == 1: add_wrapped(x, castanet(r, 1.05), (8 * bar + k + .5) * s, .28)
            if k in accent: add_wrapped(x, clap(k + bar, .9, 5), (8 * bar + k) * s, .55)
        add_wrapped(x, _thunk(r, .25, 1.5), 8 * bar * s, .9)
    ev = [dict(t=b * BEAT + .002, dur=l * BEAT, n=n, v=.8) for b, n, l in ((0, 64, 1.5), (1.5, 65, 1.5), (3, 67, 1), (4, 65, .5), (4.5, 64, .5), (5, 62, 1), (6, 64, 2), (8, 67, 1.5), (9.5, 69, 1.5), (11, 71, 1), (12, 69, .5), (12.5, 67, .5), (13, 65, 1), (14, 64, 2))]
    g = string(ev + [{**e, "t": e["t"] + d} for e in ev], 2 * d, soft=.6, ring=1.4, damp=.26, pick=.2, pickup=.3, noise=.08, seed=12)[secs(d):2 * secs(d)]          # a nylon guitar, E F G F E
    x[:len(g)] += g / (np.sqrt(np.mean(g ** 2)) + 1e-9) * .16
    return x


@fx("fire_tornado_end", S, "Fire tornado: a deep curtsy, and she goes out.", 2, -22.5, 1, 500, 0,
    real=((.8, 1.7), (200, 2100), (0, .9), (.05, 1.4), "a last stamp and a candle blown out"), note="On frame 1 of FireTornado_Vanish")
def _(r, i):
    d = 1.4
    x = np.zeros(secs(d))
    for k, at in enumerate(((0, .1875, .28, .375), (0, .09, .1875, .235, .28, .33, .375))[i]):
        add(x, castanet(r, (1, 1.2)[i] * (1 + .06 * k)), at, .9)
    add(x, _thunk(r, .4, 1.3), .375, 1.1); add(x, clap(3, 1, 9), .375, .9)
    s = svf(pink(r, secs(.8), -.5), glide([(0, (1500, 1800)[i]), (.8, 420)], .8), 1.5)[1] * env([(0, 0), (.05, 1), (.8, 0)], .8, 1.4)
    add(x, s, .45, 1.1)
    for k in range(4): add(x, clap(k + 5, .7, 4), .80 + .11 * k, .30)
    return x


# ================================================================ nuclear ducks

@fx("nuke_tub", S, "Nuclear ducks: the bathtub blows out five giant bubbles.", 4, -26, 1, 500, 0, often=True,
    real=((.7, 1.3), (200, 1500), (.1, 1.0), (.05, 1.0), "a bathtub used as a bubble pipe"), note="On frame 1 of BathTub_Fire, bubbles on frames 9, 13, 17, 21 and 25", hits=(.27,))
def _(r, i):
    d = 1.1
    x = .5 * bubbles(r, d, 260 * env([(0, .5), (.9, 1), (d, 0)], d), .0016, .006)
    line = ((64, 67, 69, 71, 74), (74, 71, 69, 67, 64), (67, 71, 69, 74, 76), (64, 69, 67, 71, 76))[i]
    for k, m in enumerate(line):
        t = tline(.17)
        f = float(hz(m)) * (1 + .4 * t / .17) * (1 + .12 * np.sin(TAU * 16 * t))
        add(x, np.sin(phase(f)) * np.sin(np.pi * t / .17) ** .7, .27 + .133 * k, .60)
    return x


@fx("nuke_fuse", S, "Nuclear ducks: the bubble pops, the duck spits out its plug and swells up in three gulps.", 6, -26, 2, 180, 5, often=True,
    real=((1.2, 1.5), (300, 1900), (.1, 1.35), (.01, 1.3), "a squeaky toy being pumped up"), note="On frame 1 of Duck_Fuse. nuke_boom follows on frame 41, 1.33 s later", hits=(.57,))
def _(r, i):
    d = 1.34
    x = np.zeros(secs(d))
    f = 2 ** ((i * 5 % 6) / 6 - .4)
    add(x, _pop(r, 1.4), 0, .40)
    add(x, squeak(r, [(0, 520 * f), (.05, 760 * f), (.10, 600 * f)], .10, .15, 1400), .17, .6)
    add(x, _pop(r, .9), .57, .8); add(x, plop(r, 420 * f, .08, 2.4), .57, .7)
    for k, at in enumerate((.66, .88, 1.08)):                      # glup, glup, GLUP
        q = ((190, 270, 390), (190, 330, 300), (210, 240, 420))[i % 3][k] * f
        t = tline(.18)
        add(x, np.sin(phase(q * (1 + .9 * t / .18))) * np.sin(np.pi * t / .18) ** .8, at, .6 + .2 * k)
        add(x, squeak(r, [(0, q * 2.4), (.12, q * 3.6)], .13, .12, 1500), at + .02, .30 + .1 * k)
    return x


@fx("nuke_boom", S, "Nuclear ducks: an even bigger duck, made of foam.", 8, -22.5, 3, 130, 5, often=True, prio="high",
    real=((.9, 1.7), (80, 1100), (0, .08), (.08, 1.4), "a bath tipped over a bass drum, and a quack"), note="On frame 1 of FoamDuck_Boom", hits=(0,))
def _(r, i):
    d = 1.35
    x = np.zeros(secs(d))
    f = 2 ** ((i * 3 % 8) / 8 - .4)
    t = tline(.7)
    add(x, 1.7 * np.sin(phase(f * (48 + 80 * np.exp(-t / .045)))) * np.exp(-t / .17), 0)
    add(x, lp(white(r, secs(.5)), 700) * np.exp(-tline(.5) / .09), 0, 1.1)
    q = 250 * 2 ** ((i * 5 % 8) / 10 - .3)
    l = (.34, .24, .42, .30)[i % 4]
    add(x, squeak(r, [(0, q), (.08, q * (1.45, 1.8, 1.25)[i % 3]), (l, q * .8)], l, .12, 950), .07, (.75, 1.0, .6, .85)[i % 4])          # QUACK
    s = foam(r, secs(1.2), 150, .8, -.9)
    add(x, bp(s, 500, 3000) * env([(0, 0), (.08, 1), (1.2, 0)], 1.2, 1.6), .05, .40)
    add(x, bubbles(r, 1.1, 1100 * env([(0, 0), (.1, 1), (1.1, 0)], 1.1), .0008, .003), .12, .9)      # squeaky clean
    return x
