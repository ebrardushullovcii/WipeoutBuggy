"""The later super weapons. Times come from their READMEs and clips, 30 frames a second. Their places in the mix:

  alien abduction   a vacuum cleaner full of water, 200 to 700 Hz, and somebody's mother, 700 Hz to 1.6 kHz
  flamingo blender  a music box, 1 to 2.5 kHz, in time with the battle music, over a small kitchen motor
  ghost army        very big babies, 180 to 500 Hz: BOO, and then HOO
  storm grid        thunder that purrs, 60 to 250 Hz, with sparks on top"""
from effects import *
from effects import _thunk, _pop, _flap
from band import tune
from bosses import quake
from cars import rattle
from racing import creak
from towers import arc
from weapons import rubber, whistle
from weapons2 import gurgle, ratchet

S = "Super weapons"
BEAT = 60 / 160


# ================================================================ Alien abduction

def mum(r, seq, f, d, v=1.0, size=1.12):
    """The alien's mother. No words, but everybody knows what she is saying. seq: vowels and how high each one is said."""
    n = len(seq)
    vow, pit, amp = [], [(0, f)], [(0, 0)]
    for k, (c, h) in enumerate(seq):
        a, b = d * k / n, d * (k + 1) / n
        vow += [(a, "y" if k % 3 == 2 else "w" if k % 3 == 1 else "m"), (a + .28 * (b - a), c), (b, c)]
        pit += [(a + .35 * (b - a), f * h), (b, f * h * .88)]
        amp += [(a + .3 * (b - a), 1), (a + .8 * (b - a), .8), (b - .004, .12 if k < n - 1 else 0)]
    x = say(r, vow, pit, amp + [(d, 0)], d, size, .10, .012, open_q=.52)
    return lp(peak_eq(x, 1250, 6, 1.6), 4300, 1) * v


def nag(r, k):
    """One sentence of it: six to nine syllables, and it always goes up at the end."""
    n = (7, 6, 9, 6, 8)[k % 5]
    return [("aeiouaeoi"[(k * 2 + q) % 9], (1, 1.18, .95, 1.25, 1.05)[(q + k) % 5] * (1.25 if q == n - 1 else 1)) for q in range(n)]


def earpiece(x):
    """Heard through a telephone, held at arm's length."""
    return np.tanh(2.5 * bp(x, 650, 2700)) * .5


def dial(r, turns, f=1.0):
    """The dial goes round and rattles back."""
    d = .10 + .035 * turns
    x = np.zeros(secs(2 * d + .06))
    add(x, creak(r, d, [(0, 60), (d, 95)], (900 * f, 1700, 2600)), 0, .30)
    add(x, ratchet(r, d, turns, 1700 * f), d + .02, .85)
    add(x, modes([1175 * f, 2350 * f], [.12, .06], [1, .4], .14, .0003), 2 * d - .08, .35)
    return x


def vacuum(r, d, f, load=1.0):
    """An upright vacuum cleaner from 1962. f: how fast its motor turns, a number or a curve."""
    n = secs(d)
    f = np.broadcast_to(np.asarray(f, float), (n,))
    ph = phase(f)
    motor = np.tanh(1.6 * (np.sin(ph) + .6 * np.sin(2 * ph + .5) + .35 * np.sin(3 * ph)))
    return .55 * motor, .9 * svf(pink(r, n, -.5), np.clip(f * 3.1, 60, 4000), 1.3)[1] * load


@fx("mother_call", S, "Alien abduction: he dials, his mother answers before it rings, and she is on her way.", 5, -25, 1, 1500, 4,
    real=((1.0, 1.7), (600, 2700), (.1, 1.3), (.03, 1.5), "a holiday phone call"), note="On frame 1 of MumPhone_Call. The dish sends its rings on frames 8 and 13")
def _(r, i):
    x = np.zeros(secs(1.55))
    add(x, dial(r, (4, 6, 3, 5, 4)[i], (1, 1.08, .94, 1.04, .98)[i]), 0, .8)
    for k, at in enumerate((.27, .43)): add(x, modes([float(hz(83 + 5 * k)), float(hz(95 + 5 * k))], [.22, .10], [1, .3], .35, .002), at, .30)
    add(x, earpiece(mum(r, nag(r, i), (330, 370, 310, 350, 390)[i], .84)), .52, 1.5)
    return x * env([(0, 1), (1.22, 1), (1.42, 0), (1.55, 0)], 1.55)


@fx("mother_phone_loop", S, "Alien abduction: yes, Mum. No, Mum. The receiver never stops.", 1, -33, 1, loop=True, often=True, note="On the car, with MumPhone_Idle. Off while a mothership is near, because then she says it in person")
def _(r, i):
    d = 12.0
    x = np.zeros(secs(d))
    at = 0
    for k, (l, gap) in enumerate(((1.1, .35), (.8, .9), (1.3, .5), (.75, 1.1), (1.2, .4), (.9, 1.4))):
        add_wrapped(x, earpiece(mum(r, nag(r, k + 1), 330 * (1, 1.08, .95, 1.15, 1.02, .9)[k], l)), at + .1, 1.0)
        if gap > .8: add_wrapped(x, lp(say(r, [(0, "m"), (.12, "m"), (.26, "m")], [(0, 420), (.13, 520), (.26, 400)], [(0, 0), (.03, 1), (.11, .2), (.16, 1), (.26, 0)], .27, 1.7, .1), 2200), at + l + .32, .55)      # mm-hm
        at += l + gap
    return x


@fx("mother_hangup", S, "Alien abduction: she hung up. Tuuut. He breathes again.", 3, -28, 1, 4000, 2, real=((1.0, 2.0), (300, 1500), (0, 1.3), (.05, 1.7), "a dial tone in 1985"), note="After the last mothership has left, about every second time")
def _(r, i):
    d = 1.7
    x = np.zeros(secs(d))
    add(x, click(r, 900), .0, 1.0); add(x, modes([620, 1500], [.03, .02], [1, .5], .08, .0005), .06, .8)
    l = (.95, .85, 1.05)[i]
    t = tline(l)
    add(x, (np.sin(TAU * 392 * t) + .8 * np.sin(TAU * 494 * t) + .15 * np.sin(TAU * 1176 * t)) * np.clip(t / .01, 0, 1) * np.clip((l - t) / .01, 0, 1), .16, .28)      # G and B
    add(x, bp(white(r, secs(.45)), 700, 2300) * env([(0, 0), (.12, 1), (.45, 0)], .45), .16 + l + .03, .22)
    return x


@fx("mother_arrive", S, "Alien abduction: the mothership drops out of the sky, stops dead, and Mum switches on the vacuum cleaner.", 3, -21, 2, 300, 3, prio="high",
    real=((1.2, 2.2), (120, 1300), (.35, 1.4), (.1, 2.0), "a very large vacuum cleaner with a parent"), note="On frame 1 of Mothership_Arrive. She stops on frame 13, the vacuum starts on frame 21. mother_vacuum_loop fades in from frame 34", hits=(.42,))
def _(r, i):
    d = 1.75
    x = np.zeros(secs(d))
    f = (1, 1.1, .92)[i]
    add(x, whistle([(0, (1500, 2100, 1150)[i]), (.42, (420, 620, 330)[i])], .42, .06, .01, r) * env([(0, .15), (.42, 1)], .42), 0, .40)
    add(x, whoosh(r, .45, 300, 1300, .92, 1.1, -.8), 0, 1.0)
    add(x, _thunk(r, .5, .8 * f), .42, 1.2); add(x, boing(r, 82 * f, .7, 6, .4), .42, .9); add(x, rattle(r, .6, 12, lambda k: modes([r.uniform(700, 1900)], [.05], [1], .08, .0004)), .43, .5)
    add(x, click(r, 600), .66, 1.6)                                # the switch
    m, a = vacuum(r, 1.05, glide([(0, 40), (.45, 215 * f), (1.05, 196)], 1.05))
    add(x, (m + a) * env([(0, 0), (.3, .8), (.75, 1), (1.05, 0)], 1.05), .68, (.85, .6, 1.0)[i])
    add(x, mum(r, (("i", 1), ("a", 1.5), ("o", 1.2)) if i == 0 else (("o", 1.4), ("i", 1.0)) if i == 1 else (("a", 1), ("u", 1.2), ("e", 1.1), ("a", 1.6)), (340, 370, 320)[i], (.5, .4, .62)[i]), (.95, 1.05, .85)[i], 1.0)
    return x


@fx("mother_vacuum_loop", S, "Alien abduction: Mum vacuums the beach. The whirlpool runs upwards, and she has a lot to say about all of this.", 1, -27.5, 2, loop=True, prio="high", note="In 3D on the mothership, for 4 s. The second one at pitch 1.06. Fade 0.15 s")
def _(r, i):
    d = 9.6
    t = tline(d)
    f = 196 + 5 * np.sin(TAU * t / 1.6) + 3 * np.sin(TAU * t / 3.2)
    ph = TAU * 196 * t - 5 * 1.6 * (np.cos(TAU * t / 1.6) - 1) - 3 * 3.2 * (np.cos(TAU * t / 3.2) - 1)
    x = .38 * np.tanh(1.6 * (np.sin(ph) + .6 * np.sin(2 * ph + .5) + .35 * np.sin(3 * ph)))
    x += 1.0 * loop_of(lambda s: svf(pink(r, secs(s), -.5), 640, 1.2)[1], d, .5) * (.8 + .2 * np.sin(TAU * t / .8))
    x += .95 * loop_of(lambda s: gurgle(r, s, 330, 330, 11), d, .3)      # the bath runs backwards
    at = 0
    for k, (l, gap) in enumerate(((1.15, .55), (.85, .8), (1.35, .45), (.7, 1.0), (1.2, 1.4))):
        add_wrapped(x, mum(r, nag(r, k), 345 * (1, 1.1, .94, 1.2, 1.0)[k], l), at + .15, .62)
        at += l + gap
    return x


@fx("mother_slurp", S, "Alien abduction: thwoop. Another surfer goes up the nozzle and into the bag.", 8, -26, 2, 170, 8, often=True,
    real=((.2, .7), (200, 1500), (.02, .4), (.03, .5), "a sock in a vacuum cleaner"), note="When a caught surfer reaches the nozzle, at the top of catch_1 to catch_8")
def _(r, i):
    x = np.zeros(secs(.55))
    f = 2 ** ((i * 3 % 8) / 9 - .35)
    d = .22
    add(x, svf(white(r, secs(d)), glide([(0, 420 * f), (d, 1700 * f)], d), 2.6)[1] * env([(0, 0), (.15, 1), (d, .7)], d), 0, .9)
    add(x, np.sin(phase(glide([(0, 190 * f), (d, 640 * f)], d))) * env([(0, 0), (.1, .8), (d, 1)], d), 0, .7)
    add(x, _pop(r, .8 * f), d, 1.5); add(x, rubber(r, 150 * f, .25, .1, .08, .4), d + .01, .8)
    if i % 2: add(x, lp(say(r, [(0, "u"), (.16, "i")], [(0, 300 * f), (.16, 620 * f)], [(0, 0), (.04, 1), (.16, 0)], .16, 1.3, .15), 3000), .04, .5)
    return x


@fx("mother_leave", S, "Alien abduction: she switches off, burps the bag, nods, and shoots back up.", 3, -22, 2, 300, 3, prio="high",
    real=((1.2, 2.2), (150, 1700), (.02, 1.2), (.1, 2.0), "a vacuum cleaner that has eaten enough"), note="On frame 1 of Mothership_Leave. The bag is squeezed on frame 16, she shoots up from frame 26")
def _(r, i):
    d = 1.75
    x = np.zeros(secs(d))
    f = (1, 1.1, .92)[i]
    add(x, click(r, 600), .0, 1.4)
    m, a = vacuum(r, .5, glide([(0, 196), (.5, 45)], .5))
    add(x, (m + a) * env([(0, 1), (.5, 0)], .5, 1.2), 0, .9)
    add(x, lp(say(r, [(0, "@"), (.24, "o")], [(0, 95 * f), (.24, 70 * f)], [(0, 0), (.03, 1), (.24, 0)], .25, .7, .2, trill=.8, trill_hz=24), 1700), .47, 1.0)      # the bag, not her
    add(x, bp(white(r, secs(.2)), 500, 2300) * env([(0, 0), (.02, 1), (.2, 0)], .2), .50, .30)
    add(x, mum(r, (("m", 1), ("m", 1.3)), 330 * f, .20), .70, .6)
    add(x, whistle([(0, 330 * f), (.62, 2100 * f)], .62, .05, .01, r) * env([(0, .2), (.12, 1), (.62, 0)], .62), .87, .45); add(x, whoosh(r, .6, 260, 2100, .15, 1.2, -.7), .84, 1.5)
    return x


# ================================================================ Flamingo blender

def music_box(m, d=1.1, v=1.0):
    """One tooth of a steel comb."""
    f = float(hz(m))
    return modes([f, f * 2.0, f * 5.42, f * 8.9], [.55 * (900 / f) ** .4, .25, .06, .03], [1, .14, .20, .07], d, .00012) * v


@fx("ballet_loop", S, "Flamingo blender: a kitchen blender that thinks it is a music box. The ballet for eleven flamingos.", 1, -28.5, 1, loop=True, prio="high",
    note="12 s, eight bars of the battle music: start it on a bar. 2D, on the car. Fade 0.3 s")
def _(r, i):
    d = 32 * BEAT
    x = np.zeros(secs(d))
    s = BEAT / 2
    # our own tune. The rests are where she looks at the audience
    line = ("b5 - e6 - - g6 f#6 e6 | d6 - b5 - - - a5 b5 | c6 - e6 - - a6 g6 e6 | b5 - - - . . . . | "
            "g5 - b5 - - e6 d6 b5 | a5 - c6 - - - b5 a5 | b5 d6 g6 - f#6 - d6 - | e6 - - - . . . .")
    for e in tune(line): add_wrapped(x, music_box(e["n"], 1.2), e["b"] * BEAT + r.normal(0, .003), .50)
    chords = ((52, 59, 64, 67), (55, 59, 62, 67), (57, 60, 64, 69), (52, 59, 64, 67), (52, 55, 59, 64), (57, 60, 64, 69), (55, 59, 62, 66), (52, 59, 64, 67))
    for b, ch in enumerate(chords):                                # a harp made of the same teeth
        for q, k in enumerate((0, 1, 2, 3, 2, 1, 2, 3)): add_wrapped(x, music_box(ch[k] + 12, .7), (b * 8 + q) * s + r.normal(0, .003), .19 * (1.2 if q == 0 else 1))
        add_wrapped(x, marimba(ch[0], .4), b * 4 * BEAT, .30)
    for b in (3, 7):                                               # pling: a curtsy
        for q, m in enumerate((88, 91, 95)): add_wrapped(x, music_box(m, .8), (b * 4 + 2) * BEAT + .07 * q, .20)
    t = tline(d)                                                   # the motor turns in its own time, a little too slowly, like a spring
    w = np.sin(TAU * t / (d / 15))
    ph = TAU * 165 * t + 2.2 * w
    x += .055 * (np.tanh(1.5 * (np.sin(ph) + .5 * np.sin(2 * ph))) + .7 * np.sin(6 * ph) * (.6 + .4 * w))
    x += .35 * loop_of(lambda q: bubbles(r, q, 620, .0010, .006), d, .3)      # something pink goes round
    return x


@fx("ballet_saws_loop", S, "Flamingo blender: the tutus. Six very dizzy saw fish each.", 1, -33, 1, loop=True, often=True, note="One loop for all dancers, in 3D on the car. A turn takes 0.8 s, like Ballerina_Pirouette")
def _(r, i):
    d = 4.8
    t = tline(d)
    x = np.zeros(len(t))
    for k, f in enumerate((659, 784, 988)):                        # E G B
        f = round(f * d) / d
        for ring, turn in ((0, 6), (1, -6)):                       # two rings of dancers, against each other
            w = .5 + .5 * np.sin(TAU * turn * t / d + 2.1 * k + 1.5 * ring)
            x += (.35 * np.sin(TAU * f * t + 1.2 * np.sin(TAU * 6 * t / d + k)) + .35 * np.sin(TAU * 3 * f * t + 2 * np.sin(TAU * 12 * t / d + ring))) * w ** 2
    x += 1.0 * loop_of(lambda s: svf(pink(r, secs(s), -.4), 1500, 3)[1], d, .3) * (.55 + .45 * np.sin(TAU * 6 * t / d))
    for k in range(9):                                             # blub. everything is turning
        f = r.uniform(290, 420)
        add_wrapped(x, lp(say(r, [(0, "u"), (.12, "o"), (.24, "u")], [(0, f), (.12, f * 1.4), (.24, f * .8)], [(0, 0), (.03, 1), (.24, 0)], .24, 1.35, .1, trill=.6, trill_hz=9), 1800), k * d / 9 + r.uniform(0, .25), .5)
    return x


@fx("ballet_hit", S, "Flamingo blender: a surfer is caught by a tutu, gets one, and leaves twirling.", 9, -27, 3, 90, 7, often=True,
    real=((.25, .8), (500, 2700), (0, .3), (.02, .6), "a spinning top with a voice"), note="On frame 1 of Surfer_Pirouette")
def _(r, i):
    x = np.zeros(secs(.62))
    f = 2 ** ((i * 4 % 9) / 10 - .3)
    d = .30
    t = tline(d)
    add(x, np.sin(phase(900 * f * (1 + .12 * np.exp(-t / .04)) * (1 + .025 * np.sin(TAU * 18 * t)))) * np.exp(-t / .07), 0, .9); add(x, bp(white(r, secs(.06)), 600, 2600, 1) * np.exp(-tline(.06) / .008), 0, .9)      # zing
    q = .42
    turn = .55 + .45 * np.sin(phase(np.full(secs(q), 9.0)))
    if i % 3: add(x, lp(say(r, [(0, "w"), (.05, "i"), (q, "i")], [(0, 330 * f), (q * .6, 620 * f), (q, 520 * f)], [(0, 0), (.05, 1), (q, 0)], q, 1.35, .15), 3600)[:secs(q)] * turn, .06, .7)
    else: add(x, svf(pink(r, secs(q), -.3), 1100 * f, 4)[1] * turn * env([(0, 1), (q, 0)], q), .05, .8)
    add(x, music_box((88, 91, 95, 93, 86)[i % 5], .4), .02, .30)
    return x


@fx("ballet_appear", S, "Flamingo blender: a ballerina blows herself up from the toe, and the tutu snaps open.", 4, -23, 3, 90, 6,
    real=((.8, 1.6), (400, 2300), (.05, .9), (.05, 1.3), "an air bed with ambitions"), note="On frame 1 of Ballerina_Appear. The tutu opens on frame 21", hits=(.64,))
def _(r, i):
    x = np.zeros(secs(1.3))
    f = (1, 1.12, .9, 1.2)[i]
    for k, at in enumerate((.0, .22, .42)):                        # leg, body, neck
        add(x, svf(pink(r, secs(.17), -.4), glide([(0, 500 * f), (.17, (1200, 1500, 1900)[(k + i) % 3] * f)], .17), 2)[1] * np.sin(np.pi * tline(.17) / .17) ** .6, at, .9)
        add(x, squeak(r, [(0, 420 * f * 1.25 ** k), (.12, 640 * f * 1.25 ** k)], .13, .3, 1300), at + .06, (.45, .8, .3, .6)[i])
    add(x, _flap(r, 1.3, .10), .64, 1.4); add(x, _pop(r, 1.2 * f), .64, .8)
    for k in range(6): add(x, modes([(1320 + 170 * k) * f, (2900 + 300 * k) * f], [.10, .05], [1, .5], .16, .0003), .65 + .022 * k, .35)      # six saws
    for k, m in enumerate(((76, 79, 83, 88), (79, 83, 86, 91), (88, 83, 79, 76), (74, 81, 83, 90))[i]): add(x, music_box(m, .6), .72 + (.05, .08, .06, .04)[i] * k, (.40, .6, .5, .7)[i])
    return x


@fx("ballet_vanish", S, "Flamingo blender: a last bow, the valve pops, and she whizzes off like the balloon she is.", 5, -23, 3, 90, 7,
    real=((.8, 1.6), (300, 2300), (.2, .9), (.04, 1.3), "a balloon that was never tied"), note="On frame 1 of Ballerina_Vanish. The valve pops on frame 11", hits=(.34,))
def _(r, i):
    x = np.zeros(secs(1.25))
    f = (1, 1.15, .88, 1.25, .95)[i]
    add(x, music_box((83, 79, 86, 81, 88)[i], .5), .02, .22); add(x, squeak(r, [(0, 560 * f), (.2, 430 * f)], .22, .25, 1100), .05, .30)
    add(x, _pop(r, .9 * f), .34, 1.5)
    d = .66
    t = tline(d)
    p = glide([(0, 210 * f), (.16, 330 * f), (.3, 250 * f), (.45, 430 * f), (d, 620 * f)], d) * (1 + .06 * np.sin(TAU * 11 * t))
    q = phase(p)
    add(x, svf(np.tanh(4 * np.sin(q)) * (.6 + .4 * np.sin(phase(np.full(len(t), 31.0)))), p * 3.2, 2)[1] * env([(0, 1), (.4, .7), (d, 0)], d), .35, .55)      # prrrt
    add(x, bp(white(r, len(t)), 900, 3000) * env([(0, 1), (d, 0)], d), .35, .16)
    for k in range(5): add(x, modes([1500 * f * .94 ** k, 3100 * f], [.06, .04], [1, .4], .1, .0003), .72 + .05 * k * (1 + .2 * k), .30 * .85 ** k)      # the tutu is still turning
    return x


@fx("ballet_leap", S, "Flamingo blender: a grand jete. She has practised.", 4, -26, 1, 900, 4, real=((.7, 1.4), (500, 2500), (.05, .9), (.05, 1.2), "a harp and a big inflatable bird"), note="On frame 1 of Ballerina_Leap, she lands on frame 27", hits=(.86,))
def _(r, i):
    x = np.zeros(secs(1.15))
    f = (1, 1.12, .92, 1.06)[i]
    add(x, squeak(r, [(0, 380 * f), (.1, 620 * f)], .11, .3, 1200), .02, .35)
    for k, m in enumerate(((64, 67, 71, 76, 79, 83, 88), (62, 67, 71, 74, 79, 83, 86), (64, 69, 72, 76, 81, 84, 88), (59, 64, 67, 71, 76, 79, 83))[i]): add(x, music_box(m + 7 * 0, .6), .13 + .055 * k, .45)
    add(x, whoosh(r, .6, 500, 1500, .5, 1.4, -.6), .15, .5)
    add(x, rubber(r, 190 * f, .22, .15, .07, .4), .86, 1.1); add(x, squeak(r, [(0, 800 * f), (.08, 560 * f)], .09, .25, 1300), .87, .4)
    return x


# ================================================================ Ghost army

def big_baby(r, vowels, pitch, amps, d, v=1.0, trill=.0):
    """A baby the size of a van, under a blanket."""
    x = say(r, vowels, pitch, amps, d, 1.0, .18, .012, trill=trill, trill_hz=8, open_q=.6)
    return lp(peak_eq(x, 900, 4, 1.3) + .3 * lp(x, 300), 2900, 1) * v


@fx("army_boohoo", S, "Ghost army: the pacifier pops out through the sheet. BOO! And then: HOO.", 9, -22, 2, 250, 5, often=True, prio="high",
    real=((.55, 1.1), (180, 1500), (.1, .5), (.03, .9), "six very big babies who scared themselves"), note="On frame 1 of Ghost_BooHoo. One sound for all six, on the closest one. Pop on frame 5, BOO on 6, HOO from 10 to 15", hits=(.14,))
def _(r, i):
    x = np.zeros(secs(.92))
    f = 2 ** ((i * 4 % 9) / 14 - .3)
    add(x, _flap(r, .8, .10), .0, .35)
    add(x, _pop(r, .7 * f), .14, 1.6); add(x, plop(r, 230 * f, .10, 2.4), .14, 1.1)
    add(x, big_baby(r, [(0, "m"), (.02, "u"), (.15, "u")], [(0, 170 * f), (.05, 260 * f), (.15, 205 * f)], [(0, 0), (.02, 1), (.10, .9), (.15, 0)], .16), .165, 1.4)
    add(x, quake(r, .35, 1.3 * f), .165, .5)
    d = (.34, .40, .32, .45, .36, .42, .31, .38, .44)[i]
    for k in range(2):                                             # one of them cries a little later
        q = f * (1, 1.19)[k]
        add(x, big_baby(r, [(0, "w"), (.05, "u"), (d, "u")], [(0, 240 * q), (.09, 400 * q), (d * .6, 360 * q), (d, 235 * q)], [(0, 0), (.05, 1), (d * .7, .8), (d, 0)], d, 1, .35), .305 + .05 * k, (.95, .5)[k])
    for k in range(4): add(x, plop(r, r.uniform(500, 900), .06, 1.6), .50 + .07 * k, .22)      # the ring of tears
    return x


@fx("army_march_loop", S, "Ghost army: a column of haunted prams rolls in your tracks. Somebody hums them a lullaby. It doesn't help.", 1, -28, 1, loop=True, prio="high", note="In 3D on the closest pram. 9.6 s, a wheel turns in 0.8 s, like Ghost_March")
def _(r, i):
    d = 9.6
    t = tline(d)
    x = .55 * loop_of(lambda s: bp(pink(r, secs(s), -1.0), 90, 420), d, .4) * (.8 + .2 * np.sin(TAU * t / .8))
    for k in range(12):                                            # iiik ... uiik
        f = (610, 520)[k % 2]
        add_wrapped(x, squeak(r, [(0, f), (.12, f * 1.3), (.26, f * .95)], .27, .3, 1300), .8 * k, .30); add_wrapped(x, _thunk(r, .15, 1.6), .8 * k + .40, .28)
    line = ((71, 2), (67, 1), (71, 2), (67, 1), (69, 2), (66, 1), (64, 3), (67, 2), (64, 1), (67, 2), (69, 1), (66, 2), (62, 1), (64, 3))      # our own lullaby, in the wrong room
    at = 0
    for m, l in line:
        f, q = float(hz(m)), l * .4
        tt = tline(q)
        v = f * (1 + .02 * np.sin(TAU * 5.0 * tt)) * (1 - .05 * np.exp(-tt / .05))
        y = (np.sin(phase(v)) + .25 * np.sin(phase(2 * v))) * np.clip(tt / .06, 0, 1) * np.clip((q - tt) / .08, 0, 1)
        add_wrapped(x, y, at, .22)
        at += q
    return x


@fx("army_start", S, "Ghost army: six prams roll out of nowhere, and six blankets come down.", 3, -21, 1, 1000, 3, prio="high",
    real=((.9, 1.8), (150, 1700), (.05, 1.0), (.05, 1.5), "six bed sheets and a squeaky wheel"), note="On frame 1 of Ghost_Appear. The blanket lands on frame 15", hits=(.47,))
def _(r, i):
    x = np.zeros(secs(1.45))
    f = (1, 1.1, .92)[i]
    add(x, squeak(r, [(0, 420 * f), (.2, 640 * f), (.34, 500 * f)], .35, .3, 1200), 0, .6); add(x, whoosh(r, .5, 200, 1100, .8, 1.2, -.9), 0, 1.0)
    for k in range(4): add(x, _flap(r, .7, .24), .47 + .075 * k, 1.1 * .85 ** k); add(x, _thunk(r, .25, 1.2 * f), .47 + .075 * k, .5 * .8 ** k)
    for k in range(3): add(x, big_baby(r, [(0, "u"), (.5, "a")], [(0, 210 * f * (1, 1.2, 1.5)[k]), (.5, 300 * f * (1, 1.2, 1.5)[k])], [(0, 0), (.2, .8), (.5, 0)], .5), .70 + .07 * k, .40)
    return x


@fx("army_end", S, "Ghost army: nobody home. The blankets fall flat, and the prams roll into nothing.", 3, -23, 1, 1000, 3, real=((.8, 1.7), (150, 1500), (0, .8), (.05, 1.4), "a nursery at half past eight"), note="On frame 1 of Ghost_Vanish")
def _(r, i):
    x = np.zeros(secs(1.35))
    f = (1, 1.1, .92)[i]
    add(x, big_baby(r, [(0, "a"), (.45, "u"), (.6, "m")], [(0, 330 * f), (.6, 160 * f)], [(0, 0), (.06, 1), (.6, 0)], .6), 0, .9)      # a yawn
    add(x, _flap(r, .6, .3), .36, 1.2); add(x, bp(white(r, secs(.4)), 250, 1300) * env([(0, 0), (.04, 1), (.4, 0)], .4), .36, .45)
    add(x, squeak(r, [(0, 560 * f), (.2, 420 * f), (.45, 330 * f)], .46, .35, 1100), .70, .30)
    return x


@fx("army_nightshift", S, "Ghost army: the ghost on night duty nods off, and jumps awake. Coffee.", 3, -29, 1, 9000, 3, real=((1.4, 2.7), (200, 1700), (.4, 2.1), (.03, 2.3), "a nursery at four in the morning"), note="On frame 1 of NightShift_Rock, he jumps awake on frame 52", hits=(1.72,))
def _(r, i):
    x = np.zeros(secs(2.55))
    f = (1, 1.05, .9)[i]
    for k in range(2):
        d = .55
        add(x, creak(r, .3, [(0, 34), (.15, 52), (.3, 38)], (380, 820, 1500)), .02 + .78 * k, .40)            # the cradle
        add(x, lp(say(r, [(0, "@"), (d, "@")], [(0, 78 * f), (d, 70 * f)], [(0, 0), (.3, 1), (d, 0)], d, .85, .5, trill=.9, trill_hz=26), 1500), .18 + .80 * k, .50 + .1 * k)
    add(x, lp(say(r, [(0, "@"), (.06, "a"), (.2, "a")], [(0, 180 * f), (.06, 360 * f), (.2, 250 * f)], [(0, 0), (.010, 1), (.2, 0)], .2, 1.0, .3), 3200), 1.70, 1.6)
    add(x, plop(r, 620, .06, 1.8), 1.80, .12); add(x, modes([1250, 2700], [.06, .03], [1, .5], .1, .0005), 1.76, .35)
    for k in range(5): add(x, bp(white(r, secs(.05)), 700, 2300) * np.sin(np.pi * tline(.05) / .05), 2.06 + .055 * k, .35)      # slurp
    return x


# ================================================================ Storm grid

def thunder(r, d, f=1.0, crack=1.0):
    n = secs(d)
    e = env([(0, 0), (.01, 1), (.12, .55), (d * .4, .35), (d, 0)], d) * (.7 + .6 * np.maximum(lp(white(r, n + 9600), 7)[9600:] * 25, -.8))
    x = hp(lp(white(r, n), 190 * f, 2), 42) * 4.5 * e + .5 * lp(white(r, n), 750 * f, 1) * e ** 1.5
    return x + crack * bp(white(r, n), 350, 2700, 1) * np.exp(-tline(d) / .022)


def meow(r, d, f, v="iau", trill=0.0):
    x = say(r, [(0, "m"), (.12 * d, v[0]), (.45 * d, v[1]), (d, v[2])], [(0, f * .8), (.3 * d, f * 1.45), (.6 * d, f * 1.3), (d, f * .8)], [(0, 0), (.1 * d, .8), (.5 * d, 1), (d, 0)], d, .92, .16, .012, trill=trill, trill_hz=24)
    return lp(peak_eq(x, 1100, 5, 1.4) + .3 * lp(x, 350), 3400, 1)


@fx("storm_loop", S, "Storm grid: a thundercloud that purrs, and a ball of lightning wool from tower to tower.", 1, -28, 1, loop=True, prio="high", note="2D while the grid is up. Fade in 0.3 s, out 0.5 s")
def _(r, i):
    d = 6.0
    t = tline(d)
    x = np.zeros(len(t))
    n = 138                                                        # 23 purrs a second
    for k in range(n): add_wrapped(x, modes([72, 144, 235, 410], [.05, .035, .02, .012], [1, .8, .5, .25], .09, .004), k * d / n + r.uniform(0, .003), r.uniform(.75, 1.1) * (.65 + .35 * np.sin(TAU * k * 4 / n)))
    for k in range(22):                                            # the wool
        l = r.uniform(.06, .20)
        add_wrapped(x, arc(r, l, 98, r.choice((1400, 1900, 2400))) * np.sin(np.pi * tline(l) / l), k * d / 22 + r.uniform(0, .2), .45)
    x += .5 * loop_of(lambda s: lp(foam(r, secs(s), 300, .5, -.8), 2600, 2), d, .4)      # her own rain
    return x


@fx("storm_zap", S, "Storm grid: a surfer walks into the wool.", 9, -26, 3, 90, 7, often=True, real=((.2, .8), (180, 2300), (0, .06), (.03, .6), "a jumper, a balloon and forty thousand volts"))
def _(r, i):
    x = np.zeros(secs(.55))
    f = 2 ** ((i * 4 % 9) / 9 - .45)
    add(x, bp(white(r, secs(.06)), 350, 2700, 1) * np.exp(-tline(.06) / .006), 0, 2.6)
    add(x, arc(r, .32, 82 * f, 1300 * f, 1.0) * env([(0, 1), (.2, .7), (.32, 0)], .32), .004, 1.0)
    add(x, rubber(r, 120 * f, .25, .05, .09, .4), 0, .9)
    if i % 3 == 0: add(x, _pop(r, 1.1 * f), .28, .5)
    return x


@fx("storm_pounce", S, "Storm grid: the storm cat has seen the red dot. Wiggle, wiggle, leap, THUNDER. Where is it?", 6, -19.5, 2, 500, 4, prio="high",
    real=((1.4, 2.4), (80, 1300), (.75, 1.1), (.08, 2.1), "a cat the size of a bus"), note="On frame 1 of Storm_Pounce. She leaps on frame 18, her paws land on frame 27", hits=(.87,))
def _(r, i):
    d = 2.0
    x = np.zeros(secs(d))
    f = (1, 1.1, .92, 1.16, .96, 1.05)[i]
    for k in range(4): add(x, _flap(r, .6, .10), .06 + .118 * k, .35 + .08 * k)                               # her bottom gets ready
    add(x, lp(say(r, [(0, "e"), (.44, "e")], [(0, 210 * f), (.44, 300 * f)], [(0, 0), (.4, .7), (.44, 0)], .45, 1.0, .1, trill=.6, trill_hz=19), 2100), .08, .45)
    add(x, whoosh(r, .34, 160, 900, .8, 1.2, -.9), .56, 1.6)
    add(x, thunder(r, 1.05, f, 1.6), .87, 1.5); add(x, quake(r, .8, 1.1 * f), .87, .9); add(x, arc(r, .22, 75 * f, 1500), .875, .9)
    if i % 2 == 0: add(x, meow(r, .42, 250 * f, "iai", .3), 1.36, .85)                                         # mrr?
    else:
        for k in range(3): add(x, rubber(r, 170 * f, .12, .05, .05), 1.20 + .11 * k, .55)                      # pat, pat, pat
        add(x, meow(r, .30, 280 * f, "aei"), 1.58, .7)
    return x


@fx("storm_chatter", S, "Storm grid: the cat on the car has seen it too. Ek-ek-ek-ek.", 5, -28, 1, 4000, 5, real=((.4, 1.2), (500, 2500), (0, .8), (.02, 1.0), "a cat at a window with birds behind it"), note="Now and then, with LaserCat_Aim")
def _(r, i):
    x = np.zeros(secs(1.0))
    f = (440, 500, 400, 470, 530)[i]
    add(x, click(r, 1100), 0, .30)                                  # the ants press the button
    for k in range((6, 8, 5, 7, 6)[i]): add(x, lp(say(r, [(0, "e"), (.045, "e")], [(0, f * r.uniform(1.1, 1.3)), (.045, f)], [(0, 0), (.008, 1), (.036, .08), (.056, 0)], .06, 1.55, .25), 3600, 2), .08 + (.085, .07, .10, .08, .09)[i] * k, r.uniform(.7, 1))
    return x * env([(0, 1), (.62, 1), (.72, 0), (1.0, 0)], 1.0) if i != 1 else x


@fx("storm_start", S, "Storm grid: a small cloud that was having a quiet day.", 2, -18, 1, 0, 0, prio="high", real=((1.5, 3), (80, 1100), (.3, 1.4), (.1, 2.7), "a kitten that is suddenly weather"), note="On frame 1 of Storm_Appear. She is big on frame 19", hits=(.6,))
def _(r, i):
    x = np.zeros(secs(2.4))
    f = (1, 1.1)[i]
    add(x, meow(r, .26, 560 * f, "ieu"), .03, .5)                  # mew
    add(x, whoosh(r, .5, 200, 1100, .85, 1.2, -.9), .16, 1.3)
    add(x, thunder(r, 1.6, .9 * f, 1.4), .60, 1.6); add(x, quake(r, 1.0, .95 * f), .60, 1.0)
    add(x, meow(r, .75, 190 * f, "iau", .4), .95, 1.3)             # MEOW
    return x


@fx("storm_end", S, "Storm grid: she has rained herself empty.", 2, -22, 1, 0, 0, real=((1.0, 2.2), (150, 1900), (0, 1.1), (.05, 1.9), "a wrung-out cloud"), note="On frame 1 of Storm_Vanish")
def _(r, i):
    x = np.zeros(secs(1.8))
    f = (1, 1.1)[i]
    add(x, lp(foam(r, secs(.9), 260, .5, -.5), 2600) * env([(0, .6), (.3, 1), (.9, 0)], .9), 0, .7)
    add(x, meow(r, .75, 330 * f, "iau", .2) * env([(0, 1), (.75, .4)], .75), .12, .9)
    for k in range(4): add(x, plop(r, (560, 640, 500, 720)[k] * f, .08, 1.8), .92 + (0, .14, .33, .60)[k], .6 * .8 ** k)
    return x
