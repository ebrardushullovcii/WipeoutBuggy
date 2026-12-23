"""What Lord Thermidor does. 30 frames a second, everything in place, frame 1 is the first.
A pose is a dictionary: bone -> (rx, ry, rz) in degrees or (rx, ry, rz, dx, dy, dz) or (..., size), about the bone's own head and in the axes of the rest pose, on top of its parent.
'W:bone' -> a world matrix instead. 'arm_L' / 'arm_R' -> Arm(wrist, direction the claw points, twist, room): two-bone reach, the claw follows.
X turns: + leans forward. Y turns: + tips to his left. Z turns: + looks to his left. For a lid + is shut and - is open."""
from lord import *
import anim
from anim import Track, ease, over, bump, rot
I3 = Matrix.Identity(3); GONE = (0, 0, 0, 0, 0, 0, .001)
TURN = tau * WR_                       # metres for one turn of the wheels
SCALED = ('bib', 'bib_roll', 'platter_lid', 'platter', 'chest', 'trolley', 'gravy', 'bell', 'monocle')
HEAD = {n: V(b[0]) for n, b in BONES.items()}
REST = {'L': V(BONES['claw_L'][0]), 'R': V(BONES['claw_R'][0])}
TIP = {'L': big((4.45, -.98, 9.75)) - WR, 'R': flip((big((4.45, -.98, 9.75)) - WR) * SMALL)}      # from the wrist to the tip of the closed claw


class Arm:
    def __init__(s, wrist, way=(0, 0, 1), twist=0, room='chest', pole=(.35, .5, -1)): s.wrist, s.way, s.twist, s.room, s.pole = V(wrist), V(way).normalized(), twist, room, pole
    def mix(a, b, t): return Arm(a.wrist.lerp(b.wrist, t), a.way.lerp(b.way, t) if a.way.dot(b.way) > -.95 else V((0, -t, 1 - 2 * t)), a.twist + (b.twist - a.twist) * t, b.room if t > .5 else a.room, tuple(V(a.pole).lerp(V(b.pole), t)))
def rest(t): return Arm(REST[t])
def tip(t, p, way, twist=0, room='chest', **k):
    """An arm whose claw tip is at p."""
    return Arm(V(p) - turned(way, twist) @ TIP[t], way, twist, room, **k)
def turned(way, twist): w = V(way).normalized(); return Matrix.Rotation(radians(twist), 3, w) @ (Z.rotation_difference(w).to_matrix())
def arms(t, f, *keys):
    """Goes through (frame, Arm or None for the rest pose, easing)."""
    q = [(k[0], k[1] or rest(t), k[2] if len(k) > 2 else 's') for k in keys]
    if f <= q[0][0]: return q[0][1]
    for a, b in zip(q, q[1:]):
        if f <= b[0]: u = (f - a[0]) / (b[0] - a[0]); return a[1].mix(b[1], {'s': ease, 'l': lambda t: t, 'in': lambda t: t * t, 'out': lambda t: 1 - (1 - t) ** 2, 'o': over}[b[2]](u))
    return q[-1][1]


def solve(P):
    """One world matrix per bone."""
    W = {}
    for n, (h, t, par) in BONES.items():
        h = V(h); up = W[par] if par else Matrix(); k = P.get('W:' + n)
        if k is not None: W[n] = k; continue
        if n in ('arm1_L', 'arm1_R', 'arm2_L', 'arm2_R', 'claw_L', 'claw_R'):
            t_ = n[-1]; A = P.get('arm_' + t_)
            if A:
                s = 1 if t_ == 'L' else -1; m = V if s > 0 else flip; C = W['chest'] if A.room == 'chest' else Matrix(); size = up.to_scale().x
                if n[:4] == 'arm1':
                    a = up @ m(SH); w = C @ A.wrist; l1, l2 = (EL - SH).length * size, (WR - EL).length * size; d = w - a; D_ = min(max(d.length, .3), (l1 + l2) * .998); d.normalize(); x = (l1 * l1 - l2 * l2 + D_ * D_) / (2 * D_); po = C.to_3x3() @ V((s * A.pole[0], A.pole[1], A.pole[2])); po = (po - d * po.dot(d)).normalized(); e = a + d * x + po * sqrt(max(0, l1 * l1 - x * x)); A.e, A.w = e, a + d * D_
                    q = (up.to_3x3() @ (m(EL) - m(SH))).rotation_difference(e - a); W[n] = Matrix.Translation(a) @ (q.to_matrix() @ up.to_3x3()).to_4x4() @ Matrix.Translation(-m(SH)); continue
                if n[:4] == 'arm2':
                    q = (up.to_3x3() @ (m(WR) - m(EL))).rotation_difference(A.w - A.e); W[n] = Matrix.Translation(A.e) @ (q.to_matrix() @ up.to_3x3()).to_4x4() @ Matrix.Translation(-m(EL)); continue
                R = (C.to_3x3().normalized() @ turned(A.way, A.twist)); W[n] = Matrix.Translation(A.w) @ (R * size).to_4x4() @ Matrix.Translation(-m(WR)); 
                r = P.get(n)
                if r: W[n] = W[n] @ about(h, rot(*r[:3]))
                continue
        r = P.get(n, ()); r = tuple(r) + (0,) * (6 - len(r)) + (1,) if len(r) < 7 else r
        if n == 'napkin': p = up @ h; q = up.to_quaternion(); up = Matrix.Translation(p) @ (q.slerp(Quaternion((1, 0, 0, 0)), .8).to_matrix() * up.to_scale().x).to_4x4() @ Matrix.Translation(-h)      # cloth hangs down, whatever the arm does
        W[n] = up @ about(h, rot(*r[:3]), r[3:6], r[6])
    return W


def add(*Q):
    out = {}
    for q in Q:
        for n, r in q.items():
            if n in out and isinstance(r, tuple) and isinstance(out[n], tuple):
                a, b = [tuple(x) + (0,) * (6 - len(x)) + (1,) if len(x) < 7 else tuple(x) for x in (out[n], r)]; out[n] = tuple(x + y for x, y in zip(a[:6], b[:6])) + (a[6] * b[6],)
            else: out[n] = r
    return out
def fade(q, k): return {n: tuple(x * k for x in r[:6]) + ((1 + (r[6] - 1) * k,) if len(r) > 6 else ()) if isinstance(r, tuple) else r for n, r in q.items()}
SIDES = (('_L', 1), ('_R', -1))


# ---- pieces that several moves share
def legs(w, k=1, lift=0):
    """Ten tiny legs paddle: w in radians."""
    return {'legs_F_L'.replace('F_', 'F') if 0 else 'legs_FL': (12 * k * sin(w), -13 * k * cos(w) - lift, 16 * k * sin(w)), 'legs_BL': (12 * k * sin(w + 2.4), -13 * k * cos(w + 2.4) - lift, 16 * k * sin(w + 2.4)), 'legs_FR': (12 * k * sin(w + pi), 13 * k * cos(w + pi) + lift, -16 * k * sin(w + pi)), 'legs_BR': (12 * k * sin(w + 5.5), 13 * k * cos(w + 5.5) + lift, -16 * k * sin(w + 5.5))}
def pincers(l=0, r=0): return {'pincer_L': (0, -l, 0), 'pincer_R': (0, r, 0)}
def feel(rx=0, ry=0, k=1.4, spread=0):
    """Both feelers bend: ry + goes to his left, rx + forward."""
    q = {}
    for t, s in SIDES:
        for i in (1, 2, 3): q['feeler%d%s' % (i, t)] = (rx * k ** (i - 1), ry * k ** (i - 1) + s * spread * k ** (i - 1), 0)
    return q
def tail(rx=0, ry=0, rz=0, k=1.15): return {n: (rx * k ** i, ry * k ** i, rz * k ** i) for i, n in enumerate(('tail1', 'tail2', 'tail3', 'fan'))}
def lids(l=0, r=0): return {'lid_L': (l, 0, 0), 'lid_R': (r, 0, 0)}
def wheels(deg, wob=0, spin=None): q = {'wheel_' + k: (deg, 0, 0) for k in WHEEL}; return q
def dizzy(w, k=1):
    """Half a turn of the stalks shows the spirals. The lids stay where they are and open."""
    q = {}
    for (t, s), h in zip(SIDES, (0, 2.1)):
        ax = (EC(s) - EB(s)).normalized(); R = Matrix.Rotation(pi * k, 3, ax); sw = rot(9 * k * sin(w + h), 9 * k * cos(w + h), 0); q['R:stalk' + t] = sw @ R; q['R:lid' + t] = R.inverted() @ rot(-24 * k, 0, 0)
    return q
def hidden(): return {'bib_roll': GONE}


_solve = solve
def solve(P):
    """Also takes 'R:bone' -> a turn that is already a matrix."""
    R = {k[2:]: v for k, v in P.items() if k[:2] == 'R:'}
    if not R: return _solve(P)
    W = {}
    for n, r in R.items():
        W0 = _solve({**P, **{'W:' + k: v for k, v in W.items()}}); par = BONES[n][2]; W[n] = W0[par] @ about(BONES[n][0], r)
    return _solve({**P, **{'W:' + k: v for k, v in W.items()}})


FAN = [V((x, y, z)) for x, y, z in ((0, 8.61, .02), (0, 8.9, .2), (0, 7.5, .9), (.45, 8.6, .08), (-.45, 8.6, .08), (.9, 8.6, .26), (-.9, 8.6, .26), (1.35, 8.5, .4), (-1.35, 8.5, .4), (1.8, 8.2, .9), (-1.8, 8.2, .9), (2.12, 7.6, 1.6), (-2.12, 7.6, 1.6))]      # the lowest edge of the fan in the rest pose
_free = solve
def solve(P):
    """The tail never goes through the ground. If the fan would, the whole tail bends up a little more."""
    W = _free(P); low = lambda W: min((W['fan'] @ p).z for p in FAN)
    if low(W) >= .02: return W
    go = lambda d: _free(add(P, {n: (d * k, 0, 0) for n, k in (('tail1', .5), ('tail2', .8), ('tail3', 1), ('fan', 1))})); s = 1 if low(go(2)) > low(go(-2)) else -1; a, b = 0, 45
    for _ in range(9):
        m = (a + b) / 2
        if low(go(s * m)) < .02: a = m
        else: b = m
    return go(s * b)


# ---- the basic loop
def bad_wheel(w, k=1): return {'W?': None} if 0 else {'wheel_FL': (0, 7 * k * sin(w), 15 * k * sin(w + .6))}
def roll(f):
    t = tau * f / 48; P = {'trolley': (.5 * sin(4 * t), .8 * sin(4 * t + 1), .7 * sin(4 * t), 0, 0, .03 + .03 * sin(8 * t)), 'chest': (1.2 * sin(2 * t), 1.6 * sin(t), 1.5 * sin(t + .5)), 'head': (-1.2 * sin(2 * t - .4), -1.4 * sin(t), -1.5 * sin(t + .5)), 'napkin': (6 * sin(2 * t + 1) - 5, 5 * sin(2 * t), 0), 'platter_lid': (1.2 * sin(4 * t + 1), 1.5 * sin(4 * t), 0, 0, 0, .02 + .02 * sin(8 * t)), 'bell': (2 * sin(4 * t), 2 * sin(4 * t + 2), 0), 'gravy': (1.5 * sin(4 * t + 2), 1.5 * sin(4 * t), 0)}
    P = add(P, legs(4 * t), feel(-3 + 2 * sin(2 * t), 2.2 * sin(2 * t + 1)), tail(1.5 * sin(2 * t), 0, 4 * sin(t)), lids(1.5 * sin(t), 1.5 * sin(t)), pincers(3 + 3 * sin(2 * t), 3 + 3 * sin(2 * t + 2)), hidden())
    for k in WHEEL: P['R:wheel_' + k] = (rot(0, 6 * sin(4 * t), 14 * sin(4 * t + .6)) if k == 'FL' else I3) @ rot(degrees(t))
    P['arm_L'] = Arm(REST['L'] + V((.05 * sin(2 * t), 0, .12 * sin(2 * t))), (.03 * sin(2 * t + 1), -.05, 1)); P['arm_R'] = Arm(REST['R'] + V((.05 * sin(2 * t), 0, .12 * sin(2 * t + 2.2))), (.03 * sin(2 * t + 2), -.05, 1)); return P
degrees = math.degrees
def base(): q = roll(0); q.pop('arm_L'); q.pop('arm_R'); return q
A0 = {t: roll(0)['arm_' + t] for t in 'LR'}
def rest(t): return A0[t]


def slide(s):
    """Rolls to his side s. Everything loose stays behind, the face doesn't."""
    def fn(f):
        t = tau * f / 24; P = {'trolley': (.8 * sin(3 * t), s * (4 + 1.6 * sin(2 * t)), 2 * sin(t), 0, 0, .05 + .05 * sin(2 * t)), 'chest': (0, -s * (17 + 2 * sin(t)), 0), 'head': (0, s * (5 + 1 * sin(t)), 0), 'napkin': (4 * sin(2 * t), -s * (38 + 9 * sin(2 * t)), 0), 'platter_lid': (0, -s * 5 + 2 * sin(3 * t), 0, 0, 0, .06), 'bell': (0, -s * (9 + 4 * sin(3 * t)), 0), 'gravy': (0, -s * (6 + 3 * sin(2 * t)), 0)}
        P = add(P, legs(3 * t, 1.9, 8), feel(0, -s * (15 + 3 * sin(2 * t)), 1.25), tail(0, 0, s * (7 + 2 * sin(t))), lids(0, 0), pincers(8 + 6 * sin(2 * t), 8 + 6 * sin(2 * t + 2)), hidden())
        for k in WHEEL: P['R:wheel_' + k] = rot(0, 3 * sin(3 * t + len(k)), 5 * sin(3 * t) + (16 * sin(3 * t + 1) if k == 'FL' else 0))
        for a, q in SIDES: P['arm' + a] = Arm(REST[a[1]] + V((-s * .55 + (.25 if q == s else -.1) * q, -.1, .5 if q == s else .1 + .15 * sin(2 * t))), (-s * .35 + .06 * sin(2 * t + q), -.05, 1))
        return P
    return fn


def snip(f):
    c = Track(y=[(0, 0), (10, .15), (34, .45, 's'), (39, -1.5, 'in'), (45, -1.4), (71, 0)], rx=[(0, 0), (11, -5), (33, -11), (39, 19, 'in'), (46, 16), (71, 0)], rz=[(0, 0), (12, 8), (33, 15), (39, -9, 'in'), (47, -7), (71, 0)],
              o=[(0, 3), (9, 42), (13, 0, 'in'), (17, 2), (22, 44), (25, 0, 'in'), (28, 2), (34, 52, 'o'), (38, 50), (39.5, -2, 'l'), (46, 0), (58, 14), (71, 3)], tx=[(0, 0), (34, -2), (39, 4, 'in'), (71, 0)], lr=[(0, 0), (12, -14), (39, 14), (71, 0)])
    k = f - (13 if f < 25 else 25 if f < 39 else 39); hit = math.exp(-max(0, k) / 3) * sin(max(0, k) * 1.9) if f >= 13 else 0
    P = add(base(), {'trolley': (c('tx', f), 0, 0, 0, c('y', f), 0), 'chest': (c('rx', f), 0, c('rz', f)), 'head': (-c('rx', f) * .7 + 3 * hit, 0, -c('rz', f) * .8)}, lids(c('lr', f) * .6, c('lr', f)), feel(-c('rx', f) * .8 + 6 * hit, 0), tail(-c('rx', f) * .5), legs(f * .5, .8 * bump(f, 0, 71)))
    P['pincer_L'] = (0, -c('o', f), 0); w = REST['L']
    P['arm_L'] = arms('L', f, (0, None), (10, Arm(w + V((-.1, .2, 1.9)), (.1, .12, 1))), (13, Arm(w + V((-.1, .1, 1.7)), (.12, .0, 1)), 'in'), (21, Arm(w + V((-.1, .2, 2.0)), (.1, .16, 1))), (25, Arm(w + V((-.1, .1, 1.8)), (.12, .0, 1)), 'in'), (34, Arm(w + V((.2, 1.0, 1.7)), (.14, .5, 1), 0)), (39, Arm((2.6, -2.75, 6.6), (-.32, -1, -.2), 0), 'in'), (46, Arm((2.6, -2.6, 6.5), (-.3, -1, -.26), 0)), (71, None))
    P['arm_R'] = arms('R', f, (0, None), (34, Arm(REST['R'] + V((.1, -.2, -.3)), (.1, -.25, 1))), (40, Arm(REST['R'] + V((-.3, .5, .1)), (-.3, .1, 1)), 'in'), (71, None)); return P


def held(W, room, p, R=I3, sc=1): return Matrix.Translation(room) @ (R * sc).to_4x4() @ Matrix.Translation(-V(p))
def claw_tip(P, t, off=(0, 0, 0)): W = _solve({k: v for k, v in P.items() if k[:2] != 'W:'}); return W['claw_' + t] @ (REST0[t] + TIP[t] + V(off))
REST0 = {'L': V(BONES['claw_L'][0]), 'R': V(BONES['claw_R'][0])}


def butter(f):
    """Picks up the gravy boat, takes his time, and pours. Lands on frame 36."""
    ear = BOAT + rot(0, 0, 28) @ V((1.0, 0, .8)); c = Track(rx=[(0, 0), (9, 12), (18, -4), (27, -3), (33, 13), (44, 11), (59, 0)], rz=[(0, 0), (9, -4), (22, 6), (33, 0), (59, 0)], tilt=[(24, 0), (33, 74), (43, 66), (48, 0)], yaw=[(9, 0), (22, 62), (46, 62), (51, 0)], l=[(0, 0), (14, 8), (26, -8), (45, 10), (59, 0)])
    P = add(base(), {'chest': (c('rx', f), 0, c('rz', f)), 'head': (-c('rx', f) * .5, 6 * bump(f, 20, 48), -c('rz', f))}, lids(c('l', f), c('l', f)), feel(-c('rx', f) * .6, 0), pincers(3, 3 + 14 * bump(f, 2, 12) + 14 * bump(f, 47, 56)))
    up = tip('R', (-1.5, -3.6, 7.6), (.55, -1, -.12), 0, 'world'); grab = tip('R', ear, (.45, -.45, -1), 0, 'world')
    P['arm_R'] = arms('R', f, (0, None), (9, grab), (11, grab), (22, up), (31, tip('R', (-1.2, -5.0, 7.3), (.45, -1, -.1), 0, 'world')), (43, tip('R', (-1.2, -5.0, 7.2), (.45, -1, -.1), 0, 'world')), (50, grab), (51, grab), (59, None)); P['arm_L'] = arms('L', f, (0, None), (24, Arm(REST['L'] + V((.1, .1, .3)), (.15, .1, 1))), (59, None))
    if 9 <= f <= 51: q = claw_tip(P, 'R'); P['W:gravy'] = held(None, q, ear, rot(c('tilt', f), 0, 0) @ rot(0, 0, c('yaw', f)))
    return P


def ring(f):
    """Lifts the bell and rings on frames 12, 24 and 36. The waiters come on 45."""
    knob = BELL + Z * 1.35; c = Track(rx=[(0, 0), (5, 14, 'out'), (11, -3), (36, -3), (46, -5), (53, 10), (59, 0)], up=[(0, 0), (11, -20), (44, -20), (59, 0)], hz=[(0, 0), (11, 7), (44, 7), (59, 0)])
    sw = 0 if f < 8 or f > 41 else cos(tau * (f - 11) / 12) * (1 if 11 <= f <= 35 else .6)
    P = add(base(), {'chest': (c('rx', f), 0, 0), 'head': (-c('rx', f) * .6, 2.5 * sw, c('hz', f))}, lids(6, c('up', f)), feel(5 * bump(f, 40, 55), 3 * sw), pincers(3 + 22 * bump(f, 0, 6) + 22 * bump(f, 50, 57), 3))
    g = tip('L', knob, (-.55, -.55, -1), 0, 'world'); hi = lambda s: Arm(REST['L'] + V((.35, -.5, 1.0)), (-.12 + .34 * s, -.55, 1))
    P['arm_L'] = arms('L', f, (0, None), (5, g, 'out'), (6, g), (10, hi(sw))) if f <= 10 else hi(sw) if f <= 41 else arms('L', f, (41, hi(sw)), (50, g), (51, g), (59, None))
    P['arm_R'] = arms('R', f, (0, None), (12, Arm(REST['R'] + V((.5, -.2, -.2)), (.25, -.1, 1))), (38, Arm(REST['R'] + V((.5, -.2, -.2)), (.25, -.1, 1))), (45, Arm(REST['R'] + V((-.3, -1.2, .4)), (-.2, -1, .5))), (59, None))
    if 5 <= f <= 51: q = claw_tip(P, 'L'); k = ease((f - 5) / 5) * ease((51 - f) / 8); P['W:bell'] = held(None, q, knob, rot(0, (158 + 36 * sw) * k, 0))
    return P


# ---- on his back
LOW = 1.02                             # the upturned trolley: how high its table top hangs above the ground, because of the rail
def capsized(turn, z, x=0): return Matrix.Translation(V((x, 0, z))) @ rot(0, turn, 0).to_4x4() @ Matrix.Translation(V((0, 0, -1.6)))
UPSIDE = capsized(180, 1.6 + .62)
CH = V(BONES['chest'][0]); LIE = Matrix.Translation(V((0, -1.55, 4.15))) @ rot(-72, 0, 0).to_4x4() @ Matrix.Translation(-CH)
def loose(k=1):
    """Where the things from the table end up."""
    return {'W:platter': Matrix.Translation(V((3.6, -3.4, 2.3))) @ rot(0, 66, 24).to_4x4() @ Matrix.Translation(-PLATE), 'W:bell': Matrix.Translation(V((-4.4, -3.9, .62))) @ rot(98, 0, 40).to_4x4() @ Matrix.Translation(-BELL), 'W:gravy': Matrix.Translation(V((-3.3, -5.2, .5))) @ rot(0, 76, -30).to_4x4() @ Matrix.Translation(-BOAT), 'W:platter_lid': Matrix.Translation(V((-4.6, 3.0, 1.1))) @ rot(-104, 0, -50).to_4x4() @ Matrix.Translation(-LID)}
MONO = V(BONES['monocle'][0]); MONO_AT = Matrix.Translation(V((-3.3, 1.2, 4.0))) @ rot(-80, -14, 20).to_4x4() @ Matrix.Translation(-MONO)


def belly(f, n=48):
    """On his back. The legs run, the wheels run, nothing helps."""
    t = tau * f / n; P = {'W:trolley': UPSIDE @ about((0, 0, 1.6), rot(0, 2.0 * sin(2 * t), 1.5 * sin(t))), 'W:chest': LIE @ about(CH, rot(3 * sin(2 * t), 5 * sin(2 * t + 1), 0)), 'head': (12 + 4 * sin(2 * t), 0, 9 * sin(t) + 14)}
    P = add(P, legs(6 * t, 2.4, 16), feel(8 + 5 * sin(2 * t), 5 * sin(2 * t), 1.25), {'tail1': (-84 + 3 * sin(2 * t), 0, 4 * sin(t)), 'tail2': (20, 0, 4 * sin(t)), 'tail3': (34 - 8 * sin(2 * t), 0, 0), 'fan': (12 - 16 * sin(2 * t), 0, 0)}, lids(-34, -40), {'jaw': (13 + 6 * sin(4 * t), 0, 0), 'napkin': (0, 0, 0)}, loose(), {'bib': GONE, 'W:monocle': MONO_AT})
    for i, k in enumerate(WHEEL): P['R:wheel_' + k] = (rot(0, 0, 14 * sin(3 * t)) if k == 'FL' else I3) @ rot(degrees((2, 3, 1, 2)[i] * t))
    r = .5 + .5 * sin(4 * t); P['arm_R'] = tip('R', MONO_AT @ MONO + V((-.1 - .5 * r, -.9 - .5 * r, .7 + .5 * r)), (.2, 1, -.35), 40, 'world'); P['arm_L'] = Arm((4.3 + .25 * sin(2 * t), .2 + .5 * cos(2 * t), 6.6), (.55 + .3 * sin(2 * t), -.55 + .25 * cos(2 * t), 1)); P['pincer_L'] = (0, -20 - 18 * sin(4 * t), 0); P['pincer_R'] = (0, 24 - 20 * r, 0); return P


def blend(A, B, t):
    """World matrices, bone by bone in the order of the skeleton, so nothing falls apart."""
    def local(W, n): p = BONES[n][2]; return (W[p].inverted() if p else Matrix()) @ W[n]
    out = {}
    for n, (h, _, par) in BONES.items():
        a, b = local(A, n), local(B, n); h = V(h); s = a.to_scale().x * (1 - t) + b.to_scale().x * t; R = a.to_quaternion().slerp(b.to_quaternion(), t).to_matrix(); p = (a @ h).lerp(b @ h, t); out[n] = (out[par] if par else Matrix()) @ Matrix.Translation(p) @ (R * s).to_4x4() @ Matrix.Translation(-h)
    return out


def fly(P0, P1, f, f0, f1, h, turns, name, spins=I3):
    """One thing sails from one pose to another in an arc."""
    u = min(1, max(0, (f - f0) / (f1 - f0))); a, b = P0[name], P1[name]; c = V(BONES[name][0]); p = (a @ c).lerp(b @ c, u) + Z * h * 4 * u * (1 - u); q = a.to_quaternion().slerp(b.to_quaternion(), ease(u)).to_matrix(); s = a.to_scale().x * (1 - u) + b.to_scale().x * u
    return Matrix.Translation(p) @ (rot(*(degrees(tau) * ease(u) * k for k in turns)) @ q * s).to_4x4() @ Matrix.Translation(-c)


def tip_over(f):
    """The trolley bumps into something and flips. On his back on frame 18, and his shirt front goes up like a blind."""
    A, B = solve(roll(0)), solve(belly(0)); land = 17
    if f < 5:
        k = ease(f / 4); return add(roll(0), {'trolley': (0, 16 * k, 0, .5 * k, 0, .35 * k), 'chest': (0, 14 * k, 0), 'head': (0, 6 * k, 0)}, lids(-34 * k, -34 * k), feel(0, 16 * k), {'jaw': (10 * k, 0, 0)})
    S = solve(tip_over(4)); u = (f - 4) / (land - 4); q = blend(S, B, ease(min(1, u * 1.15))); b = max(0, f - land)
    P = {'W:' + n: q[n] for n in BONES if n not in ('root',)}; dz = .5 * math.exp(-b / 4) * abs(sin(b * .75)) if f >= land else 0; T = Matrix.Translation(Z * dz)
    if f < land:
        full = blend(S, B, ease(min(1, u * 1.15))); a = 16 + 164 * ease(u); P['W:trolley'] = capsized(a, 1.95 + (2.22 - 1.95) * u + 2.6 * 4 * u * (1 - u), .5 * (1 - u)); D_ = fly(S, B, f, 4, land, 4.4, (0, 0, 0), 'chest'); fix = D_ @ full['chest'].inverted()
        for n in BONES:
            if n in ('root', 'trolley') or n.startswith('wheel'): continue
            if n in ('platter', 'bell', 'gravy', 'platter_lid'): P['W:' + n] = fly(S, B, f, 4, land, {'bell': 5, 'gravy': 4, 'platter': 3, 'platter_lid': 6}[n], (1, 0, 0) if n != 'platter' else (0, 1, 0), n); continue
            P['W:' + n] = fix @ full[n]
        for k in WHEEL: P['W:wheel_' + k] = P['W:trolley'] @ about(HEAD['wheel_' + k], rot(f * 24))
    else:
        for n in BONES:
            if n not in ('root', 'platter', 'bell', 'gravy', 'platter_lid', 'monocle'): P['W:' + n] = T @ P['W:' + n]
    CW = P['W:chest']; up = 1 - ease((f - 18) / 3) if f > 18 else 1; ro = over(ease((f - 19) / 5)) if f > 19 else 0; wob = 22 * math.exp(-max(0, f - 22) / 4) * sin((f - 22) * 1.4) if f > 22 else 0
    P['W:bib'] = CW @ about(BONES['bib'][0], rot(-20 * (1 - up)), sc=max(.001, up)); P['W:bib_roll'] = CW @ about(ROLL, rot(wob), sc=max(.001, ro) * (1 if f < 26 else 1)); return P
def belly_loop(f): return belly(f)


def tip_up(f):
    """Rocks, swings, lands. Then the bow tie, because one has standards."""
    A, B = solve({**belly(0)}), solve(roll(0)); u0, u1 = 7, 20
    if f <= u0: k = sin(pi * f / u0); P = belly(f * 48 / 48); P = {**belly(0)}; P['W:chest'] = LIE @ about(CH, rot(-14 * k, 0, 0)); P['tail1'] = (-84 - 34 * k, 0, 0); P['bib_roll'] = (0, 0, 0); P['bib'] = GONE; return P
    if f < u1:
        u = (f - u0) / (u1 - u0); full = blend(A, B, ease(u)); P = {}; P['W:trolley'] = capsized(180 + 180 * ease(u), 2.22 + (1.63 - 2.22) * u + 2.8 * 4 * u * (1 - u)); D_ = fly(A, B, f, u0, u1, 4.2, (0, 0, 0), 'chest'); fix = D_ @ full['chest'].inverted()
        for n in BONES:
            if n in ('root', 'trolley') or n.startswith('wheel'): continue
            if n in ('platter', 'bell', 'gravy', 'platter_lid'): P['W:' + n] = fly(A, B, f, u0, u1, {'bell': 5, 'gravy': 4.4, 'platter': 3.4, 'platter_lid': 6}[n], (1, 0, 0) if n != 'platter' else (0, 1, 0), n); continue
            P['W:' + n] = fix @ full[n]
        for k in WHEEL: P['W:wheel_' + k] = P['W:trolley'] @ about(HEAD['wheel_' + k], rot(-f * 20 * (1 - u)))
        un = ease((f - 14) / 4); C = P['W:chest']; P['W:bib'] = C @ about(BONES['bib'][0], rot(-24 * (1 - un)), sc=max(.001, un)); P['W:bib_roll'] = C @ about(ROLL, sc=max(.001, 1 - un)); return P
    b = f - u1; sq = math.exp(-b / 3.2) * cos(b * 1.15); c = Track(k=[(20, 0), (25, 1), (30, 1), (35, 0)])('k', f); fix = sin((f - 25) * 2.0) if 25 < f < 31 else 0
    P = add(base(), {'trolley': (0, 0, 0, 0, 0, -.0 + .12 * abs(sq) * (b > 0) * (f < 35)), 'chest': (5 * sq * (f < 35), 0, 0), 'head': (-7 * c, 5 * fix, 0)}, feel(7 * sq * (f < 35), 0), lids(8 * c, 8 * c), pincers(3, 3))
    P['arm_L'] = arms('L', f, (20, None), (25, tip('L', (.95 + .06 * fix, -2.55, 6.7), (-1, -.75, .05), 0)), (30, tip('L', (.95, -2.55, 6.7), (-1, -.75, .05), 0)), (35, None)); P['arm_R'] = arms('R', f, (20, None), (25, tip('R', (-.95 + .06 * fix, -2.55, 6.7), (1, -.75, .05), 0)), (30, tip('R', (-.95, -2.55, 6.7), (1, -.75, .05), 0)), (35, None)); return P


# ---- the rest of the fight
def attack(f):
    """Two polite knocks on the tank. Then the other kind. Hit on frame 34."""
    c = Track(y=[(0, 0), (7, -.5), (20, -.45), (28, .5), (33, -1.4, 'in'), (40, -1.3), (59, 0)], rx=[(0, 0), (7, 9), (20, 7), (28, -13), (33, 21, 'in'), (40, 18), (59, 0)], rz=[(0, 0), (8, 5), (28, 16), (33, -8, 'in'), (59, 0)], l=[(0, 0), (8, -12), (20, -4), (27, 16), (40, 12), (59, 0)])
    k = f - 33; sh = math.exp(-max(0, k) / 3) * sin(max(0, k) * 2) if k > 0 else 0; P = add(base(), {'trolley': (3 * sh, 0, 0, 0, c('y', f), 0), 'chest': (c('rx', f), 0, c('rz', f)), 'head': (-c('rx', f) * .6 + 4 * sh, 7 * bump(f, 6, 22), -c('rz', f) * .8)}, lids(c('l', f), c('l', f)), feel(-c('rx', f) * .7 + 7 * sh, 0), tail(-c('rx', f) * .4), legs(f * .5, .7 * bump(f, 24, 50)))
    kn = Arm((3.5, -2.3, 6.9), (-.12, -.55, 1)); hi = Arm((3.4, -2.75, 6.9), (-.22, -1, .42))
    P['arm_L'] = arms('L', f, (0, None), (6, kn), (9, hi, 'in'), (12, kn), (15, hi, 'in'), (18, kn), (28, Arm(REST['L'] + V((.0, 1.1, 1.9)), (.2, .6, 1))), (33, Arm((2.7, -2.9, 6.4), (-.3, -1, .1)), 'in'), (40, Arm((2.7, -2.8, 6.4), (-.3, -1, .1))), (59, None)); P['arm_R'] = arms('R', f, (0, None), (10, Arm(REST['R'] + V((.3, .4, -.3)), (.2, .2, 1))), (33, Arm(REST['R'] + V((-.4, .5, .3)), (-.3, .2, 1))), (59, None)); return P


def stunned(f):
    t = tau * f / 60; P = add(base(), {'trolley': (0, 1.5 * sin(t), 0), 'chest': (7 + 2 * sin(2 * t), 6 * sin(t), 0), 'head': (10 + 3 * sin(2 * t + 1), 11 * sin(t + .7), 8 * cos(t)), 'jaw': (11 + 2 * sin(2 * t), 0, 0), 'napkin': (0, 6 * sin(t), 0)}, dizzy(2 * t), pincers(12, 12), legs(t, .35, -14), tail(3, 0, 4 * sin(t)))
    for a, s in SIDES: P['feeler1' + a] = (30, s * 26 + 3 * sin(t), 0); P['feeler2' + a] = (34, s * 30, 0); P['feeler3' + a] = (30 + 6 * sin(2 * t), s * 34 + 6 * sin(t + s), 0); P['arm' + a] = Arm(REST[a[1]] + V((s * .25, -.5, -.5 + .1 * sin(t + s))), (s * .75 + .1 * sin(t), -.8, .2 + .08 * sin(2 * t)))
    return P


def hang(P, k=1):
    """Claws hang down, for a beaten lobster."""
    for a, s in SIDES: P['arm' + a] = Arm(REST[a[1]] + V((-s * .3, -.3, -.6)), (s * .45, -.85, -.35))
    return P


BATH = 1.3; SHRINK = .66; HAT = 2.75   # sizes of platter, lobster and lid at the end
def bathing(f, n=60):
    """In his own platter, full of water, with the lid on his head: the end, and a loop for as long as anybody watches."""
    t = tau * f / n; G = Matrix.Translation(V((0, 0, .0))) @ Matrix.Scale(BATH, 4) @ Matrix.Translation(-PLATE); C = Matrix.Translation(V((0, .2, .72 + .05 * sin(2 * t)))) @ (rot(0, 2.5 * sin(t), 0) * SHRINK).to_4x4() @ Matrix.Translation(-CH)
    P = add({'W:trolley': Matrix.Translation(V((0, 60, 0))) @ Matrix.Scale(.001, 4), 'W:platter': G, 'W:chest': C, 'head': (-4, 4 * sin(t), 5 * sin(t)), 'jaw': (8 + 4 * sin(2 * t), 0, 0), 'bib': GONE, 'bib_roll': GONE}, legs(2 * t, 1), lids(-30, -30), feel(-4 + 3 * sin(2 * t), 0, spread=4), {'tail1': (26, 0, 6 * sin(t)), 'tail2': (12, 0, 8 * sin(t)), 'tail3': (-28, 0, 0), 'fan': (-48 + 12 * sin(2 * t), 0, 0)}, pincers(10 + 8 * sin(2 * t), 10 + 8 * sin(2 * t + 2)))
    for k in ('bell', 'gravy'): P['W:' + k] = Matrix.Translation(V((0, 60, 0))) @ Matrix.Scale(.001, 4)
    for a, s in SIDES: P['arm' + a] = Arm((s * 3.95, -1.6, 4.55), (s * .55, -.8, .35 + .1 * sin(2 * t + s)))
    H = _solve(P)['head'] @ V((0, .1, 9.55)); P['W:platter_lid'] = Matrix.Translation(H + V((0, .55, .62))) @ (rot(-20, 7 + 2 * sin(t), 0) * 1.22).to_4x4() @ Matrix.Translation(-LID); return P


def wipeout(f):
    """The end. The trolley leaves without him. Step 3 from frame 70, when the lid falls. It lifts on frame 140."""
    B = solve(bathing(0)); S0 = solve(roll(0)); away = lambda f: 30 * max(0, (f - 9) / 40) ** 1.7 * 1.9
    if f < 14:
        k = ease(f / 13); P = add(roll(0), {'trolley': (-6 * bump(f, 2, 13), 0, 0, 0, away(f), 0), 'head': (4 * k, 0, 0)}, lids(-32 * k, -32 * k), {'jaw': (12 * k, 0, 0)}, feel(12 * k, 0)); W = solve(P); k2 = Matrix.Translation(V((0, -away(f) * 1.0, .4 * k)))
        for n in BONES:
            if n not in ('root', 'trolley', 'platter', 'platter_lid', 'bell', 'gravy') and not n.startswith('wheel'): P['W:' + n] = k2 @ W[n]
        return P
    P = {'W:' + n: m for n, m in solve(wipeout(13)).items() if n != 'root'}; T0 = {'root': Matrix(), **{n[2:]: m for n, m in P.items()}}; D_ = Matrix.Translation(V((0, away(f) - away(13), 0))); out = f > 52
    for n in BONES:
        if n in ('trolley', 'bell', 'gravy') or n.startswith('wheel'): P['W:' + n] = D_ @ T0[n] @ (about(HEAD[n], rot(-f * 40)) if n.startswith('wheel') else Matrix()) if not out else B[n]
    # platter first, then the guest
    pl = fly(T0, B, f, 16, 44, 4.5, (2, 0, 0), 'platter'); P['W:platter'] = pl; land = 58; u = min(1, max(0, (f - 13) / (land - 13)))
    flying = {**bathing(0)}; flying['arm_L'] = Arm((4.4, -.2, 7.0), (.8, .1 * sin(f), 1)); flying['arm_R'] = Arm((-4.4, -.2, 7.0), (-.8, .1 * cos(f), 1)); flying = add(flying, legs(f * .9, 2), lids(-14, -14)); full = blend(T0, solve(flying) if f < land else B, ease(min(1, u * 1.6)))
    big_ = Matrix.Translation(B['chest'] @ CH) @ Matrix.Translation(-CH); dive = {'chest': T0['chest']}, {'chest': big_}; C = fly(dive[0], dive[1], f, 13, land, 6.5, (-1, 0, 0), 'chest') if f < land else B['chest']
    if f < land: pass
    fix = C @ full['chest'].inverted()
    for n in BONES:
        if n in ('root', 'trolley', 'bell', 'gravy', 'platter', 'platter_lid') or n.startswith('wheel'): continue
        P['W:' + n] = fix @ full[n]
    lid0 = P['W:platter_lid'] if 0 else T0['platter_lid']; sky = Matrix.Translation(V((0, 0, 26))) @ (rot(0, 0, 0) * HAT * 1.35).to_4x4() @ Matrix.Translation(-LID); shut = Matrix.Translation(V((0, 0, .15))) @ Matrix.Scale(HAT * 1.35, 4) @ Matrix.Translation(-LID)
    if f < 40: P['W:platter_lid'] = fly({'platter_lid': T0['platter_lid']}, {'platter_lid': sky}, f, 13, 40, 0, (3, 0, 0), 'platter_lid')
    elif f < 62: P['W:platter_lid'] = sky
    elif f < 69: P['W:platter_lid'] = Matrix.Translation(Z * (.15 + 25.85 * (1 - ((f - 62) / 7) ** 2))) @ Matrix.Scale(HAT * 1.35, 4) @ Matrix.Translation(-LID)
    if land <= f < 69:      # splash, and full size until the lid hides him
        b = f - land; sc = 1 + .0 * b; Q = Matrix.Translation(B['chest'] @ CH) @ (rot(9 * sin(b * 1.2) * math.exp(-b / 5)) * (1 - .58 * ease((f - 61) / 7))).to_4x4() @ Matrix.Translation(-CH); W = solve({**flying, 'W:chest': Q}); k = ease(b / 8); 
        for n in BONES:
            if n not in ('root', 'trolley', 'bell', 'gravy', 'platter', 'platter_lid') and not n.startswith('wheel'): P['W:' + n] = W[n]
    if f >= 69:
        b = f - 69; h = .5 * math.exp(-b / 6) * abs(sin(b * .55)); wob = rot(5 * math.exp(-b / 9) * sin(b * .9), 6 * math.exp(-b / 9) * cos(b * .9), 0); peek = ease((f - 139) / 12); rat = 1.6 * bump(f, 112, 136) * sin(f * 1.7); hop = .35 * bump(f, 118, 124) + .3 * bump(f, 128, 134); q = {**bathing(max(0, f - 139) * 60 / 60)}
        sm = B['chest'] @ CH; dn = Matrix.Translation(sm) @ Matrix.Scale(.42 / SHRINK + (1 - .42 / SHRINK) * over(peek, 1.4), 4) @ Matrix.Translation(-sm); W = _solve({**q, 'W:chest': dn @ q['W:chest'], **{k: v for k, v in q.items() if k == 'x'}}); d = 1 - ease((f - 156) / 8)
        W = solve({**q, 'W:chest': dn @ q['W:chest'], **({k: v for k, v in dizzy(f * .2, d).items()} if d > 0 else {}), 'lid_L': (-30 + 30 * d + 40 * bump(f, 162, 170), 0, 0), 'lid_R': (-30 + 30 * d + 40 * bump(f, 162, 170), 0, 0)}); hat = _solve(q)['platter_lid']; low = Matrix.Translation(Z * (h + hop)) @ about((0, 0, .15), wob @ rot(rat, rat, 0)) @ shut
        for n in BONES:
            if n in ('root', 'trolley', 'bell', 'gravy', 'platter', 'platter_lid') or n.startswith('wheel'): continue
            P['W:' + n] = W[n]
        P['W:platter'] = B['platter']; a, b_ = low, hat; pk = over(min(1, max(0, (f - 139) / 16)), 1.1); s = a.to_scale().x * (1 - pk) + b_.to_scale().x * pk; p = (a @ LID).lerp(b_ @ LID, pk) + Z * 2.2 * bump(f, 139, 156); P['W:platter_lid'] = Matrix.Translation(p) @ (a.to_quaternion().slerp(b_.to_quaternion(), min(1, pk)).to_matrix() * s).to_4x4() @ Matrix.Translation(-LID)
    return P


def entrance(f):
    """The lid lifts, he rises out of it, puts in the monocle, looks at the tank and rings once."""
    c = Track(sc=[(0, .3), (24, .3), (38, 1.06, 'out'), (44, 1)], rx=[(24, 26), (38, -9, 'out'), (46, 3), (54, 0), (70, 0), (78, 13), (88, 13), (96, 0)], hx=[(24, 30), (40, -10), (50, 0), (70, 0), (78, -4), (88, -4), (96, 0)], ly=[(52, 0), (62, 0), (74, -34), (86, -30), (94, 0)], lz=[(24, 50), (34, 50), (44, 6)], hy=[(50, 0), (58, -9), (68, 0)])
    big_ = 2.62; shake = bump(f, 2, 9) + bump(f, 12, 22); P = add(base(), {'chest': (c('rx', f), 0, 0, 0, 0, 0, c('sc', f)), 'head': (c('hx', f), c('hy', f), 0), 'jaw': (5 * bump(f, 76, 90), 0, 0)}, lids(c('lz', f) + c('ly', f) * .4, c('lz', f) + c('ly', f)), feel(-20 * bump(f, 26, 44) + 6 * bump(f, 74, 90), 0), legs(f * .5, 1.2 * bump(f, 26, 50)), pincers(3 + 25 * bump(f, 26, 44), 3 + 25 * bump(f, 26, 44)))
    a = {'platter_lid': Matrix.Translation(PLATE + Z * .3) @ Matrix.Scale(big_, 4) @ Matrix.Translation(-LID)}; b = {'platter_lid': solve(roll(0))['platter_lid']}
    if f < 24: P['W:platter_lid'] = Matrix.Translation(Z * (.22 * shake * abs(sin(f * 1.3)))) @ about(PLATE, rot(3 * shake * sin(f * 1.7), 3 * shake * cos(f * 1.4), 0)) @ a['platter_lid']
    elif f < 54: P['W:platter_lid'] = fly(a, b, f, 24, 54, 9.5, (1, 0, 0), 'platter_lid')
    elif f < 62: P['platter_lid'] = (6 * math.exp(-(f - 54) / 3) * sin(f * 1.6), 6 * math.exp(-(f - 54) / 3) * cos(f * 1.6), 0)
    # the monocle waits in his right claw
    in_ = tip('R', EC(-1) + V((-.62, -1.25, -.25)), (.62, -.35, .6), 0); P['arm_R'] = arms('R', f, (0, Arm(REST['R'], (0, -.2, 1))), (46, Arm(REST['R'] + V((.2, -.5, -.6)), (.1, -.6, 1))), (58, in_), (66, in_), (78, None)); P['arm_L'] = None
    if f < 60: q = claw_tip({**P, 'arm_L': rest('L')}, 'R', (.05, 0, .05)); W = _solve({**P, 'arm_L': rest('L')}); k = W['head']; u = ease((f - 52) / 8); own = k @ about(MONO, I3); hold = Matrix.Translation(q) @ (W['claw_R'].to_3x3().normalized() * max(.05, c('sc', f))).to_4x4() @ Matrix.Translation(-(MONO + V((-.86, 0, 0)))); s = own.to_scale().x * u + hold.to_scale().x * (1 - u); P['W:monocle'] = Matrix.Translation((hold @ MONO).lerp(own @ MONO, u)) @ (hold.to_quaternion().slerp(own.to_quaternion(), u).to_matrix() * s).to_4x4() @ Matrix.Translation(-MONO)
    g = ring(5 if f < 90 else 5); knob = BELL + Z * 1.35; gr = tip('L', knob, (-.55, -.55, -1), 0, 'world'); sw = cos(tau * (f - 97) / 8) if 93 <= f <= 101 else 0; hi = Arm(REST['L'] + V((.35, -.5, 1.0)), (-.12 + .34 * sw, -.55, 1)); P['arm_L'] = arms('L', f, (0, None), (82, None), (88, gr, 'out'), (89, gr), (93, hi)) if f <= 93 else hi if f <= 101 else arms('L', f, (101, hi), (105, gr), (109, None))
    if 88 <= f <= 105: q = claw_tip(P, 'L'); P['W:bell'] = held(None, q, knob, rot(0, (158 + 36 * sw) * ease((f - 88) / 5) * ease((105 - f) / 4), 0))
    return P


# ---- at the merged towers
def souvenir(f):
    """A small globe sits on his left claw. A lobster in a tank! He's touched."""
    k = ease(f / 22) * ease((120 - f) / 20); t = tau * f / 120; P = add(base(), {'chest': (3 * k, 0, 5 * k), 'head': (9 * k, (13 + 5 * sin(3 * t)) * k, 17 * k), 'jaw': (7 * k, 0, 0)}, lids(-16 * k, -26 * k), feel(9 * k, 0, spread=5 * k), tail(0, 0, 5 * k * sin(4 * t)), legs(2 * t, .5 * k))
    P['arm_L'] = arms('L', f, (0, None), (24, Arm((3.75, -2.6, 5.35), (-.42, -.45, 1), 0)), (100, Arm((3.75, -2.6, 5.35), (-.42, -.45, 1), 0)), (120, None)); w = .3 * bump(f, 40, 90) * sin((f - 40) * .75); P['arm_R'] = arms('R', f, (0, None), (28, tip('R', (-.3, -2.75, 6.1), (1, -.45, .1), 0)), (96, tip('R', (-.3, -2.75, 6.1), (1, -.45, .1), 0)), (120, None)); P['arm_L'].way = (P['arm_L'].way + V((.1 * w, 0, 0))).normalized(); return P


def wash(f):
    """The napkin goes over his back, then over the monocle."""
    k = ease(f / 10) * ease((64 - f) / 8); a = ease((f - 4) / 6) * ease((38 - f) / 6); b = ease((f - 38) / 6) * ease((62 - f) / 5); s = sin(f * 1.05); P = add(base(), {'chest': (6 * a, -7 * a + 3 * a * s, 9 * a), 'head': (-8 * a, 9 * a + 6 * b, 8 * b)}, lids(18 * a, 20 * a + 34 * b), feel(0, 4 * a * s), legs(tau * f / 16, .7 * k), tail(0, 0, 5 * a * s))
    back = tip('R', (-.5 + .75 * s, 1.95, 6.6 - .3 * s), (.55, .8, -.45), 0, pole=(.9, -.2, .6)); mono = tip('R', EC(-1) + V((-.25 + .3 * s, -1.3, -.15 + .25 * cos(f * 1.05))), (.55, -.2, .8), 0)
    P['arm_R'] = arms('R', f, (0, None), (9, back), (33, back), (42, mono), (56, mono), (64, None)); P['arm_L'] = arms('L', f, (0, None), (12, Arm(REST['L'] + V((-.1, .2, .5)), (.12, .1, 1))), (54, Arm(REST['L'] + V((-.1, .2, .5)), (.12, .1, 1))), (64, None))
    q = claw_tip(P, 'R', (0, 0, -.35)); W = _solve(P); c = HEAD['napkin']; u = ease((f - 3) / 5) * ease((62 - f) / 5); own = W['arm2_R']; P['W:napkin'] = Matrix.Translation((own @ c).lerp(q, u)) @ own.to_quaternion().slerp(rot(0, 14 * s, 0).to_quaternion(), u).to_matrix().to_4x4() @ Matrix.Translation(-c); return P


def refuse(f):
    """He inspects the ice cream through the monocle and sends it back to the kitchen."""
    c = Track(rx=[(0, 0), (16, 19), (34, 20), (42, -9, 'o'), (64, -5), (89, 0)], hx=[(0, 0), (16, -4), (34, -2), (42, -9), (64, -7), (89, 0)], r=[(0, 0), (16, -34), (35, -38), (43, 18), (74, 14), (89, 0)], l=[(0, 0), (16, 24), (35, 26), (43, 16), (74, 14), (89, 0)], n=[(42, 0), (47, 1), (62, 1), (68, 0)]); no = c('n', f) * sin((f - 44) * .62); fl = Track(w=[(48, 0), (56, 1), (61, .1), (68, 1), (76, 0)])('w', f)
    P = add(base(), {'chest': (c('rx', f), 0, 4 * no), 'head': (c('hx', f), 5 * bump(f, 14, 38), 17 * no), 'jaw': (6 * bump(f, 40, 52), 0, 0)}, lids(c('l', f), c('r', f)), feel(-c('rx', f) * .7, -7 * no))
    P['arm_R'] = arms('R', f, (0, None), (13, tip('R', EC(-1) + V((-.9, -1.15, -.3)), (.6, -.3, .75), 0)), (34, tip('R', EC(-1) + V((-.9, -1.15, -.3)), (.6, -.3, .75), 0)), (44, None), (89, None)); P['arm_L'] = arms('L', f, (0, None), (44, None), (89, None)) if f < 46 else arms('L', f, (46, None), (52, Arm((3.4, -2.1, 6.2), (-.35 + .0, -.8, .75))), (76, Arm((3.4, -2.1, 6.2), (-.35, -.8, .75))), (89, None))
    if 46 < f < 80: P['arm_L'].way = (P['arm_L'].way + V((.75 * fl, -.3 * fl, -.1 * fl))).normalized()
    return P


GRIP, LETGO, PUSH, END = 18, 108, 116, 149
def wrestled(f):
    """The Big Hunk has both claws. The wheels run backwards and get nowhere. Holds from 18 to 108, which can repeat. He stands 7.5 m in front."""
    n = (f - GRIP) / 15; u = -cos(pi * n); w = tau * 6 * (f - GRIP) / 90      # 1 while the Big Hunk pushes
    k = ease(f / (GRIP - 1)) if f < GRIP - 1 else 1 if f <= LETGO else 1 - ease((f - LETGO) / 7); b = max(0, f - PUSH); away = 1.5 * ease((f - LETGO) / 8) * (1 - ease((f - 124) / 24))
    P = add(base(), {'trolley': (1.5 * k * sin(w), (3 * k * sin(w / 2)), 2.5 * k * sin(w / 2), 0, (.25 - .3 * u) * k - .1 * k + away, .05 * k * abs(sin(w))), 'chest': ((7 - 6 * u) * k - 12 * bump(f, 110, 132), 3 * k * sin(w / 2), 0), 'head': ((-3 + 5 * u) * k, 4 * k * sin(w / 2 + 1), 0), 'jaw': (0, 0, 0)}, lids(0, 0), feel((-6 + 5 * u) * k - 10 * bump(f, 110, 130), 0), legs(w, 2.0 * k, 5 * k), tail(-4 * k, 0, 6 * k * sin(w / 2)), pincers(3, 3))
    if f > PUSH: P = add(P, {'trolley': (-5 * bump(f, 116, 130), 0, 0)}, lids(-24 * bump(f, 112, 134), -24 * bump(f, 112, 134)))
    for i, q in enumerate(WHEEL): P['R:wheel_' + q] = (rot(0, 6 * sin(w) * k, 14 * sin(w) * k) if q == 'FL' else I3) @ rot(-360 * (f - GRIP + 1) / 90 * 8 if GRIP - 1 <= f <= LETGO else -360 * ease(f / (GRIP - 1)) if f < GRIP else -32 - 688 * ease((f - LETGO) / 30))
    for a, s in SIDES:      # his flippers go up and down in turn
        W = _solve({q: v for q, v in P.items() if q[:3] != 'arm'}); r0 = rest(a[1]); w0 = W['chest'] @ r0.wrist; d0 = W['chest'].to_3x3() @ r0.way; h = V((s * 1.85 + .5 * u, -5.15 + .38 * u * s, 3.45 + .42 * u * s)); A = tip(a[1], h, (-s * .3, -1, -.75), 0, 'world'); P['arm' + a] = Arm(w0.lerp(A.wrist, k), d0.lerp(A.way, k), 0, 'world', (.45, .4, -.9))
    return P


CLIPS = [('Roll', 48, True, roll), ('Entrance', 110, False, entrance), ('Slide_L', 24, True, slide(1)), ('Slide_R', 24, True, slide(-1)), ('Snip', 72, False, snip), ('Butter', 60, False, butter), ('Ring', 60, False, ring), ('Tip', 30, False, tip_over), ('Belly_Loop', 48, True, belly_loop), ('Tip_Up', 36, False, tip_up), ('Attack', 60, False, attack), ('Stunned', 60, True, stunned), ('Wipeout', 180, False, wipeout), ('Bath_Loop', 60, True, bathing),
         ('Souvenir', 121, True, souvenir), ('Wash', 65, True, wash), ('Refuse', 90, False, refuse), ('Wrestled', 150, False, wrestled)]


ROLL0, BELLY0, BATH0 = (lambda: roll(0)), (lambda: belly_loop(0)), (lambda: bathing(0))
# (pose it starts from, frames to leave it, pose it ends in, frames to get there). The next clip then follows without a jump.
SEAMS = {**{n: (ROLL0, 4, ROLL0, 5) for n in ('Snip', 'Butter', 'Ring', 'Attack', 'Wash', 'Refuse', 'Wrestled', 'Souvenir')}, 'Entrance': (None, 0, ROLL0, 5), 'Tip': (ROLL0, 2, BELLY0, 4), 'Tip_Up': (BELLY0, 4, ROLL0, 5), 'Wipeout': (None, 0, BATH0, 16)}
_ends = {}
def seam(name, f, last, W):
    a, n, b, m = SEAMS.get(name, (None, 0, None, 0))
    for q in (a, b):
        if q and q not in _ends: _ends[q] = solve(q())
    if a and f < n: return blend(_ends[a], W, ease(f / n))
    return blend(W, _ends[b], ease((f - last + m) / m)) if b and f > last - m else W


def clips(arm, only=None):
    """Loops get one more frame, a copy of the first. Souvenir and Wash have theirs in the number already."""
    for name, n, loop, fn in CLIPS:
        if only and name not in only: continue
        last = n if loop and name not in ('Souvenir', 'Wash') else n - 1; world_clip(arm, BONES, name, last, loop, lambda f: seam(name, f, last, solve(fn(f))), SCALED)
