"""Norbert's own moves. Every key is the part's own position, rotation and scale inside its parent, so the game just sets them.

save.py writes them to moves.json and the pictures use them too. Needs the parts that build.py made.
"""
from math import cos, pi, radians, sin

from mathutils import Euler, Quaternion
from mathutils import Vector as V

FPS = 20
REST = {}                                    # where every part belongs: position, rotation
FALL_TO = V((-.7071, .7071, 0))              # he falls on his back, to the back left
FALL, EDGE, DEEP = 106, 2.0, .12             # how far he tips over, the edge of the bucket, how far his back sinks in
Z = V((0, 0, 1))
CHANNELS = dict(body=(0, 0, 0), squash=0., head=(0, 0, 0), look=(0, 0), lid=0., brow=0., talk=0., R=None, L=None, palm=0., map=0., turn=0.,
                arrow=0., droop=0., swing=0., wheel=(0, 0), fall=0., fan=0., sign=0.)


def rot(x=0, y=0, z=0): return Euler((radians(x), radians(y), radians(z))).to_quaternion()
def K(t, how='', **d): return t, d, how


# his right fin: at rest it points out to his right. Which is left, if you are looking at him
OUT = V((-5.05, -1.25, 7.15))
UP = V((-3.45, -1.6, 9.15))
MOVES = {
    'Idle': dict(loop=True, about='Nods, looks at his map, turns it upside down, nods again', keys=[
        K(0), K(.22, head=(4.0, 0, 0), lid=.10), K(.48, head=(-1, 0, 0), lid=0), K(.72, head=(3.2, 0, 0)), K(1.0, head=(0, 0, 0), swing=7),
        K(1.22, R=V((-3.9, -4.2, 6.3)), palm=.6), K(1.45, R=V((-1.35, -4.0, 5.0)), palm=1, look=(0, 0), lid=0), K(1.85, map=1., R=V((-1.32, -4.5, 5.55)), palm=1, head=(3.5, 0, -4), look=(26, 0), lid=.22, brow=.05), K(2.5, turn=0, head=(3.5, 0, -4), swing=-7),
        K(2.65, lid=.22, brow=.05), K(2.72, lid=1), K(2.84, lid=.2), K(3.15, turn=1., R=V((-1.32, -4.5, 5.35)), head=(3.5, 4, 4), brow=-.06), K(3.75, head=(3.5, 4, 4), look=(26, 0)), K(3.95, head=(4.5, 2, 3), brow=.10), K(4.15, head=(2.0, 0, 0), swing=5),
        K(4.3, turn=1.), K(4.8, turn=0, map=1., R=V((-1.32, -4.5, 5.55)), palm=1, look=(20, 0), lid=.2), K(5.25, map=0, R=V((-1.35, -4.0, 5.0)), palm=1, look=(0, 0), lid=0, head=(0, 0, 0)), K(5.5, head=(3, 0, 0), swing=-4, R=V((-3.9, -4.2, 6.3)), palm=.6), K(5.85, brow=0, palm=0), K(6.0)]),
    'Point': dict(loop=False, events={'big_arrow_turns': .24}, about='Flicks the big arrow with his fin. The arrow gets to the place the game gives it and wobbles to a stop', keys=[
        K(0), K(.12, R=V((-4.2, -1.9, 7.9)), body=(0, 3, 0), squash=.0, brow=.06), K(.24, R=UP, body=(-2, -2, 4), squash=.045, head=(-2, 0, 3), arrow=-1.), K(.36, R=V((-2.7, -3.0, 8.6)), arrow=.16), K(.48, arrow=-.10, squash=0., body=(2, 0, -2)), K(.60, arrow=.05, brow=.06), K(.70, arrow=-.02), K(.8)]),
    'Explain': dict(loop=False, about='He points left and says right', events={'talk_starts': .3, 'talk_ends': 2.45}, keys=[
        K(0), K(.28, 'step', talk=0), K(.30, 'step', talk=1, R=V((-4.95, -2.0, 7.7)), body=(2, -2, 0), look=(0, 0), brow=.10), K(.55, 'step', talk=0), K(.62, R=V((-5.2, -1.2, 6.9)), look=(0, 24), head=(0, 0, 5)), K(.72, 'step', talk=1), K(.92, R=V((-4.95, -2.0, 7.7))),
        K(1.0, 'step', talk=0), K(1.12, 'step', talk=1, look=(0, 24)), K(1.22, R=V((-5.2, -1.2, 6.9)), head=(3, 0, 5)), K(1.36, 'step', talk=0, brow=.0), K(1.5, 'step', talk=1, look=(0, 0), head=(0, 0, 0)), K(1.62, R=V((-4.1, -2.9, 7.6)), body=(2, 0, 3)),
        K(1.8, 'step', talk=0, lid=0), K(1.88, lid=1), K(1.95, 'step', talk=1), K(2.0, lid=0, R=V((-4.95, -1.8, 7.5)), head=(3.5, 0, -4)), K(2.25, 'step', talk=0, head=(0, 0, 0), brow=.10), K(2.35, 'step', talk=1), K(2.45, 'step', talk=0, head=(4, 0, 0)), K(2.75, body=(0, 0, 0), head=(0, 0, 0)), K(3.0)]),
    'Hail': dict(loop=False, events={'bus_leaves': .55}, about='One fin up: he sends the next bus. Request stop: the big button goes down at bus_leaves', keys=[
        K(0), K(.14, body=(4, 0, 0), squash=-.03, R=V((-4.4, -2.0, 6.0))), K(.42, R=UP, body=(-3, 3, 0), squash=.05, brow=.16, head=(-3, 0, 6)), K(.44, 'step', talk=1), K(.53, R=V((-3.9, -1.4, 9.0))), K(.63, R=UP), K(.73, R=V((-3.9, -1.4, 9.0))), K(.75, 'step', talk=0), K(.85, R=UP, body=(-2, 2, 0), head=(-2, 0, 6), brow=.14, squash=.03), K(1.2)]),
    'KnockedOut': dict(loop=False, hold=True, tiers='Scenic route 0 to 2 with Rush hour 0 to 2', events={'hits_the_ground': 1.05, 'sign_pops_up': 1.3}, about='Falls over like a sawn-off road sign, onto his back. The tusk sticks in the ground', keys=[
        K(0), K(.18, fall=-.035, lid=0, brow=.22, R=V((-4.6, -1.0, 8.4)), fan=0), K(.32, 'out', fall=.02, lid=0, brow=.22, fan=.1), K(1.05, 'in', fall=1., R=V((-4.8, -2.6, 7.6)), L=V((4.0, -3.4, 4.6)), brow=.0, lid=.4, fan=1., squash=0.), K(1.12, squash=-.05), K(1.20, fall=.955, lid=1, squash=.02), K(1.34, fall=1., R=V((-4.9, -2.2, 6.2)), squash=0., sign=0, brow=-.05), K(1.48, sign=1.15), K(1.6, sign=1., fall=1., lid=1, brow=-.05, R=V((-4.9, -2.2, 6.2)), L=V((4.0, -3.0, 4.4)), fan=1., squash=0.)]),
    'KnockedOut_Big': dict(loop=False, hold=True, tiers='every other mix', events={'wheel_stops': .8, 'sign_pops_up': 1.2}, about='With this much on him he can\'t fall over. He nods off standing up, and the big arrow gives up', keys=[
        K(0), K(.16, head=(-3, 0, 0), body=(-3, 0, 0), brow=.22, lid=0, squash=.03, droop=0, arrow=0), K(.62, head=(8, -5, 0), body=(6, -3, 0), squash=-.13, lid=.8, droop=20, arrow=-.6, wheel=(7, 5), R=V((-3.7, -1.6, 3.9)), brow=-.03), K(.80, squash=-.09, droop=11, wheel=(5, 8)), K(1.0, squash=-.115, droop=17, wheel=(7, 8), lid=1), K(1.2, sign=0, droop=15), K(1.36, sign=1.15),
        K(1.5, head=(8, -5, 0), body=(6, -3, 0), squash=-.11, lid=1, droop=16, arrow=-.6, wheel=(6.5, 7.5), R=V((-3.7, -1.6, 3.9)), brow=-.03, sign=1.)]),
}

MOVES['Revive'] = dict(loop=False, tiers=MOVES['KnockedOut']['tiers'], about='Eyes open, and he comes back up like a spring', keys=[
    K(0, fall=1., fan=1., lid=1, brow=-.05, R=V((-4.9, -2.2, 6.2)), L=V((4.0, -3.0, 4.4)), sign=1., squash=0.), K(.25, lid=0, brow=.2, sign=0, fall=1.), K(.40, fall=.99, squash=-.06, R=V((-5.0, -1.2, 6.6)), fan=1.), K(1.10, 'in', fall=-.05, squash=.05, L=V((3.9, -2.4, 4.0)), brow=.2, fan=0), K(1.36, fall=.035, squash=0.), K(1.58, fall=-.02), K(1.78, fall=.008, brow=.05), K(2.0)])
MOVES['Revive_Big'] = dict(loop=False, tiers='every other mix', about='The same for the big mixes', keys=[
    K(0, **{k: v for k, v in MOVES['KnockedOut_Big']['keys'][-1][1].items()}), K(.25, lid=0, brow=.2, sign=0), K(.55, head=(-3, 0, 0), body=(-4, 0, 0), squash=.06, droop=-9, arrow=0, wheel=(-2, -2), R=V((-4.8, -1.4, 8.0))), K(.8, squash=-.02, droop=5, body=(2, 0, 0), wheel=(1, 1), head=(3, 0, 0)), K(1.0, squash=.01, droop=-2, brow=.05), K(1.2)])
# These are the game's: it turns or slides them itself, on top of the moves
DRIVEN = {
    'NB_Big': 'Z, all the way round: 0 points to +X. It has to point the way the player drives. Turn it in .24 to .45 s of Point, the move adds the wobble',
    'S3_Ring': 'Z, slowly, all the time', 'S3_Carousel': 'Z, all the time, the other way than S3_Ring. S4_Headsets and R1_Weights turn with it. Stops in KnockedOut_Big',
    'S2_Cards': 'Z, a quarter turn now and then', 'R4_Button': 'slides .30 m along its local press direction (see press) and back',
    'R6_Hour_1 to 4, R6_Minute_1 to 4': 'round their own clock face (see hands), each at its own speed and one of them backwards',
}


def setup(ns):
    """Takes the parts and the measures of his fins from the build."""
    globals().update({k: ns[k] for k in ('P', 'FINS', 'ik', 'girth', 'HOOKS', 'MAP', 'TAIL', 'NECK')})
    REST.clear()
    for n, o in P.items():
        q = o.rotation_quaternion.copy() if o.rotation_mode == 'QUATERNION' else o.rotation_euler.to_quaternion()
        REST[n] = (o.location.copy(), q)
    global LOWEST
    pts = []
    for n in ('NB_Bucket', 'NB_Body', 'NB_Head'): pts += [v.co + V(P[n]['pivot']) for v in list(P[n].data.vertices)[::5]]
    flat = [(p.dot(FALL_TO), p.z) for p in pts]
    LOWEST = [max(0, -min(z * cos(a) + (EDGE - d) * sin(a) for d, z in flat) - DEEP * min(1, a)) for a in [radians(q) for q in range(FALL + 9)]]


def stand(m):
    """Everything back in its place."""
    for n, (l, q) in REST.items():
        if n in m: m[n].location = l; m[n].rotation_mode = 'QUATERNION'; m[n].rotation_quaternion = q; m[n].scale = (1, 1, 1)


def mix(a, b, f): return V(a).lerp(V(b), f) if isinstance(a, (tuple, V)) else a + (b - a) * f


def state(name, t):
    """The value of every channel this move uses, at one moment."""
    keys, out = MOVES[name]['keys'], {}
    for c, rest in CHANNELS.items():
        rest = {'R': FINS['NB_R'][2], 'L': FINS['NB_L'][2]}.get(c, rest)
        k = [(q, d[c], how) for q, d, how in keys if c in d]
        if not k: continue
        if k[0][0] > keys[0][0]: k.insert(0, (keys[0][0], rest, ''))
        if k[-1][0] < keys[-1][0]: k.append((keys[-1][0], rest, ''))
        v = k[0][1] if t <= k[0][0] else k[-1][1]
        for (a, x, _), (b, y, how) in zip(k, k[1:]):
            if a <= t <= b and b > a:
                f = (t - a) / (b - a)
                if c in ('talk',): f = 0
                elif how == 'in' and c in ('fall', 'fan'): f = f ** 2.4
                else: f = f * f * (3 - 2 * f)
                v = mix(x, y, f) if t < b else y
        out[c] = v
    return out


def arm(prefix, n, target, out, palm=0.):
    S, E, H, f = FINS[prefix + n]
    l1, l2 = (E - S).length, (H - E).length
    pole = V(((-1 if n == 'R' else 1) * 4.6, -.4 - 3.4 * palm, 5.2 + 1.2 * palm))
    E2 = ik(S, target, l1, l2, pole)
    q1 = (E - S).rotation_difference(E2 - S)
    q2 = (H - E).rotation_difference(V(target) - E2)
    fin = q1.inverted() @ q2
    out[prefix + 'Arm_' + n] = (None, q1, None); out[prefix + 'Fin_' + n] = (None, fin, None)
    return q2


def pose(name, t):
    """{part: (position, rotation, scale)}, only what this move changes."""
    s, o = state(name, t), {}
    if 'body' in s or 'squash' in s: k = s.get('squash', 0); o['NB_Body'] = (None, rot(*s.get('body', (0, 0, 0))), V((1 - k * .5, 1 - k * .5, 1 + k)))
    if 'head' in s: o['NB_Head'] = (None, rot(*s['head']), None)
    for n in 'LR':
        if 'lid' in s: o['NB_Lid_' + n] = (None, rot(68 * s['lid']), None)
        if 'brow' in s: o['NB_Brow_' + n] = (REST['NB_Brow_' + n][0] + V((0, 0, s['brow'])), None, None)
        if 'look' in s: o['NB_Eye_' + n] = (None, rot(s['look'][0], 0, s['look'][1]), None)
    if 'talk' in s: a = s['talk'] > .5; o['NB_Mouth'] = (None, None, V((1, 1, 1)) * (.001 if a else 1)); o['NB_Mouth_Talk'] = (None, None, V((1, 1, 1)) * (1 if a else .001))
    if 'R' in s:
        q = arm('NB_', 'R', s['R'], o, s.get('palm', 0))
        o['R2_Bucket_R'] = (REST['R2_Bucket_R'][0] + q.inverted() @ V((-.10, -.50, 0)) * s.get('palm', 0), q.inverted() if name != 'KnockedOut' else Quaternion(), None)      # hangs straight down, in front of his belly
    if 'L' in s: q = arm('NB_', 'L', s['L'], o); o['R2_Bucket_L'] = (None, q.inverted() if name != 'KnockedOut' else Quaternion(), None)
    if 'droop' in s:                                           # with the umbrellas his other fin only sinks a little
        o['S4_Arm_L'] = (None, rot(0, s['droop'], 0), None)
    if 'map' in s or 'turn' in s:
        m, r = s.get('map', 0), pi * s.get('turn', 0)
        at = REST['NB_Map'][0] + V((0, -.95, .62)) * m; q = rot(-12 * m) @ Quaternion(V((0, 1, 0)), r)
        o['NB_Map'] = (at, q, None)
        for k, (sgn, n) in enumerate(((1, 'L'), (-1, 'R'))):
            c = REST['NB_Cord_' + n][0]; d = at + q @ (HOOKS[k] - V(MAP) + V((0, .10 * m, 0))) - c
            o['NB_Cord_' + n] = (None, Z.rotation_difference(d.normalized()), V((1, 1, d.length / P['NB_Cord_' + n]['length'])))
    if 'arrow' in s or 'droop' in s: o['NB_Big'] = (None, Quaternion(Z, radians(75 * s.get('arrow', 0))) @ rot(0, s.get('droop', 0), 0), None)
    if 'swing' in s: o['R1_Swing'] = (None, rot(0, s['swing'], 0), None)
    if 'wheel' in s: o['S3_Carousel'] = (None, rot(*s['wheel']), None)
    if 'sign' in s: o['NB_KO_Sign'] = (None, None, V((1, 1, max(.001, s['sign']))))
    if 'fall' in s:
        a = FALL * s['fall']; r = radians(a); axis = Z.cross(FALL_TO); q = Quaternion(axis, r); edge = FALL_TO * (EDGE if a > 0 else -EDGE)
        i = min(len(LOWEST) - 2, int(abs(a))); up = (LOWEST[i] + (LOWEST[i + 1] - LOWEST[i]) * (abs(a) - i)) if a > 0 else 0
        o['NB_Bucket'] = (edge - q @ edge + Z * up, q, None)
    if 'fan' in s:                                                                   # lying down, all his arrows point at the sky, every one somewhere else
        f = s['fan']
        o['NB_Big'] = (None, Quaternion(Z, radians(-45 + 62) * f), None)
        for k in range(1, 9):
            to = radians(-45 + (-74, 46, -30, 78, 8, -58, 62, -8)[k - 1])
            for n in ('NB_Arrow_%d' % k, 'R1_Arrow_%d' % k):
                q0 = REST[n][1]; a0 = q0.to_euler().z; d = (to - a0 + pi) % (2 * pi) - pi
                o[n] = (None, Quaternion(Z, a0 + d * f), None)
    return o


def apply(m, name, t):
    """Sets one moment of a move on the parts. m is a dict name -> object."""
    for n, (l, q, s) in pose(name, t).items():
        if n not in m: continue
        if l is not None: m[n].location = l
        if q is not None: m[n].rotation_mode = 'QUATERNION'; m[n].rotation_quaternion = q
        if s is not None: m[n].scale = s


def export():
    """All the moves as plain numbers for moves.json."""
    out = {}
    for name, m in MOVES.items():
        T = m['keys'][-1][0]; parts = {}
        for t in sorted({round(i / FPS, 3) for i in range(int(round(T * FPS)) + 1)} | {round(k[0], 3) for k in m['keys']}):
            for n, (l, q, s) in pose(name, t).items():
                p = parts.setdefault(n, {})
                if l is not None: p.setdefault('position', []).append([t] + [round(x, 4) for x in l])
                if q is not None:
                    k = p.setdefault('rotation_wxyz', []); q = list(q)
                    if k and sum(a * b for a, b in zip(k[-1][1:], q)) < 0: q = [-x for x in q]
                    k.append([t] + [round(x, 5) for x in q])
                if s is not None: p.setdefault('scale', []).append([t] + [round(x, 4) for x in s])
        for p in parts.values():
            for c, k in list(p.items()):
                if all(r[1:] == k[0][1:] for r in k): p[c] = k[:1]
        out[name] = {**{k: v for k, v in m.items() if k != 'keys'}, 'seconds': T, 'parts': parts}
    return out
