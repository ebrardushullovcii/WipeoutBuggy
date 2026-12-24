"""Excess Baggage: a suitcase as tall as a house, an angrier one inside it, and inside that the angriest of all.
Three voices for three cases: creaking leather, a nervous hard shell, a very small dog. The clips run at 30 frames a second.
Warnings and hits are separate files, because a tower can stop it in between."""
from effects import *
from effects import _thunk, _pop, _flap
from bosses import plank, quake
from racing import creak
from weapons import rubber
from weapons2 import ratchet

BAG = "Boss: excess baggage"


def trunk(r, vowels, pitch, d, amps=None, v=1.0):
    """The big one. Nine years on a carousel have made it tired: a voice from the bottom of a wardrobe."""
    a = amps or [(0, 0), (.06, 1), (d * .75, .9), (d, 0)]
    x = say(r, vowels, pitch, a, d, .66, .24, .035, trill=.45, trill_hz=15, open_q=.66)
    return lp(x + .7 * svf(x, 340, 3)[1] + .4 * lp(x, 200), 2300, 1) * v


def shelly(r, vowels, pitch, d, amps=None, v=1.0):
    """The middle one speaks through a crooked zipper."""
    a = amps or [(0, 0), (.02, 1), (d * .75, .9), (d, 0)]
    x = say(r, vowels, pitch, a, d, .92, .12, .02, trill=.7, trill_hz=34, open_q=.5)
    return lp(peak_eq(x, 1250, 4, 1.6), 3400, 1) * v


def yap(r, f=690, d=.10, up=1.5, v=1.0, vow="a"):
    """The small one. It would like to speak to the manager."""
    x = say(r, [(0, "i"), (d * .25, vow), (d, "@")], [(0, f), (d * .3, f * up), (d, f * .75)], [(0, 0), (.006, 1), (d * .6, .8), (d, 0)], d, 1.42, .22, .04, trill=.35, trill_hz=60, open_q=.45)
    return lp(peak_eq(x, 1100, 3, 1.2), 4000, 1) * v


def growl(r, d, f=230, v=1.0, rate=33):
    x = say(r, [(0, "r"), (d * .5, "@"), (d, "r")], [(0, f), (d * .7, f * 1.18), (d, f * 1.3)], [(0, 0), (.06, .7), (d * .9, 1), (d, 0)], d, 1.25, .25, .06, trill=.9, trill_hz=rate, open_q=.5)
    return lp(x, 3000, 1) * v


def latch(r, f=1.0, v=1.0):
    """A brass lock springs: k-tak."""
    x = np.zeros(secs(.25))
    add(x, click(r, 1100 * f), 0, .7); add(x, modes(np.array([740, 1260, 1980, 2900]) * f, [.09, .06, .04, .03], [1, .7, .4, .2], .2, .0003), .035, 1.1)
    return x * v


def zipper(r, d, a, b, v=1.0):
    """Teeth, one after the other, faster and faster."""
    n = secs(d)
    p = phase(glide([(0, a), (d, b)], d)) / TAU
    hit = np.diff(np.floor(p), prepend=0) > 0
    x = signal.fftconvolve(hit * r.uniform(.6, 1, n), modes([1450, 2300, 3300], [.012, .009, .006], [1, .7, .35], .03, .0002))[:n]
    return x * env([(0, .5), (d * .8, 1), (d, .6)], d) * v


def leather(r, f=1.0, d=.4, v=1.0):
    """A thick hide with nothing but laundry behind it."""
    x = modes(np.array([118, 190, 296, 455, 700]) * f, [.16, .13, .10, .06, .04], [1, .9, .7, .4, .25], d, .0016)
    return (x + .8 * lp(white(r, len(x)), 900 * f) * np.exp(-tline(d) / .014)) * v


def hard_shell(r, f=1.0, d=.35, v=1.0):
    """Blue plastic with ribs, and one dent that pops in and out."""
    x = modes(np.array([255, 410, 655, 980, 1500]) * f, [.12, .10, .07, .05, .03], [1, .9, .7, .5, .3], d, .0007)
    return (x + .35 * bp(white(r, len(x)), 500, 2600, 1) * np.exp(-tline(d) / .006)) * v


def socks(r, d, count, v=1.0):
    x = np.zeros(secs(d))
    for k in range(count): add(x, _flap(r, r.uniform(1.0, 1.6), .09), d * .75 * k / count + r.uniform(0, .03), r.uniform(.5, 1)); add(x, rubber(r, r.uniform(260, 380), .1, .05, .04, .2), d * .75 * k / count, .25)
    return x * v


def rattle(r, d, count, v=1.0):
    """Tags, buckles and a toothbrush glass."""
    x = np.zeros(secs(d))
    for _ in range(count): add(x, metal(r, 900, 2600, 4, .05, .12, .0003), r.uniform(0, .8) * d, r.uniform(.3, 1))
    return x * v


# ================================================================ the big one

@fx("baggage_entrance", BAG, "Bing, bong. An announcement nobody understands, and fifteen metres of luggage drop out of the ceiling.", 1, -14, 1, 0, 0, prio="high",
    real=((4.0, 5.4), (130, 1700), (.3, 3.7), (.05, 4.6), "a baggage hall with an attitude"), note="On frame 1 of Entrance, it lands on frame 12 and again on 20, opens an eye on 38, stands on 78, one corner on 99, the other on 107. The boss layer of the music opens on the next bar", hits=(.37,))
def _(r, i):
    d = 5.0
    x = np.zeros(secs(d))
    add(x, whoosh(r, .38, 200, 900, .9, 1.1, -1.0), 0, 1.2)
    add(x, quake(r, 1.2, .95), .37, 1.3); add(x, leather(r, .7, .6), .37, 2.0); add(x, rattle(r, .5, 8), .40, 1.0)
    add(x, quake(r, .6, 1.05), .63, .9); add(x, plank(r, 120, .4), .63, .8)
    p = np.zeros(secs(1.6))                                       # the loudspeaker over gate 12
    for k, m in enumerate((79, 76, 72)): add(p, vibes(m, 1.0, .8, 3), .24 * k, .55)
    for k, (at, l, a, b, h) in enumerate(((.76, .10, "a", "e", 1.0), (.88, .13, "o", "u", 1.12), (1.03, .09, "i", "a", 1.2), (1.14, .12, "e", "o", 1.05), (1.29, .22, "a", "a", .85))):
        y = say(r, [(0, "mwyrm"[k]), (.03, a), (l, b)], [(0, 235 * h), (l, 215 * h)], [(0, 0), (.02, 1), (l * .8, .9), (l, 0)], l, 1.08, .1)
        add(p, np.tanh(2 * bp(y, 550, 2700, 1)), at, .42)
    add(x, verb(p, room(rng("gate 12"), 1.1, 2600), .5)[:secs(2.2)], .88, 1.7)
    add(x, creak(r, .25, [(0, 30), (.25, 60)], (260, 560, 1100)), 1.23, .7)                                   # one eye
    add(x, trunk(r, [(0, "m"), (.4, "@"), (.75, "a")], [(0, 62), (.4, 84), (.75, 70)], .8), 1.95, .9); add(x, creak(r, .62, [(0, 22), (.6, 70)], (190, 430, 880)), 1.95, 1.4)
    add(x, _thunk(r, .5, .8), 2.57, 1.5); add(x, leather(r, .85), 2.57, 1.1); add(x, latch(r, .9), 2.72, .8)
    add(x, _thunk(r, .4, .95), 3.27, 1.2); add(x, plank(r, 135, .4), 3.27, .8); add(x, _thunk(r, .4, .88), 3.53, 1.3); add(x, plank(r, 120, .4), 3.53, .9)
    add(x, trunk(r, [(0, "o"), (.35, "o"), (.8, "a")], [(0, 78), (.3, 118), (.8, 66)], .85), 3.70, 1.1); add(x, rattle(r, .6, 5), 3.55, .6)
    return x * env([(0, 1), (4.75, 1), (d, 0)], d)


@fx("baggage_step", BAG, "It walks like a wardrobe that two people are moving: one corner, then the other.", 6, -20.5, 2, 300, 4, prio="high", real=((.35, 1.1), (90, 1100), (0, .4), (.05, .8), "a wardrobe on a stone floor"), note="Twice per round of Walk, every 0.8 s at normal speed")
def _(r, i):
    f = (1, 1.12, .93, 1.06, .88, 1.17)[i]
    x = np.zeros(secs(.95))
    add(x, _thunk(r, .4, .9 * f), 0, 1.0); add(x, plank(r, 175 * f, .45), 0, 1.9); add(x, leather(r, 1.1 * f), .01, .8)
    add(x, creak(r, .42, [(0, 60 * f), (.42, 24)], (260 * f, 560, 1150)), .12, 2.2)
    if i % 2: add(x, rattle(r, .4, 3), .05, .7)
    return x


@fx("baggage_lid", BAG, "A warning: two locks spring open and the lid goes up. A small suitcase climbs out.", 3, -19, 1, 300, 4, prio="high", real=((.8, 1.5), (180, 1900), (0, 1.0), (.05, 1.3), "an old trunk in an attic"), note="On frame 1 of Check_In, the case flies on frame 42, or on 34 from the middle one. Also before it bursts")
def _(r, i):
    f = (1, 1.1, .93)[i]
    x = np.zeros(secs(1.35))
    add(x, latch(r, f), 0, 1.4); add(x, latch(r, 1.07 * f), .13, 1.3)
    add(x, creak(r, .55, [(0, 26 * f), (.35, 74 * f), (.55, 50)], (260 * f, 590, 1180)), .24, 1.5)
    add(x, trunk(r, [(0, "@"), (.4, "a")], [(0, 90 * f), (.4, 128 * f)], .45), .30, .55)
    for k in range(5): add(x, modes(np.array([420, 700, 1120]) * f, [.05, .04, .03], [1, .6, .3], .1, .0005), .62 + .10 * k, .5)      # little feet on the rim
    add(x, rattle(r, .4, 4), .5, .4)
    return x


@fx("baggage_pack", BAG, "A suitcase flies to a tower, zips itself around it and clicks. That tower is luggage now.", 2, -16, 2, 300, 3, prio="high",
    real=((1.6, 2.6), (200, 2200), (.85, 1.6), (.05, 1.5), "the fastest packer in the world"), note="When the case leaves. It arrives after 0.90 s, the lock clicks after 1.40 s. In 3D on the tower", hits=(.90,))
def _(r, i):
    d = 2.0
    f = (1, 1.12)[i]
    x = np.zeros(secs(d))
    for k in range(5): add(x, whoosh(r, .2, 250, 1100 * f, .5, 1.3, -.8), .05 + .165 * k, .35 + .10 * k)      # it turns over in the air
    add(x, quake(r, .6, 1.2 * f), .90, 1.5); add(x, leather(r, .9 * f), .90, 1.8)
    add(x, zipper(r, .42, 60 * f, 210 * f), .97, 1.1)
    add(x, latch(r, .85 * f), 1.40, 2.3); add(x, _thunk(r, .25, 1.4), 1.43, .7)
    add(x, rattle(r, .3, 3), 1.5, .5); add(x, shelly(r, [(0, "m"), (.18, "m")], [(0, 150 * f), (.18, 190 * f)], .2), 1.58, .35)
    return x


@fx("baggage_unpack", BAG, "The case jumps open and the tower is free again.", 2, -18, 2, 200, 4, prio="high", real=((.7, 1.4), (250, 2100), (0, .5), (.05, 1.1), "a suitcase that somebody sat on"), note="After 15 s, or when the car bumps into it")
def _(r, i):
    f = (1, 1.1)[i]
    x = np.zeros(secs(1.2))
    add(x, latch(r, 1.1 * f), 0, 1.5); add(x, zipper(r, .2, 240 * f, 90 * f), .04, .8); add(x, _pop(r, .8 * f), .22, 1.6); add(x, leather(r, 1.1 * f), .22, 1.0)
    add(x, socks(r, .6, 6), .28, .8)
    for k, m in enumerate((67, 72, 76)): add(x, marimba(m + i, .4), .34 + .07 * k, .5)
    return x


@fx("baggage_leans", BAG, "A warning: it leans back, and farther back. Get out from in front of it.", 2, -18.5, 1, 0, 3, prio="high", real=((1.2, 1.9), (150, 1500), (.6, 1.45), (.03, 1.3), "a tree that is thinking about it"), note="On frame 1 of Timber. It lands on frame 44")
def _(r, i):
    f = (1, 1.1)[i]
    x = np.zeros(secs(1.5))
    add(x, creak(r, 1.35, [(0, 14), (.6, 34), (1.0, 60), (1.35, 130)], (210 * f, 470 * f, 940)), 0, 1.7)
    add(x, trunk(r, [(0, "@"), (.5, "o"), (1.05, "a")], [(0, 74 * f), (.6, 100 * f), (1.05, 176 * f)], 1.08, [(0, .2), (.9, 1), (1.08, 0)]), .30, 1.0)
    add(x, whoosh(r, .5, 130, 650, .8, 1.1, -1.1), .95, 1.4)
    return x * env([(0, 1), (1.36, 1), (1.5, 0)], 1.5)


@fx("baggage_timber", BAG, "WHAM, flat on its face. Thirteen metres of road are now under it.", 2, -13.5, 1, 0, 3, prio="high", real=((1.5, 2.8), (80, 1300), (0, .12), (.1, 2.2), "a wardrobe from the third floor"), note="On frame 44 of Timber. The hatch in its back pops open on 48")
def _(r, i):
    f = (1, .93)[i]
    x = np.zeros(secs(2.3))
    add(x, hp(quake(r, 1.5, .98 * f), 45, 3), 0, 1.6); add(x, leather(r, .65 * f, .8), 0, 2.4); add(x, plank(r, 95 * f, .7), .005, 1.3)
    if i: add(x, plank(r, 120, .6), .21, 1.9); add(x, _thunk(r, .4, .9), .21, 1.4); add(x, metal(r, 420, 1900, 8, .35, .8, .0007), .23, 2.6)      # this time a corner bounces
    add(x, bp(foam(r, secs(1.8), 60), 200, 1500) * env([(0, 1), (.2, .7), (1.8, 0)], 1.8), .01, (2.4, 1.1)[i])           # dust goes everywhere
    add(x, _pop(r, .7), .133, 1.7); add(x, socks(r, 1.1, 9), .18, 1.4); add(x, rattle(r, 1.5, 12), .1, 1.8)
    add(x, trunk(r, [(0, "u"), (.5, "m")], [(0, 92), (.2, 80), (.5, 58)], .55), .60, .7)
    return x


@fx("baggage_down_loop", BAG, "It lies there with its back open and its socks in the road. Ohhh.", 1, -24, 1, loop=True, prio="high", note="With Timber_Loop, 4.5 s. In 3D on it. It takes half as much damage again")
def _(r, i):
    d = 4.5
    x = np.zeros(secs(d))
    for at, l, a, b, h in ((.1, .95, "o", "m", (1.0, 1.15, .8)), (1.65, .5, "u", "a", (1.1, 1.3, 1.0)), (2.6, 1.2, "a", "o", (1.05, 1.2, .7))):
        add_wrapped(x, trunk(r, [(0, a), (l, b)], [(0, 84 * h[0]), (l * .3, 84 * h[1]), (l, 84 * h[2])], l), at, .9)
    for at in (.5, 1.3, 2.35, 3.5): add_wrapped(x, socks(r, .4, 2), at, .55)
    for at in (1.2, 3.8): add_wrapped(x, creak(r, .5, [(0, 24), (.5, 40)], (230, 520, 1050)), at, 1.2)
    for at in (.9, 2.2, 4.1): add_wrapped(x, metal(r, 900, 2600, 4, .05, .12, .0003), at, .25)
    return x


@fx("baggage_up", BAG, "It gets up again, corner by corner, and shuts its back.", 2, -18, 1, 0, 3, real=((1.2, 2.0), (120, 1500), (.2, 1.3), (.05, 1.4), "two movers and a wardrobe"), note="On frame 1 of Timber_Up")
def _(r, i):
    f = (1, 1.08)[i]
    x = np.zeros(secs(1.7))
    add(x, trunk(r, [(0, "m"), (.4, "@"), (.75, "a")], [(0, 66 * f), (.5, 112 * f), (.75, 92 * f)], .78), .02, .9); add(x, creak(r, .8, [(0, 24), (.8, 84)], (200, 450, 900)), .05, 1.5)
    add(x, latch(r, .8 * f), .45, 1.1)
    add(x, _thunk(r, .4, .85), .93, 1.5); add(x, plank(r, 128 * f, .4), .93, 1.0); add(x, _thunk(r, .4, .95), 1.20, 1.1); add(x, plank(r, 142 * f, .4), 1.20, .8); add(x, rattle(r, .4, 4), 1.0, .6)
    return x


@fx("baggage_attack", BAG, "The big one hits the tank with both buckles.", 3, -15.5, 1, 600, 4, prio="high", real=((1.6, 2.6), (90, 1400), (1.1, 1.3), (.08, 1.5), "two sandbags and a boiler"), note="On frame 1 of Attack, the hit is on frame 36. For the tank and for towers", hits=(1.17,))
def _(r, i):
    f = (1, 1.1, .92)[i]
    x = np.zeros(secs(2.1))
    add(x, creak(r, .6, [(0, (26, 70, 40)[i]), (.6, (80, 30, 40)[i])], (210 * f, 470, 940)), .03, (1.3, .8, 1.8)[i])
    add(x, trunk(r, [(0, "@"), (.45, "oau"[i]), (.7, "aeo"[i])], [(0, 76 * f), (.5, (110, 150, 90)[i]), (.7, (150, 120, 170)[i])], .72), (.40, .34, .45)[i], (.9, 1.2, .8)[i])
    if i: add(x, rattle(r, .6, 6), (0, 1.25, .1)[i], 1.1)
    add(x, whoosh(r, .45, 160, 900, .85, 1.2, -.9), .77, 1.3)
    add(x, quake(r, .9, f), 1.17, 1.7); add(x, leather(r, .85 * f), 1.17, 1.8); add(x, metal(r, 420, 2100, 9, .14, .4, .0007), 1.175, .9); add(x, latch(r, .8), 1.23, .8)
    return x


@fx("baggage_hit", BAG, "A shot hits leather.", 6, -25, 3, 90, 7, often=True, real=((.12, .5), (120, 1200), (0, .05), (.03, .4), "a fist on a sofa"), note="For the big one")
def _(r, i):
    f = 2 ** ((i * 5 % 6) / 7 - .2)
    x = np.zeros(secs(.45))
    add(x, leather(r, 1.35 * f), 0, 1)
    if i % 2: add(x, rattle(r, .3, 2), .03, .5)
    return x


@fx("baggage_hurt", BAG, "The big one groans. It has been through worse airports.", 5, -20.5, 1, 1000, 5, real=((.4, 1.3), (110, 1300), (0, 1.0), (.04, 1.1), "a very old sofa with feelings"), note="About 1 hit in 6")
def _(r, i):
    w, h, l = (("ao", (1.2, 1.5, .9), .6), ("uoa", (1.0, 1.25, 1.45), .75), ("om", (1.4, 1.1, .8), .5), ("aua", (1.3, 1.0, 1.4), .85), ("eo", (1.5, 1.7, 1.0), .55))[i]
    x = trunk(r, [(l * k / (len(w) - 1), c) for k, c in enumerate(w)], [(l * k / 2, 90 * q) for k, q in enumerate(h)], l)
    return x + .8 * creak(r, l, [(0, 60), (l, 26)], (230, 520, 1050))


# ================================================================ bursting

@fx("baggage_burst", BAG, "The big one bursts open like a curtain, and an angrier one jumps out over your head.", 1, -13.5, 1, 0, 3, prio="high", real=((1.8, 2.8), (150, 1800), (0, .95), (.1, 2.3), "a wardrobe that explodes into a trampoline"), note="On frame 24 of Burst_1. The middle one lands on frame 49", hits=(.83,))
def _(r, i):
    x = np.zeros(secs(2.4))
    add(x, _pop(r, .5), 0, 2.4); add(x, quake(r, 1.0, .95), 0, 1.7); add(x, latch(r, .8), .01, 1.6); add(x, leather(r, .8, .6), 0, 1.6); add(x, socks(r, 1.2, 10), .05, 1.1)
    add(x, shelly(r, [(0, "i"), (.35, "a"), (.6, "a")], [(0, 210), (.3, 400), (.6, 260)], .64), .10, .9); add(x, whoosh(r, .7, 250, 1000, .4, 1.1, -.8), .08, 1.0)
    add(x, hard_shell(r, .75), .83, 2.6); add(x, _thunk(r, .4, 1.1), .83, 1.3); add(x, rattle(r, .5, 6), .85, 1.0)
    for k in range(3): add(x, squeak(r, [(0, 560 + 90 * k), (.1, 820)], .12, .15, 1300), 1.05 + .13 * k, .35)      # four wheels, four directions
    add(x, shelly(r, [(0, "e"), (.12, "a"), (.3, "e")], [(0, 210), (.15, 300), (.3, 230)], .32), 1.50, .8)
    return x


@fx("baggage_burst_small", BAG, "The middle one cracks, and the angriest of all jumps out. It is tiny.", 1, -14, 1, 0, 3, prio="high", real=((1.5, 2.5), (250, 2200), (0, .95), (.1, 2.0), "a plastic box with a dog in it"), note="On frame 24 of Burst_2. The small one lands on frame 49", hits=(.83,))
def _(r, i):
    x = np.zeros(secs(2.1))
    add(x, _pop(r, .8), 0, 1.8); add(x, hard_shell(r, .8, .5), 0, 2.2); add(x, hard_shell(r, 1.25), .04, 1.3); add(x, _thunk(r, .4, 1.2), 0, 1.0); add(x, zipper(r, .25, 90, 260), .03, .7); add(x, socks(r, .8, 6), .06, .8)
    add(x, yap(r, 620, .5, 1.55, 1, "a"), .14, .9)
    add(x, modes([560, 910, 1420], [.09, .06, .04], [1, .6, .3], .2, .0005), .83, 1.8); add(x, _thunk(r, .25, 1.7), .83, .8)
    for k, at in enumerate((1.02, 1.16, 1.28, 1.52, 1.64)): add(x, yap(r, 700 * (1 + .04 * k), .09), at, (.40, .40, .45, .45, .5)[k])
    return x


# ================================================================ the middle one

@fx("baggage_wheels_loop", BAG, "The middle one rolls. Four wheels, and each of them wants to go somewhere else.", 1, -25, 1, loop=True, prio="high", note="In 3D on it while it drives, up to 90 m. 3.2 s, four rounds of Mid_Roll")
def _(r, i):
    d = 3.2
    x = .5 * loop_filter(loop_of(lambda q: pink(r, secs(q), -.9), d, .4), lambda y: bp(y, 130, 700)) * (.7 + .3 * np.sin(TAU * 10 * tline(d) / d))
    for k in range(48): add_wrapped(x, hard_shell(r, 1.5 * (1, 1.12, .93)[k % 3], .12), k * d / 48 + r.uniform(0, .025), r.uniform(.10, .32))      # over the joints
    for k, (at, a, b, l) in enumerate(((.1, 820, 1130, .22), (.55, 640, 700, .14), (.95, 900, 720, .25), (1.6, 1010, 1240, .18), (2.0, 690, 930, .22), (2.6, 850, 660, .28))): add_wrapped(x, squeak(r, [(0, a), (l, b)], l, .12, 1400), at, .30)
    for at in (.75, 2.35): add_wrapped(x, shelly(r, [(0, "e"), (.14, "@")], [(0, 200), (.14, 240)], .16), at, .30)
    return x


@fx("baggage_spins", BAG, "A warning: the middle one spins around once. Laundry day.", 2, -19.5, 1, 0, 4, prio="high", real=((.7, 1.4), (250, 2000), (.2, 1.0), (.03, 1.0), "a washing machine in a hurry"), note="On frame 1 of Mid_Laundry. The socks leave on frame 28")
def _(r, i):
    f = (1, 1.12)[i]
    x = np.zeros(secs(1.1))
    t = tline(.9)
    add(x, svf(pink(r, len(t), -.7), 420 * f + 380 * np.sin(phase(glide([(0, 3), (.9, 9)], .9))) ** 2, 1.4)[1] * env([(0, .1), (.7, 1), (.9, 0)], .9), 0, 1.3)
    add(x, squeak(r, [(0, 480 * f), (.8, 1100 * f)], .82, .12, 1300) * (.6 + .4 * np.sin(phase(glide([(0, 6), (.82, 18)], .82)))), .02, .50)
    add(x, shelly(r, [(0, "u"), (.4, "i")], [(0, 180 * f), (.4, 380 * f)], .44), .40, .8); add(x, latch(r, 1.2), .82, 1.4)
    return x


@fx("baggage_socks", BAG, "Ten balls of socks in a fan. None of them match.", 2, -18, 1, 200, 4, prio="high", real=((.6, 1.3), (200, 1700), (0, .4), (.05, 1.0), "a tennis machine loaded with laundry"), note="On frame 28 of Mid_Laundry")
def _(r, i):
    f = (1, 1.12)[i]
    x = np.zeros(secs(1.1))
    add(x, _pop(r, .7 * f), 0, 1.4)
    for k in range(10): at = .035 * k + (0, .01 * (k % 3))[i]; add(x, plop(r, 230 * f * 1.05 ** k, .09, .7), at, .8); add(x, _flap(r, 1.3, .1), at + .01, .8)
    add(x, whoosh(r, .6, 280, 1200, .3, 1.1, -.7), .03, .9)
    add(x, shelly(r, ([(0, "a"), (.12, "a"), (.24, "a")], [(0, "e"), (.24, "i")])[i], [(0, 230 * f), (.24, 290 * f)], .27), .45, .7)
    return x


@fx("baggage_sock_sticks", BAG, "A sock sticks to the car. It is not a clean one.", 5, -22, 3, 40, 6, real=((.1, .5), (200, 1900), (0, .08), (.03, .4), "a wet towel on a door"), note="For each one that hits. Every sock makes the car a little slower for 5 s")
def _(r, i):
    f = 2 ** ((i * 3 % 5) / 6 - .3)
    x = np.zeros(secs(.4))
    add(x, bp(white(r, secs(.09)), 330 * f, 1900 * f, 1) * np.exp(-tline(.09) / .016), 0, 1.5); add(x, plop(r, 240 * f, .10, .6), 0, 1.1); add(x, squeak(r, [(0, 380 * f), (.08, 300 * f)], .1, .4, 900), .10 + .02 * (i % 3), .30)
    return x


@fx("baggage_attack_middle", BAG, "The middle one whips the tank with its handle.", 2, -17, 1, 500, 4, prio="high", real=((1.2, 2.0), (200, 1900), (.8, 1.1), (.05, 1.1), "a tent pole with a grudge"), note="On frame 1 of Mid_Attack, the hit is on frame 28", hits=(.90,))
def _(r, i):
    f = (1, 1.1)[i]
    x = np.zeros(secs(1.6))
    add(x, ratchet(r, .22, 7, 1500 * f), .05, .9); add(x, shelly(r, [(0, "e"), (.3, "a"), (.5, "i")], [(0, 190 * f), (.5, 340 * f)], .52), .36, .8)
    add(x, whoosh(r, .3, 400, 1900, .85, 1.4, -.5), .64, 1.2)
    add(x, hard_shell(r, .8 * f), .90, 2.4); add(x, quake(r, .5, 1.3), .90, 1.0); add(x, boing(r, 190 * f, .5, 15, .25), .92, .45)
    return x


@fx("baggage_shell_hit", BAG, "A shot hits the hard shell, and the dent pops in and out.", 6, -25, 3, 90, 7, often=True, real=((.1, .5), (250, 1700), (0, .05), (.02, .4), "a knock on a plastic bin"), note="For the middle one")
def _(r, i):
    f = 2 ** ((i * 5 % 6) / 7 - .3)
    x = np.zeros(secs(.4))
    add(x, hard_shell(r, 1.1 * f), 0, 1)
    if i % 2: add(x, hard_shell(r, 1.6 * f, .2), .09, .5)
    else: add(x, squeak(r, [(0, 520 * f), (.05, 700 * f)], .06, .2, 1200), .08, .22)
    return x


@fx("baggage_shell_hurt", BAG, "The middle one complains through its zipper.", 5, -21, 1, 900, 5, real=((.2, .9), (300, 1900), (0, .7), (.03, .8), "a kazoo that lost an argument"), note="About 1 hit in 6")
def _(r, i):
    w, h, l = (("ea", (1.1, 1.6, 1.0), .36), ("aeae", (1.2, 1.4, 1.3, 1.6), .55), ("ou", (1.5, 1.8, 1.1), .42), ("ie", (1.7, 2.0, 1.4), .30), ("aoi", (1.0, 1.3, 1.9), .60))[i]
    return shelly(r, [(l * k / (len(w) - 1), c) for k, c in enumerate(w)], [(l * k / (len(h) - 1), 190 * q) for k, q in enumerate(h)], l)


# ================================================================ the small one

@fx("baggage_run_loop", BAG, "The small one runs: four tiny legs, a flapping lid and no patience.", 1, -23.5, 1, loop=True, prio="high", note="In 3D on it, up to 90 m. 2.8 s, six rounds of Small_Run")
def _(r, i):
    d = 2.8
    x = np.zeros(secs(d))
    for k in range(24): add_wrapped(x, modes(np.array([620, 1010, 1600]) * (1, 1.14, .93, 1.07)[k % 4], [.035, .025, .015], [1, .6, .3], .07, .0004), k * d / 24, (1, .7)[k % 2]); add_wrapped(x, _thunk(r, .1, 2.1), k * d / 24, .30)
    for k in range(6): add_wrapped(x, latch(r, 1.4), k * d / 6 + .1, .30)
    for k in range(12): add_wrapped(x, bp(white(r, secs(.09)), 900, 2600, 1) * np.sin(np.pi * tline(.09) / .09), k * d / 12 + .05, (.30, .18)[k % 2])      # it pants
    for at in (.35, 1.65): add_wrapped(x, growl(r, .5, 240), at, .45)
    for at in (1.0, 1.13, 2.4): add_wrapped(x, yap(r, 720, .08), at, .50)
    return x


@fx("baggage_growl", BAG, "A warning: it stops, shakes and growls. Grrrrr.", 2, -19.5, 1, 0, 4, prio="high", real=((.5, 1.0), (250, 1900), (.1, .8), (.02, .6), "a very small dog with a very big opinion"), note="On frame 1 of Small_Bite. It bites on frame 19")
def _(r, i):
    f = (1, 1.13)[i]
    x = np.zeros(secs(.72))
    add(x, growl(r, .60, 225 * f, 1, (31, 37)[i]), 0, 1.0); add(x, rattle(r, .5, 6), .08, .55)
    return x


@fx("baggage_bite", BAG, "Snap! The tag says BITES.", 3, -18.5, 1, 200, 5, prio="high", real=((.25, .8), (350, 2300), (0, .3), (.03, .6), "a purse with teeth"), note="On frame 19 of Small_Bite")
def _(r, i):
    f = (1, 1.1, .93)[i]
    x = np.zeros(secs(.6))
    add(x, latch(r, 1.15 * f), 0, 2.2); add(x, modes(np.array([700, 1180, 1850]) * f, [.05, .04, .03], [1, .8, .5], .1, .0003), .035, 1.6); add(x, _thunk(r, .15, 1.8), .035, .6)
    add(x, yap(r, 680 * f, .13, 1.4), .14, .9); add(x, growl(r, .22, 260 * f), .28, .5)
    return x


@fx("baggage_hang_loop", BAG, "It hangs on your bumper by its teeth and has no plans to let go. Drift or jump.", 1, -21, 1, loop=True, prio="high", note="With Small_Hang. 2.0 s, three rounds of the clip")
def _(r, i):
    d = 2.0
    x = np.zeros(secs(d))
    for k in range(3): add_wrapped(x, growl(r, .60, (230, 250, 238)[k], 1, 34), k * d / 3, 1.0)
    for k in range(12): add_wrapped(x, metal(r, 700, 2300, 5, .05, .12, .0004), k * d / 12 + r.uniform(0, .04), r.uniform(.2, .55))
    for at in (.55, 1.2, 1.85): add_wrapped(x, squeak(r, [(0, 520), (.08, 760)], .1, .2, 1200), at, .3)
    return x


@fx("baggage_attack_small", BAG, "The small one attacks the tank. The tank hasn't noticed.", 3, -20, 1, 400, 5, prio="high", real=((.5, 1.1), (350, 2300), (.35, .75), (.03, .7), "a chihuahua against a submarine"), note="On frame 1 of Small_Attack, the hit is on frame 14", hits=(.43,))
def _(r, i):
    f = (1, 1.1, .93)[i]
    x = np.zeros(secs(.85))
    add(x, growl(r, .36, 250 * f), 0, .6); add(x, latch(r, 1.2 * f), .395, 1.7); add(x, modes(np.array([380, 640, 1010]) * f, [.12, .09, .06], [1, .7, .4], .25, .0006), .43, 2.2)
    for k in range(2 + (i == 1)): add(x, yap(r, 700 * f, .08), .54 + .11 * k, .75)
    return x


@fx("baggage_yap", BAG, "Yap! Yap yap! You have hit the smallest one, and now it's personal.", 7, -21.5, 2, 120, 6, often=True, prio="high", real=((.08, .6), (500, 2300), (0, .5), (.02, .5), "a chihuahua behind a garden gate"), note="When it is hit, and when it lets go of the bumper")
def _(r, i):
    n, f, up = ((1, 700, 1.5), (2, 650, 1.6), (3, 740, 1.4), (1, 600, 1.9), (2, 800, 1.35), (3, 620, 1.7), (1, 820, 1.6))[i]
    x = np.zeros(secs(.14 * n + .16))
    for k in range(n): add(x, yap(r, f * (1 + .06 * k), (.09, .13, .16)[i % 3], up, 1, "aea"[k]), (.14, .12, .13)[i % 3] * k, (.8, .9, 1)[k])
    return x


@fx("baggage_beaten", BAG, "It gives up and opens its lid one last time. An old lady looks at the tag. There you are! Awww.", 1, -14, 1, 0, 0, prio="high",
    real=((5.6, 7.2), (250, 2000), (.5, 4.9), (.2, 5.5), "lost and found"), note="On frame 1 of Wipeout. The lid opens on frame 30, the old lady comes on 80 and waves on 105, the leash clicks on 122, and they leave from 126", hits=(.97,))
def _(r, i):
    d = 6.6
    x = np.zeros(secs(d))
    for k, at in enumerate((.02, .17, .36)): add(x, yap(r, 720 * .88 ** k, .10 + .03 * k), at, 1.0 - .2 * k)
    add(x, yap(r, 420, .26, 1.1, 1, "u"), .60, .7)                                                              # it is so tired
    add(x, latch(r, 1.0), .935, 2.6); add(x, _pop(r, 1.1), .97, .8); add(x, creak(r, .4, [(0, 70), (.4, 30)], (420, 900, 1600)), 1.0, .7); add(x, socks(r, .4, 3), 1.1, .7)
    for k, (m, l) in enumerate(((64, .30), (67, .30), (72, .30), (71, .30), (67, .55))): add(x, vibes(m, l + .7, .6, 3), 1.45 + .26 * k, .50)      # a photo of a family on a beach
    awww = [([(0, "o"), (.3, "a"), (.95, "o")], [(0, q), (.3, q * 1.18), (.95, q * .82)], 1.0) for q in (185, 230, 290, 345)]
    from racing import people
    for k in range(4): add(x, _thunk(r, .15, 1.9), 2.35 + .22 * k, .35)                                       # small shoes
    lady = lambda w, p, l: lp(say(r, w, p, [(0, 0), (.04, 1), (l * .8, .85), (l, 0)], l, 1.05, .25, .025, trill=.35, trill_hz=7), 3400, 1)
    add(x, lady([(0, "@"), (.12, "e"), (.3, "a"), (.7, "a")], [(0, 260), (.14, 390), (.35, 470), (.7, 300)], .72), 3.40, 1.0)      # there you are!
    add(x, latch(r, 1.35), 4.03, 1.5)
    add(x, people(r, 1.3, 13, lambda q: q.uniform(0, .15), .85, 1.15, awww, 2300), 4.15, .55)
    for k in range(3): add(x, yap(r, 760 * (1 + .06 * k), .07, 1.5), 4.55 + .16 * k, .45)                      # yes yes yes
    for k in range(14): add(x, modes([620, 1010, 1600], [.035, .025, .015], [1, .6, .3], .07, .0004), 4.7 + .117 * k, .50 * .93 ** k)      # and off they trot
    for k, m in enumerate((72, 76, 79)): add(x, vibes(m, 1.2, .6, 3), 5.35 + .09 * k, .35)
    return x * env([(0, 1), (6.1, 1), (d, 0)], d)
