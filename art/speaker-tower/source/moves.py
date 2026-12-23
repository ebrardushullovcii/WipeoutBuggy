"""All of Max's moves. Every key is the part's own position, rotation and scale inside its parent, so the game just sets them. Used by save.py (writes moves.json) and by the pictures."""
from mathutils import Vector as V, Matrix, Quaternion, Euler
from math import *
FPS = 20; REST = {}; ROT = {}
def setup(ns):
    globals().update({k: ns[k] for k in ('P', 'POSE', 'SETS_', 'UP', 'LOW', 'ik', 'PD', 'BE', 'SHOULDER', 'mx', 'SHEETS')})
    for n, o in P.items(): REST[n] = o.location.copy(); o.rotation_mode = 'QUATERNION'
rot = lambda x=0, y=0, z=0: Euler((radians(x), radians(y), radians(z))).to_quaternion()
A = lambda *a: a; no = (0, 0, 0)
BASE = dict(torso=no, grow=0., head=no, cone=0., lid=0., wink=0., brow=0., look=no, tie=no, R=no, L=no, hop=0., needle=0., pedal=0., hug=0., flap=0., lit=0., sheet=0., tape=0.)
def near(x, y, z): return ('at', V((x, y, z)))       # a place on his body instead of a way from where the hand rests
TIE, HAIR, POCKET, EAR = near(-.75, -2.55, 9.0), near(2.95, -1.9, 13.4), near(-1.35, -2.35, 8.1), near(-3.95, -1.2, 12.3)
def chat(t0, t1, every=.24, size=.26):
    "the cone while he talks: in and out, no two words the same"
    k = [(t0, dict(cone=0))]; i = 0; t = t0 + .08
    while t < t1 - .04: k.append((round(t, 3), dict(cone=size * (.55 + .45 * sin(i * 2.4 + 1)) if i % 2 == 0 else -.10))); t += every * (.42 + .16 * (i * 7 % 3)); i += 1
    return k + [(t1, dict(cone=0))]
def pump(T, n): return [q for i in range(n) for q in ((T * i / n + .001 * (i > 0), dict(pedal=0, grow=0)), (T * (i + .30) / n, dict(pedal=1, grow=.2)), (T * (i + .42) / n, dict(pedal=1, grow=1)), (T * (i + .80) / n, dict(pedal=0, grow=.15)))]
def table():
    down = dict(torso=A(17, 4, 0), head=A(24, 6, 8), lid=.92, brow=-.12, cone=.30, tie=A(-19, 0, 0), R=near(-5.1, -2.7, 4.35), L=near(4.75, -2.9, 4.3), look=A(16, 0, 0), hug=1, needle=-96)
    return {
     'idle': dict(loop=True, hands=[(0, 'R', None), (.35, 'R', 'Fist'), (1.75, 'R', None), (4.25, 'R', 'Thumb'), (5.65, 'R', None)], keys=pump(6., 3) + [(0, {}), (.55, dict(R=TIE, head=A(9, 0, -5), look=A(12, 0, 0), tie=no)), (.75, dict(tie=A(0, 0, 0), R=TIE)), (.9, dict(tie=A(0, 9, 0))), (1.05, dict(tie=A(0, -9, 0))), (1.2, dict(tie=A(0, 6, 0))), (1.35, dict(tie=no, R=TIE)), (1.8, dict(R=no, L=no, head=no, look=no)), (2.25, dict(L=HAIR, head=A(-3, -7, -14), look=A(-8, 0, -12), brow=.10)), (2.5, dict(L=near(2.75, -1.6, 13.55))), (2.75, dict(L=HAIR, brow=.10, head=A(-3, -7, -14))), (3.15, dict(L=no, head=no, brow=0, look=no, torso=no, lid=0)),
        (3.45, dict(torso=A(5, 0, 0), head=A(12, 0, 0), lid=.78, brow=-.10, look=A(10, 0, 0))), (3.95, dict(torso=A(5.5, 0, 0), head=A(13, 0, 0), lid=.86, brow=-.10)), (4.1, dict(torso=A(-3, 0, 0), head=A(-5, 0, 6), lid=0, brow=.14, look=A(0, 0, 8))), (4.5, dict(R=A(.1, -.5, .9), head=A(-3, 0, 10), brow=.12, torso=A(-2, 0, 4), hug=.5, cone=0)), (4.65, dict(cone=.26, wink=0)), (4.8, dict(cone=-.05, wink=1, R=A(.1, -.7, .6))), (5.1, dict(wink=1)), (5.25, dict(wink=0, R=A(.1, -.5, .9), brow=.12, head=A(-3, 0, 10), torso=A(-2, 0, 4))), (6., {})]),
     'talk': dict(loop=True, hands=[(0, 'L', 'Point'), (0, 'R', None)], keys=chat(0, 3.) + pump(3., 1) + [(0, {}), (.35, dict(L=A(-.9, -.4, 1.5), head=A(-4, 0, 5), torso=A(-2, 0, 3))), (.55, dict(L=A(-.9, -.9, .6))), (.95, dict(L=A(-.9, -.4, 1.7), head=A(4, 0, 2))), (1.15, dict(L=A(-.9, -.9, .7), brow=.08)), (1.55, dict(L=A(-1.2, -.4, 1.9), head=A(-4, 0, -4), R=A(.2, -.2, .3))), (1.75, dict(L=A(-1.2, -1.0, .8), torso=A(2, 0, -2), R=A(0, -.6, -.2), brow=.12)), (2.3, dict(head=A(3, 0, -5), L=A(-.4, -.3, .5))), (3., {})]),
     'point': dict(loop=False, events={'you': .42}, hands=[(0, 'R', 'Point')], keys=[(0, {}), (.20, dict(R=A(1.5, 1.6, -.5), torso=A(-5, 0, -9), head=A(-5, 0, -4), brow=.14, cone=-.1)), (.40, dict(R=A(.9, -1.5, -.5), torso=A(7, 0, 9), head=A(-3, 0, 4), cone=.34, look=no, hug=.6)), (.50, dict(R=A(.9, -1.25, -.35), cone=.30)), (.85, dict(R=A(.9, -1.4, -.5), torso=A(6, 0, 8), head=A(-3, 0, 4), cone=.24, brow=.14)), (1.2, {})]),
     'flip': dict(loop=False, events={'new_sheet_visible': .18}, hands=[(0, 'L', None)], keys=[(0, {}), (.18, dict(L=near(4.1, -3.7, 6.6), torso=A(3, 0, 5), head=A(8, 0, 12), sheet=0)), (.55, dict(L=near(4.75, -2.35, 9.0), sheet=.72)), (.75, dict(sheet=1, torso=A(-2, 0, 3), head=A(-2, 0, 8), brow=.12)), (.999, dict(sheet=1)), (1., dict(sheet=1))]),
     'tape_throw': dict(loop=False, events={'show_tape': .26, 'release': .5}, hands=[(0, 'R', None), (.08, 'R', 'Fist'), (.62, 'R', 'Point'), (1.0, 'R', None)], keys=[(0, {}), (.22, dict(R=POCKET, torso=A(4, 0, 8), head=A(8, 0, -4), tape=0)), (.26, dict(tape=.25)), (.40, dict(R=A(1.4, 2.0, .4), torso=A(-6, 0, -10), head=A(-4, 0, 0), tape=1, brow=.14)), (.50, dict(R=A(1.0, -1.4, .2), torso=A(7, 0, 9), cone=.30, tape=1)), (.505, dict(tape=0)), (.68, dict(R=A(1.2, -1.7, -1.6), torso=A(9, 0, 11), cone=.22)), (1.1, {})]),
     'keynote': dict(loop=False, tiers='Big Talk 6', events={'full_volume': 1.2, 'over': 5.4}, hands=[(0, 'R', None), (0, 'L', None)], keys=[(0, {}), (.35, dict(torso=A(4, 0, 0), needle=-96, cone=-.03, grow=-.3)), (1.1, dict(torso=A(-11, 0, 0), grow=1.6, cone=-.12, head=A(-8, 0, 0), lid=.55, brow=-.05, needle=-60, R=A(-.3, .5, -.8), L=A(.3, .5, -.8)))] +
        [(round(1.2 + .07 * i, 3), dict(cone=(.13 if i % 2 else -.10) * (1 + .25 * sin(i * 1.7)), torso=A(5 + 1.3 * sin(i * 2.1), 1.2 * sin(i * 1.3), 1.5 * sin(i * .9)), needle=min(100, -60 + 34 * i) + (3.5 * sin(i * 2.6) if i > 4 else 0), hug=.8 + .3 * sin(i * 1.9))) for i in range(60)] + [(1.3, dict(lid=0, brow=.2, grow=.5, R=A(-.4, -1.0, .6), L=A(.4, -1.0, .6), head=A(4, 0, 0))), (5.3, dict(lid=0, brow=.2, grow=.4, R=A(-.4, -1.0, .6), L=A(.4, -1.0, .6), head=A(4, 0, 0))), (5.6, dict(lid=.4, torso=A(3, 0, 0), needle=40, hug=0)), (6., {})]),
     'on_air': dict(loop=False, hold='lit', tiers='Audiobook 6', events={'sign_on': .55}, hands=[(0, 'R', 'Point'), (1.35, 'R', None)], keys=[(0, {}), (.35, dict(R=EAR, head=A(4, 6, 10), lid=.35, torso=A(2, 0, 4))), (.55, dict(lit=0)), (.56, dict(lit=1)), (.64, dict(lit=1)), (.65, dict(lit=0)), (.74, dict(lit=0)), (.75, dict(lit=1, lid=0, brow=.14, cone=0)), (.85, dict(cone=.3)), (.97, dict(cone=-.05)), (1.1, dict(cone=.26, R=EAR, head=A(0, 6, 10), torso=A(2, 0, 4))), (1.25, dict(cone=0)), (1.6, dict(lit=1))]),
     'knocked_out': dict(loop=False, hold=True, hands=[(0, 'R', None), (.9, 'R', 'Fist')], keys=[(0, {}), (.18, dict(torso=A(-5, 0, 0), brow=.2, lid=0, cone=.3, R=A(.3, .4, .5))), (.42, dict(cone=-.1)), (.75, dict(cone=.32, torso=A(2, 0, 0), lid=.25, needle=40)), (1.15, dict(cone=-.08)), (1.7, dict(cone=.33, torso=A(8, 2, 0), head=A(8, 3, 3), lid=.5, brow=0, R=near(-6.0, -3.2, 7.0), L=near(5.7, -3.2, 5.6))), (2.35, dict(cone=-.05)), (3.2, dict(cone=.30, torso=A(18, 4, 0), head=A(22, 5, 7), lid=.85, R=down['R'], L=down['L'])), (3.5, dict(torso=A(16, 4, 0), head=A(26, 6, 8))), (4., down)]),
     'revive': dict(loop=False, events={'it': .30}, hands=[(0, 'R', 'Fist'), (.3, 'R', None)], keys=[(0, down), (.14, {**down, 'torso': A(20, 4, 0), 'hop': -.0, 'cone': -.1}), (.30, dict(torso=A(-9, 0, 0), head=A(-14, 0, 0), lid=0, brow=.25, cone=.36, hop=1.0, R=A(-.1, .1, .9), L=A(-.2, .2, 1.7), tie=A(30, 0, 0), look=no, hug=-.3, needle=20)), (.42, dict(hop=1.25)), (.62, dict(hop=0, torso=A(7, 0, 0), head=A(6, 0, 0), cone=.1, tie=A(-8, 0, 0))), (.80, dict(torso=A(-3, 0, 0), head=A(-3, 0, 0), brow=.15, hug=.2)), (1.2, {})])}
def merged(keys):
    "keys with the same time become one, in order"
    d = {}
    for t, k in keys: d.setdefault(round(t, 4), {}).update(k)
    return sorted(d.items())
def channels(name):
    keys = merged(table()[name]['keys']); out = {}
    for ch, v0 in BASE.items():
        k = [(t, d[ch]) for t, d in keys if ch in d]
        if not k: continue
        if k[0][0] > keys[0][0]: k = [(keys[0][0], v0)] + k
        if ch not in keys[-1][1]: k.append((keys[-1][0], v0))
        out[ch] = k
    return out
def at_time(k, t, f=lambda v: v):
    if t <= k[0][0]: return f(k[0][1])
    if t >= k[-1][0]: return f(k[-1][1])
    for (a, x), (b, y) in zip(k, k[1:]):
        if a <= t <= b:
            q = (t - a) / (b - a); q = q * q * (3 - 2 * q); x, y = f(x), f(y); return x + (y - x) * q if not isinstance(x, (tuple, V)) else V(x).lerp(V(y), q)
def hand_shape(name, side, t):
    s = None
    for q, h, shape in table()[name].get('hands', []):
        if h == side and t >= q - 1e-4: s = shape
    return s
STAY = ('idle', 'talk', 'flip', 'knocked_out', 'revive')          # moves in which both hands hold the jacket open
KEEP_L = ('A2_', 'A3_')                              # these left hands never let go: one winds the pencil, one holds the jacket
def arms(name, t, C, o):
    for pre, sides in SETS_.items():
        for n, shapes in sides.items():
            S, E, H, pole = POSE[pre + n]; ch = C.get(n); s = 1 if n == 'L' else -1; moving = ch is not None and not (pre in KEEP_L and n == 'L') and not (pre == 'A3_' and name in STAY); far = pre == 'B6_'
            if moving:
                def place(v):
                    if v[0] == 'at': return (H + V((-s * .4, -.3, -.6)) if name not in ('knocked_out', 'revive') else H + V((s * .2, -.6, -6.2))) if far else v[1] + (V((s * 1.2, -.4, .2)) if pre == 'B3_' and abs(v[1].x) > 2 else V((0, -.1, 0)))
                    return H + V(v) * (.8 if far else 1)
                T_ = at_time(ch, t, place)
            elif pre == 'A2_' and n == 'L' and name in ('idle', 'talk'): a = tau * t * 1.0; T_ = H + V((.10 * sin(a), .06 * cos(a), .14 * cos(a)))
            else: T_ = None
            shape = hand_shape(name, n, t) if moving else None
            if T_ is not None:
                E2 = ik(S, T_, UP, LOW, pole); w0, w1 = (H - E).normalized(), (V(T_) - E2).normalized(); q1 = (E - S).rotation_difference(E2 - S); q2 = w0.rotation_difference(w1); o[pre + 'UpArm_' + n] = (None, q1, None); o[pre + 'Forearm_' + n] = (None, q1.inverted() @ q2, None)
            if any(h == n for _, h, _ in table()[name].get('hands', [])) and len(shapes) > 1 and not (pre in KEEP_L and n == 'L') and not (pre == 'A3_' and name in STAY):
                want = shape if shape and shape.lower() in shapes else shapes[0].capitalize()
                for h in shapes: h = h.capitalize(); o[pre + 'Hand_%s_%s' % (n, h)] = (None, None, V((1, 1, 1)) * (1 if h == want else .001))
def pose(name, t):
    C = channels(name); S = {ch: (at_time(C[ch], t) if ch in C and ch not in 'RL' else v) for ch, v in BASE.items()}; o = {}; use = lambda *n: any(q in C for q in n); one = V((1, 1, 1))
    if use('torso', 'grow'):
        k = S['grow']; o['MV_Torso'] = (None, rot(*S['torso']), None)
        if 'grow' in C:                              # his chest fills up. Only from Deep breath on, so it's on parts of its own
            for n in ('MV_Chest', 'MV_Jacket', 'B3_Jacket', 'A3_Jacket', 'B6_Jacket'): o[n] = (None, None, V((1 + .022 * k, 1 + .05 * k, 1 + .008 * k)))
    for pre in ('MV_', 'B6_'):
        big = pre == 'B6_'; k = .5 if big else 1
        if use('head'): o[pre + 'Head'] = (None, rot(*(V(S['head']) * (.35 if big else 1))), None)
        if use('cone'): o[pre + 'Cone'] = (REST[pre + 'Cone'] + V((0, -S['cone'] * (2.6 if big else 1), 0)), None, one * (1 + .10 * S['cone']) if big else None)
        if use('lid', 'wink'): o[pre + 'Lid_L'] = (None, rot(76 * S['lid']), None); o[pre + 'Lid_R'] = (None, rot(76 * max(S['lid'], S['wink'])), None)
        if use('brow'):
            for n in 'LR': o[pre + 'Brow_' + n] = (REST[pre + 'Brow_' + n] + V((0, 0, S['brow'] * 1.3)), None, None)
        if use('look'):
            for n in 'LR': o[pre + 'Eye_' + n] = (None, rot(*S['look']), None)
    if use('tie'): o['MV_Tie'] = (None, rot(*S['tie']), None)
    arms(name, t, C, o)
    if use('hop'):
        for n in ('MV_Legs', 'B3_Sign'): o[n] = (REST[n] + V((0, 0, S['hop'])) if n == 'MV_Legs' else REST[n], None, None)
        del o['B3_Sign']
    if use('needle'): o['B6_Needle'] = (None, rot(0, S['needle']), None)
    if use('pedal'): o['B1_Pedal'] = (None, rot(17 * S['pedal']), None); o['B1_Bellows'] = (None, None, V((1 + .10 * S['pedal'], 1 + .10 * S['pedal'], 1 - .50 * S['pedal'])))
    if use('hug'):
        for i, a in enumerate((-38, -142, 38, 142)): ax = V((-sin(radians(a)), cos(radians(a)), 0)); w = sin(t * tau / 1.5 + i * 1.6) if name in ('idle', 'talk') else sin(t * 9 + i) * .4; o['B4_Hug_%d' % (i + 1)] = (None, Quaternion(ax, radians(9 * S['hug'] + 5 * w * min(1, max(0, 4 * min(t, table()[name]['keys'][-1][0] - t) if name != 'knocked_out' else 0)))), None)
    if use('lit'): o['A6_SignLit'] = (None, None, one * max(.001, S['lit']))
    if use('tape'):
        for pre in ('MV_', 'B3_', 'A3_', 'B6_'): o[pre + 'Tape'] = (None, None, one * max(.001, S['tape']))
    if use('sheet'): q = S['sheet']; o['MV_Sheet_Out'] = (None, rot(-205 * q), one * (1 if q < .995 else .001))
    if name in ('idle', 'talk'):                     # the reels never stop. The right one is a bit too fast
        o['A1_Reel_L'] = (None, rot(0, 120 * t), None); o['A1_Reel_R'] = (None, rot(0, 200 * t), None); o['A2_Pencil'] = (None, Quaternion(PD, radians(-120 * t)), None)
    return o
def apply(m, name, t, tier=None):
    "set a move on copies of the parts: m is a dict name -> object"
    for n, (l, q, s) in pose(name, t).items():
        if n == 'MV_Sheet_Out': continue
        if n in m:
            if l is not None: m[n].location = m[n].location + (l - REST[n])
            if q is not None: m[n].rotation_mode = 'QUATERNION'; m[n].rotation_quaternion = q
            if s is not None: m[n].scale = s
def export():
    out = {}
    for name, m in table().items():
        T = merged(m['keys'])[-1][0]; ts = sorted({round(i / FPS, 3) for i in range(int(T * FPS) + 1)} | ({round(k[0], 3) for k in m['keys']} if name != 'keynote' else set()) | {round(q, 3) for q, _, _ in m.get('hands', [])}); parts = {}
        for t in ts:
            for n, (l, q, s) in pose(name, t).items():
                p = parts.setdefault(n, {})
                if l is not None: p.setdefault('position', []).append([t] + [round(x, 4) for x in l])
                if q is not None: p.setdefault('rotation_wxyz', []).append([t] + [round(x, 5) for x in q])
                if s is not None: p.setdefault('scale', []).append([t] + [round(x, 4) for x in s])
        for p in parts.values():
            for c, k in list(p.items()):
                if all(r[1:] == k[0][1:] for r in k): p[c] = k[:1]
                else: p[c] = [r for i, r in enumerate(k) if i in (0, len(k) - 1) or r[1:] != k[i - 1][1:] or r[1:] != k[i + 1][1:]]       # a value that waits needs only its two ends
        e = {k: v for k, v in m.items() if k not in ('keys', 'hands')}; turn = parts.pop('MV_Sheet_Out', None); out[name] = {**e, 'seconds': T, 'parts': parts, **({'sheet_out': turn} if turn else {})}
    return out
