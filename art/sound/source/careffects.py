"""The five effects from docs/more-effects.md: wet socks, grudge, show-off, snacks and cactus hug.
They can play many times a second in a crowd, so they are short and quiet, and there are plenty of versions."""
from effects import *
from effects import _thunk, _pop
from band import clap
from newcomers import small
from weapons import rubber

FX = "Car effects"


@fx("socks_squelch", FX, "Wet socks: squelch. Every step from now on.", 8, -29, 2, 150, 8, often=True, real=((.12, .45), (300, 2100), (0, .2), (.02, .35), "a trainer that has been in the sea"), note="Instead of SquelchSound in CarEffects.cpp. In 3D on the surfer, when he gets the socks. At volume 1.0 and pitch 1.0, both are in the file already")
def _(r, i):
    x = np.zeros(secs(.32))
    f = 2 ** ((i * 3 % 8) / 9 - .4)
    d = (.12, .16, .10, .14)[i % 4]
    t = tline(d); add(x, svf(foam(r, len(t), 170), glide([(0, 420 * f), (d * .6, 1350 * f), (d, 700 * f)], d), 3.5)[1] * np.sin(np.pi * t / d) ** .7, 0, 1.2)      # skw
    add(x, plop(r, 430 * f, .06, (1.8, .55)[i % 2]), d * .75, .9)                                           # lch
    if i % 3 == 0: add(x, plop(r, 760 * f, .04, 1.7), d + .07, .4)
    return x


@fx("grudge_scratch", FX, "Grudge: one more tally mark. He's keeping count.", 8, -30, 1, 300, 6, often=True, real=((.06, .4), (700, 3400), (0, .2), (.004, .3), "a red pencil pressed too hard"), note="Instead of ScratchSound in CarEffects.cpp. At the car, for each step. At volume 1.0 and pitch 1.0")
def _(r, i):
    x = np.zeros(secs(.32))
    f = 2 ** ((i * 3 % 8) / 12 - .3)
    d = (.09, .07, .11, .08)[i % 4]
    t = tline(d); grain = .55 + .45 * np.sign(np.sin(phase(np.full(len(t), 95.0 * f))))                      # paper has a grain
    add(x, svf(white(r, len(t)), glide([(0, 1150 * f), (d, 1750 * f)], d), 1.8)[1] * grain * np.sin(np.pi * t / d) ** .8, 0, 1.0)
    add(x, modes(np.array([620, 1240]) * f, [.018, .01], [1, .5], .05, .0003), 0, .35)                        # the pencil on the pad
    add(x, .10 * svf(white(r, secs(.10)), 1200 * f, 1.8)[1] * np.exp(-tline(.10) / .025), d * .8)
    if i in (3, 6): add(x, svf(white(r, secs(.06)), 1400 * f, 1.8)[1] * np.sin(np.pi * tline(.06) / .06), d + .05, .8)      # and crossed out
    return lp(x, 3000, 1) * env([(0, 1), (.2, 1), (.3, 0), (.32, 0)], .32)


@fx("show_score", FX, "Show-off: a bored cough, and one clap. 6.5.", 4, -22.5, 1, 1000, 3, prio="high", real=((.6, 1.4), (300, 2500), (.02, .9), (.03, 1.1), "a judge who has seen better on a Tuesday"), note="Instead of ScoreSound in CarEffects.cpp. At the car, when the card comes up. At volume 1.0")
def _(r, i):
    x = np.zeros(secs(1.15))
    f = (150, 172, 138, 190)[i]
    n = (2, 1, 2, 3)[i]
    for k in range(n): add(x, bp(white(r, secs(.07)), 500, 2300, 1) * np.exp(-tline(.07) / .018), .17 * k, .7); add(x, small(r, [(0, .11, "@u" if k else "@a", (1.15, .9), 1)], f, 1.0, .45, 2100), .01 + .17 * k, 1.0 - .2 * k)      # khm, khm
    at = (.62, .54, .74, .70)[i]
    add(x, clap(i, 1.0, 1), at, 2.0); add(x, _thunk(r, .06, 2.2), at, .3)                                      # one
    return x


@fx("snack_bite", FX, "Snacks: CHOMP. A hot dog for the car. Mmh.", 5, -23, 1, 200, 6, real=((.3, .9), (300, 2500), (0, .5), (.03, .7), "a dog that has found lunch"), note="Instead of BiteSound in CarEffects.cpp. When the car picks up a hot dog. At volume 1.0 and pitch 1.0")
def _(r, i):
    x = np.zeros(secs(.75))
    f = 2 ** ((i * 2 % 5) / 9 - .22)
    add(x, _thunk(r, .10, 1.7 * f), 0, 1.2); add(x, crunch(r, .11, env([(0, 1900), (.11, 250)], .11), 450, 2500), 0, 1.7); add(x, _pop(r, 1.3 * f), .02, .5)      # the skin snaps
    for k in range((2, 1, 2, 3, 1)[i]): add(x, bp(foam(r, secs(.07), 190), 350, 1500) * np.sin(np.pi * tline(.07) / .07), .17 + .10 * k, .8)      # nom
    add(x, small(r, [(0, .2, "mm", (1.0, 1.35, 1.1), 1)], 190 * f, 1.0, .1, 1500), (.38, .28, .37, .46, .27)[i], .8)
    return x


@fx("hug_prick", FX, "Cactus hug: prick! And one hop.", 8, -27, 3, 80, 8, often=True, real=((.12, .5), (500, 3300), (0, .2), (.02, .4), "a balloon that thinks about it"), note="Instead of PrickSound in CarEffects.cpp. In 3D on the enemy. At volume 1.0 and pitch 1.0. No voice in it, the 'ow' is surfer_voice_hurt as in the code")
def _(r, i):
    x = np.zeros(secs(.38))
    f = 2 ** ((i * 3 % 8) / 9 - .4)
    for k in range(3): add(x, modes(np.array([1450, 2350]) * f * (1 + .12 * k), [.022, .012], [1, .5], .05, .0002), .014 * k, 1.0)      # tk-tk-tk
    d = (.13, .17, .11, .15)[i % 4]
    add(x, squeak(r, [(0, 520 * f), (d * .5, 1150 * f), (d, 900 * f)], d + .01, .35, 1700), .045, 1.0)          # eek
    if i % 2: add(x, rubber(r, 330 * f, .10, .15, .03, .4), .19, .5)                                          # hop
    return x * env([(0, 1), (.28, 1), (.36, 0), (.38, 0)], .38)
