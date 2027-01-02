"""What came to Road Trip later: Rigged Rita, the claw machine of Lunatic Park, and the seven stops of a vacation.
Her claw hangs over the car for 2.2 s: it follows for 1.5 s, stops, and falls for .7 s. TripShowsNew.cpp plays the pieces, and the silence between them is the warning."""
from effects import *
from effects import _thunk, _pop
from band import marimba, vibes
from drivers2 import piano
from loot import coins
from racing import creak, people
from weapons import rubber, whistle
from weapons2 import ratchet

B, V, K = "Road Trip: Rigged Rita", "Road Trip: vacations", "Road Trip: kite captain"


def motor(r, d, pts, v=1.0):
    """A small electric motor that has carried bears since 1962."""
    t = tline(d); f = np.interp(t, *zip(*pts)); ph = TAU * np.cumsum(f) / SR
    x = np.tanh(1.6 * np.sin(ph) + .6 * np.sin(2.02 * ph)) * (.8 + .2 * np.sin(ph / 7)) + .25 * bp(white(r, len(t)), 900, 2600, 1) * (.5 + .5 * np.sin(ph / 3))
    return bp(x, 180, 2600, 1) * env([(0, 0), (.04, 1), (d - .05, 1), (d, 0)], d) * v


def jingle(ns, step=.09, v=.6, wow=0.0):
    """The tune inside the machine: a music box behind glass. With wow its battery is low."""
    x = np.zeros(secs(step * len(ns) + .8))
    for k, m in enumerate(ns):
        f = float(hz(m)) * (1 - wow * k / len(ns)); add(x, modes([f, 2.01 * f, 3.9 * f], [.35, .18, .07], [1, .4, .15], .6, .0006), k * step * (1 + 1.5 * wow * k / len(ns)), v)
    return x


def laugh(r, n=4, f=230, v=.8):
    x = np.zeros(secs(.17 * n + .3))
    for k in range(n): g = f * (1.15 - .09 * k); add(x, say(r, [(0, "a"), (.13, "o")], [(0, g * 1.12), (.13, g * .85)], [(0, 0), (.015, 1), (.08, .7), (.13, 0)], .13, .9, .2), .17 * k, v)
    return lp(x, 3200, 1)


@fx("trip_rita_comes", B, "Rigged Rita arrives: her lights go on, her tune plays, heavy dancing shoes, and she finds all of it very funny.", 1, -15.5, 1, 1500, 0, prio="high", real=((1.8, 4.2), (150, 2600), (0, 2.8), (.1, 3.6), "a claw machine that walks"), note="When she appears. Carries far")
def _(r, i):
    x = np.zeros(secs(3.6))
    for k in range(3): add(x, _thunk(r, .8, .8), .05 + .38 * k, 1.0); add(x, coins(r, 4, .15, 1700, 3000), .09 + .38 * k, .35)
    add(x, jingle((76, 75, 76, 71, 74, 72, 69, 64, 67, 71), .10), .35, .55)
    add(x, motor(r, .8, [(0, 90), (.8, 240)]), .5, .30); add(x, laugh(r, 2, 210), 1.55, 1.0)
    for at in (2.02, 2.36): add(x, _thunk(r, .8, .6), at, .9); add(x, modes([232, 517, 890, 1530], [.30, .2, .12, .07], [1, .8, .6, .4], .6, .0006), at, .8); add(x, click(r, 520), at, 1.2)   # the claw shuts, twice
    add(x, motor(r, .6, [(0, 200), (.6, 95)]), 2.55, .35); add(x, coins(r, 8, .5, 1700, 3400), 2.5, .4)
    return x


@fx("trip_rita_runs", B, "She has seen your car and comes running. Sparks, a motor that goes up, and two fast heels.", 2, -17, 1, 1500, 0, prio="high", real=((.8, 2.2), (200, 2600), (0, 1.2), (.1, 1.8), "a slot machine with a grudge"), note="Before a charge or a slam")
def _(r, i):
    x = np.zeros(secs(1.6)); f = (1, 1.12)[i]
    add(x, motor(r, 1.0, [(0, 110 * f), (.7, 420 * f), (1.0, 460 * f)]), 0, .55); add(x, say(r, [(0, "o"), (.5, "a"), (.7, "a")], [(0, 190 * f), (.5, 330 * f), (.7, 260 * f)], [(0, 0), (.05, 1), (.5, 1), (.7, 0)], .7, .9, .25), .10, .7)
    for k in range(6): add(x, _thunk(r, .3, 1.5 + .1 * (k % 2)), .25 + .15 * k, .45 + .08 * k)
    return x


@fx("trip_rita_tilt", B, "TILT. She is angry now: a buzzer, her bell, and a laugh that isn't one any more.", 1, -16, 1, 2000, 0, prio="high", real=((1.0, 2.6), (200, 2700), (0, 1.3), (.1, 2.2), "a pinball machine that was shaken"), note="When she changes her moves")
def _(r, i):
    x = np.zeros(secs(2.2)); t = tline(.28)
    for k in range(3): add(x, lp(np.tanh(3 * np.sin(TAU * 147 * t) + 1.5 * np.sin(TAU * 155.5 * t)), 1900, 1) * env([(0, 0), (.01, 1), (.25, 1), (.28, 0)], .28), .36 * k, .38)
    for k in range(9): add(x, modes([1240, 2530], [.14, .06], [1, .4], .25, .0006), .1 + .085 * k, .32)
    add(x, laugh(r, 5, 165), 1.05, 1.0); add(x, _thunk(r, .8, .7), 1.05, .8)
    return x


@fx("trip_rita_falls", B, "Rita is beaten: her tune runs down, the glass door opens, and sixty years of prizes fall out. One bear squeaks.", 1, -15, 1, 3000, 0, prio="high", real=((2.0, 4.8), (150, 2800), (0, 2.2), (.2, 4.2), "a jackpot nobody wanted to pay"), note="When she falls")
def _(r, i):
    x = np.zeros(secs(4.2))
    add(x, jingle((76, 75, 76, 71, 74, 72, 69, 64), .13, .6, .45), 0, .6); add(x, motor(r, 1.3, [(0, 380), (1.3, 50)]), .1, .4); add(x, creak(r, .5, [(0, 70), (.5, 35)]), 1.1, .6)
    add(x, _thunk(r, 1.0, .6), 1.65, 1.2); add(x, coins(r, 60, 1.7, 1500, 3600), 1.7, .75)
    for k in range(10): add(x, _pop(r, r.uniform(.5, 1.3)), 1.75 + 1.3 * (k / 10) ** 1.3, .45)
    add(x, squeak(r, [(0, 620), (.12, 980), (.3, 560)], .32, .25, 1000), 3.35, .5)
    return x


@fx("trip_claw_hunts", B, "The big claw hangs over you and comes along. The motor whirs, the chain ticks, and every beep is a bit sooner than the last.", 3, -17.5, 1, 600, 0, prio="high", real=((1.2, 1.8), (200, 2600), (0, 1.5), (.06, 1.6), "a claw machine with your car in it"), note="1.5 s, while the circle follows. Then it stops dead: that is when to turn away")
def _(r, i):
    d = 1.5; f = (1, .93, 1.07)[i]; x = np.zeros(secs(d + .15))
    add(x, motor(r, d, [(0, 150 * f), (.3, 230 * f), (1.1, 250 * f), (1.5, 300 * f)] if i != 1 else [(0, 150), (.3, 235), (.62, 215), (.72, 110), (.85, 190), (1.5, 290)]), 0, .55)
    at, gap = .08, .27
    while at < d - .05: add(x, modes([880 * f, 1766 * f], [.07, .03], [1, .3], .11, .0008), at, .55); at += gap; gap = max(.075, gap * .84)
    for k in range(18): add(x, click(r, 700 + 90 * (k % 2)), .03 + k * .08, .35)
    return x


@fx("trip_claw_drops", B, "The claw has stopped: clack. Then it falls, and it whistles on the way down.", 3, -16, 1, 600, 0, prio="high", real=((.5, 1.0), (250, 2700), (0, .8), (.02, .9), "a piano over a pavement"), note=".7 s between the stop and the ground")
def _(r, i):
    f = (1, 1.08, .94)[i]; x = np.zeros(secs(.8))
    add(x, _thunk(r, .25, 2.0), 0, .9); add(x, modes([430 * f, 910 * f, 1480 * f], [.10, .06, .03], [1, .6, .4], .2, .0006), 0, .8)
    add(x, whistle([(0, 1900 * f), (.5, 760 * f)], .5, .04, .02, r) * env([(0, 0), (.05, .5), (.45, 1), (.5, 0)], .5), .17, .42); add(x, whoosh(r, .5, 1900, 350, .8), .17, .7)
    return x


@fx("trip_claw_lands", B, "The claw hits the ground and snaps shut around whatever was there.", 3, -14.5, 1, 400, 0, prio="high", real=((.4, 1.5), (100, 2400), (0, .4), (.02, 1.1), "a bear trap for bears"), note="When the circle goes off")
def _(r, i):
    f = (1, .92, 1.1)[i]; x = np.zeros(secs(1.1))
    add(x, _thunk(r, 1.0, .75 * f), 0, 1.0); add(x, bp(white(r, secs(.2)), 200, 2200, 1) * np.exp(-tline(.2) / .05), 0, .8)
    for at, v in ((.10, 1.0), (.17, .8), (.26, .6), (.40, .4)): add(x, modes(np.array([310, 655, 1130, 1790]) * f * r.uniform(.96, 1.04), [.22, .15, .09, .05], [1, .7, .4, .2], .5, .0006), at, v)
    return x


@fx("trip_claw_bear", B, "Up it goes again with what it got. It's a bear. It's always a bear.", 4, -19.5, 1, 600, 0, real=((.9, 1.8), (200, 2700), (0, 1.2), (.1, 1.5), "a toy that is glad to travel"), note="Half a second after trip_claw_lands")
def _(r, i):
    f = (1, 1.12, .9, 1.05)[i]; x = np.zeros(secs(1.5))
    add(x, motor(r, 1.3, [(0, 130 * f), (.3, 210 * f), (1.3, 250 * f)], .45), 0, .6)
    add(x, squeak(r, [(0, 560 * f), (.10, 960 * f), (.26, 600 * f)], .28, .25, 1000), .22, .55); add(x, squeak(r, [(0, 700 * f), (.09, 1080 * f), (.2, 760 * f)], .22, .25, 1000), .62, .4)
    for k, m in enumerate(((67, 64, 60), (71, 67, 64), (64, 60, 57), (69, 66, 62))[i]): add(x, modes([float(hz(m + 12))], [.2], [1], .3, .0008), .78 + .13 * k, .35)
    return x


# ================================================================ Vacations

@fx("trip_stop_sign", V, "The next stop: a turn signal, the handbrake, and a postcard of a tune.", 4, -18.5, 1, 1500, 0, prio="high", real=((.9, 2.0), (300, 2800), (0, 1.4), (.1, 1.7), "arriving somewhere with a fountain"), note="When a stop was driven and won, instead of a won trip")
def _(r, i):
    x = np.zeros(secs(1.8)); ns = ((67, 71, 74, 79, 83), (64, 67, 71, 76, 79), (69, 74, 78, 81, 86), (72, 76, 79, 84, 88))[i]
    for k in range(2): add(x, click(r, 760 - 120 * k), .11 * k, .8)
    add(x, ratchet(r, .22, 28), .22, .4)
    for k, m in enumerate(ns): at = .42 + .11 * k; add(x, marimba(m, .55), at, .85); add(x, vibes(m, .8), at, .35)
    add(x, lp(people(r, .8, 4, lambda q: q.uniform(0, .08), .9, 1.25), 3000), .95, .3)
    return x


@fx("trip_keepsake", V, "A keepsake goes into the trunk: pop, wrapping paper, and the trunk shuts. Nearly.", 5, -20, 1, 300, 0, prio="high", real=((.4, 1.3), (300, 2700), (0, .7), (.04, 1.1), "a gift shop at closing time"), note="When you choose or buy one")
def _(r, i):
    f = (1, 1.1, .9, 1.2, .97)[i]; a, b = ((71, 79), (67, 74), (74, 81), (64, 71), (76, 83))[i]; x = np.zeros(secs(1.1))
    add(x, _pop(r, .9 * f), 0, .9); add(x, bp(white(r, secs(.28)), 900, 2900, 1) * (.3 + .7 * np.abs(np.sin(TAU * 11 * tline(.28)))) * env([(0, 0), (.02, 1), (.28, 0)], .28), .07, .45)
    add(x, _thunk(r, .35, 1.3 * f), .40, .95); add(x, marimba(a, .5), .44, .7); add(x, marimba(b, .5), .55, .8); add(x, vibes(b, .6), .55, .3)
    return x


@fx("trip_stamp", V, "The stamp in your passport: a breath on the rubber, THUMP, and the small bell of the desk.", 2, -16.5, 1, 1500, 0, prio="high", real=((.9, 2.4), (150, 2800), (0, .9), (.1, 2.0), "an official who was waiting for this"), note="A vacation is over and was won")
def _(r, i):
    x = np.zeros(secs(2.2)); f = (1, .82)[i]
    add(x, bp(white(r, secs(.22)), 500, 1700, 1) * np.sin(np.pi * tline(.22) / .22) ** 2, 0, .4); add(x, _thunk(r, 1.0, .75 * f), .34, 1.3); add(x, bp(white(r, secs(.09)), 300, 2200, 1) * np.exp(-tline(.09) / .014), .34, 1.1)
    add(x, modes(np.array([2093, 4210]) * f, [.7, .25], [1, .25], 1.0, .0006), .62, .4)
    for k, m in enumerate((67, 71, 74, 79, 83, 86)): add(x, marimba(m, .55), .80 + .075 * k, .8); add(x, vibes(m, .9), .80 + .075 * k, .35)
    return x


@fx("trip_tow_truck", V, "No spare days left. The tow truck backs up, beeping, and a tuba is sorry for you.", 1, -18, 1, 2000, 0, prio="high", real=((1.2, 3.0), (200, 2600), (0, 1.5), (.1, 2.6), "the end of a holiday"), note="A vacation was lost")
def _(r, i):
    x = np.zeros(secs(2.7))
    for k in range(3): add(x, lp(modes([990, 1982], [.3, .1], [1, .2], .24, .002), 2400) * env([(0, 1), (.19, 1), (.24, 0)], .24), .36 * k, .5)
    add(x, motor(r, 1.3, [(0, 62), (1.3, 50)]), 0, .6); add(x, ratchet(r, .6, 15), 1.0, .5)
    for k, (m, l) in enumerate(((55, .22), (54, .22), (53, .22), (52, .7))): add(x, rubber(r, float(hz(m)), l, .2, .1, .3), 1.35 + .24 * k, .7)
    return x


@fx("trip_meeting", V, "Somebody stands at the roadside and waves. Hello!", 5, -20, 1, 300, 0, real=((.4, 1.2), (250, 2700), (0, .9), (.03, 1.0), "a stranger with an idea"), note="When the page of a meeting opens")
def _(r, i):
    x = np.zeros(secs(1.0)); f = (150, 235, 120, 290, 190)[i]; vow = (("e", "o"), ("a", "i"), ("o", "a"), ("i", "u"), ("a", "o"))[i]
    add(x, say(r, [(0, vow[0]), (.16, vow[0])], [(0, f), (.16, f * 1.15)], [(0, 0), (.03, 1), (.12, .8), (.16, 0)], .16, .95, .12), 0, .9); add(x, say(r, [(0, vow[1]), (.34, vow[1])], [(0, f * 1.45), (.34, f * 1.05)], [(0, 0), (.03, 1), (.24, .8), (.34, 0)], .34, .95, .12), .19, 1.0)
    add(x, click(r, 620), .58, .4); add(x, marimba((71, 74, 67, 79, 76)[i], .4), .60, .5)
    return x


# ================================================================ The kite captain's wind and his hook. TripPatterns.cpp has their times

@fx("trip_kite_gust", K, "The kite captain turns on his own wind: the propeller winds up, then it blows for three seconds and everything that is tied down flaps.", 2, -18, 1, 2000, 0, prio="high", real=((3.4, 4.6), (200, 2600), (0, 2.4), (.5, 4.2), "a hair dryer for a whole beach"), note="1.3 s of warning, 2.9 s of wind")
def _(r, i):
    d = 4.3; t = tline(d); f = (1, 1.35)[i]; x = np.zeros(secs(d))
    spin = np.interp(t, [0, 1.3, 3.9, d], [5, (27, 17)[i], (29, 21)[i], 8]); ph = TAU * np.cumsum(spin) / SR
    wind = env([(0, .05), (.9, .25), (1.35, 1), (3.5, .85), (d, 0)], d)
    add(x, bp(pink(r, len(t), -.7), 250 * f, 2300) * (.55 + .45 * np.sin(ph)) * wind, 0, 1.6)
    add(x, bp(np.tanh(2 * np.sin(4 * ph) + np.sin(8 * ph)), 90, 1300, 1) * env([(0, 0), (.1, .7), (1.2, 1), (1.4, .35), (3.6, .25), (d, 0)], d), 0, .32); add(x, bp(white(r, len(t)), 300, 1900, 1) * (.7 + .3 * np.sin(TAU * .9 * t + 1)) * env(([(0, 0), (1.15, .1), (1.4, 1), (2.4, .6), (3.0, .9), (3.6, .6), (d, 0)], [(0, 0), (1.15, .1), (1.5, .6), (2.1, .35), (2.5, 1), (3.3, .8), (d, 0)])[i], d), 0, (.9, .6)[i])
    at = 1.3
    while at < 3.9: add(x, bp(white(r, secs(.05)), 300, 1700, 1) * np.exp(-tline(.05) / .012), at, r.uniform(.5, .9)); at += r.uniform(.05, .11)   # his kite
    for k in range(3): add(x, click(r, 620 + 90 * k), .04 + .12 * k, .8)                                                                       # the switch is old
    return x


@fx("trip_kite_hook", K, "He swings his hook over his head: faster, faster, and there it goes.", 3, -17, 1, 1500, 0, prio="high", real=((1.2, 2.2), (250, 2700), (0, 1.5), (.2, 1.9), "a cowboy at sea"), note="1.15 s of warning, then the throw")
def _(r, i):
    f = (1, 1.25, .78)[i]; x = np.zeros(secs(1.9)); at, g = .02, .25
    while at < 1.08: add(x, whoosh(r, .17, 420 * f, 1700 * f, .5), at, .5 + .5 * at); add(x, modes(np.array([930, 1720, 2600]) * f, [.05, .03, .02], [1, .5, .3], .1, .0008), at + .08, .3); at += g; g = max(.10, g * .84)
    add(x, whoosh(r, .5, 600, 2400, .25), 1.13, 1.2); add(x, ratchet(r, .45, 22), 1.18, .6); add(x, say(r, [(0, "a"), (.22, "i")], [(0, 240 * f), (.22, 330 * f)], [(0, 0), (.02, 1), (.15, .8), (.22, 0)], .22, .95, .2), 1.10, .6)
    return x


@fx("trip_kite_hooked", K, "The hook has your car. Clank, and the rope goes tight: boost!", 2, -16.5, 1, 1000, 0, prio="high", real=((.6, 1.7), (200, 2600), (0, .5), (.03, 1.3), "a fish that weighs a ton"), note="When the hook catches")
def _(r, i):
    f = (1, 1.1)[i]; x = np.zeros(secs(1.3))
    add(x, _thunk(r, .5, 1.0 * f), 0, 1.0); add(x, modes(np.array([390, 815, 1390, 2180]) * f, [.25, .16, .09, .05], [1, .7, .4, .2], .5, .0006), 0, .8)
    add(x, creak(r, .8, [(0, 45), (.5, 120), (.8, 150)]), .16, .9); add(x, squeak(r, [(0, 260 * f), (.6, 520 * f)], .6, .25, 900), .25, .25)
    return x
