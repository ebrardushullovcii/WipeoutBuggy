"""The five drivers who came with the cars that are at home somewhere. The same rules as in drivers.py: no words, and everybody has one thing they always carry.

  Brrnard           a yeti with a huge chest who is always cold     teeth that chatter
  Scaredy Crow      a thin voice that shakes and jumps              straw
  Bella Forte       an opera singer, and never a quiet one          a grand piano
  Captain Jetlag    sound asleep, and talks anyway                  the chime of the cabin
  Auntie Gravity    slides from note to note like a theremin        a cup of tea"""
from effects import *
from drivers import WHO, MOMENTS, GROUP, line, talk
from drivers import LINES

NEW = {
    "brrnard": dict(name="Brrnard", f=124, small=.86, breath=.20, rough=.020, trill=.0, trill_hz=17, open_q=.58, top=2900),
    "scaredy_crow": dict(name="Scaredy Crow", f=330, small=1.14, breath=.20, rough=.034, trill=.34, trill_hz=10.5, open_q=.66, top=3300),
    "bella_forte": dict(name="Bella Forte", f=392, small=1.08, breath=.05, rough=.004, trill=.0, trill_hz=6, open_q=.50, top=4800),
    "captain_jetlag": dict(name="Captain Jetlag", f=104, small=.94, breath=.30, rough=.018, trill=.0, trill_hz=9, open_q=.66, top=2300),
    "auntie_gravity": dict(name="Auntie Gravity", f=262, small=1.10, breath=.14, rough=.006, trill=.12, trill_hz=5.5, open_q=.62, top=3400),
}
WHO.update(NEW)


# ---------------------------------------------------------------- what they carry

def teeth(r, n, gap=.062, f=1.0):
    """Clack clack clack."""
    x = np.zeros(secs(gap * n + .08))
    for k in range(n): add(x, modes(np.array([1150, 1900, 2900]) * f * r.uniform(.94, 1.06), [.016, .012, .008], [1, .6, .35], .04, .0002), gap * k * r.uniform(.96, 1.04), r.uniform(.7, 1))
    return x


def straw(r, d=.25):
    """Dry stalks rub against each other."""
    x = crunch(r, d, env([(0, 200), (d * .3, 1100), (d, 80)], d), 1000, 3400)
    return .42 * x / np.abs(x).max()


def piano(r, notes, d=.8, v=1.0):
    """Both hands at once. Each string is a little sharp in its upper tones, that's what makes it a piano."""
    x = np.zeros(secs(d))
    t = tline(d)
    for m in notes:
        f = float(hz(m))
        for j in range(1, 9): x += np.sin(TAU * f * j * (1 + .0004 * j * j) * t + j) * np.exp(-t * (2.4 + .9 * j)) / j ** 1.1
    x += 2.2 * modes([140, 260, 410], [.05, .04, .03], [1, .6, .4], d, .001)[:len(x)]
    return x / np.abs(x).max() * env([(0, 0), (.003, 1), (d - .08, 1), (d, 0)], d) * v


def chime(m=79, d=.9):
    """Bing bong. This is your captain."""
    x = np.zeros(secs(d + .35))
    for k, n in enumerate((m, m - 4)):
        t, f = tline(d), float(hz(n))
        add(x, (np.sin(TAU * f * t) + .3 * np.sin(TAU * 2 * f * t) * np.exp(-6 * t)) * np.exp(-4.2 * t) * env([(0, 0), (.006, 1), (d, 1)], d), .30 * k)
    return x


def snore(r, d=.6, out=False):
    """In through the nose it rattles, out through the lips it whistles."""
    n = secs(d)
    if out: return svf(white(r, n), glide([(0, 1500), (d, 850)], d), 7)[1] * 1.5 * np.sin(np.pi * tline(d) / d) ** .8
    f = glide([(0, 34), (d * .7, 47), (d, 40)], d) * (1 + .06 * wobble(r, n, 9))
    x = np.tanh(3 * np.maximum(np.sin(phase(f)), 0) ** 6) * (.6 + .4 * white(r, n))
    return (3.4 * bp(x, 180, 520) + 1.7 * bp(x, 900, 1500)) * np.sin(np.pi * tline(d) / d) ** .6


def cup(r, f=1.0):
    """A spoon on china."""
    return modes(np.array([2050, 3320, 4700]) * f, [.20, .12, .07], [1, .5, .25], .35, .0002)


def ray(points, d, v=1.0):
    """Her saucer hums along, like the oldest flying saucers in the cinema."""
    f = glide(points, d) * (1 + .022 * np.sin(TAU * 6.2 * tline(d)))
    return (np.sin(phase(f)) + .18 * np.sin(2 * phase(f))) * env([(0, 0), (.05, 1), (d - .08, .8), (d, 0)], d) * v


# ---------------------------------------------------------------- Brrnard

def brrr(r, d, h0=1.0, h1=1.0, v=1.0):
    """Lips that flap in the cold."""
    y = say(r, [(0, "m"), (d * .15, "u"), (d, "u")], [(0, 124 * h0), (d, 124 * h1)], [(0, 0), (.03, 1), (d * .8, .9), (d, 0)], d, .86, .3, .02, .92, 21, .58)
    return lp(y, 2300, 2) * v


@line("brrnard", "start")
def _(r, i):
    x = np.zeros(secs(1.6))
    add(x, brrr(r, .62, 1.0, 1.35), 0, 1.0)
    if i == 0: add(x, talk(r, "brrnard", [(0, .55, "@", "o", "o", 1.2, 1.7, 1.3, 1)]), .70)
    else: add(x, teeth(r, 6), .62, .5); add(x, talk(r, "brrnard", [(0, .16, "@", "a", "@", 1.2, 1.5, 1.2, .9), (.2, .34, "@", "a", "a", 1.4, 1.7, 1.2, 1)]), .88)
    return x


@line("brrnard", "boost")
def _(r, i):
    x = np.zeros(secs(1.0))
    if i == 0: add(x, brrr(r, .75, 1.1, 2.0), 0)
    if i == 1: add(x, talk(r, "brrnard", [(0, .62, "w", "o", "a", 1.1, 1.8, 1.6, 1)]), 0)
    if i == 2: add(x, brrr(r, .3, 1.2, 1.5), 0); add(x, talk(r, "brrnard", [(0, .45, "@", "a", "a", 1.4, 1.9, 1.6, 1)]), .30)
    if i == 3: add(x, talk(r, "brrnard", [(.17 * k, .13, "@", "o", "@", 1.2 + .12 * k, 1.5 + .12 * k, 1.2 + .1 * k, 1) for k in range(4)]), 0); add(x, teeth(r, 5), .66, .4)
    return x


@line("brrnard", "jump")
def _(r, i):
    x = np.zeros(secs(1.3))
    if i == 0: add(x, talk(r, "brrnard", [(0, .95, "w", "u", "u", 1.0, 2.1, 1.6, 1)]), 0)
    if i == 1: add(x, brrr(r, 1.0, .9, 2.3), 0)                         # the wind up there
    if i == 2: add(x, talk(r, "brrnard", [(0, .8, "@", "a", "o", 1.1, 2.0, 1.5, 1)]), 0)
    add(x, teeth(r, 5), (.86, .92, .78)[i], .45)
    return x


@line("brrnard", "ouch")
def _(r, i):
    x = np.zeros(secs(.65))
    add(x, talk(r, "brrnard", ([(0, .22, "@", "a", "u", 1.7, 1.6, 1.0, 1)], [(0, .18, "@", "o", "m", 1.6, 1.4, .9, 1)], [(0, .28, "u", "u", "@", 1.4, 1.8, 1.1, 1)], [(0, .14, "@", "@", "m", 1.7, 1.5, 1.0, 1)])[i]), 0)
    add(x, teeth(r, 4, .05, 1.1), (.22, .18, .26, .15)[i], .55)
    return x


@line("brrnard", "win")
def _(r, i):
    x = np.zeros(secs(2.0))
    add(x, talk(r, "brrnard", [(.19 * k, .15, "@", "o", "@", 1.2, 1.5, 1.1, 1) for k in range(3)] + [(.62, .75, "@", "a", "a", 1.4, 2.0, 1.6, 1)] if i == 0 else [(0, .7, "w", "o", "o", 1.2, 2.0, 1.7, 1)]), 0)
    if i == 0: add(x, teeth(r, 7), 1.40, .45)
    else: add(x, brrr(r, .7, 1.5, 1.1), .78, .9)                     # still cold, though
    return x


@line("brrnard", "lose")
def _(r, i):
    x = np.zeros(secs(1.6))
    add(x, talk(r, "brrnard", [(0, .7, "@", "o", "u", 1.3, 1.1, .75, 1)] if i == 0 else [(0, .28, "m", "m", "m", 1.1, 1.0, .9, .8), (.34, .5, "@", "o", "u", 1.2, 1.0, .7, 1)]), 0)
    add(x, brrr(r, .55, .9, .7), .82, .7)
    return x


# ---------------------------------------------------------------- Scaredy Crow

EEK = lambda n, at=0.0, gap=.12, h=1.0, up=1.0: [(at + gap * k, gap * .8, "@", "ae"[k % 2], "@", h * 1.1 * up ** k, h * 1.45 * up ** k, h * 1.1 * up ** k, 1) for k in range(n)]


@line("scaredy_crow", "start")
def _(r, i):
    x = np.zeros(secs(1.45))
    add(x, straw(r, .28), 0, .7)
    add(x, talk(r, "scaredy_crow", [(0, .14, "@", "@", "@", 1.0, 1.1, 1.0, .7), (.24, .14, "@", "@", "@", 1.1, 1.2, 1.1, .7), (.48, .42, "@", "o", "i", 1.1, 1.3, 1.9, 1)] if i == 0 else [(0, .5, "m", "u", "u", 1.2, 1.0, 1.25, .8), (.56, .24, "@", "i", "i", 1.6, 2.0, 1.8, 1)]), .22)
    return x


@line("scaredy_crow", "boost")
def _(r, i):
    x = np.zeros(secs(1.05))
    add(x, talk(r, "scaredy_crow", (EEK(6, 0, .115, 1.0, 1.05), [(0, .7, "@", "a", "a", 1.3, 1.9, 2.1, 1)], [(0, .16, "@", "o", "@", 1.3, 1.5, 1.3, .9), (.2, .16, "@", "o", "@", 1.4, 1.6, 1.4, .9), (.4, .4, "@", "o", "o", 1.5, 2.0, 1.6, 1)], [(0, .62, "w", "i", "i", 1.2, 2.2, 1.9, 1)])[i]), 0)
    add(x, straw(r, .3), .04, .4)
    return x


@line("scaredy_crow", "jump")
def _(r, i):
    x = np.zeros(secs(1.3))
    add(x, talk(r, "scaredy_crow", ([(0, 1.0, "@", "a", "a", 1.2, 2.2, 1.8, 1)], EEK(9, 0, .115, 1.0, 1.06), [(0, .12, "@", "@", "@", 1.2, 1.3, 1.2, .7), (.18, .85, "w", "u", "i", 1.2, 1.9, 2.4, 1)])[i]), 0)      # don't look down
    add(x, straw(r, .5), .1, .35)
    return x


@line("scaredy_crow", "ouch")
def _(r, i):
    x = np.zeros(secs(.65))
    add(x, talk(r, "scaredy_crow", ([(0, .2, "@", "i", "i", 1.8, 2.2, 1.6, 1)], [(0, .12, "@", "a", "@", 1.9, 2.0, 1.5, 1), (.17, .16, "@", "a", "u", 1.6, 1.7, 1.0, .8)], [(0, .3, "@", "a", "i", 1.7, 2.3, 1.7, 1)], EEK(3, 0, .11, 1.5, .93))[i]), 0)
    add(x, straw(r, .22), .02, .8)
    return x


@line("scaredy_crow", "win")
def _(r, i):
    x = np.zeros(secs(1.95))
    # Is it over? It's over!
    add(x, talk(r, "scaredy_crow", [(0, .16, "@", "@", "@", 1.0, 1.1, 1.3, .7), (.3, .2, "@", "i", "i", 1.2, 1.5, 1.8, .8), (.68, .8, "y", "i", "a", 1.4, 2.2, 1.7, 1)] if i == 0 else [(0, .45, "@", "u", "u", 1.6, 1.3, 1.0, .8), (.55, .16, "@", "a", "@", 1.3, 1.6, 1.3, 1), (.75, .16, "@", "a", "@", 1.4, 1.7, 1.4, 1), (.95, .55, "@", "a", "a", 1.5, 2.1, 1.6, 1)]), 0)
    add(x, straw(r, .35), 1.45, .6)
    return x


@line("scaredy_crow", "lose")
def _(r, i):
    x = np.zeros(secs(1.6))
    add(x, talk(r, "scaredy_crow", [(0, .85, "@", "o", "u", 1.5, 1.15, .75, 1)] if i == 0 else [(.2 * k, .17, "@", "u", "@", 1.4 * .9 ** k, 1.45 * .9 ** k, 1.1 * .9 ** k, 1 - .1 * k) for k in range(5)]), 0)
    add(x, straw(r, .5), .95, .7)                                    # there he goes, in a heap
    return x


# ---------------------------------------------------------------- Bella Forte

def sing(r, notes, wide=.032):
    """(start, length, vowel, note, slide from, loudness). Six swings a second, and they grow while she holds it."""
    x = np.zeros(secs(max(n[0] + n[1] for n in notes) + .12))
    for at, l, v, m, slide, loud in notes:
        f, t = float(hz(m)), np.arange(0, l + .02, .02)
        bend = 2 ** (slide * np.exp(-t / .05) / 12) * (1 + wide * np.clip(t / .25, 0, 1) * np.sin(TAU * 6 * t))
        w = WHO["bella_forte"]
        add(x, say(r, [(0, v), (l, v)], list(zip(t, f * bend)), [(0, 0), (.04, .9), (l * .7, 1), (l, 0)], l, w["small"], w["breath"], w["rough"], 0, 6, w["open_q"]), at, loud)
    return lp(x + 1.3 * bp(x, 2500, 3500), WHO["bella_forte"]["top"], 2)      # the ring that carries over an orchestra


@line("bella_forte", "start")
def _(r, i):
    x = np.zeros(secs(1.75))
    add(x, piano(r, (48, 60, 64, 67), 1.3), 0, .42)
    add(x, sing(r, [(0, .16, "a", 67, -2, .8), (.18, .16, "a", 72, -1, .9), (.36, .72, "a", 76, -2, 1)] if i == 0 else [(0, .24, "i", 72, -2, .8), (.27, .85, "a", 79, -4, 1)]), .28)
    return x


@line("bella_forte", "boost")
def _(r, i):
    x = np.zeros(secs(1.05))
    add(x, sing(r, ([(0, .8, "a", 77, -12, 1)], [(.13 * k, .12, "a", 69 + (0, 4, 7, 12)[k], 0, .9) for k in range(4)] + [(.52, .38, "a", 84, -1, 1)], [(0, .75, "o", 76, -7, 1)], [(0, .2, "e", 74, -2, .9), (.22, .6, "i", 81, -5, 1)])[i]), 0)
    if i % 2 == 0: add(x, piano(r, (41, 53), .7), 0, .35)
    return x


@line("bella_forte", "jump")
def _(r, i):
    x = np.zeros(secs(1.3))
    if i == 0: add(x, sing(r, [(0, 1.05, "a", 84, -12, 1)], .045), 0)
    if i == 1: add(x, sing(r, [(.105 * k, .1, "a", 67 + (0, 2, 4, 5, 7, 9, 11)[k], 0, .85) for k in range(7)] + [(.74, .45, "a", 79, 0, 1)]), 0)      # all the way up the ladder
    if i == 2: add(x, sing(r, [(0, .95, "u", 81, -9, 1)], .05), 0)
    return x


@line("bella_forte", "ouch")
def _(r, i):
    x = np.zeros(secs(.7))
    add(x, piano(r, ((58, 59, 61), (54, 55), (61, 62, 64), (56, 57))[i], .45), 0, .55)                        # somebody sat on the keys
    add(x, talk(r, "bella_forte", ([(0, .24, "@", "a", "i", 1.6, 1.9, 1.3, 1)], [(0, .18, "@", "o", "o", 1.7, 1.8, 1.2, 1)], [(0, .34, "@", "i", "a", 1.5, 2.1, 1.5, 1)], [(0, .14, "@", "a", "@", 1.9, 1.8, 1.4, 1)])[i]), .03)
    return x


@line("bella_forte", "win")
def _(r, i):
    x = np.zeros(secs(2.15))
    add(x, sing(r, [(0, .16, "a", 72, 0, .85), (.18, .16, "a", 76, 0, .9), (.36, .16, "a", 79, 0, .95), (.54, 1.15, "a", 84, -1, 1)] if i == 0 else [(0, .3, "i", 79, -2, .9), (.33, .3, "a", 76, 0, .9), (.68, 1.0, "a", 81, -3, 1)], .042), 0)
    add(x, piano(r, (36, 48, 60, 64, 67, 72), 1.0), (.54, .68)[i], .40)
    return x


@line("bella_forte", "lose")
def _(r, i):
    x = np.zeros(secs(1.7))
    add(x, sing(r, [(0, .3, "o", 74, 0, .9), (.32, .3, "o", 73, 0, .85), (.64, .7, "o", 69, 1, .9)] if i == 0 else [(0, 1.1, "a", 65, 12, 1)], .05), 0)
    add(x, piano(r, (38, 45, 53), .8), (.72, .85)[i], .40)
    return x


# ---------------------------------------------------------------- Captain Jetlag

@line("captain_jetlag", "start")
def _(r, i):
    x = np.zeros(secs(1.95))
    add(x, chime(), 0, .30)
    if i == 0: add(x, talk(r, "captain_jetlag", [(0, .3, "@", "@", "m", 1.0, 1.05, .95, .8), (.42, .62, "@", "a", "o", 1.1, 1.6, .9, 1)]), .62)      # a yawn
    else: add(x, snore(r, .5), .55, .9); add(x, talk(r, "captain_jetlag", [(0, .14, "@", "a", "@", 1.6, 1.8, 1.4, 1), (.18, .28, "y", "a", "@", 1.3, 1.4, 1.0, .9)]), 1.12)
    return x


@line("captain_jetlag", "boost")
def _(r, i):
    x = np.zeros(secs(1.1))
    if i == 0: add(x, snore(r, .3), 0, .8); add(x, talk(r, "captain_jetlag", [(0, .5, "w", "o", "a", 1.5, 2.2, 1.7, 1)]), .32)
    if i == 1: add(x, talk(r, "captain_jetlag", [(0, .85, "m", "a", "o", 1.0, 1.9, 1.2, 1)]), 0)
    if i == 2: add(x, talk(r, "captain_jetlag", [(0, .2, "@", "@", "m", 1.2, 1.3, 1.1, .8), (.26, .6, "w", "i", "i", 1.4, 2.2, 2.3, 1)]), 0)
    if i == 3: add(x, chime(84, .5), 0, .28); add(x, talk(r, "captain_jetlag", [(0, .55, "@", "o", "o", 1.4, 1.9, 1.5, 1)]), .34)
    return x


@line("captain_jetlag", "jump")
def _(r, i):
    x = np.zeros(secs(1.35))
    if i == 0: add(x, talk(r, "captain_jetlag", [(0, 1.05, "w", "o", "a", .9, 2.2, 1.4, 1)]), 0)               # he yawns even now
    if i == 1: add(x, snore(r, .45), 0, .9); add(x, snore(r, .65, True), .50, .7)                              # he hasn't noticed
    if i == 2: add(x, talk(r, "captain_jetlag", [(0, .2, "@", "@", "@", 1.3, 1.5, 1.4, .8), (.26, .8, "@", "a", "a", 1.7, 2.4, 1.9, 1)]), 0)
    return x


@line("captain_jetlag", "ouch")
def _(r, i):
    x = np.zeros(secs(.7))
    if i % 2: add(x, snore(r, .2), 0, .7)
    add(x, talk(r, "captain_jetlag", ([(0, .2, "@", "a", "@", 2.0, 2.2, 1.3, 1)], [(0, .24, "@", "a", "u", 1.8, 2.1, 1.1, 1)], [(0, .13, "@", "o", "@", 2.1, 2.0, 1.5, 1), (.19, .22, "@", "@", "m", 1.1, 1.1, .8, .6)], [(0, .2, "@", "u", "@", 1.8, 1.9, 1.2, 1)])[i]), .20 * (i % 2))
    return x


@line("captain_jetlag", "win")
def _(r, i):
    x = np.zeros(secs(2.15))
    add(x, chime(84, .6), 0, .30)
    if i == 0: add(x, talk(r, "captain_jetlag", [(0, .2, "@", "@", "m", 1.1, 1.2, 1.2, .8), (.3, .8, "@", "a", "a", 1.5, 2.2, 1.7, 1)]), .42)
    else: add(x, talk(r, "captain_jetlag", [(.2 * k, .15, "@", "a", "@", 1.4, 1.7, 1.2, 1) for k in range(3)]), .42); add(x, snore(r, .6), 1.12, .8)
    if i == 0: add(x, snore(r, .45, True), 1.62, .5)
    return x


@line("captain_jetlag", "lose")
def _(r, i):
    x = np.zeros(secs(1.75))
    add(x, talk(r, "captain_jetlag", [(0, .75, "@", "a", "o", 1.4, 1.1, .75, 1)] if i == 0 else [(0, .3, "m", "m", "m", 1.2, 1.1, 1.0, .8), (.36, .4, "@", "o", "@", 1.2, 1.0, .8, .9)]), 0)
    add(x, snore(r, .7), .92, .9)                                    # good night
    return x


# ---------------------------------------------------------------- Auntie Gravity

@line("auntie_gravity", "start")
def _(r, i):
    x = np.zeros(secs(1.7))
    add(x, cup(r), 0, .40); add(x, cup(r, 1.12), .16, .32)
    add(x, talk(r, "auntie_gravity", [(0, .3, "y", "u", "u", 1.2, 1.3, 1.6, .9), (.36, .7, "@", "u", "u", 1.7, 1.75, 1.2, 1)] if i == 0 else [(0, .85, "@", "o", "o", 1.0, 1.7, 1.45, 1)]), .34)
    add(x, ray([(0, 520), (.5, 880), (.95, 700)], .95), .36, .16)
    return x


@line("auntie_gravity", "boost")
def _(r, i):
    x = np.zeros(secs(1.05))
    add(x, talk(r, "auntie_gravity", ([(0, .75, "w", "i", "i", 1.0, 1.9, 2.3, 1)], [(0, .2, "@", "o", "o", 1.2, 1.5, 1.3, .9), (.22, .2, "@", "o", "o", 1.4, 1.7, 1.5, .9), (.44, .4, "@", "o", "u", 1.6, 2.1, 1.7, 1)], [(0, .8, "w", "u", "u", 1.0, 2.2, 1.6, 1)], [(.14 * k, .11, "@", "i", "@", 1.4 * 1.05 ** k, 1.7 * 1.05 ** k, 1.4 * 1.05 ** k, 1) for k in range(6)])[i]), 0)
    if i != 3: add(x, ray([(0, 400), (.75, 1250), (.85, 1200)], .85), 0, .15)
    else: add(x, cup(r, 1.1), .82, .35)
    return x


@line("auntie_gravity", "jump")
def _(r, i):
    x = np.zeros(secs(1.4))
    add(x, talk(r, "auntie_gravity", ([(0, 1.1, "w", "u", "u", .9, 1.9, 2.3, 1)], [(0, 1.05, "@", "a", "o", 1.2, 2.1, 1.5, 1)], [(0, .3, "@", "o", "o", 1.1, 1.4, 1.5, .8), (.32, .8, "o", "u", "i", 1.5, 2.1, 2.5, 1)])[i]), 0)      # this is where she's at home
    add(x, ray([(0, 350), (1.1, (1400, 900, 1600)[i])], 1.15), .05, .18)
    return x


@line("auntie_gravity", "ouch")
def _(r, i):
    x = np.zeros(secs(.7))
    add(x, talk(r, "auntie_gravity", ([(0, .22, "@", "u", "u", 1.7, 2.0, 1.3, 1)], [(0, .14, "@", "o", "@", 1.8, 1.9, 1.4, 1), (.18, .2, "m", "u", "@", 1.3, 1.2, .9, .7)], [(0, .3, "@", "i", "u", 1.5, 2.1, 1.3, 1)], [(0, .18, "@", "a", "@", 1.8, 1.7, 1.2, 1)])[i]), 0)
    for k in range(3): add(x, cup(r, (1, 1.15, .92)[k]), .03 + .07 * k, .40 - .08 * k)                       # mind the tea
    return x


@line("auntie_gravity", "win")
def _(r, i):
    x = np.zeros(secs(2.1))
    add(x, talk(r, "auntie_gravity", [(0, .3, "@", "o", "o", 1.2, 1.5, 1.4, .9), (.36, .95, "w", "u", "i", 1.4, 2.3, 2.0, 1)] if i == 0 else [(.17 * k, .13, "@", "i", "@", 1.5, 1.8, 1.4, 1) for k in range(4)] + [(.74, .7, "@", "o", "o", 1.4, 2.0, 1.6, 1)]), 0)
    add(x, ray([(0, 700), (.35, 1050), (.7, 1400)], .75), .55, .16)
    add(x, cup(r), 1.50, .45); add(x, cup(r, 1.12), 1.62, .35)       # cheers
    return x


@line("auntie_gravity", "lose")
def _(r, i):
    x = np.zeros(secs(1.6))
    add(x, talk(r, "auntie_gravity", [(0, .9, "@", "o", "u", 1.6, 1.2, .75, 1)] if i == 0 else [(0, .3, "@", "u", "u", 1.4, 1.3, 1.2, .9), (.36, .6, "@", "o", "m", 1.2, 1.0, .7, 1)]), 0)
    add(x, ray([(0, 800), (.9, 210)], .95), .05, .20)
    add(x, cup(r, .9), 1.12, .45)
    return x


for _who, _w in NEW.items():
    for _m, (_say, _n, _l, _gap, _note) in MOMENTS.items():
        fx(f"{_who}_{_m}", GROUP, f"{_w['name']} {_say}.", _n, _l, 1, _gap, 3, prio="high", apart=0 if _m == "ouch" else 4000, real=((.12, 2.6), (180, 3300), (0, 1.9), (.01, 2.2), "somebody you would recognize on the phone"), note=_note)(
            lambda r, i, f=LINES[_who, _m]: verb(f(r, i), room(rng("cabin"), .16, 3000, 5), .22))
