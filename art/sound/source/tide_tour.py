"""Tower Defense: the journey from island to island, the fork of Twin Tanks, and the drivers' talents at work. Both had only clicks or nothing."""
from effects import *
from effects import _thunk, _pop
from band import marimba, vibes
from loot import coins
from racing import creak, people
from tide_far import ah, bell, water
from tide_fresh import tin, toot
from weapons import rubber
from weapons2 import gurgle

T = "Tower Defense"


def chug(r, n, at0, gap, v=1.0):
    """A small ferry's engine: n soft thumps, each with a breath of steam."""
    x = np.zeros(secs(at0 + n * gap + .4))
    for k in range(n):
        add(x, _thunk(r, .13, 1.0 + .06 * (k % 2)), at0 + k * gap, v); add(x, bp(white(r, secs(.08)), 400, 1700, 1) * np.exp(-tline(.08) / .025), at0 + k * gap + .03, v * .5)
    return x


def gull(r, f, v=1.0):
    d = .24; t = tline(d); g = f * np.interp(t, [0, .05, .13, d], [.8, 1.25, 1.0, .62]); ph = TAU * np.cumsum(g) / SR
    return lp(sum(np.sin(k * ph) / k for k in (1, 2, 3)), 2800, 1) * env([(0, 0), (.03, 1), (.14, .7), (d, 0)], d) * v


@fx("tide_journey_go", T, "The journey begins: the ferry blows its horn, the engine wakes up, and a gull comes along without a ticket.", 3, -18, 1, 1500, 0, prio="high", real=((1.2, 2.8), (100, 2600), (0, 1.9), (.03, 2.5), "a small ferry with big plans"), note="Once a journey, instead of ui_select")
def _(r, i):
    x = np.zeros(secs(2.7)); a, b = ((52, 59), (50, 57), (55, 62))[i]
    for m, v in ((a, .8), (b, .55)): add(x, toot(m, .5, v), .03); add(x, toot(m, .75, v), .62)
    add(x, chug(r, 7, .0, .17, .8), 1.1); add(x, water(r, 1.3, 220, 1700), 1.1, .5)
    for k in range(2 + i % 2): add(x, gull(r, 820 + 60 * i, .32), 1.35 + .29 * k)
    for k, m in enumerate(((67, 71, 74), (69, 74, 78), (67, 74, 79))[i]): add(x, marimba(m, .4), 1.42 + .12 * k, .7)
    return x


@fx("tide_ashore", T, "The ferry lands: the engine slows down, it bumps into the jetty, and the ramp falls.", 4, -19, 1, 1000, 0, real=((.7, 1.9), (100, 2400), (0, 1.3), (.02, 1.6), "a captain who parks by ear"), note="Every time an island of the journey begins, instead of ui_select")
def _(r, i):
    x = np.zeros(secs(1.8)); at = .02
    for k in range((4, 3, 5, 2)[i]): add(x, chug(r, 1, 0, .1, .8 - .1 * k), at); at += (.12, .17, .09, .22)[i] + .035 * k
    add(x, water(r, .9, 200 + 90 * i, 1500 + 250 * i), (.1, .5, .3, .2)[i], (.35, .7, .45, .9)[i]); add(x, _thunk(r, .4, .7 + .05 * i), at, 1.1)
    if i in (1, 3): add(x, toot((0, 55, 0, 59)[i], .16, .5), at + .2)
    if i == 2: add(x, gull(r, 880, .3), at + .28)
    add(x, rubber(r, 125 + 14 * i, .3, .2, .2, .4), at + .03, .5)
    add(x, creak(r, .28, [(0, 58 + 8 * i), (.28, 95)]), at + .16, .6); add(x, _thunk(r, .25, 1.35), at + .45, .9)
    for k, m in enumerate(((71, 76), (74, 79), (69, 74), (67, 74))[i]): add(x, marimba(m, .4), at + .5 + .11 * k, .7)
    return x


@fx("tide_shop", T, "A shop on the way: the bell over the door, and somebody behind the counter who was asleep until now.", 3, -19.5, 1, 800, 0, real=((.6, 1.7), (150, 2800), (0, 1.1), (.02, 1.4), "a corner shop at noon"), note="When the road leads to the corner shop, instead of ui_select")
def _(r, i):
    x = np.zeros(secs(1.5)); f = (1050, 940, 1170)[i]
    add(x, creak(r, .2, [(0, 70), (.2, 120 + 10 * i)]), .0, .5)
    for k, (at, v) in enumerate(((.12, .55), (.25, .4), (.36, .25))): add(x, bell(f * (1, 1.12)[k % 2], .5), at, v)
    add(x, _thunk(r, .2, 1.1), .5, .8); add(x, ah(r, (165, 230, 140)[i], (215, 190, 185)[i], .42, ("o", "e", "a")[i], ("e", "o", "o")[i], .95, .25), .62, .9)
    return x


@fx("tide_garage", T, "The garage on the way: a shutter rattles up, and a wrench falls down.", 3, -19.5, 1, 800, 0, real=((.5, 1.7), (130, 2700), (0, 1.0), (.02, 1.4), "a mechanic who was just about to go home"), note="When the road leads to the garage, instead of ui_select")
def _(r, i):
    x = np.zeros(secs(1.5)); at = .02
    for k in range(9): add(x, _thunk(r, .07, 1.3 + .07 * k), at, .55); add(x, bp(white(r, secs(.04)), 600, 2200, 1) * np.exp(-tline(.04) / .012), at, .5); at += .047 + .004 * (i + k % 2)
    add(x, _thunk(r, .25, .9), at, .9); f = (610, 540, 690)[i]
    for k, (g, v) in enumerate(((.2, .8), (.37, .5), (.47, .3), (.53, .18))): add(x, modes([f, f * 1.52, f * 2.6], [.2, .12, .07], [1, .5, .25], .35, .0007), at + g, v * .8)
    return x


@fx("tide_event", T, "Something happens on the way: a card turns over, and it asks you something.", 4, -19.5, 1, 800, 0, real=((.4, 1.4), (150, 2700), (0, .8), (.02, 1.1), "a stranger with an idea"), note="When the road leads to an event, instead of ui_select")
def _(r, i):
    x = np.zeros(secs(1.2)); add(x, bp(white(r, secs(.16)), 400, 2300, 1) * env([(0, 0), (.08, 1), (.16, 0)], .16), .0, .7); add(x, _thunk(r, .15, 1.6), .15, .8)
    a = ((64, 68, 70), (67, 70, 73), (62, 65, 71), (66, 69, 75))[i]                                   # a question, so it ends on a note that wants to go on
    for k, m in enumerate(a): add(x, marimba(m, .45), .26 + .13 * k, .8); add(x, rubber(r, float(hz(m - 12)), .12, .2, .1, .3), .26 + .13 * k, .35)
    add(x, vibes(a[-1], .8), .52, .5)
    return x


@fx("tide_luck", T, "Your answer went well: it falls into place, and somebody is glad for you.", 4, -18.5, 1, 800, 0, real=((.6, 1.8), (150, 2800), (0, 1.1), (.02, 1.5), "a coin that lands on the right side"), note="A good end of an event, instead of unlock_new")
def _(r, i):
    x = np.zeros(secs(1.6)); at = .03
    for k in range(4): add(x, tin(r, k, .3, 1.1 + .08 * k), at); at += .075 - .008 * k
    for k, m in enumerate(((67, 71, 74, 79), (64, 71, 76, 79), (69, 74, 78, 81), (62, 67, 71, 74))[i]): add(x, marimba(m, .45), at + .09 * k, .9); add(x, vibes(m, 1.0), at + .09 * k, .3)
    add(x, toot(((74, 79), (71, 76), (74, 78), (67, 71))[i][0], .3, .35), at + .28); add(x, toot(((74, 79), (71, 76), (74, 78), (67, 71))[i][1], .3, .35), at + .28)
    add(x, lp(people(r, .6, 3, lambda q: q.uniform(0, .1), .9, 1.3), 3000), at + .32, .3)
    return x


@fx("tide_mishap", T, "Your answer went badly: it slides, it falls over, and it says so.", 4, -18.5, 1, 800, 0, real=((.6, 1.9), (110, 2500), (0, 1.1), (.02, 1.6), "a tray of cups on a boat"), note="A bad end of an event, instead of ui_denied")
def _(r, i):
    x = np.zeros(secs(1.7)); ns = ((67, 65, 63), (69, 66, 62), (64, 63, 58), (71, 67, 61))[i]
    for k, m in enumerate(ns):
        d = .17 if k < 2 else .5; t = tline(d); f = float(hz(m - 12)) * (1 - (.0 if k < 2 else .16) * (t / d) ** 1.4); ph = TAU * np.cumsum(f * (1 + (.018 * np.sin(TAU * 6 * t) if k == 2 else 0))) / SR
        add(x, lp(sum(np.sin(h * ph) / h for h in (1, 2, 3, 4)), 1500, 1) * env([(0, 0), (.015, 1), (d * .7, .7), (d, 0)], d), .03 + .19 * k, .75)
    at = .78
    if i % 2: add(x, _pop(r, .8), at, .5); add(x, gurgle(r, .4, 240, 420, 10), at + .05, .6)
    else:
        for k in range(4): add(x, modes([(520, 690, 450, 610)[k], (820, 1060, 700, 930)[k]], [.13, .08], [1, .5], .25, .0007), at + .085 * k, .5 * .85 ** k)
    add(x, _thunk(r, .3, .85), at + .02, 1.0)
    return x


@fx("tide_buys", T, "Something from the shop is yours: a till, a paper bag, and no returns.", 4, -20, 1, 250, 0, real=((.3, 1.1), (200, 2900), (0, .6), (.01, .9), "small change on a counter"), note="In the corner shop of the journey, instead of loot_open")
def _(r, i):
    x = np.zeros(secs(1.0)); add(x, _thunk(r, .13, 1.5), .01, .8); add(x, bell((1120, 1000, 1250, 1060)[i], .35), .09, .4); add(x, coins(r, 3 + i, .18, 1400, 2900), .16, .55)
    for k in range(3): add(x, bp(white(r, secs(.07)), 700, 2600, 1) * env([(0, 0), (.02, 1), (.07, 0)], .07), .38 + .075 * k, .5 - .1 * k)
    add(x, marimba((74, 71, 76, 79)[i], .3), .1, .5)
    return x


@fx("tide_mends", T, "The garage is done with it. Version 1 is for the tank: tape and a fresh bucket of water. Version 2 is for the driver: a whistle and two laps.", 2, -19, 1, 500, 0, real=((.7, 1.9), (130, 2700), (0, 1.2), (.02, 1.6), "good as old"), per="Mend", note="In the garage of the journey, instead of loot_open")
def _(r, i):
    x = np.zeros(secs(1.7))
    if i == 0:
        d = .32; t = tline(d); add(x, bp(white(r, len(t)), 600, 2400, 1) * (.4 + .6 * np.abs(np.sin(TAU * 19 * t))) * env([(0, 0), (.05, 1), (d, .6)], d), .02, .8); add(x, _thunk(r, .15, 1.3), .36, .9)
        for k in range(4): add(x, gurgle(r, .16, 230 + 50 * k, 330 + 60 * k, 9), .5 + .13 * k, .7)
        add(x, water(r, .6, 250, 1900), .5, .5); add(x, marimba(67, .4), 1.05, .8); add(x, marimba(74, .5), 1.16, .9)
    else:
        for at in (.03, .24): add(x, ah(r, 300, 330, .1, "u", "i", 1.2, .5), at, .4); add(x, toot(79, .12, .5), at)
        for k in range(6): add(x, _thunk(r, .09, 1.2 + .1 * (k % 2)), .45 + .085 * k, .7)
        for k, m in enumerate((67, 71, 74)): add(x, marimba(m, .4), .98 + .1 * k, .8)
        add(x, toot(74, .3, .4), 1.18)
    return x


@fx("tide_journey_won", T, "The whole journey is won: the king bows, a brass band that missed every rehearsal plays, and all islands cheer.", 1, -16.5, 1, 4000, 0, prio="high", real=((2.5, 5.2), (110, 2900), (0, 3.2), (.03, 4.6), "a harbour on a holiday"), note="Once a journey at most, instead of unlock_new")
def _(r, i):
    x = np.zeros(secs(5.0)); add(x, _thunk(r, .5, .6), .02, 1.2)
    for k in range(8): add(x, tin(r, k, .25 + .07 * k, 1 + .04 * k), .03 + .062 * k)
    at = .56
    for ns, l in (((62, 67, 71), .15), ((62, 67, 71), .15), ((62, 67, 71), .15), ((64, 67, 72), .36), ((62, 69, 74), .3), ((62, 67, 71, 79), 1.1)):
        for m in ns: add(x, toot(m, l * 1.05, .42), at); add(x, marimba(m, .5), at, .5)
        add(x, toot(ns[0] - 12 if l < 1 else 43, l, .5), at); add(x, _thunk(r, .25, .8), at, .8); at += l + .03
    for k, m in enumerate((79, 83, 86, 91)): add(x, vibes(m, 1.2), 1.9 + .11 * k, .3)
    add(x, lp(people(r, 2.0, 14, lambda q: q.uniform(0, .4), .8, 1.35), 3200), 1.75, .75)
    for m, v in ((52, .5), (59, .35)): add(x, toot(m, .8, v), 3.1)
    for k in range(3): add(x, gull(r, 840, .25), 3.5 + .28 * k)
    return x


@fx("tide_fork", T, "Twin Tanks: now the other tank is the fuller one. Water slops from side to side, and the big arrow swings round.", 4, -21, 1, 2500, 0, real=((.5, 1.5), (150, 2200), (0, .8), (.02, 1.2), "a full bathtub on a cart"), note="When the crowd changes its mind, at most every 2.5 seconds")
def _(r, i):
    x = np.zeros(secs(1.3)); g = (.34, .28, .4, .31)[i]
    add(x, water(r, .42, 180, 1100 + 120 * i), .0, .9); add(x, gurgle(r, .22, 210 + 20 * i, 330, 9), .08, .5)
    add(x, _thunk(r, .3, .7 + .06 * i), g, .9); add(x, water(r, .5, 260, 1700 + 120 * i), g, .8)
    add(x, creak(r, .22, [(0, 62 + 8 * i), (.22, 100 + 8 * i)]), g + .04, .5)
    for k, m in enumerate(((71, 66), (69, 64), (74, 69), (67, 71))[i]): add(x, marimba(m, .35), g + .16 + .12 * k, .6)
    return x


# ---------------------------------------------------------------- the drivers' talents: six kinds, short and quiet, because they go off all the time

@fx("tide_talent_throw", T, "A talent flies at a surfer: a small spinning whoosh.", 6, -25, 1, 220, 5, often=True, real=((.12, .55), (250, 2400), (0, .3), (.0, .4), "a hat thrown at a hat stand"), note="Under the driver's shot")
def _(r, i):
    d = .3 + .02 * (i % 3); t = tline(d); n = (5, 6, 7, 5.5, 6.5, 7.5)[i]
    x = bp(white(r, len(t)), 380, 1500, 1) * (.3 + .7 * np.abs(np.sin(np.pi * n * (t / d)))) * env([(0, 0), (.05, 1), (d * .6, .7), (d, 0)], d); y = np.zeros(secs(.5)); add(y, x, 0, .9)
    add(y, rubber(r, 210 + 18 * i, .1, .25, .1, .3), .005, .45); return y


@fx("tide_talent_slam", T, "A talent slams down where the car has rammed somebody: a heavy bag with something in it.", 6, -24, 1, 250, 5, often=True, real=((.12, .7), (90, 2000), (0, .1), (.0, .45), "a full shopping bag"), note="Under the ram")
def _(r, i):
    x = np.zeros(secs(.6)); add(x, _thunk(r, .25, .75 + .06 * i), .004, 1.1); add(x, bp(white(r, secs(.07)), 350, 1500, 1) * np.exp(-tline(.07) / .02), .004, .6)
    add(x, rubber(r, 120 + 11 * i, .2, .25, .2, .4), .04, .45)
    if i % 3 == 0: add(x, modes([640 + 30 * i, 980 + 50 * i], [.1, .06], [1, .5], .2, .001), .1, .45); add(x, modes([820 + 30 * i], [.07], [1], .2, .001), .18, .3)     # a pot
    elif i % 3 == 1: add(x, gurgle(r, .2, 260, 420, 11), .07, .7)                                                                                                         # something that runs out
    else:
        for k in range(4): add(x, _thunk(r, .06, 1.6 + .15 * k), .09 + .06 * k, .5)                                                                                       # potatoes
    return x


@fx("tide_talent_crate", T, "A talent jumps out of a crate: a lid, a spring, and two notes.", 4, -22.5, 1, 400, 3, often=True, real=((.25, .9), (150, 2500), (0, .5), (.0, .7), "a box that was waiting for this"), note="Under the crate")
def _(r, i):
    x = np.zeros(secs(.8)); add(x, _thunk(r, .12, 1.4), .01, .7); add(x, rubber(r, 190 + 20 * i, .35, .5, .25, .5), .06, .8)
    for k, m in enumerate(((67, 74), (71, 76), (69, 74), (64, 71))[i]): add(x, marimba(m, .35), .16 + .1 * k, .8)
    return x


@fx("tide_talent_grow", T, "A talent grows huge above the car and drops: air goes in, and the ground says ouch a second later.", 4, -20.5, 1, 800, 3, real=((.9, 1.7), (80, 2100), (0, 1.2), (.0, 1.5), "a bouncy castle in a hurry"), hits=(1.05,), note="Under the driver's trick. The hit is 1.05 s in, like the picture")
def _(r, i):
    x = np.zeros(secs(1.6)); d = .42; t = tline(d); f = (120 + 12 * i) * 2 ** (1.3 * t / d)
    for k in range(3): add(x, bp(white(r, secs(.11)), 350 + 130 * k, 1300 + 260 * k, 1) * env([(0, 0), (.05, 1), (.11, 0)], .11), .01 + .125 * k, .8)
    add(x, lp(np.sin(TAU * np.cumsum(f) / SR) + .4 * np.sin(TAU * np.cumsum(f * 2) / SR), 1400, 1) * env([(0, 0), (.05, .7), (d * .8, 1), (d, 0)], d), .01, .4)
    add(x, bp(white(r, secs(.17)), 300, 1500, 1) * env([(0, 0), (.15, 1), (.17, 0)], .17), .89, .5)
    add(x, _thunk(r, .45, .55 + .04 * i), 1.05, 1.3); add(x, bp(white(r, secs(.12)), 250, 1300, 1) * np.exp(-tline(.12) / .035), 1.05, .7); add(x, rubber(r, 90 + 9 * i, .35, .3, .2, .4), 1.1, .6)
    return x


@fx("tide_talent_help", T, "The parked car helps the towers around it: two soft notes, like a hand on a shoulder.", 4, -25, 1, 1500, 2, often=True, real=((.25, 1.0), (200, 2200), (0, .4), (.0, .7), "a neighbour who brings a ladder"), note="When the car stands still next to a tower")
def _(r, i):
    x = np.zeros(secs(.9)); a, b = ((67, 71), (64, 71), (69, 74), (62, 67))[i]
    add(x, _thunk(r, .1, 1.5), .01, .35); add(x, marimba(a, .4), .01, .8); g = (.13, .19, .1, .15)[i]; add(x, marimba(b, .45), g, .8); add(x, vibes((b, b, b + 12, a)[i], .6), g, (.3, .7, .5, .6)[i])
    if i == 1: add(x, marimba(76, .4), .38, .6)
    if i == 3: add(x, rubber(r, 196, .15, .15, .1, .3), .3, .5)
    return x


@fx("tide_talent_pays", T, "A talent pays extra: a few coins on a saucer.", 5, -23.5, 1, 400, 3, often=True, real=((.2, .8), (300, 2900), (0, .4), (.0, .6), "a tip for the waiter"), note="When Kevin's coffee run gets something out of a crate")
def _(r, i):
    x = np.zeros(secs(.7)); add(x, coins(r, 4 + i % 3, .22, 1300, 2700), .02, .7); add(x, marimba((71, 74, 67, 76, 69)[i], .3), .02, .7); add(x, modes([760 + 40 * i, 1190 + 60 * i], [.12, .07], [1, .4], .25, .001), .02, .3)
    return x
