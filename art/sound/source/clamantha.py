"""Clamantha, a clam who is a bank. She sings like an opera singer who counts, her shell shuts like a safe,
and there's a cash register somewhere inside. Her colleague Mr. Please is a shark with a briefcase that bites."""
from effects import *
from effects import _thunk, _pop, _flap
from bosses import giant, quake
from ouch import chatter, speak
from racing import creak
from weapons import rubber
from weapons2 import ratchet

CLAM = "Clamantha"


def diva(r, vowels, heights, d, v=1.0, f=262):
    """A mezzo with pearls. Every sentence is a small aria about interest."""
    x = say(r, vowels, [(t, f * h) for t, h in heights], [(0, .1), (min(.04, d * .25), 1), (d * .8, .9), (d, 0)], d, .98, .10, .008, trill=.10, trill_hz=6, open_q=.52)
    return lp(peak_eq(peak_eq(x, 640, 4, 1.4), 1500, 3, 1.6), 3000, 1) * v


def says(r, syl, f=262):
    return speak(r, syl, lambda r, w, h, d: diva(r, w, h, d, 1, f))


def coins(r, d, count, low=1100, high=2300, v=1.0, fall=1.0):
    """Round, heavy and more of them than you have."""
    x = np.zeros(secs(d + .15))
    for k in range(count):
        g = r.uniform(low, high)
        add(x, modes([g, g * 1.52, g * 2.1], [.07, .045, .02], [1, .5, .2], .14, .0003), d * (k / count) ** fall + r.uniform(0, .015), r.uniform(.3, 1))
    return x * v


def register(r, f=1.0, v=1.0):
    """Ka-ching: the keys, the bell and the drawer."""
    x = np.zeros(secs(.9))
    add(x, modes([350 * f, 560 * f, 900 * f], [.04, .03, .02], [1, .7, .4], .1, .0006), 0, 1.0); add(x, ratchet(r, .07, 4, 1400), .02, .7)
    add(x, modes(np.array([1397, 2794, 3700]) * f, [.40, .20, .08], [1, .4, .15], .7, .0004), .09, .8); add(x, _thunk(r, .2, 1.5), .13, .7); add(x, coins(r, .10, 5), .14, .4)
    return x * v


def lid(r, f=1.0, d=.5, v=1.0):
    """Two shells as thick as a door."""
    x = modes(np.array([175, 280, 445, 690, 1060]) * f, [.13, .10, .08, .05, .03], [1, .9, .6, .4, .2], d, .0009)
    return (x + .4 * bp(white(r, len(x)), 400, 1900, 1) * np.exp(-tline(d) / .008)) * v


def shark(r, vowels, heights, d, v=1.0, f=92):
    """Mr. Please. He always says please."""
    x = say(r, vowels, [(t, f * h) for t, h in heights], [(0, 0), (.03, 1), (d * .8, .9), (d, 0)], d, .80, .20, .03, trill=.25, trill_hz=26, open_q=.55)
    return lp(peak_eq(x, 700, 4, 1.4), 2800, 1) * v


# ================================================================ Clamantha

@fx("clam_talks", CLAM, "'Sorry, we're clammed.' She sings it, so nobody minds.", 8, -24, 1, 3500, 4, real=((.9, 2.4), (350, 2100), (0, 2.0), (.02, 2.1), "an opera singer behind a counter"), note="When she has something to say. In 3D on her")
def _(r, i):
    s = chatter((5, 6, 7, 4, 6, 8, 5, 7)[i], i, (.4, .25, .5, .3)[i % 4], .16, .24, .012, "aoeau", 5)
    return says(r, s, (262, 247, 277, 254, 270, 240, 284, 262)[i])


@fx("clam_saves", CLAM, "Stars drop into the shell, and white gloves count them. One, two, one for me.", 5, -23, 2, 400, 5, often=True, real=((.5, 1.2), (700, 2800), (.1, .8), (.03, 1.0), "a piggy bank with good manners"), note="On frame 1 of Collect, at most every 1.2 s. The stars drop in at 0.45 s", hits=(.45,))
def _(r, i):
    f = (1, 1.12, .94, 1.19, 1.06)[i]
    x = np.zeros(secs(1.1))
    for k in range(3): add(x, _flap(r, 1.6, .03), .04 + .11 * k, .4)
    for k in range((3, 4, 2, 4, 3)[i]): add(x, modes(np.array([1047, 1568, 2794]) * f * 2 ** ((0, 4, 7, 12)[k] / 12) * .75, [.16, .09, .04], [1, .5, .15], .3, .0004), .45 + .065 * k, 1.0 - .12 * k)
    add(x, lid(r, 1.7 * f, .2), .45, .6)
    return x


@fx("clam_snaps", CLAM, "SNAP. The shell slams shut on whoever stands too close to the counter.", 6, -18, 2, 200, 5, often=True, real=((.3, .9), (150, 1800), (0, .1), (.04, .7), "a grand piano that bites"), note="When the shell shuts, 0.22 s after frame 1 of Snap")
def _(r, i):
    f = 2 ** ((i * 5 % 6) / 10 - .22)
    x = np.zeros(secs(.8))
    add(x, lid(r, f), 0, 2.0); add(x, quake(r, .4, 1.4 * f), 0, .45); add(x, _pop(r, .8 * f), 0, .9)
    if i % 2: add(x, coins(r, .16, 6), .07, .45)
    else: add(x, creak(r, .22, [(0, 30), (.22, 60)], (300, 650, 1250)), .30, .9)
    if i % 3 == 2: add(x, rubber(r, 230 * f, .2, .14, .07, .4), .05, .9)
    return x


@fx("clam_pays", CLAM, "She pays out. A deep sigh, a glove that won't let go, and a sack full of XP.", 3, -18, 1, 800, 3, prio="high", real=((1.3, 2.1), (400, 2500), (0, 1.4), (.03, 1.7), "somebody rich who has to say goodbye"), note="On frame 1 of PayOut. The sack leaves her hand at 0.95 s", hits=(.95,))
def _(r, i):
    f = (1, 1.06, .95)[i]
    x = np.zeros(secs(1.85))
    add(x, diva(r, [(0, "a"), (.35, "o"), (.7, "u")], [(0, 1.25), (.2, 1.4), (.7, .75)], .74, 1, 262 * f), .02, .8); add(x, bp(pink(r, secs(.6), -.6), 400, 1600) * env([(0, 0), (.2, 1), (.6, 0)], .6), .15, .4)
    add(x, creak(r, .18, [(0, 40), (.18, 80)], (380, 820, 1500)), .74, 1.0)
    add(x, _thunk(r, .2, 1.6), .95, 1.4); add(x, _flap(r, .8, .1), .95, 2.2); add(x, coins(r, .30, 14, 900, 2100), .95, 1.0); add(x, register(r, f), 1.02, .9)
    return x


@fx("clam_dividend", CLAM, "The dividend! The star wheel spins, and one tower gets an upgrade for free.", 1, -15.5, 1, 0, 0, prio="high", real=((2.0, 3.2), (500, 2600), (0, 2.2), (.1, 2.8), "a tombola in a marble hall"), note="Once per wave, when a tower gets its free upgrade")
def _(r, i):
    x = np.zeros(secs(2.7))
    at, gap = 0.0, .035
    while at < 1.15: add(x, modes([620, 990, 1500], [.03, .02, .012], [1, .6, .3], .07, .0004), at, .9); at += gap; gap *= 1.12
    add(x, register(r), 1.28, 1.6)
    for k, m in enumerate((72, 76, 79, 84)): add(x, vibes(m, 1.1, .9, 4), 1.36 + .085 * k, .8); add(x, marimba(m - 12, .6, .9), 1.36 + .085 * k, .7)
    add(x, coins(r, .8, 34, 900, 2200, 1, .7), 1.40, .7); add(x, diva(r, [(0, "a"), (.6, "a")], [(0, 1.2), (.1, 1.5), (.6, 1.5)], .75), 1.45, .55)
    return x


@fx("clam_rainy_day", CLAM, "Savings for a rainy day: she pays the repair of another tower. Drip, ka-ching, umbrella.", 2, -18, 1, 0, 3, prio="high", real=((.9, 1.8), (500, 2700), (0, 1.0), (.05, 1.5), "an insurance that pays"), note="In 3D on the tower she repairs, once per wave")
def _(r, i):
    f = (1, 1.07)[i]
    x = np.zeros(secs(1.55))
    for k in range(3): add(x, plop(r, (620, 740, 560)[k] * f, .06, 1.5), .10 * k, .8)
    add(x, register(r, f), .34, 1.4); add(x, _flap(r, .8, .12), .62, 1.4); add(x, whoosh(r, .22, 400, 1300, .3, 1.1, 0), .60, .6)
    for k, m in enumerate((74, 79, 83)): add(x, vibes(m, .7, .8, 4), .72 + .08 * k, .55)
    return x


# ================================================================ Mr. Please, the takeover

@fx("clam_shark", CLAM, "Mr. Please, the loan shark, straightens his tie. 'Please.'", 3, -19, 1, 500, 4, prio="high", real=((.9, 1.8), (130, 1700), (0, 1.1), (.05, 1.5), "a double bass that knows where you live"), note="When he appears next to her")
def _(r, i):
    f = (1, 1.07, .94)[i]
    x = np.zeros(secs(1.5))
    for at, m in ((0, 40), (.17, 41), (.34, 40), (.51, 41)) if i == 0 else ((0, 40), (.25, 41), (.5, 40)) if i == 1 else ((0, 41), (.13, 40), (.36, 41), (.49, 40)): add(x, lp(modes(float(hz(m)) * f * np.array([1, 2, 3, 4, 5, 6]), [.22, .20, .16, .12, .09, .06], [.7, 1, .7, .5, .3, .2], .3, .002), 1500), at, 1.4)
    add(x, shark(r, [(0, "i"), (.16, "ieo"[i]), (.42, "eia"[i])], [(0, 1.0), (.12, (1.25, .85, 1.4)[i]), (.42, (.8, 1.15, .9)[i])], .46, 1, 98 * f), .74, 1.2); add(x, modes([900, 1430], [.03, .02], [1, .6], .08, .0004), .66, .9); add(x, modes([950, 1500], [.03, .02], [1, .6], .08, .0004), .72, .7)
    return x


@fx("clam_briefcase", CLAM, "The briefcase bites. CHOMP. It was in the small print.", 4, -20, 2, 200, 5, prio="high", real=((.4, 1.1), (180, 1900), (0, .3), (.05, .9), "a crocodile made of leather"), note="When it bites, 0.7 s after he gets there")
def _(r, i):
    f = (1, 1.12, .92, 1.18)[i]
    x = np.zeros(secs(.95))
    add(x, lid(r, 1.25 * f), 0, 1.6); add(x, crunch(r, .16, 44, 350, 2000), 0, 1.4); add(x, _thunk(r, .3, 1.2 * f), 0, 1.1)
    add(x, crunch(r, .12, 30, 350, 1800), .20, .9); add(x, lid(r, 1.4 * f, .3), .20, .8); add(x, coins(r, .12, 4), .36, .4)
    if i % 2: add(x, _pop(r, .9), .44, .6)
    return x


@fx("clam_repo", CLAM, "The men with the hand truck take back boards, hats and dignity.", 2, -20, 1, 400, 4, real=((.8, 1.6), (300, 2300), (0, 1.0), (.03, 1.3), "a move that nobody booked"), note="With clam_briefcase, once she sends the men")
def _(r, i):
    f = (1, 1.1)[i]
    x = np.zeros(secs(1.35))
    add(x, creak(r, .5, [(0, 40), (.5, 70)], (420 * f, 900, 1600)), .05, .9)
    for k in range(4): add(x, _flap(r, 1.1 * f, .08), .02 + .17 * k, .9); add(x, modes(np.array([330, 520, 820]) * f * (1, 1.2, .9, 1.1)[k], [.06, .05, .03], [1, .7, .4], .15, .0008), .08 + .17 * k, 1.0)
    add(x, _thunk(r, .15, 1.9), .80, 1.0); add(x, _pop(r, 1.6), .80, .6); add(x, register(r, f), .90, .6)              # stamped
    return x


@fx("clam_takeover", CLAM, "Hostile takeover! A contract as big as a door lands on the strongest one, and it's already signed.", 1, -14.5, 1, 0, 0, prio="high", real=((1.5, 2.7), (180, 2100), (0, 1.4), (.1, 2.3), "a judge with a very big hammer"), note="When the contract lands. In 3D on him")
def _(r, i):
    x = np.zeros(secs(2.3))
    add(x, _flap(r, .5, .18), 0, 2.0); add(x, quake(r, .7, 1.1), 0, 1.0); add(x, lid(r, .75, .6), 0, 1.8)
    n = secs(.4); add(x, np.abs(wobble(r, n, 40)) * bp(white(r, n), 500, 2500, 1) * env([(0, 1), (.4, 0)], .4), .06, 1.0)      # wraps itself round him
    add(x, _thunk(r, .3, 1.4), .52, 1.8); add(x, lid(r, 1.4, .3), .52, 1.2); add(x, register(r), .68, 1.3)
    for k in range(5): add(x, diva(r, [(0, "a"), (.13, "a")], [(0, 1.5 - .1 * k), (.13, 1.25 - .1 * k)], .14), 1.0 + .165 * k, .9 - .08 * k)      # ha ha ha ha ha
    return x


# ================================================================ knocked out and back

@fx("clam_knocked", CLAM, "Clamantha is knocked out. The shell drops, the padlock clicks, and a sign swings: CLOSED FOR LUNCH.", 1, -16.5, 1, 0, 0, prio="high", real=((1.4, 2.4), (250, 2200), (0, 1.2), (.05, 2.0), "a bank on Friday afternoon"), note="On frame 1 of KnockedOut. Shut at 0.75 s, the padlock at 0.95 s, the sign at 1.30 s", hits=(.75,))
def _(r, i):
    x = np.zeros(secs(2.1))
    add(x, diva(r, [(0, "a"), (.3, "i"), (.62, "o")], [(0, 1.3), (.2, 1.9), (.62, 1.0)], .66), .03, .5); add(x, coins(r, .5, 12), .12, .45)
    add(x, lid(r, .85, .6), .75, 2.4); add(x, quake(r, .5, 1.2), .75, .6)
    add(x, modes([520, 840, 1330], [.07, .05, .03], [1, .8, .5], .15, .0004), .95, 1.7); add(x, click(r, 1100), .97, 1.0)
    add(x, modes([430, 700, 1120], [.10, .08, .05], [1, .7, .4], .3, .0007), 1.30, 1.4)
    for k in range(3): add(x, creak(r, .16, [(0, 36), (.16, 22)], (420, 900, 1600)), 1.40 + .2 * k, .8 - .2 * k)
    return x


@fx("clam_revives", CLAM, "The padlock springs off, the shell opens, and the counter is open again. Next, please!", 1, -18, 1, 0, 0, prio="high", real=((1.1, 2.1), (400, 2400), (.2, 1.8), (.03, 1.8), "a jewellery box with ambitions"), note="On frame 1 of Revive. The padlock is gone at 0.45 s, the shell is open at 0.70 s", hits=(.45,))
def _(r, i):
    x = np.zeros(secs(1.9))
    for k in range(3): add(x, modes([560, 900], [.04, .03], [1, .7], .1, .0004), .06 + .11 * k, .5)
    add(x, modes([640, 1030, 1630], [.09, .06, .04], [1, .8, .5], .2, .0004), .45, 1.7); add(x, _pop(r, 1.2), .45, 1.2)
    add(x, creak(r, .26, [(0, 40), (.26, 110)], (300, 650, 1250)), .47, 1.0); add(x, coins(r, .18, 7), .70, .5)
    add(x, says(r, chatter(4, 1, .5, .15, .24)), .84, .5)
    return x
