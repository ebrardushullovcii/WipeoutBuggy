"""Loot boxes, the merge into a super weapon, and the first two super weapons."""
from effects import *
from effects import _thunk, _pop, _flap
from weapons import rubber, tuba, whistle, _flo


def teeth(r, f=900, v=1.0):
    """The chest snaps its wooden teeth."""
    x = np.zeros(secs(.16))
    for k in range(3):
        q = f * r.uniform(.85, 1.2)
        add(x, modes([q, q * 1.5, q * 2.3], [.035, .025, .015], [1, .6, .3], .12, .0006), .006 * k, (1, .6, .4)[k])
    x[-secs(.05):] *= np.linspace(1, 0, secs(.05))
    return x * v


def coins(r, count, span, lo=2100, hi=4200):
    """Fat chocolate-coin clinks, kept dull on purpose."""
    x = np.zeros(secs(span + .3))
    for _ in range(count):
        f = r.uniform(lo, hi)
        add(x, modes([f, f * 1.47], [.10, .06], [1, .4], .2, .0004), r.uniform(0, span) ** 1.2 * span ** -.2, r.uniform(.2, .7))
    return lp(x, 5200, 1)


# ================================================================ loot box

@fx("loot_drop", "Loot", "A loot box lands on the map.", 3, -21, 2, 200, 4, prio="high",
    real=((.5, 1.3), (120, 1400), (0, .05), (.05, .8), "a wooden chest full of coins"), note="On touchdown. Everyone may hear it, quieter from far away")
def _(r, i):
    d = 1.1
    x = np.zeros(secs(d))
    for at, v in ((0, 1), (.17, .45), (.27, .2)):
        add(x, _thunk(r, .35, (1.35, 1.25, 1.45)[i]), at, v)
        add(x, teeth(r, (800, 740, 880)[i]), at + .012, .75 * v)
        add(x, coins(r, int(9 * v) + 1, .12), at + .02, .25 * v)
    for k, m in enumerate((("e5", "b5"), ("d5", "a5"), ("g5", "d6"))[i]):
        add(x, vibes(midi(m), .5), .36 + .09 * k, .5)               # look over here
    return x


@fx("loot_idle", "Loot", "The box clacks its teeth while it waits. For the closest box only.", 4, -30, 1, 1500, 5,
    real=((.1, .5), (500, 1900), (0, .25), (.01, .3), "wooden teeth"), note="On frame 34 of Loot_Idle, every second time")
def _(r, i):
    x = np.zeros(secs(.5))
    f = (860, 960, 800, 900)[i]
    for k, at in enumerate(((0, .11), (0, .09, .18), (0, .16), (0,))[i]):
        add(x, teeth(r, f * (1, 1.08, .95)[k]), at, 1)
    if i == 3:
        add(x, squeak(r, [(0, 300), (.12, 380), (.2, 260)], .2, .3, 800), .10, .5)      # it licks its lips
    return verb(x, room(rng("chest"), .18, 2600, 4), .25)          # an empty wooden box


@fx("loot_open", "Loot", "The box shakes, bursts open and rolls its tongue out. Three bubbles rise.", 2, -17, 1, 300, 0, prio="high",
    real=((2, 3), (200, 1600), (1.0, 1.35), (.05, 1.4), "a chest, a spring and a party blower"), note="On frame 1 of Loot_Open. The burst comes after 1.08 s. Turn the battle music down by 8 dB until the choice is made", keep=True, hits=(1.08, 1.58))
def _(r, i):
    d = 2.6
    x = np.zeros(secs(d))
    at, k = 0, 0
    while at < .74:                                                # shaking, faster and faster
        add(x, teeth(r, 700 + 40 * k), at, .30 + .03 * k)
        add(x, coins(r, 2, .03), at, .12)
        at += .105 * .91 ** k
        k += 1
    add(x, squeak(r, [(0, 260), (.2, 190), (.28, 240)], .28, .25, 700), .78, .42)      # it squats
    b = 1.08
    add(x, _pop(r, .7), b, 1.1)
    add(x, _thunk(r, .6, 1.1), b, .8)
    add(x, boing(r, 180, .5, 13, .35), b, .30)
    add(x, coins(r, 26, .55), b + .03, .28)
    t = tline(.46)                                                 # the tongue: a party blower, then a wet slap
    f = 210 + 260 * np.clip(t / .40, 0, 1) ** .7
    blow = lp(np.tanh(2.5 * np.sin(phase(f * (1 + .03 * np.sin(TAU * 38 * t))))), 2400) * env([(0, 0), (.03, 1), (.40, .8), (.46, 0)], .46)
    add(x, blow, b + .02, .36)
    add(x, bp(white(r, secs(.12)), 350, 1700, 1) * np.exp(-tline(.12) / .014), b + .50, .85)
    add(x, plop(r, 260, .12, .6), b + .50, .7)
    for j, m in enumerate((("g4", "b4", "e5"), ("e4", "g4", "b4"))[i]):                # frames 36, 39 and 42
        add(x, plop(r, float(hz(midi(m))), .16, 1.7), b + .38 + .125 * j, .5)
        add(x, vibes(midi(m) + 12, .9), b + .42 + .125 * j, .5)
    return x


@fx("loot_choose", "Loot", "You take one of the three: the sticker grows and dives into its slot.", 3, -20, 1, 200, 0,
    real=((.6, 1.3), (250, 1700), (0, .85), (.03, .9), "a sticker, a swoosh and a slap"), note="0.78 s to the slot. No sound of its own for the two signs that fall", keep=True, hits=(0, 0.77))
def _(r, i):
    d = 1.15
    x = np.zeros(secs(d))
    m = ("g5", "a5", "e5")[i]
    add(x, plop(r, 330, .10, 1.8), 0, .9)
    add(x, marimba(midi(m), .4), 0, 1.0)
    add(x, vibes(midi(m), .7), 0, .45)
    add(x, whoosh(r, .5, 260, 1500, .7, 1.4, -.7), .24, 1.0)
    add(x, bp(white(r, secs(.1)), 400, 2200, 1) * np.exp(-tline(.1) / .009), .77, .85)     # slap, it sticks
    add(x, _thunk(r, .3, 1.7), .77, .55)
    add(x, marimba(midi(m) + 7, .35), .79, .9)
    return x


@fx("loot_rare", "Loot", "A rare find among the three.", 1, -19, 1, 0, 0,
    real=((.9, 1.8), (350, 1700), (0, .6), (.1, 1.4), "a short surprised run of notes"), note="When its sign flies out. Plays instead of the epic one, never both")
def _(r, i):
    x = np.zeros(secs(1.5))
    for k, m in enumerate(("e5", "g5", "b5", "d6")):
        add(x, vibes(midi(m), 1.1, .9), .07 * k, .8)
        add(x, marimba(midi(m), .4), .07 * k, .55)
    add(x, lick([(0, "b4", .10), (.10, "d5", .7, -2)], 1.2, .5), .21, .55)
    return x + .10 * np.pad(tambourine(1), (secs(.28), len(x) - secs(.28) - secs(.22)))


@fx("loot_epic", "Loot", "An epic find: everybody claps.", 1, -16.5, 1, 0, 0, prio="high",
    real=((2, 3.2), (300, 1800), (.1, 1.0), (.2, 2.4), "a small fanfare"), note="When its sign flies out")
def _(r, i):
    d = 2.8
    x = np.zeros(secs(d))
    for k in range(6):
        add(x, tom([0, 2, 5, 7, 9, 12][k], k, .55 + .06 * k), .055 * k, .6)
    b = .36
    add(x, _thunk(r, .6, 1), b, .8)
    add(x, chord("e", 2.2, .95, .010, .6), b, 1.25)                # E major: the battle key turns sunny
    add(x, crash(2), b, .35)
    for k, (at, m) in enumerate(((0, "e5"), (.12, "g#5"), (.24, "b5"), (.36, "e6"), (.60, "b5"), (.72, "e6"))):
        add(x, vibes(midi(m), 1.2, .9), b + at, .5)
        add(x, marimba(midi(m) - 12, .4), b + at, .5)
    for k, at in enumerate((.48, .72, .84)):
        add(x, clap(k + 2, 1, 9), b + at, .7)
    return x


@fx("loot_merge", "Loot", "Two maxed weapons and the right effect become a super weapon.", 1, -13, 1, 0, 0, prio="high",
    real=((4, 5.5), (180, 1700), (.8, 1.8), (.3, 4), "a big band hitting one chord"), note="The three stickers meet after 0.9 s, the name lands at 1.15 s. Turn the music down by 10 dB for 4 s", keep=True, hits=(0.9,))
def _(r, i):
    d = 5.0
    x = np.zeros(secs(d))
    for k, m in enumerate(("e4", "b4", "g4")):                     # three stickers, three notes that bend into one
        t = tline(.92)
        f0, f1 = float(hz(midi(m))), float(hz(midi("e5")))
        f = f0 * (f1 / f0) ** (np.clip(t / .9, 0, 1) ** 2.2)
        ph = phase(f * (1 + .008 * np.sin(TAU * 7 * t + k)))
        add(x, (np.sin(ph) + .4 * np.sin(2 * ph) + .2 * np.sin(3 * ph)) * env([(0, .15), (.85, 1), (.92, 0)], .92, 1.3), 0, .30)
        add(x, whoosh(r, .9, 200 + 60 * k, 1900, .95, 1.6), 0, .5)
    for k in range(10):
        add(x, tom([0, 0, 2, 2, 5, 5, 7, 9, 12, 14][k], k, .4 + .06 * k), .09 * k, .6)
    b = .90
    add(x, _thunk(r, .9, .7), b, 1.6)
    add(x, crash(0), b, .8)
    add(x, _pop(r, .5), b, .8)
    add(x, chord((40, 47, 52, 56, 59, 64), 3.8, 1, .008, .7, bend=[(0, 0), (1.9, 0), (2.3, -1.5), (3.0, 0)]), b, 2.0)
    add(x, _thunk(r, .5, .9), 1.15, .9)
    for at, m, l in ((0, "e5", .22), (.24, "g5", .22), (.48, "a5", .22), (.72, "b5", .5), (1.20, "g#5", .22), (1.44, "b5", .22), (1.68, "e6", 1.3)):
        add(x, vibes(midi(m), l + .8, .95), 1.15 + at, .5)
        add(x, marimba(midi(m) - 12, .5), 1.15 + at, .5)
    add(x, lick([(0, "e4", .22), (.24, "g4", .22), (.48, "a4", .22), (.72, "b4", .44), (1.20, "g#4", .22), (1.44, "b4", .22), (1.68, "e5", 1.4, -2)], 3.6, .6), 1.15, .85)
    for k in range(4):                                             # hey!
        add(x, clap(k, 1, 10), 1.15 + 1.68 + .24 * k, .75)
    for k in range(7):
        f = 250 * 2 ** (k / 5)
        add(x, lp(say(r, [(0, "e"), (.18, "e"), (.32, "i")], [(0, f), (.07, f * 1.35), (.32, f)], [(0, 0), (.02, 1), (.2, .8), (.32, 0)], .32, r.uniform(1, 1.35), .15), 3800, 1),
            1.15 + 1.68 + r.uniform(0, .03), .20)
    return x


# ================================================================ pinball

@fx("pinball_fire", "Super weapons", "Pinball: the machine on the roof shoots five balls.", 3, -26, 1, 400, 0,
    real=((.6, 1.4), (200, 1700), (0, .8), (.03, 1.0), "a spring plunger and five pops"), note="On frame 1 of Machine_Fire, the balls leave from 0.3 to 0.7 s", keep=True, hits=(0.3, 0.7))
def _(r, i):
    d = 1.1
    x = np.zeros(secs(d))
    for k in range(6):
        add(x, click(r, 520 * 1.09 ** k), .035 * k, .30)           # the plunger is pulled back
    add(x, boing(r, (150, 165, 140)[i], .4, 17, .3), .30, .35)
    notes = ((52, 55, 57, 59, 62), (59, 57, 55, 57, 62), (52, 57, 55, 62, 64))[i]
    for k, m in enumerate(notes):
        add(x, rubber(r, float(hz(m)), .24, .3, .13, .5), .30 + .1 * k, .75)
        add(x, _pop(r, 1.1), .30 + .1 * k, .18)
    return x


@fx("pinball_bounce", "Super weapons", "Pinball: a giant ball bounces off the ground or a crowd.", 8, -30.5, 3, 90, 4, often=True,
    real=((.15, .5), (60, 700), (0, .04), (.05, .4), "a huge beach ball"), note="On frame 1 of Boing_Bounce")
def _(r, i):
    x = rubber(r, 100 * 2 ** ((i * 3 % 8) / 9), .42, r.uniform(.15, .6), r.uniform(.14, .24), r.uniform(.3, .7))
    t = tline(.42)
    return x + .5 * np.sin(phase(52 + 60 * np.exp(-t / .025))) * np.exp(-t / .07)


@fx("pinball_bumper", "Super weapons", "Pinball: a surfer is hit and scores. The bells climb with every hit.", 8, -31, 3, 60, 0, often=True,
    real=((.1, .5), (600, 2600), (0, .03), (.03, .4), "a bell in a pinball table, but wooden and warm"),
    note="Versions 1 to 8 are notes going up. Play the next one for each hit of a shot and stay on 8. Back to 1 with pinball_fire", per="step up")
def _(r, i):
    m = (76, 79, 81, 83, 86, 88, 91, 93)[i]                        # E G A B D E G A
    f = float(hz(m))
    x = np.zeros(secs(.34))
    for k in range(2):                                             # the clapper hits twice, dring
        add(x, modes([f, f * 2.0, f * 3.01], [.24, .13, .06], [1, .30, .18], .28, .0005), .045 * k, (1, .7)[k])
    return x + .35 * np.pad(click(r, 900), (0, secs(.34) - secs(.06)))


@fx("pinball_bonk", "Super weapons", "Pinball: Bonk, the board with the clown nose, hits somebody.", 5, -26, 2, 110, 6, often=True,
    real=((.12, .5), (300, 1700), (0, .12), (.02, .3), "a wooden board and a clown horn"), note="On frame 1 of Bonk_Bounce")
def _(r, i):
    x = np.zeros(secs(.34))
    f = 330 * 2 ** ((i * 2 % 5) / 10)
    add(x, modes([f, f * 1.51, f * 2.74], [.08, .05, .03], [1, .6, .3], .2, .0009), 0, 1)
    q = 330 * 2 ** ((i * 3 % 5) / 12)
    add(x, squeak(r, [(0, q), (.05, q * .94), (.15, q * .8)], .15, .12, 1000), .045, .75)      # honk
    return x


@fx("pinball_kid", "Super weapons", "Pinball: a surfer stuffed into a beach ball bounces along.", 6, -30, 3, 120, 8, often=True,
    real=((.12, .5), (200, 1700), (0, .25), (.03, .4), "a small ball and a surprised kid"), note="On every second landing of BallKid_Bounce")
def _(r, i):
    x = np.zeros(secs(.38))
    add(x, rubber(r, 270 * 2 ** ((i % 4) / 9), .22, .25, .10), 0, .8)
    f = 430 * 2 ** ((i * 5 % 6) / 10)
    v = "uioaeu"[i]
    add(x, say(r, [(0, v), (.18, v)], [(0, f), (.06, f * 1.4), (.18, f)], [(0, 0), (.015, 1), (.11, .7), (.18, 0)], .18, 1.4, .15), .05, .30)
    return lp(x, 6000, 1)


# ================================================================ tsunami

@fx("tsunami_wave", "Super weapons", "Tsunami: a ring of water and ten whales roll out from the buggy.", 8, -23, 2, 0, 5, often=True,
    real=((1.2, 2.2), (120, 900), (.25, .9), (.2, 1.5), "a breaking wave: a slow dark swell"),
    note="On every shot, 1.5 s apart, instead of personal_wave_big. As soft as that one on purpose")
def _(r, i):
    d = r.uniform(1.6, 1.8)
    p = r.uniform(.38, .60)
    s = env([(0, 0), (p, 1), (p + .3, .7), (p + .65, .35), (d, 0)], d, 1.5)
    x = surge(r, d, s, r.uniform(1100, 2100), r.uniform(150, 270), 1.1, r.uniform(.35, .7), .8)
    x += .9 * np.sin(phase(glide([(0, 74), (p, 44), (d, 40)], d))) * ad(d, .10, 1.0)
    f = (165, 196, 220, 147, 165, 247, 196, 220)[i]                # the whales go 'ooOOoo', in tune with the music
    for k in range(3):
        y = _flo(r, [(0, f * .8), (.35, f * (1, 1.004, 1.5)[k]), (.9, f * .85)], .95, "uou", 1, .1)
        add(x, lp(y, 1500), .12 + .05 * k, (.22, .18, .08)[k])
    return lp(x, 5000, 1)


@fx("tsunami_cheer", "Super weapons", "Tsunami: the whales are proud of their stadium wave. About 1 ring in 5.", 3, -25, 1, 4000, 0,
    real=((.8, 1.8), (150, 1200), (.05, 1.0), (.1, 1.5), "big happy voices and wet applause"), note="0.6 s after the wave")
def _(r, i):
    d = 1.4
    x = np.zeros(secs(d))
    f = (196, 220, 165)[i]
    for k in range(4):
        q = f * (1, 1.26, 1.5, .5)[k]
        add(x, _flo(r, [(0, q * .8), (.2, q * 1.12), (.7, q)], .8, ("oei", "uoa", "aoe")[i], 1, .15), .03 * k, .30)
    for k in range(5):                                             # flippers clap
        add(x, bp(white(r, secs(.12)), 250, 1500, 1) * np.exp(-tline(.12) / .018), .35 + .15 * k + r.uniform(-.01, .01), .55)
        add(x, plop(r, 240, .08, 1.4), .35 + .15 * k, .25)
    return x


@fx("tsunami_ride", "Super weapons", "Tsunami: surfers are carried off on the ring and love it.", 5, -28, 2, 500, 9,
    real=((.4, 1.1), (450, 2200), (0, .8), (.02, .9), "a child on a slide"))
def _(r, i):
    d = (.7, .8, .6, .75, .9)[i]
    f = (420, 480, 380, 520, 450)[i]
    x = say(r, [(0, "w"), (.12, "iuaei"[i]), (d, "iuiuo"[i])], [(0, f), (.2, f * 1.6), (d * .6, f * 1.25), (d, f * 1.7)],
            [(0, 0), (.05, 1), (d * .8, .8), (d, 0)], d, 1.38, .12, .01, trill=.25, trill_hz=8)
    return lp(x, 6000, 1)
