"""The big event of the coast, the storm tide (docs/storm-tide.md), and of Redwater, the drop (docs/the-drop.md)."""
from effects import *
from effects import _thunk, _pop, _flap
from bosses import quake
from cars import rattle
from finale import VALLEY, far, rumble
from king import big_water
from newcomers import raspberry, small
from racing import creak, people
from drivers import slurp
from weapons import _flo, rubber, tuba, whistle
from weapons2 import gurgle, ratchet

TIDE, DROP = "Storm tide", "The Drop"


# ================================================================ the Big Cheese

def moon(r, vowels, pitch, amps, d, trill=0.0, v=1.0):
    """The moon. He is made of cheese, 500 metres away, and has never whispered in his life."""
    x = say(r, vowels, pitch, amps, d, .56, .22, .010, trill=trill, trill_hz=7, open_q=.62)
    x = peak_eq(x + .8 * lp(x, 240), 430, 5, 1.2)
    y = np.concatenate([lp(x, 1700), np.zeros(secs(1.3))])
    return verb(y, VALLEY(), .55)[:len(y)] * v


@fx("tide_ooh", TIDE, "Storm tide: the moon stands up. OOOOOH. Even if you look the other way, you know that something is happening.", 1, -15, 1, 0, 0, prio="high", real=((2.4, 5), (90, 1100), (.3, 2.2), (.3, 4.2), "a stadium with one very large visitor"), note="Second 0, right after wave 10. 2D, from the north-east. Let the gulls fly up at the same time")
def _(r, i):
    d = 2.5
    x = moon(r, [(0, "u"), (1.1, "o"), (d, "u")], [(0, 82), (.9, 150), (1.4, 158), (d, 92)], [(0, 0), (.25, .8), (1.3, 1), (d, 0)], d)
    add(x, rumble(r, 2.2, env([(0, 0), (.6, 1), (2.2, 0)], 2.2), 45, 120), .2, .25)
    return x


@fx("tide_rises", TIDE, "Storm tide: the sea comes up six metres, because the moon wants a better seat.", 1, -20.5, 1, 0, 0, prio="high", real=((12.5, 15.5), (130, 1300), (3, 11), (2, 13), "a beach that is running out"), note="Seconds 0 to 14, slowly at first. 2D. At second 14 he sits down, that's at the end of this file")
def _(r, i):
    d = 14.8
    t = tline(d)
    v = np.sin(np.pi * np.clip((t - .5) / 13.5, 0, 1)) ** 1.3
    x = big_water(r, d, .08 + .92 * v, 220, 1500, 90) * 1.0
    for k in range(6): e = env([(0, 0), (.9, 1), (2.2, 0)], 2.2, 1.3); add(x, big_water(r, 2.2, e, 260, 1700, 120), 1.5 + 2.0 * k, .25 + .12 * k)                                  # each wave comes a little further
    x += .5 * gurgle(r, d, 170, 260, 6) * v
    for k in range(4): add(x, creak(r, .8, [(0, 24), (.4, 40), (.8, 26)], (190, 430, 860)), 3.5 + 2.6 * k, .35)      # the ships float up
    add(x, _thunk(r, .7, .6), 14.0, 1.4); add(x, rubber(r, 62, .6, .05, .2, .3), 14.0, 1.0)                  # plumps down
    return x * env([(0, 0), (.8, 1), (13.4, .8), (14.0, .7), (d, 0)], d)


@fx("tide_wave_loop", TIDE, "Storm tide: a big wave with sixteen surfers on it. They have waited all their lives, and they're terrible.", 1, -21, 2, loop=True, prio="high", note="In 3D on the wave, for the two closest, 9 s until it lands. The second one at pitch 1.08. Then tide_wave_breaks")
def _(r, i):
    d = 6.0
    t = tline(d)
    f = loop_of(lambda s: foam(r, secs(s), 110, .5, -.95), d, .5)
    x = 1.3 * loop_filter(f, lambda y: svf(y, 1300, .8)[0]) * (.85 + .15 * np.sin(TAU * t / 3)) + .5 * loop_of(lambda s: rumble(r, s, 1, 75, 170), d, .5)
    for k in range(18):
        q, l = r.uniform(260, 470), r.uniform(.3, .8)
        w = ("wou", "yea", "wui", "uoa", "wao")[r.integers(5)]
        add_wrapped(x, small(r, [(0, l, w, (1.0, r.uniform(1.4, 1.9), r.uniform(.9, 1.4)), 1)], q), d / 18 * k + r.uniform(0, .25), r.uniform(.10, .26))
    return loop_filter(x, lambda y: hp(y, 75))


@fx("tide_wave_breaks", TIDE, "Storm tide: the wave breaks, and sixteen surfers land on the grass.", 4, -17.5, 2, 400, 5, prio="high", real=((1.5, 3.0), (130, 1700), (.05, .9), (.1, 2.6), "a wave with too much on it"), note="When it reaches the shore, 3.5 s apart")
def _(r, i):
    d = 2.4
    f = (1, 1.22, .80, 1.10)[i]
    e = env([(0, .4), (.15, 1), (.7, .6), (d, 0)], d, 1.2)
    x = big_water(r, d, e, 260 * f, 2000 * f, 120) * 1.3
    add(x, splash(r, 5, 1.3, .8), .10 + (0, .1, .03, .17)[i], (1.0, 1.5, .7, 1.3)[i]); add(x, quake(r, .7, 1.1 * f), .10, .6)
    for k in range(14): at = .25 + .06 * k * r.uniform(.7, 1.3); add(x, bp(white(r, secs(.06)), 260, 1500, 1) * np.exp(-tline(.06) / .01), at, .7 * .95 ** k); add(x, rubber(r, r.uniform(150, 260), .1, .05, .04, .2), at, .3)
    for k in range(5): add(x, small(r, [(0, .4, "w" + "oaueo"[k], (1.2, 1.6, .9), 1)], 320 * r.uniform(.8, 1.3)), .15 + .08 * k, .26)
    return x


@fx("tide_sweep", TIDE, "Storm tide: you sweep a surfer off his wave. He was just getting good.", 6, -20.5, 3, 120, 7, prio="high", real=((.6, 1.4), (300, 2300), (0, .4), (.04, 1.2), "a waiter who didn't look where he was going"), note="For each one you sweep off at 9 m/s or more")
def _(r, i):
    x = np.zeros(secs(1.2))
    f = 2 ** ((i * 5 % 6) / 9 - .25)
    add(x, _pop(r, .9 * f), 0, 1.4); add(x, splash(r, 2.0, .7, .95), .01, 1.1); add(x, small(r, [(0, .5, "w" + ("ao", "eo", "io")[i % 3], (1.3, 1.9, 1.1), 1)], 330 * f), .03, .8)
    for k, m in enumerate(((71, 76), (74, 79), (76, 83), (67, 74), (79, 83), (71, 79))[i]): add(x, marimba(m, .4), .03 + .07 * k, .7)
    add(x, plop(r, 300 * f, .12, .6), .72, .9)
    return x


@fx("tide_munch", TIDE, "Storm tide: far away the moon eats popcorn. Loudly.", 4, -28, 1, 6000, 5, real=((.8, 2.6), (200, 1900), (0, 1.6), (.04, 2.2), "a cinema neighbour the size of a mountain"), note="During wave 11, about every 10 s, from the north-east")
def _(r, i):
    x = np.zeros(secs(1.5))
    for k in range((4, 5, 3, 6)[i]): add(x, crunch(r, .14, env([(0, 200), (.05, 1500), (.14, 100)], .14), 250, 2100), .02 + .23 * k, 1.0 * r.uniform(.7, 1))
    if i % 2: y = say(r, [(0, "m"), (.4, "m")], [(0, 80), (.2, 100), (.4, 76)], [(0, 0), (.06, 1), (.4, 0)], .42, .56, .15); add(x, lp(y, 700), 1.0, .8)
    return far(x, 1900, .35, .9)


@fx("tide_score", TIDE, "Storm tide: the moon holds up a card with your score. 3 to 10 points.", 8, -17.5, 1, 0, 0, per="by points", prio="high", real=((1.2, 2.8), (200, 2300), (.02, 1.5), (.1, 2.4), "a figure skating jury with one member"), note="Second 0 when wave 11 is beaten. Version 1 is 3 points, version 8 is 10 points. Then tide_laughs at 1.5 s")
def _(r, i):
    x = np.zeros(secs(2.2))
    add(x, whoosh(r, .4, 160, 700, .7, 1.2, -.9), 0, 1.0); add(x, _flap(r, .5, .2), .28, 1.6); add(x, _thunk(r, .4, .8), .30, 1.2)
    scale = (67, 69, 71, 74, 76, 79, 81, 83, 86, 91)
    for k in range(i + 3): add(x, vibes(scale[k], .9), .42 + .075 * k, .55); add(x, marimba(scale[k] - 12, .4), .42 + .075 * k, .8)      # one note for each point
    at = .42 + .075 * (i + 3)
    if i > 4: add(x, chord("g", .9, .9, .010, .6), at, 1.0)
    if i == 7: add(x, people(r, .8, 16, lambda q: q.uniform(0, .3)), at + .1, .25)
    return x


@fx("tide_laughs", TIDE, "Storm tide: the moon laughs so hard that his popcorn flies all over the island.", 2, -15, 1, 0, 0, prio="high", real=((2.6, 5), (90, 1300), (.05, 2.0), (.3, 4.2), "Father Christmas, from space"), note="1.5 s after tide_score. The popcorn rains from second 0.3 of it: popcorn_lands for each piece")
def _(r, i):
    d = 2.6
    f = (1, 1.07)[i]
    n = (9, 11)[i]
    a, p, v = [(0, 0)], [], []
    for k in range(n):
        at = .02 + .235 * k * (1 - .012 * k)
        a += [(at, .05), (at + .03, 1 - .04 * k), (at + .15, .5), (at + .20, .05)]; p += [(at, 105 * f * .985 ** k), (at + .05, 165 * f * .985 ** k), (at + .19, 100 * f * .985 ** k)]; v += [(at, "@"), (at + .05, "a" if k % 3 else "o")]
    x = moon(r, v, p, a + [(d, 0)], d)
    for k in range(14): add(x, _pop(r, r.uniform(1.0, 1.7)), .35 + .13 * k * r.uniform(.8, 1.2), .30)
    return x


@fx("popcorn_lands", TIDE, "Storm tide: a giant piece of popcorn lands. It's worth XP.", 7, -24, 4, 70, 8, often=True, real=((.3, .9), (300, 2500), (0, .2), (.03, .7), "a pillow that crunches"), note="For each piece that lands. In water at pitch 0.8")
def _(r, i):
    x = np.zeros(secs(.65))
    f = 2 ** ((i * 3 % 7) / 9 - .3)
    add(x, crunch(r, .10, env([(0, 1300), (.10, 200)], .10), 500, 2500), .27, .55); add(x, _thunk(r, .12, 2.1 * f), .27, .45); add(x, rubber(r, 270 * f, .12, .1, .05, .3), .36, .3)      # it bounces once
    add(x, _pop(r, 1.0 * f), 0, 1.0); add(x, crunch(r, .12, env([(0, 1700), (.12, 200)], .12), 500, 2500), 0, 1.0); add(x, _thunk(r, .15, 1.8 * f), 0, .8); add(x, rubber(r, 240 * f, .15, .1, .05, .3), .16, .5)
    add(x, marimba((79, 83, 86, 76, 88, 81, 91)[i], .3), .03, .6)
    return x


@fx("tide_falls", TIDE, "Storm tide: the moon shuffles back, and the sea goes with him.", 1, -21, 1, 0, 0, prio="high", real=((9.5, 12.5), (130, 1300), (.8, 7), (2, 11), "the biggest bath plug on the coast"), note="Seconds 3 to 13 after wave 11 is beaten. 2D")
def _(r, i):
    d = 11.0
    t = tline(d)
    v = np.sin(np.pi * np.clip(t / 10, 0, 1)) ** 1.2
    x = big_water(r, d, .08 + .92 * v, 210, 1300, 80) + .9 * gurgle(r, d, 280, 170, 8) * v
    for k in range(9): add(x, _flap(r, .4, .35), .4 + 1.0 * k, .35)                                           # shuffle, shuffle
    for k in range(9): add(x, plop(r, r.uniform(400, 900), .09, 1.7), 8.2 + .27 * k, .4 * .93 ** k)
    return x * env([(0, 0), (.7, 1), (9.6, .8), (d, 0)], d)


@fx("barry_puffs", TIDE, "Barry the puffer fish is the island's barometer. He puffs up a little more. BREEZY, UH-OH, BATH TIME.", 3, -23, 1, 0, 0, per="step up", real=((.8, 1.8), (250, 2300), (.1, 1.4), (.04, 1.5), "a balloon with a worried face"), note="After waves 4, 7 and 10, in 3D on him in front of the garage")
def _(r, i):
    x = np.zeros(secs(1.45))
    f = (1.25, 1.0, .78)[i]
    for k in range(i + 2): add(x, svf(pink(r, secs(.2), -.4), glide([(0, 500 * f), (.2, 1700 * f)], .2), 2.3)[1] * np.sin(np.pi * tline(.2) / .2), .02 + .24 * k, 1.0); add(x, squeak(r, [(0, 360 * f), (.16, 560 * f)], .17, .35, 1100), .05 + .24 * k, .6)
    add(x, small(r, [(0, .3, ("ou", "@o", "uo")[i], ((1.0, 1.2), (1.2, 1.7), (1.3, 1.0))[i], 1)], 260 * f, 1.2, .2, 1900), .10 + .24 * (i + 2), 1.4)
    return x


@fx("barry_deflates", TIDE, "Barry lets out all his air. Fine weather again.", 1, -20.5, 1, 0, 0, prio="high", real=((1.4, 3.2), (250, 2300), (.02, 1.4), (.05, 2.7), "a puffer fish who has held it for one whole wave"), note="When the sea is down again, second 13, in 3D on him")
def _(r, i):
    d = 1.9
    x = np.zeros(secs(d + .55))
    add(x, _pop(r, 1.0), 0, 1.0); add(x, raspberry(r, d, [(0, 420), (.4, 300), (.9, 360), (1.4, 210), (d, 120)], .08) * env([(0, 1), (1.3, .7), (d, .1)], d), .02, .8)
    add(x, small(r, [(0, .4, "@a", (1.1, .8), 1)], 240, 1.2, .1, 2100), d + .05, .6)
    return x


# ================================================================ the drop

@fx("flood_wobbles", DROP, "The Drop: the fat drop on the giant tap wobbles. Not yet.", 3, -26, 1, 1500, 4, real=((.6, 1.6), (150, 1300), (.02, .8), (.05, 1.3), "a jelly the size of a house"), note="In wave 8, each time the boss lands a hit. In 3D on the tap, up to 200 m")
def _(r, i):
    d = 1.3
    t = tline(d)
    f = (155, 175, 146)[i]
    x = np.sin(phase(f * (1 + .22 * np.sin(TAU * (6, 7, 5)[i] * t) * np.exp(-t / .45)))) * np.exp(-t / .4) * np.clip(t / .02, 0, 1)
    add(x, plop(r, 2.2 * f, .1, 1.5), .05, .5)
    return x + .4 * lp(x, 200)


@fx("flood_plip", DROP, "The Drop: after 115 years it falls. Plip. And then: nothing.", 1, -15.5, 1, 0, 0, prio="high", real=((2.2, 5.2), (300, 2100), (0, 1.9), (.2, 4.4), "one drop in a cathedral"), note="Second 0, when the drop lets go. It lands at 1.7 s, that's frame 1 of Drop_Crown, and the last small droplet falls back at 3.17 s. Fade all music out before, and keep everything quiet until second 3: the silence belongs to it", hits=(1.7,))
def _(r, i):
    d = 3.8
    x = np.zeros(secs(d))
    add(x, plop(r, 150, .2, 1.6), 0, .16); t = tline(1.6); add(x, np.sin(phase(glide([(0, 1050), (1.6, 520)], 1.6))) * env([(0, 0), (.3, .5), (1.6, 1)], 1.6), .06, .022)
    p = np.zeros(secs(.4)); t = tline(.4)
    add(p, np.sin(phase(740 * (1 + .75 * np.clip(t / .07, 0, 1)))) * np.exp(-t / .05), 0, 1.0); add(p, plop(r, 420, .12, 2.6), .012, .8)
    y = np.zeros(secs(d - 1.7)); add(y, p, 0)
    add(x, y + 1.3 * verb(y, room(rng("the canyon"), 1.9, 3000, 12), .8)[:len(y)], 1.7, 1.2)
    add(x, plop(r, 900, .05, 1.9), 3.17, .09)                      # one last droplet, and that was it
    return x * env([(0, 1), (3.3, 1), (d, 0)], d)


@fx("flood_rises", DROP, "The Drop: it was a very concentrated drop. The ground rumbles, and then the whole desert goes under.", 1, -19, 1, 0, 0, prio="high", real=((13, 16.5), (100, 1300), (2, 13), (2, 14), "a harbour that is finally getting its water"), note="Seconds 3 to 17. 2D. The river fills in the last 3 s. regatta_wakes comes at second 15, regatta_starts at 18")
def _(r, i):
    d = 15.0
    t = tline(d)
    v = np.clip((t - 1.2) / 12.5, 0, 1) ** .8 * np.clip((15 - t) / 1.6, 0, 1)
    x = rumble(r, d, env([(0, 0), (.6, 1), (3, .7), (12, .5), (d, 0)], d), 45, 140) * .75 + big_water(r, d, .05 + .95 * v, 220, 1700, 90) * 1.0
    for k in range(18): at = 1.0 + .48 * k * r.uniform(.85, 1.15); l = r.uniform(.5, 1.1); add(x, svf(foam(r, secs(l), 190, .5, -.5), r.uniform(900, 1700), 1.5)[1] * env([(0, 0), (.05, 1), (l, 0)], l), at, .45); add(x, _pop(r, r.uniform(.8, 1.4)), at, .5)      # springs in the sand
    x += .5 * gurgle(r, d, 190, 330, 8) * v
    for k in range(5): add(x, modes(np.array([310, 590, 960]) * r.uniform(.8, 1.2), [.07, .05, .03], [1, .7, .4], .14, .0008), 8.5 + 1.1 * k, .6)                                       # boats knock against the pier
    return x


def bone(r, m):
    """A rib. They have practised."""
    f = float(hz(m + 12))
    return modes([f, 2.71 * f, 5.2 * f * .8], [.05, .025, .012], [1, .45, .2], .1, .0002)


@fx("regatta_wakes", DROP, "The Drop: eight skeletons sit up in their boats, look left, look right, stretch, and grab their oars.", 1, -20, 1, 0, 0, prio="high", real=((2.4, 3.6), (500, 3300), (.3, 2.95), (.05, 3.3), "a xylophone waking up"), note="Second 15, on frame 1 of Rower_Sit_Up, once for all eight. They take the oars at 2.9 s, right before the pistol")
def _(r, i):
    x = np.zeros(secs(3.2))
    add(x, bone(r, 52), 0, .5); add(x, bone(r, 55), .18, .5)
    for k in range(12): add(x, bone(r, (59, 62, 64, 67, 69, 71, 74, 76, 79, 81, 83, 86)[k]), .47 + .03 * k, .8)      # up they come
    for at, m in ((1.10, 71), (1.16, 74), (1.30, 74), (1.36, 71)): add(x, bone(r, m), at, .8)                       # left, right
    for k in range(5): add(x, bone(r, (71, 67, 64, 62, 59)[k]), 1.60 + .035 * k, .7)                                  # down on the bench
    for k in range(3): add(x, small(r, [(0, .62, "@a", (1.0, 1.35, .8), 1)], (190, 240, 160)[k], 1.0, .3, 2300), 1.80 + .06 * k, .45)      # aaah
    for k in range(5): add(x, creak(r, .3, [(0, 45), (.3, 75)], (300, 660, 1250)), 2.52 + .02 * k, .25)
    for k in range(4): add(x, modes(np.array([260, 480, 820]) * (1 + .07 * k), [.06, .04, .025], [1, .7, .4], .1, .0008), 2.86 + .04 * k, 1.0)      # oars
    return x


@fx("regatta_starts", DROP, "The Drop: the starting pistol. Click. ...Click. They go anyway.", 1, -17.5, 1, 0, 0, prio="high", real=((1.4, 2.8), (300, 3000), (.02, 1.8), (.05, 2.4), "a pistol that has been wet for a second and dry for 115 years"), note="Second 18, when the flag says NOW!")
def _(r, i):
    x = np.zeros(secs(2.2))
    for at, v in ((0, 1.0), (.52, 1.3)): add(x, modes([1250, 2100, 3100], [.022, .015, .010], [1, .7, .4], .06, .0001), at, v)
    add(x, small(r, [(0, .16, "@o", (1.0, 1.0), .7)], 200, 1.0), .80, .4)
    for k in range(16): add(x, bone(r, (64, 67, 71, 76)[k % 4]), 1.02 + .045 * k, .6)
    add(x, people(r, .8, 12, lambda q: q.uniform(0, .25), .6, .95), 1.05, .6); add(x, splash(r, 3, .8, .85), 1.12, .7)
    return x


@fx("regatta_loop", DROP, "The Drop: a skeleton rows by. Clack, splash, creak. He couldn't be happier.", 1, -21.5, 3, loop=True, prio="high", note="In 3D on a boat, for the three closest, always at pitch 1.0. Five strokes of 1.2 s, exactly like Rower_Row: start it on frame 1 of the move, the blades go in on frame 3. If a crew rows at half the rate, leave it out")
def _(r, i):
    d = 6.0
    x = .55 * loop_of(lambda s: svf(foam(r, secs(s), 110, .5, -.6), 900, .9)[1], d, .4)
    for k in range(5):
        at = 1.2 * k
        add_wrapped(x, splash(r, 1.8, .5, .85), at + .067, .9); add_wrapped(x, creak(r, .32, [(0, 45), (.32, 72)], (300, 660, 1250)), at + .08, .6)
        add_wrapped(x, small(r, [(0, .16, ("@o", "@a", "@o", "@e", "@a")[k], (1.2, .9), 1)], 165, .98, .3, 1900), at + .07, .8)      # hoh!
        for q in range(5): add_wrapped(x, bone(r, (59, 64, 67, 71, 76)[(q + k) % 5]), at + .16 + .05 * q, .8)      # he leans back, rib by rib
        for q in range(3): add_wrapped(x, plop(r, r.uniform(500, 850), .05, 1.7), at + .52 + .07 * q, .4)            # the blades drip
        for q in range(4): add_wrapped(x, bone(r, (76, 71, 67, 64)[q]), at + .78 + .06 * q, .5)                      # and forward again
    return x


@fx("regatta_knocks", DROP, "The Drop: a boat goes through the surfers in the river. Sorry! We have waited 115 years!", 6, -21.5, 3, 200, 7, real=((.6, 1.5), (200, 2300), (0, .5), (.04, 1.3), "a rowing club in a public pool"), note="When a boat pushes surfers aside, once per group")
def _(r, i):
    x = np.zeros(secs(1.25))
    f = 2 ** ((i * 5 % 6) / 10 - .25)
    add(x, modes(np.array([240, 450, 790]) * f, [.08, .06, .035], [1, .7, .4], .14, .0008), 0, 1.7); add(x, splash(r, 2.6, .8, .85), .01, 1.1); add(x, _thunk(r, .2, 1.4 * f), 0, .8)
    for k in range(2): add(x, small(r, [(0, .42, "w" + ("ao", "ou", "ea")[(i + k) % 3], (1.3, 1.7, 1.0), 1)], (320, 260)[k] * f), .04 + .07 * k, .55)
    for k in range(4): add(x, bone(r, (71, 67, 64, 59)[k]), .30 + .06 * k, .5)
    return x


@fx("regatta_head", DROP, "The Drop: you bump into a boat, and its rower loses his head. He catches it, puts it on the wrong way round, and turns it.", 5, -20.5, 2, 300, 5, prio="high", real=((1.5, 2.4), (400, 2900), (.02, 1.6), (.04, 2.1), "a coconut that says thank you"), note="On frame 1 of Rower_Bonk. The head flies off on frame 5, he catches it on frame 32 and turns it from 48, the hat lands on 51", hits=(.13,))
def _(r, i):
    x = np.zeros(secs(2.05))
    f = 2 ** ((i * 2 % 5) / 11 - .18)
    skull = lambda l=1.0: modes(np.array([620, 1130, 1850]) * f, [.06 * l, .04 * l, .025 * l], [1, .6, .3], .1, .0003)
    add(x, _thunk(r, .12, 1.7 * f), 0, .35); add(x, _pop(r, 1.1 * f), .13, 1.9); add(x, skull(), .13, 1.5)
    y = small(r, [(0, .78, "uauau", (1.0, 1.4, 1.0, 1.4, 1.1), 1)], 210 * f, 1.0, 0, 2100); add(x, y * (.5 + .5 * np.sin(phase(np.full(len(y), 5.0)))), .20, .8)      # round it goes
    add(x, skull(), 1.03, 1.4); add(x, small(r, [(0, .16, "@o", (1.0, 1.2), 1)], 190 * f, 1.0, 0, 1500), 1.14, .4)      # got it. hm?
    for k in range(4): add(x, bp(white(r, secs(.03)), 500, 2300, 1) * np.exp(-tline(.03) / .004), 1.57 + .035 * k, .6)     # krrrk
    add(x, _flap(r, 1.3, .06), 1.67, .8); add(x, skull(.8), 1.71, .6)
    y = small(r, [(0, .24, "@a", (1.0, .8), 1)], 200 * f, 1.0); add(x, y * np.linspace(1, 0, len(y)) ** .7, 1.74, .8)      # ah!
    return x * env([(0, 1), (1.9, 1), (2.05, 0)], 2.05)


@fx("regatta_chest", DROP, "The Drop: you catch up with a boat, and the rower throws you his chest.", 3, -18, 1, 400, 4, prio="high", real=((1.2, 2.3), (300, 2700), (.02, 1.4), (.05, 2.0), "pirates in a very good mood"), note="On frame 1 of Rower_Toss, within 4 m of a boat with a chest. It leaves his hands on frame 20. Let it land in your car 0.5 s later, at 1.13 s, then the normal chest sounds", hits=(1.13,))
def _(r, i):
    x = np.zeros(secs(2.1))
    add(x, bone(r, 64), 0, .4)
    f = (1, 1.16, .86)[i]
    for k in range(3): add(x, small(r, [(0, .24, ("@e", "oa", "ei")[i], (1.0, 1.3), 1)], (165, 205, 250)[k] * f, 1.0), .08 + .015 * k, .55)                                                                       # hey!
    add(x, whoosh(r, .5, 260, 1100, .5, 1.3, -.8), .55, 1.0); add(x, rattle(r, .4, 9, lambda k: modes([r.uniform(1500, 2500)], [.05], [1], .08, .0002)), .22, .5)
    add(x, _thunk(r, .3, 1.2 * f), 1.13, 1.6); add(x, modes(np.array([270, 510, 890]) * f, [.09, .06, .04], [1, .7, .4], .18, .001), 1.13, 1.6)
    for k, m in enumerate(((74, 79, 83, 86), (76, 83, 88, 91), (71, 74, 79, 83))[i]): add(x, vibes(m, .8), 1.21 + .07 * k, .6); add(x, marimba(m, .4), 1.21 + .07 * k, .8)
    return x


@fx("regatta_jump", DROP, "The Drop: you drive up a boat's wave and fly over it. Eight skulls look up.", 3, -21, 1, 800, 4, prio="high", real=((.8, 1.8), (250, 2700), (.02, .9), (.04, 1.5), "a xylophone looking at the sky"), note="When you take off behind a boat")
def _(r, i):
    x = np.zeros(secs(1.45))
    f = (1, 1.2, .84)[i]
    add(x, splash(r, 2.2, .7, .9 * f), 0, 1.0); add(x, whoosh(r, .6, 260, 1500, .3, 1.2, -.8), .02, 1.0)
    for k in range(8): add(x, bone(r, ((59, 62, 64, 67, 71, 74, 76, 79), (64, 67, 71, 74, 76, 79, 83, 86), (52, 55, 59, 62, 64, 67, 71, 74))[i][k]), .16 + .05 * k, .8)               # heads turn, one after the other
    for k in range(4): add(x, small(r, [(0, .55, "ou", (1.0, 1.4, 1.1), 1)], (150, 190, 170, 215)[k] * f, 1.0, 0, 1700), .30 + .02 * k, .32)
    return x


@fx("river_splash", DROP, "The Drop: surfers have come to a desert for water, and here it is. They splash like children.", 6, -25, 2, 350, 7, often=True, real=((.7, 1.7), (300, 2500), (0, 1.1), (.04, 1.4), "the first day of summer holidays"), note="When a group reaches the river and stops for 3 s")
def _(r, i):
    x = np.zeros(secs(1.45))
    f = 2 ** ((i * 5 % 6) / 9 - .25)
    for k in range(3): add(x, splash(r, .9, .45, 1.0), .02 + .30 * k * r.uniform(.8, 1.2), .8)
    for k in range(3): add(x, small(r, [(0, .4, ("yui", "wia", "ie", "yei")[(i + k) % 4], (1.1, 1.8, 1.4), 1)], (340, 420, 290)[k] * f), .08 + .24 * k, .55)
    return x


@fx("flood_slurps", DROP, "The Drop: the tap wants its water back. All of it, through a straw.", 1, -17, 1, 0, 0, prio="high", real=((10.5, 12.8), (250, 1900), (1, 11), (.5, 11.5), "the last centimetre of a very large milkshake"), note="Seconds 0 to 11 when wave 9 is beaten. The last bit goes in with a pop at 11.0 s, then flood_hiccup", hits=(11.0,))
def _(r, i):
    d = 11.6
    x = np.zeros(secs(d))
    n = 10.9
    t = tline(n)
    e = env([(0, 0), (.8, .7), (8, 1), (n, .9)], n)
    q = glide([(0, 260), (7, 520), (10, 1000), (n, 1700)], n)
    g = np.maximum(lp(white(r, len(t) + 9600), 13)[9600:], 0); g /= np.percentile(g, 99); g = np.minimum(g, 1)
    x[:len(t)] += svf(white(r, len(t)), q, 2.0)[1] * (.35 + .65 * g) * e * .8 + 1.1 * gurgle(r, n, 180, 420, 11) * e + .5 * big_water(r, n, e * np.clip((9 - t) / 5, .1, 1), 210, 1300, 80)
    t2 = .5 + .5 * np.sin(phase(glide([(0, 1.0), (n, 5)], n))); x[:len(t)] *= .7 + .3 * t2                   # it goes up like a corkscrew
    for k in range(5): add(x, plop(r, 330 * 1.12 ** k, .09, 2.0), 10.2 + .13 * k, 1.0)
    add(x, _pop(r, .6), 11.0, 3.2); add(x, _thunk(r, .3, 1.2), 11.0, 1.4)
    return x


@fx("flood_hiccup", DROP, "The Drop: the tap hiccups. Next drop: tomorrow.", 1, -18.5, 1, 0, 0, prio="high", real=((.5, 2.4), (200, 1900), (.02, 1.2), (.05, 2.0), "a water pipe with table manners"), note="Second 11.5. One tiny new drop hangs there")
def _(r, i):
    x = np.zeros(secs(1.5))
    y = say(r, [(0, "@"), (.13, "i")], [(0, 170), (.07, 420), (.13, 330)], [(0, 0), (.01, 1), (.10, .8), (.13, 0)], .14, .8, .2); add(x, lp(y, 2300), 0, 1.0); add(x, modes([260, 520, 910], [.2, .14, .08], [1, .6, .3], .4, .0008), .10, .7)
    add(x, plop(r, 900, .06, 1.8), .85, .45)
    return verb(x, room(rng("the canyon"), .9, 2600, 10), .3)[:secs(1.5)] * env([(0, 1), (1.2, 1), (1.5, 0)], 1.5)
