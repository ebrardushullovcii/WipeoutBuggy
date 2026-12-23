"""The last eleven mini evolutions. 24 frames a second, except Bouncy Whale and Grabby Water with 30. Their places in the mix:

  Bouncy Whale         a snore in a bubble, 90 to 400 Hz, and a very big trampoline
  Day Out              small squeaky booties, 700 Hz to 1.6 kHz
  Gift Wrap            paper and a galloping dog, with complaints from inside, 300 to 900 Hz
  Grabby Water         two slaps of water, 200 to 900 Hz
  Hall of Mirrors      glass that is hit six times in a row, 900 Hz to 2.4 kHz, going up
  It's Catching        sneezes, 700 Hz to 2 kHz, and a squeaky nose
  Juggling Act         a hand every half second, on the beat of the clip
  Spare Sheets         a flap and a small high BOO, 500 Hz to 1.1 kHz
  Static Cling         a wooden peg that bites, 600 Hz to 1.8 kHz
  Strike!              a rolling ball, 90 to 350 Hz, and wooden pins on top
  Synchronised Sharks  a music box waltz without a waltz, one snap, six splashes"""
from effects import *
from effects import _thunk, _pop, _flap
from band import crash, snare, tune
from bosses import quake
from evolutions import EVO
from handbag import rip
from king import big_water
from loot import _flo, teeth
from newcomers import small
from pets import bark, chain
from racing import creak, people
from supers3 import music_box
from supers4 import achoo
from towers import arc
from weapons import rubber, tuba, whistle
from weapons2 import gurgle, ratchet

BEAT = 60 / 160


def paper(r, d, v=1.0, lo=500):
    """Wrapping paper."""
    n = secs(d)
    return np.abs(wobble(r, n, 42)) * bp(white(r, n), lo, 2500, 2) * np.sin(np.pi * tline(d) / d) ** .5 * v


# ================================================================ Bouncy Whale (whale drop)

def flo_snore(r, d, f=1.0):
    y = say(r, [(0, "@"), (d, "o")], [(0, 58 * f), (d * .7, 78 * f), (d, 62 * f)], [(0, 0), (d * .4, .9), (d * .85, 1), (d, 0)], d, .62, .6, trill=.9, trill_hz=19)
    return lp(y, 1300)


@fx("bouncy_rolls", EVO, "Bouncy Whale: she rolls onto her back, pops on her sleep mask, and is gone.", 2, -22.5, 1, 1000, 3, real=((1.2, 2.3), (120, 1700), (.05, 1.6), (.05, 2.0), "a waterbed being delivered"), note="1.7 s after Bouncy_Drop starts, that's 0.7 s after whale_flop. The mask is on after 0.7 s", hits=(.70,))
def _(r, i):
    x = np.zeros(secs(1.95))
    f = (1, 1.08)[i]
    add(x, creak(r, .55, [(0, 24), (.3, 45), (.55, 28)], (200, 450, 900)), 0, .6); add(x, rubber(r, 70 * f, .6, .05, .2, .3), .08, 1.1); add(x, _thunk(r, .5, .75), .50, .9)
    add(x, rubber(r, 330 * f, .12, .2, .04), .70, 1.5); add(x, _flap(r, 1.2, .06), .70, 1.3)
    add(x, _flo(r, [(0, 150 * f), (.3, 230 * f), (.8, 105 * f)], .8, "aou", 1, .3), .95, .7)                 # a yawn
    return x


@fx("bouncy_snore_loop", EVO, "Bouncy Whale: six seconds of sleep, with a bubble as big as your car.", 1, -26, 1, loop=True, prio="high", note="With Bouncy_Nap_Loop, one snore every 2 s. In 3D on her, up to 80 m: here's your trampoline")
def _(r, i):
    d = 4.0
    x = np.zeros(secs(d))
    for k in range(2):
        f = (1, 1.07)[k]
        add_wrapped(x, flo_snore(r, .95, f), 2.0 * k + .02, 1.0)
        t = tline(.85); add_wrapped(x, np.sin(phase(glide([(0, 190 * f), (.5, 330 * f), (.85, 230 * f)], .85) * (1 + .03 * np.sin(TAU * 9 * t)))) * np.sin(np.pi * t / .85), 2.0 * k + 1.05, .30)      # the bubble shrinks
        add_wrapped(x, squeak(r, [(0, 300 * f), (.4, 420 * f)], .42, .3, 900), 2.0 * k + .25, .16)
    return x


@fx("bouncy_jump", EVO, "Bouncy Whale: your car lands on her belly. Boiiing!", 3, -19, 1, 400, 4, prio="high", real=((.8, 1.8), (100, 1500), (.02, .4), (.08, 1.5), "a car on a bouncy castle"), note="On frame 1 of Bouncy_Boing when it's the car. The deepest point is frame 5, then you fly", hits=(.13,))
def _(r, i):
    x = np.zeros(secs(1.55))
    f = (1, 1.07, .94)[i]
    add(x, rubber(r, 62 * f, .5, .05, .16, .3), 0, 1.3); add(x, _thunk(r, .3, .9 * f), 0, 1.0)
    add(x, boing(r, (88, 104, 76)[i], 1.0, (7, 9.5, 5.5)[i], .5), .13, 2.0); add(x, whoosh(r, .6, 250, 1500, .25, 1.2, -.8), .15, 1.1); add(x, whistle([(0, 330 * f), (.6, 1150 * f)], .6, .05, .01, r) * env([(0, 0), (.06, 1), (.6, 0)], .6), .15, .25)
    add(x, _flo(r, [(0, 190 * f), (.2, 260 * f), (.35, 170 * f)], .36, "uo", 1, .2), .20, .6)               # she smiles in her sleep
    return x


@fx("bouncy_bounce", EVO, "Bouncy Whale: a surfer bounces off her.", 7, -26, 2, 180, 7, often=True, real=((.5, 1.1), (180, 1900), (.02, .5), (.04, .9), "a child on a bouncy castle"), note="On Bouncy_Boing for a surfer, at most twice a second")
def _(r, i):
    x = np.zeros(secs(.85))
    f = 2 ** ((i * 3 % 7) / 10 - .3)
    add(x, rubber(r, 120 * f, .3, .1, .1, .4), 0, 1.0); add(x, boing(r, 150 * f, .5, 9, .5), .05, 1.1)
    add(x, small(r, [(0, .5, ("wi", "wou", "wa", "wui")[i % 4], (1.1, 1.8, 1.4), 1)], 330 * f), .10, .7)
    return x


@fx("bouncy_wakes", EVO, "Bouncy Whale: the bubble bursts, she wakes up, and remembers she has an audience.", 2, -23, 1, 1000, 3, real=((1.1, 1.9), (120, 1900), (.2, 1.2), (.05, 1.6), "an alarm clock made of soap"), note="On frame 1 of Bouncy_WakeUp, the bubble bursts at 0.3 s. whale_exit at 1.4 s", hits=(.3,))
def _(r, i):
    x = np.zeros(secs(1.6))
    f = (1, 1.08)[i]
    add(x, flo_snore(r, .28, 1.1), 0, .5); add(x, _pop(r, .5 * f), .30, 2.0); add(x, splash(r, .8, .5, 1.0), .31, .8)
    add(x, _flo(r, [(0, 260 * f), (.12, 330 * f), (.3, 200 * f)], .3, "ao", 1, .2), .42, .8); add(x, rubber(r, 330 * f, .12, .2, .04), .85, .8); add(x, rubber(r, 72 * f, .5, .05, .15, .3), .95, 1.0)
    return x


# ================================================================ Day Out (roof tower)

@fx("dayout_lands", EVO, "Day Out: a baby tower lets go of the car, lands on the nappy, and takes out the bottle.", 5, -24.5, 2, 250, 7, real=((.9, 1.8), (400, 2300), (.05, 1.2), (.03, 1.5), "a baby on a squeaky cushion"), note="On frame 1 of Day_Hop, it lands on frame 11. For the shots use baby_fire", hits=(.42,))
def _(r, i):
    x = np.zeros(secs(1.55))
    f = 2 ** ((i * 2 % 5) / 10 - .2)
    add(x, small(r, [(0, .3, "wi", (1.0, 1.5, 1.3), 1)], 560 * f, 1.85), .06, .6)
    add(x, squeak(r, [(0, 760 * f), (.07, 1150 * f), (.16, 700 * f)], .17, .2, 1500), .42, 1.1); add(x, bp(white(r, secs(.09)), 300, 1500, 1) * np.exp(-tline(.09) / .015), .42, 1.3); add(x, squeak(r, [(0, 800 * f), (.08, 1000 * f)], .09, .2, 1500), .72, .5)
    add(x, small(r, [(.10 * k, .08, "@i", (1.0, 1.4), 1) for k in range(3)], 560 * f, 1.85), .88, .6); add(x, _pop(r, 1.5 * f), 1.26, .8)      # giggle, bottle
    return x


@fx("dayout_walk_loop", EVO, "Day Out: a baby toddles after the car. It won't catch it.", 1, -29.5, 2, loop=True, often=True, note="In 3D on the baby. Two steps per 0.5 s, like Day_Walk")
def _(r, i):
    d = 4.0
    x = np.zeros(secs(d))
    for k in range(16): add_wrapped(x, squeak(r, [(0, (820, 980)[k % 2]), (.04, (1100, 1300)[k % 2]), (.09, (850, 1000)[k % 2])], .10, .2, 1700), .25 * k, .7 * r.uniform(.7, 1)); add_wrapped(x, bp(white(r, secs(.04)), 300, 1500, 1) * np.exp(-tline(.04) / .007), .25 * k, .5)
    for at, v in ((.6, "ba"), (1.9, "do"), (3.0, "ai")): add_wrapped(x, small(r, [(0, .22, v.replace("b", "m").replace("d", "m"), (1.0, 1.3), 1)], 540, 1.85), at, .45)
    return x


@fx("dayout_carry", EVO, "Day Out: both arms up. Carry me!", 4, -26, 1, 1500, 6, real=((.4, 1.3), (500, 2500), (0, .9), (.03, 1.1), "somebody small who has walked far enough"), note="On Day_Up. When it's back in its seat play baby_babble")
def _(r, i):
    f = (560, 620, 520, 590)[i]
    return small(r, ([(0, .28, "ea", (1.0, 1.3), .8), (.34, .5, "ai", (1.2, 1.6, 1.3), 1)], [(.24 * k, .2, "mu", (1.0 + .12 * k, 1.35 + .12 * k), .8 + .1 * k) for k in range(3)], [(0, .75, "ua", (1.0, 1.7, 1.2), 1)], [(0, .2, "ma", (1.1, 1.3), .9), (.25, .55, "ma", (1.2, 1.7, 1.2), 1)])[i], f, 1.85, .12, 4300) * 1.0


# ================================================================ Gift Wrap (harpoon chain)

@fx("gift_laps", EVO, "Gift Wrap: the dog runs round a whole group. Twice. They don't see it coming.", 3, -24, 2, 400, 5, real=((1.0, 1.6), (200, 2300), (.05, 1.3), (.03, 1.4), "a dog, a lead and everybody's legs"), note="From the bite until the chain is used up, 1.2 s for two laps")
def _(r, i):
    d = 1.25
    x = np.zeros(secs(d + .1))
    f = (1, 1.1, .92)[i]
    turn = .55 + .45 * np.sin(TAU * 1.67 * tline(d + .1) + 1)
    for k in range(17): add(x, bp(white(r, secs(.045)), 250, 1500, 1) * np.exp(-tline(.045) / .008), .072 * k * (1 - .004 * k), 1.0 * (1 if k % 4 < 2 else .6))                          # a gallop
    x *= turn
    c = chain(r, 1.2, 110); add(x, c * np.linspace(.4, 1, len(c)), .02, .55); add(x, bark(r, 230 * f, .10, 1, .9), .30, .7); add(x, bark(r, 245 * f, .10, 1, .9), .92, .8)
    add(x, small(r, [(0, .3, "@o", (1.0, 1.3, 1.6), 1)], 310 * f), .78, .45)
    return x * env([(0, 1), (d - .02, 1), (d + .1, 0)], d + .1)


@fx("gift_ties", EVO, "Gift Wrap: paper, chain, and a bow. Pop!", 4, -22.5, 2, 400, 5, real=((.9, 1.6), (400, 2900), (.05, .8), (.03, 1.3), "a very fast birthday"), note="On frame 1 of Bundle_Tie, the bow pops up on frame 16", hits=(.625,))
def _(r, i):
    x = np.zeros(secs(1.3))
    f = (1, 1.1, .92, 1.05)[i]
    add(x, paper(r, .55), 0, 1.0); add(x, ratchet(r, .3, 9, 1700 * f), .22, .6); add(x, people(r, .3, 5, lambda q: q.uniform(0, .08), .85, 1.2), .30, .25)
    add(x, _pop(r, 1.0 * f), .625, 2.0); add(x, _flap(r, 1.2, .08), .63, 1.0)
    for k, m in enumerate((79, 83)): add(x, vibes(m, .6), .66 + .09 * k, .6)
    add(x, lp(small(r, [(0, .3, "mum", (1.2, 1.0, 1.3), 1)], 290 * f), 800), .85, .9)                       # mmph
    return x


@fx("gift_drag_loop", EVO, "Gift Wrap: you drag the parcel along behind you. It complains.", 1, -27.5, 2, loop=True, often=True, note="In 3D on the parcel, instead of harpoon_drag_loop. The second one at pitch 1.1")
def _(r, i):
    d = 5.0
    x = .9 * loop_of(lambda s: bp(foam(r, secs(s), 70, .6, -.9), 220, 1200), d, .4)
    for k in range(9): add_wrapped(x, paper(r, .22), 5 / 9 * k + r.uniform(0, .2), .35); add_wrapped(x, chain(r, .16, 60), 5 / 9 * k + .3, .20)
    for k in range(12):
        f, l = r.uniform(210, 400), r.uniform(.2, .45)
        add_wrapped(x, lp(say(r, [(0, "m"), (l * .4, "aou"[k % 3]), (l, "m")], [(0, f), (l * .5, f * r.uniform(1.2, 1.6)), (l, f)], [(0, 0), (.04, 1), (l * .8, .9), (l, 0)], l, 1.2, .1), 780), 5 / 12 * k + r.uniform(0, .15), .60)
    return x


@fx("gift_opens", EVO, "Gift Wrap: the paper flies up, and so does everybody. Return to sea!", 3, -21, 2, 500, 5, real=((.9, 1.8), (300, 2700), (.1, .5), (.04, 1.5), "a child under a Christmas tree"), note="On frame 1 of Bundle_Open, everybody is flung out on frame 8", hits=(.29,))
def _(r, i):
    x = np.zeros(secs(1.55))
    f = (1, 1.1, .92)[i]
    add(x, rip(r, .30, f), 0, 1.0); add(x, _pop(r, .6 * f), .29, 1.8); add(x, _thunk(r, .3, 1.2 * f), .29, 1.0); add(x, chain(r, .35, 80), .32, .45)
    for k in range(5): h = f * (1, 1.2, .85, 1.1, .95)[k]; add(x, small(r, [(0, .5, "w" + "aoieu"[k], (1.2, 1.8, 1.2), 1)], 330 * h), .31 + .04 * k, .32)
    for k in range(4): add(x, paper(r, .20), .75 + .15 * k, .5 * .85 ** k)
    return x


# ================================================================ Grabby Water (personal wave)

@fx("grabby_rises", EVO, "Grabby Water: two giant hands of water come up beside the car.", 3, -24, 1, 600, 4, real=((.6, 1.3), (180, 1500), (.1, .9), (.04, 1.1), "a swimming pool getting out of bed"), note="On frame 1 of Hands_Rise, 0.7 s")
def _(r, i):
    d = 1.0
    f = (1, 1.1, .92)[i]
    e = env([(0, 0), (.4, 1), (.65, .5), (d, 0)], d)
    x = big_water(r, d, e, 230 * f, 1300 * f, 100)
    add(x, gurgle(r, .5, 160 * f, 360 * f, 12), 0, .9)
    for k in range(5): add(x, plop(r, r.uniform(300, 600), .09, 1.7), .5 + .06 * k, .5)                      # five fingers
    return x


@fx("grabby_grabs", EVO, "Grabby Water: they reach out, SLAP down behind everybody, and rake them into a heap. Squeeze, squeeze.", 4, -20.5, 1, 800, 4, prio="high",
    real=((1.9, 2.9), (150, 1700), (.6, 1.1), (.05, 2.5), "a giant tidying up a beach"), note="On frame 1 of Hands_Grab, the whole 2.5 s in one file. Instead of personal_wave_big", hits=(.7,))
def _(r, i):
    x = np.zeros(secs(2.65))
    f = (1, 1.08, .93, 1.14)[i]
    add(x, whoosh(r, .65, 180 * f, 900 * f, .85, 1.2, -.9), .02, 1.2)
    for k, at in enumerate((.70, .735)): add(x, bp(white(r, secs(.2)), 220, 2100, 1) * np.exp(-tline(.2) / .028), at, 3.6); add(x, splash(r, 3, .9, .8), at, 1.0); add(x, _thunk(r, .3, 1.1 * f), at, 1.4)
    add(x, lp(clap_(r), 1700), .93, 1.3)                           # they meet
    e = env([(0, 0), (.1, 1), (.55, .9), (.75, 0)], .75); add(x, big_water(r, .75, e, 260 * f, 1200 * f, 90), .97, (.8, .55, .95, .65)[i]); add(x, people(r, .7, 7, lambda q: q.uniform(0, .25), .85, 1.25), 1.0, .30)
    for k, at in enumerate(((1.70, 1.97), (1.66, 1.92), (1.73, 2.01), (1.70, 1.90))[i]): add(x, rubber(r, 130 * f * 1.12 ** k, .2, .1, .07, .4), at, 1.0); add(x, plop(r, 210 * f, .14, .5), at, 1.1); add(x, small(r, [(0, .13, "@u", (1.4, 1.1), 1)], 330 * f * 1.1 ** k), at + .02, .5)
    for k in range(4): add(x, plop(r, r.uniform(330, 620), .09, 1.7), 2.2 + .07 * k, .5)
    return x


def clap_(r):
    return bp(white(r, secs(.12)), 300, 2300, 1) * np.exp(-tline(.12) / .018)


@fx("grabby_dizzy", EVO, "Grabby Water: a surfer sits in the heap and counts starfish.", 6, -27.5, 2, 350, 7, often=True, real=((.5, 1.4), (300, 2100), (0, 1.1), (.04, 1.3), "a carousel that has just stopped"), note="With Surfer_Dizzy, for one or two of them")
def _(r, i):
    x = np.zeros(secs(1.25))
    f = 2 ** ((i * 3 % 6) / 9 - .3)
    d = (.8, .65, .95, .7, .85, .75)[i]
    y = small(r, [(0, d, ("uou", "oao", "uau")[i % 3], (1.1, 1.4, 1.0, 1.25, .8), 1)], 270 * f, trill=.2)
    add(x, y, 0, .9)
    for k in range(3): add(x, vibes((86, 91, 88, 83)[(k + i) % 4], .4), .15 + .27 * k, .35)
    return x


@fx("grabby_sinks", EVO, "Grabby Water: the hands fall apart.", 3, -26.5, 1, 500, 5, real=((.4, 1.1), (200, 1700), (0, .3), (.04, .9), "two buckets tipped over"), note="On frame 1 of Hands_Sink")
def _(r, i):
    x = np.zeros(secs(.9))
    f = (1, 1.1, .92)[i]
    for k in range(2): add(x, splash(r, 2.2, .7, .8), .07 * k, 1.0)
    for k in range(4): add(x, plop(r, 420 * f * .87 ** k, .10, .8), .2 + .11 * k, .6 * .85 ** k)
    return x


# ================================================================ Hall of Mirrors (laser headlights)

@fx("mirrors_beam", EVO, "Hall of Mirrors: the beam jumps from surfer to surfer. Ping, ping, ping, ping, ping!", 7, -24, 2, 250, 0, often=True, real=((.4, 1.0), (700, 3300), (0, .5), (.03, .8), "a marble in a hall of mirrors"), note="On frame 1 of MirrorAnt_Flash, together with laser_loop. One colour and one note per jump, 0.055 s apart: let the stretches of the beam appear in the same rhythm. Tuned, no random pitch")
def _(r, i):
    x = np.zeros(secs(.85))
    notes = ((71, 74, 76, 79, 83, 86), (76, 79, 83, 86, 88, 91), (74, 71, 79, 76, 83, 88), (79, 83, 76, 86, 83, 91), (71, 76, 83, 79, 86, 91), (74, 79, 76, 83, 88, 86), (76, 83, 79, 88, 86, 91))[i]
    for k, m in enumerate(notes):
        f = float(hz(m))
        at = .055 * k
        add(x, modes([f, 2.76 * f, 5.4 * f * .7], [.14, .06, .03], [1, .35, .12], .3, .0002), at, .9 * .95 ** k)
        t = tline(.05); add(x, np.sin(phase(glide([(0, f * 1.6), (.05, f)], .05))) * env([(0, 1), (.05, 0)], .05), at, .35)      # pew
    add(x, sizz(r, .25), .33, .3)
    return x


def sizz(r, d):
    return bp(foam(r, secs(d), 260, .7, -.4), 900, 3300) * env([(0, 1), (d, 0)], d, 1.5)


@fx("mirrors_flip", EVO, "Hall of Mirrors: enough admiring. The ants turn their mirrors to the front.", 3, -28, 1, 800, 5, real=((.3, .9), (500, 2900), (0, .5), (.03, .7), "a bathroom cabinet"), note="On frame 1 of MirrorAnt_Flip")
def _(r, i):
    x = np.zeros(secs(.75))
    f = (1, 1.1, .92)[i]
    add(x, squeak(r, [(0, 900 * f), (.2, 1300 * f)], .21, .2, 1900), 0, .5); add(x, whoosh(r, .25, 500, 1700, .6, 1.5, -.6), .05, .6)
    add(x, modes(np.array([1250, 2350, 3500]) * f, [.12, .07, .04], [1, .5, .25], .25, .0002), .30, .9)       # gling
    return x


@fx("mirrors_dazzled", EVO, "Hall of Mirrors: a surfer fixes his hair, and the beam comes back. Ooh... AAH.", 6, -27, 3, 160, 8, often=True, real=((.4, 1.1), (400, 2500), (0, .8), (.03, .9), "somebody who found the light switch with his eyes"), note="When the beam leaves him, with Surfer_Dazzled")
def _(r, i):
    x = np.zeros(secs(.95))
    f = 2 ** ((i * 3 % 6) / 9 - .3)
    add(x, small(r, [(0, .18, "ou", (1.0, 1.2), .7), (.22, .4, ("ai", "au", "ae")[i % 3], (1.5, 1.8, 1.2), 1)], 320 * f), 0, .9)
    for k in range(3): add(x, vibes((91, 86, 88)[(k + i) % 3], .25), .45 + .12 * k, .28)
    return x


# ================================================================ It's Catching (frost exhaust)

@fx("catching_achoo", EVO, "It's Catching: a frozen surfer. Aah... aaah... TSCHI. Out comes a germ with a woolly hat.", 7, -25, 3, 180, 8, often=True, real=((.9, 1.7), (450, 2700), (.5, .9), (.04, 1.4), "the first cold of the winter"), note="On frame 1 of Surfer_Achoo, the sneeze is on frame 17. frost_sneeze stays with the snowman", hits=(.67,))
def _(r, i):
    x = np.zeros(secs(1.35))
    f = 2 ** ((i * 3 % 7) / 9 - .35)
    add(x, small(r, [(0, .18, "@a", (1.0, 1.25), .5), (.28, .34, "@a", (1.2, 1.85), .8)], 300 * f), .03, .8)
    add(x, achoo(r, 330 * f, (.42, .3, .5, .36, .45, .32, .4)[i]), .66, 1.9)
    add(x, _pop(r, 1.4 * f), .72, .8); add(x, small(r, [(0, .16, "@i", (1.0, 1.5), 1)], 620 * f, 1.8), .92, .5)      # hihi
    return x


@fx("catching_leap", EVO, "It's Catching: the germ hops on to the next nose.", 5, -27, 3, 150, 8, often=True, real=((.5, 1.1), (350, 2300), (.1, .9), (.03, .9), "a wet rubber ball with plans"), note="On frame 1 of Germ_Leap, off the ground on frame 7, down on frame 20")
def _(r, i):
    x = np.zeros(secs(1.0))
    f = 2 ** ((i * 2 % 5) / 9 - .2)
    add(x, squeak(r, [(0, 560 * f), (.16, 400 * f)], .17, .3, 1200), .02, .4); add(x, boing(r, 230 * f, .35, 13, .4), .25, .9)
    add(x, small(r, [(0, .4, "ui", (1.0, 1.7, 1.3), 1)], 600 * f, 1.8), .27, .55); add(x, plop(r, 300 * f, .11, .5), .79, 1.4)
    return x


@fx("catching_nose", EVO, "It's Catching: he rubs noses three times. Squeak, squeak, squeak, and the next one is frozen.", 6, -26, 3, 200, 7, often=True, real=((.8, 1.4), (500, 2700), (.05, .9), (.03, 1.2), "two rubber boots in love"), note="On frame 1 of Germ_Nose, the surfer freezes on frame 12")
def _(r, i):
    x = np.zeros(secs(1.25))
    f = 2 ** ((i * 3 % 6) / 11 - .25)
    for k in range(3): add(x, squeak(r, [(0, 820 * f * 1.07 ** k), (.06, 1180 * f * 1.07 ** k), (.13, 800 * f * 1.07 ** k)], .14, .25, 1500), (.10, .06, .12, .04, .10, .08)[i] + (.17, .14, .19, .20, .15, .18)[i] * k, 1.4)
    add(x, crunch(r, .25, env([(0, 300), (.2, 1900), (.25, 100)], .25), 700, 2600), .44, (.6, .3, .8, .4, .7, .5)[i]); add(x, glitter(r, .3, 5, 2300), .50, (.4, .6, .2, .5, .3, .45)[i])
    add(x, small(r, [(0, .14, "@u", (1.4, 1.1), 1)], 320 * f), .40, .4); add(x, boing(r, 260 * f, .2, 15, .3), .98, .4)
    return x


@fx("catching_melt", EVO, "It's Catching: now the germ has a cold of his own, and sneezes himself to bits. His hat sails down.", 5, -24.5, 2, 200, 7, real=((1.0, 1.7), (400, 2500), (.6, .9), (.04, 1.4), "a very small cold"), note="On frame 1 of Germ_Melt, he bursts on frame 18", hits=(.71,))
def _(r, i):
    x = np.zeros(secs(1.4))
    f = 2 ** ((i * 2 % 5) / 10 - .2)
    add(x, small(r, [(0, .18, "@a", (1.0, 1.25), .5), (.28, .38, "@a", (1.2, 1.9), .8)], 560 * f, 1.8), .03, .8)
    add(x, achoo(r, 520 * f, .3), .70, 1.0); add(x, _pop(r, .9 * f), .71, 1.6)
    for k in range(5): add(x, plop(r, r.uniform(300, 700), .08, .6), .80 + .05 * k, .5)
    add(x, _flap(r, 1.1, .10), 1.18, .5)
    return x


# ================================================================ Juggling Act (giant octopus)

@fx("juggle_paper", EVO, "Juggling Act: for the first time, the octopus puts his newspaper down. And folds a hat.", 2, -21.5, 1, 2000, 3, prio="high", real=((1.6, 2.4), (300, 3300), (.05, 1.9), (.04, 2.1), "a man who has decided to get up"), note="On frame 1 of Juggler_PaperDown, 1.9 s, right after evolve")
def _(r, i):
    x = np.zeros(secs(2.15))
    f = (1, 1.07)[i]
    add(x, paper(r, .45), .02, .9)
    for k, at in enumerate((.58, .82, 1.02)): add(x, paper(r, .16), at, .9); add(x, bp(white(r, secs(.04)), 700, 3000, 1) * np.exp(-tline(.04) / .005), at + .14, 1.1)      # fold, fold, fold
    add(x, _pop(r, 1.2 * f), 1.36, 1.0)
    for k in range(9): add(x, snare(k, .22 + .05 * k), 1.42 + .045 * k, .45)
    add(x, vibes(79, .8), 1.84, .7); add(x, vibes(83, .8), 1.84, .6)
    return x


@fx("juggle_loop", EVO, "Juggling Act: three surfers in the air, a hand every half second, and a drum roll.", 1, -24.5, 1, loop=True, prio="high", note="With Juggle_L, Juggle_R and Juggle_Surfers, all from frame 1. 6 s, two rounds, and exactly four bars of the battle music")
def _(r, i):
    d = 6.0
    x = np.zeros(secs(d))
    for k in range(96): add_wrapped(x, snare(k, .16 + .05 * (k % 8 == 0)), d / 96 * k, .20)
    for k in range(12):
        f = (1, 1.2, .85)[k % 3]
        add_wrapped(x, rubber(r, 210 * f, .15, .15, .05, .4), .5 * k, .8); add_wrapped(x, bp(white(r, secs(.05)), 350, 2100, 1) * np.exp(-tline(.05) / .007), .5 * k, 1.0)      # caught, and up
        add_wrapped(x, small(r, [(0, .55, "wu" + "iao"[k % 3], (1.0, 1.7, 1.2), 1)], 330 * f), .5 * k + .03, .36)
        add_wrapped(x, marimba((64, 71, 76, 67, 74, 79, 69, 76, 81, 71, 76, 83)[k], .35), .5 * k, .5)
    return x


@fx("juggle_grab", EVO, "Juggling Act: a long arm picks the next one.", 5, -26, 1, 300, 7, real=((.6, 1.3), (250, 2100), (.2, .8), (.03, 1.1), "somebody choosing a chocolate"), note="On frame 1 of Arm_Grab, the hand closes on frame 13", hits=(.5,))
def _(r, i):
    x = np.zeros(secs(1.1))
    f = 2 ** ((i * 2 % 5) / 9 - .2)
    add(x, squeak(r, [(0, 330 * f), (.45, 620 * f)], .46, .35, 1100), .02, .45); add(x, plop(r, 210 * f, .14, .5), .50, 1.5); add(x, _pop(r, .9 * f), .50, .9)
    add(x, small(r, [(0, .35, "@i", (1.0, 1.4, 1.9), 1)], 320 * f), .55, .7)
    return x


@fx("juggle_throw", EVO, "Juggling Act: he has had enough of that one. Wheee, and into the others.", 5, -22.5, 1, 300, 6, real=((.8, 1.6), (300, 2100), (.4, .9), (.04, 1.3), "a surfer who has found his calling"), note="On frame 1 of Arm_Throw, he lets go on frame 13", hits=(.5,))
def _(r, i):
    x = np.zeros(secs(1.4))
    f = 2 ** ((i * 2 % 5) / 9 - .2)
    add(x, whoosh(r, .5, 200 * f, 900 * f, .9, 1.2, -.9), .02, .9); add(x, rubber(r, 170 * f, .2, .1, .07, .4), .50, 1.4); add(x, whoosh(r, .5, 300 * f, 1600 * f, .15, 1.2, -.8), .50, 1.5)
    add(x, small(r, [(0, .7, "wii", (1.1, 1.9, 1.5), 1)], 330 * f), .51, 1.0)
    return x


# ================================================================ Spare Sheets (ghost cars)

@fx("spare_catch", EVO, "Spare Sheets: a sheet lands on him. Now it's dark, and he's a ghost.", 6, -26, 3, 200, 7, often=True, real=((.7, 1.4), (250, 2100), (.2, .8), (.04, 1.2), "a bed being made with somebody in it"), note="On frame 1 of Spare_Catch, the sheet lands on frame 12", hits=(.46,))
def _(r, i):
    x = np.zeros(secs(1.2))
    f = 2 ** ((i * 3 % 6) / 10 - .25)
    add(x, small(r, [(0, .2, "@a", (1.3, 1.7), 1)], 330 * f), .02, .7); add(x, whoosh(r, .3, 300, 900, .8, 1.3, -.8), .18, .6)
    add(x, _flap(r, (.75, .9, .65, .8, 1.0, .7)[i], .16), .44, 1.8); add(x, bp(white(r, secs(.12)), 250, 1500, 1) * np.exp(-tline(.12) / .02), .46, 2.4)
    add(x, lp(small(r, [(0, .12, "@" + "oaueoa"[i], (1.1, 1.3), 1), ((.22, .16, .28, .2, .3, .24)[i], .22, "@" + "uioaue"[i], (1.2, 1.6), 1)], 300 * f), 850), .64, .8)      # hello?
    return x


@fx("spare_boo", EVO, "Spare Sheets: BOO! But a small one, and in flip-flops.", 7, -25.5, 2, 180, 8, often=True, real=((.3, .8), (400, 2100), (0, .5), (.03, .6), "a child who has waited behind a door"), note="On frame 1 of Spare_Boo, BOO on frame 6. Higher and squeakier than ghost_boo", hits=(.21,))
def _(r, i):
    x = np.zeros(secs(.72))
    f = (450, 500, 420, 540, 470, 520, 400)[i]
    d = (.30, .24, .36, .28, .33, .26, .4)[i]
    add(x, _flap(r, 1.3, .08), .08, .6)
    y = say(r, [(0, "m"), (.03, "u"), (d, "u")], [(0, f * .9), (.08, f * 1.55), (d, f * 1.1)], [(0, 0), (.008, 1), (d * .7, .7), (d, 0)], d, 1.55, .3, .012)
    add(x, _pop(r, 1.3), .205, .7); add(x, lp(y, 2600), .195, 1.2); add(x, _flap(r, 1.4, .05), .45, .5)
    return x


@fx("spare_run_loop", EVO, "Spare Sheets: a small ghost in flip-flops looks for company.", 1, -31, 2, loop=True, often=True, note="In 3D on the closest one. Two steps per 0.5 s, like Spare_Run")
def _(r, i):
    d = 4.0
    x = np.zeros(secs(d))
    for k in range(16): add_wrapped(x, _flap(r, 1.6, .035), .25 * k, .7); add_wrapped(x, bp(white(r, secs(.04)), 400, 1900, 1) * np.exp(-tline(.04) / .006), .25 * k + .07, .6); add_wrapped(x, _flap(r, .9, .12), .25 * k + .1, .20)
    for at, h in ((.7, 1.0), (2.6, 1.15)): add_wrapped(x, lp(say(r, [(0, "u"), (.7, "u")], [(0, 400 * h), (.35, 620 * h), (.7, 430 * h)], [(0, 0), (.15, 1), (.7, 0)], .7, 1.5, .25, trill=.2, trill_hz=6), 1700), at, .45)      # wooo
    return x


@fx("spare_vanish", EVO, "Spare Sheets: nobody home. Only his flip-flops are left.", 4, -27.5, 2, 200, 7, real=((.6, 1.3), (250, 1900), (0, .9), (.04, 1.1), "laundry day"), note="On frame 1 of Spare_Vanish")
def _(r, i):
    x = np.zeros(secs(1.1))
    f = (1, 1.1, .92, 1.05)[i]
    add(x, _flap(r, .6, .22), 0, 1.2); add(x, lp(small(r, [(0, .4, "uo", (1.3, .8), 1)], 380 * f, 1.5), 1300), .05, .5)
    for k in range(2): add(x, bp(white(r, secs(.05)), 400, 2100, 1) * np.exp(-tline(.05) / .008), .70 + .11 * k, 1.2); add(x, _flap(r, 1.6, .04), .70 + .11 * k, .8)
    return x


# ================================================================ Static Cling (lightning link)

@fx("cling_poof", EVO, "Static Cling: the cat goes POOF. Now she is a ball, and it's your fault.", 2, -20.5, 1, 2000, 3, prio="high", real=((.7, 1.6), (300, 2700), (.05, .5), (.04, 1.4), "a balloon rubbed one time too often"), note="On frame 1 of Fluff_Puff, right after evolve. Then link_loop as before, at pitch 0.9")
def _(r, i):
    x = np.zeros(secs(1.4))
    f = (1, 1.08)[i]
    for k in range(4): add(x, arc(r, .05, 110, 1900), .02 + .05 * k, .4 + .1 * k)
    add(x, _pop(r, .5 * f), .22, 1.8); add(x, whoosh(r, .4, 400, 1900, .1, 1.2, -.7), .22, 1.1)
    d = .75; y = say(r, [(0, "m"), (.10, "i"), (.4, "a"), (d, "u")], [(0, 420 * f), (.2, 720 * f), (.5, 640 * f), (d, 380 * f)], [(0, 0), (.05, .9), (.5, 1), (d, 0)], d, 1.45, .12, .012, trill=.5, trill_hz=27)
    add(x, lp(peak_eq(y, 1500, 5, 1.5), 4300), .46, 1.0)
    return x


@fx("cling_peg", EVO, "Static Cling: a clothes peg bites, and another one hangs on the line.", 8, -25, 3, 110, 8, often=True, real=((.4, 1.0), (450, 2600), (.05, .7), (.03, .9), "a mousetrap for shorts"), note="On frame 1 of Peg_Snap, it bites on frame 7. Instead of link_zap", hits=(.25,))
def _(r, i):
    x = np.zeros(secs(.85))
    f = 2 ** ((i * 3 % 8) / 11 - .3)
    add(x, creak(r, .2, [(0, 45), (.2, 90)], (520 * f, 1100, 2000)), .02, .4)
    add(x, modes(np.array([640, 1130, 1860]) * f, [.04, .03, .018], [1, .7, .4], .08, .0002), .25, 2.0); add(x, bp(white(r, secs(.03)), 700, 2900, 1) * np.exp(-tline(.03) / .003), .25, 1.5)
    add(x, small(r, [(0, .16, "@" + "auoi"[i % 4], (1.6, 1.3), 1)], 330 * f), .27, .8); add(x, arc(r, .22, 120 * f, 1900) * env([(0, 1), (.22, 0)], .22), .30, .45); add(x, boing(r, 260 * f, .25, 10, .4), .42, .35)
    return x


@fx("cling_drop", EVO, "Static Cling: the line breaks. Plop, plop, plop.", 5, -25.5, 3, 80, 8, often=True, real=((.4, 1.1), (200, 1900), (.05, .6), (.03, .9), "washing falling into the grass"), note="On frame 1 of Surfer_Plop, one for each, not all at once")
def _(r, i):
    x = np.zeros(secs(.95))
    f = 2 ** ((i * 2 % 5) / 9 - .2)
    add(x, modes(np.array([900, 1500]) * f, [.02, .014], [1, .5], .05, .0002), 0, .8)
    add(x, small(r, [(0, .14, "@o", (1.3, 1.0), 1)], 320 * f), .02, .5); add(x, plop(r, 200 * f, .13, .5), .16, 1.4); add(x, _thunk(r, .2, 1.6 * f), .16, 1.0)
    for k in range(2): add(x, vibes((86, 91, 83)[(k + i) % 3], .3), .45 + .13 * k, .25)
    return x


# ================================================================ Strike! (sunscreen slick)

@fx("strike_lane", EVO, "Strike!: squirt, clack-clack-clack, there's a bowling lane.", 3, -26.5, 1, 500, 5, real=((.5, 1.2), (350, 2500), (.02, .7), (.03, .9), "a floor laid by somebody in a hurry"), note="On frame 1 of Lane_Land, for each new stretch, not for each tile")
def _(r, i):
    x = np.zeros(secs(.95))
    f = (1, 1.08, .93)[i]
    add(x, _thunk(r, .25, 1.6 * f), .58, .8)
    for k in range(2): add(x, squeak(r, [(0, 330 * f), (.07, 240 * f)], .08, .4, 800), .02 + .05 * k, .5); add(x, plop(r, 360 * f, .09, .5), .06 + .05 * k, .7)
    for k in range(7): add(x, modes(np.array([480, 870, 1430]) * f * 1.05 ** k, [.04, .03, .018], [1, .6, .3], .07, .0004), .22 + .055 * k, 1.1)
    return x


@fx("strike_ball", EVO, "Strike!: whoever slips is the ball. He rolls, and says so.", 6, -25.5, 2, 250, 7, often=True, real=((.9, 1.7), (130, 1700), (.02, 1.3), (.03, 1.5), "a bowling ball with an opinion"), note="When a surfer slips, with Ball_Pop and Surfer_Bowl. Instead of slick_slip")
def _(r, i):
    d = 1.3
    x = np.zeros(secs(d + .1))
    f = 2 ** ((i * 3 % 6) / 10 - .25)
    add(x, squeak(r, [(0, 760 * f), (.08, 1150 * f)], .09, .15, 1700), 0, .6); add(x, _pop(r, .9 * f), .10, 1.2)
    t = tline(1.1); w = .5 + .5 * np.sin(phase(glide([(0, (5, 7, 4, 6, 8, 5)[i]), (1.1, (3, 2.5, 3.5, 2, 4, 5)[i])], 1.1)))
    add(x, (lp(white(r, len(t)), 330, 2) * 3 + .3 * modes_hum(110 * f, t)) * (.35 + .65 * w) * env([(0, 0), (.1, 1), (1.1, 0)], 1.1), .18, .8)      # grrrumble
    y = small(r, [(0, (.9, .7, 1.05, .8, .95, .6)[i], ("wouou", "wauau", "uioio", "woaoa", "wiuiu", "oauou")[i], (1.0, 1.5, 1.1, 1.4, 1.0), 1)], 300 * f); add(x, y * (.55 + .45 * np.sin(phase(np.full(len(y), 4.2)))), .20, .6)
    return x


def modes_hum(f, t):
    return np.sin(TAU * f * t) + .5 * np.sin(TAU * 2 * f * t)


@fx("strike_pin", EVO, "Strike!: he knocks somebody over. Klock.", 8, -25.5, 4, 60, 8, often=True, real=((.2, .8), (450, 2500), (0, .06), (.03, .6), "a wooden pin in shorts"), note="For each surfer the ball hits")
def _(r, i):
    x = np.zeros(secs(.6))
    f = 2 ** ((i * 3 % 8) / 10 - .35)
    add(x, modes(np.array([620, 1090, 1720, 2500]) * f, [.14, .10, .05, .025], [1, .8, .5, .3], .25, .0002), 0, 1.7); add(x, modes(np.array([700, 1230]) * f, [.05, .03], [1, .6], .08, .0003), .12 + .02 * (i % 3), .6)
    if i % 2: add(x, small(r, [(0, .3, "wo", (1.2, 1.7, 1.1), 1)], 330 * f), .04, .5)
    return x


@fx("strike_sign", EVO, "STRIKE! In very big letters.", 4, -20, 1, 1200, 0, prio="high", real=((1.2, 2.3), (350, 2700), (0, .9), (.05, 2.0), "an alley where everybody knows you"), note="On frame 1 of Strike_Pop, when one ball gets a whole group. Also for CountBall_Strike")
def _(r, i):
    x = np.zeros(secs(1.95))
    for k in range(10): f = r.uniform(.8, 1.3); add(x, modes(np.array([620, 1090, 1720, 2500]) * f, [.07, .05, .03, .018], [1, .8, .5, .3], .12, .0002), .035 * k * r.uniform(.6, 1.3), 1.3 * .95 ** k)
    add(x, _thunk(r, .3, 1.1), 0, 1.0); add(x, crash(i, .7), .10, .35)
    for k, m in enumerate(((67, 71, 74, 79, 83, 86, 91), (64, 67, 71, 76, 79, 83, 88), (69, 72, 76, 81, 84, 88, 93), (62, 67, 71, 74, 79, 83, 86))[i]): add(x, vibes(m, .8), .25 + .055 * k, .55); add(x, marimba(m, .4), .25 + .055 * k, .7)      # one letter after the other
    add(x, people(r, .9, 9, lambda q: q.uniform(0, .25)), .65, .35)
    return x


# ================================================================ Synchronised Sharks (shark pack)

@fx("synchro_pool", EVO, "Synchronised Sharks: a round pool opens around a group. No running. Biting OK.", 3, -22.5, 1, 800, 4, real=((.8, 1.6), (180, 1900), (.05, 1.0), (.04, 1.4), "a paddling pool that was in a hurry"), note="On frame 1 of Pool_Open, 1 s")
def _(r, i):
    x = np.zeros(secs(1.35))
    f = (1, 1.08, .93)[i]
    add(x, quake(r, .4, 1.3 * f), 0, .6); e = env([(0, 0), (.3, 1), (.9, .6), (1.15, 0)], 1.15); add(x, big_water(r, 1.15, e, 260, 1300, 100), .03, .9); add(x, gurgle(r, .9, 190 * f, 420 * f, 12), .05, 1.1)
    for k in range(6): add(x, _pop(r, 1.2 * f * 1.07 ** k), .55 + .06 * k, .7)                               # six bathing caps come up
    return x


@fx("synchro_loop", EVO, "Synchronised Sharks: music for a water ballet. They have been taking classes.", 1, -25, 1, loop=True, prio="high", note="In 3D on the pool while they circle. 6 s, four bars of the battle music")
def _(r, i):
    d = 16 * BEAT
    x = np.zeros(secs(d))
    for e in tune("e5 - - g5 - - b5 -  | a5 - g5 - f#5 - e5 -  | d5 - - g5 - - b5 -  | a5 - f#5 - d#5 - - -"): add_wrapped(x, music_box(e["n"], 1.0), e["b"] * BEAT, .42)
    for bar, ch in enumerate(((52, 59, 64, 67), (57, 60, 64, 69), (55, 59, 62, 67), (47, 54, 59, 63))):
        for q in range(8): add_wrapped(x, music_box(ch[(0, 2, 3, 1, 2, 3, 1, 2)[q]] + 12, .6), (8 * bar + q) * BEAT / 2, .16)
    for k in range(8): add_wrapped(x, bp(foam(r, secs(.6), 100, .5, -.9), 260, 1300) * np.sin(np.pi * tline(.6) / .6), .75 * k + .1, .55); add_wrapped(x, plop(r, (260, 300)[k % 2], .12, .7), .75 * k + .4, .5)      # one stroke, all together
    return x


@fx("synchro_leap", EVO, "Synchronised Sharks: a whistle, a leap, one SNAP, and six splashes at once. A flower!", 4, -19.5, 1, 800, 3, prio="high", real=((1.2, 2.2), (250, 2700), (.05, 1.3), (.05, 1.8), "the end of a very dangerous ballet"), note="On frame 1 of Synchro_Leap, the jaws snap on frame 16, they're back in the water on frame 27", hits=(.625,))
def _(r, i):
    x = np.zeros(secs(1.85))
    f = (1, 1.07, .95, 1.03)[i]
    t = tline(.2); add(x, np.sin(phase(2100 * f * (1 + .03 * np.sin(TAU * 33 * t)))) * env([(0, 0), (.01, 1), (.18, .9), (.2, 0)], .2), 0, .35)
    for k in range(3): add(x, splash(r, 1.2, .4, 1.0), .22 + .015 * k, .6)
    add(x, whoosh(r, .35, 300, 1500, .6, 1.3, -.7), .26, .9)
    for k in range(6): add(x, modes(np.array([1650, 2450, 3300]) * f * r.uniform(.9, 1.1), [.022, .015, .010], [1, .7, .4], .06, .0001), .625 + .004 * k, .9)
    add(x, bp(white(r, secs(.06)), 500, 2900, 1) * np.exp(-tline(.06) / .007), .625, 2.2); add(x, _thunk(r, .25, 1.3 * f), .625, 1.2)
    for k in range(6): add(x, splash(r, 2.2, .8, .85), 1.09 + .012 * k, .6)
    add(x, people(r, .4, 6, lambda q: q.uniform(0, .1), .9, 1.3), .68, .30); add(x, vibes(83, .7), 1.30, .4); add(x, vibes(88, .7), 1.36, .4)
    return x


@fx("synchro_close", EVO, "Synchronised Sharks: somebody pulls the plug. The show is over.", 3, -27, 1, 800, 5, real=((.7, 1.4), (180, 1700), (0, .8), (.04, 1.2), "a bath emptied in one second"), note="On frame 1 of Pool_Close")
def _(r, i):
    x = np.zeros(secs(1.15))
    f = (1, 1.08, .93)[i]
    add(x, gurgle(r, .85, 420 * f, 170 * f, 11) * env([(0, .5), (.3, 1), (.85, 0)], .85), 0, 1.2); add(x, bp(foam(r, secs(.8), 90, .5, -.9), 250, 1300) * env([(0, 1), (.8, 0)], .8), 0, .7); add(x, plop(r, 210 * f, .14, .5), .82, 1.0)
    return x
