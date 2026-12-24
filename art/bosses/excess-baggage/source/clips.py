# Every clip, read by moves.py. Numbers in the first column are frames, counted from 1.
flat = dict(yaw=0, pos=(0, 0, 0), left=0, right=0, front=0, back=0)
# ================================================== the big one
C('Walk', 48, True, 0, lambda i: big(walk(i + 1)))


def belt(i):
    t = tau * i / 48; return big(dict(lid=1.5 + .6 * sin(t), look=(0, 1), blinkL=.12 + (.9 * max(0, 1 - abs(i - 30) / 3)), blinkR=.12 + (.9 * max(0, 1 - abs(i - 30) / 3)), jaw=.05, tag=2 * sin(t), tagr=2 * sin(t + 1), grip=1.5 * sin(2 * t), pos=(0, 0, .03 * abs(sin(4 * t))), hL=(5.75, -.3, 3.7), hR=(-5.75, -.3, 3.7), aL=(0, 0, -1), aR=(0, 0, -1)))
C('Belt', 48, True, 0, belt)


def entrance_fx(f, p):
    if 13 <= f < 40: add(p, lid=7 * abs(wob(f, 12, 6, 1.1)), tagr=25 * wob(f, 12, 9, .8), grip=20 * wob(f, 12, 7, .9))
    if f > 82: add(p, tagr=20 * wob(f, 82, 9, .6), lid=6 * abs(wob(f, 82, 6, .9)))
C('Entrance', 110, False, 0, kb([
    (1, dict(pos=(0, -7.6, 15), yaw=0, back=74, right=0, left=0, front=0, lid=0, blinkL=1, blinkR=1, eye=0, brow=0, jaw=0, look=(0, 0), hL=(6.8, -1.5, 9.4), hR=(-6.8, -1.5, 9.4), aL=(.3, 0, 1), aR=(-.3, 0, 1), flap=0, tag=0, tagr=0, grip=0)),
    (12, dict(pos=(0, -7.6, .55), back=90), 'in'), (16, dict(pos=(0, -7.6, 1.7), back=87), 'out'), (20, dict(pos=(0, -7.6, .5), back=90, hL=(6.7, -.6, 5.2), hR=(-6.7, -.6, 5.2)), 'in'), (13, dict(lid=9)), (20, dict(lid=0)),
    (34, dict(blinkR=1)), (38, dict(blinkR=-.2, look=(0, 0)), 'o'), (45, dict(look=(-24, 0))), (49, dict(look=(-24, 0))), (54, dict(look=(24, 0), blinkL=1)), (57, dict(blinkL=-.1, back=90, pos=(0, -7.6, .5)), 'o'), (58, dict(look=(0, -10), brow=0)),
    (62, dict(back=93, pos=(0, -7.6, .55), hL=(6.7, .9, 6.4), hR=(-6.7, .9, 6.4), blinkL=.3, blinkR=.3)), (78, dict(back=0, front=0, pos=(0, -.6, 0), brow=6, hL=(6.9, -1.2, 5.2), hR=(-6.9, -1.2, 5.2), aL=(.4, -.3, -1), aR=(-.4, -.3, -1), blinkL=0, blinkR=0, look=(0, -6)), 'in'), (83, dict(front=11, pos=(0, 0, 0), jaw=.9, blinkL=-.15, blinkR=-.15, hL=(7.0, 1.4, 7.8), hR=(-7.0, 1.4, 7.8)), 'out'), (89, dict(front=0, back=0, right=0), 'in'),
    (94, dict(right=9, yaw=-8, jaw=.4), 'out'), (99, dict(right=0, left=0, yaw=-8), 'in'), (103, dict(left=7, yaw=2)), (107, dict(left=0), 'in'), (111, dict(home=1))], entrance_fx, home={**HOME}))


def case_in(w0, rim, up):      # the little case climbs out from inside, one leg at a time
    return [(w0, dict(case=0, cpos=(0, 1.7, -3.2), crot=(0, 0, 0))), (w0 + 1, dict(case=1, cpos=(0, 1.7, -3.2))), (w0 + 8, dict(cpos=(.1, .9, .1), crot=(-14, 10, 0), case=1), 'o'), (w0 + 13, dict(cpos=(0, .1, rim), crot=(8, -8, 0))), (up - 4, dict(cpos=(0, .25, rim - .25), crot=(-16, 0, 0), case=1)), (up, dict(cpos=(0, -1.6, rim + 1.6), crot=(20, 0, 0), case=1), 'in'), (up + .5, dict(case=0), 'l')]
def checkin_fx(f, p):
    if f >= 42: add(p, lid=8 * wob(f, 42, 7, .9), tagr=16 * wob(f, 42, 9, .7), grip=14 * wob(f, 42, 8, .8))
C('Check_In', 72, False, 0, kb([(8, dict(flat, lid=-6, jaw=0, blinkL=.5, blinkR=.5, look=(0, -8), brow=8, hL=(5.9, -1.6, 5.2), hR=(-5.9, -1.6, 5.2))), (18, dict(lid=62, look=(0, 26), blinkL=-.25, blinkR=-.25, jaw=.7, hL=(6.7, -1.6, 8.6), hR=(-6.7, -1.6, 8.6), aL=(.1, -.3, 1), aR=(-.1, -.3, 1)), 'o'), (36, dict(lid=70, back=7, look=(0, 22), jaw=.5, front=0, brow=10)), (39, dict(lid=76, back=10), 'out'), (42, dict(lid=34, back=0, front=9, jaw=1, blinkL=-.3, blinkR=-.3, look=(0, 12), hL=(6.0, -4.2, 7.6), hR=(-6.0, -4.2, 7.6), aL=(0, -1, .2), aR=(0, -1, .2)), 'in'), (47, dict(lid=40, front=6, look=(0, 14))), (55, dict(lid=-8, front=0, blinkL=.35, blinkR=.35, jaw=.1), 'in'), (59, dict(lid=2, brow=8)), (73, dict(home=1))] + case_in(17, .8, 42), checkin_fx))

DOWN = dict(flat, front=90, pos=(0, 0, .82), lid=-10, lidroll=0, blinkL=.75, blinkR=.75, eye=.35, jaw=0, look=(0, 0), brow=0, hL=(6.9, -1.9, 9.6), hR=(-6.9, -1.9, 9.6), aL=(.25, 0, 1), aR=(-.25, 0, 1), pL=(1, .5, 0), pR=(-1, .5, 0), tag=0, tagr=0, grip=0)
def timber_fx(f, p):
    if 20 < f <= 41: add(p, tagr=5 * sin(f * 1.4)); shake(p, f, .05)
    if f > 44: p['pos'] = tuple(V(p['pos']) + V((0, 0, .5 * abs(wob(f, 44, 4, .75))))); add(p, flap=6 * wob(f, 50, 2.4, 1.0), lid=10 * abs(wob(f, 44, 3.2, .8)))
def sock_fly(f, w, f0=46, still=None):
    """Four pairs of socks jump out of the hatch and stay on the ground."""
    for i, (n, end) in enumerate(zip(SOCKS, ((5.4, -8.5, .35), (-5.9, -5.0, .35), (3.6, 3.3, .35), (-3.2, 3.9, .35)))):
        t = 1. if still else min(1, max(0, (f - f0 - i) / 11)); a = V((0, -5, 4)); e = V(end); q = a.lerp(e, t) + Z * 4.6 * 4 * t * (1 - t) * (.8 + .1 * i); s = (.001 if t <= 0 else 1) if still is None else still; w[n] = Matrix.Translation(q) @ rot(300 * t * (1 if i % 2 else -1), 0, 70 * i + 140 * t).to_4x4() @ Matrix.Scale(s, 4) @ Matrix.Translation(-H0(n))
C('Timber', 60, False, 0, kb([(12, dict(flat, back=7, look=(0, 6), jaw=.3, brow=9, hL=(7.3, -.6, 6.8), hR=(-7.3, -.6, 6.8), aL=(.8, 0, -.3), aR=(-.8, 0, -.3))), (17, dict(back=5)), (34, dict(back=17, front=0, look=(0, -22), jaw=.8, lid=10, blinkL=-.2, blinkR=-.2, brow=12, hL=(7.4, .6, 9.6), hR=(-7.4, .6, 9.6), aL=(.5, 0, 1), aR=(-.5, 0, 1))), (37, dict(back=19)), (40, dict(back=0, front=6), 'in'), (44, dict(DOWN, back=0, front=90, flap=0), 'in'), (48, dict(flap=0)), (54, dict(flap=112), 'o'), (61, dict(DOWN, flap=106))], timber_fx, lambda f, w: sock_fly(f, w)))
def tim_loop(i):
    t = tau * i / 45; f = i + 1; p = dict(DOWN); a, b = max(0, sin(3 * t)), max(0, -sin(3 * t)); p.update(flap=106 + 4 * sin(2 * t), pos=(0, 0, .82 + .06 * abs(sin(3 * t))), lid=-10 + 5 * (a + b), hL=(6.9 + .2 * a, -1.9 + 3.2 * a, 9.6 - .8 * a), hR=(-6.9 - .2 * b, -1.9 + 3.2 * b, 9.6 - .8 * b), tagr=6 * sin(3 * t), grip=8 * sin(3 * t)); w = big(p); sock_fly(60, w, still=1); return w
C('Timber_Loop', 45, True, 0, tim_loop)
def up_shift(f, w):
    if f < 12: sock_fly(60, w, still=1 if f < 7 else max(.001, 1 - (f - 6) / 5))
C('Timber_Up', 45, False, 0, kb([(1, dict(DOWN, flap=106)), (9, dict(DOWN, flap=100, hL=(7.0, -1.3, 8.0), hR=(-7.0, -1.3, 8.0), aL=(.5, -.2, .6), aR=(-.5, -.2, .6), jaw=.3)), (14, dict(front=80, flap=70, jaw=.6), 'in'), (28, dict(front=-3, back=0, pos=(0, 0, 0), eye=0, blinkL=.6, blinkR=.6, flap=4, hL=(6.9, -1.6, 5.6), hR=(-6.9, -1.6, 5.6), aL=(.4, -.3, -1), aR=(-.4, -.3, -1), pL=(1, .1, .1), pR=(-1, .1, .1)), 's'), (30, dict(flap=0, front=0, back=5), 'out'), (35, dict(back=0, lid=12, jaw=.4, blinkL=.1, blinkR=.8), 'in'), (39, dict(lid=2, blinkL=.05, blinkR=.05)), (46, dict(home=1))], lambda f, p: add(p, tagr=14 * wob(f, 28, 8, .7)), up_shift))


def burst1(i):
    f = i + 1
    if f < 24:
        K = Keys(HOME, [(5, dict(flat, look=(0, -14), blinkL=-.2, blinkR=-.2, jaw=.4)), (14, dict(size=1.05, lid=12, jaw=1, blinkL=-.4, blinkR=-.4, look=(0, 0), hL=(7.2, -1, 7.2), hR=(-7.2, -1, 7.2), aL=(1, 0, .4), aR=(-1, 0, .4))), (23, dict(size=1.13, lid=68, flap=60, hL=(7.6, 0, 10.4), hR=(-7.6, 0, 10.4), aL=(.4, 0, 1), aR=(-.4, 0, 1), pos=(0, 0, .5)), 'in')], BIG0); p = K(f); g = min(1, (f - 1) / 4); j = g * (.02 + .012 * f); add(p, pos=(j * (1 if f % 2 else -1), 0, .1 * g * (f % 3 == 0)), lid=9 * (f % 3 == 0) * (f > 6), left=1.6 * g * (f % 4 == 1), right=1.6 * g * (f % 4 == 3), tagr=g * 22 * sin(f * 1.7), look=(g * 18 * sin(f * 1.9), 0)); return {**mid({}), **big(p)}
    K = Keys({}, [(24, dict(pos=(0, 0, 4.2), yaw=-300, pitch=-14, lid=30, jaw=1, blink=-.3, h1=22, h2=26, tie=-70, size=.92, wh=(0, 0, 0), wh4=0, brow=0, h1r=0, h2r=0, tier=0, look=(0, -8), roll=0, lidroll=0)), (36, dict(pos=(0, 0, 9.4), yaw=-90, pitch=6, lid=44, size=1, tie=-105), 'out'), (49, dict(pos=(0, 0, 0), yaw=0, pitch=0, lid=10, h1=-26, h2=-30, tie=-60, wdrop=0), 'in'), (52, dict(pos=(0, 0, 0), pitch=8, lid=-5, tie=12, h1=18, h2=26, jaw=.2, blink=.35), 'out'), (56, dict(pitch=-4, lid=9, tie=-14, h1=-14, h2=-20, jaw=.8, blink=-.2)), (61, MHOME)], MID0); return mid(K(f))
C('Burst_1', 60, False, 1, burst1)


def attack_fx(f, p):
    if 18 < f < 32: shake(p, f, .05)
    if f >= 36: add(p, lid=9 * abs(wob(f, 36, 6, .8)), tagr=20 * wob(f, 36, 8, .7), grip=16 * wob(f, 36, 7, .8))
C('Attack', 60, False, 0, kb([(14, dict(flat, back=8, look=(0, 4), jaw=.4, brow=10, hL=(6.6, -.8, 10.4), hR=(-6.6, -.8, 10.4), aL=(-.15, .2, 1), aR=(.15, .2, 1), pL=(1, .4, 0), pR=(-1, .4, 0))), (31, dict(back=14, look=(0, -6), jaw=.9, blinkL=-.2, blinkR=-.2, hL=(6.2, .3, 11.2), hR=(-6.2, .3, 11.2))), (36, dict(back=0, front=13, jaw=1, look=(0, 6), hL=(4.6, -5.2, 4.9), hR=(-4.6, -5.2, 4.9), aL=(-.1, -.8, -1), aR=(.1, -.8, -1), blinkL=.45, blinkR=.45), 'in'), (39, dict(front=10, pos=(0, 0, .25)), 'out'), (43, dict(front=11, pos=(0, 0, 0), jaw=.4), 'in'), (61, dict(home=1))], attack_fx))


def stunned(i):
    t = tau * i / 60; return big(dict(pos=(.5 * sin(t), .25 * cos(t), 0), left=max(0, 3.4 * sin(t)), right=max(0, -3.4 * sin(t)), front=1.5 + 1.5 * cos(t), yaw=5 * sin(t + .6), lid=18 + 7 * sin(2 * t), lidroll=6 * sin(t + 1), jaw=.55 + .15 * sin(2 * t), blinkL=.05, blinkR=.18, brow=-22, dizzy=360 * i / 30 + 1e-3, tagr=14 * sin(t - .8), grip=8 * sin(2 * t), flap=9 + 8 * sin(2 * t + 1), hL=(6.1 + .5 * sin(t), -1.0 + .8 * cos(t), 3.4), hR=(-6.1 + .5 * sin(t), -1.0 - .8 * cos(t), 3.4)))
C('Stunned', 60, True, 0, stunned)


# ================================================== the middle one
C('Mid_Roll', 24, True, 1, lambda i: mid(roll(i + 1)))
MF = dict(yaw=0, pitch=0, roll=0, pos=(0, 0, 0), lidroll=0, brow=0, h1r=0, h2r=0, tier=0, wh=(0, 0, 0), wh4=0)
C('Mid_Check_In', 50, False, 1, km([(7, dict(MF, lid=-9, pitch=7, blink=.3, jaw=0, look=(0, -8), h1=12, h2=10)), (15, dict(lid=62, pitch=-6, look=(0, 26), blink=-.3, jaw=.8, h1=-28, h2=-34, tie=-30), 'o'), (30, dict(lid=66, pitch=-11, look=(0, 24), jaw=.6)), (34, dict(lid=22, pitch=13, look=(0, 12), jaw=1, h1=36, h2=44, tie=-85), 'in'), (39, dict(lid=30, pitch=5, h1=-12, h2=-18, tie=-20)), (44, dict(lid=-4, pitch=0, blink=.1, jaw=.2), 'in'), (51, dict(home=1))] + case_in(13, 0, 34)))
def laundry_fx(f, p):
    if 28 <= f <= 46: add(p, lid=10 * wob(f, 28, 7, 1.0)); shake(p, f, .05)
C('Mid_Laundry', 54, False, 1, km([(5, dict(MF, yaw=-24, pitch=0, lid=-8, jaw=0, blink=.3)), (21, dict(yaw=360, lid=-6, h1=-50, h2=-52, tie=-80, tier=-30, look=(0, 0), roll=5, wh=(90, 90, 90), wh4=90)), (24, dict(yaw=360, pitch=-10, lid=8, roll=0, h1=20, h2=26), 'out'), (28, dict(pitch=15, lid=80, jaw=1, blink=-.35, look=(0, -6), tie=-60, tier=0, h1=-20, h2=-30), 'in'), (31, dict(lid=70, pitch=10)), (40, dict(lid=74, pitch=8, jaw=.8, tie=-30)), (47, dict(lid=-3, pitch=-2, jaw=.1, tie=5, wh=(0, 0, 0), wh4=0), 'in'), (55, {**MHOME, 'yaw': 360 + MHOME['yaw']})], laundry_fx))


def burst2(i):
    f = i + 1
    if f < 24:
        K = Keys(MHOME, [(5, dict(MF, look=(0, -10), jaw=.4, blink=-.2)), (14, dict(size=1.05, lid=14, jaw=1, blink=-.3, h1=-20, h2=-20)), (23, dict(size=1.13, lid=72, pos=(0, 0, .6), h1=-60, h2=-50, tie=-95), 'in')], MID0); p = K(f); g = min(1, (f - 1) / 4); j = g * (.02 + .009 * f); add(p, pos=(j * (1 if f % 2 else -1), 0, .08 * g * (f % 3 == 0)), lid=9 * (f % 3 == 0) * (f > 6), roll=g * 2.4 * sin(f * 2.1), look=(g * 18 * sin(f * 1.9), 0), wh=tuple(g * k * sin(f * w) for k, w in ((50, 1.3), (60, 1.7), (40, 2))), wh4=g * 50 * sin(f)); return {**small({}), **mid(p)}
    air = {'f' + n: tuple(V(q) + V((q[0] * .35, q[1] * .9, .25))) for n, q in FEET.items()}
    K = Keys({}, [(24, dict(pos=(0, 0, 2.2), yaw=-360, pitch=-20, lid=40, jaw=1, blink=-.2, stick=0, tail=0, tongue=-40, size=.9, **air)), (37, dict(pos=(0, 0, 7.0), yaw=-120, pitch=10, lid=60, size=1), 'out'), (49, dict(pos=(0, 0, .05), yaw=0, pitch=0, lid=20, stick=0, **{'f' + n: q for n, q in FEET.items()}), 'in'), (49.5, dict(stick=1), 'l'), (52, dict(pos=(0, 0, -.24), pitch=6, lid=-8, jaw=.1, blink=.2), 'out'), (56, dict(pos=(0, 0, .06), pitch=-8, lid=34, jaw=1, blink=-.05)), (61, SHOME)], SML0); return small(K(f))
C('Burst_2', 60, False, 2, burst2)
C('Mid_Attack', 48, False, 1, km([(12, dict(MF, pitch=-9, lid=2, jaw=.3, blink=.1, look=(0, 4), h1=-34, h2=-30, tel=.3)), (24, dict(pitch=-15, h1=-52, h2=-50, tel=.9, jaw=.8, lid=0, blink=-.2, look=(0, -8), pos=(0, .5, 0))), (28, dict(pitch=17, h1=58, h2=72, tel=.9, jaw=1, pos=(0, -.7, 0), lid=4, blink=.35, tie=-70, look=(0, 6)), 'in'), (31, dict(pitch=11, h1=46, h2=50, lid=14), 'out'), (35, dict(pitch=12, h1=52, h2=58, lid=2)), (49, dict(home=1))], lambda f, p: shake(p, f, .035) if 14 < f < 25 else None))
def mstun(i): t = tau * i / 60; return mid(dict(pos=(.35 * sin(t), .2 * cos(t), 0), yaw=9 * sin(t + .5), roll=4 * sin(t), pitch=2.5 * cos(t), lid=18 + 8 * sin(2 * t), lidroll=6 * sin(t + 1), jaw=.8 + .2 * sin(2 * t), blink=.05, brow=4 * sin(t), dizzy=360 * i / 30 + 1e-3, h1=-20 + 12 * sin(2 * t), h2=-26 + 16 * sin(2 * t - .8), h1r=10 * sin(t), h2r=14 * sin(t - .7), tie=-6 + 8 * sin(2 * t), tier=14 * sin(t - .6), wh=(40 * sin(t), 60 * sin(t + 1), 50 * sin(t + 2)), wh4=60 * sin(t + 4)))
C('Mid_Stunned', 60, True, 1, mstun)


# ================================================== the small one
C('Small_Run', 14, True, 2, lambda i: small(run(i + 1)))
SF = dict(pos=(0, 0, 0), yaw=0, pitch=0, roll=0, lidroll=0, brow=0, tongr=0, **{'f' + n: q for n, q in FEET.items()})
wide_ = lambda k, dz=0: {'f' + n: (q[0] * k, q[1] * k, q[2] + dz) for n, q in FEET.items()}
leap = {'fFL': (.95, -1.0, .75), 'fFR': (-.95, -1.0, .75), 'fBL': (.9, 1.05, .4), 'fBR': (-.9, 1.05, .4)}
def bite_fx(f, p):
    if 4 < f < 15: shake(p, f, .045); add(p, lid=4 * (f % 2), roll=2.5 * (1 if f % 2 else -1), tail=20 * sin(f * 2.4))
C('Small_Bite', 30, False, 2, ks([(5, dict(SF, pos=(0, .15, -.16), pitch=9, lid=-3, jaw=.15, blink=.18, look=(0, 6), tailr=20, **wide_(1.15))), (14, dict(pos=(0, .3, -.24), pitch=-8, lid=2, jaw=.1, blink=.28, stick=1, **wide_(1.2))), (17, dict(pos=(0, -.7, .5), pitch=-20, lid=42, jaw=1, blink=-.15, stick=0, **leap), 'out'), (19, dict(pos=(0, -1.35, .55), pitch=8, lid=-6, jaw=0, blink=.3), 'in'), (22, dict(pos=(0, -1.25, .3), pitch=12, stick=0)), (25, dict(pos=(0, -.6, 0), pitch=0, stick=1, **wide_(1))), (31, dict(home=1))], bite_fx))
def hang(i):
    """The mouth stays where it is at rest, the rest of him flies behind it."""
    t = tau * i / 20; p = dict(stick=0, lid=-7 + 2 * sin(4 * t), jaw=-.1, blink=.22 + .05 * sin(2 * t), look=(0, 10), tail=30 * sin(2 * t), tailr=-20 + 14 * sin(t))
    for n, q in FEET.items(): a = {'FL': 0, 'FR': 1.6, 'BL': 3.1, 'BR': 4.7}[n]; p['f' + n] = (q[0] * 1.1, q[1] + .5 + .28 * sin(2 * t + a), .3 + .16 * cos(2 * t + a))
    w = small(p); m = V((0, -.98, 1.16)); T_ = about(m, rot(26 + 13 * sin(t), 12 * sin(t + .8), 9 * sin(t - .6))); return {n: (T_ @ q if n != 'root' else q) for n, q in w.items()}
C('Small_Hang', 20, True, 2, hang)
C('Small_Attack', 24, False, 2, ks([(6, dict(SF, pos=(0, .25, -.2), pitch=-6, lid=0, jaw=.1, blink=.25, tailr=18, look=(0, 8), **wide_(1.15))), (10, dict(pos=(0, -.3, .45), pitch=-22, lid=46, jaw=1, blink=-.15, stick=0, **leap), 'out'), (14, dict(pos=(0, -.8, .35), pitch=16, lid=-6, jaw=0, blink=.3), 'in'), (17, dict(pos=(0, -.65, .2), pitch=5, lid=14, jaw=.5)), (20, dict(pos=(0, -.2, 0), stick=1, **wide_(1))), (25, dict(home=1))], lambda f, p: shake(p, f, .035) if 1 < f < 7 else None))
def sstun(i):
    t = tau * i / 60; k = 1.22; return small(dict(pos=(.13 * sin(t), .07 * cos(t), -.1 + .02 * sin(4 * t)), roll=6 * sin(t), pitch=4 * cos(t), yaw=5 * sin(t + 1), lid=16 + 7 * sin(2 * t), lidroll=5 * sin(t), jaw=.7, blink=0, brow=3 * sin(t), dizzy=360 * i / 30 + 1e-3, tail=6 * sin(t), tailr=26, tongue=5 * sin(2 * t), tongr=10 * sin(t), **wide_(k)))
C('Small_Stunned', 60, True, 2, sstun)


def wipe_fx(f, p):
    if 6 < f < 24: add(p, roll=5 * sin(f * .9), lid=5 * abs(sin(f * .9)))
    if 34 < f < 72: add(p, pos=(0, 0, .02 * sin(f * .35)), lid=1.5 * sin(f * .3))
    if 92 <= f < 122: h = abs(sin((f - 92) * pi / 6)); add(p, pos=(0, 0, .3 * h), tail=38 * sin(f * 1.7), lid=-6 * h, tongue=-22 * h); p.update({'f' + n: tuple(V(p['f' + n]) + V((0, 0, .26 * h))) for n in FEET})
    if f >= 126:
        t = tau * (f - 126) / 14; k = min(1, (f - 126) / 7); add(p, tail=34 * sin(f * 1.4), pos=(0, 0, k * (.05 + .05 * sin(2 * t))), roll=k * 3 * sin(t), tongue=k * 14 * sin(2 * t), lid=k * 4 * sin(2 * t))
        for n in FEET: a = t + {'FL': 0, 'BR': .3, 'FR': pi, 'BL': pi + .3}[n]; q = FEET[n]; p['f' + n] = tuple(V(p['f' + n]).lerp(V((q[0], q[1] - .34 * sin(a), q[2] + .22 * max(0, cos(a)))), k))
WALK_OFF = [(125, dict(pos=(0, 0, 0), yaw=82)), (131, dict(pos=(.25, 0, 0), yaw=90), 'in'), (171, dict(pos=(3.4, 0, 0), yaw=90, look=(0, 22)), 'l')]
C('Wipeout', 170, False, 3, ks([(5, dict(SF, pos=(0, 0, -.05), lid=6, jaw=.6, blink=-.1, **wide_(1.2))), (20, dict(pos=(0, .1, -.28), pitch=-5, lid=0, jaw=.1, blink=.75, tailr=30, tail=0, look=(0, -8), **wide_(1.35))), (27, dict(pos=(0, .1, -.3), lid=-6, blink=.95, jaw=0)), (34, dict(lid=104, blink=.1, jaw=.8, pos=(0, 0, -.12), pitch=-3, look=(0, -14), tongue=0), 'o'), (52, dict(look=(0, 30), blink=.28, pos=(0, 0, -.16), tailr=24, **wide_(1.2))), (72, dict(look=(0, 28), blink=.34, pos=(0, 0, -.16), jaw=.5)), (80, dict(look=(46, 0), blink=-.02, yaw=0, tailr=0)), (86, dict(yaw=34, look=(18, 4), pos=(0, 0, 0), jaw=.8, **wide_(1)), 'o'), (92, dict(yaw=62, look=(6, 12), blink=-.12, lid=96)), (122, dict(yaw=72, look=(4, 26), blink=-.1, jaw=1, lid=92))] + WALK_OFF + [(171, dict(lid=88, jaw=.9, blink=-.05, tailr=-10))], wipe_fx))


# ================================================== at the merged towers
def innocent(f, p, a, b):      # whistles and looks around
    if a < f < b: add(p, look=(26 * sin((f - a) * .13), 0), lid=2 * sin(f * .5))
S1_ = dict(flat, hR=(-5.9, -1.0, 3.8))
C('Souvenir', 120, True, 0, kb([(14, dict(S1_, hL=(3.6, -5.6, 8.4), aL=(-.1, -.4, 1), pL=(1, -.2, -.6), look=(12, 0), blinkL=-.25, blinkR=-.25, jaw=.5, lid=8)), (34, dict(hL=(3.4, -5.7, 8.7), look=(14, 4), jaw=.3)), (44, dict(lid=52, hL=(4.6, -4.4, 11.6), aL=(-.5, .8, .2), pL=(1, -.3, .2), look=(10, 20), jaw=.6), 'o'), (52, dict(hL=(4.4, -2.9, 11.2), aL=(-.7, .9, -.3))), (60, dict(lid=17, look=(0, 0), blinkL=.1, blinkR=.1, jaw=0, brow=-14), 'in'), (92, dict(lid=17, brow=-14, blinkL=.1, blinkR=.1, hL=(4.4, -2.9, 11.2), aL=(-.7, .9, -.3))), (102, dict(lid=50, look=(10, 18)), 'o'), (110, dict(hL=(5.2, -4.0, 9.0), aL=(0, -.4, 1), lid=30)), (121, dict(home=1))], lambda f, p: innocent(f, p, 60, 92)))
def wash(i):
    t = tau * i / 64; k = min(1, i / 9, (64 - i) / 9); k = ease(k); s, c = sin(4 * t), cos(4 * t); p = {**BIG0, **dict(lid=46 + 6 * sin(8 * t), lidroll=3 * s, look=(5 * s, -4), blinkL=.55, blinkR=.55, jaw=.7 + .3 * sin(8 * t), brow=-10, left=max(0, 2.5 * s), right=max(0, -2.5 * s), tagr=12 * s, grip=8 * c, hL=(3.0 + .9 * s, -2.3 + .9 * c, 12.0), hR=(-3.0 + .9 * s, -2.3 - .9 * c, 12.0), aL=(-.5, .5, -.9), aR=(.5, .5, -.9), pL=(1, -.4, .5), pR=(-1, -.4, .5))}; return big({n: lerp(HOME[n], p[n], k) for n in BIG0})
C('Wash', 64, True, 0, wash)
C('Refuse', 89, False, 0, kb([(14, dict(flat, look=(0, -8), blinkL=.3, blinkR=.3, brow=8, jaw=.1, hR=(-5.9, -1, 3.8), hL=(5.6, -3.4, 10.6), aL=(-.6, -.2, .7), pL=(1, -.2, -.5))), (24, dict(tagp=(-1.6, -2.6, -3.6), tagz=0, hL=(5.0, -5.0, 8.4), aL=(-1, -.3, .1), look=(0, -12))), (34, dict(tagz=180, tagp=(-.2, -3.4, -4.4), hL=(5.0, -5.6, 7.4), look=(6, -18)), 'o'), (66, dict(tagz=180, tagp=(-.2, -3.4, -4.4), hL=(5.0, -5.6, 7.4), aL=(-1, -.3, .1), blinkL=.35, blinkR=.35, look=(0, 0), brow=8)), (76, dict(tagz=360, tagp=(0, 0, 0), hL=(5.6, -3.4, 9.6))), (90, {**HOME, 'tagz': 360})], lambda f, p: add(p, yaw=9 * sin((f - 38) * .42) * ease(min((f - 36) / 5, (64 - f) / 5, 1)), jaw=.4 * abs(sin(f * .42))) if 36 < f < 64 else None))


def wrestle_fx(f, p):
    if 18 <= f <= 108:
        t = tau * (f - 18) / 45; k = min(1, (f - 18) / 6, (108 - f) / 6) if 0 else 1; add(p, back=2.2 * abs(sin(2 * t)), pos=(0, 0, .12 * abs(sin(2 * t))), grip=6 * sin(4 * t), lid=3 * sin(4 * t), tagr=8 * sin(2 * t), look=(10 * sin(t), 4 * sin(2 * t)))
        if f % 45 > 40: add(p, blinkL=.6, blinkR=.6)
HOLD = dict(flat, front=6, grip=38, lid=-6, blinkL=.35, blinkR=.35, brow=-8, jaw=0, look=(0, -6), hL=(5.9, .9, 4.2), hR=(-5.9, .9, 4.2), aL=(-.6, -.3, -1), aR=(.6, -.3, -1), tagr=0, tag=0)
C('Wrestled', 150, False, 0, kb([(12, dict(flat, front=2, look=(0, -8), blinkL=.1, blinkR=.1)), (18, HOLD), (108, HOLD), (113, dict(front=0, back=4, look=(0, 8), blinkL=-.1, blinkR=-.1, jaw=.5)), (116, dict(pos=(0, .4, 0), back=13, grip=-20, lid=16, jaw=1, blinkL=-.3, blinkR=-.3, hL=(7.2, -1, 8.4), hR=(-7.2, -1, 8.4), aL=(.8, 0, .6), aR=(-.8, 0, .6)), 'out'), (126, dict(back=0, front=0, pos=(0, .3, 0), lid=0), 'in'), (131, dict(front=5, jaw=.3)), (136, dict(front=0, pos=(0, .1, 0)), 'in'), (151, dict(home=1))], wrestle_fx))
# the middle one has no hands, so it uses everything else
C('Mid_Souvenir', 120, True, 1, km([(12, dict(MF, lid=34, look=(0, 30), blink=-.25, jaw=.5, tie=-10)), (30, dict(lid=38, look=(0, 30))), (38, dict(lid=8, look=(0, 0), jaw=0, blink=0, h1=8, h2=10), 'in'), (90, dict(lid=8, look=(0, 0), jaw=0, blink=0, h1=8, h2=10, yaw=0)), (100, dict(lid=36, look=(0, 28), jaw=.6), 'o'), (121, dict(home=1))], lambda f, p: (innocent(f, p, 40, 88), add(p, yaw=14 * sin((f - 40) * .13), tier=10 * sin(f * .2))) and None if 40 < f < 88 else None))
def mwash(i):
    t = tau * i / 64; k = ease(min(1, i / 9, (64 - i) / 9)); s, c = sin(4 * t), cos(4 * t); p = {**MID0, **dict(yaw=14 * sin(2 * t), roll=5 * s, pitch=3 * c, lid=42 + 12 * sin(8 * t), lidroll=5 * s, look=(6 * s, 4), blink=.5, jaw=.8, h1=70 + 8 * c, h1r=14 * s, h2=66 + 14 * c, h2r=16 * s, tie=-40 + 20 * c, tier=26 * s)}; return mid({n: lerp(MHOME[n], p[n], k) for n in MID0})
C('Mid_Wash', 64, True, 1, mwash)
C('Mid_Refuse', 89, False, 1, km([(12, dict(MF, look=(0, -12), blink=.1, jaw=.4, lid=0)), (22, dict(jaw=0, lid=-8, blink=.35, tie=-150, pitch=-3, look=(0, -14)), 'o'), (66, dict(jaw=0, lid=-8, blink=.35, tie=-150, pitch=-3, look=(0, -6))), (76, dict(tie=6, jaw=.7, lid=8, blink=-.1), 'in'), (90, dict(home=1))], lambda f, p: add(p, yaw=20 * sin((f - 26) * .42) * ease(min((f - 24) / 5, (64 - f) / 5, 1)), tier=16 * sin((f - 28) * .42)) if 24 < f < 64 else None))
MH = dict(MF, h1=40, h2=34, tel=.6, pitch=9, lid=-6, jaw=.7, blink=-.25, look=(0, 6))
def mw_fx(f, p):
    if 18 <= f <= 108: t = tau * (f - 18) / 45; add(p, pitch=3 * sin(2 * t), pos=(.12 * sin(4 * t), 0, .1 * abs(sin(2 * t))), roll=3 * sin(4 * t), h2=8 * sin(4 * t), look=(14 * sin(t), 0), tie=16 * sin(4 * t), wh=(180 * sin(2 * t), 170 * sin(2 * t + 0), 160 * sin(4 * t)), wh4=170 * sin(4 * t))
C('Mid_Wrestled', 150, False, 1, km([(12, dict(MF, look=(0, 6), jaw=.3)), (18, MH), (108, MH), (116, dict(MF, h1=-50, h2=-50, tel=0, pitch=-13, lid=26, jaw=1, pos=(0, .4, 0)), 'out'), (126, dict(pitch=5, lid=0, h1=20, h2=26, pos=(0, .3, 0))), (134, dict(pitch=-3, h1=-20, h2=-24, pos=(0, .1, 0))), (151, dict(home=1))], mw_fx))
