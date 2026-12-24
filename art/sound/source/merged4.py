"""The two merged towers with Max Volume in them. With Gurgle he whispers, with Kicker he never gets to finish a sentence.
Times come from moves.json in art/merged-towers and from art/speaker-tower/sounds.md. Every file starts on frame 1 of its clip."""
from effects import *
from effects import _thunk, _flap
from band import marimba
from bosses import quake
from king import big_water
from maxvolume import cone, max_says, pitch_
from newcomers import small
from racing import creak, people
from towers2 import SHOUTS, coach, lord
from weapons import rubber
from weapons2 import gurgle

FLOW, COACHES = "Go With the Flow", "Good Coach, Bad Coach"


def tok(r, k=0, f=1.0, v=1.0):
    """A bamboo pipe is full, tips over and knocks on wood. Then it empties itself."""
    q = (430, 510, 610)[k % 3] * f
    x = np.zeros(secs(.55))
    add(x, modes([q, q * 2.72, q * 5.1], [.11, .05, .02], [1, .45, .15], .4, .0007), 0, 1.0)
    add(x, bp(white(r, secs(.03)), q, q * 4, 1) * np.exp(-tline(.03) / .004), 0, .5)
    for j in range(3): add(x, plop(r, r.uniform(520, 820) * f, .07, 1.6), .10 + .08 * j + r.uniform(0, .02), .16 - .03 * j)
    return x * v


def bowl(m, d, v=1.0):
    """A singing bowl. Two notes so close together that they breathe."""
    f = float(hz(m))
    x = modes([f, f * 1.004, f * 2.71, f * 2.722, f * 5.1], np.array([1.9, 1.9, .9, .9, .3]) * min(1, d / 2), [1, .8, .30, .25, .07], d, .003)
    return x * env([(0, 1), (d * .8, .8), (d, 0)], d) * v


def whisper(r, d, vowels="aoa", f=104, h=(1.0, 1.1, .9), first="m", v=1.0):
    """Max Volume, as quietly as a loudspeaker can."""
    n = len(vowels)
    x = say(r, [(0, first)] + [(d * (.15 + .85 * k / max(n - 1, 1)), c) for k, c in enumerate(vowels)], [(d * k / (len(h) - 1), f * q) for k, q in enumerate(h)],
            [(0, 0), (d * .18, 1), (d * .75, .8), (d, 0)], d, .94, 1.5, .01, open_q=.82)
    return bp(x, 240, 3400) * v


def murmur(r, n, f=104, seed=0, up=.15):
    """The same without the breath: n soft syllables."""
    s, end = pitch_(r, n, 172, seed, up)
    x = np.zeros(secs(end + .1))
    for k, (at, l, a, b, h, v) in enumerate(s): add(x, whisper(r, l * 1.15, a + b, f, (h, h * 1.05, h * .92), "mwyr"[k % 4]), at, v)
    return x


def hush(r, d, v=1.0):
    return svf(white(r, secs(d)), glide([(0, 1500), (d * .4, 2100), (d, 1700)], d), 1.5)[1] * env([(0, 0), (d * .25, 1), (d * .7, .7), (d, 0)], d) * v


def both(r, x, at, she, he, vs=1.0, vh=1.0):
    add(x, she, at, vs); add(x, he, at + .015, vh)


# ================================================================ Go With the Flow: Max Volume and Gurgle

@fx("flow_attack", FLOW, "Shhh. Gurgle sighs, and a calm whirlpool opens. Nobody has ever been attacked so gently.", 2, -20, 1, 0, 3, prio="high",
    real=((3.9, 5.0), (180, 1500), (.5, 2.4), (.1, 4.0), "a wellness hotel pulling the plug"), hits=(1.06,),
    note="On frame 1 of Flow, the whole 4.4 s in one file. The whirlpool opens at 0.65 s, the bamboo knocks at 1.06, 1.51 and 1.96 s, thumbs up at 3.40 s. whirlpool_loop goes on with the water")
def _(r, i):
    d = 4.5
    x = np.zeros(secs(d))
    f = (1, 1.09)[i]
    add(x, hush(r, .56), .02, .22); add(x, _flap(r, .8, .08), .0, .10)      # a finger on his lips
    add(x, lord(r, [(0, "a"), (.7, "a"), (1.7, "o")], [(0, 205 * f), (.25, 235 * f), (1.7, 118 * f)], 1.8, [(0, 0), (.25, 1), (.9, .6), (1.8, 0)]), .50, .62)                      # one long sigh
    add(x, whisper(r, 1.5, "aao", 112 * f, (1.25, 1.1, .8)), .62, .30)
    add(x, bowl((50, 52)[i], 3.4), .65, .55); add(x, bowl((57, 59)[i], 3.0), .67, .25)
    add(x, plop(r, 190 * f, .3, 2.0), .65, .5)
    e = env([(0, 0), (.5, 1), (1.8, .7), (3.5, 0)], 3.5); add(x, big_water(r, 3.5, e, 230, 950, 90), .65, .55)
    add(x, gurgle(r, 2.6, 210 * f, 330 * f, 5), 1.0, .20)
    for k, at in enumerate((1.06, 1.51, 1.96)): add(x, tok(r, k, f), at, (1.25, .95, .95)[k])
    for k, m in enumerate((74, 78)): add(x, marimba(m + 2 * i, .6), 3.40 + .11 * k, .28)      # thumbs up
    add(x, murmur(r, 3, 108 * f, i + 2), 3.44, .35)
    return x * env([(0, 1), (4.1, 1), (d, 0)], d)


@fx("flow_caught", FLOW, "A surfer sits down in his ring, closes his eyes and gives up all his plans. Aaah.", 6, -26, 3, 200, 6, often=True,
    real=((.7, 1.7), (250, 1700), (.02, 1.2), (.03, 1.5), "somebody getting into a hot bath"), note="With Surfer_Drift, once when the whirlpool opens and now and then for one who only stands there and relaxes")
def _(r, i):
    x = np.zeros(secs(1.5))
    f = 2 ** ((i * 5 % 6) / 6 - .42)
    add(x, rubber(r, 180 * f, .2, .2, .08, .3), 0, .7); add(x, squeak(r, [(0, 300 * f), (.14, 390 * f)], .15, .25, 1000), .02, .16)      # the ring
    w, h, l = (("ao", (1.5, 1.25, .8), .9), ("uoa", (1.0, 1.55, .85), .8), ("mam", (1.15, 1.45, .9), .75), ("oao", (1.6, 1.3, .75), 1.0), ("eao", (1.3, 1.6, .8), .85), ("mmm", (1.1, 1.35, .95), .7))[i]
    add(x, small(r, [(0, l, w, h, 1)], 255 * f, 1.25, 0, 2600), .20, .9)
    add(x, bubbles(r, .9, 200, .0014, .005) * env([(0, 0), (.2, 1), (.9, 0)], .9), .25, .5)
    for k in range(2 + i % 2): add(x, plop(r, r.uniform(330, 560) * f, .09, 1.6), .5 + .22 * k, .25)
    return x


@fx("flow_knocked", FLOW, "Go With the Flow is knocked out. So relaxed that nothing works any more.", 1, -17, 1, 0, 0, prio="high",
    real=((4.2, 5.4), (150, 1500), (0, 2.6), (.1, 5.0), "a yoga teacher going out like a candle"), note="On frame 1 of KnockedOut, 5.0 s", hits=(0,))
def _(r, i):
    d = 5.0
    x = np.zeros(secs(d))
    add(x, _thunk(r, .4, .85), 0, .7); add(x, modes([430, 670, 1040, 1590], [.5, .4, .3, .15], [1, .7, .5, .3], .8, .0007), 0, .7)
    add(x, lord(r, [(0, "a"), (.6, "a"), (1.7, "o"), (2.1, "u")], [(0, 260), (.2, 300), (1.2, 170), (2.1, 95)], 2.15, [(0, 0), (.08, 1), (1.2, .7), (2.15, 0)]), .22, 1.0)
    at = .45
    for k in range(6):                                              # he runs down in the middle of the relaxation exercise
        s = 1 - .10 * k
        add(x, whisper(r, .22 / s, "oaeoau"[k] + "aoaooo"[k], 150 * s, (1.1, 1.0, .85)), at, 1.0 - .08 * k); at += .27 / s + .02 * k
    e = env([(0, 0), (.3, .8), (1.6, .5), (3.2, 0)], 3.2); add(x, big_water(r, 3.2, e, 190, 800, 70), .2, .5)
    for k, t in enumerate((.70, 1.20, 1.85, 2.70)): add(x, tok(r, 2 - k % 3, .94 ** k), t, .9 - .1 * k)      # slower and slower
    for k in range(5): add(x, gurgle(r, .26, 280 * .86 ** k, 190 * .86 ** k, 15), 2.2 + .27 * k, .55 * .92 ** k)
    add(x, lord(r, [(0, "m"), (.7, "m")], [(0, 105), (.3, 125), (.7, 90)], .75, [(0, 0), (.3, 1), (.75, 0)]), 3.55, .7)                   # they snore
    add(x, whisper(r, .6, "mmm", 92, (1, 1.15, .85)), 3.75, .7)
    add(x, bowl(38, 1.0), 3.95, .35); add(x, tok(r, 0, .72), 4.35, .8)                       # and the last pipe falls off
    return x * env([(0, 1), (4.75, 1), (d, 0)], d)


@fx("flow_revives", FLOW, "Wide awake again! And very sorry about the noise.", 1, -18.5, 1, 0, 0, prio="high",
    real=((1.0, 1.8), (300, 2200), (.05, .8), (.03, 1.5), "an alarm clock in a spa"), note="On frame 1 of Revive, awake at 0.30 s. Together with tower_repair_done", hits=(.30,))
def _(r, i):
    x = np.zeros(secs(1.6))
    add(x, gurgle(r, .28, 160, 420, 16), .0, .25)
    add(x, tok(r, 2, 1.12), .30, 1.5); add(x, _thunk(r, .25, 1.3), .30, .7); add(x, plop(r, 260, .16, 2.2), .30, .9)
    add(x, lord(r, [(0, "a"), (.1, "a"), (.34, "a")], [(0, 210), (.08, 390), (.34, 300)], .36), .31, .8); add(x, max_says(r, [(0, .22, "o", "a", 1.7, 1.0)], 180), .33, .55)
    add(x, hush(r, .30), .74, .22)                                            # shhh, you two
    for k, t in enumerate((.80, .94, 1.08)): add(x, tok(r, k, 1.06), t, .7)
    add(x, bowl(62, .7), .80, .35)
    return x


@fx("flow_idle", FLOW, "Max whispers something true into the microphone. The bamboo agrees.", 5, -29, 1, 5000, 3, often=True,
    real=((1.3, 2.6), (200, 1700), (.02, 1.6), (.03, 2.2), "a meditation app next to a toilet"), hits=(.26, 1.06), note="Starts 2.0 s into Idle, now and then. The bamboo knocks at 2.26 and 3.06 s of the clip")
def _(r, i):
    x = np.zeros(secs(2.2))
    f = (1, 1.08, .94, 1.13, 1.03)[i]
    e = env([(0, 0), (.4, 1), (1.6, .8), (2.2, 0)], 2.2); add(x, big_water(r, 2.2, e, 260, 1000, 70), 0, .10); add(x, bubbles(r, 2.0, 120, .0014, .005) * e[:secs(2.0)], 0, .3)
    if i % 2: add(x, lord(r, [(0, "m"), (.5, "a"), (.9, "o")], [(0, 150 * f), (.2, 185 * f), (.9, 110 * f)], .95, [(0, 0), (.3, 1), (.95, 0)]), .34, .40); add(x, murmur(r, (4, 3)[i // 2], 104 * f, i, .1), 1.22, .55)
    else: add(x, murmur(r, (7, 5, 8)[i // 2], 104 * f, i * 2 + 1, .1), .32, .65)
    add(x, tok(r, 1), .26, 1.35); add(x, tok(r, 2), 1.06, 1.35)
    return x


# ================================================================ Good Coach, Bad Coach: Max Volume and Kicker

def comes(r, d):
    """Two chests full of air."""
    return svf(white(r, secs(d)), glide([(0, 480), (d, 1500)], d), 1.5)[1] * env([(0, .1), (d * .85, 1), (d, 0)], d)


@fx("coach_attack", COACHES, "LEFT! RIGHT! Both at the same time. The band stretches, the band lets go, and two heads learn something.", 3, -17, 1, 0, 3, prio="high",
    real=((2.6, 3.8), (350, 2300), (.5, 2.2), (.05, 2.9), "two trainers, one microphone too many"), hits=(.55, 2.0),
    note="On frame 1 of Orders, the whole 3.2 s in one file. They shout at 0.55 s, their heads meet at 2.00 s, and the pile flies back at 2.15 s. For the crash of the crowd play surfer_bonk on the road")
def _(r, i):
    d = 3.3
    x = np.zeros(secs(d))
    f = (1, 1.08, .94)[i]
    add(x, comes(r, .50), .01, .75); add(x, _flap(r, .9, .07), .0, .4)
    add(x, click(r, 1300), .52, .5); add(x, _flap(r, 1.0, .06), .55, 1.6)                                # two arms fly out
    she = coach(r, [(0, "a"), (.1, "e"), (.46, "a")], [(0, 400 * f), (.12, 610 * f), (.46, 450 * f)], .5)
    he = max_says(r, [(0, .48, "a", "i", 1.65, 1.0)], 176 * f)
    both(r, x, .55, she, he, 1.35, 1.0)
    she = coach(r, [(0, "e"), (.12, "a"), (.3, "e")], [(0, 470 * f), (.1, 640 * f), (.3, 500 * f)], .32)      # no, MINE is right
    both(r, x, 1.12, she, max_says(r, [(0, .14, "o", "a", 1.6, .9), (.16, .20, "a", "i", 1.85, 1.0)], 184 * f), 1.0, .8)
    add(x, squeak(r, [(0, 230 * f), (1.0, 760 * f)], 1.0, .12, 1100) * env([(0, .2), (.5, 1), (.95, 1), (1.0, 0)], 1.0), .97, .62)       # the band
    add(x, creak(r, .9, [(0, 26), (.9, 95)], (340, 780, 1450)), 1.02, 1.1)
    add(x, modes(np.array([380, 690, 1180]) * f, [.09, .06, .035], [1, .7, .4], .2, .0004), 2.0, 3.6); add(x, modes(np.array([470, 860, 1500]) * f, [.08, .05, .03], [1, .7, .4], .2, .0004), 2.022, 2.4)      # BONK
    add(x, _thunk(r, .3, 1.0 * f), 2.0, 1.7); add(x, rubber(r, 210 * f, .2, .2, .09, .5), 2.01, 1.2)
    add(x, whoosh(r, .5, 260, 1400, .3, 1.2, -.8), 2.15, .9)
    add(x, people(r, .9, 6, lambda q: q.uniform(0, .18)), 2.18, .28)
    she = coach(r, [(0, "o"), (.28, "u")], [(0, 420 * f), (.28, 240 * f)], .3)
    both(r, x, 2.52, she, max_says(r, [(0, .16, "u", "o", 1.0, .8), (.2, .18, "e", "i", 1.5, .9)], 172 * f), .45, .5)           # ow. Great!
    return x * env([(0, 1), (3.0, 1), (d, 0)], d)


@fx("coach_caught", COACHES, "Left? Right? Which way? A surfer turns around three times and has no idea.", 7, -25.5, 3, 180, 7, often=True,
    real=((.5, 1.4), (350, 2300), (.02, 1.0), (.03, 1.2), "a tourist between two traffic wardens"), note="With Surfer_WhichWay or when he is hit, for a few of them")
def _(r, i):
    x = np.zeros(secs(1.2))
    f = 2 ** ((i * 3 % 7) / 9 - .36)
    y = ([(0, .16, "@", (1.0, 1.45), .9), (.24, .24, "ua", (1.1, 1.9), 1)], [(0, .12, "e", (1.3, 1.5), 1), (.19, .12, "o", (.95, 1.1), 1), (.38, .12, "e", (1.35, 1.55), 1), (.57, .22, "oa", (1.0, 1.8), 1)],
         [(0, .5, "uoae", (1.0, 1.3, 1.15, 1.95), 1)], [(0, .14, "a", (1.5, 1.2), 1), (.2, .30, "wai", (1.0, 1.4, 2.0), 1)], [(.14 * k, .10, "@e@u"[k], ((1.2, 1.4), (1.0, .9), (1.3, 1.5), (1.1, 1.9))[k], 1) for k in range(4)],
         [(0, .20, "m@", (1.0, 1.5), .9), (.30, .34, "oaa", (1.2, 1.35, 2.0), 1)], [(0, .13, "i", (1.5, 1.7), .8), (.16, .13, "a", (1.1, 1.0), 1), (.34, .32, "uo", (1.0, 1.8), 1)])[i]
    add(x, small(r, y, 300 * f), .03, .95)
    for k in range(6 + i % 3): add(x, bp(crunch(r, .06, 5200), 450, 2100, 1) * np.sin(np.pi * tline(.06) / .06), .01 + .105 * k, .17 * (1, .7)[k % 2] * .8 ** k)      # feet, on the spot
    if i % 2: add(x, squeak(r, [(0, 520 * f), (.05, 720 * f)], .06, .2, 1500), .46, .22)
    return x * env([(0, 1), (1.05, 1), (1.2, 0)], 1.2)


@fx("coach_knocked", COACHES, "Good Coach, Bad Coach is knocked out. Head against head, and the kid throws in the towel.", 1, -16, 1, 0, 0, prio="high",
    real=((3.8, 5.2), (180, 2100), (0, 1.9), (.06, 4.8), "two megaphones with one battery"), hits=(0, 1.6), note="On frame 1 of KnockedOut, 5.0 s. Their heads meet at 1.60 s, the towel flies at 2.31 s")
def _(r, i):
    d = 4.7
    x = np.zeros(secs(d))
    add(x, _thunk(r, .5, .85), 0, 1.6); add(x, quake(r, .8, 1.1), 0, .7)
    add(x, coach(r, [(0, "a"), (.5, "o"), (1.2, "u")], [(0, 540), (.35, 430), (1.2, 150)], 1.25, [(0, 0), (.03, 1), (.8, .7), (1.25, 0)]), .16, .85)            # your fault
    at, k = .28, 0
    while at < 1.4:
        s = 1 - .42 * at / 1.4
        add(x, max_says(r, [(0, .13 / s, "aoeu"[k % 4], "oaou"[k % 4], 1.35 * s, 1.0)], 180), at, .7); at += .15 / s + .02; k += 1
    add(x, modes([350, 640, 1090], [.12, .08, .05], [1, .7, .4], .25, .0005), 1.60, 3.0); add(x, modes([440, 800, 1390], [.10, .06, .04], [1, .7, .4], .25, .0005), 1.625, 2.2); add(x, _thunk(r, .5, .75), 1.60, 1.8)
    t = tline(.45); add(x, np.sin(phase(glide([(0, 1350), (.2, 1150), (.45, 1250)], .45))) * env([(0, 0), (.08, 1), (.45, 0)], .45), 1.72, .07)      # feedback
    for k in range(5): add(x, marimba((79, 83, 81, 86, 84)[k], .3), 1.80 + .095 * k, .30 - .03 * k)      # and stars
    add(x, _flap(r, .9, .09), 2.31, 1.2); add(x, whoosh(r, .5, 380, 1300, .4, 1.3, -.8), 2.33, .6)
    for k in range(3): add(x, _flap(r, .8 - .06 * k, .08), 2.50 + .13 * k, .8 - .1 * k)            # the towel turns in the air
    add(x, bp(crunch(r, .14, 3800), 300, 1500, 1) * np.exp(-tline(.14) / .05), 2.98, .16)
    add(x, lp(say(r, [(0, "o"), (.2, "o"), (.42, "u")], [(0, 640), (.1, 760), (.42, 480)], [(0, 0), (.03, 1), (.42, 0)], .42, 1.7, .15), 2200), 3.05, .55)      # the kid
    add(x, coach(r, [(0, "m"), (.35, "u")], [(0, 260), (.35, 170)], .4), 3.55, .30); add(x, max_says(r, [(0, .5, "u", "o", .55, 1.0)], 172), 3.90, .42)      # still arguing
    return x * env([(0, 1), (4.4, 1), (d, 0)], d)


@fx("coach_revives", COACHES, "AGAIN! says she. AGAIN! says he. For the first time they agree.", 1, -17.5, 1, 0, 0, prio="high",
    real=((.9, 1.7), (450, 2400), (.1, .9), (.03, 1.4), "the first second after half-time"), hits=(.34,), note="On frame 1 of Revive, the shout at 0.34 s. Together with tower_repair_done")
def _(r, i):
    x = np.zeros(secs(1.45))
    t = tline(.30); add(x, cone(np.sin(phase(glide([(0, 70), (.30, 430)], .30)))) * env([(0, 0), (.26, 1), (.30, 0)], .30), .02, .25)
    add(x, _thunk(r, .25, 1.3), .34, .9); add(x, _flap(r, 1.1, .07), .36, 1.2)
    both(r, x, .345, coach(r, [(0, "@"), (.14, "e"), (.5, "e")], [(0, 390), (.16, 620), (.5, 500)], .54), max_says(r, [(0, .15, "@", "@", 1.35, .85), (.16, .38, "e", "e", 1.75, 1.0)], 186), 1.25, 1.0)
    for k in range(2): add(x, _flap(r, 1.2, .05), .98 + .17 * k, 1.1)          # two claps
    return x


@fx("coach_idle", COACHES, "That was a six, says she. That was perfect, says he.", 5, -26, 1, 5000, 4,
    real=((1.2, 2.6), (500, 2400), (.02, 2.0), (.03, 2.2), "a married couple at a school play"), note="Starts 2.0 s into Idle, now and then. She finishes her sentence, and he talks from 2.90 s of the clip")
def _(r, i):
    x = np.zeros(secs(2.3))
    f = (1, 1.07, .94, 1.12, 1.02)[i]
    v, p, l = SHOUTS[(0, 5, 2, 3, 1)[i]]
    add(x, coach(r, v, [(t, q * .82 * f) for t, q in p], l), .02, .62)
    if l < .4: add(x, coach(r, [(0, "e"), (.2, "o")], [(0, 330 * f), (.2, 260 * f)], .22), .06 + l, .5)      # tss
    s, _ = pitch_(r, (6, 5, 7, 4, 6)[i], 172, i * 2 + 1, 1.0)
    add(x, max_says(r, s, (178, 190, 170, 184, 196)[i]), .90, 1.0)
    return x
