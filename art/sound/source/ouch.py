"""Auntie Ouch, a sea urchin who runs a kindergarten, and forty children who are all asleep in the wrong place.
She is very kind and very prickly. The children sound like small squeaky toys, their prickles like a pin cushion."""
from effects import *
from effects import _thunk, _pop, _flap
from racing import creak
from weapons import rubber

OUCH = "Auntie Ouch"


def chatter(n, seed, lift=.25, base=.12, long=.12, gap=.012, vow="aeoui", rest=4):
    """n syllables of a language nobody speaks: (at, length, vowel, vowel, height, loudness). The last one is the longest."""
    out, at = [], 0.0
    for k in range(n):
        l = base + .05 * ((k * 5 + seed) % 3 == 0) + (long if k == n - 1 else 0)
        h = (1 + lift * np.sin(np.pi * k / max(n - 1, 1))) * (1, 1.13, .95, 1.2, 1.04)[(k + seed) % 5]
        out.append((at, l, vow[(k * 2 + seed) % 5], vow[(k + seed * 3 + 1) % 5], h, 1.0 if k in (0, n - 1) else .82))
        at += l + (.08 if (k + seed) % rest == rest - 1 else gap)
    return out


OUTSIDE = room(rng("a small square by the sea"), .16, 2600, 5)


def speak(r, syl, voice, tail=.16):
    """voice(vowels, pitches (in units of its own height), length) for every syllable."""
    x = np.zeros(secs(max(s[0] + s[1] for s in syl) + tail))
    for k, (at, l, a, b, h, v) in enumerate(syl):
        add(x, voice(r, [(0, "mwyr"[k % 4]), (min(.035, l * .3), a), (l, b)], [(0, h * .93), (l * .4, h * 1.12), (l, h * .92)], l), at, v)
    return verb(x, OUTSIDE, .16)[:len(x)]


def auntie(r, vowels, heights, d, v=1.0, f=252):
    """An old lady with a lot of sugar in her voice."""
    x = say(r, vowels, [(t, f * h) for t, h in heights], [(0, .1), (min(.025, d * .2), 1), (d * .8, .85), (d, 0)], d, 1.02, .20, .022, trill=.30, trill_hz=7.5, open_q=.55)
    return lp(peak_eq(x, 950, 4, 1.3), 3300, 1) * v


def child(r, f=560, d=.13, up=1.4, v=1.0, a="i", b="a"):
    x = say(r, [(0, a), (d, b)], [(0, f), (d * .5, f * up), (d, f * 1.05)], [(0, 0), (.012, 1), (d * .7, .85), (d, 0)], d, 1.55, .18, .015, open_q=.5)
    return lp(x, 3500, 1) * v


def children(r, d, count, low=480, high=700, v=1.0, spread=.8):
    x = np.zeros(secs(d))
    for _ in range(count): l = r.uniform(.10, .24); add(x, child(r, r.uniform(low, high), l, r.uniform(1.15, 1.6), 1, "iaeu"[r.integers(4)], "aieo"[r.integers(4)]), r.uniform(0, spread) * max(d - l, .01), r.uniform(.4, 1))
    return x * v


def prickles(r, f=1.0, count=6, d=.16, v=1.0):
    """Spines: thin, dry and slightly musical."""
    x = np.zeros(secs(d + .15))
    for k in range(count): g = f * r.uniform(1500, 2700); add(x, modes([g, g * 1.71], [.035, .015], [1, .4], .1, .0002), d * k / max(count, 1) + r.uniform(0, .006), r.uniform(.4, 1))
    return x * v


def aua(r, f=200, l=.26, v=1.0, k=0):
    """The surfer who found one."""
    w = ("aua", "oau", "aii", "eao", "uua")[k % 5]
    x = say(r, [(l * j / 2, c) for j, c in enumerate(w)], [(0, f), (l * .3, f * 1.95), (l, f * 1.2)], [(0, 0), (.01, 1), (l * .7, .9), (l, 0)], l, 1.12, .12, .02, open_q=.45)
    return lp(peak_eq(x, 1100, 3, 1.3), 3300, 1) * v


# ================================================================ Auntie Ouch

@fx("ouch_talks", OUCH, "'Mind your feet, dears.' Too late, as always.", 8, -24, 1, 3500, 4, real=((.7, 2.1), (400, 2300), (0, 1.7), (.02, 1.8), "a grandmother calling from a kitchen"), note="About every 14 s while somebody is near her. In 3D, 9 m up")
def _(r, i):
    return speak(r, chatter((6, 8, 5, 7, 9, 6, 7, 10)[i], i, (.25, .1, .45, .3)[i % 4]), lambda r, w, h, d: auntie(r, w, h, d, 1, (252, 240, 268, 258, 246, 276, 262, 250)[i]))


@fx("ouch_kiss", OUCH, "A kiss on the head, and off to bed. In the middle of the road.", 5, -23, 2, 600, 5, real=((.9, 1.5), (450, 2600), (.3, 1.2), (.02, 1.2), "bedtime in an aquarium"), note="On frame 1 of send. The kiss lands at 0.50 s, the child walks off at 0.90 s", hits=(.50,))
def _(r, i):
    f = (1, 1.1, .92, 1.16, 1.04)[i]
    x = np.zeros(secs(1.4))
    add(x, auntie(r, [(0, "m"), (.2, "@"), (.38, "u")], [(0, .8), (.2, 1.0 + .1 * (i % 3)), (.38, 1.3)], .40), .02, .30)
    add(x, squeak(r, [(0, 900 * f), (.05, 1500 * f)], .06, .3, 1900), .46, .30); add(x, plop(r, 620 * f, .06, 1.3), .50, 1.6); add(x, _pop(r, 1.9 * f), .50, .9)      # mwah
    add(x, child(r, 520 * f, .18, 1.5, 1, "ueiau"[i], "iaiei"[i]), .88, .75)
    for k in range(4): add(x, squeak(r, [(0, 700 * f), (.03, 860 * f)], .04, .3, 1500), 1.02 + .085 * k, .22)              # tiny feet
    return x


@fx("ouch_oops", OUCH, "'Oh dear!' Somebody stepped on one. She's terribly sorry, and she counts again.", 4, -24, 1, 2500, 5, real=((.5, 1.2), (400, 2300), (.02, .7), (.02, 1.0), "a grandmother who dropped a cake"), note="On frame 1 of oops")
def _(r, i):
    x = np.zeros(secs(1.0))
    a, b = (("o", "u"), ("a", "o"), ("u", "i"), ("o", "a"))[i]
    add(x, _flap(r, 1.4, .08), .02, .5)
    add(x, auntie(r, [(0, a), (.16, a)], [(0, 1.5), (.06, 1.75), (.16, 1.4)], .17), .04, .9); add(x, auntie(r, [(0, b), (.12, a), (.42, b)], [(0, 1.3), (.1, 1.5 - .1 * i), (.42, .85)], .44), .26, 1.0)
    return x


@fx("ouch_step", OUCH, "Plink, and AU! A surfer hops away on one foot. The child never even woke up.", 8, -22.5, 4, 90, 6, often=True, real=((.2, .7), (350, 2400), (0, .36), (.03, .6), "a barefoot walk through a toy box"), note="In 3D on the urchin, at most every 0.12 s")
def _(r, i):
    f = 2 ** ((i * 3 % 8) / 10 - .3)
    x = np.zeros(secs(.65))
    add(x, prickles(r, f, (5, 7, 4, 6)[i % 4], (.07, .11, .05)[i % 3]), 0, .75); add(x, rubber(r, 340 * f, .14, .15, .05, .4), 0, .9)
    if i % 4 != 3: add(x, aua(r, (195, 165, 225, 180, 240)[i % 5], (.24, .32, .2)[i % 3], 1, i), .05 + .01 * (i % 3), (1.0, .8, .9)[i % 3])
    else: add(x, child(r, 620 * f, .14, 1.5), .09, .7)
    return x


@fx("ouch_bell", OUCH, "Recess! The school bell swings, once per ring.", 3, -20, 3, 100, 2, prio="high", real=((.5, 1.4), (700, 2900), (0, .08), (.15, 1.2), "a school bell at noon"), note="Three times per bell: at 0.32, 0.80 and 1.22 s, a different one each time")
def _(r, i):
    x = np.zeros(secs(1.1))
    f = (1, .985, 1.01)[i]
    add(x, modes(np.array([784, 1568, 2150, 3010]) * f, [.80, .60, .32, .16], [1, .7, .5, .25], 1.05, .0004, .004, .04), 0, 1.0); add(x, click(r, 1300), 0, .6)
    if i: add(x, modes(np.array([784, 1568, 2150]) * f, [.3, .2, .1], [1, .7, .5], .7, .0005), (.0, .11, .15)[i], .4)
    return x


@fx("ouch_lift", OUCH, "Three children climb onto your bumper and buckle up. Are we there yet?", 3, -19, 1, 800, 4, prio="high", real=((.9, 1.6), (450, 2600), (0, .9), (.02, 1.4), "a school bus with three seats"), note="When you drive past her, at most every 12 s")
def _(r, i):
    f = (1, 1.09, .94)[i]
    x = np.zeros(secs(1.35))
    for k in range(3): add(x, plop(r, 330 * f * 1.12 ** k, .09, .9), .02 + .15 * k, 1.0); add(x, squeak(r, [(0, 640 * f * 1.1 ** k), (.05, 900 * f * 1.1 ** k)], .06, .25, 1500), .04 + .15 * k, .35)
    for k in range(3): add(x, modes([1250 * f, 2050 * f], [.03, .02], [1, .6], .08, .0003), .50 + .09 * k, 1.1); add(x, click(r, 1500, .5), .50 + .09 * k)
    add(x, children(r, .55, 5, 520 * f, 700 * f), .74, .75)
    return x


# ================================================================ Big Sister, the school and the beanbag

@fx("ouch_sister", OUCH, "Big Sister sits down where they walk. She's in a mood already.", 2, -18, 1, 500, 4, prio="high", real=((.7, 1.5), (180, 1800), (0, .9), (.05, 1.3), "a teenager being woken up"), note="In 3D on her")
def _(r, i):
    f = (1, 1.1)[i]
    x = np.zeros(secs(1.3))
    add(x, _thunk(r, .4, 1.1 * f), 0, 1.2); add(x, rubber(r, 150 * f, .4, .12, .12, .3), 0, 1.2); add(x, prickles(r, .62 * f, 9, .24), .05, .8)
    add(x, say(r, [(0, "@"), (.35, "e"), (.75, "@")], [(0, 210 * f), (.3, 300 * f), (.75, 170 * f)], [(0, 0), (.1, 1), (.6, .8), (.75, 0)], .78, 1.12, .24, .05, trill=.5, trill_hz=22), .32, .95)
    return lp(x, 4500, 1)


@fx("ouch_sister_step", OUCH, "Somebody stepped on Big Sister. She takes it personally.", 5, -19.5, 2, 200, 5, prio="high", real=((.3, .9), (200, 1900), (0, .3), (.04, .8), "a pillow fight with a cactus"), note="For each of her steps. Every one hurts more than the last")
def _(r, i):
    f = (1, 1.13, .9, 1.2, 1.05)[i]
    x = np.zeros(secs(.85))
    add(x, _thunk(r, .3, 1.3 * f), 0, 1.0); add(x, prickles(r, .6 * f, 8, .10), 0, 1.0); add(x, rubber(r, 190 * f, .25, .15, .09, .35), 0, 1.1)
    add(x, aua(r, (170, 205, 150, 230, 185)[i], .34, 1, i + 1), .07, 1.0)
    if i % 2: add(x, say(r, [(0, "e"), (.22, "i")], [(0, 260), (.1, 340), (.22, 220)], [(0, 0), (.02, 1), (.18, .8), (.22, 0)], .24, 1.12, .2, .05, trill=.6, trill_hz=28), .46, .7)
    return x


@fx("ouch_school", OUCH, "School's out! The doors fly open, and forty children roll through the middle of the crowd.", 1, -14.5, 1, 0, 0, prio="high", real=((2.2, 3.4), (400, 2600), (0, 1.6), (.2, 3.0), "the last day before the holidays"), note="In 3D on the crowd. The bell rings at the same time, from ouch_bell")
def _(r, i):
    x = np.zeros(secs(2.8))
    add(x, _pop(r, .7), 0, 1.4); add(x, modes([210, 340, 520], [.12, .09, .06], [1, .7, .4], .3, .001), 0, 1.4)
    add(x, children(r, 2.4, 46, 440, 760, 1, .95) * env([(0, .5), (.35, 1), (1.7, .9), (2.4, 0)], 2.4), .05, .8)
    t = tline(2.3)
    add(x, bp(foam(r, len(t), 70), 300, 1700) * env([(0, 0), (.4, 1), (1.6, .8), (2.3, 0)], 2.3), .1, 1.2)
    for k in range(44): add(x, plop(r, r.uniform(240, 520), .08, .8), .15 + 2.1 * (k / 44) + r.uniform(0, .03), r.uniform(.3, .8))
    for k in range(9): add(x, prickles(r, r.uniform(.8, 1.2), 4, .06), .3 + .2 * k, .5)
    return x


@fx("ouch_beanbag", OUCH, "'Please sit down, dear.' Something soft and enormous comes up right under the strongest one.", 2, -18, 1, 500, 4, prio="high", real=((.5, 1.1), (150, 1700), (.05, .6), (.03, .9), "a very large cushion being shaken out"), note="In 3D on him. It pops after 0.45 s")
def _(r, i):
    f = (1, 1.1)[i]
    x = np.zeros(secs(.8))
    add(x, whoosh(r, .4, 180 * f, 900, .8, 1.1, -.9), 0, 1.2); add(x, squeak(r, [(0, 260 * f), (.38, 620 * f)], .4, .3, 1000), .02, .5)
    add(x, _thunk(r, .35, .9 * f), .40, 1.1); add(x, bp(foam(r, secs(.35), 90), 300, 1500) * np.exp(-tline(.35) / .1), .40, 1.2)
    return x


@fx("ouch_beanbag_pops", OUCH, "It was not a beanbag.", 2, -13.5, 1, 300, 4, prio="high", real=((.9, 2.0), (250, 2300), (0, .7), (.1, 1.6), "a balloon full of knitting needles"), note="0.45 s after ouch_beanbag. In 3D on it")
def _(r, i):
    f = (1, 1.1)[i]
    x = np.zeros(secs(1.5))
    add(x, _pop(r, .45 * f), 0, 2.2); add(x, _thunk(r, .4, .9), 0, 1.3); add(x, rubber(r, 130 * f, .5, .15, .15, .5), 0, 1.4)
    for k in range(5): add(x, prickles(r, f * (.55 + .13 * k), 9, .14), .01 + .05 * k, 1.1)
    add(x, aua(r, 130 * f, .8, 1, 3 - i), .16, 1.5)
    add(x, bp(foam(r, secs(1.0), 40), 500, 2300) * np.exp(-tline(1.0) / .3), .12, .7)
    return x


# ================================================================ knocked out and back

@fx("ouch_knocked", OUCH, "Auntie Ouch is knocked out. The chair tips over, the slippers stick up, and all her spines go limp. Everybody be good.", 1, -17, 1, 0, 0, prio="high", real=((1.3, 2.4), (250, 2200), (0, 1.2), (.05, 2.0), "a rocking chair that rocked too far"), note="On frame 1 of knocked_out. The spines go limp at 0.25 s")
def _(r, i):
    x = np.zeros(secs(2.0))
    add(x, creak(r, .5, [(0, 30), (.5, 90)], (260, 600, 1150)), 0, 1.3); add(x, auntie(r, [(0, "u"), (.3, "o"), (.6, "a")], [(0, 1.1), (.3, 1.7), (.62, .9)], .64), .02, 1.0)
    add(x, squeak(r, [(0, 900), (.35, 300)], .38, .2, 1300), .25, .55)
    add(x, _thunk(r, .4, 1.1), .62, 1.7); add(x, modes([190, 305, 470, 720], [.12, .10, .07, .05], [1, .8, .5, .3], .3, .001), .62, 1.4); add(x, prickles(r, .7, 10, .3), .66, .6)
    add(x, _flap(r, 1.3, .1), .98, .9); add(x, _flap(r, 1.4, .1), 1.12, .8)                                      # one slipper, the other slipper
    add(x, children(r, .5, 4, 460, 560), 1.35, .45)
    return x


@fx("ouch_revives", OUCH, "One slipper twitches, the spines pop back, and nothing has happened.", 1, -18.5, 1, 0, 0, prio="high", real=((.9, 1.7), (450, 2700), (.1, 1.1), (.03, 1.4), "a hairbrush waking up"), note="On frame 1 of revive. The spines are back at 0.42 s", hits=(.42,))
def _(r, i):
    x = np.zeros(secs(1.4))
    add(x, _flap(r, 1.4, .08), .02, .6); add(x, _flap(r, 1.5, .08), .18, .6)
    add(x, _pop(r, 1.2), .42, 1.5); add(x, prickles(r, .8, 14, .16), .42, 1.6); add(x, squeak(r, [(0, 500), (.12, 1150)], .14, .2, 1400), .40, .4)
    add(x, speak(r, chatter(3, 1, .4), lambda r, w, h, d: auntie(r, w, h, d)), .64, .9)
    return x
