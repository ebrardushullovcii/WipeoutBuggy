"""Every clip of the spa. pose(clip, seconds) gives the local matrix of each part that moves.
Both keep the bones of their own towers. Gurgle's poses are written with his own words (lid, eye, crown ...), Max's with his (cone, torso, head ...)."""
from collections import defaultdict
from math import *

import bpy
from mathutils import Matrix, Quaternion
from mathutils import Vector as V

import towers

M = {}                                                       # filled by build.py
X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1)); TINY = .001
REST_TILT, POUR = -15, 32                                    # a dipper while it fills, and while it pours
RX = lambda a: Matrix.Rotation(radians(a), 4, 'X'); RY = lambda a: Matrix.Rotation(radians(a), 4, 'Y'); RZ = lambda a: Matrix.Rotation(radians(a), 4, 'Z')


def K(t, *keys):
    """soft steps between (time, value)"""
    if t <= keys[0][0]: return keys[0][1]
    for (a, u), (b, v) in zip(keys, keys[1:]):
        if t <= b: k = (t - a) / (b - a); k = k * k * (3 - 2 * k); return u * (1 - k) + v * k
    return keys[-1][1]


def S(t, T, a=1., p=0.): return a * sin(tau * t / T + p)


def cord(a, b, sag=1.):
    """from the jack to the headphones: Z along the cord, stretched, and its belly hangs down"""
    a, b = V(a), V(b); z = (b - a).normalized(); x = Z.cross(z).normalized(); y = z.cross(x); y, x = (y, x) if y.z > 0 else (-y, -x)
    m = Matrix((x, y, z)).transposed().to_4x4(); m.translation = a; return m @ Matrix.Diagonal((1, sag, (b - a).length / M['P']['GF_Cord']['length'], 1))


# ---------------------------------------------------------------- Gurgle. His eyes stay shut behind the cucumber
def gurgle(kind, t):
    g = M['gu_moves']; A = g.A; DRINK = A((4.9, -2.75, 6.0), (.7, .3, -.9), (-.35, -1, .05), (-1, .3, 0)); SIP = A((3.55, -4.05, 7.25), (1, -.2, -.8), (-.75, -.75, .25), (-.75, .65, 0)); LAZY = A((4.45, -3.45, 5.35), (.7, .3, -.8), (-.55, -.65, -.05), (-.2, -.3, -1))
    WAVE = A((4.75, -3.6, 6.9), (.8, .2, -.8), (-.2, -.8, .6), (-.2, -.5, -1)); b = lambda **k: g.base(**{**dict(L=LAZY, R=DRINK, eye=(58, 56), brow=((.10, 5), (.10, -5)), slices=(0, 0)), **k})
    if kind == 'bliss':                                      # 6 s: breathes, and takes a sip
        s = K(t, (3.0, 0), (3.6, 1), (4.7, 1), (5.4, 0)); return b(roll=S(t, 6, 1.1), tilt=S(t, 3, .5) - 2 * s, lid=1 + S(t, 3, 2.6) + 5 * s, seat=S(t, 3, .8), tongue=S(t, 3, 3), brow=((.10 + .10 * s, 5 + 4 * s), (.10 + .10 * s, -5 - 4 * s)), crown=(0, S(t, 6, 2.5)), R=g.blend(DRINK, SIP, s), L=g.blend(LAZY, WAVE, .10 + .10 * sin(tau * t / 3)))
    if kind == 'flow':                                       # 4.4 s: one long sigh, then he sways along with the water
        s = K(t, (.15, 0), (.65, 1), (1.5, 1), (2.1, 0)); w = K(t, (.7, 0), (1.2, 1), (3.4, 1), (4.2, 0)); return b(tilt=K(t, (0, 0), (.3, 3), (.7, -4), (1.6, -3), (2.2, 0)), roll=3.2 * w * sin(tau * (t - .7) / 1.8), lid=K(t, (0, 1), (.3, 9), (.75, -13), (1.5, -10), (2.2, 2), (4.4, 1)) + 1.5 * w * sin(tau * t / .9), tongue=9 * s, seat=-2 * s, brow=((.10 + .22 * s, 5 + 8 * s), (.10 + .22 * s, -5 - 8 * s)),
            crown=(.15 * s, 4 * w * sin(tau * (t - .5) / 1.8)), L=g.K(t, [(0, LAZY), (.7, WAVE), (1.6, g.blend(WAVE, LAZY, .5)), (2.5, WAVE), (3.4, g.blend(WAVE, LAZY, .5)), (4.4, LAZY)]), R=g.blend(DRINK, SIP, .25 * w))
    if kind == 'faster':                                     # 1.6 s loop: one slice goes up. He has to see this
        c = abs(sin(tau * t / .8)); return b(tilt=-1 - 1.5 * c, roll=S(t, 1.6, 2), lid=-1 - 7 * c, seat=-3 * c, eye=(-20, 52), look=(S(t, 1.6, 20), -10), slices=(1, 0), brow=((.34, 6), (.10, -5)), tongue=7 * c, crown=(.12 * c, S(t, .8, 4)), R=g.blend(DRINK, SIP, .10 + .25 * c), L=g.blend(LAZY, WAVE, .4 + .4 * c))
    if kind == 'jump':                                       # 1.8 s: Max hushes. He only lifts a brow
        s = K(t, (.1, 0), (.4, 1), (1.2, 1), (1.7, 0)); return b(lid=1 + 13 * s, brow=((.10, 5), (.10 + .25 * s, -5 - 10 * s)), roll=-1.4 * s)
    if kind == 'gone':                                       # 1.8 s: the last one is down. A gulp, and a sigh
        return b(tilt=K(t, (0, 0), (.3, -5), (.55, 2), (.9, 0)), lid=K(t, (0, 1), (.25, 14), (.55, 16), (.95, -10), (1.3, -7), (1.8, 1)), seat=K(t, (0, 0), (.3, -6), (.6, 0)), crown=(K(t, (.45, 0), (.62, .15), (.85, 0)), 0), tongue=K(t, (.7, 0), (1., 8), (1.7, 0)), brow=((.10 + K(t, (.3, 0), (.6, .2), (1.8, 0)), 8), (.10 + K(t, (.3, 0), (.6, .2), (1.8, 0)), -8)))
    q = g.faint(t if kind == 'knocked_out' else 5); q['slices'] = (K(t, (.15, 0), (.5, .75), (1.2, .6), (1.8, -1.05)), K(t, (.15, 0), (.5, .6), (1.2, .5), (1.75, 0)))
    down, wave = A((4.7, -3.0, 4.35), (.8, .1, -.4), (-.25, -1, -.35), (-1, .25, 0)), A((4.7, -4.2, 6.6 + .5 * sin(tau * t / .7)), (.8, 0, -.8), (-.1, -.3, 1), (-.2, -1, 0)); q['R'] = g.K(t if kind == 'knocked_out' else 5, [(0, DRINK), (.35, g.blend(DRINK, SIP, .5)), (1.4, g.blend(DRINK, SIP, .4)), (2.0, down)]); q['L'] = g.K(t if kind == 'knocked_out' else 5, [(0, LAZY), (.3, WAVE), (1.4, WAVE), (2.0, down), (2.4, down), (2.8, wave), (4.0, wave), (4.5, down)]); q['lid'] = max(-11, q['lid']); q['crown'] = (min(.15, q['crown'][0]), q['crown'][1])
    if kind == 'knocked_out': return q
    k = K(t, (0, 0), (.8, 1)); z = b(); mix = lambda x, y: x * (1 - k) + y * k      # revive, 1.3 s
    out = {n: mix(q[n], z[n]) for n in ('tilt', 'roll', 'mono')}; out.update(lid=K(t, (0, 17), (.4, -11), (.8, 6), (1.3, 1)), eye=(K(t, (0, 62), (.35, -30), (1.0, 58)), K(t, (0, 62), (.35, -30), (1.0, 56))), slices=(mix(-1.05, 0), 0), crown=(K(t, (.2, 0), (.5, .15), (.8, 0)), mix(q['crown'][1], 0)), L=g.blend(q['L'], LAZY, k), R=g.blend(q['R'], DRINK, k), brow=((.2 * (1 - k) + .1, 5), (.2 * (1 - k) + .1, -5))); return b(**out)


# ---------------------------------------------------------------- Max. For once in his life he whispers
def whisper(t0, t1, size=.12, every=.30):
    k = [(t0, dict(cone=0))]; i = 0; t = t0 + .10
    while t < t1 - .05: k.append((round(t, 3), dict(cone=size * (.5 + .5 * sin(i * 2.4 + 1)) if i % 2 == 0 else -.05))); t += every * (.42 + .16 * (i * 7 % 3)); i += 1
    return k + [(t1, dict(cone=0))]


def table():
    a = lambda *q: q; at = M['max_moves'].near; calm = dict(lid=.44, torso=a(2, 0, 0), head=a(4, 0, -3)); SWEEP = at(-3.0, -4.5, 9.3), at(-4.3, -4.4, 10.2)
    deep = dict(torso=a(1, 3, 0), head=a(19, 8, 6), lid=1., brow=-.10, R=at(-4.4, -3.2, 5.0), look=a(14, 0, 0), knob=0)
    return {
        'calm': dict(loop=True, hands=[(0, 'R', 'Point'), (2.75, 'R', 'Open'), (4.9, 'R', 'Point')], keys=whisper(.35, 2.5) + whisper(3.2, 4.6, .09) + [(0, {**calm, 'R': a(0, 0, 0)}), (.5, dict(R=a(.05, .10, .12), head=a(6, 0, -8))), (1.4, dict(R=a(.0, .05, -.05), lid=.42, brow=.05)), (2.4, dict(R=a(0, 0, 0), head=a(4, 0, 4), torso=a(3, 0, 1))),
            (2.9, dict(R=SWEEP[0], look=a(4, 0, -14), head=a(6, 0, -12), lid=.25)), (3.7, dict(R=SWEEP[1], brow=.10, torso=a(4, 0, -4))), (4.4, dict(R=at(-4.4, -4.2, 9.2), knob=0)), (4.7, dict(knob=-14, L=a(-.10, 0, -.05), look=a(12, 0, 10))), (5.2, dict(R=a(0, 0, -.1), knob=0, L=a(0, 0, 0), look=a(0, 0, 0))), (6., {**calm, 'R': a(0, 0, 0)})]),
        'flow': dict(loop=False, hands=[(0, 'R', 'Point'), (.50, 'R', 'Open'), (3.15, 'R', 'Thumb'), (4.05, 'R', 'Point')], keys=whisper(1.0, 3.0, .15) + [(0, calm), (.22, dict(R=a(.05, .15, .35), lid=.05, brow=.12, torso=a(-4, 0, 0), head=a(-5, 0, 0))), (.45, dict(R=a(0, .05, .1), lid=.1, cone=-.05)), (.85, dict(R=at(-2.6, -4.3, 9.6), torso=a(3, 0, 5), head=a(3, 0, 6), lid=.45)), (1.7, dict(R=at(-3.7, -4.9, 10.0), torso=a(5, 0, -8), head=a(6, 0, -9), lid=.75, brow=.12)),
            (2.6, dict(R=at(-2.8, -4.6, 8.7), torso=a(6, 0, 4), head=a(9, 0, 4), lid=.85)), (3.1, dict(R=at(-3.8, -4.8, 9.8), lid=.4)), (3.4, dict(R=at(-4.5, -4.3, 11.2), torso=a(-2, 0, -3), head=a(-4, 6, -8), lid=.1, brow=.16)), (3.9, dict(R=at(-4.5, -4.3, 11.0), head=a(-3, 6, -8), lid=.1, brow=.14)), (4.4, calm)]),
        'faster': dict(loop=True, hands=[(0, 'R', 'Thumb'), (0, 'L', 'Thumb')], keys=whisper(0, 1.6, .20, .16) + [(q * .4, dict(hop=.0 if q % 2 == 0 else .30, R=at(-4.5, -4.3, 11.3 if q % 2 else 10.4), L=at(6.9, -2.9, 9.4 if q % 2 else 8.6), torso=a(3 if q % 2 else -2, 0, (-5, 0, 5, 0, -5)[q]), head=a(-3, (-5, 0, 5, 0, -5)[q], 0), lid=.0, brow=.20, knob=0)) for q in range(5)]),
        'hush': dict(loop=False, hands=[(0, 'R', 'Point'), (0, 'L', None), (.2, 'L', 'Open')], keys=[(0, calm), (.16, dict(R=a(-.4, .4, -.3), torso=a(-3, 0, 0), lid=0, brow=.22)), (.36, dict(R=a(.05, -.35, .30), torso=a(5, 0, 3), head=a(4, 0, 3), L=at(6.6, -3.6, 8.2), lid=0, brow=.24, cone=-.06)), (.55, dict(cone=.10)), (1.1, dict(R=a(.05, -.30, .25), torso=a(5, 0, 3), head=a(3, 0, 8), L=at(6.6, -3.6, 7.9), brow=.20, cone=.08, look=a(0, 0, 14))), (1.3, dict(cone=0)), (1.8, calm)]),
        'gone': dict(loop=False, hands=[(0, 'R', 'Point'), (.35, 'R', 'Open'), (1.45, 'R', 'Point')], keys=whisper(.6, 1.3, .12) + [(0, calm), (.5, dict(R=at(-4.1, -4.4, 10.8), head=a(-4, 0, -6), torso=a(-1, 0, -2), lid=.5, brow=.12)), (.8, dict(R=at(-4.8, -4.1, 11.1))), (1.1, dict(R=at(-4.0, -4.4, 10.9), lid=.6, head=a(-3, 0, -6))), (1.8, calm)]),
        'knocked_out': dict(loop=False, hands=[(0, 'R', 'Point'), (.5, 'R', 'Open')], keys=[(0, calm), (.3, dict(lid=.0, brow=.2, torso=a(-3, 0, 0), cone=.10)), (1.0, dict(lid=.6, cone=-.05, R=at(-4.4, -3.6, 7.4), torso=a(3, 1, 0), head=a(6, 2, 2))), (1.5, dict(lid=.35)), (2.4, {**deep, 'cone': .12}), (3.2, {**deep, 'cone': -.10}), (4.1, {**deep, 'cone': .16}), (5., {**deep, 'cone': 0})]),
        'revive': dict(loop=False, hands=[(0, 'R', 'Open'), (.75, 'R', 'Point')], keys=[(0, {**deep, 'cone': 0}), (.30, dict(lid=0, brow=.25, torso=a(-6, 0, 0), head=a(-9, 0, 0), hop=.55, cone=.28, R=at(-4.4, -4.3, 11.), look=a(0, 0, 0))), (.5, dict(hop=0)), (.85, dict(cone=-.05, brow=.1, torso=a(3, 0, 0), R=a(0, 0, .15))), (1.3, calm)]),
    }


def setup(m):
    M.clear(); M.update(m); k = M['max_moves']; k.REST = defaultdict(V, k.REST); k.table = table; k.BASE['knob'] = 0.; k.__dict__['REST'] = k.REST; P = M['P']
    P['GF_Cord'].matrix_basis = cord(*M['cord']); M['rest'] = {n: o.matrix_basis.copy() for n, o in P.items()}; bpy.context.view_layer.update()
    M['cord_end'] = world('GU_Lid', {}).inverted() @ M['cord'][1]; M['cord_length'] = (M['cord'][1] - M['cord'][0]).length
    for n, x in pose('Idle', 0).items(): P[n].matrix_basis = x        # stands still in the first step of Idle
    M['rest'] = {n: o.matrix_basis.copy() for n, o in P.items()}; bpy.context.view_layer.update()


def world(name, local):
    o = M['P'][name]; m = local.get(name, M['rest'][name]); return world(o.parent.name, local) @ m if o.parent else m


# ---------------------------------------------------------------- water, steam and wood
def dipper(t, at):
    """angle, and how much of the water is falling, for a dipper that tips over at the second `at`"""
    u = t - at; a = REST_TILT + K(u, (-.35, 0), (-.05, 4), (.22, POUR - REST_TILT), (.62, POUR - REST_TILT - 3), (.88, 0), (.96, 3.5), (1.05, 0), (1.11, 1), (1.16, 0)); return a, K(u, (.10, 0), (.34, 1), (.70, 1), (.71, 1)), K(u, (.10, 1), (.62, 1), (.86, 0))


def fountain(o, t, times, T=None):
    P, r = M['P'], M['rest']
    for i in range(3):
        best = max((times[i] + q * (T or 1e3) for q in (-1, 0, 1)), key=lambda x: -abs(t - x - .4)); a, fall, wide = dipper(t, best); n = 'GF_Dipper_%d' % (i + 1); o[n] = Matrix.Translation(r[n].translation) @ RY(a)
        n = 'GF_FX_Fall_%d' % (i + 1); w = max(TINY, wide if fall > 0 else 0); o[n] = Matrix.Translation(r[n].translation) @ Matrix.Diagonal((w, w, max(TINY, fall), 1))
    n = 'GF_FX_Spout'; k = 1 + .08 * sin(tau * t / (.5 if T is None or abs(T / .5 - round(T / .5)) < 1e-6 else T / 4)); o[n] = Matrix.Translation(r[n].translation) @ Matrix.Diagonal((k, k, 1, 1))


def spa(clip, t, T):
    o = {}; r = M['rest']; fast = clip == 'Faster'; L = T if CLIPS[clip][1] else 6.
    for i in range(6):                                       # steam: up, bigger, gone
        n = 'GF_FX_Steam_%d' % (i + 1); p = L / (2 if L > 3 else 1); u = (t / p + i * .37) % 1; k = max(TINY, sin(pi * u) ** .7 * (.75 + .45 * u)); o[n] = Matrix.Translation(r[n].translation * 1 + V((.5 * sin(tau * u + i), 0, 3.4 * u))) @ Matrix.Scale(k, 4)
    for i, n in enumerate(('GF_Duck_1', 'GF_Duck_2')): o[n] = Matrix.Translation(r[n].translation + V((0, 0, .06 * sin(tau * t / (L / 2) + i * 2)))) @ RZ(S(t, L, 7, i)) @ RY(S(t, L / 2, 4, i))
    o['GF_Water'] = Matrix.Translation(r['GF_Water'].translation) @ RZ(S(t, L, 5)); k = 1 + .05 * sin(tau * t / (L / round(L / .5))) * .8; o['GF_Flames'] = Matrix.Translation(r['GF_Flames'].translation) @ Matrix.Diagonal((1, 1, k, 1))
    w = K(t, (0, 0), (.6, 1), (4., 1), (4.4, 0)) if clip == 'Flow' else 1; q = {'Faster': 3.2, 'Flow': 1.0 + 1.6 * w, 'KnockedOut': 1.0}.get(clip, 1.); p = {'Faster': .8, 'Flow': 1.1}.get(clip, L / 2)
    o['GF_Stones'] = Matrix.Translation(r['GF_Stones'].translation) @ RY(S(t, p, q * (1 if CLIPS[clip][1] else K(t, (0, 0), (.4, 1), (T - .4, 1), (T, 0)))))
    if clip == 'Idle': fountain(o, t, (.5, 1.3, 2.1), 3.)
    elif clip == 'Faster': fountain(o, t, (.1, .6, 1.1), 1.6)
    elif clip == 'Flow': fountain(o, t, (.10, .55, 1.0))
    else: fountain(o, t, (99, 99, 99))
    return o


def pool(kind, t):
    n = lambda q: 'GF_Pool_' + q
    if kind == 'open': k = K(t, (0, TINY), (.7, 1.06), (.95, .98), (1.2, 1)); z = K(t, (0, .05), (.5, .25), (1.2, 1)); a = -45 * t
    elif kind == 'close': k = K(t, (0, 1), (1.0, .35), (1.4, TINY)); z = K(t, (0, 1), (.7, 1.25), (1.4, .05)); a = -90 * t
    else: k = z = 1; a = -45 * t if kind == 'drift' else -90 * t
    s = Matrix.Diagonal((k, k, max(TINY, z), 1)); return {n('Water'): RZ(a) @ s, n('Petals'): RZ(a) @ s, n('Rim'): Matrix.Diagonal((k, k, min(1, k * 1.6), 1)), n('Hole'): RZ(a) @ s}


# name: seconds, loop, Gurgle, Max, what happens
CLIPS = {
    'Idle': (6., True, 'bliss', 'calm', 'Gurgle breathes and has a sip, Max whispers into the microphone, the bamboo tips over every 3 s'),
    'Flow': (4.4, False, 'flow', 'flow', 'The attack. One long sigh, the whirlpool opens at 0.65 s, both sway along'),
    'Faster': (1.6, True, 'faster', 'faster', 'While the car drifts around the whirlpool. Gurgle peeks, Max cheers as quietly as he can'),
    'Shush': (1.8, False, 'jump', 'hush', 'Somebody was loud. Max points his finger at them at 0.36 s'),
    'Gone': (1.8, False, 'gone', 'gone', 'The last one is down. A gulp at 0.55 s, a sigh, and Max waves goodbye'),
    'KnockedOut': (5., False, 'knocked_out', 'knocked_out', 'So relaxed that nothing works any more. They stay in the last pose'),
    'Revive': (1.3, False, 'revive', 'revive', 'Wide awake again, starts where KnockedOut ends'),
}
POOL = {
    'PoolOpen': (1.2, False, 'open', 'The whirlpool opens, full size at 0.7 s'), 'PoolDrift': (8., True, 'drift', 'One calm turn, clockwise from above'),
    'PoolFast': (4., True, 'fast', 'Twice as fast, while the car drifts around it'), 'PoolClose': (1.4, False, 'close', 'It runs dry'),
}
EVENTS = {'Idle': {'tok_1': 1.46, 'tok_2': 2.26, 'tok_3': 3.06, 'tok_4': 4.46, 'tok_5': 5.26, 'tok_6': .06}, 'Flow': {'hush': .22, 'sigh': .5, 'open_whirlpool': .65, 'tok_1': 1.06, 'tok_2': 1.51, 'tok_3': 1.96, 'thumb': 3.4}, 'Faster': {'tok_1': 1.06, 'tok_2': 1.56, 'tok_3': .46}, 'Shush': {'shush': .36}, 'Gone': {'gulp': .55, 'sigh': .95}, 'Revive': {'awake': .30}}


def pose(clip, t):
    if clip in POOL: return pool(POOL[clip][2], t)
    T, loop, a, b, _ = CLIPS[clip]; P = M['P']; r = M['rest']; t = t % T if loop else max(0, min(t, T)); o = spa(clip, t, T); g = M['gu_moves']; q = gurgle(a, t); g.CLIPS['spa'] = (lambda _: q, 1e3, 0, '')
    for n, m in g.pose(M['gu_all'], 'spa', 0)[0].items():
        if n in P: m = m.copy(); m.translation *= towers.BIG; o[n] = m
    for n, k in zip('LR', q['slices']): c = 'GF_Cucumber_' + n; o[c] = r[c] @ RX(-64 * k)
    for n, (l, q_, s) in M['max_moves'].pose(b, t).items():
        if n in P: l0, q0, s0 = r[n].decompose(); o[n] = Matrix.LocRotScale(l if l is not None else l0, q_ if q_ is not None else q0, s if s is not None else s0)
    k = M['max_moves'].channels(b).get('knob'); o['GF_Knob'] = Matrix.LocRotScale(r['GF_Knob'].translation, Quaternion(M['spa']['cn'], radians(M['max_moves'].at_time(k, t) if k else 0)), None)
    h = world('GU_Hand_R', o); tip = K(t, (3.0, 0), (3.6, 1), (4.7, 1), (5.4, 0)) if clip == 'Idle' else 0; o['GF_Coconut'] = Matrix.Translation(r['GF_Coconut'].translation) @ (h.to_quaternion().inverted() @ (Matrix.Rotation(radians(22 * tip), 3, 'X').to_quaternion())).to_matrix().to_4x4()
    end = world('GU_Lid', o) @ M['cord_end']; o['GF_Cord'] = cord(M['cord'][0], end, max(.2, 1 - .8 * max(0, (end - M['cord'][0]).length - M['cord_length']))); return o


def export():
    """clips for the game: place, turn (x y z w) and size of every moving part inside its parent, in Blender's axes. One value means it never changes"""
    d = dict(axes='Blender: Z up, front -Y, metres. rot is x y z w', clips={})
    for c, row in {**CLIPS, **POOL}.items():
        T, loop, about = row[0], row[1], row[-1]; fps = 30 if c == 'Flow' else 15; n = round(T * fps); fr = [pose(c, 0 if loop and i == n else i / fps) for i in range(n + 1)]; parts = {}
        for k in fr[0]:
            L = [f[k].decompose() for f in fr]; qs = []
            for _, q, _ in L: qs.append(-q if qs and q.dot(qs[-1]) < 0 else q)
            e = dict(loc=[[round(v, 3) for v in l] for l, _, _ in L], rot=[[round(v, 4) for v in (q.x, q.y, q.z, q.w)] for q in qs], size=[[round(v, 3) for v in s] for _, _, s in L])
            for x in e: e[x] = e[x][:1] if all(v == e[x][0] for v in e[x]) else e[x]
            if e['size'] == [[1, 1, 1]]: del e['size']
            parts[k] = e
        d['clips'][c] = dict(seconds=T, fps=fps, loop=loop, about=about, events=EVENTS.get(c, {}), parts=parts)
    return d
