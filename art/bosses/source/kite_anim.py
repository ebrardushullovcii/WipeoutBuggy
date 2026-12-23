"""CAPTAIN GORGEOUS and his manta's clips, 30 fps, all in place. blender -b -P kite_anim.py  -> work/kite-test.blend
Fly, Dash, Swoop and Fall belong in the air: the game sets the height of the root, FLY_Z is the usual one. Crash, Down_Loop, Take_Off and Wipeout play with the root on the ground."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tools import *
from anim import Track, rot, ease, bump, use, over
from kite import BONES, PEAK, K, TILT, km
FLY_Z = 4.5; h_ = {n: V(b[0]) for n, b in BONES.items()}; HIDE = .001
mv = lambda n, R=None, off=(0, 0, 0), sc=1: about(h_[n], R, off, sc)
mixm = lambda A, B, k, p: (lambda q: Matrix.Translation((A @ p).lerp(B @ p, k)) @ q.to_matrix().to_4x4() @ Matrix.Translation(-p))(A.to_quaternion().slerp(B.to_quaternion(), k))


def fk(P, W):
    """P: rotations on top of the parent. W: bones placed in the world."""
    w = {}
    for n, (h, t, par) in BONES.items():
        if n in W: w[n] = W[n]; continue
        q = P.get(n, ()); w[n] = (w[par] if par else Matrix()) @ about(h, q[0] if len(q) > 0 else None, q[1] if len(q) > 1 else (0, 0, 0), q[2] if len(q) > 2 else 1)
    return w


def face(P, mouth='grin', look=(0, 0), lid=-22, wink=0, brow=0, up=0):
    P['grin'] = (None, (0, 0, 0), 1 if mouth == 'grin' else HIDE); P['oh'] = (None, (0, 0, 0), 1 if mouth == 'oh' else HIDE)
    for t, s in (('_L', 1), ('_R', -1)): P['eye' + t] = (rot(look[1], 0, look[0]),); P['lid' + t] = (rot(lid + (92 * wink if s > 0 else 0)),); P['brow' + t] = (rot(0, -s * brow, 0), V((0, 0, up - (.07 * wink if s > 0 else 0))))


def flap(P, t, amp=1., fold=0, tail=1., droop=0):
    for t_, s in (('_L', 1), ('_R', -1)): P['fin1' + t_] = (rot(3 * sin(t), -s * (13 * amp * sin(t) - fold), 0),); P['fin2' + t_] = (rot(0, -s * (17 * amp * sin(t - .8) - fold), 0),); P['fin3' + t_] = (rot(0, -s * (21 * amp * sin(t - 1.6) - fold * .8), 0),); P['horn' + t_] = (rot(8 * sin(t + s), 0, s * 6 * sin(t)),); P['klid' + t_] = (rot(-6 - 5 * sin(t)),)
    for i in range(4): P['tail%d' % (i + 1)] = (rot(-droop + tail * 7 * sin(t - 1 - .8 * i), 0, tail * 9 * sin(t * 1 - .5 - .9 * i)),)


def stand_on(w, k=1.):
    """The comb sits under both feet."""
    a, b = w['shin_L'], w['shin_R']; c = h_['comb']; q = a.to_quaternion().slerp(b.to_quaternion(), .5); w['comb'] = Matrix.Translation(((a @ c) + (b @ c)) / 2) @ q.to_matrix().to_4x4() @ Matrix.Translation(-c); return w


def air(P, swing=(0, 0, 0), off=(0, 0, 0), kite=(0, 0, 0), koff=(0, 0, 0), stretch=0):
    """Hanging: everything below the knot swings around it."""
    M = Matrix.Translation(PEAK + V(off)) @ rot(*swing).to_4x4() @ Matrix.Translation(-PEAK); W = {'peak': M, 'hips': M @ Matrix.Translation((0, 0, -stretch)), 'kite': mv('kite', rot(*kite), koff)}; return stand_on(fk(P, W))


def fly(f, n=48):
    t = tau * f / n; s = lambda k, p: k * sin(t + p); P = {}; wk = bump(f, 26, 38) if n == 48 else 0
    face(P, look=(16, -4), wink=ease(wk * 1.6), brow=s(5, 0), up=.02); flap(P, t); P['chest'] = (rot(-6 + s(2, -.5), 0, 6 + s(3, 0)),); P['head'] = (rot(s(3, -1), -7 + s(4, .4), 13 + s(4, -.4)),); P['quiff'] = (rot(s(5, -1.6), 0, s(4, 0)),); P['wig'] = (rot(s(1.5, -1)),)
    P['arm_L'] = (rot(s(4, 0), s(3, 1), 0),); P['fore_L'] = (rot(s(4, -.6), 0, 0),); P['hand_L'] = (rot(0, s(6, -1), 0),); P['arm_R'] = (rot(s(6, .5), 6 * wk, 0),); P['fore_R'] = (rot(s(8, -.2) - 22 * bump(f, 28, 34), 0, 0),); P['hand_R'] = (rot(-16 * bump(f, 29, 35)),)
    for t_, k in (('_L', 1), ('_R', -1)): P['thigh' + t_] = (rot(s(5, -.8 + .5 * k), 0, 0),); P['shin' + t_] = (rot(s(6, -1.4 + .5 * k), 0, 0),)
    return P, dict(swing=(4 + s(4, -1.0), s(5, -.3), s(4, 0)), off=(s(.25, 0), 0, s(.28, -.8)), kite=(s(3, .4), s(3, 0), 0), koff=(s(.12, 0), 0, s(.4, -.2)))
def c_fly(f): P, a = fly(f); return air(P, **a)


def c_dash(f):
    """On to the next road: flat out, one fist first, hair in the wind."""
    t = tau * f / 24; s = lambda k, p: k * sin(t + p); P = {}; face(P, look=(0, -16), lid=-6, brow=-8, up=-.02); flap(P, t, 1.7, 0, 1.5); P['chest'] = (rot(-12 + s(2, 0)),); P['head'] = (rot(-30 + s(3, -.6), s(4, 0), 0),); P['quiff'] = (rot(-26 + s(9, -1)),); P['wig'] = (rot(-5 + s(2, 0)),)
    P['arm_R'] = (rot(-128 + s(4, 0), 24, 0),); P['fore_R'] = (rot(-6, 34, 0),); P['arm_L'] = (rot(42 + s(4, 1), -8, 0),); P['fore_L'] = (rot(24, 0, 0),)
    for t_, k in (('_L', 1), ('_R', -1)): P['thigh' + t_] = (rot(34 + 9 * sin(t + (0 if k > 0 else pi))),); P['shin' + t_] = (rot(-16 + 9 * sin(t - .7 + (0 if k > 0 else pi))),)
    return air(P, (52 + s(4, -.5), s(4, .5), 0), (0, .4, s(.16, 0)), (18 + s(3, 0), s(5, 0), 0), (0, -.5, s(.45, .4)))


def c_swoop(f):
    """Frames 0-34 he fixes his hair in the mirror while the manta climbs, then he comes down comb first. Hit on index 43."""
    b = Track(v=[(0, 0), (12, .8, 'out'), (34, 1), (42, 0, 'in')])('v', f); k = Track(v=[(35, 0), (43, 1, 'in'), (50, .85), (68, 0)])('v', f); e = 1 - min(1, f / 8, (72 - f) / 10); t = tau * f / 24; P0, A = fly(0); P = {}; pre = bump(f, 10, 34)
    face(P, look=(16 * (1 - k), -6 + 20 * k), lid=-22 + 14 * k, wink=ease(3 * bump(f, 27, 36)), brow=-9 * k + 6 * pre, up=.05 * pre); flap(P, t * (1 + .5 * b), 1.5 * (1 - k) + .3, 34 * k); P['chest'] = (rot(-8 * b + 24 * k, 0, 10 * pre),); P['head'] = (rot(-5 * pre - 6 * k, -9 * pre + 7 * sin(f * .55) * pre, 15 * (1 - k)),); P['quiff'] = (rot(-34 * k + 5 * sin(f * .6) * (1 - k)),); P['wig'] = (rot(-6 * k),)
    P['arm_L'] = (rot(-6 * pre + 48 * k, -10 * pre, 0),); P['fore_L'] = (rot(-10 * pre + 20 * k),); pat = sin(f * .9) * pre; P['arm_R'] = (rot(-30 * pre + 40 * k, 92 * pre + 20 * k, 0),); P['fore_R'] = (rot(10 * pat, 62 * pre, -20 * pre),); P['hand_R'] = (rot(0, 26 * pat + 20 * pre, 0),)
    for t_, s in (('_L', 1), ('_R', -1)): P['thigh' + t_] = (rot(12 * b - 26 * k),); P['shin' + t_] = (rot(20 * b - 6 * k - 24 * k),)
    a = dict(swing=(4 + 26 * b - 62 * k, 0, 0), off=(0, .9 * b - 1.6 * k, 1.5 * b - 3.1 * k), kite=(-13 * b + 26 * k, 0, 0), koff=(0, .9 * b - 1.6 * k, 1.8 * b - 2.5 * k)); M = air(P, **a)
    if e > 0: N = air(*[P0], **A); M = {n: mixm(M[n], N[n], ease(e), h_[n]) if n not in ('grin', 'oh', 'hood') else M[n] for n in M}
    return M


def flail(P, a, amp=1.):
    for t_, s in (('_L', 1), ('_R', -1)):
        q = a + (0 if s > 0 else 2.1); P['arm' + t_] = (rot(30 * amp * sin(q), -s * (74 + 26 * cos(q)) * amp, 0),); P['fore' + t_] = (rot(26 * amp * sin(q - .9), -s * 34 * amp, 0),); P['thigh' + t_] = (rot(34 * amp * sin(q * 1 + 1)),); P['shin' + t_] = (rot(30 + 26 * amp * cos(q + 1)),)
def c_fall(f):
    t = tau * f / 20; P = {}; face(P, 'oh', lid=-38, brow=-20, up=.09); flap(P, 2 * t, .35, 48, 1.4, 34); flail(P, 2 * t); P['chest'] = (rot(8 * sin(t)),); P['head'] = (rot(-14 + 6 * sin(2 * t), 9 * sin(t), 0),); P['quiff'] = (rot(-46 + 13 * sin(2 * t)),); P['wig'] = (rot(-9 + 3 * sin(2 * t)),)
    return air(P, (12 * sin(t), 14 * cos(t), 18 * sin(t)), (0, 0, 0), (-16 + 7 * sin(t), 13 * sin(t + 1), 0), (0, .3, -.7 + .2 * sin(t)))


# ------------------------------------------------------------------ on the ground
LIE = V((0, 9.4, .95)) - K; LR = (14, 0, 0)           # the manta flat on her belly, ten metres behind him
TWIST = lambda k: rot(0, 76 * k, 0) @ rot(-78 * k)       # along the ground the strap turns its broad side with the hearts to whoever drives past
def ground(P, y=0., z=0., R=(0, 0, 0), peak=None, kite=None, kr=None, pull=1.):
    """Standing: hips at a place, the knot anywhere, the manta anywhere."""
    W = {'hips': mv('hips', rot(*R), (0, y, z)), 'kite': mv('kite', rot(*(kr or LR)), kite if kite is not None else LIE)}; W['peak'] = mv('peak', TWIST(pull) if peak is not None else None, (peak - PEAK) if peak is not None else (0, 0, 0)); w = fk(P, W); w['comb'] = mv('comb', rot(0, 0, 24), (0, .3, -.1)); return w
def run_(P, t, amp=1.):
    for t_, s in (('_L', 1), ('_R', -1)): q = t + (0 if s > 0 else pi); P['thigh' + t_] = (rot(-8 - 52 * amp * sin(q)),); P['shin' + t_] = (rot(10 + 44 * amp * (1 + cos(q)) * .8),); P['arm' + t_] = (rot(-52 + 46 * amp * sin(q), 0, 0),); P['fore' + t_] = (rot(-34, 0, 0),)
KNOT = V((0, 4.7, 2.1))
def c_down(f):
    """Seven seconds of this: he runs, the elastic wins. Hot pink underpants, stretched right across the road."""
    t = tau * f / 60; q = tau * f / 15; pull = Track(v=[(0, 0), (34, 1), (42, 1.06), (47, -.35, 'in'), (54, .1), (60, 0)])('v', f); P = {}; hit = bump(f, 44, 56); face(P, 'oh' if 42 < f < 57 else 'grin', look=(0, 4), lid=-26 - 14 * hit, brow=-14 - 8 * hit, up=.04 * hit); run_(P, q, .5 + .5 * max(0, pull)); flap(P, 2 * t, .3, 6, .6, 3); P['chest'] = (rot(12 * pull),); P['head'] = (rot(-20 * pull + 6 * sin(q), 5 * sin(q * .5) * 0, 10 * sin(t)),); P['quiff'] = (rot(14 * hit + 8 * sin(q) - 6),); P['wig'] = (rot(5 * hit, 5 * sin(2 * t), 0),)
    for t_, s in (('_L', 1), ('_R', -1)): P['klid' + t_] = (rot(26 - 40 * hit),)
    return ground(P, -2.1 * pull + .3, -.02 + .1 * abs(sin(q)), (30 * pull - 8 * hit, 4 * sin(q), 0), KNOT + V((0, -.5 * pull, .15 * hit + .06 * sin(q))), LIE + V((0, -.35 * max(0, pull), 0)), (14 - 3 * hit, 0, 2 * sin(t)))


def c_crash(f):
    """The root is on the ground. He lands on his feet, she lands behind him, the elastic sits him down, up he gets."""
    d = c_down(0); P = {}; z = Track(z=[(0, 1.9), (5, 0, 'in'), (8, -.35, 'out'), (13, 0), (17, 0), (22, -1.35, 'in'), (32, -1.35), (39, .3, 'out'), (44, 0, 'in')])('z', f); y = Track(y=[(0, 0), (16, 0), (22, 1.5, 'in'), (32, 1.5), (42, .3)])('y', f); sit = Track(v=[(16, 0), (22, 1, 'in'), (31, 1), (38, 0)])('v', f); a = 1 - ease(f / 9); hit = bump(f, 4, 13); fall = Track(v=[(0, 0), (15, 1, 'in')])('v', f)
    face(P, 'oh', lid=-40 + 30 * bump(f, 23, 33), brow=-22, up=.08); flail(P, f * 1.1, a); flap(P, f * .6, .3, 48 * (1 - fall) - 14 * bump(f, 14, 24), 1, 24 * (1 - fall)); P['chest'] = (rot(16 * hit - 10 * sit),); P['head'] = (rot(12 * hit - 8 * sit, 12 * sin(f * .5) * sit, 0),); P['quiff'] = (rot(-40 * a + 30 * hit + 26 * bump(f, 21, 30)),); P['wig'] = (rot(7 * hit, 12 * ease((f - 21) / 5), 0),)
    for t_, s in (('_L', 1), ('_R', -1)):
        if f > 9: P['arm' + t_] = (rot(20 * sit, -s * 20 * sit, 0),)
        P['thigh' + t_] = (rot(-46 * sit - 22 * hit),); P['shin' + t_] = (rot(54 * sit + 40 * hit),)
    M = ground(P, y, z, (6 * hit - 12 * sit, 0, 0), PEAK.lerp(KNOT, ease(f / 15)), V((0, 0, -1.2)).lerp(LIE, fall) + Z * (2.2 * bump(f, 0, 15) + .5 * bump(f, 15, 23)), (-16 + 30 * fall, 10 * sin(f * .4) * (1 - fall), 0), pull=ease(f / 15)); e = ease((f - 34) / 10)
    if e > 0: M = {n: mixm(M[n], d[n], e, h_[n]) if n not in ('grin', 'oh', 'hood') else (d[n] if f > 38 else M[n]) for n in M}
    return M


def c_takeoff(f):
    """She takes off first, the elastic follows, and he comes last."""
    d, a = c_down(0), c_fly(0); up = Track(v=[(4, 0), (26, 1)])('v', f); P = {}; q = tau * f / 12; z = Track(z=[(0, 0), (27, 0), (30, -.25), (37, 3.6, 'out'), (44, -.7), (50, 0)])('z', f); go = ease((f - 28) / 8)
    face(P, 'oh' if 22 < f < 42 else 'grin', look=(0, -20 * up), lid=-34, brow=-18, up=.07); run_(P, q, .8 * (1 - go)); flap(P, f * .75, 2.0 * up * (1 - .5 * ease((f - 34) / 12)) + .2, 0); P['head'] = (rot(-26 * up * (1 - go)),); P['quiff'] = (rot(40 * bump(f, 29, 40) - 30 * bump(f, 38, 49)),); P['wig'] = (rot(9 * bump(f, 29, 40)),)
    if go > 0: flail(P, f * .8, go * (1 - ease((f - 40) / 10)))
    kite = LIE.lerp(V((0, 0, 2.2)), up); kite = kite.lerp(V((0, 0, 0)), ease((f - 30) / 16)) + V((0, -.0, .4 * sin(f * .8) * up)); knot = KNOT.lerp(PEAK + Z * 2.0, up).lerp(PEAK + Z * z * .7, ease((f - 28) / 9)); w = ground(P, .3 * (1 - go), z * (1 if f > 27 else 0), (0, 0, 0), knot, kite, (14 * (1 - up), 0, 0)); w['peak'] = mv('peak', TWIST(1 - ease(up * 1.3)), knot - PEAK); s = stand_on(dict(w))['comb']; w['comb'] = mixm(w['comb'], s, ease((f - 26) / 5), h_['comb'])
    e0, e1 = 1 - ease(f / 6), ease((f - 39) / 11)
    for T, e in ((d, e0), (a, e1)):
        if e > 0: w = {n: mixm(w[n], T[n], e, h_[n]) if n not in ('grin', 'oh', 'hood') else w[n] for n in w}
    return w


SW = 58         # the elastic snaps: damage step 3 from here on
def c_wipeout(f):
    P = {}; z = Track(z=[(0, FLY_Z), (22, 0, 'in'), (26, -.4, 'out'), (31, 0), (37, .9, 'out'), (42, 0, 'in'), (50, 1.7, 'out'), (57, 1.9), (62, -.5, 'in'), (67, 0), (148, 0), (156, -1.42, 'in'), (159, -1.28), (162, -1.4)])('z', f); kz = Track(z=[(0, FLY_Z), (22, 3.4), (31, 2.6), (37, 5), (42, 3.4), (50, 6.8), (57, 7.6), (66, 11, 'out'), (92, .2), (134, .2), (142, -.5), (172, 34, 'in')])('z', f); ky = Track(y=[(57, 0), (66, 2), (92, 1.2), (142, 1.2), (172, 26, 'in')])('y', f); kx = Track(x=[(62, 0), (92, 2.7), (142, 2.7), (172, -8, 'in')])('x', f)
    look_up = Track(v=[(114, 0), (121, 1), (150, 1), (158, 0)])('v', f); pat = Track(v=[(80, 0), (86, 1), (98, 1), (101, 0), (106, 0), (110, 1), (116, 1), (120, 0)])('v', f); beg = Track(v=[(136, 0), (143, 1), (150, 1), (156, 0)])('v', f); sit = Track(v=[(149, 0), (156, 1, 'in')])('v', f); proud = Track(v=[(170, 0), (176, 1)])('v', f); tug = 1 if 22 <= f < SW else 0; dz = Track(v=[(60, 0), (64, 1), (82, 0)])('v', f)
    face(P, 'grin' if f > 172 else 'oh', look=(0, -14 * look_up), lid=-36 + 14 * proud, wink=ease(2 * bump(f, 178, 190)), brow=-20 + 26 * proud, up=.08); flap(P, f * (1.1 if f < SW else .42), 1.8 if f < SW else 1.1, 0, 1.6 if f < SW else 1)
    a = 1 - ease((f - 18) / 6)
    if f < 24: flail(P, f * .9, a)
    P['chest'] = (rot(12 * bump(f, 22, 31) + 9 * sin(f * .45) * dz - 8 * look_up + 14 * sit * (1 - proud) + 0 * pat, 9 * sin(f * .4) * dz, 0),); P['head'] = (rot(-26 * look_up + 14 * sit * (1 - proud) + 8 * pat - 9 * proud, 14 * sin(f * .4 - .6) * dz + 7 * proud, 15 * look_up * (1 - .4 * beg) + 10 * proud),); P['quiff'] = (rot(-20 * a + 16 * sin(f * .7) * tug),); P['wig'] = (rot(4 * sin(f * .7) * tug),)
    for t_, s in (('_L', 1), ('_R', -1)):
        r = 1 if s < 0 else 0; swing = sin(f * 1.0 + (0 if s > 0 else 1.2)); q = f * .85 + (0 if s > 0 else pi)
        if f >= 20:
            P['arm' + t_] = (rot(-20 * pat - 66 * beg + 24 * sit * (1 - proud) + 10 * dz * swing, -s * (tug * (58 + 16 * swing) + 100 * pat + 44 * beg + 60 * proud * r + 14 * dz), 0),); P['fore' + t_] = (rot(-24 * pat * 0 - 10 * beg, -s * (tug * 20 + (66 + 9 * swing) * pat + 20 * beg + 84 * proud * r), 0),); P['hand' + t_] = (rot(0, -s * 24 * pat, 0),)
            P['thigh' + t_] = (rot(-62 * sit - 30 * bump(f, 22, 31) + tug * 30 * sin(q) * (z > .15)),); P['shin' + t_] = (rot(70 * sit + 50 * bump(f, 22, 31) + tug * 26 * (1 + cos(q)) * (z > .15)),)
    hop = .35 * abs(sin(f * .8)) * beg; W = {'hips': mv('hips', rot(0, 0, 0), (0, .2 * sit, z + hop))}; spin = Track(v=[(SW, 0), (84, -360)])('v', f); bank = -14 * bump(f, 62, 92); roll = Track(v=[(142, 0), (150, -10), (172, -34)])('v', f)
    W['kite'] = mv('kite', rot((spin if f < 84 else 0) + Track(v=[(84, 0), (96, 11), (142, 11), (156, 40)])('v', f), bank + roll * .5, 13 * ease((f - 84) / 10) + roll), (kx, ky, kz)); W['peak'] = mv('peak', None, (0, .0 * z, z + (kz - z) * .55 + .12 * sin(f * 2.2) * tug)); w = fk(P, W); up = Matrix.Translation(Z * 1); w['comb'] = mixm(stand_on(dict(w))['comb'], mv('comb', rot(0, 0, 24), (0, .3, -.1)), ease((f - 18) / 5), h_['comb'])
    if f >= SW - 1:
        t = f - SW + 1; H = w['head']; n = 'hood'       # the underpants come down over his head, stay a while, and leave again
        if f < 100: k = min(1, max(0, t / 4)); w[n] = Matrix.Translation(Z * 5 * (1 - k)) @ H @ mv(n, rot(0, 0, 0), (0, 0, .16 * bump(f, 62, 70)))
        else: u = min(1, (f - 100) / 15); g = V((-2.7, -1.3, .75)); q = (H @ h_[n]).lerp(g, u) + Z * 9 * u * (1 - u); w[n] = Matrix.Translation(q) @ rot(300 * u + 60 * 0, 80 * u, 40 * u).to_4x4() @ Matrix.Translation(-h_[n])
        seat = km(0, -1.25, .78); on_her = w['kite'] @ Matrix.Translation(seat) @ rot(-14 + 7 * sin(f * .3) * bump(f, 92, 140), 5 * sin(f * .22), 0).to_4x4() @ Matrix.Scale(1.5, 4) @ Matrix.Translation(-V((0, -.02, 4.62))); h = h_['wig']; t = f - 61
        if t > 0:       # ... and the hair was never his
            k = min(1, t / 31); A = (H @ h); q = A.lerp(on_her @ h, k) + Z * 4 * 5.2 * k * (1 - k) * (1 - k * .4); R = rot(-540 * ease(k), 60 * sin(k * 5) * (1 - k), 0).to_quaternion() if k < .6 else rot(-540 * ease(k)).to_quaternion().slerp(on_her.to_quaternion(), ease((k - .6) / .4)); w['wig'] = on_her if k >= 1 else Matrix.Translation(q) @ R.to_matrix().to_4x4() @ Matrix.Scale(1 + .5 * k, 4) @ Matrix.Translation(-h); w['quiff'] = w['wig'] @ mv('quiff', rot(9 * sin(f * .5)))
        else: w['wig'] = H @ mv('wig'); w['quiff'] = w['wig'] @ mv('quiff')
        c = V((1.34, -1.02, 4.12)); Mk = w['kite']; hold = Mk @ Matrix.Translation(km(0, -4.1, -.15)) @ (TILT @ rot(8, 0, 0)).to_4x4() @ rot(0, 0, -139 + 180 * 0).to_4x4() @ Matrix.Scale(1.55, 4) @ Matrix.Translation(-c); h = h_['mirror']; t = f - SW
        if t >= 0: k = min(1, t / 40); w['mirror'] = hold if k >= 1 else Matrix.Translation((w['hand_L'] @ h).lerp(hold @ h, k) + Z * 4 * 4.4 * k * (1 - k)) @ rot(0, 0, 0).to_quaternion().slerp(hold.to_quaternion(), k).to_matrix().to_4x4() @ rot(720 * ease(k)).to_4x4() @ Matrix.Scale(1 + .55 * k, 4) @ Matrix.Translation(-h)
        for t_, s in (('_L', 1), ('_R', -1)): w['horn' + t_] = w['kite'] @ mv('horn' + t_, rot(-6, 0, -s * 14 * ease((f - 92) / 6))); w['klid' + t_] = w['kite'] @ mv('klid' + t_, rot(-22 * bump(f, 60, 90) - 8 + (84 * ease(2 * bump(f, 122, 134)) if s > 0 else 0)))
    return w


CLIPS = (('Fly', 48, True, c_fly), ('Dash', 24, True, c_dash), ('Swoop', 72, False, c_swoop), ('Fall', 20, True, c_fall), ('Crash', 44, False, c_crash), ('Down_Loop', 60, True, c_down), ('Take_Off', 50, False, c_takeoff), ('Wipeout', 196, False, c_wipeout))
def entrance(f):
    """Down out of the sun, a full turn for the audience, one hand through the hair, wink."""
    g = min(48, max(0, f - 62)) if f > 62 else 0; P, A = fly((f - 110) % 48); k = 1 - ease(f / 42); show_ = bump(f, 40, 86); wk = ease(2.2 * bump(f, 70, 88)); face(P, look=(10 * (1 - show_), 0), wink=wk, brow=7 * show_, up=.05 * show_); P['arm_R'] = (rot(-24 * show_, 104 * show_ + 6 * sin(f * .3) * show_, 0),); P['fore_R'] = (rot(0, 60 * show_, 0),); P['chest'] = (rot(-6 - 12 * show_),); P['head'] = (rot(-8 * show_, -8 * show_, 13 * (1 - show_)),); P['quiff'] = (rot(12 * sin(f * .35) * bump(f, 26, 60) - 20 * k),)
    turn = -360 * ease((f - 6) / 40); M = air(P, **A); G = Matrix.Translation(Z * 13 * k * k + Y * 7 * k) @ rot(0, 0, turn).to_4x4(); M = {n: G @ m for n, m in M.items()}; M['root'] = Matrix(); return M
CLIPS = (('Entrance', 110, False, entrance),) + CLIPS
SCALED = ('grin', 'oh', 'hood', 'wig', 'quiff', 'mirror')
def clips(arm, only=()):
    for n, N, loop, fn in CLIPS:
        if only and n not in only: continue
        def one(f, fn=fn, n=n):
            w = fn(f)
            if n != 'Wipeout' or f < SW - 1: w['hood'] = w['head'] @ mv('hood')
            return w
        world_clip(arm, BONES, n, N, loop, one, SCALED)


if __name__ == '__main__':
    bpy.ops.wm.open_mainfile(filepath=WORK + '/kite-raw.blend'); quick_clear(); S = bpy.context.scene; S.render.fps = 30; obs = [o for o in D.objects if o.name.startswith('KC_S')]; arm = rig('KC_Rig', BONES, obs); clips(arm); bpy.ops.wm.save_as_mainfile(filepath=WORK + '/kite-test.blend')
