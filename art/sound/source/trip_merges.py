"""Road Trip's own twelve merges. Each one is a small scene with a beginning and an end. Those may be loud, and what is in between may not.
Times come from the Weapon*.cpp files."""
from effects import *
from effects import _thunk, _pop
from bosses import diesel, horns
from clamantha import register
from drivers2 import piano
from enemies import honk
from gouda import burp
from loot import coins, teeth
from racing import creak, people
from sublet import pot
from trip_arms import bell_, eek, phone, spring, steel, whee
from weapons import _wind, rubber, whistle
from weapons2 import gurgle
from weapons3 import spook
from water import plop, splash
from steady import corn

M = "Road Trip: merges"
LAUGH = []
for w, h in (("a", 1.0), ("e", 1.2), ("i", 1.45), ("o", .8), ("a", 1.3)):                       # ha ha ha, each in a throat of its own
    n = 5; l = .15
    LAUGH.append(([(0, w), (n * l, "@")], [(k * l + q, 215 * h * (1.25 - .07 * k) * u) for k in range(n) for q, u in ((0, 1.12), (.10, .92))],
                  [(k * l + q, u * (1 - .13 * k)) for k in range(n) for q, u in ((0, 0), (.015, 1), (.07, .7), (.11, 0))] + [(n * l, 0)], n * l))


# ================================================================ Grand finale

@fx("trip_finale_lands", M, "Grand finale: the piano lands, on its feet for once.", 1, -19.5, 1, 300, 3, prio="high", real=((.7, 1.9), (70, 1800), (0, .06), (.1, 1.7), "a concert grand that was delivered"), note="0.7 s after it was called")
def _(r, i):
    x = np.zeros(secs(1.4)); add(x, _thunk(r, .5, (.8, .74)[i]), 0, .9); add(x, piano(r, (31, 38, 43, 50), 1.3), .005, .5); add(x, steel(r, 1.2, .5, .3), .01); add(x, creak(r, .2, [(0, 60), (.2, 30)]), .25, .4)
    return x


@fx("trip_finale_beat", M, "Grand finale: a beat of the concert. One chord with both hands, and everybody jumps.", 1, -22, 3, 120, 0, real=((.3, .9), (150, 2000), (0, .05), (.1, .8), "a saloon piano"), note="Every 0.375 s. The code plays the riff with the pitch")
def _(r, i):
    x = np.zeros(secs(.62)); add(x, piano(r, (43, 59, 62, 67), .6), 0, .5); add(x, piano(r, (71, 79), .5), .006, .7); add(x, _thunk(r, .18, 1.1), 0, .35)
    return x * env([(0, 1), (.4, .8), (.62, 0)], .62)


@fx("trip_finale_end", M, "Grand finale, Bring the House Down: the last chord, and the disco ball falls on it.", 2, -15.5, 1, 500, 0, prio="high", real=((1.4, 2.8), (150, 3000), (0, .3), (.2, 2.6), "the last night of a very good bar"), note="Instead of DiscoEnd")
def _(r, i):
    x = np.zeros(secs(2.3)); add(x, piano(r, (31, 43, 50, 55, 59, 62, 67, 79), 2.0), 0, .55); add(x, _thunk(r, .6, .65), .02, 1.5)
    add(x, shards(r, 1.5, 70, 1200, 5200, .14), .03, .75); add(x, steel(r, 1.3, .7, .5), .03)
    for k in range(3): add(x, modes([1568 * (1, 1.26, 1.5)[k], 3136 * (1, 1.26, 1.5)[k]], [.5, .2], [1, .25], .7, .0005), 1.1 + .09 * k, .22)
    return x


# ================================================================ Night bus

@fx("trip_night_horn", M, "Night bus: its horn. It sounded like this in 1963, and it hasn't stopped since.", 3, -22.5, 1, 500, 3, prio="high", real=((.9, 2.2), (150, 1500), (0, .9), (.1, 2), "a bus horn in a cathedral"), note="When the route starts")
def _(r, i):
    x = np.zeros(secs(1.3)); ns = ((45, 52, 56), (43, 50, 55), (47, 52, 57))[i]
    add(x, lp(horns(ns, 1.0, r, -1.5), 1700, 1) * env([(0, 0), (.25, 1), (.7, .8), (1, 0)], 1.0), 0, .8); f = float(hz(ns[2] + 12))
    add(x, spook(r, 1.2, [(0, f * .9), (.4, f * 1.06), (1.2, f * .8)]) * env([(0, 0), (.3, 1), (1.2, 0)], 1.2), .05, .30)
    return verb(x, room(rng("church"), 1.6, 2200), .5)[:secs(2.0)]


@fx("trip_night_loop", M, "Night bus: an engine that isn't there, and somebody hums along.", 1, -27.5, 1, loop=True, note="On the bus while it drives")
def _(r, i):
    def make(d):
        t = tline(d); x = lp(diesel(r, d, 16, .4)[:len(t)], 900, 1)
        return x * .8 + .30 * spook(r, d, [(0, 330), (d * .5, 392), (d, 330)]) * (.6 + .4 * np.sin(TAU * .5 * t)) + .25 * bp(pink(r, len(t), -.6), 300, 1200)
    return loop_of(make, 4.0, .6)


@fx("trip_night_stop", M, "Night bus: ding. Somebody pressed the button, and everybody gets off.", 4, -23, 2, 180, 0, real=((.6, 1.6), (500, 2600), (0, .1), (.1, 1.5), "the bell of an old bus, and the doors"), note="At every stop")
def _(r, i):
    x = np.zeros(secs(1.3)); q = (880, 988, 784, 1047)[i]
    add(x, modes([q, q * 2.01, q * 2.9], [.9, .4, .15], [1, .35, .1], 1.1, .0007), 0, .8); add(x, bp(white(r, secs(.28)), 900, 3000, 1) * env([(0, 0), (.02, 1), (.28, 0)], .28), .05, .35); add(x, _thunk(r, .3, 1.2), .0, .7)
    return x


# ================================================================ Pyramid scheme

@fx("trip_scheme_up", M, "Pyramid scheme: two more are in. Plink plink.", 1, -23.5, 2, 90, 0, real=((.2, .8), (600, 3000), (0, .15), (.05, .7), "coins on a counter"), note="For every new row, 0.24 s apart. The code climbs with the pitch")
def _(r, i):
    x = np.zeros(secs(.5)); f = 1
    for k in range(2): add(x, modes(np.array([784, 1568, 2360]) * f * (1, 1.26)[k], [.22, .12, .05], [1, .4, .15], .35, .0006), .07 * k, .8)
    add(x, _pop(r, 1.4), 0, .2)
    return x


@fx("trip_scheme_down", M, "Pyramid scheme: a whole row finds out.", 4, -22.5, 2, 80, 3, real=((.2, .8), (250, 2600), (0, .15), (.05, .7), "a house of cards made of wood"), note="From the bottom up, 0.13 s apart. The code falls with the pitch")
def _(r, i):
    x = np.zeros(secs(.45))
    for k in range(4): f = (620, 560, 500, 450)[k] * r.uniform(.95, 1.05); add(x, modes([f, f * 2.4, f * 4.1], [.07, .04, .02], [1, .5, .2], .15, .0008), .028 * k, .8)
    add(x, _thunk(r, .25, 1.3), 0, .5); add(x, people(r, .4, 2, lambda q: q.uniform(0, .05), 1, 1.4, [([(0, "o"), (.2, "u")], [(0, 330), (.2, 200)], .22)]), .02, .25)
    return x


@fx("trip_scheme_pays", M, "Pyramid scheme, The Top Pays: ka-ching, and this time for everybody below as well.", 2, -18, 1, 250, 2, prio="high", real=((.8, 1.8), (400, 3200), (0, .5), (.1, 1.6), "the day the bank closes"), note="When the row at the top falls")
def _(r, i):
    x = np.zeros(secs(1.5)); f = (1, 1.06)[i]
    add(x, _thunk(r, .5, .9), 0, .5); add(x, register(r, f), .03, 1.9); add(x, register(r, f * 1.19), .20, .9)

    add(x, coins(r, 16, .7, 1100, 2600), .2, .5); add(x, whistle([(0, 900), (.55, 260)], .6, .04, .02, r), .35, .18)
    return x


# ================================================================ Conference call

@fx("trip_call_rings", M, "Conference call: five telephones, and every one of them is in a hurry.", 4, -25, 2, 200, 3, real=((.4, 1), (700, 3000), (0, .3), (.1, .9), "an office on Monday"), note="Every 0.42 s. The code lifts the pitch from ring to ring")
def _(r, i):
    x = np.zeros(secs(.85))
    for k in range(5): add(x, phone(r, .22, (.84, .94, 1, 1.12, 1.26)[(k + i) % 5], 20 + k), .018 * k, (.7, .5, .4, .4, .3)[k])
    return x


@fx("trip_call_ends", M, "Conference call, Bad Connection: all five hang up. Clack-clack-clack-clack-CLACK, and the line is dead.", 1, -17, 1, 400, 2, prio="high", real=((.7, 1.8), (200, 2600), (0, .4), (.1, 1.6), "a meeting that could have been a letter"), note="At the end, with the blast")
def _(r, i):
    x = np.zeros(secs(1.5))
    for k in range(5): f = (1, 1.15, .9, 1.06, .78)[k]; add(x, modes(np.array([310, 540, 900, 1500]) * f, [.06, .04, .03, .015], [1, .8, .5, .3], .15, .0006), .028 * k, (.7, .7, .7, .8, 1.8)[k])
    add(x, _thunk(r, .6, .75), .10, 1.6); add(x, phone(r, .18, .92), .11, .8); t = tline(.5)
    for k in range(3): add(x, lp(np.sin(TAU * 425 * tline(.13)), 1500) * env([(0, 0), (.01, 1), (.12, 1), (.13, 0)], .13), .62 + .24 * k, .20)          # beep, beep, beep
    return x


# ================================================================ Blockbuster

@fx("trip_cob_lands", M, "Blockbuster: a corn cob as tall as a house lands in the crowd.", 2, -18.5, 1, 300, 3, prio="high", real=((.6, 1.6), (70, 1500), (0, .08), (.1, 1.4), "a silo that fell over"), note="0.8 s after the shot")
def _(r, i):
    x = np.zeros(secs(1.2)); add(x, _thunk(r, .7, (.62, .57)[i]), 0, 1.6); add(x, rubber(r, 95, .5, .4, .25, .3), .0, .7); add(x, crunch(r, .5, 900, 300, 1700) * np.linspace(1, 0, secs(.5)), .02, .4)
    for k in range(6): add(x, corn(r, r.uniform(.5, .8)), .2 + .12 * k, .25)
    return x


@fx("trip_cob_pops", M, "Blockbuster: fat kernels go off, one after the other, until nobody can count them.", 10, -26.5, 4, 45, 9, often=True, real=((.05, .35), (250, 2600), (0, .05), (.01, .25), "popcorn the size of a pillow"), note="One for each kernel, few at first and then all of them")
def _(r, i):
    x = np.zeros(secs(.22)); f = .55 * 2 ** ((i * 3 % 10) / 12)
    add(x, corn(r, f), 0, 1.0); add(x, rubber(r, 330 * f, .12, .3, .05, .4), 0, .5)
    return x


@fx("trip_cob_blast", M, "Blockbuster, The Big Finish: the whole cob goes up.", 2, -16, 1, 400, 2, prio="high", real=((1, 2.4), (100, 2200), (0, .3), (.2, 2.2), "a cinema on fire, but tasty"), note="At the end")
def _(r, i):
    x = np.zeros(secs(1.9)); add(x, _thunk(r, .9, .55), 0, 1.9); add(x, _pop(r, .35), 0, 1.5); add(x, whoosh(r, 1.0, 180, 1300, .1, slope=-.9), 0, 1.5)
    for k in range(60): add(x, corn(r, r.uniform(.5, 1.3)), .02 + 1.5 * (k / 60) ** 1.8 + r.uniform(0, .03), .6 * (1 - .75 * k / 60))
    return x


# ================================================================ Pawn shop

@fx("trip_pawn_chomp", M, "Pawn shop: the old chest swallows whoever stands there. Chomp, gulp.", 7, -26, 2, 110, 7, often=True, real=((.15, .6), (180, 2200), (0, .1), (.04, .5), "a letterbox with an appetite"), note="Every time a chest lands, 0.38 s apart for each of them")
def _(r, i):
    x = np.zeros(secs(.45)); f = 2 ** ((i * 3 % 7) / 10 - .33)
    add(x, teeth(r, 620 * f), 0, 1.6); add(x, _thunk(r, .2, 1.4 * f), 0, .25); add(x, plop(r, 260 * f, .14, .55), .13, .45)
    return x


@fx("trip_pawn_burp", M, "Pawn shop, No Returns: it's full. Everything comes back, with a burp nobody will forget.", 3, -17.5, 1, 350, 3, prio="high", real=((.7, 1.7), (100, 1700), (0, .6), (.1, 1.5), "a chest that ate thirty people"), note="With the blast")
def _(r, i):
    x = np.zeros(secs(1.4)); f = (1, .88, 1.12)[i]
    add(x, burp(r, .85, [(0, 78 * f), (.2, 112 * f), (.6, 92 * f), (.85, 54 * f)]), 0, 1.3); add(x, _thunk(r, .5, .8), 0, .6); add(x, teeth(r, 480 * f), .95, .7)
    for k in range(7): q = r.uniform(400, 1500); add(x, modes([q, q * 1.7], [.07, .04], [1, .5], .15, .0008), .25 + .1 * k + r.uniform(0, .04), .35)
    return x


# ================================================================ Bathtub regatta

@fx("trip_regatta_starts", M, "Bathtub regatta: bang! The starter's pistol, the wave, and five captains.", 3, -19, 1, 300, 3, prio="high", real=((.9, 2), (200, 2400), (0, .5), (.1, 1.8), "the strangest sport at the seaside"), note="When the wave starts")
def _(r, i):
    x = np.zeros(secs(1.6)); add(x, _pop(r, (.8, .9, .72)[i]), 0, 1.7); add(x, bp(white(r, secs(.25)), 600, 3600, 1) * np.exp(-tline(.25) / .05), 0, .6)
    add(x, splash(r, 1.6, 1.3), .10, 1.0); add(x, whoosh(r, 1.3, 250, 1300, .35), .1, .9)
    for k in range(3): add(x, whee(r, (250, 310, 215)[(k + i) % 3], .6), .25 + .12 * k, .20)
    return x


@fx("trip_regatta_ends", M, "Bathtub regatta, Photo Finish: five tubs tip over in a row, and somebody takes the picture.", 2, -17.5, 1, 400, 2, prio="high", real=((1, 2.2), (150, 2400), (0, .7), (.2, 2), "a plumber's nightmare"), note="Where the race ends")
def _(r, i):
    x = np.zeros(secs(1.9))
    for k in range(5): at = .06 * k; f = (1, 1.12, .9, 1.2, .84)[k]; add(x, modes(np.array([190, 415, 700, 1090]) * f, [.5, .3, .18, .1], [1, .6, .35, .2], .8, .001), at, .5)
    add(x, _thunk(r, .6, .7), 0, 1.5); add(x, splash(r, 2.0, 1.2), .03, 1.1); add(x, gurgle(r, .7, 170, 380, 10), .75, .5)
    add(x, modes([1500, 2600], [.03, .02], [1, .6], .08, .0004), 1.35, .4); add(x, modes([1100, 2100], [.03, .02], [1, .6], .08, .0004), 1.41, .35)
    return x


# ================================================================ Garage sale

@fx("trip_sale_loop", M, "Garage sale: a whirlwind with somebody's whole garage in it.", 1, -24, 1, loop=True, note="On the whirlwind")
def _(r, i):
    d = 4.0
    x = loop_of(lambda q: _wind(r, q, 2.0, 300, 800) * 1.5, d, .5)
    for k in range(20):
        f = 260 * 5 ** r.random(); add_wrapped(x, modes([f, f * 1.6, f * 2.7], [.11, .06, .03], [1, .6, .3], .2, .001), .2 * k + r.uniform(0, .06), .30 * r.uniform(.5, 1))
    add_wrapped(x, bell_(r), 1.1, .16); add_wrapped(x, spring(r, 1.2, .3, .3), 2.6); add_wrapped(x, honk(r, 400, .1, 1, .2), 3.3, .07)
    return x


@fx("trip_sale_lands", M, "Garage sale: something from the whirlwind comes down on somebody. Could be a pot, a bell or a boot.", 8, -23.5, 2, 80, 8, often=True, real=((.15, .7), (200, 2800), (0, .08), (.03, .6), "the shelf above the workbench"), note="Twelve of them within half a second when the wind lets go")
def _(r, i):
    x = np.zeros(secs(.5)); add(x, _thunk(r, .2, 1.5), 0, .3)
    add(x, (lambda: pot(r, 1.1) * .6, lambda: steel(r, 1.9, .4, .8), lambda: spring(r, 1.3, .3, .9), lambda: bell_(r) * .7, lambda: modes([330, 560, 890], [.09, .06, .03], [1, .6, .3], .2, .001), lambda: rubber(r, 210, .2, .3, .1, .3),
            lambda: steel(r, 2.6, .35, .7), lambda: shards(r, .4, 9, 900, 3000, .07))[i](), 0, .9)
    return x


@fx("trip_sale_clears", M, "Garage sale, Clearance: the wind lets go. For a moment it's very quiet, and then it isn't.", 1, -20, 1, 400, 3, real=((.6, 1.5), (200, 2200), (0, .6), (.1, 1.4), "a very big cork"), note="When the whirlwind ends. Its things land 0.55 s later")
def _(r, i):
    x = np.zeros(secs(1.1)); add(x, _pop(r, .5), 0, 1.3); add(x, whoosh(r, .9, 300, 1900, .25), .0, 1.6); add(x, _thunk(r, .5, .8), 0, 1.0); add(x, lp(whistle([(0, 500), (.5, 1300)], .5, .05, .01, r), 3000), .03, .15)
    return x


# ================================================================ Swiss cheese

@fx("trip_cheese_opens", M, "Swiss cheese: the road turns into cheese. Blop, blop, blop, one hole after the other.", 2, -22, 1, 300, 4, real=((.5, 1.3), (120, 1500), (0, .5), (.1, 1.1), "a fondue that is thinking"), note="When the holes open")
def _(r, i):
    x = np.zeros(secs(1.0))
    for k in range(7): add(x, plop(r, (170, 205, 150, 235, 190, 265, 215)[(k + i) % 7], .2, 1.9), .07 * k, .8)
    add(x, squeak(r, [(0, 260), (.3, 340)], .35, .2, 900), .15, .25); add(x, eek(r, 660, .13, 1.4), .68, .4)
    return x


@fx("trip_cheese_pop", M, "Swiss cheese: in at one hole and out of another. Shlup... pop!", 8, -24, 2, 110, 7, often=True, real=((.15, .6), (180, 2000), (0, .3), (.03, .5), "a cork that changed its mind"), note="When somebody falls in, at most one in 0.11 s")
def _(r, i):
    x = np.zeros(secs(.42)); f = 2 ** ((i * 3 % 8) / 10 - .35)
    add(x, squeak(r, [(0, 420 * f), (.10, 250 * f)], .11, .4, 800), 0, .35); add(x, _pop(r, .8 * f), .12, .8); add(x, plop(r, 300 * f, .18, 2.1), .12, .8)
    return x


# ================================================================ Wild goose chase

@fx("trip_geese_honk", M, "Wild goose chase: nine geese, and all of them know the way.", 4, -22, 1, 600, 4, real=((.7, 1.7), (400, 2200), (0, 1.0), (.05, 1.6), "a flock over your head"), note="When the flock comes and at every turn, about every 2 s")
def _(r, i):
    x = np.zeros(secs(1.3))
    for k in range(9): f = (430, 520, 380, 610, 470, 560, 410, 500, 650)[(k + 2 * i) % 9]; add(x, lp(honk(r, f, r.uniform(.10, .22), 1, .5), 3400 - 180 * k, 1), .105 * k + r.uniform(0, .05), (1, .5, .6, .35, .6, .4, .5, .3, .35)[k])
    return x


@fx("trip_geese_loop", M, "Wild goose chase: eighteen wings just above the road.", 1, -25, 1, loop=True, note="On the flock")
def _(r, i):
    d = 2.4; x = np.zeros(secs(d))
    for k in range(5):
        n = (8, 9, 10, 9, 8)[k]
        for j in range(n):
            w = .16; add_wrapped(x, bp(pink(r, secs(w), -.5), 250 + 60 * k, 1300 + 120 * k) * np.sin(np.pi * tline(w) / w) ** 2, d * j / n + .05 * k, 1.0 - .12 * k)
    for at, f in ((.35, 470), (.9, 520), (1.02, 430), (1.75, 560)): add_wrapped(x, lp(honk(r, f, .1, 1, .3), 2600), at, .16)
    return x


# ================================================================ Moving house

@fx("trip_house_loop", M, "Moving house: the chair ride at the fair. An organ that has been going round for a hundred years.", 1, -26, 1, loop=True, note="On the car while the furniture flies around it. A waltz in G, 12 s")
def _(r, i):
    b = .25; d = 48 * b; x = np.zeros(secs(d))                          # 16 bars of three
    bass = (43, 43, 50, 50, 50, 50, 43, 43, 48, 48, 43, 43, 50, 50, 43, 43); up = {43: (59, 62, 67), 50: (60, 62, 66), 48: (60, 64, 67)}
    tune = (71, 74, 79, 78, 76, 74, 72, 76, 74, 69, 0, 0, 66, 69, 74, 72, 71, 69, 71, 74, 71, 67, 0, 0, 72, 76, 79, 84, 79, 76, 74, 79, 83, 79, 74, 71, 72, 71, 69, 74, 72, 66, 67, 71, 74, 79, 0, 0)
    def pipe(n, l, v):
        t = tline(l); ph = phase(hz(n) * 2 ** (.10 * np.sin(TAU * 6 * t) / 12)); return (np.sin(ph) + .4 * np.sin(2 * ph) + .22 * np.sin(3 * ph) + .10 * np.sin(4 * ph) + .05 * white(r, len(t))) * env([(0, 0), (.02, 1), (l - .04, .85), (l, 0)], l) * v
    for k, n in enumerate(bass):
        add_wrapped(x, pipe(n, .24, .55), 3 * b * k)
        for q in (1, 2):
            for m in up[n]: add_wrapped(x, pipe(m, .12, .13), b * (3 * k + q))
    for k, n in enumerate(tune):
        if n: add_wrapped(x, pipe(n, .23 if k % 3 < 2 else .2, .42), b * k); add_wrapped(x, pipe(n + 12, .2, .10), b * k)
    for k in range(16): add_wrapped(x, bell_(r), 3 * b * k, .05)
    return lp(x, 4200, 1)


# ================================================================ Couch potato

@fx("trip_tv_laughs", M, "Couch potato: whatever is on TV, the audience loves it.", 5, -24.5, 1, 4000, 4, real=((1, 2.6), (400, 2400), (0, 1.3), (.2, 2.4), "laughter from 1974, out of a small loudspeaker"), note="Now and then, at most every 6 s")
def _(r, i):
    d = 2.1
    x = people(r, d, 22, lambda q: q.exponential(.28), .75, 1.6, LAUGH, 3600)
    x = x + .5 * people(r, d, 3, lambda q: q.uniform(.5, .9), 1.4, 1.9, LAUGH, 3600)
    for k in range(26 if i % 2 else 0): add(x, bp(white(r, secs(.04)), 700, 2600, 1) * np.exp(-tline(.04) / .007), r.uniform(.6, 1.8), .25)
    x = np.tanh(1.6 * bp(x / (np.abs(x).max() + 1e-9), 380, 3000)) * env([(0, 0), (.15, 1), (1.3, .9), (d, 0)], d)
    return x
