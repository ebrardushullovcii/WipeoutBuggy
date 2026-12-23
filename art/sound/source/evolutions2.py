"""Six more mini evolutions. All clips run at 24 frames a second. Their places in the mix:

  Gulp             a throat, 150 to 500 Hz, and a squeak that slides down a long neck
  Loose Screws     a thin ring that rolls away, 600 Hz to 1.8 kHz
  Conga Line       hand drums, maracas and a crowd, on the beat of the battle music
  Wall of Sound    a big round doof out of the ground, 80 to 200 Hz, and a hop
  Nest Egg         cracking shells and one strict whistle, 700 Hz to 2 kHz
  Bubble Wrap      soap skin, 300 to 900 Hz, with tiny pops on top"""
from effects import *
from effects import _thunk, _pop, _flap
from band import clap, shaker, tom, tune
from bosses import quake
from evolutions import EVO, lips
from newcomers import small
from racing import creak, people
from weapons import rubber, tuba, whistle
from weapons2 import gurgle, ratchet

BEAT = 60 / 160


# ================================================================ Gulp (inflatable flamingo)

@fx("gulp_swallow", EVO, "Gulp: all you can eat. He swallows a surfer whole, and the lump squeaks down his neck.", 6, -24.5, 3, 220, 6, often=True,
    real=((1.0, 1.7), (200, 1900), (.1, 1.3), (.04, 1.5), "a rubber boot swallowing another rubber boot"), note="On frame 1 of GulpNeck_Swallow, 24 frames a second. The beak shuts on frame 7, the lump arrives in the belly on frame 29", hits=(.25,))
def _(r, i):
    x = np.zeros(secs(1.5))
    f = 2 ** ((i * 3 % 6) / 11 - .22)
    add(x, squeak(r, [(0, 420 * f), (.2, 620 * f)], .22, .3, 1200), .0, .45)
    add(x, modes(np.array([430, 760, 1240]) * f, [.06, .04, .03], [1, .7, .4], .12, .0004), .25, 1.7); add(x, lips(r, 1.3 * f, .10), .25, 1.0)
    add(x, small(r, [(0, .32, ("oui", "aou", "eoa")[i % 3], (1.3, 1.7, 1.1), 1)], 340 * f, top=1500), .27, .75)      # from inside
    for k in range(3): add(x, _flap(r, 1.5, .05), .32 + .09 * k, .35)                                        # the legs
    d = .52
    t = tline(d)
    w = .5 + .5 * np.sin(phase(glide([(0, (9, 6, 12, 16, 8, 11)[i]), (d, (15, 18, 9, 7, 20, 11)[i])], d)))
    add(x, svf(np.tanh(3 * np.sin(phase(glide([(0, (760, 620, 900, 700, 820, 560)[i] * f), (d * .5, (400, 520, 460, 330, 620, 380)[i] * f), (d, 250 * f)], d) * (1 + .05 * w)))), 1100, 1.5)[1] * (.35 + .65 * w) * env([(0, 0), (.05, 1), (d, .7)], d), .64, .42)      # down it goes
    add(x, plop(r, 170 * f, .16, .4), 1.17, 1.7); add(x, rubber(r, 120 * f, .25, .1, .08, .4), 1.18, .9)
    return x


@fx("gulp_burp", EVO, "Gulp: he's full. He swells, he holds it... BUUURP. Five surfers, bubbles, and somebody's flip-flop.", 3, -19, 1, 800, 4, prio="high",
    real=((1.5, 2.6), (90, 1500), (.7, 1.6), (.1, 2.2), "a very satisfied inflatable animal"), note="On frame 1 of Gulp_Burp and GulpNeck_Burp. He lets go on frame 21", hits=(.85,))
def _(r, i):
    x = np.zeros(secs(2.25))
    f = (1, 1.1, .9)[i]
    add(x, squeak(r, [(0, 240 * f), (.7, 520 * f)], .75, .4, 1000), .02, .45); add(x, gurgle(r, .7, 150 * f, 330 * f, 10), .08, .8)
    l = (.78, .66, .92)[i]
    y = say(r, [(0, "@"), (.08, "a"), (l * .7, "o"), (l, "u")], [(0, 82 * f), (.12, 125 * f), (l * .6, 96 * f), (l, 62 * f)], [(0, 0), (.012, 1), (l * .75, .85), (l, 0)], l, .64, .28, trill=.9, trill_hz=24)
    add(x, lp(y, 2100), .835, 2.2); add(x, _thunk(r, .3, 1.0 * f), .84, .9); add(x, whoosh(r, .7, 200, 1100, .2, 1.1, -.8), .84, 1.0)
    for k in range(9): add(x, plop(r, r.uniform(250, 700) * f, .10, 1.9), .98 + .085 * k, .5)                 # green bubbles
    for k in range(4): h = r.uniform(.85, 1.3); add(x, small(r, [(0, .4, "wa" + "oeui"[k], (1.2, 1.8, 1.2), 1)], 340 * h), 1.0 + .06 * k, .35)
    add(x, _flap(r, 1.3, .08), 1.75, .8)                           # the flip-flop
    return x


@fx("gulp_appears", EVO, "Gulp: he ties on his bib and picks up knife and fork.", 2, -24, 1, 1500, 4, real=((.6, 1.4), (400, 3000), (.1, 1.0), (.04, 1.1), "a very hungry wedding guest"), note="On frame 1 of Gulp_Appear, right after evolve")
def _(r, i):
    x = np.zeros(secs(1.25))
    f = (1, 1.08)[i]
    add(x, _flap(r, 1.1, .08), .08, .9); add(x, squeak(r, [(0, 420 * f), (.2, 640 * f)], .21, .3, 1200), .12, .5)
    for k, at in enumerate((.48, .62, .74)): add(x, modes(np.array([1850, 2900, 4100]) * f * (1, 1.12, 1)[k], [.16, .10, .06], [1, .6, .3], .25, .0001), at, .9)      # cling, cling, cling
    return x


# ================================================================ Loose Screws (saw wheels)

@fx("loose_let_go", EVO, "Loose Screws: a very dizzy saw fish lets go of the wheel.", 5, -26.5, 2, 200, 7, often=True, real=((.5, 1.1), (400, 2300), (.05, .8), (.03, .9), "a carousel horse that has had enough"), note="On frame 1 of Round_LetGo, 24 frames a second, then loose_roll_loop")
def _(r, i):
    x = np.zeros(secs(.9))
    f = 2 ** ((i * 2 % 5) / 9 - .2)
    add(x, squeak(r, [(0, 1300 * f), (.06, 900 * f)], .07, .2, 1900), .03, .5); add(x, _pop(r, 1.3 * f), .20, 1.0); add(x, modes(np.array([1400, 2250]) * f, [.05, .03], [1, .5], .1, .0002), .20, .7)      # the screw
    add(x, small(r, [(0, .46, "uoau", (1.0, 1.5, 1.2, 1.5), 1)], 300 * f, 1.35, .5, 2300), .22, .8)
    add(x, rubber(r, 230 * f, .15, .1, .05, .3), .72, .8); add(x, modes(np.array([720, 1980]) * f, [.12, .06], [1, .3], .16, .0006), .72, .8)
    return x


@fx("loose_roll_loop", EVO, "Loose Screws: a round saw with a face rolls through the crowd.", 1, -29.5, 2, loop=True, often=True, note="In 3D on a rolling blade, for the two closest. Two turns per 1.08 s at 13 m/s, like Round_Roll. For the hits use saw_hit")
def _(r, i):
    d = 13 / 24 * 6
    t = tline(d)
    w = .5 + .5 * np.sin(TAU * 6 * t / d)
    f = round(740 * d) / d
    x = .5 * np.sin(TAU * f * t + 1.3 * np.sin(TAU * 6 * t / d)) * (.4 + .6 * w) + .25 * np.sin(TAU * 2.76 * f * t - TAU * (2.76 * f * d % 1) * t / d + 2 * np.sin(TAU * 6 * t / d)) * w ** 2
    x += .9 * loop_of(lambda s: svf(pink(r, secs(s), -.5), 900, 2)[1], d, .3) * (.5 + .5 * w)
    for k in range(6): add_wrapped(x, lp(say(r, [(0, "u"), (.12, "o"), (.24, "u")], [(0, 300), (.12, 430), (.24, 280)], [(0, 0), (.03, 1), (.24, 0)], .24, 1.35, .12, trill=.5, trill_hz=9), 1900), 13 / 24 * k + .1, .45)      # wuo, wuo
    return x


@fx("loose_turn", EVO, "Loose Screws: he leans into the corner like a coin, and rolls back.", 4, -27.5, 2, 250, 7, real=((.7, 1.4), (400, 2500), (.05, 1.0), (.03, 1.2), "a coin on a bar"), note="On frame 1 of Round_Turn")
def _(r, i):
    x = np.zeros(secs(1.15))
    f = (1, 1.12, .9, 1.06)[i]
    at, gap = .02, .16
    for k in range(9): add(x, modes(np.array([740, 1330, 2100]) * f * 1.03 ** k, [.06, .04, .02], [1, .6, .3], .1, .0004), at, .8 * (.6 + .05 * k)); at += gap; gap = max(.06, gap * .85)
    add(x, small(r, [(0, .5, "oau", (1.0, 1.6, 1.1), 1)], 300 * f, 1.35, .3, 2300), .30, .5)
    return x


@fx("loose_clip_on", EVO, "Loose Screws: he clips back onto the wheel. Clonk, clink.", 5, -26, 2, 200, 7, often=True, real=((.5, 1.1), (350, 2700), (.1, .7), (.03, .9), "a hubcap that found its way home"), note="On frame 1 of Round_ClipOn, 24 frames a second")
def _(r, i):
    x = np.zeros(secs(.95))
    f = 2 ** ((i * 2 % 5) / 9 - .2)
    add(x, rubber(r, 210 * f, .15, .1, .05, .3), .02, .6); add(x, whoosh(r, .3, 400 * f, 1300 * f, .6, 1.4, -.7), .08, .5)
    for at, v in ((.40, 1), (.60, .5)): add(x, modes(np.array([430, 790, 1420, 2200]) * f, [.10, .08, .05, .03], [1, .8, .5, .3], .18, .0005), at, 1.5 * v); add(x, _thunk(r, .15, 1.8 * f), at, .7 * v)
    add(x, ratchet(r, .10, 4, 1700 * f), .66, .7)                  # and the screw goes back in, nearly
    return x


# ================================================================ Conga Line (disco ball)

@fx("conga_loop", EVO, "Conga Line: the whole beach dances after you. One, two, three, KICK.", 1, -23.5, 1, loop=True, prio="high",
    note="6 s, four bars of the battle music: start it on a bar and play all conga clips at 1.333 speed, then every kick is on the KICK. In 3D on the car. Turn the music's tune layer down by 4 dB meanwhile")
def _(r, i):
    d = 16 * BEAT
    x = np.zeros(secs(d))
    s = BEAT / 2
    for k in range(32):                                            # two hand drums and a pair of platform shoes
        p = "o.oOo.oP"[k % 8]
        if p in "oOP": add_wrapped(x, tom((7, 12, 14)[" oOP".index(p) - 1], k, .55 if p == "o" else .85), k * s, .75)
    for k in range(64): add_wrapped(x, shaker(k, .8 if k % 4 == 2 else .45), k * s / 2, 1.0)                   # maracas
    for bar in range(4):
        for q in range(3): add_wrapped(x, modes([1050, 1750], [.03, .02], [1, .5], .06, .0002), (4 * bar + q) * BEAT, .55)      # sticks: one, two, three
        at = (4 * bar + 3) * BEAT
        add_wrapped(x, lp(clap(bar, 1, 9), 3600), at, .9); add_wrapped(x, _thunk(r, .25, 1.2), at, 1.0)
        y = people(r, .5, 12, lambda q: q.uniform(0, .025), .75, 1.2)
        add_wrapped(x, y, at, .65)                                 # HEY!
        root = (40, 43, 45, 47)[bar]
        for q, u in ((0, 0), (1.5, 7), (2, 12)): add_wrapped(x, tuba(root + u - (12 if u == 12 else 0), .22, .8, .3), (4 * bar + q) * BEAT, .40)
    for e in tune("b4 . b4 b4 d5 . b4 . | g4 . g4 g4 b4 . g4 . | a4 . a4 c5 e5 . c5 . | b4 . a4 f#4 e4 . . ."):
        for m in (0, 7 if e["n"] < 72 else 5): add_wrapped(x, marimba(e["n"] + m, .35), e["b"] * BEAT, .42)
    return x


@fx("conga_arrives", EVO, "Conga Line: the bandleader drops in, lands on his drum and shakes his feathers.", 2, -20.5, 1, 1500, 3, prio="high", real=((1.2, 2.3), (250, 2700), (.3, 1.5), (.05, 2.0), "a carnival in one person"), note="On frame 1 of Bandleader_Arrive. Then conga_loop on the next bar")
def _(r, i):
    x = np.zeros(secs(1.95))
    f = (1, 1.08)[i]
    add(x, whistle([(0, 1300 * f), (.5, 520 * f)], .5, .06, .01, r) * env([(0, .2), (.5, 1)], .5), 0, .35)
    add(x, tom(5, i, 1), .50, 1.5); add(x, _thunk(r, .25, 1.3 * f), .50, .9)
    for k in range(10): add(x, shaker(k, .5 + .05 * k), .66 + .055 * k, 1.3)
    add(x, _flap(r, 1.2, .14), .72, .7); add(x, tom(9, 3, .8), 1.20, 1.0); add(x, tom(14, 4, 1), 1.34, 1.1); add(x, small(r, [(0, .3, "ae", (1.2, 1.7, 1.4), 1)], 240 * f, 1.1), 1.36, .8)
    return x


@fx("conga_ends", EVO, "Conga Line: the music stops. Everybody bumps into the one in front.", 3, -23, 1, 1500, 4, real=((.8, 1.8), (250, 2300), (0, .9), (.04, 1.5), "a queue that stopped too suddenly"), note="When a line ends, after 10 s at the latest. They are dizzy for one more second")
def _(r, i):
    x = np.zeros(secs(1.5))
    for k in range(7): add(x, rubber(r, 190 * 1.09 ** k, .15, .1, .05, .3), .02 + .075 * k * r.uniform(.8, 1.2), .9 * .94 ** k); add(x, small(r, [(0, .11, "@" + "uoae"[k % 4], (1.2, 1.0), 1)], 300 * r.uniform(.8, 1.3)), .03 + .075 * k, .45)
    for k in range(5): add(x, shaker(k, .7 - .1 * k), .62 + .11 * k * (1 + .12 * k), 1.0)
    return x


# ================================================================ Wall of Sound (loud speakers)

@fx("wall_rises", EVO, "Wall of Sound: a tower of old speakers shoots out of the ground.", 4, -21.5, 2, 150, 5, prio="high", real=((.9, 1.7), (100, 1500), (0, .6), (.05, 1.4), "a lift with no roof"), note="On frame 1 of Tower_A_Rise or _B_Rise, 24 frames a second. Up to four at once: start them 0.1 s apart")
def _(r, i):
    x = np.zeros(secs(1.35))
    f = (1, 1.18, .84, 1.09)[i]
    add(x, quake(r, .7, 1.05 * f), 0, (1.3, 1.0, 1.6, 1.15)[i]); add(x, crunch(r, .4, env([(0, 1700), (.4, 200)], .4), 250, 1700), .02, .9)
    add(x, whoosh(r, .4, 200 * f, 900 * f, .7, 1.2, -.9), .02, .9)
    for k, at in enumerate(((.36, .52, .66), (.32, .44, .58), (.40, .60, .76), (.36, .48, .72))[i]): add(x, modes(np.array([170, 320, 560]) * f * (1, 1.1, .95)[k], [.08, .05, .03], [1, .6, .3], .14, .0015), at, 1.3 * .7 ** k); add(x, creak(r, .14, [(0, 50), (.14, 70)], (330, 720, 1400)), at + .02, .35)      # it wobbles
    t = tline(.5); add(x, (np.sin(TAU * 98 * t) + .5 * np.sin(TAU * 196 * t) + .3 * np.sin(TAU * 294 * t)) * env([(0, 0), (.04, 1), (.5, 0)], .5), .78, .22)      # hmmm: it isn't plugged in
    return x


@fx("wall_beat", EVO, "Wall of Sound: DOOF. Everybody nearby hops.", 4, -23, 2, 120, 0, often=True, real=((.3, .9), (80, 700), (0, .06), (.05, .7), "a festival you can hear two villages away"), note="On frames 1 and 25 of Tower_Beat. Play the clip at 1.333 speed, then a hit falls on every second beat of the battle music. One sound for all towers, on the closest one. Tuned: no random pitch")
def _(r, i):
    d = .62
    t = tline(d)
    f = float(hz((40, 43, 45, 47)[i]))
    x = 1.3 * np.sin(phase(f * (1 + 1.5 * np.exp(-t / .03)))) * np.exp(-t / .13) + .7 * np.sin(phase(2 * f * (1 + .8 * np.exp(-t / .025)))) * np.exp(-t / .09)
    x += 1.0 * lp(white(r, len(t)), 700) * np.exp(-t / .02)
    add(x, lp(white(r, secs(.1)), 1500) * np.exp(-tline(.1) / .012), 0, .6); add(x, modes([310, 610], [.05, .03], [1, .5], .1, .001), .03, .35)      # the cabinet rattles
    return x


@fx("wall_hop", EVO, "Wall of Sound: a surfer is thrown up by the bass, and starts to like it.", 7, -28, 2, 200, 8, often=True, real=((.12, .9), (350, 2100), (.01, .6), (.02, .8), "a trampoline with a stranger on it"), note="On frame 3 of Surfer_BeatHop, for a few of them")
def _(r, i):
    f = 2 ** ((i * 3 % 7) / 8 - .4)
    return small(r, ([(0, .4, "wi", (1.0, 1.7, 1.4), 1)], [(0, .24, "@o", (1.3, 1.5, 1.1), 1)], [(0, .45, "uoa", (1.0, 1.7, 1.2), 1)], [(0, .16, "@a", (1.3, 1.5), 1), (.2, .2, "@a", (1.4, 1.2), .8)], [(0, .5, "wou", (1.0, 1.6, 1.0), 1)], [(0, .35, "yea", (1.2, 1.7, 1.3), 1)], [(0, .18, "@u", (1.4, 1.1), 1)])[i], 330 * f)


@fx("wall_sinks", EVO, "Wall of Sound: the towers go back down. The mole takes his plug.", 3, -25, 2, 200, 5, real=((.7, 1.4), (120, 1500), (0, .6), (.04, 1.2), "a lift with no floor"), note="On frame 1 of Tower_Sink")
def _(r, i):
    x = np.zeros(secs(1.15))
    f = (1, 1.1, .92)[i]
    t = tline(.55); add(x, np.tanh(2 * np.sin(phase(glide([(0, 220 * f), (.55, 50)], .55)))) * env([(0, .8), (.55, 0)], .55), 0, .35)
    add(x, crunch(r, .6, env([(0, 300), (.3, 1100), (.6, 100)], .6), 250, 1500), .05, .8); add(x, _thunk(r, .3, 1.1 * f), .62, 1.1)
    add(x, squeak(r, [(0, 700 * f), (.05, 900 * f), (.12, 650 * f)], .13, .2, 1500), .80, .45)               # eek
    return x


# ================================================================ Nest Egg (rubber duck army)

@fx("egg_drops", EVO, "Nest Egg: an egg comes down on a fried egg, digs in, and puts its helmet on.", 5, -25, 2, 200, 6, often=True, real=((1.3, 2.0), (300, 2300), (.02, 1.6), (.03, 1.8), "a paratrooper who is also breakfast"), note="On frame 1 of Egg_Drop, 24 frames a second, right after duck_boom. The parachute opens on frame 8, it lands on frame 31", hits=(1.25,))
def _(r, i):
    x = np.zeros(secs(1.75))
    f = 2 ** ((i * 2 % 5) / 10 - .2)
    add(x, whistle([(0, 600 * f), (.28, 1400 * f)], .28, .05, .01, r) * env([(0, 0), (.05, 1), (.28, .5)], .28), 0, .35); add(x, _flap(r, .8, .13), .29, 1.1)
    add(x, whistle([(0, 1250 * f), (.85, 620 * f)], .85, .05, .015, r) * env([(0, 0), (.1, .7), (.85, .5)], .85), .38, .28)
    add(x, _thunk(r, .2, 1.8 * f), 1.25, 1.4); add(x, modes(np.array([620, 1130, 1800]) * f, [.05, .035, .02], [1, .6, .3], .1, .0005), 1.25, 1.2)
    for k in range(3): add(x, bp(white(r, secs(.09)), 350, 1700, 1) * np.exp(-tline(.09) / .018), 1.33 + .06 * k, .8)      # sandbags
    add(x, modes(np.array([980, 1620, 2500]) * f, [.05, .03, .02], [1, .6, .3], .08, .0002), 1.55, .6)       # the helmet
    return x


@fx("egg_hatches", EVO, "Nest Egg: crack. The lid flies off, and there stands a recruit in half a shell.", 6, -24, 3, 150, 6, often=True, real=((1.0, 1.8), (500, 2900), (.02, 1.4), (.03, 1.5), "breakfast, saluting"), note="On frame 1 of Egg_Hatch, the lid flies on frame 12, the helmet lands on his head on frame 27. Then duck_march_loop at pitch 1.3, and duck_boom", hits=(.46,))
def _(r, i):
    x = np.zeros(secs(1.5))
    f = 2 ** ((i * 3 % 6) / 11 - .22)
    for k, at in enumerate((.02, .16, .30)): add(x, modes(np.array([1250, 2050, 3000]) * f * r.uniform(.8, 1.25), [.022, .015, .010], [1, .6, .3], .06, .0001), at, .8 + .15 * k); add(x, crunch(r, .05, env([(0, 1500), (.05, 300)], .05), 900, 2700), at, .4)
    add(x, _pop(r, 1.2 * f), .46, 1.7); add(x, shards(r, .3, 8, 1500, 3600, .03, .05), .46, .5)
    p = (.62, .58, .66, .60, .70, .64)[i]; add(x, squeak(r, [(0, 700 * f), (.05, 1000 * f), (.12, 780 * f)], .13, .10, 1500), p, .8)
    if i != 3: add(x, squeak(r, [(0, 780 * f), (.05, 1150 * f), (.15, 860 * f)], .16, .10, 1500), p + (.18, .14, .22, 0, .16, .12)[i], .9)      # peep! PEEP!
    add(x, modes(np.array([980, 1620, 2500]) * f, [.06, .04, .02], [1, .6, .3], .1, .0002), 1.08, 1.2); add(x, _thunk(r, .1, 2.4 * f), 1.08, .4)
    return x


@fx("egg_sergeant", EVO, "Nest Egg: the mother of them all blows her whistle, and there is a new egg.", 4, -26.5, 1, 800, 5, real=((.7, 1.4), (600, 3300), (.02, .8), (.03, 1.2), "a drill sergeant on a nest"), note="On frame 1 of Brood_Drill, whenever the machine drops ducks")
def _(r, i):
    x = np.zeros(secs(1.15))
    f = (1, 1.07, .95, 1.03)[i]
    d = (.36, .20, .44, .28)[i]
    t = tline(d)
    y = np.sin(phase(2150 * f * (1 + .035 * np.sin(phase(np.full(len(t), 34.0)))))) * (.6 + .4 * np.sin(phase(np.full(len(t), 34.0)))) + .15 * bp(white(r, len(t)), 1800, 3300)
    add(x, y * env([(0, 0), (.015, 1), (d - .02, .9), (d, 0)], d), 0, .55)
    if i % 2: add(x, y[:secs(.16)] * env([(0, 0), (.015, 1), (.14, .9), (.16, 0)], .16), .26, .55)
    add(x, squeak(r, [(0, 520 * f), (.05, 700 * f), (.2, 480 * f)], .21, .15, 1200), .52, .8); add(x, plop(r, 330 * f, .10, 1.4), .80, .9)
    return x


# ================================================================ Bubble Wrap (bubble blower)

def film(r, f=1.0, d=.34):
    """A very big soap skin that gives, and gives back."""
    t = tline(d)
    p = f * (190 + 130 * np.sin(np.pi * np.clip(t / d, 0, 1)) + 18 * np.sin(TAU * 13 * t))
    return (np.sin(phase(p)) + .35 * np.sin(phase(2.02 * p))) * np.sin(np.pi * t / d) ** .6


@fx("wrap_grows", EVO, "Bubble Wrap: a bubble swells up around your car. Fragile. Driver inside.", 2, -21.5, 1, 1500, 3, prio="high", real=((.9, 1.8), (150, 2100), (.2, 1.2), (.05, 1.5), "a bubble with a car in it"), note="On frame 1 of Wrap_Grow, 24 frames a second")
def _(r, i):
    x = np.zeros(secs(1.5))
    f = (1, 1.08)[i]
    add(x, gurgle(r, .7, 190 * f, 420 * f, 11), 0, .8)
    t = tline(.85); add(x, np.sin(phase(glide([(0, 90 * f), (.8, 330 * f), (.85, 300 * f)], .85) * (1 + .03 * np.sin(TAU * 9 * t)))) * env([(0, 0), (.3, .7), (.8, 1), (.85, 0)], .85), .05, .7)
    add(x, film(r, f, .4), .82, .9); add(x, tuba(43, .3, .8, .2), .05, .4)
    for k in range(9): add(x, _pop(r, r.uniform(1.6, 2.5)), .35 + .055 * k, .35)
    for k, m in enumerate((79, 83, 86)): add(x, vibes(m, .7), .92 + .05 * k, .4)
    return x


@fx("wrap_hit", EVO, "Bubble Wrap: a surfer bounces off. A few of the little bubbles pop, and he enjoyed that.", 8, -24, 2, 150, 7, often=True, prio="high", real=((.6, 1.2), (180, 2100), (.02, .5), (.04, 1.0), "a face against a bouncy castle"), note="On frame 1 of Wrap_Hit, he is thrown back from frame 8. It replaces car_hit, because it doesn't hurt")
def _(r, i):
    x = np.zeros(secs(1.0))
    f = 2 ** ((i * 3 % 8) / 12 - .3)
    add(x, film(r, f, .30), 0, 1.0); add(x, bp(white(r, secs(.06)), 300, 1700, 1) * np.exp(-tline(.06) / .01), 0, .9); add(x, plop(r, 210 * f, .12, .6), 0, .9)
    for k in range(3 + i % 3): add(x, _pop(r, r.uniform(1.8, 2.6)), .05 + .045 * k * r.uniform(.7, 1.4), .75)      # plip, plip, plip
    add(x, boing(r, 170 * f, .4, 11, .45), .29, .8); add(x, small(r, [(0, .26, "@" + "uoia"[i % 4], (1.2, 1.7, 1.3), 1)], 330 * f), .30, .5)
    return x


@fx("wrap_bursts", EVO, "Bubble Wrap: one last deep breath, and BANG. Everybody close by floats off in a bubble of their own.", 3, -19, 1, 1500, 4, prio="high", real=((.9, 2.0), (200, 2500), (.1, .5), (.05, 1.7), "the last bubble on the sheet"), note="On frame 1 of Wrap_Burst, it goes off on frame 5", hits=(.17,))
def _(r, i):
    x = np.zeros(secs(1.75))
    f = (1, 1.1, .92)[i]
    add(x, film(r, 1.2 * f, .17), 0, .5)
    add(x, _pop(r, .4 * f), .17, 2.4); add(x, _thunk(r, .35, 1.1 * f), .17, 1.1); add(x, bp(white(r, secs(.25)), 350, 3000, 1) * np.exp(-tline(.25) / .03), .17, 1.6); add(x, splash(r, 1.5, .8, .95), .18, .6)
    for k in range(18): add(x, _pop(r, r.uniform(1.5, 2.7)), .26 + .035 * k * r.uniform(.7, 1.3), .55 * .95 ** k)      # all the little ones
    for k in range(4): h = r.uniform(.85, 1.3); add(x, small(r, [(0, .5, "ou", (1.1, 1.6, 1.4), 1)], 330 * h), .50 + .09 * k, .32)
    add(x, _flap(r, 1.3, .12), 1.15, .4)                           # the label sails down: please do not pop
    return x
