"""The four merged towers with Big Phony in them. He lures, somebody else does the rest, and he never learns.
Times come from art/merged-towers, 30 frames a second. The attacks are one file each and start on frame 1."""
from effects import *
from effects import _thunk, _pop, _flap
from band import snare
from bosses import quake
from handbag import clasp, stuff
from king import big_water
from merged import ouch_cold
from merged2 import dryer, gusto, livewire, riptide
from newcomers import raspberry, small
from racing import creak, people
from towers import arc
from towers2 import ham
from weapons import rubber, tuba, whistle
from weapons2 import gurgle, ratchet

DUNK, WALTER, ZAPPER, SAMPLES = "Dunk Tank", "Wacky Walter", "Bug Zapper", "Free Samples"


def yell(r, d, f, h=(1.0, 1.7, 1.5), v="aao"):
    """Big Phony, when it goes wrong. It always goes wrong."""
    return ham(r, [(d * k / (len(v) - 1), c) for k, c in enumerate(v)], [(d * k / (len(h) - 1), f * q) for k, q in enumerate(h)], d)


# ================================================================ Dunk Tank: Riptide and Big Phony

@fx("dunk_attack", DUNK, "A ball hits the target, the seat drops, he runs on nothing, and falls. SPLASH. He stays dry. You don't.", 2, -16, 1, 0, 2, prio="high",
    real=((4.6, 5.8), (250, 2300), (1.5, 2.2), (.1, 5), "a village fair with a flaw"), note="On frame 1 of Dunk_Attack, the whole 5.5 s in one file. The ball hits on frame 20, he lands in the water on frame 52: that's when the wave leaves and everybody gets wet", hits=(1.7,))
def _(r, i):
    x = np.zeros(secs(5.6))
    f = (1, 1.22)[i]
    add(x, whoosh(r, .5, 400, 1700, .7, 1.4, -.7), .10, .8); add(x, yell(r, .3, 190 * f, (1.0, 1.2, 1.1), "aae"), .08, .4)      # come on!
    add(x, modes(np.array([420, 780, 1290]) * f, [.05, .035, .02], [1, .7, .4], .1, .0004), .63, 3.2); add(x, modes(np.array([1320, 2640, 3560]) * f, [.6, .35, .15], [1, .5, .2], .9, .0002), .65, 1.7); add(x, creak(r, .15, [(0, 90), (.15, 50)], (330, 720, 1400)), .66, .8)      # klock, DING
    for k in range(12): add(x, bp(white(r, secs(.04)), 400, 1900, 1) * np.exp(-tline(.04) / .006), .76 + .058 * k, .7)                                                                    # he runs on nothing
    add(x, yell(r, .50, 230 * f, (1.0, 1.35, 1.9), "oua"), 1.16, .8)
    add(x, splash(r, 8, 1.8, .8, 1.2, 1.2), 1.70, 2.0); add(x, _thunk(r, .5, .8 * f), 1.70, 1.5); add(x, quake(r, 1.0, 1.0 * f), 1.70, 1.0)
    e = env([(0, 0), (.1, 1), (.9, .7), (1.5, 0)], 1.5); add(x, big_water(r, 1.5, e, 260, 1900, 110), 1.72, 1.3)                                                                          # and the wave runs away
    for k in range(5): add(x, small(r, [(0, .4, "w" + "oaueo"[k], (1.3, 1.7, 1.1), 1)], 330 * (1, 1.2, .85, 1.1, .95)[k]), 2.15 + .09 * k, .25)
    for k in range(4): add(x, plop(r, (330, 410, 300, 360)[k], .1, 1.7), 2.95 + .1 * k, .45)
    add(x, _pop(r, .6 * f), 3.42, 1.8); add(x, whistle([(0, 420 * f), (.38, 1500 * f)], .4, .05, .01, r) * env([(0, 0), (.04, 1), (.4, 0)], .4), 3.44, .5); add(x, rubber(r, 150 * f, .2, .1, .07, .4), 3.84, .8)      # back on his seat
    e = env([(0, 0), (.15, 1), (.95, .8), (1.15, 0)], 1.15); add(x, big_water(r, 1.15, e, 350, 1500, 100), 3.85, .45); add(x, gurgle(r, 1.1, 210 * f, 460 * f, 12), 3.85, .7)                      # Riptide fills it up
    add(x, yell(r, .45, 185 * f, (1.0, 1.3, 1.1), "aea"), 4.15, .5)                                           # next!
    return x


@fx("dunk_bag", DUNK, "The handbag jumps out of the tank, dripping.", 3, -21.5, 1, 1500, 4, real=((.8, 1.8), (250, 2300), (.4, 1.0), (.04, 1.5), "a dolphin with a clasp"), note="On frame 1 of Dunk_Bag, it's on its way after 0.70 s. Then bag_flies", hits=(.7,))
def _(r, i):
    x = np.zeros(secs(1.5))
    f = (1, 1.1, .92)[i]
    add(x, gurgle(r, .6, 180 * f, 420 * f, 12), .02, .8); add(x, _pop(r, .7 * f), .70, 1.7); add(x, splash(r, 2.4, .8, .95), .70, 1.2); add(x, whoosh(r, .4, 300 * f, 1500 * f, .12, 1.2, -.8), .71, 1.1); add(x, stuff(r, .15, 5, f), .72, .5)
    for k in range(4): add(x, plop(r, r.uniform(400, 800), .07, 1.7), 1.0 + .09 * k, .4)
    return x


@fx("dunk_wet", DUNK, "A surfer lands on his backside and shakes himself like a wet dog. That was not the deal.", 6, -25.5, 3, 150, 7, often=True, real=((1.0, 2.0), (300, 2300), (.02, 1.2), (.04, 1.7), "a wet customer"), note="On frame 1 of Surfer_Dunked, he shakes himself from frame 25")
def _(r, i):
    x = np.zeros(secs(1.7))
    f = 2 ** ((i * 5 % 6) / 6 - .4)
    add(x, splash(r, 1.4, .6, .9 * f ** .7), 0, .9); add(x, small(r, [(0, .4, "w" + ("oa", "ao", "ue")[i % 3], (1.3, 1.7, 1.0), 1)], 320 * f), .05, .8); add(x, _thunk(r, .15, 1.6 * f), .55, .8)
    for k in range(8): v = np.sin(np.pi * (k + .7) / 8.4); add(x, _flap(r, 1.5, .035), .82 + .072 * k, .8 * v); add(x, bp(foam(r, secs(.06), 260), 800, 3000) * np.sin(np.pi * tline(.06) / .06), .82 + .072 * k, .6 * v)
    return x


@fx("dunk_knocked", DUNK, "The Dunk Tank is knocked out. The ring loses its air, and down he goes. HIM 1.", 1, -16, 1, 0, 0, prio="high", real=((2.4, 4.2), (200, 2300), (.02, 2.4), (.05, 3.7), "the moment the whole fair has waited for"), note="On frame 1 of Dunk_KnockedOut, 3 s")
def _(r, i):
    x = np.zeros(secs(3.5))
    add(x, _thunk(r, .4, .9), 0, 1.4); add(x, raspberry(r, 1.3, [(0, 420), (.6, 300), (1.3, 150)], .07) * env([(0, 1), (1.3, .3)], 1.3), .10, .6)
    add(x, yell(r, 1.1, 210, (1.0, 1.3, 1.7, 1.2), "ouao"), .45, .8); add(x, plop(r, 120, .3, .5), 1.55, 2.0); add(x, splash(r, 4, 1.2, .8), 1.55, 1.1)
    for k in range(7): add(x, plop(r, r.uniform(240, 420), .11, 1.9), 1.85 + .13 * k, .7 * .9 ** k)
    add(x, ratchet(r, .15, 4, 1500), 2.60, .9); add(x, modes([1320, 2640, 3560], [.6, .35, .15], [1, .5, .2], .8, .0002), 2.78, .6)                                                                  # HIM: 1. ding
    return x


# ================================================================ Wacky Walter: Gusto and Big Phony

def flutter(r, d, rate, v=1.0):
    """Thirty-eight metres of nylon in the wind."""
    x = np.zeros(secs(d + .3))
    n = int(d * rate)
    for k in range(n): add(x, _flap(r, (.45, .6, .5)[k % 3], .11), k / rate + r.uniform(0, .02), v * r.uniform(.6, 1))
    return x


@fx("walter_loop", WALTER, "Wacky Walter dances. Everything must go! Nobody can look away.", 1, -26, 1, loop=True, prio="high", note="In 3D on the closest one, up to 80 m. 4 s like Walter_Idle: he folds up at 2.05 s and shoots up again")
def _(r, i):
    d = 4.0
    x = np.zeros(secs(d))
    y = dryer(r, d + .5, [(0, .62), (d + .5, .62)]); m = secs(.5); y[:m] = y[:m] * np.linspace(0, 1, m) ** .5 + y[secs(d):secs(d) + m] * np.linspace(1, 0, m) ** .5
    x += .55 * y[:secs(d)]
    for k in range(26):
        at = d / 26 * k
        if 2.05 < at < 2.6: continue
        add_wrapped(x, _flap(r, (.45, .6, .5)[k % 3], .11), at + r.uniform(0, .02), .8 * r.uniform(.6, 1))
    add_wrapped(x, _flap(r, .35, .3), 2.05, 1.1); add_wrapped(x, rubber(r, 120, .3, .05, .1, .3), 2.12, .5); add_wrapped(x, whoosh(r, .4, 200, 900, .8, 1.2, -.9), 2.40, .8); add_wrapped(x, _flap(r, .5, .12), 2.78, 1.6)      # fwump!
    add_wrapped(x, ham(r, [(0, "@"), (.12, "a"), (.3, "i")], [(0, 190), (.12, 270), (.3, 230)], .32), 3.1, .30)                                                                                     # hi!
    return x


@fx("walter_slaps", WALTER, "Wacky Walter winds up, takes a very deep breath, and slaps a whole crowd into the sea.", 3, -16, 1, 0, 2, prio="high", real=((3.4, 5.4), (180, 2100), (1.2, 1.8), (.08, 4.6), "a flag as big as a house with a grudge"), note="On frame 1 of Walter_Attack. The hand hits the ground on frame 44 and sweeps until 50", hits=(1.43,))
def _(r, i):
    x = np.zeros(secs(4.6))
    f = (1, 1.3, .78)[i]; late = (0, .12, -.10)[i]
    add(x, creak(r, .9, [(0, 24), (.9, 75)], (260, 570, 1120)), .05, .5); add(x, svf(white(r, secs(1.05)), glide([(0, 300), (1.05, 1100)], 1.05), 1.5)[1] * env([(0, .1), (1.0, 1), (1.05, 0)], 1.05), .05, .45)
    add(x, yell(r, .5, 175 * f, (1.0, 1.2, 1.6), ("aea", "oua", "eia")[i]), .60 + late, (.6, .9, .4)[i]); add(x, whoosh(r, .5, 160 * f, 1100 * f, .92, 1.2, -.9), .95, 2.0)
    add(x, bp(white(r, secs(.25)), 260, 2300, 1) * np.exp(-tline(.25) / .03), 1.43, 3.2); add(x, _flap(r, .4, .12), 1.43, 2.2); add(x, _thunk(r, .4, .95 * f), 1.43, 1.6); add(x, quake(r, .7, 1.1 * f), 1.43, .9)
    for k in range(6): add(x, bp(white(r, secs(.09)), 260, 1700, 1) * np.exp(-tline(.09) / .015), 1.47 + .035 * k, 1.1)                                                                        # one after the other
    add(x, whoosh(r, .6, 300, 1600, .15, 1.2, -.8), 1.48, 1.5)
    for k in range(7): add(x, small(r, [(0, .8, "w" + "aoieuao"[k], (1.3, 1.8, 1.0), 1)], 330 * f * r.uniform(.8, 1.3)), 1.52 + .035 * k, .28)
    for k in range(4): add(x, splash(r, 1.8, .6, .7), 2.55 + .13 * k, .35)                                    # far out
    add(x, flutter(r, 1.4, 7, .8), 2.2, .9); add(x, yell(r, .4, 185 * f, (1.0, 1.3, 1.1), "aio"), 3.0, .45)
    return x * env([(0, 1), (3.9, 1), (4.6, 0)], 4.6)


@fx("walter_bag", WALTER, "Wacky Walter throws the handbag from thirty-seven metres up. Free delivery!", 2, -20.5, 1, 1500, 3, prio="high", real=((1.4, 2.6), (200, 2100), (.7, 1.3), (.05, 2.2), "a trebuchet in a plaid jacket"), note="On frame 1 of Walter_Throw, he lets go on frame 31. Then bag_flies", hits=(1.0,))
def _(r, i):
    x = np.zeros(secs(2.2))
    f = (1, 1.12)[i]
    add(x, creak(r, .65, [(0, 28), (.65, 70)], (260, 570, 1120)), .02, .5); add(x, flutter(r, .5, 6), .05, .7); add(x, whoosh(r, .5, 170 * f, 1300 * f, .9, 1.2, -.9), .58, 1.7); add(x, yell(r, .4, 185 * f, (1.0, 1.5, 1.2), "eia"), .75, .8)
    add(x, _flap(r, .45, .12), 1.0, 2.2); add(x, _pop(r, .9 * f), 1.0, 1.1); add(x, stuff(r, .15, 5, f), 1.01, .5); add(x, flutter(r, .8, 7, .7), 1.3, .8)
    return x


@fx("walter_look", WALTER, "A surfer looks up. And up. And starts to dance like him.", 6, -26.5, 2, 250, 7, often=True, real=((.6, 1.5), (300, 2300), (.05, 1.1), (.04, 1.3), "a man in front of a car dealer"), note="On frame 1 of Surfer_Look, for a few of them")
def _(r, i):
    x = np.zeros(secs(1.3))
    f = 2 ** ((i * 5 % 6) / 9 - .25)
    add(x, small(r, [(0, (.7, .55, .85, .6, .75, .65)[i], ("ouo", "aoa", "uou")[i % 3], (1.0, 1.4, 1.65), 1)], 280 * f), .02, .9)
    for k in range(4): add(x, _flap(r, 1.4, .05), .62 + .11 * k, .5)
    return x


@fx("walter_knocked", WALTER, "Wacky Walter is knocked out. Thirty-eight metres of him come down, one after the other.", 1, -16, 1, 0, 0, prio="high", real=((2.4, 4.2), (150, 2100), (.02, 2.2), (.05, 3.7), "a bouncy castle at the end of the day"), note="On frame 1 of Walter_KnockedOut")
def _(r, i):
    x = np.zeros(secs(3.4))
    add(x, _thunk(r, .4, .85), 0, 1.4); add(x, dryer(r, 1.9, [(0, .9), (.5, .6), (1.9, .05)]) * env([(0, 1), (1.9, 0)], 1.9), .02, .9)
    add(x, yell(r, 1.6, 230, (1.2, 1.0, .7, .45), "aeou"), .25, .8)                                          # deeper and deeper
    for k in range(5): add(x, _flap(r, .4, .3), .75 + .32 * k, 1.3 * .93 ** k); add(x, rubber(r, 100, .25, .05, .09, .2), .80 + .32 * k, .6)
    add(x, gusto(r, [(0, "a"), (.6, "u")], [(0, 140), (.6, 65)], .62), 2.3, .6)
    return x


# ================================================================ Bug Zapper: Livewire and Big Phony

def heart(r, f=1.0):
    """The lamp has one. It goes hmm-hmm."""
    x = np.zeros(secs(.6))
    for at, v in ((0, 1), (.17, .7)): t = tline(.32); add(x, (np.sin(TAU * 98 * f * t) + .5 * np.sin(TAU * 196 * f * t) + .35 * np.sin(TAU * 392 * f * t)) * np.sin(np.pi * t / .32) ** 1.3, at, v)
    return x


@fx("zapper_loop", ZAPPER, "The Bug Zapper: a violet light with a heartbeat. Ooh, pretty.", 1, -27, 1, loop=True, prio="high", note="In 3D on the lamp, up to 80 m. 4 s like BugZapper_Idle. It should sound like something you want to go to")
def _(r, i):
    d = 4.0
    t = tline(d)
    x = np.zeros(secs(d))
    for k in range(4): add_wrapped(x, heart(r), 1.0 * k, 1.0)
    x += .10 * np.sin(TAU * 98 * t) + .06 * np.sin(TAU * 294 * t) * (.6 + .4 * np.sin(TAU * t))
    for k, m in enumerate((86, 91, 88, 93, 91, 95, 88, 90)): add_wrapped(x, vibes(m, 1.4), .5 * k + .25, .22)  # it glitters
    for k in range(5): l = .06; add_wrapped(x, arc(r, l, 120, 1700) * np.sin(np.pi * tline(l) / l), .8 * k + r.uniform(0, .4), .30)
    return x


@fx("zapper_lured", ZAPPER, "A surfer has seen the light. Ooooh.", 7, -26.5, 2, 250, 7, often=True, real=((.6, 1.5), (300, 2100), (.05, 1.1), (.04, 1.3), "a child outside a toy shop"), note="On frame 1 of Surfer_LightWalk, for a few of them")
def _(r, i):
    f = 2 ** ((i * 3 % 7) / 9 - .35)
    d = (.9, .75, 1.05, .8, .95, .7, 1.0)[i]
    x = np.zeros(secs(d + .2))
    add(x, small(r, [(0, d, ("uou", "ouo", "uo", "oau")[i % 4], (1.0, 1.35, 1.2), 1)], 280 * f, 1.25, 0, 2700), 0, .9)
    for k in range(2): add(x, vibes((88, 91, 95, 86)[(k + i) % 4], .5), .25 + .2 * k, .22)
    return x


@fx("zapper_attack", ZAPPER, "Big Phony can't resist. He reaches out, he touches the lamp. BZZZZT. For everybody.", 2, -15.5, 1, 0, 2, prio="high", real=((4.4, 5.8), (200, 2700), (.9, 2.4), (.1, 4.8), "a moth the size of a church"), note="On frame 1 of BugZapper_Attack, the whole 5.5 s in one file. He touches it on frame 33, the zap is from 36 to 78", hits=(1.17,))
def _(r, i):
    x = np.zeros(secs(5.4))
    f = (1, 1.12)[i]
    at, gap = 0.0, .36
    while at < 1.0: add(x, heart(r, f)[:secs(.35)] * np.linspace(1, 0, secs(.35)), at, .8); at += gap; gap *= .80
    add(x, yell(r, .75, 165 * f, (1.0, 1.25, 1.6), "ouo"), .28, .6); add(x, livewire(r, [(0, "@"), (.2, "o")], [(0, 420 * f), (.2, 560 * f)], .22), .55, .4)
    add(x, vibes(91, .6), 1.07, .8)                                # tip
    add(x, bp(white(r, secs(.12)), 350, 3000, 1) * np.exp(-tline(.12) / .012), 1.17, 3.0); add(x, quake(r, .9, 1.1 * f), 1.17, 1.0)
    d = 1.4; e = env([(0, 1), (1.2, .8), (d, 0)], d)
    add(x, arc(r, d, 98 * f, 1900) * e, 1.18, 1.5); t = tline(d); add(x, np.tanh(2 * np.sin(phase(98 * f * (1 + .02 * np.sign(np.sin(TAU * 27 * t)))))) * (.6 + .4 * np.sign(np.sin(TAU * 27 * t))) * e, 1.18, .35)
    y = yell(r, d, 230 * f, (1.0, 1.5, 1.3, 1.6, 1.1), "eaeao"); add(x, y * (.45 + .55 * (np.sin(TAU * 21 * np.arange(len(y)) / SR) > 0)), 1.18, .8)                                        # aAaAaAa
    for k in range(4): add(x, bp(white(r, secs(.05)), 500, 2500, 1) * np.exp(-tline(.05) / .006), 1.55 + .22 * k, 1.8)      # Livewire helps with the swatter
    add(x, svf(white(r, secs(1.1)), 1500, 1.4)[1] * env([(0, 0), (.05, 1), (1.1, 0)], 1.1), 2.62, .35)         # smoke
    add(x, yell(r, .5, 160 * f, (1.0, .9, .7), "ouo"), 3.0, .5)
    for k in range(6): add(x, livewire(r, [(0, "@"), (.09, "i")], [(0, 430 * f), (.03, 560 * f), (.1, 420 * f)], .10), 3.45 + .125 * k, .35)
    add(x, yell(r, .6, 165 * f, (1.0, 1.3, 1.5), "uou"), 4.52, .55); add(x, heart(r, f), 4.40, .5)            # ooh. pretty
    return x


@fx("zapper_bag", ZAPPER, "The lid flips open, and the handbag shoots out of the lamp, glowing.", 3, -21.5, 1, 1500, 4, real=((.7, 1.8), (250, 2700), (.2, .8), (.04, 1.5), "a toaster with a handbag in it"), note="On frame 1 of BugZapper_BagThrow, it's off on frame 14. Then bag_flies", hits=(.43,))
def _(r, i):
    x = np.zeros(secs(1.4))
    f = (1, 1.22, .84)[i]
    add(x, creak(r, .3, [(0, 40), (.3, 80)], (380, 820, 1600)), .02, .5); add(x, modes(np.array([310, 590, 960]) * f, [.08, .05, .03], [1, .7, .4], .14, .0008), .43, 1.6); add(x, boing(r, 170 * f, .45, 11, .4), .43, 1.0); add(x, arc(r, .3, 120 * f, 1900) * env([(0, 1), (.3, 0)], .3), .44, .6); add(x, whoosh(r, .5, 260 * f, 1600 * f, .12, 1.2, -.8), .44, 1.2)
    add(x, clasp(f), .47, .6)
    return x


@fx("zapper_knocked", ZAPPER, "The Bug Zapper is knocked out. The light flickers and goes out. His second opera death today.", 1, -16, 1, 0, 0, prio="high", real=((2.0, 4.0), (200, 2500), (.02, 1.6), (.05, 3.5), "a theatre with a blown fuse"), note="On frame 1 of BugZapper_KnockedOut, the sign falls on frame 28")
def _(r, i):
    x = np.zeros(secs(3.1))
    add(x, _thunk(r, .4, .9), 0, 2.2)
    for k, at in enumerate((.05, .16, .34, .42, .66)): add(x, arc(r, .07, 100, 1900), at, .9 * .85 ** k); add(x, heart(r, 1 - .08 * k)[:secs(.2)] * np.linspace(1, 0, secs(.2)), at, .5)
    add(x, yell(r, 1.4, 200, (1.0, 1.7, 1.5, 1.8, .7), "aoaoa"), .55, .9)
    add(x, modes([330, 610, 1040, 1700], [.12, .09, .06, .04], [1, .8, .5, .3], .2, .0008), .90, 1.4); add(x, _thunk(r, .4, .8), 1.95, .9); add(x, _flap(r, .7, .12), 2.15, .7)
    add(x, vibes(86, .8), 2.45, .35)
    return x


# ================================================================ Free Samples: Brain Freeze and Big Phony

@fx("samples_attack", SAMPLES, "Free samples! Everybody has a lick. The penguin pulls the cord without looking up, and there they hang by their tongues.", 2, -16.5, 1, 0, 2, prio="high", real=((5.6, 7.2), (250, 2700), (.9, 1.6), (.1, 6.4), "an ice cream parlour with small print"), note="On frame 1 of FreeSamples_Attack, the whole 6.8 s in one file. They're frozen on frame 36, the ice lets go on frame 186", hits=(1.17,))
def _(r, i):
    x = np.zeros(secs(6.9))
    f = (1, 1.12)[i]
    add(x, modes([1320 * f, 2640 * f], [.25, .1], [1, .4], .4, .0002), 0, 1.0); add(x, yell(r, .8, 180 * f, (1.0, 1.3, 1.1, 1.5), "ieao"), .02, 1.0)                                       # come, come, it's free!
    for k in range(9): add(x, plop(r, r.uniform(420, 700), .07, .6), .38 + .07 * k, .5); add(x, squeak(r, [(0, 520), (.05, 760)], .06, .3, 1400), .40 + .07 * k, .22)                      # lick, lick, lick
    add(x, ratchet(r, .10, 4, 1500), 1.0, .8); add(x, modes([1175, 2350], [.2, .1], [1, .4], .3, .0002), 1.05, .5)      # the cord
    add(x, crunch(r, .5, env([(0, 200), (.08, 2300), (.5, 100)], .5), 700, 3300), 1.13, 1.3); add(x, bp(white(r, secs(.1)), 500, 2900, 1) * np.exp(-tline(.1) / .012), 1.17, 2.2); add(x, _thunk(r, .3, 1.2 * f), 1.17, 1.4); add(x, glitter(r, .8, 12, 2700), 1.2, 1.0); add(x, modes([523 * f, 1160 * f, 1930 * f], [.3, .2, .1], [1, .6, .3], .5, .0006), 1.17, 1.0)
    add(x, _flap(r, .8, .12), 1.24, 1.2)                           # the small print rolls down
    for k in range(4): add(x, lp(small(r, [(0, .5, "u@" if k % 2 else "@u", (1.1, 1.5, 1.3), 1)], 300 * (1, 1.2, .85, 1.1)[k]), 1100), 1.5 + .1 * k, .45)      # mmmh? MMMH!
    for k in range(9): add(x, yell(r, .14, 200 * f * (1, 1.12, .95)[k % 3], (1.0, 1.35, 1.1), "@i@" if k % 2 else "@e@"), 2.52 + .30 * k * (1 - .012 * k), .40)                               # it tickles, hihihi
    for k in range(3): add(x, creak(r, .5, [(0, 45), (.25, 85), (.5, 50)], (430, 920, 1750)), 2.9 + .95 * k, .4); add(x, lp(small(r, [(0, .45, "uu", (1.2, 1.5, 1.1), 1)], 290), 1000), 3.0 + .95 * k, .4)      # they pull
    add(x, shards(r, .7, 22, 900, 3300, .10, .15), 6.17, 1.0); add(x, bp(white(r, secs(.06)), 500, 2700, 1) * np.exp(-tline(.06) / .01), 6.17, 1.6)
    for k in range(5): add(x, rubber(r, 330 * (1, 1.12, .9, 1.2, 1.05)[k], .12, .2, .04, .5), 6.20 + .055 * k, .8)      # thwip, thwip, thwip
    return x


@fx("samples_lick", SAMPLES, "A surfer has a free lick. Mmh!", 6, -27, 2, 180, 7, often=True, real=((.4, 1.1), (300, 2300), (.05, .8), (.03, .9), "a happy customer, still"), note="With Surfer_Lick, for a few of them")
def _(r, i):
    x = np.zeros(secs(.95))
    f = 2 ** ((i * 5 % 6) / 5 - .45)
    t = tline(.24); add(x, bp(foam(r, len(t), 200), 500 * f, 2100 * f) * np.sin(np.pi * t / .24), .0, .8); add(x, np.sin(phase(glide([(0, 330 * f), (.24, 620 * f)], .24) * (1 + .1 * np.sin(TAU * 40 * t)))) * np.sin(np.pi * t / .24), 0, .5)
    add(x, small(r, [(0, .4, "mm", (1.0, 1.35, 1.1), 1)], 300 * f, 1.25, 0, 1500), .34, .9)
    return x


@fx("samples_stuck", SAMPLES, "A surfer hangs by his tongue. Hepp! Hepp me!", 7, -25.5, 3, 250, 7, often=True, real=((.6, 1.5), (250, 1900), (.02, 1.1), (.03, 1.3), "a visit to the dentist, in winter"), note="With Surfer_LickStuck, now and then. When it comes off use samples_free")
def _(r, i):
    x = np.zeros(secs(1.3))
    f = 2 ** ((i * 3 % 7) / 9 - .35)
    y = small(r, ([(0, .3, "@e", (1.2, 1.5), 1), (.36, .35, "@e", (1.3, 1.6), 1)], [(0, .6, "ueu", (1.1, 1.6, 1.2), 1)], [(.17 * k, .13, "@u", (1.2, 1.5), 1) for k in range(4)], [(0, .5, "@a", (1.2, 1.7, 1.3), 1), (.58, .16, "@e", (1.2, 1.0), .7)])[i % 4], 300 * f, 1.25, .1, 1500)
    add(x, y, .02, 1.0); add(x, creak(r, .3, [(0, 55), (.15, 95), (.3, 60)], (480, 1020, 1900)), .10, .45)
    for k in range(4): add(x, bp(white(r, secs(.04)), 350, 1700, 1) * np.exp(-tline(.04) / .006), .62 + .085 * k, .5)      # his feet run on the spot
    return x


@fx("samples_free", SAMPLES, "Thwip! The tongue is back. It has a new length.", 6, -25, 4, 60, 8, often=True, real=((.2, .8), (300, 2500), (0, .2), (.03, .6), "a tape measure with taste buds"), note="On frame 1 of Surfer_LickFree")
def _(r, i):
    x = np.zeros(secs(.65))
    f = 2 ** ((i * 5 % 6) / 5 - .45)
    add(x, _pop(r, 1.2 * f), 0, 1.2); add(x, rubber(r, 310 * f, .2, .25, .06, .5), .01, 1.4); add(x, small(r, [(0, .26, "@a", (1.4, 1.1), 1)], 320 * f), .12, .8)
    return x


@fx("samples_bag", SAMPLES, "The freezer door swings open, and the drawer kicks a frozen handbag out.", 3, -21.5, 1, 1500, 4, real=((.8, 1.9), (250, 2700), (.3, .8), (.04, 1.6), "a vending machine in a bad mood"), note="On frame 1 of FreeSamples_BagThrow, it's off on frame 16. For FreeSamples_BagReady nothing. Then bag_flies", hits=(.5,))
def _(r, i):
    x = np.zeros(secs(1.6))
    f = (1, 1.1, .92)[i]
    add(x, ratchet(r, .35, 9, 1300 * f), .05, .6); add(x, modes(np.array([280, 530, 910]) * f, [.08, .05, .03], [1, .7, .4], .14, .0008), .50, 1.8); add(x, rubber(r, 170 * f, .2, .1, .07, .4), .50, 1.1); add(x, whoosh(r, .4, 260 * f, 1500 * f, .12, 1.2, -.8), .51, 1.2); add(x, glitter(r, .35, 6, 2700), .52, .7); add(x, stuff(r, .12, 4, f), .52, .4)
    add(x, modes(np.array([170, 320, 580]) * f, [.10, .07, .05], [1, .7, .4], .18, .0015), 1.12, 1.3)         # the door
    return x


@fx("samples_knocked", SAMPLES, "Free Samples is knocked out. The wig melts, he faints with a hand on his forehead. Sold out.", 1, -16, 1, 0, 0, prio="high", real=((2.2, 4.2), (200, 2300), (.02, 1.8), (.05, 3.6), "an opera singer in a heatwave"), note="On frame 1 of FreeSamples_KnockedOut, the sign falls on frame 28")
def _(r, i):
    x = np.zeros(secs(3.3))
    add(x, _thunk(r, .4, .9), 0, 2.2); add(x, yell(r, 1.5, 205, (1.0, 1.6, 1.4, 1.1, .6), "oaoau"), .20, .9)
    for k in range(6): add(x, plop(r, r.uniform(150, 280), .14, .5), .55 + .22 * k, .8 * .93 ** k)            # the wig
    add(x, modes([330, 610, 1040, 1700], [.12, .09, .06, .04], [1, .8, .5, .3], .2, .0008), .90, 1.4); add(x, ouch_cold(r, .5, .7), 1.35, .5); add(x, _thunk(r, .4, .75), 1.95, .9); add(x, _flap(r, .7, .12), 2.15, .6)
    add(x, vibes(74, .6), 2.45, .4); add(x, vibes(70, .8), 2.60, .4)
    return x
