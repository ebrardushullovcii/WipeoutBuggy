"""King Kelvin, the surfer king: the vainest monarch on the beach, on the ultimate wave, and he can't swim. His clips run at 30 frames a second."""
from effects import *
from effects import _thunk, _pop, _flap
from bosses import giant, quake, horns
from racing import people
from towers2 import ham, lord
from weapons import rubber, tuba, whistle
from weapons2 import gurgle

KING = "Boss: surfer king"


def royal(r, vowels, pitch, d, amps=None, v=1.0, trill=.0):
    """A big man who speaks higher than he is, because it's more refined."""
    a = amps or [(0, 0), (.05, 1), (d * .8, .9), (d, 0)]
    x = say(r, vowels, pitch, a, d, .80, .14, .010, trill=trill, trill_hz=9, open_q=.58)
    return lp(peak_eq(x, 780, 4, 1.4) + .4 * lp(x, 260), 3400, 1) * v


def big_water(r, d, e, lo=280, hi=1900, grain=110):
    n = secs(d)
    return svf(foam(r, n, grain, .5, -.95), lo + (hi - lo) * e, .9)[0] * e + lp(white(r, n), 85, 3) * 5 * e


def plunger(r, f=1.0, v=1.0):
    """The golden plunger: thwock."""
    x = np.zeros(secs(.4))
    add(x, plop(r, 150 * f, .16, .55), 0, 1.0); add(x, rubber(r, 120 * f, .3, .1, .1, .5), .02, 1.0)
    add(x, plop(r, 210 * f, .12, 3.0), .20, 1.1)
    return x * v


def fanfare(r, notes, unit=.16):
    """Two trumpets and a kazoo. The kazoo was cheaper."""
    total = sum(l for _, l in notes) * unit + .3
    x = np.zeros(secs(total))
    at = 0
    for m, l in notes:
        if m:
            add(x, horns((m, m + 4), l * unit * .92, r), at, .32)
            t = tline(l * unit * .92)
            q = phase(float(hz(m + 12)) * (1 + .01 * np.sin(TAU * 6 * t)))
            add(x, bp(np.tanh(6 * np.sin(q)), 600, 3300) * np.clip(t / .01, 0, 1) * np.clip((t[-1] - t) / .02, 0, 1), at, .16)
        at += l * unit
    return x


@fx("king_entrance", KING, "Only a crown circles like a shark's fin. Then the wave shoots up, and he waves back at everybody.", 1, -12.5, 1, 0, 0, prio="high",
    real=((4.6, 6.4), (100, 1500), (1.7, 3.6), (.3, 5), "a king, a wave and a brass band of three"), note="On frame 1 of Entrance, the wave shoots up on frame 57, he lands on frame 79. The boss layer of the music opens on the next bar. Turn the music down by 8 dB until then", hits=(1.87,))
def _(r, i):
    d = 5.8
    x = np.zeros(secs(d))
    for k in range(4): add(x, rubber(r, 58 * 1.06 ** k, .5, .02, .2, .2), .10 + (.52, .48, .44, .42)[k] * k, .9)      # something circles
    add(x, bp(foam(r, secs(1.8), 60), 250, 1500) * env([(0, .1), (1.7, 1), (1.8, .5)], 1.8), 0, .45)
    add(x, modes([1568, 2350, 3140], [.5, .3, .2], [1, .5, .3], .6, .0002), .5, .22)                         # the crown catches the light
    e = env([(0, 0), (.12, 1), (1.2, .7), (3.6, 0)], 3.6, 1.2)
    add(x, big_water(r, 3.6, e), 1.87, 1.6); add(x, quake(r, 1.4, .95), 1.87, 1.6)
    add(x, splash(r, 4, 1.4, .75), 2.6, .7); add(x, _thunk(r, .7, .9), 2.6, 1.0)
    add(x, fanfare(r, ((62, 1), (62, 1), (67, 2), (66, 1), (67, 1), (71, 2), (69, 1), (74, 6))), 2.75, 1.0)
    add(x, royal(r, [(0, "a"), (.3, "o"), (.9, "o")], [(0, 170), (.2, 290), (.5, 250), (.9, 200)], .95), 4.1, .9)
    return x


@fx("king_ride_loop", KING, "He rides the ultimate wave and hums to himself.", 1, -24.5, 1, loop=True, prio="high", note="In 3D on the king, up to 100 m")
def _(r, i):
    d = 6.0
    t = tline(d)
    s = .5 + .5 * np.sin(TAU * t / 1.5)
    f = loop_of(lambda q: foam(r, secs(q), 90, .5, -.95), d, .6)
    x = loop_filter(f, lambda y: svf(y, 900, .8)[0]) * (.6 + .4 * s) + .4 * loop_of(lambda q: lp(pink(r, secs(q), -1.2), 150), d, .6)
    x += .7 * loop_of(lambda q: bubbles(r, q, 380, .0016, .007), d, .4)
    for k, (m, l) in enumerate(((55, .75), (59, .375), (62, .375), (64, 1.125), (62, .375), (59, .75), (57, .75), (0, 1.5))):
        at = sum((.75, .375, .375, 1.125, .375, .75, .75, 1.5)[:k])
        if m: add_wrapped(x, lp(royal(r, [(0, "m"), (l, "m")], [(0, float(hz(m)) * .97), (.06, float(hz(m))), (l, float(hz(m)))], l * .95), 1200), at, .45)
    return loop_filter(x, lambda y: hp(y, 60))


@fx("king_wave", KING, "He plunges three times, and on the third the big wave leaves.", 2, -14, 1, 0, 0, prio="high",
    real=((3, 4.4), (90, 1300), (.4, 2.6), (.1, 3.6), "a blocked drain, then an ocean"), note="On frame 1 of Big_Wave, the wave leaves on frame 61. The two seconds before are the warning. Then king_wave_loop on the wave", hits=(2.0,))
def _(r, i):
    d = 3.8
    x = np.zeros(secs(d))
    f = (1, 1.1)[i]
    add(x, royal(r, [(0, "m"), (.3, "a")], [(0, 140 * f), (.3, 210 * f)], .32), .03, .55); add(x, _flap(r, .8, .2), .10, .6)      # he lifts the plunger
    for k, at in enumerate((.42, 1.12, 1.80)):
        add(x, plunger(r, f * (1, 1.12, 1.26)[k]), at, .8 + .25 * k)
        add(x, royal(r, [(0, "@"), (.2, "a")], [(0, 150 * f * 1.12 ** k), (.1, 230 * f * 1.12 ** k), (.2, 170 * f)], .22), at + .02, .5 + .15 * k)
        if k < 2: add(x, gurgle(r, .45, 160 + 60 * k, 240 + 90 * k, 12), at + .18, .8)
    e = env([(0, 0), (.15, 1), (.7, .8), (1.8, 0)], 1.8, 1.2)
    add(x, big_water(r, 1.8, e), 2.0, 1.8); add(x, quake(r, 1.4, .95), 2.0, 1.9)
    return x


@fx("king_wave_loop", KING, "His wave rolls down the road, twelve metres a second.", 1, -20, 1, loop=True, prio="high", note="In 3D on the wave, for about 3 s. End it with king_wave_break")
def _(r, i):
    d = 3.0
    t = tline(d)
    f = loop_of(lambda q: foam(r, secs(q), 120, .5, -.95), d, .5)
    x = 1.3 * loop_filter(f, lambda y: svf(y, 1500, .8)[0]) * (.8 + .2 * np.sin(TAU * t / 1.5)) + 1.0 * loop_of(lambda q: bp(pink(r, secs(q), -1.2), 48, 170), d, .5)
    return x + .6 * loop_of(lambda q: bubbles(r, q, 600, .0014, .007), d, .3)


@fx("king_wave_break", KING, "His wave tips over and sinks into the road.", 3, -18.5, 1, 500, 4, real=((1.3, 2.6), (150, 1500), (.05, .9), (.2, 2.2), "a breaker on a beach"), note="On frame 1 of Break")
def _(r, i):
    d = 2.1
    f = (1, 1.12, .9)[i]
    e = env([(0, .3), (.3, 1), (.9, .5), (d, 0)], d, 1.2)
    x = big_water(r, d, e, 260 * f, 2100 * f) * 1.3
    add(x, splash(r, 3.5, 1.2, .8), .28, .8)
    add(x, gurgle(r, .7, 300 * f, 560 * f, 13), 1.35, .6)
    return x


@fx("king_drop", KING, "He sends surfers off his wave with a flick of the hand, like staff.", 4, -20, 1, 800, 4, prio="high",
    real=((1.1, 2.1), (250, 1900), (.2, 1.4), (.05, 1.8), "a monarch and five small splashes"), note="On frame 1 of Drop, they jump on frame 22", hits=(.73,))
def _(r, i):
    x = np.zeros(secs(1.75))
    f = (185, 205, 170, 195)[i]
    add(x, _flap(r, 1.1, .16), .02, .7)                            # a wet sleeve
    for k in range(2): add(x, lp(clap(k + i, 1, 1), 3500), .22 + .16 * k, .9)
    add(x, royal(r, ([(0, "o"), (.2, "o")], [(0, "a"), (.2, "e")], [(0, "u"), (.2, "o")], [(0, "e"), (.2, "o")])[i], [(0, f), (.08, f * 1.4), (.22, f * .9)], .24), .44, .6)
    for k in range(5): add(x, splash(r, .8, .4, .85), .73 + .07 * k, (.9, .6, .5, .5, .4)[k]); add(x, plop(r, 330 * 1.1 ** k, .09, 2.2), .73 + .07 * k, .7)
    add(x, people(r, .7, 6, lambda q: q.uniform(0, .3)), .80, .45)
    return x


@fx("king_attack", KING, "He swings the golden plunger while the wave surges.", 3, -17, 1, 600, 4, prio="high",
    real=((1.3, 2.4), (100, 1300), (.6, 1.2), (.08, 2), "a gong hit with a plunger"), note="On frame 1 of Attack, it hits on frame 27", hits=(.87,))
def _(r, i):
    x = np.zeros(secs(2.0))
    f = (1, 1.18, .86)[i]
    add(x, royal(r, [(0, "@"), (.55, "a"), (.8, "a")], [(0, 150 * f), (.5, (200, 250, 170)[i] * f), (.8, (330, 290, 380)[i] * f)], .84, [(0, .2), (.7, 1), (.84, 0)]), .02, .6)
    add(x, whoosh(r, .5, 170, 1200, .92, 1.2, -.8), .38, 1.6)
    add(x, quake(r, 1.0, 1.1 * f), .87, 1.4); add(x, plunger(r, .85 * f), .87, 1.4)
    add(x, modes([(523, 659, 440)[i], (1046, 1318, 880)[i], (1410, 1777, 1186)[i], (2093, 2637, 1760)[i]], [.5, .3, .2, .1], [1, .5, .4, .2], .6, .0006), .87, (.55, .9, .35)[i])
    add(x, big_water(r, 1.0, env([(0, 0), (.08, 1), (1.0, 0)], 1.0, 1.3)), .87, .8)
    return x


@fx("king_hit", KING, "A shot hits the king or his wave.", 7, -24, 3, 90, 7, often=True, real=((.15, .6), (120, 1500), (0, .06), (.03, .5), "a slap on a wet robe"))
def _(r, i):
    f = 2 ** ((i * 3 % 7) / 7 - .4)
    x = np.zeros(secs(.45))
    add(x, rubber(r, 125 * f, .35, .1, .11, .4), 0, 1.0); add(x, bp(white(r, secs(.1)), 300 * f, 1700 * f, 1) * np.exp(-tline(.1) / .012), 0, 1.1); add(x, splash(r, .5, .35, .8), .01, .35)
    return x


@fx("king_plug", KING, "A hit on the pink plug at his back: twice the damage. It should feel wonderful.", 5, -21, 2, 130, 5, often=True, prio="high",
    real=((.3, .9), (150, 1700), (0, .06), (.05, .7), "a drum with a rubber duck in it"))
def _(r, i):
    f = 2 ** ((i * 3 % 5) / 9)
    x = np.zeros(secs(.7))
    add(x, _thunk(r, .4, 1.15 * f), 0, 1.0); add(x, plop(r, 210 * f, .16, 2.4), 0, 1.4)
    add(x, squeak(r, [(0, 520 * f), (.08, 1050 * f), (.34, 620 * f)], .36, .12, 1400), .02, .8)
    add(x, modes([784 * f, 1568 * f], [.3, .15], [1, .4], .4, .0005), 0, .45)
    return x


@fx("king_hurt", KING, "'How dare you!' About 1 hit in 6, always for the plug.", 6, -20, 1, 800, 5, real=((.25, 1.1), (200, 1700), (0, .7), (.03, .9), "an insulted monarch"))
def _(r, i):
    d = (.42, .6, .34, .75, .5, .4)[i]
    f = (190, 175, 215, 185, 200, 170)[i]
    v = (("a", "u"), ("o", "e"), ("u", "u"), ("a", "i"), ("e", "o"), ("@", "a"))[i]
    return royal(r, [(0, v[0]), (d * .45, v[1]), (d, v[1])], [(0, f), (.08, f * 1.7), (d * .5, f * 1.35), (d, f * .9)], d)


@fx("king_tantrum", KING, "He loses a piece of his costume, and then his temper.", 2, -15, 1, 0, 0, prio="high",
    real=((2, 3.2), (120, 1700), (.2, 2.0), (.07, 2.6), "a king who is three years old"), note="On frame 1 of Tantrum, switch the damage step on frame 9", hits=(.27,))
def _(r, i):
    d = 2.6
    x = np.zeros(secs(d))
    f = (1, 1.1)[i]
    add(x, bp(white(r, secs(.35)), 600, 3300, 1) * (.4 + .6 * (np.sin(TAU * 70 * tline(.35)) > 0)) * env([(0, .5), (.3, 1), (.35, 0)], .35), 0, .5)      # rrrip
    add(x, _thunk(r, .5, 1.0), .27, 1.4); add(x, metal(r, 500, 2600, 9, .15, .4, .0006), .28, .6)
    for k in range(6): add(x, quake(r, .4, 1.4 * f * (1, 1.12)[k % 2]), .62 + .22 * k, .8); add(x, splash(r, .8, .35, .8), .62 + .22 * k, .35)
    y = royal(r, [(0, "a"), (.3, "u"), (.6, "a"), (.9, "u"), (1.4, "a")], [(0, 210 * f), (.15, 360 * f), (.45, 280 * f), (.7, 400 * f), (1.0, 300 * f), (1.4, 220 * f)], 1.45, None, 1.0, .5)
    add(x, y, .55, 1.1)
    return x


@fx("king_wipeout", KING, "He plunges once too often. The plug pops, he spins down his own drain, and the crown lands last.", 1, -12, 1, 0, 0, prio="high",
    real=((7, 8.8), (90, 1300), (.7, 4), (.3, 7), "the end of an empire, and of a bath"), note="On frame 1 of Wipeout: plug on frame 26, splash on 102, crown on 173. Stop the music with a 0.3 s fade, music_win after 7.6 s", hits=(.83, 3.37, 5.73))
def _(r, i):
    d = 7.9
    x = np.zeros(secs(d))
    add(x, royal(r, [(0, "m"), (.25, "a")], [(0, 150), (.25, 230)], .27), .03, .6)
    add(x, plunger(r, .9), .30, 1.0)
    add(x, _pop(r, .4), .83, 1.7); add(x, plop(r, 110, .3, 3.0), .83, 1.8); add(x, royal(r, [(0, "u"), (.2, "o")], [(0, 220), (.2, 330)], .22), 1.05, .7)
    t = tline(2.1)
    turn = np.sin(phase(glide([(0, 1.2), (2.1, 6)], 2.1)))
    e = env([(0, .4), (.4, 1), (1.7, .8), (2.1, .2)], 2.1)
    add(x, svf(foam(r, len(t), 100, .5, -.9), glide([(0, 1500), (2.1, 420)], 2.1) * (1 + .25 * turn), 1.3)[0] * e, 1.15, 1.6)      # round and round
    y = royal(r, [(0, "a"), (.7, "o"), (1.4, "a"), (2.0, "u")], [(0, 260), (.5, 380), (1.2, 300), (2.0, 520)], 2.05, [(0, 0), (.1, 1), (1.6, .8), (2.05, .3)], 1.0, .0)
    add(x, y * (.55 + .45 * turn[:len(y)]), 1.2, 1.0)
    add(x, gurgle(r, .5, 300, 700, 16), 2.85, 1.2)
    add(x, quake(r, 1.3, 1.0), 3.37, 1.7); add(x, splash(r, 5, 1.6, .75, .9, 1.1), 3.37, 1.0)
    for k in range(5): add(x, plop(r, r.uniform(240, 520), .12, 1.7), 4.35 + .19 * k, .5 * .85 ** k)
    add(x, royal(r, [(0, "m"), (.3, "@")], [(0, 160), (.3, 120)], .32), 4.95, .4)
    add(x, modes([660, 1010, 1560, 2300, 3200], [.8, .6, .4, .25, .15], [1, .7, .5, .35, .2], 1.0, .0004), 5.73, 1.3); add(x, _thunk(r, .3, 1.5), 5.73, .8)      # bonk
    for k in range(9): add(x, modes([660 * (1 + .01 * k), 1560], [.10, .05], [1, .4], .12, .0004), 6.05 + .55 * (1 - .80 ** k), .55 * .9 ** k)                    # it rolls to rest
    add(x, squeak(r, [(0, 760), (.07, 1050), (.2, 600)], .2), 7.05, .55)                                      # and a duck swims by
    return x
