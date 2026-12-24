"""Planet Gouda: a mouse who ate so much that things started to orbit her. Hits on the belly wobble, the ring rings like glass,
and she hiccups. Her clips run at 30 frames a second. Warnings and hits are separate files, because a tower can stop her in between."""
from effects import *
from effects import _thunk, _pop, _flap
from bosses import quake
from newcomers import raspberry
from racing import creak
from weapons import rubber, whistle, tuba
from weapons2 import gurgle, theremin

PLANET = "Boss: planet gouda"


def mouse(r, vowels, pitch, d, amps=None, v=1.0, breath=.14):
    """A small mouth on a very big resonator."""
    a = amps or [(0, 0), (.03, 1), (d * .75, .9), (d * .97, 0), (d, 0)]
    x = say(r, vowels, pitch, a, d, 1.08, breath, .016, trill=.2, trill_hz=9, open_q=.56)
    return lp(peak_eq(x, 420, 4, 1.5) + .4 * lp(x, 330), 3100, 1) * v


def eek(r, f=720, d=.12, up=1.5, v=1.0):
    return lp(squeak(r, [(0, f), (d * .35, f * up), (d, f * .9)], d, .16, 1400), 3300, 1) * v


def belly(r, f=1.0, d=.7, v=1.0, wob=7.5):
    """Twelve metres of mouse in a stretchy suit. One slap, and it wobbles for a while."""
    t = tline(d)
    x = np.sin(phase(92 * f * (1 + .7 * np.exp(-t / .03) + .13 * np.sin(TAU * wob * t) * np.exp(-t / .25)))) * np.exp(-t / (.30 * d)) * (.65 + .35 * np.cos(TAU * wob * t))
    x = np.tanh(2.0 * x) + .55 * lp(white(r, len(t)), 1300) * np.exp(-t / .014)
    return (x + .8 * svf(x, 330 * f + 90 * np.sin(TAU * wob * t), 3)[1]) * v


def glass(f, d=1.1, v=1.0):
    """The ring: every piece is a wine glass from space."""
    return modes(f * np.array([1, 2.0, 2.76, 4.1]), [.55, .30, .18, .08], [1, .45, .3, .12], d, .0004) * v


def sky(r, notes, d, v=1.0, up=.0, soft=.4):
    """A choir of planets."""
    t = tline(d)
    x = np.zeros(len(t))
    for k, m in enumerate(notes):
        f = float(hz(m)) * 2 ** (up * np.clip(t / d, 0, 1) / 12)
        for q in (-.004, .0035): x += sum(np.sin(j * phase(f * (1 + q)) + k + j) / j ** 1.5 for j in range(1, 7)) * (1 + .1 * np.sin(TAU * (4.6 + .3 * k) * t))
    x = svf(x, 700, .8)[0] + .5 * svf(x, 1100, 3)[1]
    return x / (2.2 * len(notes)) * env([(0, 0), (soft, 1), (d - soft, .9), (d, 0)], d) * v


def hic(r, f=300, v=1.0, up=2.0):
    """The hiccup: a gulp, a squeak and a wobble."""
    x = np.zeros(secs(.75))
    add(x, mouse(r, [(0, "i"), (.05, "i"), (.13, "@")], [(0, f), (.06, f * up), (.13, f * up * .8)], .14, [(0, 0), (.006, 1), (.09, .9), (.105, 0), (.14, 0)]), 0, 1.0)
    add(x, plop(r, 260 * f / 300, .12, .9), .10, .9); add(x, belly(r, 1.15 * f / 300, .5, 1, 9), .11, .55)
    return x * v


def burp(r, d, points, v=1.0):
    """...and this is what all of it was for."""
    x = raspberry(r, d, points, .10) * env([(0, 0), (.04, 1), (d * .8, .9), (d, 0)], d)
    f = glide([(0, 520), (d * .3, 820), (d, 380)], d)
    return (svf(x, f, 2.2)[1] + .5 * svf(x, f * 2.1, 3)[1] + .6 * lp(x, 260)) * v


def foot(r, f=1.0):
    x = _thunk(r, .15, 1.6 * f)
    add(x, rubber(r, 260 * f, .12, .14, .05, .3), 0, .8)
    return x


# ================================================================ arriving

@fx("gouda_entrance", PLANET, "A new planet rises behind the road. It has ears. It burps.", 1, -14, 1, 0, 0, prio="high",
    real=((4.2, 5.6), (140, 1700), (.5, 3.8), (.1, 4.8), "a planetarium with a full stomach"), note="On frame 1 of Entrance, the eyes open on frame 67, the ears pop out on 73, the burp comes on 99. The boss layer of the music opens on the next bar", hits=(3.27,))
def _(r, i):
    d = 5.0
    x = np.zeros(secs(d))
    add(x, sky(r, (45, 57, 64, 69, 73), 2.6, 1.0, 0, .9), 0, 1.6)
    for k, m in enumerate((57, 64, 69)): add(x, tuba(m - 12, .8 if k == 2 else .5, .8), .30 + .62 * k, .45)      # sunrise, a bit out of breath
    t = tline(2.3)
    add(x, np.sin(phase(glide([(0, 48), (2.3, 82)], 2.3))) * env([(0, 0), (1.6, 1), (2.3, 0)], 2.3), 0, .5)
    add(x, eek(r, 640, .1), 2.20, .55); add(x, eek(r, 760, .1), 2.28, .55)
    add(x, _pop(r, 1.1), 2.40, 1.2); add(x, _pop(r, 1.35), 2.47, 1.0); add(x, boing(r, 260, .4, 16, .3), 2.42, .5)
    add(x, gurgle(r, .7, 160, 420, 7), 2.55, .7)
    add(x, burp(r, 1.05, [(0, 74), (.25, 112), (.7, 92), (1.05, 60)]), 3.27, 2.4); add(x, belly(r, .8, 1.0), 3.27, 1.1)
    for k, f in enumerate((1175, 1319, 1568, 1760, 2093)): add(x, glass(f, .9), 3.45 + .11 * k, .28)              # her ring shakes
    add(x, eek(r, 900, .13, 1.25), 4.42, .5)                                                                  # pardon me
    return x * env([(0, 1), (4.7, 1), (d, 0)], d)


@fx("gouda_feet_loop", PLANET, "Tiny feet, very fast, under very much mouse.", 1, -25.5, 1, loop=True, prio="high", note="In 3D on her while she walks, up to 90 m. 2.667 s, two rounds of Walk")
def _(r, i):
    d = 8 / 3
    x = np.zeros(secs(d))
    for k in range(32): add_wrapped(x, foot(r, (1, 1.12, .94, 1.07)[k % 4]), k * d / 32 + r.uniform(0, .008), (1, .7)[k % 2])
    for k in range(8): add_wrapped(x, glass((1175, 1319, 1568, 1760)[k % 4], .8), k * d / 8 + .06, .07)
    for at, h in ((.5, 1.0), (1.85, 1.15)): add_wrapped(x, mouse(r, [(0, "@"), (.18, "a")], [(0, 260 * h), (.18, 300 * h)], .2, None, 1, .5), at, .22)
    return x


@fx("gouda_step", PLANET, "She comes down softly. The rest of her follows a little later.", 5, -21.5, 2, 400, 5, prio="high", real=((.35, 1.2), (90, 900), (0, .15), (.08, 1.0), "a water bed on tour"), note="Every 1.33 s at normal speed, while she walks")
def _(r, i):
    f = (1, 1.1, .92, 1.17, .96)[i]
    x = np.zeros(secs(.95))
    add(x, belly(r, f, .8, 1, (7, 8.5, 6.2, 9, 7.6)[i]), 0, 1.0); add(x, _thunk(r, .35, f), 0, .6)
    if i % 2: add(x, gurgle(r, .3, 200 * f, 420 * f, 8), .25, .7)
    else: add(x, rubber(r, 230 * f, .3, .12, .1, .3), .06, .5)
    return x


# ================================================================ breathing in, and out

@fx("gouda_inhale", PLANET, "A warning: she takes a small breath before the big one.", 2, -19, 1, 0, 3, prio="high", real=((.9, 1.4), (300, 2300), (.05, 1.2), (.03, 1.2), "a vacuum cleaner clearing its throat"), note="On frame 1 of Inhale_In. She starts to pull after 1.2 s")
def _(r, i):
    f = (1, 1.1)[i]
    x = np.zeros(secs(1.22))
    add(x, gurgle(r, .4, 180 * f, 380 * f, 7), 0, .7); add(x, eek(r, 600 * f, .09), .32, .35)
    for at, l, a in ((.38, .2, .5), (.66, .54, 1.0)): t = tline(l); add(x, (svf(pink(r, len(t), -.5), glide([(0, 420 * f), (l, 1500 * f)], l), 1.8)[1] + .10 * squeak(r, [(0, 380 * f), (l, 760 * f)], l, .4, 1200)) * env([(0, 0), (l * .85, 1), (l, 0)], l), at, a)
    return x


@fx("gouda_inhale_loop", PLANET, "Everything that isn't bolted down goes towards her mouth. So do you.", 1, -21, 1, loop=True, prio="high", note="With Inhale_Loop. 3.0 s, in 3D on her")
def _(r, i):
    d = 3.0
    w = TAU * tline(d) / d
    x = loop_filter(loop_of(lambda q: pink(r, secs(q), -.55), d, .5), lambda y: svf(y, 780 + 260 * np.sin(phase(np.full(len(y), 2.0))), 1.5)[1]) * (.8 + .2 * np.sin(9 * w)) * 1.5
    x = x + .25 * loop_filter(loop_of(lambda q: pink(r, secs(q), -1.1), d, .5), lambda y: bp(y, 90, 330)) * (.6 + .4 * np.sin(12 * w))
    x += .10 * (np.sin(840 * w + 6 * np.sin(6 * w)) + .4 * np.sin(1680 * w + 12 * np.sin(6 * w)))               # the whistle of a big keyhole
    for k in range(9): add_wrapped(x, plop(r, r.uniform(300, 520), .1, .7), k * d / 9 + r.uniform(0, .15), .10)
    return x


@fx("gouda_swing", PLANET, "A bit of speed to the side, and she swings you around her like a comet. Wheee.", 2, -16, 1, 300, 4, prio="high", real=((.9, 1.8), (300, 2200), (.1, .9), (.05, 1.4), "a slingshot in a planetarium"), note="In 3D on the car. It's 40% faster for 2 s")
def _(r, i):
    f = (1, 1.122)[i]
    x = np.zeros(secs(1.5))
    add(x, whoosh(r, 1.1, 300, 2100, .45, 1.3, -.7), 0, 1.3)
    add(x, theremin(1.0, [(0, 330 * f), (.4, 880 * f), (1.0, 1175 * f)], .02, 6) * env([(0, 0), (.3, 1), (.8, .7), (1.0, 0)], 1.0), .03, .42)
    for k, m in enumerate((74, 78, 81, 86)): add(x, glass(float(hz(m)) * f, .7), .32 + .07 * k, .40)
    return x


@fx("gouda_swallow", PLANET, "Gulp. She tasted you, she didn't like it, and out you go.", 2, -15.5, 1, 300, 4, prio="high", real=((.6, 1.4), (130, 1500), (0, .6), (.05, 1.1), "a frog swallowing a football, and the other way round"), note="In 3D on her, when the car gets into her mouth")
def _(r, i):
    f = (1, 1.1)[i]
    x = np.zeros(secs(1.15))
    add(x, crunch(r, .12, 60, 400, 1700), 0, .7); add(x, plop(r, 150 * f, .28, 1.0), .05, 1.5); add(x, gurgle(r, .28, 130 * f, 420 * f, 9), .10, 1.2)
    add(x, raspberry(r, .22, [(0, 150 * f), (.22, 240 * f)]), .44, .8); add(x, _pop(r, .7 * f), .62, 1.8); add(x, belly(r, 1.1 * f, .5), .62, .8)
    add(x, mouse(r, [(0, "w"), (.05, "e"), (.22, "@")], [(0, 250 * f), (.08, 330 * f), (.22, 200 * f)], .24), .74, .7)
    return x


@fx("gouda_catches", PLANET, "One of her own surfers got too close. He's part of the ring now.", 3, -20, 2, 150, 4, prio="high", real=((.35, 1.1), (350, 2300), (0, .5), (.05, .9), "a cork that goes back into the bottle"), note="In 3D on her. The hole in the ring is closed again")
def _(r, i):
    f = (1, 1.122, .944)[i]
    x = np.zeros(secs(.9))
    add(x, whistle([(0, 520 * f), (.16, 1050 * f)], .17, .2, 0, r), 0, .5); add(x, plop(r, 330 * f, .12, .8), .15, 1.2)
    add(x, small_voice(r, 420 * f), .05, .5); add(x, glass(1175 * f, .7), .20, .8); add(x, glass(1568 * f, .6), .27, .5)
    return x


def small_voice(r, f):
    return lp(say(r, [(0, "u"), (.12, "a")], [(0, f), (.14, f * 1.5)], [(0, 0), (.02, 1), (.11, .8), (.14, 0)], .14, 1.35, .15), 3300, 1)


@fx("gouda_full", PLANET, "A warning: full. One finger goes up. Wait for it...", 2, -19, 1, 0, 3, prio="high", real=((.9, 1.3), (110, 1300), (.2, 1.2), (.03, 1.1), "a volcano with good manners"), note="On frame 1 of Burp. The burp comes on frame 35")
def _(r, i):
    f = (1, 1.12)[i]
    x = np.zeros(secs(1.13))
    add(x, gurgle(r, .95, 120 * f, 480 * f, (6, 8)[i]) * env([(0, .3), (.9, 1), (.95, 0)], .95), .05, 1.6); add(x, belly(r, .85 * f, .7, 1, 6), 0, .9)
    add(x, mouse(r, [(0, "m"), (.7, "m")], [(0, 170 * f), (.35, 210 * f), (.7, 380 * f)], .72, [(0, 0), (.1, .5), (.65, 1), (.72, 0)]), .33, .9)
    add(x, creak(r, .7, [(0, 40), (.7, 130)], (320, 700, 1300)), .35, .6)                                         # the suit is at its limit
    return x


@fx("gouda_burp", PLANET, "BUUURP. Everybody who was close isn't any more.", 2, -12.5, 1, 0, 3, prio="high", real=((1.4, 2.6), (110, 1400), (0, .8), (.2, 2.2), "a tuba falling down a well"), note="On frame 35 of Burp. The wave reaches 30 m")
def _(r, i):
    f = (1, .9)[i]
    d = 2.1
    x = np.zeros(secs(d))
    add(x, burp(r, 1.55, [(0, 84 * f), (.18, 128 * f), (.7, (104, 132)[i] * f), (1.1, (118, 92)[i] * f), (1.55, 62 * f)]), 0, 2.6)
    add(x, quake(r, 1.0, 1.05), 0, 1.0); add(x, whoosh(r, .9, 200, 1300, .15, 1.0, -.8), 0, 1.0); add(x, belly(r, .75, 1.2, 1, 6), .05, .9)
    for k in range(6): add(x, glass((1175, 1319, 1480, 1760, 1976, 2349)[k], .8), .25 + .10 * k, .22)
    add(x, eek(r, 880, .12, 1.3), 1.75, .35)
    return x


# ================================================================ the ring

@fx("gouda_ring", PLANET, "One piece of the ring breaks: a clear note. The next one is higher.", 4, -17, 3, 50, 0, prio="high", real=((.4, 1.4), (600, 2600), (0, .06), (.1, 1.1), "a wine glass in space"), note="In 3D on the piece. The game raises every further piece by 8%, so all versions have the same pitch. Don't change it here")
def _(r, i):
    x = np.zeros(secs(1.1))
    add(x, glass(1046, 1.05), 0, 1.4); add(x, modes([1046 * 1.5, 1046 * 3.02], (.12, .3, .2, .4)[i], [1, .4], .7, .0004), (.0, .05, .09, .0)[i], (.5, .8, .6, .2)[i])
    add(x, shards(r, .35, (9, 5, 13, 7)[i], 1100, 3800, .06), 0, (.35, .2, .5, .7)[i]); add(x, click(r, 1300), 0, .5)
    return x


@fx("gouda_ring_back", PLANET, "Her ring is back: a whole row of glasses, from low to high.", 1, -18, 1, 0, 0, prio="high", real=((1.2, 2.2), (500, 2600), (.1, 1.2), (.1, 1.6), "a glass harp in a hurry"), note="At the end of the big breath, when the ring is full again")
def _(r, i):
    x = np.zeros(secs(1.9))
    for k, m in enumerate((72, 74, 76, 79, 81, 84, 86, 88, 91, 93)): add(x, glass(float(hz(m)), .9), .075 * k, .55 + .03 * k); add(x, plop(r, 240 * 1.06 ** k, .08, .6), .075 * k, .4)
    add(x, sky(r, (69, 73, 76), 1.0, 1, 0, .3), .7, .45)
    return x


# ================================================================ the hop

@fx("gouda_flat", PLANET, "A warning: she makes herself flat, flatter than you'd think.", 2, -18.5, 1, 0, 3, prio="high", real=((1.0, 1.6), (110, 1400), (.2, 1.3), (.03, 1.3), "somebody sitting down on a very large balloon"), note="On frame 1 of Flat. She leaves the ground on frame 40")
def _(r, i):
    f = (1, 1.1)[i]
    x = np.zeros(secs(1.32))
    add(x, creak(r, 1.15, [(0, 34), (.7, 90), (1.15, 170)], (260 * f, 600, 1200)), .03, 1.3); add(x, raspberry(r, 1.0, [(0, 150 * f), (1.0, 70 * f)]) * env([(0, 0), (.2, .6), (.95, 1), (1.0, 0)], 1.0), .08, .45)
    add(x, mouse(r, [(0, "i"), (.5, "e"), (.85, "i")], [(0, 220 * f), (.85, 470 * f)], .88, [(0, 0), (.1, .3), (.82, 1), (.88, 0)]), .40, .8)
    return x


@fx("gouda_bounce", PLANET, "Boing! Eleven tons of mouse are in the air for three and a half seconds.", 2, -14.5, 1, 0, 3, prio="high", real=((1.4, 2.6), (150, 1700), (0, 1.0), (.05, 2.2), "a trampoline for planets"), note="On frame 40 of Flat")
def _(r, i):
    f = (1, 1.1)[i]
    x = np.zeros(secs(2.1))
    add(x, boing(r, 120 * f, 1.0, 9, .4), 0, 1.6); add(x, rubber(r, 120 * f, .6, .12, .2, .5), 0, 1.6); add(x, _thunk(r, .4, .9), 0, 1.0)
    add(x, whoosh(r, .9, 220, 1300, .3, 1.1, -.8), .03, 1.2)
    add(x, mouse(r, [(0, "u"), (.3, "i"), (1.5, "i")], [(0, 300 * f), (.4, 640 * f), (.95, 560 * f), (1.5, 420 * f)], 1.55, [(0, 0), (.1, 1), (.8, .7), (1.55, 0)]), .25, .7)      # wheeee
    return x


@fx("gouda_land", PLANET, "She's back. The road is a little lower here now.", 2, -12.5, 1, 0, 3, prio="high", real=((1.2, 2.4), (90, 1000), (0, .2), (.2, 2.0), "a water bed from the tenth floor"), note="On frame 1 of Land. Get out of her shadow")
def _(r, i):
    f = (1, 1.1)[i]
    x = np.zeros(secs(2.0))
    add(x, quake(r, 1.4, 1.0 * f), 0, 2.0); add(x, belly(r, .85 * f, 1.6, 1, (5.5, 7.2)[i]), 0, 2.2); add(x, _pop(r, .5), 0, 1.2); add(x, crunch(r, .5, 70, 350, 1500), .01, .9)
    add(x, bp(foam(r, secs(1.0), 60), 250, 1500) * np.exp(-tline(1.0) / .3), .02, 1.1)
    for k in range(5): add(x, glass((1175, 1480, 1319, 1760, 1568)[k], .6), .08 + .09 * k, .25)
    if i: add(x, belly(r, 1.05, .8), .45, .9); add(x, eek(r, 700, .1), .52, .4)
    else: add(x, mouse(r, [(0, "u"), (.25, "o")], [(0, 300), (.25, 170)], .28), .35, .7)
    return x


# ================================================================ the belly

@fx("gouda_sits", PLANET, "She sits down, holds her belly and has regrets. Hit it!", 2, -18, 1, 0, 3, prio="high", real=((.8, 1.7), (110, 1300), (0, .9), (.05, 1.5), "a bean bag with a stomach ache"), note="On frame 1 of Belly_In, when most of the ring is gone")
def _(r, i):
    f = (1, 1.1)[i]
    x = np.zeros(secs(1.4))
    add(x, mouse(r, [(0, "o"), (.3, "o"), (.55, "u")], [(0, 330 * f), (.25, 390 * f), (.55, 200 * f)], .58), 0, .9)
    add(x, belly(r, .9 * f, .9, 1, 6.5), .30, 1.7); add(x, _thunk(r, .4, .95), .30, 1.1); add(x, gurgle(r, .55, 150 * f, 430 * f, 7), .62, 1.0)
    return x


@fx("gouda_hiccup", PLANET, "Hic!", 5, -20, 1, 250, 5, prio="high", real=((.25, .8), (180, 1800), (0, .2), (.05, .7), "a mouse who has had too much planet"), note="On frames 15 and 44 of every round of Belly_Loop")
def _(r, i):
    f, up = ((300, 2.0), (340, 1.8), (270, 2.3), (380, 1.6), (315, 2.6))[i]
    x = hic(r, f, 1.0, up)
    if i % 2: add(x, gurgle(r, .3, 180, 420, 8), .28, .6)
    if i == 4: add(x, glass(1568, .5), .14, .3)
    return x


@fx("gouda_float_loop", PLANET, "No gravity. She floats, and it is the best day of her life.", 1, -23, 1, loop=True, prio="high", note="While she floats, 4 s. In 3D on her. Her belly takes more damage then")
def _(r, i):
    d = 4.0
    x = np.zeros(secs(d))
    for k, c in enumerate(((57, 64, 69, 73), (59, 66, 69, 74))): add_wrapped(x, sky(r, c, 2.6, 1, 0, .6), 2.0 * k, .9)
    for k, m in enumerate((81, 85, 88, 93, 90, 88, 86, 85)): add_wrapped(x, glass(float(hz(m)), .9), .5 * k + .1, .20)
    for at, h in ((.7, 1.0), (2.8, 1.12)): add_wrapped(x, mouse(r, [(0, "u"), (.5, "i"), (.8, "u")], [(0, 330 * h), (.35, 470 * h), (.8, 390 * h)], .85), at, .28)
    return x


# ================================================================ the tank and being hit

@fx("gouda_attack", PLANET, "She licks the tank first. Then she bites.", 3, -15.5, 1, 600, 4, prio="high", real=((1.5, 2.5), (150, 1700), (.6, 1.5), (.05, 1.6), "a dinner guest who eats the plate"), note="On frame 1 of Attack, she bites on frame 38. For the tank and for towers", hits=(1.23,))
def _(r, i):
    f = (1, 1.1, .92)[i]
    x = np.zeros(secs(2.0))
    t = tline(.5)
    add(x, (svf(pink(r, len(t), -.6), glide([(0, 380 * f), (.5, 1300 * f)], .5), 2.5)[1] + .5 * gurgle(r, .5, 220 * f, 620 * f, (9, 13, 7)[i])) * env([(0, 0), (.1, 1), (.5, 0)], .5), .03, 1.0)
    add(x, mouse(r, [(0, "m"), (.35, "m")], [(0, 190 * f), (.15, (260, 220, 310)[i]), (.35, (210, 300, 240)[i])], .38), .66, (.6, 1.0, .5)[i])
    add(x, whoosh(r, .3, 200, 900, .85, 1.2, -.9), .94, .8)
    add(x, modes(np.array([330, 545, 860, 1400]) * f, [.10, .08, .05, .03], [1, .8, .6, .3], .3, .0004), 1.23, 2.6); add(x, _thunk(r, .4, 1.1), 1.23, 1.4); add(x, metal(r, 420, 2000, 8, .15, .4, .0007), 1.233, .9)
    add(x, crunch(r, .35, (60, 90, 45)[i], 500, 2200), 1.26, 1.0)
    if i != 1: add(x, plop(r, 190 * f, .2, .9), 1.66, .8)
    return x


@fx("gouda_block", PLANET, "The ring takes the hit for her. Break it first.", 5, -24, 3, 90, 5, often=True, real=((.15, .7), (330, 2600), (0, .05), (.03, .55), "a spoon against a glass that doesn't care"), note="Instead of gouda_hit while the ring holds")
def _(r, i):
    f = (1, 1.19, .84, 1.33, .94)[i]
    x = np.zeros(secs(.55))
    add(x, modes(np.array([880, 1410, 2120, 2900]) * f, [.10, .08, .05, .03], [1, .8, .5, .25], .4, .0004), 0, 1.0); add(x, belly(r, 1.4 * f, .3), .01, (.35, .15, .5, .25, .7)[i])
    return x


@fx("gouda_hit", PLANET, "A shot hits the space suit.", 7, -25, 3, 90, 7, often=True, real=((.1, .5), (120, 1100), (0, .08), (.03, .4), "a finger against a gym ball"))
def _(r, i):
    f = 2 ** ((i * 5 % 7) / 8 - .3)
    x = np.zeros(secs(.42))
    add(x, belly(r, 1.5 * f, .32, 1, (10, 13, 8)[i % 3]), 0, 1.0)
    if i % 3 == 1: add(x, eek(r, 640 * f, .06), .04, .35)
    if i % 3 == 2: add(x, _pop(r, 1.2 * f), 0, .7)
    return x


@fx("gouda_belly", PLANET, "A hit on the belly while she holds it: the whole planet wobbles.", 5, -22, 3, 90, 5, often=True, real=((.3, .9), (90, 1000), (0, .08), (.08, .8), "a slap on a very large pudding"), note="Her weak spot, 50% more damage")
def _(r, i):
    f = (1, 1.17, .9, 1.3, 1.08)[i]
    x = np.zeros(secs(.8))
    add(x, belly(r, f, .75, 1, (7, 9, 6, 11, 8)[i]), 0, 1.4); add(x, _pop(r, .7 * f), 0, .8)
    if i % 2: add(x, gurgle(r, .3, 190 * f, 470 * f, 9), .12, .8)
    else: add(x, rubber(r, 210 * f, .3, .12, .1, .35), .0, .8)
    return x


@fx("gouda_hurt", PLANET, "She squeaks. For somebody this size it's a surprisingly small squeak.", 5, -21, 1, 1000, 6, real=((.15, .9), (400, 2300), (0, .7), (.03, .8), "a dog toy the size of a house"), note="About 1 hit in 6")
def _(r, i):
    x = np.zeros(secs(.8))
    if i % 2 == 0:
        for k in range((1, 2, 3)[i // 2]): add(x, eek(r, (560, 640, 720)[i // 2] * (1 + .08 * k), (.24, .13, .10)[i // 2], (1.7, 1.5, 1.35)[i // 2]), .15 * k, .9)
    else: w, h = (("ou", (1.3, 1.7, .9)), ("ae", (1.0, 1.6, 1.3)))[i // 2]; add(x, mouse(r, [(0, w[0]), (.35, w[1])], [(0, 330 * h[0]), (.15, 330 * h[1]), (.42, 330 * h[2])], .43), 0, 1.0)
    if i == 4: x *= env([(0, 1), (.33, 1), (.42, 0), (.8, 0)], .8)
    return x[:secs((.55, .5, .55, .5, .53)[i])]


@fx("gouda_beaten", PLANET, "One hiccup too many. She lets go of all of it, flies loops around the sky, and what lands is a very small mouse with a piece of cheese.", 1, -13.5, 1, 0, 0, prio="high",
    real=((11, 14), (200, 2200), (.4, 8), (.1, 12), "a balloon the size of a planet that nobody tied"), note="On frame 1 of Wipeout. The hiccup is on frame 20, she leaves the ground on 64 and has flown out by 270, the empty suit lands after 9.4 s, then she nibbles until about 13 s", hits=(.63,))
def _(r, i):
    d = 13.0
    x = np.zeros(secs(d))
    add(x, gurgle(r, .5, 160, 380, 7), .02, .7); add(x, hic(r, 300, 1, 2.3), .63, 1.7)
    add(x, creak(r, 1.0, [(0, 50), (1.0, 200)], (280, 640, 1250)), 1.02, 1.0); add(x, mouse(r, [(0, "m"), (.95, "i")], [(0, 200), (.95, 560)], .98, [(0, 0), (.9, 1), (.98, 0)]), 1.05, .6)
    f = 7.0                                                        # she flies, and the tone follows the loops
    t = tline(f)
    pts = [(0, 118), (.5, 190), (1.2, 128), (1.9, 226), (2.6, 140), (3.3, 262), (4.1, 160), (4.9, 300), (5.8, 210), (6.5, 380), (f, 520)]
    y = raspberry(r, f, pts, .09)
    far = .62 + .38 * np.cos(TAU * t / 1.4 + .3)
    y = lp(y, 2600) * far * env([(0, 0), (.02, 1), (4.5, .75), (6.6, .35), (f, 0)], f)
    add(x, y, 2.10, 1.15); add(x, svf(pink(r, len(t), -.7), 500 + 900 * far, 1.2)[1] * far * env([(0, 0), (.05, 1), (6.4, .35), (f, 0)], f), 2.10, .7)
    add(x, _pop(r, .6), 2.08, 1.6)
    for k in range(5): add(x, mouse(r, [(0, "i"), (.5, "i")], [(0, 520), (.2, 760), (.5, 540)], .52, None, 1, .2), 2.5 + 1.4 * k, .42 * .86 ** k)      # wheee, once per loop
    for k in range(10): add(x, glass(1046 * 1.08 ** k * .8, .8), 2.2 + .13 * k, .35)                                # the ring falls down
    add(x, _flap(r, .7, .3), 9.38, 1.6); add(x, _thunk(r, .3, 1.5), 9.40, .9); add(x, plop(r, 210, .2, .8), 9.42, .7)      # an empty suit
    add(x, eek(r, 880, .10, 1.4), 9.98, .55); add(x, eek(r, 980, .08, 1.3), 10.22, .5)
    for b, at in enumerate((10.7, 11.3, 11.85)):
        for k in range(5 - b): add(x, crunch(r, .05, 90, 900, 2400), at + .075 * k, .75)                         # nibble nibble
    add(x, hic(r, 620, 1, 1.6), 12.42, .45)
    return x
