"""Nana's Handbag, which Big Phony throws, and Grandpa's Nap, which flies off a springboard on your car.
Times come from art/road-items and docs/road-items.md, 30 frames a second."""
from effects import *
from effects import _thunk, _pop, _flap
from bosses import quake
from finale import far
from newcomers import small
from racing import creak
from towers2 import DECOY, ham
from weapons import rubber, tuba, whistle
from weapons2 import ratchet

ITEM = "Road items"
BAGS = "1 the big handbag, 2 the smaller one, 3 the purse"


def clasp(f=1.0):
    """Click. The most expensive part of the bag."""
    return modes(np.array([1650, 2500, 3700]) * f, [.05, .035, .02], [1, .7, .4], .1, .0001)


def stuff(r, d, n, f=1.0):
    """Lipstick, coins, knitting needles, a wrench."""
    x = np.zeros(secs(d + .15))
    for k in range(n): add(x, modes(np.array([1, 1.5, 2.3]) * r.uniform(900, 2600) * f, [.05, .035, .02], [1, .5, .3], .1, .0002), d * (k / n) ** 1.3 + r.uniform(0, .03), r.uniform(.35, 1))
    return x


def rip(r, d=.3, f=1.0):
    t = tline(d)
    return bp(white(r, len(t)), 500 * f, 2900, 1) * (.3 + .7 * (np.sin(phase(glide([(0, 50), (d, 130)], d))) > 0)) * env([(0, .3), (d * .8, 1), (d, 0)], d)


def bite(r, f=1.0):
    """False teeth. They have been waiting for this."""
    return modes(np.array([1250, 2050, 3100]) * f, [.020, .014, .009], [1, .8, .5], .05, .0001) + .5 * modes([520 * f], [.02], [1], .05, .0004)


# ================================================================ Big Phony and the bag

@fx("decoy_bag_take", DECOY, "Big Phony has something behind his back. Tadaa: a handbag that isn't his.", 4, -25, 1, 2000, 4, real=((.6, 1.4), (300, 2300), (.05, 1.0), (.03, 1.1), "a magician who only knows one trick"), note="On frame 1 of PurseTake or BagTake")
def _(r, i):
    x = np.zeros(secs(1.15))
    f = (1, 1.08, .94, 1.04)[i]
    add(x, _flap(r, .9, .12), .05, .6); add(x, stuff(r, .3, 5, f), .15, .3)
    add(x, ham(r, [(0, "m"), (.10, "a"), (.18, "a"), (.24, "a"), (.6, "a")], [(0, 200 * f), (.15, 240 * f), (.24, 300 * f), (.42, 360 * f), (.6, 310 * f)], .62), .38, .9)
    add(x, clasp(f), .95, .9)
    return x


@fx("decoy_bag_throw", DECOY, "Big Phony swings the bag by its handles, once, twice, and lets go.", 3, -23.5, 1, 1500, 4, real=((1.2, 2.2), (200, 1900), (.8, 1.6), (.04, 1.8), "a hammer thrower in a feather boa"), note="On frame 1 of BagThrow, the bag is off after 1.40 s. For the purse use decoy_purse_throw", hits=(1.4,))
def _(r, i):
    x = np.zeros(secs(1.85))
    f = (1, 1.1, .92)[i]
    add(x, _flap(r, .9, .1), .0, .6); add(x, clasp(f), .03, .4)
    for k, at in enumerate((.10, .55, .95)): add(x, whoosh(r, .45, 200 * f, (600, 800, 1100)[k] * f, .6, 1.3, -.9), at, .5 + .25 * k); add(x, stuff(r, .18, 4, f), at + .15, .22)
    add(x, ham(r, [(0, "@"), (.35, "a"), (.6, "a")], [(0, 170 * f), (.4, 330 * f), (.6, 260 * f)], .62), 1.12, .8)
    add(x, whoosh(r, .4, 260 * f, 1500 * f, .12, 1.2, -.8), 1.38, 1.9); add(x, _flap(r, 1.0, .08), 1.385, 2.2); add(x, stuff(r, .08, 4, f), 1.39, .8)
    return x


@fx("decoy_purse_throw", DECOY, "Big Phony throws the purse, like one of his tomatoes.", 3, -25, 1, 1500, 5, real=((.7, 1.4), (300, 2100), (.4, .9), (.03, 1.1), "somebody returning a purse"), note="On frame 1 of PurseThrow, it is off after 0.63 s", hits=(.63,))
def _(r, i):
    x = np.zeros(secs(1.1))
    f = (1, 1.1, .92)[i]
    add(x, _flap(r, 1.2, .07), 0, .6); add(x, stuff(r, .2, 4, 1.2 * f), .10, .3); add(x, ham(r, [(0, "@"), (.12, "o"), (.28, "a")], [(0, 220 * f), (.12, 320 * f), (.28, 260 * f)], .3), .48, .7)
    add(x, whoosh(r, .35, 300 * f, 1700 * f, .10, 1.3, -.8), .615, 1.8); add(x, _flap(r, 1.3, .06), .62, 2.0)
    return x


@fx("decoy_bag_punch", DECOY, "Big Phony tosses the bag up with one boxing glove and punches it away with the other.", 3, -22.5, 1, 1500, 4, real=((1.0, 2.0), (180, 1900), (.7, 1.3), (.04, 1.6), "a very expensive punching bag"), note="On frame 1 of BagPunch, the hit is at 1.07 s", hits=(1.07,))
def _(r, i):
    x = np.zeros(secs(1.6))
    f = (1, 1.1, .92)[i]
    add(x, _flap(r, .9, .1), 0, .6); add(x, rubber(r, 180 * f, .15, .1, .05, .3), .04, .5); add(x, stuff(r, .25, 4, f), .10, .3)
    add(x, rubber(r, 230 * f, .2, .1, .06, .4), .42, .7); add(x, stuff(r, .3, 5, f), .45, .3); add(x, whistle([(0, 500 * f), (.3, 1000 * f), (.56, 620 * f)], .56, .05, .01, r) * env([(0, 0), (.1, 1), (.56, .4)], .56), .46, .22)
    add(x, rubber(r, 125 * f, .4, .1, .12, .5), 1.07, 1.6); add(x, bp(white(r, secs(.1)), 260, 2100, 1) * np.exp(-tline(.1) / .013), 1.07, 1.7); add(x, clasp(f), 1.08, .6)
    add(x, whoosh(r, .4, 300 * f, 1600 * f, .15, 1.2, -.8), 1.08, 1.2)
    return x


@fx("decoy_bag_shop", DECOY, "The souvenir shop fires a handbag. Ka-ching.", 2, -22.5, 1, 1500, 4, real=((.9, 1.9), (250, 2500), (.6, 1.1), (.04, 1.6), "a cash register with a cannon in it"), note="On frame 1 of BagShop, the bag shoots out at 0.80 s", hits=(.8,))
def _(r, i):
    x = np.zeros(secs(1.45))
    f = (1, 1.1)[i]
    add(x, ratchet(r, .3, 9, 1500 * f), .08, .6); add(x, modes(np.array([1050, 2100, 3170]) * f, [.4, .25, .12], [1, .6, .3], .6, .0002), .46, .6); add(x, metal(r, 500 * f, 2300, 6, .08, .16, .0008), .48, .5)
    add(x, _pop(r, .6 * f), .80, 2.0); add(x, _thunk(r, .3, 1.2 * f), .80, 1.3); add(x, whoosh(r, .4, 300 * f, 1700 * f, .12, 1.2, -.8), .81, 1.2)
    return x


@fx("bag_flies", DECOY, "Nana's Handbag turns somersaults in the air, and everybody looks up.", 3, -27, 2, 300, 5, real=((1.2, 1.8), (400, 2500), (.1, 1.5), (.03, 1.6), "a handbag from the tenth floor"), note="From the moment he lets go, 1.6 s long. If the bag flies longer, stretch the pitch")
def _(r, i):
    x = np.zeros(secs(1.62))
    f = (1, 1.1, .92)[i]
    add(x, whistle([(0, 700 * f), (.6, 1250 * f), (1.58, 520 * f)], 1.6, .05, .012, r) * env([(0, 0), (.1, .8), (1.5, 1), (1.6, 0)], 1.6), 0, .45)
    for k in range(5): add(x, _flap(r, 1.1, .09), .10 + .30 * k, .55); add(x, stuff(r, .10, 2, f), .16 + .30 * k, .25)
    return x


@fx("bag_lands", DECOY, "Nana's Handbag lands. Silence. Then everybody wants it.", 3, -21.5, 2, 300, 0, per="by bag", prio="high", real=((.7, 1.6), (150, 1900), (0, .9), (.04, 1.3), "a very full bag on a pavement"), note="On frame 1 of the bag's Land clip. " + BAGS)
def _(r, i):
    x = np.zeros(secs(1.35))
    f = (.9, 1.12, 1.4)[i]
    add(x, _thunk(r, .4, 1.0 * f), 0, 1.5); add(x, rubber(r, 120 * f, .3, .05, .09, .3), 0, 1.0); add(x, stuff(r, .35, (11, 8, 5)[i], f), .01, .7)
    for at, v in ((.36, .5), (.62, .25)): add(x, _thunk(r, .2, 1.4 * f), at, v); add(x, stuff(r, .08, 2, f), at, .4 * v * 2)
    for k in range(5): h = r.uniform(.85, 1.3); add(x, small(r, [(0, .3, "ou" if k % 2 else "oa", (1.0, 1.35, 1.2), 1)], 320 * h, 1.25 + .1 * (h - 1)), .52 + .05 * k, .30)      # oooh
    return x


@fx("bag_fight_loop", DECOY, "They fight over Nana's Handbag. Mine! No, mine!", 1, -26, 2, loop=True, prio="high", note="In 3D on the bag, while it plays its Tug clip. The more surfers, the louder: 8 people 0.7, 15 people 1.0")
def _(r, i):
    d = 6.4
    x = np.zeros(secs(d))
    for k in range(16):                                            # to the left, to the right, two pulls per 0.8 s
        add_wrapped(x, creak(r, .24, [(0, 45), (.12, 80), (.24, 50)], ((360, 800, 1500), (420, 910, 1650))[k % 2]), .4 * k, .35); add_wrapped(x, bp(foam(r, secs(.2), 120), 300, 1500) * np.sin(np.pi * tline(.2) / .2), .4 * k + .05, .35)
        if k % 4 == 1: add_wrapped(x, stuff(r, .15, 3), .4 * k + .1, .3)
    for k in range(27):
        f, l = r.uniform(230, 470), r.uniform(.14, .32)
        a, b = ("ai", "oa", "ea", "ia", "uo", "ei")[r.integers(6)]
        add_wrapped(x, lp(say(r, [(0, "m" if k % 3 else "@"), (.04, a), (l, b)], [(0, f), (l * .5, f * r.uniform(1.2, 1.7)), (l, f * r.uniform(.8, 1.2))], [(0, 0), (.02, 1), (l * .8, .8), (l, 0)], l, r.uniform(1.15, 1.4), .2), 3400), d / 27 * k + r.uniform(0, .15), r.uniform(.25, .55))
    return x


@fx("bag_strains_loop", DECOY, "Nana's Handbag is about to burst.", 1, -26, 2, loop=True, prio="high", note="Instead of bag_fight_loop when little of this bag's health is left, with its Strain clip")
def _(r, i):
    d = 3.2
    x = np.zeros(secs(d))
    for k in range(8): add_wrapped(x, creak(r, .42, [(0, 60), (.2, 130), (.42, 75)], (480, 1040, 1900)), .4 * k, .55); add_wrapped(x, _pop(r, r.uniform(1.6, 2.2)), .4 * k + r.uniform(.1, .3), .4)      # there goes a stitch
    for k in range(12):
        f = r.uniform(230, 430)
        add_wrapped(x, lp(say(r, [(0, "@"), (.35, "i")], [(0, f), (.35, f * 1.25)], [(0, 0), (.08, 1), (.35, 0)], .36, r.uniform(1.15, 1.4), .3, trill=.5, trill_hz=17), 3000), d / 12 * k, .38)      # nnngh
    return x


@fx("bag_bursts", DECOY, "Nana's Handbag bursts. Inside is another one.", 3, -19.5, 2, 300, 0, per="by bag", prio="high", real=((1.0, 2.0), (300, 2700), (.2, .7), (.05, 1.7), "a cupboard, a cork and forty years of small change"), note="On frame 1 of the bag's Burst clip, it goes off on frame 9. " + BAGS, hits=(.27,))
def _(r, i):
    x = np.zeros(secs((1.8, 1.6, 1.35)[i]))
    f = (.88, 1.08, 1.32)[i]
    add(x, rip(r, .28, f), 0, .9); add(x, clasp(f), .24, 1.2)
    add(x, _pop(r, .5 * f), .27, 2.4); add(x, _thunk(r, .35, 1.2 * f), .27, 1.3); add(x, bp(white(r, secs(.2)), 350, 2700, 1) * np.exp(-tline(.2) / .03), .27, 1.4)
    add(x, stuff(r, (1.1, .9, .65)[i], (24, 17, 10)[i], f), .32, .75)
    for k in range(4): h = r.uniform(.85, 1.3); add(x, small(r, [(0, .4, "uoa"[k % 3] + "o", (1.2, 1.7, 1.1), 1)], 330 * h), .32 + .05 * k, .30)
    return x


@fx("bag_pops_out", DECOY, "A smaller bag jumps out of the bag.", 2, -24, 1, 300, 0, per="by bag", real=((.5, 1.2), (350, 2500), (.02, .6), (.03, .9), "a cork that is also a handbag"), note="On frame 1 of PopOut, which starts on frame 9 of the burst before. 1 the smaller handbag, 2 the purse")
def _(r, i):
    x = np.zeros(secs(.95))
    f = (1, 1.28)[i]
    add(x, boing(r, 210 * f, .4, 12, .4), .02, .9); add(x, whistle([(0, 600 * f), (.25, 1200 * f), (.45, 800 * f)], .45, .05, .01, r) * env([(0, 0), (.06, 1), (.45, 0)], .45), .03, .35)
    add(x, _thunk(r, .2, 1.6 * f), .55, .9); add(x, stuff(r, .15, 4, f), .55, .5); add(x, clasp(1.1 * f), .72, .6)
    return x


@fx("bag_teeth_out", DECOY, "In the very last purse are only Nana's false teeth. Clack.", 2, -22.5, 1, 500, 4, prio="high", real=((.6, 1.3), (500, 3300), (.02, .8), (.02, 1.1), "a castanet that bites"), note="On frame 1 of Teeth_PopOut")
def _(r, i):
    x = np.zeros(secs(1.0))
    f = (1, 1.1)[i]
    add(x, _pop(r, 1.2 * f), .01, 1.3); add(x, boing(r, 260 * f, .3, 14, .4), .02, .6)
    for k, at in enumerate((.40, .50, .72)): add(x, bite(r, f * (1, 1.12, .92)[k]), at, 1.4)
    add(x, small(r, [(0, .25, "ia", (1.4, 1.9, 1.5), 1)], 380), .76, .45)                                    # somebody saw them
    return x


@fx("bag_teeth_loop", DECOY, "Nana's false teeth run after them in little trainers, and snap.", 1, -27, 1, loop=True, prio="high", note="With Teeth_Chatter, 0.4 s per round. Also for the World Premiere, when the teeth chase the crowd")
def _(r, i):
    d = 3.2
    x = np.zeros(secs(d))
    for k in range(24): add_wrapped(x, bite(r, (1, 1.1, .94, 1.06)[k % 4]), .1333 * k, (1, .7, .8)[k % 3])
    for k in range(16): add_wrapped(x, bp(white(r, secs(.04)), 500, 2300, 1) * np.exp(-tline(.04) / .006), .2 * k + .06, .5); add_wrapped(x, squeak(r, [(0, 1050), (.03, 1300)], .035, .2, 1900), .2 * k + .07, .18)
    return x


@fx("bag_teeth_gone", DECOY, "One last bite, one last jump, and the teeth are gone.", 2, -25, 1, 500, 4, real=((.5, 1.3), (500, 3300), (0, .6), (.02, 1.0), "a denture with stage experience"), note="On frame 1 of Teeth_Gone")
def _(r, i):
    x = np.zeros(secs(1.1))
    f = (1, 1.1)[i]
    add(x, bite(r, .9 * f), .10, 1.8); add(x, boing(r, 300 * f, .3, 15, .4), .38, .7); add(x, whistle([(0, 900 * f), (.35, 2000 * f)], .35, .05, .01, r) * env([(0, 0), (.05, 1), (.35, 0)], .35), .42, .35); add(x, _pop(r, 1.6 * f), .80, .9)
    return x


# ================================================================ the springboard on the car

@fx("board_out", ITEM, "The springboard folds out of the side of the car.", 3, -27, 1, 150, 5, real=((.2, .6), (350, 2500), (.05, .4), (.02, .5), "a folding table with ambition"), note="On frame 1 of Board_Out, 0.25 s")
def _(r, i):
    x = np.zeros(secs(.45))
    f = (1, 1.1, .92)[i]
    add(x, squeak(r, [(0, 760 * f), (.15, 1100 * f)], .16, .25, 1700), 0, .5); add(x, metal(r, 620 * f, 2500, 6, .05, .12, .0006), .20, 1.1); add(x, modes([330 * f, 610 * f], [.05, .03], [1, .5], .1, .001), .21, 1.0)
    return x


@fx("board_bends_loop", ITEM, "The springboard is bent all the way back and trembles. Let go!", 1, -28, 1, loop=True, often=True, note="While you hold the button. Pitch 0.8 for a short throw to 1.2 for the longest one")
def _(r, i):
    d = 3.2
    x = np.zeros(secs(d))
    for k in range(20): add_wrapped(x, creak(r, .15, [(0, 70), (.08, 95), (.15, 72)], (430, 940, 1750)), .16 * k + r.uniform(0, .02), .55 * r.uniform(.6, 1))
    t = tline(d)
    x += .10 * np.sin(TAU * 105 * t + .5 * np.sin(TAU * 13.125 * t)) * (.7 + .3 * np.sin(TAU * 13.125 * t))
    return x


@fx("board_fling", ITEM, "The springboard lets go: BOING.", 5, -20.5, 1, 200, 5, prio="high", real=((.7, 1.5), (130, 1500), (0, .3), (.08, 1.3), "a swimming pool on a quiet morning"), note="On frame 1 of Board_Fling, the item leaves on frame 4", hits=(.1,))
def _(r, i):
    x = np.zeros(secs(1.25))
    f = (1, 1.08, .93, 1.14, 1.04)[i]
    add(x, whoosh(r, .22, 300 * f, 1300 * f, .5, 1.3, -.8), 0, .9); add(x, modes(np.array([190, 410, 720]) * f, [.10, .06, .04], [1, .7, .4], .2, .0015), .10, 1.8)
    t = tline(1.0)                                                 # the board swings out
    rate = glide([(0, (15, 11, 19, 13, 17)[i]), (1.0, (23, 19, 29, 26, 20)[i])], 1.0)
    g = np.abs(np.sin(phase(rate * .5))) ** .7
    add(x, np.sin(phase(f * (118 + 26 * g))) * np.exp(-t / .24) * (.45 + .55 * g) + .4 * np.sin(phase(2.76 * f * (118 + 26 * g))) * np.exp(-t / .10) * g, .10, 1.5)
    add(x, squeak(r, [(0, 620 * f), (.1, 900 * f)], .11, .2, 1500), .12, .25)
    return x


@fx("board_flick", ITEM, "A quick tap: the springboard flicks something out behind the car.", 4, -24, 1, 150, 6, real=((.3, .8), (180, 1900), (0, .2), (.04, .6), "a ruler on the edge of a desk"), note="On frame 1 of Board_Flick")
def _(r, i):
    x = np.zeros(secs(.65))
    f = (1, 1.1, .92, 1.18)[i]
    t = tline(.5)
    g = np.abs(np.sin(phase(glide([(0, 12), (.5, 24)], .5))))
    add(x, modes(np.array([260, 540, 930]) * f, [.05, .035, .02], [1, .6, .3], .1, .001), .03, 1.4); add(x, np.sin(phase(f * (175 + 45 * g))) * np.exp(-t / .11) * (.4 + .6 * g), .03, 1.2)
    return x


@fx("board_away", ITEM, "The springboard folds away again.", 3, -29, 1, 150, 5, real=((.3, .8), (350, 2500), (.1, .6), (.02, .7), "a folding table that has done its job"), note="On frame 1 of Board_Away, 0.5 s")
def _(r, i):
    x = np.zeros(secs(.7))
    f = (1, 1.1, .92)[i]
    add(x, squeak(r, [(0, 1050 * f), (.3, 700 * f)], .32, .25, 1700), .02, .5); add(x, metal(r, 560 * f, 2300, 6, .09, .22, .0006), .43, 1.0); add(x, modes([300 * f, 560 * f], [.06, .04], [1, .6], .2, .001), .43, 1.0)
    return x


# ================================================================ Grandpa's Nap

def grandpa(r, syllables, f=1.0):
    """(start, length, vowels, heights, loudness)"""
    x = np.zeros(secs(max(s[0] + s[1] for s in syllables) + .1))
    for at, l, v, h, a in syllables:
        x_ = say(r, [(l * k / max(len(v) - 1, 1), c) for k, c in enumerate(v)] if len(v) > 1 else [(0, v), (l, v)], [(l * k / (len(h) - 1), 128 * f * q) for k, q in enumerate(h)], [(0, 0), (min(.04, l * .2), 1), (l * .8, .85), (l, 0)], l, .88, .30, .028, trill=.22, trill_hz=8)
        add(x, x_, at, a)
    return lp(peak_eq(x, 900, 4, 1.4) + .4 * lp(x, 280), 3000)


def snore(r, d, f=1.0):
    y = say(r, [(0, "@"), (d, "a")], [(0, 70 * f), (d * .7, 92 * f), (d, 74 * f)], [(0, 0), (d * .4, .9), (d * .85, 1), (d, 0)], d, .80, .7, trill=.95, trill_hz=25)
    return lp(y, 1900)


@fx("grandpa_sleeps_loop", ITEM, "Grandpa's Nap: he snores. In the air, too.", 1, -24, 1, loop=True, prio="high", note="From the moment he leaves the board until he wakes up, with Grandpa_Sleep, 3.2 s. If nobody is near he just goes on")
def _(r, i):
    d = 6.4
    x = np.zeros(secs(d))
    for k in range(2):
        f = (1, 1.08)[k]
        add_wrapped(x, snore(r, 1.3, f), 3.2 * k + .1, 1.0)
        add_wrapped(x, whistle([(0, 780 * f), (.5, 1150 * f), (1.1, 640 * f)], 1.1, .05, .015, r) * env([(0, 0), (.25, 1), (1.1, 0)], 1.1), 3.2 * k + 1.65, .30); add_wrapped(x, bp(white(r, secs(1.0)), 450, 1500) * env([(0, 0), (.2, 1), (1.0, 0)], 1.0), 3.2 * k + 1.65, .25)
        add_wrapped(x, creak(r, .4, [(0, 25), (.2, 40), (.4, 28)], (350, 760, 1400)), 3.2 * k + 2.7, .30)     # the deckchair
    return x


@fx("grandpa_lands", ITEM, "Grandpa's Nap: he lands in the crowd, chair, parasol and all, and sleeps through it.", 3, -21, 1, 400, 4, prio="high", real=((.7, 1.5), (180, 1900), (0, .3), (.05, 1.2), "a deckchair falling off a balcony, occupied"), note="On frame 11 of Grandpa_Drop, that is when he hits the ground")
def _(r, i):
    x = np.zeros(secs(1.25))
    f = (1, 1.08, .93)[i]
    add(x, _thunk(r, .4, 1.0 * f), 0, 1.5); add(x, modes(np.array([260, 470, 820, 1300]) * f, [.09, .07, .05, .03], [1, .8, .5, .3], .18, .001), 0, 1.6); add(x, creak(r, .3, [(0, 90), (.3, 40)], (340 * f, 740, 1400)), .04, .7)
    add(x, _flap(r, .7, .16), .12, .8); add(x, _thunk(r, .25, 1.4 * f), .37, .7); add(x, bp(np.abs(wobble(r, secs(.25), 40)) * white(r, secs(.25)), 800, 3000), .42, .4)      # the newspaper
    add(x, snore(r, .55, f), .60, .6)
    return x


@fx("grandpa_wakes", ITEM, "Grandpa's Nap: hm? WHAT?", 3, -22, 1, 400, 4, prio="high", real=((.5, 1.1), (180, 1900), (.05, .8), (.04, .9), "a man who was definitely not asleep"), note="On frame 1 of Grandpa_Wake, 0.8 s")
def _(r, i):
    x = np.zeros(secs(.88))
    f = (1, 1.08, .94)[i]
    add(x, snore(r, .16, 1.3 * f), 0, .8); add(x, bp(np.abs(wobble(r, secs(.3), 38)) * white(r, secs(.3)), 700, 3300), .12, .7)
    add(x, grandpa(r, [(0, .14, "@m", (1.2, 1.4, 1.2), .8), (.22, .3, "wa", (1.4, 2.0, 1.7), 1)], f), .17, 1.1); add(x, metal(r, 420 * f, 1900, 6, .07, .2, .001), .45, .5)      # there goes the chair
    return x


@fx("grandpa_shouts", ITEM, "Grandpa's Nap: he takes a very deep breath. QUIET!!", 3, -14, 1, 1000, 2, prio="high", real=((1.7, 3.2), (180, 1700), (.6, 1.6), (.15, 2.8), "a retired sea captain"), note="On frame 1 of Grandpa_Shout, the shout starts on frame 21 and throws everybody back. Turn the music down by 6 dB for 1 s", hits=(.69,))
def _(r, i):
    x = np.zeros(secs(2.6))
    f = (1, 1.06, .95)[i]
    add(x, creak(r, .1, [(0, 60), (.1, 90)], (350, 760, 1400)), 0, .5)
    add(x, svf(white(r, secs(.6)), glide([(0, 420), (.6, 1500)], .6), 1.6)[1] * env([(0, .15), (.3, .6), (.57, 1), (.6, 0)], .6), .03, .45)
    y = grandpa(r, [(0, 1.05, "waie@", (1.7, 2.5, 2.7, 2.6, 1.7), 1)], f)
    z = grandpa(r, [(0, 1.05, "waie@", (.85, 1.25, 1.35, 1.3, .85), 1)], f)
    add(x, np.tanh(2.2 * (y + .8 * z)) * .8, .67, 1.6)
    add(x, bp(white(r, secs(.15)), 250, 2300, 1) * np.exp(-tline(.15) / .02), .67, 1.4); add(x, quake(r, .9, 1.1 * f), .67, 1.1); add(x, whoosh(r, .9, 250, 1300, .15, 1.0, -.8), .68, 1.4)
    e = far(y, 1300, .6, .8); add(x, e, 1.0, .35)                  # everybody within three valleys heard that
    for k in range(5): h = r.uniform(.85, 1.3); add(x, small(r, [(0, .5, "wao", (1.2, 1.8, 1.2), 1)], 340 * h), .95 + .06 * k, .22)
    return x


@fx("grandpa_folds", ITEM, "Grandpa's Nap: he folds his chair and catches his finger, as always.", 3, -24, 1, 800, 4, real=((1.0, 1.8), (250, 2300), (.05, 1.2), (.04, 1.5), "every deckchair ever made"), note="On frame 1 of Grandpa_Fold, 1.3 s")
def _(r, i):
    x = np.zeros(secs(1.5))
    f = (1, 1.08, .94)[i]
    add(x, creak(r, .35, [(0, 40), (.35, 85)], (350 * f, 780, 1500)), .02, .6); add(x, modes(np.array([360, 690, 1170]) * f, [.05, .035, .02], [1, .7, .4], .1, .0006), .42, 1.6)
    add(x, grandpa(r, [(0, .2, "@a", (1.7, 2.1, 1.5), 1)], f), .47, .8); add(x, _flap(r, 1.0, .10), .80, .8); add(x, modes(np.array([410, 760, 1290]) * f, [.05, .035, .02], [1, .7, .4], .1, .0006), 1.02, 1.4)
    add(x, grandpa(r, [(0, .22, "mm", (1.0, .85), 1)], f), 1.10, .6)
    return x


@fx("grandpa_stomps_loop", ITEM, "Grandpa's Nap: he stomps off with everything under his arm. In his day...", 1, -25, 1, loop=True, prio="high", note="With Grandpa_Stomp, two steps per 0.8 s. Fade out over 1 s as he leaves")
def _(r, i):
    d = 6.4
    x = np.zeros(secs(d))
    for k in range(16): add_wrapped(x, _thunk(r, .2, (1.2, 1.35)[k % 2]), .4 * k, .75); add_wrapped(x, modes([340, 660, 1100], [.035, .025, .015], [1, .6, .3], .06, .0008), .4 * k + .03, .35)
    at = .1
    for k, (n, gap) in enumerate(((5, .35), (3, .5), (6, .3), (4, .45))):
        y = grandpa(r, [(.15 * q, .13, ("ma", "wo", "@e", "mu", "ro")[(q + k) % 5], (1.0 * r.uniform(.85, 1.2), 1.25 * r.uniform(.85, 1.2), .95), r.uniform(.6, 1)) for q in range(n)])
        add_wrapped(x, y, at, .75); at += .15 * n + gap + .25
    return x
