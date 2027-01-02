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


@fx("trip_claw_hunts", B, "The big claw hangs over you and comes along. The motor whirs, the chain ticks, and every beep is a bit sooner than the last.", 3, -17.5, 1, 600, 0, prio="high", real=((1.2, 1.8), (200, 2600), (0, 1.5), (.03, 1.6), "a claw machine with your car in it"), note="1.5 s, while the circle follows. Then it stops dead: that is when to turn away")
def _(r, i):
    """Short and thin, there and back again, with a click at every turn: nothing your own car would ever say."""
    f = (1, .9, 1.1)[i]; x = np.zeros(secs(1.65)); at = .02
    for k, (l, a, b) in enumerate((((.34, 330, 400), (.56, 250, 200), (.30, 340, 400)), ((.28, 350, 400), (.62, 260, 205), (.30, 330, 390)), ((.40, 320, 390), (.50, 240, 190), (.30, 350, 410)))[i]):
        q = tline(l); p = np.interp(q, [0, l * .3, l * .8, l], [a * .8, (a + b) / 2, b, b * .9]) * f; ph = TAU * np.cumsum(p) / SR
        whir = bp(sum(np.sin(h * ph) / h ** .7 for h in range(1, 8)), 380, 1900, 1) * (.6 + .4 * np.sign(np.sin(TAU * (34 if k != 1 else 21) * q))) + .5 * bp(white(r, len(q)), 1000, 2400, 1)     # gears, no voice: the pitch hardly moves, and in the middle the motor runs backwards
        add(x, whir * env([(0, 0), (.02, 1), (l - .03, .9), (l, 0)], l), at, .24); at += l
        add(x, click(r, 760 if k % 2 else 980), at, .34); add(x, modes([430 * f, 1130 * f], [.03, .02], [1, .5], .06, .0015), at + .012, .25); at += .065
    at, gap = .10, .27
    while at < 1.42: add(x, modes([1320 * f, 2640 * f], [.05, .02], [1, .2], .08, .0008), at, .42); at += gap; gap = max(.09, gap * .84)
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
    d = 4.3; t = tline(d); f = (1, 1.3)[i]; x = np.zeros(secs(d))
    for k in range(3): add(x, click(r, 620 + 90 * k), .04 + .12 * k, .7)                                                                       # the switch is old
    at, g = .22, .26
    while at < 1.3: u = (at - .2) / 1.1; l = .30 - .10 * u; add(x, whoosh(r, l, 330 * f, (700 + 500 * u) * f, .5), at, .35 + .35 * u); at += g; g = max(.085, g * .84)   # the blades, one by one, until nobody can tell them apart
    gust = env(([(0, 0), (.9, .05), (1.5, 1), (2.3, .68), (2.9, .82), (3.6, .5), (d, 0)], [(0, 0), (1.0, .05), (1.45, 1), (1.9, .55), (2.6, .84), (3.4, .6), (d, 0)])[i], d)
    c = np.interp(t, [0, 1.0, 1.6, 2.9, d], [300, 420, 950, 800, 260]) * f * (1 + .16 * np.sin(TAU * .8 * t + i))
    add(x, svf(pink(r, len(t), -.6), c, .8)[1] * gust, 0, 2.3); add(x, bp(pink(r, len(t), -1), 90, 420) * gust, 0, 1.5)                            # all that air, and there is a lot of it
    add(x, svf(white(r, len(t)), c * 1.9, 6)[1] * gust ** 2 * (.6 + .4 * np.sin(TAU * .55 * t + 2)), 0, .16)                                    # it whistles around your mirrors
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


# ================================================================ Moments of the road that nobody heard before

O = "Road Trip: moments"


@fx("trip_coin", O, "A coin on the road is yours now.", 5, -25, 3, 60, 3, real=((.08, .6), (900, 4200), (0, .1), (.01, .45), "change in a coat pocket"), note="Money. The boss drops 16 at once, so it is short and quiet")
def _(r, i):
    f = (1, 1.12, .94, 1.19, 1.06)[i]; x = np.zeros(secs(.4))
    for at, g, v in (((0, 1, 1), (.045, 1.335, .7)), ((0, 1, 1), (.07, 1.19, .8)), ((0, 1.26, .7), (.04, 1, 1)), ((0, 1, 1),), ((0, 1, .8), (.035, 1.5, .8), (.08, 1.335, .5)))[i]: add(x, modes(np.array([1480, 2990, 4330]) * f * g, [.10, .06, .03], [1, .35, .15], .3, .0005), at, v)
    return x


@fx("trip_land_clean", O, "All four wheels at once, and the springs say thank you.", 5, -19.5, 1, 250, 2, real=((.3, 1.1), (200, 3000), (0, .4), (.03, .9), "a gymnast with tires"), note="Clean landing. Higher with every one in a row")
def _(r, i):
    f = (1, 1.06, .95, 1.12, 1)[i]; x = np.zeros(secs(.95)); add(x, _thunk(r, .25, 1.1 * f), 0, .8); add(x, lp(boing(r, 190 * f, .35), 2200, 1), .01, .5)
    for k, m in enumerate(((67, 74), (69, 74), (67, 71, 74), (71, 79), (62, 67, 74))[i]): add(x, marimba(m, .4), .06 + .07 * k, 1.3); add(x, vibes(m + 12, .6), .06 + .07 * k, .55)
    return x


CALLS = [(((0, "e"), (.10, "e"), (.22, "i")), ((0, 190), (.06, 250), (.22, 200)), .22), (((0, "o"), (.24, "o")), ((0, 170), (.05, 215), (.24, 160)), .24)]


@fx("trip_gang", O, "A whole gang has an idea: one of them whistles, all of them shout, and then there are a lot of feet.", 4, -17.5, 1, 1500, 2, prio="high", real=((1.0, 2.4), (150, 2900), (0, 1.5), (.05, 2.1), "a school trip without a teacher"), note="A wave that crosses, a human wall, a ring around you, two packs, hands in hands, a flood of kids")
def _(r, i):
    x = np.zeros(secs(2.1)); f = (1, .9, 1.1, .96)[i]
    add(x, whistle(([(0, 1150), (.12, 1700), (.26, 1350)], [(0, 1600), (.10, 1250), (.28, 1750)], [(0, 1300), (.22, 1800)], [(0, 1750), (.14, 1300), (.26, 1300)])[i], .28, .12, .01, r), .02, .30)
    for at, w in ((.36, 0), (.66, (0, 1, 0, 1)[i])):
        v, p, l = CALLS[w]
        for k in range(7): q = r.uniform(.8, 1.45) * f; add(x, lp(say(r, list(v), [(t, h * q) for t, h in p], [(0, 0), (.02, 1), (l * .7, .8), (l, 0)], l, r.uniform(.95, 1.35), .18), 3000, 1), at + abs(r.normal(0, .02)), .26)
    for k in range(16): add(x, _thunk(r, .12, r.uniform(1.1, 1.9)), .92 + .058 * k + r.uniform(0, .02), .24 * (.35 + .65 * np.sin(np.pi * (k + 1) / 17)))
    return x


@fx("trip_tough", O, "Somebody large is here, in a costume that was larger in the catalog: two steps, and he clears his throat.", 3, -17, 1, 1500, 2, prio="high", real=((.9, 2.2), (90, 2400), (0, 1.2), (.03, 1.9), "a wardrobe that learned to walk"), note="An elite appears")
def _(r, i):
    f = (1, .86, 1.15)[i]; x = np.zeros(secs(1.8))
    for at, v in ((0, .9), (.36, 1.1)): add(x, _thunk(r, .7, .55 * f), at, v); add(x, np.sin(TAU * 62 * f * tline(.25)) * np.exp(-tline(.25) / .07), at, .7)
    l = .62; add(x, lp(say(r, [(0, "a"), (.2, "o"), (l, "u")], [(0, 96 * f), (.15, 128 * f), (l, 74 * f)], [(0, 0), (.03, 1), (.4, .8), (l, 0)], l, .78, .2, .05), 2600, 1), .72, 1.0)
    for k, m in enumerate(((40, 39), (38, 41), (43, 42))[i]): add(x, marimba(m, .5), .72 + .2 * k, .9)
    return x


@fx("trip_charge", O, "He scrapes his foot, he snorts, and he means you.", 4, -17.5, 2, 700, 3, prio="high", real=((.5, 1.3), (150, 2600), (0, .9), (.03, 1.1), "a bull on a beach towel"), note="While the lane lights up: bulls and tire rollers. .9 s later he runs")
def _(r, i):
    f = (1, 1.12, .9, 1.05)[i]; x = np.zeros(secs(1.3))
    for k, at in enumerate(((0, .24), (.10,), (0, .13, .26), (.02, .30))[i]): q = tline(.17); add(x, bp(white(r, len(q)), 350 * f, 1700 * f, 1) * env([(0, 0), (.05, 1), (.17, 0)], .17), at, .9); add(x, _thunk(r, .15, 1.2 * f), at + .13, .5)
    l = (.42, .55, .36, .46)[i]; a, b = ((135, 190), (150, 128), (120, 205), (175, 150))[i]; add(x, lp(say(r, [(0, "u"), (.18, "o"), (l, "a")], [(0, 92 * f), (.2, a * f), (l, b * f)], [(0, 0), (.04, .7), (.32, 1), (l, 0)], l, .85, .3, .06), 2600, 1), (.48, .32, .5, .5)[i], 1.0)
    return x * np.clip(((.96, .92, .90, 1.0)[i] - np.arange(len(x)) / SR) / .1, 0, 1)


@fx("trip_new_land", O, "Welcome. Four tires over the cattle grid, and a sign that has seen better days.", 2, -19, 1, 4000, 0, prio="high", real=((.9, 2.6), (200, 3000), (0, 1.5), (.05, 2.3), "a border with nobody at it"), note="With the name of the land")
def _(r, i):
    x = np.zeros(secs(2.2))
    for a in (0, .30):
        for k in range(5): add(x, modes(np.array([176, 410, 760]) * r.uniform(.97, 1.03), [.05, .04, .02], [1, .6, .3], .15, .0008), a + .034 * k, .55)
    for k, m in enumerate(((62, 67, 71, 74), (64, 67, 74, 79))[i]): add(x, vibes(m, 1.1), .52 + .12 * k, .55); add(x, marimba(m, .5), .52 + .12 * k, .5)
    add(x, creak(r, .5, [(0, 44), (.5, 30)]), 1.25, .35)
    return x
