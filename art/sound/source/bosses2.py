"""The two bosses of Redwater: the shark rider and the kite captain. Made from their moves in data/boss_moves.csv before their models were
finished, so every sound is one piece of a move and none depends on a clip. Also the desert's own background."""
from effects import *
from effects import _thunk, _pop, _flap, CHEER
from bosses import giant, quake, plank, horns
from enemies import cloth, honk
from racing import creak
from weapons import rubber, tuba, whistle, _wind

SHARK, KITE = "Boss: shark rider", "Boss: kite captain"
GUESS = "Timing to be checked with the model"


def sand(r, d, lo=350, hi=2600, grain=190):
    """Sand pushed aside: softer and drier than water."""
    return bp(foam(r, secs(d), grain, .5, -.8), lo, hi, 1)


def beast(r, points, dur, v=1.0, rough=.06):
    """The shark. Sharks don't make a sound, but nobody told him."""
    k = len(points)
    x = say(r, [(0, "m"), (dur * .2, "@"), (dur * .6, "a"), (dur, "o")], points, [(0, 0), (dur * .15, .8), (dur * .7, 1), (dur, 0)], dur, .60, .40, rough, trill=.6, trill_hz=22, open_q=.7)
    return lp(x + .6 * lp(x, 220), 2600, 1) * v


def rider(r, spec, dur, up=1.0, v=1.0):
    """Who sits on a shark? Somebody small with a large opinion of themselves."""
    vow, pit = spec
    x = say(r, vow, [(t, f * up) for t, f in pit], [(0, 0), (.03, 1), (dur * .8, .85), (dur, 0)], dur, 1.12, .18, .012)
    return lp(x, 5000, 1) * v


YEEHA = ([(0, "i"), (.34, "i"), (.40, "a"), (.95, "a")], [(0, 330), (.10, 520), (.34, 600), (.42, 780), (.70, 640), (.95, 380)])
SPUR = lambda r: modes([3300 * r.uniform(.95, 1.08), 4500], [.14, .08], [1, .5], .18, .0001)


# ================================================================ shark rider

@fx("shark_rider_entrance", SHARK, "The ground swells, the shark breaks through and the rider waves a hat.", 1, -14, 1, 0, 0, prio="high",
    real=((3, 4.2), (60, 1100), (.9, 2.2), (.2, 3), "a landslide backwards and a rodeo"), note="He breaks through after 1.2 s. The boss layer of the music opens on the next bar. " + GUESS, hits=(1.2,))
def _(r, i):
    d = 3.7
    x = np.zeros(secs(d))
    t = tline(1.25)
    add(x, lp(white(r, len(t)), 130) * 3.2 * (t / 1.25) ** 1.5 * (1 + .5 * np.sin(phase(glide([(0, 6), (1.25, 15)], 1.25)))), 0, .8)
    add(x, sand(r, 1.25, 250, 1500) * (.1 + .9 * (t / 1.25) ** 2), 0, .8)
    add(x, quake(r, 1.3), 1.2, 1.7)
    add(x, sand(r, 1.4, 250, 3000) * np.exp(-tline(1.4) / .35), 1.2, 1.6)
    add(x, beast(r, [(0, 70), (.35, 128), (.8, 105), (1.1, 66)], 1.1), 1.25, 1.1)
    y = np.zeros(secs(d))
    add(y, rider(r, YEEHA, .95), 1.95, .85)
    for k in range(5): add(y, SPUR(r), 1.4 + .13 * k, .20)
    return x + verb(y, room(rng("canyon"), 1.2, 2600), .35)[:len(x)]


@fx("shark_rider_swim_loop", SHARK, "He swims through the sand: a hiss, a tail that beats, a creaking saddle and spurs.", 1, -25, 1, loop=True, prio="high", note="In 3D on the shark while his fin is above the ground")
def _(r, i):
    d = 4.0
    t = tline(d)
    beat = .5 + .5 * np.sin(TAU * 1.5 * t)
    x = loop_of(lambda s: sand(r, s, 280, 2200), d, .4) * (.45 + .75 * beat ** 2)
    x += .9 * loop_of(lambda s: bp(pink(r, secs(s), -1), 55, 210), d, .5) * (.6 + .4 * beat)
    for k in range(6):
        add_wrapped(x, creak(r, .28, [(0, 70), (.14, 115), (.28, 80)], (420, 900, 1500)), k * d / 6 + .1, .40)
        add_wrapped(x, SPUR(r), k * d / 6 + .32 + r.uniform(0, .05), .50)
    return x


@fx("shark_rider_dive", SHARK, "He dives: a breath, and down he goes.", 3, -18, 1, 500, 4, prio="high",
    real=((1.1, 2.1), (80, 1300), (.2, .7), (.05, 1.6), "a big fish jumping into dry sand"), note="When he goes under, every 12 s. He is in after 0.35 s, then shark_rider_under_loop", hits=(.35,))
def _(r, i):
    d = 1.7
    x = np.zeros(secs(d))
    f = (1, 1.1, .92)[i]
    v = rider(r, ([(0, "@"), (.1, "u"), (.3, "u")], [(0, 420), (.12, 560), (.3, 610)]), .32, f)
    add(x, v, 0, .55)
    add(x, _thunk(r, .7, .9 * f), .35, 1.6)
    add(x, sand(r, 1.2, (220, 330, 170)[i], (2400, 3200, 1800)[i]) * np.exp(-tline(1.2) / (.28, .18, .38)[i]), .35, 1.7)
    add(x, lp(white(r, secs(1.2)), 120) * env([(0, 1), (1.2, 0)], 1.2) * 3, .40, .55)
    for k in range(4): add(x, SPUR(r), .40 + .06 * k, .28 * .7 ** k)
    return x


@fx("shark_rider_under_loop", SHARK, "He is under the ground and on his way to a tower. Follow the rumble.", 1, -23, 1, loop=True, prio="high",
    note="3 s, as long as he stays under. In 3D over the place where he is, up to 90 m. Raise pitch from 0.85 to 1.3 on the way, so it gets more urgent")
def _(r, i):
    d = 3.0
    t = tline(d)
    x = loop_of(lambda s: bp(pink(r, secs(s), -1.2), 45, 170), d, .4) * (1 + .5 * np.sin(TAU * 4 * t)) * 1.3
    x += .55 * loop_of(lambda s: sand(r, s, 400, 1700), d, .4) * (.5 + .5 * np.sin(TAU * 2 * t + 1))
    for k in range(12):                                            # stones hop off the road
        q = r.uniform(900, 1900)
        add_wrapped(x, modes([q, q * 1.6], [.03, .02], [1, .4], .05, .0004), k * d / 12 + r.uniform(0, .12), r.uniform(.3, .9))
    for k in range(6):                                             # something with a heartbeat
        add_wrapped(x, rubber(r, 62 if k % 2 else 74, .3, .05, .14, .3), k * d / 6, .9)
    return x


@fx("shark_rider_rise", SHARK, "He comes up next to a tower: a growl from below, then he breaks out and bites.", 3, -15, 1, 500, 3, prio="high",
    real=((2, 3.2), (70, 1200), (.8, 1.4), (.1, 2.2), "a burst water main without the water"), note="Start 1.0 s before he comes up: that second is the warning. Includes the crack of the tower. 2D, panned to his side, because a tower is in danger", hits=(1.0,))
def _(r, i):
    d = 2.6
    x = np.zeros(secs(d))
    f = (1, 1.1, .92)[i]
    t = tline(1.0)
    add(x, beast(r, [(0, 52 * f), (.6, 88 * f), (1.0, 120 * f)], 1.0) * (.45 + .55 * t), 0, .9)
    add(x, rubber(r, 74, .3, .05, .12, .3), 0, .9); add(x, sand(r, 1.0, 300, 1700) * (.25 + .6 * t), 0, .5)
    add(x, lp(white(r, len(t)), 150) * 3 * t ** 1.5 * (1 + .5 * np.sin(phase(glide([(0, 7), (1.0, 19)], 1.0)))), 0, .7)
    for k in range(4): add(x, rubber(r, 74 * 1.12 ** k, .22, .05, .1, .3), .10 + (.30, .27, .24, .2)[k] * k, .5 + .12 * k)
    add(x, quake(r, 1.1, 1.1 * f), 1.0, 1.6)
    add(x, sand(r, 1.2, 250, 3000) * np.exp(-tline(1.2) / .25), 1.0, 1.4)
    b = 1.22                                                       # clack, into the wood
    q = 620 * f
    for k in range(3): add(x, modes([q, q * 1.45, q * 2.2, q * 2.9], [.06, .04, .03, .02], [1, .8, .5, .3], .1, .0004), b + .016 * k, (1.3, .9, .5)[k])
    add(x, plank(r, (190, 250, 150)[i], .5), b, (1.1, 1.5, .9)[i])
    add(x, rider(r, ([(0, "a"), (.12, "a"), (.2, "a"), (.4, "a")], [(0, 430), (.12, 520), (.2, 440), (.4, 380)]), .4, f), 1.55, .45)
    return x


@fx("shark_rider_bite", SHARK, "The shark snaps at the buggy.", 4, -19, 1, 400, 5, prio="high",
    real=((.4, 1.0), (150, 1900), (.1, .4), (.03, .8), "a wardrobe slammed shut"), note="The teeth close after 0.25 s", hits=(.25,))
def _(r, i):
    d = .8
    x = np.zeros(secs(d))
    f = (1, 1.12, .9, 1.22)[i]
    add(x, beast(r, [(0, 90 * f), (.24, 150 * f)], .25), 0, .7)
    q = 700 * f
    for k in range(4): add(x, modes([q, q * 1.45, q * 2.2, q * 3.1], [.07, .05, .03, .02], [1, .8, .5, .3], .12, .0004), .25 + .015 * k, (1.4, 1, .6, .4)[k])
    add(x, _thunk(r, .4, 1.1 * f), .25, 1.0)
    return x


@fx("shark_rider_hit", SHARK, "A shot hits the shark.", 7, -24.5, 3, 90, 7, often=True,
    real=((.12, .6), (90, 1300), (0, .05), (.03, .45), "a slap on wet leather"))
def _(r, i):
    d = .4
    f = 2 ** ((i * 3 % 7) / 7 - .4)
    x = rubber(r, 118 * f, d, .15, .12, .35)
    return x + 1.4 * bp(white(r, len(x)), 330 * f, 1700 * f, 1) * np.exp(-tline(d) / (.007 + .002 * (i % 3)))


@fx("shark_rider_hurt", SHARK, "The rider holds on to their hat: 'whoa!'. About 1 hit in 6.", 5, -22, 1, 700, 6,
    real=((.25, .9), (350, 2100), (0, .5), (.03, .7), "somebody on a bucking horse"))
def _(r, i):
    d = (.42, .36, .55, .48, .30)[i]
    a, b = ("wo", "ou", "wa", "ea", "i@")[i]
    x = rider(r, ([(0, a), (.1, b), (d, b)], [(0, 380), (.14, 620), (d, 410)]), d, (1, 1.1, .92, 1.05, 1.2)[i])
    y = np.zeros(secs(d + .15))
    add(y, x, 0); add(y, SPUR(r), .05, .30)
    return y


@fx("shark_rider_beaten", SHARK, "The shark throws off the rider, spins and sticks in the sand, tail up.", 1, -13, 1, 0, 0, prio="high",
    real=((4.2, 6.2), (70, 1200), (.4, 2.6), (.1, 5), "a rodeo that is over"), note="The rider lands after 1.5 s, the shark after 2.2 s. " + GUESS, hits=(1.5, 2.2))
def _(r, i):
    d = 5.4
    x = np.zeros(secs(d))
    add(x, beast(r, [(0, 110), (.3, 175), (.7, 120)], .75), 0, 1.0)
    add(x, boing(r, 120, .6, 9, .4), .35, .5)
    fly = ([(0, "w"), (.1, "a"), (.95, "a")], [(0, 420), (.35, 840), (1.0, 330)])
    add(x, rider(r, fly, 1.0), .45, .8)
    add(x, whistle([(0, 520), (.4, 1200), (1.0, 380)], 1.0, .06, .02, r) * env([(0, .3), (.5, 1), (1.0, .5)], 1.0), .47, .22)
    add(x, _thunk(r, .4, 1.3), 1.5, 1.0); add(x, sand(r, .5) * np.exp(-tline(.5) / .1), 1.5, .8)
    for k in range(5): add(x, SPUR(r), 1.52 + .08 * k, .35 * .8 ** k)
    add(x, quake(r, 1.4, .95), 2.2, 2.0)
    add(x, sand(r, 1.6, 220, 2600) * np.exp(-tline(1.6) / .35), 2.2, 1.6)
    for k in range(4): add(x, rubber(r, 82 + 5 * k, .4, .05, .16, .4), 2.55 + .27 * k, .75 * .72 ** k)                  # the tail wobbles
    add(x, beast(r, [(0, 95), (.25, 120), (.6, 58)], .6), 3.55, .55)
    h = whistle([(0, 900), (.5, 700), (1.0, 640)], 1.0, .04, .05, r) * env([(0, 0), (.2, .6), (1.0, 0)], 1.0)            # the hat comes down
    add(x, h, 3.9, .12); add(x, lp(white(r, secs(.1)), 1200) * np.exp(-tline(.1) / .012), 4.75, .55)
    return x


# ================================================================ kite captain

def sail(r, d, rate=5.0, f=300):
    """A sail as big as a house: every flap is a slow soft whip."""
    x = np.zeros(secs(d))
    n = max(1, int(round(rate * d)))
    for k in range(n):
        p = np.sin(np.pi * tline(.22) / .22) ** 1.5 * bp(pink(r, secs(.22), -.9), f * .4, f * 4)
        add_wrapped(x, p, (k + r.uniform(0, .35)) * d / n, r.uniform(.5, 1))
        add_wrapped(x, bp(white(r, secs(.03)), 700, 2600, 1) * np.exp(-tline(.03) / .004), (k + .5) * d / n + r.uniform(0, .03), r.uniform(.15, .45))
    return x


def captain(r, vowels, pitch, dur, v=1.0, trill=.0):
    """An admiral who has never had a ship."""
    x = say(r, vowels, pitch, [(0, 0), (.04, 1), (dur * .75, .85), (dur, 0)], dur, .86, .16, .015, trill=trill, trill_hz=19, open_q=.62)
    return lp(x, 3600, 1) * v


def pipe_call(r, points, d):
    """The whistle that calls all hands on deck. There are no hands and there is no deck."""
    x = whistle(points, d, .10, .0, r)
    return x * (.75 + .25 * np.sin(TAU * 21 * tline(d))) * env([(0, 0), (.03, 1), (d - .05, 1), (d, 0)], d)


@fx("kite_captain_entrance", KITE, "A sail opens in the sky, a pipe calls all hands, the captain laughs.", 1, -14, 1, 0, 0, prio="high",
    real=((3, 4.4), (150, 1700), (.3, 2.6), (.3, 3.4), "a sail unfurled in one go and a pleased man"), note="The boss layer of the music opens on the next bar. " + GUESS)
def _(r, i):
    d = 3.9
    x = np.zeros(secs(d))
    add(x, whoosh(r, .8, 110, 900, .8, 1.1, -.9), 0, 2.4)
    add(x, _thunk(r, .7, .8), .62, 1.3); add(x, bp(white(r, secs(.15)), 300, 2300, 1) * np.exp(-tline(.15) / .02), .62, 1.6)      # FWUMP
    add(x, sail(r, 3.0, 5, 280) * env([(0, 1), (3.0, 0)], 3.0), .7, .8)
    add(x, creak(r, .8, [(0, 60), (.5, 100), (.8, 70)]), .8, .45)
    y = np.zeros(secs(d))
    add(y, pipe_call(r, [(0, 1180), (.12, 1760), (.55, 1760), (.62, 1180), (.8, 1320), (1.0, 1980), (1.15, 1980)], 1.15), 1.05, .55)
    for k in range(4): add(y, captain(r, [(0, "o"), (.2, "a")], [(0, 128 + 12 * k), (.06, 172 + 14 * k), (.2, 120)], .2), 2.35 + .21 * k, .95)
    return x + verb(y, room(rng("canyon"), 1.2, 2800), .35)[:len(x)]


@fx("kite_captain_fly_loop", KITE, "The captain in the air: a huge sail, ropes under load.", 1, -25, 1, loop=True, prio="high", note="In 3D on the kite, up to 90 m")
def _(r, i):
    d = 4.0
    x = sail(r, d, 4, 300) * 1.2
    t = tline(d)
    x += .16 * (np.sin(TAU * 98 * t + 2 * np.sin(TAU * .5 * t)) + .6 * np.sin(TAU * 147 * t + 2 * np.sin(TAU * .5 * t)))        # the lines hum
    x += .5 * loop_of(lambda s: svf(pink(r, secs(s), -1), 330, 1.5)[1], d, .5) * (.7 + .3 * np.sin(TAU * .5 * t))
    for k in range(3): add_wrapped(x, creak(r, .4, [(0, 55), (.2, 90), (.4, 60)]), k * d / 3 + .3, .45)
    return x


@fx("kite_captain_switch", KITE, "He changes to another road: the pipe, and he sails over your head.", 3, -18, 1, 3000, 3, prio="high",
    real=((1.6, 2.8), (180, 2100), (.2, 1.8), (.1, 2.2), "a sailing ship overhead"), note="Every 14 s, when he leaves. 2D, panned from the old road to the new one, so you know where he goes")
def _(r, i):
    d = 2.3
    x = np.zeros(secs(d))
    f = (1, 1.1, .92)[i]
    add(x, pipe_call(r, ([(0, 1320 * f), (.1, 1980 * f), (.4, 1980 * f), (.5, 1480 * f)], [(0, 1980 * f), (.3, 1980 * f), (.42, 1320 * f), (.5, 1320 * f)], [(0, 1320 * f), (.14, 1760 * f), (.28, 1320 * f), (.5, 1980 * f)])[i], .5), 0, .55)
    add(x, whoosh(r, 1.7, 130, 1000, .5, 1.1, -.9), .4, 2.6)
    add(x, sail(r, 1.6, 7, 330) * np.sin(np.pi * tline(1.6) / 1.6), .45, .9)
    add(x, captain(r, [(0, "a"), (.12, "o"), (.4, "o")], [(0, 150 * f), (.14, 215 * f), (.4, 140 * f)], .42), .75, .55)
    return x


@fx("kite_captain_block", KITE, "A shot hits the sail: half the damage goes into the cloth.", 6, -25, 3, 90, 7, often=True,
    real=((.12, .6), (150, 1700), (0, .05), (.03, .45), "a ball thrown into a sail"))
def _(r, i):
    d = .42
    f = 2 ** ((i * 5 % 6) / 6 - .35)
    t = tline(d)
    x = 1.5 * bp(white(r, len(t)), 180 * f, 1300 * f, 1) * np.exp(-t / .022) + .7 * np.sin(phase(f * (110 + 60 * np.exp(-t / .02)))) * np.exp(-t / .06)
    return x + .5 * cloth(r, d, 520 * f) * np.exp(-t / .12)


@fx("kite_captain_fall", KITE, "A fan or a jump hits him: the sail folds up and he comes down.", 2, -16, 1, 2000, 3, prio="high",
    real=((2.2, 3.4), (100, 1500), (0, 2.0), (.1, 2.8), "a tent collapsing with somebody inside"), note="He hits the ground after 1.6 s. Stretch or cut the fall to fit, the crash is the part from 1.6 s. " + GUESS, hits=(1.6,))
def _(r, i):
    d = 2.8
    x = np.zeros(secs(d))
    f = (1, 1.12)[i]
    add(x, bp(white(r, secs(.2)), 300, 2600, 1) * np.exp(-tline(.2) / .03), 0, 1.3)
    add(x, captain(r, [(0, "w"), (.15, "o"), (.7, "a"), (1.5, "u")], [(0, 150 * f), (.25, 330 * f), (.7, 270 * f), (1.55, 130 * f)], 1.55, 1, .35), .05, 1.0)
    add(x, cloth(r, 1.6, 600) * env([(0, .4), (1.4, 1), (1.6, .4)], 1.6), 0, 1.0)
    add(x, whistle([(0, 800 * f), (1.6, 260 * f)], 1.6, .06, .02, r) * env([(0, .2), (1.5, 1), (1.6, 0)], 1.6), 0, .20)
    add(x, quake(r, 1.0, 1.1), 1.6, 1.4)
    add(x, plank(r, 170 * f, .5), 1.62, .8)
    add(x, sand(r, .8) * np.exp(-tline(.8) / .16), 1.6, 1.0)
    add(x, sail(r, 1.0, 5, 260) * env([(0, 1), (1.0, 0)], 1.0), 1.75, .8)
    return x


@fx("kite_captain_down_loop", KITE, "He sits under his own sail and complains: now hit him.", 1, -24, 1, loop=True, prio="high", note="7 s, as long as he stays on the ground")
def _(r, i):
    d = 7.0
    x = np.zeros(secs(d))
    for k in range(7):
        f = r.uniform(125, 175)
        l = r.uniform(.45, .75)
        v = ("@m", "ua", "oe", "m@", "ao", "uo", "ei")[k]
        y = captain(r, [(0, v[0]), (l * .5, v[1]), (l, v[0])], [(0, f), (l * .4, f * r.uniform(1.1, 1.5)), (l, f * .85)], l)
        add_wrapped(x, lp(y, 1500), k + r.uniform(0, .2), .9)     # muffled by the cloth
        add_wrapped(x, cloth(r, .5, 420) * np.sin(np.pi * tline(.5) / .5), k + .5, .75)
    for k in range(14): add_wrapped(x, vibes((79, 83, 86, 81)[k % 4], .4, .6), k * .5 + .05, .16)
    return x


@fx("kite_captain_up", KITE, "The wind takes him up again.", 2, -19, 1, 2000, 4,
    real=((1.1, 2.1), (150, 1500), (.2, 1.4), (.1, 1.7), "a parachute filling"), note="When he leaves the ground")
def _(r, i):
    d = 1.7
    x = np.zeros(secs(d))
    f = (1, 1.12)[i]
    add(x, whoosh(r, 1.2, 130, 1000 * f, .6, 1.2, -.9), 0, 2.2)
    add(x, _thunk(r, .4, 1.0), .62, .8); add(x, bp(white(r, secs(.12)), 300, 2000, 1) * np.exp(-tline(.12) / .018), .62, 1.1)
    add(x, sail(r, 1.0, 6, 300) * env([(0, 1), (1.0, 0)], 1.0), .65, .9)
    add(x, captain(r, [(0, "a"), (.3, "a")], [(0, 170 * f), (.12, 290 * f), (.35, 250 * f)], .36), .80, .65)
    return x


@fx("kite_captain_hit", KITE, "A shot hits the captain on the ground: full damage.", 6, -23.5, 3, 90, 7, often=True,
    real=((.12, .6), (150, 1500), (0, .05), (.03, .45), "a drum and a brass button"))
def _(r, i):
    d = .4
    f = 2 ** ((i * 5 % 6) / 6 - .35)
    t = tline(d)
    x = 1.2 * np.sin(phase(f * (135 + 120 * np.exp(-t / .014)))) * np.exp(-t / .055) + bp(white(r, len(t)), 300 * f, 1500 * f, 1) * np.exp(-t / .010)
    return x + .30 * modes(f * np.array([900, 1390, 2150]), [.12, .08, .05], [1, .6, .3], d, .0004)


@fx("kite_captain_hurt", KITE, "'Oof', in the voice of an admiral. About 1 hit in 6.", 5, -21, 1, 700, 6,
    real=((.2, .8), (200, 1500), (0, .4), (.03, .6), "an offended officer"))
def _(r, i):
    d = (.36, .42, .30, .5, .34)[i]
    v = ("ou", "ao", "@m", "ea", "uo")[i]
    f = (165, 180, 150, 195, 172)[i]
    return captain(r, [(0, v[0]), (d, v[1])], [(0, f), (.07, f * 1.5), (d, f * .8)], d)


@fx("kite_captain_beaten", KITE, "He goes down with his ship: the sail lands on him and the pipe plays its last note.", 1, -13, 1, 0, 0, prio="high",
    real=((4.2, 6.2), (100, 1300), (.8, 2.4), (.1, 5), "a circus tent falling on an admiral"), note="He lands after 1.7 s, the mast after 2.6 s. " + GUESS, hits=(1.7, 2.6))
def _(r, i):
    d = 5.4
    x = np.zeros(secs(d))
    add(x, captain(r, [(0, "a"), (.3, "o"), (1.0, "o"), (1.6, "u")], [(0, 180), (.3, 380), (1.0, 290), (1.65, 120)], 1.65, 1, .35), 0, 1.0)
    add(x, cloth(r, 1.7, 520) * env([(0, .3), (1.6, 1), (1.7, .3)], 1.7), 0, 1.1)
    for k in range(4): add(x, bp(white(r, secs(.05)), 700, 3300, 1) * np.exp(-tline(.05) / .004), .15 + .27 * k, 1.0)        # ropes
    add(x, quake(r, 1.3, 1.0), 1.7, 1.8)
    add(x, sand(r, 1.0) * np.exp(-tline(1.0) / .2), 1.7, 1.2)
    add(x, creak(r, .75, [(0, 60), (.75, 210)]), 1.85, .8)
    add(x, plank(r, 120, .9), 2.6, 1.9); add(x, _thunk(r, .6, .9), 2.6, 1.3)
    add(x, sail(r, 1.6, 3, 220) * env([(0, 1), (1.6, 0)], 1.6), 2.8, 1.3)
    p = pipe_call(r, [(0, 1980), (.25, 1980), (.5, 1320), (.95, 520)], .95)
    add(x, p, 3.7, .40)
    add(x, lp(captain(r, [(0, "m"), (.35, "m")], [(0, 150), (.15, 190), (.35, 120)], .35), 900), 4.75, .75)
    return x


# ================================================================ the desert

@fx("redwater_loop", "Background", "Redwater: hot wind in the canyon, sand on the move, an old mine that creaks.", 1, -38, 1, loop=True,
    note="Instead of beach_loop on the second map, with the same rules")
def _(r, i):
    d = 60.0
    n = secs(d)
    x = np.zeros(n)
    at = 0.0
    while at < d - 4:                                              # gusts take their time
        w = r.uniform(7, 11)
        e = env([(0, 0), (w * .35, .8), (w * .55, 1), (w, 0)], w, 1.5)
        m = secs(w)
        q = r.uniform(230, 330)
        howl = svf(pink(r, m, -.9), q * (1 + .55 * e), 7)[1] + .5 * svf(pink(r, m, -.9), q * 1.52 * (1 + .5 * e), 9)[1]
        body = svf(pink(r, m, -1.2), 260 + 700 * e, .8)[0]
        s = bp(foam(r, m, 40, .8, -.4), 1900, 5200) * np.roll(e, secs(.4)) ** 2.5
        add_wrapped(x, (1.5 * howl + .55 * body) * e + .34 * s, at, r.uniform(.55, 1))
        at += r.uniform(5.5, 9)
    x += .22 * loop_of(lambda s: bp(pink(r, secs(s), -1.3), 60, 500), d, 3)
    mine = np.zeros(n)                                             # far away, in the hill
    for k, g in enumerate((6.5, 19, 33, 47.5)):
        add_wrapped(mine, creak(r, 1.3, [(0, 26), (.6, 48), (1.3, 30)], (260, 610, 1150)), g, .85)
        add_wrapped(mine, creak(r, .7, [(0, 40), (.7, 24)], (310, 700, 1300)), g + 1.7, .55)
        if k % 2:
            for j in range(3): add_wrapped(mine, modes([742, 1120, 1722, 2575], [.7, .5, .35, .2], [1, .7, .5, .3], .9, .0002), g + 5 + .9 * j, .22)         # tink ... tink
    for g in (13, 27.5, 41, 55):                                   # a sign on one hinge
        for j in range(2):
            add_wrapped(mine, squeak(r, [(0, 760), (.22, 980), (.40, 720)], .42, .25, 1500), g + .8 * j, .10)
    ir = room(rng("mine"), 1.6, 2000, 8)
    x += .55 * loop_filter(mine, lambda y: lp(verb(y, ir, .9)[:len(y)], 2600, 1))
    return loop_filter(x, lambda y: hp(y, 60, 3))
