"""Loud speakers and disco ball. Both are music, so they are built to sit on the beat of the battle track (160 beats a minute, E minor)."""
from effects import *
from effects import _thunk, _pop
from weapons import rubber, tuba, whistle
from band import organ, hat

BEAT = 60 / 160


# ================================================================ loud speakers: a bored fish lands on a woofer

@fx("speaker_beat", "Weapons", "Loud speakers: the bass lands on the woofer and the bass drops.", 8, -25.5, 2, 250, 0, often=True,
    real=((.3, .8), (50, 700), (0, .05), (.05, .6), "a big paper cone: a round 'doof'"),
    note="On frame 1 of Speakers_Beat. No random pitch, the notes fit the music. If it can wait up to 0.19 s for the next half beat of the battle music, it grooves. Level 4 and 5: pitch 0.84")
def _(r, i):
    d = .62
    t = tline(d)
    f = float(hz((40, 40, 43, 40, 45, 35, 43, 38)[i]))             # E E G E A B G D
    wide, long = (1.6, 1.0, 1.9, 1.3, .8, 1.7, 1.1, 1.5)[i], (.16, .12, .15, .20, .12, .18, .14, .17)[i]
    x = 1.35 * np.sin(phase(f * (1 + wide * np.exp(-t / .020)))) * np.exp(-t / long) * np.clip(t / .002, 0, 1)
    x += (.75, .5, .9, .6, .8, .55, .7, .85)[i] * np.sin(phase(2 * f * (1 + .9 * np.exp(-t / .016)))) * np.exp(-t / .10)          # so small speakers have something to play
    x += .40 * np.sin(phase(4 * f * (1 + .4 * np.exp(-t / .014)))) * np.exp(-t / .06)
    x += (.5, .8, .35, .65, .9, .4, .7, .55)[i] * lp(white(r, len(t)), (1100, 1700, 800, 1300)[i % 4]) * np.exp(-t / .010)
    for k in range(5):                                             # the ring of level lights rolls out
        q = float(hz((88, 91, 93, 95, 98)[(k + i) % 5])) * 2
        add(x, modes([q], [.05], [1], .08, .0001), .06 + .045 * k, .20 * (1 - .13 * k))
    if i % 4 == 3:
        add(x, squeak(r, [(0, 230), (.09, 190)], .10, .4, 700), .30, .25)      # he yawns
    return x


@fx("speaker_loud", "Weapons", "Loud speakers: surfers cover their ears. About 1 in 8.", 5, -28, 2, 450, 10, often=True,
    real=((.2, .7), (450, 2200), (0, .5), (.02, .6), "a child under a loud speaker"))
def _(r, i):
    d = (.36, .44, .30, .5, .4)[i]
    f = (520, 430, 600, 470, 560)[i]
    x = say(r, [(0, "aeiao"[i]), (d, "aaiee"[i])], [(0, f), (.06, f * 1.3), (d, f * 1.05)], [(0, 0), (.02, 1), (d * .75, .8), (d, 0)], d, 1.38, .12, .01, trill=.6, trill_hz=17)
    return lp(x, 5600, 1)


# ================================================================ disco ball

@fx("disco_start", "Weapons", "Disco ball: the armadillo curls up, shoots into the sky and opens as the ball.", 2, -22, 1, 1000, 0,
    real=((.9, 1.8), (300, 2300), (0, 1.3), (.05, 1.4), "a cork, a slide up and a harp"), note="With Dillo_Tuck, Disco_Rise follows after 0.5 s. Start disco_loop 1.125 s in, on a beat of the battle music if you can")
def _(r, i):
    d = 1.5
    x = np.zeros(secs(d))
    add(x, squeak(r, [(0, (420, 560)[i]), (.10, 300), (.17, 380)], .17, .2, 1000), 0, .5)
    add(x, _pop(r, .8), .17, .7)
    add(x, whistle([(0, 330), (.55, (1320, 1560)[i])], .55, .08, .015, r) * env([(0, 0), (.05, 1), (.5, .6), (.55, 0)], .55), .18, .40)
    add(x, whoosh(r, .6, 250, (1700, 1200)[i], (.6, .4)[i], 1.4, -.7), .16, .9)
    for k in range(10):                                            # the mirrors catch the sun
        m = ((76, 79, 81, 83, 86, 88, 91, 93, 95, 98), (98, 95, 93, 91, 88, 91, 93, 95, 98, 100))[i][k]
        f = float(hz(m))
        add(x, modes([f, f * 2.76, f * 4], [.45, .12, .08], [1, .2, .3], .5, .0002), .62 + .045 * k, .34)
    return x


@fx("disco_loop", "Weapons", "Disco ball: everybody has to dance.", 1, -25, 1, loop=True, prio="high",
    note="3 s, two bars of the battle music. Turn the music down by 3 dB while it plays, fade out 0.15 s. Play Disco_Party and the dance clips at speed 1.33, then every hop is on the beat")
def _(r, i):
    d = 8 * BEAT
    x = np.zeros(secs(d))
    s = BEAT / 2                                                   # half beats: sixteenths of a slow funk groove
    line = [(0, 40, 1.4), (3, 40, .5), (4, 52, .6), (6, 50, .5), (7, 47, .6), (8, 43, 1.2), (10, 45, .5), (11, 45, .5), (12, 57, .6), (14, 50, .5), (15, 47, .6)]
    ev = [dict(t=k * s + .002, dur=l * s, n=n, v=.95, mute=.15) for k, n, l in line]
    bassline_ = string(ev + [{**e, "t": e["t"] + d} for e in ev], 2 * d, soft=.35, ring=2, damp=.3, pick=.1, pickup=.12, noise=.1, seed=4)
    y = lp(hp(bassline_[secs(d):2 * secs(d)], 60), 2600)
    x[:len(y)] += np.tanh(y / np.sqrt(np.mean(y ** 2)) * .5) * .75
    for k in range(4):
        add_wrapped(x, kick(k), 4 * k * s, .55)
        add_wrapped(x, clap(k, 1, 7), (4 * k + 2) * s, .8 if k % 2 else .55)
    for k in range(16):
        add_wrapped(x, hat(k, .7 if k % 2 else .4, .5 if k % 4 == 2 else 0), k * s, .75)
    for k, up in ((2, 0), (5, 0), (6, 1), (10, 0), (13, 0), (14, 1)):                                    # chicken-scratch organ
        for n in ((64, 67, 71), (64, 69, 72))[k >= 8]:
            add_wrapped(x, organ(n + 12 * up, s * .55, .8), k * s, .28)
    for k in range(8):                                             # glitter goes round
        f = float(hz((95, 98, 100, 98, 93, 95, 91, 93)[k])) * 2
        add_wrapped(x, modes([f, f * 1.5], [.12, .06], [1, .3], .2, .0001), k * 2 * s + s, .16)
    return x


@fx("disco_voice", "Weapons", "Disco ball: a dancing surfer: 'ooh', 'uh-huh', 'yeah'. About 1 in 6.", 6, -26, 2, 375, 7,
    real=((.2, .8), (400, 2200), (0, .6), (.02, .7), "a child who found the rhythm"))
def _(r, i):
    x = np.zeros(secs(.62))
    f = (400, 460, 370, 500, 430, 340)[i]
    parts = (((0, .30, "uo", 1, 1.5),), ((0, .13, "@@", 1, 1.1), (.1875, .22, "@a", 1.25, 1.2)), ((0, .34, "ea", 1, 1.45),), ((0, .12, "ua", 1, 1.3), (.1875, .12, "ua", 1, 1.3), (.375, .2, "ui", 1.3, 1.3)),
             ((0, .4, "au", 1.3, .75),), ((0, .14, "@@", 1, 1.1), (.1875, .14, "@@", 1.2, 1.1), (.375, .2, "@o", 1, 1.4)))[i]
    for at, l, v, k, up in parts:
        add(x, say(r, [(0, v[0]), (l, v[1])], [(0, f * k), (l * .4, f * k * up), (l, f * k)], [(0, 0), (.015, 1), (l * .65, .8), (l, 0)], l, 1.35, .15, .01), at)
    return lp(x, 5600, 1)


@fx("disco_end", "Weapons", "Disco ball: the party is over. He drops back onto the car, dizzy.", 2, -25, 1, 1000, 4,
    real=((1.2, 2.2), (200, 1900), (0, .9), (.05, 1.9), "a record stopping, a bump and little bells"), note="With Disco_Fall, Dillo_Dizzy follows after 0.8 s")
def _(r, i):
    d = 1.9
    x = np.zeros(secs(d))
    t = tline(.55)
    f = (1, 1.35)[i] * glide([(0, 330), (.55, 60)], .55)
    add(x, lp(np.tanh(2 * np.sin(phase(f)) + np.sin(phase(1.5 * f))), 1800) * env([(0, .8), (.5, .7), (.55, 0)], .55), 0, .30)
    add(x, whistle([(0, (900, 1200)[i]), (.7, (280, 380)[i])], .7, .08, .015, r) * env([(0, 0), (.1, 1), (.7, .7)], .7), .12, .30)
    add(x, _thunk(r, .3, 1.5), .84, .8)
    add(x, squeak(r, [(0, 520), (.06, 760), (.14, 400)], .14, .2, 1000), .86, .5)
    for k in range(5):
        add(x, vibes((83, 88, 86, 91, 88)[k] - 2 * i, .45, .7), 1.0 + .13 * k, .35 * .88 ** k)
    return x
