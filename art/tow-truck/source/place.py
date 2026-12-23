"""Where every part goes, and how it moves. The same rules the game needs."""
from truck import *
PIVOT = dict(Slew=SLEW, Boom=BOOM, Winch=WINCH, Sheave=TIP, Hang_1=HANG[0], Hang_2=HANG[1], Hook=HANG[2], Shorts=SHORTS, Tongue=TONGUE, Tag=TAG)
UNDER = dict(Boom='Slew', Winch='Boom', Slack='Boom', Sheave='Boom', Hang_1='Boom', Hang_2='Hang_1', Hook='Hang_2', Shorts='Hook', Beacon_L='Slew', Beacon_R='Slew', RamTop='Slew', RamRod='Slew')     # what hangs on what
T, RT = Matrix.Translation, Matrix.Rotation
aim = lambda a, b: (V(a) - V(b)).to_track_quat('Z', 'Y').to_matrix().to_4x4()          # takes local -Z from a to b


def moved(name, data): q = bpy.data.objects.new(name, data); bpy.context.scene.collection.objects.link(q); return q


def flipped(me, name): g = me.copy(); g.name = name; g.transform(Matrix.Diagonal((-1, 1, 1, 1))); g.flip_normals(); return g


def turned(me, name): g = me.copy(); g.name = name; g.transform(RT(pi, 4, 'Z')); return g


def place(A, R, D):
    """Copies the parts to their places. Returns name -> object. FL and RL are at -X, exactly like the buggy's files."""
    O = {k: A[k] for k in ('Body', 'Cockpit', *PIVOT, 'Slack')}; O.update(D)
    for k, p in PIVOT.items(): A[k].data.transform(T(-p))
    A['Slack'].data.transform(slack_frame().inverted())
    for k, p in (('Ear', EAR), ('Beacon', V((BEACON.x, BEACON.y, BEACON.z)))):
        o = A[k]; o.data.transform(T(-p)); o.name = o.data.name = k + '_R'; O[k + '_R'] = o; O[k + '_L'] = moved(k + '_L', flipped(o.data, k + '_L'))
    for e in 'FR':
        O['Axle_' + e] = moved('Axle_' + e, R['Axle'].data if e == 'F' else turned(R['Axle'].data, 'Axle_R')); O['Shaft_' + e] = moved('Shaft_' + e, R['Shaft'].data); w = R['Wheel' + e].data; lw = turned(w, 'Wheel_%s_left' % e)
        for side in 'LR':
            n = e + side; O['Wheel_' + n] = moved('Wheel_' + n, w if side == 'R' else lw)
            for k in ('Spring', 'ShockTop', 'ShockRod', 'Link'): O[k + '_' + n] = moved(k + '_' + n, R[k].data)
    lc = turned(R['Caliper'].data, 'Caliper_left')
    for n in ('FL', 'FR', 'RL', 'RR'): O['Caliper_' + n] = moved('Caliper_' + n, R['Caliper'].data if n[1] == 'R' else lc)
    for k in ('RamTop', 'RamRod'): O[k] = moved(k, R[k].data)
    for k in R: bpy.data.objects.remove(R[k])
    for k, o in O.items(): o.name = k
    pose(O); return O


def pose(O, lift=(0, 0, 0, 0), steer=0, spin=0, slew=0, boom=0, winch=0, swing=(0, 0), curl=(0, 0), slack=(0, 1), ears=(0, 0), tongue=(0, 0), tag=0, beacon=0, shorts=0):
    """lift: how far each wheel moved up from normal ride height, in metres, in the order FL FR RL RR. Angles in degrees.
    slew turns the crane, boom raises it. swing is the angle of the hanging chain to (left, back), curl how much more each piece below adds.
    slack is (swing about its own line, sag: 1 normal, 0.5 tight, 1.5 loose). ears and tongue lift outwards and forwards."""
    lift = dict(zip(('FL', 'FR', 'RL', 'RR'), lift)); M = {'Body': Matrix(), 'Cockpit': Matrix(), 'Count_10': Matrix(), 'Count_1': Matrix()}

    def stretch(name, a, b, L0=None): M[name] = T(V(a)) @ aim(a, b) @ Matrix.Diagonal((1, 1, (V(a) - V(b)).length / L0 if L0 else 1, 1))
    for e in 'FR':
        s, wx, r_, _, _ = AXLE[e]; l, r = lift[e + 'L'], lift[e + 'R']; AX = T(V((0, s * AY, r_ + (l + r) / 2))) @ RT(math.atan2(l - r, 2 * wx), 4, 'Y'); M['Axle_' + e] = AX     # +turn about Y lifts the -X side
        ax = lambda p: AX @ V((p.x, s * (p.y - AY), p.z - r_))
        stretch('Shaft_' + e, (0, s * SHAFT_A.y, SHAFT_A.z), ax(SHAFT_B[e]), (SHAFT_A - SHAFT_B['F']).length)
        for side, xs in (('L', -1), ('R', 1)):
            n = e + side; W = T(V((xs * wx, s * AY, r_ + lift[n]))) @ RT(radians(steer if e == 'F' else 0), 4, 'Z'); M['Caliper_' + n] = W; M['Wheel_' + n] = W @ RT(radians(spin), 4, 'X')
            a = V((xs * SPX[0], s * (AY - SPY), SPT[e])); b = ax(V((xs * SPX[1], AY - SPY, SPB[e]))); stretch('Spring_' + n, a, b, coil_length()); stretch('ShockTop_' + n, a, b); M['ShockRod_' + n] = T(b) @ aim(a, b)
            stretch('Link_' + n, (xs * LINK_A.x, s * LINK_A.y, LINK_A.z), ax(V((xs * LINK_B[e].x, LINK_B[e].y, LINK_B[e].z))), (LINK_A - LINK_B['F']).length)
    local = lambda k, up, turn=Matrix(): T(PIVOT[k] - (PIVOT[up] if up else V())) @ turn
    M['Slew'] = local('Slew', None, RT(radians(slew), 4, 'Z')); M['Boom'] = M['Slew'] @ local('Boom', 'Slew', RT(radians(boom), 4, 'X'))
    a, b = RAM_A - SLEW, BOOM - SLEW + RT(radians(boom), 3, 'X') @ (RAM_B - BOOM); M['RamTop'] = M['Slew'] @ T(a) @ aim(a, b); M['RamRod'] = M['Slew'] @ T(b) @ aim(a, b)
    M['Winch'] = M['Boom'] @ local('Winch', 'Boom', RT(radians(winch), 4, 'X')); M['Sheave'] = M['Boom'] @ local('Sheave', 'Boom', RT(radians(winch * .8), 4, 'X'))
    M['Slack'] = M['Boom'] @ T(-BOOM) @ slack_frame() @ RT(radians(slack[0]), 4, 'Y') @ Matrix.Diagonal((1, 1, slack[1], 1))
    plumb = (M['Boom'].to_3x3().inverted() @ RT(radians(slew), 3, 'Z')).to_4x4(); tw = lambda k: RT(radians(k[0]), 4, 'Y') @ RT(radians(k[1]), 4, 'X')       # the chain hangs straight down, however the boom stands
    M['Hang_1'] = M['Boom'] @ local('Hang_1', 'Boom', plumb @ tw((-swing[0], swing[1]))); M['Hang_2'] = M['Hang_1'] @ local('Hang_2', 'Hang_1', tw((-curl[0], curl[1]))); M['Hook'] = M['Hang_2'] @ local('Hook', 'Hang_2', tw((-curl[0], curl[1]))); M['Shorts'] = M['Hook'] @ local('Shorts', 'Hook', RT(radians(shorts), 4, 'X') @ RT(radians(swing[0] + 2 * curl[0]), 4, 'Y'))
    for k, xs, e in (('L', -1, ears[0]), ('R', 1, ears[1])): M['Ear_' + k] = T(V((xs * EAR.x, EAR.y, EAR.z))) @ RT(radians(-xs * e), 4, 'Y'); M['Beacon_' + k] = M['Slew'] @ T(V((xs * BEACON.x, BEACON.y, BEACON.z)) - SLEW) @ RT(radians(beacon), 4, 'Z')
    M['Tongue'] = T(TONGUE) @ RT(radians(tongue[1]), 4, 'Y') @ RT(radians(-tongue[0]), 4, 'X'); M['Tag'] = T(TAG) @ RT(radians(tag), 4, 'Y')
    for n, o in O.items():
        if n not in M: continue
        o.matrix_parent_inverse = Matrix(); up = UNDER.get(n); o.matrix_basis = M[up].inverted() @ M[n] if o.parent and up else M[n]
    bpy.context.view_layer.update(); return M


def hammer(t):
    """The hammer throw, the truck's own trick: it spins on the spot with everyone on its chain, then lets go. t runs from 0 to 1, about 1.6 s.
    Returns the pose. The game turns the whole truck about Z: slowly the other way until .15, two and a half turns until .75, and catches it by 1. Let go at .75."""
    e = lambda q: next(v0 + (v1 - v0) * (lambda s: s * s * (3 - 2 * s))((t - t0) / (t1 - t0)) for (t0, v0), (t1, v1) in zip(q, q[1:]) if t0 <= t <= t1); t = min(1, max(0, t))
    out = e(((0, 4), (.15, 0), (.35, 74), (.72, 80), (.80, 30), (.90, 10), (1, 4)))
    return dict(swing=(0, out), curl=(0, e(((0, 0), (.15, 0), (.35, 5), (.75, 4), (.83, -16), (.92, 6), (1, 0)))), boom=e(((0, 0), (.15, 3), (.35, -4), (.74, -4), (.82, 6), (.91, -2), (1, 0))), slack=(0, e(((0, 1), (.15, 1.2), (.35, .5), (.74, .5), (.82, 1.5), (1, 1)))),
                winch=e(((0, 0), (.35, 0), (.74, 0), (1, 720))), ears=(e(((0, 0), (.35, 62), (.75, 68), (1, 0))),) * 2, tongue=(e(((0, 0), (.35, 30), (.75, 34), (1, 0))), e(((0, 0), (.35, 38), (.75, 42), (1, 0)))), tag=e(((0, 0), (.35, 30), (.75, 34), (1, 0))), beacon=t * 1440, shorts=e(((0, 0), (.35, -20), (.75, -20), (1, 0))))
