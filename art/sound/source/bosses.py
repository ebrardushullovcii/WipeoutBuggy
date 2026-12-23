"""Party Wave the surf van and Tiny the board giant. Both are huge, so their sounds are low and slow and leave the top free."""
from effects import *
from effects import _thunk, _pop, _flap, _caw, CHEER
from weapons import rubber, tuba, whistle
from enemies import cloth

VAN, TINY = "Boss: surf van", "Boss: board giant"


def horns(notes, dur, r, bend=0.0, v=1.0):
    """The van's two big trumpets: an old bus horn that is slightly out of tune with itself."""
    t = tline(dur)
    e = env([(0, 0), (.02, 1), (dur - .06, .9), (dur, 0)], dur)
    x = np.zeros(len(t))
    for k, m in enumerate(notes):
        f = float(hz(m)) * (1 + .004 * (k - 1)) * 2 ** (bend * np.clip(t / dur, 0, 1) ** 2 / 12) * (1 - .05 * np.exp(-t / .025))
        ph = phase(f)
        x += sum(np.sin(j * ph + j * k) / j ** .72 for j in range(1, 14))
    x = np.tanh(x * .5)
    return lp(peak_eq(peak_eq(x, 560, 6, 1.5), 1500, 4, 1.8), 3600) * e * v


def diesel(r, d, hz_=11.0, load=.5):
    """A big lazy engine: every ignition is a thud in a long pipe."""
    n = secs(d)
    f = np.broadcast_to(np.asarray(hz_, float), (n,)) * (1 + .02 * wobble(r, n, 3))
    p = phase(f) / TAU
    hit = np.diff(np.floor(p), prepend=0) > 0
    x = np.zeros(n)
    pipe = modes([62, 124, 188, 260], [.10, .07, .05, .04], [1, .7, .5, .3], .16, .003)
    x += signal.fftconvolve(hit * r.uniform(.75, 1.1, n), pipe)[:n]
    puff = signal.fftconvolve(hit * 1.0, np.exp(-tline(.06) / .016))[:n]
    return x + load * lp(white(r, n), 700) * puff * .5


def giant(r, vowels, pitch, amp, dur, breath=.18, rough=.02, trill=.0, thz=24):
    """Tiny's voice: a huge head, a slow and slightly sad baritone."""
    x = say(r, vowels, pitch, amp, dur, .74, breath, rough, trill=trill, trill_hz=thz, open_q=.66)
    return lp(x + .5 * lp(x, 260), 3200, 1)


def plank(r, f=150, dur=.5, v=1.0):
    """A surfboard as tall as a house: a big hollow door."""
    x = modes(f * np.array([1, 1.62, 2.41, 3.3, 4.6]), [.22, .16, .10, .07, .04], [1, .8, .5, .3, .15], dur, .0016)
    return (x + .4 * lp(white(r, len(x)), 1200) * np.exp(-tline(dur) / .010)) * v


def quake(r, d=.9, f=1.0):
    t = tline(d)
    x = 1.5 * np.sin(phase(f * (47 + 75 * np.exp(-t / .04)))) * np.exp(-t / .15) + 1.5 * lp(white(r, len(t)), 520) * ad(d, .004, .22)
    return x + .7 * modes(f * np.array([112, 171, 246]), [.24, .17, .11], [1, .8, .5], d, .003)       # also there on small speakers


# ================================================================ surf van

@fx("van_entrance", VAN, "Party Wave jumps off a ramp, lands and honks.", 1, -14, 1, 0, 0, prio="high",
    real=((2.4, 3.6), (90, 1000), (.35, 1.9), (.2, 2.6), "a bus landing and its horn"),
    note="On frame 1 of Entrance, it lands on frame 13. Start music_battle_5_boss on the next bar", hits=(.4,))
def _(r, i):
    d = 3.0
    x = np.zeros(secs(d))
    add(x, diesel(r, .5, glide([(0, 14), (.4, 34)], .5), 1) * env([(0, .3), (.4, 1), (.5, .4)], .5) + .25 * bp(pink(r, secs(.5)), 150, 900) * env([(0, .4), (.4, 1), (.5, 0)], .5), 0, .5)
    b = .4
    add(x, quake(r, 1.0), b, 1.1)
    add(x, metal(r, 130, 1500, 16, .30, .9, .002), b, .55)
    for k, at in enumerate((.70, .95, 1.17)):                      # springs
        add(x, boing(r, 82, .5, 8, .4), at - .1, .55 * .6 ** k)
        add(x, metal(r, 300, 1700, 7, .08, .2, .001), at, .30 * .6 ** k)
    ir = room(rng("coast"), .9, 2600)
    h = np.zeros(secs(d))
    add(h, horns((52, 59, 64), .20, r), 1.30)
    add(h, horns((52, 59, 64), .20, r), 1.56)
    add(h, horns((55, 62, 67), .85, r, -.6), 1.82)
    return x + .62 * verb(h, ir, .25)[:len(x)]


@fx("van_horn", VAN, "The van honks now and then, about every 8 s.", 3, -21, 1, 4000, 0,
    real=((.5, 1.4), (250, 1300), (0, 1.0), (.05, 1.3), "an old bus horn"))
def _(r, i):
    d = 1.15
    x = np.zeros(secs(d))
    for at, l, n in (((0, .16, (52, 59, 64)), (.21, .16, (52, 59, 64)), (.42, .5, (55, 62, 67))), ((0, .6, (52, 57, 64)),),
                     ((0, .13, (57, 64, 69)), (.17, .13, (55, 62, 67)), (.34, .13, (52, 59, 64)), (.51, .4, (47, 54, 59))))[i]:
        add(x, horns(n, l, r), at)
    return verb(x, room(rng("coast"), .9, 2600), .18)[:secs(1.35)]


@fx("van_drive_loop", VAN, "The van drives. In 3D on the van.", 1, -26, 1, loop=True, prio="high", note="Pitch 0.85 when it stands still, 1.0 at 11 m/s, 1.35 when it rams")
def _(r, i):
    d = 24 / 30 * 5
    n = secs(d)
    x = np.zeros(n)
    beats = 48                                                     # ignitions per loop
    for k in range(beats):
        pipe = modes(np.array([62, 124, 188, 260]) * (1, .94, 1.03, .97)[k % 4], [.10, .07, .05, .04], [1, .7, .5, .3], .18, .003)
        pipe = hp(pipe, 55)
        add_wrapped(x, pipe, k * d / beats + r.uniform(0, .004), r.uniform(.8, 1.05))
        add_wrapped(x, lp(white(r, secs(.08)), 650) * np.exp(-tline(.08) / .018), k * d / beats, .8)
    for k in range(11):                                            # roof junk
        add_wrapped(x, metal(r, 380, 1600, 5, .06, .12, .001), k * d / 11 + r.uniform(0, .15), r.uniform(.03, .10))
    return x


@fx("van_doors_open", VAN, "The van kneels, the hatches lift and the ramps drop: surfers are coming.", 1, -18, 1, 0, 0, prio="high",
    real=((.9, 1.7), (120, 1600), (0, 1.0), (.03, 1.2), "bus doors: a hiss and two steel ramps"), note="On frame 1 of Doors_Open, the ramps hit the ground on frame 23", hits=(.73,))
def _(r, i):
    d = 1.4
    x = np.zeros(secs(d))
    air = bp(pink(r, secs(.45), -.3), 500, 3200) * env([(0, .3), (.03, 1), (.3, .35), (.45, 0)], .45)
    add(x, air, 0, .55)
    f = glide([(0, 130), (.5, 230)], .5) * (1 + .02 * np.sin(TAU * 23 * tline(.5)))
    add(x, np.tanh(2 * np.sin(phase(f))) * env([(0, 0), (.1, 1), (.4, 1), (.5, 0)], .5), .18, .14)
    add(x, _thunk(r, .5, .85), .73, 1.2)
    add(x, metal(r, 170, 1900, 14, .22, .6, .0012), .73, .6)
    add(x, metal(r, 190, 1900, 10, .14, .4, .0012), .86, .35)
    return x


@fx("van_drop", VAN, "A surfer jumps off the ramp.", 5, -26, 2, 110, 8,
    real=((.25, .9), (250, 2000), (0, .6), (.03, .7), "a springboard and a cheer"), note="For each surfer that leaves")
def _(r, i):
    d = .6
    x = np.zeros(secs(d))
    add(x, plank(r, 230 * (1 + .06 * i), .25), 0, .6)
    add(x, boing(r, 170 * (1 + .05 * i), .3, 21, .25), 0, .35)
    v, p, a, l = CHEER[i]
    add(x, lp(say(r, v, p, a, l, 1.35, .12), 5500, 1), .06, .5)
    return x


@fx("van_doors_close", VAN, "The ramps and hatches slam shut.", 1, -20, 1, 0, 0,
    real=((.6, 1.4), (100, 1500), (.2, .9), (.03, .8), "steel ramps and bus doors"), note="On frame 1 of Doors_Close")
def _(r, i):
    d = 1.15
    x = np.zeros(secs(d))
    add(x, np.tanh(2 * np.sin(phase(glide([(0, 230), (.5, 140)], .5)))) * env([(0, .4), (.1, 1), (.5, 0)], .5), 0, .13)
    for at, v in ((.50, .7), (.70, 1)):
        add(x, _thunk(r, .4, 1.0), at, v)
        add(x, metal(r, 200, 1800, 10, .14, .35, .001), at, .45 * v)
    add(x, bp(pink(r, secs(.3), -.3), 500, 3000) * np.exp(-tline(.3) / .08), .74, .35)
    return x


@fx("van_ram", VAN, "The van is about to ram you: engine up, hand to a fist, then it shoots forward.", 2, -15, 1, 0, 0, prio="high",
    real=((1.8, 2.8), (80, 1100), (.6, 1.6), (.1, 1.4), "an engine revving behind a brake"), note="On frame 1 of Ram, it strikes on frame 38. The rising part is the warning to dodge", hits=(1.27,))
def _(r, i):
    d = 2.2
    n = secs(d)
    x = np.zeros(n)
    rev = diesel(r, 1.27, glide([(0, 13), (.35, 22), (.5, 17), (1.13, 44), (1.27, 48)], 1.27), 1) * env([(0, .3), (.3, .8), (.5, .5), (1.2, 1), (1.27, .8)], 1.27)
    add(x, rev, 0, .75)
    t = tline(1.27)
    add(x, bp(pink(r, len(t)), 120, 700) * env([(0, .3), (1.2, 1), (1.27, 0)], 1.27), 0, .15)
    whine = np.sin(phase(glide([(0, 190), (1.27, 640)], 1.27) * (1 + .012 * np.sin(TAU * 17 * t))))
    add(x, (whine + .4 * np.sign(whine) * np.abs(whine) ** .5) * env([(0, 0), (.4, .3), (1.2, 1), (1.27, 0)], 1.27), 0, .20)
    for at in (.50, .72, .94, 1.10):                               # beep beep beep beep
        add(x, horns(((64, 71), (62, 69))[i], .09, r), at, .40)
    b = 1.27
    add(x, quake(r, .8, 1.15), b, 1.0)
    add(x, metal(r, 160, 1500, 14, .22, .7, .0016), b, .6)
    add(x, whoosh(r, .7, 180, 1000, .12, 1.1, -.9), b - .06, 1.6)
    return x


@fx("van_ram_hit", VAN, "The ram hits the buggy.", 2, -16, 1, 500, 5, prio="high",
    real=((.5, 1.4), (70, 1000), (0, .05), (.06, .8), "a bumper car, much bigger"))
def _(r, i):
    d = 1.1
    x = np.zeros(secs(d))
    add(x, quake(r, .8, 1.3), 0, 1.1)
    add(x, metal(r, 190 * (1, 1.15)[i], 2000, 18, .28, .8, .001), 0, .8)
    add(x, boing(r, 140, .7, 10, .35), .04, .35)
    for k in range(5):
        add(x, metal(r, 900, 2800, 4, .05, .1), .12 + r.exponential(.14), .18)
    return x


@fx("van_hit", VAN, "A shot hits the van's armor.", 7, -26, 3, 90, 7, often=True,
    real=((.1, .5), (180, 1300), (0, .03), (.02, .35), "a thick steel plate"))
def _(r, i):
    f = 210 * 2 ** ((i * 3 % 7) / 11)
    x = modes(f * np.array([1, 1.51, 2.27, 3.1, 4.2]), [.13, .11, .08, .06, .04], [1, .8, .6, .4, .25], .34, .0010)
    return x + .5 * lp(white(r, len(x)), 1700) * np.exp(-tline(.34) / .006)


@fx("van_hit_weak", VAN, "A shot hits a weak spot: the engine or the open cabin. It should feel good.", 5, -23, 3, 90, 6, often=True,
    real=((.15, .6), (250, 1700), (0, .05), (.03, .45), "a hollow engine and a squirt"))
def _(r, i):
    d = .46
    f = 330 * 2 ** ((i * 2 % 5) / 10)
    x = 1.0 * modes([f, f * 1.5, f * 2.02], [.16, .10, .06], [1, .5, .4], d, .0012)
    t = tline(d)
    x += .9 * np.sin(phase(95 + 110 * np.exp(-t / .016))) * np.exp(-t / .05)
    add(x, _pop(r, .9), 0, .4)
    add(x, squeak(r, [(0, f * 1.6), (.05, f * 2.1), (.12, f * 1.3)], .12, .3, 1100), .06, .28)
    return x


@fx("van_breakdown", VAN, "The van is beaten: the ram drops, the wheels splay, everything falls off.", 1, -13, 1, 0, 0, prio="high",
    real=((4, 6), (90, 1100), (.7, 1.6), (.1, 4), "an old bus falling apart"), note="On frame 1 of Breakdown, the body drops on frame 31", hits=(1.0,))
def _(r, i):
    d = 5.2
    x = np.zeros(secs(d))
    add(x, diesel(r, 1.0, glide([(0, 26), (.5, 12), (1.0, 5)], 1.0), 1), 0, .8)
    add(x, _thunk(r, .5, 1.0), .80, .8)
    add(x, metal(r, 200, 1700, 10, .2, .5, .001), .80, .5)
    b = 1.0
    add(x, quake(r, 1.2, .95), b, 1.35)
    add(x, metal(r, 140, 1900, 22, .40, 1.2, .0014), b, .75)
    for at, f in ((1.27, 150), (1.40, 190), (1.55, 130)):           # ramps and boards
        add(x, plank(r, f, .4), at, .7)
    for k in range(14):
        at = 1.1 + r.exponential(.55)
        lo = r.choice([300, 520, 900])
        add(x, metal(r, lo, lo * 4, 6, .10, .25), at, r.uniform(.12, .35) * np.exp(-(at - 1) / 2))
    h = np.zeros(secs(1.5))                                        # the horn dies
    add(h, horns((52, 59, 64), 1.35, r, -9) * env([(0, 1), (.8, .8), (1.35, .2)], 1.35), 0)
    add(x, h, 1.95, .50)
    st = svf(foam(r, secs(1.8), 120, .6, -.4), 1900, 1.2)[1] * env([(0, 0), (.2, 1), (1.4, .4), (1.8, 0)], 1.8)
    add(x, st, 2.6, .30)
    add(x, boing(r, 110, 1.0, 7, .4), 3.45, .55)                   # one last spring
    add(x, metal(r, 520, 2100, 6, .16, .4), 4.35, .30)
    add(x, squeak(r, [(0, 460), (.12, 540), (.4, 250)], .40, .25, 1100), 4.60, .50)
    return x


# ================================================================ board giant

@fx("tiny_entrance", TINY, "Tiny plants his board, roars and shakes his fist.", 1, -13.5, 1, 0, 0, prio="high",
    real=((2.8, 4), (80, 900), (.5, 1.6), (.3, 3), "a bear, but proud of himself"), note="On frame 1 of Entrance, the board lands on frame 19. Start music_battle_5_boss on the next bar", hits=(.6,))
def _(r, i):
    d = 3.4
    x = np.zeros(secs(d))
    add(x, giant(r, [(0, "m"), (.5, "@")], [(0, 74), (.4, 96), (.5, 88)], [(0, .3), (.3, .8), (.5, 0)], .5), 0, .45)
    add(x, quake(r, 1.1), .60, 1.3)
    add(x, plank(r, 118, .7), .60, 1.1)
    roar = giant(r, [(0, "r"), (.2, "a"), (.9, "a"), (1.35, "o")], [(0, 78), (.25, 138), (.8, 126), (1.35, 82)], [(0, 0), (.12, .8), (.3, 1), (1.0, .9), (1.35, 0)], 1.35, .35, .035, .45, 27)
    y = np.zeros(secs(d))
    add(y, roar, 1.0, 1.7)
    y = verb(y, room(rng("coast"), 1.2, 2200), .28)[:len(x)]
    for k in range(4):                                             # the seagull on his head complains
        add(x, _caw(r, 900 - 40 * k, .16, .2), 2.35 + .19 * k, .10)
    return x + y


@fx("tiny_step", TINY, "Tiny's flip-flops.", 6, -19.5, 2, 300, 5, prio="high",
    real=((.4, 1.1), (45, 500), (0, .06), (.05, .7), "an elephant in flip-flops: a thud, then a slap"), note="Every 0.8 s, on frames 1 and 25 of Walk. Shake the camera a little when he is closer than 25 m")
def _(r, i):
    d = .75
    x = quake(r, d, (1, 1.14, .92, 1.24, .97, 1.07)[i])
    f = (1, .8, 1.2, .9, 1.35, 1.1)[i]
    add(x, bp(white(r, secs(.12)), 300 * f, 1400 * f, 1) * np.exp(-tline(.12) / .014), .11 + .012 * i, 1.5)       # flop
    return x


@fx("tiny_block", TINY, "A shot hits the NOPE board: no damage worth mentioning.", 7, -24, 3, 90, 7, often=True,
    real=((.12, .6), (120, 900), (0, .03), (.03, .45), "a big hollow door"))
def _(r, i):
    return plank(r, 150 * 2 ** ((i * 3 % 7) / 8), .42) + .10 * boing(r, 240 + 20 * i, .42, 20, .15)


@fx("tiny_hurt", TINY, "A shot hits his sunburn: 'ow!'. About 1 hit in 5, tiny_hit for the others.", 6, -20, 1, 500, 5,
    real=((.25, .9), (150, 1100), (0, .4), (.05, .7), "a big man with a sunburn"))
def _(r, i):
    v = ("au", "ou", "ae", "uo", "ai", "ea")[i]
    d = (.45, .38, .5, .55, .42, .36)[i]
    f = (118, 132, 108, 124, 140, 112)[i]
    return giant(r, [(0, v[0]), (d * .4, v[0]), (d, v[1])], [(0, f), (.09, f * 1.45), (d, f * .8)], [(0, 0), (.02, 1), (d * .6, .8), (d, 0)], d, .2, .02)


@fx("tiny_hit", TINY, "A shot hits Tiny himself.", 6, -24, 3, 90, 7, often=True,
    real=((.15, .6), (80, 900), (0, .05), (.04, .45), "a slap on a big belly"))
def _(r, i):
    d = .42
    x = rubber(r, 96 * 2 ** ((i * 5 % 6) / 7), d, .1, (.16, .10, .22, .13, .19, .11)[i], .4)
    q = (1, 1.4, .8, 1.2, .9, 1.6)[i]
    return x + 1.6 * bp(white(r, len(x)), 280 * q, 1300 * q, 1) * np.exp(-tline(d) / .010)


@fx("tiny_smash", TINY, "The board goes overhead, then comes down up to 14 m in front of him.", 2, -13.5, 1, 0, 0, prio="high",
    real=((2.4, 3.6), (60, 900), (.4, 1.75), (.1, 2.4), "a slow groan, then a barn door falling"), note="On frame 1 of Smash, the hit is on frame 47. The groan and the rising wind are the warning", hits=(1.57,))
def _(r, i):
    d = 3.0
    x = np.zeros(secs(d))
    f = (76, 88)[i]
    add(x, cloth(r, 1.4, 260) * env([(0, .4), (1.4, 1)], 1.4), 0, .22)
    add(x, giant(r, [(0, "m"), (.4, "o"), (1.25, "a"), (1.45, "a")], [(0, f), (.9, f * 1.35), (1.45, f * 2.0)], [(0, .2), (.3, .6), (1.3, 1), (1.45, 0)], 1.45, .25, .02, .2, 22), .03, .9)
    add(x, whoosh(r, .62, (110, 170)[i], (1100, 1500)[i], .82, 1.1, -.9), 1.02, 2.6)
    rise = np.sin(phase(glide([(0, 110), (1.35, 330)], 1.35))) * env([(0, 0), (1.2, 1), (1.35, 0)], 1.35, 1.6)
    add(x, rise, .1, .28)
    b = 1.57
    add(x, quake(r, 1.4, (.92, 1.12)[i]), b, 1.8)
    add(x, plank(r, (104, 128)[i], .8), b, 1.5)
    add(x, bp(white(r, secs(.3)), 200, 1600, 1) * np.exp(-tline(.3) / .03), b, 1.2)
    add(x, plank(r, 118, .5), b + .27, .5)                         # it bounces once
    for k in range(18):
        at = b + .1 + r.exponential(.28)
        add(x, lp(white(r, secs(.05)), r.uniform(500, 1500)) * np.exp(-tline(.05) / .008), at, r.uniform(.15, .45) * np.exp(-(at - b) / .6))
    return x


@fx("tiny_stunned_loop", TINY, "Tiny sees stars: his front and back are open.", 1, -24, 1, loop=True, prio="high", note="With Stunned. Two loops of the clip")
def _(r, i):
    d = 4.0
    x = np.zeros(secs(d))
    for k in range(16):                                            # little stars go round his head
        m = (76, 79, 83, 81)[k % 4] + (0, 0, 2, 0)[k // 4]
        add_wrapped(x, vibes(m, .9, .7), k * .25, .30 + .14 * np.sin(TAU * k / 8))
    for k, (f, v) in enumerate(((96, "uo"), (84, "om"), (104, "ue"))):
        y = giant(r, [(0, v[0]), (.8, v[1])], [(0, f), (.3, f * 1.22), (.8, f * .82)], [(0, 0), (.2, 1), (.6, .7), (.8, 0)], .8, .2, .012)
        add_wrapped(x, y, .2 + 1.33 * k, .55)
    return x


@fx("tiny_wipeout", TINY, "Tiny slips, surfs his own board and belly-flops. The gull lands on him.", 1, -12.5, 1, 0, 0, prio="high",
    real=((4, 6), (60, 1000), (1.3, 1.8), (.2, 3.5), "a giant falling into a pool"), note="On frame 1 of Wipeout, the belly flop is on frame 46", hits=(1.53,))
def _(r, i):
    d = 5.3
    x = np.zeros(secs(d))
    add(x, cloth(r, .4, 420) * env([(0, .5), (.4, 0)], .4), 0, .25)
    add(x, squeak(r, [(0, 380), (.1, 760), (.24, 520)], .24, .2, 900), .16, .6)             # the slip
    add(x, giant(r, [(0, "w"), (.12, "o"), (.5, "a"), (1.2, "u")], [(0, 105), (.2, 175), (.45, 140), (.75, 190), (1.25, 100)], [(0, .3), (.1, 1), (1.1, .9), (1.25, 0)], 1.25, .22, .02, .35, 8), .08, 1.0)
    add(x, bp(foam(r, secs(1.0), 160), 300, 2200) * env([(0, 0), (.2, 1), (.8, .7), (1, 0)], 1), .45, .55)       # the board slides away
    b = 1.53
    add(x, quake(r, 1.6, .85), b, 2.2)
    add(x, bp(white(r, secs(.4)), 180, 1700, 1) * np.exp(-tline(.4) / .04), b, 1.9)
    add(x, splash(r, 5, 1.8, .75, .8, 1.1), b + .02, .85)
    add(x, quake(r, .8, 1.05), 1.93, .7)                           # his feet come down
    add(x, plank(r, 150, .6), 1.62, .6)                            # his board, far off
    for k in range(3):
        add(x, rubber(r, 74, .35, .05, .2, .35), b + .12 + .13 * k, .5 * .6 ** k)
    add(x, giant(r, [(0, "u"), (.7, "m")], [(0, 92), (.7, 70)], [(0, 0), (.1, .8), (.7, 0)], .7), 2.45, .45)
    for k in range(5):
        add(x, _flap(r, 1.2, .11), 2.66 + .10 * k, .32)
    add(x, _caw(r, 880, .30, .2), 3.35, .36)                       # mine!
    add(x, _caw(r, 940, .16, .2), 3.72, .28)
    for k in range(6):
        add(x, plop(r, r.uniform(200, 420), .14, 1.7), 3.6 + .2 * k + r.uniform(0, .08), .34 * .85 ** k)
    return x
