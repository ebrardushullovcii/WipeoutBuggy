"""Gusto the giant fan and Livewire the lightning tower, with their upgrades."""
from effects import *
from effects import _thunk, _pop, _flap, CHEER, FALL
from weapons import rubber, tuba, whistle, _wind
from enemies import cloth

FAN, BOLT = "Giant fan", "Lightning tower"


def blow(r, d, lo, hi, peak=.25, q=1.0, blades=0.0, slope=-.9):
    """Air from a big propeller. blades: how many pass per second, which makes it throb."""
    x = whoosh(r, d, lo, hi, peak, q, slope)
    if blades:
        x = x * (.7 + .3 * np.sin(TAU * blades * tline(d)))
    return x


def arc(r, d, base=100.0, bright=2600, gate=.55, points=None):
    """A spark that jumps again and again: a rough buzz made of clicks, not hiss. That keeps it off the ears."""
    n = secs(d)
    f = glide(points, d) if points else np.full(n, base)
    f = f * 2 ** (wobble(r, n, 40, .30) / 12 * 4)
    hit = np.diff(np.floor(phase(f) / TAU), prepend=0) > 0
    ring = modes(np.array([.34, .62, 1.0, 1.42]) * bright, [.009, .007, .005, .004], [.8, 1, .7, .35], .02, .00025)
    x = signal.fftconvolve(hit * r.uniform(.3, 1, n), ring)[:n]
    g = lp((lp(white(r, n + 4800), 28)[4800:] > -.02 * gate).astype(float), 160, 1)
    return x * g


# ================================================================ giant fan

@fx("fan_gust", FAN, "Gusto blows: his normal shot.", 6, -23, 2, 120, 6, often=True,
    real=((.6, 1.4), (120, 1300), (.08, .6), (.15, 1.1), "a gust of wind under a bridge, plus a card ticking in the spokes"), note="Every 2 s. From Hurricane 2: pitch 0.85")
def _(r, i):
    d = (.95, 1.2, .85, 1.1, 1.3, 1.0)[i]
    x = 2.0 * blow(r, d, (150, 180, 130, 200, 160, 140)[i], (720, 860, 640, 940, 780, 680)[i], (.22, .3, .18, .35, .26, .4)[i], 1.3, (14, 12, 16, 13, 17, 15)[i])
    hw = glide([(0, 260), (.25, (620, 700, 560, 760, 660, 590)[i]), (d, 300)], d)
    x += 1.5 * svf(pink(r, secs(d), -.8), hw, 9)[1] * env([(0, 0), (.25, 1), (d, 0)], d, 1.3)       # a howl round the corner
    rate, q = (15, 17, 13, 18, 16, 14)[i], (2900, 3300, 2600, 3600, 3100, 2750)[i]
    for k in range(int(rate * d * .75)):                           # his blades tick, like a card in the spokes
        at = .05 + k / rate
        add(x, modes([q, q * 1.37], [.028, .016], [1, .5], .05, .0001), at, LIFT["blades"] * np.interp(at, [0, .22, d], [.4, 1, 0]) * r.uniform(.8, 1))
    f = (180, 205, 165, 220, 190, 172)[i]                          # and a smug 'hooo'
    y = say(r, [(0, "u"), (d * .6, "u")], [(0, f), (.18, f * 1.35), (d * .6, f)], [(0, 0), (.1, 1), (d * .5, .5), (d * .6, 0)], d * .62, .85, .7, .01)
    add(x, lp(y, 1200), .03, .20)
    return x


@fx("fan_blades_loop", FAN, "The blades turn. For the closest fan only.", 1, -37, 1, loop=True, often=True, note="Hurricane 6: pitch 0.75")
def _(r, i):
    d = 3.0
    x = loop_of(lambda s: bp(pink(r, secs(s), -1), 90, 700, 1), d, .4)
    t = tline(d)
    chop = np.maximum(np.sin(TAU * 7 * t), 0) ** 2
    x = x * (.25 + chop)
    k = round(98 * d) / d
    return x + .12 * np.sin(TAU * k * t) * (.6 + .4 * chop)


@fx("fan_lift", FAN, "Small surfers are lifted, then dropped (Hurricane 3 to 5).", 4, -24, 2, 200, 6,
    real=((1.2, 2.0), (200, 1300), (.2, 1.6), (.1, 1.5), "a rising wind and a fall"), note="They hit the ground after 1.2 s", hits=(1.2,))
def _(r, i):
    d = 1.6
    x = np.zeros(secs(d))
    up = svf(pink(r, secs(1.2), -.9), glide([(0, (200, 320, 150, 260)[i]), ((.9, .6, 1.0, .75)[i], (800, 950, 700, 1050)[i]), (1.2, 500)], 1.2), 2.0)[1] * env([(0, .2), (.7, 1), (1.2, .1)], 1.2)
    add(x, up, 0, 1.3)
    add(x, whistle([(0, 300), ((.8, .55, .9, .7)[i], (820, 1100, 640, 960)[i]), (1.2, 420)], 1.2, .08, .025, r) * env([(0, 0), (.3, .8), (.8, 1), (1.2, .5)], 1.2), 0, .20)
    for k in range(3):
        add(x, _thunk(r, .25, 1.6 + .2 * k), 1.2 + .07 * k, .75 * .7 ** k)
        add(x, lp(white(r, secs(.06)), 1300) * np.exp(-tline(.06) / .01), 1.2 + .07 * k, .6 * .7 ** k)
    return x


@fx("fan_tornado_start", FAN, "A tornado leaves the top of his head (Hurricane 4 and up).", 2, -22, 2, 200, 5,
    real=((.8, 1.6), (150, 1100), (.3, 1.2), (.03, 1), "wind winding up"), note="Every 9 s")
def _(r, i):
    d = 1.3
    q = (1, 1.25)[i]
    w = svf(pink(r, secs(d), -.9), q * glide([(0, 160), (.85, 760), (d, 520)], d), 2.6)[1] * env([(0, .1), (.85, 1), (d, .15)], d, 1.3) * 1.8
    turn = glide([(0, 2), (.9, 7), (d, 4)], d)
    x = w * (.65 + .35 * np.sin(phase(turn)))
    add(x, _pop(r, .55), .85, .7)
    return x


@fx("fan_tornado_loop", FAN, "Gusto's tornadoes chase the crowd. Deeper and wider than the one from the buggy.", 1, -27, 2, loop=True, often=True, note="In 3D on the tornado, for 10 s. Fade in 0.3 s, fade out 0.6 s")
def _(r, i):
    d = 4.0
    n = secs(d)
    x = loop_of(lambda s: _wind(r, s, 1.25, 190, 480), d, .5)
    a = np.sin(TAU * 1.25 * tline(d))
    x += .5 * loop_of(lambda s: bp(pink(r, secs(s), -1), 60, 180), d, .5) * (.7 + .3 * a)
    k = round(110 * d) / d
    x += .16 * np.sin(TAU * k * tline(d) + 1.6 * a)
    for k in range(5):                                             # stolen sunglasses and keys go round in it
        for j in range(8):
            q = r.uniform(2700, 3700)
            add_wrapped(x, modes([q, q * 1.5], [.04, .02], [1, .4], .07, .0001), k * .8 + .3 + .027 * j, LIFT["big"] * np.sin(np.pi * (j + 1) / 9))
    for j in range(10):                                            # a hungry mouth
        add_wrapped(x, rubber(r, 190, .14, .1, .06), j * .4 + r.uniform(0, .05), .10)
    return x


@fx("fan_category6", FAN, "Category 6: a whole road of surfers flies into the sea.", 1, -14, 1, 0, 0, prio="high",
    real=((5.5, 7.5), (70, 900), (1.2, 3.5), (.4, 5), "a hurricane: a deep roar and a howl"), note="Every 18 s. Turn the music down by 4 dB for 4 s")
def _(r, i):
    d = 6.6
    n = secs(d)
    e = env([(0, .06), (1.3, .5), (2.0, 1), (3.6, .85), (5, .3), (d, 0)], d, 1.2)
    a = np.sin(phase(glide([(0, .8), (2, 2.4), (d, 1)], d)))
    x = 1.7 * svf(pink(r, n, -1), 170 + 900 * e * (.75 + .25 * a), 1.0)[0] * e
    x += 1.1 * svf(pink(r, n, -.8), 260 + 620 * e * (.8 + .2 * a), 7)[1] * e                  # the howl
    x += 2.2 * lp(white(r, n), 80, 3) * 3 * e
    add(x, _thunk(r, .9, .7), 1.35, 1.1)
    for k in range(12):                                            # they leave, waving
        v, p, l = FALL[k % 8]
        q = r.uniform(.85, 1.25)
        y = say(r, v, [(t, h * q) for t, h in p], [(0, 0), (.05, 1), (l * .75, .8), (l, 0)], l, 1.4, .13)
        add(x, lp(y, 3200 - 170 * k, 1), 1.7 + .17 * k + r.uniform(0, .08), .28 * .93 ** k)
    for k in range(7):                                             # and land far out
        add(x, lp(splash(r, 1.6, .8, .7), 1700), 4.0 + .22 * k + r.uniform(0, .1), .28)
    return x


@fx("fan_boost", FAN, "Tailwind 1: driving past fills your boost.", 3, -21, 1, 500, 3,
    real=((.5, 1.1), (300, 1700), (0, .8), (.05, .9), "an air bottle filling up"))
def _(r, i):
    d = .85
    x = np.zeros(secs(d))
    f = glide([(0, 260), (.5, 900)], .5)
    add(x, svf(pink(r, secs(.5), -.5), f * 1.6, 3)[1] * env([(0, .3), (.45, 1), (.5, 0)], .5), 0, .8)
    add(x, (np.sin(phase(f)) + .3 * np.sin(2 * phase(f))) * env([(0, .2), (.45, 1), (.5, 0)], .5), 0, .30)
    for k, m in enumerate((("b4", "e5"), ("d5", "g5"), ("a4", "d5"))[i]):
        add(x, marimba(midi(m), .4), .48 + .08 * k, 1.0)
        add(x, vibes(midi(m), .4), .48 + .08 * k, .4)
    return x


@fx("fan_jump", FAN, "Tailwind 2: the springs throw you much higher.", 3, -20, 1, 300, 4,
    real=((.6, 1.3), (120, 1300), (0, .5), (.05, 1.1), "a mattress spring as big as a car"))
def _(r, i):
    d = 1.0
    x = np.zeros(secs(d))
    add(x, _thunk(r, .4, 1.0), 0, .8)
    add(x, boing(r, (104, 136, 84)[i], .85, (9, 12, 7)[i], (.42, .3, .5)[i]), .02, .9)
    add(x, whoosh(r, .8, 200, (1100, 1500, 850)[i], (.3, .45, .2)[i], 1.3, -.8), .05, 1.2)
    return x


@fx("fan_pull", FAN, "Tailwind 3: the big horn sucks a flyer out of the sky.", 4, -23, 2, 200, 6,
    real=((.8, 1.5), (180, 1300), (.3, 1.2), (.03, .9), "a vacuum cleaner that catches a sock"), note="Ends with the kite in the horn, after 0.95 s", hits=(.95,))
def _(r, i):
    d = 1.3
    x = np.zeros(secs(d))
    f = glide([(0, (240, 330, 190, 280)[i]), ((.5, .3, .6, .4)[i], (380, 420, 250, 600)[i]), (.95, (760, 980, 620, 1100)[i])], .95)
    s = svf(pink(r, secs(.95), -.7), f, 2.2)[1] + .30 * np.sin(phase(f * .5))
    add(x, s * env([(0, .15), (.93, 1), (.95, .2)], .95, 1.3), 0, 1.2)
    add(x, _pop(r, .6), .95, 1.2)
    add(x, rubber(r, 130, .3, .1, .15), .95, .7)
    return x


@fx("fan_launch", FAN, "Tailwind 4: the wind tunnel shoots the buggy across the map.", 2, -15.5, 1, 1000, 3, prio="high",
    real=((1.6, 2.8), (100, 1100), (.4, 1.0), (.1, 2), "a human cannonball, with a car"), note="The shot comes after 0.5 s", hits=(.5,))
def _(r, i):
    d = 2.3
    x = np.zeros(secs(d))
    rise = tline(.5)
    f = glide([(0, 90), (.5, (420, 470)[i])], .5)
    add(x, (np.sin(phase(f)) + .4 * np.sin(2 * phase(f))) * (.2 + .8 * rise / .5), 0, .45)
    add(x, bp(pink(r, len(rise), -.7), 200, 1300) * (.2 + .8 * rise / .5), 0, .5)
    add(x, _thunk(r, .8, .8), .5, 1.8)
    add(x, _pop(r, .45), .5, 1.6)
    add(x, whoosh(r, 1.6, 160, (1050, 1350)[i], (.10, .16)[i], 1.0, -1), .44, 2.6)
    add(x, whistle([(0, (380, 480)[i]), ((.5, .35)[i], (1050, 1300)[i]), (1.4, (760, 620)[i])], 1.4, .1, .02, r) * env([(0, 0), (.1, 1), (1.4, 0)], 1.4), .52, .22)
    return x


CIRCUS = "g4 b4 d5 b4 e5 d5 b4 d5 | c5 e5 g5 e5 d5 c5 a4 c5 | b4 d5 g5 d5 b4 a4 g4 b4 | a4 c5 d5 c5 a4 f#4 d4 f#4"


@fx("fan_circus_start", FAN, "Tailwind 6: Flying Circus, the buggy takes off.", 1, -16, 1, 0, 0, prio="high",
    real=((1.8, 3), (300, 1800), (.2, 1.6), (.1, 2.4), "a drum roll and a cheer"), note="Then fan_circus_loop for 9 s")
def _(r, i):
    d = 2.4
    x = np.zeros(secs(d))
    for k in range(14):
        add(x, snare(k, .35 + .04 * k), .045 * k, .45)
    b = .66
    add(x, crash(1), b, .7)
    add(x, _thunk(r, .5, 1), b, .8)
    add(x, chord("g", 1.6, .8, .009, .5), b, .9)
    add(x, whoosh(r, 1.2, 200, 1300, .4, 1.2, -.8), b, 1.4)
    for k in range(6):
        v, p, a, l = CHEER[k]
        q = r.uniform(.8, 1.1)
        add(x, lp(say(r, v, [(t, f * q) for t, f in p], a, l, 1.3, .15), 3600, 1), b + .1 + r.uniform(0, .2), .20)
    return x


@fx("fan_circus_loop", FAN, "The carousel organ plays while you fly.", 1, -25, 1, loop=True, prio="high",
    note="6 s, four bars of the battle music. Start it on a bar if you can. Turn the music down by 3 dB")
def _(r, i):
    from band import organ, tune
    beat = 60 / 160
    d = 16 * beat
    x = np.zeros(secs(d))
    for e in tune(CIRCUS):                                         # a steam organ, a bit out of tune with itself
        for det, v in ((0, 1), (.07, .6)):
            add_wrapped(x, lp(organ(e["n"] + 12 + det, e["len"] * beat * .8, .8, .2, 7.5), 4200, 1), e["b"] * beat, .55 * v)
    for k, (root, up) in enumerate((("g3", 7), ("c4", 4), ("g3", 7), ("d3", 7))):
        for q in range(4):
            n = midi(root) if q % 2 == 0 else midi(root) + up
            add_wrapped(x, tuba(n - 12 if q % 2 == 0 else n, .2, .9, .2), (4 * k + q) * beat, .40)
    x += .25 * loop_of(lambda s: bp(pink(r, secs(s), -.9), 200, 900), d, .5)
    return x


# ================================================================ lightning tower

@fx("bolt_zap", BOLT, "Livewire's normal shot.", 8, -24, 3, 80, 6, often=True,
    real=((.15, .6), (300, 2300), (0, .05), (.03, .45), "a fat spark: a snap, then a short buzz"), note="Every 1.4 to 2 s")
def _(r, i):
    d = .42
    x = np.zeros(secs(d))
    t = tline(.08)
    f = 2 ** ((i * 3 % 8) / 9 - .3)
    add(x, bp(white(r, len(t)), 450 * f, 2900 * f, 1) * np.exp(-t / .006), 0, 1.5)
    add(x, np.sin(phase(f * (130 + 900 * np.exp(-t / .008)))) * np.exp(-t / .022), 0, 1.0)                    # tzoing
    add(x, arc(r, .30, 95 * f, 1500 * f) * env([(0, 1), (.12, .5), (.30, 0)], .30), .012, .85)
    add(x, np.sin(phase(glide([(0, 740 * f), (.2, 250 * f)], .2))) * np.exp(-tline(.2) / .05), .01, .22)
    return x


@fx("bolt_jump", BOLT, "The spark hops on to the next surfer.", 6, -30, 3, 55, 5, often=True,
    real=((.06, .3), (500, 2500), (0, .03), (.01, .2), "a small spark"), note="70 ms after the zap, one per hop. Each hop 6% higher")
def _(r, i):
    f = 2 ** ((i * 2 % 6) / 9)
    x = np.zeros(secs(.18))
    t = tline(.03)
    add(x, bp(white(r, len(t)), 700 * f, 3000, 1) * np.exp(-t / .003), 0, 1.0)
    add(x, arc(r, .12, 130 * f, 1900 * f) * env([(0, 1), (.12, 0)], .12), .004, .6)
    add(x, np.sin(phase(glide([(0, 900 * f), (.1, 500 * f)], .1))) * np.exp(-tline(.1) / .025), 0, .4)
    return x


@fx("bolt_wet", BOLT, "Storm 3: a wet surfer shocks everyone nearby.", 4, -25, 2, 110, 6,
    real=((.3, .8), (300, 2300), (0, .1), (.03, .6), "a spark in a puddle"))
def _(r, i):
    d = .55
    x = np.zeros(secs(d))
    f = (1, 1.15, .88, 1.28)[i]
    add(x, bp(white(r, secs(.05)), 500, 2600, 1) * np.exp(-tline(.05) / .005), 0, 1.0)
    add(x, arc(r, .38, 75 * f, 1300 * f, points=[(0, 150 * f), (.38, 55 * f)]) * env([(0, 1), (.38, 0)], .38), 0, 1.0)
    add(x, splash(r, .6, .45, .8, .8, 1), .01, .55)
    return x


@fx("bolt_big", BOLT, "Overcharge 3 and up: one huge bolt from the horns.", 5, -19, 2, 200, 5, prio="high",
    real=((.6, 1.4), (90, 1100), (0, .06), (.08, 1), "thunder close by, but round"), note="Overcharge 5 and 6: pitch 0.9")
def _(r, i):
    d = 1.1
    n = secs(d)
    t = tline(d)
    f = (1, 1.1, .92, 1.2, .84)[i]
    x = 1.5 * bp(white(r, n), 350, 2600, 1) * np.exp(-t / .010)
    x += 1.6 * np.sin(phase(f * (52 + 420 * np.exp(-t / .012) + 60 * np.exp(-t / .07)))) * np.exp(-t / .14)
    x += 2.0 * lp(white(r, n), 1000) * ad(d, .004, .28) * (1 + .5 * wobble(r, n, 16))
    add(x, arc(r, .6, 62 * f, 1200 * f, 1.2) * env([(0, 1), (.3, .6), (.6, 0)], .6), .015, 2.4)
    return x


@fx("bolt_stun", BOLT, "Overcharge 2: the surfers it hits see stars.", 4, -28, 2, 180, 5,
    real=((.4, 1.1), (600, 2300), (0, .6), (.05, .9), "little bells going round"))
def _(r, i):
    x = np.zeros(secs(.85))
    for k in range(6):
        add(x, vibes((76, 83, 79, 86, 81, 88)[(k + i) % 6] + 0, .4, .7), .085 * k, .5 * .88 ** k)
    return x


@fx("bolt_idle_loop", BOLT, "The coil hums and Livewire's teeth chatter. For the closest one only.", 1, -38, 1, loop=True, often=True)
def _(r, i):
    d = 3.0
    t = tline(d)
    x = sum(np.sin(TAU * 100 * k * t + k) / k for k in (1, 2, 3, 4, 6)) * .16
    for k in range(5):
        l = r.uniform(.10, .25)
        add_wrapped(x, arc(r, l, 90, 1500) * np.sin(np.pi * tline(l) / l), r.uniform(0, d), .22)
    for k in range(2):
        for j in range(7):
            add_wrapped(x, modes([1250, 1900], [.012, .008], [1, .5], .03, .0004), k * 1.6 + .4 + .055 * j + r.uniform(0, .01), .22)
    return x


@fx("bolt_cloud_loop", BOLT, "Storm 4 and up: rain falls from the clouds. One loop for all clouds.", 1, -34, 1, loop=True, often=True)
def _(r, i):
    d = 6.0
    x = .55 * loop_of(lambda s: bp(pink(r, secs(s), -.9), 350, 3000, 1), d, .6)
    drops = loop_of(lambda s: bubbles(r, s, 230, .0010, .0035), d, .4)
    low = loop_of(lambda s: bp(pink(r, secs(s), -1.2), 65, 180), d, .8)
    return x + 1.5 * drops + .35 * low


@fx("bolt_cloud", BOLT, "Storm 4 and up: a cloud strikes the road.", 6, -25, 2, 150, 7, often=True,
    real=((.4, 1.1), (90, 1300), (0, .08), (.05, .8), "a small private thunderstorm"), note="Every 1.2 s per cloud")
def _(r, i):
    d = .8
    n = secs(d)
    t = tline(d)
    f = (1, 1.2, .85, 1.35, .95, 1.1)[i]
    x = 1.0 * bp(white(r, n), 500 * f, 2400 * f, 1) * np.exp(-t / .006)
    x += 2.0 * bp(white(r, n), 90, 700 * f, 1) * ad(d, .010, .34) * (1 + .6 * wobble(r, n, 14))
    x += .6 * np.sin(phase(f * (70 + 200 * np.exp(-t / .012)))) * np.exp(-t / .07)
    return x


@fx("bolt_big_bang", BOLT, "Big Bang: one strike hits every surfer on the map.", 1, -13.5, 1, 0, 0, prio="high",
    real=((4.5, 6.5), (70, 1100), (.9, 1.5), (.2, 4.5), "a thunderclap rolling over the hills"), note="Every 22 s, the strike comes after 1.1 s. Turn the music down by 6 dB for 3 s", hits=(1.1,))
def _(r, i):
    d = 5.8
    n = secs(d)
    x = np.zeros(n)
    f = glide([(0, 70), (1.05, 620)], 1.05)
    add(x, (np.sin(phase(f)) + .5 * np.sin(phase(f * 1.505))) * env([(0, .15), (1.0, 1), (1.05, 0)], 1.05, 1.3), 0, .5)
    add(x, arc(r, 1.05, 60, 1400, points=[(0, 40), (1.05, 260)]) * env([(0, .3), (1.05, 1)], 1.05), 0, .5)
    b = 1.1
    t = np.maximum(tline(d) - b, 0)
    on = tline(d) >= b
    x += on * 2.2 * bp(white(r, n), 300, 3200, 1) * np.exp(-t / .014)
    x += on * 2.6 * np.sin(phase(36 + 520 * np.exp(-t / .014) + 60 * np.exp(-t / .09))) * np.exp(-t / .26)
    roll = np.exp(-t / 1.0) * (1 + .7 * wobble(r, n, 5)) * np.clip(t / .03, 0, 1)
    x += on * 3.0 * lp(white(r, n), 330) * np.maximum(roll, 0)
    add(x, chord((40, 47, 52, 59, 64, 71), 3.2, .9, .006, .8), b + .02, 1.1)
    for k in range(16):                                            # sparks run off in every direction
        q = r.uniform(.8, 1.5)
        l = r.uniform(.06, .16)
        add(x, arc(r, l, 120 * q, 1700 * q) * env([(0, 1), (l, 0)], l), b + .12 + r.exponential(.45), r.uniform(.2, .6))
    return x


@fx("bolt_charge_car", BOLT, "Overcharge 5: the boom plugs in and your weapons fire faster.", 2, -19, 1, 1000, 3,
    real=((.7, 1.5), (300, 1900), (0, 1.1), (.05, 1.2), "a plug and a rising hum"))
def _(r, i):
    d = 1.15
    x = np.zeros(secs(d))
    add(x, _thunk(r, .25, 1.7), 0, .6)
    add(x, click(r, 700), .0, .6)
    f = glide([(0, 165), (.6, (660, 740)[i])], .6)
    add(x, (np.sin(phase(f)) + .4 * np.sin(phase(2 * f)) + .2 * np.sin(phase(3 * f))) * env([(0, .2), (.55, 1), (.6, 0)], .6), .05, .40)
    add(x, arc(r, .6, 80, 1500, points=[(0, 60), (.6, 190)]) * env([(0, .4), (.6, 1)], .6), .05, .35)
    for k, m in enumerate((("e5", "b5"), ("g5", "d6"))[i]):
        add(x, vibes(midi(m), .6, .9), .66 + .08 * k, .75)
        add(x, marimba(midi(m), .4), .66 + .08 * k, .8)
    return x


@fx("bolt_battery_loop", BOLT, "Overcharge 6: the Mega Battery fills up all wave long.", 1, -36, 1, loop=True, often=True, note="Raise pitch from 0.7 when empty to 1.4 when full")
def _(r, i):
    d = 4.0
    t = tline(d)
    x = sum(np.sin(TAU * f * t + 1.2 * np.sin(TAU * 1.0 * t)) * a for f, a in ((110, 1), (165, .6), (220, .5), (330, .3), (440, .15))) * .25
    x = x * (.75 + .25 * np.sin(TAU * 2 * t))
    for k in range(8):
        add_wrapped(x, bubbles(r, .2, 120, .0014, .004), k * .5 + r.uniform(0, .2), .5)
    return x


@fx("bolt_battery_fire", BOLT, "The Mega Battery lets everything out at once.", 1, -14, 1, 0, 0, prio="high",
    real=((3.2, 5), (80, 1300), (.3, 2), (.3, 3.8), "a power station having a hiccup"), note="Turn the music down by 6 dB for 2.5 s", hits=(.45,))
def _(r, i):
    d = 4.2
    n = secs(d)
    x = np.zeros(n)
    add(x, _thunk(r, .3, 1.5), 0, .7)                              # the knife switch
    add(x, metal(r, 400, 2000, 7, .08, .2), 0, .4)
    f = glide([(0, 90), (.45, 380)], .45)
    add(x, (np.sin(phase(f)) + .4 * np.sin(2 * phase(f))) * env([(0, .2), (.45, 1)], .45), 0, .35)
    b = .45
    e = env([(0, 1), (1.5, .75), (2.3, .15), (2.6, 0)], 2.6)
    beam = 1.5 * arc(r, 2.6, 58, 1100, 1.4) + .9 * np.tanh(2 * np.sin(phase(glide([(0, 73), (2.0, 73), (2.6, 40)], 2.6)))) + 1.3 * lp(white(r, secs(2.6)), 520) * (1 + .4 * wobble(r, secs(2.6), 18))
    add(x, beam * e, b, .8)
    add(x, _thunk(r, .8, .75), b, 2.2)
    add(x, bp(white(r, secs(.2)), 300, 2800, 1) * np.exp(-tline(.2) / .014), b, 2.0)
    p = np.sin(phase(glide([(0, 420), (.7, 70)], .7))) * env([(0, .6), (.7, 0)], .7)          # empty: bwoooop
    add(x, p, 2.95, .5)
    add(x, _pop(r, .9), 3.65, .35)
    return x
