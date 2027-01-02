"""Tower Defense: what comes with every single wave. A long game has thirty to a hundred of them, so the start and the end have seven versions each, and they are half as long as the big game's."""
from effects import *
from effects import _thunk, _pop
from band import marimba, vibes
from racing import people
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
