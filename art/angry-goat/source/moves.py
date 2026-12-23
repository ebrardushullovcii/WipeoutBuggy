"""How the goat moves. 30 frames per second. Every pose is a table of matrices in model space, one for each bone."""

STRIDE = 7.5                          # metres per loop of the run: 14 m/s
BITE = 1.6                            # his jaw never closes further than the towel lets it


def leg(D, name, foot, tilt=0., spin=0.):
    """Bends one leg so that its ankle ends at foot. tilt tips the hoof: positive is toes down."""
    h, k, a = LEGS[name]; base = 'body' if name[0] == 'h' else 'chest'; A = D[base] @ h; l1, l2 = (k - h).length, (a - k).length; d = V(foot) - A
    L = max(abs(l1 - l2) + .02, d.length); long_ = max(1., L / ((l1 + l2) * .995)); l1, l2 = l1 * long_, l2 * long_      # a cartoon leg gives a little when it has to
    u = d.normalized(); x = (l1 * l1 - l2 * l2 + L * L) / (2 * L); y = sqrt(max(0, l1 * l1 - x * x)); p = D[base].to_3x3() @ KNEE_WAY[name.split('_')[0]]; p = p - u * p.dot(u)
    p = p.normalized() if p.length > .02 else V((0, 0, 1)); K = A + u * x + p * y; F = A + u * L
    def carry(j, e, J_, E_):
        f, t = (e - j), (E_ - J_); k_ = t.length / f.length
        return Matrix.Translation(J_) @ f.normalized().rotation_difference(t.normalized()).to_matrix().to_4x4() @ scl(1, 1, k_) @ Matrix.Translation(-j)
    D[name + '_1'], D[name + '_2'] = carry(h, k, A, K), carry(k, a, K, F)
    D[name + '_3'] = Matrix.Translation(F) @ rot('Z', spin) @ rot('X', tilt) @ Matrix.Translation(-a)


ANGRY = dict(brows=(-.040, 7), lids=-13, ears=(8, -12))
CALM = dict(brows=(.060, -24), lids=-14, ears=(0, 6))
WILD = dict(brows=(-.050, 14), lids=-32, ears=(-26, -20))
SHOCK = dict(brows=(.10, -18), lids=-40, ears=(30, 10))


def pose(at=(0, 0, 0), pitch=0., roll=0., yaw=0., bend=0., side=0., head=(0, 0, 0), feet=None, hoofs=(0, 0, 0, 0), jaw=0., jaw_x=0., face=ANGRY, look=(0, 0), beard=(0, 0), tail=(0, 0), flap=((0, 0), (0, 0), (0, 0)), fat=0., breath=0., legs_in_body=False):
    """One pose. pitch and head[0] tip him nose down. feet are offsets from where the ankles stand, in the order front R, front L, hind R, hind L."""
    B_ = Matrix.Translation(V(at)) @ about(BODY, rot('Z', yaw) @ rot('X', pitch) @ rot('Y', roll)); D = {'root': I4}
    k = 1 + fat; body = B_ @ about(BODY, scl(1 / sqrt(k), 1, k) if fat else I4); D['body'] = body
    C = body @ about(CHEST, rot('X', bend) @ rot('Z', side)); D['chest'] = C @ about(CHEST, scl(1 + breath, 1 + breath * .5, 1 + breath)) if breath else C
    H = C @ about(NECK, rot('Z', head[1]) @ rot('X', head[0]) @ rot('Y', head[2])); D['head'] = H
    D['jaw'] = H @ Matrix.Translation(X * jaw_x) @ about(JAW, rot('X', max(BITE, jaw))); D['beard'] = D['jaw'] @ about(BEARD, rot('Y', beard[0]) @ rot('X', beard[1]))
    D['lids'] = H @ about((0, EYES[1].y, EYES[1].z), rot('X', face['lids']))
    for s, q in SIDE.items():
        up, turn_ = face['brows'] if not isinstance(face['brows'][0], tuple) else face['brows'][(s + 1) // 2]
        D['brow_' + q] = H @ Matrix.Translation(V((0, -.10 * max(0, -up), up))) @ about(BROW[s], rot('Y', -s * turn_)); D['eye_' + q] = H @ about(EYES[s], rot('Z', look[0]) @ rot('X', -look[1]))
        D['ear_' + q] = H @ about(EAR[s], rot('Y', s * face['ears'][0]) @ rot('Z', s * face['ears'][1]))
    D['tail'] = body @ about(TAIL, rot('Y', tail[0]) @ rot('X', tail[1]))
    T_ = H; way, tip = head[1] + side * .8, pitch + bend + head[0]       # the wind keeps the towel behind him when he turns or lowers his head
    for i in range(3):                # flap: (sideways, down) for each part of the towel, in degrees
        p = towel_at(FLAP[i])[0]; T_ = T_ @ about(p, rot('Z', flap[i][0] - (way * (.95 if way > 0 else .45) if i == 0 else 0)) @ rot('X', -flap[i][1] - (tip * .72 if i == 0 else 0))); D['towel_%d' % (i + 1)] = T_
    for i, n in enumerate(('front_R', 'front_L', 'hind_R', 'hind_L')):
        f = LEGS[n][2] + V((feet or [(0, 0, 0)] * 4)[i]); t = hoofs[i]
        leg(D, n, body @ f if legs_in_body else f, t + (pitch if legs_in_body else 0))
    D['thread'] = Matrix.Translation(Z * .5) @ scl(HIDDEN, HIDDEN, HIDDEN) @ Matrix.Translation(-SPIT)
    return D


def carried_by(M, D):
    """The whole goat somewhere else."""
    return {n: (m if n == 'root' else M @ m) for n, m in D.items()}


def mix(P_, Q, t):
    """Between two poses. Every bone turns about its own joint, the short way. Legs are mixed where they stand, everything else on its parent."""
    if t <= 0: return P_
    if t >= 1: return Q
    out = {}
    for n in P_:                      # parents come before their children
        up = PARENT[n] if n in PARENT and not n[-1].isdigit() or n.startswith('towel') else None; J = Matrix.Translation(JOINT[n])
        a, c = (P_[n], Q[n]) if not up else (P_[up].inverted() @ P_[n], Q[up].inverted() @ Q[n])
        la, qa, sa = (a @ J).decompose(); lc, qc, sc = (c @ J).decompose(); m = Matrix.LocRotScale(la.lerp(lc, t), qa.slerp(qc, t), sa.lerp(sc, t)) @ J.inverted(); out[n] = out[up] @ m if up else m
    return out


def breeze(f, N, strong=1., turns=1, droop=16):
    """The towel in the wind: a wave that runs from his mouth to the fringe."""
    a = tau * turns * (f - 1) / N
    return tuple((strong * k * sin(a - 1.15 * i) + c, d + strong * 4 * sin(a - 1.15 * i + .8)) for i, (k, c, d) in enumerate(((9, 4, droop), (19, -2, -droop * .55), (27, -3, -droop * .35))))


def wag(f, N, turns=1, k=1.): a = tau * turns * (f - 1) / N; return (7 * k * sin(a), 4 * k * sin(a + 1))


# ------------------------------------------------------------------ the clips
def run(f, N=16):
    """A gallop with big jumps. Hind feet push off on frames 1 to 3, front feet land on 9 to 11. While a hoof is on the ground it moves back as fast as the game moves him forward."""
    v = STRIDE / N; t = (f - 1) % N
    feet, turns = [], []
    for down, mid, hind in ((8.9, 1.25, 0), (7.9, 1.25, 0), (15.9, 1.25, 1), (15.0, 1.25, 1)):      # when each hoof comes down, and how long before it is right under him
        q = (t - down) % N; stay = 2.5
        if q <= stay: y, z, r = -v * mid + v * q, 0, 0
        else:
            u = (q - stay) / (N - stay); y = v * (stay - mid) + (-v * stay) * smoothstep(.06, .84, u) + (.20 if hind else .10) * sin(pi * min(1, u * 2.4)) * (u < .417) - .20 * sin(pi * max(0, (u - .60) / .40))
            z = (.34 if hind else .44) * sin(pi * u) ** .85 + .10 * sin(pi * min(1, u * 1.6)); r = 62 * sin(pi * min(1, u * 1.35)) * (u < .74) - 20 * sin(pi * max(0, (u - .7) / .3))
        feet.append((0, y + (-.04 if hind else 0), z)); turns.append(r)
    a = tau * t / N                   # one big jump and one small one
    z = keys(t, [(0, -.07), (1, -.02), (5.5, .40), (9.2, .05), (10.6, -.09), (13.2, .12), (16, -.07)])
    pitch = keys(t, [(0, -4), (2.6, -17), (6, -3), (9.5, 13), (12, 7), (16, -4)]); bend = keys(t, [(0, 11), (3.5, -9), (7, -7), (11, 4), (14, 12), (16, 11)])
    fl = lambda i, k: k * sin(2 * a - 1.2 * i)
    return pose((0, 0, z), pitch, 0, 0, bend, 0, (-pitch * .72 - bend * .6 + 9 + 4 * sin(a - .5), 2 * sin(a), 0), feet, turns, 3 + 5 * max(0, sin(a + 2.4)), 0, ANGRY | {'ears': (-20 * sin(a - .9), 20 + 10 * sin(a))}, (0, 0),
                (6 + 12 * sin(a - .6), -16 - 14 * sin(a - .8)), (6 * sin(2 * a), 14 + 20 * sin(a - .9)), ((fl(0, 6) - 11, 2 + 6 * sin(a + .4)), (fl(1, 11) - 18, -4 * sin(a - .4)), (fl(2, 18) - 11, -8 * sin(a - 1.4)))      # it flies out sideways, so that you can read it from the car behind him
               , .03 * sin(a + .6))


def butt(f):
    """Head down in the big jump, hits on frame 6, lands on all fours, head up. Frame 1 is frame 1 of the run, and so is frame 16."""
    t = f - 1; R0 = run(1)
    hit = pose((0, -.42, .30), 9, 0, 0, 15, 0, (47, 0, 0), [(.02, .46, .26), (-.02, .50, .32), (.05, .50, .24), (-.05, .40, .32)], (70, 74, 56, 50), 1.6, 0, WILD | {'ears': (-10, 46)}, (0, 24), (0, 42), (0, -28), ((6, 4), (-4, 8), (6, 6)), -.05)
    boing = pose((0, -.16, .22), -13, 0, 0, -8, 0, (-24, 0, 7), [(.03, -.24, .20), (-.03, -.20, .26), (.04, .10, .12), (-.04, .14, .10)], (-24, -20, 10, 10), 22, 0, WILD | {'ears': (34, -14)}, (0, 0), (0, -34), (0, 30), ((8, -4), (16, -8), (24, 0)), .06)
    land = pose((0, .02, -.16), 6, 0, 0, 5, 0, (6, 0, -9), [(.05, 0, 0), (-.05, .04, 0), (.05, 0, 0), (-.05, -.04, 0)], (0,) * 4, 4, 0, ANGRY | {'ears': (-24, 10)}, (0, 0), (10, 10), (0, -10), ((12, 10), (-20, -8), (-24, -6)), -.10)
    if t <= 3: return mix(R0, mix(run(1 + t), hit, .62), smoothstep(0, 3, t))
    if t <= 5: return mix(mix(run(4), hit, .62), hit, (t - 3) / 2)
    if t <= 8: return mix(hit, boing, smoothstep(5, 8, t))
    if t <= 11: return mix(boing, land, smoothstep(8, 11, t))
    return mix(land, R0, smoothstep(11, 15, t))


def hold(f, N=48):
    """He sits on the springboard and chews. A nice day."""
    a = tau * (f - 1) / N; c = tau * 4 * (f - 1) / N; blink = max(0, 1 - abs(((f - 1) - 30) / 2.2))
    look_ = 7 * sin(a)
    return pose((0, -.02, -.15 + .008 * sin(2 * a)), -33, 1.5 * sin(a), 0, 9, 0, (24 + 1.5 * sin(c), look_ + 6, 3 * sin(a)), [(.0, -.16, .0), (-.0, -.16, .0), (-.10, -.52, .02), (.10, -.52, .02)], (0, 0, -34, -34), 4 + 6 * max(0, sin(c)), .035 * cos(c),
                CALM | {'lids': -14 + 88 * blink, 'ears': (4 + 5 * sin(2 * a), 6 * sin(a))}, (look_ * .5, 6), (6 * sin(c), 3 * cos(c)), (12 * sin(2 * a), -10), breeze(f, N, .45, 1, 26), .0, .012 * sin(2 * a))


def fly_pose(a):
    feet = [(s * .03, (-.30 if i < 2 else .22) + .34 * cos(2 * a + o), .20 + .20 * sin(2 * a + o)) for i, (s, o) in enumerate(((-1, 0), (1, pi), (-1, pi * .5), (1, pi * 1.5)))]
    return pose((0, 0, 0), 0, 0, 0, -8, 0, (-14 + 5 * sin(2 * a), 7 * sin(a), 0), feet, [-18 + 34 * sin(2 * a + o) for o in (0, pi, pi * .5, pi * 1.5)], 24 + 5 * sin(2 * a), 0, SHOCK, (0, 0), (0, -26 + 10 * sin(2 * a)), (14 * sin(2 * a), 24),
                ((8 * sin(2 * a) - 16, 10), (12 * sin(2 * a - 1.1) - 6, 14), (20 * sin(2 * a - 2.2), 16)), .02, 0, True)


def fly(f, N=24):
    """Head over heels, all four legs rowing. He turns round the middle of his belly, the game moves him."""
    p = ((f - 1) % N) / N
    return carried_by(about(BODY, rot('X', 360 * p)), fly_pose(tau * p))


def land(f):
    """Four feet at once on frame 4, a squash, and he shakes the sand out of his ears. Frame 16 is frame 1 of Goat_Mad."""
    t = f - 1; S0 = fly_pose(0)
    stiff = pose((0, 0, .10), 0, 0, 0, 0, 0, (-6, 0, 0), [(-.05, -.06, .06), (.05, -.06, .06), (-.05, .06, .06), (.05, .06, .06)], (0,) * 4, 12, 0, SHOCK, (0, 0), (0, -30), (0, 26), ((2, -24), (0, -14), (0, -8)))
    wide = [(-.14, -.10, 0), (.14, -.10, 0), (-.14, .10, 0), (.14, .10, 0)]
    flat = pose((0, 0, -.36), 0, 0, 0, 6, 0, (20, 0, 0), wide, (0,) * 4, 3, 0, WILD | {'lids': 60}, (0, 0), (0, 30), (0, -34), ((4, 8), (0, -4), (0, -6)), -.20)
    if t <= 3: return mix(S0, stiff, smoothstep(0, 3, t))
    if t <= 5: return mix(stiff, flat, (t - 3) / 2)
    q = smoothstep(6, 8, t) * (1 - smoothstep(12, 15, t)); w = sin((t - 6) * 1.95) * q; b = keys(t, [(5, -.36), (8, .07), (10, -.04), (12, 0)])
    up = pose((0, 0, b), 0, 3 * w, 0, 0, 4 * w, (8, 24 * w, 15 * w), [V(p) * (1 - smoothstep(7, 13, t)) for p in wide], (0,) * 4, 4 + 8 * q, 0, ANGRY | {'lids': -13 + 78 * q, 'ears': (42 * w, -10)}, (0, 0), (34 * w, 0), (-24 * w, 10), ((-14 - 12 * w, 14 - 26 * abs(w)), (-6 - 16 * w, -8 - 8 * abs(w)), (-26 * w, -8)), keys(t, [(5, -.20), (8, .08), (10, -.03), (12, 0)]))
    return mix(mix(flat, up, smoothstep(5, 7, t)), mad(1), smoothstep(12, 15, t))


def mad(f, N=48):
    """Nobody there. He looks left, scrapes the ground twice, looks right and snorts."""
    t = (f - 1) % N; a = tau * t / N
    look_ = keys(t, [(0, 0), (5, 34), (11, 34), (16, 0), (30, 0), (35, -34), (41, -34), (47, 0), (48, 0)])
    dig = smoothstep(13, 17, t) * (1 - smoothstep(29, 33, t)); foot = (0, 0, 0); tilt = 0
    for t0 in (15, 22.5):             # one scrape: lift and reach out, then drag back over the ground
        u = (t - t0) / 7.5
        if 0 <= u < 1:
            if u < .45: k = u / .45; foot, tilt = (0, -.36 * smoothstep(0, 1, k), .30 * sin(pi * k) ** .8), 30 * sin(pi * k)
            else: k = (u - .45) / .55; foot, tilt = (0, -.36 + .58 * smoothstep(0, .62, k) - .22 * smoothstep(.66, 1, k), .11 * sin(pi * max(0, (k - .62) / .38))), 26 * smoothstep(.1, .62, k) * (1 - smoothstep(.7, 1, k))
    snort = max(0, 1 - abs(t - 26) / 3.) + max(0, 1 - abs(t - 5) / 2.5) * .4; blink = max(0, 1 - abs(t - 33) / 2.)
    return pose((.045 * dig, .05 * dig, -.02 - .015 * sin(2 * a) - .05 * dig), 5 * dig, -2 * dig, 0, 5 * dig, look_ * .14, (9 + 15 * dig - 9 * snort, look_, look_ * .10), [foot, (0, 0, 0), (0, 0, 0), (0, 0, 0)], (tilt, 0, 0, 0), 3 + 9 * snort, 0,
                dict(brows=(-.040 - .012 * dig, 7 + 6 * dig), lids=-13 + 80 * blink - 10 * snort, ears=(8 - 26 * dig + 8 * sin(2 * a), -12)), (look_ * .35, 0), (8 * sin(a), -22 * snort + 4 * sin(2 * a)), (9 * sin(3 * a), 8), breeze(f, N, .8, 2, 18), 0, .02 * sin(2 * a) + .035 * snort)


GOES = 154                            # he turns away from the camera, not quite all the way round
PACE = .16                            # metres per frame while he trots off


def leave(f):
    """One look at everybody, a thread for the road, and off. The clip moves him itself: 2.7 m, over his left shoulder, and he pops away on the last frames."""
    t = f - 1; look_ = keys(t, [(0, 0), (4, 36), (7, 36), (12, -36), (14, -36), (17, 0)]); spit = max(0, 1 - abs(t - 18) / 3.); turn_ = GOES * smoothstep(20, 28, t); go_ = max(0., t - 27)
    hop = .26 * sin(pi * max(0, min(1, (t - 20) / 8))); feet, turns = [], []
    for i in range(4):
        if t <= 28: s = (-1, 1)[i % 2]; feet.append((0, 0, 0)); turns.append(0)
        else:                         # diagonal pairs, four frames down and four up
            q = ((t - 28) / 8 + (.0 if i in (0, 3) else .5) + .25) % 1; w = smoothstep(28, 30, t)
            if q < .5: y, z, r = PACE * 8 * (q - .25), 0, 0
            else: u = (q - .5) * 2; y, z, r = PACE * 8 * (.25 - .5 * smoothstep(0, 1, u)), .26 * sin(pi * u), 40 * sin(pi * u)
            feet.append((0, y * w, z * w)); turns.append(r * w)
    trot = smoothstep(28, 31, t); b = tau * (t - 28) / 4
    kick = sin(pi * max(0, min(1, (t - 20) / 8)))
    feet = [(x, y + (-.12 if i < 2 else .12) * kick, z + .13 * kick) for i, (x, y, z) in enumerate(feet)]
    D = pose((0, 0, hop + trot * .05 * cos(b)), -4 * spit - 6 * kick + 2 * trot * sin(b), 0, 0, 5 * spit, 0, (4 - 20 * trot + (22 if t > 17 else -16) * spit * (1 if t >= 18 else .6), look_, look_ * .1 - 10 * kick), feet, turns, 4 + 26 * max(0, 1 - abs(t - 18.5) / 2.5), 0,
             dict(brows=(-.040 + .09 * trot, 7 - 26 * trot), lids=-13 + 81 * trot, ears=(8 + 16 * trot * sin(b), -12)), (look_ * .35, 0), (12 * trot * sin(b), 10 * spit), (22 * trot * sin(b * .5), 26 * trot), tuple((p - (18, 6, 0)[i] * trot, q) for i, (p, q) in enumerate(breeze(f, 24, .9 - .4 * trot, 1, 18 - 8 * trot))))
    go_way = rot('Z', turn_) @ V((0, -1, 0)); k = keys(t, [(39, 1), (41, 1.16), (44, HIDDEN)]) if t > 39 else 1.
    D = carried_by(Matrix.Translation(go_way * PACE * go_) @ rot('Z', turn_) @ about((0, 0, 0), scl(k, k, k)), D)
    u = (t - 18) / 9                  # the thread flies out, bounces once and stays where it lies until he is gone
    if u >= 0:
        p = fall((t - 18) / 30, (.02, -1.62, 1.42), (-.5, -2.0, 1.6), .06, 13., .30); g = keys(t, [(17, .3), (20, 1), (39, 1), (43, HIDDEN)])
        D['thread'] = Matrix.Translation(p) @ rot('X', 220 * min(1, u)) @ rot('Z', 160 * min(1, u)) @ scl(g, g, g) @ Matrix.Translation(-SPIT)
    return D


CLIPS = (('Goat_Hold', 49, hold), ('Goat_Fly', 25, fly), ('Goat_Land', 16, land), ('Goat_Run', 17, run), ('Goat_Butt', 16, butt), ('Goat_Mad', 49, mad), ('Goat_Leave', 45, leave))


def animate(rig):
    def go_(fn):
        def key(f):
            old = {p.name: p.rotation_quaternion.copy() for p in rig.pose.bones} if f > 1 else {}
            move(rig, fn(f))
            for p in rig.pose.bones:      # no turn takes the long way between two frames
                if p.name in old: q = p.rotation_quaternion.copy(); q.make_compatible(old[p.name]); p.rotation_quaternion = q
        return key
    for name, frames, fn in CLIPS: clip(rig, name, frames, go_(fn), 1)
    rest(rig)
