"""Her moves. Every key is the part's own position, rotation and scale inside its parent, so the game just sets them.

Used by save.py (writes moves.json), by the checks and by the pictures. Needs the parts that build.py made."""
from math import cos, pi, radians, sin

from mathutils import Euler, Quaternion, Vector as V

FPS = 20
REST, SCALE, ARMS = {}, {}, {}
P = {}


def rot(x=0, y=0, z=0): return Euler((radians(x), radians(y), radians(z))).to_quaternion()


def setup(ns):
    """Reads the parts, their rest places and her arms."""
    global P, ik
    P, ik = ns['P'], ns['ik']
    ARMS.update(ns['ARMS'])
    for n, o in P.items():
        o.rotation_mode = 'QUATERNION'
        REST[n] = o.location.copy()
        SCALE[n] = o.get('rest_scale', 1.)
        o.scale = (SCALE[n],) * 3


# channel: its value at rest
BASE = dict(rock=0., lean=(0, 0, 0), squash=0., look=(0, 0), lid=0., low=0., brow=0., worry=0., oh=0., R=(0, 0, 0), L=(0, 0, 0), cheeks=0., legs=0., limp=0., slip=0., child=None, bell=0., clap=0.,
            nod=(0, 0, 0), slid=0., apart=0., cap=0., kiss=0.)
K = dict(rock=-25., lean=(-6, 0, 3), squash=-.05, lid=1., oh=0., R=(-1.0, .9, -3.2), L=(1.2, .8, -1.2), legs=58., limp=1., slip=.5, apart=1., cap=1., brow=-.10, look=(14, 0), slid=1., nod=(-14, 0, 8))      # knocked out


def table():
    """name: its keys. The value of a channel is only named where it changes."""
    return {
        'idle': dict(loop=True, say='Rocks, counts the children with one finger, gets another number than last time and starts again', keys=[
            (0, dict(look=(6, -14))), (.55, dict(R=(.25, -.35, -.55), look=(9, -16))), (.8, dict(R=(-.1, 0, .1), look=(8, -4))), (1.25, dict(R=(.7, -.4, -.5), look=(9, -2))), (1.5, dict(R=(.4, 0, .1), look=(8, 10))),
            (1.95, dict(R=(1.2, -.4, -.45), look=(9, 14))), (2.3, dict(R=(1.0, -.1, .1), look=(7, 16), lid=0)), (2.42, dict(lid=1.)), (2.56, dict(lid=0)), (2.9, dict(look=(-14, 6), brow=.10, worry=1., lean=(0, 0, 0), lid=-.12)),
            (3.3, dict(R=(-.3, .8, .7), look=(-16, -4), lean=(-3, 0, -5))), (4.1, dict(R=(-.3, .8, .7), look=(-16, -8), brow=.12, worry=1., lean=(-3, 0, -5), lid=-.12)), (4.7, dict(look=(2, 0), brow=0, worry=0, lid=.25)), (5.0, dict(lid=.25)),
            (5.1, dict(lid=1.)), (5.24, dict(lid=.05)), (6., dict(look=(6, -14)))], wave=True),
        'send': dict(loop=False, say='A child gets a kiss on the head and has to go', events={'kiss': .5, 'child_leaves': .9}, keys=[
            (0, {}), (.18, dict(child=(1.25, -4.05, 4.45, 1.), L=(-1.7, -1.5, -.9), look=(16, 12), lean=(3, 0, 4))), (.42, dict(child=(.35, -4.42, 5.35, 1.), L=(-2.5, -1.75, .1), lean=(7, 0, 0), look=(20, 0), kiss=0)),
            (.5, dict(child=(.30, -4.34, 5.20, 1.), kiss=1., lid=1., lean=(9, 0, 0), L=(-2.5, -1.75, -.05))), (.6, dict(kiss=0, lid=.7, lean=(6, 0, 0))), (.78, dict(child=(.12, -4.85, 4.0, 1.), L=(-2.4, -2.0, -1.2), lid=0, look=(20, 0))),
            (.9, dict(child=(0., -5.0, 3.05, 1.), look=(22, 0))), (.901, dict(child=(0., -5.0, 3.05, .001))), (1.2, {})]),
        'oops': dict(loop=False, say='Somebody stepped on one. Both hands to her cheeks', keys=[
            (0, {}), (.10, dict(rock=2.5, lid=-.35, oh=.6, brow=.18, worry=1.)), (.24, dict(cheeks=1., rock=-6., oh=1., lid=-.35, brow=.24, squash=.04, lean=(-4, 0, 0))), (.38, dict(cheeks=1., rock=-4.5, lean=(-4, 0, 3))), (.54, dict(cheeks=1., lean=(-4, 0, -3))),
            (.70, dict(cheeks=1., rock=-3., oh=1., lid=-.3, brow=.22, worry=1., lean=(-3, 0, 2), squash=.02)), (1., {})]),
        'bell': dict(loop=False, tiers='Playtime 4 to 6', say='Recess. She waves them out of the door', events={'ring': .32, 'ring_2': .80, 'ring_3': 1.22}, keys=[
            (0, {}), (.14, dict(bell=24., clap=-8.)), (.36, dict(bell=-5., clap=14., R=(-.5, .6, 1.2), look=(-6, 10), low=-10.)), (.60, dict(clap=-8.)), (.80, dict(bell=30., clap=-14., R=(.6, .2, 1.5))), (1.02, dict(clap=8.)), (1.18, dict(bell=-5., clap=12., R=(-.4, .5, 1.3), low=-10.)), (1.36, dict(bell=7., clap=-4.)), (1.5, {})]),
        'wave': dict(loop=True, tiers='Playtime 6', say='Waves from the roof', keys=[
            (0, dict(R=(-1.5, -.5, 1.3), low=-12.)), (.35, dict(R=(.1, -.7, 1.9), look=(8, -10))), (.7, dict(R=(-1.7, -.5, 1.2))), (1.05, dict(R=(.1, -.7, 1.9), look=(8, 8), brow=.10)), (1.4, dict(R=(-1.7, -.5, 1.2))), (1.75, dict(R=(.0, -.7, 1.9), lid=0)), (1.85, dict(lid=1.)), (2., dict(R=(-1.5, -.5, 1.3), lid=0, low=-12.))], wave=.5),
        'asleep': dict(loop=True, say='For the lullaby singers. Chin down, eyes shut, slow breaths', keys=[
            (0, dict(lid=1., lean=(7, 0, 5), R=(.2, .5, -2.0), L=(0, 0, -.1),  slip=.35, brow=-.05, nod=(8, 0, 0))), (1.5, dict(lid=1., lean=(5, 0, 5), squash=.055, R=(.2, .5, -1.9), L=(0, 0, 0),  slip=.35, brow=-.03, nod=(8, 0, 0))),
            (3., dict(lid=1., lean=(7, 0, 5), R=(.2, .5, -2.0), L=(0, 0, -.1),  slip=.35, brow=-.05, nod=(8, 0, 0)))]),
        'knocked_out': dict(loop=False, hold=True, say='The chair tips back, the slippers stick up and all spines go limp. Stays in the last pose', events={'spines_limp': .25}, keys=[
            (0, {}), (.12, dict(rock=5., lid=-.35, oh=1., brow=.2, worry=1., limp=0., legs=0.)), (.42, dict(rock=-29., legs=70., limp=.9, oh=1., lid=-.2, cap=.3, apart=1.1, R=(-.4, .5, 1.6), L=(.6, .4, 1.6))), (.55, dict(rock=-21., limp=1., oh=.6, lid=.6, legs=50.)), (.72, dict(rock=-27., legs=62., lid=1., oh=.2, apart=.95, R=(-1.0, .9, -2.6))),
            (.9, dict(rock=-24., legs=56.)), (1.2, dict(K))]),
        'revive': dict(loop=False, say='One slipper twitches, the spines pop back and she pretends nothing happened', events={'spines_back': .42}, keys=[
            (0, dict(K)), (.12, dict(legs=66., limp=1.)), (.24, dict(legs=52., rock=-26., limp=1., lid=1., cap=1.)), (.46, dict(limp=0., rock=4., legs=-6., lid=-.3, apart=-.1, cap=0., R=(0, 0, .4), L=(0, 0, .5), squash=.05, brow=.16)), (.66, dict(rock=-3., legs=3., lid=0., slip=0., slid=0., apart=0., low=0., nod=(0, 0, 0))), (1., {})]),
    }


NAMES = 'idle send oops bell wave asleep knocked_out revive'.split()


def mix(a, b, t):
    if a is None or b is None: return b if a is None else a if t < 1 else None
    return a + (b - a) * t if not isinstance(a, tuple) else tuple(x + (y - x) * t for x, y in zip(a, b))


def state(name, t):
    m = table()[name]
    keys, S = m['keys'], {}
    for ch, v0 in BASE.items():
        k = [(q, d[ch]) for q, d in keys if ch in d]
        if k and k[0][0] > 0: k = [(0, v0 if ch != 'child' else tuple(k[0][1][:3]) + (.001,))] + k
        if k and ch not in keys[-1][1]: k.append((keys[-1][0], v0 if ch != 'child' else k[-1][1]))
        S[ch] = v0
        if not k: continue
        S[ch] = k[-1][1]
        for (a, x), (b, y) in zip(k, k[1:]):
            if a <= t <= b:
                q = (t - a) / (b - a)
                S[ch] = mix(x, y, q * q * (3 - 2 * q))
                break
    T = keys[-1][0]
    if m.get('wave'):                                          # the chair never quite stops
        k = 1. if m['wave'] is True else m['wave']
        n = 2 if name == 'idle' else 1
        S['rock'] += 3.6 * k * sin(2 * pi * n * t / T)
        S['squash'] += .016 * sin(2 * pi * n * t / T + 1)
        S['nod'] = tuple(a + b for a, b in zip(S['nod'], (3 * sin(2 * pi * n * t / T + .7), 0, 5 * sin(2 * pi * t / T))))
    return S


CHEEK = {'L': 75., 'R': 0.}                                 # how far a hand turns to lie flat on her cheek


def arm(key, offset, k, cheek, out):
    s, e, h = ARMS[key]
    pre, n = key[:3], key[3]
    side = 1 if n == 'L' else -1
    goal = h + V(offset) * k
    if cheek: goal = goal.lerp(V((side * 2.10, -3.92, 5.30)) if pre == 'AO_' else h + V((side * -.3, .3, .55)), cheek)
    l1, l2 = (e - s).length, (h - e).length
    pole = e + V((side * (1.5 + cheek), .6, -.6 - 1.6 * cheek))
    d = goal - s
    if d.length > (l1 + l2) * .985: goal = s + d.normalized() * (l1 + l2) * .985
    if d.length < abs(l1 - l2) * 1.05 + .05: goal = s + d.normalized() * (abs(l1 - l2) * 1.05 + .05)
    e2 = ik(s, goal, l1, l2, pole)
    q1 = (e - s).rotation_difference(e2 - s)
    q2 = (h - e).rotation_difference(goal - e2) @ Quaternion((h - e).normalized(), radians(CHEEK[n] * cheek))
    out[pre + 'UpArm_' + n] = (None, q1, None)
    out[pre + 'Arm_' + n] = (None, q1.inverted() @ q2, None)


FEET = {}


def under(a, throne):
    """How far the chair has to go up so that it doesn't sink into the ground when it tips this far."""
    n = 'S6_Seat' if throne else 'AO_Chair'
    if n not in FEET:
        o = P[n]
        at = V(o['pivot'] if 'pivot' in o else REST[n]) - V(P['AO_Rock']['pivot'])
        FEET[n] = [(v.co + at) for v in o.data.vertices if (v.co + at).z < 1.4]
    c, s = cos(a), sin(a)
    return min(v.z for v in FEET[n]) - min(v.y * s + v.z * c for v in FEET[n])


def pose(name, t, throne=False):
    """Part: (position, rotation, scale) inside its parent. None means as it is at rest."""
    S, o = state(name, t), {}
    a = radians(S['rock'] * (.22 if throne else 1))
    r = 9.6                                                    # the rockers roll, they don't slide
    o['AO_Rock'] = (REST['AO_Rock'] + V((0, -r * a + r * sin(a) - 1.6 * max(0, -a - .1), max(r * (1 - cos(a)), under(a, throne)))), Quaternion((1, 0, 0), a), None)
    k = S['squash'] - .05 * S['kiss']
    o['AO_Body'] = (None, rot(*S['lean']), V((1 - k * .5, 1 - k * .5, 1 + k)))
    for s, n in ((1, 'L'), (-1, 'R')):
        o['AO_Eye_' + n] = (None, rot(S['look'][0], 0, S['look'][1]), None)
        o['AO_Lid_' + n] = (None, rot(58 * S['lid'] + .35 * S['look'][0] * (S['lid'] < .5)) @ rot(0, -s * 13 * max(0, S['lid']), 0), None)
        o['AO_LidLow_' + n] = (None, rot(S['low'] - 16 * max(0, S['lid'])), None)
        o['AO_Brow_' + n] = (REST['AO_Brow_' + n] + V((0, 0, S['brow'] * 1.6)), rot(0, s * 9 * S['worry'], 0), None)
    m = max(.001, S['oh'])
    o['AO_Mouth'] = (None, None, V((1, 1, 1)) * max(.001, 1 - S['oh']) if not S['kiss'] else V((1 - .45 * S['kiss'], 1 + 2 * S['kiss'], 1 + .7 * S['kiss'])))
    o['AO_Mouth_Oh'] = (None, None, V((m, m, m)))
    o['AO_Glasses'] = (REST['AO_Glasses'] + V((0, -.10, -.40)) * S['slip'], rot(-4 * S['slip'], 6 * S['slip'], 0), None)
    o['AO_Bun'] = (None, rot(-10 * S['slip'], 16 * S['slip'], 0), None)
    o['AO_Legs'] = (None, rot(-S['legs']), None)
    for pre in ('AO_', 'S2_', 'S6_'):
        q = {'AO_': 1., 'S2_': .12, 'S6_': .55}[pre]
        arm(pre + 'R', S['R'], q, S['cheeks'], o)
        arm(pre + 'L', S['L'], q if pre == 'AO_' else .3, S['cheeks'], o)
    q = S['limp']
    for n in P:
        if n.startswith(('AO_Spines', 'S1_Spines', 'S3_Crest', 'S5_Crest', 'S6_Crest')):
            v = max(.001, min(1, (q - .35) / .5)) if n.endswith('Limp') else max(.001, 1 - q)
            if name in ('knocked_out', 'revive'): o[n] = (None, None, V((v, v, v)))
    if S['child']:
        x, y, z, c = S['child']
        o['AO_Child'] = (V((x, y, z)) - V(P['AO_Rock']['pivot']), rot(0, 0, 0), V((c, c, c)))
    if name == 'bell':
        for n in ('P4_Bell', 'P6_Bell'): o[n] = (None, rot(0, S['bell'], 0), None)
        o['P4_Clapper'] = (None, rot(0, S['clap'], 0), None)
    o['S3_Sister'] = (None, rot(*S['nod']), None)
    o['S3_SisterPhone'] = (None, rot(S['nod'][0] * -.8 + 22 * S['slid'], 0, 0), None)
    o['S3_SisterLids'] = (None, None, None)
    if name in ('knocked_out', 'revive'):                    # everybody makes room
        w = S['apart']
        o['P1_Bunk'] = (REST['P1_Bunk'] + V((0, 0, .21 * abs(w))), rot(0, -11 * w, 0), None)
        o['P4_Pole'] = (None, rot(-2 * w, 5 * w, 0), None)
        o['S4_Chart'] = (None, rot(-3 * w, 6 * w, 0), None)
        o['S5_Shoes'] = (None, rot(0, -5 * w, 0), None)
        o['S6_Cap'] = (REST['S6_Cap'] + V((0, .9, -4.9)) * S['cap'], rot(-24 * S['cap'], 8 * S['cap'], 0), None)
    return {n: v for n, v in o.items() if n in P}


def stand(a=0, b=0, parts=None, lift=None):
    """Everything back to its rest, at the height of this tier."""
    for n, o in (parts or P).items():
        o.location, o.rotation_quaternion, o.scale = REST[n], (1, 0, 0, 0), (SCALE[n],) * 3


def apply(parts, name, t, a=0, b=0):
    for n, (l, q, s) in pose(name, t, b >= 6).items():
        if n not in parts: continue
        if l is not None: parts[n].location = l
        if q is not None: parts[n].rotation_mode = 'QUATERNION'; parts[n].rotation_quaternion = q
        if s is not None: parts[n].scale = s


def export():
    """For moves.json: every part with its keys, 20 a second."""
    out = {}
    for name, m in table().items():
        T = m['keys'][-1][0]
        ts = sorted({round(i / FPS, 3) for i in range(int(T * FPS) + 1)} | {round(k[0], 3) for k in m['keys']})
        parts, last = {}, {}
        for t in ts:
            for throne in (False, True):
                for n, (l, q, s) in pose(name, t, throne).items():
                    if throne and n != 'AO_Rock': continue
                    p = parts.setdefault(n + (' (throne)' if throne else ''), {})
                    if l is not None: p.setdefault('position', []).append([t] + [round(x, 4) for x in l])
                    if q is not None:
                        k = n + str(throne)
                        if k in last and last[k].dot(q) < 0: q = -q
                        last[k] = q.copy()
                        p.setdefault('rotation_wxyz', []).append([t] + [round(x, 5) for x in q])
                    if s is not None: p.setdefault('scale', []).append([t] + [round(x, 4) for x in s])
        for n in list(parts):
            p, still = parts[n], True
            for c, k in list(p.items()):
                if all(r[1:] == k[0][1:] for r in k): p[c] = k[:1]
                rest = dict(position=[round(x, 4) for x in REST[n.split(' ')[0]]], rotation_wxyz=[1., 0., 0., 0.], scale=[SCALE[n.split(' ')[0]]] * 3)[c]
                if len(p[c]) == 1 and all(abs(x - y) < 1e-4 for x, y in zip(p[c][0][1:], rest)): del p[c]
            if not p: del parts[n]
        out[name] = {**{k: v for k, v in m.items() if k not in ('keys', 'wave')}, 'seconds': T, 'parts': parts}
    return out
