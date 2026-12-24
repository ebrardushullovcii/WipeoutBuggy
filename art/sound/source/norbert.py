"""Norbert, a narwhal who works as a signpost and guides tourists. He knows the way to everything, and it's always left.
His arrow creaks like a farm gate, his signs are thin tin, and the number 9 is a very old bus with very good brakes."""
from effects import *
from effects import _thunk, _pop, _flap
from bosses import diesel, horns, plank, quake
from ouch import chatter, speak
from racing import creak, people
from weapons import rubber
from weapons2 import ratchet

NORBERT = "Norbert"


def guide(r, vowels, heights, d, v=1.0, f=118):
    """A patient voice from a very large head: he has said this four hundred times today."""
    x = say(r, vowels, [(t, f * h) for t, h in heights], [(0, .1), (min(.03, d * .2), 1), (d * .8, .85), (d, 0)], d, .84, .14, .014, open_q=.58)
    return lp(peak_eq(peak_eq(x, 420, 3, 1.3), 1250, 4, 1.6), 3000, 1) * v


def says(r, syl, f=118):
    return speak(r, syl, lambda r, w, h, d: guide(r, w, h, d, 1, f))


def tin(r, f=1.0, d=.6, v=1.0):
    """A road sign: a sheet of metal that wobbles while it rings."""
    x = modes(np.array([310, 505, 790, 1180, 1730]) * f, [.26, .20, .15, .09, .05], [1, .9, .6, .4, .2], d, .0006)
    return x * (1 + .45 * np.sin(TAU * 13 * tline(d)[:len(x)])) * v


def arrow(r, d, f=1.0, v=1.0):
    """The big arrow turns on a pole that nobody has oiled."""
    return creak(r, d, [(0, 22), (d * .4, 70), (d, 34)], (330 * f, 760 * f, 1400 * f)) * v


def bell(r, f=1.0, v=1.0):
    return modes(np.array([1175, 2350, 3140]) * f, [.40, .22, .10], [1, .45, .2], .7, .0004) * v


def bus(r, d, load, f=1.0):
    """The number 9 from the side: engine, planks and a loose window."""
    x = diesel(r, d, 13 * f, .5)[:secs(d)]
    x = x + .6 * bp(x, 250, 1300)
    e = env(load, d)
    x = x * e
    for k in range(int(d * 5)): add(x, metal(r, 700, 2000, 4, .05, .12, .0006), k / 5 + r.uniform(0, .08), .3 * e[min(secs(k / 5), len(e) - 1)])
    return x[:secs(d)]


def brakes(r, d, f=1.0):
    return squeak(r, [(0, 900 * f), (d * .4, 1050 * f), (d, 520 * f)], d, .2, 1500) * env([(0, 0), (.06, 1), (d * .7, .7), (d, 0)], d)[:secs(d)]


# ================================================================ Norbert

@fx("norbert_talks", NORBERT, "'Trust me. It's left.' He explains the way to the beach to people who are standing on it.", 8, -23.5, 1, 3500, 4, real=((1.1, 2.7), (250, 2000), (0, 2.2), (.02, 2.4), "a museum guide after lunch"), note="On frame 1 of Explain, about every 14 s. He talks from 0.30 to 2.45 s")
def _(r, i):
    s = chatter((7, 9, 6, 8, 7, 10, 6, 8)[i], i, (.15, .3, .1, .22)[i % 4], .15, .20, .02, "aouei", 3)
    return says(r, s, (118, 112, 124, 115, 121, 109, 127, 118)[i])


@fx("norbert_points", NORBERT, "The arrow creaks round to somewhere else, and off they go. In one line, with their luggage.", 5, -20.5, 2, 400, 5, real=((.7, 1.4), (300, 2100), (0, .7), (.03, 1.1), "a farm gate that gives directions"), note="When he sends a group away. In 3D on them")
def _(r, i):
    f = (1, 1.1, .92, 1.16, 1.05)[i]
    x = np.zeros(secs(1.3))
    d = (.40, .32, .46, .36, .42)[i]
    add(x, arrow(r, d, f), 0, 2.0); add(x, modes(np.array([260, 420, 690]) * f, [.08, .06, .04], [1, .7, .4], .2, .0008), d, 1.6); add(x, tin(r, 1.3 * f, .3), d, .4)      # tock
    for k in range(5): add(x, _flap(r, r.uniform(1.0, 1.3), .05), d + .13 + .085 * k, .5 - .06 * k)                    # flip-flops leave
    return x


@fx("norbert_shows_you", NORBERT, "You drive past fast, and he shows you the way. This one is even right.", 3, -21, 1, 800, 5, real=((.5, 1.3), (350, 2500), (0, .8), (.03, 1.1), "a weathercock with a doorbell"), note="When the car makes him point")
def _(r, i):
    f = (1, 1.09, .94)[i]
    x = np.zeros(secs(1.1))
    add(x, arrow(r, .2, 1.2 * f), 0, 1.4); add(x, modes(np.array([300, 480, 760]) * f, [.07, .05, .03], [1, .7, .4], .2, .0006), .2, 1.3)
    for k, m in enumerate(((74, 81), (72, 79), (76, 83))[i]): add(x, vibes(m, .5, .7, 3), .24 + .12 * k, .7)
    return x


@fx("norbert_sign_falls", NORBERT, "CLANG. An old sign lands on somebody. It said DANGER, FALLING SIGNS.", 6, -20.5, 3, 120, 6, often=True, real=((.3, 1.1), (300, 2300), (0, .1), (.04, .9), "a baking tray from the second floor"), note="When a sign lands, at most every 0.15 s")
def _(r, i):
    f = 2 ** ((i * 5 % 6) / 9 - .25)
    x = np.zeros(secs(.95))
    add(x, tin(r, f, .7), 0, 1.6); add(x, plank(r, 210 * f, .3), 0, .8); add(x, crunch(r, .10, 20, 400, 2000), 0, .5)
    for k in range(i % 3 + 1): add(x, tin(r, 1.15 * f, .25), .17 + .11 * k * .9 ** k, .5 * .6 ** k)                    # it lies down slowly
    return x


@fx("norbert_junction", NORBERT, "Spaghetti Junction: all roads knot themselves, and everybody on them walks in circles.", 1, -15, 1, 0, 0, prio="high", real=((2.0, 3.4), (200, 2100), (0, 2.2), (.1, 2.9), "a motorway tied by a sailor"), note="When it starts. In 3D on him")
def _(r, i):
    d = 2.9
    x = np.zeros(secs(d))
    for k in range(6): add(x, rubber(r, 120 * 1.16 ** k, .4, .14, .10, .5), .12 * k + .05, 1.3); add(x, arrow(r, .16, .7 + .12 * k), .12 * k, 1.4)
    add(x, _pop(r, .5), .86, 2.0); add(x, _thunk(r, .4, .9), .86, 1.4); add(x, tin(r, .8, .8), .86, 1.0)
    for k, (at, m, l) in enumerate(((1.05, 62, .14), (1.27, 65, .12), (1.45, 60, .2), (1.72, 67, .12), (1.90, 63, .3))): add(x, horns((m - 5, m), l, r), at, (.5, .35, .45, .3, .4)[k])
    add(x, people(r, 1.5, 12, lambda r: r.uniform(0, .9)) * env([(0, 0), (.3, 1), (1.5, 0)], 1.5), 1.15, .45)
    return x


# ================================================================ the number 9

@fx("norbert_bus", NORBERT, "The number 9 leaves. It honks, because it's early for the first time.", 3, -17, 1, 500, 3, prio="high", real=((1.6, 2.9), (150, 1800), (0, 2.0), (.1, 2.5), "a bus that has seen every beach"), note="On frame 1 of Hail. The bus leaves at 0.55 s")
def _(r, i):
    f = (1, 1.06, .95)[i]
    d = 2.4
    x = np.zeros(secs(d))
    for at, l in (((0, .13), (.20, .26)), ((0, .26), (.33, .13)), ((0, .10), (.14, .10), (.28, .22)))[i]: add(x, horns(((57, 62), (55, 60), (59, 64))[i], l, r), .02 + at, .9)
    add(x, bus(r, 1.85, [(0, .3), (.35, 1), (1.2, .7), (1.85, 0)], f), .5, (1.1, .9, 1.2)[i]); add(x, modes([280, 450, 720], [.07, .05, .03], [1, .7, .4], .2, .0008), .50, 1.0)
    add(x, whoosh(r, 1.2, 250, 1100, .35, 1.1, 0), .55, .7)
    return x


@fx("norbert_stop", NORBERT, "Request stop. Ding! They queue up nicely in the middle of the road.", 3, -20, 1, 500, 3, prio="high", real=((.6, 1.5), (600, 2800), (0, .6), (.05, 1.3), "a bus where somebody pressed the button too late"), note="In 3D where they wait")
def _(r, i):
    f = (1, .95, 1.06)[i]
    x = np.zeros(secs(1.25))
    add(x, bell(r, f), 0, 1.1); add(x, modes([420 * f, 690 * f], [.04, .03], [1, .6], .1, .0005), 0, .8)
    if i != 1: add(x, bell(r, f), .19, .8)
    for k in range(5): add(x, _flap(r, r.uniform(1.0, 1.4), .05), .36 + .07 * k, .5)
    return x


@fx("norbert_bus_hits", NORBERT, "'Mind the doors.' The number 9 doesn't stop for people without a ticket.", 6, -20.5, 3, 80, 6, often=True, real=((.2, .8), (180, 1900), (0, .15), (.03, .7), "a surfer against a very flat radiator"), note="For each one it runs over, at most every 0.1 s")
def _(r, i):
    f = 2 ** ((i * 5 % 6) / 9 - .28)
    x = np.zeros(secs(.7))
    add(x, _thunk(r, .28, 1.3 * f), 0, 1.2); add(x, tin(r, .85 * f, .3), 0, .9); add(x, rubber(r, 240 * f, .16, .13, .06, .35), .01, .9)
    if i % 3 == 0: add(x, bell(r, f), .10, .35)
    if i % 3 == 1: add(x, say(r, [(0, "u"), (.24, "a")], [(0, 260 * f), (.12, 420 * f), (.24, 330 * f)], [(0, 0), (.02, 1), (.24, 0)], .26, 1.12, .12), .08, .8)
    return x


@fx("norbert_rush_hour", NORBERT, "Rush hour: six buses from six directions, all of them the number 9, and one roundabout too few.", 1, -13.5, 1, 0, 0, prio="high", real=((2.8, 4.4), (180, 1900), (0, 3.0), (.3, 3.8), "a bus station in a blender"), note="In 3D in the middle of them. They leave one after the other, 0.18 s apart")
def _(r, i):
    d = 3.8
    x = np.zeros(secs(d))
    for k in range(6):
        at = .18 * k
        add(x, bus(r, 2.5, [(0, 0), (.5, .7), (1.2, 1), (2.5, 0)], (1, 1.12, .93, 1.2, 1.06, .88)[k]), at, .55)
        add(x, horns((55 + (0, 3, -2, 5, 2, 7)[k], 60 + (0, 3, -2, 5, 2, 7)[k]), (.16, .3, .12, .2, .14, .5)[k], r), .12 + .34 * k + .05 * (k % 2), .6)
        add(x, whoosh(r, .9, 250, 1200, .5, 1.1, -.8 + .32 * k), .55 + .26 * k, .6)
    add(x, brakes(r, .7), 1.6, .4); add(x, bell(r), .02, .6); add(x, bell(r, .94), 2.75, .5)
    for k in range(4): add(x, tin(r, .8 + .1 * k, .4), 1.1 + .33 * k, .6)
    return x


# ================================================================ knocked out and back

@fx("norbert_knocked", NORBERT, "Norbert is knocked out. He creaks over to the left, of course, and the last sign pops up: SORRY, WE'RE LOST.", 1, -17, 1, 0, 0, prio="high", real=((1.3, 2.3), (180, 2000), (.3, 1.4), (.05, 1.9), "a signpost in a storm"), note="On frame 1 of KnockedOut. He hits the ground at 1.05 s, the sign pops up at 1.30 s", hits=(1.05,))
def _(r, i):
    x = np.zeros(secs(2.0))
    add(x, arrow(r, 1.0, .8), 0, 1.3); add(x, guide(r, [(0, "o"), (.35, "a"), (.75, "u")], [(0, 1.0), (.3, 1.5), (.75, .7)], .78), .10, .7)
    add(x, quake(r, .6, 1.1), 1.05, 1.2); add(x, plank(r, 140, .5), 1.05, 1.9); add(x, tin(r, .9, .6), 1.05, 1.0)
    add(x, squeak(r, [(0, 520), (.05, 980)], .06, .25, 1300), 1.27, .5); add(x, _pop(r, 1.4), 1.30, 1.2); add(x, tin(r, 1.5, .3), 1.31, .5)
    return x


@fx("norbert_nods_off", NORBERT, "With a merry-go-round on his back he can't fall over, so Norbert nods off standing up.", 1, -18, 1, 0, 0, prio="high", real=((1.3, 2.4), (150, 1900), (.2, 1.5), (.05, 2.0), "a night watchman at four"), note="On frame 1 of KnockedOut_Big. His head drops at 0.80 s, the sign pops up at 1.20 s", hits=(.80,))
def _(r, i):
    x = np.zeros(secs(2.0))
    add(x, guide(r, [(0, "a"), (.35, "o"), (.7, "m")], [(0, 1.2), (.35, 1.0), (.7, .6)], .74), .02, .8); add(x, arrow(r, .5, .75), .25, .8)
    add(x, _thunk(r, .4, 1.0), .80, 1.4); add(x, plank(r, 170, .4), .80, 1.6); add(x, tin(r, 1.0, .4), .82, .6)
    add(x, squeak(r, [(0, 520), (.05, 980)], .06, .25, 1300), 1.17, .5); add(x, _pop(r, 1.4), 1.20, 1.2); add(x, tin(r, 1.5, .3), 1.21, .5)
    add(x, guide(r, [(0, "@"), (.3, "u")], [(0, .55), (.3, .75)], .32), 1.45, .5)
    return x


@fx("norbert_revives", NORBERT, "He's upright again, and he knows exactly where he is. Left.", 1, -18.5, 1, 0, 0, prio="high", real=((1.2, 2.4), (250, 2200), (0, 1.8), (.03, 2.1), "a ladder that stands itself up"), note="On frame 1 of Revive and Revive_Big")
def _(r, i):
    x = np.zeros(secs(2.1))
    add(x, ratchet(r, .5, 11, 1100), 0, .9); add(x, arrow(r, .55, .9), .02, 1.4)
    add(x, plank(r, 200, .3), .60, 1.2); add(x, tin(r, 1.2, .4), .60, .7); add(x, bell(r), .72, .5)
    add(x, says(r, chatter(4, 3, .35, .14, .16, .02)), .92, 1.0)
    return x
