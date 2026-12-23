"""Mini evolutions: a weapon at its last level learns one new trick. Smaller, shorter and quieter than the super weapons.

Times come from the READMEs and clips in art/evolutions. Their places in the mix:

  Dinosaur Boots   wet rubber on the road, 90 to 300 Hz, with a squeak
  Angry Palm       grumbling, 300 to 700 Hz, and a small kettle
  Joyride          the UFO with wind in its scarf, 400 to 900 Hz
  Walkabout        lips and bath water, 150 to 500 Hz, a plug on a chain on top
  Finders Keepers  a cheeky gull, 900 Hz to 1.6 kHz, and an angry kettle
  Wobbly Tower     small hops that climb, 500 Hz to 2 kHz, and creaking
  Frying Pan       iron, 200 to 900 Hz, and sizzling at 2 to 4 kHz
  Walkies          a growl that is half dog and half wind, 100 to 500 Hz
  Sticky Ball      chewing gum, 300 to 900 Hz
  Dizzy Board      chopped wind, 500 Hz to 1.5 kHz, ten chops a second"""
from effects import *
from effects import _thunk, _pop, _flap, _caw
from bosses import quake
from pets import bark, chain
from racing import creak
from supers4 import crab_voice
from towers2 import sizzle
from weapons import rubber, whistle
from weapons2 import gurgle, ratchet, theremin

EVO = "Mini evolutions"


def kettle(r, d, f=1.0, v=1.0):
    """Steam out of both ears."""
    p = glide([(0, 900 * f), (d * .5, 1650 * f), (d, 1750 * f)], d)
    e = env([(0, 0), (d * .5, .7), (d * .9, 1), (d, 0)], d)
    x = (np.sin(phase(p * (1 + .012 * np.sin(TAU * 27 * tline(d))))) + .4 * np.sin(phase(1.5 * p))) * e ** 1.5
    return (x * .5 + bp(white(r, len(x)), 1300, 3600) * e * .35) * v


def boot(r, f=1.0, squeaky=1.0):
    """A rubber boot, one and a half cars high, with some water in it."""
    x = np.zeros(secs(.62))
    add(x, _thunk(r, .4, .95 * f), 0, 1.3); add(x, rubber(r, 88 * f, .4, .06, .13, .4), 0, 1.4)
    add(x, bp(white(r, secs(.09)), 180, 1300, 1) * np.exp(-tline(.09) / .014), 0, 1.2)
    add(x, plop(r, 190 * f, .13, .5), .05, .8); add(x, bp(foam(r, secs(.22), 160), 250, 1500) * np.exp(-tline(.22) / .07), .03, .6)      # squelch
    add(x, squeak(r, [(0, 420 * f), (.09, 640 * f), (.17, 500 * f)], .18, .3, 1300), .20, .28 * squeaky)
    return x


# ================================================================ every weapon

@fx("evolve", EVO, "A weapon has learned a new trick. The same short jingle for all 27.", 1, -18.5, 1, 0, 0, prio="high",
    real=((.7, 1.0), (450, 2300), (.02, .7), (.05, .9), "a cork, a spring and three notes that go somewhere else"), note="Once, right when it evolves. 2D. The game goes on and so does the music, its notes fit both. If two evolve at once, play it once")
def _(r, i):
    d = .98
    x = np.zeros(secs(d))
    t = tline(.30)
    add(x, svf(np.tanh(3 * np.sin(phase(glide([(0, 98), (.3, 392)], .30)))), glide([(0, 350), (.3, 2300)], .30), 3)[1] * env([(0, 0), (.03, .7), (.27, 1), (.30, 0)], .30), 0, .42)      # wwwuip
    add(x, _pop(r, 1.0), .285, 1.0)
    for k, (m, at) in enumerate(((71, .30), (76, .375), (83, .45))): add(x, marimba(m, .5), at, 1.1); add(x, vibes(m, .6), at, .75)      # B, E, and up to another B
    add(x, chord((64, 71, 76, 79), .50, .7, .006, .3), .45, .75)
    add(x, vibes(86, .5), .53, .45)                                # the last one doesn't belong. That's the new trick
    return x * env([(0, 1), (.78, 1), (d, 0)], d)


# ================================================================ Dinosaur Boots (meteor landing)

@fx("boots_drop", EVO, "Dinosaur Boots: two giant rubber boots fall from the sky. LEFT, and ALSO LEFT.", 3, -22, 1, 800, 4,
    real=((.8, 1.7), (100, 1300), (.2, .5), (.04, 1.2), "wellingtons thrown off a roof"), note="On frame 1 of Boots_Drop. They land on frames 8 and 12", hits=(.24,))
def _(r, i):
    x = np.zeros(secs(1.25))
    f = (1, 1.12, .9)[i]
    add(x, whistle([(0, 1100 * f), (.23, 520 * f)], .24, .06, .01, r) * env([(0, .3), (.24, 1)], .24), 0, .30)
    add(x, boot(r, f), .24, 1.2); add(x, boot(r, 1.14 * f), .37, 1.0)
    add(x, creak(r, .22, [(0, 45), (.22, 80)], (360, 780, 1500)), .76, .22)                                  # they look for the way
    return x


@fx("boots_step", EVO, "Dinosaur Boots: a step, with nobody in it.", 7, -26.5, 2, 200, 5, often=True, real=((.3, .8), (90, 1100), (0, .06), (.03, .6), "a wellington in a puddle"), note="On frames 1 and 19 of Boots_Walk")
def _(r, i):
    return boot(r, (1, 1.14, .92, 1.07, .97, 1.18, 1.03)[i], (1, .3, 1.4, .7, 1.2, .5, 0)[i])


@fx("boots_leave", EVO, "Dinosaur Boots: they click their heels twice, and jump home.", 3, -24, 1, 1500, 4, real=((1.0, 1.9), (150, 1500), (.5, 1.4), (.04, 1.6), "a dancer in wellingtons"), note="On frame 1 of Boots_Leave. The heels click on frames 18 and 26, they jump on frame 36", hits=(.57,))
def _(r, i):
    x = np.zeros(secs(1.75))
    f = (1, 1.1, .92)[i]
    add(x, boot(r, 1.1 * f, 0), .02, .35)
    for k, at in enumerate((.57, .835)): add(x, rubber(r, 230 * f * 1.1 ** k, .2, .2, .06, .4), at, 1.5); add(x, _thunk(r, .15, 2.2 * f), at, 1.1)
    add(x, squeak(r, [(0, 520 * f), (.16, 360 * f)], .17, .35, 1100), .98, .35)
    add(x, boing(r, 120 * f, .5, 11, .4), 1.17, .9); add(x, whistle([(0, 420 * f), (.45, 1700 * f)], .45, .05, .01, r) * env([(0, 0), (.08, 1), (.45, 0)], .45), 1.19, .35)
    return x


# ================================================================ Angry Palm (coconut mortar)

def palm_voice(r, f, d, v=("m", "o"), trill=.5):
    return lp(peak_eq(say(r, [(0, v[0]), (d * .3, v[1]), (d, v[0])], [(0, f), (d * .3, f * 1.35), (d, f * .85)], [(0, 0), (.03, 1), (d * .75, .8), (d, 0)], d, .88, .2, .02, trill=trill, trill_hz=21), 520, 4, 1.3), 2600)


@fx("palm_grow", EVO, "Angry Palm: the coconut cracks, and somebody who was asleep in it isn't any more.", 4, -23.5, 2, 250, 5,
    real=((.7, 1.5), (200, 2000), (0, .7), (.03, 1.2), "a door that opens upwards, and a bad mood"), note="On frame 1 of Palm_Grow, after mortar_land. He is full size on frame 13")
def _(r, i):
    x = np.zeros(secs(1.15))
    f = (1, 1.12, .9, 1.06)[i]
    add(x, modes(np.array([520, 860, 1390]) * f, [.05, .035, .02], [1, .6, .4], .1, .0004), 0, 1.6); add(x, crunch(r, .1, env([(0, 1900), (.1, 600)], .1), 500, 2600), .01, .8)
    add(x, creak(r, .40, [(0, 50), (.35, 190), (.4, 170)], (300 * f, 690, 1350)), .03, .70)
    add(x, _flap(r, 1.0, .12), .36, 1.0); add(x, _thunk(r, .25, 1.3 * f), .40, .8)
    add(x, palm_voice(r, 150 * f, (.42, .34, .5, .38)[i], (("m", "a"), ("m", "o"), ("@", "a"), ("m", "e"))[i], .8), .52, 1.3)      # HRRM!
    return x


@fx("palm_throw", EVO, "Angry Palm: he pulls a coconut out of his own hair and throws it.", 7, -26, 2, 150, 7, often=True,
    real=((.4, 1.0), (250, 1900), (.05, .5), (.03, .8), "a grumpy man and a coconut"), note="On frame 1 of Palm_Throw, the coconut leaves on frame 12. For the hit play mortar_land at volume 0.5 and pitch 1.25", hits=(.37,))
def _(r, i):
    x = np.zeros(secs(.75))
    f = 2 ** ((i * 3 % 7) / 10 - .25)
    add(x, bp(foam(r, secs(.16), 240), 900, 2900) * np.sin(np.pi * tline(.16) / .16), .02, .35); add(x, _pop(r, 1.4 * f), .15, .5)
    add(x, palm_voice(r, 185 * f, .20, ("@", "aoe"[i % 3]), .5), (.33, .36, .34, .37, .35, .33, .36)[i], (1.0, .7, 1.2, .5, .9, 1.3, .6)[i])
    add(x, whoosh(r, .32, 260 * f, 1200 * f, .25, 1.3, -.8), .33, (1.2, 1.6, .9, 1.4, 1.1, .8, 1.5)[i]); add(x, rubber(r, 170 * f, .15, .05, .05), .37, 1.0)
    return x


@fx("palm_grumble", EVO, "Angry Palm: he mutters, and lets off steam.", 5, -29.5, 1, 3500, 6, real=((.6, 1.6), (250, 2000), (0, 1.2), (.03, 1.3), "a neighbour behind a fence"), note="Now and then, with Palm_Grumble. For the seedling in the barrel at pitch 1.6 and half volume")
def _(r, i):
    n = (4, 3, 5, 4, 3)[i]
    x = np.zeros(secs(.17 * n + .62))
    for k in range(n): add(x, palm_voice(r, 140 * r.uniform(.85, 1.25), .15, ("m", "aoue"[(k + i) % 4]), .7), .16 * k, r.uniform(.6, 1))
    add(x, kettle(r, .5, r.uniform(.85, 1.1)), .16 * n + .04, .35)
    return x


@fx("palm_leave", EVO, "Angry Palm: he sinks into the ground. The last thing you see is his fist.", 3, -26, 1, 500, 5, real=((.9, 1.7), (150, 1700), (0, 1.1), (.04, 1.4), "an escalator with an opinion"), note="On frame 1 of Palm_Leave")
def _(r, i):
    x = np.zeros(secs(1.45))
    f = (1, 1.12, .9)[i]
    add(x, creak(r, .95, [(0, 120), (.95, 45)], (300 * f, 690, 1350)), 0, .5); add(x, crunch(r, 1.0, env([(0, 300), (.2, 700), (1.0, 200)], 1.0), 200, 1300), .05, .6)
    add(x, palm_voice(r, 190 * f, .55, ("m", "u"), .8) * env([(0, 1), (.55, .3)], .55), .22, .9)
    add(x, palm_voice(r, 230 * f, .14, ("m", "a"), .5), 1.02, .9); add(x, plop(r, 260 * f, .1, .6), 1.18, .8)
    return x


# ================================================================ Joyride (UFO)

@fx("joyride_loop", EVO, "Joyride: the roof is down, the scarf flaps, and he has his tongue out like a dog.", 1, -29, 2, loop=True, often=True, note="In 3D on the saucer, instead of ufo_hover_loop. The second one at pitch 1.1. With a full net at pitch 0.88")
def _(r, i):
    d = 4.8
    t = tline(d)
    f = 520 + 0 * t
    x = .55 * np.sin(TAU * 520 * t + 6 * np.sin(TAU * 2.5 * t) + 9 * np.sin(TAU * t / 2.4)) + .22 * np.sin(TAU * 1040 * t + 12 * np.sin(TAU * 2.5 * t) + 18 * np.sin(TAU * t / 2.4))
    x += .9 * loop_of(lambda s: svf(pink(r, secs(s), -.5), 700, 1.2)[1], d, .4) * (.7 + .3 * np.sin(TAU * t / 2.4))
    for k in range(16): add_wrapped(x, _flap(r, 1.3, .05), .3 * k + r.uniform(0, .06), .45)
    for at in (.7, 3.1): add_wrapped(x, lp(say(r, [(0, "w"), (.1, "i"), (.6, "i")], [(0, 380), (.25, 700), (.6, 610)], [(0, 0), (.1, 1), (.6, 0)], .6, 1.5, .15, trill=.4, trill_hz=11), 3800), at, .45)
    return x


@fx("joyride_scoop", EVO, "Joyride: the net goes through a whole group.", 5, -25, 2, 300, 6, real=((.6, 1.4), (300, 2100), (.2, .8), (.04, 1.1), "a butterfly net for surfers"), note="On frame 1 of Joyride_Scoop, the ring drags through the group on frames 10 to 20")
def _(r, i):
    x = np.zeros(secs(1.1))
    f = 2 ** ((i * 2 % 5) / 9 - .2)
    add(x, theremin(.5, [(0, 620 * f), (.3, 400 * f), (.5, 560 * f)], .03) * np.sin(np.pi * tline(.5) / .5), .02, .22)
    add(x, whoosh(r, .6, 280 * f, 1500 * f, .5, 1.2, -.8), .16, 1.5)
    for k in range(4): h = f * (1, 1.2, .85, 1.1)[k]; add(x, _pop(r, 1.2 * h), .33 + .075 * k, .55); add(x, lp(say(r, [(0, "@"), (.12, "ouia"[k])], [(0, 330 * h), (.12, 520 * h)], [(0, 0), (.02, 1), (.12, 0)], .13, 1.25, .2), 3200), .34 + .075 * k, .55)
    add(x, creak(r, .3, [(0, 40), (.3, 75)], (420, 900, 1700)), .70, .30)                                    # the net is heavy now
    return x


@fx("joyride_tip", EVO, "Joyride: all change! He tips everybody out over the next group.", 5, -25, 2, 300, 6, real=((.8, 1.6), (300, 2100), (.2, .9), (.04, 1.3), "a shopping bag with a hole"), note="On frame 1 of Joyride_Tip, everybody is out between frames 14 and 24. For the landing use surfer_bonk")
def _(r, i):
    x = np.zeros(secs(1.3))
    f = 2 ** ((i * 2 % 5) / 9 - .2)
    add(x, theremin(.4, [(0, 700 * f), (.25, 460 * f), (.4, 620 * f)], .05) * env([(0, 1), (.4, 0)], .4), 0, .30); add(x, squeak(r, [(0, 900 * f), (.18, 620 * f)], .19, .2, 1700), .10, .35)
    for k in range(6):
        h = f * (1, 1.22, .86, 1.1, .94, 1.3)[k]; at = .435 + .067 * k
        add(x, plop(r, 330 * h, .08, 2.0), at, .7); add(x, lp(say(r, [(0, "w"), (.05, "aoaeau"[k]), (.36, "o")], [(0, 430 * h), (.12, 520 * h), (.36, 270 * h)], [(0, 0), (.04, 1), (.36, 0)], .36, 1.22, .2), 3200), at, .42)
    add(x, lp(say(r, [(0, "i"), (.09, "i")], [(0, 640 * f), (.09, 820 * f)], [(0, 0), (.01, 1), (.09, 0)], .1, 1.6, .2, trill=.4, trill_hz=15), 4000), .98, .6); add(x, lp(say(r, [(0, "i"), (.12, "i")], [(0, 760 * f), (.12, 600 * f)], [(0, 0), (.01, 1), (.12, 0)], .13, 1.6, .2, trill=.4, trill_hz=15), 4000), 1.10, .6)
    return x


# ================================================================ Walkabout (black hole drain)

def lips(r, f=1.0, d=.16):
    """Two very large wet lips."""
    t = tline(d)
    x = np.tanh(3 * np.sin(phase(glide([(0, 95 * f), (d * .6, 150 * f), (d, 210 * f)], d) * (1 + .1 * lp(white(r, len(t)), 60) * 9)))) * np.sin(np.pi * t / d) ** .6
    return lp(x, 900 * f) + .7 * bp(foam(r, len(t), 220), 300, 1700) * np.sin(np.pi * t / d)


@fx("walkabout_rise", EVO, "Walkabout: the plug pops, and somebody pushes his mouth up through the drain.", 3, -23.5, 2, 500, 4, real=((.8, 1.5), (120, 1500), (.02, .8), (.04, 1.2), "a drain that has had enough"), note="On frame 1 of Walkabout_Rise, the plug pops on frame 5", hits=(.13,))
def _(r, i):
    x = np.zeros(secs(1.15))
    f = (1, 1.1, .92)[i]
    add(x, gurgle(r, .14, 160 * f, 300 * f, 20), 0, .5)
    add(x, _pop(r, .5 * f), .13, 1.6); add(x, plop(r, 150 * f, .2, 2.6), .13, 1.3)
    add(x, lips(r, .8 * f, .34), .26, .9); add(x, gurgle(r, .5, 180 * f, 330 * f, 12), .25, .8)
    for k in range(2): add(x, _pop(r, 1.5 * f * 1.15 ** k), .66 + .09 * k, .8); add(x, squeak(r, [(0, 620 * f), (.05, 900 * f)], .06, .25, 1500), .66 + .09 * k, .25)      # the eyes
    return x


@fx("walkabout_loop", EVO, "Walkabout: a hungry hole goes looking for lunch. The plug rattles along behind.", 1, -29, 2, loop=True, often=True, note="In 3D on the hole, instead of drain_loop. Two steps per 1.6 s, like Walkabout_Roam. The second one at pitch 1.1")
def _(r, i):
    d = 6.4
    t = tline(d)
    x = .8 * loop_of(lambda s: gurgle(r, s, 230, 230, 8), d, .3) + .5 * loop_of(lambda s: svf(foam(r, secs(s), 90, .5, -.9), 520, 1.2)[0], d, .4) * (.7 + .3 * np.sin(TAU * t / 1.6))
    for k in range(8):
        add_wrapped(x, lips(r, (1, .86)[k % 2], .26), .8 * k + .06, .55); add_wrapped(x, plop(r, 170, .14, .5), .8 * k + .30, .55)
        add_wrapped(x, chain(r, .2, 60), .8 * k + .42, .20); add_wrapped(x, modes([610, 1130, 1870], [.05, .03, .02], [1, .6, .3], .1, .0006), .8 * k + .50, .32)      # the plug hops
    for at, h in ((1.1, 1.0), (4.4, 1.2)): add_wrapped(x, lp(say(r, [(0, "m"), (.55, "m")], [(0, 98 * h), (.25, 135 * h), (.55, 90 * h)], [(0, 0), (.1, 1), (.55, 0)], .56, .7, .15), 1100), at, .75)      # mmm?
    return x


@fx("walkabout_gulp", EVO, "Walkabout: he opens wide, snaps shut, chews and swallows. Lunch.", 5, -24, 2, 400, 5, real=((1.0, 1.7), (120, 1500), (.2, 1.1), (.04, 1.4), "a hippo with table manners"), note="On frame 1 of Walkabout_Gulp. The lips snap shut on frame 14, he swallows on frame 28", hits=(.43,))
def _(r, i):
    x = np.zeros(secs(1.35))
    f = 2 ** ((i * 2 % 5) / 10 - .2)
    add(x, lp(say(r, [(0, "@"), (.15, "a"), (.4, "a")], [(0, 95 * f), (.4, 165 * f)], [(0, 0), (.1, .8), (.38, 1), (.4, 0)], .41, .68, .4), 1500), .02, .8); add(x, whoosh(r, .3, 250 * f, 900 * f, .85, 1.3, -.8), .13, .8)
    add(x, _thunk(r, .25, 1.3 * f), .43, 1.6); add(x, lips(r, 1.2 * f, .10), .43, 1.5); add(x, _pop(r, .8 * f), .43, .8)
    for k in range(3): add(x, lips(r, (.95, 1.1, .9)[k] * f, .11), .56 + .115 * k, .75)
    add(x, plop(r, 210 * f, .16, .4), .90, 1.7); add(x, gurgle(r, .22, 260 * f, 130 * f, 16), .93, .9)
    return x


@fx("walkabout_leave", EVO, "Walkabout: a burp, somebody's shorts, and the plug drops back into the hole.", 3, -24.5, 2, 500, 4, real=((1.2, 1.9), (90, 1300), (.3, 1.3), (.04, 1.5), "the end of a good lunch"), note="On frame 1 of Walkabout_Leave. The burp is on frame 11, the plug drops in on frame 36", hits=(.34,))
def _(r, i):
    x = np.zeros(secs(1.55))
    f = (1, 1.12, .88)[i]
    add(x, lips(r, .9 * f, .2), .05, .5)
    l = (.42, .34, .52)[i]
    add(x, lp(say(r, [(0, "a"), (l, "o")], [(0, 100 * f), (l * .4, 125 * f), (l, 72 * f)], [(0, 0), (.015, 1), (l * .7, .8), (l, 0)], l, .68, .25, trill=.85, trill_hz=25), 1900), .32, 1.7)
    add(x, _flap(r, 1.2, .08), .50, .7); add(x, gurgle(r, .45, 330 * f, 160 * f, 11), .72, .9)
    add(x, plop(r, 190 * f, .14, .5), 1.17, 1.4); add(x, _thunk(r, .2, 1.6 * f), 1.17, 1.0); add(x, chain(r, .15, 60), 1.20, .3)
    return x


# ================================================================ Finders Keepers (seagull swarm)

@fx("thief_grab", EVO, "Finders Keepers: a gull in a mask steals a board, and laughs about it.", 8, -26, 3, 130, 7, often=True, real=((.5, 1.1), (600, 2600), (.1, .8), (.03, .9), "a seagull with a criminal record"), note="On frame 1 of Thief_Grab, the claws close on frame 7. Instead of gull_dive", hits=(.25,))
def _(r, i):
    x = np.zeros(secs(.9))
    f = 2 ** ((i * 3 % 8) / 11 - .3)
    add(x, whoosh(r, .3, 400 * f, 1900 * f, .7, 1.5, -.6), .0, .8)
    add(x, modes(np.array([620, 1040, 1700]) * f, [.05, .035, .02], [1, .7, .4], .1, .0004), .25, 1.5); add(x, _pop(r, 1.4 * f), .25, .5)
    for k in range((4, 3, 5, 4, 3, 5, 4, 3)[i]): add(x, _caw(r, 860 * f * (1, 1.12, 1.0, .92, .86)[k], .07, .15), .38 + .095 * k, .62)      # heh heh heh
    return x


@fx("thief_victim", EVO, "Finders Keepers: hey, my board! He runs after it with steam coming out of his ears.", 8, -26.5, 2, 350, 7, often=True, real=((.7, 1.5), (450, 2600), (.05, 1.1), (.04, 1.3), "a man whose ice cream was just stolen"), note="On frame 1 of Surfer_Robbed or while he chases, for the closest ones")
def _(r, i):
    x = np.zeros(secs(1.25))
    f = 2 ** ((i * 3 % 8) / 9 - .4)
    v = (("e", "a"), ("o", "i"), ("a", "o"), ("e", "o"), ("i", "a"), ("o", "a"), ("e", "i"), ("a", "u"))[i]
    add(x, lp(say(r, [(0, "@"), (.04, v[0]), (.17, v[0])], [(0, 300 * f), (.08, 470 * f), (.17, 420 * f)], [(0, 0), (.02, 1), (.17, 0)], .17, 1.2, .2), 3800), 0, .9)
    l = (.5, .42, .58, .46, .54, .4, .5, .62)[i]
    add(x, lp(say(r, [(0, "m"), (.06, v[1]), (l, v[1])], [(0, 380 * f), (.15, 640 * f), (l, 520 * f)], [(0, 0), (.05, 1), (l * .8, .9), (l, 0)], l, 1.2, .25, trill=.5, trill_hz=9), 3800), .22, 1.0)
    add(x, kettle(r, .55, f ** .5), .55, (.55, .3, .6, .4, .2, .5, .35, .6)[i])
    return x


@fx("thief_drop", EVO, "Finders Keepers: the gull gets bored and lets go of the board.", 4, -28, 2, 200, 7, real=((.5, 1.2), (500, 2500), (0, .8), (.03, 1.0), "a seagull shrugging"), note="On frame 1 of Thief_Drop, he lets go on frame 6. Then thief_board when it hits the ground")
def _(r, i):
    x = np.zeros(secs(.95))
    f = (1, 1.12, .9, 1.2)[i]
    add(x, _caw(r, 760 * f, .13, .4), .03, .6); add(x, _pop(r, 1.5 * f), .21, .6)
    add(x, whistle([(0, 1500 * f), (.62, 560 * f)], .62, .05, .015, r) * env([(0, 0), (.08, 1), (.62, .6)], .62), .24, .55)
    return x


@fx("thief_board", EVO, "Finders Keepers: the board is back. It clatters on the road.", 5, -26, 2, 150, 8, real=((.4, 1.0), (300, 2300), (0, .06), (.03, .8), "a surfboard falling off a car"), note="When the falling board touches the ground")
def _(r, i):
    x = np.zeros(secs(.8))
    f = (1, 1.12, .9, 1.2, 1.05)[i]
    for k, (at, v) in enumerate(((0, 1), ((.17, .20, .14, .19, .16)[i], .6), ((.28, .33, .25, .31, .27)[i], .35), ((.35, .42, .32, .38, .345)[i], .2))):
        h = f * (1, 1.09, .95, 1.13)[k]
        add(x, modes(np.array([310, 590, 960, 1500]) * h, [.13, .10, .06, .03], [1, .8, .5, .3], .25, .0007), at, 1.4 * v); add(x, bp(white(r, secs(.05)), 400, 2300, 1) * np.exp(-tline(.05) / .006), at, .9 * v)
    return x


# ================================================================ Wobbly Tower (crab crew)

@fx("wobbly_build", EVO, "Wobbly Tower: nine crabs climb on top of each other. The sign says three.", 4, -24, 1, 800, 4, real=((1.4, 2.1), (450, 2700), (.2, 1.7), (.03, 1.9), "a circus with claws"), note="On frame 1 of Tower_Build, 24 frames a second. One lands every 0.13 s, the king last, on frame 38", hits=(.21,))
def _(r, i):
    x = np.zeros(secs(1.95))
    f = (1, 1.08, .93, 1.12)[i]
    add(x, crunch(r, .25, env([(0, 500), (.2, 1300), (.25, 200)], .25), 500, 2300), 0, .20); add(x, _thunk(r, .2, 1.8 * f), .21, 2.2)
    scale = (59, 62, 64, 67, 69, 71, 74, 76)                       # each hop is one step higher
    for k, m in enumerate(scale):
        at = .651 + .1292 * k
        add(x, boing(r, 260 * f * 1.09 ** k, .16, 17, .35), at - .20, .22)
        add(x, marimba(m + (0, 2, 0, 5)[i] * (i != 1), .3), at, .8); add(x, modes(np.array([700, 1220, 2050]) * f * 1.05 ** k, [.03, .02, .014], [1, .7, .4], .07, .0003), at, .8)
    add(x, crab_voice(r, 460 * f, .20, "ea"), 1.62, .9)            # ta-da
    return x


@fx("wobbly_loop", EVO, "Wobbly Tower: it creaks, it sways, and the one at the bottom is running.", 1, -31, 1, loop=True, often=True, note="In 3D on the tower. It sways once every 2 s, like Tower_Wobble. Instead of crab_run_loop")
def _(r, i):
    d = 6.0
    x = np.zeros(secs(d))
    for k in range(6): add_wrapped(x, creak(r, .55, [(0, 28), (.28, 52), (.55, 30)], ((330, 740, 1450), (390, 860, 1600))[k % 2]), 1.0 * k + .15, .50)
    for k in range(60): add_wrapped(x, modes(np.array([1100, 1850]) * r.uniform(.85, 1.2), [.014, .010], [1, .5], .03, .0002), .1 * k + r.uniform(0, .015), .30 * r.uniform(.6, 1))      # eight feet, in a hurry
    for k, at in enumerate((.6, 1.7, 2.9, 3.7, 4.8, 5.5)): add_wrapped(x, crab_voice(r, (430, 560, 390, 620, 480, 700)[k], .09, ("oa", "ie", "uo", "ia", "ao", "ei")[k]), at, .38)
    for k in range(6): add_wrapped(x, lp(say(r, [(0, "@"), (.12, "a")], [(0, 260), (.12, 230)], [(0, 0), (.04, 1), (.12, 0)], .13, 1.5, .9), 2600), k + .75, .28)                      # hff, hff
    return x


@fx("wobbly_snap", EVO, "Wobbly Tower: the king on top snaps at a flyer.", 4, -26, 1, 300, 6, often=True, real=((.3, .8), (500, 3000), (.05, .45), (.01, .6), "very large scissors, very high up"), note="On frame 1 of Tower_Snap, the claw is shut on frame 9", hits=(.33,))
def _(r, i):
    x = np.zeros(secs(.65))
    f = (1, 1.12, .9, 1.2)[i]
    add(x, creak(r, .28, [(0, 40), (.28, 110)], (420 * f, 920, 1700)), .02, .4)
    add(x, metal(r, 720 * f, 2800, 8, .05, .12, .0003), .33, 1.6); add(x, modes(np.array([540, 1180, 2150]) * f, [.05, .03, .02], [1, .7, .4], .1, .0003), .33, 1.5)
    add(x, crab_voice(r, 380 * f, .13, "ao"), .42, .6)
    return x


@fx("wobbly_fall", EVO, "Wobbly Tower: a long whistle, nine crabs, and all their pans.", 4, -21.5, 1, 600, 5, real=((1.5, 2.6), (300, 2700), (.75, 1.3), (.04, 2.1), "a kitchen shelf that gave up"), note="On frame 1 of Tower_Fall, 24 frames a second. It hits the ground on frame 21", hits=(.83,))
def _(r, i):
    x = np.zeros(secs(2.15))
    f = (1, 1.1, .92, 1.05)[i]
    add(x, creak(r, .34, [(0, 30), (.34, 80)], (330 * f, 740, 1450)), 0, .6)
    add(x, whistle([(0, 1500 * f), (.52, 480 * f)], .52, .05, .01, r) * env([(0, .3), (.3, 1), (.52, 1)], .52), .31, .50)
    for k in range(4): add(x, crab_voice(r, 560 * f * (1, 1.2, .86, 1.1)[k], .30, "ia"), .42 + .06 * k, .35)
    add(x, _thunk(r, .4, 1.1 * f), .83, 1.5)
    for k in range(9): add(x, metal(r, 420 * f * (1, 1.3, .8, 1.5, 1.1, .9, 1.7, 1.2, 1.0)[k], 2700, 7, .09, .22, .0005), .83 + .045 * k * r.uniform(.8, 1.2), 1.0 * .90 ** k)
    t = tline(.62); w = np.cumsum(1 / (.085 * .87 ** np.arange(16)) * 0 + .085 * .87 ** np.arange(16))
    for k, at in enumerate(w[:11]): add(x, modes(np.array([880, 1490, 2380]) * f, [.05, .03, .02], [1, .6, .3], .08, .0003), 1.26 + at, .5 * .87 ** k)      # one lid turns until it lies flat
    return x


# ================================================================ Frying Pan (fire trail)

@fx("pan_closes", EVO, "Frying Pan: the circle is closed. CLANG.", 3, -20.5, 1, 1200, 4, prio="high", real=((.9, 2.0), (200, 2100), (0, .1), (.10, 1.7), "a frying pan as big as a house"), note="The moment the loop closes and the pan appears, 24 frames a second. Pitch 1.15 for a small pan, 0.9 for the biggest")
def _(r, i):
    x = np.zeros(secs(1.6))
    f = (1, 1.14, .87)[i]
    add(x, modes(np.array([196, 331, 523, 742, 1130, 1690, 2380]) * f, [.55, .5, .42, .30, .20, .12, .07], [1, .9, .9, .6, .45, .3, .2], 1.5, .0008), 0, 1.0)
    add(x, _thunk(r, .4, .95 * f), 0, 1.4); add(x, bp(white(r, secs(.05)), 500, 2600, 1) * np.exp(-tline(.05) / .005), 0, 1.4)
    add(x, sizzle(r, 1.1, 500) * env([(0, 0), (.15, .4), ((.6, .3, .8)[i], 1), (1.1, 0)], 1.1), .25, (.30, .5, .18)[i])
    return x


@fx("pan_sizzle_loop", EVO, "Frying Pan: everything in it sizzles. One loop for the whole pan.", 1, -28, 1, loop=True, often=True, note="In 3D on the pan, on top of fire_loop. For the hopping surfers use surfer_voice_hot")
def _(r, i):
    d = 5.0
    x = .85 * loop_of(lambda s: sizzle(r, s, 420), d, .4) + .35 * loop_of(lambda s: bp(foam(r, secs(s), 160, .6, -.6), 700, 2300), d, .4)
    for k in range(34): add_wrapped(x, plop(r, r.uniform(380, 900), .05, 1.7), r.uniform(0, d), .30 * r.uniform(.4, 1))      # butter
    for k in range(5): add_wrapped(x, _pop(r, r.uniform(1.2, 1.9)), k + r.uniform(0, .7), .40)
    return x


@fx("pan_butter_drop", EVO, "Frying Pan: a pat of butter falls in, and makes himself comfortable.", 3, -24.5, 1, 1200, 5, real=((.7, 1.5), (180, 1900), (.2, .8), (.04, 1.2), "a man on an air bed, made of butter"), note="On frame 1 of Butter_Drop, 24 frames a second. He lands on frame 9", hits=(.33,))
def _(r, i):
    x = np.zeros(secs(1.2))
    f = (1, 1.1, .92)[i]
    add(x, whistle([(0, 900 * f), (.33, 420 * f)], .33, .06, .01, r) * env([(0, .2), (.33, 1)], .33), 0, .35)
    add(x, rubber(r, 120 * f, .3, .05, .10, .3), .33, 1.3); add(x, plop(r, 210 * f, .16, .4), .34, 1.3); add(x, bp(white(r, secs(.1)), 220, 1500, 1) * np.exp(-tline(.1) / .014), .33, 1.3)
    add(x, rubber(r, 150 * f, .2, .05, .07, .3), .58, .6); add(x, sizzle(r, .5, 500) * env([(0, 1), (.5, 0)], .5), .36, .35)
    add(x, lp(say(r, [(0, "a"), (.35, "a")], [(0, 215 * f), (.35, 140 * f)], [(0, 0), (.06, 1), (.35, 0)], .36, 1.0, .5), 2300), .80, .8)      # aaah
    return x


@fx("pan_butter_melt", EVO, "Frying Pan: he melts with a smile. The sunglasses go last.", 3, -26, 1, 1200, 5, real=((1.0, 1.9), (150, 1900), (.05, 1.3), (.04, 1.6), "a very happy candle"), note="On frame 1 of Butter_Melt. Then the pan shrinks: pan_gone")
def _(r, i):
    x = np.zeros(secs(1.65))
    f = (1, 1.1, .92)[i]
    add(x, lp(say(r, [(0, "a"), (.5, "o"), (1.05, "u")], [(0, 230 * f), (.2, 260 * f), (1.05, 80 * f)], [(0, 0), (.06, 1), (.8, .7), (1.05, 0)], 1.05, .95, .2, trill=.15, trill_hz=6), 2100), 0, .9)
    add(x, sizzle(r, 1.3, 450) * env([(0, .2), (.8, 1), (1.3, 0)], 1.3), 0, .5); add(x, gurgle(r, .5, 330 * f, 170 * f, 10), .7, .6)
    for k in range(2): add(x, modes(np.array([1450, 2350]) * f, [.05, .03], [1, .5], .1, .0002), 1.30 + .09 * k, .7 * .6 ** k)                # clink
    return x


@fx("pan_gone", EVO, "Frying Pan: the pan shrinks away, and somebody forgot to jump.", 3, -24, 1, 1200, 5, real=((.5, 1.3), (250, 2300), (.05, .6), (.04, 1.0), "a gong going backwards"), note="When Pan_Size runs backwards, 0.33 s", hits=(.33,))
def _(r, i):
    x = np.zeros(secs(.95))
    f = (1, 1.08, .93)[i]
    y = modes(np.array([262, 442, 698, 990, 1500]) * f, [.12, .10, .08, .06, .04], [1, .9, .8, .5, .3], .33, .001)[::-1]
    add(x, y, .0, 1.2); add(x, sizzle(r, .35, 500) * env([(0, 1), (.35, .2)], .35), 0, .7); add(x, _pop(r, .9 * f), .33, 1.2); add(x, svf(white(r, secs(.5)), 1500 * f, 1.4)[1] * env([(0, 0), (.02, 1), (.5, 0)], .5), .33, .5)
    return x


# ================================================================ Walkies (tornado drift)

def growl(r, d, f, v=1.0):
    """Half dog, half weather."""
    n = secs(d)
    f = np.broadcast_to(np.asarray(f, float), (n,))
    p = phase(f)
    g = .5 + .5 * np.sin(phase(np.full(n, 27.0)) + 2 * np.sin(phase(np.full(n, 3.0))))
    return v * (lp(np.tanh(2.5 * np.sin(p)) * (.35 + .65 * g), 620, 2) + .8 * svf(pink(r, n, -.7), f * 4.2, 2.2)[1] * (.5 + .5 * g))


@fx("fluffy_appear", EVO, "Walkies: he pours up from the ground, pulls up his shorts, and the collar snaps shut. WOOF.", 3, -22, 1, 800, 4, real=((1.0, 1.9), (120, 1700), (.3, 1.2), (.04, 1.6), "a storm that has heard the word 'walkies'"), note="On frame 1 of Fluffy_Appear, 24 frames a second. The collar snaps on frame 18", hits=(.71,))
def _(r, i):
    x = np.zeros(secs(1.6))
    f = (1, 1.1, .92)[i]
    add(x, whoosh(r, .75, 160, 1100, .75, 1.2, -.9), 0, 1.5); add(x, growl(r, .65, glide([(0, 60 * f), (.65, 135 * f)], .65)) * env([(0, 0), (.5, 1), (.65, .5)], .65), .02, .7)
    add(x, rubber(r, 210 * f, .18, .2, .06, .4), .71, .9); add(x, metal(r, 900 * f, 2800, 6, .06, .15, .0004), .71, 1.3); add(x, _thunk(r, .2, 1.8 * f), .71, 1.0)
    add(x, bark(r, 165 * f, .20, 1, .80), .90, 1.5); add(x, bark(r, 180 * f, .16, 1, .80), 1.17, 1.1)
    return x


@fx("fluffy_loop", EVO, "Walkies: a tornado called Fluffy strains at his lead. Half growl, half wind.", 1, -28, 1, loop=True, often=True, note="In 3D on him, instead of tornado_loop. He sways once every 2 s, like Fluffy_Loop. Pitch 1.1 while he swings to the other side")
def _(r, i):
    d = 6.0
    t = tline(d)
    s = np.sin(TAU * t / 2)
    ph = TAU * 98 * t - 9 * (np.cos(TAU * t / 2) - 1)
    g = .5 + .5 * np.sin(TAU * 27 * t + 2 * np.sin(TAU * 3 * t))
    x = .85 * loop_filter(np.tanh(2.5 * np.sin(ph)) * (.35 + .65 * g), lambda y: lp(y, 620, 2)) * (.7 + .3 * s)
    x += 1.3 * loop_of(lambda q: svf(pink(r, secs(q), -.7), 430, 2.0)[1], d, .5) * (.65 + .35 * s) * (.6 + .4 * g)
    for k in range(3): add_wrapped(x, chain(r, .16, 55), 2.0 * k + .9, .22)                                  # the bone tag
    for at in (1.4, 3.9, 5.2): add_wrapped(x, lp(say(r, [(0, "@"), (.09, "a")], [(0, 190), (.09, 170)], [(0, 0), (.03, 1), (.09, 0)], .1, .85, .9), 2100), at, .50)      # hff
    return x


@fx("fluffy_bark", EVO, "Walkies: he has seen somebody.", 5, -25.5, 1, 1800, 6, real=((.15, .9), (150, 1700), (0, .6), (.02, .7), "a big dog in a drainpipe"), note="When he catches a surfer, not every time")
def _(r, i):
    x = np.zeros(secs(.85))
    f = (165, 185, 150, 175, 200)[i]
    for k in range((1, 2, 1, 3, 2)[i]): add(x, bark(r, f * (1, 1.08, 1.0)[k], .17, 1, .80), .21 * k, 1.2 * .9 ** k); add(x, whoosh(r, .2, 250, 900, .3, 1.4, -.8), .21 * k, .5)
    return x


@fx("fluffy_lead", EVO, "Walkies: the lead creaks when it's taut.", 6, -30, 1, 700, 8, often=True, real=((.2, .8), (300, 2300), (0, .6), (.02, .7), "a leather belt after dinner"), note="Each time he swings to the other side")
def _(r, i):
    x = np.zeros(secs(.6))
    f = (1, 1.15, .88, 1.25, .95, 1.08)[i]
    d = (.34, .26, .42, .22, .38, .30)[i]
    add(x, creak(r, d, [(0, 38 * f), (d * .6, 95 * f), (d, 60 * f)], (430 * f, 950, 1800)), 0, 1.0)
    if i % 2: add(x, rubber(r, 240 * f, .15, .1, .05), d, .5)
    return x


@fx("fluffy_shake", EVO, "Walkies: he shakes himself like a wet dog, everybody flies, and he's gone.", 3, -22.5, 1, 800, 5, real=((1.1, 1.9), (150, 2100), (.1, 1.0), (.04, 1.6), "a wet dog in a hallway"), note="On frame 1 of Fluffy_Shake, 24 frames a second. He shakes from frame 5 to 25")
def _(r, i):
    x = np.zeros(secs(1.6))
    f = (1, 1.08, .93)[i]
    n = (11, 9, 13)[i]
    for k in range(n):                                             # flap flap flap flap
        at = .17 + .87 / n * k
        v = np.sin(np.pi * (k + .8) / (n + .6))
        add(x, _flap(r, (.85, 1.05)[k % 2] * f, .07), at, 1.3 * v); add(x, bp(foam(r, secs(.09), 260), 500, 2600) * np.sin(np.pi * tline(.09) / .09), at, .9 * v)
    add(x, chain(r, .8, 90), .18, .35)
    for k in range(3): h = f * (1, 1.2, .86)[k]; add(x, lp(say(r, [(0, "w"), (.05, ("aoi", "eua", "iao")[i][k]), (.4, "o")], [(0, 330 * h), (.15, 540 * h), (.4, 330 * h)], [(0, 0), (.05, 1), (.4, 0)], .4, 1.22, .2), 3200), .40 + (.16, .24, .10)[i] * k, (.42, .6, .3)[i])
    add(x, whoosh(r, .5, 1100, 250, .25, 1.2, -.8), 1.02, .8); add(x, bark(r, 230 * f, .10, 1, .9), 1.24, .5)
    return x


# ================================================================ Sticky Ball (beach ball)

def gum(r, f=1.0, d=.14):
    """Chewing gum under a shoe."""
    t = tline(d)
    p = glide([(0, 260 * f), (d, 620 * f)], d)
    return svf(np.tanh(3 * np.sin(phase(p * .5))) * (.5 + .5 * np.sin(phase(np.full(len(t), 70.0)))), p * 1.6, 3)[1] * np.sin(np.pi * t / d) ** .7


@fx("sticky_loop", EVO, "Sticky Ball: a ball of bubblegum rolls over the road.", 1, -30.5, 3, loop=True, often=True, note="In 3D on the ball. One turn per second at 12.6 m/s, like Sticky_Roll, so pitch follows the speed, 0.7 to 1.2")
def _(r, i):
    d = 5.0
    t = tline(d)
    x = .7 * loop_of(lambda s: bp(pink(r, secs(s), -1.0), 110, 480), d, .4) * (.8 + .2 * np.sin(TAU * t))
    for k in range(30): add_wrapped(x, gum(r, r.uniform(.8, 1.35), r.uniform(.10, .17)), k / 6 + r.uniform(0, .05), .50 * r.uniform(.6, 1))
    for k in range(10): add_wrapped(x, plop(r, r.uniform(260, 420), .08, .5), .5 * k + r.uniform(0, .1), .45)
    for at, h in ((.8, 1.0), (2.7, 1.25), (4.1, .85)): add_wrapped(x, lp(say(r, [(0, "w"), (.08, "u"), (.5, "i")], [(0, 330 * h), (.25, 560 * h), (.5, 440 * h)], [(0, 0), (.1, 1), (.5, 0)], .5, 1.25, .2), 2900), at, .30)      # they take it well
    return x


@fx("sticky_stick", EVO, "Sticky Ball: smack. Another one.", 9, -27.5, 3, 70, 9, often=True, real=((.12, .6), (250, 2000), (0, .3), (.02, .5), "a flip-flop on hot chewing gum"), note="Each time a surfer sticks to the ball")
def _(r, i):
    x = np.zeros(secs(.48))
    f = 2 ** ((i * 4 % 9) / 10 - .3)
    add(x, _pop(r, 1.1 * f), 0, .9); add(x, plop(r, 300 * f, .09, .5), 0, 1.2); add(x, gum(r, f, .13), .03, .9)
    if i % 3: add(x, lp(say(r, [(0, "@"), (.05, "oui"[i % 3]), (.25, "i")], [(0, 340 * f), (.1, 560 * f), (.25, 480 * f)], [(0, 0), (.03, 1), (.25, 0)], .25, 1.25, .2), 3200), .10, .55)
    return x


@fx("sticky_full", EVO, "Sticky Ball: he's full. He swells...", 3, -26, 2, 500, 5, real=((.6, 1.0), (300, 2100), (.3, .9), (.005, .6), "a balloon that knows what is coming"), note="On frame 1 of Sticky_Full, 0.83 s. sticky_burst follows on its last frame")
def _(r, i):
    d = .84
    x = np.zeros(secs(d))
    f = (1, 1.1, .92)[i]
    add(x, squeak(r, [(0, 260 * f), (.4, 420 * f), (.8, 900 * f)], .82, .35, 1100), 0, .9)
    add(x, svf(pink(r, secs(.8), -.4), glide([(0, 400 * f), (.8, 1900 * f)], .8), 2)[1] * env([(0, .2), (.75, 1), (.8, .6)], .8), 0, .5)
    for k in range(5): add(x, gum(r, f * 1.1 ** k, .1), .10 + .14 * k, .5)
    return x * env([(0, .25), (.78, 1), (d, 0)], d, 1.4)


@fx("sticky_burst", EVO, "Sticky Ball: ...and bursts. Everybody flies, and his face stays.", 4, -20.5, 2, 300, 5, prio="high", real=((.8, 1.7), (180, 2100), (0, .2), (.05, 1.4), "the biggest bubble anybody ever blew"), note="On frame 1 of Gum_Burst")
def _(r, i):
    x = np.zeros(secs(1.4))
    f = (1, 1.1, .92, 1.05)[i]
    add(x, _pop(r, .45 * f), 0, 2.0); add(x, _thunk(r, .4, 1.1 * f), 0, 1.4); add(x, bp(white(r, secs(.2)), 300, 2700, 1) * np.exp(-tline(.2) / .028), 0, 1.6)
    for k in range(4): h = f * (1, 1.2, .85, 1.1)[k]; add(x, lp(say(r, [(0, "w"), (.05, "aoue"[k]), (.5, "o")], [(0, 360 * h), (.18, 600 * h), (.5, 340 * h)], [(0, 0), (.05, 1), (.5, 0)], .5, 1.22, .2), 3200), .06 + .05 * k, .42)
    for k in range(8): add(x, plop(r, r.uniform(200, 430) * f, .10, .5), .42 + .055 * k * r.uniform(.8, 1.3), .75 * .92 ** k)                 # splat, splat
    add(x, lp(say(r, [(0, "@"), (.3, "o")], [(0, 170 * f), (.3, 120 * f)], [(0, 0), (.05, 1), (.3, 0)], .3, .9, .2, trill=.5, trill_hz=7), 1500), .98, .5)      # ooh
    return x


# ================================================================ Dizzy Board (boomerang)

@fx("dizzy_unfold", EVO, "Dizzy Board: he stops in the air and unfolds two more arms. Clack, clack, clack.", 4, -26, 2, 200, 6, real=((.5, 1.0), (450, 2700), (.1, .6), (.02, .8), "a very confident penknife"), note="On frame 1 of Dizzy_Unfold. The arms snap out on frames 8, 11 and 14", hits=(.235,))
def _(r, i):
    x = np.zeros(secs(.85))
    f = (1, 1.1, .92, 1.16)[i]
    add(x, squeak(r, [(0, 900 * f), (.16, 560 * f)], .17, .2, 1700), 0, .45)
    for k, at in enumerate((.235, .335, .435)): add(x, modes(np.array([560, 980, 1640]) * f * 1.14 ** k, [.05, .035, .02], [1, .7, .4], .1, .0003), at, 1.4); add(x, ratchet(r, .04, 2, 1700 * f * 1.14 ** k), at - .04, .5)
    add(x, whoosh(r, .4, 300 * f, 1300 * f, .8, 1.3, -.7), .40, .9)
    return x


@fx("dizzy_loop", EVO, "Dizzy Board: he thinks he's a helicopter.", 1, -29, 3, loop=True, often=True, note="In 3D on the board while he hovers, instead of boomerang_loop. Two turns per 0.8 s with four arms, like Dizzy_Hover. In 0.3 s. While he's dizzy, pitch down to 0.6 over 1 s")
def _(r, i):
    d = 4.8
    t = tline(d)
    chop = (.5 + .5 * np.sin(TAU * 10 * t)) ** 2.2
    x = 1.0 * loop_of(lambda s: svf(pink(r, secs(s), -.4), 850, 1.3)[1], d, .4) * (.22 + .78 * chop)
    x += .5 * loop_of(lambda s: bp(pink(r, secs(s), -.9), 160, 520), d, .4) * (.4 + .6 * np.roll(chop, secs(.02)))
    x += .16 * np.sin(TAU * 220 * t + 1.6 * np.sin(TAU * 10 * t)) * (.5 + .5 * chop)
    for k in range(4): add_wrapped(x, _flap(r, 1.2, .10), 1.2 * k + r.uniform(0, .6), .35)                    # somebody's flip-flop goes round, too
    return x


@fx("dizzy_blown", EVO, "Dizzy Board: the wind blows a surfer away, bottom first.", 8, -27.5, 3, 110, 8, often=True, real=((.4, 1.0), (350, 2300), (.05, .6), (.03, .8), "a deck chair on a windy day"), note="On frame 1 of Surfer_BlownAway")
def _(r, i):
    x = np.zeros(secs(.75))
    f = 2 ** ((i * 3 % 8) / 10 - .3)
    add(x, whoosh(r, .5, 320 * f, 1500 * f, .35, 1.3, -.7), 0, 1.2); add(x, _flap(r, 1.0 * f, .09), .06, .7)
    if i % 4 != 3: add(x, lp(say(r, [(0, "w"), (.06, "ouae"[i % 4]), (.42, "o")], [(0, 340 * f), (.15, 600 * f), (.42, 420 * f)], [(0, 0), (.05, 1), (.42, 0)], .42, 1.22, .25), 3200), .08, .65)
    return x


@fx("dizzy_sick", EVO, "Dizzy Board: now he feels it himself. His eyes roll over, and the wind stops.", 3, -26, 2, 500, 5, real=((1.0, 1.9), (200, 1700), (.05, 1.3), (.04, 1.6), "a spinning top with regrets"), note="On frame 1 of Dizzy_TurnSick, one second before the wind stops. It's the sign that he's about to go home")
def _(r, i):
    d = 1.4
    x = np.zeros(secs(d + .1))
    f = (1, 1.1, .92)[i]
    t = tline(d)
    w = np.sin(phase(glide([(0, 6), (d, 2.2)], d)))
    add(x, lp(say(r, [(0, "u"), (.7, "o"), (d, "u")], [(0, 360 * f), (.3, 420 * f), (d, 190 * f)], [(0, 0), (.08, 1), (1.0, .7), (d, 0)], d, 1.05, .15, trill=.3, trill_hz=5), 2300)[:len(t)] * (.65 + .35 * w), 0, 1.0)
    add(x, svf(pink(r, len(t), -.4), glide([(0, 850), (d, 330)], d), 1.3)[1] * np.maximum(np.sin(phase(glide([(0, 10), (d, 3.5)], d))), 0) * env([(0, 1), (d, 0)], d), 0, .9)
    for k in range(4): add(x, vibes((88, 83, 86, 79)[k], .3), .30 + .24 * k, .22)                            # stars
    add(x, plop(r, 330 * f, .07, 2.0), 1.30, .6)                   # hic
    return x
