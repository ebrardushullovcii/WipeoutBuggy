"""Things to find: four risky shrines and two secrets. Times come from art/finds/README.md, 30 frames a second."""
from effects import *
from effects import _thunk, _pop, _flap, _caw
from band import organ, tune, rim, shaker
from bosses import giant, quake, plank
from breakers import ship_bell
from cars import MAKE, LEVEL, RPM, SPEED, WHO, SAYS, exhaust, fires, rattle, whine
from enemies import honk
from racing import people, creak
from towers2 import ham, sizzle
from weapons import rubber, tuba, whistle
from weapons2 import theremin

FINDS, CART = "Things to find", "Car: shopping cart"
BEAT = 60 / 160


# ================================================================ the Golden Duck

def duck_voice(r, f, d, v=1.0, posh=1.0):
    """A rubber duck, but solid gold: the squeak has a ring to it, and a very high opinion."""
    x = squeak(r, [(0, f * .8), (.03, f * 1.12), (d * .6, f), (d, f * .74)], d, .10, 1150, .3)
    y = lp(honk(r, f * .9, d, 1, .15), 3600) * .45
    n = max(len(x), len(y), secs(d + .2))
    z = np.zeros(n)
    add(z, x, 0); add(z, y, 0)
    add(z, modes([f * 4.02, f * 6.7], [.22, .12], [1, .5], .25, .0002), 0, .10 * posh)
    return z * v


@fx("duck_quack_loop", FINDS, "The Golden Duck: she quacks as long as she sits on your roof. She never stops.", 1, -25, 1, loop=True, prio="high",
    note="12 s. A whole speech with pauses for breath, so it is bearable on the way to the pond. 2D")
def _(r, i):
    d = 12.0
    x = np.zeros(secs(d))
    # phrases: (start, [(gap, height, length)])
    talk = ((0, ((0, 1, .16), (.22, 1, .16), (.44, 1.12, .26))), (1.3, ((0, .94, .14), (.18, 1.06, .20))), (2.4, ((0, 1.18, .34),)),
            (3.4, ((0, 1, .12), (.16, 1.05, .12), (.32, 1.1, .12), (.48, 1.16, .12), (.64, 1.26, .30))), (5.1, ((0, .88, .30),)), (6.1, ((0, 1.1, .16), (.24, .96, .24))),
            (7.0, ((0, 1, .14), (.2, 1.2, .14), (.4, 1, .14), (.6, 1.2, .24))), (8.4, ((0, .82, .42),)), (9.5, ((0, 1.04, .12), (.15, 1.04, .12), (.30, 1.04, .12))), (10.5, ((0, 1.22, .18), (.26, 1.0, .36))))
    for at, notes in talk:
        for g, h, l in notes: add_wrapped(x, duck_voice(r, 430 * h * r.uniform(.98, 1.02), l), at + g, r.uniform(.8, 1))
    return x


@fx("duck_offended", FINDS, "The Golden Duck: you hit a bump. The crown hops, and she is insulted.", 6, -20, 1, 1200, 4,
    real=((.6, 1.7), (400, 2300), (0, 1.1), (.03, 1.4), "a duchess on a bus"), note="On frame 1 of Offended. The quacking stops for it")
def _(r, i):
    x = np.zeros(secs(1.35))
    f = (470, 520, 430, 500, 560, 450)[i]
    add(x, boing(r, 210, .3, 15, .3), 0, .25)
    add(x, modes([1568, 2350, 3520], [.20, .12, .08], [1, .5, .3], .25, .0002), .10, .45); add(x, modes([1568, 2350], [.12, .08], [1, .5], .2, .0002), .24, .28)      # the crown
    add(x, duck_voice(r, f * 1.25, .30), .02, 1.0)
    for k in range(2 + i % 3): add(x, duck_voice(r, f * (.96, 1.08, .9, 1.0)[k], .13), .48 + .17 * k, .55)
    return x


@fx("duck_beam", FINDS, "The Golden Duck: she sees her pond.", 2, -20, 1, 3000, 3, real=((1, 2.1), (450, 2300), (0, 1.4), (.05, 1.8), "a duck in love"), note="From about 60 m, with Beam, once")
def _(r, i):
    x = np.zeros(secs(1.7))
    for k, h in enumerate(((1, 1.12, 1.26, 1.5), (1.2, 1.2, 1.6, 1.35))[i]): add(x, duck_voice(r, 440 * h, ((.14, .14, .14, .5), (.12, .12, .42, .3))[i][k]), ((0, .18, .36, .54), (0, .15, .30, .78))[i][k], .9)
    for k, m in enumerate(((79, 83, 86, 91, 95), (76, 83, 88, 86, 91))[i]): add(x, vibes(m, .9), .50 + .09 * k, .40)
    return x


@fx("duck_leap", FINDS, "The Golden Duck: she leaps into her pond, the fountains greet her. Loot!", 1, -15, 1, 0, 0, prio="high",
    real=((3.2, 5), (300, 2100), (.9, 2.6), (.2, 4.2), "a royal bath"), note="On frame 1 of Leap, she lands after 1.0 s. Turn the music down by 6 dB for 3 s", hits=(1.0,))
def _(r, i):
    d = 4.4
    x = np.zeros(secs(d))
    add(x, duck_voice(r, 500, .12), .02, .5); add(x, duck_voice(r, 560, .12), .18, .6)
    add(x, boing(r, 150, .5, 11, .4), .38, .5)
    add(x, whistle([(0, 520), (.3, 1250), (.6, 700)], .6, .06, .02, r) * env([(0, 0), (.1, 1), (.6, .6)], .6), .42, .35)
    add(x, duck_voice(r, 620, .5), .44, .7)
    add(x, splash(r, 1.6, 1.0, 1.0, 1.2, 1.2), 1.0, 1.2); add(x, plop(r, 300, .2, 2.4), 1.0, 1.0)
    for k in range(2): add(x, svf(foam(r, secs(1.8), 170, .5, -.4), 1700, 1.3)[1] * env([(0, 0), (.1, 1), (1.8, 0)], 1.8), 1.15 + .12 * k, .35)      # fountains
    add(x, chord("g", 2.4, .9, .014, .6), 1.35, 1.1)
    for k, (at, m) in enumerate(((0, 79), (.1875, 83), (.375, 86), (.75, 84), (.9375, 88), (1.125, 91))): add(x, vibes(m, 1.4), 1.35 + at, .5); add(x, marimba(m - 12, .4), 1.35 + at, .5)
    for k in range(3): add(x, duck_voice(r, 480 * (1, 1.12, 1.26)[k], .16), 2.7 + .2 * k, .6)
    return x


# ================================================================ the Wheel of Misfortune

def showman(r, vowels, pitch, d, amps=None, v=1.0):
    """A man who has never lost, because he turns the wheel."""
    a = amps or [(0, 0), (.04, 1), (d * .8, .9), (d, 0)]
    x = say(r, vowels, pitch, a, d, .94, .12, .012, open_q=.52)
    return lp(peak_eq(x, 1450, 6, 1.5), 3900, 1) * v


@fx("wheel_invite", FINDS, "Wheel of Misfortune: 'Step right up!'", 5, -22, 1, 3500, 4, real=((.6, 1.7), (400, 2100), (0, 1.3), (.04, 1.5), "a man with a cane and a waxed moustache"), note="With Invite, when a car is within 40 m, about every 5 s")
def _(r, i):
    v = ("euao", "aeoi", "oaei", "iaou", "ueia")[i]
    f = (185, 205, 170, 195, 215)[i]
    d = (1.1, .95, 1.25, 1.0, 1.15)[i]
    x = np.zeros(secs(d + .3))
    n = len(v)
    p = [(d * k / n, f * h) for k, h in enumerate(((1, 1.3, 1.1, 1.7), (1.2, 1, 1.5, 1.3), (1, 1.15, 1.35, 1.8), (1.4, 1.1, 1.0, 1.5), (1, 1.5, 1.2, 1.6))[i])] + [(d, f * 1.2)]
    a = [(0, 0)] + [q for k in range(n) for q in ((d * (k + .15) / n, 1), (d * (k + .8) / n, .45))] + [(d, 0)]
    add(x, showman(r, [(d * k / n, c) for k, c in enumerate(v)] + [(d, v[-1])], p, d, a), 0)
    add(x, ship_bell(1175, .5), d - .05, .5)
    return x


@fx("wheel_tick", FINDS, "Wheel of Misfortune: the finger rattles over a peg.", 5, -27, 2, 18, 3, often=True, real=((.03, .25), (500, 3000), (0, .02), (.01, .2), "a leather flap on a wooden peg"), note="Once for each of the 12 pegs that passes. The game turns the wheel, so the rattle always fits. Pitch 0.85 for the last three")
def _(r, i):
    f = (1, 1.12, .9, 1.2, .95)[i]
    return hp(modes(f * np.array([740, 1290, 2100]), [.05, .035, .02], [1, (.7, .4, .9, .6, .3)[i], .35], .14, .0004), 200) + (.3, .5, .2, .4, .6)[i] * bp(white(r, secs(.14)), 700, 2600, 1) * np.exp(-tline(.14) / .006)


@fx("wheel_music_loop", FINDS, "Wheel of Misfortune: a barrel organ with bad intentions, while it spins.", 1, -25, 1, loop=True, prio="high", note="6 s, four bars of the battle music. Fade out 0.3 s when the wheel stops")
def _(r, i):
    d = 16 * BEAT
    x = np.zeros(secs(d))
    for e in tune("e4 g4 b4 g4 f4 g4 b4 d5 | c5 b4 a4 b4 g4 - e4 - | a4 c5 e5 c5 b4 a4 g4 a4 | b4 a4 g4 f4 e4 - - -"):
        for det, v in ((0, 1), (.13, .7)): add_wrapped(x, lp(organ(e["n"] + 12 + det, e["len"] * BEAT * .7, .8, .3, 4.5), 3300, 1), e["b"] * BEAT, .40 * v)
    for k, (root, ch) in enumerate(((40, (52, 55, 59)), (45, (52, 57, 60)), (45, (52, 57, 60)), (40, (52, 55, 59)))):
        for q in range(4):
            if q % 2 == 0: add_wrapped(x, tuba(root + (0 if q == 0 else 7), .22, .9, .25), (4 * k + q) * BEAT, .45)
            else:
                for n in ch: add_wrapped(x, organ(n + 12, .13, .8), (4 * k + q) * BEAT, .20)
    return x


@fx("wheel_cheat", FINDS, "Wheel of Misfortune: he looks at the sky and whistles. His glove shoves the wheel.", 1, -18.5, 1, 0, 0, prio="high",
    real=((2.4, 3.4), (500, 2700), (.1, 2.4), (.03, 2.8), "somebody who has done nothing at all"), note="On frame 1 of Cheat, the shove is from 1.12 to 1.55 s. The spin music has stopped before it")
def _(r, i):
    d = 3.0
    x = np.zeros(secs(d))
    for at, a, b, l in ((.10, 1320, 1480, .22), (.36, 1480, 1175, .20), (.62, 1175, 1760, .34)): add(x, whistle([(0, a), (l * .6, b), (l, b)], l, .10, .012, r) * env([(0, 0), (.03, 1), (l - .05, .9), (l, 0)], l), at, .50)
    add(x, creak(r, .43, [(0, 45), (.2, 90), (.43, 60)], (380, 860, 1500)), 1.12, .8)
    add(x, modes([740, 1290, 2100], [.05, .035, .02], [1, .7, .35], .14, .0004), 1.52, 1.5)                    # one more tick
    for at, a, b, l in ((1.75, 1760, 1480, .18), (1.96, 1320, 1480, .18), (2.17, 1480, 1976, .50)): add(x, whistle([(0, a), (l * .6, b), (l, b)], l, .10, .012, r) * env([(0, 0), (.03, 1), (l - .05, .9), (l, 0)], l), at, .55)
    return x


@fx("wheel_curse", FINDS, "Wheel of Misfortune: a curse. He laughs, and his hat hops.", 2, -17, 1, 0, 0, prio="high", real=((1.5, 3.2), (200, 1900), (.02, 2.2), (.1, 2.8), "a villain in a puppet theatre"), note="On frame 1 of Curse. For the effect itself, two waves long")
def _(r, i):
    d = 2.6
    x = np.zeros(secs(d))
    f = (1, 1.1)[i]
    add(x, chord(((40, 46, 52, 55, 58, 64), (41, 47, 53, 56, 59, 65))[i], 1.6, .9, .012, .6), 0, 1.0); add(x, _thunk(r, .6, .9), 0, 1.1)
    v = "ao"[i]
    for k in range((7, 9)[i]): add(x, showman(r, [(0, v), (.15, v)], [(0, 210 * f * (.97, 1.05)[i] ** k), (.05, 300 * f * (.97, 1.05)[i] ** k), (.16, 190 * f)], .17), .35 + (.19, .16)[i] * k, .95); add(x, _thunk(r, .12, 2.2), .42 + (.19, .16)[i] * k, .22)
    return x


@fx("wheel_blessing", FINDS, "Wheel of Misfortune: a blessing. He hates it when you win.", 2, -17.5, 1, 0, 0, prio="high", real=((1.6, 3), (400, 2300), (0, 1.8), (.1, 2.6), "a fairground bell and a bad loser"), note="On frame 1 of Blessing")
def _(r, i):
    x = np.zeros(secs(2.4))
    for k, m in enumerate(((79, 83, 86, 91), (76, 80, 83, 88))[i]): add(x, ship_bell(float(hz(m)), .7), .09 * k); add(x, vibes(m, 1.1), .09 * k, .5); add(x, marimba(m - 12, .4), .09 * k, .7)
    add(x, chord(("g", "e")[i], 1.2, .7, .02, .4), .36, .6)
    add(x, showman(r, [(0, "m"), (.15, "@"), (.6, "@")], [(0, 210), (.12, 240), (.6, 130)], .65), 1.25, .75); add(x, _thunk(r, .2, 1.8), 1.95, .4)      # hmpf, and a foot
    return x


# ================================================================ King of the Sandcastle

@fx("castle_start", FINDS, "King of the Sandcastle: you are on top. 30 seconds, and everybody comes.", 1, -17, 1, 0, 0, prio="high", real=((1.8, 3.2), (300, 1900), (.2, 2.2), (.1, 2.8), "toy trumpets and a bucket drum"), note="When the car reaches the top")
def _(r, i):
    from bosses import horns
    x = np.zeros(secs(2.6))
    for k, (at, l, m) in enumerate(((0, .14, 67), (.1875, .14, 67), (.375, .3, 71), (.75, .14, 69), (.9375, .14, 71), (1.125, .8, 74))): add(x, hp(horns((m, m + 7), l, r), 400), at, .40)
    for k in range(9): add(x, tom((7, 7, 12)[k % 3], k, .6), .1875 * k, .5)
    add(x, people(r, 1.2, 12, lambda q: q.uniform(0, .5)), 1.2, .30)
    return x


@fx("castle_flag", FINDS, "King of the Sandcastle: another flag is up. A quarter of the time is done.", 4, -20, 1, 500, 0, per="step up", real=((.5, 1.4), (400, 2300), (0, .7), (.05, 1.2), "a flag and a bell"), note="Every 7.5 s. 4 is the last one, right before castle_win")
def _(r, i):
    x = np.zeros(secs(1.1))
    add(x, _flap(r, 1.4, .12), 0, .6); add(x, squeak(r, [(0, 700), (.25, 1100)], .25, .3, 1700), 0, .25)
    for k in range(2): m = (67, 71, 74, 79)[i] + 7 * k; add(x, marimba(m, .5), .26 + .12 * k, 1.1); add(x, vibes(m + 12 if m < 80 else m, .6), .26 + .12 * k, .45)
    return x


@fx("castle_squash", FINDS, "King of the Sandcastle: a tower is flattened, and pops up again.", 5, -24, 2, 150, 7, real=((1.0, 2.0), (200, 2100), (0, .9), (.03, 1.6), "a sandcastle made of cake"), note="On frame 1 of Squash, up again from 0.5 s. Small towers: pitch 1.3")
def _(r, i):
    x = np.zeros(secs(1.6))
    f = (1, 1.12, .9, 1.2, 1.05)[i]
    add(x, crunch(r, .28, env([(0, 1900), (.28, 300)], .28), 350, 2100), 0, 1.0); add(x, _thunk(r, .3, 1.4 * f), 0, .8)
    add(x, squeak(r, [(0, 300 * f), (.35, 640 * f)], .38, .25, 900), .55, .35)
    add(x, _pop(r, 1.1 * f), .92, .7); add(x, boing(r, 190 * f, .45, 10, .3), .92, .35)
    return x


@fx("castle_lost", FINDS, "King of the Sandcastle: pushed off. The flags slide down.", 2, -19, 1, 800, 3, real=((.8, 1.8), (250, 1900), (0, 1.0), (.05, 1.5), "a toy trumpet that gives up"))
def _(r, i):
    from bosses import horns
    x = np.zeros(secs(1.5))
    add(x, hp(horns(((62, 67), (64, 69))[i], .85, r, -9), 350), 0, .5)
    add(x, squeak(r, [(0, 1100), (.7, 560)], .7, .3, 1500), .1, .30)
    for k in range(3): add(x, lp(white(r, secs(.1)), 900) * np.exp(-tline(.1) / .015), .85 + .12 * k, .8 * .7 ** k)
    return x


@fx("castle_win", FINDS, "King of the Sandcastle: long live the king. A free upgrade.", 1, -15, 1, 0, 0, prio="high", real=((2.8, 4.4), (300, 2100), (.1, 2.4), (.2, 3.8), "a coronation on a beach"), note="With Win on the crown. Turn the music down by 6 dB for 3 s")
def _(r, i):
    from bosses import horns
    d = 3.9
    x = np.zeros(secs(d))
    for at, l, n in ((0, .16, (67, 71)), (.1875, .16, (67, 71)), (.375, .34, (72, 76)), (.75, .16, (71, 74)), (.9375, .16, (72, 76)), (1.125, 1.5, (74, 79))): add(x, hp(horns(n, l, r), 300), at, .42)
    add(x, chord("c", .9, .9, .01, .5), .375, .9); add(x, chord("g", 2.4, 1, .012, .7), 1.125, 1.4); add(x, crash(1), 1.125, .55); add(x, _thunk(r, .6, 1), 1.125, .9)
    add(x, people(r, 2.4, 26, lambda q: q.uniform(0, 1.0)), 1.15, .5)
    add(x, modes([1568, 2350, 3520], [.6, .4, .2], [1, .5, .3], .7, .0002), 1.5, .45)
    for k in range(4): add(x, clap(k, 1, 9), 1.875 + .1875 * k, .7)
    return x


# ================================================================ the Leap of Shame

@fx("leap_hoop", FINDS, "Leap of Shame: through a hoop.", 5, -18.5, 1, 100, 0, per="step up", prio="high", real=((.6, 1.5), (450, 2700), (0, .6), (.05, 1.3), "a big rubber ring that approves"), note="One for each hoop in a row, 5 is the last one. With Hit")
def _(r, i):
    x = np.zeros(secs(1.15))
    add(x, whoosh(r, .35, 400, 2100, .3, 1.4, -.6), 0, .9); add(x, rubber(r, 210 * 1.08 ** i, .3, .3, .1), 0, .6)
    m = (67, 71, 74, 79, 83)[i]
    for k in range(2 + (i == 4)): add(x, vibes(m + (0, 7, 12)[k], .8, .95), .04 + .08 * k, .7); add(x, marimba(m + (0, 7, 12)[k] - 12, .4), .04 + .08 * k, .8)
    add(x, ship_bell(float(hz(m + 12 if m < 76 else m)), .5), .04, .45)
    return x


@fx("leap_touch", FINDS, "Leap of Shame: you touched the ring. Two gulls strain and complain.", 4, -22, 1, 300, 6, real=((.6, 1.4), (500, 2500), (0, .9), (.03, 1.1), "two gulls who carry too much"), note="With Strain on both gulls")
def _(r, i):
    x = np.zeros(secs(1.05))
    add(x, rubber(r, 160, .3, .2, .12, .5), 0, .9)
    for k in range(6): add(x, _flap(r, 1.3, .08), .05 + .11 * k, .55)
    for k in range(3): add(x, _caw(r, (780, 900, 700, 840)[i] * (1, 1.14)[k % 2], .16, .35), .08 + .24 * k, .8)
    return x


@fx("leap_laugh", FINDS, "Leap of Shame: you missed. Every single seagull laughs at you.", 3, -17, 1, 1500, 3, prio="high", real=((2, 3.6), (600, 2500), (.1, 2.4), (.05, 3.2), "a grandstand full of gulls"), note="With Laugh on all gulls and the jury")
def _(r, i):
    d = 3.1
    x = np.zeros(secs(d))
    for g in range(8):
        f = r.uniform(680, 1080)
        at = r.uniform(0, .5) + (.35 if g > 4 else 0)
        for k in range(r.integers(6, 11)):
            add(x, _caw(r, f * .97 ** k, .11, .12), at + (.14 + .010 * k) * k, r.uniform(.3, .75) * .95 ** k)
    add(x, _caw(r, 980, .5, .3), 2.35, .7)                         # and one who can't stop
    return verb(x, room(rng("cliff"), 1.0, 3200), .3)[:secs(d)]


@fx("leap_score", FINDS, "Leap of Shame: the jury holds up its cards. 1, minus 7, and LOL.", 1, -19, 1, 0, 0, real=((1.4, 2.8), (400, 2500), (.1, 1.6), (.05, 2.2), "three cards and one sad horn"), note="On frame 1 of Score, cards at 0.18, 0.40 and 0.62 s", hits=(.18,))
def _(r, i):
    x = np.zeros(secs(2.2))
    for k in range(5): add(x, _flap(r, 1.4, .05), .02 + .03 * k, .4)      # they shuffle their cards
    for k, at in enumerate((.18, .40, .62)):
        add(x, bp(white(r, secs(.05)), 700, 3000, 1) * np.exp(-tline(.05) / .006), at, 2.2); add(x, modes([390 * .9 ** k, 640], [.06, .04], [1, .5], .1, .0008), at, 1.5)
        add(x, marimba((62, 58, 53)[k], .4), at + .03, 1.0)
    for k in range(3): add(x, _caw(r, 900 * .95 ** k, .12, .1), 1.05 + .17 * k, .55)
    return x


@fx("leap_win", FINDS, "Leap of Shame: all five. The gulls cheer, and don't quite know how.", 1, -15, 1, 0, 0, prio="high", real=((2.6, 4.2), (450, 2300), (.1, 2.4), (.2, 3.6), "a medal ceremony run by seagulls"), note="After the fifth hoop, with Cheer. Turn the music down by 6 dB for 3 s")
def _(r, i):
    d = 3.6
    x = np.zeros(secs(d))
    add(x, chord("c", .8, .9, .008, .5), 0, 1.0); add(x, chord("d", .8, .9, .008, .5), .75, 1.0); add(x, chord("g", 2.0, 1, .012, .7), 1.5, 1.5); add(x, crash(0), 1.5, .5); add(x, _thunk(r, .6, 1), 1.5, .8)
    for k, m in enumerate((79, 83, 84, 86, 88, 91)): add(x, vibes(m, 1.1), (0, .1875, .375, .75, 1.125, 1.5)[k], .55)
    for k in range(16): add(x, _caw(r, r.uniform(760, 1150), r.uniform(.12, .28), .25), .3 + 2.6 * r.random(), r.uniform(.25, .6))
    for k in range(18): add(x, _flap(r, 1.4, .09), .3 + 2.6 * r.random(), .35)
    return x


# ================================================================ Gnorman

@fx("gnorman_too_small", FINDS, "Gnorman catches a boss, measures him and throws him back. Too small.", 1, -16, 1, 0, 0, prio="high",
    real=((12, 14.5), (120, 2300), (3.5, 11.6), (.02, 9), "a fishing trip"), note="On second 0 of TooSmall, the whole 12.4 s in one file. The silences belong to it. Fade the music out from 5.0 to 5.6 s and in again at 12.0 s, and keep everything else quiet from 5.6 to 10.2 s", hits=(8.4, 10.42))
def _(r, i):
    d = 13.6
    x = np.zeros(secs(d))
    for at in (.02, .42): add(x, plop(r, 620, .09, 1.8), at, .30)                                            # the bobber dips, twice
    add(x, creak(r, .3, [(0, 30), (.3, 46)], (420, 900, 1700)), 1.28, .22)                                    # the head turns
    for k in range(8): q = 1250 * 1.09 ** k; add(x, modes([q, q * 1.5, q * 2.2], [.03, .02, .015], [1, .6, .3], .06, .0002), 2.15 + .1 * k, .55)      # eight clicks
    z = tline(.75)
    add(x, bp(np.sin(phase(glide([(0, 1900), (.75, 900)], .75))) * (np.sin(phase(glide([(0, 90), (.75, 40)], .75))) > .3), 700, 3300), 2.40, .16)       # the reel runs
    add(x, modes([2900, 4100], [.06, .04], [1, .4], .1, .0001), 3.18, .45)                                    # hooked. tink
    add(x, whoosh(r, .5, 140, 900, .85, 1.2, -.9), 3.86, 2.4); add(x, creak(r, .4, [(0, 90), (.4, 240)], (330, 720, 1400)), 3.9, .55)      # up he goes
    add(x, boing(r, 74, 1.0, 5, .4), 4.22, .9)
    for k in range(3): add(x, creak(r, .55, [(0, 22), (.28, 34), (.55, 22)], (300, 640, 1200)), 4.75 + .62 * k, .30 * .8 ** k)               # he swings
    add(x, ratchet_(r), 5.42, .32)                                                                             # a ruler, 15 centimetres
    hm = say(r, [(0, "m"), (.5, "m")], [(0, 210), (.2, 235), (.5, 190)], [(0, 0), (.06, 1), (.4, .8), (.5, 0)], .52, 1.25, .1)
    add(x, lp(hm, 1700), 6.35, .28)                                                                            # hmm.
    for k in range(2): add(x, lp(say(r, [(0, "@"), (.12, "@")], [(0, 220), (.12, 195)], [(0, 0), (.02, 1), (.12, 0)], .13, 1.25, .2), 2000), 7.55 + .26 * k, .26)      # tut, tut
    add(x, creak(r, .22, [(0, 60), (.22, 90)], (420, 900, 1700)), 8.18, .30)
    add(x, modes([310, 505, 830], [.10, .07, .05], [1, .7, .4], .2, .0007), 8.40, 1.2)                        # tock: TOO SMALL
    # 9.0 to 10.2: nothing. Nothing at all
    add(x, whoosh(r, .22, 200, 900, .5, 1.3, -.8), 10.20, .7)
    add(x, whoosh(r, 1.0, 260, 2100, .06, 1.2, -.7), 10.40, 2.2); add(x, boing(r, 190, .5, 14, .4), 10.42, .8); add(x, _pop(r, .8), 10.42, 1.4)
    add(x, whistle([(0, 900), (.3, 1500), (1.6, 330)], 1.6, .06, .015, r) * env([(0, .4), (.2, 1), (1.6, 0)], 1.6), 10.46, .30)
    for k in range(8): q = 2300 * .92 ** k; add(x, modes([q, q * 1.5], [.03, .02], [1, .5], .06, .0002), 11.10 + .085 * k, .32)
    far = np.zeros(secs(1.8)); add(far, splash(r, 6, 1.6, .7), 0); add(far, quake(r, 1.2, .9), 0, 1.0)
    add(x, lp(verb(far, room(rng("bay"), 1.4, 1800), .5), 1100), 12.02, .42)                                  # far, far away
    add(x, plop(r, 560, .10, 1.7), 12.75, .32)                                                                 # the bobber is back
    return x


def ratchet_(r):
    x = np.zeros(secs(.2))
    for k in range(5): add(x, modes([2100, 3200], [.012, .008], [1, .5], .03, .0002), .022 * k, .8)
    return x


# ================================================================ the shopping cart

@fx("cart_wheel", FINDS, "The shopping cart: you found one of its four wheels.", 4, -18, 1, 500, 0, per="step up", prio="high", real=((.9, 1.9), (400, 2500), (0, 1.2), (.05, 1.6), "a wheel with a squeak and four notes"), note="1 for the first wheel, 4 for the last. After 4 play unlock_new")
def _(r, i):
    x = np.zeros(secs(1.6))
    for k in range(3): add(x, squeak(r, [(0, 1250), (.06, 1650), (.12, 1350)], .13, .15, 2300), .15 * k, .45)
    add(x, rattle(r, .5, 9, lambda k: modes([r.uniform(1900, 3300)], [.03], [1], .05, .0002)), 0, .35)
    for k in range(i + 1): m = (67, 71, 74, 79)[k]; add(x, marimba(m, .5), .50 + .14 * k, 1.0); add(x, vibes(m + 12 if m < 76 else m, .7), .50 + .14 * k, .5)
    return x


SPEED["shopping_cart"] = (20, 60)
LEVEL["shopping_cart"] = (-32, -27.5, -25)
WHO["shopping_cart"] = (CART, "Rattles")


def shopping_cart(r, rpm, d):
    """No engine worth the name: a wire basket full of loose things on four small wheels, and one of them squeaks. Always the same one."""
    x, f = exhaust(r, d, fires("shopping_cart", rpm), (1, .8), (0, .06), .9, .3, 1300, .3, 1.0)
    x = .35 * loop_filter(x, lambda y: hp(y, 140))
    n = int(d * (7 + 34 * rpm))
    x += .75 * rattle(r, d, n, lambda k: modes(np.array([1, 1.42, 2.1]) * r.uniform(1150, 2300), [.045, .03, .02], [1, .6, .35], .07, .0002), .9)
    for k in range(int(round(d * (.5 + 1.6 * rpm)))): add_wrapped(x, modes([r.uniform(240, 420), 760], [.07, .04], [1, .5], .1, .0015), (k + r.random()) * d / (d * (.5 + 1.6 * rpm)), .8)      # tins, a melon
    turns = max(1, int(round(d * (.5 + 2.9 * rpm))))
    if rpm > .3:
        for k in range(turns):                                     # iiiek ... iiiek
            l = min(.5 * d / turns, .22)
            q = 1180 + 260 * rpm
            add_wrapped(x, squeak(r, [(0, q), (l * .5, q * 1.35), (l, q * 1.1)], l, .12, 2100), k * d / turns, .85)
    x += .5 * loop_of(lambda s: bp(pink(r, secs(s), -.9), 200, 1100), d, .3) * rpm
    return x


MAKE["shopping_cart"] = shopping_cart
for _i, _s in enumerate(RPM):
    fx(f"shopping_cart_{_s}_loop", CART, f"Rattles {SAYS[_s]}", 1, LEVEL["shopping_cart"][_i], 1, loop=True, prio="high", note="How to mix the three: see Engines")(lambda r, i, s=_s: shopping_cart(r, RPM[s], 4.0))


@fx("shopping_cart_boost_start", CART, "Boost: both fire extinguishers go off.", 3, -21, 1, 200, 4, prio="high", real=((.4, 1.1), (700, 3500), (0, .4), (.03, .9), "a fire extinguisher"))
def _(r, i):
    x = np.zeros(secs(.8))
    add(x, click(r, 700), 0, 1.0); add(x, _pop(r, .9), .02, .7)
    add(x, svf(white(r, secs(.7)), glide([(0, 900), (.06, (2300, 2900, 1700)[i]), (.7, (1500, 1100, 2100)[i])], .7), 1.2)[1] * env([(0, 0), (.03, 1), (.7, 0)], .7), .03, .8)
    return x


@fx("shopping_cart_boost_loop", CART, "Boost: two fire extinguishers, full on.", 1, -25, 1, loop=True, prio="high", note="On top of the rattling while boosting. In 0.05 s, out 0.25 s")
def _(r, i):
    d = 3.0
    t = tline(d)
    x = loop_of(lambda s: svf(white(r, secs(s)), 1700, 1.1)[1] + .7 * svf(pink(r, secs(s), -.8), 480, 1)[0], d, .4)
    return x * (1 + .18 * np.sin(TAU * 11 * t) + .1 * np.sin(TAU * 17 * t))


@fx("shopping_cart_land", CART, "The shopping cart lands: everything in it jumps.", 5, -19.5, 1, 150, 6, prio="high", real=((.5, 1.3), (250, 2700), (0, .06), (.03, 1.0), "a shopping trolley down a flight of stairs"), note="Instead of the thump from the game's code. Volume 0.25 to 1.0 with the power of the landing")
def _(r, i):
    x = np.zeros(secs(1.0))
    f = (1, 1.1, .92, 1.18, 1.05)[i]
    add(x, metal(r, 430 * f, 3000, 14, .14, .5, .0007), 0, 1.2); add(x, _thunk(r, .3, 1.5 * f), 0, .9)
    for k in range(11): add(x, modes(np.array([1, 1.45, 2.2]) * r.uniform(900, 2300), [.05, .03, .02], [1, .6, .3], .08, .0003), .05 + r.exponential(.14), .6 * r.uniform(.4, 1))
    add(x, rubber(r, 210, .2, .1, .07), .16, .5); add(x, squeak(r, [(0, 1250), (.07, 1650), (.15, 1300)], .16, .15, 2200), .42, .35)
    return x


@fx("shopping_cart_squeak", CART, "The wheel that always squeaks, in a tight bend.", 6, -26, 1, 250, 6, real=((.15, .6), (900, 3600), (0, .4), (.02, .5), "every supermarket in the world"), note="While turning right, because it pulls to the left")
def _(r, i):
    x = np.zeros(secs(.5))
    f = (1250, 1380, 1160, 1450, 1300, 1210)[i]
    for k in range(1 + i % 3): add(x, squeak(r, [(0, f), (.07, f * 1.4), (.15, f * 1.1)], .15, .12, 2300), .16 * k, 1)
    return x
