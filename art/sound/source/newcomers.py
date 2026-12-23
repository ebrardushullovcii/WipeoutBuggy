"""The four new enemies: a rubber surfer, a leader with his chest, a chain, and the tough ones. Times come from art/new-enemies/README.md, 30 frames a second."""
from effects import *
from effects import _thunk, _pop, _flap
from band import clap, tune
from cars import rattle
from racing import people
from weapons import rubber, tuba, whistle
from weapons2 import ratchet

E = "Enemies"
BEAT = 60 / 160


def ring(r, f=1.0, d=.17):
    """One of his many swim rings."""
    return squeak(r, [(0, 430 * f), (d * .4, 640 * f), (d, 480 * f)], d, .28, 1250)


def raspberry(r, d, points, wob=.06):
    """Air leaves a balloon that nobody tied."""
    t = tline(d)
    p = glide(points, d) * (1 + wob * np.sin(TAU * 11 * t) + .03 * np.sin(TAU * 4.3 * t))
    q = phase(p)
    return svf(np.tanh(4 * np.sin(q)) * (.6 + .4 * np.sin(phase(np.full(len(t), 33.0)))), p * 3.0, 2)[1] + .25 * bp(white(r, len(t)), 900, 2900)


def small(r, syllables, f, size=1.28, trill=0.0, top=3800):
    """(start, length, vowels, heights, loudness) for one surfer."""
    x = np.zeros(secs(max(s[0] + s[1] for s in syllables) + .06))
    for at, l, v, h, a in syllables:
        n = len(v)
        add(x, say(r, [(l * k / max(n - 1, 1), c) for k, c in enumerate(v)] if n > 1 else [(0, v), (l, v)], [(l * k / (len(h) - 1), f * q) for k, q in enumerate(h)], [(0, 0), (min(.03, l * .2), 1), (l * .75, .85), (l, 0)], l, size, .18, .014, trill=trill, trill_hz=9), at, a)
    return lp(x, top)


# ================================================================ the rubber surfer

@fx("rubber_boing", E, "Rubber surfer: a small hit. It does nothing at all, and everybody can hear it.", 9, -26, 3, 80, 8, often=True,
    real=((.2, .7), (180, 1700), (0, .1), (.03, .5), "a beach ball against a stack of swim rings"), note="On frame 1 of Rubber_Boing_A or _B, instead of surfer_bonk. So you hear that you need something stronger")
def _(r, i):
    x = np.zeros(secs(.6))
    f = 2 ** ((i * 4 % 9) / 9 - .4)
    add(x, rubber(r, 165 * f, .4, .12, .12, .5), 0, 1.4); add(x, boing(r, 210 * f, .4, 13, .45), .01, .6)
    for k in range(3): add(x, ring(r, f * 1.12 ** k, .09), .05 + .07 * k, .35 * .75 ** k)
    return x


@fx("rubber_pop", E, "Rubber surfer: a strong hit. The plug pops, he gets thin, and plugs himself again.", 4, -23.5, 2, 300, 6,
    real=((1.2, 1.9), (250, 2300), (.05, .9), (.04, 1.6), "a balloon with second thoughts"), note="On frame 1 of Rubber_Pop. The plug pops on frame 4, he is tight again on frame 45", hits=(.1,))
def _(r, i):
    x = np.zeros(secs(1.75))
    f = (1, 1.14, .9, 1.06)[i]
    add(x, rubber(r, 130 * f, .3, .1, .1, .4), 0, .8); add(x, _pop(r, .8 * f), .10, 2.2)
    add(x, raspberry(r, 1.2, [(0, 330 * f), (.5, 270 * f), (.9, 190 * f), (1.2, 150 * f)]) * env([(0, 1), (.9, .5), (1.2, .1)], 1.2), .13, .60)
    add(x, small(r, [(0, .5, "ou", (1.2, 1.6, 1.0), 1)], 330 * f), .25, .45)
    add(x, plop(r, 300 * f, .09, .6), 1.47, 1.3); add(x, ring(r, f), 1.50, .5)
    return x


@fx("rubber_pump", E, "Rubber surfer: three strokes with the air pump. He always leaks a bit.", 3, -29.5, 1, 1500, 6, real=((1.2, 1.9), (300, 2300), (0, 1.4), (.03, 1.6), "a man and his air bed"), note="On frame 1 of Rubber_Pump, three strokes in 1.6 s")
def _(r, i):
    x = np.zeros(secs(1.6))
    f = (1, 1.12, .9)[i]
    for k in range(3):
        add(x, svf(pink(r, secs(.26), -.4), glide([(0, 500 * f), (.26, 1700 * f)], .26), 2.4)[1] * np.sin(np.pi * tline(.26) / .26), .04 + .53 * k, 1.0)
        add(x, squeak(r, [(0, 640 * f), (.12, 430 * f)], .13, .3, 1200), .33 + .53 * k, .35); add(x, ring(r, f * 1.1 ** k, .1), .26 + .53 * k, .3)
    return x


@fx("rubber_deflate", E, "Rubber surfer: somebody pulled the plug for good. He flies off like a balloon, and lies flat.", 5, -22, 2, 250, 6, prio="high",
    real=((1.6, 2.5), (250, 2300), (.1, 1.4), (.05, 2.2), "a balloon at a birthday party"), note="On frame 1 of Rubber_Deflate. He takes off on frame 9 and lies flat from frame 53", hits=(.27,))
def _(r, i):
    x = np.zeros(secs(2.15))
    f = 2 ** ((i * 2 % 5) / 9 - .2)
    add(x, squeak(r, [(0, 300 * f), (.26, 720 * f)], .27, .35, 1100), 0, .5); add(x, _pop(r, .7 * f), .27, 2.0)
    d = 1.42
    add(x, raspberry(r, d, [(0, 240 * f), (.2, 420 * f), (.42, 260 * f), (.65, 500 * f), (.9, 290 * f), (1.1, 560 * f), (d, 210 * f)], .09) * env([(0, 1), (1.1, .8), (d, .15)], d), .28, .62)
    add(x, small(r, [(0, 1.1, "ouao", (1.1, 1.8, 1.2, 1.9, 1.0), 1)], 330 * f), .36, .40)
    add(x, bp(white(r, secs(.12)), 250, 1400, 1) * np.exp(-tline(.12) / .02), 1.73, 1.3); add(x, rubber(r, 110 * f, .2, .05, .06, .2), 1.73, .8); add(x, raspberry(r, .12, [(0, 170 * f), (.12, 120 * f)]), 1.92, .35)      # prt
    return x


# ================================================================ the leader and his chest

@fx("leader_loop", E, "The leader: a general in a newspaper hat hums his own march. On his back the loot rattles.", 1, -28.5, 1, loop=True, prio="high", note="In 3D on the closest leader, up to 90 m, so you can find him by ear. 6 s, four bars of the battle music. His steps fit if Leader_March plays at 0.8 speed, otherwise nobody will count")
def _(r, i):
    d = 16 * BEAT
    x = np.zeros(secs(d))
    for e in tune("g4 g4 b4 g4 d4 - g4 - | b4 b4 d5 b4 g4 - - - | a4 g4 f#4 a4 d4 - f#4 - | g4 b4 a4 f#4 g4 - . ."):      # our own march, through his nose
        l = e["len"] * BEAT * .9
        t = tline(l)
        f = float(hz(e["n"])) * (1 + .012 * np.sin(TAU * 6 * t))
        add_wrapped(x, bp(np.tanh(5 * np.sin(phase(f))), 500, 2600) * np.clip(t / .01, 0, 1) * np.clip((l - t) / .02, 0, 1), e["b"] * BEAT, .30)
    for k in range(16):
        add_wrapped(x, _thunk(r, .15, (1.5, 1.7)[k % 2]), k * BEAT, .45)
        add_wrapped(x, modes(np.array([1, 1.5, 2.3]) * r.uniform(1700, 2700), [.06, .04, .03], [1, .5, .3], .1, .0002), k * BEAT + .05 + r.uniform(0, .08), .40)      # coins
        if k % 4 == 2: add_wrapped(x, modes([310, 620, 1100], [.05, .035, .02], [1, .6, .3], .1, .001), k * BEAT + .02, .5)      # the lid
    return x


@fx("leader_command", E, "The leader: there! There! And THERE! Nobody listens.", 5, -24, 1, 3000, 5, real=((1.1, 1.9), (350, 2300), (.1, 1.4), (.03, 1.6), "a sergeant who is one metre tall"), note="On frame 1 of Leader_Command, he points on frames 14, 24 and 34", hits=(.43,))
def _(r, i):
    x = np.zeros(secs(1.65))
    f = (225, 250, 205, 240, 215)[i]
    if i % 2 == 0: add(x, whistle([(0, 1900), (.05, 2150), (.3, 2100)], .3, .10, .02, r) * env([(0, 0), (.02, 1), (.26, .9), (.3, 0)], .3), .02, .35)
    else: add(x, _flap(r, 1.3, .08), .10, .5)
    for k, at in enumerate((.43, .77, 1.10)):
        v = ("a", "e", "o", "u", "i")[(k + i) % 5]
        add(x, small(r, [(0, (.17, .17, .34)[k], "@" + v, (1.1 * 1.13 ** k, 1.45 * 1.13 ** k, 1.0 * 1.13 ** k), 1)], f, 1.12), at - .03, (1.1, .8, 1.0)[k])
        add(x, _flap(r, 1.5, .05), at - .03, .4)                   # a foam finger
    return x


@fx("leader_beaten", E, "The leader is beaten: his own chest pushes itself off, and he lands on his face.", 4, -21.5, 1, 600, 5, prio="high", real=((.9, 1.7), (180, 1900), (.1, .8), (.04, 1.4), "a general and a banana peel"), note="On frame 1 of Leader_Beaten. The chest leaves on frame 6, he hits the ground on frame 21. Start leader_chest at the same time as Chest_Free", hits=(.67,))
def _(r, i):
    x = np.zeros(secs(1.35))
    f = (1, 1.12, .9, 1.05)[i]
    add(x, small(r, [(0, .13, "@u", (1.5, 1.1), 1)], 235 * f, 1.12), .01, .8); add(x, rubber(r, 170 * f, .15, .1, .05, .3), 0, .6)
    add(x, boing(r, 150 * f, .4, 12, .4), .17, .7); add(x, _thunk(r, .2, 1.6 * f), .17, .8)
    add(x, small(r, [(0, .42, "@ao", (1.2, 1.7, 1.2), 1)], 235 * f, 1.12), .21, .7)
    add(x, _thunk(r, .35, 1.15 * f), .67, 1.7); add(x, bp(white(r, secs(.1)), 300, 1700, 1) * np.exp(-tline(.1) / .015), .67, 1.4)
    add(x, small(r, [(0, .2, "mm", (1.0, .8), 1)], 215 * f, 1.12, top=1200), .86, .7); add(x, bp(np.abs(wobble(r, secs(.2), 40)) * white(r, secs(.2)), 800, 3000), .95, .35)      # the hat
    return x


@fx("leader_chest", E, "The leader's chest is free! One somersault, a laugh, and on go the sunglasses.", 2, -19.5, 1, 1000, 3, prio="high", real=((1.7, 2.7), (350, 2500), (.6, 1.9), (.05, 2.3), "a treasure chest on its first day of holiday"), note="On frame 1 of Chest_Free, it lands on frame 25. Then it is the normal loot chest", hits=(.8,))
def _(r, i):
    x = np.zeros(secs(2.4))
    f = (1, 1.1)[i]
    add(x, whoosh(r, .6, 350, 1500, .45, 1.3, -.7), .05, .8)
    for k in range(4): add(x, modes(np.array([1, 1.5, 2.3]) * r.uniform(1600, 2500), [.09, .06, .03], [1, .5, .3], .14, .0002), .15 + .14 * k, .35)
    add(x, _thunk(r, .3, 1.4 * f), .80, 1.4); add(x, modes(np.array([270, 510, 890]) * f, [.09, .06, .04], [1, .7, .4], .18, .001), .80, 1.4); add(x, rattle(r, .4, 12, lambda k: modes([r.uniform(1700, 3000)], [.05], [1], .08, .0002)), .81, .6)
    for k in range(4): add(x, lp(say(r, [(0, "@"), (.09, "a")], [(0, 165 * f), (.04, 230 * f), (.1, 160 * f)], [(0, 0), (.012, 1), (.1, 0)], .1, .92, .3), 2600), 1.12 + .135 * k, .85); add(x, modes([310 * f, 640 * f], [.04, .03], [1, .5], .07, .001), 1.12 + .135 * k, .5)      # ha ha ha, with the lid
    add(x, click(r, 1700), 1.78, .7)                               # shades
    for k, m in enumerate((79, 83, 86)): add(x, vibes(m, .8), 1.80 + .06 * k, .5)
    return x


# ================================================================ the chain

@fx("chain_link", E, "The chain: everybody grabs a hand. Click, click, click.", 4, -23.5, 1, 600, 5, prio="high", real=((.5, 1.2), (350, 2500), (.1, .7), (.03, .9), "a folk dance group that has found you"), note="On frame 1 of Chain_Link, the hands meet on frame 8", hits=(.235,))
def _(r, i):
    x = np.zeros(secs(.95))
    f = (1, 1.1, .92, 1.05)[i]
    for k in range(5): add(x, _thunk(r, .1, 1.9 * f), .012 + .042 * k, .30)      # they come running
    for k in range(6): add(x, lp(clap(k + 7 * i, 1, 1), 3200), .235 + .030 * k, 1.0 * .92 ** k)
    add(x, people(r, .6, 7, lambda q: q.uniform(0, .10)), .30, .55); add(x, _thunk(r, .2, 1.4 * f), .235, .6)
    return x


@fx("chain_cancan_loop", E, "The chain: they have closed in, so there is time for a dance. The boards on their backs kick along.", 1, -26, 1, loop=True, prio="high", note="In 3D on the closest one, while they play Chain_Kick or Chain_Sway. 6 s, four bars of the battle music: play the clips at 1.067 speed and every kick is on the beat")
def _(r, i):
    d = 16 * BEAT
    x = np.zeros(secs(d))
    for e in tune("e5 . b4 b4 g4 . b4 . | e5 . b4 b4 a4 . g4 . | a4 . c5 c5 e5 . d5 c5 | b4 . d#5 f#5 e5! - . ."):      # our own, and nobody can stop their legs
        l = max(e["len"] * BEAT * .75, .1)
        for k, det in enumerate((1, 1.012, .5)):
            q = float(hz(e["n"])) * det
            add_wrapped(x, lp(say(r, [(0, "@"), (.03, "a"), (l, "a")], [(0, q * .94), (.03, q), (l, q)], [(0, 0), (.015, 1), (l * .8, .8), (l, 0)], l, (1.3, 1.4, 1.1)[k], .16), 3400), e["b"] * BEAT + .006 * k, .30)
    for k in range(16):
        if k % 2 == 0: add_wrapped(x, tuba((40, 40, 45, 47)[k // 4], .16, .8, .2), k * BEAT, .5)
        else: add_wrapped(x, modes([520, 910, 1500], [.035, .025, .015], [1, .6, .3], .07, .0005), k * BEAT, .75); add_wrapped(x, modes([560, 980], [.03, .02], [1, .5], .06, .0005), k * BEAT + .03, .5)      # nine boards go clack
    return x


@fx("chain_weak", E, "The chain: the weakest link really needs the toilet. Drive through there!", 6, -25, 1, 1800, 5, prio="high", real=((.4, 1.4), (350, 2300), (0, 1.0), (.03, 1.1), "somebody in a very long queue"), note="In 3D exactly on him, about every 3 s while the ring is closed. It's how you find the weak spot by ear")
def _(r, i):
    f = (400, 440, 375, 420, 460, 390)[i]
    return small(r, ([(0, .5, "mu", (1.0, 1.4, 1.1), 1), (.56, .16, "mi", (1.3, 1.5), .8)], [(.13 * k, .10, "ui"[k % 2], (1.3, 1.5, 1.2), 1) for k in range(6)], [(0, .7, "io", (1.0, 1.7, 1.2), 1)],
                     [(0, .2, "mm", (1.2, 1.0), .8), (.26, .5, "ai", (1.2, 1.7, 1.5), 1)], [(0, .14, "o", (1.4, 1.5, 1.3), 1), (.18, .14, "o", (1.5, 1.6, 1.4), 1), (.36, .4, "u", (1.6, 1.8, 1.2), 1)], [(0, .9, "umu", (1.0, 1.3, 1.0, 1.5), 1)])[i], f, 1.34, .2)


@fx("chain_close", E, "The chain: four small steps to the middle. It gets tight.", 3, -23.5, 1, 1000, 4, prio="high", real=((1.3, 2.0), (250, 2100), (.02, 1.7), (.03, 1.8), "a removal company in step"), note="On frame 1 of Chain_Close, one step every 0.4 s")
def _(r, i):
    x = np.zeros(secs(1.75))
    f = (1, 1.08, .93)[i]
    for k in range(4):
        add(x, _thunk(r, .18, 1.35 * f), .4 * k + .02, .9); add(x, bp(white(r, secs(.06)), 300, 1700, 1) * np.exp(-tline(.06) / .01), .4 * k + .02, .7)
        for q in range(3): add(x, small(r, [(0, .13, "@a" if k < 3 else "@o", (1.0 * 1.12 ** k, 1.2 * 1.12 ** k, 1.0 * 1.12 ** k), 1)], (200, 262, 330)[q] * f, (1.1, 1.25, 1.4)[q]), .4 * k + .02 + .012 * q, .48)      # hup
    return x


@fx("chain_look_up", E, "The chain: you jump over them, and nine heads follow. Ooooooh.", 3, -23.5, 1, 1500, 4, real=((1.4, 2.3), (250, 1700), (.4, 1.4), (.05, 2.0), "a tennis match, but the ball is a car"), note="On frame 1 of Chain_LookUp, you are right above them on frame 31")
def _(r, i):
    d = 1.9
    x = np.zeros(secs(d + .1))
    for k in range(9):
        f = r.uniform(210, 420)
        h = (1.0, 1.0, 1.06)[i]
        add(x, lp(say(r, [(0, "u"), (.95, "o"), (d, "u")], [(0, f * .85), (1.0, f * 1.55 * h), (d, f * .8)], [(0, 0), (.25, .5), (1.0, 1), (d - .1, .3), (d, 0)], d, r.uniform(1.1, 1.4), .22), 2600), r.uniform(0, .07), .3)
    return x


@fx("chain_torn", E, "The chain tears: one spins round twice, and then looks for the hand he was holding.", 5, -21, 1, 500, 5, prio="high", real=((1.2, 2.2), (300, 2300), (0, .9), (.04, 1.8), "a turnstile with feelings"), note="On frame 1 of Chain_Torn_R or _L, for the one beside the car")
def _(r, i):
    x = np.zeros(secs(1.95))
    f = 2 ** ((i * 2 % 5) / 9 - .2)
    add(x, _pop(r, .9 * f), 0, 1.8); add(x, rubber(r, 240 * f, .2, .2, .07, .4), 0, .9); add(x, _thunk(r, .25, 1.4 * f), 0, 1.0)
    d = 1.05
    y = small(r, [(0, d, "uauau"[: 3 + i % 3], (1.2, 1.8, 1.3, 1.6, 1.0), 1)], 330 * f)[:secs(d)]
    add(x, y * (.55 + .45 * np.sin(phase(glide([(0, 3.4), (d, 1.4)], d)))[:len(y)]), .05, .85)
    add(x, whoosh(r, .4, 350, 1300, .4, 1.4, -.7), .05, .6); add(x, whoosh(r, .4, 330, 1100, .5, 1.4, -.7), .5, .4)
    add(x, small(r, [(0, .22, "@e", (1.0, 1.1, 1.7), 1)], 300 * f), 1.42, .55)                              # hm?
    return x


# ================================================================ the tough ones

@fx("tough_hit", E, "A tough one, step 1: water wings and pool noodles take the hit.", 7, -26.5, 3, 80, 8, often=True, real=((.15, .6), (200, 1900), (0, .1), (.02, .4), "a pillow fight at the pool"), note="Instead of surfer_bonk, as long as he wears step 1")
def _(r, i):
    x = np.zeros(secs(.45))
    f = 2 ** ((i * 3 % 7) / 8 - .4)
    add(x, bp(white(r, secs(.12)), 260 * f, 1500 * f, 1) * np.exp(-tline(.12) / .020), 0, 1.6); add(x, _thunk(r, .2, 1.5 * f), 0, .8)
    add(x, ring(r, 1.15 * f, .11), .03, .45); add(x, rubber(r, 210 * f, .2, .1, .06, .3), 0, .7)
    return x


@fx("tough_hit_pot", E, "A tough one, step 2: a hit on the cooking pot. BONG.", 8, -25, 3, 90, 7, often=True, real=((.3, 1.0), (300, 2500), (0, .06), (.04, .8), "a dinner gong with somebody in it"), note="Instead of surfer_bonk, as long as he wears step 2. The more often you hear it, the more you should bring something bigger")
def _(r, i):
    x = np.zeros(secs(.8))
    f = 2 ** ((i * 3 % 8) / 12 - .3)
    add(x, modes(np.array([430, 700, 1130, 1660, 2440]) * f, [.50, .40, .27, .16, .08], [1, .8, .6, .4, .2], .8, .0006), 0, 1.4)
    add(x, _thunk(r, .15, 1.8 * f), 0, .5); add(x, bp(white(r, secs(.03)), 700, 2900, 1) * np.exp(-tline(.03) / .004), 0, .6)
    if i % 3 == 0: add(x, small(r, [(0, .14, "@o", (1.2, 1.0), 1)], 260 * f, 1.15, top=1500), .10, .5)
    return x


@fx("tough_off", E, "A tough one loses his gear: pot, grate and noodles, all over the road.", 4, -22.5, 2, 250, 6, prio="high", real=((.8, 1.8), (400, 2900), (0, .3), (.04, 1.4), "a kitchen cupboard in an earthquake"), note="When he drops from step 2 to 1. For step 1 to none use tough_off_small")
def _(r, i):
    x = np.zeros(secs(1.5))
    f = (1, 1.12, .9, 1.06)[i]
    add(x, modes(np.array([430, 700, 1130, 1660, 2440]) * f, [.16, .13, .09, .06, .04], [1, .8, .6, .4, .2], .5, .0006), 0, 1.2); add(x, metal(r, 700 * f, 3000, 10, .10, .3, .0005), .05, 1.2)      # the grate
    b = .14
    at = .22
    for k in range(9): add(x, modes(np.array([520, 860, 1390]) * f * 1.02 ** k, [.07, .05, .03], [1, .6, .3], .12, .0005), at, .8 * .84 ** k); at += b; b *= .82      # the pot wobbles until it lies still
    add(x, small(r, [(0, .26, "@o", (1.1, 1.5, 1.2), 1)], 280 * f, 1.2), .30, .45)
    return x


@fx("tough_off_small", E, "A tough one loses his water wings. Mother won't be happy.", 4, -24.5, 2, 250, 6, real=((.4, 1.1), (300, 2300), (0, .5), (.03, .9), "water wings with the plugs out"), note="When he drops from step 1 to none")
def _(r, i):
    x = np.zeros(secs(.95))
    f = (1, 1.12, .9, 1.06)[i]
    for k in range(2): add(x, _pop(r, 1.3 * f * 1.15 ** k), .11 * k, 1.1); add(x, raspberry(r, .32, [(0, 460 * f * 1.15 ** k), (.32, 260 * f)]) * env([(0, 1), (.32, 0)], .32), .03 + .11 * k, .35)
    add(x, rubber(r, 260 * f, .2, .1, .06, .3), .46, .8); add(x, small(r, [(0, .22, "@a", (1.4, 1.6, 1.1), 1)], 330 * f), .52, .55)
    return x
