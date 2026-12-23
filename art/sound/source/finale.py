"""The giant dam: the falling lake, the last wave and the last ride. All times come from art/map-dam/finale.md and the pieces next to it."""
from effects import *
from effects import _thunk, _pop, _flap, _caw, _tank
from band import tom
from bosses import horns, quake
from cars import rattle
from king import big_water, fanfare, royal
from racing import creak, people
from weapons import rubber, tuba, whistle
from weapons2 import gurgle

DAM, RIDE = "Giant dam", "The last ride"
VALLEY = lambda: room(rng("the valley"), 2.4, 1500, 14)


def far(x, cut=900, wet=.6, extra=1.2):
    """From the other end of the lake."""
    y = np.concatenate([x, np.zeros(secs(extra))])
    return lp(verb(y, VALLEY(), wet)[:len(y)], cut, 2)


def rumble(r, d, e=1.0, lo=45, hi=150):
    n = secs(d)
    return hp(lp(white(r, n), hi, 3), lo, 2) * 5 * e


@fx("dam_loop", "Background", "The giant dam: a cold lake in autumn, wind in the birches, leaves on concrete, a crow. Far below something drips.", 1, -38, 1, loop=True,
    note="Instead of beach_loop on the third map, with the same rules. When the lake is empty, use it at half volume")
def _(r, i):
    d = 60.0
    n = secs(d)
    t = tline(d)
    x = np.zeros(n)
    at = 0.0
    while at < d - 4:                                              # wind in the leaves comes and goes
        w = r.uniform(6, 10)
        e = env([(0, 0), (w * .4, .8), (w * .6, 1), (w, 0)], w, 1.4)
        m = secs(w)
        add_wrapped(x, bp(foam(r, m, 55, .8, -.5), 1300, 4300) * e ** 1.5 * .38 + svf(pink(r, m, -1.1), 330 + 380 * e, .9)[0] * e * .8, at, r.uniform(.5, 1))
        at += r.uniform(5, 8)
    x += .30 * loop_of(lambda s: bp(pink(r, secs(s), -1.3), 60, 420), d, 3)
    for k in range(26):                                            # the lake laps at the wall
        l = r.uniform(.9, 1.6)
        add_wrapped(x, bp(foam(r, secs(l), 90, .6, -.9), 260, 1300) * np.sin(np.pi * tline(l) / l) ** 1.5, 60 / 26 * k + r.uniform(0, .8), r.uniform(.4, .9))
        if k % 3 == 0: add_wrapped(x, plop(r, r.uniform(280, 520), .11, 1.4), 60 / 26 * k + r.uniform(.3, 1.4), .5)
    y = np.zeros(n)
    for k in range(17): add_wrapped(y, plop(r, r.uniform(900, 1700), .05, 1.8), 60 / 17 * k + r.uniform(0, 1.9), r.uniform(.3, .7))      # drops, in a very big concrete room
    for at, f in ((13.5, 520), (14.1, 500), (39.0, 560), (39.55, 530), (40.2, 510)):      # a crow has an opinion
        add_wrapped(y, lp(say(r, [(0, "a"), (.28, "a")], [(0, f * .9), (.06, f * 1.1), (.28, f * .85)], [(0, 0), (.03, 1), (.2, .8), (.28, 0)], .29, 1.05, .5, trill=.95, trill_hz=62), 3000), at, .8)
    for at in (22.0, 51.0): add_wrapped(y, rattle(r, 1.3, 13, lambda k: bp(white(r, secs(.03)), 1500, 4200) * np.exp(-tline(.03) / .006)), at, .5)      # dry leaves run over the road
    z = np.concatenate([y, y])
    return loop_filter(x, lambda y: hp(y, 55, 2)) + (.6 * z + 1.0 * signal.fftconvolve(z, VALLEY())[:len(z)])[n:]


# ================================================================ the falling lake

@fx("dam_horn", DAM, "The dam's horn: a foghorn as big as a truck. The lake is about to fall. A gull lives in it, with ear protection.", 1, -13, 1, 0, 0, prio="high",
    real=((4.5, 7.5), (70, 700), (.05, 2.4), (.5, 6), "a ship's horn in a mountain valley"), note="Second 0 of a falling lake, for everybody, like a 2D sound. One big honk. It also fits the button in the F1 menu")
def _(r, i):
    d = 6.6
    x = np.zeros(secs(d))
    l = 2.5
    t = tline(l)
    e = env([(0, 0), (.09, 1), (.3, .85), (2.1, 1), (2.32, .5), (l, 0)], l)
    y = np.zeros(len(t))
    for k, (m, v) in enumerate(((38, 1), (45.04, .55), (50.07, .35))):      # D and A, three trumpets that were tuned in 1911
        f = float(hz(m)) * (1 - .10 * np.exp(-t / .07)) * (1 - .07 * np.clip((t - 2.1) / .4, 0, 1) ** 2)
        q = phase(f)
        y += v * sum(np.sin(j * q + j * k) * e ** (.7 + .22 * j) / j ** .72 for j in range(1, 15))
    y = np.tanh(y * .6)
    y = lp(peak_eq(peak_eq(y, 300, 5, 1.2), 720, 3, 1.4), 1700) + .5 * rumble(r, l, e, 60, 160)
    y += .10 * bp(white(r, len(t)), 500, 1700) * e                 # and a lot of air
    add(x, y, 0, 1.0)
    for at, g, c in ((1.15, .20, 700), (2.35, .16, 520), (3.6, .10, 420)): add(x, lp(y, c, 2), at, g)      # the mountains answer
    x = verb(x, VALLEY(), .35)[:secs(d)]
    add(x, _caw(r, 620, .16, .4), 3.0, .07); add(x, _caw(r, 700, .12, .4), 3.25, .05)
    return x * env([(0, 1), (d - 1.2, 1), (d, 0)], d)


@fx("king_sip", DAM, "Far away the king takes a sip of your lake. Through a straw.", 3, -19, 1, 0, 3, prio="high",
    real=((2.2, 4.2), (300, 1700), (.3, 2.6), (.1, 3.6), "the end of a milkshake, one mountain away"), note="Second 1 of a falling lake, and second 2.5 if he wins. In 2D from the north")
def _(r, i):
    l = (2.1, 2.3, 1.95)[i]
    x = np.zeros(secs(l + .1))
    f = (1, .92, 1.08)[i]
    e = env([(0, 0), (.25, .7), (l * .7, 1), (l, .2)], l)
    add(x, gurgle(r, l, 210 * f, 520 * f, 17) * e, 0, 1.4)
    n = secs(l)
    q = glide([(0, 420 * f), (l * .75, 900 * f), (l, 1500 * f)], l)
    g = np.maximum(lp(white(r, n + 4800), 22)[4800:], 0); g /= g.max()
    add(x, svf(white(r, n), q, 2.2)[1] * (.25 + .75 * g) * e, 0, .75)
    for k in range(5): add(x, plop(r, 330 * f * 1.09 ** k, .09, 2.0), l - .52 + .10 * k, .8)      # the last drops: krr, krr, krr
    return far(x, 2300, .30, .9)


@fx("lake_falls", DAM, "The lake falls five metres in twelve seconds. Where does it all go? He knows.", 1, -20, 1, 0, 0, prio="high",
    real=((11.5, 14), (150, 1300), (3, 9), (2, 11), "a very large bathtub"), note="Seconds 2 to 14 of a falling lake, fastest in the middle, like the water. Switch to the next far_wave loop over the same 12 s")
def _(r, i):
    d = 12.6
    t = tline(d)
    v = np.sin(np.pi * np.clip(t / 12, 0, 1)) ** 1.5
    x = big_water(r, d, .10 + .9 * v, 220, 1500, 80) * 1.1
    x += gurgle(r, d, 190, 330, 8) * v * 1.0
    x += .5 * svf(foam(r, len(t), 140, .5, -.6), 900 + 700 * v, 1.6)[1] * v * (.7 + .3 * np.sin(phase(.4 + 1.1 * v)))      # something turns, faster and faster
    for k in range(17):                                            # it runs off the stones, and drips
        at = 9.2 + 3.1 * (k / 17) ** .8 + r.uniform(0, .1)
        add(x, plop(r, r.uniform(420, 1100), .09, 1.7), at, .40 * (1 - .035 * k))
    return x * env([(0, 0), (.8, 1), (11, 1), (d, 0)], d)


@fx("king_burp", DAM, "And a burp, from far away. He is not even sorry.", 4, -21, 1, 0, 0, per="step up", prio="high",
    real=((1.3, 3.6), (90, 900), (.05, 1.6), (.1, 3.0), "somebody who drank a lake"), note="Second 14 of a falling lake, after road_open. 1 to 3 for the three falls, 4 after his last sip if he wins")
def _(r, i):
    l = (.55, .85, 1.25, 1.9)[i]
    f = (92, 80, 70, 60)[i]
    x = np.zeros(secs(l + .15))
    y = say(r, [(0, "@"), (l * .3, "a"), (l * .8, "o"), (l, "u")], [(0, f), (l * .25, f * 1.35), (l * .7, f * 1.05), (l, f * .7)], [(0, 0), (.03, 1), (l * .7, .85), (l, 0)], l, .62, .25, trill=.9, trill_hz=23)
    add(x, lp(y, 1900), 0, 1.0); add(x, gurgle(r, l, 150, 110, 24) * env([(0, 0), (.05, 1), (l, 0)], l), 0, .5)
    if i == 3: add(x, plop(r, 300, .1, 2), l, .8)
    return far(x, 1500, .45, 1.1)


# ================================================================ the ultimate wave, far away

STAGES = ((1, 14, -37), (2, 28, -35), (3, 46, -33), (4, 66, -31), (5, 90, -28))
for _k, _m, _l in STAGES:
    def _far(r, i, k=_k):
        d = 18.0
        t = tline(d)
        b = .5 - .5 * np.cos(TAU * t / 9)                          # it breathes every nine seconds
        top = 230 + 110 * k
        x = .8 * loop_of(lambda s: hp(rumble(r, s, 1, 62, 150 + 16 * k), 58, 2), d, 1.0) * (.75 + .25 * b) * (.5 + .13 * k)
        x += 1.0 * loop_of(lambda s: hp(svf(foam(r, secs(s), 50, .5, -1.0), top * 1.4, .7)[0], 60, 2), d, 1.0) * (.7 + .3 * b)
        x += .10 * k * loop_of(lambda s: bp(foam(r, secs(s), 80, .6, -.6), 500, 700 + 220 * k), d, 1.0) * np.roll(b, secs(1.5)) ** 2      # foam runs down its face
        return x
    fx(f"far_wave_{_k}_loop", DAM, f"The king's wave at the horizon, {_m} metres high. It breathes.", 1, _l, 1, loop=True, prio="high",
       note=("From the start" if _k == 1 else f"After the lake has fallen {('', 'once', 'twice', 'three times', 'completely, in wave 15')[_k - 1]}") + ". 2D, quieter in the building view. Cross over 12 s")(_far)


@fx("far_wave_crumbles", DAM, "The king is losing: pieces of his wave's crest fall off.", 4, -24, 1, 3000, 5, real=((1.8, 4.2), (90, 900), (.05, 1.8), (.2, 3.6), "a wet avalanche, some way off"), note="Below 66% health, every 6 to 10 s")
def _(r, i):
    l = (1.6, 1.9, 1.4, 2.1)[i]
    x = np.zeros(secs(l))
    f = (1, .8, 1.25, .66)[i]
    e = env([(0, 0), ((.25, .55, .12, .8)[i], 1), (l, 0)], l, 1.4)
    add(x, big_water(r, l, e, 200 * f, 1200 * f), 0, (1.0, .7, 1.2, .9)[i])
    for k in range((4, 2, 5, 3)[i]): add(x, quake(r, .6, .9 * f), .12 + (.23, .55, .15, .38)[i] * k * r.uniform(.8, 1.2), .7 * .8 ** k); add(x, splash(r, 3, .9, .6), .16 + .23 * k, .3)
    return far(x, 1300, .4, .9)


@fx("far_wave_leans", DAM, "The king is almost beaten: the ultimate wave leans over the lake, and groans with each of his plunges.", 3, -21, 1, 1500, 4, prio="high",
    real=((2.0, 4.4), (60, 600), (.1, 2.2), (.3, 3.8), "a mountain that is thinking about it"), note="Below 33% health, on each hit of Big_Wave, that is 0.67, 1.1 and 2.0 s")
def _(r, i):
    l = 2.2
    f = (1, .8, 1.22)[i]
    e = env([(0, 0), ((.12, .5, .06)[i], 1), ((.7, 1.2, .45)[i], .6), (l, 0)], l)
    x = rumble(r, l, e, 45, 140) * 1.1
    t = tline(l)
    q = phase(glide(([(0, 62), (.5, 78), (l, 52)], [(0, 88), (.9, 62), (l, 74)], [(0, 60), (.3, 110), (l, 66)])[i], l) * (1 + .03 * np.sin(TAU * 3.1 * t)))
    x += .9 * lp(np.tanh(2.5 * np.sin(q)) * (.6 + .4 * np.sin(q / 4)), 420, 2) * e
    return far(x + .4 * big_water(r, l, e, 180, 700), 1000, .4, .9)


@fx("lake_flood_in", DAM, "One plunge too many: the big wave slops over, and the lake is back.", 2, -15, 1, 0, 0, prio="high", real=((3.0, 5.0), (120, 1300), (.6, 2.6), (.4, 4.2), "a dam that forgot its job"), note="When the king falls below 66% and 33%. The water rises for 2.0 s and stays for 8")
def _(r, i):
    d = 4.2
    f = (1, 1.1)[i]
    e = env([(0, 0), (.5, .35), (1.7, 1), (2.2, .8), (d, 0)], d, 1.3)
    x = big_water(r, d, e, 240 * f, 1900 * f, 120) * 1.4
    add(x, quake(r, 1.0, .9 * f), .05, .9)
    for k in range(9): add(x, splash(r, r.uniform(2, 4), 1.0, .75), .7 + .16 * k, r.uniform(.25, .5))
    for k in range(7): add(x, plop(r, r.uniform(200, 460), .16, 2.2), 1.9 + .22 * k, .5)
    return x


@fx("lake_flood_out", DAM, "And it runs off again, as if nothing had happened.", 2, -20, 1, 0, 0, prio="high", real=((2.4, 4.0), (150, 1500), (.05, 1.6), (.3, 3.4), "the last of the bath water"), note="8 s after the flood, the water runs off in 2.0 s")
def _(r, i):
    d = 3.2
    f = (1, 1.1)[i]
    e = env([(0, .2), (.5, 1), (1.7, .7), (d, 0)], d, 1.2)
    x = big_water(r, d, e, 230 * f, 1300 * f, 90)
    add(x, gurgle(r, 2.0, 380 * f, 190 * f, 10) * env([(0, .3), (.8, 1), (2.0, 0)], 2.0), .3, 1.1)
    add(x, gurgle(r, .5, 260 * f, 620 * f, 16), 2.1, .9)
    return x


# ================================================================ wave 15

@fx("king_rides_down", DAM, "Wave 15. The music is gone, one note is left. The king tips over the edge, rides down his own wave, dives, and nothing.", 1, -15.5, 1, 0, 0, prio="high",
    real=((4.7, 5.6), (90, 1100), (3.8, 4.4), (.2, 4.4), "a very long breath"), note="Second 0 of wave 15, when the battle music drops out. He dives in at 4.0 s. king_entrance starts at 5.0 s", hits=(4.0,))
def _(r, i):
    d = 5.0
    x = np.zeros(secs(d))
    t = tline(4.0)
    e = env([(0, 0), (.5, .55), (3.6, 1), (4.0, .9)], 4.0)
    h = np.zeros(secs(4.0)); add(h, horns((40, 47, 52), 3.95, r)[:secs(3.95)], 0)
    add(x, lp(h, 1100, 1) * e * (1 + .10 * np.sin(TAU * 6 * t)), 0, .42)                                       # one held E
    add(x, rumble(r, 4.0, e, 45, 130), 0, .55)
    add(x, svf(foam(r, secs(3.4), 110, .5, -.8), glide([(0, 500), (3.4, 1900)], 3.4), 1.3)[1] * env([(0, 0), (3.0, 1), (3.4, 1)], 3.4, 1.6), .6, .8)      # faster and faster
    add(x, royal(r, [(0, "u"), (.5, "i"), (1.3, "a")], [(0, 210), (.6, 420), (1.3, 480)], 1.35, [(0, 0), (.15, .8), (1.2, 1), (1.35, 0)], 1, .3), 2.55, .30)
    add(x, quake(r, 1.0, .85), 4.0, 2.4); add(x, splash(r, 6, .95, .75, 1.1, .6), 4.0, 1.5)
    return x * env([(0, 1), (4.55, 1), (d, 0)], d, 1.4)


# ================================================================ he is beaten

def the_break(r, d, at, f=1.0):
    """The loudest sound in the game."""
    n = d - at
    x = np.zeros(secs(d))
    e = env([(0, 0), (.012, 1), (.7, .85), (1.5, .4), (n, 0)], n, 1.3)
    add(x, big_water(r, n, e, 300 * f, 2700 * f, 130), at, 1.9)
    t = tline(min(n, 1.6))
    add(x, np.sin(phase(f * (40 + 70 * np.exp(-t / .09)))) * np.exp(-t / .5) + .5 * np.sin(phase(f * (80 + 120 * np.exp(-t / .07)))) * np.exp(-t / .3), at, 2.0)
    add(x, bp(white(r, secs(.6)), 200, 2700, 1) * np.exp(-tline(.6) / .11), at, 2.2)
    for k in range(6): add(x, splash(r, 6, 1.2, .8), at + .10 + .11 * k, .5)
    return x


@fx("ultimate_wave_breaks", RIDE, "The ultimate wave tips over, comes closer, and breaks over everything. The loudest sound in the game.", 1, -10.8, 1, 0, 0, prio="high",
    real=((6.5, 9), (60, 1100), (4.4, 5.4), (.5, 7.5), "a 90 metre wave, and you're standing in front of it"), note="From second 2.4 of the finale, under king_wipeout. It breaks at 4.6 s, that is second 7.0, when foam fills the picture. music_ride starts 0.6 s after that", hits=(4.6,))
def _(r, i):
    d = 7.6
    x = the_break(r, d, 4.6)
    e = env([(0, 0), (.3, .10), (2.8, .10), (3.6, .16), (4.3, .55), (4.6, .8), (4.62, 0), (d, 0)], d)      # first you only feel it, so the king keeps his small 'oh'
    x += rumble(r, d, e, 42, 105) * .9
    add(x, lp(creak(r, 1.1, [(0, 14), (.6, 26), (1.1, 12)], (110, 230, 420)), 600), .02, .22)                 # it tips
    add(x, svf(foam(r, secs(1.0), 90, .5, -.8), glide([(0, 300), (1.0, 2300)], 1.0), 1.0)[0] * env([(0, 0), (1.0, 1)], 1.0, 2.2), 3.6, .9)
    return x


@fx("ultimate_wave_swallows", RIDE, "If the king wins: the wave rolls over the lake, the roads and you.", 1, -11.7, 1, 0, 0, prio="high", real=((3, 5), (60, 1100), (.6, 1.6), (.3, 3.8), "the same wave, but you lost"), note="From second 4.7 of the losing scene, it breaks 0.8 s later. music_lose at 7.5 s", hits=(.8,))
def _(r, i):
    d = 3.6
    x = the_break(r, d, .8, .92)
    x += rumble(r, d, env([(0, .3), (.75, 1), (.82, 0), (d, 0)], d), 42, 120) * .7
    return x


@fx("king_fanfare", RIDE, "If the king wins: a fanfare for himself, played by surfers. Badly.", 1, -15, 1, 0, 0, prio="high", real=((1.9, 3.0), (300, 2300), (.05, 2.0), (.1, 2.4), "a school band on its first day"), note="Second 4 of the losing scene, his arms go up", hits=(0,))
def _(r, i):
    x = np.zeros(secs(2.4))
    add(x, fanfare(r, ((62, 1), (62, 1), (67, 2), (65, 1), (68, 1), (70, 3)), .15), 0, 1.0)                    # the notes go up. Mostly
    add(x, fanfare(r, ((50, 2), (55, 2), (54, 2), (57, 3)), .16), .06, .7)                                   # somebody comes in late
    t = tline(.42); add(x, bp(np.tanh(5 * np.sin(phase(glide([(0, 830), (.12, 1240), (.2, 760), (.42, 990)], .42)))), 600, 3200) * env([(0, 0), (.02, 1), (.42, 0)], .42), 1.22, .30)      # a kazoo looks for its note
    for k in range(2): add(x, tom(5 - 3 * k, k), .32 + .60 * k + .05, .7)
    add(x, people(r, 1.5, 22, lambda q: q.uniform(0, .6)), .75, .40)
    return x


@fx("far_cheer", DAM, "The tank is lost before wave 15: far away somebody is very happy about it.", 2, -25, 1, 0, 0, real=((2.0, 4.4), (200, 1500), (.1, 2.2), (.3, 3.8), "a party at the other end of a lake"), note="When his wave jumps to its next height")
def _(r, i):
    x = people(r, 2.2, 26, lambda q: q.uniform(0, .8))
    add(x, royal(r, [(0, "u"), (.6, "u")], [(0, 220), (.25, (420, 380)[i]), (.6, 350)], .62), .3, .7)
    return far(x, 1500, .5, 1.0)


# ================================================================ the ride

@fx("ride_board_loop", RIDE, "Your car on a golden surfboard with a red carpet, thirty metres a second.", 1, -26, 1, loop=True, prio="high", note="From second 7.6 to 38.6, in 2D. In 0.5 s, out 0.1 s. Pitch up to 1.1 while sliding to a side")
def _(r, i):
    d = 6.0
    t = tline(d)
    w = np.sin(TAU * t / 3) * .6 + np.sin(TAU * t / 2 + 1) * .4
    x = loop_of(lambda s: svf(foam(r, secs(s), 150, .5, -.8), 1500, .9)[0], d, .5) * (.8 + .2 * w)
    x += .7 * loop_of(lambda s: bp(pink(r, secs(s), -1.0), 130, 420), d, .5) + .22 * loop_of(lambda s: svf(white(r, secs(s)), 2100, 2)[1], d, .5) * (.6 + .4 * w)
    for k in range(8): add_wrapped(x, _flap(r, 1.1, .08), .75 * k + r.uniform(0, .2), .30)                    # the carpet
    for k in range(6): add_wrapped(x, plop(r, r.uniform(150, 260), .14, .6), k * 1.0 + r.uniform(0, .5), .55)
    return x


@fx("plughole_loop", RIDE, "The Plughole swallows the lake. All of it.", 1, -20, 1, loop=True, prio="high", note="In 3D on the Plughole, up to 160 m: seconds 9 to 24, and again from 43 to 57 behind the results")
def _(r, i):
    d = 8.0
    t = tline(d)
    turn = np.sin(TAU * .5 * t)
    f = loop_of(lambda s: foam(r, secs(s), 90, .5, -.9), d, .8)
    x = 1.2 * loop_filter(f, lambda y: svf(y, 780, 1.2)[0]) * (.65 + .35 * turn) + 1.0 * loop_of(lambda s: rumble(r, s, 1, 45, 140), d, .8) * .5
    x += 1.2 * loop_of(lambda s: gurgle(r, s, 170, 170, 7), d, .4)
    y = np.sin(TAU * 96 * t + 5 * np.sin(TAU * .5 * t)) + .5 * np.sin(TAU * 192 * t + 10 * np.sin(TAU * .5 * t))
    return x + .30 * y * (.5 - .5 * turn) ** 2                     # a howl goes round, twice a loop


@fx("ride_cheer", RIDE, "All the surfers ride with you. They finally got their wave.", 5, -22.5, 2, 700, 5, real=((1.2, 3.0), (450, 2300), (.05, 1.4), (.1, 2.6), "a school trip on a water slide"), note="Seconds 12 to 21, from the left and right, every 1 to 2 s, with tsunami_ride in between")
def _(r, i):
    d = 2.0
    n = (9, 13, 7, 11, 16)[i]
    x = people(r, d, n, lambda q: q.uniform(0, .7))
    f = (1500, 1700, 1350, 1850, 1600)[i]
    if i % 2 == 0: add(x, whistle([(0, f), (.12, f * 1.5), (.4, f * 1.7), (.5, f)], .5, .06, .01, r) * env([(0, 0), (.04, 1), (.5, 0)], .5), .3, .4)
    add(x, svf(foam(r, secs(1.6), 130, .5, -.7), 1200, 1.1)[1] * env([(0, 0), (.6, 1), (1.6, 0)], 1.6), .1, .45)
    return x


@fx("ride_awning", RIDE, "Over the roofs of the sunken town: a striped awning slaps by.", 6, -23, 2, 90, 9, often=True, real=((.2, .8), (200, 1900), (.01, .3), (.03, .6), "a beach tent in a storm, from a train"), note="Seconds 27 to 29, one for each awning you pass, left or right")
def _(r, i):
    x = np.zeros(secs(.6))
    f = 2 ** ((i * 2 % 6) / 8 - .3)
    add(x, whoosh(r, .34, 300 * f, 1500 * f, .35, 1.3, -.8), 0, .9)
    for k in range(3): add(x, _flap(r, .6 * f, .12), .05 + (.085, .07, .10)[i % 3] * k, 1.4 * .7 ** k); add(x, bp(white(r, secs(.06)), 250 * f, 1700 * f, 1) * np.exp(-tline(.06) / .009), .05 + (.085, .07, .10)[i % 3] * k, 1.0 * .7 ** k)
    add(x, rubber(r, 150 * f, .2, .05, .06), .06, .5)
    return x


@fx("tank_happy", RIDE, "The tank has its goggles up and cheers: glug, glug, GLUG!", 2, -17.5, 1, 0, 0, prio="high", real=((1.6, 3.0), (120, 1300), (.02, 1.9), (.1, 2.6), "a water tank that has been worried for fifteen waves"), note="Second 31, as you ride past the tank")
def _(r, i):
    x = np.zeros(secs(2.4))
    ms = ((43, 47, 50, 55, 59), (47, 43, 50, 47, 55))[i]
    for k, m in enumerate(ms):
        at = (0, .22, .44, .74, 1.10)[k]
        f = float(hz(m + 12))
        add(x, plop(r, f, .20, 1.8), at, 1.3); add(x, _tank(r, .5)[:secs(.5)], at, .35)
        add(x, gurgle(r, .16, f, f * 1.8, 16), at + .03, .7)
    y = lp(say(r, [(0, "u"), (.3, "o"), (.8, "a")], [(0, 190), (.3, 330), (.8, 390)], [(0, 0), (.08, 1), (.6, .9), (.8, 0)], .8, .75, .1, trill=.35, trill_hz=9), 1900)
    add(x, y, 1.15, .75); add(x, splash(r, 1.6, .8, .85), 1.12, .5)
    return x


@fx("ride_ring", RIDE, "Through one of the king's secret spare swim rings.", 6, -17.5, 2, 100, 0, per="step up", prio="high", real=((.7, 1.6), (450, 2500), (.02, .9), (.05, 1.4), "a rubber ring full of coins"), note="On frame 1 of Ring_Collect, it pops on frame 19. One for each ring you got, 6 is the last one. The notes fit music_ride")
def _(r, i):
    x = np.zeros(secs(1.35))
    m = (67, 69, 71, 74, 76, 79)[i]
    f = 1.05 ** i
    add(x, whoosh(r, .3, 400, 2000, .3, 1.3, -.7), 0, .8); add(x, squeak(r, [(0, 420 * f), (.2, 760 * f), (.5, 1150 * f)], .52, .25, 1500), .04, .32)
    for k, q in enumerate((0, 4 if m % 12 in (7, 0) else 3, 7, 12)): add(x, vibes(m + q, .8), .05 + .07 * k, .65); add(x, marimba(m + q, .4), .05 + .07 * k, .65)
    add(x, _pop(r, .8 * f), .60, 1.3); add(x, splash(r, .8, .5, 1.0), .60, .45)
    return x


@fx("ride_ring_appears", RIDE, "A swim ring pops up out of the water, with water wings, because it can't swim either.", 3, -23, 1, 300, 5, real=((.6, 1.4), (300, 1900), (.01, .7), (.05, 1.1), "a rubber ring held under water, and let go"), note="On frame 1 of Ring_Appear")
def _(r, i):
    x = np.zeros(secs(1.05))
    f = (1, 1.12, .9)[i]
    add(x, plop(r, 170 * f, .2, 2.6), .02, 1.2); add(x, splash(r, 2.2, .8, .8), .06, .9)
    add(x, squeak(r, [(0, 330 * f), (.14, 560 * f), (.3, 430 * f)], .32, .35, 1100), .12, .5); add(x, rubber(r, 130 * f, .35, .1, .12, .4), .1, .7)
    for k in range(4): add(x, plop(r, r.uniform(450, 900), .07, 1.6), .45 + .1 * k, .3)
    return x


LIFTS = "1 jetty, 2 sofa with the cat, 3 bathtub, 4 fridge with the fish that has a cold, 5 washing machine with the goldfish, 6 roof with the duck"


def animal(r, i):
    """Every lift has somebody on it who did not want to come."""
    x = np.zeros(secs(.6))
    if i == 0: add(x, _thunk(r, .2, 1.8), 0, .7); add(x, creak(r, .2, [(0, 40), (.2, 70)], (420, 900, 1700)), .05, .5)
    if i == 1: add(x, lp(say(r, [(0, "m"), (.08, "i"), (.25, "a"), (.45, "u")], [(0, 420), (.15, 760), (.3, 640), (.45, 400)], [(0, 0), (.05, .9), (.25, 1), (.45, 0)], .45, 1.5, .1, trill=.4, trill_hz=26), 4300), 0, .9)
    if i == 2:
        for k in range(3): add(x, squeak(r, [(0, 900), (.05, 1250), (.1, 950)], .1, .2, 1900), .13 * k, .5)
        add(x, bp(foam(r, secs(.5), 200), 900, 3000) * env([(0, 1), (.5, 0)], .5), 0, .4)
    if i == 3: add(x, lp(say(r, [(0, "a"), (.16, "a")], [(0, 520), (.16, 800)], [(0, 0), (.1, .7), (.16, .1)], .16, 1.7, .5), 4000), 0, .6); add(x, svf(white(r, secs(.25)), glide([(0, 2600), (.25, 1300)], .25), 1.5)[1] * env([(0, 0), (.01, 1), (.25, 0)], .25), .18, .9)
    if i == 4:
        for k in range(3): add(x, plop(r, (420, 520, 640)[k], .09, 1.9), .12 * k, .9)
    if i == 5:
        for k in range(2): add(x, squeak(r, [(0, 480), (.04, 640), (.13, 450)], .14, .12, 1250), .2 * k, .9)
    return x


@fx("ride_lift_call", RIDE, "Somebody on a floating sofa would like a lift.", 6, -22, 1, 500, 0, per="by lift", real=((.6, 1.7), (450, 2500), (0, 1.0), (.03, 1.4), "a hitchhiker on a lake"), note="About 2 s before you reach them, with Lift_Wait. " + LIFTS)
def _(r, i):
    x = np.zeros(secs(1.35))
    f = (300, 390, 270, 350, 240, 420)[i]
    v = (("e", "o"), ("u", "i"), ("a", "o"), ("i", "a"), ("o", "i"), ("e", "a"))[i]
    add(x, lp(say(r, [(0, "@"), (.05, v[0]), (.22, v[0])], [(0, f), (.1, f * 1.5), (.22, f * 1.25)], [(0, 0), (.04, 1), (.22, 0)], .22, 1.22, .2), 4200), 0, 1.0)
    add(x, lp(say(r, [(0, "w"), (.08, v[1]), (.45, v[1])], [(0, f * 1.1), (.2, f * 1.75), (.45, f * 1.3)], [(0, 0), (.06, 1), (.45, 0)], .45, 1.22, .2), 4200), .27, 1.0)
    add(x, animal(r, i), .72, .75)
    return x


@fx("ride_lift_jump", RIDE, "A hitchhiker jumps onto your board. The thumb is made of foam.", 6, -18, 1, 200, 0, per="by lift", prio="high", real=((1.0, 1.9), (350, 2300), (.05, 1.2), (.05, 1.6), "a passenger who has been waiting since 1911"),
    note="On frame 1 of Lift_Jump, he leaves the float on frame 9 and lands on frame 24. " + LIFTS, hits=(.77,))
def _(r, i):
    x = np.zeros(secs(1.6))
    f = (300, 390, 270, 350, 240, 420)[i]
    add(x, animal(r, i), .0, .45)
    add(x, boing(r, 190, .4, 13, .4), .27, .4); add(x, plop(r, 240, .14, .6), .28, .8)                       # the float dips
    add(x, lp(say(r, [(0, "w"), (.08, "u"), (.45, "i")], [(0, f), (.25, f * 1.8), (.45, f * 1.4)], [(0, 0), (.06, 1), (.45, .1)], .46, 1.22, .2), 4000), .30, .60)
    add(x, _thunk(r, .3, 1.4), .77, 1.6); add(x, rubber(r, 190, .2, .1, .07, .4), .77, .9)
    for k, m in enumerate((74, 79, 83)): add(x, vibes(m, .8), .80 + .07 * k, .60); add(x, marimba(m - 12, .4), .80 + .07 * k, .8)
    add(x, lp(say(r, [(0, "j" if False else "i"), (.05, "e"), (.3, "a")], [(0, f * 1.4), (.1, f * 1.9), (.3, f * 1.5)], [(0, 0), (.04, 1), (.3, 0)], .3, 1.22, .2), 4200), 1.0, .7)
    return x


# ================================================================ the dam bursts

@fx("dam_cracks", RIDE, "Cracks run along the wall, water shoots out, and a sticking plaster from 1974 lets go.", 1, -15, 1, 0, 0, prio="high",
    real=((3.5, 4.4), (80, 1500), (2.0, 3.6), (.2, 3.4), "a frozen lake, and somebody in boots"), note="Second 35.0 of the finale, on frame 1 of DamLeak_Run. The first jet is on frame 14, the plaster rips off on frame 82. It ends where dam_bursts starts")
def _(r, i):
    d = 3.75
    x = np.zeros(secs(d))
    at, gap, k = 0.0, .52, 0
    while at < 3.5:                                                # faster and faster
        g = .55 + .45 * at / 3.5
        f = r.uniform(.8, 1.3)
        add(x, bp(white(r, secs(.12)), 250 * f, 2300, 1) * np.exp(-tline(.12) / .008), at, 1.7 * g); add(x, modes(np.array([95, 180, 310, 560]) * f, [.16, .11, .07, .04], [1, .8, .6, .4], .35, .0008), at, 1.2 * g)
        add(x, crunch(r, .18, env([(0, 1500), (.18, 200)], .18), 300, 1700), at + .01, .5 * g)
        at += gap; gap = max(.06, gap * .80); k += 1
    for at, f in ((.433, 1), (1.05, 1.2), (1.62, .9), (2.1, 1.3), (2.45, 1.1), (2.9, .8)):                    # psssh
        l = d - at
        add(x, svf(foam(r, secs(l), 200, .4, -.4), 1500 * f, 1.4)[1] * env([(0, 0), (.02, 1), (.3, .5), (l, .35)], l), at, .62); add(x, _pop(r, .8 * f), at, .9)
    t = tline(.26)
    add(x, bp(white(r, len(t)), 900, 3600, 1) * (.3 + .7 * (np.sin(phase(glide([(0, 60), (.26, 150)], .26))) > 0)) * env([(0, .4), (.22, 1), (.26, 0)], .26), 2.48, 1.5); add(x, _pop(r, 1.4), 2.70, 1.6)      # rrrrip
    x += rumble(r, d, env([(0, .1), (3.6, 1), (d, .8)], d), 45, 130) * .55
    return x


@fx("dam_bursts", RIDE, "Behind you the dam bursts. The guard comes out with his bed and doesn't wake up.", 1, -12, 1, 0, 0, prio="high",
    real=((4, 6.5), (60, 1300), (.03, 1.6), (.3, 5), "a cork, if the bottle were a mountain"), note="Second 38.6 of the finale, on frame 1 of DamBurst_Break. Cut it off within 0.03 s with camera_click at second 39.6: the picture is frozen, so is the sound. Only let it run if the picture does")
def _(r, i):
    d = 5.2
    x = np.zeros(secs(d))
    e = env([(0, 0), (.06, .9), (.9, 1), (2.2, .7), (d, 0)], d, 1.2)
    x += big_water(r, d, e, 260, 2100, 120) * 1.4
    add(x, _pop(r, .25), 0, 2.2); add(x, quake(r, 1.6, .75), 0, 2.4)
    for k in range(12): at = .02 + .11 * k * r.uniform(.8, 1.2); add(x, modes(np.array([120, 210, 380, 690]) * r.uniform(.7, 1.3), [.14, .10, .06, .04], [1, .8, .6, .4], .3, .001), at, 1.1 * .92 ** k); add(x, bp(white(r, secs(.1)), 250, 2100, 1) * np.exp(-tline(.1) / .012), at, 1.0 * .92 ** k)
    for k in range(6): add(x, splash(r, 5, 1.2, .7), 1.1 + .35 * k, .55)                                      # the pieces arrive
    return x


@fx("dam_pours_loop", RIDE, "The lake runs over what used to be a dam.", 1, -21, 1, loop=True, prio="high", note="With DamBurst_Pour, only if the picture isn't frozen, for example from the F1 menu. In 3D on the dam")
def _(r, i):
    d = 6.0
    t = tline(d)
    x = loop_of(lambda s: svf(foam(r, secs(s), 120, .5, -.85), 1300, .8)[0], d, .6) * (.85 + .15 * np.sin(TAU * t / 3))
    return x + .6 * loop_of(lambda s: rumble(r, s, 1, 48, 140), d, .6)


@fx("guard_snore", RIDE, "The guard of the dam. He is asleep, the sign says so.", 3, -24, 1, 1500, 4, real=((1.0, 2.3), (120, 1700), (.2, 1.5), (.05, 1.9), "a man who has never missed a nap"), note="In 3D on his hut during the whole round, every 4 s while a car is within 25 m. And once at second 39.0, while the music holds its breath")
def _(r, i):
    x = np.zeros(secs(1.8))
    f = (74, 82, 68)[i]
    d = .8
    y = say(r, [(0, "@"), (d, "a")], [(0, f), (d * .7, f * 1.25), (d, f)], [(0, 0), (.3, .9), (d * .85, 1), (d, 0)], d, .82, .7, trill=.95, trill_hz=27)
    add(x, lp(y, 1900), 0, 1.0)
    add(x, whistle([(0, 900 * f / 74), (.35, 1250 * f / 74), (.6, 700 * f / 74)], .6, .05, .015, r) * env([(0, 0), (.15, 1), (.6, 0)], .6), .98, .28); add(x, bp(white(r, secs(.5)), 500, 1700) * env([(0, 0), (.1, 1), (.5, 0)], .5), .96, .25)
    return x


@fx("camera_click", RIDE, "A camera from the king's youth takes the postcard.", 1, -20, 1, 0, 0, prio="high", real=((.3, .9), (600, 3300), (0, .1), (.02, .7), "an old holiday camera"), note="Second 39.6 of the finale, the last chord of music_ride comes 0.01 s later. Also second 9 of the losing scene")
def _(r, i):
    x = np.zeros(secs(.75))
    add(x, modes([1150, 1900, 3100, 4300], [.020, .016, .010, .006], [1, .8, .6, .4], .08, .0001), 0, 1.8); add(x, bp(white(r, secs(.04)), 700, 3600, 1) * np.exp(-tline(.04) / .003), 0, 1.6)
    add(x, modes([860, 1500, 2600], [.022, .015, .009], [1, .7, .5], .08, .0002), .075, 1.4); add(x, _thunk(r, .1, 2.4), .0, .5)
    for k in range(9): add(x, modes([1900, 2900], [.010, .007], [1, .5], .03, .0002), .30 + .028 * k, .45)    # and winds on
    return x
