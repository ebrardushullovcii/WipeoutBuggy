"""Every clip of the merged tower. pose(clip, seconds) gives the local matrix of each part that moves.
Gurgle and Kicker keep their own moves. This file adds the ride, lets the rope follow her hand, and stops him from biting his tongue."""
import json
from math import *

import bpy
from mathutils import Matrix, Quaternion
from mathutils import Vector as V

import path

M = {}                                                   # filled by build.py
Z = V((0, 0, 1)); I = Matrix()
RIDERS, FIRST, GAP, HOLD = 8, .55, .16, 1.5              # HOLD is HoldSeconds of FlumeOfDoom in data/merged_towers.csv
OUT = [FIRST + GAP * i + HOLD for i in range(RIDERS)]    # when each one leaves the megaphone
RIDE_TIME = 4.8


def K(t, *keys):
    """soft steps between (time, value)"""
    if t <= keys[0][0]: return keys[0][1]
    for (a, u), (b, v) in zip(keys, keys[1:]):
        if t <= b: k = (t - a) / (b - a); k = k * k * (3 - 2 * k); return u * (1 - k) + v * k
    return keys[-1][1]


def rope(a, b, sag=1.):
    """her hand to his lever: Z along the rope, stretched, and the belly of the rope hangs down"""
    a, b = V(a), V(b); z = (b - a).normalized(); x = Z.cross(z).normalized(); y = z.cross(x); y, x = (y, x) if y.z > 0 else (-y, -x)
    m = Matrix((x, y, z)).transposed().to_4x4(); m.translation = a; return m @ Matrix.Diagonal((1, sag, (b - a).length / M['P']['FD_Rope']['length'], 1))


# ---------------------------------------------------------------- Gurgle
def gurgle_ride(t):
    g = M['gu_moves']; p = K(t, (.30, 0), (.48, 1), (1.0, 1), (1.35, 0)); w = K(t, (.40, 0), (.62, 1), (2.15, 1), (2.45, 0)); d = K(t, (2.75, 0), (3.05, 1), (4.1, 1), (4.5, 0)); shake = sin(tau * t / .11) * w
    dab = g.K(t, [(0, g.NAP), (2.7, g.NAP), (3.05, g.DAB1), (3.25, g.DAB2), (3.45, g.DAB1), (3.65, g.DAB2), (3.85, g.DAB1), (4.5, g.NAP), (RIDE_TIME, g.NAP)])
    arm = g.K(t, [(0, g.FORK), (.35, g.FORK), (.62, g.HAIL), (2.15, g.HAIL), (2.6, g.FORK), (RIDE_TIME, g.FORK)])
    if t < 2.7: dab = g.K(t, [(0, g.NAP), (.35, g.NAP), (.62, g.HAIL), (2.15, g.HAIL), (2.6, g.NAP), (2.7, g.NAP)])
    return g.base(tilt=K(t, (0, 0), (.32, -1.5), (.55, 2.5), (.9, -1), (2.4, 0)) + 1.2 * d, roll=.5 * shake - 1.2 * d, lever=28 * p, chain=p, lid=K(t, (0, 0), (.36, 4), (.60, -20), (2.15, -18), (2.45, 6), (2.7, 2), (4.1, 4), (4.6, 0)) + .8 * shake,
        eye=(K(t, (0, 0), (.25, 12), (.55, -38), (2.1, -34), (2.45, 55), (2.7, 46), (4.1, 46), (4.5, 0)), K(t, (0, 0), (.25, 12), (.55, -38), (2.1, -34), (2.45, 55), (2.7, 42), (4.1, 42), (4.5, 0))),
        look=(K(t, (0, 0), (.18, 24), (.36, 24), (.6, 0)), K(t, (.5, 0), (.7, -14), (2.1, -14), (2.5, 0))), brow=((.24 * w + .12 * d, 8 * w - 5 * d), (.30 * w + .2 * d, -10 * w - 8 * d)), mono=K(t, (.5, 0), (.75, .35), (2.2, .35), (2.7, 0)),
        crown=(K(t, (.45, 0), (.68, .5), (1.0, .1), (2.2, 0)), 4 * shake), L=dab, R=arm)


def gurgle_idle(t):
    """his own idle, but every now and then he looks at the person holding his lever"""
    q = M['gu_moves'].idle(t); k = K(t, (3.7, 0), (3.95, 1), (4.75, 1), (5.0, 0)); x, y = q['look']; q['look'] = (x * (1 - k) + 26 * k, y * (1 - k) + 4 * k); return q


# ---------------------------------------------------------------- Kicker
def kicker_table():
    a = lambda *q: q; up = V(M['ki']['CARD']) + V((0, .05, -.25)); high, low, back = V((-4.55, -1.5, 13.1)), V((-3.0, -3.0, 10.1)), V(M['ki']['POSE']['KK_R'][2]); pr = (-4.9, 1.4, 8.8)
    yank = [(0, {}), (.24, dict(R=high, pr=pr, torso=a(-4, 0, -4), head=a(-4, 0, -20), ears=a(-10, -10), jaw=2)), (.46, dict(R=low, pr=pr, torso=a(9, 0, 7), head=a(2, 0, -24), jaw=11, brow=.10, ears=a(26, 26)))]
    return {'FlumeRide': dict(loop=False, keys=yank + [(.60, dict(R=low + V((0, 0, .18)), pr=pr, torso=a(7, 0, 6), jaw=7)), (.95, dict(R=low, pr=pr, torso=a(8, 0, 6), head=a(-2, 0, -16))), (1.35, dict(R=back, pr=pr, torso=a(0, 0, 0), head=a(-10, 0, -16), brow=.12, ears=a(-8, -8), jaw=3)),
                (2.0, dict(head=a(-15, 0, -14), torso=a(-3, 0, -2), jaw=4, card=0, L=M['ki']['POSE']['KK_L'][2])), (2.2, dict(L=V((3.2, -2.0, 10.7)), pl=(5.6, 1.6, 11.6), card=0, jaw=12)), (2.22, dict(card=.2)), (2.5, dict(L=up + V((0, 0, .18)), pl=(5.6, 1.6, 11.6), card=1, torso=a(-4, 0, -3), head=a(-6, 0, 5), jaw=10, brow=.10, ears=a(-12, -12))),
                (2.62, dict(L=up, pl=(5.6, 1.6, 11.6), card=1, torso=a(-3, 0, -2), head=a(-4, 0, 8), jaw=3)), (2.9, dict(jaw=10)), (3.1, dict(jaw=2)), (3.3, dict(jaw=9, head=a(3, 0, 8))), (3.6, dict(jaw=2)), (4.0, dict(L=up, pl=(5.6, 1.6, 11.6), card=1, head=a(-4, 0, 8), torso=a(-3, 0, -2), brow=.10, ears=a(-12, -12))),
                (4.28, dict(L=V((3.2, -2.0, 10.7)), pl=(5.6, 1.6, 11.6), card=.2)), (4.3, dict(card=0)), (RIDE_TIME, {})]),
            'FlumeFlush': dict(loop=False, keys=yank + [(.62, dict(R=low, pr=pr, torso=a(8, 0, 6), head=a(2, 0, -22), jaw=6)), (1.1, dict(R=back, pr=pr, torso=a(0, 0, 0))), (1.4, {})])}


def faint(move):
    """her hand sinks a little further in front, so the rope stays clear of the ruler, and her ears stay clear of the slide"""
    keys = [(t, {**d, **({'R': V((-3.25, -2.5, 10.2))} if 'R' in d else {})}) for t, d in move['keys']]
    keys[1] = (keys[1][0], {**keys[1][1], 'head': (-7, 0, 10), 'torso': (-3, 0, 0)}); return {**move, 'keys': keys}


def setup(m):
    global M
    M = m; g, k = M['gu_moves'], M['ki_moves']; own = k.table; k.table = lambda: {**own(), **kicker_table(), 'knocked_out': faint(own()['knocked_out'])}
    g.CLIPS = {**g.CLIPS, 'FlumeRide': (gurgle_ride, RIDE_TIME, 0, ''), 'FlumeIdle': (gurgle_idle, 6., 1, '')}
    for n, (f, *rest) in list(g.CLIPS.items()):              # his tongue is the way in, so he can never close his mouth completely
        if not n.startswith('Whirl'): g.CLIPS[n] = (lambda t, f=f: (lambda q: {**q, 'lid': min(q['lid'], 4)})(f(t)), *rest)


# name: seconds, loop, Gurgle's move, Kicker's move, what happens
CLIPS = {
    'Idle': (6., True, 'FlumeIdle', 'idle', 'Both breathe and look around. He keeps an eye on the person at his lever'),
    'Ride': (RIDE_TIME, False, 'FlumeRide', 'FlumeRide', 'The attack. She yanks the rope, he opens wide, eight surfers go up. She gives them a six'),
    'Flush': (1.4, False, 'Flush', 'FlumeFlush', 'For his own whirlpools: she pulls, he flushes. Open the whirlpool at 0.45 s'),
    'Dab': (2., False, 'Dab', None, 'Dabs his mouth with toilet paper'),
    'Laugh': (.8, True, 'Laugh', None, 'The lid claps'),
    'Swallow': (1.1, False, 'Swallow', None, 'Gone, at 0.6 s'),
    'Burp': (1.8, False, 'Burp', None, 'One small burp at 0.34 s, then he is terribly sorry'),
    'Offended': (2.4, False, 'Offended', None, 'Turns away. When he gets hit'),
    'Shoot': (1., False, None, 'shoot', 'The kid lets go at 0.10 s and has a new coconut at 0.62 s'),
    'Kick': (1.1, False, None, 'kick', 'Her left leg swings, hits at 0.34 s'),
    'CoverEyes': (2.4, False, None, 'cover_eyes', 'After a bad landing. She peeks at 1.55 s'),
    'KnockedOut': (5., False, 'KnockedOut', 'knocked_out', 'Both faint, his tongue hangs out anyway. They stay in the last pose'),
    'Revive': (1.3, False, 'Revive', 'knocked_out', 'Up again, starts where KnockedOut ends'),
}
EVENTS = {'Ride': {'pull': .46, 'suck': FIRST, 'first_out': round(OUT[0], 2), 'last_out': round(OUT[-1], 2), 'show_card': 2.22, 'hide_card': 4.3}, 'Flush': {'whirlpool': .45}, 'Shoot': {'fire': .10, 'coconut_back': .62}, 'Kick': {'hit': .34}, 'CoverEyes': {'peek': 1.55}, 'Swallow': {'gone': .6}, 'Burp': {'burp': .34}}


def rider(i, t):
    """where rider i is: a point on the way, facing forward, and size 0 before and after"""
    u = (t - FIRST - GAP * i) / HOLD; k = 1. if 0 <= u <= 1 else 0.; u = max(0, min(1, u)); s = path.RIDE.length * (.80 * u + .20 * u * u); p, right, up, ahead = path.RIDE.at(s)
    m = Matrix((-right, -ahead, up)).transposed().to_4x4(); m.translation = p + up * (.74 + .24 * min(1, max(0, s - 22) / 6)); return m @ Matrix.Rotation(radians(16) * sin(s * .35 + i), 4, 'Z') @ Matrix.Scale(max(k, .001), 4)


def world(name, local):
    o = M['P'][name]; m = local.get(name, M['rest'][name]) if 'rest' in M else local.get(name, o.matrix_basis); return world(o.parent.name, local) @ m if o.parent else m


def pose(clip, t):
    T, loop, a, b, _ = CLIPS[clip]; P = M['P']; o = {}
    if a: o.update({n: m for n, m in M['gu_moves'].pose(M['gu_all'], a, t)[0].items() if n in P})
    if b:
        k = 1 - t / T if clip == 'Revive' else (t % 3.) if b == 'idle' and t < T else 0 if b == 'idle' else t
        for n, (l, q, s) in M['ki_moves'].pose(b, k).items():
            if n not in P: continue
            r = M['rest'][n]; l0, q0, s0 = r.decompose(); o[n] = Matrix.LocRotScale(l if l is not None else l0, q if q is not None else q0, s if s is not None else s0)
        for n in ('KK_Card', 'KK_Leg_L') if clip not in ('Ride', 'Kick') else (): o.pop(n, None)
    if 'GU_Chain' in o or 'KK_UpArm_R' in o:                   # the rope hangs between two moving ends
        hand = world('KK_Forearm_R', o) @ M['grip']; end = world('GU_Chain', o).translation; full = (M['lever'] - M['hand']).length; o['FD_Rope'] = rope(hand, end, max(.25, 1 - .75 * max(0, (end - hand).length - full)))
    if clip == 'Ride':
        for i in range(RIDERS): o['FD_Ride_%d' % (i + 1)] = rider(i, t)
        k = sum(exp(-((t - x - .03) / .055) ** 2) for x in OUT); wet = K(t, (OUT[0] - .12, 0), (OUT[0] + .05, 1), (OUT[-1] + .1, 1), (OUT[-1] + .5, 0)); o['FD_FX_Splash'] = M['rest']['FD_FX_Splash'] @ Matrix.Rotation(t * 9, 4, M['horn_axis']) @ Matrix.Scale(max(.001, wet * (.80 + .35 * k)), 4)
        o['FD_Megaphone'] = M['rest']['FD_Megaphone'] @ Matrix.Scale(1 + .07 * k, 4)
        w = K(t, (.40, 0), (.60, 1), (OUT[-1] - HOLD + .25, 1), (OUT[-1] - HOLD + .6, 0)); o['FD_Tongue'] = M['rest']['FD_Tongue'] @ Matrix.Rotation(radians(.7) * w * sin(tau * t / .23), 4, 'X') @ Matrix.Rotation(radians(1.6) * w * sin(tau * t / .31), 4, 'Z')
        o['FD_FX_TongueWater'] = Matrix.Diagonal((max(.001, w), 1 if w > .001 else .001, 1 if w > .001 else .001, 1))
    return o


def export():
    """clips for the game: place, turn (x y z w) and size of every moving part inside its parent, in Blender's axes. One value means it never changes"""
    d = dict(axes='Blender: Z up, front -Y, metres. rot is x y z w', clips={})
    for c, (T, loop, _, _, about) in CLIPS.items():
        fps = 30 if c == 'Ride' else 15; n = round(T * fps); fr = [pose(c, 0 if loop and i == n else i / fps) for i in range(n + 1)]; parts = {}
        for k in fr[0]:
            L = [f[k].decompose() for f in fr]; qs = []
            for _, q, _ in L: qs.append(-q if qs and q.dot(qs[-1]) < 0 else q)
            e = dict(loc=[[round(v, 3) for v in l] for l, _, _ in L], rot=[[round(v, 4) for v in (q.x, q.y, q.z, q.w)] for q in qs], size=[[round(v, 3) for v in s] for _, _, s in L])
            for x in e: e[x] = e[x][:1] if all(v == e[x][0] for v in e[x]) else e[x]
            if e['size'] == [[1, 1, 1]]: del e['size']
            parts[k] = e
        d['clips'][c] = dict(seconds=T, fps=fps, loop=loop, about=about, events=EVENTS.get(c, {}), parts=parts)
    return d
