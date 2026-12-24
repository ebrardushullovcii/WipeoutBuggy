"""Sublet, a hermit crab and estate agent. Every house he shows you is on his back. He talks fast, he walks on six feet,
and everything he owns rattles: keys, flowerpots, a revolving door, and the shutter that says NO VACANCY."""
from effects import *
from effects import _thunk, _pop, _flap
from bosses import plank, quake
from ouch import chatter, speak, children
from racing import creak
from weapons import rubber
from weapons2 import ratchet

CRAB = "Sublet"


def agent(r, vowels, heights, d, v=1.0, f=196):
    """He could sell you a puddle as a room with a sea view."""
    x = say(r, vowels, [(t, f * h) for t, h in heights], [(0, .1), (min(.02, d * .2), 1), (d * .8, .9), (d, 0)], d, 1.0, .09, .012, trill=.15, trill_hz=30, open_q=.47)
    return lp(peak_eq(peak_eq(x, 1350, 6, 2.0), 620, 3, 1.5), 3300, 1) * v


def shell(r, f=1.0, d=.3, v=1.0):
    """A foot like a flowerpot."""
    x = modes(np.array([290, 470, 760, 1180]) * f, [.07, .055, .04, .025], [1, .8, .5, .3], d, .0006)
    return (x + .3 * bp(white(r, len(x)), 500, 2200, 1) * np.exp(-tline(d) / .005)) * v


def house(r, f=1.0, d=.6, v=1.0):
    """Walls, floor and everything on the shelves."""
    x = plank(r, 115 * f, d) + .8 * modes(np.array([185, 300, 450, 690]) * f, [.16, .12, .08, .05], [1, .8, .5, .3], d, .0012)
    for _ in range(5): add(x, metal(r, 900, 2700, 4, .06, .14, .0003), r.uniform(.02, .22), r.uniform(.2, .5))
    return x * v


def keys(r, d=.35, count=9, f=1.0, v=1.0):
    x = np.zeros(secs(d + .1))
    for _ in range(count): g = f * r.uniform(1500, 2700); add(x, modes([g, g * 1.47], [.05, .03], [1, .5], .12, .0003), r.uniform(0, d), r.uniform(.3, 1))
    return x * v


def pot(r, f=1.0, v=1.0):
    x = np.zeros(secs(.5))
    add(x, modes(np.array([420, 690, 1080, 1700]) * f, [.05, .04, .03, .02], [1, .8, .6, .4], .15, .0004), 0, 1.3); add(x, shards(r, .35, 14, 700, 3000, .05), .005, .9); add(x, lp(_thunk(r, .2, 1.6 * f), 900), 0, .8)
    return x * v


# ================================================================ Sublet

@fx("sublet_talks", CRAB, "'Location, location, location.' He says it about every spot he stands on.", 8, -24, 1, 3500, 4, real=((.6, 1.9), (500, 2500), (0, 1.6), (.02, 1.7), "an estate agent on the phone"), note="About every 16 s while he's away from his square. In 3D, 9 m up")
def _(r, i):
    if i % 4 == 0:                                                 # the famous three words, in crab
        s = [(.46 * k + .11 * j, .10 + .03 * (j == 1), "oei"[j], "eio"[j], (1.1, 1.35, 1.0)[j] * (1, 1.08, 1.18)[k], 1.0) for k in range(3) for j in range(3)]
    else: s = chatter((9, 7, 10, 8, 6, 11, 9, 7)[i], i, (.1, .35, .2, .3)[i % 4], .095, .10, .006)
    return speak(r, s, lambda r, w, h, d: agent(r, w, h, d, 1, (196, 210, 188, 204, 182, 215, 199, 207)[i]))


@fx("sublet_rises", CRAB, "He stands up with his whole house: three feet first, and then the other three.", 2, -20, 1, 400, 4, prio="high", real=((1.1, 1.8), (180, 1900), (0, 1.3), (.04, 1.5), "a piano that decides to walk"), note="On frame 1 of rise, 1.5 s")
def _(r, i):
    f = (1, 1.08)[i]
    x = np.zeros(secs(1.6))
    add(x, creak(r, 1.1, [(0, 26), (.5, 60), (1.1, 44)], (240 * f, 560, 1120)), 0, 1.5)
    for k, at in enumerate((.06, .16, .25, .72, .81, .90)): add(x, shell(r, f * (1, 1.12, .94)[k % 3]), at, .9)
    add(x, metal(r, 700, 2300, 6, .08, .2, .0005), .5, .5); add(x, house(r, 1.2 * f, .4), 1.12, .8); add(x, keys(r, .2, 4, f), 1.2, .35)
    return x


@fx("sublet_settles", CRAB, "Home again. He sits down, and all the cups find their places.", 2, -21, 1, 400, 4, real=((.9, 1.8), (160, 1800), (0, 1.3), (.04, 1.5), "somebody setting down a dollhouse"), note="On frame 1 of settle, 1.5 s")
def _(r, i):
    f = (1, 1.08)[i]
    x = np.zeros(secs(1.6))
    add(x, creak(r, .8, [(0, 50), (.8, 22)], (240 * f, 560, 1120)), 0, 1.4)
    for k, at in enumerate((.10, .20, .29)): add(x, shell(r, f * (1, 1.12, .94)[k]), at, .6)
    add(x, house(r, .95 * f), .86, 1.8); add(x, _thunk(r, .3, 1.0), .86, .8)
    add(x, agent(r, [(0, "a"), (.3, "@")], [(0, 1.0), (.3, .7)], .34), 1.05, .5)
    return x


@fx("sublet_step", CRAB, "Six feet and a house: tick, tack, and something in the kitchen clinks.", 7, -26, 2, 90, 5, often=True, real=((.1, .5), (200, 1900), (0, .15), (.02, .4), "a crab in wooden shoes"), note="Every 0.12 to 0.6 s while he walks, not in the camper van")
def _(r, i):
    f = 2 ** ((i * 3 % 7) / 8 - .3)
    x = np.zeros(secs(.4))
    add(x, shell(r, f), 0, 1.0); add(x, shell(r, 1.16 * f), .055 + .01 * (i % 3), (.8, .5, .7)[i % 3]); add(x, lp(_thunk(r, .15, 1.5 * f), 800), 0, .5)
    if i % 3 == 1: add(x, metal(r, 1100, 2500, 3, .05, .1, .0003), .10, .5)
    if i % 3 == 2: add(x, creak(r, .14, [(0, 60), (.14, 40)], (300, 650, 1250)), .09, .8)
    return x


@fx("sublet_drive_loop", CRAB, "The camper van: a tiny engine, a big house, and everything on board swings.", 1, -25, 2, loop=True, note="In 3D on him while he drives, up to 90 m. 3.2 s")
def _(r, i):
    d = 3.2
    t = tline(d); w = TAU * t / d
    x = np.zeros(secs(d))
    p = 208 * w + .5 * np.sin(4 * w)                                # 65 hums a second
    x += np.tanh(2 * (np.sin(p) + .6 * np.sin(2 * p + .4) + .4 * np.sin(3 * p))) * (.7 + .3 * np.sin(p / 2)) * .5
    x = hp(lp(np.tile(x, 3), 900), 55)[len(x):2 * len(x)]          # filtered in a circle, so that nothing clicks
    x = x + .5 * loop_filter(x, lambda y: bp(y, 300, 1200))
    x += .35 * loop_filter(loop_of(lambda q: pink(r, secs(q), -.8), d, .4), lambda y: bp(y, 250, 1300))
    for k in range(8): add_wrapped(x, metal(r, 900, 2500, 4, .07, .16, .0004), d * k / 8 + r.uniform(0, .1), r.uniform(.15, .4))
    for k in range(4): add_wrapped(x, creak(r, .3, [(0, 24), (.3, 40)], (260, 580, 1150)), d * k / 4 + .2, .8)
    return x


@fx("sublet_slam", CRAB, "The big claw comes down flat. Sold!", 5, -18.5, 2, 250, 5, prio="high", real=((.35, 1.0), (120, 1700), (0, .08), (.05, .8), "an auctioneer with a manhole cover"), note="On the hit of slam, at 0.42 s")
def _(r, i):
    f = (1, 1.1, .93, 1.16, 1.04)[i]
    x = np.zeros(secs(.9))
    add(x, quake(r, .5, 1.3 * f), 0, .55); add(x, shell(r, .8 * f, .4), 0, 3.4); add(x, plank(r, 230 * f, .4), .003, 1.0); add(x, crunch(r, .12, 30, 400, 2000), 0, .8)
    if i % 2: add(x, shell(r, .8 * f, .3), .11, .5)
    else: add(x, keys(r, .25, 6, f), .10, .45)
    return x


@fx("sublet_sits", CRAB, "He sits down on them with a whole villa. Very central.", 3, -16.5, 1, 300, 4, prio="high", real=((.7, 1.7), (110, 1500), (0, .1), (.08, 1.4), "a house moving in on the ground floor"), note="On the hit of sit, at 0.72 s")
def _(r, i):
    f = (1, 1.09, .93)[i]
    x = np.zeros(secs(1.4))
    add(x, quake(r, .9, f), 0, 1.6); add(x, house(r, .8 * f, .8), 0, 2.0); add(x, bp(foam(r, secs(.7), 70), 250, 1400) * np.exp(-tline(.7) / .2), .01, .9)
    if i: add(x, pot(r, 1.1), .30 + .06 * i, (0, .5, .9)[i])
    else: add(x, creak(r, .4, [(0, 60), (.4, 26)], (260, 580, 1150)), .35, 1.2)
    return x


@fx("sublet_burnt", CRAB, "Housewarming: the coals hiss.", 4, -25, 2, 200, 6, often=True, real=((.3, 1.0), (700, 2900), (0, .3), (.05, .8), "water on a barbecue"), note="With his hits as soon as they set people on fire")
def _(r, i):
    d = (.7, .55, .85, .62)[i]
    x = bp(pink(r, secs(d), -.8), 600, 2500, 1) * env([(0, 0), (.02, 1), (d * .4, .4), (d, 0)], d)
    for k in range((8, 14, 5, 18)[i]): add(x, click(r, r.uniform(700, 1700), r.uniform(.3, .9)), r.uniform(0, d * .85), (1.2, .8, 1.8, .6)[i])
    return x


@fx("sublet_keys", CRAB, "You drove under him. Keys jingle: 'Follow me!' And then he follows you.", 3, -18.5, 1, 800, 3, prio="high", real=((.7, 1.5), (600, 2700), (0, .9), (.03, 1.3), "a caretaker with every key in town"), note="When he starts following the car")
def _(r, i):
    x = np.zeros(secs(1.25))
    add(x, keys(r, .42, 15, (1, 1.07, .95)[i]), 0, 1.1)
    for k, m in enumerate(((76, 81, 85), (74, 78, 83), (78, 81, 86))[i]): add(x, vibes(m, .6, .6, 3), .12 + .09 * k, .45)
    add(x, speak(r, chatter((3, 4, 3)[i], i + 2, .4, .10, .10), lambda r, w, h, d: agent(r, w, h, d, 1, 214)), .46, .9)
    return x


@fx("sublet_runs_over", CRAB, "The camper van runs somebody over. He apologizes with a brochure.", 5, -21, 3, 150, 6, real=((.2, .7), (200, 1900), (0, .1), (.03, .6), "a shopping cart against a surfer"), note="At most every 0.2 s")
def _(r, i):
    f = (1, 1.12, .92, 1.2, 1.05)[i]
    x = np.zeros(secs(.6))
    add(x, _thunk(r, .25, 1.4 * f), 0, 1.1); add(x, modes(np.array([330, 520, 830]) * f, [.08, .06, .04], [1, .7, .4], .2, .0007), 0, 1.2)
    if i % 2: add(x, squeak(r, [(0, 540 * f), (.09, 380 * f)], .1, .3, 1300), .05, .5)
    else: add(x, _flap(r, 1.3, .16), .10, .9)
    return x


@fx("sublet_pot", CRAB, "The neighbors throw a flowerpot. It was a nice geranium.", 6, -21.5, 3, 120, 6, often=True, real=((.2, .7), (380, 2600), (0, .06), (.03, .6), "a flowerpot from the fourth floor"), note="When it lands")
def _(r, i):
    f = 2 ** ((i * 5 % 6) / 9 - .25)
    x = np.zeros(secs(.6))
    add(x, pot(r, f), 0, 1.0)
    if i % 2: add(x, bp(foam(r, secs(.2), 80), 300, 1300) * np.exp(-tline(.2) / .05), .02, 1.2)
    if i % 3 == 0: add(x, modes([980 * f, 1600 * f], [.05, .03], [1, .5], .1, .0004), .20, .6)
    return x


# ================================================================ the Grand Hotel, the flatmates and the parcel

@fx("sublet_hotel", CRAB, "Check-in at the Grand Hotel. The bell, the revolving door, thirty guests, full cheeks, and check-out through the laundry chute.", 1, -16, 1, 0, 0, prio="high", real=((3.6, 4.8), (300, 2300), (0, 3.9), (.05, 4.2), "a hotel lobby during a fire drill"), note="On frame 1 of check_in. In from 0.5 s, full at 2.0 s, out at 3.5 s. sublet_chute goes with each guest")
def _(r, i):
    d = 4.4
    x = np.zeros(secs(d))
    for at in (.02, .22): add(x, modes([1568, 3136, 2350], [.35, .15, .1], [1, .3, .3], .5, .0003), at, .9)                   # ding ding
    t = tline(1.6)
    door = np.abs(np.sin(phase(glide([(0, 1.0), (1.0, 5.5), (1.6, 2.0)], 1.6)))) ** 3
    add(x, bp(pink(r, len(t), -.6), 250, 1300) * door * env([(0, 0), (.1, 1), (1.4, 1), (1.6, 0)], 1.6), .45, 2.0)
    for k in range(16): add(x, _flap(r, r.uniform(.8, 1.2), .08), .5 + 1.35 * (k / 16), .7); add(x, plop(r, 250 * 1.05 ** k, .07, .8), .54 + 1.35 * (k / 16), .7)
    add(x, squeak(r, [(0, 240), (1.2, 720)], 1.25, .25, 1000), 2.0, .55); add(x, agent(r, [(0, "m"), (1.2, "m")], [(0, .8), (1.2, 1.9)], 1.25), 2.05, .7)      # he holds them in
    add(x, creak(r, 1.2, [(0, 40), (1.2, 150)], (300, 660, 1250)), 2.1, .7)
    add(x, _pop(r, .6), 3.5, 2.4); add(x, whoosh(r, .6, 300, 1500, .15, 1.1, -.7), 3.5, 1.5)
    add(x, modes([1568, 3136, 2350], [.35, .15, .1], [1, .3, .3], .5, .0003), 3.85, .7)
    return x


@fx("sublet_chute", CRAB, "A guest leaves through the laundry chute, without the towels.", 6, -22, 4, 80, 6, often=True, real=((.25, .8), (350, 2300), (0, .3), (.03, .7), "a surfer in a pneumatic tube"), note="In 3D on each one, at most every 0.12 s")
def _(r, i):
    f = 2 ** ((i * 5 % 6) / 8 - .3)
    x = np.zeros(secs(.7))
    add(x, _pop(r, 1.2 * f), 0, 1.2); add(x, whoosh(r, .3, 400, 1700, .2, 1.3, -.6), 0, .8)
    l = (.32, .4, .26)[i % 3]
    add(x, say(r, [(0, "u"), (l, "aio"[i % 3])], [(0, 230 * f), (l * .5, 460 * f), (l, 300 * f)], [(0, 0), (.02, 1), (l * .7, .7), (l, 0)], l, 1.15, .12), .04, .9)
    return x


@fx("sublet_pinch", CRAB, "A flatmate pinches somebody: a teapot, a boot or a bucket. Tik!", 5, -22.5, 3, 120, 7, often=True, real=((.1, .5), (350, 2700), (0, .1), (.02, .4), "a clothes peg with a temper"), note="At 0.23 s of Flatmate_Pinch")
def _(r, i):
    f = (1, 1.19, .87, 1.3, 1.08)[i]
    x = np.zeros(secs(.45))
    add(x, modes(np.array([760, 1240, 1990]) * f, [.05, .035, .02], [1, .8, .5], .1, .0003), 0, 1.2); add(x, shell(r, 1.5 * f, .15), (.012, .03, .012, .045, .02)[i], (.8, .5, .8, .4, .6)[i])
    if i % 3 == 0: add(x, modes([1180, 2360], [.18, .08], [1, .3], .3, .0004), .015, .6)                    # the teapot
    elif i % 3 == 1: add(x, _thunk(r, .15, 1.9), .01, .7)                                                 # the boot
    else: add(x, metal(r, 480 * f, 1700 * f, 5, .16, .30, .0006), .01, 1.8)                                        # the bucket
    return x


@fx("sublet_posts", CRAB, "Worldwide shipping. He tapes his own mouth shut and drills himself into the ground.", 1, -18, 1, 0, 3, prio="high", real=((1.2, 1.9), (250, 2300), (.2, 1.5), (.03, 1.6), "a parcel that packs itself"), note="On frame 1 of ship. Tape at 0.30 s, the drill runs from 0.70 to 1.50")
def _(r, i):
    x = np.zeros(secs(1.62))
    add(x, agent(r, [(0, "a"), (.24, "e")], [(0, 1.1), (.24, 1.5)], .26), .02, .8)
    t = tline(.34)
    add(x, bp(white(r, len(t)), 700, 2900, 1) * (.5 + .5 * np.sin(TAU * 62 * t)) * env([(0, 0), (.02, .7), (.32, 1), (.34, 0)], .34), .28, 1.0); add(x, click(r, 1300), .62, 1.0)      # krrrrk
    add(x, agent(r, [(0, "m"), (.5, "m")], [(0, 1.5), (.2, 1.8), (.5, 1.3)], .5), .68, .45)
    t = tline(.85)
    add(x, lp(np.tanh(2 * np.sin(phase(glide([(0, 60), (.3, 150), (.85, 95)], .85)))), 1300) * env([(0, 0), (.08, 1), (.7, .8), (.85, 0)], .85), .70, .8); add(x, bp(foam(r, secs(.85), 90), 300, 1600) * env([(0, 0), (.2, 1), (.85, .1)], .85), .70, 1.5)
    return x


@fx("sublet_digs", CRAB, "Something is coming up under them. It's insured.", 1, -20, 1, 0, 3, prio="high", real=((.45, .7), (150, 1700), (.1, .55), (.02, .5), "a mole with a deadline"), note="In 3D where he comes out, 0.5 s before he does")
def _(r, i):
    d = .5
    t = tline(d)
    return lp(np.tanh(2 * np.sin(phase(glide([(0, 80), (d, 190)], d)))), 1300) * env([(0, .2), (d * .9, 1), (d, 0)], d) * .7 + 1.5 * bp(foam(r, len(t), 110), 280, 1500) * env([(0, .2), (d * .9, 1), (d, 0)], d)


@fx("sublet_delivered", CRAB, "BAM! A parcel for everybody within fourteen metres. No signature required.", 2, -15.5, 1, 0, 3, prio="high", real=((1.2, 2.2), (130, 1800), (0, .9), (.1, 1.8), "a wardrobe delivered from below"), note="On burst of ship. He lands 0.58 s later", hits=(.58,))
def _(r, i):
    f = (1, 1.08)[i]
    x = np.zeros(secs(1.8))
    add(x, quake(r, .9, f), 0, 1.5); add(x, _pop(r, .5), 0, 2.0); add(x, crunch(r, .3, 80, 400, 2200), 0, 1.3); add(x, bp(foam(r, secs(.8), 60), 300, 1700) * np.exp(-tline(.8) / .25), .02, 1.1)
    add(x, house(r, .85 * f, .7), .58, 2.2); add(x, _thunk(r, .4, .95), .58, 1.3); add(x, keys(r, .2, 6), .66, .4)
    add(x, modes([1568, 3136, 2350], [.35, .15, .1], [1, .3, .3], .5, .0003), 1.05, .7)
    return x


# ================================================================ knocked out and back

@fx("sublet_knocked", CRAB, "Sublet is knocked out. He slips inside, the house drops, and the shutter comes down: NO VACANCY.", 1, -16.5, 1, 0, 0, prio="high", real=((1.3, 2.2), (180, 2000), (.3, 1.2), (.05, 1.7), "a shop that closes in a hurry"), note="On frame 1 of knocked_out. The house lands at 0.62 s, the shutter shuts at 0.90 s", hits=(.62,))
def _(r, i):
    x = np.zeros(secs(1.9))
    add(x, agent(r, [(0, "o"), (.2, "a"), (.42, "u")], [(0, 1.2), (.2, 1.8), (.42, .8)], .45), .03, .9); add(x, plop(r, 210, .16, .9), .40, .9)
    add(x, house(r, .85, .7), .62, 2.0); add(x, quake(r, .6, 1.1), .62, .9)
    add(x, ratchet(r, .24, 14, 1200), .67, 1.2); add(x, modes([380, 610, 980, 1500], [.12, .09, .06, .04], [1, .8, .5, .3], .3, .0007), .90, 1.8)
    add(x, modes([1568, 2350], [.18, .08], [1, .3], .3, .0004), 1.28, .5); add(x, keys(r, .18, 4), 1.42, .35)
    return x


@fx("sublet_revives", CRAB, "The shutter goes up. Under new management, and it's him again.", 1, -18, 1, 0, 0, prio="high", real=((1.1, 2.0), (350, 2300), (0, 1.4), (.03, 1.7), "a kiosk at six in the morning"), note="On frame 1 of revive. The shutter is open at 0.40 s")
def _(r, i):
    x = np.zeros(secs(1.75))
    add(x, ratchet(r, .36, 16, 1300), .03, 1.4); add(x, modes([420, 680, 1090], [.08, .06, .04], [1, .7, .4], .2, .0006), .40, 1.3)
    for k in range(6): add(x, shell(r, (1, 1.12, .94)[k % 3]), .58 + .08 * k, .7)
    add(x, speak(r, chatter(4, 2, .5, .10, .14), lambda r, w, h, d: agent(r, w, h, d, 1, 212)), 1.02, .62)
    return x
