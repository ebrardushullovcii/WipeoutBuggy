"""Where every part goes, and how it moves. The same rules the game needs."""
from swan import *
PIVOT = dict(Neck_1=N1, Neck_2=N2, Neck_3=N3, Beak=JAW, Crown=CROWN, Tail=TAIL, Pedals=CRANK, Sign=SIGN, Rope=ROPE)
UNDER = dict(Neck_2='Neck_1', Neck_3='Neck_2', Beak='Neck_3', Crown='Neck_3', Lid_L='Neck_3', Lid_R='Neck_3', WingTip_L='Wing_L', WingTip_R='Wing_R')      # what sits on what
T, RT = Matrix.Translation, Matrix.Rotation; FLIP = Matrix.Diagonal((-1, 1, 1, 1))
WHEEL = {'FL': (-1, -1), 'FR': (1, -1), 'RL': (-1, 1), 'RR': (1, 1)}       # L is at -X, exactly like the buggy's files. Wings and lids too


def moved(name, data): q = bpy.data.objects.new(name, data); bpy.context.scene.collection.objects.link(q); return q
def flipped(me, name): g = me.copy(); g.name = name; g.transform(FLIP); g.flip_normals(); return g


def place(A, R):
    """Copies the parts to their places. Returns name -> object."""
    O = {k: A[k] for k in ('Body', 'Cockpit', 'Neck_1', 'Neck_2', 'Neck_3', 'Beak', 'Tail')}; O.update({k: R[k] for k in ('Crown', 'Pedals', 'Sign', 'Rope')})
    for k, p in PIVOT.items(): O[k].data.transform(T(-p))
    for src, piv in (('Lid', EYE), ('Wing', V()), ('WingTip', WRIST)): o = A[src]; o.data.transform(T(-piv)); o.name = o.data.name = src + '_R'; O[src + '_R'] = o; O[src + '_L'] = moved(src + '_L', flipped(o.data, src + '_L'))
    for k in ('Wheel', 'Caliper'):
        right = R[k].data; right.name = k + '_right'; left = right.copy(); left.name = k + '_left'; left.transform(RT(pi, 4, 'Z'))
        for n, (sx, _) in WHEEL.items(): O[k + '_' + n] = moved(k + '_' + n, right if sx > 0 else left)
        bpy.data.objects.remove(R[k])
    for k, o in O.items(): o.name = k
    pose(O); return O


def pose(O, lift=(0, 0, 0, 0), steer=0, spin=0, neck=((0, 0), (0, 0), (0, 0)), roll=0, beak=0, lids=(0, 0), crown=(0, 0), pedals=0, tail=(0, 0), out=(0, 0), flat=(0, 0), flap=(0, 0), bend=(0, 0), sign=0, rope=0):
    """lift: how far each wheel moved up from normal ride height, in metres, in the order FL FR RL RR. Angles in degrees. Pairs are (-X side, +X side).
    neck: (turn about Z, nod about X) of each joint, positive turns the face to +X and lifts it. roll tilts the head. beak opens. lids: 0 insulted, 55 shut, -25 shocked.
    Wings: out swings them away from the body like a door, 0 to 90. flat then lays them down, 0 to 90. flap lifts them, bend lifts the tip on top of that. tail is (wag, lift). sign and rope swing sideways, sign backwards with a pair."""
    M = {'Body': Matrix(), 'Cockpit': Matrix()}
    for n, l in zip(('FL', 'FR', 'RL', 'RR'), lift):
        sx, sy = WHEEL[n]; W = T(V((sx * WX, sy * AY, WR + l))) @ RT(radians(steer if sy < 0 else 0), 4, 'Z'); M['Caliper_' + n] = W; M['Wheel_' + n] = W @ RT(radians(spin), 4, 'X')
    j = lambda k, up, r: (M[up] @ T(PIVOT[k] - PIVOT[up]) if up else T(PIVOT[k])) @ r; tn = lambda q: RT(radians(q[0]), 4, 'Z') @ RT(radians(-q[1]), 4, 'X')
    M['Neck_1'] = j('Neck_1', None, tn(neck[0])); M['Neck_2'] = j('Neck_2', 'Neck_1', tn(neck[1])); M['Neck_3'] = j('Neck_3', 'Neck_2', tn(neck[2]) @ RT(radians(roll), 4, 'Y'))
    M['Beak'] = j('Beak', 'Neck_3', RT(radians(beak), 4, 'X')); M['Crown'] = j('Crown', 'Neck_3', RT(radians(crown[0]), 4, 'Y') @ RT(radians(crown[1]), 4, 'X')); M['Tail'] = j('Tail', None, RT(radians(tail[0]), 4, 'Z') @ RT(radians(tail[1]), 4, 'X')); M['Pedals'] = j('Pedals', None, RT(radians(pedals), 4, 'X'))
    s2, r2 = (sign if isinstance(sign, tuple) else (sign, 0)); M['Sign'] = j('Sign', None, RT(radians(s2), 4, 'Y') @ RT(radians(r2), 4, 'X')); M['Rope'] = j('Rope', None, RT(radians(rope), 4, 'Z'))
    for i, (k, s) in enumerate((('L', -1), ('R', 1))):
        g = FLIP if s < 0 else Matrix(); c, f, u, h = frame(1); up = 1 if (h.cross(f)).dot(u) > 0 else -1; M['Lid_' + k] = M['Neck_3'] @ T(-N3) @ g @ T(c) @ Matrix.Rotation(radians(-lids[i] * up), 4, h) @ g
        M['Wing_' + k] = g @ T(SHOULDER) @ RT(radians(90 - max(out[i], 3.5)), 4, 'Z') @ RT(radians(-flap[i] - REST_UP * (1 - out[i] / 90)), 4, 'Y') @ RT(radians(90 - flat[i]), 4, 'X') @ g
        M['WingTip_' + k] = M['Wing_' + k] @ g @ T(WRIST) @ RT(radians(REST_TIP * (1 - out[i] / 90)), 4, 'Z') @ RT(radians(-bend[i]), 4, 'Y') @ g
    if not O: return M
    for n, o in O.items(): o.matrix_parent_inverse = Matrix(); up = UNDER.get(n); o.matrix_basis = M[up].inverted() @ M[n] if o.parent and up else M[n]
    bpy.context.view_layer.update(); return M


REST_UP, REST_TIP = 3, 24           # folded: the arm rises a little towards the back, and the long feathers stand up


def ease(x): x = max(0., min(1., x)); return x * x * (3 - 2 * x)


def takeoff(t):
    """The Ugly Takeoff, three seconds, t from 0 to 1: what pose() gets. The car itself is lifted by the game."""
    o = ease(t / .13) * (1 - ease((t - .90) / .10)); f = ease((t - .07) / .11) * (1 - ease((t - .82) / .11)); beat = ease((t - .16) / .06) * (1 - ease((t - .74) / .08)); a = tau * 5 * (t - .16); wob = beat * sin(a * .5)
    return dict(out=(90 * o,) * 2, flat=(90 * f,) * 2, flap=tuple(beat * (6 + 27 * sin(a + s)) for s in (0, .35)), bend=tuple(beat * 18 * sin(a - 1.1 + s) for s in (0, .35)), neck=((wob * 7, -7 * beat + 4 * beat * sin(a)), (wob * -5, 13 * beat), (wob * -8, 6 * beat)), roll=wob * 9,
                beak=24 * o, lids=(-22 * o,) * 2, crown=(wob * 16, -8 * beat * abs(sin(a))), pedals=-360 * 14 * t, tail=(wob * 14, 16 * beat), sign=(wob * 13, 10 * beat), rope=wob * 18, spin=-360 * 2 * t)


WINGS = [(0, 0, 0, 0), (12, 0, 0, 0), (25, 0, 0, 0), (45, 0, 0, 0), (70, 10, 0, 0), (90, 45, 0, 0), (90, 90, 0, 0), (90, 90, 34, 24), (90, 90, 34, -24), (90, 90, -22, 24), (90, 90, -22, -24), (90, 20, 0, 0)]          # out, flat, flap, bend: the poses the wings go through


RANGE = dict(neck=(((-16, -9), (-16, -8), (-28, -14)), ((16, 9), (16, 13), (28, 14))), roll=16, beak=26, lids=(-25, 58), crown=16, tail=(18, 16), sign=13, sign_back=30, rope=22)      # how far the game may go. test.py tries the corners
