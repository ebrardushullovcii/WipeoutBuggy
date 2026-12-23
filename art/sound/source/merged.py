"""Four merged towers. Two characters who know each other's sounds already, so each one keeps the voice it had. Times come from art/merged-towers."""
from effects import *
from effects import _thunk, _pop, _flap
from bosses import quake
from finale import VALLEY
from handbag import stuff
from king import big_water
from newcomers import small
from racing import creak, people
from towers import arc
from towers2 import coach, lord, pea_whistle, pull_chain, walrus, watcher
from drivers import slurp
from weapons import rubber, tuba, whistle
from weapons2 import gurgle, ratchet

TRAP, FLUME, SLUSH, FRANK = "Speed Trap", "Flume of Doom", "Slushie Machine", "Frankenfridge"


@fx("towers_merge", "Building", "Two towers become one. They have been waiting for this.", 1, -15.5, 1, 0, 0, prio="high", real=((1.8, 3.4), (150, 2100), (.4, 1.8), (.2, 3.0), "two houses getting married"), note="Once, when two linked towers merge. The new tower should be complete at 0.95 s", hits=(.95,))
def _(r, i):
    x = np.zeros(secs(2.7))
    for k in range(2): add(x, creak(r, .8, [(0, 24), (.8, 70)], ((230, 520, 1000), (290, 640, 1250))[k]), .02 + .06 * k, .55)
    add(x, whoosh(r, .9, 160, 1200, .92, 1.2, -.9), .02, 1.5); add(x, svf(np.tanh(3 * np.sin(phase(glide([(0, 98), (.9, 392)], .9)))), glide([(0, 300), (.9, 2100)], .9), 2)[1] * env([(0, 0), (.85, 1), (.9, 0)], .9, 1.5), .04, .35)
    add(x, _thunk(r, .6, .75), .95, 2.0); add(x, quake(r, 1.0, .9), .95, 1.3); add(x, modes([196, 294, 392, 588, 988], [.6, .5, .4, .3, .2], [1, .8, .7, .4, .3], 1.2, .001), .95, .8)
    add(x, chord((40, 47, 52, 56, 59, 64), 1.6, 1, .012, .6), .96, .9)
    for k, m in enumerate((76, 80, 83, 88)): add(x, vibes(m, 1.1), 1.10 + .09 * k, .45)
    return x


# ================================================================ Speed Trap: Glare and Whistler

@fx("speedtrap_attack", TRAP, "NO RUNNING! He whistles, she takes the photo, he writes the ticket, and pins them to the wall of shame.", 2, -17.5, 1, 0, 2, prio="high",
    real=((4.2, 5.4), (400, 2700), (.4, 1.2), (.05, 4.6), "a traffic warden with a photographer"), note="On frame 1 of SpeedTrap_Attack, the whole 5 s in one file. The flash is on frame 18, that's when everybody stops: play speedtrap_caught on the closest ones", hits=(.57,))
def _(r, i):
    x = np.zeros(secs(5.0))
    f = (1, 1.06)[i]
    add(x, _flap(r, 1.0, .08), .02, .4)
    add(x, pea_whistle(r, .72, 2050 * f), .26, .55)
    add(x, modes(np.array([620, 1150, 1900, 2900]) * f, [.05, .04, .03, .02], [1, .8, .6, .4], .1, .0002), .57, 2.6); add(x, _pop(r, .7 * f), .57, 1.6); add(x, bp(white(r, secs(.5)), 700, 3300, 1) * np.exp(-tline(.5) / .09), .57, 1.5)      # FLASH
    t = tline(.9); add(x, np.sin(phase(glide([(0, 1900), (.9, 3300)], .9))) * env([(0, 0), (.1, 1), (.9, 0)], .9), .70, .05)                                                    # it charges again
    t = tline(.62); add(x, bp(np.tanh(3 * np.sin(phase(np.full(len(t), 88.0 * f)))) * (.7 + .3 * np.sin(TAU * 21 * t)), 300, 2300) * env([(0, 0), (.03, 1), (.6, 1), (.62, 0)], .62), .84, .45)      # bzzzz: the photo
    for k in range(17): add(x, bp(white(r, secs(.05)), 1300, 3600) * np.sin(np.pi * tline(.05) / .05), 1.52 + .083 * k + r.uniform(0, .02), .32 * r.uniform(.6, 1))              # scribble, scribble
    add(x, modes(np.array([760, 1300, 2100]) * f, [.05, .03, .02], [1, .6, .3], .1, .0003), 2.03, 1.4)                                                                           # pinned
    add(x, walrus(r, [(0, "m"), (.14, "m"), (.22, "o"), (.5, "@")], [(0, 150 * f), (.2, 200 * f), (.5, 140 * f)], .52), 3.42, .6)
    add(x, rip_(r, f), 3.10, .7); add(x, _flap(r, 1.4, .07), 3.43, 1.3)                                       # and here is the ticket
    for k, m in enumerate((71, 67)): add(x, tuba(m - 12, .16, .7, .3), 3.55 + .17 * k, .5)
    add(x, _flap(r, 1.5, .05), 4.52, .5)
    return x


def rip_(r, f=1.0):
    t = tline(.2)
    return bp(white(r, len(t)), 700 * f, 3300, 1) * (.3 + .7 * (np.sin(phase(np.full(len(t), 95.0))) > 0)) * env([(0, .3), (.16, 1), (.2, 0)], .2)


@fx("speedtrap_caught", TRAP, "Caught. A surfer digs in his heels, hides his board, and looks guilty.", 7, -26, 3, 90, 7, often=True, real=((.5, 1.2), (350, 2300), (0, .8), (.03, 1.0), "a boy with a football beside a broken window"), note="On frame 1 of Surfer_Caught, 0 to 5 frames after the flash")
def _(r, i):
    x = np.zeros(secs(.98))
    f = 2 ** ((i * 3 % 7) / 9 - .35)
    add(x, squeak(r, [(0, 900 * f), (.16, 600 * f)], .17, .3, 1500), 0, .6); add(x, bp(foam(r, secs(.25), 160), 500, 2300) * env([(0, 1), (.25, 0)], .25), 0, .6)      # skid
    add(x, small(r, ([(0, .14, "@@", (1.1, 1.0), 1), (.18, .26, "ou", (1.2, .9), 1)], [(0, .4, "ou", (1.4, 1.1, .9), 1)], [(0, .16, "mm", (1.0, 1.1), 1), (.2, .2, "mm", (1.3, 1.0), .9)], [(0, .3, "@i", (1.3, 1.6), 1)])[i % 4], 310 * f), .26, .9)
    if i % 3 == 0: add(x, whistle([(0, 1300 * f), (.12, 1500 * f), (.3, 1250 * f)], .3, .06, .012, r) * env([(0, 0), (.03, 1), (.3, 0)], .3), .66, .3)      # nothing to see here
    return x


@fx("speedtrap_knocked", TRAP, "The Speed Trap is knocked out. She blinks, for the first time since 1887.", 1, -16, 1, 0, 0, prio="high", real=((1.7, 3.2), (150, 2100), (.1, 1.9), (.05, 2.7), "a camera and a policeman fainting"), note="On frame 1 of SpeedTrap_KnockedOut. Her counter drops to zero on frame 24")
def _(r, i):
    x = np.zeros(secs(2.5))
    add(x, _thunk(r, .4, .9), 0, 1.4); add(x, metal(r, 420, 2200, 10, .12, .4, .001), 0, .9)
    add(x, squeak(r, [(0, 640), (.25, 420)], .26, .35, 1200), .28, .6); add(x, modes([310, 620, 1050], [.06, .04, .03], [1, .6, .3], .12, .001), .54, 1.2)      # one enormous eyelid
    add(x, ratchet(r, .22, 11, 1700), .60, .9); add(x, modes([880, 1320, 2210], [.3, .2, .1], [1, .5, .3], .5, .0003), .83, .7)      # 0
    y = pea_whistle(r, .8, 1500); add(x, y * np.linspace(1, 0, len(y)) ** 1.5, .95, .3)
    add(x, _thunk(r, .4, .75), 1.70, 1.3); add(x, _flap(r, .8, .1), 1.95, .6)
    return x


# ================================================================ Flume of Doom: Gurgle and Kicker

@fx("flume_ride", FLUME, "She yanks the chain, he opens wide, and eight surfers go up his tongue, once round the tower and out of her megaphone. That was a six.", 2, -16.5, 1, 0, 2, prio="high",
    real=((4.2, 5.2), (250, 2100), (.7, 3.2), (.1, 4.4), "a water park for people who didn't ask"), note="On frame 1 of Ride, the whole 4.8 s in one file. He sucks from 0.55 s, the first one flies out at 2.05 s, the last one at 3.17 s", hits=(2.05,))
def _(r, i):
    x = np.zeros(secs(4.9))
    f = (1, 1.07)[i]
    add(x, _flap(r, 1.0, .08), 0, .5); add(x, creak(r, .3, [(0, 40), (.3, 85)], (380, 820, 1600)), .12, .5); add(x, pull_chain(r), .46, .9)
    e = env([(0, 0), (.15, .8), (1.0, 1), (1.6, .5), (2.7, .4), (3.2, 0)], 3.2)
    add(x, big_water(r, 3.2, e, 260, 1500, 120), .55, .9); add(x, gurgle(r, 1.4, 230 * f, 480 * f, 13) * env([(0, 0), (.1, 1), (1.4, .3)], 1.4), .55, 1.2)
    for k in range(8):
        h = f * (1, 1.2, .86, 1.1, .95, 1.28, .9, 1.15)[k]
        at = .55 + .16 * k
        add(x, plop(r, 260 * h, .10, 2.0), at, .8)                 # thwup
        d = 1.5                                                    # the tube goes round, so they come and go
        y = lp(say(r, [(0, "u"), (.7, "a"), (d, "i")], [(0, 260 * h), (.5, 420 * h), (d, 560 * h)], [(0, 0), (.1, .7), (1.2, .8), (d, 1)], d, 1.25, .2), 1500)
        add(x, y * (.55 + .45 * np.sin(phase(np.full(len(y), 1.4)) + k)), at, .13)
        out = 2.05 + .16 * k
        add(x, _pop(r, .8 * h), out, 1.1); add(x, tuba(43 + (0, 2, 4, 7, 4, 7, 9, 12)[k], .12, .8, .5), out, .55)      # out of a megaphone
        add(x, small(r, [(0, .55, "wa" + "oiueaoiu"[k], (1.3, 1.9, 1.2), 1)], 330 * h), out + .02, .32)
    for k in range(3): add(x, _flap(r, 1.4, .05), 2.22 + .05 * k, .5)                                         # the card
    add(x, people(r, .8, 12, lambda q: q.uniform(0, .3)), 3.25, .40)
    add(x, squeak(r, [(0, 560 * f), (.1, 700 * f)], .11, .2, 1300), 3.60, .3)                               # he dabs his mouth
    return x


@fx("flume_knocked", FLUME, "The Flume of Doom is knocked out. Both faint, one of them politely.", 1, -16, 1, 0, 0, prio="high", real=((2.4, 4.4), (150, 1900), (.02, 2.6), (.1, 3.9), "a water slide without water"), note="On frame 1 of KnockedOut. For everything else use the whirlpool_ and ramp_ sounds of the two, on the same clips")
def _(r, i):
    d = 3.6
    x = np.zeros(secs(d))
    add(x, _thunk(r, .4, .85), 0, 1.4); add(x, quake(r, .8, 1.0), 0, .8)
    t = tline(.9); add(x, bp(np.tanh(3 * np.sin(phase(glide([(0, 620), (.9, 130)], .9)))), 350, 2100) * env([(0, 1), (.9, 0)], .9), .15, .35)      # the megaphone dies
    e = env([(0, 1), (1.6, .3), (2.0, 0)], 2.0); add(x, big_water(r, 2.0, e, 200, 1100, 80), .3, .8)
    for k in range(6): add(x, gurgle(r, .22, 300 * .88 ** k, 210 * .88 ** k, 18), 1.0 + .24 * k, .9 * .9 ** k)
    add(x, _thunk(r, .5, .7), 1.35, 1.5); add(x, modes([240, 450, 790], [.12, .09, .05], [1, .6, .4], .2, .001), 2.55, 1.2)      # his lid
    for k in range(3): add(x, plop(r, (520, 460, 610)[k], .09, 1.8), 2.85 + .22 * k, .5 * .75 ** k)
    return x


# ================================================================ Slushie Machine: Riptide and Brain Freeze

def ouch_cold(r, d=.8, f=1.0):
    """A brain freeze. He never learns."""
    x = say(r, [(0, "@"), (.08, "i"), (d * .6, "a"), (d, "u")], [(0, 300 * f), (.12, 620 * f), (d * .5, 700 * f), (d, 380 * f)], [(0, 0), (.02, 1), (d * .8, .9), (d, 0)], d, 1.1, .22, trill=.55, trill_hz=19)
    return lp(x, 3600)


@fx("slushie_attack", SLUSH, "He drinks too fast, his brain freezes, he lets go of the lever, and a whole road turns blue.", 2, -15.5, 1, 0, 2, prio="high",
    real=((4.4, 5.6), (250, 2300), (1.0, 2.2), (.2, 4.6), "an ice machine with a hiccup"), note="On frame 1 of Slushie_Attack, the whole 5.5 s in one file. The blast is from frame 36 to 100", hits=(1.17,))
def _(r, i):
    x = np.zeros(secs(5.3))
    f = (1, 1.15)[i]
    for k, at in enumerate(((.0, .24, .43, .58, .70, .79), (.0, .40, .52, .62, .72, .80))[i]): add(x, slurp(r, ((.22, .18, .14, .11, .09, .08), (.38, .10, .09, .09, .07, .06))[i][k]), at, .6 + .08 * k)      # faster and faster
    add(x, ouch_cold(r, .8, f), .87, .75); add(x, glitter(r, .5, 9, 3000), 1.05, .8); add(x, metal(r, 520 * f, 2100, 6, .08, .16, .0008), 1.07, .9)
    e = env([(0, 0), (.05, 1), (1.6, .9), (2.0, .45), (2.15, 0)], 2.15)
    y = big_water(r, 2.15, e, 330, 1700, 90) * 1.2                 # thicker than water
    y += .6 * bp(foam(r, secs(2.15), 40, .9, -.5), 700, 2700) * e + gurgle(r, 2.15, 190 * f, 150 * f, 15) * e * .9
    add(x, y, 1.17, 1.3); add(x, _thunk(r, .4, .9 * f), 1.17, 1.6); add(x, splash(r, 4, 1.0, .75), 1.18, .8)
    add(x, crunch(r, 1.6, env([(0, 900), (1.6, 300)], 1.6), 600, 2700), 1.35, .30)                          # ice cubes
    add(x, modes(np.array([420, 790, 1350]) * f, [.08, .05, .03], [1, .7, .4], .14, .0008), 3.30, 1.3); add(x, creak(r, .25, [(0, 70), (.25, 45)], (380, 820, 1500)), 3.22, .5)      # the lever
    add(x, lp(say(r, [(0, "@"), (.4, "u")], [(0, 330 * f), (.4, 210 * f)], [(0, 0), (.05, 1), (.4, 0)], .4, 1.1, .4), 2300), 3.62, .45)      # phew
    add(x, slurp(r, (.35, .15)[i]), 4.57, .55); add(x, slurp(r, .25), 4.80, (.0, .6)[i])                               # and again
    return x


@fx("slushie_stuck", SLUSH, "A surfer is stuck in blue slush up to the waist. He tastes it. Bad idea.", 7, -26, 3, 200, 7, often=True, real=((.45, 1.4), (300, 2300), (0, 1.1), (.03, 1.2), "a child who was told not to lick it"), note="On Surfer_SlushCaught, and now and then during Surfer_SlushStuck")
def _(r, i):
    x = np.zeros(secs(1.15))
    f = 2 ** ((i * 3 % 7) / 9 - .35)
    add(x, crunch(r, .22, env([(0, 1500), (.22, 300)], .22), 500, 2300), 0, .8); add(x, plop(r, 170 * f, .16, .5), .02, 1.2)
    if i % 2 == 0: add(x, small(r, [(0, .36, "uo", (1.3, 1.6, 1.1), 1)], 320 * f), .12, .8)
    else: add(x, slurp(r, .12), .22, .8); add(x, ouch_cold(r, .55, 1.0 * f)[:secs(.55)], .42, .6)
    return x


@fx("slushie_road_loop", SLUSH, "A road full of slush. It crackles, and it's blue, you can hear that.", 1, -29, 1, loop=True, often=True, note="In 3D on the closest stretch while it's there, 4 s. Out over 0.5 s")
def _(r, i):
    d = 5.0
    x = .8 * loop_of(lambda s: bp(foam(r, secs(s), 45, .9, -.7), 450, 2100), d, .4) + .7 * loop_of(lambda s: gurgle(r, s, 210, 210, 6), d, .3)
    for k in range(26): add_wrapped(x, modes(np.array([1, 1.6]) * r.uniform(1300, 2600), [.03, .02], [1, .4], .05, .0002), r.uniform(0, d), r.uniform(.15, .45))
    return x


@fx("slushie_drinks", SLUSH, "The penguin drinks. One day he will learn. Not today.", 4, -29.5, 1, 5000, 6, real=((.5, 1.5), (350, 2500), (0, 1.3), (.02, 1.3), "the last centimetre of a milkshake"), note="Now and then, with Slushie_Idle")
def _(r, i):
    x = np.zeros(secs(1.3))
    f = (1, 1.12, .9, 1.06)[i]
    for k in range((2, 3, 2, 4)[i]): add(x, slurp(r, .26 - .03 * k), .30 * k, 1.0)
    add(x, plop(r, 230 * f, .12, .5), .30 * (2, 3, 2, 4)[i] + .02, .9)
    return x


@fx("slushie_knocked", SLUSH, "The Slushie Machine is knocked out. Out of order, staff has brain freeze.", 1, -16, 1, 0, 0, prio="high", real=((1.8, 3.6), (150, 2100), (.02, 1.3), (.1, 3.1), "an ice cream van in a ditch"), note="On frame 1 of Slushie_KnockedOut. The sign falls on frame 24")
def _(r, i):
    x = np.zeros(secs(2.9))
    add(x, _thunk(r, .4, .85), 0, 1.4); add(x, metal(r, 420, 2100, 9, .12, .4, .001), 0, .9); add(x, ouch_cold(r, .9, .8), .10, .7)
    add(x, modes([330, 610, 1040, 1700], [.12, .09, .06, .04], [1, .8, .5, .3], .2, .0008), .77, 1.5)
    t = tline(1.3); add(x, np.tanh(2 * np.sin(phase(glide([(0, 130), (1.3, 38)], 1.3)))) * env([(0, .8), (1.3, 0)], 1.3), .6, .4)      # the machine runs down
    e = env([(0, .8), (1.4, 0)], 1.4); add(x, big_water(r, 1.4, e, 220, 1100, 60), .9, .7)
    for k in range(4): add(x, plop(r, (330, 280, 410, 300)[k], .13, .7), 1.75 + .24 * k, .8 * .8 ** k)
    return x


# ================================================================ Frankenfridge: Brain Freeze and Livewire

def monster(r, vowels, pitch, d, v=1.0):
    """Half of him is asleep."""
    x = say(r, vowels, pitch, [(0, 0), (.1, 1), (d * .75, .9), (d, 0)], d, .70, .2, trill=.3, trill_hz=13)
    return lp(peak_eq(x, 420, 5, 1.2), 2300) * v


@fx("frankenfridge_attack", FRANK, "Lightning strikes, both eyes open, the door flies open, and three snowmen jump out to hug people. It's alive!", 2, -15.5, 1, 0, 2, prio="high",
    real=((4.0, 5.4), (150, 2100), (.4, 1.2), (.1, 4.4), "a castle, a storm and a fridge"), note="On frame 1 of Attack, the whole 4.6 s in one file. The lightning is at 0.55 s, the snowmen jump at 1.35, 1.62 and 1.89 and land at 2.30, 2.57 and 2.84", hits=(.55,))
def _(r, i):
    x = np.zeros(secs(4.9))
    f = (1, 1.14)[i]
    for k, at in enumerate((.0, .12, .28, .40)): add(x, arc(r, .10, 100, 1900), at, .35 + .1 * k)
    for k, at in enumerate((.55, .68, .80)): add(x, bp(white(r, secs(.09)), 350, 3000, 1) * np.exp(-tline(.09) / .009), at, (2.6, 1.4, 1.6)[k]); add(x, arc(r, .20, 82 * f, 1500), at, (1.1, .7, .8)[k])
    add(x, quake(r, 1.2, .9 * f), .56, 1.6); add(x, lp(white(r, secs(1.4)), 260) * env([(0, 1), (1.4, 0)], 1.4), .58, 1.3)      # and thunder
    add(x, monster(r, [(0, "m"), (.2, ("o", "a")[i]), (.7, ("a", "u")[i])], [(0, 70 * f), (.3, (110, 135)[i] * f), (.7, (80, 62)[i] * f)], .72), .72, 1.1)
    add(x, _pop(r, .5 * f), 1.28, 1.4); add(x, modes(np.array([190, 350, 620]) * f, [.12, .08, .05], [1, .7, .4], .2, .0012), 1.28, 1.6); add(x, svf(white(r, secs(.9)), glide([(0, 2300), (.9, 900)], .9), 1.2)[1] * env([(0, 0), (.04, 1), (.9, 0)], .9), 1.30, .5)      # cold air
    for k in range(3):
        h = f * (1, 1.18, .88)[k]
        add(x, boing(r, 190 * h, .3, 12, .4), 1.35 + .27 * k, .6); add(x, small(r, [(0, .5, "ue", (1.0, 1.7, 1.3), 1)], 250 * h, 1.05, .3, 2300), 1.38 + .27 * k, .42)
        add(x, bp(white(r, secs(.2)), 300, 1500, 1) * np.exp(-tline(.2) / .03), 2.30 + .27 * k, 1.7); add(x, _thunk(r, .25, 1.4 * h), 2.30 + .27 * k, 1.1); add(x, crunch(r, .15, env([(0, 1500), (.15, 200)], .15), 500, 2300), 2.30 + .27 * k, .6)      # flomp
    add(x, modes(np.array([170, 320, 580]) * f, [.10, .07, .05], [1, .7, .4], .18, .0015), 3.30, 1.7); add(x, _thunk(r, .3, 1.0 * f), 3.30, 1.0)
    add(x, lp(say(r, [(0, "@"), (.9, "a")], [(0, 62 * f), (.6, 78 * f), (.9, 64 * f)], [(0, 0), (.4, 1), (.9, 0)], .9, .75, .6, trill=.9, trill_hz=24), 1500), 3.75, .7)      # half of him goes back to sleep
    return x


@fx("frankenfridge_march_loop", FRANK, "The snowmen march down the road with their arms out. Huuug.", 1, -26, 2, loop=True, prio="high", note="In 3D on a snowman, for the two closest. Two steps per second, like Snowman_March. The second one at pitch 1.12")
def _(r, i):
    d = 6.0
    x = np.zeros(secs(d))
    for k in range(12): add_wrapped(x, crunch(r, .16, env([(0, 200), (.05, 1300), (.16, 200)], .16), 500, 2100), .5 * k, .55); add_wrapped(x, _thunk(r, .15, (1.5, 1.7)[k % 2]), .5 * k, .45)
    for at, a, b, l in ((.3, 150, 210, 1.0), (2.2, 130, 190, .8), (3.7, 165, 250, 1.3)): add_wrapped(x, lp(say(r, [(0, "u"), (l * .7, "u"), (l, "m")], [(0, a), (l * .5, b), (l, a * .9)], [(0, 0), (.15, 1), (l * .8, .8), (l, 0)], l, .95, .3, trill=.2, trill_hz=6), 1500), at, .8)
    return x


@fx("frankenfridge_hug", FRANK, "A snowman hugs a surfer. It is meant well, and very cold.", 7, -24.5, 3, 200, 7, often=True, real=((1.0, 1.8), (300, 2300), (.3, 1.3), (.04, 1.6), "a hug from the freezer aisle"), note="On frame 1 of Snowman_Hug, he grabs on frame 13 and lets go on frame 40", hits=(.4,))
def _(r, i):
    x = np.zeros(secs(1.55))
    f = 2 ** ((i * 3 % 7) / 10 - .3)
    add(x, lp(say(r, [(0, "@"), (.35, "a")], [(0, 170 * f), (.35, 240 * f)], [(0, 0), (.2, 1), (.35, .2)], .36, .95, .25), 2100), .02, .6)
    add(x, crunch(r, .22, env([(0, 1500), (.22, 200)], .22), 450, 2100), .40, 1.3); add(x, _thunk(r, .2, 1.5 * f), .40, 1.0); add(x, small(r, [(0, .16, "@u", (1.6, 1.1), 1)], 330 * f), .41, .8)
    for k in range(9): add(x, modes([1500 * f, 2500 * f], [.012, .008], [1, .6], .03, .0001), .66 + .065 * k, .5 * r.uniform(.6, 1))      # teeth
    add(x, small(r, [(0, .5, "uuu", (1.1, 1.3, 1.1), 1)], 330 * f, trill=.8)[:secs(.55)], .64, .5); add(x, glitter(r, .4, 6, 3000), .5, .35)
    add(x, _pop(r, 1.2 * f), 1.30, .6)
    return x


@fx("frankenfridge_melt", FRANK, "A snowman is done, and melts. Boots, nose and hat stay behind.", 4, -26, 2, 300, 6, real=((.8, 1.6), (250, 2100), (.05, 1.1), (.04, 1.4), "a happy puddle"), note="When a snowman is finished")
def _(r, i):
    x = np.zeros(secs(1.45))
    f = (1, 1.12, .9, 1.06)[i]
    add(x, lp(say(r, [(0, "a"), (.7, "o"), (.9, "u")], [(0, 230 * f), (.9, 85 * f)], [(0, 0), (.05, 1), (.9, 0)], .9, .95, .25), 1900), 0, .8); add(x, gurgle(r, .8, 330 * f, 170 * f, 11), .15, .7)
    add(x, _flap(r, .9, .08), .92, .7); add(x, modes([760 * f, 1350 * f], [.04, .03], [1, .5], .08, .0005), 1.05, .8); add(x, plop(r, 420 * f, .09, 1.6), 1.18, .6)      # hat, nose
    return x


@fx("frankenfridge_bump", FRANK, "Please do not bump. They just fell asleep.", 3, -22.5, 1, 1500, 4, real=((1.0, 2.0), (150, 1900), (0, .8), (.05, 1.7), "a fridge that was asleep"), note="On frame 1 of Bump, the door swings open at 0.30 s")
def _(r, i):
    x = np.zeros(secs(1.75))
    f = (1, 1.08, .93)[i]
    add(x, _thunk(r, .35, 1.0 * f), 0, 1.5); add(x, boing(r, 90 * f, .6, 7, .4), .02, .7); add(x, creak(r, .5, [(0, 30), (.5, 55)], (290, 640, 1250)), .30, .6)
    add(x, monster(r, [(0, "m"), (.15, "@"), (.45, "a")], [(0, 85 * f), (.2, 130 * f), (.45, 90 * f)], .47), .35, .9)
    for k in range(3): add(x, small(r, [(0, .16, "@i", (1.2, 1.5), 1)], (260, 310, 230)[k] * f, 1.05), .62 + .13 * k, .5)      # are we there yet?
    add(x, modes(np.array([170, 320, 580]) * f, [.08, .06, .04], [1, .7, .4], .15, .0015), 1.28, 1.3)
    return x


@fx("frankenfridge_knocked", FRANK, "Frankenfridge is knocked out. Now both halves are asleep.", 1, -16, 1, 0, 0, prio="high", real=((2.0, 3.6), (90, 1700), (.05, 1.6), (.2, 3.1), "a wardrobe that fainted"), note="On frame 1 of KnockedOut. For his own two attacks use the bolt_ sounds with Zap and freezer_breath with Chill")
def _(r, i):
    x = np.zeros(secs(3.0))
    for k in range(5): add(x, arc(r, .08, 90, 1700), .03 + .11 * k * (1 + .25 * k), .7 * .8 ** k)
    add(x, monster(r, [(0, "o"), (.6, "u"), (1.0, "m")], [(0, 130), (1.0, 48)], 1.02), .15, 1.1)
    add(x, creak(r, .6, [(0, 60), (.6, 22)], (230, 520, 1000)), .5, .8); add(x, _thunk(r, .6, .7), 1.10, 1.9); add(x, quake(r, 1.0, .85), 1.10, 1.3); add(x, metal(r, 330, 1900, 10, .12, .4, .001), 1.12, .8)
    add(x, lp(say(r, [(0, "@"), (.8, "a")], [(0, 62), (.5, 76), (.8, 64)], [(0, 0), (.4, 1), (.8, 0)], .8, .75, .6, trill=.9, trill_hz=24), 1500), 1.95, .7)
    return x
