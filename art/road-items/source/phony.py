"""Big Phony's moves with Nana's Handbag. His model stays as it is: these moves come on top of art/decoy-tower/moves.json, in the same format.

python phony.py                 writes ../phony-bag-moves.json
python phony.py check           reads the file again and looks for jumps between moves and for bags that go through him
The pictures use pose() and bag_at() from here.
"""
import bpy                                                              # noqa: F401  before mathutils, which comes with it
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOWER = os.path.normpath(os.path.join(HERE, '..', '..', 'decoy-tower', 'source'))
sys.dont_write_bytecode = True
sys.path.insert(0, TOWER)
import moves as M_                                                      # noqa: E402  his own moves: arms, key frames, tilt
from moves import A, HIP, REACH, TUCK, UP, BACK, RELEASE, FOLLOW, K, S, V, Matrix, base, blink    # noqa: E402
from math import atan2, cos, degrees, pi, radians, sin, tau                             # noqa: E402

FPS = 30
AL = 2.7                                                                # length of his forearm
X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1))
BAGS = ('HandbagBig', 'HandbagSmall', 'Purse')
GRIP = {'HandbagBig': 3.13, 'HandbagSmall': 2.02}                       # grip() in handbag.py
MIDDLE = {'HandbagBig': 1.15, 'HandbagSmall': .693, 'Purse': .442}      # what each bag turns around in _Fly, as a height above its root
HALF = {'HandbagBig': .95, 'HandbagSmall': .66, 'Purse': .42}           # half its depth
rot = lambda axis, deg: Matrix.Rotation(radians(deg), 4, axis)
move_ = Matrix.Translation
size = lambda k: Matrix.Diagonal((*(k if isinstance(k, tuple) else (k, k, k)), 1))


# ------------------------------------------------------------------ bags with handles, in his hand
def hook(wrist, elbow, swing, curl=0.):
    """An arm that carries a bag on its fingers. swing in degrees: 0 hangs straight down, 90 flies out to the front."""
    turn = rot('X', -swing); f, n = turn @ V((-.12, -1, .22 + curl)), turn @ V((0, .2, 1))
    return A(wrist, elbow, f, n)


CARRY = (4.25, -4.55, 7.9)                                              # his wrist while he waits: the bag hangs in front of his cheek
SIDE = (1, .3, -.7)


def carry(t):
    a = tau * t / 3
    return hook(V(CARRY) + V((.10 * sin(a), 0, .16 * sin(2 * a))), SIDE, 0), 5 * sin(a - .6), 4 * sin(a - .9)


def bag_take(t):                               # 1.0 s, ends in BagHold
    arm, sw, si = carry(0)
    behind = A((5.9, 1.4, 5.6), (1, .1, .2), (-.5, .75, -.3), (-.6, -.6, .3)); side = hook((6.2, -2.6, 6.9), (1, .4, -.4), 10)
    r = K(t, [(0, UP), (.28, behind), (.38, behind), (.58, side), (.74, hook((4.4, -4.9, 8.8), SIDE, 0)), (1.0, arm)])
    q = base(tilt=K(t, [(0, 0), (.3, 3), (.7, -4), (1.0, 0)]), phi=0, turn=K(t, [(0, 0), (.32, -14), (.72, 5), (1.0, 0)]), R=r, L=HIP, look=(K(t, [(0, 0), (.2, 24), (.45, 24), (.7, 10), (1.0, 8)]), 0),
             lid=(K(t, [(0, 0), (.3, 10), (.7, -26), (1.0, -8)]),) * 2, brow=((.12, -6), (.24, -10)), duck=S(t, 2, 6), sign=S(t, 1.5, 8))
    k = K(t, [(.38, .05), (.58, .42), (.72, 1.12), (.82, .94), (.92, 1.0)])      # it was behind his back and grows as it comes to the front
    return q, dict(show=t >= .40, swing=K(t, [(.38, -20), (.6, -25), (.8, 26), (.93, -3), (1.0, sw)]), side=K(t, [(.38, 20), (.6, 24), (.82, -12), (1.0, si)]), k=k)


def bag_hold(t):                               # 3 s
    arm, sw, si = carry(t); b = blink(t, 1.1) + blink(t, 2.7)
    look = K(t, [(0, 8), (.6, 8), (.75, 22), (1.6, 22), (1.75, -20), (2.4, -20), (2.6, 8), (3, 8)])
    q = base(tilt=S(t, 1 / 3, 1.), phi=90, R=arm, L=HIP, look=(look, 0), lid=(b - 8, b - 8), brow=((.12, -6), (.24, -10)), duck=S(t, 2 / 3, 4), sign=S(t, 1 / 3, 4, 1))
    return q, dict(show=True, swing=sw, side=si, k=1)


def bag_throw(t):                              # 2.1 s, starts in BagHold, lets go at 1.40 s
    arm, sw, si = carry(0); s = K(t, [(0, sw), (.28, -14), (.66, 58), (1.0, -16), (1.10, -12), (1.40, 118), (1.55, 130)])
    w = K(t, [(0, (V(CARRY),)), (.28, (V((4.35, -4.25, 7.0)),)), (.66, (V((4.2, -5.0, 8.9)),)), (1.0, (V((4.45, -4.1, 6.6)),)), (1.10, (V((4.45, -4.1, 6.6)),)), (1.40, (V((4.0, -4.7, 10.9)),))])[0]
    if t <= 1.40: r = hook(w, SIDE, s, .0)
    else: r = K(t, [(1.40, hook(w, SIDE, 118)), (1.54, A((3.9, -3.6, 12.3), (1, .1, -.2), (.05, -.35, 1), (0, -1, -.3))), (1.72, A((3.9, -3.6, 12.3), (1, .1, -.2), (.05, -.35, 1), (0, -1, -.3))), (2.1, UP)])
    q = base(tilt=K(t, [(0, 0), (.3, 4), (.66, -6), (1.02, 7), (1.12, 7), (1.42, -8), (1.62, 9), (1.85, -3), (2.1, 0)]), phi=0, turn=K(t, [(0, 0), (.3, 7), (.66, -5), (1.05, 12), (1.40, -3), (1.55, -8), (1.7, -6), (2.1, 0)]), R=r,
             L=K(t, [(0, HIP), (1.0, REACH), (1.42, TUCK), (2.1, HIP)]), look=(K(t, [(0, 8), (.3, 0), (2.1, 0)]), K(t, [(0, 0), (1.2, 0), (1.5, 14), (1.9, 6), (2.1, 0)])),
             lid=(K(t, [(0, -8), (.3, 14), (1.3, 16), (1.5, -30), (1.9, -20), (2.1, 0)]),) * 2, brow=((K(t, [(0, .12), (.3, -.1), (1.35, -.12), (1.5, .16), (2.1, 0)]), K(t, [(0, -6), (.3, -12), (1.35, -14), (1.5, 0), (2.1, 0)])), (K(t, [(0, .24), (.3, .05), (1.35, .05), (2.1, 0)]), K(t, [(0, -10), (.3, 6), (1.35, 6), (2.1, 0)]))),
             wow=1 if 1.36 < t < 1.75 else 0, duck=K(t, [(0, 0), (.3, -8), (.66, 9), (1.05, -12), (1.45, 16), (1.8, -6), (2.1, 0)]), sign=K(t, [(0, 0), (.3, -8), (.7, 10), (1.05, -12), (1.5, 18), (1.8, -6), (2.1, 0)]))
    return q, dict(show=t <= 1.401, swing=s, side=K(t, [(0, si), (.4, 0)]), k=1)


# ------------------------------------------------------------------ the purse, on his palm
TRAY = A((4.9, -3.6, 7.0), (1, .5, -.6), (-.35, -1, .12), (0, .12, 1))   # palm up, like a waiter


def tray(t):
    return A(TRAY[0] + V((0, 0, .14 * sin(tau * t / 1.5))), TRAY[1], TRAY[2], TRAY[3])


def purse_take(t):                             # 0.9 s, ends in PurseHold
    behind = A((5.9, 1.4, 5.6), (1, .1, .2), (-.5, .75, -.3), (-.6, -.6, .3)); side = A((6.8, -1.6, 7.0), (1, .5, -.4), (.5, -.8, .2), (0, .2, 1))
    q = base(tilt=K(t, [(0, 0), (.3, 3), (.66, -3), (.9, 0)]), phi=0, turn=K(t, [(0, 0), (.3, -13), (.66, 4), (.9, 0)]), R=K(t, [(0, UP), (.28, behind), (.38, behind), (.6, side), (.9, tray(0))]), L=HIP,
             look=(K(t, [(0, 0), (.2, 24), (.6, 24), (.9, 12)]), 0), lid=(K(t, [(0, 0), (.3, 10), (.65, -26), (.9, -8)]),) * 2, brow=((.12, -6), (.24, -10)), duck=S(t, 1 / .45, 6), sign=S(t, 1 / .9, 8))
    return q, dict(show=t >= .40, hop=0, spin=0, k=K(t, [(.38, .05), (.6, .9), (.72, 1.14), (.9, 1)]))


def purse_hold(t):                             # 1.5 s, tosses it up a little and catches it
    hop = max(0, sin(tau * t / 1.5)) * 1.1; b = blink(t, 1.2)
    q = base(tilt=S(t, 1 / 1.5, 1.), phi=90, R=tray(t), L=HIP, look=(12, 5 * hop), lid=(b - 8, b - 8), brow=((.12, -6), (.24, -10)), duck=S(t, 1 / .75, 4), sign=S(t, 1 / 1.5, 4, 1))
    return q, dict(show=True, hop=hop, spin=K(t, [(0, 0), (.75, 360)]) if t < .75 else 0, k=1)


def purse_throw(t):                            # 1.3 s, his tomato throw. Starts in PurseHold, lets go at 0.63 s
    q = M_.throw(t); q['R'] = K(t, [(0, tray(0)), (.38, BACK), (.50, BACK), (.63, RELEASE), (.79, FOLLOW), (1.3, UP)])
    q['look'] = (K(t, [(0, 12), (.3, 0)]), K(t, [(0, 0), (.3, -4), (1.0, -4), (1.3, 0)]))
    if t < .3: k = t / .3; q['lid'] = (-8 + 20 * k,) * 2; q['brow'] = ((.12 - .24 * k, -6 - 8 * k), (.24 - .30 * k, -10 + 24 * k))
    return q, dict(show=t <= .634, hop=0, spin=0, k=1)


# ------------------------------------------------------------------ boxing gloves and the shop
TOSS = A((3.2, -5.0, 6.6), (1, .3, -.3), (0, -1, .3), (0, -.2, 1))       # mirrored for the other arm
STRIKE = A((5.35, -4.6, 8.0), (1, .0, -.05), (0, -1, 0), (0, 0, -1)); COCK = A((6.6, 1.2, 9.2), (1, .3, -.3), (0, -1, .2), (0, 0, -1))
HIT = 1.0


def bag_punch(t):                              # 1.7 s, for the boxing gloves. Hits at 1.00 s, the bag is off at 1.07 s
    behind = A((5.5, 1.6, 5.4), (1, .1, .2), (-.5, .75, -.3), (-.6, -.6, .3))
    p = K(t, [(HIT - .1, -.35), (HIT, .55), (HIT + .1, 1.), (HIT + .2, 1.), (HIT + .4, 0)]) if t > HIT - .1 else K(t, [(.5, 0), (HIT - .1, -.35)])
    q = base(tilt=K(t, [(0, 0), (.25, 3), (.5, -3), (.85, -8), (HIT + .08, 9), (1.35, -3), (1.7, 0)]), phi=0, turn=K(t, [(0, 0), (.25, 12), (.55, 0), (.88, 18), (HIT, 0), (HIT + .1, -5), (1.3, -4), (1.7, 0)]),
             L=K(t, [(0, HIP), (.22, behind), (.30, behind), (.46, TOSS), (.56, A((3.4, -4.4, 9.2), (1, .3, -.3), (0, -.5, 1), (0, -1, .2))), (.9, A((3.4, -4.4, 8.4), (1, .3, -.3), (0, -.5, 1), (0, -1, .2))), (1.4, HIP), (1.7, HIP)]),
             R=K(t, [(0, UP), (.6, COCK), (.9, COCK), (HIT, STRIKE), (HIT + .2, STRIKE), (1.7, UP)]), punch=(0, p), look=(K(t, [(0, 0), (.15, -24), (.45, -20), (.75, 0), (1, 14), (1.7, 0)]), K(t, [(0, 0), (.45, 0), (.7, 20), (1, 4), (1.4, 0)])),
             lid=(K(t, [(0, 0), (.6, -14), (.85, 16), (1.05, 18), (1.25, -24), (1.7, 0)]),) * 2, brow=((K(t, [(.6, 0), (.85, -.14), (1.1, -.14), (1.3, .12), (1.7, 0)]), K(t, [(.6, 0), (.85, -16), (1.1, -16), (1.3, 0)])), (0, 6)),
             wow=1 if 1.08 < t < 1.4 else 0, duck=K(t, [(0, 0), (.4, 8), (.85, -12), (1.1, 18), (1.4, -6), (1.7, 0)]), sign=S(t, 1 / .85, 9))
    return q, dict(show=.46 <= t <= HIT + 2 / 30 + .001, toss=t)


def bag_shop(t):                               # 1.6 s, Superstar 6. Out of the souvenir shop at 0.50 s, the game takes it at 0.80 s
    q = base(tilt=K(t, [(0, 0), (.25, 4), (.45, 5), (.62, -9), (.9, 4), (1.2, -2), (1.6, 0)]), phi=0, look=(0, K(t, [(0, 0), (.15, -24), (.5, -24), (.8, 12), (1.2, 10), (1.6, 0)])),
             lid=(K(t, [(0, 0), (.3, -30), (1.0, -34), (1.6, 0)]),) * 2, brow=((.16, 4), (.24, -8)), wow=1 if .18 < t < 1.1 else 0, trophy=K(t, [(0, 0), (.4, 0), (.62, 1), (.9, .2), (1.1, .5), (1.6, 0)]),
             shop=K(t, [(0, 1), (.1, .93), (.18, 1.05), (.26, .92), (.42, .72), (.52, 1.22), (.66, .90), (.80, 1.06), (.95, 1)]))
    return q, dict(show=.48 <= t <= .801, shop=t)


CLIPS = {  # name: (function, seconds, loops, bags, let go at, which tiers, what happens)
    'BagTake': (bag_take, 1., 0, BAGS[:2], None, 'hands', 'Pulls the bag out from behind his back. Ends in BagHold'),
    'BagHold': (bag_hold, 3., 1, BAGS[:2], None, 'hands', 'Waits for a crowd, the bag swings on his fingers. Play the _Held clip of the bag'),
    'BagThrow': (bag_throw, 2.1, 0, BAGS[:2], 1.4, 'hands', 'Swings it, swings it again and lets go. Starts in BagHold'),
    'PurseTake': (purse_take, .9, 0, BAGS[2:], None, 'hands', 'Pulls the purse out from behind his back. Ends in PurseHold'),
    'PurseHold': (purse_hold, 1.5, 1, BAGS[2:], None, 'hands', 'Waits for a crowd, tosses the purse up and catches it'),
    'PurseThrow': (purse_throw, 1.3, 0, BAGS[2:], 19 / 30, 'hands', 'His tomato throw with the purse. Starts in PurseHold'),
    'BagPunch': (bag_punch, 1.7, 0, BAGS, HIT + 2 / 30, 'gloves', 'Tosses the bag up with one glove and punches it away with the other at 1.00 s. Starts and ends like Idle'),
    'BagShop': (bag_shop, 1.6, 0, BAGS[:1], .8, 'shop', 'The big bag shoots out of the souvenir shop at 0.50 s, because both hands hold his statue'),
}


def arm_world(g, s, a):
    m = lambda v: V((v.x * s, v.y, v.z)); return g['arm'](s, *[m(v) for v in a])


def glove(g, a, ln, s=1):
    """Middle of the boxing glove and the direction of its punch, relative to his body."""
    fo = arm_world(g, s, a)[1]; d = -fo.col[2].xyz.normalized()
    return fo.translation + d * (AL * ln + .95), d


def bag_at(g, clip, t, name):
    """Where the root of the bag is, relative to the part in 'on'. None while there is no bag."""
    f, T, *_ = CLIPS[clip]; q, b = f(t)
    if not b['show']: return None
    if 'swing' in b:                                                     # hangs from the fingers
        h = arm_world(g, 1, q['R'])[2]; r = rot('X', -b['swing']) @ rot('Y', b['side']); up = r.to_3x3() @ Z
        at = h @ V((0, -.20, -.86))
        return move_(at) @ r @ size(b['k']) @ move_(-Z * GRIP[name])
    if 'hop' in b:                                                       # stands on the palm
        h = arm_world(g, 1, q['R'])[2]; y = h.to_3x3() @ V((0, 0, 1)); n = h.to_3x3() @ V((0, -1, 0)); x = y.cross(n)
        r = Matrix((x, y, n)).transposed().to_4x4()
        return move_(h @ V((0, -.27, -.80)) + n * b['hop']) @ r @ rot('Z', b['spin']) @ size(b['k'])
    mid = move_(-Z * MIDDLE[name])
    if 'toss' in b:                                                      # thrown up by the other glove, comes down in front of the fist
        p, d = glove(g, STRIKE, 1 + 1.5 * .55); end = p + d * (.75 + HALF[name]); go = .50
        if t < go: k = K(t, [(.46, .05), (go, .5)]); c, e = glove(g, q['L'], 1, -1); at = c + V((0, -.3, .9 + MIDDLE[name] * k)); r = 0
        else:
            q0, _ = bag_punch(go); c, e = glove(g, q0['L'], 1, -1); st = c + V((0, -.3, .9 + MIDDLE[name] * .5)); u = min(1, (t - go) / (HIT - go)); k = K(t, [(go, .5), (.72, 1.08), (.82, 1)])
            at = st.lerp(end, u) + V((0, -1.6, 3.9)) * 4 * u * (1 - u); r = 360 * u
        if t > HIT:                                                      # flattened by the fist for a moment
            p2, d2 = glove(g, q['R'], 1 + 1.5 * q['punch'][1]); at = p2 + d2 * (.6 + HALF[name] * .6); k = (1.18, .55, 1.18)
        return move_(at) @ rot('X', r) @ size(k) @ mid
    u = (t - .48) / .32; k = K(t, [(.48, .22), (.62, .7), (.74, 1.1), (.80, 1)])       # out of the shop
    return move_(V((0, -3.6 - 4.2 * u, 1.5 + 4.6 * u - .9 * u * u))) @ rot('X', K(t, [(.48, 40), (.8, -14)])) @ size((k * .92, k * .92, k * 1.12)) @ mid


def on(clip): return 'BP_Ground' if clip == 'BagShop' else 'BP_Body'


def pose(g, clip, t, phi=0, ball=False):
    """Like pose() of his own moves. Returns the local matrices of his parts, what to show and what to hide."""
    f, T, loop, *_ = CLIPS[clip]; t = t % T if loop else min(t, T); q, _ = f(t)
    M_.CLIPS['_bag'] = (lambda t_: q, 1e9, 0, 0, '')
    out, show, hide = M_.pose(g, '_bag', t, phi, ball); del M_.CLIPS['_bag']
    if 'shop' in q: out['A5_Shop'] = g['P']['A5_Shop'].matrix_basis @ size((1, 1, q['shop']))
    return out, show, hide


def track(matrices, places=3):
    """Key frames for the file: one value if nothing changes."""
    e = dict(loc=[], rot=[], scale=[]); last = None
    for m in matrices:
        l, r, s = m.decompose(); r = -r if last and r.dot(last) < 0 else r; last = r
        e['loc'].append([round(v, places) for v in l]); e['rot'].append([round(v, 4) for v in (r.x, r.y, r.z, r.w)]); e['scale'].append([round(v, 3) for v in s])
    return {k: v[:1] if all(a == v[0] for a in v) else v for k, v in e.items()}


def flight(g, clip, name):
    """Where the bag's upright root is when he lets go, from the middle of the tower, and the frame of _Fly that fits. So nothing jumps."""
    t = CLIPS[clip][4]; m = bag_at(g, clip, t, name); m = m if on(clip) == 'BP_Ground' else pose(g, clip, t)[0]['BP_Body'] @ m
    up = (m.to_3x3() @ Z).normalized(); mid = m @ (Z * MIDDLE[name])
    return dict(root=[round(v, 2) for v in mid - Z * MIDDLE[name]], fly_frame=1 + round(degrees(atan2(up.y, up.z)) % 360 / 15) % 24)


def write(g, path):
    d = dict(fps=FPS, axes='Blender: Z up, front -Y, metres. rot is x y z w', goes_with='art/decoy-tower/moves.json', clips={})
    for c, (f, T, loop, bags, off, who, note) in CLIPS.items():
        n = round(T * FPS); at = lambda i: 0 if loop and i == n else i / FPS
        fr = [pose(g, c, at(i)) for i in range(n + 1)]; parts = {}
        for k in fr[0][0]:
            if k not in g['P'] or who != 'shop' and k[:2] in ('A5', 'A6'): continue
            e = track([x[0][k] for x in fr]); z = [s[2] for s in e.pop('scale')]
            if any(abs(v - 1) > .002 for v in z): e['stretch_z'] = z
            parts[k] = e
        sw = lambda i, m: [[round(j / FPS, 3), int(m in fr[j][i])] for j in range(n + 1) if j == 0 or (m in fr[j][i]) != (m in fr[j - 1][i])]
        # the bag: from its first to its last frame in his hands
        seen = [i for i in range(n + 1) if bag_at(g, c, at(i), bags[0]) is not None]; bag = dict(on=on(c), starts=round(seen[0] / FPS, 3), let_go=off and round(off, 3), tracks={})
        for b in bags: bag['tracks'][b] = track([bag_at(g, c, at(i), b) for i in seen])
        if off: bag['flight'] = {b: flight(g, c, b) for b in bags}
        d['clips'][c] = dict(seconds=T, loop=bool(loop), who=who, about=note, parts=parts, show={m: sw(1, m) for m in sorted({x for y in fr for x in y[1]})}, hide={m: sw(2, m) for m in sorted({x for y in fr for x in y[2]})}, bag=bag)
    json.dump(d, open(path, 'w'), separators=(',', ':')); return d


def tiers_of(clip, bag):
    """(superstar, stuntman) tiers on which he uses this move with this bag. The higher path decides the bag."""
    import tiers
    who = CLIPS[clip][5]; good = {'Purse': (0, 1, 2), 'HandbagSmall': (3, 4), 'HandbagBig': (5, 6)}[bag]
    return [(a, s) for a in range(7) for s in range(7) if tiers.legal(a, s) and max(a, s) in good and ('shop' if a == 6 else 'gloves' if s else 'hands') == who]


def check(g, path):
    from mathutils import Quaternion
    from mathutils.bvhtree import BVHTree
    import tiers
    d = json.load(open(path)); bad = []; P = g['P']
    def read(e, i, stretch=1.):
        f = lambda k, n: V(n) if k not in e else V(e[k][i if len(e[k]) > 1 else 0]); r = e['rot'][i if len(e['rot']) > 1 else 0]
        s = f('scale', (1, 1, e['stretch_z'][i] if 'stretch_z' in e else 1)); return move_(f('loc', (0, 0, 0))) @ Quaternion((r[3], *r[:3])).to_matrix().to_4x4() @ size(tuple(s))
    far = lambda m, n: max((m @ V(c) - n @ V(c)).length for c in ((0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 2)))
    # 1. every move starts where the one before it ended
    steps = [(c, -1, c, 0) for c in d['clips'] if d['clips'][c]['loop']] + [('BagTake', -1, 'BagHold', 0), ('BagHold', -1, 'BagThrow', 0), ('PurseTake', -1, 'PurseHold', 0), ('PurseHold', -1, 'PurseThrow', 0)]
    for a, i, b, j in steps:
        A_, B_ = d['clips'][a], d['clips'][b]
        for k in A_['parts']:
            if k == 'BP_Duck' or k == 'BP_Sign': continue
            q = far(read(A_['parts'][k], i), read(B_['parts'][k], j))
            if q > .12: bad.append('%s to %s: %s jumps %.2f' % (a, b, k, q))
        for n in A_['bag']['tracks']:
            q = far(read(A_['bag']['tracks'][n], i), read(B_['bag']['tracks'][n], j))
            if q > .12: bad.append('%s to %s: %s jumps %.2f' % (a, b, n, q))
    # 2. no bag goes through him, on every tier that uses it
    with bpy.data.libraries.load(os.path.join(HERE, '..', 'nanas-handbag.blend')) as (x, y): y.objects = [n + '_LOD1' for n in BAGS]
    shape = {n: ([v.co.copy() for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons]) for n, o in zip(BAGS, y.objects)}
    body = {n: ([v.co.copy() for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons]) for n, o in P.items()}
    made = lambda src, m: BVHTree.FromPolygons([m @ v for v in src[0]], src[1])
    inv = g['WM']['BP_Body'].inverted(); still = {}; worst = {}; lowest = 9
    for c, e in d['clips'].items():
        first = round(e['bag']['starts'] * FPS)
        for n, tr in e['bag']['tracks'].items():
            T_ = tiers_of(c, n); names = {p for a, s in T_ for p in tiers.visible(a, s)}
            count = max(len(v) for v in tr.values())
            for i in range(0, count, 2):
                m = read(tr, i); f = read(e['parts']['BP_Body'], first + i); at = m if e['bag']['on'] == 'BP_Body' else f.inverted() @ m
                low = min((f @ at @ v).z for v in shape[n][0]); lowest = min(lowest, low); bag_ = made(shape[n], at)
                for p in names:
                    if '_FX_' in p or P[p].parent is None or p[3:7] in ('Hand', 'Fore', 'Uppe', 'Glov', 'Spri') or p == 'A5_Shop': continue
                    ground = P[p].parent.name == 'BP_Ground'              # the pen and the carpet don't lean with him
                    if p not in still: still[p] = made(body[p], g['WM'][p] if ground else inv @ g['WM'][p])
                    k = len((made(shape[n], f @ at) if ground else bag_).overlap(still[p]))
                    if k > worst.get((c, n, p), (0,))[0]: worst[c, n, p] = (k, round((first + i) / FPS, 2))
    for (c, n, p), (k, t) in sorted(worst.items(), key=lambda x: -x[1][0]):
        if k > 12: bad.append('%s: %s goes through %s, %d faces at %.2f s' % (c, n, p, k, t))
    print('OUT lowest point of a bag', round(lowest, 2), 'm above the ground, PROBLEMS', bad)


if __name__ == '__main__':
    want = sys.argv[-1]; sys.argv = ['blender', '--']
    import stage
    g = stage.model(); path = os.path.join(HERE, '..', 'phony-bag-moves.json')
    if want == 'check': check(g, path)
    else:
        d = write(g, path)
        print('OUT', round(os.path.getsize(path) / 1024), 'KB', {k: (v['seconds'], v['bag']['starts'], v['bag']['let_go'], v['bag'].get('flight')) for k, v in d['clips'].items()})
        print('OUT tiers', {(c, b): tiers_of(c, b) for c in CLIPS for b in CLIPS[c][3]})
