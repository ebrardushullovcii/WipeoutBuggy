"""Max Volume, the support tower: a motivational speaker who really is a loudspeaker. docs/max-volume.md.
No music, no beat, no horn. Only a man who believes in you with all his heart, through a cone that is a bit too small for him."""
from effects import *
from effects import _thunk, _pop, _flap
from bosses import quake
from racing import people
from weapons import rubber
from weapons2 import ratchet

MAX = "Max Volume"


def cone(x):
    """A big paper cone in a walnut box: no lows, a nasal bump, and it breaks up when he means it."""
    y = bp(x, 330, 3300, 2)
    y = np.tanh(2.6 * y / (np.abs(y).max() + 1e-9)) * .6
    return peak_eq(peak_eq(y, 1150, 6, 1.6), 2300, 3, 2.0)


def pitch_(r, n, f, seed=0, up=1.0):
    """n syllables that get more and more excited: (at, length, vowel, vowel, heights, loud)."""
    out, at = [], 0.0
    for k in range(n):
        l = .105 + .05 * ((k * 5 + seed) % 3 == 0) + (.16 if k == n - 1 else 0)
        h = (1 + .30 * k / max(n - 1, 1) * up) * (1, 1.16, .94, 1.22, 1.05)[(k + seed) % 5]
        out.append((at, l, "aeoui"[(k * 2 + seed) % 5], "oaiea"[(k + seed) % 5], h, 1.0 if k in (0, n - 1) else .82))
        at += l + (.075 if (k + seed) % 4 == 3 else .012)
    return out, at


def max_says(r, syl, f=172, d_after=.05):
    end = max(a + l for a, l, *_ in syl) + d_after
    x = np.zeros(secs(end))
    for k, (at, l, a, b, h, v) in enumerate(syl):
        c = "mwyr"[k % 4]
        add(x, say(r, [(0, c), (min(.03, l * .25), a), (l, b)], [(0, f * h * .92), (l * .45, f * h * 1.18), (l, f * h * .95)], [(0, .1), (min(.02, l * .2), 1), (l * .8, .9), (l, .05)], l, .94, .10, .010, open_q=.48), at, v)
    y = cone(x)
    return verb(np.concatenate([y, np.zeros(secs(.10))]), room(rng("walnut box"), .14, 2600, 5), .25)[:len(y) + secs(.10)]


@fx("max_talks", MAX, "Max Volume believes in somebody. No words, but you feel better.", 8, -23, 1, 3500, 4, real=((.8, 2.2), (600, 2500), (0, 1.7), (.02, 1.9), "a breakfast show host through a hi-fi"), note="When something changes: he is built, upgraded, or a tower near him gets better. And once when you drive past within 20 m, at most every 12 s. Otherwise he only moves his mouth")
def _(r, i):
    s, _ = pitch_(r, (6, 8, 5, 9, 7, 6, 10, 8)[i], 172, i)
    return max_says(r, s, (172, 180, 165, 188, 176, 194, 170, 184)[i])


@fx("max_points", MAX, "Max Volume points at a tower. YOU! And it gets a sweatband.", 5, -21.5, 1, 1500, 4, real=((.5, 1.4), (400, 2500), (.02, .8), (.02, 1.1), "a game show choosing its next guest"), note="On frame 1 of Point. max_band goes on the tower itself")
def _(r, i):
    x = np.zeros(secs(1.1))
    f = (172, 186, 164, 194, 178)[i]
    add(x, _flap(r, 1.1, .07), .02, .3)
    l = (.42, .34, .5, .38, .45)[i]
    add(x, max_says(r, [(0, l, "e", "o", 1.55, 1.0)], f), .12, 1.0)
    if i % 2: add(x, max_says(r, [(0, .13, "a", "e", 1.2, .8), (.15, .2, "o", "a", 1.35, 1.0)], f), .16 + l, .85)
    return x


@fx("max_band", MAX, "A tower puts on its sweatband. Snap.", 5, -24, 3, 120, 6, real=((.2, .8), (300, 2500), (0, .2), (.02, .6), "elastic on a forehead the size of a door"), note="In 3D on each tower that gets the band, and when its boost goes up for a while")
def _(r, i):
    x = np.zeros(secs(.6))
    f = (1, 1.12, .9, 1.2, 1.05)[i]
    add(x, squeak(r, [(0, 420 * f), (.10, 620 * f)], .11, .3, 1300), 0, .35)
    add(x, rubber(r, 290 * f, .2, .15, .06, .4), .12, 1.4); add(x, bp(white(r, secs(.05)), 500, 2700, 1) * np.exp(-tline(.05) / .006), .12, 1.4); add(x, plop(r, 700 * f, .05, 1.6), .30, .35)      # a drop of sweat
    return x


@fx("max_flips", MAX, "Max Volume turns a sheet on his flip chart. The next one is even truer.", 4, -28, 1, 800, 6, real=((.3, .9), (700, 3500), (.02, .5), (.02, .7), "a very large calendar"), note="On frame 1 of Flip")
def _(r, i):
    x = np.zeros(secs(.75))
    d = (.38, .32, .44, .35)[i]
    add(x, np.abs(wobble(r, secs(d), 36)) * bp(white(r, secs(d)), 600, 3000, 1) * env([(0, 0), (d * .6, 1), (d, .1)], d), .02, 1.0); add(x, _flap(r, 1.1, .05), .02 + d, 1.2)
    return x


@fx("max_tape_throw", MAX, "Max Volume throws you a cassette. Motivation, volume 1. Click, clack.", 4, -23.5, 1, 1000, 5, real=((.6, 1.3), (500, 2900), (.05, .8), (.02, 1.0), "a drawer full of cassettes"), note="On frame 1 of TapeThrow, it leaves his hand at 0.5 s", hits=(.5,))
def _(r, i):
    x = np.zeros(secs(1.0))
    f = (1, 1.08, .93, 1.04)[i]
    add(x, _flap(r, 1.0, .07), .02, .6)
    for k, at in enumerate((.20, .31)): add(x, modes(np.array([1150, 1900, 2800]) * f * (1, .84)[k], [.025, .018, .010], [1, .7, .4], .06, .0002), at, 1.2)      # click, clack
    add(x, _flap(r, 1.3, .06), .50, 1.8); add(x, whoosh(r, .35, 400 * f, 1900 * f, .08, 1.3, -.7), .49, 1.9); add(x, max_says(r, [(0, .22, "o", "a", 1.5, 1.0)], 180 * f), .49, .6)
    return x


@fx("max_tape_lands", MAX, "The cassette lands on your roof. The deck shuts, and the reels turn.", 4, -21, 1, 800, 4, prio="high", real=((.5, 1.4), (400, 2700), (.02, .5), (.03, 1.1), "a car radio from 1983"), note="When the tape is on the car, 2D. For the box set play it once, not three times")
def _(r, i):
    x = np.zeros(secs(1.15))
    f = (1, 1.14, .88, 1.07)[i]
    add(x, modes(np.array([520, 960, 1650]) * f, [.05, .035, .02], [1, .7, .4], .09, .0005), 0, 1.2)
    add(x, modes(np.array([760, 1400, 2300]) * f, [.04, .03, .015], [1, .7, .4], .08, .0003), .16, 1.7); add(x, _thunk(r, .12, 2.2 * f), .16, .7)      # k-clack
    t = tline(.42); add(x, bp(np.tanh(2 * np.sin(phase(glide([(0, 140), (.3, 520), (.42, 500)], .42)))), 300, 2500) * env([(0, 0), (.05, 1), (.42, 0)], .42), .27, .28)      # vrrrp
    add(x, vibes(79, .5), .52, .55); add(x, vibes(83, .5), .60, .55)
    return x


@fx("max_tape_plays", MAX, "A tower listens to your tape. It has never heard anything so true.", 4, -24, 2, 300, 5, real=((.5, 1.4), (500, 2500), (.02, 1.1), (.02, 1.1), "a walkman on a lighthouse"), note="In 3D on the tower that gets the tape, then max_band")
def _(r, i):
    x = np.zeros(secs(1.1))
    add(x, modes([1050, 1800, 2700], [.025, .018, .010], [1, .7, .4], .06, .0002), 0, 1.3)
    s, _ = pitch_(r, (4, 5, 4, 6)[i], 172, i + 3)
    y = max_says(r, s, (190, 200, 182, 208)[i]); add(x, bp(y, 700, 2300), .10, .8)      # small headphones
    return x


@fx("max_podcast", MAX, "Max Volume speaks very softly, for once, very close to the microphone.", 4, -27, 1, 4000, 4, real=((.8, 2.0), (500, 2900), (.02, 1.5), (.02, 1.7), "a man telling a secret to a stadium"), note="Every 10 s from Podcast on, when he sends a tape by himself")
def _(r, i):
    s, _ = pitch_(r, (6, 8, 5, 7)[i], 172, i + 1, .2)
    x = np.zeros(secs(max(a + l for a, l, *_ in s) + .1))
    for k, (at, l, a, b, h, v) in enumerate(s): add(x, say(r, [(0, "m"), (l * .2, a), (l, b)], [(0, 105 * h), (l, 98 * h)], [(0, 0), (l * .2, 1), (l * .8, .8), (l, 0)], l, .94, 1.4, .01, open_q=.8), at, v)
    return bp(x, 260, 3600)


@fx("max_keynote", MAX, "Maximum Volume! He leans back, breathes in, and turns himself all the way up.", 1, -15, 1, 0, 0, prio="high", real=((5.4, 6.8), (500, 2500), (1.0, 5.4), (.1, 5.8), "the best speech ever given to a freezer"), note="On frame 1 of Keynote, 6 s. The needle hits MAX at 1.15 s, that's when the boost starts. Turn the music down by 4 dB")
def _(r, i):
    d = 6.2
    x = np.zeros(secs(d))
    add(x, svf(white(r, secs(.95)), glide([(0, 420), (.95, 1700)], .95), 1.6)[1] * env([(0, .1), (.85, 1), (.95, 0)], .95), .05, .30)
    for k in range(10): add(x, modes(np.array([740, 1290, 2100]) * 1.06 ** k, [.03, .02, .012], [1, .7, .35], .06, .0003), .10 + .1 * k, .35 + .04 * k)      # the dial
    add(x, _thunk(r, .4, 1.1), 1.15, 1.0); t = tline(.35); add(x, np.sin(TAU * 1480 * t) * env([(0, 0), (.02, 1), (.35, 0)], .35), 1.15, .10)      # a blink of feedback
    at = 1.18
    for q in range(5):
        s, l = pitch_(r, (6, 7, 5, 8, 3)[q], 172, q * 2 + 1, 1.2)
        add(x, max_says(r, s, 200 * 1.07 ** q), at, 1.0); at += l + .05
        if q in (1, 3): add(x, people(r, .7, 8, lambda z: z.uniform(0, .2), .7, 1.1), at - .15, .22)          # the towers agree
    if at < 5.3: add(x, max_says(r, [(0, .75, "e", "a", 1.75, 1.0)], 200), at, 1.0)
    return x * env([(0, 1), (5.8, 1), (d, 0)], d)


@fx("max_on_air", MAX, "Live on Air: finger on his ear, the sign lights up, and every tower on the map hears him.", 2, -17, 1, 1000, 3, prio="high", real=((1.3, 2.4), (500, 2900), (.05, 1.6), (.03, 2.1), "a radio station with one listener per tower"), note="On frame 1 of OnAir, when you drive past. Then max_tape_plays on the two closest towers only")
def _(r, i):
    x = np.zeros(secs(2.05))
    t = tline(.42)
    add(x, bp(white(r, len(t)), 500, 3300) * .5 * env([(0, .6), (.3, 1), (.42, 0)], .42) + np.sin(phase(glide([(0, 2300), (.2, 700), (.42, 1300)], .42))) * .35 * env([(0, 1), (.42, 0)], .42), 0, .5)      # he finds the station
    add(x, _pop(r, 1.2), .42, .8); add(x, vibes(83, .8), .42, .9)                                            # ON AIR
    s, _ = pitch_(r, (7, 8)[i], 172, i * 3 + 2, 1.0)
    add(x, max_says(r, s, (186, 196)[i]), .60, 1.0)
    return x


@fx("max_knocked", MAX, "Max Volume is knocked out. His battery runs down in the middle of a word. You... can... d...", 1, -16.5, 1, 0, 0, prio="high", real=((3.0, 4.6), (200, 2100), (.02, 1.6), (.03, 4.2), "a talking doll at the bottom of a box"), note="On frame 1 of KnockedOut, 4 s")
def _(r, i):
    d = 4.0
    x = np.zeros(secs(d))
    add(x, _thunk(r, .4, .9), 0, 1.0)
    at, k = .15, 0
    while at < 3.5:
        s = 1 - .74 * (at / 3.5) ** .8                             # speed and height go down together
        l = .15 / s
        add(x, max_says(r, [(0, min(l, .8), "uaoeo"[k % 5], "oaoeu"[k % 5], 1.15 * s, 1.0)], 180), at, 1 - .12 * at); at += l * 1.12 + .02; k += 1
    t = tline(.5); add(x, np.sin(phase(glide([(0, 90), (.5, 34)], .5))) * env([(0, .6), (.5, 0)], .5), 3.35, .5)
    return x * env([(0, 1), (3.7, 1), (d, 0)], d)


@fx("max_revives", MAX, "Max Volume jumps up and finishes the word. ...IT!", 1, -17, 1, 0, 0, prio="high", real=((.8, 1.7), (500, 2700), (.1, .9), (.03, 1.4), "somebody who never noticed that he was gone"), note="On frame 1 of Revive, 1.2 s, together with tower_repair_done")
def _(r, i):
    x = np.zeros(secs(1.35))
    t = tline(.35); add(x, cone(np.sin(phase(glide([(0, 60), (.35, 420)], .35)))) * env([(0, 0), (.3, 1), (.35, 0)], .35), 0, .5)
    add(x, _thunk(r, .25, 1.3), .36, .9); add(x, max_says(r, [(0, .62, "i", "i", 1.75, 1.0)], 190), .38, 1.0)
    return x


@fx("max_baby", MAX, "Roof tower: Max's baby is a baby monitor with a tie. It tells your weapons that they're wonderful.", 5, -28.5, 1, 6000, 5, real=((.5, 1.5), (900, 3000), (0, 1.1), (.02, 1.3), "a very small motivational speaker"), note="Now and then while it sits on the car. At level 5 play two of them 0.15 s apart, the second at pitch 1.12")
def _(r, i):
    s, _ = pitch_(r, (4, 5, 3, 6, 4)[i], 172, i)
    x = np.zeros(secs(max(a + l for a, l, *_ in s) + .2))
    for k, (at, l, a, b, h, v) in enumerate(s): add(x, say(r, [(0, "mwy"[k % 3]), (l * .2, a), (l, b)], [(0, 500 * h), (l * .5, 590 * h), (l, 500 * h)], [(0, 0), (.015, 1), (l * .8, .8), (l, 0)], l, 1.8, .14), at, v)
    return np.tanh(2 * bp(x, 900, 2700)) + .02 * bp(white(r, len(x)), 1200, 2600)
