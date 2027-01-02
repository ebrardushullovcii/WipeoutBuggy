"""Road Trip's Rush Hour and The Big Nap: Red Light Fred, Lefty, what the lands do by themselves, and the things that stand around there.
An event's sound starts with its sign: 1.7 to 3 s of warning, and then it comes past. The bosses' moves are in TripPatterns.cpp."""
from effects import *
from effects import _thunk, _pop
from band import marimba, vibes
from bosses import diesel
from enemies import honk
from loot import coins
from racing import creak, people
from trip_fresh import laugh, motor
from weapons import rubber, whistle
from weapons2 import gurgle, ratchet
from water import splash

F, L, E, T = "Road Trip: Red Light Fred", "Road Trip: Lefty", "Road Trip: what the new lands do", "Road Trip: things in the new lands"


def bell(r, f=1250, v=1.0, l=.5): return v * modes(np.array([1, 2.02, 2.97]) * f, [l, l * .5, l * .25], [1, .4, .2], l * 1.6, .0006)
def relay(r, v=1.0):
    x = np.zeros(secs(.12)); add(x, click(r, 620), 0, v); add(x, _thunk(r, .1, 2.2), .004, .5 * v); return x
def voice(r, vow, pts, d, small=.95, breath=.15, v=1.0):
    """One word of somebody: vowels spread over d, pitch as points."""
    return v * say(r, [(d * k / max(len(vow) - 1, 1), q) for k, q in enumerate(vow)] if len(vow) > 1 else [(0, vow), (d, vow)], pts, [(0, 0), (min(.04, d / 5), 1), (d * .75, .8), (d, 0)], d, small, breath)


# ---------------------------------------------------------------- Red Light Fred

@fx("trip_fred_comes", F, "Red Light Fred is on duty: a whistle, three relays, heavy boots, and his bell.", 1, -15.5, 1, 1500, 0, prio="high", real=((1.8, 4.0), (150, 2800), (0, 1.8), (.1, 3.4), "a traffic light that takes its job seriously"), note="When he appears. Carries far")
def _(r, i):
    x = np.zeros(secs(3.4)); 
    for at, l in ((.05, .30), (.46, .18)): add(x, lp(whistle([(0, 1620), (l, 1700)], l, .05, .09, r), 2400), at, .5); add(x, bp(white(r, secs(l)), 1100, 2500, 1) * env([(0, 0), (.03, 1), (l * .8, .7), (l, 0)], l), at, .4)
    for k in range(3): add(x, relay(r), .80 + .30 * k, 1.0); add(x, _thunk(r, .8, .75), .82 + .30 * k, 1.0); add(x, bell(r, 980 + 130 * k, .5, .3), .82 + .30 * k)
    add(x, voice(r, "oa", [(0, 120), (.25, 175), (.7, 105)], .7, .8, .2), 1.8, 1.1)
    for k in range(7): add(x, bell(r, 1320, .5, .18), 2.35 + .075 * k)
    return x


@fx("trip_fred_runs", F, "He crosses the street himself, and he doesn't look left or right.", 2, -17, 1, 1500, 0, prio="high", real=((.8, 2.1), (150, 2700), (0, 1.5), (.1, 1.8), "a lamp post in a hurry"), note="Before a charge")
def _(r, i):
    f = (1, 1.14)[i]; x = np.zeros(secs(1.6))
    for k in range(7): add(x, _thunk(r, .3, 1.1 + .1 * (k % 2)), .05 + .32 * (1 - .87 ** k) / .2, .6 + .07 * k); add(x, modes(np.array([340, 720]) * f, [.10, .05], [1, .5], .2, .0008), .05 + .32 * (1 - .87 ** k) / .2, .35)
    add(x, whistle([(0, 1700 * f), (.5, 2400 * f)], .5, .05, .03, r), .35, .5); add(x, voice(r, "ea", [(0, 150 * f), (.4, 230 * f)], .4, .8, .25), .85, .8)
    return x


@fx("trip_fred_red", F, "RED. Two hard knocks that mean stop, and then a clock that is in no hurry. At the end it turns green.", 2, -17, 1, 800, 0, prio="high", real=((2.0, 2.8), (200, 2800), (0, 2.3), (.1, 2.6), "a crossing you know too well"), note="2.1 s until he looks. The two knocks are the brake. The bell is the green light")
def _(r, i):
    d = 2.1; f = (1, .89)[i]; x = np.zeros(secs(2.7))
    for at in (.0, .17): q = tline(.13); add(x, relay(r), at, 1.5); add(x, _thunk(r, .3, .8), at, 1.3); add(x, lp(np.sign(np.sin(TAU * 196 * f * q)) + np.sign(np.sin(TAU * 207.6 * f * q)), 1500, 1) * env([(0, 0), (.006, 1), (.10, .9), (.13, 0)], .13), at, .42)   # STOP. And in case you didn't hear: STOP
    add(x, creak(r, .3, [(0, 120), (.3, 45)]), .33, .35)
    for k in range(7): at = .62 + .21 * k; add(x, modes(np.array([1020, 2050]) * f * (1, .84)[k % 2], [.05, .02], [1, .4], .09, .0006), at, 1.1); add(x, _thunk(r, .08, 2.4), at, .45)   # even steps, so nobody hears "faster"
    add(x, relay(r), d, 1.2); add(x, bell(r, 1480 * f, 1.1, .5), d + .02); add(x, bell(r, 1980 * f, .8, .5), d + .12)
    return x


@fx("trip_fred_blinks", F, "He has had enough of this street: all three lights at once, and his bell doesn't stop.", 1, -16, 1, 2000, 0, prio="high", real=((1.0, 2.6), (150, 2800), (0, 1.8), (.05, 2.2), "a traffic light having a day"), note="When he changes his moves")
def _(r, i):
    x = np.zeros(secs(2.1))
    for k in range(8): add(x, relay(r), .05 + .09 * k, 1.0); add(x, bell(r, (980, 1180, 1390)[k % 3], .5, .15), .05 + .09 * k)
    add(x, voice(r, "ao", [(0, 130), (.2, 210), (.8, 95)], .8, .78, .35), .75, 1.3); add(x, _thunk(r, .9, .65), 1.45, 1.2); return x


@fx("trip_fred_falls", F, "Fred is beaten: his bulbs pop one after the other, he falls over like a lamp post, and behind him everybody starts to drive.", 1, -15, 1, 3000, 0, prio="high", real=((2.0, 4.6), (150, 2800), (0, 2.6), (.1, 4.0), "the end of a long red phase"), note="When he falls")
def _(r, i):
    x = np.zeros(secs(4.1))
    for k in range(3): add(x, _pop(r, 1.5 - .2 * k), .05 + .24 * k, .8); add(x, bp(white(r, secs(.2)), 1500, 3200, 1) * np.exp(-tline(.2) / .05), .06 + .24 * k, .35)
    add(x, creak(r, .8, [(0, 90), (.8, 30)]), .7, .9); add(x, _thunk(r, 1.1, .5), 1.5, 1.4); add(x, modes([170, 365, 610, 980], [.5, .3, .2, .1], [1, .7, .5, .3], .9, .0008), 1.5, .9); add(x, bell(r, 1150, .5, .6), 1.56)
    for k, (at, f) in enumerate(((2.15, 330), (2.35, 392), (2.62, 294), (2.9, 440), (3.1, 349))): add(x, honk(r, f, .16 + .08 * (k % 2)), at, .5)
    add(x, lp(people(r, 1.2, 7, lambda q: q.uniform(0, .4), .8, 1.3), 3000), 2.5, .5); return x


# ---------------------------------------------------------------- Lefty

@fx("trip_lefty_comes", L, "Lefty hops in: a wet sock on a wooden floor, and a whimper for the other one.", 1, -15.5, 1, 1500, 0, prio="high", real=((1.8, 4.0), (150, 2600), (0, 2.6), (.05, 3.4), "a lonely sock the size of a bus"), note="When he appears. Carries far")
def _(r, i):
    x = np.zeros(secs(3.4))
    for k in range(3): at = .05 + .48 * k; add(x, rubber(r, 110 + 12 * k, .3, .5, .2, .5), at, .8); add(x, _thunk(r, .7, .7), at + .24, 1.1); add(x, bp(white(r, secs(.18)), 250, 1300, 1) * np.exp(-tline(.18) / .05), at + .24, .7)
    add(x, voice(r, "ou", [(0, 190), (.3, 290), (.8, 240), (1.3, 130)], 1.3, .8, .25), 1.6, 1.2); y = lp(voice(r, "ou", [(0, 200), (.2, 300), (.6, 150)], .6, .8, .5), 900); add(x, y, 2.72, .32); add(x, y, 2.95, .12)   # only his echo answers
    return x


@fx("trip_lefty_leaps", L, "He coils up and jumps. Somebody in there is enjoying it.", 2, -17, 1, 1500, 0, prio="high", real=((.8, 2.0), (200, 2600), (0, 1.3), (.1, 1.7), "a spring in a sock"), note="Before a leap or a charge")
def _(r, i):
    f = (1, 1.15)[i]; x = np.zeros(secs(1.6)); add(x, creak(r, .45, [(0, 40 * f), (.45, 95 * f)]), 0, .8); add(x, lp(boing(r, 120 * f, .7), 2200, 1), .46, .8); add(x, whoosh(r, .6, 350, 1900, .5), .46, .9)
    add(x, voice(r, "ui", [(0, 210 * f), (.5, 420 * f)], .5, .85, .2), .5, .9); return x


@fx("trip_lefty_snap", L, "He holds on with his toe and stretches ... and stretches ... and lets go. SNAP!", 3, -16.5, 1, 800, 0, prio="high", real=((1.6, 2.5), (150, 2600), (0, 2.0), (.1, 2.2), "a rubber band you can drive on"), note="1.7 s of stretching, then it snaps")
def _(r, i):
    f = (1, 1.18, .86)[i]; d = 1.7; t = tline(d); x = np.zeros(secs(2.4))
    p = np.interp(t, [0, .5, 1.0, 1.5, d], [210, 300, 420, 640, 690]) * f * (1 + .025 * np.sin(TAU * 7 * t)); ph = TAU * np.cumsum(p) / SR          # rubber under tension sings, and it slips a little now and then
    slip = .25 + .75 * np.clip(1.25 * np.abs(np.sin(np.pi * np.cumsum(np.interp(t, [0, d], [3.2, 9])) / SR)), 0, 1)
    add(x, lp(np.sin(ph) + .55 * np.sin(2 * ph) + .25 * np.sin(3 * ph) + .2 * svf(white(r, len(t)), p * 2, 6)[1], 2400, 1) * slip * env([(0, 0), (.1, .3), (1.6, 1), (d, 0)], d), 0, .42)
    for k in range(4): add(x, rubber(r, (150 + 45 * k) * f, .2, .3, .1, .4), .08 + .42 * k, .35)
    add(x, _thunk(r, .7, .8 * f), d, 1.2); add(x, bp(white(r, secs(.1)), 500, 2600, 1) * np.exp(-tline(.1) / .015), d, 1.2); add(x, lp(boing(r, 150 * f, .6), 2400, 1), d + .01, .8)
    return x


@fx("trip_lefty_hole", L, "He has found a hole in himself, and somebody is going to pay for it.", 1, -16, 1, 2000, 0, prio="high", real=((1.0, 2.6), (150, 2600), (0, 1.8), (.1, 2.2), "a sock that has read its own label"), note="When he changes his moves")
def _(r, i):
    x = np.zeros(secs(2.2))
    for k in range(16): add(x, bp(white(r, secs(.03)), 400, 1900, 1) * np.exp(-tline(.03) / .008), .03 + .028 * k, .7)
    add(x, voice(r, "a", [(0, 220), (.1, 330), (.35, 300)], .35, .85, .3), .6, .9); add(x, voice(r, "ao", [(0, 110), (.3, 170), (.9, 80)], .9, .75, .4), 1.0, 1.3); add(x, _thunk(r, .8, .65), 1.5, .9); return x


@fx("trip_lefty_falls", L, "Lefty is beaten. A thread comes loose, he gets shorter and shorter, and at the end there is a ball of wool and, very far away, the other sock.", 1, -15, 1, 3000, 0, prio="high", real=((2.0, 4.6), (150, 2700), (0, 3.4), (.05, 4.0), "a jumper on a nail"), note="When he falls")
def _(r, i):
    x = np.zeros(secs(4.2)); add(x, ratchet(r, 1.9, 75), .05, .7); add(x, motor(r, 1.9, [(0, 120), (1.9, 420)], .5), .05, .4); add(x, voice(r, "oi", [(0, 170), (1.9, 560)], 1.9, .9, .25), .1, .9)
    add(x, _pop(r, .8), 2.05, 1.0)
    for k in range(4): add(x, _thunk(r, .3, .9 + .2 * k), 2.15 + .55 * (1 - .6 ** k) / .4 * .6, .9 * .7 ** k)
    add(x, voice(r, "ui", [(0, 520), (.2, 640), (.5, 470)], .5, 1.5, .2), 3.3, .45)
    for k, m in enumerate((71, 67, 64)): add(x, vibes(m, .9), 3.35 + .16 * k, .35)
    return x


# ---------------------------------------------------------------- their second halves (TripSecondHalfNew.cpp)

@fx("trip_rita_shaken", "Road Trip: Rigged Rita", "Somebody rams Rita's machine in the side. Everything in it falls over, and a coin comes out.", 3, -17, 1, 300, 2, prio="high", real=((.6, 1.8), (150, 2900), (0, .9), (.02, 1.5), "a vending machine that is owed an apology"), note="Three times in her second half: left, right, left. Version 3 is the last")
def _(r, i):
    x = np.zeros(secs(1.7)); add(x, _thunk(r, .45, .7 + .05 * i), .01, 1.2); f = 210 + 25 * i; add(x, modes([f, f * 1.7, f * 2.9, f * 4.3], [.4, .25, .15, .08], [1, .7, .4, .2], .7, .0008), .01, .8)
    for k in range(6 + 2 * i): add(x, _thunk(r, .1, r.uniform(1.3, 2.2)), .12 + .06 * k + r.uniform(0, .03), .5)
    for k in range(3 + i): add(x, bell(r, 1180 * 1.12 ** k, .5, .2), .35 + .09 * k)
    add(x, coins(r, 3 + 4 * i, .2 + .2 * i, 1500, 3200), .6, .6)
    return x


@fx("trip_rita_prizes", "Road Trip: Rigged Rita", "TILT. The machine gives up and gives everything back: three prizes, and one of them squeaks.", 1, -16, 1, 2000, 0, prio="high", real=((1.4, 3.2), (200, 2900), (0, 2.2), (.03, 2.8), "a claw machine with a conscience"), note="When her three sides have been rammed")
def _(r, i):
    x = np.zeros(secs(2.9)); t = tline(.7); add(x, lp(np.sign(np.sin(TAU * np.cumsum(330 - 190 * t / .7) / SR)), 1500, 1) * env([(0, 0), (.01, 1), (.5, .7), (.7, 0)], .7), .02, .3); add(x, _thunk(r, .4, .8), .5, 1)
    for k in range(3): add(x, _pop(r, .8 + .15 * k), .75 + .2 * k, .8); add(x, marimba(67 + (0, 4, 7)[k], .5), .77 + .2 * k, .8)
    add(x, squeak(r, [(0, 600), (.12, 950), (.25, 700)], .25, .2, 1100), 1.3, .5); add(x, coins(r, 18, .9, 1400, 3200), 1.3, .7)
    for k in range(8): add(x, bell(r, (1180, 1480)[k % 2], .4, .15), 1.45 + .08 * k)
    return x


@fx("trip_fred_exam", F, "Fred takes the driving test himself: a clipboard, a pen that clicks, and a throat that is cleared for a long time.", 1, -16.5, 1, 2000, 0, prio="high", real=((1.0, 2.8), (150, 2700), (0, 2.0), (.03, 2.4), "seat belt?"), note="His second half begins")
def _(r, i):
    x = np.zeros(secs(2.5)); add(x, _thunk(r, .2, 1.5), .03, .9); add(x, bp(white(r, secs(.2)), 500, 2400, 1) * env([(0, 0), (.05, 1), (.2, 0)], .2), .15, .6)
    add(x, click(r, 1300), .5, .9); add(x, click(r, 1050), .62, .8); add(x, voice(r, "o", [(0, 115), (.18, 95)], .18, .8, .5), .85, .9); add(x, voice(r, "oa", [(0, 100), (.35, 125)], .35, .8, .5), 1.1, 1.0)
    add(x, whistle([(0, 2150), (.3, 2200)], .3, .05, .02, r), 1.6, .5); add(x, relay(r), 1.95, 1); add(x, bell(r, 1320, .8, .35), 1.97)
    return x


@fx("trip_fred_fail", F, "That was red. He writes it down, and he enjoys it.", 3, -17, 1, 800, 0, prio="high", real=((.5, 1.6), (120, 2500), (0, .9), (.02, 1.3), "minus ten points"), note="Whoever still drives when the exam's red light ends")
def _(r, i):
    x = np.zeros(secs(1.5)); t = tline(.45); f = (148, 139, 131)[i]; add(x, lp(np.sign(np.sin(TAU * f * t)) + .6 * np.sign(np.sin(TAU * f * 1.06 * t)), 1400, 1) * env([(0, 0), (.01, 1), (.4, 1), (.45, 0)], .45), .02, .35)
    for k in range(3 + i): add(x, bp(white(r, secs(.07)), 900, 2600, 1) * env([(0, 0), (.02, 1), (.07, 0)], .07), .6 + .09 * k, .6)
    add(x, _thunk(r, .15, 1.8), .95 + .05 * i, .7); add(x, voice(r, "ua", [(0, 130), (.2, 95)], .2, .8, .3), 1.05, .45)
    return x


@fx("trip_fred_green_wave", F, "Green, green, green, green: one after the other down the whole street. Fred has to sit down.", 1, -16, 1, 2000, 0, prio="high", real=((1.4, 3.2), (200, 2800), (0, 2.2), (.03, 2.8), "the one evening it worked"), note="When the exam is passed")
def _(r, i):
    x = np.zeros(secs(3.0))
    for k, m in enumerate((67, 71, 74, 79, 83)): add(x, relay(r), .03 + .2 * k, .7); add(x, bell(r, float(hz(m)) , .8, .5), .05 + .2 * k); add(x, marimba(m, .5), .05 + .2 * k, .8)
    add(x, whoosh(r, .9, 250, 1900, .6), .75, .9)
    for at, ns in ((1.15, (67, 71)), (1.35, (71, 74)), (1.6, (67, 74))): t = tline(.16); add(x, bp(sum(np.sign(np.sin(TAU * float(hz(n)) * t)) for n in ns), 380, 2600) * env([(0, 0), (.015, 1), (.13, 1), (.16, 0)], .16), at, .22)
    add(x, voice(r, "oa", [(0, 170), (.5, 90)], .5, .8, .4), 1.9, .9); add(x, _thunk(r, .5, .7), 2.35, .5)
    return x


@fx("trip_lefty_thread", L, "A loose thread. Lefty hasn't noticed, and now he has.", 1, -16.5, 1, 2000, 0, prio="high", real=((.8, 2.4), (200, 2700), (0, 1.6), (.03, 2.0), "a favourite jumper and a nail"), note="His second half begins")
def _(r, i):
    x = np.zeros(secs(2.1))
    for k in range(9): add(x, _pop(r, 1.5 + .08 * k), .03 + .085 * k, .35); add(x, bp(white(r, secs(.05)), 600, 2200, 1) * np.exp(-tline(.05) / .012), .03 + .085 * k, .6)
    add(x, rubber(r, 240, .2, .2, .15, .4), .85, .7); add(x, voice(r, "ui", [(0, 260), (.15, 420), (.4, 380)], .4, 1.2, .2), 1.1, 1.0); add(x, voice(r, "oa", [(0, 420), (.3, 250)], .3, 1.2, .2), 1.6, .8)
    return x


@fx("trip_lefty_caught", L, "The end of the thread is on your bumper. It goes tight.", 2, -17, 1, 1000, 0, prio="high", real=((.4, 1.5), (200, 2800), (0, .7), (.02, 1.2), "now drive"), note="When the car has caught the thread")
def _(r, i):
    x = np.zeros(secs(1.3)); add(x, click(r, 900), .02, .9); add(x, whoosh(r, .35, 500, 2300, .8), .03, .8); t = tline(.5); f = (196, 220)[i]; add(x, sum(np.sin(TAU * f * k * t * (1 + .02 * np.exp(-t / .05))) / k * np.exp(-t * (5 + 2 * k)) for k in (1, 2, 3, 4, 5)), .36, .8)
    add(x, voice(r, "ei", [(0, 430), (.12, 620), (.3, 560)], .3, 1.2, .2), .6, .9)
    return x


@fx("trip_lefty_row", L, "One more row of Lefty is gone: prrrp.", 6, -23, 1, 90, 2, real=((.12, .6), (250, 2600), (0, .3), (.01, .5), "somebody unzips a jumper"), note="Every nine metres with the thread on the car, so it stays small")
def _(r, i):
    x = np.zeros(secs(.5)); n = 5 + i % 3
    for k in range(n): add(x, _pop(r, 1.0 + .05 * i + .07 * k), .01 + .03 * k, .5); add(x, bp(white(r, secs(.025)), 500, 2200, 1) * np.exp(-tline(.025) / .007), .01 + .03 * k, .6)
    add(x, marimba((67, 69, 71, 74, 76, 79)[i], .25), .02 + .03 * n, .5)
    return x


@fx("trip_lefty_undone", L, "Completely unravelled. It gets faster and faster, and at the end there is only the toe.", 1, -16, 1, 2000, 0, prio="high", real=((1.2, 3.0), (200, 2800), (0, 2.0), (.03, 2.6), "a jumper, a doorknob and no patience"), note="When the whole thread is off")
def _(r, i):
    x = np.zeros(secs(2.7)); at, g = .02, .09
    while at < 1.25: add(x, _pop(r, 1.1 + .9 * at), at, .5); add(x, bp(white(r, secs(.03)), 500, 2400, 1) * np.exp(-tline(.03) / .008), at, .5); at += g; g = max(.02, g * .95)
    add(x, voice(r, "oi", [(0, 300), (.9, 760)], .9, 1.2, .2), .35, .7); add(x, rubber(r, 330, .25, .2, .15, .5), 1.32, .9); add(x, _pop(r, .7), 1.34, .9)
    for k, m in enumerate((67, 74, 79)): add(x, marimba(m, .5), 1.55 + .1 * k, .8)
    add(x, voice(r, "u", [(0, 520), (.3, 410)], .3, 1.3, .3), 1.95, .8)
    return x


@fx("trip_kite_up", "Road Trip: kite captain", "The captain pegs his kite to the ground and goes up, up and away. He has thought of everything except you.", 1, -16.5, 1, 2000, 0, prio="high", real=((1.0, 2.8), (150, 2700), (0, 2.0), (.03, 2.4), "a tent with ambitions"), note="His second half begins")
def _(r, i):
    x = np.zeros(secs(2.5))
    for k in range(3): add(x, _thunk(r, .15, 1.6), .03 + .2 * k, 1); add(x, modes([780 + 60 * k, 1610], [.12, .06], [1, .5], .2, .0006), .03 + .2 * k, .6)
    add(x, creak(r, .5, [(0, 45), (.5, 105)]), .6, .7); add(x, whoosh(r, 1.3, 250, 1900, .6), .8, 1.1)
    for k in range(9): add(x, bp(white(r, secs(.035)), 400, 1900, 1) * np.exp(-tline(.035) / .01), 1.0 + .07 * k, .6)
    add(x, voice(r, "aoi", [(0, 190), (.4, 260), (.7, 330)], .7, .9, .2), 1.35, .9)
    return x


@fx("trip_kite_peg", "Road Trip: kite captain", "One of his pegs is out of the ground, and the line sings.", 3, -17, 1, 300, 2, prio="high", real=((.4, 1.4), (150, 2800), (0, .7), (.02, 1.1), "a camping trip that goes wrong"), note="Three times in his second half")
def _(r, i):
    x = np.zeros(secs(1.3)); add(x, _pop(r, .7 + .1 * i), .02, 1); add(x, _thunk(r, .3, .9), .02, .9); t = tline(.7); f = (165, 196, 247)[i]; add(x, sum(np.sin(TAU * np.cumsum(f * k * (1 - .25 * t)) / SR) / k * np.exp(-t * (3.5 + 2 * k)) for k in (1, 2, 3, 4)), .05, .7)
    add(x, whoosh(r, .4, 400, 2100, .5), .12, .6); add(x, voice(r, "oa", [(0, 240 + 30 * i), (.25, 180 + 30 * i)], .25, .9, .2), .5, .8)
    return x


# ---------------------------------------------------------------- What the lands do

@fx("trip_wheel_loose", E, "The Ferris wheel comes off its stand: a bolt, a long creak, and then it rolls with everybody still on it.", 1, -16.5, 1, 4000, 0, prio="high", real=((4.0, 7.0), (150, 2600), (0, 4.5), (.5, 6.0), "a fairground with one thing too many on the road"), note="2D with its sign. 2.8 s later it starts to roll")
def _(r, i):
    x = np.zeros(secs(6.4)); add(x, click(r, 600), 0, 1.0); add(x, modes([760, 1620], [.3, .15], [1, .5], .5, .0006), .02, .6); add(x, creak(r, 2.3, [(0, 28), (1.4, 60), (2.3, 110)]), .3, 1.0)
    w = 3.9; t = tline(w); add(x, bp(pink(r, len(t), -1.2), 60, 500) * (.6 + .4 * np.sin(TAU * 2.6 * t)) * env([(0, 0), (.6, 1), (2.6, .8), (w, 0)], w), 2.4, 2.4)
    for k in range(9): add(x, _thunk(r, .5, .8), 2.6 + .36 * k, .8 * (1 - k / 12)); add(x, bell(r, 900 + 140 * (k % 3), .25, .2), 2.66 + .36 * k)
    for k in range(5): l = r.uniform(.8, 1.4); f = r.uniform(300, 560); add(x, voice(r, "ai", [(0, f), (.2, f * 1.3), (l, f * .75)], l, 1.1, .2), 2.5 + .5 * k + r.uniform(0, .3), .30)
    return x


@fx("trip_light_green", E, "The light is green for the first time since 1987. Ding, a second of disbelief, and then all of them at once.", 1, -16.5, 1, 4000, 0, prio="high", real=((4.0, 7.0), (150, 2800), (0, 5.0), (.5, 6.0), "every driver in town"), note="2D with its sign. They come 3 s later")
def _(r, i):
    x = np.zeros(secs(6.4)); add(x, relay(r), .02, .6); add(x, bell(r, 1480, .8, .7), .05); add(x, bell(r, 1980, .6, .7), .22)
    for k in range(6): add(x, ratchet(r, .22, 9), 1.0 + .17 * k, .25)                                  # starters
    w = 5.0; t = tline(w)
    for k, f in enumerate((58, 71, 83)): ph = TAU * np.cumsum(np.interp(t, [0, 1.2, 3.2, w], [f * .8, f, f * 2.2, f * 1.9])) / SR; add(x, lp(np.tanh(2.5 * np.sin(ph) + np.sin(2 * ph + k)), 900, 1) * env([(0, 0), (.8, .5), (2.0, 1), (3.0, .5), (w, 0)], w), 1.3, .17)
    at = 1.3
    while at < 2.7: add(x, honk(r, r.choice([262, 294, 330, 349, 392, 440, 494]), r.uniform(.10, .3)), at, r.uniform(.4, .65)); at += r.uniform(.10, .25)   # everybody at once
    for at, f, v in ((2.9, 392, .5), (3.35, 330, .42), (3.8, 440, .32), (4.35, 294, .22), (4.9, 349, .14)):                                              # and off they go, past you and away
        l = .42; y = honk(r, f, l); q = np.cumsum(np.interp(np.arange(len(y)) / len(y), [0, .35, .65, 1], [1.08, 1.07, .90, .88])); add(x, lp(np.interp(q[q < len(y) - 1], np.arange(len(y)), y), 2600 * v + 900), at, v)
        add(x, whoosh(r, .8, 1500, 260, .35), at - .1, .9 * v ** .5)
    return x


@fx("trip_sweeper", E, "The street sweeper is here, once a year: a horn, a diesel and two very large brushes.", 1, -16.5, 1, 4000, 0, prio="high", real=((4.0, 7.0), (150, 2800), (0, 5.0), (.5, 6.2), "a machine with one job"), note="2D with its sign. It comes 2.8 s later")
def _(r, i):
    d = 6.3; t = tline(d); x = np.zeros(secs(d)); add(x, honk(r, 196, .5), .05, .9); add(x, honk(r, 196, .3), .65, .8); up = env([(0, .1), (2.6, .6), (3.6, 1), (5.2, .8), (d, 0)], d)
    ph = TAU * np.cumsum(np.interp(t, [0, 2.6, d], [38, 46, 44])) / SR; add(x, lp(np.tanh(3 * np.sin(ph) + 2 * np.sin(2 * ph)), 500, 1) * up, 0, .40)
    add(x, bp(white(r, len(t)), 700, 2600, 1) * (.35 + .65 * np.abs(np.sin(TAU * 1.9 * t)) ** 2) * up, 0, .50); add(x, bp(pink(r, len(t), -.8), 250, 900) * (.5 + .5 * np.sin(TAU * 3.8 * t)) * up, 0, .7)
    for k in range(5): add(x, bell(r, 1100, .22, .15), 1.3 + .8 * k)
    return x


@fx("trip_roll_over", E, "Somebody turns over: a snore that gets stuck, the springs of the largest bed there is, and a blanket the size of a field.", 1, -16.5, 1, 4000, 0, prio="high", real=((4.0, 7.0), (120, 2400), (0, 5.0), (.4, 6.2), "a giant who sleeps on his other side now"), note="2D with its sign. The wave comes 3 s later")
def _(r, i):
    x = np.zeros(secs(6.3)); add(x, voice(r, "oa", [(0, 72), (.9, 88), (1.2, 60)], 1.2, .62, .7), .05, 1.2); add(x, voice(r, "u", [(0, 95), (.3, 120), (.7, 80)], .7, .62, .3), 1.5, 1.2)
    for k, (at, l, a, b, v) in enumerate(((2.0, .30, 46, 74, .9), (2.36, .22, 70, 52, .7), (2.66, .36, 40, 66, 1.0), (3.12, .20, 78, 60, .6), (3.38, .42, 58, 34, 1.0), (3.9, .24, 44, 62, .7), (4.2, .2, 60, 40, .6))):   # an old mattress: every spring creaks for itself, and none of them together
        add(x, creak(r, l, [(0, a), (l, b)], (420 + 40 * (k % 3), 860 + 70 * (k % 2), 1500)), at, 1.5 * v); f = (310, 365, 280, 410, 330, 300, 385)[k]
        t = tline(.5); add(x, np.sin(TAU * np.cumsum(f * (1 + .05 * np.sin(TAU * 13 * t) * np.exp(-t / .15))) / SR) * np.exp(-t / .1) + .4 * np.sin(TAU * f * 2.7 * t) * np.exp(-t / .05), at + l * .8, .3 * v)
    l = 2.5; q = tline(l); add(x, bp(pink(r, len(q), -.7), 160, 900, 1) * env([(0, 0), (.9, .5), (1.9, 1), (l, 0)], l), 2.05, 1.5)               # the blanket comes along, slowly
    q = tline(.9); add(x, np.sin(TAU * np.cumsum(58 + 46 * np.exp(-q / .07)) / SR) * env([(0, 0), (.03, 1), (.25, .55), (.9, 0)], .9), 4.45, 1.5)
    add(x, lp(pink(r, secs(1.1), -1), 420) * env([(0, 0), (.06, 1), (.3, .45), (1.1, 0)], 1.1), 4.42, 2.4)                                      # whump, and the air goes out of the pillows
    add(x, voice(r, "ou", [(0, 130), (.9, 75)], .9, .62, .6), 5.1, .9); return x


@fx("trip_cat_bed", E, "The cat is on the bed. It purrs, it has seen you, and it is a big one.", 1, -17, 1, 4000, 0, prio="high", real=((2.5, 5.0), (120, 2600), (0, 3.4), (.2, 4.4), "a cat as large as a weather front"), note="2D with its sign. The first paw comes 1.7 s later")
def _(r, i):
    d = 4.3; t = tline(d); x = np.zeros(secs(d))
    l = 1.35; q = tline(l); p = np.interp(q, [0, .12, .45, .8, l], [330, 470, 560, 430, 190]) * (1 + .012 * np.sin(TAU * 6 * q)); ph = TAU * np.cumsum(p) / SR   # me-OW: a thin start, an open middle, and it sinks into the purr
    src = sum(np.sin(h * ph) / h ** .7 for h in range(1, 12)); cut = np.interp(q, [0, .15, .5, .9, l], [700, 1900, 1650, 950, 420])
    add(x, lp(svf(src, cut, 3.2)[1] + .35 * src * (p / 560), 3200, 1) * env([(0, 0), (.06, .6), (.4, 1), (.9, .8), (l, 0)], l), .05, .75)
    swell = (.25 + .75 * np.sin(np.pi * np.clip((t - .9) / 1.6 % 1, 0, 1)) ** 1.3) * env([(0, 0), (.9, 0), (1.3, 1), (3.7, .9), (d, 0)], d)          # two long breaths, and she is pleased with both
    ph = TAU * np.cumsum(25 + 2 * np.sin(TAU * t / 1.6)) / SR; throat = lp(sum(np.sin(h * ph + .7 * h * h) / h ** .35 for h in range(2, 20)), 420, 1)
    add(x, throat * swell, 0, .11); add(x, bp(pink(r, len(t), -.9), 180, 900) * (.78 + .22 * np.sin(ph)) * swell, 0, 1.7)
    return x


@fx("trip_cat_paw", E, "A paw comes down on the blanket. Soft, and far too large.", 5, -17.5, 1, 150, 4, real=((.3, 1.0), (80, 1700), (0, .2), (.02, .8), "a mattress that fell on a mattress"), note="Up to 16 of them, one after the other")
def _(r, i):
    f = (1, .72, 1.25, .84, 1.5)[i]; x = np.zeros(secs(.9)); add(x, _thunk(r, .6, (.95, .65, 1.2, .78, 1.45)[i]), 0, .9); add(x, bp(white(r, secs(.28)), 130 * f, 850 * f, 1) * env([(0, 0), (.022, 1), (.08, .5), (.28, 0)], .28), 0, 1.5); x[:secs(.03)] *= np.linspace(.15, 1, secs(.03)); add(x, lp(boing(r, 95 * f, .5), 1300, 1), .06, (.3, .5, .15, .7, .3)[i])
    if i % 2: add(x, bell(r, 1700 * f, .12, .12), .05)                                                 # it wears a collar
    return x


# ---------------------------------------------------------------- Things that stand around. The car runs into them all the time, so they are short and there are many of each

@fx("trip_toy_coins", T, "A parking meter falls over and gives everything back.", 5, -21.5, 1, 100, 3, real=((.3, 1.1), (250, 3000), (0, .5), (.03, .9), "a broken piggy bank"), note="CityMeter")
def _(r, i):
    f = (1, 1.13, .9, 1.06, .95)[i]; x = np.zeros(secs(.95)); add(x, modes(np.array([410, 890, 1500]) * f, [.10, .06, .03], [1, .6, .3], .2, .0006), 0, .9); add(x, _thunk(r, .2, 1.5), 0, .6); add(x, coins(r, 5 + 2 * i, .5, 1600, 3300), .08, .7); return x


@fx("trip_toy_paper", T, "A mailbox or a stack of newspapers bursts. Nobody was waiting for any of it.", 5, -22, 1, 100, 3, real=((.3, 1.0), (400, 3000), (0, .6), (.03, .9), "a pillow fight in an office"), note="CityMail, CityNews")
def _(r, i):
    f = (1, 1.15, .87, 1.08, .94)[i]; x = np.zeros(secs(.95)); add(x, _pop(r, .8 * f), 0, .7); add(x, _thunk(r, .2, 1.4 * f), 0, .6)
    for k in range(9 + i): at = .04 + .55 * (k / 11) ** 1.2 + r.uniform(0, .02); add(x, bp(white(r, secs(.07)), 700 * f, 2600, 1) * np.sin(np.pi * tline(.07) / .07) ** 2, at, .7 * (1 - at))
    return x


@fx("trip_toy_pole", T, "A bus stop goes down. It has waited long enough.", 4, -21, 1, 100, 3, real=((.3, 1.2), (180, 2600), (0, .3), (.03, 1.0), "a sign that gives up"), note="CityStop")
def _(r, i):
    f = (1, 1.12, .9, 1.05)[i]; x = np.zeros(secs(1.0)); add(x, _thunk(r, .3, 1.2), 0, .8)
    for at, v in ((0, .9), (.30, .6), (.41, .4), (.48, .25)): add(x, modes(np.array([285, 640, 1180, 1830]) * f, [.22, .14, .08, .04], [1, .7, .4, .2], .45, .0006), at, v)
    return x


@fx("trip_toy_spout", T, "A hydrant opens: pshhh, and up with everybody.", 4, -20.5, 1, 200, 2, real=((.6, 1.5), (300, 3000), (0, .7), (.05, 1.3), "a street that wants to be a beach"), note="CityHydrant")
def _(r, i):
    f = (1, 1.12, .9, 1.05)[i]; d = 1.3; x = np.zeros(secs(d)); add(x, modes(np.array([520, 1130]) * f, [.12, .06], [1, .5], .2, .0006), 0, .8); add(x, bp(white(r, secs(d - .05)), (450, 800, 300, 620)[i], (2700, 3200, 2000, 2400)[i], 1) * env([(0, 0), (.06, 1), ((.5, .25, .8, .4)[i], .6), (d - .05, 0)], d - .05), .03, .9); add(x, bp(pink(r, secs(.9), -1), 150, 800) * env([(0, 0), (.08, 1), (.9, 0)], .9), .03, .9); return x


@fx("trip_toy_pigeon", T, "Pigeons take off, and they have something to say about it.", 5, -22, 1, 200, 2, real=((.4, 1.2), (300, 2700), (0, .7), (.03, 1.0), "a meeting that was interrupted"), note="CityPigeon")
def _(r, i):
    f = (1, 1.15, .88, 1.07, .94)[i]; x = np.zeros(secs(1.1)); at = 0.0; g = .055
    for k in range(11): add(x, bp(white(r, secs(.05)), 350 * f, 1700, 1) * np.sin(np.pi * tline(.05) / .05), at, .9 * (1 - k / 14)); at += g; g *= 1.05
    for a, l in ((.05, .16), (.25, .22)): t = tline(l); add(x, np.sin(TAU * np.cumsum(430 * f * (1 + .12 * np.sin(np.pi * t / l)) * np.ones(len(t))) / SR) * (.6 + .4 * np.sin(TAU * 27 * t)) * np.sin(np.pi * t / l), a, .45)
    return x


@fx("trip_toy_soft", T, "A cushion, a sock or a night light: pff.", 6, -22.5, 1, 80, 4, real=((.2, .8), (150, 2200), (0, .3), (.02, .7), "somebody sits down"), note="NapSock, NapCushion, NapLight")
def _(r, i):
    f = (1, 1.2, .85, 1.1, .92, 1.3)[i]; x = np.zeros(secs(.7)); add(x, _thunk(r, .3, .9 * f), 0, .8); add(x, bp(white(r, secs(.3)), 250 * f, 1400 * f, 1) * np.exp(-tline(.3) / .07), 0, .9)
    if i % 2: add(x, squeak(r, [(0, 430 * f), (.10, 620 * f), (.2, 400 * f)], .22, .3, 900), .05, .35)
    return x


@fx("trip_toy_wood", T, "A pin, a crayon, a spool or a thimble rolls away over the blanket.", 7, -22.5, 1, 80, 4, real=((.2, .9), (200, 2800), (0, .3), (.02, .8), "a sewing box on the stairs"), note="NapPin, NapCrayon, NapSpool, NapThimble, NapFelt, NapPom, CityPot")
def _(r, i):
    f = (1, 1.17, .86, 1.3, .94, 1.08, .8)[i]; x = np.zeros(secs(.75)); at, g = 0.0, .13
    for k in range(5 + i % 3): add(x, modes(np.array([520, 1210, 2050]) * f * r.uniform(.95, 1.05), [.035, .02, .012], [1, .5, .25], .1, .0006), at, .9 * .78 ** k); at += g; g *= .84
    add(x, _thunk(r, .15, 1.8 * f), 0, .5); return x


# ---------------------------------------------------------------- what came once a minute and always sounded the same

def tootle(n, d, v=1.0):
    """A small horn on the roof."""
    t = tline(d); f = float(hz(n)) * (1 - .03 * np.exp(-t / .02)); ph = TAU * np.cumsum(f * (1 + .005 * np.sin(TAU * 6 * t))) / SR
    return v * lp(sum(np.sin(k * ph) / k ** 1.05 for k in range(1, 9)), 2500, 1) * env([(0, 0), (.012, 1), (d * .75, .75), (d, 0)], d)


@fx("trip_minute", "Road Trip: moments", "Somebody else comes to the road: the car radio hops to the next station, and eight different jingles know who it is.", 8, -17.5, 1, 5000, 0, prio="high", real=((.9, 2.4), (200, 2800), (0, 1.7), (.03, 2.1), "a radio station with one listener"), note="Instead of wave_start, whenever the crowd changes: about once a minute")
def _(r, i):
    x = np.zeros(secs(2.3)); d = .22; t = tline(d)
    add(x, bp(white(r, secs(d)), 500, 2600, 1) * env([(0, 0), (.03, 1), (.18, .7), (d, 0)], d), .01, .5); add(x, np.sin(TAU * np.cumsum(500 + 900 * np.abs(np.sin(TAU * 3.1 * t + i))) / SR) * env([(0, 0), (.04, 1), (d, 0)], d), .01, .18)
    call = (((67, .12), (71, .12), (74, .12), (79, .4)), ((79, .12), (76, .12), (79, .12), (74, .4)), ((64, .24), (71, .12), (74, .12), (76, .4)), ((74, .12), (74, .12), (78, .24), (81, .4)),
            ((71, .12), (69, .12), (67, .12), (64, .12), (67, .4)), ((72, .24), (76, .24), (79, .4)), ((67, .12), (69, .12), (71, .12), (72, .12), (74, .4)), ((76, .18), (72, .18), (69, .12), (74, .4)))[i]
    at = .25
    for k, (m, l) in enumerate(call):
        y = (tootle(m, l, .7), marimba(m, .5) * 1.1, tootle(m, l, .5), vibes(m, .9) * 1.0)[i % 4]; add(x, y, at)
        if i % 4 == 2: add(x, marimba(m + 12, .3), at, .5)
        add(x, tootle(m - 12, l, .3), at); add(x, _thunk(r, .18, 1.3), at, .45); at += l
    add(x, _thunk(r, .4, .8), at - .4, .9)
    if i % 2: add(x, lp(people(r, .5, 6, lambda q: q.uniform(0, .04), .8, 1.1), 3000), at - .35, .6)
    else: add(x, bp(white(r, secs(.5)), 1500, 3600, 1) * np.exp(-tline(.5) / .14), at - .4, .35)
    return x


@fx("trip_card_rare", "Road Trip: moments", "There is something good among the cards: paper, a small gasp, and a chord that looks twice.", 4, -18, 1, 1500, 0, prio="high", real=((.7, 2.0), (300, 2900), (0, 1.1), (.03, 1.7), "the good biscuits are at the bottom"), note="Instead of LootRare when the cards open")
def _(r, i):
    x = np.zeros(secs(1.9)); ns = ((67, 74, 78, 83), (64, 71, 76, 79), (69, 76, 79, 84), (67, 71, 76, 81))[i]; add(x, bp(white(r, secs(.14)), 700, 2600, 1) * np.exp(-tline(.14) / .04), .01, .6)
    for k, m in enumerate(ns): add(x, vibes(m, 1.2), .08 + .07 * k, .6); add(x, marimba(m, .5), .08 + .07 * k, .5); add(x, bell(r, float(hz(m + 12)), .25, .4), .09 + .07 * k)
    if i != 1: add(x, voice(r, "oa", [(0, 240 + 20 * i), (.25, 380 + 20 * i)], .25, 1.05, .35), .42, .6)
    add(x, coins(r, 5, .3, 1700, 3200), .5, .25)
    return x


@fx("trip_card_gold", "Road Trip: moments", "Gold among the cards. The horn on the roof plays it before anybody can read it.", 3, -16.5, 1, 2000, 0, prio="high", real=((1.0, 2.8), (250, 2900), (0, 1.6), (.03, 2.4), "a winning ticket in an old coat"), note="Instead of LootEpic when the cards open")
def _(r, i):
    x = np.zeros(secs(2.7)); add(x, _thunk(r, .45, .7), .01, 1); add(x, whoosh(r, .35, 400, 2200, .8), .01, .7)
    for k, m in enumerate(((67, 71, 74, 79), (64, 71, 76, 79), (67, 74, 76, 83))[i]): l = .11 if k < 3 else .7; add(x, tootle(m, l, .7), .3 + .125 * k); add(x, tootle(m - 12, l, .4), .3 + .125 * k); add(x, marimba(m, .5), .3 + .125 * k, .8)
    for k in range(10): add(x, bell(r, 1180 * (1, 1.26, 1.5)[k % 3], .35, .2), .72 + .07 * k)
    add(x, coins(r, 14, .8, 1500, 3200), .8, .6); add(x, lp(people(r, .9, 6, lambda q: q.uniform(0, .15), .85, 1.3), 3200), .8, .5)
    return x
