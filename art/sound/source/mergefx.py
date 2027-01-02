"""One crazy effect for every merged weapon, docs/merge-effects.md, and the angry goat, docs/road-items.md.
Most of it had no clips when this was made, so the lengths follow the seconds in those two documents."""
from effects import *
from effects import _thunk, _pop, _flap
from band import crash, kick, snare, tom, tune
from bosses import horns, quake
from evolutions3 import flo_snore, paper
from finale import VALLEY, far, rumble
from handbag import ITEM
from king import big_water
from loot import teeth
from newcomers import raspberry, small
from pets import bark, chain
from racing import creak, people
from screens import rev
from supers3 import big_baby, mum, music_box
from towers import arc
from weapons import _flo, rubber, tuba, whistle
from weapons2 import gurgle, ratchet, theremin

S = "Super weapons"
BEAT = 60 / 160


def sad(r, d=.3, f=1.0):
    return small(r, [(0, d, "ou", (1.2, .8), 1)], 310 * f)


# ================================================================ Storm grid: everybody plugged in

@fx("storm_lump", S, "Storm grid: a tower with nothing to do sends its shot through the wool. Glup... it comes out of another tower.", 5, -26.5, 3, 150, 7, often=True, real=((.5, 1.2), (250, 2300), (.05, .9), (.03, 1.0), "a pea in a garden hose, electrified"), note="When a shot goes in. The pop at 0.62 s is where it comes out: if the way takes longer, delay the tower's own shot sound instead")
def _(r, i):
    x = np.zeros(secs(.95))
    f = 2 ** ((i * 2 % 5) / 9 - .2)
    t = tline(.6); w = .5 + .5 * np.sin(phase(glide([(0, 9), (.6, 17)], .6)))
    add(x, plop(r, 210 * f, .14, .5), 0, 1.1); add(x, np.sin(phase(glide([(0, 170 * f), (.6, 520 * f)], .6))) * (.35 + .65 * w) * env([(0, 0), (.05, 1), (.6, .8)], .6), .03, .6); add(x, arc(r, .58, 120 * f, 1900) * (.2 + .8 * w)[:secs(.58)], .03, .35)
    add(x, _pop(r, .9 * f), .62, 1.6)
    return x


# ================================================================ Kraken: the Bouncer

@fx("bouncer_closes", S, "Kraken: the Bouncer. Two giant arms stand at one landing place, and a rope clicks shut. Not with those flip-flops.", 2, -19.5, 1, 0, 3, prio="high", real=((1.4, 2.8), (120, 1700), (.02, 1.6), (.05, 2.4), "a nightclub that has opened on a beach"), note="At the start of a wave, in 3D at the landing place that closes, and quietly for everybody")
def _(r, i):
    x = np.zeros(secs(2.3))
    f = (1, 1.16)[i]
    add(x, quake(r, 1.0, 1.0 * f), 0, 1.2); add(x, splash(r, 4, 1.0, .75), .02, .8); add(x, creak(r, .6, [(0, 24), (.6, 60)], (230, 520, 1000)), .10, .6)
    for k in range(2): add(x, rubber(r, 95 * f, .3, .05, .1, .3), .62 + .16 * k, 1.1)                          # arms folded
    add(x, modes(np.array([980, 1620, 2500]) * f, [.10, .07, .04], [1, .6, .3], .2, .0002), 1.05, 1.3)       # the rope
    add(x, lp(say(r, [(0, "m"), (.18, "m"), (.26, "m"), (.6, "m")], [(0, 78 * f), (.18, 92 * f), (.6, 62 * f)], [(0, 0), (.04, 1), (.18, .8), (.22, .1), (.28, 1), (.6, 0)], .62, .62, .12), 900), 1.25, 1.2)      # mm-mm
    add(x, bark(r, 165 * f, .16, 1, .85), 1.92, .9)
    return x


@fx("bouncer_no", S, "Kraken: the Bouncer turns somebody away. You're not on the list.", 5, -24.5, 1, 1500, 5, real=((.6, 1.5), (150, 1900), (0, 1.0), (.04, 1.3), "a doorman and a very disappointed group"), note="When a group is turned round there, not for each surfer")
def _(r, i):
    x = np.zeros(secs(1.25))
    f = 2 ** ((i * 2 % 5) / 10 - .2)
    add(x, lp(say(r, [(0, "m"), (.14, "m"), (.2, "m"), (.4, "m")], [(0, 86 * f), (.14, 98 * f), (.4, 66 * f)], [(0, 0), (.03, 1), (.13, .8), (.17, .1), (.22, 1), (.4, 0)], .42, .62, .12), 1000), 0, 1.0)
    if i % 2: add(x, bark(r, 175 * f, .14, 1, .85), .40, .8)
    for k in range(3): add(x, sad(r, .36, (1, 1.2, .86)[k] * f), .52 + .07 * k, .45)                          # awww
    return x


# ================================================================ Tsunami: the Big One

@fx("bigone_siren", S, "Tsunami: the Big One. A siren over the whole beach. You may be looking the other way, so listen.", 1, -15, 1, 0, 0, prio="high", real=((3.4, 5.2), (300, 1700), (.4, 3.2), (.3, 4.6), "a small harbour's only siren"), note="2D, 3 s before the wave comes. bigone_wave starts at 3.0 s")
def _(r, i):
    d = 4.2
    t = tline(d)
    p = glide([(0, 196), (.75, 494), (1.5, 392), (2.25, 523), (3.0, 440), (3.4, 523), (d, 150)], d)          # up and down, in time with the battle music
    q = phase(p)
    x = (np.tanh(2.2 * (np.sin(q) + .5 * np.sin(2 * q + .3))) + .35 * np.sin(phase(1.5 * p))) * env([(0, 0), (.3, .8), (3.3, 1), (d, 0)], d)
    x = lp(peak_eq(x, 760, 6, 1.4), 2300)
    return verb(x, VALLEY(), .45)[:secs(d + .3)] * env([(0, 1), (d, 1), (d + .3, 0)], d + .3)


@fx("bigone_wave", S, "Tsunami: the Big One. A wave as wide as the map with ten giant Flos on it takes everybody back to the beach. They love it.", 1, -12.5, 1, 0, 0, prio="high", real=((4.4, 7), (80, 1300), (.8, 2.8), (.4, 6), "a stadium wave made of water and whales"), note="2D while the wave crosses the map, about 5 s. Turn the music down by 6 dB")
def _(r, i):
    d = 6.0
    x = np.zeros(secs(d))
    e = env([(0, .1), (1.6, 1), (3.6, .85), (d, 0)], d, 1.2)
    x += big_water(r, d, e, 230, 1900, 100) * 1.5
    for k in range(10):                                            # ooOOoo, in tune
        m = (52, 59, 64, 55, 62, 67, 57, 64, 71, 76)[k]; f = float(hz(m))
        add(x, _flo(r, [(0, f * .8), (.6, f), (1.8, f * 1.005), (2.4, f * .85)], 2.4, "uou", 1, .1), .45 + .24 * k, .22)
    for k in range(3): add(x, people(r, 1.8, 26, lambda q: q.uniform(0, .9)), 1.1 + 1.1 * k, .42)
    return x


@fx("bigone_lands", S, "Tsunami: the Big One puts everybody down in one big heap. They look around.", 2, -17, 1, 0, 3, prio="high", real=((1.4, 3.0), (150, 1700), (.02, .9), (.05, 2.6), "two hundred people falling off the same surfboard"), note="When they land, in 3D on the heap")
def _(r, i):
    x = np.zeros(secs(2.4))
    f = (1, 1.16)[i]
    add(x, splash(r, 6, 1.3, .8), 0, 1.5); add(x, quake(r, 1.0, 1.0 * f), 0, 1.0)
    for k in range(22): at = .08 + .045 * k * r.uniform(.7, 1.3); add(x, bp(white(r, secs(.06)), 260, 1500, 1) * np.exp(-tline(.06) / .01), at, .8 * .95 ** k); add(x, rubber(r, r.uniform(140, 260), .12, .05, .04, .2), at, .3 * .95 ** k)
    for k in range(6): add(x, small(r, [(0, .7, "uou", (1.0, 1.3, .8), 1)], 280 * r.uniform(.8, 1.3), trill=.2), 1.15 + .09 * k, .24)
    return x


# ================================================================ Ghost army: the Babysitter

@fx("sitter_rises", S, "Ghost army: the Babysitter. Six babies climb on top of each other under one quilt and pretend to be a grown-up.", 2, -19.5, 1, 0, 3, prio="high", real=((1.6, 2.8), (120, 1700), (.05, 2.1), (.05, 2.4), "two children in one long coat, times three"), note="When it stands up, every 20 s")
def _(r, i):
    x = np.zeros(secs(2.35))
    f = (1, 1.16)[i]
    for k in range(6): add(x, big_baby(r, [(0, "@"), (.16, "aoue"[k % 4])], [(0, 200 * f * 1.12 ** k), (.16, 270 * f * 1.12 ** k)], [(0, 0), (.02, 1), (.16, 0)], .17), .04 + .19 * k, .6); add(x, _thunk(r, .15, 1.2 * 1.06 ** k), .10 + .19 * k, .7)
    add(x, _flap(r, .5, .3), 1.22, 1.8)
    add(x, lp(say(r, [(0, "m"), (.16, "m"), (.22, "m"), (.75, "m")], [(0, 82 * f), (.16, 95 * f), (.75, 70 * f)], [(0, 0), (.04, 1), (.15, .7), (.2, .1), (.28, 1), (.75, 0)], .78, .62, .15), 1300), 1.45, 1.3)      # ahem. good evening
    return x


@fx("sitter_loop", S, "Ghost army: the Babysitter stands guard. Hm-hm. Very grown-up.", 1, -26, 1, loop=True, prio="high", note="In 3D on it for 12 s. The weapons that fire out of its sleeve keep their own sounds")
def _(r, i):
    d = 6.0
    x = .5 * loop_of(lambda s: bp(pink(r, secs(s), -1.0), 100, 420), d, .4)
    for k in range(6): add_wrapped(x, _flap(r, .5, .25), 1.0 * k + .3, .35); add_wrapped(x, creak(r, .3, [(0, 26), (.15, 40), (.3, 28)], (280, 620, 1200)), 1.0 * k + .7, .35)
    for at, a, b in ((.4, 84, 100), (2.6, 78, 92), (4.4, 90, 74)): add_wrapped(x, lp(say(r, [(0, "m"), (.5, "m")], [(0, a), (.25, b), (.5, a * .9)], [(0, 0), (.06, 1), (.5, 0)], .52, .62, .15), 1100), at, .9)
    for at, q in ((1.6, 1.0), (3.7, 1.25), (5.4, .9)): add_wrapped(x, big_baby(r, [(0, "@"), (.12, "i")], [(0, 330 * q), (.12, 420 * q)], [(0, 0), (.02, 1), (.12, 0)], .13), at, .35)      # hihi. shh!
    return x


@fx("sitter_falls", S, "Ghost army: the Babysitter falls apart. BOO-HOO! And everybody runs.", 2, -16, 1, 0, 3, prio="high", real=((1.5, 2.8), (150, 1700), (.1, 1.2), (.08, 2.4), "six very big babies who were found out"), note="After 12 s, when everybody within 24 m runs. The BOO is at 0.35 s", hits=(.35,))
def _(r, i):
    x = np.zeros(secs(2.3))
    f = (1, 1.16)[i]
    add(x, creak(r, .3, [(0, 40), (.3, 90)], (280, 620, 1200)), 0, .6); add(x, _flap(r, .5, .3), .10, 1.2)
    for k in range(4): q = f * (1, 1.2, .85, 1.33)[k]; add(x, big_baby(r, [(0, "m"), (.03, "u"), (.26, "u")], [(0, 190 * q), (.08, 290 * q), (.26, 230 * q)], [(0, 0), (.015, 1), (.2, .9), (.26, 0)], .27), .345, 1.0)
    add(x, quake(r, .8, 1.1 * f), .35, 1.3)
    for k in range(6): q = f * (1, 1.2, .85, 1.33, 1.1, .94)[k]; d = .95; add(x, big_baby(r, [(0, "w"), (.08, "u"), (d, "u")], [(0, 260 * q), (.2, 430 * q), (.6, 380 * q), (d, 240 * q)], [(0, 0), (.1, 1), (.7, .8), (d, 0)], d, 1, .35), .72 + .06 * k, .42)
    for k in range(6): add(x, rubber(r, 150 * 1.08 ** k, .15, .1, .06, .3), .80 + .14 * k, .7)
    return x


# ================================================================ Alien abduction: Mum tidies up

@fx("mum_tidies", S, "Alien abduction: Mum tidies up. Pots, noodles and oven gloves fly up into her bag. And not another word.", 7, -24.5, 2, 400, 6, real=((.7, 1.5), (400, 2700), (.05, 1.0), (.04, 1.3), "a teenager's room, three minutes before guests"), note="Each time she takes a layer off somebody, once per group")
def _(r, i):
    x = np.zeros(secs(1.25))
    f = 2 ** ((i * 3 % 7) / 10 - .3)
    for k in range(4): add(x, modes(np.array([430, 700, 1130, 1660]) * f * r.uniform(.8, 1.5), [.08, .06, .04, .025], [1, .8, .5, .3], .14, .0004), .02 + .075 * k * r.uniform(.7, 1.3), .9)
    add(x, svf(white(r, secs(.55)), glide([(0, 400), (.55, 1900)], .55), 2)[1] * env([(0, 0), (.3, 1), (.55, .6)], .55), .10, .7); add(x, _pop(r, .8 * f), .65, 1.3)      # thwoop
    add(x, mum(r, [("aeo"[i % 3], 1.0), ("ouia"[i % 4], 1.35)], 345, .3), .74, .6)
    return x * env([(0, 1), (1.0, 1), (1.10, 0), (1.25, 0)], 1.25)


@fx("mum_tidies_boss", S, "Alien abduction: Mum takes the hat off a boss. In this house we don't wear hats at the table.", 2, -19, 1, 2000, 3, prio="high", real=((1.2, 2.2), (300, 2500), (.1, 1.3), (.05, 1.8), "a general whose mother has arrived"), note="When a boss loses something, and takes 35% more damage for 12 s")
def _(r, i):
    x = np.zeros(secs(1.8))
    f = (1, 1.17)[i]
    add(x, svf(white(r, secs(.6)), glide([(0, 300), (.6, 1700)], .6), 2)[1] * env([(0, 0), (.4, 1), (.6, .7)], .6), 0, 1.0); add(x, _pop(r, .5 * f), .42, 1.8); add(x, boing(r, 150 * f, .4, 10, .4), .43, .7); add(x, _pop(r, .8 * f), .66, 1.0)
    add(x, mum(r, [("a", 1.0), ("e", 1.2), ("o", 1.05), ("i", 1.5)], 335, .62), .80, .85)
    add(x, vibes(74, .7), 1.44, .4); add(x, vibes(71, .7), 1.52, .4)
    return x


# ================================================================ Crab bombers: pit stop for the big ones

@fx("pitstop_part", S, "Crab bombers: they bolt something onto a boss. Wheel, wheel, wheel, wheel, and a rear wing.", 5, -19.5, 1, 300, 0, per="step up", prio="high", real=((.5, 1.3), (300, 3000), (0, .7), (.04, 1.1), "a truck tyre and a very small mechanic"), note="1 to 4 for the wheels, 5 for the wing, then pitstop_go. The notes climb, so you hear how far they are")
def _(r, i):
    x = np.zeros(secs(1.05))
    f = 1.05 ** i
    add(x, _thunk(r, .3, 1.0 * f), 0, 1.4); add(x, rubber(r, 130 * f, .25, .1, .09, .4), 0, 1.0)
    add(x, ratchet(r, .26, 17, 1700 * f), .16, 1.0); t = tline(.28); add(x, np.tanh(2 * np.sin(phase(glide([(0, 210 * f), (.28, 400 * f)], .28)))) * np.sin(np.pi * t / .28) ** .6, .15, .25)
    m = (64, 67, 71, 74, 79)[i]; add(x, marimba(m, .5), .46, 1.2); add(x, vibes(m + 12, .6), .46, .6)
    if i == 4: add(x, metal(r, 420, 2300, 8, .12, .35, .0006), .02, .9)
    return x


@fx("pitstop_go", S, "Crab bombers: GO! The boss is a racing car now, and drives home. Backwards.", 2, -15.5, 1, 1000, 3, prio="high", real=((1.6, 2.8), (120, 2100), (.05, 1.4), (.1, 2.4), "a house with an engine"), note="After the fifth part. Then pitstop_loop on him until he stops")
def _(r, i):
    d = 2.2
    x = np.zeros(secs(d + .1))
    f = (1, 1.17)[i]
    for q, v in ((67, 1), (71, .7), (74, .5)): t = tline(.24); add(x, bp(np.tanh(3 * np.sin(phase(np.full(len(t), float(hz(q)))))), 400, 2900) * np.clip(t / .006, 0, 1) * np.clip((.24 - t) / .03, 0, 1), 0, .5 * v)
    y = rev(r, 2.0, [(0, 26 * f), (.35, 70 * f), (.45, 48 * f), (.95, 98 * f), (1.05, 68 * f), (2.0, 125 * f)], (1, .8, 1, .7), (95, 190, 360), 1300, .55)[:secs(2.0)]
    add(x, y / (np.abs(y).max() + 1e-9) * env([(0, .3), (.2, 1), (2.0, .6)], 2.0), .16, 1.1); add(x, squeak(r, [(0, 520 * f), (.5, 820 * f)], .55, .15, 1500), .18, .6)
    add(x, people(r, 1.2, 12, lambda q: q.uniform(0, .3)), .6, .4)
    return x * env([(0, 1), (d - .3, 1), (d + .1, 0)], d + .1)


@fx("pitstop_loop", S, "Crab bombers: a boss on four wheels, straight through his own surfers.", 1, -20.5, 1, loop=True, prio="high", note="In 3D on the boss for 120 m. For everybody he hits use bomber_kart now and then. Then pitstop_stops")
def _(r, i):
    d = 4.0
    n = int(60 * d)
    x = np.zeros(secs(d))
    for k in range(n): add_wrapped(x, modes(np.array([92, 184, 350]) * r.uniform(.98, 1.02), [.035, .025, .015], [1, .7, .4], .08, .003), k * d / n, (1, .7, .9, .6)[k % 4])
    x += .5 * loop_of(lambda s: bp(foam(r, secs(s), 70, .5, -.9), 200, 1300), d, .4)
    for k in range(3): add_wrapped(x, squeak(r, [(0, 620), (.2, 760), (.45, 600)], .46, .15, 1500), 1.33 * k + .3, .28)
    return x


@fx("pitstop_stops", S, "Crab bombers: the wheels come off. The boss sits there and wonders how he got home.", 2, -18.5, 1, 1000, 3, prio="high", real=((1.4, 2.6), (150, 2100), (.05, 1.2), (.05, 2.2), "a shopping trolley at the bottom of a hill"), note="Where he stops. He is dizzy for 3 s")
def _(r, i):
    x = np.zeros(secs(2.2))
    f = (1, 1.17)[i]
    add(x, squeak(r, [(0, 900 * f), (.5, 480 * f)], .52, .2, 1500), 0, .8); add(x, _thunk(r, .5, .8 * f), .50, 1.6); add(x, metal(r, 330 * f, 2100, 10, .12, .4, .001), .50, 1.1)
    for w in range(4):
        at, gap = .62 + .07 * w, .16 - .02 * w
        for k in range(7): add(x, modes(np.array([330, 610, 1050]) * f * (1 + .12 * w), [.04, .03, .02], [1, .6, .3], .07, .0006), at, .55 * .86 ** k); at += gap; gap *= .82
    for k in range(3): add(x, vibes((83, 79, 86)[k], .4), 1.45 + .17 * k, .3)
    return x


# ================================================================ Flamingo blender: Smoothie

@fx("smoothie_glass", S, "Flamingo blender: Smoothie. One more glass is full. The jug holds twelve.", 12, -23.5, 1, 400, 0, per="step up", real=((.5, 1.1), (350, 2300), (.05, .7), (.04, .9), "a jug under a tap"), note="By how full the jug is: 1 for the first glass, 12 when it's full. It climbs like water in a jug, so you hear how much you have")
def _(r, i):
    x = np.zeros(secs(.9))
    f = 2 ** (i / 12 * 1.25)
    t = tline(.42)
    g = np.maximum(lp(white(r, len(t) + 4800), 20)[4800:], 0); g /= g.max()
    add(x, np.sin(phase(glide([(0, 230 * f), (.42, 330 * f)], .42) * (1 + .25 * g))) * (.3 + .7 * g) * np.sin(np.pi * t / .42) ** .5, 0, 1.0); add(x, bp(foam(r, len(t), 160), 350 * f, 1300 * f) * np.sin(np.pi * t / .42), 0, .5)
    m = (64, 67, 69, 71, 74, 76, 79, 81, 83, 86, 88, 91)[i]; add(x, vibes(m, .5), .40, .8); add(x, modes([float(hz(m)) * 2.7], [.10], [1], .2, .0002), .40, .25)
    if i == 11:
        for k, q in enumerate((79, 83, 86)): add(x, marimba(q, .3), .48 + .07 * k, .8)
    return x


@fx("smoothie_pour", S, "Flamingo blender: Smoothie. All of it goes over the boss. Fruit, flip-flops and sunscreen.", 2, -15, 1, 0, 3, prio="high", real=((1.8, 3.2), (150, 1900), (.05, 1.0), (.06, 2.8), "a paint shop falling on a king"), note="When the jug pours over a boss, it hits him at 0.45 s", hits=(.45,))
def _(r, i):
    x = np.zeros(secs(2.7))
    f = (1, 1.16)[i]
    add(x, _pop(r, .6 * f), 0, 1.2); add(x, whoosh(r, .45, 200, 1100, .9, 1.2, -.9), .0, 1.3); add(x, gurgle(r, .42, 420 * f, 210 * f, 15), .02, .9)
    add(x, splash(r, 7, 1.6, .75, 1.3), .45, 1.9); add(x, plop(r, 110 * f, .3, .5), .45, 2.2); add(x, _thunk(r, .5, .9 * f), .45, 1.3); e = env([(0, 1), (.8, .5), (1.4, 0)], 1.4); add(x, big_water(r, 1.4, e, 220, 1500, 60), .46, 1.0)
    for k in range(13): add(x, plop(r, r.uniform(150, 420), .12, .5), .95 + .10 * k * r.uniform(.7, 1.3), .8 * .92 ** k)
    add(x, _flap(r, 1.3, .06), 1.55, .8)                           # a flip-flop
    add(x, lp(say(r, [(0, "@"), (.5, "u")], [(0, 150 * f), (.5, 95 * f)], [(0, 0), (.05, 1), (.5, 0)], .52, .75, .25, trill=.5, trill_hz=15), 1300), 1.75, .8)      # blub
    return x


# ================================================================ Nuclear ducks: Foam party

@fx("foamparty_patch", S, "Nuclear ducks: Foam party. A patch of foam stays behind.", 6, -27, 2, 250, 7, often=True, real=((.4, 1.1), (500, 2900), (.02, .5), (.04, .9), "somebody pouring bubble bath on a road"), note="When a patch lands, after nuke_boom")
def _(r, i):
    x = np.zeros(secs(.9))
    f = 2 ** ((i * 3 % 6) / 9 - .25)
    add(x, svf(foam(r, secs(.75), 220, .6, -.5), glide([(0, 700 * f), (.2, 1500 * f), (.75, 1000 * f)], .75), 1.3)[1] * env([(0, 0), (.12, 1), (.75, 0)], .75), 0, 1.0)
    for k in range(7): add(x, _pop(r, r.uniform(1.6, 2.5)), .10 + .08 * k * r.uniform(.7, 1.3), .5)
    return x


@fx("foamparty_wade_loop", S, "Nuclear ducks: Foam party. A crowd wades through a bubble bath.", 1, -30, 1, loop=True, often=True, note="In 3D on the closest patch with surfers in it")
def _(r, i):
    d = 5.0
    x = .6 * loop_of(lambda s: bp(foam(r, secs(s), 200, .6, -.6), 700, 2700), d, .4)
    for k in range(34): add_wrapped(x, _pop(r, r.uniform(1.5, 2.6)), r.uniform(0, d), .4 * r.uniform(.4, 1))
    for k in range(12): add_wrapped(x, plop(r, r.uniform(200, 360), .12, .6), d / 12 * k + r.uniform(0, .2), .5)
    for at, q in ((.8, 1.0), (2.6, 1.2), (4.1, .88)): add_wrapped(x, small(r, [(0, .3, "wi", (1.0, 1.5, 1.2), 1)], 340 * q), at, .3)
    return x


@fx("foamparty_goes", S, "Nuclear ducks: Foam party. Something heavy steps in, and one patch after the other goes up.", 8, -20.5, 4, 80, 0, per="step up", prio="high", real=((.6, 1.5), (120, 1700), (0, .1), (.05, 1.3), "a row of very big bubbles"), note="One for each patch in a chain, 1 for the first, stay on 8 after that. The notes climb")
def _(r, i):
    x = np.zeros(secs(1.15))
    f = 2 ** (i / 14)
    add(x, _pop(r, .45 * f), 0, 1.9); add(x, _thunk(r, .35, .95 * f), 0, 1.4); add(x, quake(r, .6, 1.15 * f), 0, .8)
    add(x, bp(foam(r, secs(.8), 160, .5, -.6), 350, 2300) * np.exp(-tline(.8) / .16), 0, 1.7)
    m = (64, 67, 69, 71, 74, 76, 79, 83)[i]; add(x, tuba(m - 24, .2, .8, .4), 0, .6); add(x, marimba(m, .4), .01, .8)
    for k in range(5): add(x, _pop(r, r.uniform(1.6, 2.4)), .25 + .09 * k, .4)
    return x


# ================================================================ Slip and slide: your own bobsleigh run

@fx("bobrun_catches", S, "Slip and slide: your own bobsleigh run. Somebody steps in, and off he goes in a coffin.", 6, -24.5, 2, 250, 7, often=True, real=((.8, 1.6), (300, 2300), (.05, 1.1), (.04, 1.4), "a slide with a lid"), note="When the run catches somebody. Then slide_bob_loop on the coffin")
def _(r, i):
    x = np.zeros(secs(1.35))
    f = 2 ** ((i * 3 % 6) / 9 - .25)
    add(x, squeak(r, [(0, 760 * f), (.08, 1150 * f)], .09, .15, 1700), 0, .7); add(x, modes(np.array([170, 330, 610]) * f, [.07, .05, .03], [1, .6, .3], .12, .0012), .16, 1.8); add(x, _thunk(r, .2, 1.5 * f), .16, .9)      # sit down, please
    add(x, svf(white(r, secs(.9)), glide([(0, 700), (.6, 1900), (.9, 2300)], .9), 1.8)[1] * env([(0, 0), (.25, 1), (.9, 0)], .9), .26, .6)
    add(x, small(r, [(0, .85, "w" + ("oai", "uia", "aoi")[i % 3], (1.0, 1.6, 2.0), 1)], 300 * f), .28, .8)
    return x


# ================================================================ Shark-go-round: shark moat

@fx("moat_loop", S, "Shark-go-round: the tank has a moat. Fins cut through the grass, round and round.", 1, -28, 1, loop=True, prio="high", note="In 3D on the tank while sharks are there. From 3 sharks volume 0.5, from 24 volume 1.0")
def _(r, i):
    d = 8.0
    t = tline(d)
    x = np.zeros(secs(d))
    for k, (rate, ph) in enumerate(((3, 0), (4, 2), (5, 4))):       # three fins come by, each in its own time
        w = np.maximum(np.sin(TAU * rate * t / d + ph), 0) ** 3
        x += loop_of(lambda s: svf(foam(r, secs(s), 110, .5, -.7), (900, 1200, 700)[k], 1.6)[1], d, .4) * w * .9
    for k in range(8): add_wrapped(x, _flo(r, [(0, (82, 92, 82, 98)[k % 4]), (.6, (82, 92, 82, 98)[k % 4] * 1.02)], .6, "mm", 1, .1), 1.0 * k + .1, .30)      # they hum while they wait
    for k in range(5): add_wrapped(x, plop(r, r.uniform(200, 380), .12, .8), 1.6 * k + r.uniform(0, 1), .5)
    return x


@fx("moat_bite", S, "Shark-go-round: a shark jumps out of the lawn and bites.", 8, -24, 3, 120, 8, often=True, real=((.4, 1.1), (300, 2700), (.05, .5), (.03, .9), "a very wet door that slams"), note="On each bite, the jaws snap at 0.18 s", hits=(.18,))
def _(r, i):
    x = np.zeros(secs(.9))
    f = 2 ** ((i * 3 % 8) / 10 - .35)
    add(x, splash(r, 1.6, .45, .9), 0, .8)
    add(x, modes(np.array([1450, 2250, 3100]) * f, [.022, .015, .010], [1, .7, .4], .06, .0001), .18, 1.4); add(x, bp(white(r, secs(.05)), 400, 2700, 1) * np.exp(-tline(.05) / .006), .18, 2.0); add(x, _thunk(r, .2, 1.4 * f), .18, 1.0)
    add(x, small(r, [(0, .18, "@" + "iao"[i % 3], (1.7, 1.2), 1)], 330 * f), .20, .6); add(x, splash(r, 1.4, .5, .85), .46, .7)
    return x


# ================================================================ Meteor shower: moon gravity

@fx("moon_starts", S, "Meteor shower: Moon gravity. Everybody's feet leave the ground. Slowly.", 1, -18, 1, 0, 0, prio="high", real=((1.6, 3.0), (250, 1900), (.1, 2.0), (.1, 2.6), "a lift that has forgotten the floor"), note="2D, every 30 s. Then moon_loop for 8 s")
def _(r, i):
    x = np.zeros(secs(2.5))
    add(x, theremin(1.9, [(0, 196), (1.5, 784), (1.9, 740)], .03, 5) * env([(0, 0), (.2, .8), (1.5, 1), (1.9, 0)], 1.9), 0, .45)
    for k, m in enumerate((55, 62, 67, 71, 74, 79, 83, 86)): add(x, vibes(m, 1.4), .12 + .17 * k, .5)
    for k in range(5): add(x, small(r, [(0, .8, "uo", (1.0, 1.3, 1.7), 1)], 280 * r.uniform(.8, 1.4)), .5 + .13 * k, .16)
    return x


@fx("moon_loop", S, "Meteor shower: Moon gravity. Hop... hop... hop.", 1, -24.5, 1, loop=True, prio="high", note="2D for 8 s. It's one full round, so start it once and let it run out. Put a low-pass at 1500 Hz on the battle music meanwhile, if you can")
def _(r, i):
    d = 8.0
    t = tline(d)
    x = np.zeros(secs(d))
    for k, m in enumerate((67, 74, 71, 79, 76, 83, 74, 78, 71, 79, 74, 83, 72, 76, 69, 74)): add_wrapped(x, vibes(m, 1.8), .5 * k, .5)
    for f, a in ((196, .5), (294, .35), (440, .2)): x += a * .35 * np.sin(TAU * f * t + 1.5 * np.sin(TAU * t / 4))
    for k in range(6): add_wrapped(x, boing(r, (130, 150, 118)[k % 3], .9, 4, .5), 1.333 * k + .1, .40); add_wrapped(x, small(r, [(0, .7, "uou", (1.0, 1.35, 1.0), 1)], (290, 360, 250)[k % 3]), 1.333 * k + .2, .22)
    return x


@fx("moon_ends", S, "Meteor shower: Moon gravity is over. Plonk. All of them.", 1, -19.5, 1, 0, 0, prio="high", real=((.9, 2.2), (150, 1700), (.1, 1.0), (.05, 1.8), "a dance class and a trapdoor"), note="2D, 0.4 s before it ends")
def _(r, i):
    x = np.zeros(secs(1.6))
    add(x, theremin(.42, [(0, 740), (.42, 160)], .02, 6) * env([(0, 1), (.42, .7)], .42), 0, .40)
    for k in range(16): add(x, _thunk(r, .15, r.uniform(1.2, 1.9)), .42 + .02 * k * r.uniform(.5, 1.5), .8 * .93 ** k)
    add(x, quake(r, .5, 1.3), .42, .6); add(x, people(r, .4, 9, lambda q: q.uniform(0, .1), .8, 1.2, words=HURT), .50, .35)
    return x


# ================================================================ Dance floor: the Drop

@fx("drop_build_up", S, "Dance floor: the Drop. Three seconds in which everybody knows what is coming.", 1, -16.5, 1, 0, 0, prio="high", real=((2.9, 3.2), (300, 3300), (2.0, 3.05), (.005, 1.2), "a rollercoaster going up"), note="Exactly 3.0 s, two bars of the battle music: start it on a bar, with Star_BuildUp. Fade the battle music down by 9 dB over it. Then drop_drops on the next bar")
def _(r, i):
    d = 3.0
    x = np.zeros(secs(d))
    b = 0.0
    while b < 7.95:                                                # quarters, eighths, sixteenths, and a roll
        step = 1 if b < 2 else .5 if b < 4 else .25 if b < 6 else .125
        add(x, snare(int(b * 8), .30 + .07 * b), b * BEAT, .30 + .06 * b); b += step
    for k in range(4): add(x, kick(k), k * BEAT, .8)
    t = tline(d)
    s = np.tanh(2.5 * (np.sin(phase(float(hz(52)) * 2 ** (t / d * 1.0))) + .6 * np.sin(phase(1.5 * float(hz(52)) * 2 ** (t / d * 1.0)))))
    x += svf(s, 250 * 2 ** (t / d * 3.6), 2.2)[0] * (t / d) ** 1.2 * .45 + svf(white(r, len(t)), 500 * 2 ** (t / d * 2.4), 1.8)[1] * (t / d) ** 2 * .45
    for k in range(4): add(x, small(r, [(0, .8, "ou", (1.0, 1.4, 2.0), 1)], 260 * (1, 1.2, .85, 1.35)[k]), 2.1 + .02 * k, .20)
    return x * env([(0, 1), (2.80, 1), (2.90, 0), (3.0, 0)], d)    # and for a blink: nothing


@fx("drop_drops", S, "Dance floor: the Drop. Everything you own fires at once, and the whole map jumps.", 2, -12.5, 1, 0, 0, prio="high", real=((1.6, 3.2), (60, 1300), (0, .3), (.15, 2.7), "every drum in the world, once"), note="On the bar after drop_build_up, together with the hit of Bass_Drop. Instead of the sounds of all the towers and weapons that fire, or it's only noise. Battle music back to full right away")
def _(r, i):
    x = np.zeros(secs(2.5))
    t = tline(1.6); f = float(hz((28, 31)[i]))
    add(x, (np.sin(phase(f * (1 + 3 * np.exp(-t / .05)))) + .6 * np.sin(phase(2 * f * (1 + 1.8 * np.exp(-t / .04)))) + .35 * np.sin(phase(4 * f * (1 + .9 * np.exp(-t / .03))))) * np.exp(-t / .5), 0, 1.7)
    add(x, bp(white(r, secs(.4)), 180, 2700, 1) * np.exp(-tline(.4) / .05), 0, 2.4); add(x, crash(i, 1), 0, .7); add(x, _thunk(r, .5, .9), 0, 1.4)
    for k in range(18): at = .02 + r.exponential(.10); add(x, (_pop(r, r.uniform(.5, 1.4)), _thunk(r, .2, r.uniform(1, 1.8)), arc(r, .12, r.uniform(80, 140), 1700), splash(r, 2, .5, .8))[k % 4], at, .55)
    add(x, chord((40, 47, 52, 55, 59, 64) if i == 0 else (43, 50, 55, 59, 62, 67), 1.6, 1, .008, .6), .0, 1.2)
    add(x, people(r, 1.6, 30, lambda q: q.uniform(0, .3)), .30, .55)
    return x


# ================================================================ Fire tornado: Ole!

@fx("ole_throw", S, "Fire tornado: she spins your car round and throws it across the map. OLE!", 2, -15, 1, 1000, 2, prio="high", real=((1.6, 2.8), (200, 2100), (.3, 1.3), (.08, 2.4), "a flamenco dancer with a handbag that is a car"), note="When she catches your car. She lets go at 0.72 s", hits=(.72,))
def _(r, i):
    x = np.zeros(secs(2.3))
    f = (1, 1.16)[i]
    for k, at in enumerate((0, .14, .27, .38, .47, .55, .61, .66)): add(x, modes(np.array([1100, 1800, 2700]) * f, [.025, .018, .012], [1, .7, .4], .06, .0002), at, .9); add(x, _thunk(r, .1, 1.9), at, .5)      # castanets and heels
    add(x, whoosh(r, .72, 200, 1300, .95, 1.2, -.9), 0, 1.4)
    add(x, chord((40, 47, 52, 56, 59, 64), 1.0, 1, .012, .4), .72, 1.0); add(x, bp(white(r, secs(.15)), 350, 2300, 1) * np.exp(-tline(.15) / .02), .72, 3.0); add(x, whoosh(r, 1.2, 300, 1900, .08, 1.1, -.8), .72, 1.8)
    for k in range(4): q = f * (1, 1.26, .84, 1.5)[k]; add(x, small(r, [(0, .16, "@o", (1.2, 1.3), 1), (.17, .8, "e", (1.35, 1.6, 1.2), 1)], 230 * q, 1.15), .70 + .01 * k, .50)      # o-LE!
    return x


@fx("ole_lands", S, "Fire tornado: your car lands in the middle of the crowd. Thank you, thank you.", 2, -15, 1, 1000, 3, prio="high", real=((1.2, 2.6), (120, 1700), (0, .4), (.08, 2.2), "a stage dive with four wheels"), note="On the landing, instead of the car's own landing sound")
def _(r, i):
    x = np.zeros(secs(2.0))
    f = (1, 1.16)[i]
    add(x, _thunk(r, .5, .85 * f), 0, 2.0); add(x, quake(r, 1.0, 1.0 * f), 0, 1.6); add(x, bp(white(r, secs(.2)), 250, 2300, 1) * np.exp(-tline(.2) / .03), 0, 2.0); add(x, chord((40, 47, 52, 56, 59, 64), .5, .9, .004, .3), .02, .7)
    for k in range(7): add(x, small(r, [(0, .5, "w" + "aoieuao"[k], (1.2, 1.8, 1.1), 1)], 330 * r.uniform(.8, 1.3)), .06 + .03 * k, .26)
    for k in range(3): add(x, modes(np.array([1100, 1800, 2700]) * f, [.025, .018, .012], [1, .7, .4], .06, .0002), .95 + .12 * k, .8)
    add(x, people(r, .7, 8, lambda q: q.uniform(0, .3)), 1.15, .35)
    return x


# ================================================================ Pinball: Jackpot

@fx("jackpot", S, "Pinball: JACKPOT! The reels go wild, every bell rings, and a chest pops out in front of you.", 1, -14, 1, 0, 0, prio="high", real=((3.2, 5.0), (500, 3300), (.3, 3.0), (.1, 4.4), "a casino that has made a terrible mistake"), note="At 2,500 hits. The chest pops out at 2.4 s, that's chest_appear and included here. Turn the music down by 6 dB for 3 s", hits=(2.4,))
def _(r, i):
    d = 4.2
    x = np.zeros(secs(d))
    for k in range(30): add(x, modes([740, 1290, 2100], [.03, .02, .012], [1, .7, .35], .06, .0003), .028 * k * (1 + .012 * k), .7)      # the reels
    for k, at in enumerate((1.02, 1.18, 1.34, 1.50, 1.66)): add(x, _thunk(r, .15, 1.6), at, 1.1); add(x, modes([float(hz(76 + (0, 3, 7, 10, 15)[k])) * q for q in (1, 2.76)], [.3, .08], [1, .3], .45, .0002), at, .8)      # 7, 7, 7, 7, 7
    for k in range(34): m = (88, 91, 95, 91)[k % 4]; add(x, modes([float(hz(m)), 2.76 * float(hz(m))], [.12, .04], [1, .25], .2, .0002), 1.72 + .062 * k, .42 * (1 - .012 * k))                                          # rrrring
    add(x, chord("g", 1.0, 1, .008, .5), 1.72, 1.0); add(x, crash(1, .9), 1.72, .45)
    for k in range(26): add(x, modes(np.array([1, 1.51, 2.27]) * r.uniform(1500, 2500), [.09, .06, .03], [1, .5, .3], .14, .0002), 1.8 + .055 * k, .35)      # coins
    add(x, _pop(r, .5), 2.40, 2.6); add(x, _thunk(r, .4, 1.1), 2.40, 1.6); add(x, chord("c", .5, .9, .006, .4), 2.40, .8); add(x, chord("g", 1.6, 1, .012, .7), 2.78, 1.2)
    for k, m in enumerate((79, 83, 86, 91, 95)): add(x, vibes(m, 1.1), 2.78 + .06 * k, .5)
    return x


# ================================================================ the angry goat

def goat(r, f, d, v="ea", wob=.75):
    """Meeeeh. He was eating a towel."""
    x = say(r, [(0, "m"), (.05, v[0]), (d * .6, v[1]), (d, v[1])], [(0, f * .9), (.07, f * 1.15), (d * .6, f), (d, f * .82)], [(0, 0), (.03, 1), (d * .8, .85), (d, 0)], d, 1.02, .22, .03, trill=wob, trill_hz=(11.5 if d > .3 else 17), open_q=.48)
    return lp(peak_eq(x, 1350, 7, 1.5), 3900)


@fx("goat_waits_loop", ITEM, "The angry goat: he sits on the springboard, chews on a beach towel, and doesn't suspect a thing.", 1, -29.5, 1, loop=True, often=True, note="While you aim, with Goat_Hold, on top of board_bends_loop")
def _(r, i):
    d = 3.2
    x = np.zeros(secs(d))
    for k in range(8): add_wrapped(x, crunch(r, .11, env([(0, 200), (.05, 900), (.11, 100)], .11), 300, 1900), .4 * k + r.uniform(0, .03), .9); add_wrapped(x, lp(say(r, [(0, "m"), (.12, "m")], [(0, 150), (.12, 135)], [(0, 0), (.04, 1), (.12, 0)], .13, .95, .2), 900), .4 * k + .18, .45)
    return x


@fx("goat_flies", ITEM, "The angry goat: now he suspects something.", 3, -23.5, 1, 500, 4, prio="high", real=((1.0, 2.0), (450, 2700), (.05, 1.3), (.04, 1.7), "a goat with no parachute"), note="From frame 4 of Board_Fling until he lands")
def _(r, i):
    x = np.zeros(secs(1.65))
    f = (1, 1.07, .94)[i]
    d = (1.3, 1.1, 1.4)[i]
    y = goat(r, 330 * f, d); add(x, y * (.7 + .3 * np.sin(phase(np.full(len(y), 2.6)))), .02, 1.0); add(x, whistle([(0, 700 * f), (.5, 1250 * f), (1.45, 520 * f)], 1.45, .05, .012, r) * env([(0, 0), (.1, .7), (1.45, 1)], 1.45), .02, .28)
    for k in range(5): add(x, _flap(r, 1.2, .07), .10 + .27 * k, .4)
    return x


@fx("goat_lands", ITEM, "The angry goat lands on four feet, shakes himself, and is furious.", 3, -20.5, 1, 500, 4, prio="high", real=((.7, 1.6), (250, 2500), (0, .9), (.04, 1.3), "a table falling on its feet, with an opinion"), note="On frame 4 of Goat_Land, when all four feet touch the ground")
def _(r, i):
    x = np.zeros(secs(1.25))
    f = (1, 1.07, .94)[i]
    for k in range(4): add(x, modes(np.array([420, 760, 1280]) * f * (1, 1.1, .94, 1.05)[k], [.04, .03, .02], [1, .7, .4], .08, .0004), .009 * k, 1.1)
    add(x, _thunk(r, .3, 1.2 * f), 0, 1.4)
    for k in range(4): add(x, _flap(r, 1.4, .05), .22 + .06 * k, .7)                                         # towel and ears
    add(x, goat(r, 290 * f, .52, "ae"), .50, 1.3)
    return x


@fx("goat_run_loop", ITEM, "The angry goat gallops. Somebody is going to be sorry.", 1, -25.5, 1, loop=True, prio="high", note="In 3D on him, with Goat_Run, 0.533 s per jump at 14 m/s")
def _(r, i):
    d = 16 / 30 * 6
    x = np.zeros(secs(d))
    for k in range(6):
        for q, (at, v) in enumerate(((0, 1), (.07, .8), (.16, .9), (.23, .7))): add_wrapped(x, modes(np.array([390, 720, 1230]) * (1, 1.12, .95, 1.06)[q], [.03, .022, .014], [1, .7, .4], .06, .0005), 16 / 30 * k + at, .9 * v); add_wrapped(x, bp(white(r, secs(.04)), 250, 1300, 1) * np.exp(-tline(.04) / .007), 16 / 30 * k + at, .7 * v)
        add_wrapped(x, _flap(r, 1.2, .06), 16 / 30 * k + .3, .35)
        if k in (1, 4): add_wrapped(x, svf(white(r, secs(.16)), 1100, 2)[1] * np.sin(np.pi * tline(.16) / .16), 16 / 30 * k + .32, .6)      # hff
    return x


@fx("goat_butts", ITEM, "The angry goat: BONK, and back where you came from.", 9, -21, 2, 200, 7, often=True, prio="high", real=((.5, 1.2), (250, 2300), (.1, .5), (.04, 1.0), "two coconuts and a farewell"), note="On frame 1 of Goat_Butt, he hits on frame 6", hits=(.17,))
def _(r, i):
    x = np.zeros(secs(1.0))
    f = 2 ** ((i * 4 % 9) / 11 - .35)
    add(x, svf(white(r, secs(.15)), 900, 2)[1] * np.sin(np.pi * tline(.15) / .15), .0, .5)
    add(x, modes(np.array([440, 790, 1340, 2050]) * f, [.08, .06, .04, .02], [1, .8, .5, .3], .14, .0003), .17, 2.1); add(x, _thunk(r, .25, 1.4 * f), .17, 1.6); add(x, boing(r, 230 * f, .3, 13, .4), .18, .4)
    add(x, small(r, [(0, .55, "w" + ("oau", "aou", "iao", "eau")[i % 4], (1.2, 1.9, 1.1), 1)], 330 * f), .20, .7)
    if i % 3 == 0: add(x, goat(r, 310 * f, .20), .62, .6)
    return x


@fx("goat_mad", ITEM, "The angry goat: nobody there? He scrapes the ground and looks around.", 4, -24, 1, 1500, 5, real=((.8, 1.8), (300, 2300), (.02, 1.3), (.04, 1.5), "a bull who is only this tall"), note="With Goat_Mad, now and then")
def _(r, i):
    x = np.zeros(secs(1.5))
    f = (1, 1.08, .93, 1.04)[i]
    for k in range((3, 2, 3, 2)[i]): add(x, bp(foam(r, secs(.2), 120), 350, 2100) * env([(0, 0), (.06, 1), (.2, 0)], .2), .02 + .26 * k, 1.3)
    add(x, svf(white(r, secs(.2)), 1000, 2)[1] * np.sin(np.pi * tline(.2) / .2), .72, .8); add(x, goat(r, (250, 300, 270, 330)[i] * f, (.45, .3, .5, .25)[i], ("ae", "ea", "ao", "ei")[i]), .90, 1.1)
    return x


@fx("goat_leaves", ITEM, "The angry goat: one last look at everybody. He spits out a thread and trots off.", 2, -23, 1, 1500, 4, real=((1.2, 2.3), (350, 2500), (.05, 1.4), (.04, 1.9), "a guest who didn't like the food"), note="On frame 1 of Goat_Leave, 1.5 s, then he pops away")
def _(r, i):
    x = np.zeros(secs(1.9))
    f = (1, 1.16)[i]
    add(x, goat(r, 240 * f, .34, "ao", .5), .10, 1.0); add(x, bp(white(r, secs(.05)), 900, 3300) * np.exp(-tline(.05) / .009), .58, 1.4); add(x, plop(r, 700, .05, 1.5), .70, .5)      # ptt
    for k in range(6): add(x, modes(np.array([420, 760, 1280]) * f * (1, 1.12)[k % 2], [.03, .022, .014], [1, .7, .4], .06, .0005), .85 + .12 * k, .75 * .9 ** k)
    add(x, _pop(r, 1.0 * f), 1.62, 1.3)
    return x
