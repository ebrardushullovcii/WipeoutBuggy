"""The last eight car weapons, Kraken and Dance floor. Their places in the mix:

  flamingo       a hollow plastic tock, 600 Hz to 1.4 kHz, and a leak of air
  saw wheels     a thin singing ring, 1.8 to 2.6 kHz, very quiet
  frost exhaust  a sneeze: a gasp and a burst, 700 Hz to 2 kHz, ice on top
  laser          two small ants hum a fifth, 900 Hz and 1.35 kHz
  sunscreen      a pump bottle: squish, 300 to 800 Hz
  lightning link purring, 100 to 300 Hz, with sparks on top
  ghost cars     a wavering 'woo', 350 to 700 Hz
  roof tower     a pop and a baby's giggle, 700 Hz to 1.8 kHz"""
from effects import *
from effects import _thunk, _pop, _flap, _caw
from band import organ, hat
from bosses import giant, quake
from pets import bark, chain
from towers import arc
from towers2 import sizzle
from weapons import rubber, tuba, whistle

W, S = "Weapons", "Super weapons"
BEAT = 60 / 160


# ================================================================ inflatable flamingo

@fx("flamingo_peck", W, "Inflatable flamingo: a peck with a hollow plastic beak, and he loses some air.", 9, -28, 3, 90, 7, often=True,
    real=((.25, .7), (400, 2300), (.1, .32), (.02, .5), "a plastic bottle on somebody's head"), note="On frame 1 of Neck_Peck, the beak hits on frame 7", hits=(.25,))
def _(r, i):
    x = np.zeros(secs(.58))
    f = 640 * 2 ** ((i * 4 % 9) / 8)
    q = (1, .8, 1.25, .9, 1.1, 1.4, .75, 1.2, .95)[i]
    add(x, squeak(r, [(0, 480 * q), (.14, 760 * q)], .15, .35, 1300 * q), .02, (.22, .1, .3, .05, .26, .14, .32, .08, .2)[i])
    add(x, modes([f, f * 1.48, f * 2.31, f * 3.1], [.07, .05, .03, .02], [1, .7, .4, .2], .14, .0005), .25, 1.4)
    s = svf(pink(r, secs(.24), -.3), glide([(0, 2300), (.24, 1300)], .24), 2.2)[1] * env([(0, 1), (.24, 0)], .24, 1.4)
    add(x, s, .27, (.28, .16, .4, .22, .12, .34, .2, .45, .25)[i])
    if i % 3 == 0: add(x, _pop(r, 1.6), .25, .25)
    return x


@fx("flamingo_pump", W, "Inflatable flamingo: the foot pump brings the air back.", 4, -31, 1, 1500, 6, real=((.4, 1.2), (300, 2300), (0, .9), (.03, 1.0), "a foot pump on a beach"), note="About every 6th peck")
def _(r, i):
    x = np.zeros(secs(1.0))
    for k in range((3, 2, 3, 4)[i]):
        add(x, svf(pink(r, secs(.16), -.4), glide([(0, 600), (.16, (1700, 2000, 1500, 1850)[i])], .16), 2.5)[1] * np.sin(np.pi * tline(.16) / .16), (.28, .33, .25, .20)[i] * k, 1.0)
        q = (1, 1.2, .85, 1.1)[i]
        add(x, squeak(r, [(0, 700 * q), (.05, 520 * q)], .06, .3, 1200 * q), (.28, .33, .25, .20)[i] * k + .17, (.3, .3, .2, .28)[i])
    return x * env([(0, 1), ((.66, .60, .86, .86)[i], 1), ((.80, .72, 1.0, .98)[i], 0), (1.0, 0)], 1.0)


# ================================================================ saw wheels

@fx("saw_loop", W, "Saw wheels: four dizzy saw fish spin in the hubs. One loop for all four.", 1, -32, 1, loop=True, often=True, note="Pitch 0.6 standing, 1.0 at 15 m/s, 1.2 at most. Silent when the car stands still for 1 s")
def _(r, i):
    d = 3.0
    t = tline(d)
    x = np.zeros(len(t))
    for k, f in enumerate((587, 659, 784, 880)):                   # D E G A: four blades, one chord
        f = round(f * d) / d
        rate = round((2.67 + .33 * k) * d) / d
        w = .5 + .5 * np.sin(TAU * rate * t + k)
        x += (np.sin(TAU * f * t + 1.4 * np.sin(TAU * rate * t)) * .35 + .5 * np.sin(TAU * 3 * f * t + 2 * np.sin(TAU * rate * t)) * w ** 2) * (.4 + .6 * w)
    x += .7 * loop_of(lambda s: svf(pink(r, secs(s), -.3), 2100, 5)[1], d, .3) * (.6 + .4 * np.sin(TAU * 8 * t))
    for k in range(6): add_wrapped(x, lp(say(r, [(0, "u"), (.18, "@")], [(0, 300), (.06, 380), (.18, 280)], [(0, 0), (.02, 1), (.18, 0)], .18, 1.3, .1, trill=.5, trill_hz=15), 1500), k * d / 6 + r.uniform(0, .2), .35)      # blub
    return x


@fx("saw_hit", W, "Saw wheels: zing, a surfboard is two surfboards now.", 8, -30, 3, 80, 8, often=True,
    real=((.12, .5), (500, 3000), (0, .05), (.02, .4), "a hand saw plucked with a thumb"))
def _(r, i):
    d = .38
    t = tline(d)
    f = 720 * 2 ** ((i * 3 % 8) / 9)
    x = np.sin(phase(f * (1 + .10 * np.exp(-t / .05)) * (1 + .03 * np.sin(TAU * 17 * t)))) * np.exp(-t / .08) + .35 * np.sin(phase(2.76 * f * np.ones(len(t)))) * np.exp(-t / .05)
    x += .8 * modes([310, 520], [.05, .03], [1, .5], d, .0008)
    return x + .5 * bp(white(r, len(t)), 700, 2600, 1) * np.exp(-t / .012)


# ================================================================ frost exhaust

@fx("frost_sneeze", W, "Frost exhaust: the snowman with a cold. Ah... ah... tschoo.", 7, -26, 1, 500, 6, often=True,
    real=((.7, 1.4), (500, 2700), (.35, .8), (.05, 1.1), "a sneeze at the North Pole"), note="On frame 1 of Snowman_Sneeze, the blast is on frame 11", hits=(.42,))
def _(r, i):
    x = np.zeros(secs(1.15))
    f = (260, 290, 235, 275, 310, 250, 300)[i]
    add(x, lp(say(r, [(0, "a"), (.12, "a")], [(0, f), (.12, f * 1.3)], [(0, 0), (.05, .7), (.12, 0)], .12, 1.15, .6), 4000), .02, .40)
    add(x, lp(say(r, [(0, "a"), (.18, "a")], [(0, f * 1.2), (.18, f * 1.8)], [(0, 0), (.08, .8), (.18, .2)], .19, 1.15, .7), 4000), .20, .55)
    b = svf(white(r, secs(.6)), glide([(0, 2300), (.1, 1500), (.6, 800)], .6), 1.4)[1] * env([(0, 0), (.012, 1), (.12, .6), (.6, 0)], .6, 1.2)
    add(x, b, .42, .9)
    add(x, lp(say(r, [(0, "i"), (.10, "u"), (.22, "u")], [(0, f * 2.0), (.06, f * 2.4), (.22, f * 1.3)], [(0, 0), (.01, 1), (.14, .7), (.22, 0)], .22, 1.15, .5), 4000), .42, .8)
    add(x, glitter(r, .6, 8, (2900, 3300, 2700, 3500, 3100, 3700, 2800)[i]), .46, .55)
    return x


@fx("frost_break", W, "Frost exhaust: the ice block around a surfer bursts.", 5, -26, 2, 120, 8, real=((.3, .9), (700, 3500), (0, .1), (.03, .7), "a big ice cube on tiles"), note="On frame 4 of Ice_Burst")
def _(r, i):
    d = .7
    x = shards(r, d, 20, 800 * (1, 1.1, .92, 1.2, 1.05)[i], 3700, .11, .15) * .5
    return x + 1.4 * bp(white(r, secs(d)), 450, 2600, 1) * np.exp(-tline(d) / .014)


# ================================================================ laser headlights

@fx("laser_loop", W, "Laser headlights: two ants and a magnifying glass. The beam while it's on.", 1, -31, 1, loop=True, often=True, note="Fade in 0.08 s, out 0.15 s. Level 5: a second one at pitch 1.12")
def _(r, i):
    d = 3.0
    t = tline(d)
    x = np.zeros(len(t))
    for f, a in ((880, 1), (1319, .7), (440, .5)):                 # two ants hum in fifths
        f = round(f * d) / d
        x += a * (np.sin(TAU * f * t + 1.6 * np.sin(TAU * 6 * t)) + .3 * np.sin(TAU * 2 * f * t + 1.6 * np.sin(TAU * 6 * t)))
    x *= .30 * (.85 + .15 * np.sin(TAU * 13 * t))
    return x + .30 * loop_of(lambda s: sizzle(r, s, 600), d, .3)


@fx("laser_burn", W, "Laser headlights: a surfer gets a spot of sun on the seat of the shorts.", 6, -29, 3, 90, 9, often=True, real=((.2, .7), (600, 3300), (0, .1), (.03, .5), "a drop of water on a hot plate"))
def _(r, i):
    f = (1, 1.2, .85, 1.35, .95, 1.1)[i]
    x = np.zeros(secs(.5))
    add(x, sizzle(r, .42) * env([(0, 0), (.015, 1), (.42, 0)], .42, 1.6), 0, .8)
    t = tline(.12)
    add(x, np.sin(phase(f * (1700 - 6500 * t))) * np.exp(-t / .03), 0, .9)
    return x


# ================================================================ sunscreen slick

@fx("slick_loop", W, "Sunscreen slick: the vampire pumps for his life. One loop while the trail is on.", 1, -31, 1, loop=True, often=True, note="With Count_Pump: 1 s per clip, the plunger is down on frames 3, 11 and 19")
def _(r, i):
    d = 3.0
    x = np.zeros(secs(d))
    for k in range(9):
        at = k // 3 + (2, 10, 18)[k % 3] / 24
        f = (1, 1.12, .94, 1.06, .9, 1.16, 1.02, .97, 1.1)[k]
        add_wrapped(x, squeak(r, [(0, 330 * f), (.05, 250 * f)], .06, .4, 800), at - .05, .35)
        t = tline(.16)
        add_wrapped(x, np.sin(phase(f * (300 + 420 * np.maximum(lp(white(r, len(t)), 60) * 9, 0)))) * np.sin(np.pi * t / .16) ** .7, at, .7)     # squish
        add_wrapped(x, bp(foam(r, secs(.16), 220), 400, 2300) * np.sin(np.pi * tline(.16) / .16), at, .55)
        add_wrapped(x, plop(r, 420 * f, .07, .5), at + .20, .7)    # splat
    for k in (1.35, 2.6):                                          # a drop of sun: 'hss'
        add_wrapped(x, bp(white(r, secs(.18)), 1500, 3900) * env([(0, 0), (.03, 1), (.18, 0)], .18), k, .14)
    return x


@fx("slick_slip", W, "Sunscreen slick: a surfer's feet leave without him.", 7, -27, 3, 110, 9, often=True,
    real=((.5, 1.1), (300, 2200), (.05, .75), (.03, .9), "a banana peel, in a cartoon"), note="On frame 1 of Surfer_Slip, he lands on frame 15", hits=(.58,))
def _(r, i):
    x = np.zeros(secs(.85))
    f = 2 ** ((i * 3 % 7) / 9 - .2)
    add(x, squeak(r, [(0, 620 * f), (.10, 1250 * f), (.18, 900 * f)], .18, .15, 1700), 0, .55)
    add(x, whistle([(0, 560 * f), (.2, 1100 * f), (.38, 640 * f)], .38, .06, .01, r) * env([(0, 0), (.1, 1), (.38, 0)], .38), .16, .28)
    add(x, rubber(r, 170 * f, .25, .15, .09, .4), .58, 1.1); add(x, bp(white(r, secs(.08)), 300, 1700, 1) * np.exp(-tline(.08) / .01), .58, 1.1)
    return x


# ================================================================ lightning link

def purr(r, d, f=26):
    n = int(round(f * d))
    x = np.zeros(secs(d))
    for k in range(n):
        add_wrapped(x, modes([118, 236, 390, 560], [.03, .022, .015, .01], [1, .8, .5, .3], .05, .0020), k * d / n + r.uniform(0, .003), r.uniform(.7, 1.1) * (1 if (k * 2 // n) % 2 == 0 else .7))
    return x


@fx("link_loop", W, "Lightning link: a charged cat, purring down the wire. One loop for all links.", 1, -31, 1, loop=True, often=True, note="While at least one tower is linked. Louder by 1 dB per tower")
def _(r, i):
    d = 3.0
    x = 1.1 * purr(r, d)
    for k in range(10):
        l = r.uniform(.05, .14)
        add_wrapped(x, arc(r, l, 120, 1900) * np.sin(np.pi * tline(l) / l), k * d / 10 + r.uniform(0, .2), .30)
    for k in range(3):                                             # sparks that look like mice
        add_wrapped(x, squeak(r, [(0, 2300), (.03, 2900), (.05, 2500)], .05, .1, 2900), k * 1.0 + r.uniform(0, .7), .16)
    return x


@fx("link_zap", W, "Lightning link: somebody walked into the wire. X-ray.", 8, -28, 3, 90, 7, often=True, real=((.2, .7), (300, 2600), (0, .06), (.03, .5), "a door handle in winter, much worse"))
def _(r, i):
    x = np.zeros(secs(.5))
    f = 2 ** ((i * 3 % 8) / 9 - .3)
    add(x, bp(white(r, secs(.05)), 600, 2900, 1) * np.exp(-tline(.05) / .005), 0, 2.4)
    add(x, arc(r, .34, 105 * f, 1700 * f, 1.0) * env([(0, 1), (.25, .7), (.34, 0)], .34), .005, 1.0)
    t = tline(.3)
    add(x, np.sin(phase(f * 520 * (1 + .3 * np.sign(np.sin(TAU * 29 * t))))) * env([(0, 1), (.3, 0)], .3), 0, .22)
    return x


@fx("link_cat", W, "Lightning link: 'mrrow'. Do not pet.", 5, -28, 1, 5000, 6, real=((.3, 1.1), (500, 2300), (0, .7), (.03, .9), "a cat with opinions"), note="When a new tower is linked, and now and then")
def _(r, i):
    d = (.55, .7, .42, .62, .8)[i]
    f = (420, 380, 520, 460, 400)[i]
    x = say(r, [(0, "m"), (.10, "i"), (d * .5, "a"), (d, "u")], [(0, f * .8), (d * .3, f * 1.6), (d * .6, f * 1.4), (d, f * .8)], [(0, 0), (.06, .8), (d * .5, 1), (d, 0)], d, 1.5, .10, .01, trill=(.5, 0, .3, 0, .4)[i], trill_hz=27)
    return lp(peak_eq(x, 1500, 5, 1.5), 4600, 1)


# ================================================================ ghost cars

def spook(r, d, points, v=1.0):
    t = tline(d)
    f = glide(points, d) * (1 + .022 * np.sin(TAU * 5.5 * t))
    x = np.sin(phase(f)) + .25 * np.sin(phase(2 * f)) + .5 * svf(pink(r, len(t), -.4), f, 9)[1]
    return x * v


@fx("ghost_start", W, "Ghost cars: a bed sheet comes down on nothing, and drives off.", 4, -26, 1, 600, 5, real=((.8, 1.7), (250, 1700), (0, 1.1), (.05, 1.4), "a sheet, and somebody under it"), note="On frame 1 of Ghost_Appear")
def _(r, i):
    x = np.zeros(secs(1.35))
    f = (1, 1.12, .9, 1.2)[i]
    add(x, whoosh(r, .5, 250, 1300, .6, 1.2, -.8), 0, .9); add(x, _flap(r, .9, .22), .30, .9)
    add(x, spook(r, .85, [(0, 330 * f), (.3, 620 * f), (.85, 420 * f)]) * env([(0, 0), (.15, 1), (.85, 0)], .85), .42, .55)
    return x


@fx("ghost_loop", W, "Ghost cars: the ghosts drive two seconds behind you. One loop for all.", 1, -33, 1, loop=True, often=True, note="In 3D on the closest ghost")
def _(r, i):
    d = 4.0
    t = tline(d)
    x = np.zeros(len(t))
    for f0, a, ph in ((440, 1, 0), (659, .6, 2)):
        f = round(f0 * d) / d
        q = TAU * f * t + 9 * np.sin(TAU * .5 * t + ph) + .7 * np.sin(TAU * 5.5 * t)
        x += a * (np.sin(q) + .25 * np.sin(2 * q)) * (.6 + .4 * np.sin(TAU * .5 * t + ph))
    x = .4 * x
    for k in range(8): add_wrapped(x, _flap(r, .9, .2), k * .5 + r.uniform(0, .1), .35)
    n = 108                                                        # a very polite engine under the sheet
    for k in range(n): add_wrapped(x, modes([150, 300], [.03, .02], [1, .5], .05, .003), k * d / n, .16)
    return x


@fx("ghost_boo", W, "Ghost cars: 'boo!' And everybody around jumps.", 7, -27.5, 2, 200, 7, often=True, real=((.25, .7), (250, 1700), (0, .4), (.03, .5), "a child under a sheet"), note="On frame 6 of Ghost_Boo, or at Boo_Pop")
def _(r, i):
    d = (.34, .40, .30, .46, .36, .32, .5)[i]
    f = (250, 280, 230, 300, 265, 320, 240)[i]
    x = say(r, [(0, "m"), (.03, "u"), (d, "u")], [(0, f * .9), (.08, f * 1.5), (d, f * 1.05)], [(0, 0), (.03, 1), (d * .7, .8), (d, 0)], d, 1.2, .3, .01)
    y = np.zeros(secs(d + .15))
    add(y, lp(x, 3000), 0); add(y, spook(r, d, [(0, f * 2), (.1, f * 3), (d, f * 2)]) * env([(0, 0), (.05, 1), (d, 0)], d), 0, .25)
    add(y, _flap(r, 1.1, .12), 0, .5)
    return y


# ================================================================ roof tower

@fx("baby_fire", W, "Roof tower: the pacifier pops out, somebody gets it, and the baby giggles.", 8, -27, 2, 250, 7, often=True,
    real=((.5, 1.1), (500, 2700), (.1, .8), (.02, .9), "a cork and a very happy baby"), note="On frame 1 of Baby_Fire, the shot is on frame 6. The hit uses the big tower's own sound at half volume and pitch 1.4", hits=(.21,))
def _(r, i):
    x = np.zeros(secs(.85))
    f = (520, 580, 470, 610, 550, 500, 640, 460)[i]
    add(x, lp(say(r, [(0, "m"), (.18, "m")], [(0, f * .8), (.18, f * 1.3)], [(0, .2), (.15, 1), (.18, 0)], .18, 1.8, .1), 2300), .01, .35)
    add(x, plop(r, 430 * f / 520, .08, 2.6), .21, 1.5); add(x, _pop(r, 1.5), .21, .7)
    for k in range(2 + i % 3):
        add(x, lp(say(r, [(0, "@"), (.08, "i")], [(0, f), (.03, f * 1.45), (.09, f * 1.1)], [(0, 0), (.012, 1), (.06, .6), (.09, 0)], .09, 1.95, .22), 5500), .36 + .115 * k, .75)
    return x


@fx("baby_babble", W, "Roof tower: the baby talks to the surfers. About every 8 s.", 6, -29, 1, 5000, 7, real=((.3, 1.2), (500, 2700), (0, .9), (.03, 1.0), "a baby in a shopping trolley"))
def _(r, i):
    f = (480, 540, 440, 580, 500, 520)[i]
    seq = ("babu", "dada", "aio", "uba", "oaoa", "ei")[i]
    vow = [c for c in seq if c in "aeiou"]
    x = np.zeros(secs(.2 * len(vow) + .25))
    for k, c in enumerate(vow):
        q = f * r.uniform(.9, 1.35)
        add(x, lp(say(r, [(0, "m"), (.04, c), (.17, c)], [(0, q * .9), (.07, q * 1.25), (.17, q)], [(0, 0), (.03, .9), (.12, .8), (.17, 0)], .17, 1.9, .12), 5000), .19 * k)
    return x


# ================================================================ Kraken

@fx("kraken_dog", S, "Kraken: 'walk the dog'. A dachshund as long as a bus flies out, gallops through the crowd and is reeled in.", 7, -23, 3, 160, 6, often=True,
    real=((1.6, 2.2), (150, 2100), (.3, 1.4), (.05, 1.7), "a yo-yo, a very big dog and its chain"), note="On frame 1 of Kraken_WalkTheDog. He lands on frame 15 and is reeled in from frame 36", hits=(.47,))
def _(r, i):
    d = 1.95
    x = np.zeros(secs(d))
    f = 2 ** ((i * 3 % 7) / 7 - .4)
    add(x, splash(r, 1.3, .4, .8), .02, (.30, .5, .2, .4, .15, .55, .35)[i])
    add(x, chain(r, .45, 70), .05, .35)
    add(x, _thunk(r, .5, 1.05 * f), .47, 1.3); add(x, rubber(r, 95 * f, .35, .1, .12, .5), .47, .9)
    add(x, bark(r, 175 * f, .20, 1, .80), .52, 1.1)
    if i % 3 != 1: add(x, bark(r, 190 * f, .17, 1, .80), .80 + .04 * (i % 4), .8)
    for k in range(5): add(x, lp(white(r, secs(.07)), 900) * np.exp(-tline(.07) / .012), .60 + .13 * k, .8); add(x, _thunk(r, .15, 1.7 * f), .60 + .13 * k, .35)      # paws
    t = tline(.45)
    add(x, np.sin(phase(glide([(0, 240 * f), (.45, 620 * f)], .45))) * env([(0, 0), (.1, 1), (.45, 0)], .45), 1.18, .22)      # zzzip
    add(x, chain(r, .45, 95), 1.18, .5)
    add(x, plop(r, 200 * f, .15, .5), 1.72, .7)
    return x


@fx("kraken_paper", S, "Kraken: the octopus turns a page. 'Nothing unusual.'", 3, -26, 1, 6000, 4, real=((.7, 1.7), (120, 2700), (0, 1.2), (.05, 1.5), "a very large man with a newspaper"), note="Now and then, with KrakenKennel_Read")
def _(r, i):
    x = np.zeros(secs(1.4))
    f = (92, 82, 104)[i]
    add(x, giant(r, [(0, "m"), (.55, "m")], [(0, f), (.25, f * (1.3, .9, 1.5)[i]), (.55, f * .8)], [(0, 0), (.08, 1), (.4, .7), (.55, 0)], .55), 0, 1.0)
    p = np.abs(wobble(r, secs(.6), 38)) * bp(white(r, secs(.6)), 700, 3600, 1) * env([(0, 0), (.15, .5), (.35, 1), (.42, .2), (.6, 0)], .6)
    add(x, p, .65, .42)
    return x


# ================================================================ Dance floor

@fx("dance_drop", S, "Dance floor: the bass drops. It is a fish, nine metres long.", 4, -18.5, 1, 1000, 0, prio="high",
    real=((2.2, 3.1), (60, 1100), (.4, .7), (.1, 2.6), "a sub-bass and a wet mattress"), note="On frame 1 of Bass_Drop, he hits the floor on frame 16. Every 3 s is exactly two bars of the battle music, so keep it on the bar", hits=(.5,))
def _(r, i):
    d = 2.7
    x = np.zeros(secs(d))
    add(x, whistle([(0, (980, 1240, 800, 1400)[i]), (.5, (260, 340, 220, 390)[i])], .5, .06, .01, r) * env([(0, .2), (.5, 1)], .5), 0, .22)
    t = tline(1.3)
    f = float(hz((28, 31, 33, 35)[i]))                             # E G A B, tuned to the music
    add(x, (np.sin(phase(f * (1 + 2.6 * np.exp(-t / .05)))) + .55 * np.sin(phase(2 * f * (1 + 1.6 * np.exp(-t / .04)))) + .25 * np.sin(phase(4 * f * (1 + .8 * np.exp(-t / .03))))) * np.exp(-t / .38), .5, 1.6)
    add(x, bp(white(r, secs(.3)), 180, 1700, 1) * np.exp(-tline(.3) / .035), .5, 1.6); add(x, splash(r, 2.0, .8, .75), .51, .5)
    for k in range((6, 5, 7, 4)[i]):                               # flop, flop: the new dance
        add(x, bp(white(r, secs(.12)), 260, 1500, 1) * np.exp(-tline(.12) / .018), 1.25 + .1875 * k, .75); add(x, rubber(r, (105, 118, 94, 132)[i] * (1, 1.12)[k % 2], .2, .05, .08), 1.25 + .1875 * k, .7)
    return x


@fx("dance_loop", S, "Dance floor: everybody copies the fish.", 1, -24, 1, loop=True, prio="high", note="3 s, two bars of the battle music. Turn the music down by 3 dB while it plays, fade out 0.2 s")
def _(r, i):
    d = 8 * BEAT
    x = np.zeros(secs(d))
    s = BEAT / 2
    for k in range(8): add_wrapped(x, kick(k), k * BEAT, .75)      # four on the floor, and no way out
    for k in range(4): add_wrapped(x, clap(k, 1, 10), (2 * k + 1) * BEAT, .9)
    for k in range(16): add_wrapped(x, hat(k, .8, .8 if k % 2 else 0), k * s, .7)
    line = (40, 52, 40, 52, 43, 55, 43, 55, 45, 57, 45, 57, 47, 50, 47, 50)
    for k, m in enumerate(line):
        t = tline(s * .85)
        f = float(hz(m))
        y = np.tanh(2 * (np.sin(phase(f * np.ones(len(t)))) + .5 * np.sin(phase(2.003 * f * np.ones(len(t))))))
        add_wrapped(x, svf(y, 300 + 1500 * np.exp(-t / .05), 1.6)[0] * np.clip((t[-1] - t) / .01, 0, 1), k * s, .42)
    for at, ns in ((0, (64, 67, 71)), (3, (64, 67, 71)), (6, (62, 67, 71)), (8, (64, 69, 72)), (11, (64, 69, 72)), (14, (62, 66, 69))):
        for n in ns: add_wrapped(x, organ(n + 12, s * 1.3, .8), at * s, .22)
    for k in range(16): add_wrapped(x, modes([float(hz((95, 98, 100, 103)[k * 5 % 4])) * 2], [.09], [1], .12, .0001), k * s, .10)
    return x
