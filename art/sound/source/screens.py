"""Chests on the map, full boost, and the screens before a round: title, cars, drivers, difficulty, garage, unlocking."""
from effects import *
from effects import _thunk, _pop, _flap, _caw
from band import organ
from weapons import rubber, tuba, whistle
from loot import teeth, coins
from bosses import horns, giant
from breakers import ship_bell
from enemies import honk as goose

T = "Title and garage"


def rev(r, d, points, cyl=(1, 1, 1, 1), pipe=(120, 240, 410), bright=1100, rasp=.5):
    """An engine blip. cyl: how strong each ignition is, uneven ones make it lollop."""
    n = secs(d)
    f = glide(points, d)
    p = phase(f) / TAU
    hit = np.diff(np.floor(p), prepend=0) > 0
    k = np.cumsum(hit) % len(cyl)
    h = hit * np.asarray(cyl)[k] * r.uniform(.85, 1.1, n)
    x = signal.fftconvolve(h, modes(np.array(pipe), [.06, .045, .03], [1, .7, .45], .1, .0015))[:n]
    puff = signal.fftconvolve(h, np.exp(-tline(.03) / .007))[:n]
    return np.tanh(1.3 * (x + rasp * lp(white(r, n), bright) * puff))


# ================================================================ chests on the map, boost

@fx("chest_appear", "Loot", "A chest has appeared somewhere: 'yoo-hoo'.", 3, -19, 1, 1000, 0, prio="high",
    real=((.7, 1.6), (500, 2300), (0, .9), (.05, 1.2), "a whistle through two fingers and wooden teeth"), note="2D, panned to its side. Together with loot_drop in 3D")
def _(r, i):
    d = 1.3
    x = np.zeros(secs(d))
    a, b = ((880, 1320), (990, 1480), (780, 1175))[i]
    w = tline(.62)
    add(x, whistle([(0, a), (.16, b), (.26, a * 1.1), (.34, a * 1.1), (.48, b * 1.12), (.62, a)], .62, .06, .01, r) *
        env([(0, 0), (.04, 1), (.24, .8), (.29, .1), (.35, 1), (.55, .7), (.62, 0)], .62), 0, .75)
    add(x, teeth(r, 1050), .70, .8)
    add(x, teeth(r, 1180), .82, .9)
    add(x, coins(r, 7, .15, 2900, 4300), .82, .35)
    return x


@fx("chest_hurry_loop", "Loot", "The chest is about to leave: its teeth tick like a clock.", 1, -26, 1, loop=True, prio="high",
    note="For the closest chest, in its last 10 s. Pitch 1.0, then 1.3 in the last 4 s. 3D, but never below half volume while the arrow to it shows")
def _(r, i):
    d = 1.0
    x = np.zeros(secs(d))
    for k in range(2):
        add_wrapped(x, teeth(r, (1150, 900)[k]), .5 * k + .01, 1.0)
        q = (3300, 2800)[k]
        add_wrapped(x, modes([q, q * 1.5], [.05, .03], [1, .4], .08, .0004), .5 * k + .01, .45)
    x = np.tanh(x * 1.2)
    return x + .06 * loop_of(lambda s: coins(r, int(14 * s), s)[:secs(s)], d, .2)


@fx("chest_gone", "Loot", "Too late: the chest shuts and hops off.", 2, -21, 1, 500, 3,
    real=((.8, 1.7), (180, 1700), (0, .9), (.03, 1.2), "a lid, a raspberry and two hops"))
def _(r, i):
    d = 1.4
    x = np.zeros(secs(d))
    add(x, teeth(r, 700), 0, 1.1)
    add(x, _thunk(r, .3, 1.5), 0, .7)
    t = tline(.42)                                                 # pfffrrt, with the tongue
    f = (150, 172)[i] * (1 - .35 * t / .42)
    add(x, lp(np.maximum(np.sin(phase(f * .28)), -.2) * np.tanh(2 * np.sin(phase(f * 2))) + .3 * bp(white(r, len(t)), 500, 2000), 1900) * env([(0, 0), (.03, 1), (.35, .7), (.42, 0)], .42), .20, .45)
    for k in range(3):
        add(x, boing(r, 230 * 1.15 ** k, .16, 20, .2), .74 + .17 * k, .40 * .7 ** k)
        add(x, teeth(r, 900), .84 + .17 * k, .5 * .6 ** k)
    return x


@fx("boost_full", "Buggy", "Your boost is full.", 3, -25, 1, 3000, 2,
    real=((.3, .8), (400, 2300), (0, .5), (.03, .6), "a gas cap closing and two notes"), note="2D, with the pulsing surfboard. Not again before half of it was used")
def _(r, i):
    d = .62
    x = np.zeros(secs(d))
    add(x, svf(pink(r, secs(.16), -.4), glide([(0, 900), (.16, 2300)], .16), 2)[1] * env([(0, .2), (.14, 1), (.16, 0)], .16), 0, .6)
    add(x, click(r, 780), .16, .8)
    for k, m in enumerate((("d5", "a5"), ("e5", "b5"), ("g5", "d6"))[i]):
        add(x, marimba(midi(m), .35), .16 + .075 * k, 1)
        add(x, vibes(midi(m), .35), .16 + .075 * k, .4)
    return x


# ================================================================ title

@fx("title_logo", T, "The logo drops in on its ropes and lands with a splash.", 1, -15.5, 1, 0, 0, prio="high",
    real=((1.8, 3), (120, 1500), (.3, .8), (.1, 2.4), "a big wooden sign, ropes and water"), note="When the animation starts, it lands after 0.48 s. Then title_honk 1 after 1.3 s. Start music_title with the splash or 2 s later", hits=(.48,))
def _(r, i):
    d = 2.6
    x = np.zeros(secs(d))
    add(x, whistle([(0, 980), (.48, 330)], .48, .1, .01, r) * env([(0, .3), (.48, 1)], .48), 0, .26)
    add(x, whoosh(r, .52, 200, 1200, .85, 1.1, -.8), 0, 1.2)
    b = .48
    add(x, _thunk(r, .8, .8), b, 1.4)
    add(x, modes([152, 244, 390, 610], [.25, .18, .12, .07], [1, .8, .5, .3], .6, .0014), b, .9)
    add(x, splash(r, 3.2, 1.3, .8, .9, 1.1), b + .01, .60)
    add(x, chord("g", 1.9, .95, .010, .7), b, 1.3)
    add(x, crash(1), b, .30)
    for k, at in enumerate((.64, .80)):                            # the ropes take the weight
        n = secs(.2)
        f = glide([(0, 130), (.2, 80)], .2)
        p = np.diff(np.floor(phase(f) / TAU), prepend=0) > 0
        add(x, signal.fftconvolve(p * 1.0, modes([520, 1150], [.03, .02], [1, .6], .05, .0003))[:n] * np.linspace(1, 0, n), at, .30)
    for k in range(2):                                             # the two eyes in the logo blink: plip, plip
        add(x, plop(r, (620, 740)[k], .09, 1.7), 1.62 + .12 * k, .6)
    return x


@fx("title_honk", T, "The car honks on the title screen.", 3, -18, 1, 150, 0, per="by word",
    real=((.2, 1.0), (300, 2100), (0, .7), (.03, .8), "a small old car, or a big rubber duck"), note="1 HONK!, 2 QUACK!, 3 HONK HONK!")
def _(r, i):
    d = .75
    x = np.zeros(secs(d))
    if i == 1:
        f = 390
        add(x, squeak(r, [(0, f), (.05, f * 1.35), (.18, f * 1.1), (.34, f * .7)], .34, .12, 1300), 0, 1.0)
        add(x, squeak(r, [(0, f * 2), (.06, f * 2.6), (.2, f * 1.9)], .22, .1, 1900), .01, .25)
        return x
    for at, l in (((0, .40),), None, ((0, .13), (.20, .34)))[i]:
        t = tline(l)
        e = env([(0, 0), (.012, 1), (l - .05, .9), (l, 0)], l)
        y = sum(np.sin(k * phase(q * (1 - .06 * np.exp(-t / .02))) + k) / k ** .8 for q in (349, 440) for k in range(1, 10))
        add(x, lp(peak_eq(np.tanh(y * .6), 1100, 6, 1.4), 3400) * e, at)
    add(x, boing(r, 170, .3, 15, .25), (.36, 0, .5)[i], .18)
    return verb(x, room(rng("beach front"), .4, 3000), .12)


# ================================================================ before a round

@fx("pick_car", T, "Each car says hello when you pick it.", 10, -19, 1, 150, 0, per="by car",
    real=((.8, 2.0), (70, 2000), (0, 1.6), (.05, 1.7), "an engine blip"), note="1 buggy, 2 motorcycle, 3 monster truck, 4 tow truck, 5 ice cream truck, 6 lawnmower, 7 bumper car, 8 swan boat, 9 dragster, 10 stretch limo. A new one cuts the last one")
def _(r, i):
    d = 1.5
    x = np.zeros(secs(d))
    if i == 0:                                                     # a cheerful flat four, twice
        add(x, rev(r, 1.2, [(0, 38), (.12, 105), (.3, 60), (.42, 135), (.75, 70), (1.2, 42)], (1, .8, .95, .7)) * env([(0, .4), (.1, 1), (.9, .7), (1.2, 0)], 1.2), 0, 1)
        add(x, squeak(r, [(0, 620), (.06, 900), (.12, 740)], .12), .95, .30)
    elif i == 1:                                                   # a nervous twin
        add(x, rev(r, 1.15, [(0, 55), (.1, 190), (.22, 110), (.34, 260), (.6, 215), (1.15, 70)], (1, .55), (180, 420, 760), 2200, .8) * env([(0, .3), (.1, 1), (.8, .7), (1.15, 0)], 1.15), 0, 1)
    elif i == 2:                                                   # everything shakes
        add(x, rev(r, 1.4, [(0, 16), (.25, 46), (.6, 30), (.8, 58), (1.4, 20)], (1, .7, 1, .85, .6, 1, .7, .9), (74, 148, 260), 800, .7) * env([(0, .5), (.2, 1), (1.1, .8), (1.4, 0)], 1.4), 0, 1.2)
        for k in range(5): add(x, metal(r, 300, 1500, 5, .07, .15, .001), .1 + .2 * k, .14)
    elif i == 3:                                                   # a tired diesel and its chain
        add(x, rev(r, 1.3, [(0, 14), (.4, 27), (1.3, 15)], (1, .8, .9, .75), (68, 130, 220), 700, .8) * env([(0, .6), (.4, 1), (1.3, 0)], 1.3), 0, 1.1)
        for k in range(12): add(x, metal(r, 900, 3200, 4, .05, .1, .0005), .35 + .06 * k + r.uniform(0, .02), .22)
        add(x, _thunk(r, .3, 1.3), 1.12, .5)
    elif i == 5:                                                   # pulled twice, coughs once, runs
        for at in (0, .2): add(x, bp(white(r, secs(.11)), 700, 3000, 1) * (np.sin(phase(glide([(0, 55), (.11, 130)], .11))) > 0), at, .6)
        add(x, rev(r, 1.0, [(0, 22), (.12, 70), (.3, 48), (.45, 92), (1.0, 40)], (1, .8), (310, 620, 1050), 2600, .7) * env([(0, .3), (.1, 1), (.75, .7), (1.0, 0)], 1.0), .36, .9)
        for k in range(7): add(x, metal(r, 700, 2600, 4, .05, .1, .0005), .45 + .11 * k, .16)
    elif i == 6:                                                   # the ride starts: ding ding, hum, crackle
        for at in (0, .16): add(x, modes([1050, 1056, 2120, 2880], [.8, .7, .4, .2], [1, .6, .5, .3], .9, .0003), at, .55)
        f = glide([(0, 60), (.7, 190), (1.1, 70)], 1.1)
        add(x, np.tanh(1.8 * (np.sin(phase(f)) + .6 * np.sin(2 * phase(f)) + .4 * np.sin(4 * phase(f)))) * env([(0, 0), (.1, 1), (.8, .8), (1.1, 0)], 1.1), .25, .55)
        for k in range(12): add(x, bp(white(r, secs(.02)), 1100, 5000, 1) * np.exp(-tline(.02) / .005), .4 + r.uniform(0, .7), .8)
    elif i == 7:                                                   # squeak, squeak, HONK
        for k, at in enumerate((0, .22)): add(x, squeak(r, [(0, (560, 820)[k]), (.08, (720, 1150)[k]), (.2, (580, 850)[k])], .2, .06, 1400), at, .55)
        add(x, goose(r, 186, .52, 1.0, .7, .1), .50, 1.1); add(x, splash(r, .9, .6, .8, .6, 1.2), .82, .35)
    elif i == 8:                                                   # three metres away, and the windows shake
        add(x, rev(r, 1.4, [(0, 20), (.12, 95), (.4, 45), (.55, 120), (1.4, 24)], (1, .3, .85, .55, 1.1, .2, .95, .5), (92, 190, 430), 2300, 1.0) * env([(0, .6), (.12, 1), (1.0, .8), (1.4, 0)], 1.4), 0, 1.3)
        for at in (.98, 1.08, 1.14): add(x, _pop(r, .45), at, .8)
    elif i == 9:                                                   # a door that costs more than the buggy, and a cork
        add(x, _thunk(r, .3, 1.15), 0, .8); add(x, lp(rev(r, 1.3, [(0, 40), (.4, 70), (1.3, 44)], (1, .95), (120, 240, 360), 500, .15), 700) * env([(0, 0), (.2, .8), (1.3, 0)], 1.3), .1, .4)
        add(x, _pop(r, 1.1), .42, .55); add(x, bp(foam(r, secs(.8), 260, .85, -.2), 1300, 5000, 1) * env([(0, 0), (.03, 1), (.8, 0)], .8), .46, .30)
        for at in (.80, .86, 1.0): q = r.uniform(1700, 2400); add(x, modes([q, q * 2.32, q * 1.013], [.3, .14, .26], [1, .35, .7], .4, .0002), at, .28)
    else:                                                          # its own little bell tune
        add(x, rev(r, 1.4, [(0, 24), (1.4, 24)], (1, .6, .8), (130, 260, 390), 900, .3) * env([(0, .5), (1.2, .5), (1.4, 0)], 1.4), 0, .40)
        for at, m in ((0, "a5"), (.16, "e5"), (.32, "f#5"), (.48, "c#6"), (.72, "b5"), (.88, "a5")):
            f = float(hz(midi(m)))
            add(x, modes([f, f * 2.01, f * 3.9], [.45, .2, .08], [1, .4, .2], .55, .0004), at + .05, .55)
    return x


@fx("pick_driver", T, "Each driver has a little entrance.", 10, -19.5, 1, 150, 0, per="by driver",
    real=((.3, 1.5), (90, 2700), (0, 1.1), (.01, 1.2), "a different character each time"),
    note="1 Nana Nitro, 2 Captain Crumbs, 3 Big Tuna, 4 DJ Coconut, 5 Pinchy, 6 Professor Puddle, 7 Tina Torque, 8 Lucky Lou, 9 Sir Floats, 10 Kevin. A new one cuts the last one")
def _(r, i):
    d = 1.2
    x = np.zeros(secs(d))

    def v(at, vowels, pitch, l, small_=1.1, g=1.0, breath=.15, rough=.012, trill=.0, thz=20):
        k = len(vowels) - 1
        y = say(r, [(l * j / max(k, 1), c) for j, c in enumerate(vowels)], [(l * a, f) for a, f in pitch], [(0, 0), (.02, 1), (l * .7, .8), (l, 0)], l, small_, breath, rough, trill=trill, trill_hz=thz)
        add(x, lp(y, 5200, 1), at, g)
    if i == 0:                                                     # hee hee! and a click of the goggles
        for k in range(3): v(.13 * k, "ii", [(0, 440 + 40 * k), (.4, 560 + 50 * k), (1, 420)], .12, 1.08, .8, .25, .03, .2, 30)
        v(.44, "iaa", [(0, 420), (.35, 700), (1, 480)], .42, 1.08, 1, .2, .03, .25, 27)
        add(x, click(r, 1200), .95, .6)
    elif i == 1:                                                   # aye aye
        add(x, _caw(r, 780, .22, .25), 0, .9)
        add(x, _caw(r, 880, .34, .25), .27, 1)
        add(x, ship_bell(1175), .68, .5)
    elif i == 2:                                                   # ho ho, and the reel runs out
        v(0, "oo", [(0, 120), (.3, 150), (1, 105)], .22, .8)
        v(.26, "oo", [(0, 112), (.3, 140), (1, 90)], .28, .8)
        for k in range(22): add(x, click(r, 1500), .55 + .45 * (k / 22) ** .8, .28)
    elif i == 3:                                                   # coconut knocks on the beat
        for at, q in ((0, 520), (.15, 700), (.225, 700), (.375, 520), (.45, 880), (.60, 520)):
            add(x, modes([q, q * 1.62], [.08, .05], [1, .6], .15, .0008), at, .9)
        for at in (0, .30, .60): add(x, kick(1), at, .8)
        add(x, clap(1), .15, .6); add(x, clap(2), .45, .6)
        v(.66, "ei", [(0, 260), (.3, 380), (1, 290)], .26, 1.05)
    elif i == 4:                                                   # claws like castanets
        for k, at in enumerate((0, .10, .20, .26, .32, .48, .58)):
            q = 1350 * (1, 1.12)[k % 2]
            add(x, modes([q, q * 1.5, q * 2.2], [.04, .03, .02], [1, .7, .3], .08, .0003), at, (.7, .7, .8, .8, .8, 1, 1.1)[k])
        v(.62, "aa", [(0, 520), (.2, 760), (1, 640)], .16, 1.6, .5)
    elif i == 5:                                                   # talks inside his helmet
        y = say(r, [(0, "e"), (.15, "u"), (.3, "e"), (.55, "a")], [(0, 210), (.15, 290), (.3, 220), (.55, 260)], [(0, 0), (.04, 1), (.2, .5), (.3, 1), (.55, 0)], .55, 1.0, .1)
        add(x, lp(y, 750) * (.6 + .4 * np.sin(TAU * 11 * tline(.55))), 0, 1.3)
        add(x, bubbles(r, .9, 320, .0018, .007), .1, 1.8)
        add(x, plop(r, 300, .15, 2.0), .85, .7)
    elif i == 6:                                                   # tape, wrench, done
        t = bp(white(r, secs(.26)), 900, 4200, 1) * (.4 + .6 * (np.sin(TAU * 90 * tline(.26)) > 0)) * env([(0, .2), (.22, 1), (.26, 0)], .26)
        add(x, t, 0, .50)
        for k in range(6): add(x, click(r, 900), .34 + .045 * k, .6)
        v(.68, "@a", [(0, 250), (.3, 340), (1, 260)], .24, 1.12)
    elif i == 7:                                                   # click, and another photo of the same palm
        for at in (0, .42):
            add(x, click(r, 1700), at, .8); add(x, click(r, 1200), at + .07, .7)
            add(x, bp(pink(r, secs(.2), -.3), 1500, 3500) * np.sin(np.pi * tline(.2) / .2), at + .10, .12)
        v(.62, "uou", [(0, 230), (.35, 390), (1, 250)], .42, 1.0, .9, .25)
    elif i == 8:                                                   # a knight in rubber armour
        add(x, metal(r, 420, 2200, 8, .16, .4, .0008), 0, .7)
        v(.16, "aa", [(0, 170), (.3, 215), (1, 160)], .2, .92)
        v(.40, "aa", [(0, 180), (.3, 235), (1, 150)], .3, .92)
        add(x, squeak(r, [(0, 420), (.12, 640), (.25, 330)], .25, .2, 900), .74, .8)
    else:                                                          # uhh? ... crash
        v(0, "@@", [(0, 215), (.5, 200), (1, 330)], .42, 1.12, 1, .2)
        add(x, metal(r, 500, 2600, 9, .15, .3, .0008), .62, .6)
        for k in range(4): add(x, metal(r, 700, 2400, 5, .06, .12), .74 + .08 * k, .35 * .75 ** k)
        v(.98, "ui", [(0, 380), (1, 300)], .15, 1.12, .6)
    return verb(x, room(rng("beach hut"), .22, 3000, 5), .10)


@fx("pick_difficulty", T, "Easy, medium or hard.", 3, -19.5, 1, 100, 0, per="by difficulty",
    real=((.6, 2.0), (90, 1700), (0, .6), (.05, 1.6), "three guitar moods"), note="1 easy, 2 medium, 3 hard")
def _(r, i):
    d = 1.4
    x = np.zeros(secs(d))
    if i == 0:                                                     # a hammock
        add(x, chord((55, 59, 62, 67), 1.2, .5, .035, .3, .6, 2, .7), 0, .9)
        for k, m in enumerate(("g4", "d5")): add(x, marimba(midi(m), .5), .10 + .14 * k, .7)
    elif i == 1:                                                   # a surf strum
        add(x, chord("em", 1.2, .85, .010, .5), 0, 1.1)
        add(x, clap(1), .19, .7); add(x, clap(2), .38, .7)
        add(x, kick(1), 0, .8)
    else:                                                          # somebody big is coming
        add(x, lick([(0, "e2", .14), (.15, "e2", .14), (.30, "a#2", .16), (.48, "a2", .8, 1)], 1.4, .4, .5, 2.4), 0, 1.2)
        for at in (0, .30, .48): add(x, _thunk(r, .4, .85), at, .9)
        add(x, giant(r, [(0, "u"), (.3, "a")], [(0, 85), (.3, 70)], [(0, 0), (.04, 1), (.3, 0)], .3), .78, .35)
    return x


@fx("garage_buy", T, "You pay garage points and a part gets better.", 4, -18.5, 1, 150, 0, per="by part",
    real=((.9, 2.0), (150, 2200), (0, 1.0), (.03, 1.6), "a workshop"), note="1 engine, 2 suspension, 3 tires, 4 armor. The bar fills after 0.45 s", hits=(.45,))
def _(r, i):
    d = 1.6
    x = np.zeros(secs(d))
    for k in range(5):                                             # nuts, the garage points, drop into a tin
        q = (1650, 1900, 1500, 2100, 1750)[k]
        add(x, modes([q, q * 1.52, q * 2.3], [.07, .05, .03], [1, .6, .3], .12, .0005), .055 * k, .5)
    b = .45
    add(x, _thunk(r, .4, 1.3), b, 1.0)
    if i == 0:
        add(x, rev(r, .6, [(0, 45), (.2, 140), (.6, 60)], (1, .8, .95, .7)) * env([(0, .4), (.15, 1), (.6, 0)], .6), b + .05, .55)
    elif i == 1:
        add(x, boing(r, 125, .7, 10, .4), b, .75)
    elif i == 2:
        add(x, rubber(r, 105, .3, .4, .14, .3), b, 1.1)
        add(x, bp(pink(r, secs(.45), -.3), 700, 3200) * env([(0, 0), (.05, 1), (.42, .7), (.45, 0)], .45), b + .12, .28)
    else:
        for k in range(3): add(x, metal(r, 330, 2100, 9, .18, .4, .0008), b + .16 * k, .55)
    for k, m in enumerate(("d5", "g5", "b5")):
        add(x, marimba(midi(m), .5), b + .32 + .09 * k, .95)
        add(x, vibes(midi(m), .6), b + .32 + .09 * k, .4)
    return x


@fx("unlock_new", T, "A new car, driver, tower or map is yours.", 1, -14.5, 1, 0, 0, prio="high",
    real=((3, 4.6), (250, 1800), (.6, 2.0), (.2, 3.4), "a padlock, a drum and everybody cheering"), note="The padlock opens after 0.75 s. For a car or driver, play its own pick sound 2.6 s in. Turn the music down by 8 dB for 3.5 s", hits=(.75,))
def _(r, i):
    d = 4.0
    x = np.zeros(secs(d))
    for at in (0, .16, .28, .46, .56):                             # the padlock shakes
        add(x, metal(r, 620, 2700, 6, .07, .15, .0006), at, .40)
        add(x, click(r, 800), at, .3)
    b = .75
    add(x, click(r, 520), b, 1.4)
    add(x, _pop(r, .8), b, .9)
    add(x, _thunk(r, .5, 1.1), b, .8)
    for k in range(6): add(x, tom([0, 0, 4, 7, 9, 12][k], k, .5 + .07 * k), b + .10 + .06 * k, .7)
    c = b + .47
    add(x, chord("c", .7, .9, .008, .5), c, 1.2)
    add(x, kick(0), c, .9)
    add(x, chord((43, 50, 55, 59, 62, 67), 2.3, 1, .010, .7), c + .56, 1.5)
    add(x, _thunk(r, .6, .9), c + .56, 1.0)
    add(x, crash(2), c + .56, .5)
    add(x, lick([(0, "e4", .18), (.19, "g4", .18), (.38, "a4", .17), (.56, "d5", .5, -2), (1.10, "b4", .2), (1.30, "g4", .9)], 2.4, .5), c, .8)
    for k, m in enumerate(("g5", "b5", "d6", "g6")): add(x, vibes(midi(m), 1.3), c + .62 + .09 * k, .45)
    for k in range(3): add(x, clap(k, 1, 10), c + 1.10 + .19 * k, .75)
    for k in range(6):
        w, p, a, l = CHEER_[k]
        q = r.uniform(.75, 1.1)
        add(x, lp(say(r, w, [(t, f * q) for t, f in p], a, l, r.uniform(1.1, 1.4), .15), 3600, 1), c + .62 + r.uniform(0, .2), .20)
    return x


from effects import CHEER as CHEER_
