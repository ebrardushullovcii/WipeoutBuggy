"""Cuckoo Klaus: a cuckoo clock as tall as a tower block, in boots, who hasn't slept since 1952.
You read him with your ears: tick, tock, faster at the end, the doors, and then as many cuckoos as punches.
His clips run at 30 frames a second. Warnings and hits are separate files, because a tower can stop him in between."""
from effects import *
from effects import _thunk, _pop, _flap
from bosses import plank, quake
from racing import creak
from weapons import rubber, whistle
from weapons2 import ratchet, theremin

CLOCK = "Boss: cuckoo klaus"


def klaus(r, vowels, pitch, d, amps=None, v=1.0, thr=.2):
    """A very tired man from the mountains, inside a wooden box."""
    a = amps or [(0, 0), (.05, 1), (d * .75, .9), (d, 0)]
    x = say(r, vowels, pitch, a, d, .76, .22, .025, trill=thr, trill_hz=12, open_q=.64)
    return lp(peak_eq(x + .4 * lp(x, 260), 480, 4, 1.8), 2700, 1) * v


def wood(r, f=1.0, d=.35, v=1.0):
    """A hollow box of thick old spruce."""
    x = modes(np.array([172, 268, 395, 610, 930]) * f, [.13, .11, .08, .05, .03], [1, .9, .7, .45, .25], d, .0009)
    return (x + .4 * lp(white(r, len(x)), 1600) * np.exp(-tline(d) / .006)) * v


def gong(r, f=196, d=2.2, v=1.0, choke=None):
    """The gong inside every old clock: a coiled steel wire that nobody ever tuned."""
    x = modes(f * np.array([1, 2.02, 2.76, 3.9, 5.4, 6.9]), [1.5, 1.1, .7, .45, .25, .15], [.9, 1, .75, .5, .3, .15], d, .0014, .012, .05)
    x = x * (1 + .16 * np.sin(TAU * 4.6 * tline(d)))
    if choke: x = x * env([(0, 1), (choke, 1), (choke + .05, .05), (d, 0)], d)
    return x * v


def bird(r, f=622, d1=.15, d2=.26, v=1.0, drop=.794):
    """Cuck, oo. Two wooden pipes with a tiny bellows on each."""
    x = np.zeros(secs(d1 + d2 + .12))
    for at, l, g in ((0, d1, f), (d1 + .035, d2, f * drop)):
        t = tline(l)
        p = phase(glide([(0, g * .96), (.02, g), (l, g * .985)], l))
        e = env([(0, 0), (.012, 1), (l * .7, .85), (l, 0)], l)
        add(x, (np.sin(p) + .28 * np.sin(2 * p) + .22 * np.sin(3 * p) + .5 * svf(white(r, len(t)), g * 1.5, 5)[1]) * e, at)
        add(x, click(r, 700, .25), at)
    return np.tanh(1.3 * x) * v


def boot(r, f=1.0, v=1.0):
    """A leather boot the size of a car, with nails in it."""
    x = np.zeros(secs(.55))
    add(x, hp(_thunk(r, .4, .95 * f), 40), 0, .9); add(x, wood(r, .85 * f), .003, 1.4); add(x, metal(r, 1100, 2700, 5, .05, .12, .0003), .004, .35)
    return x * v


def door(r, f=1.0, v=1.0):
    """Two little wooden doors, clap clap."""
    x = np.zeros(secs(.4))
    add(x, wood(r, 1.7 * f, .2), 0, 1.0); add(x, wood(r, 1.9 * f, .2), .045, .9)
    return x * v


def yodel(r, d, notes, f=294, v=1.0):
    """notes = (start, half tones). His voice breaks at every jump, as it should."""
    pts = []
    for k, (at, st) in enumerate(notes):
        end = notes[k + 1][0] if k + 1 < len(notes) else d
        pts += [(at + (.02 if k else 0), f * 2 ** (st / 12)), (end - .005, f * 2 ** (st / 12))]
    vow = [(at, "o" if st < 5 else "i" if k % 2 else "u") for k, (at, st) in enumerate(notes)]
    x = say(r, vow, pts, [(0, 0), (.03, 1), (d * .85, .9), (d, 0)], d, .98, .12, .012, open_q=.56)
    return lp(peak_eq(x, 900, 3, 1.3), 3200, 1) * v


# ================================================================ arriving

@fx("klaus_entrance", CLOCK, "Somewhere an alarm clock rings. Three hops, a yawn, two stamps of the boots and a yodel. He would have liked to sleep on.", 1, -14, 1, 0, 0, prio="high",
    real=((4.2, 5.6), (160, 1900), (.2, 5), (.05, 5.2), "a clock shop in the mountains, early in the morning"), note="On frame 1 of Entrance, the alarm rings from frame 8 to 32, he stamps on 101 and 109. The boss layer of the music opens on the next bar")
def _(r, i):
    d = 5.1
    x = np.zeros(secs(d))
    bell = lambda f: modes(np.array([1, 2.7, 5.1]) * f, [.16, .09, .04], [1, .6, .2], .3, .0003)
    add(x, wood(r, 1.38), 0, .7); add(x, ratchet(r, .15, 4, 1500), .04, .6)
    for k in range(17): add(x, bell((1180, 1390)[k % 2]), .23 + .047 * k, .55)
    for k, at in enumerate((1.12, 1.45, 1.80)): add(x, boot(r, (.95, 1.03, .9)[k]), at, 1.0); add(x, gong(r, 190 + 14 * k, .5), at + .01, .20)      # everything in him jingles
    add(x, klaus(r, [(0, "@"), (.3, "a"), (.8, "a"), (1.15, "m")], [(0, 118), (.35, 190), (.8, 150), (1.15, 82)], 1.18, [(0, 0), (.25, .8), (.8, 1), (1.18, 0)]), 2.05, 1.0)
    add(x, creak(r, .5, [(0, 30), (.5, 55)], (240, 560, 1100)), 2.2, .9)
    add(x, boot(r, .92), 3.33, 1.7); add(x, quake(r, .5, 1.1), 3.33, .6); add(x, boot(r, 1.0), 3.60, 1.8); add(x, quake(r, .5, 1.2), 3.60, .6)
    add(x, yodel(r, 1.05, ((0, 0), (.14, 4), (.27, 7), (.40, 16), (.62, 12), (.80, 16)), 233), 3.86, .95)
    add(x, gong(r, 262, 1.2), 3.88, .30); add(x, bird(r, 740), 4.55, .40)
    return x * env([(0, 1), (4.8, 1), (d, 0)], d)


# ================================================================ tick, tock

@fx("klaus_tick", CLOCK, "Tick. Louder and faster means: soon.", 4, -23.6, 1, 200, 2, often=True, prio="high", real=((.1, .5), (170, 1500), (0, .05), (.03, .4), "a grandfather clock, the whole grandfather"), note="On every even second. The game makes the last ones louder. Always together with his step")
def _(r, i):
    x = np.zeros(secs(.4))
    f = (1, 1.03, .98, 1.05)[i]
    add(x, wood(r, 1.38 * f), 0, 1.3); add(x, click(r, 1000 * f), 0, (.7, .3, 1.1, .5)[i]); add(x, modes([520 * f, 1180 * f], [.12, .06], [1, .5], .25, .0004), .003, (.45, .9, .25, .7)[i])
    if i % 2: add(x, ratchet(r, .07, 3, 1500), .07 + .02 * (i == 3), .45)
    return x


@fx("klaus_tock", CLOCK, "Tock, a third lower.", 4, -23.4, 1, 200, 2, often=True, prio="high", real=((.1, .5), (130, 1300), (0, .05), (.03, .45), "a grandfather clock, the whole grandfather"), note="On every odd second")
def _(r, i):
    x = np.zeros(secs(.45))
    f = (1, 1.03, .98, 1.05)[i]
    add(x, wood(r, 1.05 * f), 0, 1.4); add(x, click(r, 800 * f), 0, (.6, .15, 1.3, .3)[i]); add(x, modes([415 * f, 940 * f], [.14, .07], [1, .5], .28, .0004), .003, (.45, .9, .25, .7)[i])
    if i % 2: add(x, ratchet(r, .07, 3, 1300), .08 + .02 * (i == 3), .45)
    return x


@fx("klaus_step", CLOCK, "A boot lands. One step a second, never two.", 6, -21, 2, 300, 4, prio="high", real=((.15, .7), (110, 1300), (0, .15), (.04, .6), "a hiking boot on a wooden stage"), note="0.37 s after the tick, while he walks")
def _(r, i):
    f = (1, 1.12, .93, 1.07, .88, 1.17)[i]
    x = np.zeros(secs(.6))
    add(x, boot(r, f), 0, 1)
    if i % 2: add(x, creak(r, .2, [(0, 50), (.2, 30)], (260 * f, 560, 1100)), .09, 1.2)
    if i % 3 == 2: add(x, gong(r, 205 * f, .4), .01, .14)
    return x


# ================================================================ the cuckoo

@fx("klaus_door", CLOCK, "A warning: chains rattle, a spring winds up and the doors fly open.", 2, -18, 1, 0, 3, prio="high", real=((.6, 1.1), (250, 2200), (.05, .75), (.04, .9), "a mousetrap being wound up"), note="On frame 1 of Door. The first punch comes after about 0.9 s")
def _(r, i):
    f = (1, 1.07)[i]
    x = np.zeros(secs(.95))
    add(x, ratchet(r, .46, 11, 1250 * f), 0, 1.5); add(x, creak(r, .46, [(0, 40), (.46, 130)], (320 * f, 700, 1300)), .02, 1.0)
    for k in range(4): add(x, metal(r, 800, 2300, 4, .06, .14, .0004), .05 + .11 * k, .55)
    add(x, door(r, f), .50, 2.0); add(x, boing(r, 240 * f, .35, 17, .3), .54, .40)
    return x


@fx("klaus_cuckoo", CLOCK, "Cuckoo! With a boxing glove.", 3, -15.5, 2, 200, 0, prio="high", real=((.4, 1.0), (300, 1500), (.02, .5), (.03, .8), "a cuckoo clock that has started boxing"), note="With every punch. The game raises the second and the third by 15% each, so don't change the pitch here")
def _(r, i):
    x = np.zeros(secs(.8))
    add(x, bird(r, 622, (.13, .11, .16)[i], (.24, .30, .20)[i]), 0, 1.0)
    add(x, whoosh(r, .22, 260, 1300, .35, 1.2, -.8), 0, .9); add(x, boing(r, 175, .55, (15, 18, 13)[i], .3), .04, .60); add(x, door(r, .95), 0, .4)
    return x


@fx("klaus_punch", CLOCK, "The glove hits something. Pow.", 4, -18.6, 2, 60, 4, prio="high", real=((.2, .8), (130, 1400), (0, .06), (.05, .6), "a sofa being hit by a boxer"), note="On the car and on towers")
def _(r, i):
    f = (1, 1.1, .92, 1.17)[i]
    x = np.zeros(secs(.6))
    add(x, _thunk(r, .45, 1.05 * f), 0, 1.4); add(x, rubber(r, 150 * f, .4, .16, .15, .35), .002, 1.5); add(x, _pop(r, .6 * f), 0, .9); add(x, metal(r, 420, 1700, 6, .10, .25, .0008), .006, (.4, .9, .5, .7)[i])
    return x


@fx("klaus_door_shut", CLOCK, "The bird goes home, and the doors close.", 3, -22, 1, 0, 5, real=((.25, .8), (250, 2000), (0, .5), (.03, .6), "a kitchen cupboard with an opinion"), note="On frame 1 of Door_Shut")
def _(r, i):
    f = (1, 1.08, .94)[i]
    x = np.zeros(secs(.65))
    add(x, ratchet(r, .22, 6, 1300 * f), 0, .9); add(x, door(r, .95 * f), (.27, .23, .31)[i], 1.5)
    if i != 1: add(x, bird(r, 760 * f, .06, .08), .40, .30)
    return x


# ================================================================ the pendulum

@fx("klaus_pendulum", CLOCK, "You hit the pendulum. Dong... and somebody grabs it. The hand jumps back.", 3, -16, 1, 200, 0, prio="high", real=((.5, 1.5), (180, 1500), (0, .3), (.1, 1.1), "a gong that is told to be quiet"), note="When the car or a shot hits the pendulum")
def _(r, i):
    x = np.zeros(secs(1.1))
    add(x, gong(r, (233, 247, 220)[i], .8, choke=(.42, .34, .5)[i]), 0, 1.4); add(x, metal(r, 300, 1500, 7, .22, .5, .0008), 0, .9); add(x, _thunk(r, .3, 1.3), 0, .8)
    at = (.42, .34, .5)[i]
    add(x, wood(r, 1.3), at, 1.0); add(x, ratchet(r, .18, 6, (1700, 1500, 1900)[i]), at + .03, .9)
    add(x, klaus(r, [(0, "o"), (.2, "u")], [(0, 170), (.08, 220), (.2, 130)], .22), at + .02, .7)
    return x


@fx("klaus_backfire", CLOCK, "Too late! The cuckoo leaves at the back, flies round the clock and comes in at the front.", 1, -17, 1, 0, 0, prio="high", real=((1.0, 1.6), (300, 2100), (.02, 1.2), (.05, 1.3), "a boomerang with feathers"), note="On frame 1 of Backfire. It hits his own head on frame 34")
def _(r, i):
    x = np.zeros(secs(1.2))
    add(x, door(r, .85), .06, 1.6); add(x, boing(r, 210, .4, 18, .3), .10, .6)
    t = tline(.95)
    p = phase(glide([(0, 560), (.3, 760), (.6, 520), (.95, 980)], .95))
    add(x, whoosh(r, .95, 380, 1500, .9, 1.4, -.8), .12, 1.2)
    add(x, (np.sin(p) + .3 * np.sin(2 * p)) * (.55 + .45 * np.sin(TAU * 14 * t)) * env([(0, .2), (.35, .6), (.55, .35), (.93, 1), (.95, 0)], .95), .14, .35)
    add(x, klaus(r, [(0, "@"), (.25, "e"), (.4, "e")], [(0, 120), (.4, 235)], .42), .60, .8)
    return x


@fx("klaus_bonk", CLOCK, "Bonk. His own bird, his own head.", 2, -14.5, 1, 0, 3, prio="high", real=((.6, 1.6), (150, 1600), (0, .5), (.1, 1.2), "a coconut and a wardrobe"), note="On frame 34 of Backfire. After that he's dizzy for 4 s and takes more damage")
def _(r, i):
    f = (1, 1.1)[i]
    x = np.zeros(secs(1.3))
    add(x, wood(r, .95 * f), 0, 2.6); add(x, _thunk(r, .4, 1.1), 0, 1.6); add(x, gong(r, 208 * f, 1.2), .01, .75); add(x, _flap(r, .8, .2), .05, .8)
    add(x, bird(r, 560 * f, .10, .34, 1, .6), .22, .75); add(x, ratchet(r, .3, 7, 1500), .5, .6)
    return x


@fx("klaus_dizzy_loop", CLOCK, "He's dizzy, and so are his hands. Now is the time.", 1, -24, 1, loop=True, prio="high", note="With Stunned, 4 s. In 3D on him")
def _(r, i):
    d = 4.0
    x = np.zeros(secs(d))
    for k, m in enumerate((72, 76, 79, 76, 74, 77, 81, 77)): add_wrapped(x, vibes(m, .7, .5, 3), .5 * k, .35)
    add_wrapped(x, theremin(1.9, [(0, 330), (.5, 430), (1.0, 330), (1.5, 430), (1.9, 330)], .08, 5) * env([(0, 0), (.2, 1), (1.7, 1), (1.9, 0)], 1.9), .05, .25)
    for at, h in ((.3, 1.0), (2.25, 1.12)): add_wrapped(x, klaus(r, [(0, "o"), (.5, "a"), (1.0, "o")], [(0, 112 * h), (.3, 150 * h), (.7, 104 * h), (1.0, 122 * h)], 1.05), at, .7)
    for at in (1.4, 1.75, 3.5): add_wrapped(x, ratchet(r, .16, 4, 1500), at, .7)
    return x


# ================================================================ the boot and midnight

@fx("klaus_lifts_boot", CLOCK, "A warning: you're too close, and one boot goes up.", 2, -19, 1, 0, 3, prio="high", real=((.8, 1.4), (150, 1500), (.1, 1.1), (.03, 1.1), "a cellar door that opens slowly"), note="On frame 1 of Boot. It comes down on frame 34")
def _(r, i):
    f = (1, 1.1)[i]
    x = np.zeros(secs(1.15))
    add(x, creak(r, .8, [(0, 24), (.8, 100)], (230 * f, 520, 1060)), .02, 1.6); add(x, klaus(r, [(0, "m"), (.35, "o"), (.75, "a")], [(0, 105 * f), (.75, 205 * f)], .78), .10, .9)
    add(x, whoosh(r, .3, 160, 700, .7, 1.1, -1.0), .82, 1.1)
    return x


@fx("klaus_boot", CLOCK, "STAMP. The snow slides off his roof.", 3, -14.5, 1, 0, 4, prio="high", real=((.7, 1.9), (100, 1200), (0, .1), (.08, 1.5), "a dropped piano and a roof avalanche"), note="On frame 34 of Boot")
def _(r, i):
    f = (1, 1.08, .93)[i]
    x = np.zeros(secs(1.6))
    add(x, quake(r, .9, 1.05 * f), 0, 1.6); add(x, boot(r, .85 * f), 0, 2.2); add(x, gong(r, 180 * f, .7), .01, .30)
    add(x, bp(foam(r, secs(1.0), 90), 300, 1700) * env([(0, 0), (.12, .5), (.4, 1), (1.0, 0)], 1.0), .12, (1.5, 1.0, 1.9)[i])
    add(x, lp(_thunk(r, .4, 1.3), 700), (.80, .66, .92)[i], 1.1)                                                # and lands
    return x


@fx("klaus_breath", CLOCK, "A warning: he takes a very deep breath, and all his wheels start to turn. It's almost midnight.", 1, -18.5, 1, 0, 0, prio="high", real=((1.8, 2.4), (180, 1900), (.8, 2.1), (.03, 1.8), "a church tower that is about to sneeze"), note="On frame 1 of Midnight. The big strike is on frame 62")
def _(r, i):
    d = 2.03
    x = np.zeros(secs(d))
    t = tline(d)
    add(x, svf(pink(r, len(t), -.6), glide([(0, 260), (d, 1100)], d), 1.6)[1] * env([(0, 0), (.4, .4), (1.85, 1), (d, 0)], d), 0, 1.7)
    add(x, klaus(r, [(0, "u"), (1.0, "o"), (1.85, "a")], [(0, 84), (1.0, 118), (1.85, 210)], 1.88, [(0, 0), (.3, .4), (1.7, 1), (1.88, 0)], 1, .5), .08, .6)
    for k in range(14): add(x, wood(r, (1.38, 1.05)[k % 2], .15), 1.95 * (1 - (1 - k / 14) ** 1.7), .35 + .04 * k)                 # tick, tock, tickticktick
    add(x, creak(r, 1.8, [(0, 14), (1.8, 90)], (240, 560, 1100)), .1, .9)
    return x


@fx("klaus_midnight", CLOCK, "DONG! It's midnight, all towers around him have to be quiet, and ten surfers dance out of the doors.", 1, -13, 1, 0, 0, prio="high", real=((2.7, 4.2), (150, 1500), (0, 1.9), (.4, 3.6), "a church bell and a folk dance"), note="On frame 62 of Midnight. The doors open 0.43 s later")
def _(r, i):
    d = 3.6
    x = np.zeros(secs(d))
    add(x, gong(r, 131, 3.0), 0, 2.0); add(x, gong(r, 197, 2.4), .004, 1.2); add(x, quake(r, 1.2, .95), 0, 1.4); add(x, metal(r, 260, 1500, 9, .5, 1.2, .0009), 0, .8)
    add(x, door(r, .9), .43, 1.8); add(x, ratchet(r, .2, 6, 1500), .45, .6)
    at = .73                                                       # a music box plays for the dancers
    for k, (m, l) in enumerate(((67, 1), (72, 1), (72, 1), (76, 1), (72, 1), (79, 2), (76, 1), (77, 1), (74, 1), (72, 2))):
        add(x, vibes(m, .5, .7, 2), at, .55); add(x, marimba(m - 12, .4), at, .40)
        if k % 3 == 0: add(x, _thunk(r, .15, 1.6), at, .45)
        else: add(x, clap(k), at, .22)
        at += .172 * l
    add(x, vibes(84, 1.2, .8, 2), at, .6); add(x, vibes(76, 1.2, .8, 2), at, .5)
    return x * env([(0, 1), (3.2, 1), (d, 0)], d)


# ================================================================ stopped

@fx("klaus_stopped", CLOCK, "Somebody has stopped the clock. Tick, to...", 1, -19, 1, 0, 0, prio="high", real=((.8, 1.9), (150, 1700), (0, 1.2), (.05, 1.6), "a clock with a stick in it"), note="When a tower stops him")
def _(r, i):
    x = np.zeros(secs(1.6))
    add(x, ratchet(r, .3, 5, 1300), 0, 1.0); add(x, wood(r, 1.05), .30, 1.5); add(x, creak(r, .5, [(0, 90), (.5, 16)], (260, 600, 1150)), .30, 1.5); add(x, boing(r, 150, .5, 9, .2), .78, .45)
    add(x, klaus(r, [(0, "m"), (.4, "m")], [(0, 118), (.2, 170), (.4, 178)], .42), 1.05, .9)
    return x


@fx("klaus_stopped_loop", CLOCK, "Nothing ticks. He whistles a little song, and hopes that nobody winds him up again.", 1, -24, 1, loop=True, prio="high", note="With Stopped. 6.0 s, in 3D on him")
def _(r, i):
    d = 6.0
    x = np.zeros(secs(d))
    at = .15
    for m, l in ((79, 1), (76, 1), (72, 1), (76, 1), (79, 1), (84, 2), (81, 1), (77, 1), (74, 1), (77, 1), (79, 2.4)):
        f = float(hz(m)); q = .30 * l
        add_wrapped(x, whistle([(0, f * .97), (.04, f), (q * .9, f)], q * .95, .14, .05, r), at, .55); at += .305 * l
    add_wrapped(x, klaus(r, [(0, "m"), (.4, "@"), (.9, "m")], [(0, 128), (.3, 142), (.9, 92)], .95), 4.72, .55)
    for t in (1.1, 3.0, 4.6): add_wrapped(x, creak(r, .3, [(0, 26), (.3, 40)], (240, 560, 1100)), t, .7)
    return x


# ================================================================ the tank, being hit, going to bed

@fx("klaus_attack", CLOCK, "He hits the tank with his roof. It's the only part of him that is awake.", 3, -15.5, 1, 600, 4, prio="high", real=((1.3, 2.3), (120, 1500), (.95, 1.2), (.08, 1.4), "a garden shed that runs into a boiler"), note="On frame 1 of Attack, the hit is on frame 32. For the tank and for towers", hits=(1.03,))
def _(r, i):
    f = (1, 1.1, .92)[i]
    x = np.zeros(secs(1.9))
    add(x, creak(r, .5, [(0, 26), (.5, (80, 40, 110)[i])], (230 * f, 540, 1080)), .03, (1.3, .8, 1.6)[i]); add(x, klaus(r, [(0, "@"), (.3, "oau"[i]), (.6, "aea"[i])], [(0, 105 * f), (.4, (150, 190, 130)[i]), (.6, (200, 150, 230)[i])], .62), .36, (.8, 1.1, .8)[i])
    add(x, whoosh(r, .4, 170, 950, .85, 1.2, -.9), .68, 1.2)
    add(x, quake(r, .7, 1.1 * f), 1.03, 1.3); add(x, wood(r, .8 * f, .5), 1.03, 2.6); add(x, metal(r, 400, 1900, 8, .15, .4, .0007), 1.034, .8); add(x, gong(r, 200 * f, .8), 1.04, .5)
    if i: add(x, bird(r, 700 * f, .08, .12), (0, 1.32, 1.42)[i], .5)
    return x


@fx("klaus_hit", CLOCK, "A shot hits old wood.", 7, -25, 3, 90, 6, often=True, real=((.1, .5), (170, 1500), (0, .08), (.03, .4), "a knock on a barn door"))
def _(r, i):
    f = 2 ** ((i * 5 % 7) / 9 - .3)
    x = np.zeros(secs(.45))
    add(x, wood(r, 1.2 * f), 0, 1.2)
    if i % 3 == 1: add(x, gong(r, 210 * f, .4), .004, .30)
    if i % 3 == 2: add(x, ratchet(r, .12, 4, 1500 * f), .04, .6)
    return x


@fx("klaus_hurt", CLOCK, "Klaus groans. Can't this wait until morning?", 5, -21, 1, 1000, 5, real=((.35, 1.2), (170, 1500), (0, .9), (.04, 1.0), "a grandfather who is looking for his glasses"), note="About 1 hit in 6")
def _(r, i):
    w, h, l = (("ae", (1.2, 1.6, 1.0), .45), ("oi", (1.0, 1.3, 1.9), .55), ("uo", (1.4, 1.1, .8), .70), ("mam", (1.0, 1.5, .9), .60), ("aoa", (1.3, 1.8, 1.0), .80))[i]
    return klaus(r, [(l * k / (len(w) - 1), c) for k, c in enumerate(w)], [(l * k / 2, 122 * q) for k, q in enumerate(h)], l)


@fx("klaus_beaten", CLOCK, "He strikes thirteen, his roof comes off, and he falls apart into a neat pile of boards. A white flag. Cuckoo?", 1, -13, 1, 0, 0, prio="high",
    real=((5.6, 7.2), (160, 1800), (0, 4), (.1, 5.8), "a clock shop after an earthquake"), note="On frame 1 of Wipeout. The roof opens on frame 45, he's a pile on 96, the flag comes on 140 and the cuckoo on 172")
def _(r, i):
    d = 6.7
    x = np.zeros(secs(d))
    at = .02
    for k in range(13): add(x, gong(r, 175 * 1.035 ** k, .6), at, .55 + .03 * k); add(x, wood(r, (1.38, 1.05)[k % 2], .15), at, .6); at += .16 * .96 ** k      # thirteen
    add(x, _pop(r, .7), 1.47, 2.0); add(x, creak(r, .5, [(0, 110), (.5, 30)], (280, 640, 1250)), 1.47, 1.2); add(x, boing(r, 160, .9, 12, .35), 1.52, .8); add(x, boing(r, 230, .7, 15, .35), 1.75, .6)
    add(x, klaus(r, [(0, "o"), (.4, "a"), (.9, "u")], [(0, 150), (.25, 260), (.9, 90)], .95), 1.85, 1.0)
    for k in range(16): add(x, plank(r, r.uniform(150, 330), .3), 2.45 + .75 * (k / 16) ** .8 + r.uniform(0, .02), r.uniform(.5, 1.0))
    add(x, quake(r, .9, 1.1), 3.17, 1.7); add(x, plank(r, 130, .5), 3.17, 1.4); add(x, metal(r, 400, 2200, 10, .3, .8, .0006), 3.2, .7)
    for k, t in enumerate((3.62, 3.86, 4.05, 4.18, 4.27, 4.33)): add(x, modes([900, 1700], [.09, .05], [1, .5], .15, .0004), t, .40 * .82 ** k)      # one little wheel is still rolling
    add(x, ratchet(r, .2, 5, 1300), 4.45, .6); add(x, _flap(r, 1.1, .2), 4.63, 1.1); add(x, _flap(r, 1.2, .18), 4.82, .8)
    add(x, bird(r, 587, .18, .34), 5.70, .55)
    add(x, klaus(r, [(0, "@"), (.3, "@"), (.45, "m")], [(0, 92), (.45, 74)], .48, None, 1, .9), 6.12, .35)              # at last
    return x * env([(0, 1), (6.4, 1), (d, 0)], d)
