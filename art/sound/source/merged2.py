"""More merged towers. Two characters who know each other's sounds already, so each one keeps the voice it had. Times come from art/merged-towers, 30 frames a second."""
from effects import *
from effects import _thunk, _pop, _flap
from band import snare, tom
from bosses import quake
from king import big_water
from merged import ouch_cold
from newcomers import small
from racing import creak, people
from towers import arc, blow
from weapons import rubber, tuba, whistle
from weapons2 import gurgle, ratchet

HAIR, WASH, EEL, GLOBE = "Bad Hair Day", "Car Wash", "Eel of Fortune", "Snow Globe"


def dryer(r, d, points, v=1.0):
    """The HOT AIR TURBO 9000: a motor that whines and a lot of warm wind. points: how fast it turns, 1 is maximum."""
    n = secs(d)
    s = glide(points, d)
    q = phase(330 * s)
    x = .30 * np.tanh(2 * (np.sin(q) + .5 * np.sin(2.01 * q))) * s
    return (x + 1.1 * svf(pink(r, n, -.5), 240 + 1000 * s, 1.0)[1] * s + .5 * lp(white(r, n), 150, 2) * s) * v


def gusto(r, vowels, pitch, d, v=1.0):
    """The big fan: all chest, and always out of breath."""
    x = say(r, vowels, pitch, [(0, 0), (.04, 1), (d * .8, .85), (d, 0)], d, .78, .38, trill=.12, trill_hz=8)
    return lp(peak_eq(x, 520, 5, 1.2), 2500) * v


def livewire(r, vowels, pitch, d, v=1.0):
    """The lightning tower: thin, quick, and never quite still."""
    x = say(r, vowels, pitch, [(0, 0), (.02, 1), (d * .8, .85), (d, 0)], d, 1.18, .12, trill=.35, trill_hz=26, open_q=.5)
    return lp(peak_eq(x, 1700, 5, 1.4), 4300) * v


def riptide(r, vowels, pitch, d, v=1.0):
    """The water cannon, an old sea dog with water in his throat."""
    x = say(r, vowels, pitch, [(0, 0), (.05, 1), (d * .8, .85), (d, 0)], d, .82, .18, trill=.25, trill_hz=15)
    return (lp(peak_eq(x, 640, 4, 1.3), 2300) + .25 * gurgle(r, d, 210, 260, 14)[:len(x)]) * v


def switch(f=1.0):
    return modes(np.array([720, 1350, 2300]) * f, [.03, .02, .012], [1, .7, .4], .07, .0002)


def bulb(m, d=.7):
    """A sign that lights up is allowed to go ding."""
    return vibes(m, d, .8)


# ================================================================ Bad Hair Day: Gusto and Livewire

@fx("hairday_attack", HAIR, "The switch slides from COOL to OOPS. Full wind, the hair stands on end, BOOM, and both of them laugh.", 2, -16.5, 1, 0, 2, prio="high",
    real=((4.2, 5.2), (200, 2500), (1.0, 1.7), (.1, 4.4), "a hairdresser in a thunderstorm"), note="On frame 1 of BadHairDay_Attack, the whole 5 s in one file. The boom is on frame 41", hits=(1.33,))
def _(r, i):
    x = np.zeros(secs(5.0))
    f = (1, 1.17)[i]
    for k in range(4): add(x, switch(f * 1.12 ** k), .05 + .085 * k, .9)
    add(x, dryer(r, 1.35, [(0, .30), (.30, .42), (.75, 1.0), (1.2, 1.25), (1.35, .5)]), 0, .9)
    for k in range(9): add(x, arc(r, .05, 100, 1900), .55 + .085 * k, .15 + .05 * k)                          # it crackles in the hair
    t = tline(.75); add(x, np.sin(phase(glide([(0, 260 * f), (.75, 1050 * f)], .75))) * env([(0, 0), (.7, 1), (.75, 0)], .75, 2), .57, .22)
    add(x, bp(white(r, secs(.12)), 350, 3000, 1) * np.exp(-tline(.12) / .012), 1.33, 3.0); add(x, quake(r, 1.1, 1.0 * f), 1.33, 1.6); add(x, _thunk(r, .4, .95 * f), 1.33, 1.2)
    for k in range(4): add(x, arc(r, .22, (82, 98, 73, 110)[k] * f, 1600), 1.34 + .11 * k, 1.0 * .85 ** k)
    for k in range(7): add(x, gusto(r, [(0, "@"), (.15, "a")], [(0, 118 * f * .97 ** k), (.05, 165 * f * .97 ** k), (.16, 110 * f)], .17), 1.76 + .19 * k, .85)      # HA HA HA
    for k in range(9): add(x, livewire(r, [(0, "@"), (.09, "i")], [(0, 430 * f), (.03, 560 * f), (.1, 420 * f)], .10), 1.92 + .125 * k, .42)                         # hihihi
    add(x, dryer(r, 1.1, [(0, .5), (.4, .3), (1.1, .25)]), 1.45, .35)
    for k in range(4): add(x, switch(f * 1.12 ** (3 - k)), 3.43 + .085 * k, .8)
    add(x, dryer(r, 1.0, [(0, .22), (.4, .40), (1.0, .34)]) * env([(0, 0), (.3, 1), (1.0, 0)], 1.0), 3.85, .6)
    return x


@fx("hairday_cling", HAIR, "Five surfers stick together and zap each other. Three times a second.", 6, -24.5, 3, 160, 6, often=True, real=((.6, 1.2), (350, 2500), (0, .8), (.03, 1.0), "five woollen jumpers in one drawer"), note="On frame 1 of Surfer_Cling, one for each clump")
def _(r, i):
    x = np.zeros(secs(1.0))
    f = 2 ** ((i * 3 % 6) / 9 - .25)
    for k, at in enumerate((0, .267, .533)):
        add(x, bp(white(r, secs(.03)), 500, 2900, 1) * np.exp(-tline(.03) / .003), at, 1.9); add(x, arc(r, .13, 110 * f, 1900), at, .9)
        add(x, small(r, [(0, .15, "@" + "iae"[(k + i) % 3], (1.5, 1.3), 1)], 330 * f * (1, 1.2, .88)[k]), at + .02, .7)
    return x


@fx("hairday_knocked", HAIR, "Bad Hair Day is knocked out. No power, no volume.", 1, -16, 1, 0, 0, prio="high", real=((1.6, 3.2), (150, 2100), (.02, 1.5), (.05, 2.8), "a hairdryer in a bathtub"), note="On frame 1 of BadHairDay_KnockedOut")
def _(r, i):
    x = np.zeros(secs(2.6))
    for k in range(4): add(x, arc(r, .07, 90, 1700), .02 + .12 * k * (1 + .2 * k), .9 * .8 ** k)
    add(x, _thunk(r, .4, .85), 0, 1.5); add(x, dryer(r, 1.6, [(0, 1.0), (.3, .7), (1.6, .04)]) * env([(0, 1), (1.6, .1)], 1.6), .02, 1.0)
    add(x, livewire(r, [(0, "i"), (.7, "u")], [(0, 520), (.7, 230)], .72), .55, .6); add(x, _flap(r, .7, .2), 1.35, .9)      # the hair comes down
    add(x, _thunk(r, .4, .75), 1.70, 1.2); add(x, gusto(r, [(0, "@"), (.5, "m")], [(0, 110), (.5, 70)], .5), 1.85, .6)
    return x


# ================================================================ Car Wash: Riptide and Gusto

@fx("carwash_attack", WASH, "A slap on Riptide's head, water marsch, and the big brush leaves for the road. Everybody gets the full program.", 2, -16.5, 1, 0, 2, prio="high",
    real=((4.2, 5.4), (250, 2500), (.5, 1.6), (.1, 4.8), "a car wash that comes to you"), note="On frame 1 of CarWash_Attack, the whole 5 s in one file. The brush leaves on frame 24: start carwash_brush_loop on it", hits=(.63,))
def _(r, i):
    x = np.zeros(secs(5.2))
    f = (1, 1.17)[i]
    add(x, switch(f), .10, 1.0); add(x, tuba(43, .16, .6, .4), .10, .4)                                       # WAIT
    add(x, rubber(r, 260 * f, .2, .15, .06, .4), .63, 1.5); add(x, plop(r, 260 * f, .12, .5), .63, 1.2); add(x, riptide(r, [(0, "@"), (.2, "o")], [(0, 170 * f), (.06, 230 * f), (.22, 140 * f)], .24), .65, .9)      # oi!
    e = env([(0, 0), (.08, 1), (1.6, .85), (2.44, 0)], 2.44)
    add(x, big_water(r, 2.44, e, 330, 2100, 140), .64, 1.1)
    add(x, whoosh(r, .8, 180, 900, .3, 1.1, -.9), .74, 1.6); add(x, boing(r, 95 * f, .5, 8, .4), .77, .7)      # off it goes
    for k in range(10): add(x, _flap(r, .8, .10), .80 + .10 * k, .7 * .90 ** k)
    add(x, creak(r, .6, [(0, 30), (.6, 85)], (330, 720, 1400)), 3.17, .5); add(x, squeak(r, [(0, 330 * f), (.6, 760 * f)], .62, .35, 1200), 3.20, .35); add(x, _pop(r, .9), 3.85, .9)      # a new brush grows
    for k, m in enumerate((95, 100)): add(x, modes([float(hz(m))], [.35], [1], .5, .0002), 4.03 + .24 * k, .35)                                                                          # ting. ting
    add(x, gusto(r, [(0, "m"), (.4, "m")], [(0, 130 * f), (.2, 175 * f), (.4, 120 * f)], .42), 4.08, .5)
    add(x, bulb(79), 4.60, .7); add(x, bulb(83), 4.68, .7)                                                    # GO
    return x


@fx("carwash_wash", WASH, "You drive through: shower, brushes, dryer, free wax, and a full boost.", 3, -17, 1, 1500, 2, prio="high", real=((2.4, 3.4), (300, 2700), (.2, 1.6), (.1, 2.9), "a car wash at three times the speed"), note="On frame 1 of CarWash_Wash. The boost fills on frame 30: the three notes are for it, so skip boost_full")
def _(r, i):
    x = np.zeros(secs(3.05))
    f = (1, 1.06, .95)[i]
    add(x, _flap(r, .9, .1), 0, .5)
    e = env([(0, 0), (.1, 1), (1.2, .8), (1.6, 0)], 1.6); add(x, big_water(r, 1.6, e, 380, 2400, 150), .20, .9)
    for k in range(15): add(x, _flap(r, 1.1, .06), .26 + .095 * k, .75); add(x, bp(foam(r, secs(.07), 220), 700, 2900) * np.sin(np.pi * tline(.07) / .07), .27 + .095 * k, .6)      # flap flap flap
    add(x, dryer(r, 1.35, [(0, .3), (.4, 1.0), (1.0, .9), (1.35, .2)]), .77, .75)
    for k, m in enumerate((74, 79, 83)): add(x, marimba(m, .5), .97 + .09 * k, 1.1); add(x, vibes(m, .7), .97 + .09 * k, .6)
    for k, m in enumerate((91, 95, 100)): add(x, modes([float(hz(m)), 2.76 * float(hz(m))], [.4, .1], [1, .15], .6, .0002), 2.05 + .13 * k, .40)                                       # wax
    for k in range(5): add(x, plop(r, r.uniform(500, 900), .07, 1.7), 1.9 + .17 * k, .4)
    return x


@fx("carwash_brush_loop", WASH, "The big brush rolls down the road and takes everybody back to the beach.", 1, -23, 1, loop=True, prio="high", note="In 3D on the brush. One turn per second, like Sweeper_Roll. Out over 0.5 s")
def _(r, i):
    d = 5.0
    t = tline(d)
    w = .5 + .5 * np.sin(TAU * t)
    x = 1.0 * loop_of(lambda s: svf(foam(r, secs(s), 120, .5, -.8), 900, .9)[0], d, .4) * (.7 + .3 * w) + .6 * loop_of(lambda s: bp(pink(r, secs(s), -1.0), 90, 320), d, .4)
    for k in range(60): add_wrapped(x, _flap(r, (.7, .8, .75)[k % 3], .06), k / 12 + r.uniform(0, .01), .34 * r.uniform(.6, 1))
    for k in range(16): add_wrapped(x, _pop(r, r.uniform(1.5, 2.4)), r.uniform(0, d), .30)                    # suds
    return x


@fx("carwash_scrubbed", WASH, "A surfer rides backwards on his board, washes his hair, and sings.", 7, -26.5, 3, 250, 7, often=True, real=((.6, 1.5), (350, 2300), (0, 1.1), (.04, 1.3), "a stranger in the next shower"), note="With Surfer_Scrubbed, for a few of them")
def _(r, i):
    x = np.zeros(secs(1.3))
    f = 220 * 2 ** ((0, 3, 5, 7, 2, 10, 12)[i] / 12)
    tune_ = ((1, 1.26, 1.5), (1.5, 1.335, 1.26), (1, 1.5, 1.335), (1.26, 1.5, 2), (1.5, 1.5, 1.26), (1, 1.122, 1.26), (1.335, 1.26, 1))[i]
    add(x, small(r, [(.30 * k, .27 if k < 2 else .5, ("a", "o", "a")[k] * 2, (h, h * 1.02, h), .9) for k, h in enumerate(tune_)], f, 1.18), 0, .9)      # la, la, laaa
    for k in range(4): add(x, bp(foam(r, secs(.12), 220), 900, 3000) * np.sin(np.pi * tline(.12) / .12), .05 + .26 * k, .5)
    return x


@fx("carwash_knocked", WASH, "The Car Wash is knocked out. The foam collapses, the moustache droops.", 1, -16, 1, 0, 0, prio="high", real=((1.8, 3.4), (150, 2100), (.02, 1.6), (.05, 2.9), "a bathroom after the children"), note="On frame 1 of CarWash_KnockedOut")
def _(r, i):
    x = np.zeros(secs(2.8))
    add(x, _thunk(r, .4, .85), 0, 1.5); add(x, metal(r, 360, 1900, 9, .12, .4, .001), 0, .8)
    for k, at in enumerate((.18, .27, .45, .52, .74)): add(x, switch(1.3 - .1 * k), at, .7)                   # GO flickers out
    add(x, svf(foam(r, secs(1.4), 200, .5, -.4), glide([(0, 2600), (1.4, 700)], 1.4), 1.3)[1] * env([(0, .5), (.3, 1), (1.4, 0)], 1.4), .35, .8)
    add(x, riptide(r, [(0, "@"), (.7, "u")], [(0, 150), (.7, 80)], .72), .75, .8); add(x, gurgle(r, .8, 300, 130, 9), 1.3, .9)
    for k in range(2): add(x, rubber(r, 190 - 30 * k, .2, .1, .06, .3), 1.72 + .16 * k, 1.0)                  # two gloves
    add(x, _thunk(r, .4, .75), 1.72, 1.0); add(x, plop(r, 420, .1, 1.7), 2.45, .5)
    return x


# ================================================================ Eel of Fortune: Riptide and Livewire

@fx("eel_spin", EEL, "Spin the wheel! It ticks, it slows down, it stands on TOASTER... and slips to SHOCK.", 2, -16.5, 1, 0, 0, prio="high",
    real=((5.0, 6.2), (300, 2700), (3.6, 4.4), (.1, 2.2), "a quiz show where everybody wins the same thing"), note="On frame 1 of EelOfFortune_Spin, the whole 6 s in one file. The shock is on frame 120. For the wet surfers use link_zap", hits=(3.97,))
def _(r, i):
    x = np.zeros(secs(6.0))
    f = (1, 1.15)[i]
    add(x, livewire(r, [(0, "@"), (.12, "e"), (.3, "o")], [(0, 330 * f), (.12, 470 * f), (.3, 360 * f)], .3), .0, .6)
    add(x, squeak(r, [(0, 330 * f), (.2, 820 * f)], .22, .35, 1300), .30, .6); add(x, ratchet(r, .12, 6, 1400), .50, .8)
    # the wheel: 2.4 s from fast to almost nothing
    at, gap = .55, .030
    while at < 2.97:
        add(x, modes(np.array([740, 1290, 2100]) * f, [.035, .025, .014], [1, .7, .35], .08, .0003), at, .75); at += gap; gap *= 1.062
    for k, m in enumerate((76, 79, 83, 79, 81, 84, 88, 84, 83, 79, 76, 74, 71, 67, 64)): add(x, marimba(m, .25), .60 + .15 * k, .45)                       # show music, slowing down like everybody else
    e = env([(0, 0), (.1, 1), (1.5, .8), (1.84, 0)], 1.84); add(x, big_water(r, 1.84, e, 330, 1900, 130), .63, .5); add(x, riptide(r, [(0, "@"), (.4, "u")], [(0, 130), (.4, 90)], .42), .70, .35)      # she hates this
    for k in range(13): add(x, snare(k, .10 + .035 * k), 2.98 + .055 * k, .45)                                # everybody holds their breath
    add(x, people(r, .5, 8, lambda q: q.uniform(0, .1), .9, 1.2), 3.05, .15)
    add(x, modes(np.array([740, 1290, 2100]) * f, [.05, .035, .02], [1, .7, .35], .12, .0003), 3.70, 1.7); add(x, tuba(41, .14, .8, .5), 3.72, .7)          # tick. oh no
    add(x, _flap(r, 1.4, .06), 3.79, .9)
    add(x, bp(white(r, secs(.12)), 350, 3000, 1) * np.exp(-tline(.12) / .012), 3.97, 3.0); add(x, quake(r, 1.0, 1.05 * f), 3.97, 1.2)
    y = arc(r, .68, 98 * f, 1900) ; add(x, y * env([(0, 1), (.5, .8), (.68, 0)], .68), 3.98, 1.6)
    add(x, people(r, 1.2, 26, lambda q: q.uniform(0, .25), .9, 1.5, words=CHEER), 4.05, .55)
    for k, m in enumerate((67, 71, 74, 79)): add(x, tuba(m - 12, .13 if k < 3 else .5, .8, .5), 4.85 + .12 * k, .55); add(x, vibes(m + 12 if m < 76 else m, .6), 4.85 + .12 * k, .4)      # and we'll be back after this
    return x


@fx("eel_host", EEL, "Livewire talks to the audience. He has waited for this his whole life.", 5, -27, 1, 5000, 5, real=((.7, 1.8), (500, 2700), (0, 1.4), (.03, 1.5), "a quiz master with a wet microphone"), note="Now and then, with EelOfFortune_Idle")
def _(r, i):
    n = (6, 8, 5, 7, 9)[i]
    x = np.zeros(secs(.125 * n + .65))
    for k in range(n):
        up = 1.45 if k == n - 1 else r.uniform(.9, 1.25)
        add(x, livewire(r, [(0, "myw"[k % 3]), (.03, "aeoiu"[(k * 2 + i) % 5]), (.12, "aeoiu"[(k + i) % 5])], [(0, 330), (.06, 400 * up), (.12, 340 * up)], .125 if k < n - 1 else .25), .125 * k, .8)
    add(x, bulb((79, 83, 81, 86, 84)[i], .5), .125 * n + .15, .7)
    return x


@fx("eel_knocked", EEL, "The Eel of Fortune is knocked out. The show is cancelled.", 1, -16, 1, 0, 0, prio="high", real=((1.8, 3.4), (150, 2300), (.02, 2.0), (.05, 2.9), "a studio with the lights off"), note="On frame 1 of EelOfFortune_KnockedOut, the wheel rolls to a stop")
def _(r, i):
    x = np.zeros(secs(2.8))
    add(x, _thunk(r, .4, .85), 0, 1.5); add(x, metal(r, 420, 2100, 10, .12, .4, .001), 0, .8)
    for k in range(3): add(x, arc(r, .08, 90, 1700), .05 + .16 * k, .8 * .7 ** k)
    at, gap = .30, .07
    while at < 1.95: add(x, modes([740, 1290, 2100], [.035, .025, .014], [1, .7, .35], .08, .0003), at, .7); at += gap; gap *= 1.22
    t = tline(1.2); add(x, bp(np.tanh(2 * np.sin(phase(glide([(0, 392), (1.2, 98)], 1.2)))), 200, 1900) * env([(0, .8), (1.2, 0)], 1.2), .45, .35)      # the show music dies
    add(x, livewire(r, [(0, "o"), (.6, "u")], [(0, 420), (.6, 210)], .62), 1.25, .6); add(x, _thunk(r, .4, .75), 1.80, 1.2)
    add(x, modes([1050, 2100, 3170], [.25, .15, .08], [1, .5, .3], .4, .0003), 2.20, .5)                     # the toaster: pling. Nobody noticed
    return x


# ================================================================ Snow Globe: Brain Freeze and Gusto

def in_glass(x, r):
    """Heard through a very thick glass ball full of water."""
    y = lp(x, 900, 2) * 1.6
    ir = modes([830, 1370, 2110, 2950], [.10, .08, .05, .03], [1, .7, .5, .3], .3, .0004)
    z = signal.fftconvolve(x, ir / np.sqrt((ir ** 2).sum()))
    out = np.zeros(max(len(y), len(z)))
    out[:len(y)] += y; out[:len(z)] += .45 * z
    return out


def glass(f=1.0, v=1.0):
    return modes(np.array([620, 1410, 2380, 3390]) * f, [.40, .28, .16, .09], [1, .6, .35, .2], .8, .0003) * v


@fx("globe_attack", GLOBE, "Gusto blows ten tourists into the globe, and for the first time ever the penguin is wide awake. It shakes. It throws. It pours.", 2, -16.5, 1, 0, 2, prio="high",
    real=((5.4, 6.8), (250, 2500), (.5, 5.2), (.1, 6), "a souvenir with real tourists inside"), note="On frame 1 of SnowGlobe_Attack, the whole 6.5 s in one file. Gusto blows from frame 18, the five shakes start on frame 87, they fall out from frame 145", hits=(2.87,))
def _(r, i):
    x = np.zeros(secs(6.6))
    f = (1, 1.17)[i]
    add(x, _pop(r, .8 * f), .02, 1.0); add(x, glass(f), .03, .30)                                             # hat off
    add(x, svf(white(r, secs(.52)), glide([(0, 420), (.52, 1400)], .52), 1.5)[1] * env([(0, .1), (.5, 1), (.52, 0)], .52), .03, .45)      # Gusto breathes in
    n = 1.95; add(x, blow(r, n, 260, 1300, .2, 1.0), .57, 1.5)
    for k in range(10):
        h = f * (1, 1.2, .86, 1.1, .94, 1.28, .9, 1.15, 1.02, .82)[k]; at = .57 + .087 * k
        add(x, small(r, [(0, .5, "wu" + "i", (1.0, 1.7, 2.0), 1)], 300 * h), at, .22); add(x, in_glass(plop(r, 330 * h, .12, .7), r), at + 1.0, .9)
    add(x, _pop(r, .7 * f), 2.63, 1.3); add(x, glass(.9 * f), 2.63, .5)                                       # hat on
    for k in range(5):
        at = 2.87 + .1667 * k
        add(x, whoosh(r, .16, 300 * f, 1100 * f, .5, 1.4, -.8), at - .06, 1.0); add(x, glass(f * (1, 1.06)[k % 2]), at, 1.1); add(x, _thunk(r, .15, 1.6 * f), at, 1.0); add(x, glitter(r, .16, 6, 2900), at, .8)
        for q in range(3): add(x, in_glass(small(r, [(0, .13, "@" + "oau"[q], (1.5, 1.1), 1)], (270, 340, 410)[q] * f), r), at + .01, .5)
    add(x, whistle([(0, 420 * f), (.28, 1300 * f), (.55, 480 * f)], .56, .05, .01, r) * env([(0, 0), (.05, 1), (.56, .8)], .56), 3.65, .35); add(x, in_glass(people(r, .5, 9, lambda q: q.uniform(0, .05)), r), 3.68, .45)
    add(x, rubber(r, 150 * f, .25, .1, .07, .3), 4.21, 1.2); add(x, glass(.95 * f), 4.21, .9)                  # caught
    add(x, _pop(r, .8 * f), 4.53, 1.2); add(x, creak(r, .25, [(0, 40), (.25, 70)], (380, 820, 1500)), 4.55, .4)
    e = env([(0, 0), (.1, 1), (.7, 0)], .7); add(x, big_water(r, .7, e, 330, 1500, 90), 4.75, .8)
    for k in range(10): at = 4.81 + .036 * k; add(x, plop(r, r.uniform(210, 420), .11, 1.7), at, .7); add(x, bp(white(r, secs(.06)), 260, 1500, 1) * np.exp(-tline(.06) / .01), at + .42, .6)
    add(x, people(r, .7, 8, lambda q: q.uniform(0, .3), .8, 1.3, words=CHEER), 5.05, .25)
    add(x, _pop(r, .7 * f), 5.73, 1.2); add(x, glass(.9 * f), 5.73, .45)
    for k in range(2): add(x, _flap(r, 1.0, .09), 5.95 + .15 * k, .9)                                         # it wipes its mittens
    add(x, gusto(r, [(0, "m"), (.2, "o"), (.42, "@")], [(0, 120 * f), (.2, 175 * f), (.42, 130 * f)], .44), 6.10, .5)
    return x


@fx("globe_trapped", GLOBE, "A surfer in a snow globe of his own knocks on the glass.", 6, -26, 3, 200, 7, often=True, real=((.6, 1.4), (350, 2300), (0, 1.0), (.04, 1.3), "somebody locked out, but the other way round"), note="With Surfer_Trapped, for a few of them. When the globe pops use globe_pops")
def _(r, i):
    x = np.zeros(secs(1.25))
    f = 2 ** ((i * 3 % 6) / 10 - .25)
    for k in range((3, 2, 4, 3, 2, 4)[i]): add(x, modes(np.array([620, 1410, 2380]) * f, [.09, .06, .03], [1, .5, .3], .15, .0004), .01 + .13 * k, 1.1)      # tock tock tock
    add(x, in_glass(small(r, [(0, .3, ("ou", "ea", "ai")[i % 3], (1.1, 1.6, 1.3), 1)], 320 * f), r), .48, .9)
    add(x, glitter(r, .4, 5, 2900), .05, .35)
    return x


@fx("globe_pops", GLOBE, "The small globe pops. A bit of snow, and off he goes.", 5, -25, 3, 100, 8, often=True, real=((.3, .9), (400, 2900), (0, .1), (.03, .7), "a soap bubble with weather"), note="When his time in the globe is up")
def _(r, i):
    x = np.zeros(secs(.7))
    f = (1, 1.12, .9, 1.2, 1.05)[i]
    add(x, _pop(r, .9 * f), 0, 1.8); add(x, glass(1.3 * f), 0, .5); add(x, glitter(r, .35, 6, 2300 * f), .01, .30); add(x, splash(r, .8, .55, .8), .01, .7); add(x, plop(r, 330 * f, .1, 1.8), .02, .8)
    return x


@fx("globe_jiggle", GLOBE, "The penguin holds the globe like a job it hates, and gives it a little jiggle.", 3, -29, 1, 4000, 5, real=((.6, 1.7), (350, 2700), (0, 1.0), (.04, 1.5), "a bored shop assistant"), note="On frame 60 of SnowGlobe_Idle, now and then")
def _(r, i):
    x = np.zeros(secs(1.4))
    f = (1, 1.06, .95)[i]
    for k in range(2): add(x, glass(f), .16 * k, .5); add(x, glitter(r, .2, 5, 2900), .16 * k, .5)
    add(x, in_glass(small(r, [(0, .16, "@i", (1.2, 1.5), 1)], 330 * f), r), .30, .5)
    add(x, lp(say(r, [(0, "@"), (.45, "u")], [(0, 230 * f), (.45, 150 * f)], [(0, 0), (.08, 1), (.45, 0)], .46, 1.05, .45), 2100), .62, .7)      # hhh
    return x


@fx("globe_knocked", GLOBE, "The Snow Globe is knocked out. Hat off, eyes closed.", 1, -16, 1, 0, 0, prio="high", real=((1.6, 3.4), (150, 2300), (.02, 1.6), (.05, 3.0), "a souvenir shop at closing time"), note="On frame 1 of SnowGlobe_KnockedOut")
def _(r, i):
    x = np.zeros(secs(2.7))
    add(x, _thunk(r, .4, .85), 0, 1.5); add(x, glass(.8), 0, 1.2); add(x, creak(r, .5, [(0, 60), (.5, 28)], (330, 720, 1400)), .25, .6)
    add(x, _pop(r, .6), .62, 1.2); add(x, rubber(r, 110, .3, .05, .1, .3), 1.05, 1.1); add(x, gusto(r, [(0, "a"), (.7, "u")], [(0, 150), (.7, 65)], .72), .70, .8)
    add(x, _thunk(r, .4, .75), 1.45, 1.2); add(x, glass(.7), 1.45, .9); add(x, lp(say(r, [(0, "@"), (.6, "m")], [(0, 170), (.6, 95)], [(0, 0), (.1, 1), (.6, 0)], .62, 1.0, .4), 1700), 1.70, .7)
    for k in range(5): add(x, glitter(r, .2, 3, 2900), 1.6 + .2 * k, .35 * .85 ** k)
    return x
