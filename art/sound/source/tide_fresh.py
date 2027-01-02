"""Tower Defense: what comes with every single wave. A long game has thirty to a hundred of them, so the start and the end have seven versions each, and they are half as long as the big game's."""
from effects import *
from effects import _thunk, _pop
from band import marimba, vibes
from loot import coins
from racing import creak, people
from weapons import rubber, whistle

T = "Tower Defense"


def tin(r, n, v=1.0, f=1.0):
    """A toy drum made of a bucket."""
    x = np.zeros(secs(.6)); add(x, _thunk(r, .22, 1.5 * f), 0, .7 * v); add(x, modes(np.array([290, 510, 870]) * f * r.uniform(.97, 1.03), [.07, .05, .03], [1, .5, .3], .2, .0006), 0, .5 * v)
    return x


def toot(n, d, v=1.0):
    """A toy trumpet. It means well."""
    t = tline(d); f = float(hz(n)) * (1 - .04 * np.exp(-t / .02) + .006 * np.sin(TAU * 6 * t) * np.minimum(t / .12, 1)); ph = TAU * np.cumsum(f) / SR
    return v * lp(sum(np.sin(k * ph) / k ** 1.1 for k in range(1, 8)), 2600, 1) * env([(0, 0), (.015, 1), (d * .7, .75), (d, 0)], d)


@fx("tide_wave_go", T, "A wave is coming: two beats on a bucket, and a toy trumpet that isn't afraid of anything.", 7, -17.5, 1, 500, 0, prio="high", real=((.6, 1.6), (250, 2800), (0, .9), (.03, 1.3), "a guard of the sandcastle, aged six"), note="Instead of wave_start, once a wave")
def _(r, i):
    x = np.zeros(secs(1.5)); call = (((67, .11), (67, .11), (74, .38)), ((71, .11), (74, .11), (79, .38)), ((64, .14), (71, .14), (69, .09), (71, .30)), ((74, .10), (71, .10), (74, .10), (79, .32)), ((67, .2), (71, .1), (74, .34)), ((76, .11), (74, .11), (71, .11), (74, .30)), ((62, .1), (67, .1), (71, .1), (74, .36)))[i]
    for at, v in ((0, .8), (.10, .5), (.20, 1.0)): add(x, tin(r, i, v, (1, 1.1, .92, 1.05, .96, 1.14, .9)[i]), at)
    at = .22
    for m, l in call: add(x, toot(m, l, .6), at); add(x, toot(m - 12, l, .25), at); at += l + .015
    add(x, tin(r, i, .9, .8), at - .3)
    return x


@fx("tide_wave_done", T, "The beach is clear: a small run on the marimba, and a few people who never doubted it.", 7, -18.5, 1, 800, 0, prio="high", real=((.7, 1.9), (300, 2800), (0, 1.0), (.03, 1.6), "the end of a shift"), note="Instead of wave_clear, once a wave")
def _(r, i):
    x = np.zeros(secs(1.8)); ns = ((67, 71, 74, 79), (79, 74, 76, 79), (64, 69, 71, 79), (72, 76, 74, 79), (71, 69, 71, 74, 79), (74, 78, 76, 79), (67, 74, 71, 79, 83))[i]; step = (.10, .12, .11, .13, .085, .12, .09)[i]
    for k, m in enumerate(ns): at = .02 + step * k + .04 * (k == len(ns) - 1); add(x, marimba(m, .55), at, .9); add(x, vibes(m, .8), at, .3)
    end = .06 + step * (len(ns) - 1); add(x, marimba(ns[-1] - 12, .6), end, .6); add(x, tin(r, i, .5, 1.1), end)
    add(x, lp(people(r, .8, 3 + i % 3, lambda q: q.uniform(0, .10), .85, 1.3), 3000), end + .05, .32)
    if i % 3 == 1: add(x, lp(whistle([(0, 900), (.12, 1400), (.3, 1000)], .3, .05, .01, r), 3200), end + .14, .22)
    return x


@fx("tide_wakes", T, "A tower wakes up: a yawn, and it stands straight again.", 6, -21, 1, 200, 4, real=((.3, .9), (250, 2600), (0, .7), (.03, .8), "a lifeguard at half past two"), note="Instead of tower_repair_done after a lullaby. Several at once are normal")
def _(r, i):
    f = (210, 165, 260, 190, 300, 140)[i]; l = (.42, .5, .36, .46, .32, .52)[i]; x = np.zeros(secs(l + .35))
    add(x, say(r, [(0, "o"), (l * .5, "a"), (l, "o")], [(0, f), (l * .35, f * 1.45), (l, f * .8)], [(0, 0), (l * .3, 1), (l * .7, .7), (l, 0)], l, .95, .3), 0, .8)
    add(x, _pop(r, 1.2 + .1 * i), l * .9, .4); add(x, marimba((71, 74, 76, 67, 79, 69)[i], .3), l * .92, .4)
    return x


@fx("tide_level", T, "Your hired driver reaches a new level, or somebody new sits down in the workshop.", 5, -18.5, 1, 1000, 0, prio="high", real=((.6, 1.6), (350, 2800), (0, .9), (.03, 1.4), "a small medal"), note="Instead of loot_rare")
def _(r, i):
    x = np.zeros(secs(1.5)); ns = ((67, 74, 83), (64, 71, 79), (69, 76, 81), (71, 78, 83), (62, 71, 79))[i]
    add(x, whoosh(r, .2, 500, 2100, .7), 0, .6)
    for k, m in enumerate(ns): at = .14 + .095 * k; add(x, marimba(m, .55), at, .8); add(x, vibes(m, .9), at, .4); add(x, toot(m, .10 + .22 * (k == 2), .3), at)
    add(x, rubber(r, 300, .15, .2, .1, .3), .36, .25)
    return x


@fx("tide_bargain", T, "Three prizes and three curses are on the table: a rubber stamp, a smile, and a door that closes behind you.", 4, -19, 1, 1500, 0, prio="high", real=((.7, 1.9), (200, 2600), (0, 1.1), (.05, 1.6), "a salesman in a beach hut"), note="When the bargains after the last wave open")
def _(r, i):
    x = np.zeros(secs(1.8)); ns = ((64, 67, 70), (62, 65, 71), (64, 70, 75), (59, 65, 68))[i]
    add(x, creak(r, .34, [(0, 45 + 6 * i), (.34, 85 + 9 * i)]), 0, .7); add(x, _thunk(r, .4, 1.0), .36, .7)
    for k, m in enumerate(ns): add(x, vibes(m, 1.2), .46 + .13 * k, .6); add(x, marimba(m, .6), .46 + .13 * k, .6)
    add(x, say(r, [(0, "e"), (.1, "e"), (.28, "u")], [(0, 150 + 20 * i), (.1, 190 + 20 * i), (.28, 130 + 20 * i)], [(0, 0), (.03, 1), (.2, .7), (.28, 0)], .28, .9, .2), .95, .7)
    return x


def _curse(r, i):
    """What each curse sounds like, in the order of Tide::Hexes."""
    x = np.zeros(secs(1.6))
    if i == 0:                                                     # union rules: the whistle for the break
        add(x, whistle([(0, 2100), (.45, 2050)], .45, .06, .02, r), .1, .5); add(x, _thunk(r, .3, 1.5), .6, .9); add(x, _thunk(r, .3, 1.3), .78, .7)
    elif i == 1:                                                   # sea fog: a horn somewhere
        t = tline(1.1); add(x, lp(np.tanh(2 * np.sin(TAU * 98 * t) + np.sin(TAU * 147 * t)), 900, 2) * env([(0, 0), (.12, 1), (.85, .9), (1.1, 0)], 1.1), .05, .9); add(x, bp(pink(r, secs(1.3), -1), 300, 1500) * env([(0, 0), (.5, 1), (1.3, 0)], 1.3), 0, .4)
    elif i == 2:                                                   # raincoats: a zip, and drops that roll off
        for k in range(30): add(x, click(r, 900 + 30 * k), .05 + .011 * k, .45)
        for k in range(8): add(x, _pop(r, r.uniform(1.6, 2.6)), .5 + .09 * k + r.uniform(0, .04), .35)
    elif i == 3:                                                   # rubber boots
        for k in range(4): add(x, rubber(r, (170, 140)[k % 2], .18, .4, .12, .4), .08 + .26 * k, .9); add(x, _thunk(r, .15, 1.6), .08 + .26 * k, .4)
    elif i == 4:                                                   # helmets: bonk, bonk, and it didn't even hurt
        for k, f in enumerate((420, 505, 372)): add(x, modes([f, f * 1.9, f * 3.1], [.12, .07, .03], [1, .5, .2], .35, .0008), .08 + .28 * k, .9)
    elif i == 5:                                                   # strong coffee: a slurp, and a pulse
        add(x, bp(white(r, secs(.45)), 500, 2300, 1) * np.linspace(.2, 1, secs(.45)) * (.6 + .4 * np.sin(TAU * 31 * tline(.45))), .05, .5)
        at, g = .6, .2
        while at < 1.45: add(x, _thunk(r, .12, 1.2), at, .7); at += g; g = max(.07, g * .78)
    elif i == 6:                                                   # beach rent: a cash desk
        add(x, click(r, 700), .05, .8); add(x, modes([1180, 2370, 3100], [.5, .25, .1], [1, .4, .2], .7, .0006), .16, .5); add(x, coins(r, 10, .4, 1500, 3200), .25, .6); add(x, _thunk(r, .3, 1.2), .75, .9)
    elif i == 7:                                                   # good glue: it stretches, and holds
        add(x, squeak(r, [(0, 190), (.5, 330), (.8, 420)], .8, .25, 900), .05, .6); add(x, _pop(r, .7), .9, .6); add(x, rubber(r, 120, .3, .3, .2, .4), .95, .7)
    elif i == 8:                                                   # prima donna: me, me, me ... and she snores
        for k, m in enumerate((76, 79, 83)): f = float(hz(m - 12)); add(x, say(r, [(0, "i"), (.16, "i")], [(0, f * .97), (.16, f)], [(0, 0), (.03, 1), (.12, .9), (.16, 0)], .16, 1.1, .05), .05 + .18 * k, .7)
        add(x, say(r, [(0, "o"), (.6, "o")], [(0, 85), (.6, 70)], [(0, 0), (.3, 1), (.6, 0)], .6, .8, .6), .75, .9)
    elif i == 9:                                                   # kite fever: cloth, and up
        add(x, whoosh(r, .8, 400, 2300, .75, 1.6), .05, 1.0)
        for k in range(12): add(x, bp(white(r, secs(.03)), 500, 2000, 1) * np.exp(-tline(.03) / .008), .1 + .06 * k, .5)
        add(x, lp(whistle([(0, 700), (.5, 1700)], .5, .05, .02, r), 3000), .5, .25)
    elif i == 10:                                                  # cardboard season: somebody in a box tiptoes
        for k in range(5): add(x, bp(white(r, secs(.09)), 250, 1500, 1) * np.exp(-tline(.09) / .025), .05 + .17 * k, .9); add(x, _thunk(r, .12, 1.9), .05 + .17 * k, .35)
        add(x, squeak(r, [(0, 600), (.1, 800), (.2, 640)], .2, .3, 1000), 1.0, .35)
    elif i == 11:                                                  # tin hats
        for k in range(6): f = r.uniform(600, 1100); add(x, modes([f, f * 1.47, f * 2.2], [.20, .14, .08], [1, .6, .4], .4, .0007), .06 + .1 * k, .55)
    elif i == 12:                                                  # lazy day: a hammock, and a long breath out
        add(x, creak(r, .5, [(0, 40), (.25, 62), (.5, 38)]), .05, .8); add(x, creak(r, .5, [(0, 38), (.25, 58), (.5, 35)]), .65, .7); add(x, say(r, [(0, "a"), (.7, "o")], [(0, 190), (.7, 105)], [(0, 0), (.1, 1), (.7, 0)], .7, .9, .6), .4, .7)
    elif i == 13:                                                  # stowaways: a suitcase giggles
        add(x, click(r, 800), .05, .7); add(x, click(r, 950), .16, .7)
        for k in range(7): f = r.uniform(520, 760); add(x, say(r, [(0, "i"), (.07, "i")], [(0, f), (.07, f * .85)], [(0, 0), (.01, 1), (.05, .6), (.07, 0)], .07, 1.5, .25), .3 + .1 * k, .7)
        add(x, _thunk(r, .25, 1.4), 1.05, .7)
    else:                                                          # downhill: wheels, faster and faster
        at, g = .03, .15
        while at < 1.2: add(x, _thunk(r, .1, 1.7), at, .55); at += g; g = max(.035, g * .86)
        add(x, whoosh(r, 1.1, 250, 2200, .9), .1, .9); add(x, say(r, [(0, "u"), (.5, "i")], [(0, 260), (.5, 560)], [(0, 0), (.1, 1), (.4, .8), (.5, 0)], .5, 1.1, .2), .75, .6)
    return x


@fx("tide_curse", T, "You take a prize, and the curse that comes with it says what it is. One for each of the fifteen, in the order of Tide::Hexes.", 15, -18.5, 1, 1500, 0, prio="high", real=((.6, 1.7), (120, 2800), (0, 1.5), (.03, 1.5), "small print that can talk"), note="Union rules, sea fog, raincoats, rubber boots, helmets, strong coffee, beach rent, good glue, prima donna, kite fever, cardboard season, tin hats, lazy day, stowaways, downhill")
def _(r, i): return _curse(r, i)
