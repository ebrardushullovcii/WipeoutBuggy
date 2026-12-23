"""What the trick button does: one trick for each car. Belly flop and giant scoop follow art/car-tricks, the other three follow data/car_extras.csv."""
from effects import *
from effects import _thunk, _pop, _flap
from band import clap, tune
from bosses import quake
from drivers import slurp
from newcomers import small
from pets import chain
from racing import creak, people
from screens import rev
from weapons import rubber, tuba, whistle
from weapons2 import ratchet

T = "Car tricks"
BEAT = 60 / 160


@fx("trick_ready", T, "The trick button is ready again.", 1, -25, 1, 2000, 0, prio="high", real=((.3, .8), (500, 2500), (.01, .4), (.04, .7), "a finger tapping you on the shoulder"), note="2D, for all five cars. Quieter than boost_full, because it doesn't hurry")
def _(r, i):
    x = np.zeros(secs(.62))
    for k, m in enumerate((74, 79)): add(x, marimba(m, .4), .10 * k, 1.0); add(x, vibes(m, .45), .10 * k, .4)
    add(x, boing(r, 330, .25, 15, .3), .20, .30)
    return x


# ================================================================ belly flop (monster truck)

@fx("flop_falls", T, "Belly flop: ten tons of truck turn onto their belly in mid-air.", 2, -21, 1, 1000, 4, prio="high", real=((.5, 1.3), (200, 1900), (.3, 1.2), (.01, .9), "a wardrobe jumping off the ten metre board"), note="The moment the trick starts in the air. Cut it off in 0.02 s when flop_lands starts")
def _(r, i):
    d = 1.2
    x = np.zeros(secs(d))
    f = (1, 1.1)[i]
    add(x, whistle([(0, 1250 * f), (d, 330 * f)], d, .05, .01, r) * env([(0, 0), (.08, .6), (d, 1)], d), 0, .45)
    add(x, whoosh(r, d, 160, 900, .97, 1.2, -1.0), 0, 1.6); add(x, creak(r, .3, [(0, 60), (.3, 35)], (260, 560, 1100)), .02, .5)
    return x * env([(0, 1), (d - .05, 1), (d, 0)], d)


@fx("flop_lands", T, "Belly flop: SPLAT. A crater as wide as the truck is long.", 3, -14, 1, 800, 3, prio="high", real=((1.2, 2.8), (80, 1100), (0, .1), (.2, 2.4), "a whale on a car park"), note="When the truck hits the ground. Instead of monster_truck_land and monster_truck_weight. Turn the music down by 4 dB for 0.6 s")
def _(r, i):
    x = np.zeros(secs(2.2))
    f = (1, 1.07, .94)[i]
    add(x, bp(white(r, secs(.3)), 220, 2300, 1) * np.exp(-tline(.3) / .035), 0, 3.4); add(x, _thunk(r, .7, 1.05 * f), 0, 2.0); add(x, hp(quake(r, 1.4, 1.15 * f), 50, 2), 0, 1.6); add(x, splash(r, 5, .9, .7), 0, 1.0); add(x, rubber(r, 70 * f, .7, .05, .2, .3), 0, 1.4)
    add(x, metal(r, 300 * f, 2000, 12, .12, .4, .001), .01, .9)
    for k in range(20): add(x, bp(white(r, secs(.06)), 250, 1500, 1) * np.exp(-tline(.06) / .012), .30 + .065 * k * r.uniform(.8, 1.2), 1.4 * .95 ** k * r.uniform(.4, 1))      # clods of earth come down
    add(x, squeak(r, [(0, 420 * f), (.08, 600 * f), (.2, 380 * f)], .21, .2, 1100), .55, .5)                 # the horn, by itself
    return x


@fx("flop_judges", T, "Belly flop: three crabs pop up and hold up their cards. Ten. Ten. And a two.", 3, -21, 1, 1500, 0, prio="high", real=((1.0, 2.0), (400, 2700), (.1, 1.4), (.04, 1.7), "a jury that never agrees"), note="0.25 s after flop_lands, when the judges come up")
def _(r, i):
    x = np.zeros(secs(1.65))
    f = (1, 1.06, .95)[i]
    for k in range(3): add(x, _pop(r, 1.1 * f * 1.12 ** k), .02 + .07 * k, .9); add(x, boing(r, 260 * f * 1.12 ** k, .15, 16, .35), .03 + .07 * k, .3)
    low = i                                                        # it's never the same crab
    for k in range(3):
        at = .42 + .24 * k
        add(x, _flap(r, 1.5, .05), at - .03, .5); add(x, modes(np.array([700, 1220, 2050]) * f, [.03, .02, .014], [1, .7, .4], .07, .0003), at, .8)
        if k == (2, 1, 0)[low]: add(x, tuba(41, .30, .8, .7), at, .85)                                       # two
        else: add(x, vibes(83 + 3 * (k % 2), .6), at, .75); add(x, marimba(71 + 3 * (k % 2), .4), at, .9)
    add(x, people(r, .4, 5, lambda q: q.uniform(0, .1), 1.5, 1.9), 1.16, .35)
    return x


@fx("flop_judges_leave", T, "Belly flop: the judges go home, and the crater closes.", 2, -27, 1, 1500, 5, real=((.6, 1.3), (150, 1700), (0, .8), (.04, 1.1), "a jury with a bus to catch"), note="After about 4 s")
def _(r, i):
    x = np.zeros(secs(1.05))
    f = (1, 1.1)[i]
    for k in range(3): add(x, plop(r, 360 * f * .88 ** k, .10, .6), .02 + .09 * k, .9)
    add(x, crunch(r, .55, env([(0, 200), (.3, 900), (.55, 100)], .55), 200, 1300), .34, .9); add(x, _thunk(r, .25, 1.2 * f), .82, .6)
    return x


# ================================================================ the dropped scoop (ice cream truck)

@fx("scoop_falls", T, "The giant scoop: it slides off the truck and falls.", 2, -24.5, 1, 800, 4, real=((.8, 1.4), (300, 2300), (.02, 1.2), (.02, 1.2), "dessert, from above"), note="From the drop until it lands, 1.1 s from 6 m")
def _(r, i):
    x = np.zeros(secs(1.15))
    f = (1, 1.1)[i]
    add(x, plop(r, 210 * f, .2, 2.2), 0, 1.3); add(x, squeak(r, [(0, 420 * f), (.15, 620 * f)], .16, .3, 1100), .02, .5)
    add(x, whistle([(0, 1150 * f), (1.0, 380 * f)], 1.0, .06, .012, r) * env([(0, 0), (.1, .7), (1.0, 1)], 1.0), .12, .45)
    return x


@fx("scoop_lands", T, "The giant scoop lands. Serves 1.", 3, -19.5, 1, 800, 4, prio="high", real=((.7, 1.6), (130, 1700), (0, .8), (.05, 1.3), "a snowman falling on a trampoline"), note="When it touches the ground")
def _(r, i):
    x = np.zeros(secs(1.4))
    f = (1, 1.1, .92)[i]
    add(x, _thunk(r, .4, .95 * f), 0, 1.5); add(x, bp(foam(r, secs(.3), 120), 200, 1500) * np.exp(-tline(.3) / .07), 0, 1.7); add(x, plop(r, 130 * f, .25, .5), .01, 1.7); add(x, rubber(r, 95 * f, .4, .05, .12, .3), .02, .9)
    for k, m in enumerate((79, 84, 88)): add(x, vibes(m, .7), .32 + .07 * k, .5)
    for k in range(6): h = r.uniform(.85, 1.35); add(x, small(r, [(0, .34, "oa" if k % 2 else "uo", (1.0, 1.5, 1.3), 1)], 340 * h), .46 + .05 * k, .30)      # ooooh!
    return x


@fx("scoop_fight_loop", T, "The giant scoop: they lick, they pull, and nobody wants to share.", 1, -25.5, 1, loop=True, prio="high", note="In 3D on the scoop while they pull. Two pulls per second, like the clip")
def _(r, i):
    d = 6.0
    x = np.zeros(secs(d))
    for k in range(12): add_wrapped(x, bp(foam(r, secs(.24), 110), 250, 1300) * np.sin(np.pi * tline(.24) / .24), .5 * k, .55); add_wrapped(x, plop(r, r.uniform(150, 260), .14, .5), .5 * k + .22, .55)
    for k in range(20): add_wrapped(x, slurp(r, r.uniform(.10, .22)), d / 20 * k + r.uniform(0, .15), r.uniform(.25, .55))
    for k in range(18):
        f, l = r.uniform(240, 470), r.uniform(.14, .34)
        a, b = ("mi", "ma", "mo", "me")[r.integers(4)], "aoiu"[r.integers(4)]
        add_wrapped(x, lp(say(r, [(0, a[0]), (.05, a[1]), (l, b)], [(0, f), (l * .5, f * r.uniform(1.2, 1.6)), (l, f * r.uniform(.8, 1.2))], [(0, 0), (.02, 1), (l * .8, .8), (l, 0)], l, r.uniform(1.15, 1.4), .2), 3200), d / 18 * k + r.uniform(0, .2), r.uniform(.22, .45))
    return x


@fx("scoop_shrinks", T, "The giant scoop: a third of it is gone. It hops.", 2, -23, 1, 400, 0, per="step up", real=((.4, 1.0), (250, 2100), (.01, .5), (.04, .8), "a spoon in a very big sundae"), note="On each new stage. 1 for half eaten, 2 for nearly gone")
def _(r, i):
    x = np.zeros(secs(.85))
    f = (1, 1.28)[i]
    add(x, plop(r, 210 * f, .14, 2.2), 0, 1.4); add(x, boing(r, 230 * f, .35, 13, .4), .02, .6)
    for k in range(3): add(x, plop(r, r.uniform(260, 420) * f, .09, .5), .28 + .10 * k, .8)                  # three blobs
    add(x, marimba((67, 74)[i], .4), .02, .7)
    return x


@fx("scoop_bursts", T, "The giant scoop bursts. Serves 0.", 3, -18, 1, 800, 4, prio="high", real=((1.1, 2.2), (150, 1900), (0, .4), (.05, 1.9), "a snowball fight that lasted one second"), note="On the burst, everybody nearby falls over")
def _(r, i):
    x = np.zeros(secs(1.85))
    f = (1, 1.1, .92)[i]
    add(x, _pop(r, .4 * f), 0, 2.2); add(x, _thunk(r, .4, 1.0 * f), 0, 1.4); add(x, bp(foam(r, secs(.5), 120), 250, 2100) * np.exp(-tline(.5) / .10), 0, 1.8)
    for k in range(12): add(x, plop(r, r.uniform(160, 420) * f, .11, .5), .36 + .055 * k * r.uniform(.7, 1.3), .85 * .94 ** k); add(x, bp(white(r, secs(.05)), 250, 1500, 1) * np.exp(-tline(.05) / .008), .36 + .055 * k, .4 * .94 ** k)
    for k in range(4): h = r.uniform(.85, 1.3); add(x, small(r, [(0, .45, "o" + "aoue"[k], (1.5, 1.2, .9), 1)], 320 * h), .10 + .06 * k, .35)      # nooo
    add(x, _flap(r, 1.4, .05), 1.35, .6); add(x, modes([900, 1500], [.04, .03], [1, .5], .08, .0004), 1.42, .7)      # somebody corrects the flag
    return x


# ================================================================ the wheelie (motorcycle)

@fx("wheelie_up", T, "Wheelie: the front wheel leaves the ground.", 3, -20.5, 1, 500, 4, prio="high", real=((.7, 1.4), (200, 2300), (.05, 1.0), (.05, 1.2), "a very small bull"), note="When the front wheel comes up. Then wheelie_loop on top of the engine")
def _(r, i):
    d = 1.0
    x = np.zeros(secs(d + .1))
    f = (1, 1.08, .94)[i]
    y = rev(r, d, [(0, 70 * f), (.25, 165 * f), (.45, 150 * f), (d, 235 * f)], (1, .75), (150 * f, 330 * f, 620 * f), 1900, .6)[:secs(d)]
    add(x, y / (np.abs(y).max() + 1e-9) * env([(0, .3), (.2, 1), (.7, .8), (d, 0)], d), 0, 1.0); add(x, squeak(r, [(0, 1050 * f), (.22, 1500 * f)], .23, .12, 2100), .02, .5)
    add(x, boing(r, 150 * f, .4, 9, .4), .10, .5); add(x, svf(np.tanh(2 * np.sin(phase(glide([(0, 196), (.6, 784)], .6)))), glide([(0, 500), (.6, 2300)], .6), 2)[1] * env([(0, 0), (.5, 1), (.6, 0)], .6), .22, .22)
    return x


@fx("wheelie_loop", T, "Wheelie: as long as you balance, everything fires faster.", 1, -25, 1, loop=True, prio="high", note="3 s, two bars of the battle music. Pitch 1.0 at the start, up to 1.12 after 4 s: that's how you hear that you should come down")
def _(r, i):
    d = 8 * BEAT
    x = np.zeros(secs(d))
    s = BEAT / 2
    for k, m in enumerate((64, 71, 76, 71, 67, 74, 79, 74, 69, 76, 81, 76, 71, 78, 83, 78)):                 # a bicycle bell that has been to music school
        add_wrapped(x, marimba(m, .25), k * s, .8); add_wrapped(x, modes([float(hz(m + 24))], [.06], [1], .1, .0001), k * s, .22)
    for k in range(32): add_wrapped(x, modes([1750, 2700], [.012, .008], [1, .6], .03, .0002), k * s / 2, .5 if k % 4 else .9)
    t = tline(d); x += .10 * np.sin(TAU * 98 * t + .8 * np.sin(TAU * 2 * t / d * 4)) * (.7 + .3 * np.sin(TAU * 4 * t / d))
    return x


@fx("wheelie_down", T, "Wheelie: the front wheel is back on the road.", 3, -22, 1, 400, 5, real=((.2, .9), (150, 1900), (0, .1), (.03, .7), "a horse that has calmed down"), note="When he comes down on purpose")
def _(r, i):
    x = np.zeros(secs(.75))
    f = (1, 1.1, .92)[i]
    add(x, _thunk(r, .25, 1.4 * f), 0, 1.4); add(x, rubber(r, 170 * f, .3, .15, .09, .4), 0, 1.2); add(x, squeak(r, [(0, 1250 * f), (.12, 900 * f)], .13, .15, 2100), .01, .5); add(x, metal(r, 700 * f, 2500, 6, .05, .12, .0006), .02, .5)
    return x


@fx("wheelie_falls", T, "Wheelie: too long. He sits on the road, and the motorcycle sits on him.", 3, -19, 1, 1000, 4, prio="high", real=((1.0, 2.0), (200, 2300), (0, .7), (.05, 1.7), "a bicycle against a drum kit"), note="When you hold it too long and fall on your back")
def _(r, i):
    x = np.zeros(secs(1.7))
    f = (1, 1.08, .94)[i]
    add(x, whistle([(0, 700 * f), (.18, 1200 * f), (.3, 500 * f)], .3, .05, .01, r) * env([(0, 0), (.05, 1), (.3, .7)], .3), 0, .4)
    add(x, _thunk(r, .4, 1.0 * f), .30, 1.7); add(x, metal(r, 420 * f, 2500, 12, .12, .4, .0008), .30, 1.6); add(x, rubber(r, 150 * f, .3, .1, .1, .4), .32, .8)
    for k in range(6): add(x, modes(np.array([1, 1.5, 2.3]) * r.uniform(900, 1900), [.06, .04, .03], [1, .5, .3], .1, .0003), .45 + r.exponential(.15), .5)
    y = rev(r, .7, [(0, 110 * f), (.3, 70 * f), (.7, 25 * f)], (1, .6), (150 * f, 330 * f, 620 * f), 1500, .6)[:secs(.7)]; add(x, y / (np.abs(y).max() + 1e-9) * env([(0, 1), (.7, 0)], .7), .55, .5)      # putt, putt, p...
    add(x, modes([float(hz(83)), float(hz(95))], [.35, .15], [1, .4], .5, .0002), 1.22, .5)                  # the bell
    return x


# ================================================================ the hammer throw (tow truck)

@fx("hammer_spins", T, "Hammer throw: the tow truck spins on the spot, with everybody on its chain. Faster. Faster!", 2, -17, 1, 1500, 0, prio="high",
    real=((1.8, 2.2), (150, 1900), (1.0, 2.0), (.01, 1.2), "a carousel that has lost its brakes"), note="The 2 s of spinning, then hammer_throw. If the spin takes longer or shorter, change the pitch by the same factor")
def _(r, i):
    d = 2.0
    x = np.zeros(secs(d))
    f = (1, 1.06)[i]
    rate = glide([(0, 1.3), (d, 6.5)], d)                          # turns a second
    w = .5 + .5 * np.sin(phase(rate))
    e = env([(0, .25), (1.8, 1), (d, 1)], d)
    x += svf(pink(r, secs(d), -.5), 300 + 900 * w * e, 1.6)[1] * (.25 + .75 * w) * e * 2.0
    y = rev(r, d, [(0, 40 * f), (d, 120 * f)], (1, .8, 1, .7), (110, 220, 400), 1100, .5)[:secs(d)]; x[:len(y)] += y / (np.abs(y).max() + 1e-9) * .5 * e[:len(y)]
    add(x, chain(r, 1.9, 60), .04, .5)
    for k in range(5):
        h = f * (1, 1.25, .85, 1.12, .95)[k]
        v = lp(say(r, [(0, "u"), (1.0, "a"), (d - .1, "i")], [(0, 220 * h), (1.0, 380 * h), (d - .1, 620 * h)], [(0, 0), (.2, .7), (d - .15, 1), (d - .1, .9)], d - .1, 1.25, .2), 3000)
        x[:len(v)] += v * (.35 + .65 * (.5 + .5 * np.sin(phase(rate) + 1.25 * k)))[:len(v)] * .17
    add(x, squeak(r, [(0, 700 * f), (1.8, 1300 * f)], 1.8, .3, 1900), .1, .15)
    return x * env([(0, 0), (.02, 1), (d - .06, 1), (d, 0)], d)


@fx("hammer_throw", T, "Hammer throw: and he lets go. New record.", 3, -16.5, 1, 800, 4, prio="high", real=((1.2, 2.6), (150, 2100), (0, .4), (.1, 2.2), "a hammer thrower with twelve hammers"), note="When the chain lets go")
def _(r, i):
    x = np.zeros(secs(2.1))
    f = (1, 1.16, .87)[i]
    add(x, modes(np.array([420, 790, 1350, 2100]) * f, [.14, .10, .06, .04], [1, .8, .5, .3], .22, .0005), 0, 1.6); add(x, _pop(r, .5 * f), 0, 1.8); add(x, _thunk(r, .4, .95 * f), 0, 1.3)
    add(x, whoosh(r, .8, 260, 1900, .08, 1.1, -.8), 0, 2.0)
    for k in range(7): h = f * r.uniform(.8, 1.35); add(x, small(r, [(0, .85, "wa" + "oiueaoi"[k], (1.4, 1.9, 1.0), 1)], 340 * h) * 1, .02 + .04 * k, .30)
    for k in range((6, 4, 8)[i]): at = (.85, .72, .95)[i] + (.11, .19, .08)[i] * k; add(x, bp(white(r, secs(.08)), 280, 1600, 1) * np.exp(-tline(.08) / .014), at, .9 * .9 ** k); add(x, _thunk(r, .15, 1.8), at, .5 * .9 ** k)
    add(x, chain(r, .4, 45), .55, .35); add(x, vibes(79, 1.0), 1.55, .5); add(x, vibes(83, 1.0), 1.62, .5)
    return x


# ================================================================ crowd surfing (buggy)

@fx("crowdsurf_up", T, "Crowd surfing: the roof surfboard flips under the wheels, and up you go.", 3, -19.5, 1, 1000, 4, prio="high", real=((.8, 1.7), (250, 2300), (.05, 1.1), (.05, 1.4), "a singer jumping off the stage"), note="When the trick starts. Then crowdsurf_loop on the next beat")
def _(r, i):
    x = np.zeros(secs(1.4))
    f = (1, 1.07, .94)[i]
    add(x, modes(np.array([310, 590, 960]) * f, [.07, .05, .03], [1, .7, .4], .14, .0006), 0, 1.3); add(x, whoosh(r, .35, 300, 1500, .5, 1.3, -.8), .02, 1.0)
    add(x, modes(np.array([240, 450, 780]) * f, [.10, .07, .04], [1, .7, .4], .18, .0008), .32, 1.8); add(x, boing(r, 150 * f, .4, 10, .4), .33, .6)
    add(x, people(r, .8, 16, lambda q: q.uniform(0, .25)), .42, .65); add(x, lick([(0, "e4", .1), (.09, "g4", .1), (.18, "b4", .45, 2)], .9, .8), .38, .7)
    return x


@fx("crowdsurf_loop", T, "Crowd surfing: hundreds of hands carry you, and everybody sings along.", 1, -21, 1, loop=True, prio="high", note="6 s, four bars of the battle music, start it on a beat. While it runs, turn wheels and engine down by 4 dB: they aren't touching the road")
def _(r, i):
    d = 16 * BEAT
    x = np.zeros(secs(d))
    for e in tune("e4 - g4 - b4 - - g4 | a4 - - - g4 - e4 - | d4 - g4 - b4 - - d5 | b4 - - - . . . ."):      # oh-oh-oh, our own
        l = e["len"] * BEAT * .92
        for k in range(7):
            q = float(hz(e["n"] + (0, 0, 12, 0, 12, -12, 0)[k])) * r.uniform(.985, 1.015)
            add_wrapped(x, lp(say(r, [(0, "o"), (l, "o")], [(0, q * .94), (.06, q), (l, q)], [(0, 0), (.04, 1), (l * .85, .9), (l, 0)], l, r.uniform(1.0, 1.4), .22), 2600), e["b"] * BEAT + r.uniform(0, .02), .15)
    for k in range(8): add_wrapped(x, lp(clap(k, 1, 12), 3400), (2 * k + 1) * BEAT, .75)
    for k in range(70): add_wrapped(x, modes(np.array([280, 520, 900]) * r.uniform(.85, 1.2), [.025, .018, .012], [1, .6, .3], .05, .001), r.uniform(0, d), .35 * r.uniform(.4, 1))      # hands on the board
    x += .35 * loop_of(lambda s: bp(foam(r, secs(s), 60, .5, -.9), 300, 1500), d, .5)
    return x


@fx("crowdsurf_down", T, "Crowd surfing: they put you down. Applause, and a few flat surfers.", 3, -20.5, 1, 1000, 4, prio="high", real=((.8, 1.9), (200, 2300), (0, .8), (.05, 1.6), "the end of a concert"), note="When the car touches the ground again")
def _(r, i):
    x = np.zeros(secs(1.65))
    f = (1, 1.07, .94)[i]
    add(x, _thunk(r, .35, 1.1 * f), 0, 1.5); add(x, modes(np.array([240, 450, 780]) * f, [.08, .06, .04], [1, .7, .4], .15, .0008), 0, 1.3); add(x, rubber(r, 120 * f, .3, .1, .1, .4), .02, .8)
    add(x, people(r, 1.1, 18, lambda q: q.uniform(0, .4)), .15, .65)
    for k in range(8): add(x, clap(k + 9 * i, 1, 5), .25 + .13 * k * r.uniform(.8, 1.2), .5 * .93 ** k)
    return x
