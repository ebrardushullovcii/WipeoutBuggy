"""Big Brenda, a hen as tall as a barn who has never lost anything, and Keith, who does the shouting for her.
Her clips run at 30 frames a second. Warnings and hits are separate files, because a tower can stop her in between."""
from effects import *
from effects import _thunk, _pop, _flap
from bosses import quake
from racing import creak, people
from weapons import rubber, whistle
from weapons2 import theremin

HEN = "Boss: big brenda"


def bok(r, f=165, d=.16, up=1.35, v=1.0, vow="o"):
    """One cluck from a chest like a rain barrel. It starts with a click in the throat."""
    x = say(r, [(0, "w"), (d * .22, vow), (d, "@")], [(0, f * .8), (d * .45, f * up), (d, f * .85)], [(0, 0), (.012, 1), (d * .6, .8), (d, 0)], d, .70, .16, .02, open_q=.52)
    x = lp(peak_eq(x, 520, 4, 1.4) + .5 * lp(x, 260), 3000, 1)
    x[:secs(.02)] += .35 * bp(white(r, secs(.02)), 400, 1500, 1) * np.exp(-tline(.02) / .004)
    return x * v


def gawk(r, f=170, d=.6, up=2.1, v=1.0, trill=.25):
    """...and the long one at the end of it, with a crack in the voice."""
    x = say(r, [(0, "o"), (d * .18, "a"), (d * .7, "a"), (d, "o")], [(0, f), (d * .14, f * up), (d * .5, f * up * .9), (d, f * .8)], [(0, 0), (.02, 1), (d * .7, .85), (d, 0)], d, .72, .22, .03, trill=trill, trill_hz=31, open_q=.55)
    return lp(peak_eq(x, 900, 4, 1.3) + .4 * lp(x, 260), 3300, 1) * v


def clucks(r, times, f=160, v=1.0):
    x = np.zeros(secs(max(times) + .3))
    for k, t in enumerate(times): add(x, bok(r, f * r.uniform(.92, 1.1), r.uniform(.11, .16), r.uniform(1.2, 1.45)), t, r.uniform(.7, 1))
    return x * v


def keith(r, d=1.05, f=430, h=(1.0, 1.5, 1.35, 1.9, 1.55, .9), v=1.0):
    """A rooster of normal size with a megaphone. Cock-a-doodle, and then he runs out of air."""
    t = (0, .13, .24, .42, .78, 1.0)
    x = say(r, [(0, "@"), (.14 * d, "u"), (.24 * d, "a"), (.42 * d, "u"), (.8 * d, "u"), (d, "a")], [(d * a, f * b) for a, b in zip(t, h)],
            [(0, 0), (.03, 1), (.11 * d, .8), (.13 * d, .15), (.17 * d, 1), (.36 * d, .2), (.42 * d, 1), (.85 * d, .8), (d, 0)], d, 1.35, .14, .025, trill=.35, trill_hz=38, open_q=.5)
    x = np.tanh(2.4 * bp(x, 480, 2900, 1))
    return lp(peak_eq(x, 1150, 4, 1.5), 3600) * .5 * v


def boot(r, f=1.0, v=1.0):
    """A rubber boot, size 400."""
    x = np.zeros(secs(.7))
    add(x, _thunk(r, .4, .95 * f), 0, .9); add(x, rubber(r, 135 * f, .5, .15, .22, .3), .005, 1.0); add(x, bp(foam(r, secs(.5), 60), 350, 1500) * ad(.5, .01, .42), .01, 1.1)
    add(x, bp(white(r, secs(.2)), 300, 1400, 1) * np.exp(-tline(.2) / .035), 0, .8)
    add(x, squeak(r, [(0, 260 * f), (.09, 390 * f)], .11, .3, 900), .15, .45)
    return x * v


def feathers(r, d, v=1.0):
    """A pillow fight, seen from inside."""
    e = env([(0, 0), (.08 * d, 1), (d, 0)], d, 1.4)
    return bp(foam(r, secs(d), 45, .8, -.6), 500, 2600, 1) * e * v


def egg_shell(r, d, count, f=1500, v=1.0):
    x = np.zeros(secs(d))
    for k in range(count):
        q = f * r.uniform(.7, 1.6)
        add(x, modes([q, q * 1.7, q * 2.6], [.045, .03, .018], [1, .6, .3], .08, .0002), min(r.exponential(.3 * d), .85 * d), r.uniform(.3, 1))
    return x * v


# ================================================================ Brenda

@fx("brenda_entrance", HEN, "The longest and deepest cluck in the county. Then she stands up, and Keith tells everybody who she is.", 1, -14, 1, 0, 0, prio="high",
    real=((4.0, 5.4), (200, 1700), (.5, 3.4), (.1, 4.4), "a barn that lays eggs"), note="On frame 1 of Entrance, the head is up on frame 12, the rest of her on 76, Keith crows on 80. The boss layer of the music opens on the next bar", hits=(2.50,))
def _(r, i):
    d = 5.0
    x = np.zeros(secs(d))
    add(x, bp(foam(r, secs(.6), 70), 600, 2700) * env([(0, .2), (.3, 1), (.6, 0)], .6), 0, .6)                       # corn
    for at, f in ((.42, 140), (.90, 150), (1.18, 132), (1.62, 158)): add(x, bok(r, f, .17, 1.3), at, .7)             # left. right. hm.
    y = say(r, [(0, "w"), (.12, "o"), (.5, "o"), (.62, "a")], [(0, 88), (.3, 104), (.62, 150)], [(0, .1), (.5, .8), (.62, 1)], .64, .66, .2, .03, trill=.5, trill_hz=17)
    add(x, lp(y + .6 * lp(y, 220), 2600, 1), 1.90, 1.0)                                                              # booooo...
    b = 2.50
    add(x, gawk(r, 118, 1.15, 2.05, 1, .3), b, 1.8)                                                                  # ...GAAAWK
    add(x, quake(r, 1.0, .95), b, 1.4); add(x, feathers(r, 1.0), b, 1.0)
    for k in range(3): add(x, _flap(r, .6, .22), b + .02 + .22 * k, 1.1 - .25 * k)
    add(x, keith(r, 1.05), 2.95, .75)
    add(x, clucks(r, (0, .17, .33), 150), 4.15, .6)
    return x * env([(0, 1), (4.7, 1), (d, 0)], d)


@fx("brenda_step", HEN, "A rubber boot, and her head snaps forward to catch up: bok.", 6, -21, 2, 250, 4, prio="high", real=((.3, 1.0), (90, 1100), (0, .1), (.05, .7), "a wet boot as big as a car"), note="Twice per round of Walk, every 0.67 s at normal speed")
def _(r, i):
    f = (1, 1.1, .94, 1.05, .9, 1.15)[i]
    x = np.zeros(secs(.8))
    add(x, boot(r, f), 0, 1)
    if i % 2: add(x, bok(r, 165 * f, .12, 1.25), (.20, .26)[i % 4 // 2], (.45, .7)[i % 4 // 2])
    if i % 3 == 0: add(x, _flap(r, .9, .16), .16, .8)
    if i % 3 == 1: add(x, squeak(r, [(0, 420 * f), (.12, 300 * f)], .13, .3, 900), .27, .45)
    return x


@fx("brenda_sits", HEN, "A warning: she sits down and wiggles. Something is on its way.", 2, -20, 1, 0, 3, prio="high", real=((1.2, 1.9), (150, 1700), (.3, 1.6), (.03, 1.4), "somebody getting comfortable on a waterbed"), note="On frame 1 of Lay. The egg comes out on frame 46")
def _(r, i):
    f = (1, 1.1)[i]
    x = np.zeros(secs(1.6))
    add(x, _flap(r, .9, .12), 0, .8); add(x, feathers(r, .5), .15, .7); add(x, _thunk(r, .4, 1.0), .57, .8)
    for k in range((4, 3)[i]): at = .78 + (.158, .21)[i] * k; add(x, rubber(r, (150, 178)[k % 2] * f, .2, .1, .09, .2), at, (.55, 1.1)[i]); add(x, _flap(r, .8, .1), at, .5)
    add(x, say(r, [(0, "m"), (.3, "o"), (.62, "i")], [(0, 130 * f), (.35, 190 * f), (.62, 330 * f)], [(0, .1), (.5, 1), (.62, 0)], .64, .72, .15, .02, trill=.4, trill_hz=22), .80, .9)
    return x


@fx("brenda_lay", HEN, "Pop! An egg as big as a door rolls into the corn, and nobody is more surprised than she is.", 3, -17.5, 1, 200, 4, prio="high", real=((.6, 1.3), (180, 1700), (0, .3), (.05, 1.1), "a champagne cork made of rubber"), note="On frame 46 of Lay")
def _(r, i):
    f = (1, 1.12, .9)[i]
    x = np.zeros(secs(1.15))
    add(x, _pop(r, .6 * f), 0, 1.8); add(x, plop(r, 170 * f, .20, 2.8), 0, 2.0); add(x, rubber(r, 140 * f, .3, .2, .1, .4), .01, .8)
    add(x, gawk(r, 175 * f, .42, 1.9, 1, .15), .10, .9)
    for k in range(5): add(x, modes(np.array([330, 610, 980]) * f, [.10, .06, .04], [1, .5, .3], .16, .0009), .50 + .11 * k + .012 * k * k, .55 * .8 ** k)      # it rolls away
    return x


@fx("brenda_aims", HEN, "A warning: her head goes up and one eye squints at you. Boooook?", 3, -20, 1, 0, 4, prio="high", real=((.7, 1.3), (200, 1600), (.3, 1.0), (.02, .8), "a question from high above"), note="On frame 1 of Peck. The three hits are on 32, 44 and 56")
def _(r, i):
    f = (1, 1.1, .92)[i]
    d = (.95, .9, 1.0)[i]
    x = np.zeros(secs(1.05))
    add(x, bok(r, 150 * f, .12, 1.2), .02, .6)
    y = say(r, [(0, "w"), (.2, "o"), (d - .25, "o" if i != 1 else "a")], [(0, 112 * f), (.35, 132 * f), (d - .25, 285 * f)], [(0, 0), (.15, .7), (d - .32, 1), (d - .25, 0)], d - .2, .70, .16, .02, trill=(.35, .2, .5)[i], trill_hz=(19, 26, 15)[i])
    add(x, lp(y + .5 * lp(y, 240), 2800, 1), .20, 1.0)
    return x


@fx("brenda_peck", HEN, "The beak lands. Three times, and every time a bit farther.", 6, -17, 2, 100, 5, prio="high", real=((.3, .9), (110, 1500), (0, .06), (.04, .6), "a pickaxe the size of a boat"), note="On frames 32, 44 and 56 of Peck")
def _(r, i):
    f = 2 ** ((i * 5 % 6) / 9 - .25)
    x = np.zeros(secs(.7))
    add(x, modes(np.array([310, 560, 890, 1420]) * f, [.12, .09, .06, .04], [1, .8, .6, .4], .3, .0005), 0, 4.0); add(x, quake(r, .5, 1.25 * f), 0, .9)
    add(x, bp(foam(r, secs(.45), 130), 400, 1900) * np.exp(-tline(.45) / .11), .01, 1.8)                         # earth and corn
    if i % 2 == 0: add(x, bok(r, 190 * f, .10, 1.2), .15, .5)
    return x


@fx("brenda_crow", HEN, "A warning: Keith crows. Hold on to something.", 3, -20, 1, 500, 4, prio="high", real=((.8, 1.4), (700, 2300), (.05, 1.0), (.03, 1.1), "a rooster with a megaphone"), note="On frame 1 of Flap. The wind starts on frame 37")
def _(r, i):
    d, f, h = ((1.12, 430, (1.0, 1.5, 1.35, 1.9, 1.55, .9)), (1.0, 470, (.9, 1.3, 1.5, 1.7, 1.9, 1.1)), (1.2, 400, (1.1, 1.7, 1.2, 2.1, 1.4, .8)))[i]
    return keith(r, d, f, h)


@fx("brenda_flap", HEN, "Two wings like barn doors. Everything small in front of her is on its way.", 2, -16, 1, 0, 3, prio="high", real=((2.0, 3.0), (120, 1400), (.05, 1.9), (.1, 2.4), "a helicopter made of pillows"), note="On frame 37 of Flap, the wind lasts until 96")
def _(r, i):
    d = 2.45
    f = (1, 1.1)[i]
    x = np.zeros(secs(d))
    e = env([(0, 0), (.15, 1), (1.7, .9), (2.3, 0)], 2.3)
    add(x, svf(pink(r, secs(2.3), -.7), 380 * f + 420 * e * (.6 + .4 * np.sin(TAU * (4.1, 3.03)[i] * tline(2.3))), 1.1)[1] * e, 0, 1.6)
    for k in range((8, 6)[i]): at = (.245, .33)[i] * k; add(x, _flap(r, .5 * f, .2), at, 1.9); add(x, lp(white(r, secs(.12)), 260) * np.exp(-tline(.12) / .03), at + .06, 2.6)
    add(x, feathers(r, 2.2) if not i else np.concatenate([feathers(r, .7) for _ in range(3)]), .05, (.5, 1.1)[i])
    add(x, clucks(r, ((.0, .24, .5, .73, 1.0, 1.3), (.1, .7, .9, 1.5))[i], 175 * f), .25, (.45, .9)[i])
    return x


@fx("brenda_stare", HEN, "Bok? A straight line. She has never seen anything so beautiful.", 2, -18, 1, 0, 3, prio="high", real=((.9, 1.7), (200, 1900), (0, 1.0), (.1, 1.4), "a hypnotist and a hen"), note="On frame 1 of Stare_In. Then brenda_stare_loop. She takes 75% more damage now")
def _(r, i):
    f = (1, 1.08)[i]
    x = np.zeros(secs(1.4))
    add(x, gawk(r, 170 * f, .20, 1.5, 1, 0), .0, .8)
    add(x, whistle([(0, 1150 * f), (.42, 330 * f)], .44, .04, .02, r) * env([(0, .4), (.3, 1), (.44, 0)], .44), .10, .35)      # the head goes down
    add(x, rubber(r, 190 * f, .2, .3, .1, .3), .46, .7)
    for k, m in enumerate((71, 78)): add(x, vibes(m + i, .95, .6, 3.5), .46 + .02 * k, .55)
    add(x, bok(r, 120 * f, .22, 1.05, 1, "u"), .85, .40)
    return x * env([(0, 1), (1.1, 1), (1.4, 0)], 1.4)


@fx("brenda_stare_loop", HEN, "Everything is quiet, one long note. A drop falls from her beak, and Keith shouts at her for nothing.", 1, -25, 1, loop=True, prio="high", note="With Stare_Loop, 6 s. In 3D on her")
def _(r, i):
    d = 6.0
    t = tline(d)
    x = np.zeros(secs(d))
    for f, a in ((494, 1), (740, .45), (988, .25)):                 # whole turns per loop, so it closes
        x += a * np.sin(TAU * round(f * d) / d * t + .9 * np.sin(TAU * 2 * t / d * 2)) * (.75 + .25 * np.sin(TAU * 3 * t / d * 2 + f))
    x = .22 * x
    for at in (.7, 2.7, 4.7): add_wrapped(x, plop(r, 620, .12, 1.8), at, .55)
    for at, f, h in ((1.5, 480, (.9, 1.2, .8)), (1.75, 520, (1.0, 1.3, .9)), (3.4, 500, (1.1, 1.4, 1.0)), (3.62, 540, (1.0, 1.5, .9)), (3.86, 600, (1.2, 1.7, 1.0))):
        y = say(r, [(0, "@"), (.05, "a"), (.17, "e")], [(0, f * h[0]), (.08, f * h[1]), (.17, f * h[2])], [(0, 0), (.015, 1), (.13, .8), (.17, 0)], .18, 1.4, .15, .02)
        add_wrapped(x, np.tanh(2 * bp(y, 500, 2800, 1)), at, .30)
    for at in (.2, 2.9, 5.1): add_wrapped(x, bok(r, 112, .24, 1.05, 1, "u"), at, .38)
    return x


@fx("brenda_wakes", HEN, "She shakes her head and looks around whether anybody saw that.", 2, -20, 1, 0, 4, real=((.6, 1.3), (200, 1700), (.02, .8), (.04, 1.0), "a feather duster with a cold"), note="On frame 1 of Stare_Out")
def _(r, i):
    f = (1, 1.1)[i]
    x = np.zeros(secs(1.1))
    for k in range(6): add(x, _flap(r, 1.1, .07), .03 + .062 * k, .9)                                # wattles
    add(x, say(r, [(0, "w"), (.05, "@"), (.36, "@")], [(0, 170 * f), (.2, 210 * f), (.38, 150 * f)], [(0, 0), (.04, 1), (.3, .8), (.38, 0)], .4, .75, .3, .03, trill=.9, trill_hz=16), .03, .9)
    add(x, bok(r, 180 * f, .13), .55, .9); add(x, bok(r, 150 * f, .12), .78, .6)
    return x


@fx("brenda_lifted", HEN, "The UFO comes, takes her by the feathers and lifts with all it has.", 1, -17, 1, 0, 2, prio="high", real=((2.0, 2.8), (250, 1900), (.4, 2.1), (.03, 1.8), "a toy crane and a grand piano"), note="On frame 1 of Lifted. Her feet are off the ground from 20 to 60, it lets go on 64")
def _(r, i):
    d = 2.3
    x = np.zeros(secs(d))
    t = tline(2.12)
    add(x, theremin(2.12, [(0, 300), (.6, 620), (1.5, 700), (1.95, 560), (2.12, 250)], .05, 8) * env([(0, 0), (.3, 1), (1.9, 1), (2.12, 0)], 2.12), 0, .50)
    add(x, lp(np.tanh(2 * np.sin(phase(glide([(0, 82), (.7, 96), (1.8, 118), (2.12, 70)], 2.12) * (1 + .03 * np.sin(TAU * 13 * t))))), 700) * env([(0, 0), (.4, .8), (1.8, 1), (2.12, 0)], 2.12), 0, .55)      # it isn't strong enough
    for k in range(13): add(x, _flap(r, 1.0, .08), .66 + .105 * k, .55); add(x, rubber(r, 200 + 30 * (k % 2), .1, .1, .05, .2), .66 + .105 * k, .30)      # her boots run
    add(x, clucks(r, (0, .15, .28, .40, .52, .63, .74, .85, .95, 1.05), 200), .62, .8)
    return x


@fx("brenda_drops", HEN, "It gives up and drops her. The score card says 10.", 1, -14.5, 1, 0, 3, prio="high", real=((1.0, 2.0), (120, 1400), (0, .1), (.08, 1.6), "a grand piano full of feathers"), note="On frame 64 of Lifted")
def _(r, i):
    x = np.zeros(secs(1.7))
    add(x, quake(r, 1.1, .85), 0, 2.0); add(x, rubber(r, 82, .6, .15, .25, .5), 0, 1.2); add(x, feathers(r, 1.3), .02, 1.1)
    add(x, gawk(r, 190, .55, 2.0, 1, .4), .05, 1.3)
    for k, m in enumerate((76, 81)): add(x, vibes(m, .7, .7), .95 + .10 * k, .22)
    return x


@fx("brenda_attack", HEN, "She pecks at the tank as if there were a worm in it.", 3, -16, 1, 600, 4, prio="high", real=((1.4, 2.4), (110, 1500), (.95, 1.2), (.05, 1.3), "a pickaxe on a boiler"), note="On frame 1 of Attack, the hit is on frame 32. For the tank and for towers", hits=(1.03,))
def _(r, i):
    f = (1, 1.1, .92)[i]
    x = np.zeros(secs(1.9))
    add(x, bok(r, 150 * f, .14), .03, .6)
    add(x, say(r, [(0, "w"), (.2, "o"), (.6, "a")], [(0, 110 * f), (.6, 260 * f)], [(0, .1), (.5, 1), (.62, 0)], .64, .70, .16, .02, trill=.35, trill_hz=20), .35, .8)
    add(x, whoosh(r, .3, 250, 1300, .85, 1.2, -.8), .76, 1.2)
    add(x, modes(np.array([310, 560, 890, 1420]) * f, [.14, .11, .08, .05], [1, .8, .6, .4], .4, .0005), 1.03, 2.6); add(x, quake(r, .8, 1.1 * f), 1.03, 1.6)
    add(x, bok(r, 190 * f, .13), 1.36, .8); add(x, bok(r, 175 * f, .11), 1.55, .5)
    return x


@fx("brenda_hit", HEN, "A shot disappears in her feathers.", 7, -25, 3, 90, 7, often=True, real=((.1, .6), (180, 1700), (0, .08), (.03, .5), "a fist into a duvet"))
def _(r, i):
    f = 2 ** ((i * 3 % 7) / 8 - .35)
    x = np.zeros(secs(.45))
    add(x, _thunk(r, .25, 1.35 * f), 0, (.7, 1.1, .5)[i % 3]); add(x, bp(white(r, secs(.12)), 350 * f, 1800 * f, 1) * np.exp(-tline(.12) / .022), 0, 1.1); add(x, feathers(r, (.4, .22, .32)[i % 3]), (.01, .06, .0)[i % 3], .45)
    if i % 3 == 0: add(x, bok(r, 210 * f, .08, 1.15), .07, .55)
    if i % 3 == 1: add(x, rubber(r, 170 * f, .2, .1, .08, .3), .0, .8)
    return x


@fx("brenda_behind", HEN, "A shot hits her where the feathers are missing. It should feel wonderful.", 5, -22, 2, 110, 6, often=True, prio="high", real=((.2, .7), (170, 1600), (0, .07), (.04, .5), "a hand on a wet melon"), note="From behind: 30% more damage")
def _(r, i):
    f = 2 ** ((i * 3 % 5) / 8)
    x = np.zeros(secs(.55))
    add(x, rubber(r, 165 * f, .35, .25, .13, .5), 0, 1.3); add(x, bp(white(r, secs(.06)), 500, 2300, 1) * np.exp(-tline(.06) / .009), 0, 1.4); add(x, plop(r, 260 * f, .12, 2.0), .005, .8)
    add(x, bok(r, 260 * f, .11, 1.5, 1, "a"), .07, .65)
    return x


@fx("brenda_hurt", HEN, "'Bok bok BOGAWK!' She will remember that face.", 6, -20.5, 1, 900, 5, real=((.3, 1.3), (200, 1800), (0, 1.0), (.03, 1.0), "an offended hen, very big"), note="About 1 hit in 6")
def _(r, i):
    n, l, f, up = ((2, .45, 165, 2.1), (1, .6, 150, 2.3), (3, .35, 180, 1.9), (0, .55, 170, 2.2), (2, .3, 195, 2.4), (4, .4, 155, 2.0))[i]
    x = np.zeros(secs(.14 * n + l + .05))
    for k in range(n): add(x, bok(r, f * (1 + .05 * k), .11), .14 * k, .75)
    add(x, gawk(r, f, l, up, 1, (.2, .4, 0, .3, .1, .5)[i]), .14 * n, 1.0)
    return x


@fx("brenda_beaten", HEN, "The judge takes her rosette. A whole audience gasps, she faints in a cloud of feathers, and the last egg opens: it's Keith.", 1, -13, 1, 0, 0, prio="high",
    real=((6.0, 7.6), (200, 1900), (1.3, 3.5), (.2, 5.5), "the end of a beauty contest"), note="On frame 1 of Wipeout. The rosette comes off on frame 33, she lands on 96, the egg rolls from 108 to 134 and opens on 150, Keith crows on 163", hits=(3.17,))
def _(r, i):
    d = 7.0
    x = np.zeros(secs(d))
    for at in (.10, .32): add(x, bok(r, 140, .15), at, .6)
    add(x, _pop(r, 1.2), 1.07, .8); add(x, bp(white(r, secs(.12)), 700, 2600, 1) * env([(0, 1), (.12, 0)], .12), 1.05, .6)      # rrip
    gasp = [([(0, "a"), (.5, "a")], [(0, q), (.4, q * 1.25), (.5, q * 1.2)], .52) for q in (190, 240, 300, 360)]
    add(x, people(r, 1.0, 14, lambda q: q.uniform(0, .12), .8, 1.2, gasp, 2600), 1.35, .55); add(x, bp(pink(r, secs(.6), -.5), 500, 2300) * env([(0, 0), (.4, 1), (.6, 0)], .6), 1.35, .7)
    add(x, say(r, [(0, "@"), (.3, "a"), (1.0, "o"), (1.35, "u")], [(0, 170), (.25, 330), (.7, 300), (1.35, 90)], [(0, 0), (.1, 1), (1.0, .8), (1.35, 0)], 1.38, .72, .3, .03, trill=.4, trill_hz=14), 1.75, 1.1)
    b = 3.17
    add(x, quake(r, 1.3, .8), b, 2.4); add(x, rubber(r, 74, .7, .1, .3, .5), b, 1.3); add(x, feathers(r, 1.9), b, 1.6); add(x, _thunk(r, .4, 1.0), b + .22, .7)
    for k in range(7): add(x, modes(np.array([330, 610, 980]), [.10, .06, .04], [1, .5, .3], .16, .0009), 3.60 + .105 * k + .008 * k * k, .55 * .92 ** k)      # the last egg
    for at in (4.62, 4.78): add(x, egg_shell(r, .12, 3, 1300), at, .5)
    add(x, egg_shell(r, .7, 12, 1200), 4.97, 1.0); add(x, _pop(r, .9), 4.97, 1.0)
    add(x, keith(r, 1.1, 470), 5.38, .85)
    for k in range(4): add(x, clap(k, 1, 2), 6.35 + .13 * k, .12)
    return x * env([(0, 1), (6.7, 1), (d, 0)], d)


# ================================================================ her eggs

@fx("brenda_egg_wobble", HEN, "An egg in the corn wobbles. Find it before it opens.", 4, -25, 2, 250, 6, real=((.2, .7), (250, 1700), (0, .4), (.03, .5), "a wooden egg on a table"), note="In the last 3 s before it hatches, now and then")
def _(r, i):
    f = (1, 1.12, .92, 1.2)[i]
    x = np.zeros(secs(.6))
    for k, at in enumerate(((0, .12, .22), (0, .15), (0, .10, .19, .27), (0, .13, .3))[i]): add(x, modes(np.array([360, 660, 1080]) * f, [.10, .06, .04], [1, .6, .3], .2, .0008), at, .9 * .85 ** k)
    add(x, egg_shell(r, .3, 3, 1500 * f), .05, .5); add(x, say(r, [(0, "m"), (.12, "i")], [(0, 420 * f), (.12, 560 * f)], [(0, 0), (.02, 1), (.12, 0)], .13, 1.6, .1), .3, .25)
    return x


@fx("brenda_egg_hatch", HEN, "Crack! Six small surfers, and they already know where the tank is.", 3, -19, 2, 100, 4, prio="high", real=((.7, 1.4), (400, 2300), (0, .4), (.05, 1.1), "a kindergarten bursting out of a teapot"))
def _(r, i):
    f = (1, 1.1, .92)[i]
    x = np.zeros(secs(1.25))
    add(x, _pop(r, .8 * f), 0, 1.3); add(x, modes(np.array([420, 760, 1290, 2050]) * f, [.10, .07, .05, .03], [1, .8, .6, .4], .2, .0004), 0, 1.4); add(x, egg_shell(r, .8, 14, 1300 * f), .01, .9)
    add(x, people(r, 1.1, 6, lambda q: q.uniform(.05, .35), 1.5, 1.9), .06, .45)
    return x


@fx("brenda_egg_omelette", HEN, "Splat. Breakfast is ready.", 4, -18.5, 2, 100, 5, prio="high", real=((.7, 1.5), (350, 2600), (0, .1), (.05, 1.3), "an egg into a hot pan"), note="When the car drives over an egg")
def _(r, i):
    f = (1, 1.13, .9, 1.06)[i]
    d = (1.2, 1.35, 1.1, 1.25)[i]
    x = np.zeros(secs(d))
    add(x, modes(np.array([420, 760, 1290]) * f, [.05, .04, .03], [1, .8, .6], .1, .0004), 0, 1.4); add(x, plop(r, 190 * f, .16, .6), .01, 1.5); add(x, splash(r, 1.2, .4, .6), .01, .7); add(x, egg_shell(r, .4, 6, 1500 * f), .02, .6)
    s = d - .12
    add(x, bp(foam(r, secs(s), 160, .85, -.2), 1300, 3600) * env([(0, 0), (.08, 1), (s * .5, .5), (s, 0)], s), .12, .5); add(x, bubbles(r, s, 60, .0016, .004) * env([(0, 1), (s, 0)], s), .12, .8)
    return x
