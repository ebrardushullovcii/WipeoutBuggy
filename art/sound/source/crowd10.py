"""The ten new enemies, docs/new-enemies.md. Their models weren't there yet when this was made, so the times are the seconds of that plan.
The ones you have to hear come first: a lullaby, melons, somebody on your car, and twins who wake each other up."""
from effects import *
from effects import _thunk, _pop, _flap
from band import snare
from bosses import quake
from handbag import stuff
from newcomers import raspberry, small
from racing import creak, people
from supers3 import music_box
from weapons import rubber, tuba, whistle
from weapons2 import ratchet

E = "Enemies"
BEAT = 60 / 160


def pluck(m, d=.5, v=1.0):
    """A ukulele that is much too small."""
    f = float(hz(m))
    return modes([f, 2 * f, 3 * f, 4.02 * f], [.22, .12, .07, .04], [1, .5, .28, .12], d, .0008) * v


def croon(r, notes, f_small=1.02, v=1.0):
    """notes: (start, length, midi, vowel). A man who is moved by his own voice."""
    x = np.zeros(secs(max(a + l for a, l, *_ in notes) + .1))
    for at, l, m, c in notes:
        f = float(hz(m))
        t = tline(l)
        y = say(r, [(0, "m"), (.05, c), (l, c)], [(0, f * .94), (.10, f), (l * .5, f * 1.004), (l, f * .985)], [(0, 0), (.06, 1), (l * .8, .9), (l, 0)], l, f_small, .16, .006, trill=.12, trill_hz=5.4, open_q=.66)
        add(x, y, at, v)
    return lp(x, 2700)


# ================================================================ the lullaby singer

@fx("lullaby_song", E, "The lullaby singer: three seconds of the softest song in the world. If he gets to the end, your tower is asleep.", 3, -18.5, 1, 1000, 0, prio="high",
    real=((2.8, 3.3), (250, 1900), (.05, 3.0), (.05, 3.1), "a crooner with a very small guitar"), note="Exactly the 3.0 s of his song, in 3D on him, up to 120 m: you have to hear this one. Stop it in 0.05 s when he's interrupted and play lullaby_broken. The long high note begins at 2.2 s")
def _(r, i):
    d = 3.0
    x = np.zeros(secs(d + .15))
    q = .55                                                        # slower than everything else in this game
    ch = ((67, 71, 74), (64, 67, 71), (60, 64, 67), (62, 66, 69))
    for k in range(5):
        for j, m in enumerate(ch[k % 4]): add(x, pluck(m + 12, .6), q * k + .035 * j, .40)
    mel = (((0, .5, 71, "u"), (.55, .5, 74, "a"), (1.10, .3, 72, "o"), (1.42, .65, 71, "a"), (2.2, .85, 79, "u")), ((0, .5, 74, "o"), (.55, .5, 71, "a"), (1.10, .3, 69, "u"), (1.42, .65, 67, "o"), (2.2, .85, 78, "u")), ((0, .5, 67, "a"), (.55, .5, 71, "o"), (1.10, .3, 74, "u"), (1.42, .65, 76, "a"), (2.2, .85, 81, "u")))[i]
    add(x, croon(r, [(a, l, m - 12, c) for a, l, m, c in mel]), 0, 1.0)
    for a, l, m, c in mel: add(x, music_box(m + 12, .8), a, .14)
    return x * env([(0, 1), (d, 1), (d + .15, 0)], d + .15)


@fx("lullaby_broken", E, "The lullaby singer is interrupted. Twang. He has to start again.", 4, -21, 1, 600, 5, prio="high", real=((.4, 1.1), (300, 2500), (0, .5), (.03, .9), "a ukulele sat on by its owner"), note="When he's hit hard, stunned, frozen or pushed away while he sings")
def _(r, i):
    x = np.zeros(secs(.9))
    f = (0, 3, -3, 5)[i]
    for k, m in enumerate(((67, 70, 73, 78), (78, 73, 70), (67, 73), (70, 67, 78, 73, 79))[i]): add(x, pluck(m + f, .4), .008 * k, 1.0)
    t = tline(.3); add(x, np.sin(phase(glide([(0, 740), (.3, 260)], .3))) * np.exp(-t / .09), .02, .5)
    add(x, small(r, [(0, (.3, .2, .42, .25)[i], "@" + "eaoi"[i], (1.3, 1.1), 1)], (210, 240, 190, 225)[i], 1.05), (.24, .18, .3, .34)[i], .8)
    return x


@fx("lullaby_sleeps", E, "A tower falls asleep. A very big yawn, and a nightcap.", 3, -18.5, 1, 800, 3, prio="high", real=((1.2, 2.3), (120, 1700), (.2, 1.2), (.05, 1.9), "a lighthouse at bedtime"), note="In 3D on the tower and quietly for everybody, on the last note. Then lullaby_snore_loop on the tower")
def _(r, i):
    x = np.zeros(secs(1.95))
    f = (1, 1.12, .9)[i]
    y = say(r, [(0, "@"), (.5, "a"), (1.15, "u")], [(0, 130 * f), (.45, 215 * f), (1.15, 78 * f)], [(0, 0), (.25, .8), (.5, 1), (1.15, 0)], 1.15, .75, .4, trill=.15, trill_hz=6)
    add(x, lp(y, 1900), 0, 1.0); add(x, _flap(r, .9, .1), 1.05, 1.0); add(x, plop(r, 520, .08, 1.7), 1.18, .5)
    t = tline(.7); add(x, np.sin(phase(glide([(0, 260), (.7, 85)], .7))) * env([(0, .7), (.7, 0)], .7), .95, .35)      # its motor runs down
    for k, m in enumerate((83, 79, 76)): add(x, music_box(m, .8), 1.20 + .14 * k, .30)
    return x


@fx("lullaby_snore_loop", E, "A tower is asleep and snores. Drive past to wake it up.", 1, -24, 2, loop=True, prio="high", note="In 3D on the sleeping tower for 12 s, up to 100 m, so you can find it. The second one at pitch 1.12")
def _(r, i):
    d = 5.0
    x = np.zeros(secs(d))
    for k in range(2):
        f = (1, 1.06)[k]
        y = say(r, [(0, "@"), (.95, "o")], [(0, 74 * f), (.65, 98 * f), (.95, 80 * f)], [(0, 0), (.4, .9), (.8, 1), (.95, 0)], .95, .72, .6, trill=.92, trill_hz=22)
        add_wrapped(x, lp(y, 1700), 2.5 * k + .05, 1.0)
        add_wrapped(x, whistle([(0, 640 * f), (.4, 960 * f), (.95, 520 * f)], .95, .05, .015, r) * env([(0, 0), (.2, 1), (.95, 0)], .95), 2.5 * k + 1.15, .32)
        for j, m in enumerate((79, 83, 86)): add_wrapped(x, music_box(m, .6), 2.5 * k + 1.25 + .22 * j, .14)      # z, z, z
    return x


@fx("lullaby_wakes", E, "The tower is awake again. Hm? What? I wasn't asleep!", 3, -19, 1, 500, 4, prio="high", real=((.6, 1.5), (200, 2300), (.05, .8), (.04, 1.2), "a night porter"), note="When you drive past, or after 12 s")
def _(r, i):
    x = np.zeros(secs(1.2))
    f = (1, 1.12, .9)[i]
    y = say(r, [(0, "@"), (.10, "aoe"[i]), (.3, "aeo"[i])], [(0, 150 * f), (.08, 310 * f), (.3, 210 * f)], [(0, 0), (.015, 1), (.3, 0)], .3, .82, .3); add(x, lp(y, 2300), .02, 1.0)
    add(x, _flap(r, 1.2, .06), .12, .7); t = tline(.4); add(x, np.sin(phase(glide([(0, 90), (.4, 300)], .4))) * env([(0, 0), (.3, 1), (.4, 0)], .4), .28, .45)
    for k, m in enumerate((74, 79, 83)): add(x, marimba(m, .4), .55 + .07 * k, .8); add(x, vibes(m, .5), .55 + .07 * k, .45)
    return x


@fx("lullaby_down", E, "The lullaby singer is beaten. His moon falls on him, he hugs it, and sleeps.", 2, -23, 1, 500, 5, real=((1.0, 2.1), (250, 1900), (0, 1.0), (.04, 1.8), "a stage light with a pillow"), note="When he's beaten")
def _(r, i):
    x = np.zeros(secs(1.75))
    f = (1, 1.08)[i]
    add(x, modes(np.array([392, 830, 1290]) * f, [.30, .18, .10], [1, .5, .3], .5, .0006), .0, 1.0); add(x, _thunk(r, .25, 1.4 * f), 0, 1.0)
    for k, m in enumerate((71, 67, 62)): add(x, pluck(m, .4), .20 + .09 * k, .6)
    add(x, croon(r, [(0, .7, 55, "u")]), .55, .7); add(x, lp(say(r, [(0, "@"), (.4, "o")], [(0, 95), (.4, 82)], [(0, 0), (.2, 1), (.4, 0)], .42, .95, .6, trill=.9, trill_hz=23), 1700), 1.25, .5)
    return x


# ================================================================ the melon dad

@fx("melon_throw", E, "The melon dad: one finger in the wind, a very long breath, and hup.", 4, -23, 1, 1000, 5, real=((.7, 1.6), (180, 1900), (.3, 1.1), (.04, 1.3), "a father at a barbecue"), note="In 3D on him, up to 90 m. The melon leaves his hands at 0.75 s, then melon_flies", hits=(.75,))
def _(r, i):
    x = np.zeros(secs(1.25))
    f = (1, 1.1, .92, 1.05)[i]
    add(x, small(r, [(0, .55, "mm", (1.0, 1.1, 1.35), 1)], 130 * f, .90, .3, 1100), .10, .6); add(x, _pop(r, 1.8), .02, .5)
    add(x, small(r, [(0, .26, "@o", (1.3, 1.6, 1.0), 1)], 135 * f, .90, 0, 2300), .67, 1.0); add(x, whoosh(r, .4, 200 * f, 900 * f, .12, 1.2, -.9), .73, 1.8); add(x, rubber(r, 140 * f, .15, .05, .05, .2), .75, 1.6); add(x, _flap(r, 1.0, .06), .75, 1.2)
    return x


@fx("melon_flies", E, "A melon is in the air, on its way to your tank. You have two seconds.", 3, -20, 2, 400, 0, prio="high", real=((1.95, 2.2), (300, 1500), (.2, 1.9), (.01, 1.9), "a very heavy whistle"), note="2.0 s from his hands to the tank, in 3D on the melon and also quietly for everybody. Then melon_tank, or melon_lands when it's thrown at you")
def _(r, i):
    d = 2.0
    f = (1, 1.16, .86)[i]
    x = whistle([(0, 520 * f), (.7, 1150 * f), (d, 330 * f)], d, .05, .008, r) * env([(0, .15), (.7, .5), (1.9, 1), (d, .7)], d)
    t = tline(d); w = .5 + .5 * np.sin(phase(np.full(len(t), 6.5)))
    x = x * .55 + 1.0 * svf(pink(r, len(t), -.8), 320 * f + 300 * w, 1.5)[1] * (.3 + .7 * w) * env([(0, .1), (1.9, 1), (d, .8)], d)      # it turns
    return x


@fx("melon_tank", E, "A melon hits the water tank. BONK, splosh.", 5, -17.5, 1, 150, 5, prio="high", real=((.8, 1.8), (120, 1500), (0, .1), (.05, 1.5), "a melon against a diving bell"), note="Instead of tank_hit, for everybody. It's how you notice that somebody throws from far away")
def _(r, i):
    x = np.zeros(secs(1.45))
    f = (1, 1.07, .94, 1.12, 1.02)[i]
    add(x, modes(np.array([98, 176, 262, 405, 610]) * f, [.95, .80, .60, .40, .22], [1, .9, .7, .5, .3], 1.4, .0015), 0, 2.2); add(x, _thunk(r, .4, 1.0 * f), 0, 1.2)
    add(x, bp(white(r, secs(.12)), 250, 1900, 1) * np.exp(-tline(.12) / .018), 0, 1.6); add(x, plop(r, 170 * f, .18, .5), .02, 1.4)
    for k in range(6): add(x, plop(r, r.uniform(240, 480), .09, .5), .18 + .08 * k * r.uniform(.7, 1.3), .6 * .9 ** k)
    return x


@fx("melon_lands", E, "A melon lands where you just were. Splotch.", 5, -21, 2, 150, 7, real=((.5, 1.2), (150, 1700), (0, .1), (.04, 1.0), "a melon from a balcony"), note="When it hits the ground. If it hits you, car_hit on top")
def _(r, i):
    x = np.zeros(secs(1.0))
    f = 2 ** ((i * 2 % 5) / 9 - .2)
    add(x, _thunk(r, .25, 1.3 * f), 0, 1.3); add(x, plop(r, 150 * f, .2, .45), 0, 1.8); add(x, bp(foam(r, secs(.25), 130), 250, 1700) * np.exp(-tline(.25) / .05), 0, 1.7); add(x, crunch(r, .08, env([(0, 1900), (.08, 300)], .08), 600, 2300), 0, .8)
    for k in range(5): add(x, modes(np.array([420, 720]) * r.uniform(.8, 1.3), [.03, .02], [1, .5], .05, .0008), .28 + .07 * k * r.uniform(.7, 1.3), .7 * .85 ** k)      # rind
    return x


@fx("melon_cheer", E, "The melon dad: a perfect throw, again. He celebrates alone.", 3, -26, 1, 2500, 5, real=((.7, 1.7), (200, 1900), (.02, 1.2), (.04, 1.4), "a father who has won at minigolf"), note="After a hit, with Dad_Cheer")
def _(r, i):
    x = np.zeros(secs(1.4))
    f = (1, 1.1, .92)[i]
    for k in range((3, 2, 4)[i]): add(x, small(r, [(0, .13, "@a", (1.2, 1.5, 1.1), 1)], 140 * f * 1.06 ** k, .90, 0, 2300), .02 + .19 * k, .9)
    add(x, small(r, [(0, .4, "ye", (1.3, 1.8, 1.5), 1)], 140 * f, .90, 0, 2300), .75, .9)
    return x


@fx("melon_down", E, "The melon dad is beaten: all his melons roll out, and he sits down on the last one.", 3, -21, 1, 500, 5, real=((1.1, 2.2), (150, 1900), (.05, 1.5), (.04, 1.9), "a greengrocer on a hill"), note="With Dad_Down")
def _(r, i):
    x = np.zeros(secs(1.85))
    f = (1, 1.08, .93)[i]
    for k in range(8): add(x, _thunk(r, .15, 1.5 * f * (1 + .04 * (k % 3))), .02 + .10 * k * (1 - .02 * k), .9); add(x, modes(np.array([170, 310]) * f, [.05, .03], [1, .5], .08, .0015), .02 + .10 * k * (1 - .02 * k), .7)
    add(x, small(r, [(0, .4, "ouo", (1.3, 1.5, .9), 1)], 135 * f, .90, 0, 2100), .55, .8)
    add(x, plop(r, 140 * f, .2, .45), 1.12, 1.9); add(x, bp(foam(r, secs(.25), 130), 250, 1700) * np.exp(-tline(.25) / .06), 1.12, 1.6); add(x, raspberry(r, .2, [(0, 190 * f), (.2, 110 * f)]), 1.34, .35)
    return x


# ================================================================ the hitchhiker

@fx("hitch_hey", E, "The hitchhiker: hello! Are you going to the tank?", 5, -23, 1, 2500, 5, prio="high", real=((.5, 1.4), (300, 2300), (0, 1.0), (.03, 1.2), "a cheerful stranger at a motorway exit"), note="In 3D on him when you come within 20 m and are slow enough. Faster than 13 m/s he can't get on")
def _(r, i):
    f = (240, 262, 225, 275, 250)[i]
    return small(r, ([(0, .16, "@e", (1.1, 1.3), 1), (.2, .5, "eo", (1.3, 1.6, 1.2), 1)], [(0, .55, "ao", (1.2, 1.7, 1.3), 1), (.6, .16, "@o", (1.2, 1.4), .8)], [(.19 * k, .15, "@e", (1.2, 1.45, 1.1), 1 - .2 * (k == 2)) for k in range(3)], [(0, .2, "mi", (1.1, 1.4), .8), (.25, .5, "ie", (1.4, 1.7, 1.5), 1)], [(0, .7, "oeo", (1.1, 1.6, 1.3, 1.7), 1)])[i], f, 1.12) * 1.0


@fx("hitch_on", E, "The hitchhiker is on your car. Thank you so much!", 4, -19.5, 1, 300, 4, prio="high", real=((.7, 1.7), (200, 2300), (0, .8), (.04, 1.4), "somebody getting into your car who you don't know"), note="2D when he lands on the car. The pitch goes down with each one: 1.0, 0.94, 0.88 and 0.82 for the fourth, because the car gets heavier")
def _(r, i):
    x = np.zeros(secs(1.4))
    f = (1, 1.08, .93, 1.04)[i]
    add(x, _thunk(r, .25, 1.4 * f), 0, 1.4); add(x, modes(np.array([330, 610, 1050]) * f, [.05, .035, .02], [1, .7, .4], .1, .0008), 0, 1.0); add(x, creak(r, .3, [(0, 55), (.3, 28)], (260, 560, 1100)), .03, .8)      # the springs
    add(x, stuff(r, .3, 7, f), .05, .6)                            # frying pan, tent, crocodile
    add(x, small(r, [(0, .14, "@a", (1.1, 1.3), .8), (.18, .42, "eo", (1.3, 1.6, 1.2), 1)], 240 * f, 1.12), .42, .9)
    return x


@fx("hitch_ride_loop", E, "The hitchhikers enjoy the ride. A pan clatters, somebody hums.", 1, -26.5, 1, loop=True, prio="high", note="2D while at least one sits on the car. Volume 0.6 for one, 1.0 for four. A flip, a drift or a hard landing gets rid of them")
def _(r, i):
    d = 6.0
    x = np.zeros(secs(d))
    for k in range(30): add_wrapped(x, modes(np.array([1, 1.5, 2.3]) * r.uniform(800, 1500), [.05, .035, .02], [1, .5, .3], .08, .0003), .2 * k + r.uniform(0, .07), r.uniform(.15, .5))
    for k, (m, l) in enumerate(((67, .5), (71, .25), (74, .75), (71, .5), (69, .5), (67, .5), (64, 1.0))):
        at = sum((.5, .25, .75, .5, .5, .5, 1.0)[:k]); f = float(hz(m - 12))
        add_wrapped(x, lp(say(r, [(0, "m"), (l, "m")], [(0, f * .96), (.05, f), (l, f)], [(0, 0), (.04, 1), (l * .85, .8), (l, 0)], l * .95, 1.1, .1), 1300), at, .8)
    for k in range(4): add_wrapped(x, _flap(r, 1.0, .12), 1.5 * k + .8, .35)
    add_wrapped(x, small(r, [(0, .4, "yui", (1.2, 1.7, 1.4), 1)], 250, 1.12), 4.6, .5)
    return x


@fx("hitch_thanks", E, "The hitchhiker: this is me. Thanks for the lift! And now he hits your tank.", 3, -19.5, 1, 500, 4, prio="high", real=((.7, 1.7), (250, 2300), (.02, 1.1), (.04, 1.4), "a very polite burglar"), note="When he hops off, 25 m from the tank. It should make you say 'oh no'")
def _(r, i):
    x = np.zeros(secs(1.4))
    f = (1, 1.08, .93)[i]
    add(x, small(r, [(0, .16, "@a", (1.2, 1.4), .9), (.2, .45, "eu", (1.4, 1.7, 1.2), 1)], 240 * f, 1.12), .02, 1.0)
    add(x, boing(r, 210 * f, .3, 13, .4), .62, .6); add(x, _thunk(r, .15, 1.7 * f), .85, .9); add(x, vibes(74, .5), .95, .5); add(x, vibes(70, .6), 1.05, .5)      # and that doesn't sound right
    return x


@fx("hitch_off", E, "The hitchhiker is thrown off, and his tent unfolds over him.", 5, -20.5, 2, 150, 6, prio="high", real=((.8, 1.9), (250, 2300), (.02, 1.0), (.04, 1.6), "a backpack and its owner taking different exits"), note="On a flip, a drift or a hard landing, once per hitchhiker")
def _(r, i):
    x = np.zeros(secs(1.55))
    f = 2 ** ((i * 2 % 5) / 9 - .2)
    add(x, _pop(r, 1.0 * f), 0, 1.0); add(x, whoosh(r, .45, 300, 1500, .25, 1.3, -.8), 0, .9); add(x, small(r, [(0, .6, "wao", (1.2, 1.8, 1.1), 1)], 250 * f, 1.12), .03, 1.0)
    add(x, _thunk(r, .2, 1.5 * f), .66, 1.1); add(x, stuff(r, .4, 11, f), .66, .8); add(x, _flap(r, .7, .16), 1.0, 1.2)
    return x


# ================================================================ the get-along twins

def twin(r, k, vow, l, h=(1.1, 1.4, 1.0)):
    """k 0: tall and thin, with a snorkel. k 1: short and wide, with an ice cream."""
    return small(r, [(0, l, vow, h, 1)], (205, 355)[k], (1.02, 1.36)[k], .15, (1900, 3600)[k])


@fx("twins_loop", E, "The get-along twins argue. You pushed me! No, YOU pushed ME!", 1, -27.5, 1, loop=True, often=True, note="In 3D on the closest pair")
def _(r, i):
    d = 6.0
    x = np.zeros(secs(d))
    for k in range(16):
        w = k % 2 if k % 5 else 1
        l = r.uniform(.14, .32)
        add_wrapped(x, twin(r, w, ("me", "nu", "ye", "ma", "no", "ui")[r.integers(6)].replace("n", "m"), l, (r.uniform(1, 1.2), r.uniform(1.2, 1.7), r.uniform(.9, 1.2))), .375 * k + r.uniform(0, .05), .8 if w else 1.0)
        if k % 4 == 3: add_wrapped(x, rubber(r, 230, .12, .1, .04, .2), .375 * k + .2, .5)                   # a shove
    return x


@fx("twins_one_down", E, "One twin is beaten. He hangs in the shirt. Four seconds, then the other one wakes him up!", 3, -20, 1, 300, 4, prio="high", real=((.4, 1.2), (250, 2300), (0, .6), (.04, 1.0), "half a wrestling team"), note="When one of the two is beaten, then twins_waking starts right away")
def _(r, i):
    x = np.zeros(secs(.95))
    f = (1, 1.08, .93)[i]
    add(x, _thunk(r, .2, 1.4 * f), 0, 1.2); add(x, twin(r, i % 2, ("ou", "au", "uo")[i], (.3, .22, .4)[i], (1.4, .8)), .02, .9); add(x, twin(r, 1 - i % 2, ("@e", "@o", "@i")[i], (.25, .32, .2)[i], (1.2, 1.7)), (.45, .38, .52)[i], 1.0)      # hey?
    return x


@fx("twins_waking", E, "The get-along twins: he drags his brother along and shakes him, faster and faster. SLAP. Awake again.", 2, -20, 1, 500, 0, prio="high", real=((4.0, 4.8), (250, 2300), (2.5, 4.2), (.03, 4.2), "an alarm clock with hands"), note="Exactly the 4.0 s until the slap: a clock you can hear. In 3D on them, up to 80 m. If you beat the second one in time, stop it in 0.05 s and play twins_hug", hits=(4.0,))
def _(r, i):
    d = 4.6
    x = np.zeros(secs(d))
    at, gap, k = .05, .56, 0
    while at < 3.85:                                               # drag, shake, drag, shake
        g = .4 + .6 * at / 3.85
        add(x, rubber(r, 190 * (1 + .5 * at / 4), .12, .1, .05, .3), at, 1.0 * g); add(x, bp(foam(r, secs(.12), 120), 350, 1700) * np.sin(np.pi * tline(.12) / .12), at + .04, .7 * g)
        add(x, twin(r, i, ("me", "ye", "ma", "yo")[k % 4], min(.16, gap * .8), (1.0 + .10 * at, 1.3 + .14 * at, 1.1 + .1 * at)), at + .02, .8 * g)
        add(x, marimba(59 + 2 * k if k < 12 else 83, .2), at, .35 * g)                                       # it climbs, so you hear the time
        at += gap; gap = max(.13, gap * .90); k += 1
    add(x, bp(white(r, secs(.08)), 500, 2900, 1) * np.exp(-tline(.08) / .008), 4.0, 3.0); add(x, _thunk(r, .15, 1.7), 4.0, 1.0); add(x, twin(r, 1 - i, "@a", .32, (1.6, 1.9, 1.3)), 4.06, 1.2)      # SLAP
    return x


@fx("twins_hug", E, "Both twins are beaten. They look at each other. And hug.", 3, -20, 1, 400, 4, prio="high", real=((1.0, 2.1), (250, 2100), (.02, 1.4), (.04, 1.8), "a wedding speech cut to one second"), note="When both are beaten within the 4 seconds")
def _(r, i):
    x = np.zeros(secs(1.8))
    f = (1, 1.14, .88)[i]
    for k in range(2): add(x, _thunk(r, .2, 1.4 * f), (.06, .14, .03)[i] * k, 1.0)
    v = ("ou", "oa", "ao")[i]; add(x, twin(r, 0, v, (.6, .45, .75)[i], (1.0, 1.3 * f, .9)), .45, .9); add(x, twin(r, 1, v, (.6, .5, .7)[i], (1.0, 1.35 * f, .9)), (.52, .7, .48)[i], .8); add(x, rubber(r, 130 * f, .2, .05, .08, .2), .95, .8)      # awww, squeeze
    for k, m in enumerate(((67, 71, 74, 79), (64, 67, 71, 76), (62, 67, 71, 74))[i]): add(x, vibes(m + 12, .7), .98 + .08 * k, .5)
    return x


# ================================================================ the beachcomber

@fx("comber_loop", E, "The beachcomber: bip... bip.. bip. His detector has found your XP.", 1, -26.5, 1, loop=True, prio="high", note="In 3D on the closest one. Pitch 0.85 with an empty sack, up to 1.2 when it's almost full")
def _(r, i):
    d = 4.0
    x = np.zeros(secs(d))
    for k, at in enumerate((0, .8, 1.4, 1.85, 2.2, 2.5, 2.75, 3.0, 3.2, 3.4)):
        t = tline(.07); add_wrapped(x, np.sin(TAU * 930 * t) * np.sin(np.pi * t / .07) ** .5 + .3 * np.sin(TAU * 1860 * t) * np.sin(np.pi * t / .07), at, .55)
    for k in range(5): add_wrapped(x, whoosh(r, .5, 260, 700, .5, 1.4, -.8), .8 * k, .35)                    # left, right
    for k in range(6): add_wrapped(x, modes(np.array([1, 1.5, 2.3]) * r.uniform(1500, 2300), [.05, .03, .02], [1, .5, .3], .08, .0002), .65 * k + .2, .3)
    return x


@fx("comber_scoop", E, "The beachcomber puts your XP into his sack. Yours!", 5, -24.5, 1, 350, 6, real=((.3, .9), (500, 3000), (0, .5), (.03, .7), "somebody pocketing the tip"), note="Each time he picks something up. For you it should sound like a small loss")
def _(r, i):
    x = np.zeros(secs(.7))
    f = 2 ** ((i * 2 % 5) / 11 - .18)
    for k in range(3): add(x, modes(np.array([1, 1.51, 2.27]) * 1700 * f * .88 ** k, [.07, .05, .03], [1, .5, .3], .1, .0002), .055 * k, .9)      # xp, going down
    add(x, plop(r, 300 * f, .1, .5), .19, .9); add(x, small(r, [(0, .14, "@e", (1.0, 1.3), 1)], 235 * f, 1.08), .28, .5)
    return x


@fx("comber_full", E, "The beachcomber: the sack is full. He looks around. And runs.", 3, -20, 1, 800, 4, prio="high", real=((.8, 1.8), (300, 2700), (.02, 1.1), (.04, 1.5), "a man who has just found the exit"), note="When the sack is full and he turns round. In 3D and quietly for everybody: chase him!")
def _(r, i):
    x = np.zeros(secs(1.5))
    f = (1, 1.07, .94)[i]
    for k in range(5): t = tline(.05); add(x, np.sin(TAU * 1100 * f * t) * np.sin(np.pi * t / .05), .075 * k, .6)
    add(x, small(r, [(0, .3, "oo", (1.0, 1.5, 1.2), 1)], 235 * f, 1.08), .45, .9)
    for k in range(5): add(x, bp(white(r, secs(.05)), 350, 1900, 1) * np.exp(-tline(.05) / .008), .85 + .10 * k, .9); add(x, stuff(r, .05, 2, 1.4), .85 + .10 * k, .5)
    return x


@fx("comber_flees_loop", E, "The beachcomber runs home with everything you've earned.", 1, -23.5, 1, loop=True, prio="high", note="In 3D on him, up to 120 m. He's gone after about 30 s")
def _(r, i):
    d = 3.6
    x = np.zeros(secs(d))
    for k in range(12): add_wrapped(x, bp(white(r, secs(.06)), 300, 1700, 1) * np.exp(-tline(.06) / .009), .3 * k, .9); add_wrapped(x, stuff(r, .12, 5, 1.3), .3 * k + .02, .8)
    for k in range(3): add_wrapped(x, small(r, [(0, .3, "@@", (1.1, 1.3), 1)], 235, 1.08), 1.2 * k + .5, .5)
    add_wrapped(x, small(r, [(.12 * k, .09, "@i", (1.3, 1.6), 1) for k in range(4)], 250, 1.08), 2.9, .6)     # hehehe
    return x


@fx("comber_bursts", E, "The beachcomber is caught. The sack bursts, and there's a bit more in it than he took.", 3, -17.5, 1, 500, 4, prio="high", real=((1.2, 2.3), (500, 3300), (.02, 1.0), (.05, 2.0), "a piggy bank as big as a man"), note="When he's beaten with something in the sack. Then the normal xp sounds")
def _(r, i):
    x = np.zeros(secs(1.95))
    f = (1, 1.06, .95)[i]
    add(x, _pop(r, .6 * f), 0, 2.0); add(x, _thunk(r, .3, 1.2 * f), 0, 1.1)
    for k in range(30): add(x, modes(np.array([1, 1.51, 2.27]) * r.uniform(1400, 2300) * f, [.10, .07, .04], [1, .5, .3], .16, .0002), .04 + .045 * k * r.uniform(.8, 1.2), .6 * .975 ** k)
    for k, m in enumerate((74, 79, 83, 86, 91)): add(x, vibes(m, .8), .12 + .08 * k, .55); add(x, marimba(m, .4), .12 + .08 * k, .7)
    add(x, small(r, [(0, .4, "ou", (1.4, 1.1, .8), 1)], 235 * f, 1.08), .85, .7); add(x, modes([1850 * f, 2900 * f], [.2, .1], [1, .5], .3, .0001), 1.45, .5)      # and the spoon
    return x


# ================================================================ the worried mum

@fx("worrier_dresses", E, "The worried mum puts water wings on somebody. Nobody goes surfing without water wings!", 6, -23, 1, 600, 5, real=((.6, 1.5), (350, 2700), (.02, 1.0), (.03, 1.2), "a child being dressed for a snowstorm in July"), note="When the gear appears, once for the group. Beat her first")
def _(r, i):
    x = np.zeros(secs(1.25))
    f = 2 ** ((i * 3 % 6) / 11 - .22)
    for k in range(2): add(x, squeak(r, [(0, 480 * f), (.07, 720 * f), (.14, 540 * f)], .15, .3, 1300), .02 + .15 * k, .8); add(x, _pop(r, 1.6 * f), .13 + .15 * k, .7)
    add(x, small(r, [(.115 * k, .10, ("me", "wa", "yo", "mu")[(k + i) % 4], (1.1, 1.35 + .05 * k, 1.1), 1) for k in range((4, 3, 5, 4, 3, 5)[i])], 320, 1.12), (.42, .36, .40, .48, .44, .38)[i], .9); add(x, small(r, [(0, .22, "@o", (1.1, .8), 1)], 290 * f), .95, .5)      # muuum!
    return x


@fx("worrier_down", E, "The worried mum is beaten. The bag tips over her, and now she wears everything herself.", 2, -21.5, 1, 500, 5, real=((1.5, 2.8), (300, 2700), (.02, 1.0), (.04, 2.5), "a laundry basket with a kind face"), note="On frame 1 of Mum_Down. The bag is over her on frame 25, the tissue waves from frame 55", hits=(.8,))
def _(r, i):
    x = np.zeros(secs(2.5))
    f = (1, 1.08)[i]
    add(x, _flap(r, .7, .15), 0, .8); add(x, small(r, [(0, .5, "oeo", (1.3, 1.6, 1.0), 1)], 320 * f, 1.12), .15, .7); add(x, whoosh(r, .3, 350, 1300, .9, 1.4, -.6), .52, .5)
    add(x, _thunk(r, .25, 1.4 * f), .80, 1.0); add(x, stuff(r, .5, 9, f), .80, .7); add(x, modes(np.array([430, 700, 1130, 1660]) * f, [.2, .15, .1, .06], [1, .8, .6, .4], .4, .0006), .80, 1.6)      # the pot
    for k in range(2): add(x, squeak(r, [(0, 480 * f), (.05, 700 * f), (.1, 520 * f)], .11, .3, 1300), 1.15 + .13 * k, .5)
    for k in range(4): add(x, _flap(r, 1.8, .04), 1.80 + .14 * k, .45)                                          # the white flag
    add(x, small(r, [(0, .3, "@o", (1.1, .8), 1)], 290 * f), 1.88, .4)
    return x


@fx("worrier_spits", E, "The worried mum spits on a tissue and wipes a surfer's face. Hold still!", 4, -25, 1, 900, 6, real=((1.2, 2.2), (300, 2700), (.1, 1.4), (.03, 2.0), "every aunt there ever was"), note="On frame 1 of Mum_Spit. She wipes from frame 28 to 46")
def _(r, i):
    x = np.zeros(secs(1.95))
    f = 2 ** ((i * 3 % 4) / 11 - .12)
    add(x, _flap(r, 1.8, .04), .05, .4)
    for k in range(2): add(x, bp(white(r, secs(.05)), 900, 3300, 1) * np.exp(-tline(.05) / .009), .42 + .14 * k, 1.1); add(x, plop(r, 620 * f, .05, 1.6), .43 + .14 * k, .6)      # ptt ptt
    for k in range(5): add(x, squeak(r, [(0, (430, 610)[k % 2] * f), (.09, (640, 420)[k % 2] * f)], .10, .3, 1300), .90 + .122 * k, .8); add(x, bp(foam(r, secs(.1), 220), 600, 2300) * np.sin(np.pi * tline(.1) / .1), .90 + .122 * k, .5)
    add(x, small(r, [(0, .5, ("ueu", "eue", "uou", "eoe")[i], (1.3, 1.7, 1.2), 1)], 400 * f, 1.25, .1, 1900), .93, .5)      # the victim
    add(x, small(r, [(.12 * k, .10, ("wo", "ma", "me", "yo")[(k + i) % 4], (1.1, 1.3, 1.0), 1) for k in range(2)], 310, 1.12), 1.58, .5)      # there!
    return x


@fx("worrier_swings", E, "The worried mum hits you with the bag that says JUST IN CASE.", 3, -22, 1, 400, 6, real=((.8, 1.6), (250, 2700), (.3, .7), (.04, 1.4), "a handbag full of kitchen"), note="On frame 1 of Mum_Attack, she hits on frame 19", hits=(.6,))
def _(r, i):
    x = np.zeros(secs(1.25))
    f = (1, 1.1, .92)[i]
    add(x, small(r, [(0, .3, "@i", (1.1, 1.6), 1)], 320 * f, 1.12), .05, .5); add(x, whoosh(r, .4, 280 * f, 1500 * f, .85, 1.3, -.7), .26, 1.1)
    add(x, _thunk(r, .22, 1.3 * f), .60, 1.7); add(x, stuff(r, .3, 7, f), .60, .8); add(x, modes(np.array([430, 700, 1130]) * f, [.12, .08, .05], [1, .8, .6], .25, .0006), .60, 1.2)
    return x



# ================================================================ the cardboard sneak

@fx("sneak_loop", E, "The cardboard sneak: tip, toe, tip, toe. Trees don't do that.", 1, -28.5, 1, loop=True, prio="high", note="In 3D on the closest one within 35 m, while he still has his cardboard. It's the only hint")
def _(r, i):
    d = 6.0
    x = np.zeros(secs(d))
    for k in range(16):
        if k % 8 == 7: continue                                    # he stops and listens
        add_wrapped(x, modes([float(hz((76, 71, 74, 70, 73, 69, 71)[k % 8 if k % 8 < 7 else 0])) * q for q in (1, 2.9)], [.05, .02], [1, .3], .1, .0003), .375 * k, .9); add_wrapped(x, bp(white(r, secs(.03)), 500, 1900, 1) * np.exp(-tline(.03) / .005), .375 * k, .3)
    for k in range(3): add_wrapped(x, creak(r, .25, [(0, 35), (.25, 50)], (420, 900, 1700)), 2.0 * k + .3, .35)      # cardboard
    add_wrapped(x, small(r, [(0, .25, "@@", (1.0, .9), 1)], 260, 1.15, .3, 1500), 2.75, .35)
    return x


@fx("sneak_caught", E, "The cardboard sneak is caught. The tree falls over, and there he stands in his underpants.", 4, -20, 1, 300, 5, prio="high", real=((.7, 1.7), (250, 2500), (.02, 1.2), (.04, 1.4), "a stage set and an actor who wasn't ready"), note="When the cardboard is knocked away. From now on towers see him")
def _(r, i):
    x = np.zeros(secs(1.4))
    f = (1, 1.08, .93, 1.04)[i]
    add(x, bp(white(r, secs(.06)), 350, 1900, 1) * np.exp(-tline(.06) / .01), 0, 1.3); add(x, whoosh(r, .35, 250, 800, .7, 1.3, -.8), .05, .7); add(x, _flap(r, .7, .12), .40, 1.6); add(x, modes(np.array([190, 340, 560]) * f, [.05, .03, .02], [1, .6, .3], .09, .001), .40, 1.0)
    add(x, small(r, [(0, .12, "@o", (1.3, 1.6), 1), (.18, .5, "iou", (1.6, 2.0, 1.2), 1)], 260 * f, 1.15), .60, 1.0)      # eek!
    return x


# ================================================================ the sandcastle builder

@fx("builder_loop", E, "The sandcastle builder digs. In eight seconds he opens a hotel.", 1, -23.5, 1, loop=True, prio="high", note="In 3D on him for the 8 s, up to 90 m. Pitch from 0.9 to 1.2 over that time")
def _(r, i):
    d = 4.0
    x = np.zeros(secs(d))
    for k in range(8):
        add_wrapped(x, crunch(r, .16, env([(0, 200), (.08, 1500), (.16, 100)], .16), 400, 2300), .5 * k, 1.0); add_wrapped(x, bp(white(r, secs(.10)), 300, 1300, 1) * np.exp(-tline(.10) / .02), .5 * k + .22, .7)
        if k % 2: add_wrapped(x, modes([420, 760], [.04, .025], [1, .5], .07, .0008), .5 * k + .34, .8); add_wrapped(x, modes([420, 760], [.04, .025], [1, .5], .07, .0008), .5 * k + .42, .6)      # pat, pat
    for at, h in ((.9, 1.0), (2.9, 1.15)): add_wrapped(x, small(r, [(0, .3, "mm", (1.0, 1.2, .9), 1)], 165 * h, 1.0, 0, 1300), at, .5)
    return x


@fx("builder_opens", E, "The sandcastle builder's hotel is open. Ding! Five stars, minus four.", 2, -18, 1, 800, 3, prio="high", real=((1.0, 2.1), (400, 2900), (.02, 1.0), (.05, 1.8), "a hotel reception on a beach"), note="When the castle is finished, in 3D and quietly for everybody. Then builder_guest every 5 s until you drive through it")
def _(r, i):
    x = np.zeros(secs(1.75))
    f = (1, 1.05)[i]
    for at in (0, .24): add(x, modes(np.array([2093, 4186, 5650]) * f * .75, [.45, .25, .10], [1, .4, .2], .7, .0002), at, .9)
    add(x, _flap(r, 1.2, .08), .35, .7); add(x, small(r, [(0, .2, "@o", (1.0, 1.2), .9), (.25, .45, "oa", (1.2, 1.4, 1.0), 1)], 165 * f, 1.0, 0, 2300), .55, .9)
    for k, m in enumerate((67, 71, 74)): add(x, marimba(m, .4), .98 + .09 * k, .8)
    return x


@fx("builder_guest", E, "A guest checks out of the sandcastle. Straight away.", 5, -24, 1, 600, 6, real=((.4, 1.1), (450, 3000), (0, .6), (.03, .9), "a shop bell and somebody small"), note="On each small surfer who comes out")
def _(r, i):
    x = np.zeros(secs(.9))
    f = 2 ** ((i * 2 % 5) / 11 - .18)
    add(x, modes(np.array([1570, 3140, 4240]) * f, [.22, .12, .05], [1, .4, .2], .35, .0002), 0, .7); add(x, _pop(r, 1.4 * f), .10, .8)
    add(x, small(r, [(0, .35, "wi" if i % 2 else "ya", (1.1, 1.6, 1.3), 1)], 480 * f, 1.6), .18, .8)
    return x


@fx("builder_breaks", E, "You drive through the sandcastle. Checkout time.", 4, -17.5, 1, 400, 4, prio="high", real=((.8, 1.8), (150, 2100), (0, .2), (.05, 1.5), "a car in a sandpit"), note="When the car goes through it")
def _(r, i):
    x = np.zeros(secs(1.5))
    f = (1, 1.07, .94, 1.03)[i]
    add(x, _thunk(r, .35, 1.1 * f), 0, 1.4); add(x, crunch(r, .5, env([(0, 2300), (.5, 100)], .5), 250, 2300), 0, 1.9); add(x, bp(white(r, secs(.5)), 300, 1900, 1) * np.exp(-tline(.5) / .09), 0, 1.3)
    for k in range(11): add(x, bp(white(r, secs(.05)), 260, 1300, 1) * np.exp(-tline(.05) / .009), .35 + .06 * k * r.uniform(.7, 1.3), .8 * .92 ** k)
    add(x, modes(np.array([1570, 3140]) * f, [.2, .1], [1, .4], .3, .0002), .55, .4)                          # the reception bell
    return x


@fx("builder_cries", E, "The sandcastle builder sees his life's work break.", 3, -23.5, 1, 1000, 5, real=((.8, 1.8), (250, 1900), (.02, 1.0), (.04, 1.5), "an architect at a demolition"), note="With Build_Cry, 0.5 s after builder_breaks")
def _(r, i):
    f = (165, 178, 155)[i]
    return small(r, [(0, .9, "oao", (1.2, 1.8, 1.5, 1.0), 1), (1.0, .14, "@u", (1.1, .9), .7), (1.18, .14, "@u", (1.0, .85), .6)], f, 1.0, .25, 2300)


# ================================================================ the balloon seller

@fx("balloon_pops", E, "The balloon seller: one balloon less.", 8, -23.5, 3, 60, 0, per="step up", often=True, prio="high", real=((.2, .8), (450, 3000), (0, .06), (.02, .6), "a party that is getting shorter"), note="By how many are gone: 1 for the first, 8 for the last. It climbs, so you hear how far he is")
def _(r, i):
    x = np.zeros(secs(.62))
    f = 1.07 ** i
    add(x, _pop(r, .9 * f), 0, 1.8); add(x, bp(white(r, secs(.05)), 500, 2900, 1) * np.exp(-tline(.05) / .006), 0, 1.6)
    m = (64, 67, 69, 71, 74, 76, 79, 83)[i]; add(x, marimba(m, .4), .01, .9)
    if i > 4: add(x, small(r, [(0, .22, "@o", (1.2, 1.5 + .1 * (i - 4)), 1)], 270, 1.2), .10, .6)
    return x


@fx("balloon_loop", E, "The balloon seller floats by. Balloons rub against each other, and he has regrets.", 1, -28, 1, loop=True, prio="high", note="In 3D on the closest one")
def _(r, i):
    d = 5.0
    x = np.zeros(secs(d))
    for k in range(13): f = r.uniform(.8, 1.3); add_wrapped(x, squeak(r, [(0, 380 * f), (.1, 560 * f), (.22, 420 * f)], .23, .35, 1200), d / 13 * k + r.uniform(0, .15), r.uniform(.25, .6))
    for at, h in ((.6, 1.0), (2.9, 1.2)): add_wrapped(x, small(r, [(0, .6, "ouo", (1.0, 1.25, .95), 1)], 265 * h, 1.2, .2, 2100), at, .55)
    return x + .35 * loop_of(lambda s: bp(pink(r, secs(s), -.8), 250, 900), d, .4)


@fx("balloon_falls", E, "The balloon seller: no balloons left. He looks down.", 3, -20, 1, 500, 5, prio="high", real=((.7, 1.6), (180, 2100), (.02, 1.1), (.04, 1.3), "a cartoon that has noticed the cliff"), note="After the last pop. From 4 m up he lands after 0.9 s: that's in here, together with the hat", hits=(.9,))
def _(r, i):
    x = np.zeros(secs(1.55))
    f = (1, 1.08, .93)[i]
    add(x, whistle([(0, 900 * f), (.9, 330 * f)], .9, .05, .01, r) * env([(0, 0), (.25, .6), (.9, 1)], .9), 0, .45); add(x, small(r, [(0, .6, "ao", (1.4, 1.7, 1.0), 1)], 265 * f, 1.2), .25, .7)
    add(x, _thunk(r, .3, 1.3 * f), .90, 1.7); add(x, rubber(r, 130 * f, .25, .05, .09, .3), .90, 1.1); add(x, bp(white(r, secs(.1)), 260, 1700, 1) * np.exp(-tline(.1) / .015), .90, 1.4)
    add(x, _flap(r, 1.4, .05), 1.32, .7)
    return x


# ================================================================ the tire roller

@fx("tire_loop", E, "The tire roller: round and round and round, and he regrets every one.", 1, -24, 2, loop=True, prio="high", note="In 3D on him, pitch with his speed. One turn is 1.15 s at 6.5 m/s. The second one at pitch 1.1")
def _(r, i):
    d = 4.6
    t = tline(d)
    w = .5 + .5 * np.sin(TAU * 4 * t / d)
    x = 1.2 * loop_of(lambda s: bp(pink(r, secs(s), -1.0), 90, 520), d, .4) * (.5 + .5 * w)
    for k in range(56): add_wrapped(x, bp(white(r, secs(.04)), 220, 1100, 1) * np.exp(-tline(.04) / .008), d / 56 * k, .40 * (1 if k % 14 else 1.8))      # the tread
    for k in range(4): add_wrapped(x, small(r, [(0, .85, "uau", (.9, 1.5, .9), 1)], 250, 1.12, .1, 2100), 1.15 * k + .1, .55)      # wuuAAuuh
    return x


@fx("tire_rammed", E, "You ram the tire roller. STRIKE, back through his friends.", 5, -17.5, 1, 300, 5, prio="high", real=((.7, 1.6), (120, 1700), (0, .3), (.05, 1.3), "a truck tyre and a cricket bat"), note="When you hit him. For everybody he knocks over use strike_pin")
def _(r, i):
    x = np.zeros(secs(1.35))
    f = (1, 1.10, .90, 1.2, .82)[i]
    add(x, rubber(r, 82 * f, .5, .1, .16, .5), 0, 1.8); add(x, _thunk(r, .3, 1.0 * f), 0, 1.4); add(x, bp(white(r, secs(.1)), 220, 1700, 1) * np.exp(-tline(.1) / .015), 0, 1.6); add(x, boing(r, 120 * f, .5, 10, .4), .02, .7)
    d = .95; y = small(r, [(0, d, "auaua", (1.3, 1.8, 1.3, 1.7, 1.1), 1)], 260 * f, 1.12); add(x, y * (.5 + .5 * np.sin(phase(np.full(len(y), 5.0)))), .08, .9)
    add(x, marimba(67, .4), 0, .7); add(x, marimba(74, .4), .07, .7)
    return x


@fx("tire_falls", E, "The tire roller falls over, like a coin. He sees stars, and the inside of a tire.", 3, -22, 1, 400, 5, real=((1.1, 2.1), (110, 1500), (.02, 1.4), (.04, 1.8), "a coin as heavy as a man"), note="With Tire_Wobble, then he's dizzy for 3 s and takes more damage")
def _(r, i):
    x = np.zeros(secs(1.8))
    f = (1, 1.07, .94)[i]
    at, gap = .02, .20
    for k in range(13): add(x, bp(white(r, secs(.07)), 160, 900, 1) * np.exp(-tline(.07) / .015), at, 1.2 * .95 ** k); add(x, rubber(r, (100 + 5 * k) * f, .1, .05, .04, .2), at, .8 * .95 ** k); at += gap; gap = max(.035, gap * .80)
    add(x, _thunk(r, .25, 1.1 * f), at, 1.0); add(x, small(r, [(0, .45, "uou", (.9, 1.1, .8), 1)], 250 * f, 1.12, .2, 1700), at + .08, .7); add(x, vibes(83, .4), at + .22, .3); add(x, vibes(79, .4), at + .36, .3)
    return x


@fx("tire_tank", E, "The tire roller crashes into the water tank.", 3, -17.5, 1, 300, 5, prio="high", real=((.8, 1.8), (100, 1300), (0, .1), (.05, 1.5), "a lorry tyre against a boiler"), note="Instead of tank_hit")
def _(r, i):
    x = np.zeros(secs(1.45))
    f = (1, 1.07, .94)[i]
    add(x, modes(np.array([88, 158, 236, 365, 550]) * f, [.95, .80, .60, .40, .22], [1, .9, .7, .5, .3], 1.4, .002), 0, 2.6); add(x, rubber(r, 90 * f, .4, .1, .14, .5), 0, 1.6); add(x, _thunk(r, .4, .9 * f), 0, 1.4)
    add(x, small(r, [(0, .3, "@u", (1.4, 1.0), 1)], 250 * f, 1.12), .10, .7); add(x, boing(r, 110 * f, .4, 9, .4), .12, .6)
    return x
