"""Harpoon chain: a dachshund fired from his kennel. Giant octopus: he swats surfers like flies and never looks up from his paper."""
from effects import *
from effects import _thunk, _pop
from weapons import rubber
from bosses import giant


def bark(r, f, d=.13, v=1.0, small=1.15):
    """A small dog with a big opinion: a voice that opens like a door."""
    x = say(r, [(0, "u"), (d * .3, "a"), (d, "u")], [(0, f * .8), (d * .3, f * 1.45), (d, f * .7)], [(0, 0), (.010, 1), (d * .5, .8), (d, 0)], d, small, .35, .03, trill=.35, trill_hz=55)
    return lp(x, 4500, 1) * v


def chain(r, d, rate, lo=2700, hi=4300):
    """Links hitting links. rate: per second, number or curve."""
    n = secs(d)
    rate = np.broadcast_to(np.asarray(rate, float), (n,))
    x = np.zeros(n)
    for at in np.nonzero(r.random(n) < rate / SR)[0]:
        f = r.uniform(lo, hi)
        add(x, modes([f, f * 1.38, f * .43], [.045, .03, .05], [1, .4, .5], .07, .0001), at / SR, r.uniform(.3, 1))
    return x


# ================================================================ harpoon chain

@fx("harpoon_fire", "Weapons", "Harpoon chain: the kennel fires a dachshund on an anchor chain.", 6, -26, 2, 90, 6, often=True,
    real=((.35, .9), (200, 2300), (0, .3), (.04, .7), "a cork gun, a bark and a running chain"), note="On frame 5 of Kennel_Fire. One for all dogs of a shot, 0.1 s apart at most two")
def _(r, i):
    d = .62
    x = np.zeros(secs(d))
    t = tline(.25)
    f = 2 ** ((i * 2 % 6) / 9)
    add(x, np.sin(phase(f * (170 + 190 * np.exp(-t / .014)))) * np.exp(-t / .045), 0, 1.0)
    add(x, modes(f * np.array([410, 690, 1120]), [.06, .04, .03], [1, .6, .3], .1, .0009), 0, .5)         # the wooden house
    add(x, bark(r, (430, 500, 390, 540, 460, 410)[i]), .05, .75)
    add(x, chain(r, .52, env([(0, 30), (.1, 75), (.35, 45), (.52, 5)], .52)) * env([(0, .5), (.1, 1), (.52, .1)], .52), .03, .45)
    return x


@fx("harpoon_bite", "Weapons", "Harpoon chain: he bites a surfer by the shorts and doesn't let go.", 7, -26, 3, 90, 8, often=True,
    real=((.2, .7), (350, 2600), (0, .3), (.01, .5), "a snap and stretching cloth"), note="On frame 7 of Dog_Bite")
def _(r, i):
    d = .5
    x = np.zeros(secs(d))
    f = 900 * 2 ** ((i * 3 % 7) / 11)
    add(x, modes([f, f * 1.5, f * 2.3], [.04, .03, .02], [1, .7, .4], .08, .0003), 0, 1.1)
    q = 330 * 2 ** ((i * 2 % 7) / 10)
    add(x, squeak(r, [(0, q), (.12, q * 1.9), (.2, q * 1.5)], .20, .25, 1000), .03, .45)                   # elastic
    add(x, lp(say(r, [(0, "@"), (.24, "@")], [(0, 150), (.1, 185), (.24, 150)], [(0, 0), (.04, 1), (.2, .8), (.24, 0)], .24, 1.1, .3, .04, trill=.6, trill_hz=30), 2400), .13, .38)     # grrr
    add(x, chain(r, .2, 40), .02, .40)
    return x


@fx("harpoon_drag_loop", "Weapons", "Harpoon chain: a surfer is dragged over the sand behind the car. One loop for all of them.", 1, -30, 1, loop=True, often=True,
    note="While anyone hangs on a chain, 1 to 1.6 s. Fade in 0.05 s, out 0.15 s")
def _(r, i):
    d = 25 / 24 * 2
    x = loop_of(lambda s: bp(foam(r, secs(s), 130, .5), 350, 1900), d, .3) * .8
    links = chain(r, d, 26)
    x += .42 * links
    for k in range(4):
        y = lp(say(r, [(0, "@"), (.3, "r")], [(0, 140), (.15, 170), (.3, 145)], [(0, 0), (.06, 1), (.24, .8), (.3, 0)], .3, 1.1, .3, .03, trill=.6, trill_hz=29), 2200)
        add_wrapped(x, y, k * d / 4 + r.uniform(0, .1), .32)
    return x


@fx("harpoon_home", "Weapons", "Harpoon chain: reeled in, back into the kennel.", 5, -28, 2, 120, 6, often=True,
    real=((.35, .9), (250, 2700), (0, .35), (.03, .8), "a winch, a wooden clonk and a happy dog"), note="Start on frame 1 of Kennel_Home, the clonk comes 0.25 s later", hits=(.25,))
def _(r, i):
    d = .72
    x = np.zeros(secs(d))
    add(x, chain(r, .25, 70), 0, .55)
    f = 2 ** ((i * 2 % 5) / 8)
    add(x, modes(f * np.array([340, 560, 930]), [.09, .06, .04], [1, .7, .35], .2, .0010), .25, 1.5)
    add(x, _thunk(r, .2, 1.7 * f), .25, .7)
    for k in range(3):                                             # hah hah hah
        add(x, svf(pink(r, secs(.07), -.4), (1100, 1250, 1000, 1180, 1320)[i], 3)[1] * np.sin(np.pi * tline(.07) / .07), .38 + .10 * k, .55)
    return x


# ================================================================ giant octopus

@fx("octopus_swat", "Weapons", "Giant octopus: a fly swatter as big as a car comes down.", 9, -29, 3, 100, 7, often=True,
    real=((.35, .9), (200, 2100), (.1, .32), (.03, .6), "a fly swatter on a table, very large and wet"), note="Start on frame 7 of Arm_Swat, the slap is on frame 13, 0.25 s later. Made from his animation script before the model was finished, so check the timing once", hits=(.25,))
def _(r, i):
    d = .62
    x = np.zeros(secs(d))
    f = 2 ** ((i * 4 % 9) / 9 - .4)
    add(x, whoosh(r, .26, 260 * f, 1500 * f, .9, 1.6, -.6) + .05 * bp(pink(r, secs(.26)), 300, 1500), 0, .55)
    b = .25
    add(x, bp(white(r, secs(.12)), 380 * f, 2100 * f, 1) * np.exp(-tline(.12) / (.007 + .0012 * (i * 2 % 9))), b, 1.6)              # flat plastic
    t = tline(.2)
    add(x, np.sin(phase(f * (105 + 130 * np.exp(-t / .012)))) * np.exp(-t / .04), b, .8)
    for k in range(5):                                             # the little squares of the swatter ring
        q = 2900 * f ** .5 * (1, 1.12, 1.27, .92, 1.4)[k]
        add(x, modes([q], [.07], [1], .1, .0001), b + .004 * k, .22)
    add(x, plop(r, 340 * f, .10, 2.4), b + .22, .50)               # suckers let go
    return x


@fx("octopus_bored", "Weapons", "Giant octopus: 'hmm'. He turns a page. About 1 swat in 10.", 4, -28, 1, 5000, 5,
    real=((.6, 1.5), (180, 2700), (0, 1.0), (.05, 1.3), "somebody reading on a beach"), note="During Octopus_Read")
def _(r, i):
    d = 1.15
    x = np.zeros(secs(d))
    f = (150, 132, 165, 140)[i]
    w = (("mm", .42), ("@m", .5), ("om", .36), ("mm", .6))[i]
    add(x, giant(r, [(0, w[0][0]), (w[1], w[0][1])], [(0, f), (w[1] * .4, f * (1.25, .95, 1.4, 1.1)[i]), (w[1], f * .8)], [(0, 0), (.06, 1), (w[1] * .7, .7), (w[1], 0)], w[1]), 0, 1.0)
    paper = np.abs(wobble(r, secs(.5), 45)) * bp(white(r, secs(.5)), 1100, 4600, 1) * env([(0, 0), (.1, .5), (.28, 1), (.34, .3), (.5, 0)], .5)
    add(x, paper, w[1] + .05, .35)
    return x
