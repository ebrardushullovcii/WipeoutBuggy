"""Tower Defense: the ten newer islands, the giant of the week, the time trials and two towers that fit together. They used the big game's sounds before."""
from effects import *
from effects import _thunk, _pop
from band import marimba, vibes
from loot import coins
from racing import creak, people
from tide_fresh import tin, toot
from weapons import rubber, whistle
from weapons2 import gurgle

T = "Tower Defense"


def bell(f, d=1.2, v=1.0):
    return modes([f, f * 2.01, f * 2.76, f * 4.1], [d, d * .6, d * .4, d * .2], [1, .5, .35, .15], d + .3, .0008) * v


def water(r, d, lo=250, hi=2200, v=1.0):
    return bp(white(r, secs(d)), lo, hi, 1) * env([(0, 0), (d * .2, 1), (d * .5, .6), (d, 0)], d) * v


def ah(r, f0, f1, d, a="o", b="a", size=1.0, breath=.2):
    return say(r, [(0, a), (d * .6, b), (d, b)], [(0, f0), (d * .6, f1), (d, f1 * .92)], [(0, 0), (d * .2, 1), (d * .7, .8), (d, 0)], d, size, breath)


def _far(r, i):
    """What happens on the eleven newer islands, in the order of Tide::Happens from FreeRide on."""
    x = np.zeros(secs(2.2))
    if i == 0:                                                     # free rides: a barrel organ gets up to speed
        at = .05
        for k, m in enumerate((67, 71, 74, 79, 76, 74, 79, 83)): add(x, toot(m, .16, .5), at); add(x, toot(m - 12, .12, .2), at); at += .21 - .014 * k
        add(x, creak(r, .5, [(0, 40), (.5, 110)]), .0, .5); add(x, lp(people(r, .8, 4, lambda q: q.uniform(0, .2), .9, 1.3), 3000), 1.2, .4)
    elif i == 1:                                                   # the whale: a long song from below, and a lot of water
        add(x, ah(r, 95, 210, 1.1, "u", "o", .7, .1), .05, 1.0); add(x, ah(r, 190, 420, 1.0, "u", "o", .8, .1), .1, .25); add(x, water(r, 1.0, 180, 1900), 1.05, .9); add(x, _thunk(r, .5, .5), 1.1, .8)
    elif i == 2:                                                   # happy hour: two glasses, a bell on the bar, and everybody agrees
        add(x, bell(1180, .5), .05, .5); add(x, bell(1420, .5), .09, .4); add(x, coins(r, 9, .5, 1300, 2900), .35, .6); add(x, bell(880, .9), .3, .5); add(x, bell(880, .9), .48, .6)
        add(x, lp(people(r, 1.0, 7, lambda q: q.uniform(0, .15), .8, 1.3), 3200), .7, .6)
    elif i == 3:                                                   # the power fails: everything winds down
        d = 1.1; t = tline(d); f = 220 * np.exp(-t * 1.5); ph = TAU * np.cumsum(f) / SR; add(x, lp(sum(np.sin(k * ph) / k for k in (1, 2, 3, 5)), 1500, 1) * env([(0, 0), (.01, 1), (d * .7, .7), (d, 0)], d), .22, .6)
        add(x, click(r, 420), .03, 1); add(x, _thunk(r, .3, 1.1), .05, 1.0); add(x, bp(white(r, secs(.18)), 700, 2600, 1) * np.exp(-tline(.18) / .05), .05, .8); add(x, ah(r, 260, 170, .5, "o", "o", 1, .3), 1.25, .5)
    elif i == 4:                                                   # low clouds: soft, and a goat bell inside
        add(x, whoosh(r, 1.7, 220, 900, .5, 1.0), .0, 1.2)
        for at in (.5, .74, 1.2): add(x, bell(620 + 30 * r.random(), .35), at, .35)
    elif i == 5:                                                   # flea market: cups and a pot, small change, and one customer who has seen better
        for k in range(6): f = (620, 840, 700, 930, 560, 1010)[k]; add(x, modes([f, f * 1.5, f * 2.3], [.16, .1, .06], [1, .5, .3], .3, .0007), .03 + .10 * k, .5)
        add(x, _thunk(r, .2, 1.4), .05, .6); add(x, coins(r, 7, .45, 1500, 3000), .72, .8); add(x, coins(r, 3, .15, 1300, 2600), 1.15, .7)
        add(x, ah(r, 215, 160, .3, "e", "o", .95, .2), 1.45, .8)
    elif i == 6:                                                   # black ice: it sings, and somebody already lies there
        t = tline(.5); add(x, np.sin(TAU * np.cumsum(1500 * np.exp(-t * 2.2) + 260) / SR) * np.exp(-t / .13), .04, .6); add(x, np.sin(TAU * np.cumsum(1900 * np.exp(-t * 2.6) + 300) / SR) * np.exp(-t / .1), .3, .4)
        for k in range(14): add(x, click(r, r.uniform(1200, 2600)), .1 + .05 * k + r.uniform(0, .03), .35)
        add(x, squeak(r, [(0, 900), (.4, 420)], .4, .2, 1100), .85, .6); add(x, _thunk(r, .3, .9), 1.28, 1.0)
    elif i == 7:                                                   # full beam: a big switch, a lamp that hums itself bright, the horn answers
        add(x, click(r, 500), .04, 1); add(x, _thunk(r, .3, .8), .06, .9); t = tline(1.0); add(x, lp(np.sin(TAU * np.cumsum(110 + 110 * t) / SR) + .5 * np.sin(TAU * np.cumsum(220 + 221 * t) / SR), 1600, 1) * env([(0, 0), (.8, 1), (1, 0)], 1.0), .15, .4)
        for m, v in ((50, .8), (57, .5), (62, .4)): add(x, toot(m, .8, v), 1.05)
    elif i == 8:                                                   # closing sale: a hand bell, and everybody runs
        for k in range(7): add(x, bell(1050 * (1, 1.03)[k % 2], .3), .03 + .085 * k, .5)
        for k in range(12): add(x, _thunk(r, .1, r.uniform(1.4, 2)), .6 + .075 * k + r.uniform(0, .03), .5)
        add(x, lp(people(r, .8, 5, lambda q: q.uniform(0, .2), .9, 1.35), 3200), .75, .45); add(x, coins(r, 8, .4, 1500, 3200), 1.3, .5)
    elif i == 10:                                                  # lemonade: ice cubes in a glass as big as a house, and a long pull on a straw
        for k in range(5): f = (900, 1120, 780, 1010, 860)[k]; add(x, modes([f, f * 1.6, f * 2.4], [.12, .08, .05], [1, .5, .3], .25, .0007), .03 + .09 * k, .55); add(x, _pop(r, 1.2 + .1 * k), .06 + .09 * k, .4)
        add(x, gurgle(r, .8, 240, 620, 16), .6, .9); add(x, ah(r, 300, 430, .5, "a", "a", 1, .25), 1.5, .7); add(x, bell(1180, .5), 1.5, .3)
    else:                                                          # a saucer: a wobbling saw from another world, and the corn lies down
        d = 1.5; t = tline(d); f = 430 + 130 * np.sin(TAU * 5.2 * t) + 120 * t; add(x, (np.sin(TAU * np.cumsum(f) / SR) + .3 * np.sin(TAU * np.cumsum(f * 2.01) / SR)) * env([(0, 0), (.3, 1), (1.1, .8), (d, 0)], d), .02, .5)
        add(x, water(r, .9, 500, 2400), 1.0, .8)
    return x


@fx("tide_far", T, "Something happens on one of the eleven newer islands. One for each, in the order of Tide::Happens from FreeRide on.", 11, -18, 1, 1500, 0, prio="high", real=((.9, 2.2), (120, 2800), (0, 1.9), (.03, 2.0), "a beach town with a full calendar"), note="Free rides, the whale, happy hour, power cut, low clouds, flea market, black ice, full beam, closing sale, crop circles, lemonade")
def _(r, i): return _far(r, i)


@fx("tide_turn_go", T, "The turntable under your towers starts to turn: a lever, old gears, and a bit of barrel organ.", 3, -20, 1, 600, 0, real=((.5, 1.5), (150, 2600), (0, 1.1), (.03, 1.3), "a carousel that was oiled last year"), note="Instead of TireTank, once a turn")
def _(r, i):
    x = np.zeros(secs(1.5)); add(x, click(r, 600), .02, .8); add(x, _thunk(r, .25, .9), .05, .8); at = .15
    for k in range(9): add(x, click(r, 480 + 60 * i), at, .55); add(x, _thunk(r, .09, 1.6), at, .35); at += .15 - .011 * k
    for k, m in enumerate(((67, 74, 71), (71, 79, 74), (64, 71, 79))[i]): add(x, toot(m, .15, .45), .35 + .2 * k)
    add(x, creak(r, .6, [(0, 40), (.6, 85 + 8 * i)]), .2, .5)
    return x


@fx("tide_turn_stop", T, "The turntable stops, a bit too far, and a bit back.", 3, -20.5, 1, 600, 0, real=((.3, 1.1), (110, 2400), (0, .7), (.03, .9), "a big drawer that hits the end"), note="Instead of CastleBoing, once a turn")
def _(r, i):
    x = np.zeros(secs(1.1)); add(x, creak(r, .25, [(0, 90 + 8 * i), (.25, 42)]), .0, .7); add(x, _thunk(r, .35, .8 + .08 * i), .22, 1.1); add(x, rubber(r, 130 + 20 * i, .4, .2, .2, .3), .24, .6); add(x, _thunk(r, .2, 1.3), .48, .5)
    return x


@fx("tide_tidy", T, "The junk is gone and the place is yours: a broom, a last tin, and two notes that are proud of it.", 4, -19, 1, 1000, 0, real=((.6, 1.7), (250, 2800), (0, 1.0), (.03, 1.3), "a neighbour with a broom"), note="Instead of KickerGold")
def _(r, i):
    x = np.zeros(secs(1.6))
    for k in range(3): add(x, bp(white(r, secs(.13)), 600, 2400, 1) * env([(0, 0), (.05, 1), (.13, 0)], .13), .02 + .17 * k, .8)
    f = 520 + 70 * i
    for k in range(4): add(x, modes([f, f * 1.47, f * 2.3], [.14, .1, .06], [1, .6, .4], .3, .0007), .5 + .08 * k * (1 - .1 * k), .45 * .8 ** k)
    a, b = ((71, 79), (67, 76), (74, 79), (69, 78))[i]
    for at, m in ((.8, a), (.93, b)): add(x, marimba(m, .55), at, .9); add(x, vibes(m, .8), at, .4)
    return x


@fx("tide_plug", T, "A tower gets its cable: the plug goes in, and something behind the wall begins to hum.", 4, -20.5, 1, 150, 3, real=((.25, .9), (110, 2700), (0, .5), (.02, .7), "a caravan that arrives"), note="When one more tower has power on Extension Cord Island")
def _(r, i):
    x = np.zeros(secs(.9)); add(x, click(r, 900 + 80 * i), .02, .8); add(x, _thunk(r, .15, 1.7), .05, .9); add(x, bp(white(r, secs(.05)), 900, 2700, 1) * np.exp(-tline(.05) / .012), .055, .7)
    d = .55; t = tline(d); f = (100, 110, 120, 104)[i]; add(x, lp(sum(np.sin(TAU * f * k * t) / k for k in (1, 2, 3, 4, 6)), 1100, 1) * env([(0, 0), (.1, 1), (.3, .6), (d, 0)], d), .1, .5); add(x, marimba((79, 76, 81, 74)[i], .3), .16, .4)
    return x


@fx("tide_floe_crack", T, "The red floe has a crack. It won't be here tomorrow.", 3, -18.5, 1, 1500, 0, prio="high", real=((.5, 1.6), (150, 2700), (0, 1.0), (.03, 1.3), "a lake in March"), note="Instead of TowerAlarm, one wave ahead")
def _(r, i):
    x = np.zeros(secs(1.5)); t = tline(.5); at = .03
    for k in range(6 + i): add(x, click(r, r.uniform(700, 2200)), at, 1 - .08 * k); add(x, _thunk(r, .12, r.uniform(1.1, 2)), at, .6); at += r.uniform(.03, .11)
    add(x, np.sin(TAU * np.cumsum(1300 * np.exp(-t * (3 + .4 * i)) + 210) / SR) * np.exp(-t / .15), .05, .7); add(x, np.sin(TAU * np.cumsum(900 * np.exp(-t * 3) + 160) / SR) * np.exp(-t / .2), .4, .6)
    for k, m in enumerate((74, 73)): add(x, vibes(m, .9), .72 + .2 * k, .55); add(x, marimba(m, .5), .72 + .2 * k, .5)
    return x


@fx("tide_floe_off", T, "The floe breaks off and sails away with everything you built. It waves, in its way.", 3, -18, 1, 1500, 0, prio="high", real=((.9, 2.4), (110, 2400), (0, 1.5), (.03, 2.2), "a moving van made of ice"), note="Instead of WhaleFall and KingWaveBreaks")
def _(r, i):
    x = np.zeros(secs(2.3)); add(x, _thunk(r, .5, .55), .03, 1.2)
    for k in range(9): add(x, click(r, r.uniform(600, 2000)), .03 + .03 * k, .7)
    add(x, creak(r, .8, [(0, 62 + 6 * i), (.5, 34), (.8, 44)]), .15, .9); add(x, water(r, 1.5, 200, 1700), .5, .9)
    for k, m in enumerate(((62, 57), (64, 59), (60, 55))[i]): add(x, toot(m, .3 + .2 * k, .4), 1.25 + .36 * k)
    return x


@fx("tide_half_price", T, "One kind of tower is half price this wave: a price tag, a stamp, and a small till.", 5, -20.5, 1, 1500, 0, real=((.4, 1.3), (300, 2900), (0, .8), (.03, 1.1), "a shop that always closes tomorrow"), note="Instead of NorbertBell, once a wave on that island. Five versions, since it comes so often")
def _(r, i):
    x = np.zeros(secs(1.2)); add(x, bp(white(r, secs(.12)), 700, 2600, 1) * np.exp(-tline(.12) / .04), .02, .7); add(x, _thunk(r, .22, 1.3), .15, .9)
    f = (1050, 940, 1180, 1000, 1260)[i]; add(x, bell(f, .45), .32, .45)
    if i % 2: add(x, bell(f * 1.26, .45), .43, .4)
    add(x, coins(r, 4 + i % 3, .22, 1400, 3000), .45, .5); add(x, marimba((74, 71, 79, 76, 69)[i], .4), .33, .5)
    return x


@fx("tide_ring_bursts", T, "One of the rubber rings around the giant bursts. It was under a lot of pressure.", 6, -17, 1, 200, 3, prio="high", real=((.35, 1.3), (110, 2700), (0, .7), (.01, 1.0), "a paddling pool and a nail"), note="Instead of balloon_pops and strike_sign. Many times a game")
def _(r, i):
    x = np.zeros(secs(1.1)); add(x, _pop(r, .5 + .05 * i), .01, 1.0); add(x, _thunk(r, .4, .6 + .06 * i), .01, 1.1); add(x, bp(white(r, secs(.08)), 400, 2000, 1) * np.exp(-tline(.08) / .016), .01, .7)
    d = (.34, .24, .42, .28, .38, .2)[i]; q = tline(d); flap = np.cumsum(np.interp(q, [0, d], [(31, 26, 36, 29, 24, 33)[i], 12])) / SR                      # no note in it: only air, and the rubber that flaps behind it
    add(x, bp(white(r, len(q)), 600, 2300, 1) * (.35 + .65 * np.abs(np.sin(np.pi * flap))) * env([(0, 0), (.02, 1), (d * .5, .6), (d, 0)], d), .05, .75); add(x, bp(pink(r, len(q), -1), 130, 500) * env([(0, 0), (.02, 1), (d, 0)], d), .05, .9)
    add(x, rubber(r, 110 + 12 * i, .3, .3, .2, .4), .10 + d, .55)
    if i % 2: add(x, rubber(r, 150 + 12 * i, .2, .3, .2, .4), .31 + d, .3)
    return x


@fx("tide_giant_drinks", T, "The giant puts his mouth to your tank and drinks. He doesn't use a straw.", 4, -18, 1, 500, 0, prio="high", real=((.6, 2.0), (100, 2000), (0, 1.2), (.03, 1.5), "a cow the size of a hotel"), note="Instead of whirlpool_gulp")
def _(r, i):
    x = np.zeros(secs(2.0)); f = (150, 128, 172, 140)[i]
    at = .03; add(x, gurgle(r, .35, 260, 420, 14), at, .5); at += .26                                 # the lips go in
    for k, g in enumerate(((.33, .18, .42), (.21, .19, .33, .24), (.2, .38, .24), (.2, .29, .18, .31))[i]):
        d = .2; q = tline(d); p = f * (1.25 - .07 * k) * (1 + .9 * (q / d) ** 1.5)                    # glug: a hollow tank, and a big bubble that goes up in it
        b = np.sin(TAU * np.cumsum(p) / SR) * np.sin(np.pi * np.clip(q / d, 0, 1)) ** .7
        add(x, b + .45 * svf(pink(r, len(q), -.5), p * 3.1, 5)[1] * np.sin(np.pi * q / d), at, 1.0); add(x, .35 * b, at + .07, 1.0)
        for w in range(2): add(x, _pop(r, r.uniform(1.0, 1.7)), at + .12 + .05 * w, .35)
        at += g
    if i == 0: add(x, ah(r, f * .8, f * .58, .5, "a", "o", .62, .45), at + .14, .9)                     # only the first one is sorry that it's over
    elif i == 2: add(x, ah(r, f * .9, f * .74, .55, "a", "a", .7, .8), at + .12, .6); add(x, bp(pink(r, secs(.6), -.4), 500, 2200) * env([(0, 0), (.08, 1), (.6, 0)], .6), at + .12, .8)
    else: q = tline(.28); add(x, np.sin(TAU * np.cumsum(f * (1.5 - .8 * q / .28)) / SR) * env([(0, 0), (.03, 1), (.28, 0)], .28), at + .05, 1.0); add(x, _thunk(r, .2, .7), at + .26, .6)
    return x


@fx("tide_tier", T, "A tier of the giant is done, and the next one is bigger. Each of the five is one step higher.", 5, -17, 1, 2000, 0, prio="high", real=((1.0, 2.6), (120, 2800), (0, 1.6), (.03, 2.4), "a strongman machine at the fair"), note="Version 1 is the first tier, version 5 the last one")
def _(r, i):
    x = np.zeros(secs(2.5)); add(x, _thunk(r, .5, .6), .02, 1.2); add(x, tin(r, i, 1, .8), .02); at = .2; base = (64, 67, 69, 71, 74)[i]
    for k in range(3 + i): m = 52 + int(round((base - 52) * k / (2 + i))); add(x, marimba(m, .4), at, .8); add(x, tin(r, k, .35, 1 + .06 * k), at); at += .09
    for m in (base, base + 5 if i < 4 else base + 9, base + (7 if i < 4 else 5)): add(x, toot(m, .5 + .12 * i, .4), at + .03); add(x, vibes(m, 1.2), at + .03, .35)
    add(x, bell(float(hz(base + 12)), .8), at + .03, .35); add(x, lp(people(r, .9, 3 + 2 * i, lambda q: q.uniform(0, .15), .85, 1.3), 3200), at + .2, .3 + .07 * i)
    return x


@fx("tide_medal", T, "A medal for the time trial: it is put around your neck, and it is heavier than it looks.", 3, -17.5, 1, 3000, 0, prio="high", real=((1.0, 2.6), (200, 2900), (0, 1.5), (.03, 2.4), "a school sports day, first to third"), note="Version 1 is bronze, 2 silver, 3 gold")
def _(r, i):
    x = np.zeros(secs(2.6)); ns = ((67, 71, 74), (67, 71, 74, 79), (67, 71, 74, 79, 83, 86))[i]
    for k in range(5): add(x, tin(r, k, .25 + .1 * k, 1.1), .02 + .05 * k)
    at = .32
    for k, m in enumerate(ns): l = .13 if k < len(ns) - 1 else .5; add(x, toot(m, l, .5), at); add(x, marimba(m, .5), at, .6); at += .125
    add(x, bell((700, 880, 1050)[i], 1.2), at, .6); add(x, bell((700, 880, 1050)[i] * 1.5, .9), at + .09, .3); add(x, lp(people(r, 1.0, 4 + 4 * i, lambda q: q.uniform(0, .2), .85, 1.3), 3200), at + .05, .3 + .1 * i)
    return x


@fx("tide_pair", T, "These two towers would fit together: two looks, and a hum that can't wait.", 4, -21, 1, 300, 0, real=((.3, 1.1), (250, 2600), (0, .6), (.02, .9), "two people with the same hat"), note="When the merge page opens and there is somebody to merge with")
def _(r, i):
    x = np.zeros(secs(1.0)); a, b = ((67, 74), (71, 76), (64, 71), (69, 74))[i]
    add(x, rubber(r, 260 + 30 * i, .1, .15, .1, .3), .01, .5); add(x, marimba(a, .4), .03, .8); add(x, marimba(b, .4), .16, .8); add(x, vibes(a, .7), .3, .35); add(x, vibes(b, .7), .3, .35)
    add(x, ah(r, float(hz(a - 12)), float(hz(b - 12)), .26, "u", "i", 1.1, .15), .3, .45)
    return x
