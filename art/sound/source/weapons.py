"""The buggy's weapons. Up to six fire by themselves for 20 minutes, so each has its own place:

  whale, meteor      the deep boom, rare
  bubble tuba        one low note (75 to 200 Hz), tuned to the music
  beach ball         rubber, 150 to 350 Hz
  personal wave      soft water, 250 to 900 Hz (approved, the measure for all others)
  tornado            slow wind, 350 to 1100 Hz
  coconut mortar     dry wood, 500 to 1400 Hz
  rubber ducks       squeaks, 700 to 1800 Hz
  sharks             teeth, 1.5 to 3 kHz, very short
  boomerang          a chopped swish, 1.2 to 2.5 kHz
  fire               sparse crackle on top, 1.5 to 5 kHz

Notes in the tables count clip frames from 1, like the READMEs of the models."""
from effects import *
from effects import _thunk, _pop, _flap


def rubber(r, f, dur=.22, air=.3, ring=.11, bend=.25):
    """A ball full of air hits something: the skin bends the note up while it is squashed, the air inside pings."""
    t = tline(dur)
    fr = f * (1 + bend * np.exp(-t / .016))
    x = np.sin(phase(fr)) * np.exp(-t / (ring * .42)) * np.clip(t / .0025, 0, 1)
    x += .35 * np.sin(phase(fr * 2.04)) * np.exp(-t / (ring * .22))
    x += air * modes([f * 4.1, f * 5.7], [ring * .8, ring * .5], [1, .5], dur, .0012)
    return x + .22 * lp(white(r, len(t)), 1500) * np.exp(-t / .006)


def whistle(points, dur, breath=.05, vib=.0, r=None):
    """Something falling through the air, the cartoon way: a slide whistle."""
    f = glide(points, dur)
    if vib:
        f = f * (1 + vib * np.sin(TAU * 6.5 * tline(dur)))
    x = np.sin(phase(f)) + .12 * np.sin(2 * phase(f)) + .05 * np.sin(3 * phase(f))
    return x + breath * svf(white(r, len(x)), f, 6)[1] * 3


def tuba(m, dur, v=1.0, blat=0.0):
    """A friendly low horn. Louder means brassier."""
    f = float(hz(m))
    t = tline(dur)
    fr = f * (1 - .06 * np.exp(-t / .03)) * (1 + .004 * np.sin(TAU * 5 * t))
    e = env([(0, 0), (.035, 1), (dur * .55, .8), (dur, 0)], dur)
    ph = phase(fr)
    x = sum(np.sin(k * ph + .3 * k) * e ** (1 + .32 * k) / k ** (.55 + .3 * (1 - blat)) for k in range(1, 12))
    return peak_eq(lp(x, 1500), 330, 4, 1.2) * v


# ================================================================ shark pack

@fx("shark_bite", "Weapons", "Shark pack: one shark jumps and snaps.", 10, -28.5, 3, 110, 9, often=True,
    real=((.2, .6), (700, 3300), (.05, .33), (.02, .3), "wooden teeth: a dry clack of 1 to 3.5 kHz"),
    note="Start on frame 9 of Shark_Bite, the teeth close 0.2 s later. The huge shark of level 5: pitch 0.7", hits=(0.2,))
def _(r, i):
    d = .48
    x = np.zeros(secs(d))
    add(x, lp(foam(r, secs(.26), 200), 2600) * env([(0, .1), (.14, 1), (.26, 0)], .26, 1.4), 0, .30)      # out of the sand
    f = 1950 * 2 ** ((i * 3 % 10) / 12) * r.uniform(.97, 1.03)
    for k, (at, v) in enumerate(((.20, 1), (.20 + r.uniform(.012, .02), .7), (.20 + r.uniform(.03, .042), .3))):    # rows of teeth
        add(x, modes(f * np.array([1, 1.43, 2.2, 2.9]) * r.uniform(.94, 1.06), [.030, .022, .015, .01], [1, .8, .5, .25], .1, .0004), at, v)
    for k in range(3):                                             # the tips of the teeth
        q = 3400 * (1, 1.09, .94)[k] * 2 ** ((i % 5) / 20)
        add(x, modes([q, q * 1.31], [.05, .03], [1, .5], .1, .0001), .20 + .013 * k, LIFT["teeth"] * (1, .7, .4)[k])
    t = tline(.1)
    add(x, np.sin(phase(180 + 120 * np.exp(-t / .01))) * np.exp(-t / .02), .20, .35)
    add(x, bubbles(r, .2, 700 * env([(0, 1), (.2, 0)], .2), .0015, .004), .26, .4)
    return x


# ================================================================ beach ball

@fx("ball_throw", "Weapons", "Beach ball: the air pump spits a ball out.", 4, -28, 2, 80, 6, often=True,
    real=((.2, .6), (150, 1300), (0, .2), (.03, .4), "a pump stroke and a hollow pop"), note="With the Pump clip")
def _(r, i):
    d = .42
    q = (1, 1.2, .84, 1.4)[i]
    x = np.zeros(secs(d))
    add(x, bp(pink(r, secs(.12), -.5), 500 * q, 2600 * q) * env([(0, .3), (.09, 1), (.12, 0)], .12), 0, .34)
    t = tline(.2)
    add(x, np.sin(phase(q * glide([(0, 130), (.05, 300), (.2, 230)], .2))) * np.exp(-t / .045), .11, 1.0)
    add(x, squeak(r, [(0, 420 * q), (.05, 640), (.09, 560 / q)], .09, .2, 900), .02, .16)
    return x


@fx("ball_bounce", "Weapons", "Beach ball: it bounces off a surfer or the ground.", 8, -29.5, 3, 70, 5, often=True,
    real=((.08, .3), (130, 900), (0, .03), (.03, .25), "an air-filled ball: 150 to 400 Hz, a short ping inside"),
    note="The ball grows: pitch 1.0 for the first bounce, then 0.95 times that for each hit, down to 0.6")
def _(r, i):
    return rubber(r, 235 * 2 ** ((i * 3 % 8) / 16), .26, r.uniform(.12, .32), r.uniform(.09, .14), r.uniform(.15, .4))


# ================================================================ coconut mortar

@fx("mortar_fire", "Weapons", "Coconut mortar: a coconut leaves the bamboo tube.", 5, -26, 3, 90, 6, often=True,
    real=((.15, .6), (80, 900), (0, .05), (.05, .4), "a hand on an open bamboo tube: one hollow note"), note="On frame 3 of Mortar_Fire")
def _(r, i):
    d = .45
    t = tline(d)
    f = 112 * 2 ** ((i * 2 % 5) / 7)
    x = np.sin(phase(f * (1 + .7 * np.exp(-t / .014)))) * np.exp(-t / .085)
    x += (.3, .7, .4, .8, .55)[i] * modes(f * np.array([3, 5, 7]), [.12, .07, .05], [1, (.2, .7, .5, .3, .8)[i], .25], d, .0014)       # a tube closed at one end
    x += .5 * lp(white(r, len(t)), 1700) * np.exp(-t / .012)
    return x + .16 * bp(pink(r, len(t)), 400, 1800) * env([(0, 0), (.05, 1), (.3, 0), (d, 0)], d, 1.5)


@fx("mortar_fall", "Weapons", "Coconut mortar: the coconut comes down. Only for the one closest to you.", 3, -34, 1, 500, 5,
    real=((.4, .9), (500, 1900), (.05, .7), (.02, .8), "a slide whistle"), note="Start 0.6 s before it lands")
def _(r, i):
    d = .6
    f = (1350, 1250, 1450)[i]
    return whistle([(0, f), (d, f * .5)], d, .10, r=r) * env([(0, 0), (.1, .5), (.5, 1), (d, 0)], d)


@fx("mortar_land", "Weapons", "Coconut mortar: the coconut cracks open in the crowd.", 7, -24.5, 3, 90, 8, often=True,
    real=((.3, .8), (200, 1500), (0, .04), (.05, .5), "a coconut dropped on stone: a hollow tok of 500 to 1200 Hz"))
def _(r, i):
    d = .62
    t = tline(d)
    f = 520 * 2 ** ((i * 3 % 7) / 14)
    x = 1.1 * modes(f * np.array([1, 1.62, 2.5, 3.4]), [.09, .06, .04, .02], [1, .75, .4, .2], d, .0007, .06, .01)
    x += .9 * np.sin(phase(62 + 100 * np.exp(-t / .022))) * ad(d, .002, .20)
    x += .8 * lp(white(r, len(t)), 1300) * ad(d, .002, .09)
    for k in range(2):                                             # the two halves roll away
        g = f * r.uniform(1.1, 1.5)
        for j in range(3):
            add(x, modes([g, g * 1.7], [.04, .025], [1, .5], .08, .0006), .12 + .1 * k + .07 * j * r.uniform(.8, 1.1), .22 * .6 ** j)
    return x + .55 * bubbles(r, d, 700 * env([(0, .5), (.08, 1), (.4, 0), (d, 0)], d), .0013, .005)       # milk


# ================================================================ rubber duck army

@fx("duck_out", "Weapons", "Duck army: a duck drops out of the gumball machine.", 5, -30, 2, 90, 6, often=True,
    real=((.15, .6), (500, 2300), (0, .4), (.02, .4), "a gumball machine and a squeak"))
def _(r, i):
    d = .46
    x = np.zeros(secs(d))
    at = 0
    for k in range(5):                                             # it rolls down the spiral
        q = r.uniform(520, 760) * 1.05 ** k
        add(x, modes([q, q * 2.1], [.03, .018], [1, .4], .06, .0006), at, .38 * .92 ** k)
        at += .046 * r.uniform(.85, 1.1)
    f = 640 * 2 ** ((i * 2 % 5) / 12)
    add(x, squeak(r, [(0, f), (.04, f * 1.5), (.1, f * 1.25)], .10, .14, 1500), .27, .65)
    return verb(x, room(rng("glass"), .15, 3500, 4), .10)[:secs(.52)]          # inside the glass ball


@fx("duck_march_loop", "Weapons", "Duck army: the ducks waddle along. One loop for all ducks.", 1, -38, 1, loop=True, often=True, note="Fade out when the last duck is gone")
def _(r, i):
    d = 2 * 16 / 24 * 3
    x = np.zeros(secs(d))
    step = 16 / 24 / 2
    for k in range(int(round(d / step))):
        for duck in range(3):
            f = (560, 660, 790)[duck] * (1.12 if k % 2 else 1) * r.uniform(.97, 1.03)
            add_wrapped(x, squeak(r, [(0, f), (.02, f * 1.18), (.055, f * .95)], .055, .2, 1300), k * step + duck * .055 + r.uniform(0, .02), r.uniform(.5, 1))
    return x


@fx("duck_boom", "Weapons", "Duck army: a duck blows up next to surfers.", 8, -25, 3, 100, 8, often=True,
    real=((.25, .8), (250, 1700), (0, .16), (.04, .5), "a squeaky toy, then a balloon under water"), note="The giant duck of level 5: pitch 0.65")
def _(r, i):
    d = .58
    x = np.zeros(secs(d))
    f = 700 * 2 ** ((i * 3 % 8) / 15)
    add(x, squeak(r, [(0, f), (.035, f * 1.35), (.075, f * 2.0)], .075, .12, 1600), 0, .6)       # it breathes in
    add(x, _pop(r, r.uniform(.62, .85)), .07, .75)
    t = tline(.4)
    add(x, 1.0 * np.sin(phase(80 + 150 * np.exp(-t / .02))) * ad(.4, .003, .16), .07)
    add(x, splash(r, .7, .45, .7, .8, .9), .075, .42)
    return x


# ================================================================ boomerang surfboard

def _spin(r, d, f, rate):
    """The two ends of the board pass the ear one after the other."""
    t = tline(d)
    chop = .5 + .5 * np.cos(TAU * rate * t)
    q = f * (.82 + .36 * chop)
    return svf(pink(r, secs(d), -.5), q, 2.6)[1] * (.10 + .90 * chop ** 2.2)


@fx("boomerang_throw", "Weapons", "Boomerang surfboard: the glove throws it.", 4, -28, 2, 90, 6, often=True,
    real=((.25, .7), (400, 2200), (0, .3), (.03, .5), "a stick swung through the air"), note="On frame 6 of Catcher_Throw")
def _(r, i):
    d = .55
    x = _spin(r, d, (1200, 1450, 1620, 1330)[i], (8, 6.5, 9.5, 7)[i]) * env([(0, .2), (.09, 1), (.32, .6), (d, 0)], d, 1.2) * 1.5
    add(x, boing(r, 210 * r.uniform(.94, 1.06), .22, 22, .22), 0, .20)
    return x


@fx("boomerang_loop", "Weapons", "Boomerang surfboard: it spins through the air. One loop per board, up to 3.", 1, -34, 3, loop=True, often=True,
    note="In 3D on the board. Pitch 0.95, 1.0 and 1.06 for three boards")
def _(r, i):
    d = 2.0
    n = secs(d)
    src = loop_of(lambda s: pink(r, secs(s), -.5), d, .4)
    chop = .5 + .5 * np.cos(TAU * 4 * tline(d))                    # half a second per turn, two ends
    return loop_filter(np.tile(src, 1), lambda y: svf(y, 1500 * (.82 + .36 * np.resize(chop, len(y))) if len(y) == n else
                                                       1500 * (.82 + .36 * np.concatenate([chop[-(len(y) - n):], chop])), 2.6)[1]) * (.10 + .90 * chop ** 2.2)


@fx("boomerang_catch", "Weapons", "Boomerang surfboard: back in the glove.", 4, -28, 2, 90, 6, often=True,
    real=((.1, .4), (150, 1300), (0, .03), (.02, .3), "a baseball glove: a flat leather slap"))
def _(r, i):
    d = .3
    t = tline(d)
    f = (.85, 1.0, 1.16, .92)[i]
    x = bp(white(r, len(t)), 350 * f, 1700 * f, 1) * np.exp(-t / .014) * 1.3
    x += .8 * np.sin(phase(f * (140 + 90 * np.exp(-t / .012)))) * np.exp(-t / .035)
    x += .35 * modes(f * np.array([330, 545, 820]), [.10, .07, .05], [1, .7, .4], d, .0012)          # the board in it
    add(x, boing(r, 190 * f, .22, 20, .2), .03, .14)
    return x


# ================================================================ whale drop

def _flo(r, points, dur, vowels="uoa", v=1.0, wob=.0):
    """Belly Flo's voice: big, round and pleased with herself."""
    k = len(vowels)
    return say(r, [(dur * j / max(k - 1, 1), c) for j, c in enumerate(vowels)], points, [(0, 0), (.06, 1), (dur * .75, .85), (dur, 0)],
               dur, .78, .05, .006, trill=wob, trill_hz=7, open_q=.7) * v


@fx("whale_fall", "Weapons", "Whale drop: Belly Flo falls from the sky.", 2, -25, 2, 300, 4,
    real=((.8, 1.2), (250, 1300), (.3, 1.0), (.01, .5), "a slide whistle and a big voice"), note="Exactly 1.0 s: start on frame 1 of Whale_Drop. whale_flop follows on the landing", keep=True, fade=.03)
def _(r, i):
    d = 1.0
    x = .55 * whistle([(0, (900, 980)[i]), (d, (260, 280)[i])], d, .10, .02, r) * env([(0, .12), (.6, .7), (d, 1)], d)
    x += .9 * _flo(r, [(0, 230), (.25, 330), (d, 190)], d, "wuoa", 1, .2) * env([(0, .5), (d, 1)], d)
    return x + 1.1 * svf(pink(r, secs(d), -1), glide([(0, 250), (d, 700)], d), 1)[1] * env([(0, .1), (d, 1)], d, 2)


@fx("whale_flop", "Weapons", "Whale drop: the belly flop. Her peg pops off, she sprays, plugs it and takes a bow.", 3, -17, 1, 300, 4, prio="high",
    real=((2, 3.2), (50, 1100), (0, .12), (.1, 1.8), "a huge flat slap on water with a deep boom"), note="On frame 31 of Whale_Drop. Turn the music down by 2 dB for 0.8 s", hits=(0, 1.42))
def _(r, i):
    d = 2.45
    n = secs(d)
    t = tline(d)
    x = 2.1 * np.sin(phase(38 + 85 * np.exp(-t / .045))) * np.exp(-t / .17)
    x += 1.6 * bp(white(r, n), 180, 1700, 1) * np.exp(-t / .035)
    for k, (at, v) in enumerate(((.11, .4), (.20, .22), (.28, .12))):                                 # the belly keeps wobbling
        add(x, rubber(r, 84, .3, .05, .2, .3), at, v)
    add(x, splash(r, 4, 1.3, .75, .8, 1.1), .02, .75)
    add(x, plop(r, 300, .09, 3.2), .13, .9)                                                           # pop goes the peg
    jet = svf(foam(r, secs(1.05), 240, .5, -.5), glide([(0, 900), (.2, 1700), (1.05, 1300)], 1.05), 1.6)[1]
    add(x, jet * env([(0, 0), (.08, 1), (.95, .7), (1.05, 0)], 1.05), .16, .42)
    add(x, squeak(r, [(0, 380), (.06, 620), (.1, 300)], .10, .2, 900), 1.17, .5)                       # plugged
    root = (43, 45, 40)[i]
    add(x, tuba(root + 7, .16, .5, .6), 1.40, .55)                                                     # ta-da
    add(x, tuba(root + 12, .55, .6, .8), 1.60, .62)
    add(x, _flo(r, [(0, 300), (.1, 440), (.5, 390)], .5, "aa", 1, .15), 1.60, .28)
    return x


@fx("whale_exit", "Weapons", "Whale drop: she jumps back up and the stuck surfers peel off.", 2, -23, 1, 300, 4,
    real=((1, 2), (150, 1500), (.1, 1.0), (.1, 1.4), "a big spring and a slide whistle up"), note="On frame 89 of Whale_Drop")
def _(r, i):
    d = 1.5
    x = np.zeros(secs(d))
    add(x, _flo(r, [(0, (170, 215)[i]), (.25, (140, 240)[i])], .27, "mu", 1), 0, .5)                                       # hnng
    add(x, boing(r, (96, 122)[i], .7, (8, 10)[i], .4), .28, .8)
    add(x, whistle([(0, (240, 320)[i]), (.8, (1000, 1250)[i])], .85, .1, .015, r) * env([(0, 0), (.05, 1), (.4, .6), (.85, 0)], .85), .29, .34)
    add(x, whoosh(r, .8, 200, 900, .2, 1.1, -.9), .28, 1.2)
    for k in range(4):                                                                                 # frames 102, 106, 110, 114
        add(x, plop(r, 420 * 1.13 ** k, .07, .45), .45 + .133 * k, .55)
    return x


# ================================================================ tornado drift

def _wind(r, d, turn=2.0, lo=420, hi=900):
    """A tornado from the washing machine: wind that goes round, with laundry flapping in it."""
    n = secs(d)
    a = np.sin(TAU * turn * tline(d))
    src, f = pink(r, n, -.8), lo + (hi - lo) * (.5 + .5 * a)
    x = (.5 * svf(src, f, 2.0)[1] + 1.5 * svf(src, f, 9)[1]) * (.65 + .35 * np.sin(TAU * turn * tline(d) + .8))
    return x


@fx("tornado_start", "Weapons", "Tornado drift: the spin cycle lets go of a tornado.", 2, -23.5, 2, 300, 5,
    real=((.8, 1.4), (250, 1600), (.3, 1.1), (.03, .7), "a washing machine speeding up"), note="1.0 s, with Tornado_Appear")
def _(r, i):
    d = 1.15
    n = secs(d)
    q = (1, 1.26)[i]
    spin = glide([(0, 3 * q), (.8, 9 * q), (d, 7)], d)
    drum = np.maximum(np.sin(phase(spin)), 0) ** 4
    x = lp(white(r, n), 260) * drum * 2.0 * env([(0, .5), (.7, 1), (d, .2)], d)
    f = q * glide([(0, 130), (.85, 520), (d, 470)], d)
    x += .28 * (np.sin(phase(f)) + .4 * np.sin(2 * phase(f))) * env([(0, .2), (.85, 1), (d, 0)], d)       # the motor winds up
    w = svf(pink(r, n, -.8), q * glide([(0, 250), (.9, 1000), (d, 800)], d), 2)[1]
    x += 1.5 * w * env([(0, .1), (.85, 1), (d, .1)], d, 1.5)
    for k in range(26):
        at = .95 * (k / 26) ** .7
        add(x, modes([3300 * r.uniform(.95, 1.1), 4600], [.03, .02], [1, .4], .06, .0001), at, LIFT["start"] * (.05 + .16 * at))      # buttons in the drum
    add(x, vibes(midi("e6"), .4), .86, .6)                                                              # ding, laundry is done
    return x


@fx("tornado_loop", "Weapons", "Tornado drift: the pink tornado hunts. One loop per tornado.", 1, -28, 2, loop=True, often=True,
    note="In 3D on the tornado, for 4 to 6 s. Fade in 0.3 s, fade out 0.3 s")
def _(r, i):
    d = 4.0                                                        # eight turns, like two Tornado_Loop clips
    n = secs(d)
    x = loop_of(lambda s: _wind(r, s, 2.0), d, .5)
    for k in range(8):                                             # the empty trouser leg slaps
        add_wrapped(x, _flap(r, 1.5, .09), k * .5 + .1 + r.uniform(-.02, .02), .22 * r.uniform(.6, 1))
    t = tline(d)
    for k in range(8):                                             # a zipper and two buttons rattle in the drum, once per turn
        for j in range(7):
            q = (3100, 3500, 3900)[(k + j) % 3] * r.uniform(.97, 1.03)
            add_wrapped(x, modes([q, q * 1.42], [.035, .02], [1, .4], .06, .0001), k * .5 + .22 + .021 * j + r.uniform(0, .006), LIFT["tornado"] * np.sin(np.pi * (j + 1) / 8))
    hum = np.sin(TAU * 165 * t + 2.2 * np.sin(TAU * 2 * t)) + .3 * np.sin(TAU * 330 * t + 4.4 * np.sin(TAU * 2 * t))
    return x + .20 * hum * (.7 + .3 * np.sin(TAU * 2 * t))


@fx("tornado_end", "Weapons", "Tornado drift: out of wind. The boxers drop, the sock lands on top.", 3, -28, 2, 300, 6,
    real=((.7, 1.5), (200, 1300), (0, .5), (.1, 1.1), "a fan running down, then cloth"), note="1.25 s, with Tornado_Vanish")
def _(r, i):
    d = 1.25
    n = secs(d)
    f = (1, 1.3, .8)[i] * glide([(0, 850), (.75, 260), (d, 200)], d)
    x = svf(pink(r, n, -.8), f, 2)[1] * env([(0, .8), (.1, 1), (.75, .1), (.8, 0), (d, 0)], d, 1.2) * 1.3
    x += .22 * np.sin(phase(f * .4)) * env([(0, 1), (.7, .2), (.78, 0), (d, 0)], d)
    add(x, _flap(r, .8, .16), .74, .7)
    add(x, lp(white(r, secs(.1)), 900) * np.exp(-tline(.1) / .012), 1.02, .55)
    add(x, squeak(r, [(0, (520, 700, 430)[i]), (.05, 400)], .06, .3, 900), 1.03, .3)
    return x


@fx("washer_loop", "Weapons", "Tornado drift: the washing machine on the roof spins while you drift.", 1, -36, 1, loop=True, often=True, note="Fade in and out 0.2 s")
def _(r, i):
    d = 25 / 24 * 2
    n = secs(d)
    t = tline(d)
    turns = 12                                                     # whole turns, so it loops
    a = np.sin(TAU * turns * t / d)
    x = loop_of(lambda s: lp(white(r, secs(s)), 300), d, .3) * (.4 + 1.2 * np.maximum(a, 0) ** 3) * 1.6
    k = round(196 * d) / d
    x += .16 * np.sin(TAU * k * t + .5 * a) + .06 * np.sin(TAU * 2 * k * t)
    for j in range(turns):
        add_wrapped(x, metal(r, 420, 1500, 4, .03, .07, .0012), j * d / turns + r.uniform(0, .02), .05)
    return x


# ================================================================ bubble blower

@fx("bubble_blow", "Weapons", "Bubble blower: the pufferfish toots, a bubble leaves the tuba.", 6, -26, 2, 200, 0, often=True,
    real=((.4, 1.0), (80, 600), (.02, .4), (.1, .8), "a tuba: 80 to 200 Hz with soft overtones"),
    note="Start on frame 8 of Tuba_Blow. No random pitch, the notes fit the music. One toot per shot, however many bubbles")
def _(r, i):
    d = .74
    x = np.zeros(secs(d))
    m = (40, 43, 45, 47, 38, 40)[i]                                # E G A B D E: fits every chord of the battle
    add(x, tuba(m, .40 + .02 * i, 1, (.3, .8, .5, .2, .7, 1)[i]), 0, .8)
    if i % 2:
        add(x, tuba(m + 12, .13, .6, .3), .24, .5)
    t = tline(.32)
    f = 330 * (1 + .25 * np.sin(TAU * 11 * t) * np.exp(-t / .12)) * (1 + .5 * t / .32)
    add(x, np.sin(phase(f)) * np.sin(np.pi * t / .32) ** 1.2, .38, .20)                                  # the bubble wobbles free
    add(x, bubbles(r, .3, 200, .0014, .004), .38, .6)
    return x


@fx("bubble_pop", "Weapons", "Bubble blower: a bubble pops and drops its surfer.", 7, -31, 3, 70, 10, often=True,
    real=((.03, .25), (500, 2600), (0, .03), (.01, .15), "a soap bubble: a tiny wet tick"), note="On frame 4 of Bubble_Pop")
def _(r, i):
    f = 700 * 2 ** ((i * 2 % 7) / 9)
    x = np.zeros(secs(.2))
    t = tline(.06)
    add(x, np.sin(phase(f * (1 + 1.6 * t / .06))) * np.exp(-t / .013), 0, 1)
    add(x, bp(white(r, len(t)), 900, 3500, 1) * np.exp(-t / .003), 0, .35)
    return x + .45 * bubbles(r, .2, 300 * env([(0, 1), (.15, 0), (.2, 0)], .2), .0010, .0025)


# ================================================================ meteor landing

@fx("meteor_fall", "Weapons", "Meteor landing: a little meteor comes down with you (level 3 and up).", 3, -29, 2, 150, 6,
    real=((.5, 1.0), (300, 1600), (.2, .8), (.02, .5), "a firework going the wrong way"), note="Start 0.7 s before it lands")
def _(r, i):
    d = .7
    n = secs(d)
    f = (760, 860, 680)[i]
    x = svf(pink(r, n, -.7), glide([(0, 1100), (d, 420)], d), 1.3)[1] * env([(0, .15), (.55, 1), (d, .4)], d, 1.4) * 1.5
    y = say(r, [(0, "i"), (d, "i")], [(0, f), (.12, f * 1.2), (d, f * .75)], [(0, 0), (.08, .8), (.6, 1), (d, 0)], d, 1.7, .05, .008)
    return x + .35 * lp(y, 4200)                                   # wheee


@fx("meteor_land", "Weapons", "Meteor landing: your landing, or a meteor hits. Higher jumps: louder by up to 3 dB.", 5, -21, 2, 120, 6,
    real=((.5, 1.2), (45, 500), (0, .06), (.08, .7), "a dinosaur's foot: a deep thud and falling dirt"), note="On frame 1 of Footprint_Stomp. It replaces the landing thump from the game's code", hits=(0,))
def _(r, i):
    d = 1.05
    n = secs(d)
    t = tline(d)
    f = (1, 1.18, .94, 1.10, 1.05)[i]
    x = 1.9 * np.sin(phase(f * (44 + 105 * np.exp(-t / .032)))) * np.exp(-t / .13)
    x += .7 * modes(f * np.array([92, 151, 233]), [.22, .16, .10], [1, .7, .4], d, .004)
    x += 1.6 * lp(white(r, n), 620) * ad(d, .003, .16)
    for k in range((10, 22, 16, 28, 14)[i]):                       # clods of earth
        at = .08 + r.exponential(.16)
        add(x, lp(white(r, secs(.05)), r.uniform(500, 1500)) * np.exp(-tline(.05) / .008), at, r.uniform(.15, .5) * np.exp(-at / .4))
    return x


@fx("meteor_rex", "Weapons", "Meteor landing: the tiny T-rex roars. About 1 landing in 3.", 4, -29, 1, 2500, 5,
    real=((.3, .8), (450, 2100), (.02, .5), (.03, .6), "a very small dragon"), note="0.25 s after the landing")
def _(r, i):
    d = (.55, .48, .62, .42)[i]
    f = (300, 340, 280, 370)[i]
    x = say(r, [(0, "r"), (.12, "a"), (d * .8, "a"), (d, "u")], [(0, f), (.14, f * 1.5), (d * .7, f * 1.25), (d, f * .7)],
            [(0, 0), (.05, .7), (.18, 1), (d * .75, .8), (d, 0)], d, 1.45, .3, .03, trill=.55, trill_hz=34)
    return lp(x, 5000, 1)


# ================================================================ fire trail

def _fire(r, d, rate=26):
    """Fire: a soft flutter below, single snaps on top. No hiss, that is what makes fire tiring."""
    n = secs(d)
    x = bp(pink(r, n, -1.2), 110, 420) * (1 + .5 * wobble(r, n, 9)) * .30
    for _ in range(r.poisson(rate * d)):
        f = 1500 * 3 ** r.random()
        s = modes([f, f * 1.6], [.012, .008], [1, .6], .03, .0002) * r.exponential(.5)
        add_wrapped(x, s, r.uniform(0, d), .55)
    return x


@fx("fire_start", "Weapons", "Fire trail: the flip-flop slaps the hot sauce and the exhaust lights up.", 4, -25, 1, 200, 6,
    real=((.4, 1.0), (150, 1400), (0, .35), (.05, .7), "a slap on a bottle, then a gas stove"), note="Start on frame 5 of Sauce_Slap, when the boost begins", hits=(0.03,))
def _(r, i):
    d = .75
    n = secs(d)
    t = tline(.12)
    x = np.zeros(n)
    add(x, bp(white(r, len(t)), 500, 2200, 1) * np.exp(-t / .007), .03, 1.7)
    add(x, modes([390 * r.uniform(.93, 1.07), 610, 980], [.07, .05, .03], [1, .6, .3], .15, .001), .03, .5)      # a full bottle
    e = env([(0, 0), (.06, 0), (.17, 1), (.4, .45), (d, 0)], d, 1.3)
    x += 2.2 * svf(pink(r, n, -1.1), 180 + 650 * e, .8)[0] * e
    return x + .5 * _fire(r, d, 40)[:n] * e


@fx("fire_loop", "Weapons", "Fire trail: the road burns behind you. One loop for the whole trail, at its closest point.", 1, -33, 1, loop=True, often=True,
    note="Fade in 0.2 s, fade out 0.8 s after the last flame. Louder close to the camera")
def _(r, i):
    d = 5.0
    x = loop_of(lambda s: _fire(r, s, 0), d, .6)
    for _ in range(115):
        f = 1500 * 3 ** r.random()
        add_wrapped(x, modes([f, f * 1.6], [.012, .008], [1, .6], .03, .0002), r.uniform(0, d), .55 * r.exponential(.5))
    for k in range(5):                                             # the flames pant: hah, hah, hah
        for j in range(3):
            h = svf(pink(r, secs(.13), -.4), 950 + 180 * (k % 2), 3)[1] * np.sin(np.pi * tline(.13) / .13) ** 1.5
            add_wrapped(x, h, k * 1.0 + .22 * j, .38)
    return x


@fx("surfer_voice_hot", "Surfers", "Hot feet: 'hoo, hah, hee' on the burning road. About 1 surfer in 6.", 6, -27, 2, 350, 11,
    real=((.35, .9), (450, 2200), (0, .7), (.02, .7), "a child on hot sand"))
def _(r, i):
    d = .66
    x = np.zeros(secs(d))
    f = 420 * 2 ** ((i * 5 % 6) / 9)
    for k, (c, m) in enumerate(zip(("uai", "aui", "iua", "aia", "uiu", "iau")[i], (1, 1.25, 1.5))):
        l = .13
        add(x, say(r, [(0, c), (l, c)], [(0, f * m), (.04, f * m * 1.22), (l, f * m)], [(0, 0), (.012, 1), (l * .6, .8), (l, 0)], l, r.uniform(1.3, 1.5), .22, .01), .2 * k, 1)
    return lp(x, 6000, 1)
