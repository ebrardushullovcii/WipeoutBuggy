"""Road Trip's own ten weapons. In a full crowd they hit up to ten times a second, so whatever hits is short and soft, and only what happens now and then may be loud.
Times come from the Weapon*.cpp files."""
from effects import *
from effects import _thunk, _pop
from band import marimba, vibes
from bosses import diesel, horns
from clamantha import register
from drivers2 import piano
from enemies import honk
from gouda import mouse
from loot import coins, teeth
from newcomers import small
from ouch import aua
from racing import creak, people
from sublet import pot
from weapons import rubber, whistle
from weapons2 import gurgle, ratchet
from water import plop, bubbles, splash
from steady import corn

A = "Road Trip: weapons"


def phone(r, d, f=1.0, rate=21, v=1.0):
    """The bell of an old telephone: two brass cups and a clapper that can't decide."""
    x = np.zeros(secs(d + .5))
    for k in range(int(d * rate)):
        q = (1180, 1410)[k % 2] * f
        add(x, modes([q, q * 2.03, q * 2.9], [.30, .14, .06], [1, .35, .12], .5, .0006), k / rate + r.uniform(0, .004), (.55, .48)[k % 2] * r.uniform(.85, 1))
    return lp(x, 5200, 1) * v


def spring(r, f=1.0, d=.4, v=1.0):
    """What is left of a couch when somebody lands on it."""
    x = np.zeros(secs(d + .1))
    for k, q in enumerate((148, 205, 262)): add(x, lp(boing(r, q * f * r.uniform(.95, 1.05), d * (1, .8, .6)[k], 13 + 3 * k, .2), 1900, 1), .012 * k, .30)
    return x * v


def cushion(r, f=1.0, v=1.0):
    return (lp(pink(r, secs(.16), -1), 900 * f) * np.exp(-tline(.16) / .035) * 2.2 + .7 * _thunk(r, .16, 1.5 * f)) * v


def whee(r, f, d=.62, v=1.0):
    """He would like to do that again."""
    return say(r, [(0, "w"), (.09, "i"), (d * .7, "i"), (d, "e")], [(0, f * .8), (.14, f * 1.35), (d * .6, f * 1.65), (d, f * 1.05)], [(0, 0), (.05, 1), (d * .7, .8), (d, 0)], d, 1.35, .14, trill=.12, trill_hz=9) * v


def helmet(r, f=1.0, v=1.0):
    """A hard hat meets a soft foot."""
    return modes(np.array([390, 830, 1340, 2050]) * f, [.10, .07, .045, .02], [1, .75, .4, .2], .2, .0007) * v


def eek(r, f, d=.13, up=1.35, v=1.0):
    return mouse(r, [(0, "i"), (d * .5, "i"), (d, "@")], [(0, f), (d * .45, f * up), (d, f * .85)], d, [(0, 0), (.008, 1), (d * .7, .9), (d, 0)]) * v


def steel(r, f=1.0, d=.9, v=1.0):
    """A big enamelled box: doors, shelves and the compressor."""
    x = .9 * metal(r, 95 * f, 1100 * f, 14, .42, d, .0012)
    return (x + .6 * _thunk(r, d, .8 * f)) * v


# ================================================================ Angry goose

@fx("trip_goose_peck", A, "Angry goose: she pecks somebody. Short, dry, and a little remark.", 6, -25.5, 2, 90, 5, often=True, real=((.08, .35), (400, 2300), (0, .08), (.02, .3), "a beak on a helmet"), note="Every 0.15 to 0.6 s. The code lifts the pitch with her anger")
def _(r, i):
    x = np.zeros(secs(.3)); f = 2 ** ((i * 5 % 6) / 9 - .28)
    add(x, modes(np.array([560, 930, 1480]) * f, [.045, .03, .015], [1, .7, .35], .12, .0006), 0, 1.0); add(x, _thunk(r, .12, 2.1 * f), 0, .10)
    add(x, honk(r, 430 * f, .07 + .012 * (i % 3), 1, .3), .03, .36)
    return x


@fx("trip_goose_cross", A, "Angry goose: the same from half anger on. Now she says what she thinks of them.", 6, -25, 2, 110, 5, often=True, real=((.12, .5), (400, 2300), (0, .22), (.02, .4), "a goose that has had enough"), note="Instead of trip_goose_peck when her anger is over a half")
def _(r, i):
    x = np.zeros(secs(.42)); f = 2 ** ((i * 5 % 6) / 9 - .2)
    add(x, modes(np.array([620, 1010, 1600]) * f, [.05, .03, .015], [1, .7, .35], .12, .0006), 0, .8); add(x, _thunk(r, .14, 1.9 * f), 0, .10)
    add(x, honk(r, 500 * f, .10, 1, .9), .025, .55)
    if i % 2: add(x, honk(r, 560 * f, .11, 1, 1), .15, .5)
    return x


@fx("trip_goose_honk", A, "Angry goose: enough! The honk that blows everybody over.", 3, -17.5, 2, 400, 3, prio="high", real=((.6, 1.3), (400, 2000), (0, .5), (.1, 1.1), "a goose the size of a lorry"), note="When her anger is full")
def _(r, i):
    x = np.zeros(secs(1.1)); f = (1, 1.08, .93)[i]
    for q, v in ((330, 1), (335, .8), (495, .6), (660, .3)): add(x, honk(r, q * f, .62, 1, .8), .0, v * .7)
    add(x, honk(r, 440 * f, .16, 1, 1), .66, .5)
    add(x, whoosh(r, .55, 250, 1500, .2), .02, .9); add(x, _thunk(r, .4, .8), .01, .8)
    return verb(x, room(rng("coast"), .8, 3000), .16)[:secs(1.25)]


@fx("trip_goose_charge_loop", A, "Angry goose, Traffic Control: she charges. Flat feet, very fast, and a lot of swearing.", 1, -25, 1, loop=True, note="On her while she rages")
def _(r, i):
    d = 2.4; x = np.zeros(secs(d))
    for k in range(24): add_wrapped(x, rubber(r, (230, 265)[k % 2] * r.uniform(.95, 1.05), .09, .5, .03, .2), k * .1, .5); add_wrapped(x, _thunk(r, .09, 2), k * .1, .25)
    for at, f, l in ((.05, 470, .12), (.25, 500, .12), (.45, 540, .22), (1.05, 455, .10), (1.2, 480, .10), (1.35, 520, .10), (1.5, 590, .26), (2.05, 500, .16)): add_wrapped(x, honk(r, f, l, 1, 1), at, .42)
    return x


# ================================================================ Hold the line

@fx("trip_phone_ring_loop", A, "Hold the line: it rings. Somebody should pick up.", 1, -25, 2, loop=True, note="On the box, louder the closer the cord is to its end")
def _(r, i):
    d = 2.0; x = np.zeros(secs(d))
    for at in (0, .55): add_wrapped(x, phone(r, .40), at)
    return x


@fx("trip_phone_lands", A, "Hold the line: a telephone box is put down. Glass, a door, and the bell says ding.", 3, -23, 2, 150, 4, real=((.4, 1.2), (150, 2200), (0, .06), (.1, 1), "a phone box that was dropped from a van"), note="When the box stands, and a bit higher when it is back")
def _(r, i):
    x = np.zeros(secs(1.0)); f = (1, 1.1, .92)[i]
    add(x, steel(r, 1.35 * f, .8, .8), 0); add(x, shards(r, .5, 9, 1100, 3600, .07), .03, .30)
    add(x, modes(np.array([1180, 2390]) * f, [.6, .3], [1, .3], .8, .0006), .06, .8); add(x, teeth(r, 620 * f, .6), .16)
    return x


@fx("trip_phone_cord", A, "Hold the line: the cord goes through somebody's legs. Twang.", 5, -26.5, 2, 130, 7, often=True, real=((.15, .6), (150, 1600), (0, .06), (.03, .5), "a washing line"), note="At most one in 0.13 s")
def _(r, i):
    d = .42; f = (118, 146, 175, 205, 98)[i]; t = tline(d)
    x = sum(np.sin(k * phase(f * (1 + .16 * np.exp(-t / .03)) * (1 + .012 * np.sin(TAU * 11 * t)))) * np.exp(-t * (7 + 3.2 * k)) / k ** .7 for k in range(1, 9))
    add(x, cushion(r, 1.5, .5), .005)
    return x


@fx("trip_phone_hangs_up", A, "Hold the line: he hangs up, and not gently. Clack, and the bell shivers.", 3, -19.5, 2, 250, 3, prio="high", real=((.45, 1.4), (400, 2600), (0, .06), (.1, 1.2), "somebody who will never call again"), note="When the call ends and the ring hits everybody around")
def _(r, i):
    x = np.zeros(secs(1.15)); f = (1, 1.07, .94)[i]
    add(x, modes(np.array([310, 540, 900, 1500]) * f, [.05, .04, .03, .015], [1, .8, .5, .3], .15, .0006), 0, 1.5); add(x, _thunk(r, .3, 1.2), 0, .6)
    add(x, modes(np.array([290, 510, 860]) * f, [.05, .04, .02], [1, .7, .4], .15, .0006), .075, .8)
    add(x, phone(r, .14, f), .01, 1.3)
    add(x, whoosh(r, .5, 300, 1600, .15), .02, .5)
    return x


# ================================================================ Loan shark

@fx("trip_shark_signs", A, "Loan shark: sign here. A pen on paper, and a stamp.", 4, -25, 1, 250, 4, real=((.35, .9), (350, 3500), (0, .5), (.03, .7), "a fountain pen in a hurry"), note="Once for all contracts of a shot")
def _(r, i):
    x = np.zeros(secs(.75)); n = (3, 4, 3, 5)[i]; at = 0
    for k in range(n):                                          # up and down and a flourish
        l = .055 + .03 * (k == n - 1); up = k % 2
        s = bp(white(r, secs(l)), 1100, 3600, 1) * env([(0, .2), (l * .5, 1), (l, .1)], l) * (1 + .5 * np.sin(TAU * 140 * tline(l)))
        add(x, svf(s, glide([(0, 1500 + 700 * up), (l, 2200 - 700 * up)], l), 1.6)[1], at, 1.5); at += l + .012
    add(x, _thunk(r, .25, 1.5), at + .06, 1.0); add(x, modes([280, 470, 800], [.04, .03, .02], [1, .6, .3], .1, .0012), at + .06, .8)
    return x


@fx("trip_shark_collects", A, "Loan shark: he collects. Snap goes the briefcase, ka-ching goes the till.", 4, -21, 2, 160, 4, real=((.45, 1.1), (500, 3400), (0, .25), (.05, 1), "a cash register with teeth"), note="For every debt that is due")
def _(r, i):
    x = np.zeros(secs(1.0)); f = (1, 1.12, .94, 1.06)[i]
    add(x, teeth(r, 520 * f), 0, .9); add(x, _thunk(r, .25, 1.3), 0, .22)
    add(x, register(r, f), .07, 1.7)
    return x


# ================================================================ Moving day

@fx("trip_move_falls", A, "Moving day: something heavy is on its way, and it whistles.", 4, -25, 1, 400, 4, real=((.7, 1.2), (500, 2400), (0, .9), (.02, 1.1), "a slide whistle and a bad feeling"), note="0.95 s, the time from the shadow to the crash")
def _(r, i):
    d = .97; f = (1, 1.09, .92, 1.16)[i]
    return lp(whistle([(0, 1750 * f), (.3, 1620 * f), (d, 560 * f)], d, .05, .012, r), 4200, 1) * env([(0, 0), (.06, .55), (d * .92, 1), (d, 0)], d)


@fx("trip_move_fridge", A, "Moving day: the fridge lands. Everything that was in the door isn't any more.", 3, -20, 1, 150, 5, prio="high", real=((.6, 1.7), (80, 2000), (0, .06), (.1, 1.5), "a fridge on a driveway"), note="Instead of runaway_piano_land when the piece is a fridge")
def _(r, i):
    x = np.zeros(secs(1.4)); f = (1, .92, 1.08)[i]
    add(x, steel(r, f, 1.0, 1.1), 0)
    for k in range(6): add(x, modes(np.array([1250, 2100, 3050]) * r.uniform(.8, 1.15), [.10, .05, .03], [1, .5, .3], .2, .0004), .05 + .05 * k + r.uniform(0, .03), .34 * .86 ** k)       # the bottles
    add(x, steel(r, 1.9 * f, .3, .3), .30); add(x, plop(r, 420, .1), .52, .35); add(x, pot(r, 1.3), .62, .2)
    return x


@fx("trip_move_tub", A, "Moving day: the bathtub lands. Cast iron, and it has perfect pitch.", 3, -19, 1, 150, 5, prio="high", real=((.7, 2), (100, 1900), (0, .06), (.15, 1.9), "a church bell for feet"), note="Instead of runaway_piano_land when the piece is a bathtub")
def _(r, i):
    d = 1.5; x = np.zeros(secs(d)); f = (1, .94, 1.06)[i]
    add(x, modes(np.array([174, 178, 412, 690, 1060, 1480]) * f, [.9, .8, .5, .32, .18, .1], [1, .8, .65, .45, .25, .12], d, .001), 0, 1.3); add(x, _thunk(r, .5, .8), 0, .7)
    add(x, splash(r, .7, .5), .03, .35); add(x, modes(np.array([420, 1070]) * f, [.2, .08], [1, .4], .4, .0008), .28, .3)
    return x


@fx("trip_move_sofa", A, "Moving day: the sofa lands. All springs at once.", 3, -19.5, 1, 150, 5, prio="high", real=((.5, 1.4), (80, 1600), (0, .08), (.1, 1.2), "a very large trampoline with cushions"), note="Instead of runaway_piano_land when the piece is a sofa")
def _(r, i):
    x = np.zeros(secs(1.1)); f = (1, .9, 1.1)[i]
    add(x, _thunk(r, .5, .9 * f), 0, .7); add(x, cushion(r, .8 * f, 1.0), 0); add(x, spring(r, f, .7, 1.1), .02); add(x, spring(r, 1.3 * f, .35, .5), .34); add(x, creak(r, .25, [(0, 40), (.25, 22)]), .12, .5)
    return x


# ================================================================ Couch surfing

@fx("trip_couch_hit", A, "Couch surfing: the couch picks somebody up at the knees. Poomf, and a spring.", 8, -25, 2, 110, 7, often=True, real=((.15, .55), (120, 1500), (0, .06), (.03, .45), "a cushion with somebody in front of it"), note="Louder the faster it swings")
def _(r, i):
    x = np.zeros(secs(.42)); f = 2 ** ((i * 3 % 8) / 12 - .3)
    add(x, cushion(r, f, 1.0), 0); add(x, spring(r, 1.15 * f, .26, .55), .01)
    return x


@fx("trip_couch_whee", A, "Couch surfing, Full House: everybody flies off the couch. Wheee!", 5, -23.5, 2, 300, 5, real=((.5, 1.2), (400, 2400), (0, .6), (.03, 1), "a slide at the swimming pool"), note="When the guests are thrown off")
def _(r, i):
    x = np.zeros(secs(.95)); f = (270, 330, 235, 300, 365)[i]
    add(x, spring(r, 1.2, .35, .7), 0)
    for k in range(2 + i % 2): add(x, whee(r, f * (1, 1.22, .84)[k], .6 + .05 * k), .03 + .07 * k, (1, .7, .55)[k])
    return x


# ================================================================ Bathtub express

@fx("trip_tub_in", A, "Bathtub express: one more in the tub. Plop.", 6, -25, 2, 120, 6, often=True, real=((.12, .7), (180, 1700), (0, .15), (.03, .6), "a fat man and a small bath"), note="Every time the tub picks somebody up")
def _(r, i):
    x = np.zeros(secs(.5)); f = 2 ** ((i * 5 % 6) / 8 - .3)
    add(x, plop(r, 250 * f, .2, 1.8), 0, 1.0); add(x, splash(r, .45, .35), .01, .5); add(x, modes(np.array([430, 690]) * f, [.10, .06], [1, .5], .2, .001), 0, .35)
    return x


@fx("trip_tub_slide", A, "Bathtub express: off it goes. Iron on a wet road, and nobody can steer.", 3, -23, 2, 250, 4, real=((.6, 1.4), (200, 2200), (0, .8), (.05, 1.3), "a bobsleigh with taps"), note="When the tub leaves the car")
def _(r, i):
    d = (1.05, .85, 1.25)[i]; x = np.zeros(secs(d)); f = (1, 1.25, .8)[i]
    add(x, _thunk(r, .3, 1.1), 0, .8); add(x, whoosh(r, d, 320 * f, 1700 * f, .3), 0, 1.2); add(x, splash(r, .8, .8), .02, .5)
    t = tline(.8); add(x, modes(np.array([205, 430, 690]) * f, [.7, .4, .2], [1, .6, .3], .8, .001) * (1 + .5 * np.sin(TAU * 17 * t)), .0, .4)
    add(x, whee(r, 290 * f, .55), .14, .32)
    return x


@fx("trip_tub_tips", A, "Bathtub express: the tub tips over, the plug comes out, and it says so.", 4, -20, 2, 200, 4, real=((.7, 1.7), (150, 1900), (0, .3), (.1, 1.6), "the end of every bath"), note="Where the slide ends")
def _(r, i):
    x = np.zeros(secs(1.4)); f = (1, 1.1, .92, 1.05)[i]
    add(x, splash(r, 1.5, .9), 0, 1.0); add(x, modes(np.array([190, 415, 700]) * f, [.5, .3, .15], [1, .6, .35], .7, .001), .01, .6); add(x, _thunk(r, .35, .9), 0, .9)
    add(x, _pop(r, .7 * f), .30, .5); add(x, gurgle(r, .75, 190 * f, 420 * f, 11), .34, .55)
    return x


# ================================================================ Bus line

@fx("trip_bus_horn", A, "Bus line: the number 9 is coming, and it isn't going to stop. Heard from far.", 3, -21, 1, 400, 3, prio="high", real=((.5, 1.5), (180, 1500), (0, .6), (.05, 1.4), "an old city bus"), note="0.45 s before it drives. Deeper for the double-decker")
def _(r, i):
    x = np.zeros(secs(1.1)); y = np.zeros(secs(1.1))
    for at, l in (((0, .13), (.18, .42)), ((0, .55),), ((0, .11), (.15, .11), (.30, .34)))[i]: add(y, horns((45, 52, 57), l, r), at)
    add(x, lp(y, 2300, 1), 0, .9); add(x, diesel(r, 1.05, 17, .6) * env([(0, .15), (1.05, 1)], 1.05), 0, .5)
    return verb(x, room(rng("coast"), .9, 2400), .22)[:secs(1.3)]


@fx("trip_bus_passes", A, "Bus line: and there it goes. Forty years of diesel at 220 km/h.", 2, -20, 2, 250, 3, real=((.9, 1.6), (90, 1500), (.2, .9), (.1, 1.4), "standing too close to the road"), note="When the bus starts on its lane. It's next to you after 0.5 s")
def _(r, i):
    d = 1.25; t = tline(d); f = (.86, 1.18)[i]
    bend = 1.16 - .30 / (1 + np.exp(-(t - .5) / .055))
    e = .12 + np.exp(-((t - .5) / .19) ** 2)
    x = diesel(r, d, 34 * f * bend, .7)[:len(t)] * e * 1.2
    ph = phase(104 * f * bend); x += sum(np.sin(k * ph) / k for k in range(1, 7)) * e * .30
    x += svf(pink(r, len(t), -.5), 380 + 1100 * np.exp(-((t - .5) / .14) ** 2), 1)[1] * e * 1.5
    for k in range(4): add(x, modes(np.array([700, 1230]) * r.uniform(.9, 1.1), [.03, .02], [1, .5], .1, .0006), .42 + .05 * k, .3)      # the loose window
    return x * env([(0, 0), (.06, 1), (d - .2, 1), (d, 0)], d)


@fx("trip_bus_brakes", A, "Bus line, Last Stop: a double-decker stands on the brakes. Psssh, and everybody gets out.", 3, -18.5, 2, 400, 3, prio="high", real=((.8, 1.8), (150, 2600), (0, .6), (.1, 1.6), "air brakes, and one wheel that needs oil"), note="At the end of its lane, with the blast")
def _(r, i):
    d = 1.4; x = np.zeros(secs(d)); f = (1, 1.07, .94)[i]
    add(x, _thunk(r, .5, .7), 0, 1.4); add(x, steel(r, .8 * f, .7, .55), .01)
    q = glide([(0, 1150 * f), (.3, 820 * f)], .32); add(x, lp(sum(np.sin(k * phase(q * (1 + .01 * np.sin(TAU * 38 * tline(.32))))) / k for k in (1, 2, 3)), 2600) * env([(0, 1), (.2, .7), (.32, 0)], .32), 0, .30)
    add(x, bp(white(r, secs(.6)), 1300, 4200, 1) * env([(0, 0), (.02, 1), (.15, .5), (.6, 0)], .6), .36, .75)
    add(x, modes([880 * f, 1760 * f], [.5, .2], [1, .25], .6, .0006), .42, .35)
    return x


# ================================================================ Crater mice

@fx("trip_mice_dig", A, "Crater mice: small paws, much earth, no permit.", 5, -25.5, 1, 250, 6, real=((.3, .8), (300, 2600), (0, .5), (.02, .7), "a dog at the beach, but the size of a shoe"), note="0.45 s, as long as the hole takes")
def _(r, i):
    x = np.zeros(secs(.6)); f = 2 ** ((i * 2 % 5) / 10 - .2)
    for k in range(7): add(x, crunch(r, .05, 2600, 500 * f, 2100 * f) * env([(0, .2), (.02, 1), (.05, 0)], .05), .06 * k, .8 * (.8 + .2 * (k % 2))); add(x, _thunk(r, .05, 3), .06 * k, .15)
    add(x, eek(r, 620 * f, .1, 1.3), .40, .35)
    return x


@fx("trip_mice_bonk", A, "Crater mice: a hard hat from below. Bonk, and a proud little squeak.", 9, -25, 3, 70, 8, often=True, real=((.12, .45), (350, 2400), (0, .08), (.03, .4), "a helmet and its owner"), note="Every time one comes up. With the last trick a whole row, 0.07 s apart")
def _(r, i):
    x = np.zeros(secs(.34)); f = 2 ** ((i * 4 % 9) / 12 - .33)
    add(x, helmet(r, f), 0, 1.0); add(x, _thunk(r, .12, 1.9), 0, .15)
    if i % 3 != 2: add(x, eek(r, (640, 700, 0, 760, 590, 0, 680, 810, 0)[i], .11, (1.3, 1.45)[i % 2]), .07, .38)
    return x


@fx("trip_mice_all", A, "Crater mice, Whack a Human: the foreman blows his tiny whistle, and up they all come.", 2, -24, 1, 800, 3, real=((.3, .9), (900, 3000), (0, .4), (.03, .8), "a break bell for mice"), note="Before a chain")
def _(r, i):
    x = np.zeros(secs(.6)); f = (1, 1.09)[i]
    for at, l in ((0, .09), (.13, .24)): t = tline(l); add(x, whistle([(0, 1500 * f), (.02, 1720 * f), (l, 1680 * f)], l, .08, 0, r) * (1 + .5 * np.sin(TAU * 32 * t)) * env([(0, 0), (.01, 1), (l - .03, .9), (l, 0)], l), at, .6)
    add(x, eek(r, 690 * f, .14, 1.5), .40, .5)
    return x


# ================================================================ Lost property

@fx("trip_lost_rummage", A, "Lost property: a hand in a box full of everything, and out comes something.", 6, -27.5, 1, 160, 6, often=True, real=((.25, .7), (350, 3000), (0, .4), (.03, .6), "the drawer with the batteries in it"), note="Once for each shot")
def _(r, i):
    x = np.zeros(secs(.55))
    for k in range(6):
        f = r.uniform(420, 1500); add(x, modes([f, f * 1.7, f * 2.6], [.05, .03, .02], [1, .6, .3], .12, .0008), .045 * k + r.uniform(0, .02), r.uniform(.3, .8))
    add(x, bp(pink(r, secs(.3), -.4), 500, 2200) * env([(0, 0), (.1, 1), (.3, 0)], .3), 0, .5)
    add(x, [squeak(r, [(0, 420), (.07, 540)], .09, .2, 1100) * .5, keys_(r), bell_(r), pot(r, 1.5) * .5, corn(r, .8), keys_(r)][i], .30, .6)
    return x


def keys_(r):
    x = np.zeros(secs(.15))
    for k in range(4): f = r.uniform(1700, 2900); add(x, modes([f, f * 1.5], [.05, .03], [1, .5], .1, .0003), .02 * k, .4)
    return x


def bell_(r): return modes([1320, 2650, 3500], [.14, .07, .04], [1, .4, .2], .2, .0004)


@fx("trip_lost_jackpot", A, "Lost property: somebody lost a treasure chest. A jingle, once.", 2, -18.5, 1, 1500, 0, prio="high", real=((.9, 1.8), (600, 3200), (0, 1.0), (.1, 1.7), "a fruit machine that means it"), note="When the chest lands. About one throw in many")
def _(r, i):
    x = np.zeros(secs(1.5))
    for k, m in enumerate(((67, 71, 74, 79, 83, 86), (64, 67, 71, 76, 79, 83))[i]): add(x, modes(float(hz(m)) * np.array([1, 2, 3.01, 4.1]), [.45, .25, .12, .06], [1, .45, .2, .08], .7, .0005), .075 * k, .5)
    add(x, register(r, 1.0), .46, .6); add(x, piano(r, (55, 62, 67, 71), .9), .46, .25)
    return x


@fx("trip_lost_sale", A, "Lost property, Everything Must Go: the whole office empties itself. A roller door and a landslide.", 2, -21, 1, 1000, 3, real=((.7, 1.6), (250, 2800), (0, .9), (.1, 1.5), "a cupboard that was opened too quickly"), note="Every 7 s with the last trick")
def _(r, i):
    x = np.zeros(secs(1.3)); add(x, ratchet(r, .22, 9, 900), 0, .8)
    for k in range(18):
        f = 260 * 6 ** r.random(); add(x, modes([f, f * 1.6, f * 2.7], [.09, .05, .03], [1, .6, .3], .2, .0009), .16 + .038 * k + r.uniform(0, .03), .6 * r.uniform(.4, 1)); 
    add(x, _thunk(r, .4, .9), .20, .8); add(x, bell_(r), .95, .4)
    return x


# ================================================================ Pass the corn

@fx("trip_corn_throw", A, "Pass the corn: a hot cob leaves the car. Toonk, and it sizzles.", 4, -26, 2, 120, 6, often=True, real=((.15, .6), (250, 2600), (0, .2), (.03, .5), "a cork and a frying pan"), note="Once for each shot. Couch potato uses it too")
def _(r, i):
    x = np.zeros(secs(.4)); f = (1, 1.12, .9, 1.2)[i]
    add(x, plop(r, 260 * f, .12, 1.7), 0, 1.0); add(x, _pop(r, .8 * f), 0, .35); add(x, whoosh(r, .25, 400, 1500, .3), .02, .5); add(x, bp(crunch(r, .25, 260, 1200, 3200), 1000, 3400) * np.linspace(1, 0, secs(.25)), .06, .13)
    return x


@fx("trip_corn_ouch", A, "Pass the corn: hot, hot, hot! Somebody has it in their hands, and not for long.", 8, -25.5, 2, 100, 3, often=True, real=((.12, .4), (300, 2300), (0, .15), (.02, .35), "a potato straight from the fire"), note="Every 0.24 s. The code lifts the pitch with every pass")
def _(r, i):
    x = np.zeros(secs(.32)); f = (205, 240, 185, 265, 220, 300, 195, 250)[i]
    add(x, _pop(r, 1.5), 0, .18); add(x, slap_(r), 0, .5)
    a, b = ("au", "ai", "ao", "eu", "au", "ia", "oi", "ae")[i]
    l = .17 + .02 * (i % 3); add(x, say(r, [(0, a), (l * .5, a), (l, b)], [(0, f), (l * .3, f * 1.4), (l, f * .95)], [(0, 0), (.012, 1), (l * .6, .8), (l, 0)], l, 1.35, .14), .02, .9)
    return x


def slap_(r): return bp(white(r, secs(.05)), 500, 2400, 1) * np.exp(-tline(.05) / .009)


@fx("trip_corn_pop", A, "Pass the corn: the cob has had enough and goes off. All kernels at once.", 5, -22, 2, 110, 5, real=((.3, .9), (200, 2400), (0, .1), (.05, .7), "a bag of popcorn that was forgotten"), note="Deeper and louder the more hands it went through")
def _(r, i):
    x = np.zeros(secs(.7)); f = (1, 1.1, .92, 1.05, .96)[i]
    add(x, _thunk(r, .4, 1.1 * f), 0, 1.1); add(x, _pop(r, .55 * f), 0, 1.1)
    for k in range(15): add(x, corn(r, f * r.uniform(.7, 1.3)), .015 + .5 * (k / 15) ** 1.7 + r.uniform(0, .02), .55 * (1 - .55 * k / 15))
    return x


# ================================================================ What comes again and again on a trip

R = "Road Trip: moments"


@fx("trip_level_open", R, "A new level: three cards are dealt. Frrrt, and a small chord that wants to know which one.", 6, -20.5, 1, 200, 0, prio="high", real=((.5, 1.3), (350, 2800), (0, .7), (.05, 1.1), "a croupier in a good mood"), note="Every ten seconds in the first minutes, so it's short and never the same twice. A chest keeps loot_open")
def _(r, i):
    x = np.zeros(secs(1.15)); up = ((67, 71, 74), (64, 67, 71), (69, 72, 76), (62, 67, 71), (71, 74, 79), (60, 64, 67))[i]
    for k in range(7): add(x, bp(white(r, secs(.03)), 900, 3200, 1) * np.exp(-tline(.03) / .006), .022 * k, .35 + .03 * k)
    for k, m in enumerate(up):
        at = .17 + .085 * k; add(x, bp(white(r, secs(.05)), 600, 2400, 1) * np.exp(-tline(.05) / .010), at, .8); add(x, _thunk(r, .1, 2.2), at, .25)
        add(x, marimba(m + 12, .5), at, .75); add(x, vibes(m + 12, .7), at, .28)
    return x


@fx("trip_card_take", R, "You take a card: a swoosh, a slap, and two notes that say good choice.", 6, -20.5, 1, 200, 0, prio="high", real=((.35, 1.1), (300, 2600), (0, .5), (.04, .9), "a card on a table"), note="After trip_level_open. It answers in the same key")
def _(r, i):
    x = np.zeros(secs(.95)); a, b = ((74, 79), (71, 76), (76, 79), (79, 83), (69, 74), (67, 74))[i]
    add(x, whoosh(r, .22, 400, 1900, .7), 0, .9); add(x, bp(white(r, secs(.07)), 500, 2400, 1) * np.exp(-tline(.07) / .009), .20, 1.0); add(x, _thunk(r, .2, 1.8), .20, .5)
    for k, m in enumerate((a, b)): add(x, marimba(m, .45), .20 + .10 * k, .9); add(x, vibes(m, .6), .20 + .10 * k, .35)
    return x


@fx("trip_goal", R, "Something is open for the next trip. A padlock, and a few notes of pride.", 5, -18.5, 1, 1500, 0, prio="high", real=((.7, 1.8), (350, 2800), (0, .9), (.1, 1.6), "a small prize at a big fair"), note="Instead of unlock_new, which cheers for four seconds and would do that twice a minute")
def _(r, i):
    x = np.zeros(secs(1.5)); ns = ((67, 71, 74, 79), (64, 71, 76, 79), (62, 67, 71, 74), (72, 76, 79, 84), (69, 74, 78, 81))[i]
    add(x, click(r, 620), 0, .9); add(x, click(r, 900), .07, .9); add(x, _pop(r, 1.0), .12, .45)
    for k, m in enumerate(ns): at = .16 + .09 * k + .05 * (k == 3); add(x, marimba(m, .5), at, .8); add(x, modes(float(hz(m + 12)) * np.array([1, 2, 3.01]), [.4, .2, .08], [1, .3, .1], .6, .0005), at, .30)
    add(x, lp(people(r, .8, 3, lambda q: q.uniform(0, .06), .9, 1.3), 3000), .5, .28)
    return x


@fx("trip_chest_calls", R, "A chest has appeared: it whistles after you. Every chest has a tune of its own.", 7, -20, 1, 1000, 0, prio="high", real=((.5, 1.5), (500, 2600), (0, .9), (.05, 1.2), "somebody who wants to be found"), note="Instead of chest_appear")
def _(r, i):
    x = np.zeros(secs(1.3)); ns = ((79, 86, 83), (83, 79, 86), (76, 83), (86, 83, 79), (79, 81, 83, 86), (83, 88), (74, 79, 83))[i]
    at = 0
    for k, m in enumerate(ns):
        l = (.16, .22)[k == len(ns) - 1]; f = float(hz(m)); add(x, whistle([(0, f * .88), (.05, f), (l, f * (1, .97)[k == len(ns) - 1])], l, .07, .01, r) * env([(0, 0), (.02, 1), (l * .7, .8), (l, 0)], l), at, .6); at += l + .01
    add(x, teeth(r, 1000), at + .03, .7); add(x, teeth(r, 1150), at + .14, .8); add(x, coins(r, 5, .12, 2400, 3800), at + .14, .3)
    return x


@fx("trip_chest_opens", R, "A chest at the roadside opens: the lid, a pop, and what was in there is glad to be out.", 7, -19, 1, 300, 0, prio="high", real=((.7, 1.9), (300, 2700), (0, .8), (.1, 1.7), "a jack-in-the-box with money in it"), note="Instead of loot_open, which shakes and squats for a second first. On a trip there are three chests a minute")
def _(r, i):
    x = np.zeros(secs(1.5)); f = 2 ** ((i * 3 % 7) / 14 - .2); up = ((67, 74, 79), (71, 74, 83), (64, 71, 79), (62, 69, 74), (72, 79, 84), (69, 76, 81), (67, 71, 78))[i]
    add(x, creak(r, .16, [(0, 50 * f), (.16, 110 * f)]), 0, .6); add(x, _pop(r, .75 * f), .17, 1.0); add(x, _thunk(r, .4, 1.2 * f), .17, .5)
    extra = i % 4
    if extra == 0: add(x, squeak(r, [(0, 380 * f), (.3, 760 * f)], .32, .25, 900), .20, .4)                       # the tongue rolls out
    elif extra == 1: add(x, lp(boing(r, 190 * f, .5), 2400, 1), .19, .45)
    elif extra == 2: add(x, whoosh(r, .45, 400, 2100, .4), .18, .8); add(x, rubber(r, 260 * f, .2, .3, .1, .3), .55, .4)
    else: add(x, lp(whistle([(0, 500 * f), (.34, 1300 * f)], .36, .05, .01, r), 3400), .19, .35)
    add(x, coins(r, 9, .4, 1900, 3600), .28, .55)
    for k, m in enumerate(up): add(x, marimba(m + (0 if m > 70 else 12), .5), .38 + .08 * k, .6); add(x, vibes(m + (0 if m > 70 else 12), .7), .38 + .08 * k, .25)
    return x
