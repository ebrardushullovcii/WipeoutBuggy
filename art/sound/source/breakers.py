"""Tower breakers, and what happens to the towers: in trouble, knocked out, repaired."""
from effects import *
from effects import _thunk, _pop
from weapons import rubber, tuba
from bosses import giant
from towers import arc

BRK, TRB = "Tower breakers", "Tower trouble"


def bruiser(r, vowels, pitch, dur, amps=None, breath=.2, trill=.0):
    """The breaker's voice: a gym on two legs. Between the surfers and Tiny."""
    a = amps or [(0, 0), (.02, 1), (dur * .6, .8), (dur, 0)]
    return lp(say(r, vowels, pitch, a, dur, .9, breath, .02, trill=trill, trill_hz=25, open_q=.62), 4000, 1)


def planks(r, d=.5, f=1.0):
    """A tower takes a hit: thick wood, painted steel and loose bolts."""
    x = modes(f * np.array([148, 236, 371, 560, 830]), [.20, .15, .10, .07, .04], [1, .9, .6, .4, .2], d, .0014)
    x += .5 * lp(white(r, len(x)), 1600) * np.exp(-tline(d) / .010)
    x += .30 * metal(r, 420 * f, 2300, 9, .12, d, .0008)
    for k in range(4):
        add(x, metal(r, 2600, 4200, 3, .05, .1, .0004), .05 + r.exponential(.07), .16)
    return x


def ship_bell(f, v=1.0, d=.7):
    """Small brass bell. Its overtones sit at 3 to 4.5 kHz, where the fight leaves room."""
    return modes(f * np.array([1, 2.0, 2.41, 3.0]), [.55, .30, .20, .12], [1, .55, .5, .28], d, .0004) * v


# ================================================================ tower breakers

@fx("breaker_step", BRK, "A tower breaker stomps along.", 8, -25, 3, 110, 6, often=True,
    real=((.15, .6), (70, 1000), (0, .05), (.03, .4), "a heavy man in flip-flops"), note="Every 0.33 s per breaker, on both steps of Run. For the 3 closest ones")
def _(r, i):
    d = .38
    t = tline(d)
    f = 2 ** ((i * 3 % 8) / 8 - .4)
    x = 1.3 * np.sin(phase(f * (66 + 80 * np.exp(-t / .02)))) * np.exp(-t / .055)
    x += .7 * modes(f * np.array([140, 215, 330]), [.09, .06, .04], [1, .7, .4], d, .002)
    add(x, bp(white(r, secs(.07)), 420 * f, 1900 * f, 1) * np.exp(-tline(.07) / .009), .05 + .007 * i, 1.1)
    return x


@fx("breaker_growl", BRK, "A breaker has picked a tower: a cocky 'hrrm'.", 5, -21, 1, 1500, 6, prio="high",
    real=((.4, 1.1), (200, 1500), (0, .7), (.04, .9), "a wrestler warming up"), note="When one comes within 40 m of a tower, then about every 5 s")
def _(r, i):
    v = ("ra", "mo", "re", "ua", "ho")[i].replace("h", "@")
    d = (.7, .6, .8, .65, .55)[i]
    f = (118, 104, 128, 110, 136)[i]
    x = bruiser(r, [(0, v[0]), (d * .4, v[1]), (d, v[1])], [(0, f), (d * .35, f * 1.3), (d, f * .85)], d, [(0, 0), (.08, .8), (d * .7, 1), (d, 0)], .3, .5)
    if i % 2 == 0:                                                 # cracks his knuckles
        for k in range(3):
            add(x, click(r, 1150 + 140 * k), .10 + .07 * k, .30)
    return x


@fx("breaker_smash", BRK, "A breaker winds up and slams both fists into a tower.", 5, -18.5, 2, 180, 5, prio="high",
    real=((1, 1.7), (100, 1300), (.6, .95), (.05, .9), "a sledgehammer on a wooden shed"), note="On frame 1 of Attack, the hit comes on frame 25. Includes the tower's own crack, so don't add tower_hit", hits=(.8,))
def _(r, i):
    d = 1.4
    x = np.zeros(secs(d))
    f = (104, 118, 96, 126, 110)[i]
    add(x, bruiser(r, [(0, "@"), (.55, "o"), (.78, "a")], [(0, f), (.5, f * 1.4), (.78, f * 2.1)], .80, [(0, .3), (.45, .6), (.74, 1), (.80, 0)], .25, .25), 0, .55)
    add(x, whoosh(r, .3, 200, 1300, .85, 1.3, -.8), .52, .9)
    add(x, _thunk(r, .5, (1.0, 1.12, .9, 1.2, 1.05)[i]), .80, 1.3)
    add(x, planks(r, .55, (1.0, 1.15, .88, 1.28, .95)[i]), .80, 1.2)
    return x


@fx("breaker_hit", BRK, "A tower breaker is hit: solid muscle.", 6, -25, 3, 80, 7, often=True,
    real=((.12, .5), (120, 1100), (0, .04), (.03, .4), "a punch bag"))
def _(r, i):
    d = .3
    t = tline(d)
    f = 2 ** ((i * 5 % 6) / 5 - .4)
    x = 1.1 * np.sin(phase(f * (112 + 120 * np.exp(-t / .012)))) * np.exp(-t / .045)
    return x + 1.0 * bp(white(r, len(t)), 260 * f, 1300 * f, 1) * np.exp(-t / (.008 + .003 * i)) + (.2, .6, .3, .7, .4, .5)[i] * modes(f * np.array([330, 520]), [.07, .05], [1, .6], d, .0014)


@fx("breaker_voice_hurt", BRK, "'Hey!' and 'oof' from a tower breaker. About 1 hit in 6.", 5, -23, 1, 400, 7,
    real=((.15, .6), (250, 1700), (0, .3), (.03, .5), "an annoyed strong man"))
def _(r, i):
    v, d, f = (("ea", .28, 190), ("ou", .24, 165), ("@m", .30, 150), ("ae", .26, 205), ("uo", .34, 175))[i]
    return bruiser(r, [(0, v[0]), (d, v[1])], [(0, f), (.06, f * 1.4), (d, f * .8)], d)


@fx("breaker_wipeout", BRK, "A tower breaker is beaten: he flips over and lands like a piano.", 5, -19, 2, 150, 5, prio="high",
    real=((1.4, 2.2), (90, 1300), (.8, 1.0), (.05, 1.2), "a wrestler falling into a pool"), note="On frame 1 of both wipeouts, he lands 0.87 s later", hits=(.87,))
def _(r, i):
    d = 1.9
    x = np.zeros(secs(d))
    add(x, bp(foam(r, secs(.2), 200), 300, 1800) * env([(0, 1), (.2, 0)], .2), 0, .30)            # his flip-flops lose the road
    add(x, rubber(r, 120, .2, .1, .1), .13, .35)
    f = (190, 215, 170, 235, 200)[i]
    v = ("oa", "ua", "ao", "ia", "wo")[i]
    add(x, bruiser(r, [(0, v[0]), (.2, v[1]), (.74, "u")], [(0, f), (.18, f * 1.75), (.5, f * 1.4), (.76, f * .9)], .76, [(0, 0), (.05, 1), (.68, .8), (.76, 0)], .2, .3), .05, .75)
    add(x, _thunk(r, .6, (.8, .9, .74, .98, .85)[i]), .87, 1.5)
    add(x, splash(r, (2.2, 2.8, 2, 3, 2.5)[i], 1.0, .75, 1.0, 1.0), .875, .75)
    add(x, _thunk(r, .3, 1.2), 1.07, .4)
    add(x, bruiser(r, [(0, "u"), (.25, "m")], [(0, 130), (.25, 95)], .25), 1.28, .25)
    return x


# ================================================================ towers in trouble

@fx("tower_alarm", TRB, "A tower is being smashed. Heard everywhere on the map.", 2, -17.5, 1, 2500, 0, prio="high",
    real=((.8, 1.8), (700, 2600), (0, .8), (.05, 1.4), "a brass ship's bell"),
    note="2D at full volume, only panned to the side where the tower is. On the first smash, then every 6 s per tower while it goes on")
def _(r, i):
    d = 1.5
    x = np.zeros(secs(d))
    f = (1245, 1397)[i]
    for k, (at, v) in enumerate(((0, 1), (.13, .8), (.26, .9), (.52, 1), (.65, .85))):              # ding-ding-ding, ding-ding
        add(x, ship_bell(f * (1, 1, 1, .84, .84)[k], v), at, 1)
    add(x, planks(r, .4), 0, .40)
    add(x, planks(r, .4, 1.1), .52, .40)
    return x


@fx("tower_hit", TRB, "Other surfers hit a tower.", 6, -24, 2, 160, 7,
    real=((.12, .6), (180, 1500), (0, .04), (.03, .45), "a kick against a wooden shed"))
def _(r, i):
    return planks(r, .42, 2 ** ((i * 5 % 6) / 9))


TOWER = "1 water cannon, 2 freezer, 3 giant fan, 4 lightning tower. The decoy, ramp tower, whirlpool, lighthouse and lifeguard post have their own _knocked sound"


@fx("tower_knocked", TRB, "A tower is knocked out: it groans, sags and switches off.", 4, -15.5, 1, 300, 0, prio="high", per="by tower",
    real=((2.2, 3.4), (90, 1300), (0, 1.0), (.08, 2.8), "a big machine that gives up"), note=TOWER + ". 2D like tower_alarm, turn the music down by 3 dB for 1.5 s", hits=(0,))
def _(r, i):
    d = 3.0
    x = np.zeros(secs(d))
    add(x, _thunk(r, .7, .85), 0, 1.3)
    add(x, planks(r, .7, .85), 0, 1.1)
    for k, at in enumerate((.45, .72, .92, 1.06)):                 # it rocks and comes to rest
        add(x, planks(r, .35, .8 + .06 * k), at, .50 * .75 ** k)
        add(x, _thunk(r, .3, 1.1), at, .45 * .75 ** k)
    b = .30
    if i == 0:                                                     # the pressure drops, the pipe gurgles
        g = tline(1.7)
        add(x, svf(foam(r, len(g), 90), glide([(0, 1700), (1.7, 260)], 1.7), 1.8)[1] * env([(0, 1), (1.7, 0)], 1.7), b, .9)
        add(x, giant(r, [(0, "o"), (1.1, "u")], [(0, 165), (.2, 185), (1.1, 78)], [(0, 0), (.08, 1), (.9, .7), (1.1, 0)], 1.1), b, .65)
        for k in range(6): add(x, plop(r, 420 * .86 ** k, .13, .7), 1.35 + .16 * k, .6)
    elif i == 1:                                                   # the fridge shudders and stops, the penguin sighs
        m = glide([(0, 100), (.7, 88), (1.3, 30)], 1.3)
        add(x, np.tanh(2 * np.sin(phase(m))) * (.6 + .4 * np.sin(TAU * 13 * tline(1.3))) * env([(0, 1), (1.0, .8), (1.3, 0)], 1.3), b, .45)
        for k in range(9): add(x, modes([1900 * r.uniform(.8, 1.5), 3400], [.09, .05], [1, .4], .15, .0004), b + .12 * k + r.uniform(0, .05), .22)
        add(x, lp(say(r, [(0, "e"), (.7, "u")], [(0, 330), (.15, 380), (.7, 200)], [(0, 0), (.1, 1), (.5, .5), (.7, 0)], .7, 1.1, .6), 2800), 1.65, .55)
    elif i == 2:                                                   # the blades run out, 'oh dear'
        spin = glide([(0, 16), (1.8, 2)], 1.8)
        chop = np.maximum(np.sin(phase(spin)), 0) ** 3
        add(x, bp(pink(r, len(chop), -.8), 180, 1500) * chop * env([(0, 1), (1.8, .3)], 1.8), b, 1.3)
        add(x, giant(r, [(0, "o"), (.35, "e"), (.8, "a")], [(0, 180), (.12, 235), (.3, 170), (.45, 190), (.8, 110)], [(0, 0), (.04, 1), (.3, .3), (.4, .9), (.8, 0)], .8), 1.15, .60)
    else:                                                          # fizz, a last spark, the teeth stop chattering
        add(x, arc(r, 1.5, 90, 1500, 1.0, points=[(0, 170), (1.5, 24)]) * env([(0, 1), (1.5, .5)], 1.5), b, 1.1)
        add(x, np.sin(phase(glide([(0, 480), (1.5, 60)], 1.5))) * env([(0, .8), (1.5, 0)], 1.5), b, .35)
        for k in range(8): add(x, click(r, 1150), 1.3 + .05 * k * (1 + .22 * k), .32)
        add(x, bruiser(r, [(0, "i"), (.5, "e")], [(0, 420), (.5, 210)], .5), 1.2, .28)
    return x


@fx("tower_down_loop", TRB, "A knocked-out tower drips, creaks and lets off steam, so you can find it.", 1, -27.5, 2, loop=True, note="In 3D on the tower, up to 60 m")
def _(r, i):
    d = 4.0
    x = np.zeros(secs(d))
    for k in range(2):
        s = svf(foam(r, secs(.7), 110, .5, -.4), 2300, 1.3)[1] * env([(0, 0), (.06, 1), (.7, 0)], .7, 1.4)
        add_wrapped(x, s, .3 + 2.0 * k, .55)
    for k in range(3):
        n = secs(.55)
        f = glide([(0, 75), (.3, 120), (.55, 85)], .55) * (1 + .08 * wobble(r, n, 12))
        p = np.diff(np.floor(phase(f) / TAU), prepend=0) > 0
        c = signal.fftconvolve(p * r.uniform(.5, 1, n), modes([360, 820, 1500], [.03, .025, .02], [1, .7, .4], .05, .0003))[:n]
        add_wrapped(x, c * np.sin(np.pi * tline(.55) / .55), 1.1 + 1.33 * k, .55)
    for k in range(7):
        add_wrapped(x, plop(r, r.uniform(500, 900), .08, 1.6), k * d / 7 + r.uniform(0, .3), .30)
    return x


@fx("tower_repair_park", TRB, "You park next to a broken tower: the free repair. Exactly 3 s, the last second counts up.", 1, -20, 1, 0, 0, prio="high",
    real=((2.9, 3.2), (300, 2200), (.1, 2.95), (.02, 2), "a pit stop"), note="Start when the buggy stands still. If you leave, fade out in 0.15 s. At 3 s play tower_repair_done", hits=(2.0, 2.33, 2.67))
def _(r, i):
    d = 3.05
    x = np.zeros(secs(d))
    add(x, bp(pink(r, secs(.12)), 700, 3500), 0, .10)
    for at, count in ((.08, 8), (.78, 6), (1.42, 8)):              # impact wrench
        for k in range(count):
            add(x, metal(r, 800, 3000, 6, .035, .07), at + .037 * k, .32)
            add(x, click(r, 430), at + .037 * k, .14)
    for at in (.50, .62, 1.12, 1.24, 1.80):                        # hammer
        add(x, modes([590, 1480, 2550], [.12, .08, .05], [1, .6, .3], .2, .0005), at, .60)
        add(x, _thunk(r, .2, 1.8), at, .30)
    for k, m in enumerate(("g4", "b4", "d5")):                     # three, two, one
        add(x, marimba(midi(m), .4), 2.0 + k / 3, 1.5)
        add(x, vibes(midi(m), .35), 2.0 + k / 3, .8)
        for j in range(4): add(x, click(r, 900 * 1.12 ** k), 2.0 + k / 3 + .055 * j, .25)
    return x


def _happy(r, x, b, i):
    """The tower stands up straight again and shakes itself."""
    add(x, _thunk(r, .5, 1.05), b, 1.0)
    add(x, planks(r, .4, 1.15), b, .5)
    add(x, chord(("g", (50, 57, 62, 66, 69, 74))[i], 1.3, .8, .010, .45), b, .9)
    for k, m in enumerate((("g5", "b5", "d6"), ("a5", "d6", "f#6"))[i]):
        add(x, vibes(midi(m), .8), b + .09 * k, .55)
        add(x, marimba(midi(m) - 12, .4), b + .09 * k, .6)
    add(x, boing(r, (190, 215)[i], .45, 14, .3), b + .06, .28)
    return x


@fx("tower_repair_done", TRB, "The tower works again.", 2, -17.5, 1, 200, 0, prio="high",
    real=((.9, 1.8), (150, 1700), (0, .5), (.05, 1.4), "a happy clank and a chord"), hits=(0,))
def _(r, i):
    return _happy(r, np.zeros(secs(1.5)), 0, i)


@fx("tower_repair_paid", TRB, "You pay XP: the repair happens at once.", 2, -17.5, 1, 200, 0,
    real=((1.2, 2.4), (150, 1800), (.4, .9), (.05, 1.6), "coins, a very fast mechanic, a chord"), note="On the click. The tower is fixed after 0.5 s", hits=(.5,))
def _(r, i):
    x = np.zeros(secs(2.0))
    for k in range(5):                                             # your XP flies over
        f = float(hz((91, 88, 86, 83, 79)[k]))
        add(x, modes([f, f * 2], [.12, .06], [1, .2], .15, .0006), .045 * k, .35)
    for k in range(9):
        add(x, metal(r, 800, 3000, 6, .03, .06), .14 + .036 * k, .28)
    return _happy(r, x, .5, i)
