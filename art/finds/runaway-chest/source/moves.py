"""How the runaway chest moves. Every function takes a time in frames, starting at 0, and gives a pose for the rig: {bone: dict(r=degrees, t=metres, s=size)}.
Everything happens on the spot, except that it slides 1.7 m forward when it falls (SLIDE)."""
from chest import *
import importlib.util
_s = importlib.util.spec_from_file_location('wildlife_kit', os.path.join(ART, 'wildlife', 'source', 'kit.py')); wk = importlib.util.module_from_spec(_s); _s.loader.exec_module(wk)
Rig = wk.Rig
class Bare(Rig):
    """The rig's sums without anything in Blender."""
    def __init__(s, bones): s.bones = {b: (V(h), p) for b, (h, p) in bones.items()}
R = Bare(BONES)
SIDES = ((1, 'L'), (-1, 'R'))
def lerp(a, b, t): return a + (b - a) * t


def face(q, body=0, lid=6, big=0, look=(0, 0), drop=0, tongue=0, curl=0, wag=0):
    """lid in degrees. big: eyes 0 normal, 1 wide open. look: sideways, up. drop: how far the sunglasses have slid down, 0 to 1. The eyes keep looking ahead and pop straight up, whatever the lid does."""
    q['lid'] = dict(r=(-lid, 0, 0)); a = lid - body; w = rx(max(-20, min(60, a))); up = w @ V((0, -.03, .13)) * big
    for s, n in SIDES: q['eye.' + n] = dict(r=(a - look[1], 0, look[0]), s=(1 + .16 * big, 1 + .10 * big, 1 + .28 * big), t=up)
    f = max(0, min(1, big * 1.7 - .15)); q['brows'] = dict(t=w @ V((0, .02, .19)) * big, r=(rx(a * f * .8) @ ry(180 * f)).to_quaternion(), s=1 + .08 * big)      # turned over, the angry brows become worried ones
    q['shades'] = dict(t=(0, -.10 * drop, -.31 * drop), r=(-6 * drop, 0, 0)); t = tongue
    q['tongue1'] = dict(t=(0, 0, .14 * min(1, 3 * (1 - t))), s=(.25 + .75 * t, t, .6 + .4 * t) if t > .05 else .001, r=(curl, 0, wag * .5)); q['tongue2'] = dict(r=(70 * (1 - t) + curl, 0, wag)); return q


SOLES = ((.10, -.12), (-.27, -.12), (-.415, -.075), (.15, -.06), (-.40, -.02), (-.10, .02))
def stand(pitch, h=0):
    """Height of the ankle when a foot tilted by `pitch` just touches the ground. Plus h."""
    a = radians(pitch); return h - min(y * sin(a) + z * cos(a) for y, z in SOLES)
def limb(q, n, at, pitch=0, knee=(0, -1, 0), yaw=0, roll=0, size=1, about=0):
    """One leg by where its ankle goes. about: how far the whole chest is turned."""
    w = rz(about); R.leg(q, 'thigh.' + n, 'shin.' + n, 'foot.' + n, w @ V(at), (pitch, roll, yaw + about), w @ V(knee))
    b = q.get('body', {}).get('s', (1, 1, 1)); q['thigh.' + n] = dict(q['thigh.' + n], s=tuple(max(.001, size) / x for x in b)); return q      # the box may be squashed, the legs may not
def above(q):
    """Lifts feet that ended up under the ground, for example halfway between two poses."""
    D, _ = R.solve(q)
    for s, n in SIDES:
        hip, knee, ank = (R.bones[b + n][0] for b in ('thigh.', 'shin.', 'foot.')); z = min((D['foot.' + n] @ (ank + V((x, y, h)))).z for y, h in SOLES for x in (-.09, .09))
        if z < 0 and D['thigh.' + n].to_scale().z > .3:
            A, C = D['thigh.' + n] @ hip, D['foot.' + n] @ ank; k = D['shin.' + n] @ knee - (A + C) / 2; keep = q['thigh.' + n].get('s', 1); R.leg(q, 'thigh.' + n, 'shin.' + n, 'foot.' + n, C - Z * z, tuple(degrees(a) for a in D['foot.' + n].to_quaternion().to_euler('XYZ')), k); q['thigh.' + n] = dict(q['thigh.' + n], s=keep)
    return q


# ---------------------------------------------------------------- running
RUN = 16; STANCE = .29; REACH = (-.50, .62); STRIDE = (REACH[1] - REACH[0]) / STANCE      # metres in one loop, at size 1
SWING = [(-.71, -.50, None, -14), (-.60, -.18, None, 0), (-.50, .06, None, 2), (-.42, .62, None, 38), (-.30, .84, .66, 98), (-.18, .46, .74, 84), (-.05, -.22, .64, 28), (.08, -.70, .52, -4), (.19, -.68, .27, -24), (.29, -.50, None, -14)]
def foot(f):
    """Place and tilt of one ankle. f from 0 to 1, it lands at 0."""
    f %= 1
    if f <= STANCE: u = f / STANCE; p = K(u, (0, -14), (.18, 0), (.55, 2), (1, 38)); return lerp(*REACH, u), stand(p), p
    k = [(t + .71, y, stand(p) if z is None else z, p) for t, y, z, p in SWING]; k = [(t - (1 - STANCE) + (1 - STANCE) * 0, *v) for t, *v in k]      # times now run from the push to the landing
    pts = [(STANCE + i * (1 - STANCE) / 6, *v[1:]) for i, v in enumerate(k[3:])]; x = (f - STANCE) / (1 - STANCE) * 6; i = min(int(x), 5); u = x - i; P = [np.array(p[1:]) for p in pts]; before, after = P[0] - np.array((.18, -.10, -14)), P[-1] + np.array((.10, 0, 8)); g = lambda j: before if j < 0 else after if j > 6 else P[j]; a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2)
    v = .5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3); return tuple(v)
def run(t, lean=12, up=0, lid=37, pace=1):
    p = t * pace / RUN; a = tau * p; q = {}; bob = -cos(2 * a - tau * .29); q['body'] = dict(t=(0, 0, 1.0 + .06 * bob + up), r=(lean + 2.5 * sin(2 * a), 4.5 * sin(a - .4), 5 * cos(a - .4)), s=(1 - .02 * bob, 1 - .02 * bob, 1 + .04 * bob))
    face(q, lean, lid + 15 * sin(2 * a - 1.2), .85 + .15 * sin(2 * a), (7 * sin(a), 2), .92 + .10 * sin(2 * a - .6), .62, -34 + 24 * sin(2 * a - 2.0), 14 * sin(a + .6))
    for s, n in SIDES: y, z, r = foot(p + (0 if s > 0 else .5)); limb(q, n, (s * (LX - .05), y, z), r, (s * .10, -1, .15), -s * 7)
    return q


# ---------------------------------------------------------------- sitting: read from the normal chest, so it can't look different
_sit = {}
def sit(t):
    """The normal chest's own clip, 24 pictures a second there, 30 here."""
    if not _sit:
        with bpy.data.libraries.load(os.path.join(ART, 'weapons-and-items', 'items.blend')) as (a, b): b.objects = ['LootBox_Rig']; b.actions = ['Loot_Idle']
        o = b.objects[0]; act = b.actions[0]; sc = bpy.data.scenes.new('sit'); sc.collection.objects.link(o); o.parent = None; o.matrix_world = Matrix.Identity(4); o.animation_data.use_nla = False; o.animation_data.action = act; o.animation_data.action_slot = act.slots[0]
        for i in range(61):
            f = 1 + (i % 60) * .8; sc.frame_set(int(f), subframe=f % 1); o_ = o.evaluated_get(sc.view_layers[0].depsgraph); D = {b: o_.pose.bones[b].matrix @ o_.pose.bones[b].bone.matrix_local.inverted() for b in BONES if b in o_.pose.bones}; q = {'brows': {}}
            for b in D:
                h, p = R.bones[b]; p = p if p in D else None; m = Matrix.Translation(-h) @ (D[p].inverted() if p else Matrix()) @ D[b] @ Matrix.Translation(h); l, r, s = m.decompose(); q[b] = dict(t=l, r=r, s=s)
            q['tongue1'] = dict(s=.001); q['tongue2'] = {}
            for s, n in SIDES: q['thigh.' + n] = dict(s=.001)
            _sit[i] = q
        arm = o.data; bpy.data.objects.remove(o); bpy.data.armatures.remove(arm); bpy.data.actions.remove(act); bpy.data.scenes.remove(sc)
    return _sit[round(t) % 60]


# ---------------------------------------------------------------- it notices you: 20 frames
def notice(t):
    if t <= 0: return sit(0)
    q = {}; z = K(t, (6.5, 0), (10.5, 1.32), (14, .84), (16.5, 1.02), (19, 1.0)); sq = K(t, (4.6, 0), (6.8, -.24), (9, .20), (12, .05), (14, -.16), (16.5, .05), (19, 0)); drop = K(t, (.5, 0), (2.4, .55), (3.2, .5), (5.2, 1.0)); big = K(t, (1.5, 0), (4.2, 1.12), (19, .9)); lid = K(t, (0, 5), (3, 2), (6.8, 2), (9.5, 58), (13, 24), (16, 46), (19, 30)); tg = K(t, (8, 0), (11, .8), (19, .62))
    q['body'] = dict(t=(0, 0, z), r=(K(t, (0, 0), (3, -5), (6.8, 4), (10, -10), (14, 5), (19, 12)), 0, 0), s=(1 - sq * .5, 1 - sq * .5, 1 + sq)); face(q, q['body']['r'][0], lid, big, (0, 0), drop, tg, -30, 0); k = K(t, (6.6, .001), (10.2, 1))
    for s, n in SIDES: y = K(t, (9, .05), (13, -.10)); r = K(t, (8, 40), (13, 0)); limb(q, n, (s * (LX + .04), y, max(stand(r), z + .08 - 1.13)), r, (s * .25, -1, 0), -s * 14, size=k)
    if t < 3: q = R.blend(sit(0), q, K(t, (0, 0), (3, 1)))
    if t > 14: q = R.blend(q, run(0), K(t, (14, 0), (19, 1)))
    return above(q) if 8 < t < 19 else q


# ---------------------------------------------------------------- a sharp turn: 24 frames, from the run and back into it
SKID = 24
def brake(t, up=0):
    j = .012 * sin(t * 2.9); q = {}; q['body'] = dict(t=(0, .16, .84 + j + up), r=(-23 + 60 * j, 0, 40 * j), s=(1.03, 1.03, .95)); face(q, -23, 9 + 300 * abs(j), 1.15, (0, -4), 1.05)
    for s, n in SIDES: r = -30 - 6 * (s < 0); limb(q, n, (s * (LX + .07), -.68 + .16 * (s < 0), stand(r) + j), r, (s * .3, -1, .2), -s * 16)
    return q
def skid(t):
    return above(_skid(t)) if 0 < t < SKID else run(0)
def _skid(t):
    b = brake(t); go = run((t - SKID) * 2, 26 * K(t, (14, 1), (SKID, 12 / 26)), K(t, (12, -.10), (SKID, 0)))
    return R.blend(run(t * .8), b, K(t, (0, 0), (4, 1))) if t < 11 else R.blend(b, go, K(t, (11, 0), (15, 1)))


# ---------------------------------------------------------------- caught: 49 frames, then the loop while you choose
TRIP, BURST, SLIDE = 48, 13, 1.7
GLASSES = ((1.12, -SLIDE - 1.30, .155), (62, 0, 38))
def glasses(q, at, turn):
    """They have come off and lie or fly somewhere of their own."""
    R.pin(q, 'shades', at, turn); return q
def lying(t, k=1):
    """Flat on its face, mouth open, feet to the back. t runs from 0 to SPILLED. k: how much it still moves."""
    a = tau * t / SPILLED; q = {}; Y0 = -SLIDE; br = k * sin(2 * a); q['body'] = dict(t=(0, Y0, .475 + .012 * br), r=(82, 0, 0), s=(1 + .012 * br, 1 + .02 * br, 1 + .012 * br)); face(q, 82, 104 + 4 * br, .62, (13 * k * sin(2 * a), 8 + 13 * k * cos(2 * a)), 0, 1)
    q['tongue1'] = dict(r=(-62, 0, 4)); q['tongue2'] = dict(r=(-56 + 2 * br, 0, -10 + 3 * k * sin(a))); tw = k * max(0, sin(a)) ** 2 * sin(6 * a)
    glasses(q, *GLASSES)
    limb(q, 'R', (-(LX + .16), Y0 + 1.05, .135), 166, (-.6, 0, -1), 24); limb(q, 'L', (LX + .20, Y0 + .60 + .02 * tw, .74), 186 + 13 * tw, (.35, 0, -1), 8, 9 * tw); return q
SPILLED = 72
OFF = 9; _off = []
def off_at():
    """Where the glasses are when they come off, just before the face hits the ground."""
    if not _off: _off.append(R.solve(trip(OFF))[0]['shades'] @ R.bones['shades'][0])
    return _off[0]
def trip(t):
    if t <= 0: return run(0)
    q = {}; Y0 = -SLIDE * K(t, (0, 0), (12, .80), (20, 1), soft=False) if t < 12 else -SLIDE * K(t, (12, .80), (22, 1)); th = K(t, (0, 12), (4, 30), (12, 90), (16, 76), (21, 85), (25, 82)); z = K(t, (0, .95), (4, 1.12), (12, .50), (16.5, .78), (21, .45), (24, .52), (27, .475)); im = K(t, (11, 0), (12.6, 1), (15.5, -.45), (19, .3), (23, 0)); q['body'] = dict(t=(0, Y0, z), r=(th, 6 * shake(t / 30, 12 / 30, 4, 6), 0), s=(1 + .12 * im, 1 - .20 * im, 1 + .08 * im))
    lid = K(t, (0, 40), (4, 66), (12, 0), (BURST, 0), (16, 138), (23, 128), (28, 96), (32, 110), (36, 104)); face(q, th, lid, K(t, (0, .9), (3, 1.3), (12, 1.2), (20, 1.0), (32, .62)), (22 * shake(t / 30, BURST / 30, 2.2, 1.7), K(t, (0, 2), (4, -14), (14, -6), (30, 18))), 1.0, K(t, (0, .62), (10, .3), (12, 0), (BURST + 1, 0), (18, 1.05), (22, 1)), K(t, (0, -30), (12, -20), (22, 0)), 0)
    if t > OFF: p, a = throw(t, off_at(), GLASSES[0], OFF, 33, 1.0, (GLASSES[1][0] - 720, 0, 38), GLASSES[1], .12); glasses(q, p, a)
    if t > BURST: q['tongue1'] = dict(q['tongue1'], r=(K(t, (BURST, -30), (17, -100), (22, -50), (27, -62)), 0, 4)); q['tongue2'] = dict(r=(K(t, (BURST, 40), (17, -40), (21, -80), (24, -66), (27, -56)), 0, -10))
    for s, n in SIDES:
        kn = (s * .3, -cos(radians(th)), -sin(radians(th))); y = K(t, (0, .1), (4, .72 if s > 0 else .30), (12, .92), (17, .62), (24, 1.05)); h = K(t, (0, .4), (4, .30 if s > 0 else .62), (12, 1.34), (17, 1.42), (24, .135 if s < 0 else .5)); r = K(t, (0, 30), (4, 70), (12, 150), (17, 195), (24, 166)); limb(q, n, (s * (LX + K(t, (0, 0), (12, .05), (24, .16))), Y0 + y, h), r, kn, s * K(t, (4, 0), (24, -24)))
    if t < 4: q = R.blend(run(t * .9), q, K(t, (0, 0), (4, 1)))
    if t > 24: q = R.blend(q, lying(0), K(t, (24, 0), (38, 1)))
    return above(q) if t < 38 else q


# ---------------------------------------------------------------- too slow: it turns to you, dives into the sand and waves. 103 frames
DIG = 102
def dig(t):
    if t <= 0: return run(0)
    turn_ = K(t, (4, 0), (13, 180)); q = {}; pulse = sin(tau * (t - 31) / 6) if 31 < t < 62 else 0
    th = K(t, (0, 0), (18, 0), (22, -14), (31, 180), (62, 180)); z = K(t, (0, .95), (8, 1.14), (13, .86), (15, .98), (19, .98), (22, .66), (26.5, 1.75), (31, 1.36)) if t < 31 else K(t, (31, 1.36), (62, -.22), soft=False) + .05 * pulse; sq = K(t, (11, 0), (13, -.12), (15, .04), (17, 0), (22, -.20), (25, .15), (30, 0), (31.5, -.16), (34, 0))
    q['body'] = dict(t=(0, 0, z), r=(th, 0, turn_ + 7 * pulse), s=(1 - sq * .5, 1 - sq * .5, 1 + sq)); lid = K(t, (0, 40), (5, 10), (16, 8), (18, 22), (20, 6), (25, 50), (30, 4)) if t < 31 else 16 + 16 * pulse; face(q, th if t < 24 else 0, lid, K(t, (0, .9), (14, 1.2), (24, .5)), (0, K(t, (0, 0), (14, 6), (30, 0))), K(t, (0, .9), (13, 1.05)), 0)
    w = rz(turn_)
    for s, n in SIDES:
        if t < 24: r = K(t, (5, -20), (8, 24), (13, 0), (21, 0), (24, 40)); p = (s * (LX + .05), K(t, (0, -.3), (8, .05), (13, -.05), (21, -.05), (24, .1)), max(stand(r), z + .08 - 1.13)); kn = (s * .3, -1, 0); limb(q, n, p, r, kn, -s * 16, about=turn_)
        else:
            c = tau * (t - 24) / 9 + (0 if s > 0 else pi); up = K(t, (24, 0), (31, 1)); a = radians(th); wild = K(t, (58, 1), (64, 0)); y, h = .10 + .34 * wild * sin(c), .84 + .17 * wild * cos(c) + .28 * (1 - wild); at = (s * (LX + .02), h * sin(a) + y * -cos(a), z + .06 - h * cos(a)); r = th + 26 * wild * sin(c) + 90 * (1 - wild); kn = (s * .25, -cos(a), -sin(a) * 1.0); size = 1
            if s < 0: size = K(t, (58, 1), (65, .001))      # the sock goes first
            else:
                m = K(t, (65, 0), (68, 1), (83, 1), (86, 0)); v = m * sin(tau * (t - 65) / 7.2); size = K(t, (91, 1), (92.5, 1.06), (97, .001)); at = (at[0] + .34 * v, at[1], at[2] - .10 * abs(v) - K(t, (91, 0), (97, .5))); limb(q, n, at, r - K(t, (86, 0), (89, 34), (91, 34), (92.5, 0)), kn, 0, 52 * v, size, turn_); continue
            limb(q, n, at, r, kn, 0, 0, size, turn_)
    if t < 5: q = R.blend(R.blend(run(t * .8), brake(t), K(t, (0, 0), (3, 1))), q, K(t, (3, 0), (5, 1)))
    if t >= 97:
        for b in ('thigh.L', 'thigh.R'): q[b] = dict(q[b], s=.001)
    return q


CLIPS = [('Chest_Sit', 60, sit, True, 'Exactly like the normal chest'), ('Chest_Notice', 19, notice, False, 'Glasses down, eyes wide, up it jumps and the legs pop out'), ('Chest_Run', RUN, run, True, 'Screams and flees'), ('Chest_Skid', SKID, skid, False, 'Heels in the sand, then full speed on the spot'),
         ('Chest_Trip', TRIP, trip, False, 'Falls on its face and bursts open'), ('Chest_Spilled', SPILLED, lying, True, 'Lies there, dizzy, while you choose'), ('Chest_Dig', DIG, dig, False, 'Turns to you, dives into the sand and waves goodbye with one foot')]


# ---------------------------------------------------------------- the things that fall out. Same clock as Chest_Trip
def throw(t, a, b, t0, t1, high, turns, rest, bounce=.28):
    """Flies from a to b in an arc, bounces once and lies still. Gives place and turn in degrees."""
    a, b = V(a), V(b); m = t0 + (t1 - t0) * .74
    if t < m: u = max(0, (t - t0) / (m - t0)); p = a.lerp(b, u * .84); p.z = lerp(a.z, b.z, u) + 4 * high * u * (1 - u); w = u * .8
    else: u = min(1, (t - m) / (t1 - m)); p = a.lerp(b, .84 + .16 * u); p.z = b.z + 4 * high * bounce * .4 * u * (1 - u); w = .8 + .2 * u
    e = 1 - (1 - w) ** 1.6; return p, tuple(lerp(x, y, e) for x, y in zip(turns, rest))
SPOTS = {'Sock': ((-1.35, -4.0, .02), (0, 0, 55), 21, .9, 1.35), 'Toothbrush': ((1.05, -4.55, .02), (0, 0, -52), 22, 1.1, 1.45), 'Sunscreen': ((1.75, -3.25, .118), (90, 0, 28), 20, .8, 1.25), 'EscapePlan': ((-.1, -4.15, .0), (0, 0, 9), 32, 1.3, 1.6), 'Shorts': ((-1.95, -2.75, .01), (0, 0, -24), 27, 1.5, 1.35)}
def fall(t):
    rng = random.Random(12); out = {}; a = (0, -SLIDE - .62, .42)
    for i in range(COINS):
        w = -1.15 + 2.3 * i / (COINS - 1) + rng.uniform(-.09, .09); far = rng.uniform(1.3, 3.2); b = (a[0] + sin(w) * far, a[1] - cos(w) * far * .95, .026); t0 = BURST + rng.uniform(0, 3); t1 = t0 + 11 + far * 4 + rng.uniform(0, 3); hi = rng.uniform(.45, 1.25); spin = (rng.choice((-1, 1)) * 720 + 360, rng.uniform(-300, 300), 0); lean = (0, 0, rng.uniform(0, 360)); p, r = throw(t, a, b, t0, t1, hi, spin, lean); out['Coin_%02d' % (i + 1)] = dict(t=p, r=r, s=.001 if t <= t0 else min(1.25, .3 + (t - t0) * .4))
    for i, (n, (b, rest, d, hi, k)) in enumerate(SPOTS.items()):
        t0 = BURST + .6 * i; tn = tuple(x + y for x, y in zip(rest, ((-360, 0, 300), (360, 0, 500), (-360, 120, 0), (0, 0, -200), (360, 0, 160))[i])); p, r = throw(t, a, b, t0, t0 + d, hi, tn, rest, .12)
        if n in ('EscapePlan', 'Shorts'): f = max(0, 1 - max(0, t - t0) / d); r = (r[0] + 26 * f * sin(t * .55), r[1] + 22 * f * cos(t * .5), r[2]); p.x += .22 * f * sin(t * .4)
        out[n] = dict(t=p, r=r, s=.001 if t <= t0 else min(k, .3 + (t - t0) * .3))
    return out


# ---------------------------------------------------------------- the sand. Same clock as Chest_Dig
def dust(t):
    k = K(t, (30, 0), (36, .55), (60, 1), (91, 1), (93, 1.05), (102, 1.1)); h = K(t, (30, 0), (36, .6), (60, 1), (90, 1), (92, 1.22), (94, .9), (101, .06)); j = .03 * sin(t * 2.1) if 31 < t < 62 else 0; out = {'Heap': dict(s=(max(.001, k), max(.001, k), max(.001, h + j)) if 30 < t < 101.5 else .001)}; rng = random.Random(4)
    for i in range(CLODS):
        a = rng.uniform(0, tau); far = rng.uniform(1.5, 2.6); first = 31 + i * 1.35; n = int((t - first) // 13); u = (t - first) % 13 / 13; live = 0 <= n < 2 and first + 13 * n < 59 or (92 <= t < 101 and i < 5)
        if t >= 92: u = (t - 92) / 9; far = .9 + .1 * i
        a += 2.4 * n; hi = rng.uniform(1.0, 1.9) * (1 if t < 92 else .6); out['Clod_%d' % (i + 1)] = dict(t=(cos(a) * lerp(.5, far, u), sin(a) * lerp(.5, far, u), .05 + 4 * hi * u * (1 - u)), r=(400 * u, 200 * u, 0), s=max(.001, min(1, u * 8) * (1 - max(0, u - .8) * 5)) if live else .001)
    return out
