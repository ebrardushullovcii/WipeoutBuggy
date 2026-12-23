"""The ten drivers. No words, but you know with your eyes closed who is at the wheel: everybody has a throat, a height, a temper and one thing they always carry.

  Nana Nitro        an old lady who wobbles and cackles            goggles that snap
  Big Tuna          a very big chest: ho, hoy, ho                  a fishing reel
  DJ Coconut        sits in a coconut and speaks in beats          a record that scratches
  Captain Crumbs    a seagull with a rank                          a bosun's whistle, and fries
  Pinchy            the smallest voice of all, and very fast       two claws that click
  Professor Puddle  is under water, and delighted                  bubbles and a duck
  Tina Torque       short and sure of herself                      tape, and a spanner
  Lucky Lou         never quite sure                               a camera
  Sir Floats        noble, inside a tin helmet                     a swim ring
  Kevin             his voice still breaks. Um                     coffee"""
from effects import *
from effects import _thunk, _pop, _flap, _caw
from bosses import horns
from weapons import rubber, whistle
from weapons2 import gurgle, ratchet

GROUP = "Drivers"

WHO = {
    "nana_nitro": dict(name="Nana Nitro", f=345, small=1.24, breath=.26, rough=.022, trill=.30, trill_hz=7.5, open_q=.60, top=4600),
    "big_tuna": dict(name="Big Tuna", f=112, small=.80, breath=.16, rough=.016, trill=.0, trill_hz=9, open_q=.56, top=2700),
    "dj_coconut": dict(name="DJ Coconut", f=205, small=1.02, breath=.12, rough=.010, trill=.0, trill_hz=9, open_q=.58, top=3000),
    "captain_crumbs": dict(name="Captain Crumbs", f=520, small=1.30, breath=.22, rough=.03, trill=.45, trill_hz=46, open_q=.50, top=5200),
    "pinchy": dict(name="Pinchy", f=640, small=1.85, breath=.14, rough=.012, trill=.45, trill_hz=30, open_q=.60, top=5600),
    "professor_puddle": dict(name="Professor Puddle", f=178, small=.98, breath=.10, rough=.010, trill=.15, trill_hz=11, open_q=.62, top=1150),
    "tina_torque": dict(name="Tina Torque", f=222, small=1.16, breath=.05, rough=.008, trill=.0, trill_hz=9, open_q=.40, top=5200),
    "lucky_lou": dict(name="Lucky Lou", f=158, small=.97, breath=.30, rough=.014, trill=.0, trill_hz=9, open_q=.66, top=3300),
    "sir_floats": dict(name="Sir Floats", f=138, small=.92, breath=.10, rough=.006, trill=.18, trill_hz=5.6, open_q=.56, top=3000),
    "kevin": dict(name="Kevin the intern", f=228, small=1.10, breath=.24, rough=.030, trill=.0, trill_hz=9, open_q=.64, top=4200),
}


def mouth(who, x):
    """What the voice has to get through on its way out."""
    if who == "dj_coconut":                                        # a coconut, with a straw in it
        return .22 * x + 2.6 * bp(x, 400, 560, 3) + 1.9 * bp(x, 1000, 1180, 3)
    if who == "professor_puddle":                                  # a brass helmet, half full
        t = np.arange(len(x)) / SR
        return (lp(x, 800, 2) * 1.6 + .5 * bp(x, 420, 640)) * (.72 + .28 * np.sin(TAU * 13 * t + 2 * np.sin(TAU * 3.1 * t)))
    if who == "sir_floats":                                        # a visor
        y = np.zeros(len(x) + secs(.12))
        ir = modes([610, 1130, 1720, 2480], [.030, .024, .018, .012], [1, .8, .6, .4], .1, .0002)
        z = signal.fftconvolve(x, ir / np.sqrt((ir ** 2).sum()))[:len(y)]
        y[:len(z)] = z
        return .7 * x + .55 * y[:len(x)]
    if who == "tina_torque": return .5 * x + 2.2 * bp(x, 1750, 2500)      # straight through the nose, over a running engine
    if who == "big_tuna": return x + .7 * lp(x, 260)
    return x


def talk(r, who, syllables, high=1.0):
    """syllables: (start, length, first sound, vowel, last sound, heights at the start, middle and end, loudness)."""
    w = WHO[who]
    x = np.zeros(secs(max(s[0] + s[1] for s in syllables) + .12))
    for at, l, a, b, c, p0, p1, p2, v in syllables:
        f = w["f"] * high
        y = say(r, [(0, a), (min(.05, l * .3), b), (l * .75, b), (l, c)], [(0, f * p0), (l * .42, f * p1), (l, f * p2)], [(0, 0), (min(.03, l * .2), 1), (l * .72, .85), (l, 0)], l,
                w["small"], w["breath"], w["rough"], w["trill"], w["trill_hz"], w["open_q"])
        add(x, y, at, v)
    return mouth(who, lp(x, w["top"], 2))


def scratch(r, d=.22, f=1.0):
    """A hand on a record."""
    t = tline(d)
    s = np.sin(TAU * t / d * 1.5)
    q = 220 + 1500 * np.abs(s) * f
    return (svf(white(r, len(t)), q, 3)[1] * .7 + .5 * np.tanh(2 * np.sin(phase(q * .5)))) * np.abs(s) ** .5 * np.sin(np.pi * t / d) ** .3


def claws(r, n=2, gap=.07, f=1.0):
    x = np.zeros(secs(gap * n + .08))
    for k in range(n): add(x, modes(np.array([1450, 2300, 3300]) * f * (1, 1.17)[k % 2], [.022, .015, .010], [1, .7, .4], .06, .0001), gap * k, 1.0)
    return x


def shutter(r):
    x = np.zeros(secs(.14))
    add(x, modes([1500, 2400, 3600], [.012, .009, .006], [1, .7, .4], .04, .0001), 0, 1.0); add(x, modes([1100, 1900], [.014, .010], [1, .6], .05, .0002), .06, .8)
    return x


def tape(r, d=.30, f=1.0):
    """Rrrrrip."""
    t = tline(d)
    return bp(white(r, len(t)), 700 * f, 3400, 1) * (.25 + .75 * (np.sin(phase(glide([(0, 70), (d, 150)], d))) > 0)) * env([(0, .2), (.03, 1), (d - .02, .9), (d, 0)], d)


def slurp(r, d=.30):
    n = secs(d)
    g = np.maximum(lp(white(r, n + 4800), 34)[4800:], 0); g /= g.max()
    return svf(white(r, n), glide([(0, 700), (d, 1700)], d), 2.4)[1] * (.2 + .8 * g) * np.sin(np.pi * tline(d) / d) ** .5


def pipe(f, d=.5):
    """A bosun's whistle: up, warble, down."""
    t = tline(d)
    return np.sin(phase(glide([(0, f), (d * .25, f * 1.32), (d * .75, f * 1.32), (d, f * .95)], d) * (1 + .02 * np.sin(TAU * 24 * t)))) * env([(0, 0), (.02, 1), (d - .05, .9), (d, 0)], d)


MOMENTS = {
    "start": ("is at the wheel. For the driver screen and the first wave", 2, -20.5, 3000, "On the driver screen when picked, and once at the start of a round, 0.6 s after round_start begins"),
    "boost": ("boosts", 4, -22.5, 4000, "At the start of a boost, about every second time"),
    "jump": ("is in the air, and high up", 3, -22, 5000, "On jumps of more than 1.2 s, as soon as the car is on its way up"),
    "ouch": ("gets hit", 4, -21.5, 2500, "When the car loses health, about 1 hit in 3. Always at 30 health or less"),
    "win": ("has won", 2, -20, 0, "After the first bar of music_win, and behind the finish line"),
    "lose": ("has lost", 2, -21, 0, "1.5 s after music_lose begins, and after a lost race"),
}
LINES = {}


def line(who, moment):
    def deco(fn):
        LINES[who, moment] = fn
        return fn
    return deco


# ---------------------------------------------------------------- Nana Nitro

def cackle(r, who, n, at=0.0, gap=.105, h=1.0, fall=.97):
    return [(at + gap * k, .085, "@", "eia"[k % 3], "@", h * 1.05 * fall ** k, h * 1.32 * fall ** k, h * fall ** k, .95) for k in range(n)]


@line("nana_nitro", "start")
def _(r, i):
    x = np.zeros(secs(1.75))
    add(x, rubber(r, 330, .12, .2, .04), 0, .8); add(x, click(r, 1700), .02, .8)                               # goggles on
    if i == 0: add(x, talk(r, "nana_nitro", [(0, .24, "y", "u", "u", 1.0, 1.35, 1.3, .9), (.30, .52, "w", "u", "u", 1.1, 1.75, 1.45, 1)]), .22)
    else: add(x, talk(r, "nana_nitro", [(0, .16, "m", "a", "a", 1.0, 1.2, 1.0, .8)] + cackle(r, 0, 6, .24, h=1.1)), .22)
    return x


@line("nana_nitro", "boost")
def _(r, i):
    s = ([(0, .16, "w", "u", "u", 1, 1.2, 1.3, .8), (.17, .62, "w", "u", "u", 1.2, 2.0, 1.7, 1)], cackle(r, 0, 7, 0, .09, 1.15, 1.02), [(0, .75, "y", "i", "i", 1.0, 1.9, 2.1, 1)], [(0, .13, "@", "a", "@", 1.1, 1.4, 1.2, .9)] + cackle(r, 0, 5, .17, .10, 1.3))[i]
    return talk(r, "nana_nitro", s)


@line("nana_nitro", "jump")
def _(r, i):
    return talk(r, "nana_nitro", ([(0, .95, "w", "i", "i", 1.0, 2.1, 1.6, 1)], [(0, .14, "@", "o", "o", 1, 1.1, 1, .7), (.18, .85, "w", "u", "i", 1.1, 2.0, 2.2, 1)], [(0, .8, "y", "a", "u", 1.2, 2.0, 1.5, 1)] + cackle(r, 0, 3, .84, h=1.2))[i])


@line("nana_nitro", "ouch")
def _(r, i):
    return talk(r, "nana_nitro", ([(0, .22, "@", "o", "u", 1.5, 1.7, 1.0, 1)], [(0, .12, "@", "a", "@", 1.6, 1.8, 1.4, 1), (.17, .2, "m", "a", "@", 1.1, 1.2, .8, .7)], [(0, .30, "u", "i", "i", 1.2, 1.9, 1.3, 1)], [(0, .1, "@", "u", "@", 1.4, 1.5, 1.2, 1), (.14, .1, "@", "u", "@", 1.3, 1.4, 1.1, .8), (.28, .16, "m", "@", "@", 1, 1.1, .8, .6)])[i])


@line("nana_nitro", "win")
def _(r, i):
    s = [(0, .4, "w", "u", "u", 1.1, 1.9, 1.7, 1)] + cackle(r, 0, 9, .48, .10, 1.2, .985) if i == 0 else cackle(r, 0, 5, 0, .10, 1.0, 1.04) + [(.58, .85, "y", "i", "a", 1.2, 2.1, 1.7, 1)]
    return talk(r, "nana_nitro", s)


@line("nana_nitro", "lose")
def _(r, i):
    x = np.zeros(secs(1.35))
    for k in range((3, 2)[i]): add(x, svf(white(r, secs(.05)), 2300, 4)[1] * np.exp(-tline(.05) / .008), .17 * k, 1.6)      # tsk tsk
    add(x, talk(r, "nana_nitro", [(0, .55, "@", "o", "m", 1.15, 1.0, .72, .9)]), (.55, .40)[i])
    return x


# ---------------------------------------------------------------- Big Tuna

HO = lambda n, at=0.0, gap=.19, h=1.0: [(at + gap * k, .15, "@", "o", "@", h * 1.2 * .95 ** k, h * 1.35 * .95 ** k, h * .95 ** k, 1 - .06 * k) for k in range(n)]


@line("big_tuna", "start")
def _(r, i):
    x = np.zeros(secs(1.6))
    add(x, ratchet(r, .36, 11, 1500), 0, .55)
    add(x, talk(r, "big_tuna", [(0, .2, "@", "a", "a", 1, 1.2, 1.1, .8), (.24, .62, "@", "o", "i", 1.1, 1.75, 1.2, 1)] if i == 0 else HO(4)), .42)
    return x


@line("big_tuna", "boost")
def _(r, i):
    x = np.zeros(secs(1.1))
    add(x, talk(r, "big_tuna", ([(0, .55, "@", "o", "i", 1.1, 1.9, 1.5, 1)], HO(3, 0, .15, 1.2), [(0, .18, "@", "e", "e", 1.2, 1.5, 1.4, .9), (.2, .5, "@", "a", "o", 1.3, 1.8, 1.3, 1)], [(0, .7, "w", "o", "a", 1.0, 1.8, 1.9, 1)])[i]), 0)
    if i % 2: add(x, ratchet(r, .3, 12, 1700), .45, .4)
    return x


@line("big_tuna", "jump")
def _(r, i):
    return talk(r, "big_tuna", ([(0, 1.0, "w", "o", "o", .9, 2.0, 1.5, 1)], [(0, .9, "@", "a", "u", 1.0, 1.9, 2.1, 1)], [(0, .3, "w", "o", "o", 1, 1.3, 1.2, .8), (.36, .75, "w", "o", "a", 1.2, 2.1, 1.7, 1)])[i])


@line("big_tuna", "ouch")
def _(r, i):
    x = np.zeros(secs(.6))
    add(x, talk(r, "big_tuna", ([(0, .24, "@", "u", "m", 1.7, 1.4, .8, 1)], [(0, .18, "@", "o", "m", 1.5, 1.3, .8, 1)], [(0, .32, "@", "a", "u", 1.4, 1.7, 1.0, 1)], [(0, .14, "@", "@", "m", 1.6, 1.3, .9, 1), (.2, .24, "m", "m", "m", 1.0, 1.1, .8, .6)])[i]), 0)
    if i % 2 == 0: add(x, _thunk(r, .15, 1.6), 0, .3)              # there is a lot of him
    return x


@line("big_tuna", "win")
def _(r, i):
    x = np.zeros(secs(2.0))
    add(x, talk(r, "big_tuna", (HO(3, 0, .17, 1.1) + [(.56, .8, "@", "a", "a", 1.3, 1.9, 1.6, 1)]) if i == 0 else ([(0, .6, "@", "o", "i", 1.2, 1.9, 1.6, 1)] + HO(5, .7, .18, 1.15))), 0)
    add(x, ratchet(r, .45, 15, 1600), 1.45 if i == 0 else .3, .4)
    return x


@line("big_tuna", "lose")
def _(r, i):
    x = np.zeros(secs(1.5))
    add(x, talk(r, "big_tuna", [(0, .85, "@", "a", "o", 1.35, 1.1, .75, 1)] if i == 0 else [(0, .3, "m", "m", "m", 1.1, 1.0, .9, .8), (.36, .6, "@", "o", "m", 1.2, 1.0, .72, 1)]), 0)
    add(x, plop(r, 330, .12, 1.4), 1.12, .55)                      # it got away
    return x


# ---------------------------------------------------------------- DJ Coconut

def beatbox(r, pattern, step=.09375):
    x = np.zeros(secs(step * len(pattern) + .2))
    for k, c in enumerate(pattern):
        if c == "b": add(x, modes([72, 145], [.07, .04], [1, .5], .14, .001) + .4 * np.sin(phase(70 + 120 * np.exp(-tline(.14) / .02))) * np.exp(-tline(.14) / .05), step * k, 1.3)
        if c == "k": add(x, bp(white(r, secs(.09)), 900, 3600) * np.exp(-tline(.09) / .022), step * k, .9)
        if c == "t": add(x, hp(white(r, secs(.03)), 3500) * np.exp(-tline(.03) / .006), step * k, .35)
    return x


@line("dj_coconut", "start")
def _(r, i):
    x = np.zeros(secs(1.6))
    add(x, scratch(r, .24), 0, .7); add(x, scratch(r, .16, 1.3), .26, .6)
    add(x, talk(r, "dj_coconut", [(0, .16, "y", "e", "e", 1.1, 1.3, 1.1, .9), (.19, .42, "y", "e", "a", 1.2, 1.55, 1.0, 1)] if i == 0 else [(0, .12, "@", "o", "o", 1.2, 1.3, 1.2, .9), (.1875, .12, "@", "o", "o", 1.2, 1.3, 1.2, .9), (.375, .45, "w", "o", "u", 1.3, 1.8, 1.2, 1)]), .47)
    return x


@line("dj_coconut", "boost")
def _(r, i):
    if i == 1: return beatbox(r, "b.kb..k.bbk")
    x = np.zeros(secs(1.0))
    if i == 0: add(x, talk(r, "dj_coconut", [(.1875 * k, .13, "@", "o", "u", 1.1 * 1.09 ** k, 1.35 * 1.09 ** k, 1.2 * 1.09 ** k, 1) for k in range(4)]), 0)
    if i == 2: add(x, scratch(r, .30, 1.4), 0, .8); add(x, talk(r, "dj_coconut", [(0, .5, "w", "u", "u", 1.2, 2.0, 2.1, 1)]), .28)
    if i == 3: add(x, talk(r, "dj_coconut", [(0, .12, "y", "e", "@", 1.4, 1.5, 1.4, 1), (.1875, .12, "y", "e", "@", 1.4, 1.5, 1.4, 1), (.375, .4, "y", "e", "a", 1.5, 1.9, 1.3, 1)]), 0)
    return x


@line("dj_coconut", "jump")
def _(r, i):
    x = np.zeros(secs(1.3))
    if i == 0: add(x, talk(r, "dj_coconut", [(0, 1.05, "w", "u", "u", .8, 1.7, 2.6, 1)]), 0)                   # like a filter going up
    if i == 1:
        for k in range(8): add(x, talk(r, "dj_coconut", [(0, .075, "@", "a", "@", 1.1 * 1.07 ** k, 1.2 * 1.07 ** k, 1.1 * 1.07 ** k, 1)]), (.14 * k * (1 - .035 * k)))
    if i == 2: add(x, talk(r, "dj_coconut", [(0, .8, "w", "o", "i", 1.0, 1.9, 2.1, 1)]), 0); add(x, beatbox(r, "k.kk", .07), .85, .7)
    return x


@line("dj_coconut", "ouch")
def _(r, i):
    x = np.zeros(secs(.75))
    if i < 2:                                                      # the needle jumps
        y = talk(r, "dj_coconut", [(0, .11, "@", "a", "u", 1.6, 1.7, 1.4, 1)], (1, .85)[i])
        for k in range((3, 4)[i]): add(x, y[:secs(.12)], .13 * k, 1 - .12 * k); add(x, click(r, 1500), .13 * k, .4)
    else: add(x, scratch(r, .14, .8), 0, .8); add(x, talk(r, "dj_coconut", [(0, .3, "@", "o", "u", (1.7, 1.4)[i - 2], 1.5, .9, 1)]), .12)
    return x


@line("dj_coconut", "win")
def _(r, i):
    x = np.zeros(secs(2.2))
    add(x, beatbox(r, ("b.t.k.b.b.t.k.kk", "b.bbk.t.bb.bk.t.")[i]), 0, 1.0)
    add(x, talk(r, "dj_coconut", [(.375, .3, "y", "e", "a", 1.3, 1.6, 1.2, 1), (1.125, .16, "@", "a", "a", 1.4, 1.6, 1.5, 1), (1.40, .6, "w", "u", "u", 1.5, 2.1, 1.7, 1)]), 0)
    return x


@line("dj_coconut", "lose")
def _(r, i):
    d = 1.4                                                        # somebody pulled the plug
    t = tline(d)
    f = glide([(0, 392), (.3, 370), (d, 45)], d)
    x = np.tanh(2 * np.sin(phase(f))) * .5 + .4 * np.sin(phase(1.5 * f))
    x = lp(x, 1500) * env([(0, 0), (.02, 1), (1.1, .7), (d, 0)], d) * (.75 + .25 * np.sin(phase(f / 40)))
    y = np.zeros(secs(1.7)); add(y, x, 0, .7)
    add(y, talk(r, "dj_coconut", [(0, .45, "@", ("o", "a")[i], "u", 1.1, .9, .6, 1)]), 1.05)
    return y


# ---------------------------------------------------------------- Captain Crumbs

def gull(r, seq, f=1.0):
    """seq: (start, length, height, loudness)."""
    x = np.zeros(secs(max(a + l for a, l, _, _ in seq) + .08))
    for a, l, h, v in seq: add(x, _caw(r, 640 * h * f, l, .4), a, v)
    return x


@line("captain_crumbs", "start")
def _(r, i):
    x = np.zeros(secs(1.6))
    add(x, pipe((1150, 1300)[i], .55), 0, .30)                     # captain on deck
    add(x, gull(r, [(0, .22, 1.0, .9), (.28, .42, 1.2, 1)] if i == 0 else [(0, .12, 1.1, .8), (.16, .12, 1.1, .8), (.32, .45, .95, 1)]), .62)
    return x


@line("captain_crumbs", "boost")
def _(r, i):
    x = np.zeros(secs(.95))
    add(x, gull(r, ([(.10 * k, .085, 1.05 * 1.05 ** k, 1) for k in range(6)], [(0, .55, 1.3, 1)], [(0, .14, 1.0, .9), (.17, .14, 1.15, .9), (.34, .35, 1.35, 1)], [(.13 * k, .11, (1.3, 1.1)[k % 2], 1) for k in range(5)])[i]), 0)
    for k in range(4): add(x, _flap(r, 1.4, .06), .05 + .13 * k, .4)
    return x


@line("captain_crumbs", "jump")
def _(r, i):
    x = np.zeros(secs(1.35))
    add(x, gull(r, ([(0, .95, 1.25, 1)], [(0, .2, 1.0, .8), (.26, .8, 1.4, 1)], [(.17 * k, .15, 1.0 + .08 * k, 1) for k in range(6)])[i]), 0)
    for k in range(9): add(x, _flap(r, 1.3, .06), .05 + .11 * k, .55)                                        # he remembers that he can fly
    return x


@line("captain_crumbs", "ouch")
def _(r, i):
    x = np.zeros(secs(.6))
    add(x, gull(r, ([(0, .10, 1.5, 1)], [(0, .16, 1.35, 1)], [(0, .08, 1.5, 1), (.11, .14, 1.2, .8)], [(0, .24, 1.6, 1)])[i]), 0); add(x, _flap(r, 1.5, .07), .04, .7)
    return x


@line("captain_crumbs", "win")
def _(r, i):
    x = np.zeros(secs(2.0))
    add(x, gull(r, [(.12 * k, .10, 1.25 * (.97, 1.02)[i] ** k, 1) for k in range(8)] + [(1.05, .4, 1.3, 1)]), 0)
    for k in range(3): add(x, crunch(r, .08, env([(0, 1500), (.08, 300)], .08), 900, 3300), 1.55 + .11 * k, .8)      # fries for the whole crew. The crew is him
    return x


@line("captain_crumbs", "lose")
def _(r, i):
    x = np.zeros(secs(1.5))
    add(x, gull(r, [(0, .75, .85, 1)] if i == 0 else [(0, .3, 1.0, .8), (.36, .55, .75, 1)]), 0)
    y = pipe(1150, .5)[::-1]; add(x, y * np.linspace(1, .3, len(y)), .92, .20)
    return x


# ---------------------------------------------------------------- Pinchy

YI = lambda n, at=0.0, gap=.075, h=1.0, up=1.0: [(at + gap * k, .065, "y", "ia"[k % 2], "i", h * up ** k, h * 1.2 * up ** k, h * up ** k, 1) for k in range(n)]


@line("pinchy", "start")
def _(r, i):
    x = np.zeros(secs(1.2))
    add(x, claws(r, 2), 0, .9); add(x, claws(r, 2), .20, .9)
    add(x, talk(r, "pinchy", [(0, .1, "@", "o", "a", 1, 1.2, 1.1, .9), (.13, .3, "@", "a", "i", 1.1, 1.6, 1.3, 1)] if i == 0 else YI(4, 0, .08) + [(.34, .25, "y", "a", "a", 1.2, 1.5, 1.0, 1)]), .42)
    return x


@line("pinchy", "boost")
def _(r, i):
    x = np.zeros(secs(.9))
    add(x, talk(r, "pinchy", (YI(8, 0, .072, 1.0, 1.03), [(0, .5, "y", "i", "i", 1.0, 1.6, 1.8, 1)], YI(3, 0, .08) + [(.26, .4, "y", "a", "a", 1.3, 1.7, 1.3, 1)], YI(6, 0, .09, 1.35, .97))[i]), 0); add(x, claws(r, 3 + i % 2, .06, 1.1), .05, .5)
    return x


@line("pinchy", "jump")
def _(r, i):
    x = np.zeros(secs(1.15))
    add(x, talk(r, "pinchy", ([(0, .9, "w", "i", "i", .9, 1.7, 1.4, 1)], YI(12, 0, .078, .9, 1.04), [(0, .7, "w", "a", "i", 1.0, 1.6, 1.9, 1)])[i]), 0)
    return x


@line("pinchy", "ouch")
def _(r, i):
    x = np.zeros(secs(.5))
    add(x, talk(r, "pinchy", ([(0, .12, "@", "i", "@", 1.7, 1.6, 1.0, 1)], [(0, .2, "@", "a", "i", 1.5, 1.7, 1.1, 1)], YI(3, 0, .07, 1.6, .85), [(0, .16, "@", "u", "i", 1.3, 1.8, 1.4, 1)])[i]), 0); add(x, claws(r, 1, .05, .85), 0, .8)
    return x


@line("pinchy", "win")
def _(r, i):
    x = np.zeros(secs(1.7))
    for k in range(6): add(x, claws(r, 1, .05, (1, 1.2)[k % 2]), .1875 * k, .9)                               # a flamenco, more or less
    add(x, talk(r, "pinchy", YI(5, .1, .09, 1.1, 1.05) + [(.62, .7, "y", "a", "i", 1.3, 1.8, 1.5, 1)] if i == 0 else [(.1, .3, "@", "o", "e", 1.1, 1.6, 1.4, 1), (.5, .8, "@", "o", "e", 1.2, 1.8, 1.3, 1)]), 0)
    return x


@line("pinchy", "lose")
def _(r, i):
    x = np.zeros(secs(1.1))
    add(x, talk(r, "pinchy", [(0, .6, "y", "i", "u", 1.2, 1.0, .6, 1)] if i == 0 else [(0, .2, "@", "o", "o", 1.1, 1.0, .9, .8), (.26, .42, "@", "o", "u", 1.0, .8, .55, 1)]), 0); add(x, claws(r, 1, .05, .7), .78, .8)
    return x


# ---------------------------------------------------------------- Professor Puddle

def wet(r, x, n=5, v=.6):
    """Everything he says comes with bubbles."""
    y = np.concatenate([x, np.zeros(secs(.25))])
    for k in range(n): add(y, plop(r, r.uniform(300, 720), .08, 2.0), r.uniform(.02, max(.05, len(x) / SR - .02)) + .10, v * r.uniform(.5, 1))
    return y


@line("professor_puddle", "start")
def _(r, i):
    x = np.zeros(secs(1.7))
    add(x, gurgle(r, .35, 240, 460, 14), 0, .7)
    add(x, wet(r, talk(r, "professor_puddle", [(0, .22, "m", "m", "m", 1.0, 1.2, 1.1, .8), (.30, .55, "@", "a", "a", 1.2, 1.8, 1.5, 1)] if i == 0 else [(0, .16, "@", "a", "a", 1.0, 1.2, 1.1, .8), (.2, .6, "@", "a", "@", 1.4, 2.0, 1.5, 1)])), .34)
    add(x, squeak(r, [(0, 560), (.05, 740), (.13, 520)], .14, .12, 1250), 1.28, .5)                          # the duck agrees
    return x


@line("professor_puddle", "boost")
def _(r, i):
    return wet(r, talk(r, "professor_puddle", ([(0, .6, "u", "u", "i", 1.0, 1.9, 2.1, 1)], [(0, .14, "@", "a", "a", 1.3, 1.5, 1.4, .9), (.16, .14, "@", "a", "a", 1.5, 1.7, 1.6, .9), (.32, .35, "@", "a", "a", 1.7, 2.1, 1.7, 1)], [(0, .7, "w", "o", "u", 1.2, 2.0, 1.6, 1)], [(0, .2, "@", "o", "o", 1.4, 1.7, 1.6, 1), (.24, .42, "@", "o", "o", 1.6, 2.1, 1.5, 1)])[i]), 7, .8)


@line("professor_puddle", "jump")
def _(r, i):
    return wet(r, talk(r, "professor_puddle", ([(0, 1.0, "w", "u", "i", 1.0, 2.0, 2.3, 1)], [(0, .25, "m", "m", "m", 1, 1.3, 1.5, .8), (.3, .75, "@", "a", "a", 1.4, 2.2, 1.7, 1)], [(0, .9, "@", "o", "u", 1.1, 2.2, 1.5, 1)])[i]), 10, .8)


@line("professor_puddle", "ouch")
def _(r, i):
    x = np.zeros(secs(.7))
    add(x, modes([530, 1240, 1960], [.09, .06, .04], [1, .6, .4], .18, .0004), 0, .7)                         # the helmet
    add(x, wet(r, talk(r, "professor_puddle", ([(0, .2, "@", "u", "u", 1.8, 1.6, 1.0, 1)], [(0, .12, "@", "o", "@", 1.9, 1.7, 1.3, 1)], [(0, .3, "@", "a", "u", 1.6, 1.9, 1.0, 1)], [(0, .1, "@", "u", "@", 1.6, 1.7, 1.4, 1), (.13, .14, "@", "u", "@", 1.4, 1.5, 1.0, .8)])[i]), 4, .9), .02)
    return x


@line("professor_puddle", "win")
def _(r, i):
    x = np.zeros(secs(2.0))
    add(x, wet(r, talk(r, "professor_puddle", [(0, .16, "y", "u", "u", 1.2, 1.4, 1.3, .9), (.2, .3, "r", "i", "i", 1.5, 1.9, 1.8, 1), (.54, .75, "@", "a", "a", 1.7, 2.1, 1.6, 1)] if i == 0 else [(.17 * k, .13, "@", "a", "@", 1.3 * 1.05 ** k, 1.6 * 1.05 ** k, 1.3 * 1.05 ** k, 1) for k in range(7)]), 12, .8), 0)
    for k in range(2): add(x, squeak(r, [(0, 560), (.05, 760), (.12, 540)], .13, .12, 1250), 1.45 + .17 * k, .55)
    return x


@line("professor_puddle", "lose")
def _(r, i):
    x = np.zeros(secs(1.6))
    add(x, wet(r, talk(r, "professor_puddle", [(0, .7, "@", "o", "u", 1.4, 1.1, .7, 1)] if i == 0 else [(0, .25, "m", "m", "m", 1.2, 1.1, 1.0, .8), (.32, .5, "m", "m", "m", 1.0, .9, .65, 1)]), 6), 0)
    add(x, svf(white(r, secs(.6)), glide([(0, 2300), (.6, 900)], .6), 2)[1] * env([(0, 0), (.04, 1), (.6, 0)], .6), .85, .35)      # psssh: the leak
    return x


# ---------------------------------------------------------------- Tina Torque

SPANNER = lambda f=1.0: modes(np.array([1320, 2140, 3180, 4300]) * f, [.18, .13, .08, .05], [1, .7, .4, .2], .3, .0002)


def with_tape(r, i, syllables):
    """She never lets go of the roll."""
    y = talk(r, "tina_torque", syllables)
    x = np.zeros(len(y) + secs(.28))
    add(x, y, 0)
    if i % 2 == 0: add(x, tape(r, .22, (1, 1, 1.15, 1)[i]), len(y) / SR - .06, .6)
    else: add(x, SPANNER((1, 1.1, 1, .95)[i]), len(y) / SR - .06, .6)
    return x


@line("tina_torque", "start")
def _(r, i):
    x = np.zeros(secs(1.35))
    add(x, tape(r, .30), 0, .7); add(x, SPANNER((1, 1.1)[i]), .36, .5)
    add(x, talk(r, "tina_torque", [(0, .15, "@", "o", "o", 1.0, 1.2, 1.1, .9), (.18, .34, "@", "e", "i", 1.2, 1.5, 1.1, 1)] if i == 0 else [(0, .36, "@", "a", "@", 1.1, 1.45, .95, 1)]), .46)
    return x


@line("tina_torque", "boost")
def _(r, i):
    return with_tape(r, i, ([(0, .14, "@", "e", "i", 1.2, 1.4, 1.3, .9), (.16, .42, "y", "a", "a", 1.3, 1.75, 1.3, 1)], [(0, .32, "@", "a", "@", 1.3, 1.6, 1.0, 1)], [(0, .55, "y", "e", "a", 1.1, 1.7, 1.4, 1)], [(0, .12, "@", "o", "@", 1.2, 1.3, 1.1, .9), (.15, .12, "@", "o", "@", 1.3, 1.4, 1.2, .9), (.30, .36, "@", "o", "o", 1.4, 1.8, 1.4, 1)])[i])


@line("tina_torque", "jump")
def _(r, i):
    return with_tape(r, i, ([(0, .85, "w", "u", "u", 1.0, 1.8, 1.4, 1)], [(0, .12, "@", "a", "@", 1.2, 1.4, 1.2, .9), (.17, .7, "y", "i", "a", 1.3, 1.9, 1.4, 1)], [(0, .8, "y", "e", "e", 1.1, 1.8, 1.9, 1)])[i])


@line("tina_torque", "ouch")
def _(r, i):
    x = np.zeros(secs(.75))
    add(x, talk(r, "tina_torque", ([(0, .14, "@", "a", "@", 1.4, 1.5, 1.0, 1)], [(0, .18, "@", "o", "i", 1.2, 1.5, 1.1, 1)], [(0, .12, "@", "e", "@", 1.5, 1.4, 1.0, 1)], [(0, .24, "@", "a", "u", 1.3, 1.6, 1.0, 1)])[i]), 0)
    if i != 1: add(x, tape(r, .20, (1, 1, 1.15, .9)[i]), .28, .65)  # already fixed
    return x


@line("tina_torque", "win")
def _(r, i):
    x = np.zeros(secs(1.7))
    add(x, talk(r, "tina_torque", [(0, .7, "y", "e", "e", 1.2, 1.8, 1.5, 1), (.82, .16, "@", "a", "@", 1.3, 1.5, 1.2, .9), (1.02, .16, "@", "a", "@", 1.3, 1.5, 1.2, .9)] if i == 0 else [(0, .2, "w", "u", "u", 1.2, 1.5, 1.4, .9), (.24, .85, "w", "u", "u", 1.4, 1.95, 1.6, 1)]), 0)
    for k in range(2): add(x, SPANNER(1 + .12 * k), 1.24 + .13 * k, .55)
    return x


@line("tina_torque", "lose")
def _(r, i):
    x = np.zeros(secs(1.4))
    add(x, talk(r, "tina_torque", [(0, .5, "@", "a", "@", 1.1, .95, .7, 1)] if i == 0 else [(0, .14, "@", "@", "@", 1.1, 1.0, .9, .8), (.2, .45, "@", "o", "@", 1.0, .9, .68, 1)]), 0)
    for k, at in enumerate((.80, .95, 1.04)): add(x, SPANNER(.9 + .04 * k), at, .7 * .6 ** k)                  # and down goes the spanner
    return x


# ---------------------------------------------------------------- Lucky Lou

@line("lucky_lou", "start")
def _(r, i):
    x = np.zeros(secs(1.8))
    add(x, talk(r, "lucky_lou", [(0, .55, "@", "@", "m", 1.0, .95, .9, .8), (.72, .5, "@", "o", "o", 1.1, 1.6, 1.2, 1)] if i == 0 else [(0, .3, "@", "@", "@", 1.0, 1.05, .95, .7), (.42, .16, "@", "e", "e", 1.1, 1.4, 1.5, .9), (.64, .4, "@", "e", "e", 1.2, 1.3, 1.8, 1)]), 0)
    add(x, shutter(r), 1.38, .9)
    return x


@line("lucky_lou", "boost")
def _(r, i):
    return talk(r, "lucky_lou", ([(.24 * k, .20, "w", "o", "a", 1.0 * 1.18 ** k, 1.35 * 1.18 ** k, 1.15 * 1.18 ** k, .8 + .1 * k) for k in range(3)], [(0, .8, "@", "a", "a", 1.0, 1.5, 2.2, 1)], [(0, .2, "@", "@", "@", 1, 1, 1, .6), (.26, .5, "w", "o", "a", 1.2, 1.9, 1.7, 1)], [(0, .14, "@", "o", "@", 1.3, 1.5, 1.4, .9), (.18, .55, "w", "a", "u", 1.4, 2.0, 1.6, 1)])[i])


@line("lucky_lou", "jump")
def _(r, i):
    x = np.zeros(secs(1.35))
    add(x, talk(r, "lucky_lou", ([(0, 1.0, "@", "a", "a", 1.0, 1.7, 2.4, 1)], [(0, .9, "w", "o", "a", 1.0, 2.0, 2.2, 1)], [(0, .3, "@", "@", "a", 1, 1.1, 1.4, .7), (.32, .8, "@", "a", "i", 1.5, 2.1, 2.3, 1)])[i]), 0)
    for k in range(2 + i % 2): add(x, shutter(r), .55 + .21 * k, .7)                                          # what a view
    return x


@line("lucky_lou", "ouch")
def _(r, i):
    return talk(r, "lucky_lou", ([(.15 * k, .12, "@", "a", "u", 1.8 * .95 ** k, 1.7 * .95 ** k, 1.2 * .95 ** k, 1 - .1 * k) for k in range(3)], [(0, .4, "@", "a", "u", 1.6, 2.0, 1.1, 1)], [(0, .14, "@", "a", "@", 1.9, 1.8, 1.4, 1), (.2, .3, "@", "@", "@", 1.1, 1.0, .9, .6)], [(.13 * k, .1, "@", "o", "@", 1.7, 1.8, 1.4, 1) for k in range(4)])[i])      # the sunburn


@line("lucky_lou", "win")
def _(r, i):
    x = np.zeros(secs(2.1))
    add(x, talk(r, "lucky_lou", [(0, .22, "@", "@", "@", 1.0, 1.1, 1.3, .7), (.36, .3, "m", "i", "i", 1.3, 1.7, 2.1, .9), (.85, .8, "@", "a", "a", 1.5, 2.1, 1.6, 1)] if i == 0 else [(0, .4, "@", "o", "o", 1.2, 1.8, 1.4, 1), (.5, .16, "@", "a", "@", 1.4, 1.7, 1.3, 1), (.7, .16, "@", "a", "@", 1.4, 1.7, 1.3, 1), (.9, .6, "@", "a", "a", 1.5, 2.0, 1.4, 1)]), 0)
    for k in range(3): add(x, shutter(r), 1.62 + .13 * k, .8)
    return x


@line("lucky_lou", "lose")
def _(r, i):
    x = np.zeros(secs(1.7))
    add(x, talk(r, "lucky_lou", [(0, .8, "@", "o", "@", 1.2, 1.0, .75, 1)] if i == 0 else [(0, .3, "@", "@", "@", 1.0, .95, .9, .7), (.44, .55, "@", "o", "m", 1.1, .9, .7, 1)]), 0)
    y = np.abs(wobble(r, secs(.5), 30)) * bp(white(r, secs(.5)), 700, 3300, 1) * env([(0, 0), (.1, 1), (.4, .6), (.5, 0)], .5); add(x, y, 1.05, .30)      # so where on the map is this?
    return x


# ---------------------------------------------------------------- Sir Floats

def ring_squeak(r, f=1.0):
    return squeak(r, [(0, 380 * f), (.07, 560 * f), (.17, 430 * f)], .18, .3, 1100)


@line("sir_floats", "start")
def _(r, i):
    x = np.zeros(secs(1.95))
    for k, (m, at, l) in enumerate(((67, 0, .12), (67, .15, .10), (74, .28, .34))): add(x, hp(horns((m,), l, r), 420), at, .26)      # his own trumpet
    add(x, talk(r, "sir_floats", [(0, .18, "m", "o", "@", 1.0, 1.1, 1.0, .8), (.22, .85, "@", "o", "@", 1.2, 1.5, 1.35, 1)] if i == 0 else [(0, .3, "@", "a", "a", 1.0, 1.35, 1.2, .9), (.34, .7, "@", "a", "a", 1.3, 1.8, 1.4, 1)]), .68)
    return x


@line("sir_floats", "boost")
def _(r, i):
    x = np.zeros(secs(1.15))
    add(x, talk(r, "sir_floats", ([(0, .95, "@", "a", "a", 1.2, 1.7, 1.75, 1)], [(0, .2, "@", "a", "a", 1.1, 1.4, 1.2, .9), (.24, .6, "@", "a", "a", 1.4, 1.9, 1.6, 1)], [(0, .75, "@", "o", "o", 1.2, 1.8, 1.5, 1)], [(0, .16, "@", "e", "@", 1.2, 1.4, 1.3, .9), (.2, .7, "@", "a", "e", 1.4, 1.9, 1.7, 1)])[i]), 0)
    if i % 2 == 0: add(x, ring_squeak(r, 1.1), .1, .3)
    return x


@line("sir_floats", "jump")
def _(r, i):
    x = np.zeros(secs(1.3))
    add(x, talk(r, "sir_floats", ([(0, 1.05, "@", "o", "o", 1.0, 1.9, 1.5, 1)], [(0, .95, "@", "a", "i", 1.1, 1.9, 2.1, 1)], [(0, .3, "@", "o", "o", 1.1, 1.4, 1.3, .8), (.34, .75, "@", "o", "o", 1.4, 2.0, 1.6, 1)])[i]), 0); add(x, ring_squeak(r, .9), .02, .4)
    return x


@line("sir_floats", "ouch")
def _(r, i):
    x = np.zeros(secs(.75))
    add(x, ring_squeak(r, (1, 1.15, .9, 1.3)[i]), 0, .9); add(x, modes([610, 1130, 1720], [.05, .04, .03], [1, .7, .4], .12, .0003), 0, .6)
    add(x, talk(r, "sir_floats", ([(0, .22, "@", "a", "@", 1.7, 1.6, 1.0, 1)], [(0, .14, "@", "a", "u", 1.4, 1.6, 1.3, 1), (.18, .24, "@", "e", "e", 1.5, 1.6, 1.0, 1)], [(0, .35, "@", "o", "o", 1.5, 1.8, 1.0, 1)], [(0, .16, "@", "@", "@", 1.6, 1.4, 1.0, 1)])[i]), .03)
    return x


@line("sir_floats", "win")
def _(r, i):
    x = np.zeros(secs(2.3))
    for k, (m, at, l) in enumerate(((67, 0, .12), (71, .14, .12), (74, .28, .12), (79, .42, .55))): add(x, hp(horns((m,), l, r), 420), at, .26)
    add(x, talk(r, "sir_floats", [(0, .22, "@", "a", "a", 1.1, 1.3, 1.2, .9), (.27, 1.0, "@", "a", "a", 1.4, 1.95, 1.7, 1)] if i == 0 else [(.2 * k, .15, "@", "a", "@", 1.3, 1.55, 1.2, 1) for k in range(3)] + [(.62, .65, "@", "a", "a", 1.4, 1.8, 1.4, 1)]), .88)
    return x


@line("sir_floats", "lose")
def _(r, i):
    x = np.zeros(secs(1.8))
    add(x, talk(r, "sir_floats", [(0, .85, "@", "o", "@", 1.4, 1.2, .8, 1)] if i == 0 else [(0, .3, "@", "a", "@", 1.3, 1.2, 1.0, .9), (.36, .6, "@", "a", "@", 1.1, .95, .7, 1)]), 0)
    d = .7; t = tline(d)                                           # his ring is losing air
    add(x, svf(np.tanh(3 * np.sin(phase(glide([(0, 420), (d, 170)], d) * (1 + .1 * np.sin(TAU * 17 * t))))) * .5 + white(r, len(t)) * .4, glide([(0, 1500), (d, 700)], d), 2)[1] * env([(0, 0), (.05, 1), (d, 0)], d), .98, .45)
    return x


# ---------------------------------------------------------------- Kevin the intern

@line("kevin", "start")
def _(r, i):
    x = np.zeros(secs(1.75))
    add(x, slurp(r, .32), 0, .5)
    add(x, talk(r, "kevin", [(0, .28, "@", "@", "m", 1.0, 1.0, .95, .7), (.44, .18, "@", "o", "o", 1.1, 1.2, 1.1, .8), (.64, .32, "@", "e", "i", 1.2, 1.5, 2.1, 1)] if i == 0 else [(0, .16, "@", "@", "m", 1.0, 1.0, 1.0, .7), (.26, .16, "@", "@", "m", 1.05, 1.05, 1.0, .7), (.56, .34, "m", "i", "i", 1.3, 1.6, 2.3, 1)]), .42)      # me?
    return x


@line("kevin", "boost")
def _(r, i):
    # his voice breaks, right in the middle
    return talk(r, "kevin", ([(0, .28, "@", "a", "a", 1.1, 1.4, 1.5, .9), (.28, .45, "a", "a", "a", 2.5, 2.7, 1.7, 1)], [(.13 * k, .11, "@", "o", "@", 1.3 + .1 * k, 1.5 + .1 * k, 1.3 + .1 * k, 1) for k in range(5)], [(0, .22, "w", "o", "o", 1.0, 1.3, 1.4, .9), (.23, .4, "o", "a", "a", 2.4, 2.6, 2.1, 1)], [(0, .7, "@", "i", "i", 1.4, 2.1, 2.6, 1)])[i])


@line("kevin", "jump")
def _(r, i):
    return talk(r, "kevin", ([(.12 * k, .105, "m", "o", "o", 1.2 * 1.06 ** k, 1.45 * 1.06 ** k, 1.3 * 1.06 ** k, 1) for k in range(9)], [(0, .4, "@", "a", "a", 1.1, 1.5, 1.7, .9), (.4, .3, "a", "a", "a", 2.7, 2.8, 2.6, 1), (.7, .3, "a", "a", "a", 1.7, 1.6, 1.3, .9)], [(0, .2, "@", "@", "@", 1, 1, 1, .7), (.28, .75, "@", "a", "i", 1.5, 2.4, 2.8, 1)])[i])


@line("kevin", "ouch")
def _(r, i):
    return talk(r, "kevin", ([(0, .16, "@", "a", "u", 1.8, 1.9, 1.2, 1), (.24, .16, "@", "o", "o", 1.1, 1.2, 1.0, .8), (.41, .18, "r", "i", "i", 1.2, 1.4, 1.2, .8)], [(0, .24, "@", "a", "u", 1.5, 2.5, 1.4, 1)], [(0, .12, "@", "o", "@", 2.4, 2.3, 1.6, 1)], [(0, .14, "@", "u", "@", 1.7, 1.6, 1.2, 1), (.22, .26, "@", "@", "m", 1.0, 1.0, .9, .6)])[i])      # ow. Sorry!


@line("kevin", "win")
def _(r, i):
    x = np.zeros(secs(2.0))
    add(x, talk(r, "kevin", [(0, .18, "w", "e", "e", 1.1, 1.2, 1.1, .8), (.26, .34, "w", "a", "a", 1.3, 1.7, 2.2, .9), (.85, .35, "y", "e", "e", 1.4, 1.8, 1.8, 1), (1.2, .4, "e", "e", "e", 2.7, 2.8, 2.0, 1)] if i == 0 else [(0, .3, "@", "a", "a", 1.2, 1.6, 1.4, .9), (.4, .3, "@", "a", "a", 1.3, 1.9, 2.1, 1), (.8, .7, "w", "u", "u", 1.4, 2.6, 2.0, 1)]), 0)
    return x


@line("kevin", "lose")
def _(r, i):
    x = np.zeros(secs(1.8))
    add(x, talk(r, "kevin", [(0, .3, "@", "o", "@", 1.2, 1.0, .85, .9), (.5, .16, "@", "o", "o", 1.0, 1.05, 1.0, .7), (.68, .3, "@", "e", "i", 1.05, 1.1, .85, .8)] if i == 0 else [(0, .5, "@", "a", "@", 1.2, 1.0, .75, 1)]), 0)
    add(x, slurp(r, .5), (1.12, .72)[i], .55)
    return x


for _who, _w in WHO.items():
    for _m, (_say, _n, _l, _gap, _note) in MOMENTS.items():
        fx(f"{_who}_{_m}", GROUP, f"{_w['name']} {_say}.", _n, _l, 1, _gap, 3, prio="high", apart=0 if _m == "ouch" else 4000, real=((.12, 2.6), (180, 3300), (0, 1.9), (.01, 2.2), "somebody you would recognize on the phone"), note=_note)(
            lambda r, i, f=LINES[_who, _m]: verb(f(r, i), room(rng("cabin"), .16, 3000, 5), .22))
