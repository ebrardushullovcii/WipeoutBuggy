"""Every sound effect. @fx writes the facts the game needs next to the code that makes the sound."""
from core import *
from water import *
from voice import say
from band import (kick, snare, tom, clap, crash, marimba, vibes, string, amp, spring, hz, conch, SHAPES, tambourine, midi)

LIST = []


def fx(name, group, use, versions=1, lufs=-22, voices=4, gap=0, pitch=0, loop=False, prio="normal", note="",
       real=None, often=False, hits=(), per="", apart=0, **fin):
    """lufs: loudness in the mix. voices: how many at once. gap: ms before the next may start.
    pitch: random pitch, plus or minus this many percent.
    real: what the real thing measures like, see check.py. often: heard all the time, so it must never be sharp.
    hits: seconds at which something must happen, taken from the animation. Such a sound is never trimmed at its start.
    per: what each version belongs to, when it must not be picked at random.
    apart: ms since ANY sound of the same group started, before this one may."""
    def wrap(f):
        LIST.append(dict(name=name, group=group, use=use, versions=versions, lufs=lufs, voices=voices, gap=gap,
                         pitch=pitch, loop=loop, prio=prio, note=note, fin=fin, make=f,
                         real=real, often=often, hits=hits, per=per, apart=apart))
        if hits:
            fin["keep"] = True
        return f
    return wrap


def build(e, i):
    r = rng(f"{e['name']}{i}")
    return finish(e["make"](r, i), e["lufs"], loop=e["loop"], **e["fin"])


def files(e):
    if e["versions"] == 1:
        return [f"effects/{e['name']}.wav"]
    return [f"effects/{e['name']}_{i + 1:02d}.wav" for i in range(e["versions"])]


# ================================================================ small helpers

def click(r, f=1500, v=1.0):
    """A small hard part snapping into place."""
    return modes([f, f * 1.73, f * 2.61], [.035, .025, .018], [1, .6, .35], .06, .0002) * v


def metal(r, lo, hi, count, ring, dur, contact=.0006, soft=.5):
    f = np.sort(lo * (hi / lo) ** r.random(count))
    return modes(f, ring * (lo / f) ** soft * r.uniform(.7, 1.2, count), r.uniform(.4, 1, count) * (lo / f) ** .3, dur, contact)


def ice_ping(r, f=5200, to=900, dur=.12):
    """Ice cracking on a lake: high notes travel through the sheet faster, so a crack arrives as a falling 'pew'."""
    t = tline(dur)
    fr = to + (f - to) * np.exp(-t / (dur * .16))
    return np.sin(phase(fr)) * np.exp(-t / (dur * .22)) * np.clip(t / .0008, 0, 1)


# How strong the small details above 3 kHz are that let quiet sounds through a busy fight. Found with fight.py.
LIFT = dict(ice=.75, blades=1.8, tornado=.95, start=6.0, big=1.2, teeth=.36)


def glitter(r, d, count, f):
    """Tiny ice crystals above everything else in the mix. Clear notes, so they are heard without being loud."""
    x = np.zeros(secs(d))
    for k in range(count):
        q = f * (1, 1.125, 1.335, 1.5)[r.integers(4)]
        add(x, modes([q, q * 2.0], [.13, .05], [1, .15], .2, .0001), .03 + (d - .3) * k / count + r.uniform(0, .04), r.uniform(.4, 1) * (1 - .5 * k / count))
    return x


def shards(r, dur, count, lo=1100, hi=6500, ring=.11, early=.3):
    """Pieces of ice falling on each other. Ice rings shorter and lower than glass."""
    out = np.zeros(secs(dur))
    for _ in range(count):
        at = min(r.exponential(early * dur), dur * .72)
        f = lo * (hi / lo) ** r.random()
        add(out, modes(f * np.array([1, 1.52, 2.33]), ring * (2500 / f) ** .5 * r.uniform(.4, 1.3) * np.array([1, .7, .5]),
                       [1, .5, .3], .3, .00015), at, r.uniform(.15, 1) * np.exp(-at / (dur * .6)))
    return out


def crunch(r, dur, rate, lo=700, hi=2600):
    """Snow: grains breaking in clumps."""
    n = secs(dur)
    rate = np.broadcast_to(np.asarray(rate, float), (n,))
    hits = (r.random(n) < rate / SR) * r.exponential(1, n)
    g = signal.fftconvolve(hits, np.exp(-tline(.02) / .0035))[:n]
    return bp(white(r, n) * g, lo, hi) * 1.5


def squeak(r, points, dur, breath=.10, nasal=1500, reed=.30):
    """A rubber duck: a tiny reed buzzing inside a soft hollow body."""
    n = secs(dur)
    f = glide(points, dur) * 2 ** (wobble(r, n, 24, .18) / 12)
    ph = phase(f)
    x = np.tanh((np.sin(ph) + .35 * np.sin(2 * ph + .6) - .1) * 2.2)
    x = x + breath * bp(white(r, n), 1500, 5000)
    x = .5 * x + svf(x, nasal * (f / f.mean()) ** .5, 2.2)[1] * 1.4
    e = np.interp(tline(dur), [0, .008, dur * .7, dur], [0, 1, .75, 0]) ** 1.2
    return lp(x * e, 5200)


def boing(r, f=170, dur=.5, wob=14, depth=.28):
    """A loose spring flapping."""
    t = tline(dur)
    fr = f * (1 + depth * np.exp(-t / (dur * .4)) * np.sin(TAU * wob * t * (1 + .5 * t / dur)))
    ph = phase(fr)
    x = sum(np.sin(k * ph) / k ** .8 for k in (1, 2, 3, 5, 7))
    return x * ad(dur, .003, dur * 1.1)


def whoosh(r, dur, lo, hi, peak=.35, q=1.2, slope=-.6):
    e = env([(0, 0), (dur * peak, 1), (dur, 0)], dur, 1.7)
    return svf(pink(r, secs(dur), slope), lo + (hi - lo) * e, q)[1] * e


def chord(names, dur, v=.8, gap=.012, wet=.5, soft=.30, ring=3.2, drive=1.6, bend=None):
    """A guitar strum through amp and springs."""
    out = np.zeros(secs(dur))
    notes = SHAPES[names] if isinstance(names, str) else names
    for k, n in enumerate(x for x in notes if x):
        out += string([dict(t=.002 + k * gap, dur=dur * .8, n=n, v=v, bend=bend)], dur, soft=soft, ring=ring, seed=n)
    x = amp(out, drive)
    return x + wet * signal.fftconvolve(x, spring(1))[:len(x)]


def lick(notes, dur, wet=.55, soft=.28, drive=1.5, ring=2.0):
    """Guitar notes: (time, name, length) and an optional slide."""
    ev = [dict(t=n[0] + .002, n=midi(n[1]), dur=n[2], v=.85, slide=n[3] if len(n) > 3 else 0, slide_t=.09) for n in notes]
    x = amp(string(ev, dur, soft=soft, ring=ring, seed=3), drive)
    return x + wet * signal.fftconvolve(x, spring(2))[:len(x)]


# ================================================================ personal wave

@fx("personal_wave", "Buggy", "The buggy's starting weapon rolls out, levels 1 and 2. Play on every shot.", 8, -27, 2, 0, 8,
    note="Every 1.3 to 1.8 s for the whole round, so it stays soft and low. Never play the same version twice in a row")
def _(r, i):
    d = r.uniform(.8, 1.1)
    p = r.uniform(.16, .32) * d
    s = env([(0, 0), (p, 1), (p + .22 * d, .5), (d, 0)], d, 1.5)
    x = surge(r, d, s, r.uniform(1300, 1900), r.uniform(230, 330), .55, .62, .6)
    t = tline(d)
    x += .5 * np.sin(phase(glide([(0, 92), (.25, 58), (d, 50)], d))) * ad(d, .05, .5)
    return lp(x, 5200, 1)


@fx("personal_wave_big", "Buggy", "The same weapon from level 3: a second wave and later a full ring. Use instead of the small one.", 6, -25, 2, 0, 8)
def _(r, i):
    d = r.uniform(1.15, 1.35)
    a, b = r.uniform(.6, 1), r.uniform(.46, .62)
    s = env([(0, 0), (r.uniform(.16, .24), a), (b - .17, .5), (b, 1), (b + .28, .4), (d, 0)], d, 1.5)
    x = surge(r, d, s, r.uniform(1500, 2100), r.uniform(210, 300), .7, .66, .7)
    x += .7 * np.sin(phase(glide([(0, 80), (.4, 48), (d, 44)], d))) * ad(d, .06, .8)
    return lp(x, 5600, 1)


# ================================================================ surfers

@fx("surfer_bonk", "Surfers", "Any hit on a surfer that doesn't beat them.", 10, -25, 4, 45, 10,
    note="The most frequent sound of all. Above the limit, skip new ones instead of cutting old ones")
def _(r, i):
    f = 390 * 2 ** (i * 7 % 10 / 8) * r.uniform(.98, 1.02)
    kind, ring = [((1, 2.32, 3.85, 5.1), .075), ((1, 1.51, 2.74, 3.9), .11),           # coconut, hollow board
                  ((1, 2.76, 4.3, 5.4), .05), ((1, 1.82, 2.2, 3.4), .14)][i % 4]          # knuckle on wood, bucket
    x = 1.25 * modes(f * np.array(kind), ring * np.array([1, .6, .4, .3]), [1, .5, .24, .1], .24, .0009, .10, .012)
    t = tline(.24)
    x += .42 * np.sin(phase(150 + 90 * np.exp(-t / .018))) * np.exp(-t / .024)
    if i % 2:
        fr = f * .62 * (1 + .22 * np.sin(TAU * 27 * t) * np.exp(-t / .07))
        x += .30 * np.sin(phase(fr)) * ad(.24, .012, .24)
    return x + .10 * lp(white(r, len(x)), 2400) * np.exp(-t / .004)


@fx("surfer_slide", "Surfers", "A surfer slips on soapy water or ice, or gets pushed back.", 6, -29, 3, 120, 10)
def _(r, i):
    d = r.uniform(.38, .5)
    n = secs(d)
    f0 = r.uniform(400, 620)
    a, b, c = r.uniform(1.2, 1.7), r.uniform(.8, 1.3), r.uniform(1.3, 2)
    f = glide([(0, f0), (d * .3, f0 * a), (d * .65, f0 * b), (d, f0 * c)], d) * 2 ** (wobble(r, n, 30, .5) / 12)
    ph = phase(f)
    x = np.sin(ph) + .35 * np.sin(2 * ph) + .18 * np.sin(3 * ph)
    grip = np.clip(.55 + .6 * wobble(r, n, 22), 0, 1)
    x = lp(x * lp(grip, 90, 1), 3000) * env([(0, 0), (.05, 1), (d * .6, .8), (d, 0)], d)
    wet = bp(foam(r, n, 140), 500, 4200) * env([(0, 0), (.08, 1), (d, 0)], d)
    return .5 * x + .42 * wet + .7 * bubbles(r, d, 260, .0012, .004)


@fx("surfer_wipeout", "Surfers", "A surfer is beaten: they go down with a splash.", 10, -23, 5, 50, 9,
    note="In big crowds this is the main reward sound")
def _(r, i):
    d = r.uniform(.6, .8)
    x = splash(r, r.uniform(.6, 1.5), d, r.uniform(.6, 1.0), r.uniform(.8, 1.5), r.uniform(.6, 1.2))
    add(x, plop(r, r.uniform(300, 520), .16, 2.3), r.uniform(.05, .10), .8)
    return lp(x, 7500, 1)


HURT = [
    ([(0, "a"), (.12, "a"), (.26, "u")], [(0, 360), (.07, 470), (.28, 290)], .28),
    ([(0, "w"), (.05, "o"), (.2, "u")], [(0, 460), (.05, 470), (.2, 320)], .20),
    ([(0, "@"), (.15, "@")], [(0, 330), (.04, 380), (.16, 270)], .16),
    ([(0, "e"), (.1, "a"), (.2, "a")], [(0, 520), (.06, 590), (.2, 380)], .20),
    ([(0, "i"), (.2, "i")], [(0, 560), (.06, 720), (.2, 600)], .20),
    ([(0, "@"), (.14, "@"), (.24, "m")], [(0, 300), (.05, 340), (.24, 215)], .24),
    ([(0, "o"), (.24, "u")], [(0, 390), (.08, 510), (.25, 340)], .25),
    ([(0, "a"), (.09, "i"), (.24, "i")], [(0, 410), (.09, 600), (.24, 450)], .24),
]


@fx("surfer_voice_hurt", "Surfers", "A short 'ow' or 'oof' on some hits. About 1 hit in 6.", 8, -26, 2, 220, 12)
def _(r, i):
    v, p, d = HURT[i]
    x = say(r, v, p, [(0, 0), (.012, 1), (d * .55, .8), (d, 0)], d, r.uniform(1.25, 1.5), .16, .014)
    return lp(x, 6000, 1)


FALL = [
    ([(0, "w"), (.1, "a"), (.7, "a")], [(0, 300), (.16, 560), (.45, 430), (.8, 210)], .8),
    ([(0, "w"), (.12, "o"), (.45, "a"), (.75, "u")], [(0, 280), (.25, 520), (.5, 600), (.75, 300)], .75),
    ([(0, "y"), (.08, "a"), (.6, "a")], [(0, 420), (.12, 640), (.7, 360)], .7),
    ([(0, "a"), (.25, "i"), (.7, "i")], [(0, 430), (.3, 720), (.7, 860)], .7),
    ([(0, "u"), (.3, "o"), (.65, "u")], [(0, 620), (.2, 480), (.4, 560), (.7, 290)], .7),
    ([(0, "w"), (.08, "@"), (.6, "@")], [(0, 330), (.1, 470), (.65, 260)], .65),
    ([(0, "i"), (.6, "e")], [(0, 820), (.65, 340)], .65),
    ([(0, "w"), (.1, "e"), (.35, "a"), (.7, "o")], [(0, 340), (.2, 600), (.7, 320)], .7),
]


@fx("surfer_voice_wipeout", "Surfers", "A tumbling 'waaah' when a surfer is beaten. About 1 wipeout in 4.", 8, -25, 2, 300, 12)
def _(r, i):
    v, p, d = FALL[i]
    # They tumble head over heels, so the voice wobbles.
    x = say(r, v, p, [(0, 0), (.05, 1), (d * .75, .75), (d, 0)], d, r.uniform(1.22, 1.45), .13, .012,
            trill=.45 if i % 2 else .2, trill_hz=r.uniform(9, 13))
    return lp(x, 6000, 1)


CHEER = [
    ([(0, "y"), (.12, "i"), (.25, "u"), (.6, "u")], [(0, 380), (.2, 640), (.62, 500)], [(0, 0), (.05, 1), (.45, .8), (.62, 0)], .62),
    ([(0, "w"), (.08, "u"), (.4, "u")], [(0, 360), (.12, 620), (.4, 520)], [(0, 0), (.04, 1), (.3, .8), (.4, 0)], .40),
    ([(0, "y"), (.07, "a"), (.22, "a"), (.27, "u"), (.6, "u")], [(0, 420), (.2, 470), (.27, 660), (.6, 560)],
     [(0, 0), (.04, 1), (.19, .7), (.24, .1), (.29, 1), (.6, 0)], .60),
    ([(0, "e"), (.18, "e"), (.3, "i")], [(0, 460), (.08, 560), (.3, 440)], [(0, 0), (.02, 1), (.2, .7), (.3, 0)], .30),
    ([(0, "a"), (.45, "a")], [(0, 520), (.15, 470), (.3, 430), (.45, 390)],
     [(0, 0), (.02, 1), (.09, 0), (.15, 1), (.22, 0), (.29, .9), (.37, 0), (.45, 0)], .45),
    ([(0, "i"), (.15, "a"), (.5, "u")], [(0, 480), (.15, 700), (.5, 430)], [(0, 0), (.03, 1), (.35, .8), (.5, 0)], .50),
]


@fx("surfer_voice_cheer", "Surfers", "Surfers land from the ship, start an attack or hit something. Now and then.", 6, -28, 2, 600, 12)
def _(r, i):
    v, p, a, d = CHEER[i]
    return lp(say(r, v, p, a, d, r.uniform(1.22, 1.45), .12, .010), 6000, 1)


@fx("surfer_voice_cold", "Surfers", "A shivering 'brrr' when a surfer is slowed or frozen. About 1 in 5.", 4, -28, 2, 500, 10)
def _(r, i):
    d = r.uniform(.5, .65)
    f = r.uniform(330, 440)
    a, b = [(1.25, .85), (.8, 1.2), (1.5, 1.3), (1.1, .6)][i]
    x = say(r, [(0, "u"), (.1, "r@ei"[i]), (d, "u@ue"[i])], [(0, f), (d * .4, f * a), (d, f * b)],
            [(0, 0), (.04, 1), (d * .8, .8), (d, 0)], d, 1.35, .22, .015, trill=.85, trill_hz=r.uniform(21, 26))
    return lp(x, 5500, 1)


def _crowd(r, dur, talkers, far, cheers):
    n = secs(dur)
    out = np.zeros(n)
    letters = "aoeiu@"
    for _ in range(int(talkers * dur)):
        k = r.integers(2, 6)
        d = .17 * k + r.uniform(0, .15)
        base = r.uniform(170, 420)
        v = [(j * d / k, letters[r.integers(6)]) for j in range(k + 1)]
        p = [(j * d / k, base * 2 ** r.uniform(-.25, .3)) for j in range(k + 1)]
        a = [(0, 0)] + [(((j + .3) * d / k), r.uniform(.4, 1)) for j in range(k)] + [(d, 0)]
        x = say(r, v, p, a, d, r.uniform(1.1, 1.4), .2)
        add_wrapped(out, lp(x, r.uniform(1100, 2600) * (1 if far else 1.5), 1), r.uniform(0, dur), r.uniform(.2, 1) ** 1.5)
    for _ in range(int(cheers * dur)):
        v, p, a, d = CHEER[r.integers(6)]
        f = r.uniform(.75, 1.1)
        x = say(r, v, [(t, h * f) for t, h in p], a, d, r.uniform(1.15, 1.4), .15)
        add_wrapped(out, lp(x, 2200 if far else 3600, 1), r.uniform(0, dur), r.uniform(.5, 1.1))
    ir = room(r, 1.1 if far else .7, 2200 if far else 3500, 14)
    return loop_filter(out, lambda y: hp(verb(y, ir, 1.0 if far else .5)[:len(y)], 220))


@fx("crowd_far", "Surfers", "A crowd in the distance. Volume follows how many surfers are near the camera.", 1, -34, 1, loop=True,
    note="Fade in from 5 surfers, full at 40")
def _(r, i):
    return _crowd(r, 20, 9, True, .7)


@fx("crowd_big", "Surfers", "A big crowd close by. Fade it in on top of the far one.", 1, -29, 1, loop=True, note="Fade in from 40 surfers, full at 150")
def _(r, i):
    return _crowd(r, 16, 26, False, 2.6)


# ================================================================ water cannon

@fx("cannon_shot", "Water cannon", "The tower fires. All tiers of Flood, and Pressure before tier 3.", 8, -24, 4, 60, 7,
    note="Twin barrels: play two versions 90 ms apart. Monster waves: pitch 0.85")
def _(r, i):
    d = r.uniform(.62, .75)
    t = tline(d)
    f = r.uniform(.88, 1.12)
    x = 1.5 * np.sin(phase(f * (58 + 130 * np.exp(-t / .035)))) * ad(d, .004, .28)
    x += .55 * modes(f * np.array([196, 392, 590, 780]), [.16, .10, .07, .05], [1, .6, .4, .2], d, .002)   # the barrel
    add(x, metal(r, 700, 2600, 5, .05, .1), .0, .10)
    e = env([(0, 0), (.035, 1), (.2, .55), (d, 0)], d, 1.4)
    jet = svf(foam(r, len(t), 160, .6, -.5), r.uniform(500, 900) + r.uniform(1500, 2800) * e, .7)[0]
    x += r.uniform(.45, .8) * hp(jet, 260) * e
    return x + 1.1 * bubbles(r, d, 1100 * e, .0011, .006)


@fx("cannon_splash", "Water cannon", "The shot lands on the road.", 8, -25, 4, 60, 9)
def _(r, i):
    return splash(r, r.uniform(1.6, 3.0), r.uniform(.75, 1.0), r.uniform(.65, .95), .9, r.uniform(.7, 1.4))


@fx("cannon_wave", "Water cannon", "A rolling wave runs down the road (Flood tiers 4 and 5).", 5, -22, 3, 150, 7, note="Tier 5: pitch 0.85")
def _(r, i):
    d = r.uniform(1.6, 2.1)
    c = r.uniform(.65, .95)
    s = env([(0, 0), (.28, r.uniform(.55, .95)), (c - .25, r.uniform(.5, .8)), (c, 1), (c + .4, .5), (d, 0)], d, 1.5)
    x = surge(r, d, s, r.uniform(1700, 2100), 230, 1.2, .55, .9)
    add(x, splash(r, 2.2, .9, .75), c - .06, .35)          # the crest falls over
    return x


@fx("cannon_jet", "Water cannon", "One cutting shot through a line (Pressure tiers 3 to 5).", 6, -23, 3, 80, 6)
def _(r, i):
    d = r.uniform(.42, .66)
    n = secs(d)
    e = env([(0, 0), (.010, 1), (d * .5, r.uniform(.6, 1)), (d * .7, .35), (d, 0)], d)
    f = glide([(0, 1200), (.05, [1500, 2400, 1900, 2600, 1650, 2150][i]), (d * .6, [2000, 1300, 1700, 1900, 1100, 1500][i]), (d, r.uniform(500, 1000))], d)
    src = foam(r, n, 420, .45, -.4)
    x = svf(src, f, r.uniform(1.4, 3.6))[1] * 1.1 + r.uniform(.2, .7) * bp(src, r.uniform(300, 700), r.uniform(2400, 4200), 1)
    t = tline(d)
    x = x * e + .9 * np.sin(phase(70 + 150 * np.exp(-t / .02))) * ad(d, .002, .12)
    return x + .5 * bubbles(r, d, 700 * e, .0009, .003)


def _beam(r, d):
    n = secs(d)
    flutter = 1 + .16 * wobble(r, n, 11) + .08 * wobble(r, n, 31)
    src = foam(r, n, 380, .4, -.5)
    x = svf(src, 1500 * (1 + .05 * wobble(r, n, 3)), 1.8)[1] + .5 * bp(src, 300, 3600, 1)
    return (x + .5 * lp(white(r, n), 150) * 2) * np.clip(flutter, .4, 1.6) + .5 * bubbles(r, d, 800, .0009, .004)


@fx("cannon_beam_start", "Water cannon", "The Boss Melter's beam opens. Start the loop with it, 0.15 s fade in.", 1, -21, 2)
def _(r, i):
    d = .7
    x = _beam(r, d) * env([(0, 0), (.05, .2), (.25, 1), (.4, .9), (d, 0)], d)
    add(x, metal(r, 420, 2400, 7, .12, .3), 0, .30)
    t = tline(d)
    return x + 1.0 * np.sin(phase(glide([(0, 60), (.25, 130), (d, 90)], d))) * env([(0, 0), (.2, 1), (d, 0)], d)


@fx("cannon_beam_loop", "Water cannon", "The beam while it hits.", 1, -27, 2, loop=True, note="It hits harder over time: raise pitch from 1.0 to 1.25")
def _(r, i):
    return loop_of(lambda d: _beam(r, d), 4, .8)


@fx("cannon_beam_end", "Water cannon", "The beam stops. Fade the loop out over 0.1 s.", 1, -26, 2)
def _(r, i):
    d = .9
    x = _beam(r, d) * env([(0, 1), (.1, .55), (.35, .12), (d, 0)], d)
    for k in range(6):
        add(x, plop(r, r.uniform(500, 1100), .07, 1.6), .3 + .5 * r.random(), .35)
    return x


@fx("cannon_flood", "Water cannon", "The Tsunami Machine floods the whole road, every 16 s.", 2, -16, 1, prio="high", note="Turn the music down by 4 dB for 3 s")
def _(r, i):
    d = 6.0
    n = secs(d)
    t = tline(d)
    s = env([(0, 0), (.7, .35), (1.25, 1), (2.6, .8), (4, .35), (d, 0)], d, 1.3)
    x = surge(r, d, s, 3000, 180, 1.5, .8, 1.1) * 1.2
    x += 1.5 * lp(white(r, n), 75, 3) * 7 * s * (1 + .25 * wobble(r, n, 5))
    pump = np.sin(phase(glide([(0, 45), (1.1, 150), (1.4, 60), (d, 40)], d))) * env([(0, 0), (1.05, 1), (1.6, .3), (3, 0), (d, 0)], d)
    x += .9 * pump
    for k in range(9):
        add(x, splash(r, r.uniform(2, 4), 1.1, .8), 1.05 + r.exponential(.8), r.uniform(.3, .75))
    return x


# ================================================================ freezer

@fx("freezer_breath", "Freezer", "The penguin breathes out cold air: its normal attack.", 6, -25.5, 3, 80, 7)
def _(r, i):
    d = r.uniform(.75, .95)
    n = secs(d)
    e = env([(0, 0), (r.uniform(.09, .2), 1), (r.uniform(.3, .5), r.uniform(.45, .85)), (d, 0)], d, 1.5)
    src = pink(r, n, -.5)
    f = glide([(0, r.uniform(500, 800)), (r.uniform(.12, .3), [950, 1450, 1100, 1700, 1250, 1580][i]), (d, [750, 500, 600, 800, 420, 680][i])], d)
    x = svf(src, f, 2.0)[1] * 1.3 + svf(src, f * r.uniform(2, 3), 2.6)[1] * r.uniform(.1, .5) + .3 * bp(src, 250, 2600)
    x = x * e
    for k in range(7):
        q = r.uniform(3000, 6200)
        add(x, modes([q, q * 1.51], [.09, .05], [1, .4], .12, .0002), r.uniform(.1, d * .7), .05)
    return x + glitter(r, d, 11, (3300, 3800, 2900, 4200, 3500, 3100)[i]) * LIFT["ice"]


@fx("freezer_freeze", "Freezer", "A surfer or group freezes solid.", 6, -25, 3, 90, 9)
def _(r, i):
    d = r.uniform(.52, .70)
    end = d - .33
    x = np.zeros(secs(d))
    t0 = 0
    while t0 < end:                                                # crackle that speeds up as the ice closes
        q = r.uniform(1300, 4200)
        add(x, modes([q, q * 1.6], [.02, .014], [1, .5], .04, .0002), t0, r.uniform(.2, .7) * (.4 + 2 * t0))
        t0 += r.exponential(.026 * (1 - .75 * t0 / end) + .004)
    add(x, ice_ping(r, r.uniform(4200, 5200), r.uniform(800, 1100), .16), .02, .35)
    f = [1175, 1568, 1319, 988, 1760, 1480][i]
    add(x, modes(f * np.array([1, 2.76, 5.4]), [.32, .16, .08], [1, .35, .10], .34, .0004), end, .8)
    n = secs(d)
    x += .16 * bp(pink(r, n, -.5), 900, 4000) * env([(0, 0), (end - .04, 1), (end + .05, .2), (d, 0)], d)
    return lp(x, 8000, 1)


@fx("freezer_shatter", "Freezer", "Frozen surfers break free or burst into ice.", 6, -23, 3, 80, 9)
def _(r, i):
    d = .75
    x = shards(r, d, 34, 800, 4200, .10, .16) * .32
    n = secs(d)
    t = tline(d)
    x += 2.0 * bp(white(r, n), 450, 3200, 1) * np.exp(-t / .02)
    x += .9 * np.sin(phase(85 + 160 * np.exp(-t / .02))) * ad(d, .002, .13)
    add(x, ice_ping(r, 4600, 700, .14), 0, .5)
    return lp(x + .5 * crunch(r, d, env([(0, 900), (.2, 250), (d, 0)], d)), 9000, 1)


@fx("freezer_snowball_throw", "Freezer", "The penguin throws its giant snowball (Blizzard tier 3).", 3, -23, 2, 150, 7)
def _(r, i):
    d = .65
    x = whoosh(r, d, r.uniform(130, 220), r.uniform(700, 1200), r.uniform(.3, .5), 1.1, -.9) * 2.4
    add(x, crunch(r, .16, env([(0, 1200), (.16, 100)], .16), 350, 1500), .0, .35)
    t = tline(d)
    return x + .5 * np.sin(phase(glide([(0, 95), (.25, 190), (d, 110)], d))) * env([(0, 0), (.22, 1), (d, 0)], d)


def _roll(r, d):
    n = secs(d)
    turn = 1 + .45 * np.sin(TAU * 2.5 * tline(d))                    # it is not perfectly round
    x = lp(white(r, n), 120, 2) * 4.5 * turn
    return x + .45 * crunch(r, d, 520 * turn, 300, 1200) + .35 * bp(pink(r, n), 200, 900) * turn


@fx("freezer_snowball_loop", "Freezer", "The snowball rolls down the road.", 1, -26, 2, loop=True)
def _(r, i):
    return loop_of(lambda d: _roll(r, d), 4, .4)


@fx("freezer_snowball_hit", "Freezer", "The snowball bursts.", 4, -21, 2, 120, 8)
def _(r, i):
    d = .8
    t = tline(d)
    x = 1.6 * np.sin(phase(48 + 95 * np.exp(-t / .03))) * ad(d, .003, .3)
    x += 3.2 * lp(white(r, len(t)), 750) * ad(d, .004, .2)
    x += .55 * crunch(r, d, env([(0, 1800), (.12, 800), (.4, 120), (d, 0)], d), 300, 1500) * np.exp(-t / .25)
    return x + .05 * shards(r, d, 8, 1500, 3500)


@fx("freezer_ice_age", "Freezer", "Ice Age: the whole map freezes (Blizzard tier 6).", 1, -16, 1, prio="high", note="Turn the music down by 4 dB for 3 s")
def _(r, i):
    d = 4.4
    n = secs(d)
    x = whoosh(r, 1.3, 250, 2300, .8, 1.6, -.6) + .10 * bp(pink(r, secs(1.3)), 300, 1500) * env([(0, 1), (1.3, 0)], 1.3)
    x = np.pad(x, (0, n - len(x))) * 1.2
    t = np.maximum(tline(d) - 1.05, 0)
    on = tline(d) >= 1.05
    x += on * 2.2 * np.sin(phase(40 + 75 * np.exp(-t / .06))) * np.exp(-t / .22)
    x += on * .8 * bp(white(r, n), 300, 3800, 1) * np.exp(-t / .03)
    for k in range(16):
        add(x, ice_ping(r, r.uniform(3200, 5600), r.uniform(450, 1100), r.uniform(.15, .4)), 1.05 + r.exponential(.45), r.uniform(.2, .6))
    add(x, shards(r, 2.6, 90, 900, 5200, .16, .3), 1.08, .30)
    for k, m in enumerate((67, 74, 79, 83, 86, 91)):               # frozen G major: the key of the calm music
        f = float(hz(m))
        add(x, modes(f * np.array([1, 2.76]), [2.6, .9], [1, .16], 3.1, .002), 1.12 + .07 * k, .20)
    return x


# ================================================================ building

def _thunk(r, d, f=1.0):
    t = tline(d)
    x = 1.7 * np.sin(phase(f * (56 + 85 * np.exp(-t / .028)))) * ad(d, .002, .24)
    x += .55 * modes(f * np.array([215, 348, 560, 905]), [.12, .09, .07, .04], [1, .7, .5, .3], d, .0016)
    return x + .35 * lp(white(r, len(t)), 1600) * np.exp(-t / .012)


@fx("tower_build", "Building", "A new tower drops onto its square.", 3, -18.5, 1, 100, 3)
def _(r, i):
    d = 1.05
    x = np.zeros(secs(d))
    up = tline(.11)
    add(x, np.sin(phase(glide([(0, 260), (.11, 720)], .11))) * np.sin(np.pi * up / .11) ** 1.5, 0, .30)
    add(x, _thunk(r, .7, [1, 1.05, .95][i]), .10)
    add(x, _thunk(r, .4, 1.25), .27, .32)                          # it bounces once
    add(x, metal(r, 500, 2600, 9, .10, .3), .10, .16)
    for k, m in enumerate([("g4", "d5"), ("b4", "e5"), ("d5", "g5")][i]):
        add(x, marimba(midi(m), .5), .36 + .10 * k, .75)
    return x


@fx("tower_upgrade", "Building", "A normal upgrade: tiers 1, 2, 4 and 5.", 3, -18.5, 1, 100, 3)
def _(r, i):
    d = 1.35
    x = np.zeros(secs(d))
    for k in range(5):
        add(x, click(r, 900 * 1.12 ** k), .045 * k, .35)           # ratchet
    add(x, _thunk(r, .5, 1.2), .24, .75)
    add(x, metal(r, 420, 2400, 9, .16, .4), .24, .22)
    for k, m in enumerate([("g4", "b4", "d5"), ("d4", "g4", "b4"), ("b4", "d5", "g5")][i]):
        add(x, marimba(midi(m), .6), .30 + .085 * k, .9)
        add(x, vibes(midi(m) + 12, .7), .30 + .085 * k, .32)
    return x


@fx("tower_transform_3", "Building", "The big change at tier 3.", 1, -16, 1, prio="high")
def _(r, i):
    d = 2.9
    x = np.zeros(secs(d))
    k, at = 0, 0
    while at < .72:                                                # winding up, faster and faster
        add(x, click(r, 620 * 1.055 ** k), at, .32)
        at += .10 * .90 ** k + .012
        k += 1
    add(x, whoosh(r, .8, 220, 1700, .93, 1.8), 0, .8)
    for j in range(3):
        add(x, _thunk(r, .4, 1 + .12 * j), .20 + .2 * j, .45)
        add(x, metal(r, 320 * 1.2 ** j, 2300, 8, .15, .4), .20 + .2 * j, .22)
    add(x, _thunk(r, .7, .85), .82, 1.1)
    add(x, chord("g", 2.0, .85), .82, 1.5)
    add(x, clap(1), .82, .5)
    for j, m in enumerate(("g4", "b4", "d5", "g5")):
        add(x, vibes(midi(m), 1.1), .92 + .08 * j, .5)
    return x


@fx("tower_transform_6", "Building", "The final form at tier 6. Fits the full-screen moment.", 1, -13.5, 1, prio="high", note="Turn the music down by 8 dB for 3.5 s")
def _(r, i):
    d = 5.2
    x = np.zeros(secs(d))
    at, k = 0, 0
    while at < 1.38:                                               # drum roll that climbs
        add(x, tom([0, 0, 3, 3, 7, 7, 12, 12][min(int(at / .175), 7)], k, .45 + .4 * at / 1.4), at, .75)
        at += .0875
        k += 1
    add(x, whoosh(r, 1.5, 180, 2400, .94, 2.0), 0, 1.0)
    riser = np.sin(phase(glide([(0, 98), (1.4, 392)], 1.45))) * env([(0, 0), (1.35, 1), (1.45, 0)], 1.45, 2)
    add(x, riser, 0, .4)
    add(x, _thunk(r, .9, .72), 1.42, 1.5)
    add(x, crash(0), 1.42, .8)
    add(x, chord((43, 50, 55, 59, 62, 67), 3.6, .95, .010, .7, bend=[(0, 0), (1.5, 0), (1.9, -1.2), (2.5, 0)]), 1.42, 1.9)
    for j, (b, m) in enumerate(((0, "g4"), (.13, "b4"), (.26, "d5"), (.39, "g5"), (.65, "e5"), (.78, "g5"), (1.04, "b5"))):
        add(x, vibes(midi(m), 1.5), 1.55 + b, .55)
        add(x, marimba(midi(m), .6), 1.55 + b, .4)
    for b in (.78, 1.04, 1.30):
        add(x, clap(int(b * 10), 1, 8), 1.42 + b, .7)
    return x


# ================================================================ water tank

def _tank(r, d, v=1.0):
    """A huge can full of water: slow deep modes and a steel shell."""
    x = 1.6 * modes([54, 81, 118], [.55, .4, .3], [1, .6, .4], d, .004, .35, .03)
    x += .5 * modes([188, 263, 371, 498, 640, 905], [.5, .42, .33, .25, .18, .1], [1, .8, .7, .5, .35, .2], d, .0014)
    return x * v


@fx("tank_hit", "Water tank", "Surfers hit the tank.", 6, -20, 2, 180, 6, prio="high")
def _(r, i):
    d = .95
    x = _tank(r, d)
    t = tline(d)
    x += .5 * lp(white(r, len(t)), 1500) * np.exp(-t / .009)
    s = env([(0, 0), (.2, 1), (.4, .3), (.6, .6), (d, 0)], d, 1.5)      # the water inside sloshes twice
    return x + .30 * surge(r, d, s, 900, 200, .5, .2, .7)


@fx("tank_crack", "Water tank", "A new crack: once at 70% health and again at 35%.", 2, -17, 1, prio="high")
def _(r, i):
    d = 1.6
    n = secs(d)
    x = np.zeros(n)
    at = 0
    for k in range(9 + 5 * i):                                     # the crack runs across the glass in jumps
        t = tline(.12)
        snap = bp(white(r, len(t)), 900, 6500, 1) * np.exp(-t / .0035)
        q = r.uniform(1500, 3400)
        snap += .5 * modes([q, q * 1.47, q * 2.1], [.10, .06, .04], [1, .6, .3], .12, .00012)
        add(x, snap, at, (1.3 if k in (0, 5) else .6) * r.uniform(.7, 1))
        at += r.exponential(.045) + .012
    add(x, _tank(r, 1.0), 0, .55)
    add(x, squeak(r, [(0, 260), (.3, 420), (.5, 330)], .5, .3, 900), .35, .16)       # glass under strain
    leak = svf(foam(r, n, 300, .5, -.5), 1700, 1.4)[1] * env([(0, 0), (.6, 0), (.85, 1), (1.2, .8), (d, 0)], d)
    return x + .42 * leak + .5 * bubbles(r, d, 700 * env([(0, 0), (.6, 0), (.9, 1), (d, 0)], d), .001, .004)


@fx("tank_alarm_loop", "Water tank", "The tank is leaking badly (35% or less) and a wave is running.", 1, -24, 1, loop=True, prio="high",
    note="One loop is 3 s: two sobbing horn calls and a bell. After 9 s turn it down by 6 dB")
def _(r, i):
    d = 3.0
    x = np.zeros(secs(d))
    for k in range(2):
        y = say(r, [(0, "w"), (.16, "a"), (.42, "a"), (.6, "u")], [(0, 330), (.2, 494), (.42, 440), (.62, 330)],
                [(0, 0), (.07, 1), (.45, .9), (.62, 0)], .62, 1.0, .03, .003, trill=.18, trill_hz=7)
        add_wrapped(x, lp(y, 3200, 1), .02 + .72 * k, .8)
    for k in range(2):
        b = modes([988, 1976 * 1.004, 2960, 4150], [.8, .45, .3, .2], [1, .5, .3, .12], .9, .0004)
        add_wrapped(x, b, 1.62 + .22 * k, .42)
    return x + .10 * loop_of(lambda s: bubbles(r, s, 260, .0012, .006), d, .4) * 3


@fx("tank_burst", "Water tank", "The tank bursts and the round is lost.", 1, -12.5, 1, prio="high", note="Stop the battle music with a 0.3 s fade and start music_lose 2.5 s later")
def _(r, i):
    d = 6.5
    n = secs(d)
    x = np.zeros(n)
    for k in range(7):
        t = tline(.12)
        add(x, bp(white(r, len(t)), 900, 6000, 1) * np.exp(-t / .004), k * .055 * .9 ** k, .3 + .06 * k)
    t = np.maximum(tline(d) - .38, 0)
    on = tline(d) >= .38
    x += on * 2.4 * np.sin(phase(34 + 90 * np.exp(-t / .07))) * np.exp(-t / .32)
    x += on * 1.3 * lp(white(r, n), 1800, 1) * np.exp(-t / .07)
    add(x, shards(r, 2.4, 110, 1300, 7000, .20, .22), .38, .42)
    add(x, _tank(r, 1.6), .38, 1.0)
    s = env([(0, 0), (.4, 0), (.9, 1), (2.3, .85), (4, .4), (d, 0)], d, 1.3)
    x += 1.4 * surge(r, d, s, 3000, 170, 1.6, .7, 1.1)
    x += lp(white(r, n), 70, 3) * 8 * s
    for k in range(10):
        add(x, splash(r, r.uniform(2, 4), 1.1, .8), .6 + r.exponential(1.0), r.uniform(.3, .7))
    for k in range(9):                                             # the last air comes up
        add(x, plop(r, r.uniform(170, 420), r.uniform(.12, .2), 1.8), 4.2 + .16 * k + r.uniform(0, .08), .5 * .9 ** k)
    add(x, squeak(r, [(0, 900), (.07, 1250), (.2, 620)], .2), 5.75, .75)     # the duck floats by
    return x


# ================================================================ the car

@fx("car_hit", "Buggy", "A surfer hits the buggy.", 6, -22.5, 2, 150, 8, prio="high")
def _(r, i):
    d = .42
    t = tline(d)
    x = 1.2 * np.sin(phase(68 + 95 * np.exp(-t / .02))) * ad(d, .002, .16)
    f = r.uniform(.9, 1.12)
    x += .55 * modes(f * np.array([232, 341, 468, 655, 890, 1270]), [.2, .17, .13, .1, .07, .05], [1, .9, .7, .6, .4, .3], d, .0009)
    x += .4 * lp(white(r, len(t)), 2600) * np.exp(-t / .006)
    for k in range(3):                                             # loose parts rattle after it
        add(x, metal(r, 1300, 3600, 4, .04, .08), .06 + .045 * k + r.uniform(0, .02), .13)
    return x


@fx("car_critical", "Buggy", "The buggy drops to 30 health or less. Once, then start the loop.", 1, -18, 1, prio="high")
def _(r, i):
    d = 1.5
    x = np.zeros(secs(d))
    add(x, boing(r, 150, .8, 11, .35), .0, .45)
    add(x, metal(r, 260, 2300, 12, .22, .5), 0, .5)
    for k, at in enumerate((.12, .25, .41, .6)):                    # the engine coughs
        t = tline(.12)
        add(x, lp(white(r, len(t)), 700) * np.sin(np.pi * t / .12) ** .6 * 1.3 + .8 * np.sin(TAU * 74 * t) * np.exp(-t / .04), at, .9 * .85 ** k)
    for k in range(2):
        add(x, marimba(midi("b4") - 5 * k, .5), .78 + .17 * k, 1.1)
        add(x, modes([hz(71 - 5 * k) * 2, hz(71 - 5 * k) * 5.4], [.4, .1], [1, .2], .45, .0005), .78 + .17 * k, .25)
    return x


@fx("car_critical_loop", "Buggy", "Runs quietly while the buggy has 30 health or less.", 1, -33, 1, loop=True)
def _(r, i):
    d = 2.4
    n = secs(d)
    x = np.zeros(n)
    for k in range(16):                                            # a loose panel
        add_wrapped(x, metal(r, 700, 2600, 5, .05, .1), k * d / 16 + r.uniform(0, .05), r.uniform(.1, .5))
    steam = loop_of(lambda s: bp(foam(r, secs(s), 60, .6, -.4), 1100, 4600), d, .4)
    x += .20 * steam * (1 + .6 * np.sin(TAU * tline(d) / d * 2))
    for k in range(2):
        b = modes([494, 988], [.22, .12], [1, .3], .3, .003)
        add_wrapped(x, b, k * 1.2, .5)
    return x


@fx("car_wrecked", "Buggy", "The buggy falls apart and the round is lost.", 1, -14, 1, prio="high", note="Start music_lose 1.8 s later")
def _(r, i):
    d = 4.2
    x = np.zeros(secs(d))
    t = tline(.8)
    add(x, 2.0 * np.sin(phase(42 + 110 * np.exp(-t / .035))) * ad(.8, .002, .4), 0)
    add(x, lp(white(r, len(t)), 2600, 1) * np.exp(-t / .05), 0, 1.1)
    add(x, metal(r, 180, 2800, 26, .35, .9, .0008), 0, .45)
    for k in range(24):                                            # doors, bolts, cooler
        at = .08 + r.exponential(.42)
        lo = r.choice([240, 420, 800, 1500])
        add(x, metal(r, lo, lo * 5, 7, .12, .3), at, r.uniform(.15, .4) * np.exp(-at / 1.6))
    add(x, boing(r, 135, 1.1, 9, .4), .45, .5)
    # The hubcap spins on the ground, faster and lower until it lies flat.
    m = 1.75
    tt = tline(m)
    beat = 7 / np.maximum(1 - tt / (m + .06), .02) ** .55
    ring = metal(r, 560, 3300, 9, 6, m, .001, .1)
    wob = np.maximum(np.sin(phase(beat)), 0) ** 3
    add(x, ring * wob * (1 - tt / m) ** .6, 1.35, .55)
    add(x, metal(r, 400, 2500, 9, .10, .2), 3.10, .3)
    add(x, squeak(r, [(0, 520), (.1, 600), (.42, 290)], .42, .25, 1200), 3.35, .75)   # one last honk
    return x


@fx("car_repair", "Buggy", "The drive-thru garage works on the buggy. Exactly 4 s, like the repair.", 1, -21, 1, note="Stop with a 0.2 s fade if the player leaves early", keep=True)
def _(r, i):
    d = 4.0
    n = secs(d)
    t = tline(d)
    x = np.zeros(n)
    e = env([(0, .15), (.25, 1), (3.6, 1), (d, 0)], d)
    spin = .55 + .45 * np.sin(TAU * 5.5 * t)                        # brushes going round
    x += .55 * bp(foam(r, n, 200, .5, -.6), 400, 3800, 1) * spin * e
    hum = sum(np.sin(TAU * 98 * k * t) / k for k in (1, 2, 3, 5)) * .18
    x += hum * e
    for at, count in ((.35, 9), (1.45, 7), (2.75, 11)):            # impact wrench
        for k in range(count):
            add(x, metal(r, 780, 3100, 6, .035, .07), at + .036 * k, .30)
            add(x, click(r, 420), at + .036 * k, .12)
    for k, at in enumerate((.95, 1.12, 1.29, 2.25, 2.42, 3.35)):   # hammer
        add(x, modes([610, 1540, 2680], [.12, .08, .05], [1, .6, .3], .2, .0005), at, .55)
        add(x, _thunk(r, .2, 1.8), at, .25)
    tape = bp(white(r, secs(.3)), 900, 5000, 1) * (.4 + .6 * (np.sin(TAU * 95 * tline(.3)) > 0)) * env([(0, 0), (.1, .6), (.27, 1), (.3, 0)], .3)
    add(x, tape, 1.85, .45)
    return x + .8 * bubbles(r, d, 420 * e, .0012, .005)


@fx("car_repair_done", "Buggy", "The buggy is as good as new.", 1, -18, 1)
def _(r, i):
    d = 1.3
    x = np.zeros(secs(d))
    for k, m in enumerate(("d5", "g5", "b5")):
        add(x, vibes(midi(m), .9), .09 * k, .9)
        add(x, marimba(midi(m), .4), .09 * k, .6)
    for k, l in ((0, .09), (1, .17)):                              # beep beep
        f = tline(l)
        h = sum(np.tanh(1.5 * np.sin(TAU * q * f)) for q in (392, 494)) * np.sin(np.pi * f / l) ** .4
        add(x, lp(h, 2600), .42 + .15 * k, .22)
    return x


# ================================================================ xp and waves

@fx("xp_small", "XP and waves", "Picking up a small drop.", 5, -30, 3, 35, 2,
    note="Versions are 5 notes going up. In a row of pickups play 1, 2, 3, 4, 5 and stay on 5. Start again after 0.6 s", per="step up")
def _(r, i):
    m = (67, 71, 74, 76, 79)[i] + 12
    f = float(hz(m))
    x = modes(f * np.array([1, 2.0, 3.98]), [.16, .10, .05], [1, .22, .22], .2, .0005)
    return x + .3 * np.pad(plop(r, f * .5, .05, 1.5), (0, secs(.2) - secs(.05)))


@fx("xp_large", "XP and waves", "Picking up a big drop.", 3, -23, 2, 120, 2)
def _(r, i):
    d = .95
    x = np.zeros(secs(d))
    for k, m in enumerate([("g5", "b5", "d6", "g6"), ("b4", "d5", "g5", "b5"), ("d5", "g5", "b5", "d6")][i]):
        add(x, vibes(midi(m), .75, .9), .055 * k, .7)
        add(x, marimba(midi(m), .35), .055 * k, .6)
    return x + .12 * np.pad(tambourine(i), (secs(.16), secs(d) - secs(.16) - secs(.22)))[:secs(d)]


@fx("wave_start", "XP and waves", "The start signal: the sign drops and the ships land.", 1, -16, 1, prio="high", note="2.9 s, as long as the sign hangs")
def _(r, i):
    d = 3.3
    x = np.zeros(secs(d))
    add(x, conch([(0, 147), (.10, 196), (.5, 196)], .5), 0, 1.0)
    add(x, conch([(0, 220), (.12, 294), (1.1, 294), (1.25, 285)], 1.25, 1, 1), .54, 1.25)
    for k, (b, m, v) in enumerate(((0, 9, .7), (.25, 9, .6), (.5, 5, .8), (.75, 5, .6), (1, 2, .9), (1.25, 2, .7), (1.5, -2, 1), (1.75, -2, .8))):
        add(x, tom(m, k, v), 1.3 + b * .375, .85)
    add(x, _thunk(r, .7, .9), 2.05, .9)
    add(x, chord("em", 1.25, .9, .008, .6), 2.05, 1.3)
    ir = room(rng("hill"), .9, 3200)
    return verb(x, ir, .22)[:len(x)]


@fx("round_start", "XP and waves", "A round begins: here we go, and first we build.", 1, -17, 1, 0, 0, prio="high",
    real=((2.8, 4.2), (250, 1900), (0, 3.2), (.2, 3.6), "a band counting itself in"), note="For the game's event RoundStart, 2D. Exactly 3.0 s, four beats of music_build: start that 3.0 s after it", hits=(3.0,))
def _(r, i):
    d = 4.0
    x = np.zeros(secs(d))
    b = .75
    for k in range(3):                                             # one, two, three on the sticks
        add(x, modes([1250, 1980, 2900], [.035, .025, .015], [1, .6, .3], .08, .0002), b * k, 1.0)
        add(x, kick(k), b * k, .35)
    add(x, squeak(r, [(0, 620), (.05, 900), (.12, 740)], .13, .1, 1600), .36, .40)          # the duck is ready too
    add(x, lick([(0, "d4", .18), (.1875, "g4", .18), (.375, "b4", .34, -2), (.75, "d5", .16), (.9375, "e5", .16), (1.125, "d5", .34)], 2.0, .55, .34), 1.5, .85)
    for k in range(4): add(x, tom([5, 5, 0, -3][k], k, .5 + .1 * k), 2.25 + .1875 * k, .7)
    add(x, chord("g", 1.0, .8, .022, .5, .5, 2.4, 1.1), 3.0, 1.1)
    add(x, _thunk(r, .4, 1.1), 3.0, .7)
    add(x, vibes(79, .9), 3.0, .5)
    return x


@fx("wave_last_rush", "XP and waves", "LAST RUSH! drops in during the final wave.", 1, -15.5, 1, prio="high")
def _(r, i):
    d = 3.0
    x = np.zeros(secs(d))
    for k in range(3):
        add(x, conch([(0, 247), (.05, 330), (.26, 330)], .28, 1.1, k), .02 + .30 * k, 1.1)
    add(x, conch([(0, 330), (.08, 392), (.8, 392), (.95, 380)], .95, 1.2, 5), .92, 1.25)
    ev = [dict(t=.92 + .094 * k, dur=.09, n=52 + [0, 0, 3, 3, 5, 5, 7, 7, 10, 10, 11, 11][k], v=.6 + .03 * k) for k in range(12)]
    g = amp(string(ev, d, seed=5), 1.8)
    x += .55 * (g + .5 * signal.fftconvolve(g, spring(1))[:len(g)])
    for k in range(12):
        add(x, tom([9, 9, 7, 7, 5, 5, 3, 3, 0, 0, -3, -3][k], k, .5 + .04 * k), .92 + .094 * k, .7)
    add(x, _thunk(r, .7, .85), 2.05, 1.1)
    add(x, chord("em", .95, 1, .006, .6), 2.05, 1.4)
    return x


@fx("road_open", "XP and waves", "A new road opens. Play it at the new landing, and quieter for everyone.", 1, -17, 1, prio="high")
def _(r, i):
    d = 2.7
    x = np.zeros(secs(d))
    # A heavy wooden gate: creak, swing, bang.
    n = secs(.75)
    f = glide([(0, 95), (.4, 150), (.75, 120)], .75) * (1 + .10 * wobble(r, n, 14))
    pulses = np.diff(np.floor(phase(f) / TAU), prepend=0) > 0
    creak = signal.fftconvolve(pulses * r.uniform(.5, 1, n), modes([410, 980, 1650, 2500], [.03, .025, .02, .015], [1, .8, .6, .3], .05, .0003))[:n]
    add(x, creak * env([(0, 0), (.1, 1), (.6, .8), (.75, 0)], .75), 0, .55)
    add(x, _thunk(r, .6, .8), .76, 1.2)
    add(x, modes([172, 305, 498, 760], [.2, .15, .1, .07], [1, .8, .6, .4], .4, .0016), .76, .8)
    add(x, lick([(0, "b3", .22), (.24, "e4", .22), (.48, "g4", .2), (.70, "a#4", .95, -2)], 1.9, .7), .80, .95)
    for k in range(2):
        add(x, tom(-2 + 5 * k, k), .80 + .24 * (k + 1), .4)
    return x


@fx("wave_clear", "XP and waves", "All clear: the wave is beaten.", 1, -16, 1, prio="high", note="The battle music goes back to its first layer")
def _(r, i):
    d = 3.6
    x = np.zeros(secs(d))
    b = .1875
    add(x, lick([(0, "d4", b), (b, "g4", b), (2 * b, "a4", b), (3 * b, "e5", 2.5 * b, -2), (5.5 * b, "d5", b), (6.5 * b, "a4", 1.4 * b), (8 * b, "b4", 3 * b, -2)], 2.8, .5), 0, .9)
    add(x, chord("c", 1.0, .7, .010, .4), 4 * b, .55)
    add(x, chord("g", 2.0, .95, .014, .6), 8 * b, 1.35)
    add(x, _thunk(r, .6, 1), 8 * b, .7)
    add(x, crash(1), 8 * b, .35)
    for k in (0, 2, 4, 6):
        add(x, kick(k), k * b, .5)
    for k in (9.99, 11, 12):
        add(x, clap(int(k), 1, 8), k * b, .75)
    for k, m in enumerate(("g5", "b5", "d6")):
        add(x, vibes(midi(m), 1.3), (8 + .5 * k) * b, .4)
    return x


# ================================================================ race items

def _pop(r, f=1.0):
    """A rubber skin that snaps away: a very short bang with a hollow ring."""
    t = tline(.08)
    return 1.4 * bp(white(r, len(t)), 500 * f, 3800 * f, 1) * np.exp(-t / .006) + .8 * np.sin(phase(f * (170 + 320 * np.exp(-t / .006)))) * np.exp(-t / .018)


def _flap(r, f=1.0, d=.13):
    """One beat of a big wing: a soft push of air with some feather rustle."""
    e = np.sin(np.pi * np.clip(tline(d) / d, 0, 1)) ** 1.6
    return (2.0 * lp(white(r, secs(d)), 420 * f) + .35 * bp(white(r, secs(d)), 900, 3200)) * e


def _caw(r, f, d, rough=.25):
    """A gull up close: nasal, with a crack in the voice."""
    return say(r, [(0, "i"), (.05, "e"), (d * .6, "a"), (d, "a")], [(0, f * .75), (.04, f * 1.2), (d * .5, f), (d, f * .7)],
               [(0, 0), (.02, 1), (d * .75, .8), (d, 0)], d, 1.25, .2, .02, trill=rough, trill_hz=48)


@fx("race_item_box", "Race", "Driving through an item box.", 3, -20, 2, 80, 4)
def _(r, i):
    d = .9
    x = np.zeros(secs(d))
    add(x, _pop(r, 1.2), 0, .55)
    for k in range(6):                                             # the frame flies apart
        q = r.uniform(420, 1300)
        add(x, modes([q, q * 1.6, q * 2.7], [.07, .05, .03], [1, .5, .3], .12, .0007), .01 + r.exponential(.07), .35)
    for k, m in enumerate([("a4", "c5", "e5", "a5"), ("c5", "e5", "a5", "c6"), ("e4", "a4", "c5", "e5")][i]):
        add(x, marimba(midi(m), .5), .10 + .06 * k, .9)
    return x


@fx("race_balloon_throw", "Race", "Throwing the water balloon.", 3, -23, 2, 80, 7)
def _(r, i):
    d = .55
    x = whoosh(r, d, 260, 1300, .3, 1.3, -.8) * 1.6
    w = .42                                                        # it wobbles through the air
    t = tline(w)
    f = r.uniform(150, 190) * (1 + .28 * np.sin(TAU * 13 * t) * np.exp(-t / .3))
    add(x, (np.sin(phase(f)) + .3 * np.sin(2 * phase(f))) * np.sin(np.pi * t / w) ** .8, .03, .55)
    return x + .6 * bubbles(r, d, 300, .0015, .005)


@fx("race_balloon_burst", "Race", "The water balloon bursts on a racer or the road.", 5, -20, 3, 60, 8)
def _(r, i):
    x = splash(r, r.uniform(1.4, 2.2), .85, .9, 1.0, 1.2)
    add(x, _pop(r, r.uniform(.8, 1.2)), 0, 1.3)
    return x


@fx("race_banana_drop", "Race", "A banana board lands on the road.", 3, -23, 2, 80, 6)
def _(r, i):
    d = .7
    x = np.zeros(secs(d))
    f = r.uniform(.9, 1.1)
    for k, (at, v) in enumerate(((0, 1), (.15, .55), (.25, .3), (.31, .16))):      # a hollow board bounces to rest
        add(x, modes(f * np.array([262, 415, 698, 1120]), [.13, .10, .07, .04], [1, .7, .5, .25], .3, .0012), at, v)
    add(x, squeak(r, [(0, 480), (.06, 700), (.13, 560)], .13, .15, 1000), .02, .35)
    return x


@fx("race_banana_slip", "Race", "Someone slips on the banana board and spins.", 4, -20, 2, 120, 6)
def _(r, i):
    d = 1.05
    n = secs(d)
    f0 = r.uniform(520, 640)
    a, b, turns = [(1.7, 1.25, 9), (1.2, 1.8, 6), (2.0, 1.0, 12), (1.45, 1.6, 7.5)][i]
    spin = 1 + r.uniform(.2, .4) * np.sin(phase(glide([(0, turns), (d, turns * .45)], d))) * env([(0, 0), (.2, 1), (d, .6)], d)
    f = glide([(0, f0 * .7), (r.uniform(.07, .16), f0 * a), (r.uniform(.4, .6), f0 * b), (d, f0 * .55)], d) * spin
    x = (np.sin(phase(f)) + .4 * np.sin(2 * phase(f)) + .15 * np.sin(3 * phase(f))) * env([(0, 0), (.02, 1), (.6, .7), (d, 0)], d)
    rub = svf(pink(r, n, -.4), f * 1.6, 3)[1] * env([(0, 0), (.05, 1), (.7, .6), (d, 0)], d)
    x = .55 * lp(x, 3600) + .5 * rub
    add(x, boing(r, r.uniform(150, 190), .45, 13, .35), r.uniform(.38, .58), .34)
    return x


@fx("race_wave_roll", "Race", "A mini wave races down the track.", 3, -22, 2, 150, 6)
def _(r, i):
    d = r.uniform(1.4, 1.6)
    s = env([(0, 0), (.12, .9), (.5, .7), (.8, 1), (d, 0)], d, 1.4)
    x = surge(r, d, s, r.uniform(1900, 2400), 280, .7, .7, .9)
    t = tline(d)
    return x + .35 * np.sin(phase(glide([(0, 110), (.2, 210), (d, 90)], d))) * s ** 2


@fx("race_wave_hit", "Race", "The mini wave carries a racer off.", 3, -20, 2, 120, 7)
def _(r, i):
    d = 1.0
    x = splash(r, r.uniform(2.4, 3), d, .8, 1.1, 1.1)
    for k in range(5):
        add(x, plop(r, 260 * 1.22 ** k * r.uniform(.95, 1.05), .10, 1.6), .22 + .075 * k, .55)      # up it goes
    return x


@fx("race_gull_call", "Race", "The seagull thief is on its way: a warning for whoever is hunted.", 3, -20, 1, 400, 4, prio="high")
def _(r, i):
    d = 1.25
    x = np.zeros(secs(d))
    f = (820, 900, 760)[i]
    for k, (at, l) in enumerate([((0, .26), (.31, .2), (.55, .42)), ((0, .2), (.24, .2), (.48, .5)), ((0, .4), (.46, .2), (.7, .3))][i]):
        add(x, _caw(r, f * (1.0, 1.08, .96)[k], l), at, .9)
    for k in range(5):
        add(x, _flap(r, 1.1), .06 + .21 * k, .30)
    return lp(x, 6000, 1)


@fx("race_gull_grab", "Race", "The seagull swoops in and steals the item.", 3, -20, 1, 200, 6, prio="high")
def _(r, i):
    d = 1.15
    x = np.zeros(secs(d))
    add(x, whoosh(r, .42, 300, 1700, .8, 1.3, -.7), 0, 1.4)
    add(x, _thunk(r, .2, 1.7), .34, .5)
    add(x, _pop(r, .8), .34, .30)
    for k in range(5):                                             # heavy wings, now with luggage
        add(x, _flap(r, r.uniform(.9, 1.1), .12), .42 + .125 * k, .85 * .86 ** k)
    add(x, _caw(r, (880, 960, 820)[i], .22, .15), .60, .6)
    return lp(x, 7000, 1)


@fx("race_gull_laugh", "Race", "The gull got away with it: heh heh heh.", 2, -22, 1, 600, 5)
def _(r, i):
    d = 1.15
    x = np.zeros(secs(d))
    for k in range(5):
        add(x, _caw(r, (940, 860)[i] * .95 ** k, .12, .1), (.155 + .012 * k) * k, .95 * .92 ** k)
    ir = room(rng("canyon"), .5, 3000)
    return verb(lp(x, 6000, 1), ir, .25)


# ================================================================ rubber duck and menus

@fx("ui_hop", "Menus", "The duck hops onto something new.", 6, -30, 1, 40, 4, note="2D. A new hop cuts the last one")
def _(r, i):
    f = 690 * 2 ** ((i * 5 % 6) / 12)
    x = np.zeros(secs(.13))
    add(x, squeak(r, [(0, f), (.03, f * [1.38, 1.6, 1.2][i % 3]), (.07, f * 1.2)], .07, .12, 1500), 0, .8)
    t = tline(.05)
    add(x, np.sin(phase(glide([(0, 250), (.05, 150)], .05))) * np.exp(-t / .014), .062, .7)      # and lands
    return x


@fx("ui_click", "Menus", "Pressing a button.", 3, -25, 1, 60, 3, note="2D")
def _(r, i):
    f = (620, 660, 590)[i]
    x = np.zeros(secs(.28))
    add(x, squeak(r, [(0, f), (.035, f * .82), (.06, f * .9)], .06, .2, 1200), 0, .7)
    add(x, squeak(r, [(0, f * 1.25), (.05, f * 1.9), (.14, f * 1.6)], .14, .1, 1700) * env([(0, 1), (.08, 1), (.14, 0)], .14), .075, .9)
    add(x, modes([310, 720], [.05, .03], [1, .4], .1, .0008), 0, .9)
    return x


@fx("ui_back", "Menus", "Going back or closing.", 2, -26, 1, 60, 3, note="2D")
def _(r, i):
    f = (980, 920)[i]
    x = np.zeros(secs(.24))
    add(x, squeak(r, [(0, f), (.05, f * .85), (.16, f * .5)], .16, .14, 1300), 0, .9)
    add(x, plop(r, 380, .08, .6), .12, .5)
    return x


@fx("ui_denied", "Menus", "You can't afford that. Together with the shaking button.", 2, -22, 1, 150, 2, note="2D")
def _(r, i):
    x = np.zeros(secs(.5))
    f = (430, 405)[i]
    for k in range(2):
        add(x, squeak(r, [(0, f * (1 - .16 * k)), (.13 + .05 * k, f * (.86 - .2 * k))], .14 + .06 * k, .25, 800), .17 * k, .8)
        add(x, modes([165, 290, 420], [.09, .06, .04], [1, .6, .3], .15, .002), .17 * k, 1.0)
    return x


@fx("ui_pause", "Menus", "Time stops: pausing or opening the building view.", 1, -21, 1, note="2D. Cross to music_build over 0.6 s")
def _(r, i):
    d = .75
    x = np.zeros(secs(d))
    t = tline(.42)
    f = glide([(0, 640), (.42, 150)], .42)
    add(x, (np.sin(phase(f)) + .3 * np.sin(2 * phase(f))) * np.sin(np.pi * np.clip(t / .42, 0, 1)) ** .7, 0, .45)
    add(x, whoosh(r, .5, 300, 1500, .15, 1.2), 0, .6)
    for k, m in enumerate(("d5", "g4")):
        add(x, vibes(midi(m), .5), .12 + .12 * k, .7)
    add(x, squeak(r, [(0, 720), (.05, 900), (.1, 780)], .1), .45, .35)
    return x


@fx("ui_resume", "Menus", "Time runs again: back to driving.", 1, -21, 1, note="2D. Cross back to the battle music over 0.4 s")
def _(r, i):
    d = .7
    x = np.zeros(secs(d))
    t = tline(.34)
    f = glide([(0, 170), (.34, 760)], .34)
    add(x, (np.sin(phase(f)) + .3 * np.sin(2 * phase(f))) * np.sin(np.pi * np.clip(t / .34, 0, 1)) ** .7, 0, .42)
    add(x, whoosh(r, .45, 300, 1900, .75, 1.2), 0, .6)
    for k, m in enumerate(("g4", "d5")):
        add(x, vibes(midi(m), .45), .16 + .10 * k, .7)
    add(x, kick(1), .34, .5)
    return x


# ================================================================ background

def _gull(r, v=1.0):
    """A gull far away: a few falling cries."""
    k = r.integers(3, 6)
    out = np.zeros(secs(.38 * k + .4))
    f = r.uniform(900, 1150)
    for j in range(k):
        d = r.uniform(.2, .3)
        p = [(0, f * .8), (.05, f * 1.25), (d, f * .82)]
        x = say(r, [(0, "i"), (.06, "e"), (d, "a")], p, [(0, 0), (.03, 1), (d * .7, .7), (d, 0)], d, 1.3, .1, .01)
        add(out, x, .38 * j * r.uniform(.94, 1.05), (.6 + .4 * np.sin(np.pi * (j + .5) / k)) * v)
    return lp(out, 2600, 1)


@fx("beach_loop", "Background", "The quiet beach under everything, also behind menus.", 1, -38, 1, loop=True,
    note="2D. For a wide beach play it twice, left and right, the second one started 23 s in")
def _(r, i):
    d = 60.0
    n = secs(d)
    x = np.zeros(n)
    at = 0.0
    while at < d - 3:                                              # waves come in at their own pace
        w = r.uniform(6.0, 8.5)
        s = env([(0, 0), (w * .2, .35), (w * .36, .9), (w * .46, 1), (w * .62, .55), (w, 0)], w, 1.4)
        y = surge(r, w, s, r.uniform(900, 1400), 240, .45, .55, .10)
        add_wrapped(x, y, at, r.uniform(.45, 1))
        at += r.uniform(4.2, 8.0)
    far = loop_of(lambda s: bp(pink(r, secs(s), -1.4), 60, 700, 1), d, 3)
    wind = loop_of(lambda s: svf(pink(r, secs(s), -1), 420 * 2 ** wobble(r, secs(s), .15, .4), 1.4)[1], d, 3)
    x += .28 * far + .20 * wind
    x = loop_filter(x, lambda y: hp(y, 60, 3))
    ir = room(r, 1.4, 2500, 6)
    for g in (9, 27.5, 46):
        add_wrapped(x, verb(_gull(r), ir, .9), g + r.uniform(-2, 2), .16)
    return x
