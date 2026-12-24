"""Tank Topps, a seahorse with a shirt cannon who believes every beach is his stadium.
His cannon says THOOMP like a cork, his shirts are far too big and then far too small, and the crowd is always on his side."""
from effects import *
from effects import _thunk, _pop, _flap
from bosses import quake
from enemies import cloth
from ouch import chatter, speak
from racing import people
from towers2 import ham, pea_whistle
from weapons import rubber, tuba, whistle

TOPPS = "Tank Topps"
STADIUM = room(rng("a stadium with one stand"), .85, 2600, 14)


def host(r, vowels, heights, d, v=1.0, f=150):
    """A stadium host: every word is the last one before a drum roll."""
    x = say(r, vowels, [(t, f * h) for t, h in heights], [(0, .1), (min(.025, d * .2), 1), (d * .8, .95), (d, 0)], d, .92, .08, .012, trill=.12, trill_hz=6, open_q=.46)
    return lp(np.tanh(1.6 * peak_eq(peak_eq(x, 1150, 5, 1.5), 480, 3, 1.4)), 3300, 1) * v


def says(r, syl, f=150, wet=.14):
    y = speak(r, syl, lambda r, w, h, d: host(r, w, h, d, 1, f), .5)
    return verb(y, STADIUM, wet)[:len(y)]


def cheer(r, d, count, v=1.0, rise=.15):
    """The crowd on his side: voices, claps and one drum too many."""
    x = people(r, d, count, lambda r: r.uniform(0, max(d - .5, .05))) * env([(0, 0), (d * rise, 1), (d * .6, .8), (d, 0)], d)
    t = tline(d)
    x = x + .22 * bp(pink(r, len(t), -.7), 350, 1900) * env([(0, 0), (d * rise, 1), (d * .6, .7), (d, 0)], d)
    return x * v


def drum(r, f=1.0, v=1.0):
    t = tline(.4)
    return (np.sin(phase(f * (82 + 60 * np.exp(-t / .03)))) * np.exp(-t / .10) + .6 * np.sin(phase(f * (164 + 60 * np.exp(-t / .03)))) * np.exp(-t / .07) + .25 * bp(white(r, len(t)), 300, 1500, 1) * np.exp(-t / .012)) * v


def pen(r, d, f=1.0):
    """A marker as long as an oar, on cotton."""
    n = secs(d)
    return (np.abs(wobble(r, n, 22)) * bp(white(r, n), 700, 2500, 1) + .35 * squeak(r, [(0, 760 * f), (d * .5, 1080 * f), (d, 700 * f)], d, .3, 1500)[:n]) * env([(0, 0), (.02, 1), (d * .85, .9), (d, 0)], d)


# ================================================================ Tank Topps

@fx("topps_talks", TOPPS, "'Free shirt! One size fits nobody.' The echo is his favourite part.", 8, -23.5, 1, 3500, 4, real=((.9, 2.6), (350, 2300), (0, 2.0), (.02, 2.2), "a stadium host on the big speakers"), note="When he has something to say. In 3D on him")
def _(r, i):
    s = chatter((5, 7, 4, 6, 8, 5, 7, 6)[i], i, (.45, .3, .6, .35)[i % 4], .13, .26, .014)
    return says(r, s, (150, 142, 158, 147, 154, 139, 162, 150)[i])


@fx("topps_fires", TOPPS, "THOOMP! A rolled-up shirt leaves his snout.", 7, -23, 4, 50, 6, often=True, real=((.2, .7), (150, 1700), (0, .15), (.03, .5), "a cork as big as a bucket"), note="When a shirt leaves the snout, 0.5 s after frame 1 of Fire. Many quickly after each other are fine")
def _(r, i):
    f = 2 ** ((i * 3 % 7) / 9 - .33)
    x = np.zeros(secs(.6))
    t = tline(.22)
    add(x, np.sin(phase(f * (150 + 330 * np.exp(-t / .035)))) * ad(.22, .004, .085), 0, 1.7); add(x, _pop(r, .9 * f), .002, .7)
    add(x, bp(white(r, secs(.18)), 350, 1700, 1) * np.exp(-tline(.18) / .035), .004, .9)
    add(x, cloth(r, .28, 620 * f) * env([(0, 1), (.28, 0)], .28), .03, (.5, .8, .3)[i % 3])
    return x


@fx("topps_shirt_on", TOPPS, "FWAP. It's over his head, it's over his knees, and now he plays for us.", 6, -22, 3, 120, 6, often=True, real=((.3, .9), (350, 2300), (0, .4), (.03, .7), "a wet towel that says yes"), note="In 3D on the one who gets it")
def _(r, i):
    f = 2 ** ((i * 5 % 6) / 9 - .25)
    x = np.zeros(secs(.8))
    add(x, _flap(r, 1.3 * f, .10), 0, 1.7); add(x, cloth(r, .22, 700 * f) * env([(0, 1), (.22, 0)], .22), .04, .6)
    add(x, rubber(r, 300 * f, .15, .12, .05, .35), .17, .7)
    l = .17 + .03 * (i % 3)
    add(x, say(r, [(0, "o"), (l, "aei"[i % 3])], [(0, 190 * f), (l * .6, 330 * f), (l, 280 * f)], [(0, 0), (.02, 1), (l * .8, .8), (l, 0)], l, 1.1, .12), .27, .8)      # oh!
    return verb(x, STADIUM, .05)[:len(x)]


@fx("topps_captain", TOPPS, "The captain's armband. He grows ten centimetres, and the trumpets know it.", 2, -18, 1, 600, 3, prio="high", real=((.9, 1.9), (300, 2100), (0, .9), (.05, 1.6), "a very small coronation"), note="Instead of topps_shirt_on, for the first one in the team")
def _(r, i):
    x = np.zeros(secs(1.6))
    add(x, _flap(r, 1.3, .1), 0, 1.4)
    for at, m, l in (((.10, 58, .12), (.23, 62, .12), (.36, 65, .12), (.49, 70, .5)), ((.10, 65, .12), (.23, 65, .12), (.36, 62, .12), (.49, 70, .5)))[i]:
        add(x, tuba(m, l, 1.0, .5), at, .8); add(x, tuba(m - 5, l, .8, .4), at, .5)
    add(x, drum(r, 1.2), .49, 1.0); add(x, cheer(r, .8, 6), .60, .6)
    return x


@fx("topps_hits", TOPPS, "Our team tackles their team. All of it is legal, he wrote the rules.", 7, -24, 3, 90, 7, often=True, real=((.1, .5), (180, 1900), (0, .1), (.02, .4), "two gym bags that meet"), note="At most every 0.1 s, for all shirts together")
def _(r, i):
    f = 2 ** ((i * 3 % 7) / 8 - .35)
    x = np.zeros(secs(.45))
    add(x, _thunk(r, .22, 1.5 * f), 0, (.8, .6, .8)[i % 3]); add(x, _flap(r, 1.0 * f, .06), 0, (1.3, 1.6, .7)[i % 3])
    if i % 3 == 0: add(x, rubber(r, 270 * f, .14, .12, .05, .3), .01, .9)
    if i % 3 == 1: add(x, squeak(r, [(0, 900 * f), (.05, 1250 * f)], .06, .2, 1700), .06, .35)
    if i % 3 == 2: add(x, say(r, [(0, "u"), (.1, "o")], [(0, 210 * f), (.1, 150 * f)], [(0, 0), (.01, 1), (.1, 0)], .11, 1.1, .15), .02, .8)
    return x


@fx("topps_goal", TOPPS, "GOAL! He has no idea which sport, but it counts.", 4, -20.5, 1, 1500, 4, real=((1.0, 2.4), (350, 2300), (.05, 1.4), (.1, 2.0), "a goal on the neighbors' television"), note="When the team beats somebody, at most every 4 s")
def _(r, i):
    d = (1.0, .8, 1.2, .9)[i]
    f = (150, 162, 143, 156)[i]
    x = np.zeros(secs(d + .8))
    add(x, host(r, [(0, "@"), (.06, "o"), (d * .8, "o"), (d, "u")], [(0, 1.0), (.15, 1.75), (d * .5, 1.85 + .1 * (i % 2)), (d, 1.4)], d, 1, f), .02, 1.0)
    add(x, cheer(r, d + .6, 9), .08, .7)
    if i % 2: add(x, drum(r), .05, .8); add(x, drum(r, 1.2), .30, .8)
    return verb(x, STADIUM, .15)[:len(x)]


@fx("topps_shrinks", TOPPS, "The shirt shrinks to the size of a sock. Substitution!", 5, -22, 3, 120, 6, often=True, real=((.3, .8), (450, 2600), (0, .4), (.03, .7), "a balloon animal that changes its mind"), note="When his time in the shirt is over")
def _(r, i):
    f = 2 ** ((i * 3 % 5) / 8 - .25)
    x = np.zeros(secs(.7))
    l = (.26, .20, .30, .23, .27)[i]
    add(x, squeak(r, [(0, 420 * f), (l * .5, 620 * f), (l, 1400 * f)], l, .3, 1400), 0, .7); add(x, creak_cloth(r, l, f), 0, .8)
    add(x, _pop(r, 1.7 * f), l, 1.3); add(x, plop(r, 760 * f, .05, 1.5), l + .01, .7)
    if i % 2: add(x, say(r, [(0, "a"), (.12, "u")], [(0, 260 * f), (.12, 190 * f)], [(0, 0), (.02, 1), (.12, 0)], .13, 1.12, .15), l + .07, .7)
    return x


def creak_cloth(r, d, f=1.0):
    """Cotton under pressure."""
    n = secs(d)
    return np.abs(wobble(r, n, 60)) * bp(white(r, n), 500 * f, 2300 * f, 1) * env([(0, .2), (d, 1)], d)


# ================================================================ the big moments

@fx("topps_final_whistle", TOPPS, "The final whistle: short, short, long. Everybody gives back their shirt.", 2, -19, 1, 1500, 2, prio="high", real=((1.0, 1.9), (900, 2900), (0, 1.0), (.2, 1.6), "the last minute of a match nobody understood"), note="When the wave is over and the whole team shrinks at once")
def _(r, i):
    f = (1650, 1750)[i]
    x = np.zeros(secs(1.7))
    for at, l in ((0, .13), (.21, .13), (.42, (.62, .72)[i])): add(x, pea_whistle(r, l, f), at)
    add(x, cheer(r, .9, 6), .60, .35)
    return lp(x, 3600, 1)


@fx("topps_home_game", TOPPS, "Home Game! Boom, boom, clap, and then everybody does the wave, whether they want to or not.", 1, -14.5, 1, 0, 0, prio="high", real=((3.0, 4.6), (250, 2300), (0, 3.0), (.2, 4.0), "fifty thousand people in one bus"), note="On frame 1 of Wave, 3 s. The music steps back for it")
def _(r, i):
    d = 3.9
    x = np.zeros(secs(d))
    for bar in (0, .84):
        for at, f in ((0, 1.0), (.21, 1.0)): add(x, drum(r, f), bar + at, 1.5)
        for k in range(9): add(x, bp(white(r, secs(.06)), 500, 2300, 1) * np.exp(-tline(.06) / .012), bar + .42 + r.uniform(0, .022), .55)
    t = tline(2.0)
    swell = env([(0, .05), (.9, 1), (1.4, .8), (2.0, 0)], 2.0)
    add(x, people(r, 2.0, 34, lambda r: r.uniform(0, 1.3)) * swell, 1.45, .9)
    add(x, bp(pink(r, len(t), -.6), 350, 1500) * swell, 1.45, 1.3)
    add(x, whistle([(0, 420), (.9, 900), (1.8, 480)], 1.9, .06, .01, r), 1.5, .16)
    for at, m, l in ((1.68, 58, .16), (1.86, 62, .16), (2.04, 65, .16), (2.22, 70, .7)): add(x, tuba(m, l, 1.0, .5), at, .75); add(x, tuba(m - 12, l, 1.0, .4), at, .6)
    add(x, drum(r, .9), 2.22, 1.7); add(x, quake(r, .5, 1.3), 2.22, .5)
    return verb(x, STADIUM, .18)[:len(x)]


@fx("topps_signs", TOPPS, "He signs a shirt as big as a sail with the golden pen. A line, a loop, a dot, and the fist goes up.", 1, -18, 1, 0, 3, prio="high", real=((1.7, 2.5), (450, 2500), (.3, 2.1), (.03, 2.2), "a star who practised his signature"), note="On frame 1 of Sign. He writes from 0.50 to 1.35 s, the dot is at 1.56, the fist at 1.85")
def _(r, i):
    x = np.zeros(secs(2.3))
    add(x, cloth(r, .32, 420) * env([(0, .3), (.1, 1), (.32, 0)], .32), 0, 1.0); add(x, click(r, 1300), .36, 1.1); add(x, _pop(r, 1.9), .36, .6)       # the cap
    for at, l, f in ((.50, .27, 1.0), (.79, .22, 1.2), (1.03, .32, .9)): add(x, pen(r, l, f), at, 1.4)
    add(x, _thunk(r, .15, 1.9), 1.56, .9); add(x, click(r, 1100), 1.56, 1.0)
    add(x, _flap(r, .8, .1), 1.83, 1.2); add(x, host(r, [(0, "a"), (.28, "e")], [(0, 1.3), (.12, 1.9), (.28, 1.6)], .3), 1.85, 1.0)
    return x


@fx("topps_boss_shirt", TOPPS, "The boss is wearing it. It says STAFF.", 2, -16.5, 1, 500, 3, prio="high", real=((1.0, 2.0), (180, 1900), (0, 1.0), (.1, 1.6), "a tent that lands on somebody important"), note="When the signed shirt lands on the boss")
def _(r, i):
    f = (1, 1.1)[i]
    x = np.zeros(secs(1.7))
    add(x, _flap(r, .6 * f, .18), 0, 2.2); add(x, _thunk(r, .4, .9 * f), .01, 1.4); add(x, cloth(r, .45, 330 * f) * env([(0, 1), (.45, 0)], .45), .06, 1.0); add(x, rubber(r, 160 * f, .3, .12, .1, .4), .20, 1.0)
    add(x, cheer(r, 1.25, 14), .32, .9)
    return x


@fx("topps_boss_swings", TOPPS, "The boss in the shirt swings at his own fans.", 4, -21.5, 2, 200, 5, often=True, real=((.25, .9), (130, 1700), (0, .3), (.05, .8), "a wardrobe that learned to box"), note="Every 0.5 s while he wears it, 6 s long")
def _(r, i):
    f = (1, 1.15, .9, 1.25)[i]
    x = np.zeros(secs(.75))
    add(x, whoosh(r, .16, 300 * f, 1100 * f, .7, 1.1, .5 if i % 2 else -.5), 0, .8)
    add(x, _thunk(r, .35, 1.2 * f), .09, 1.2); add(x, _flap(r, .7 * f, .1), .09, 1.6); add(x, modes(np.array([240, 390, 610]) * f, [.08, .06, .04], [1, .7, .4], .2, .001), .09, 1.3)
    if i % 2: add(x, rubber(r, 210 * f, .2, .12, .08, .4), .15, 1.0)
    return x


# ================================================================ knocked out and back

@fx("topps_knocked", TOPPS, "Tank Topps is knocked out. He folds his shirt first, properly, and his hits counter drops to zero.", 1, -17, 1, 0, 0, prio="high", real=((2.0, 3.3), (250, 2200), (0, 2.2), (.03, 2.8), "a champion who loses politely"), note="On frame 1 of KnockedOut. He folds from 0.75 to 1.25 s, the counter falls at 1.95 s")
def _(r, i):
    x = np.zeros(secs(3.0))
    add(x, _thunk(r, .4, 1.0), 0, 1.3); add(x, host(r, [(0, "o"), (.3, "u"), (.55, "o")], [(0, 1.7), (.25, 1.2), (.55, .8)], .58), .03, 1.1)
    for k, at in enumerate((.75, .92, 1.10, 1.24)): add(x, _flap(r, 1.0 + .12 * k, .07), at, 1.0); add(x, cloth(r, .10, 700) * env([(0, 1), (.1, 0)], .1), at, .4)
    add(x, squeak(r, [(0, 700), (.42, 210)], .45, .2, 1000), 1.42, .55)
    add(x, _thunk(r, .4, .9), 1.88, 1.3)
    for k in range(5): add(x, castanet_(r, 1 - .08 * k), 1.95 + .055 * k, 1.1)                                          # the digits roll back
    add(x, modes([660, 990, 1560], [.30, .2, .12], [1, .6, .3], .6, .0006), 2.24, 1.0)
    add(x, tuba(46, .4, 1.0, .2), 2.36, .55)
    return x


def castanet_(r, f=1.0):
    return modes(np.array([640, 1010, 1600]) * f, [.03, .02, .012], [1, .7, .4], .07, .0004)


@fx("topps_revives", TOPPS, "He's back, he's up, and he acts as if that was the half-time show.", 1, -18, 1, 0, 0, prio="high", real=((1.4, 2.6), (300, 2300), (0, 1.8), (.05, 2.2), "a comeback with its own drummer"), note="On frame 1 of Revive. He is up at 0.82 s")
def _(r, i):
    x = np.zeros(secs(2.2))
    for k in range(7): add(x, drum(r, 1.5 + .04 * k), .02 + .10 * k, .25 + .09 * k)
    add(x, squeak(r, [(0, 260), (.35, 820)], .38, .22, 1000), .42, .5); add(x, drum(r, .95), .82, 1.5); add(x, _pop(r, .9), .82, .9)
    add(x, host(r, [(0, "e"), (.18, "a"), (.42, "i")], [(0, 1.3), (.15, 1.7), (.42, 1.9)], .45), .92, 1.0); add(x, cheer(r, 1.1, 8), .95, .6)
    return x
