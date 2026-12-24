"""Lord Thermidor: a lobster of rank on a silver trolley with one bad wheel. Everything around him is tableware.
His clips run at 30 frames a second. Warnings and hits are separate files, because a tower can stop him in between."""
from effects import *
from effects import _thunk, _flap
from bosses import giant, quake
from racing import creak
from towers2 import ham
from weapons import rubber

LORD = "Boss: lord thermidor"


def silver(r, f=1.0, d=.9, v=1.0, ring=1.0):
    """A silver lid or a tray: thin, wide and proud of it."""
    q = np.array([620, 1015, 1490, 2230, 3080]) * f
    return modes(q, np.array([.60, .46, .34, .2, .11]) * ring, [1, .75, .5, .28, .12], d, .0005) * v


def cutlery(r, d, count, early=.3, lo=1300, hi=3600):
    """Forks and spoons that fall on each other. Heavy hotel silver, so it clinks and doesn't hiss."""
    x = np.zeros(secs(d))
    for _ in range(count):
        at = min(r.exponential(early * d), d * .75)
        f = lo * (hi / lo) ** r.random()
        add(x, modes(f * np.array([1, 1.63, 2.41]), .07 * (1800 / f) ** .5 * np.array([1.4, .8, .4]), [1, .4, .15], .22, .0002), at, r.uniform(.25, 1) * np.exp(-at / (d * .7)))
    return x


def desk_bell(r, f=1.0, v=1.0):
    """Ring for service."""
    q = 1180 * f
    x = modes([q, q * 1.003, q * 2.41, q * 3.9], [1.0, .9, .4, .16], [1, .6, .28, .10], 1.1, .0003)
    return (x + .35 * modes([q * .5], [.05], [1], 1.1, .0006)) * v


def shell(r, f=1.0, v=1.0):
    """A claw as big as a bathtub closes: two hollow shells, clack."""
    x = np.zeros(secs(.42))
    for at, a, k in ((0, 1, 1), (.017, .55, 1.23)):
        add(x, modes(np.array([265, 470, 760, 1240, 1900]) * f * k, [.17, .14, .11, .08, .05], [.7, 1, .9, .7, .45], .4, .0005), at, a)
    x += .5 * bp(white(r, len(x)), 500 * f, 2400 * f, 1) * np.exp(-tline(.42) / .007)
    return verb(x, room(rng("dining room"), .28, 2600, 6), .16)[:len(x)] * v


def my_lord(r, vowels, pitch, d, amps=None, v=1.0):
    """He has eaten well since 1987. The nose is held high, so most of it comes out there."""
    x = ham(r, vowels, pitch, d, amps, .5)
    return peak_eq(x + .5 * svf(x, 980, 3)[1], 300, 3, 1.0) * v


def wheel(r, d, points, v=1.0):
    """The front left wheel. It has been squeaking for years and nobody dares to mention it."""
    x = squeak(r, points, d, .06, 1350)
    return x * (.75 + .25 * np.sin(TAU * 11 * tline(d))) * v


def rolling(r, d, speed=1.0):
    n = secs(d)
    x = 1.3 * lp(pink(r, n, -1.0), 420 * speed) + .35 * bp(white(r, n), 300, 1100, 1)
    return x * (.75 + .25 * np.sin(phase(np.full(n, 6.2 * speed))))


@fx("thermidor_entrance", LORD, "An orchestra tunes, the silver lid rises, and there he is. He puts in his monocle and rings for you.", 1, -14, 1, 0, 0, prio="high",
    real=((3.8, 5.2), (200, 2000), (.7, 3.6), (.1, 4.2), "a very expensive restaurant"), note="On frame 1 of Entrance, the lid lifts on frame 24 and lands on 54, the monocle sits on 58, he rings on 93, 97 and 101. The boss layer of the music opens on the next bar", hits=(1.77,))
def _(r, i):
    d = 4.7
    x = np.zeros(secs(d))
    for k, (m, a) in enumerate(((57, 1), (64, .8), (69, .7), (76, .35))):              # an a, more or less
        f = float(hz(m)); t = tline(1.55); bend = f * (1 + (.022, -.018, .014, -.02)[k] * np.exp(-t / .45))
        s = sum(np.sin(j * phase(bend) + j * k) / j ** 1.15 for j in range(1, 9))
        add(x, lp(s, 2100, 1) * env([(0, 0), (.25 + .12 * k, 1), (1.2, .9), (1.55, 0)], 1.55), 0, .20 * a)
    for at in (.07, .15, .40, .50, .60, .68): add(x, silver(r, r.uniform(.9, 1.05), .3, 1, .25), at, .30)      # something in there is impatient
    add(x, whoosh(r, .75, 250, 1500, .35, 1.2, -.8), .74, 1.1); add(x, silver(r, .62, 1.4, 1, 1.5), .77, 1.5)       # the lid
    c = 1.05
    for k, m in enumerate((57, 64, 69, 73)): add(x, chord((m - 12, m - 5, m), .9, .4, .01, .4, .5, 1.6, .8), c + .02 * k, .16)
    add(x, my_lord(r, [(0, "a"), (.25, "a"), (.6, "o")], [(0, 118), (.2, 176), (.6, 104)], .66, [(0, 0), (.08, 1), (.5, .8), (.66, 0)]), 1.02, .9)      # aaah
    add(x, _thunk(r, .4, .95), 1.77, 1.0); add(x, silver(r, .8, 1.0), 1.77, 1.1); add(x, cutlery(r, .6, 9), 1.79, 1.6)
    add(x, modes([2150, 3300], [.12, .06], [1, .4], .2, .0001), 1.90, .30)                                      # the monocle: ting
    add(x, my_lord(r, [(0, "m"), (.16, "m"), (.34, "@")], [(0, 128), (.14, 168), (.34, 112)], .38), 2.28, .7)      # hm. you.
    for k, at in enumerate((3.07, 3.20, 3.33)): add(x, desk_bell(r, 1.0), at, (.55, .5, .75)[k])
    return x


@fx("thermidor_roll_loop", LORD, "He rolls along: a trolley full of silver and one wheel that squeaks.", 1, -26, 1, loop=True, prio="high", note="In 3D on him while he drives, up to 90 m. 4.8 s, three turns of the wheels")
def _(r, i):
    d = 4.8
    x = loop_filter(loop_of(lambda q: rolling(r, q), d, .5), lambda y: hp(y, 75, 3)) * .50
    for k in range(6):                                             # twice per turn, up and down
        add_wrapped(x, wheel(r, .30, [(0, 640), (.15, 910), (.30, 720)]), .8 * k + .10, .55); add_wrapped(x, wheel(r, .20, [(0, 760), (.20, 560)]), .8 * k + .47, .34)
    for k in range(13): add_wrapped(x, silver(r, r.uniform(1.0, 1.5), .3, 1, .18), d * k / 13 + r.uniform(0, .2), r.uniform(.25, .65))
    for k in range(3): add_wrapped(x, _thunk(r, .25, 1.4), 1.6 * k + .02, .5)
    return x


@fx("thermidor_slide", LORD, "The trolley goes sideways, and so does the silver. He doesn't look at it.", 3, -18, 1, 400, 4, prio="high",
    real=((1.1, 1.9), (350, 2200), (.02, .7), (.1, 1.6), "a tea trolley on a ship in a storm"), note="When he starts to roll: a bump, a leaning deck, water or wind")
def _(r, i):
    d = 1.6
    f = (1, 1.12, .9)[i]
    x = np.zeros(secs(d))
    add(x, _thunk(r, .3, 1.2 * f), 0, .8)
    add(x, wheel(r, 1.15, ([(0, 520), (.18, 980), (.6, 860), (1.15, 610)], [(0, 700), (.12, 1080), (.4, 900), (.7, 1010), (1.15, 640)], [(0, 480), (.35, 900), (1.15, 700)])[i]), .02, .85)
    add(x, rolling(r, 1.5, 1.7) * env([(0, .2), (.2, 1), (.9, .7), (1.5, 0)], 1.5), 0, .9)
    add(x, cutlery(r, 1.2, 15, .4), .10, 1.2)
    add(x, my_lord(r, [(0, "m"), (.4, "m")], [(0, 120 * f), (.2, 134 * f), (.4, 110 * f)], .42), .55, .30)      # as if nothing were happening
    return x


@fx("thermidor_clack", LORD, "A warning: the big claw goes up and clacks. Twice, then it snaps.", 4, -21, 2, 120, 3, prio="high", real=((.15, .6), (300, 1700), (0, .05), (.03, .4), "two halves of a barrel"), note="On frames 14 and 26 of Snip. The snap comes on 40")
def _(r, i):
    return shell(r, (1.12, 1.2, 1.05, 1.26)[i])


@fx("thermidor_snip", LORD, "SNAP. Ten metres in front of him nothing is in one piece.", 3, -15, 1, 200, 4, prio="high",
    real=((.6, 1.5), (110, 1500), (0, .09), (.06, 1.1), "a barn door made of shell"), note="On frame 40 of Snip")
def _(r, i):
    f = (1, .9, 1.1)[i]
    x = np.zeros(secs(1.25))
    add(x, shell(r, .62 * f), 0, 2.4); add(x, quake(r, .8, 1.15 * f), .004, 1.2)
    add(x, modes(np.array([150, 246, 390]) * f, [.3, .2, .12], [1, .6, .4], .6, .001), 0, .9)
    add(x, splash(r, 1.6, .8, .8), .03, .55); add(x, cutlery(r, .6, 6), .10, .8)
    return x


@fx("thermidor_pour", LORD, "A warning: he tips the gravy boat. Gluck, gluck, gluck.", 2, -20, 1, 0, 3, prio="high",
    real=((.9, 1.6), (150, 1500), (.1, 1.1), (.05, 1.4), "a big bottle that empties"), note="On frame 1 of Butter. It lands on frame 36")
def _(r, i):
    d = 1.3
    f = (1, 1.1)[i]
    x = np.zeros(secs(d))
    add(x, silver(r, 1.1, .4, 1, .4), .0, .40)
    add(x, my_lord(r, [(0, "o"), (.24, "o")], [(0, 150 * f), (.1, 190 * f), (.24, 130 * f)], .28), .06, .55)
    for k in range(6): add(x, plop(r, (210 + 34 * k) * f, .15, 1.7), .34 + .135 * k, .7 + .06 * k)
    add(x, lp(foam(r, secs(.8), 60), 700) * env([(0, 0), (.4, 1), (.8, .2)], .8), .42, .55)
    return x


@fx("thermidor_butter", LORD, "Ten metres of melted butter. Now everything slides, and so does he.", 2, -17, 1, 300, 4, prio="high",
    real=((.9, 1.8), (130, 1300), (0, .25), (.1, 1.5), "a bathtub of warm fat on a stone floor"), note="On frame 36 of Butter")
def _(r, i):
    f = (1, 1.3)[i]
    x = np.zeros(secs(1.5))
    if i: add(x, bubbles(r, 1.2, 240, .003, .009), .25, 1.5); add(x, plop(r, 420, .16, 2.0), .42, .9)
    e = env([(0, .4), (.06, 1), (.5, .45), (1.3, 0)], 1.3)
    add(x, lp(foam(r, secs(1.3), 60, .6, -1.0), 1100) * e, 0, 1.7); add(x, lp(white(r, secs(1.3)), 150) * e, 0, 3.0)
    for k, q in enumerate((130, 180, 230)): add(x, plop(r, q * f, .28, 1.5), .03 * k, 1.0)
    add(x, bubbles(r, 1.3, 260, .003, .011) * e, .06, 1.6)
    add(x, bp(foam(r, secs(1.1), 130), 1300, 3000) * env([(0, 0), (.2, 1), (1.1, 0)], 1.1), .15, .22)           # it sizzles a little
    return x


@fx("thermidor_bell", LORD, "He rings for service. Six waiters are already running.", 3, -20, 2, 80, 2, prio="high", real=((.5, 1.3), (700, 2200), (0, .05), (.08, 1.2), "the bell on a hotel desk"), note="On frames 12, 24 and 36 of Ring. Again, quieter and higher, when a waiter arrives")
def _(r, i):
    f = (1, 1.06, .95)[i]
    x = desk_bell(r, f); add(x, click(r, 900 * f), 0, .4)
    if i: add(x, desk_bell(r, f), (.07, .05)[i - 1], .35)
    return x


@fx("thermidor_bump", LORD, "The trolley runs into something and stays on its wheels.", 3, -19, 1, 300, 5, real=((.3, 1.2), (150, 1600), (0, .08), (.05, .9), "a trolley against a wall"))
def _(r, i):
    f = (1, 1.1, .92)[i]
    x = np.zeros(secs(1.0))
    add(x, _thunk(r, .4, f), 0, 1.2); add(x, silver(r, .85 * f, .5, 1, .35), .01, .55); add(x, cutlery(r, .7, 9, .35), .03, 1.5); add(x, silver(r, 1.3 * f, .4, 1, .25), .28, .5)
    return x


@fx("thermidor_tip", LORD, "The trolley tips over, and a tray of cutlery falls down the stairs. Now hit him.", 2, -14, 1, 500, 3, prio="high",
    real=((1.8, 3.2), (200, 2000), (.45, .75), (.1, 2.2), "a hotel kitchen, all of it"), note="On frame 1 of Tip, he is on his back on frame 18", hits=(.57,))
def _(r, i):
    d = 2.6
    f = (1, 1.08)[i]
    x = np.zeros(secs(d))
    add(x, _thunk(r, .3, 1.2), .0, .7); add(x, creak(r, .5, [(0, 30), (.5, 90)], (260, 610, 1180)), .04, .9)
    add(x, my_lord(r, [(0, "o"), (.3, "o"), (.46, "a")], [(0, 150 * f), (.4, 300 * f), (.48, 250 * f)], .5), .06, .8)
    b = .57
    add(x, quake(r, 1.0, 1.05), b, 1.7); add(x, shell(r, .55), b, 1.6); add(x, silver(r, .7, 1.2), b + .003, 1.6)
    add(x, cutlery(r, 1.8, 38, .34), b + .02, 2.8)
    for k in range(5): add(x, silver(r, 1.0 + .05 * k, .5, 1, .5), b + .30 + .17 * k, 1.0 * .8 ** k); add(x, _thunk(r, .2, 1.5), b + .30 + .17 * k, .4 * .8 ** k)      # stair by stair
    for k in range(9): add(x, silver(r, 1.55, .15, 1, .2), 2.0 + .3 * (1 - .84 ** k), .36 * .86 ** k)                                     # a plate that takes its time
    return x


@fx("thermidor_belly_loop", LORD, "On his back. Ten small legs row through the air, and he explains that this is quite normal.", 1, -23.5, 1, loop=True, prio="high", note="With Belly_Loop, 4.8 s. In 3D on him. His belly is open now")
def _(r, i):
    d = 4.8
    x = np.zeros(secs(d))
    for k in range(48): add_wrapped(x, modes(np.array([720, 1150, 1780]) * (1, 1.18, .9, 1.08)[k % 4], [.03, .022, .014], [1, .6, .3], .06, .0004), .1 * k + r.uniform(0, .018), r.uniform(.25, .55))
    for at, l, w, h in ((.15, .55, "oa", (1.0, 1.25, .9)), (.80, .28, "me", (1.1, 1.3, 1.0)), (1.15, .7, "oua", (1.05, 1.35, .85)), (2.45, .35, "am", (1.0, 1.1, .8)), (3.05, .30, "ue", (1.2, 1.45, 1.1)), (3.42, .75, "aoo", (1.1, 1.3, .75))):
        n = len(w); add_wrapped(x, my_lord(r, [(l * k / (n - 1), c) for k, c in enumerate(w)], [(l * k / 2, 128 * q) for k, q in enumerate(h)], l), at, .75)
    for at in (.0, 1.6, 3.2): add_wrapped(x, wheel(r, .34, [(0, 700), (.34, 520)]), at + .1, .16)      # one wheel still turns
    return x


@fx("thermidor_up", LORD, "He swings himself up again and straightens his bow tie. Nobody saw anything.", 2, -18, 1, 0, 3, real=((1.0, 1.9), (150, 1700), (.2, 1.0), (.05, 1.4), "a cupboard put back on its feet"), note="On frame 1 of Tip_Up")
def _(r, i):
    f = (1, 1.1)[i]
    x = np.zeros(secs(1.5))
    add(x, my_lord(r, [(0, "@"), (.35, "a"), (.5, "a")], [(0, 120 * f), (.4, 215 * f), (.5, 160 * f)], .52), .02, .9); add(x, creak(r, .45, [(0, 80), (.45, 30)], (260, 610, 1180)), .05, .9)
    add(x, whoosh(r, .45, 200, 900, .7, 1.1, -.9), .18, 1.0)
    add(x, _thunk(r, .4, .9), .62, 1.4); add(x, silver(r, .9, .7, 1, .6), .62, .6); add(x, cutlery(r, .5, 6), .64, .45)
    for k in range(2): add(x, _flap(r, 1.4, .06), .98 + .10 * k, .5)                 # the bow tie
    add(x, my_lord(r, [(0, "m"), (.2, "m")], [(0, 150 * f), (.2, 115 * f)], .22), 1.18, .5)
    return x


@fx("thermidor_attack", LORD, "He knocks on the tank with one claw. Politely at first.", 3, -16, 1, 600, 4, prio="high",
    real=((1.6, 2.6), (100, 1500), (1.0, 1.25), (.08, 1.4), "a lobster at the door"), note="On frame 1 of Attack, the hit is on frame 34. For the tank and for towers", hits=(1.10,))
def _(r, i):
    f = (1, 1.1, .92)[i]
    x = np.zeros(secs(2.1))
    for at in (.05, .22): add(x, shell(r, 1.45 * f), at, .55)                         # knock knock
    add(x, my_lord(r, [(0, "e"), (.18, "a"), (.5, "a")], [(0, 140 * f), (.25, 165 * f), (.5, 250 * f)], .54, [(0, .2), (.35, .8), (.54, 1)]), .52, .7)
    add(x, whoosh(r, .5, 180, 1100, .85, 1.2, -.9), .62, 1.3)
    add(x, shell(r, .6 * f), 1.10, 2.0); add(x, quake(r, .9, 1.05 * f), 1.10, 1.5); add(x, silver(r, .75, .8, 1, .7), 1.11, .35)
    add(x, cutlery(r, .6, 6), 1.2, .3)
    return x


@fx("thermidor_hit", LORD, "A shot hits his shell or the trolley. He takes only half of it.", 7, -25, 3, 90, 7, often=True, real=((.1, .5), (200, 1700), (0, .04), (.02, .4), "a knuckle on a thick shell"))
def _(r, i):
    f = 2 ** ((i * 3 % 7) / 8 - .3)
    x = np.zeros(secs(.42))
    add(x, shell(r, 1.1 * f), 0, 1.0)
    if i % 3 == 1: add(x, silver(r, 1.1 * f, .35, 1, .3), .01, .35)
    if i % 3 == 2: add(x, cutlery(r, .3, 3, .3), .03, .5)
    return x


@fx("thermidor_belly", LORD, "A shot hits his pink belly: twice the damage. It should feel wonderful.", 5, -21.5, 2, 110, 6, often=True, prio="high", real=((.2, .7), (150, 1500), (0, .06), (.04, .5), "a sofa with a drum inside"))
def _(r, i):
    f = 2 ** ((i * 3 % 5) / 9)
    x = np.zeros(secs(.55))
    add(x, rubber(r, 125 * f, .4, .15, .15, .45), 0, 1.3); add(x, _thunk(r, .3, 1.25 * f), 0, .8); add(x, plop(r, 220 * f, .14, 2.2), .01, .7)
    add(x, squeak(r, [(0, 430 * f), (.07, 760 * f), (.2, 520 * f)], .22, .15, 1100), .03, .30)
    return x


@fx("thermidor_hurt", LORD, "'I shall write to the captain!' Without words, but you can hear the letter.", 6, -21, 1, 900, 5, real=((.3, 1.1), (200, 1700), (0, .9), (.03, .9), "a guest who is not satisfied"), note="Now and then while he lies on his back")
def _(r, i):
    w, h, l = (("oe", (1.2, 1.6, 1.0), .42), ("aoua", (1.3, 1.1, 1.5, .9), .75), ("uo", (1.5, 1.1), .34), ("oaeu", (1.0, 1.5, 1.2, 1.0), .70), ("ea", (1.6, 1.9, 1.2), .46), ("ao", (1.1, 1.5, .8), .55))[i]
    return my_lord(r, [(l * k / (len(w) - 1), c) for k, c in enumerate(w)], [(l * k / (len(h) - 1), 150 * q) for k, q in enumerate(h)], l)


@fx("thermidor_beaten", LORD, "The trolley leaves without him. He sails into his own platter, the lid falls: ding. It lifts again, and he has a tank of his own.", 1, -13, 1, 0, 0, prio="high",
    real=((5.5, 7.5), (180, 1900), (1.7, 2.5), (.2, 5), "the last dinner of the season"), note="On frame 1 of Wipeout. He lands on frame 58, the lid falls on 70 and lifts on 140", hits=(2.30,))
def _(r, i):
    d = 7.0
    x = np.zeros(secs(d))
    add(x, rolling(r, 1.6, 2.2) * env([(0, .3), (.4, 1), (1.6, 0)], 1.6), 0, 1.0); add(x, wheel(r, 1.4, [(0, 560), (.5, 1050), (1.4, 780)]) * env([(0, 1), (1.4, .1)], 1.4), .05, .55)
    y = my_lord(r, [(0, "o"), (.4, "o"), (1.0, "a"), (1.4, "o")], [(0, 150), (.6, 330), (1.0, 300), (1.4, 170)], 1.42, [(0, 0), (.1, 1), (1.2, .8), (1.42, 0)])
    add(x, y, .42, 1.0); add(x, whoosh(r, 1.3, 250, 900, .5, 1.1, -.9), .5, .9)
    add(x, _thunk(r, .5, .85), 1.90, 1.5); add(x, splash(r, 4, 1.3, .8), 1.90, 1.2); add(x, silver(r, .55, 1.2), 1.90, .8)      # into the platter
    add(x, silver(r, .50, 2.6, 1, 2.8), 2.30, 2.2); add(x, quake(r, .8, 1.2), 2.30, 1.2)                                       # the lid
    add(x, desk_bell(r, .75), 2.33, .8)
    add(x, cutlery(r, 1.2, 14, .3), 2.4, 1.2)
    add(x, my_lord(r, [(0, "@"), (.3, "o")], [(0, 125), (.3, 105)], .32), 3.55, .22)                                            # it's dark in here
    add(x, silver(r, .62, .8, 1, .5), 4.62, .35); add(x, creak(r, .4, [(0, 40), (.4, 80)], (500, 990, 1700)), 4.62, .3)
    add(x, bubbles(r, 1.8, 260, .0014, .007) * env([(0, 0), (.3, 1), (1.8, .2)], 1.8), 4.8, .8)
    add(x, my_lord(r, [(0, "o"), (.35, "a"), (.95, "a")], [(0, 130), (.35, 225), (.95, 150)], 1.0, [(0, 0), (.3, 1), (.7, .8), (1.0, 0)]), 5.05, .75)      # oh. ooooh!
    for k, at in enumerate((6.1, 6.25)): add(x, splash(r, .7, .4, .85), at, .30)
    add(x, desk_bell(r, 1.0), 6.35, .28)
    return x * env([(0, 1), (6.7, 1), (d, 0)], d)
