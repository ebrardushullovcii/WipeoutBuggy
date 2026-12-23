# The tire roller's moves, 30 fps, on the crowd's 21 bones. The wheel is the bone `board`, the root never moves.
# Poses are made in the standing wheel (see roller.py) and then carried to where the wheel is. He looks to +X while he rolls towards -Y.
RX, RY, RZ = (lambda a: Matrix.Rotation(a, 4, 'X')), (lambda a: Matrix.Rotation(a, 4, 'Y')), (lambda a: Matrix.Rotation(a, 4, 'Z')); TURN = 35
def upright(phi, head=0, camber=0): return RZ(radians(head)) @ RY(radians(camber)) @ RX(phi) @ RZ(pi / 2)
def height(R):
    """how high the middle is when the wheel, turned like this, touches the ground"""
    z = (R.to_3x3() @ Y).z; s = sqrt(max(0, 1 - z * z)); return max(r * s + y * abs(z) for r, y in ((RAD, .345), (1.05, .388), (.985, HALF)))
def stand(R, x=0, y=0, up=0): return Matrix.Translation((x, y, height(R) + up)) @ R
def cap_(arm): upd(); return {p.name: (p.location.copy(), p.rotation_quaternion.copy(), p.scale.copy()) for p in arm.pose.bones}
def put_(arm, C):
    for p in arm.pose.bones: p.rotation_mode = 'QUATERNION'; p.location, p.rotation_quaternion, p.scale = C[p.name]
    upd()
def mix_(A, B, u):
    r = {}
    for n in A: (a, q, s), (b, w, t) = A[n], B[n]; w = -w if q.dot(w) < 0 else w; r[n] = (a.lerp(b, u), q.slerp(w, u), s.lerp(t, u))
    return r
def carry(arm, W, board=True):
    """moves him, and the wheel if asked, from the standing wheel to the wheel at W"""
    upd(); D = W @ Matrix.Translation(-HUB); set_world(arm, {p.name: D @ p.matrix for p in arm.pose.bones if p.name != 'root' and (board or p.name != 'board')})
def wheel_at(arm, W): b = arm.pose.bones['board']; set_world(arm, {'board': W @ Matrix.Translation(-HUB) @ b.bone.matrix_local})
def leg(arm, sd, ankle, pole=(0, -1, 0)):
    upd(); S = arm.pose.bones['thigh.' + sd].head.copy(); a, b = arm.data.bones['thigh.' + sd].length, arm.data.bones['calf.' + sd].length; d = V(ankle) - S; L = min(d.length, (a + b) * .998); w = d.normalized(); x = (a * a - b * b + L * L) / (2 * L); h = sqrt(max(0, a * a - x * x)); q = V(pole); q = (q - w * q.dot(w)).normalized(); E = S + w * x + q * h
    bone_to(arm, 'thigh.' + sd, E - S); bone_to(arm, 'calf.' + sd, S + w * L - E)
def turn_foot(arm, sd, r): world_turn(arm, 'foot.' + sd, E3(*r))
def inside(arm, g=(0, -1), hit=0., loose=0., t=0.):
    """Stretched out in the wheel, hands and feet against it, head sticking out at the side. g: where down is, seen from the wheel (left, up). hit: 0 to 1, thrown forward"""
    gx, gz = g; j = loose * sin(t * 2.4); k = loose * sin(t * 3.1 + 1)
    pose(arm, (20 + 16 * hit, 5 * gx + 3 * j, 0), (.035 * gx, .10, .205 + .030 * gz), (4, -2 * gx, 0), (16 + 14 * hit + 3 * gz, 7 * gx + 6 * j, 3 * gx), (-24 + 26 * hit - 8 * gz + 5 * k, 13 * gx + 8 * j, 6 * gx))
    for sd, s in (('R', -1), ('L', 1)):
        a = s * radians(47 - 4 * gx * s + 5 * loose * sin(t * 2 + s)); grab(arm, sd, HUB + V((sin(a) * .89, -.28, cos(a) * .89)), (s * .3, .9, -.4))
        a = s * radians(141 + 3 * gx * s); leg(arm, sd, HUB + V((sin(a) * .915, -.02, cos(a) * .915)), (s * .55, -1, .1)); turn_foot(arm, sd, (0, -s * 41, s * 24))
def draped(arm, a=0., hic=0.):
    """The wheel lies on the ground and he lies across it like on a swim ring, arms and legs over the edge. a: 0 to tau, once around"""
    c, s_ = cos(a), sin(a); pose(arm, (4 + 5 * hic, 1.5 * s_, 0), (0, -.17 - .045 * hic, .02), (4, 0, 0), (9 + 7 * hic, 2 * s_, 2 * s_), (4 + 9 * c - 8 * hic, 13 * s_, 9 * s_))
    for sd, s in (('R', -1), ('L', 1)):
        grab(arm, sd, HUB + V((s * .80, -.475 + .02 * sin(2 * a + s), .30 + .05 * s * c)), (s * .2, -.9, .2)); leg(arm, sd, HUB + V((s * (.40 + .02 * c), -.42 + .03 * sin(a + s), -.90)), (s * .25, -1, .1)); turn_foot(arm, sd, (22 + 12 * sin(2 * a + s * 1.3), 0, s * 20))
def down_in(R): d = R.to_3x3().transposed() @ V((0, 0, -1)); return d.x, d.z
def rolling(arm, W, **k): inside(arm, down_in(W @ RX(0)), **k); carry(arm, W)
# ---------------------------------------------------------------- the clips
def t_roll(arm, f):
    a = tau * (f - 1) / TURN; R = upright(a, 2.5 * sin(a), 2.2 * sin(a + 1)); lag = upright(a - .55); inside(arm, down_in(lag)); carry(arm, stand(R, 0, 0, .035 * abs(sin(a * 1.5)) ** 2 if 0 else .022 * (1 - cos(2 * a)) / 2))
def t_hit(arm, f):
    # the same turn, frame by frame, but shaken. Every 7 frames it is exactly the roll again
    a = tau * (f - 1) / TURN; w = sin(5 * a); R = upright(a, 2.5 * sin(a) + 7 * w, 2.2 * sin(a + 1) + 9 * w); b = abs(w); inside(arm, down_in(upright(a - .55)), .55 * b, b, 0); carry(arm, stand(R, .05 * w, 0, .022 * (1 - cos(2 * a)) / 2 + .10 * b))
FLAT = RY(-pi / 2) @ RZ(pi / 2)
def coin():
    """angles of the falling wheel for every frame: how flat it is, which way it leans, how far it has turned"""
    N = 72; al = []; 
    for t in range(N + 1): al.append(ease([(0, 0), (10, 9), (26, 40), (44, 72), (58, 84), (68, 89.6), (72, 90)], t))
    rate = [ease([(0, 1.0), (12, 5), (30, 11), (50, 18), (64, 26), (72, 0)], t) for t in range(N + 1)]; I = sum(r * (1 - sin(radians(a))) for r, a in zip(rate, al)); k = max(1, round(I / 360)); rate = [r * k * 360 / I for r in rate]; out = []; ps = ph = 0
    for a, r in zip(al, rate): ps += r; ph -= r * sin(radians(a)); out.append((a, ps, ph))
    return out
COIN = coin()
def smooth_angle(t):
    a, p, q = COIN[min(t, len(COIN) - 1)]; return RZ(radians(p)) @ RY(-radians(a)) @ RX(radians(q)) @ RZ(pi / 2)
def t_wobble(arm, f):
    t = f - 1; R = smooth_angle(t); u = smoothstep(34, 66, t); up = .10 * max(0, sin(pi * (t - 1) / 8)) if t < 9 else 0; q = smoothstep(4, 20, t) * (1 - smoothstep(60, 74, t)); W = stand(R, .28 * sin(pi * min(1, t / 72)) * cos(t * .16), .28 * sin(pi * min(1, t / 72)) * sin(t * .16) , up)
    if t > 72: W = stand(FLAT)
    inside(arm, down_in(R) if t > 6 else (0, -1), .35 * q, .8 * q, t * .5); A = cap_(arm); draped(arm, 0, .8 * max(0, sin(pi * (t - 66) / 9)) if 66 < t < 75 else 0); put_(arm, mix_(A, cap_(arm), u)); carry(arm, W)
def t_dizzy(arm, f):
    a = tau * (f - 1) / 60; hic = max(0, sin(pi * (f - 33) / 9)) if 33 < f < 42 else 0; tilt = Matrix.Rotation(radians(1.6), 4, V((cos(a), sin(a), 0))); draped(arm, a, hic); carry(arm, stand(tilt @ FLAT))
def on_feet(arm, x, y, yaw_, hop=0, **k):
    """a normal pose on the ground, turned and moved"""
    D = dict(STAND, body=(0, 0, 0)); D.update(k); b = D.pop('body'); pose(arm, body=b, **D); ground(arm, hop); M = Matrix.Translation((x, y, 0)) @ RZ(radians(yaw_)); set_world(arm, {p.name: M @ p.matrix for p in arm.pose.bones if p.name not in ('root', 'board')}); return cap_(arm)
def t_up(arm, f):
    # sits up, slides off behind it, heaves it up, looks at it, sighs and jumps in again
    t = f - 1; al = ease([(0, 90), (30, 90), (47, 14), (52, -4), (56, 2), (60, 0), (80, 0)], t); shake = sin(t * 1.9) * smoothstep(30, 34, t) * (1 - smoothstep(44, 48, t)); R = RY(-radians(al + 1.2 * shake)) @ RZ(pi / 2); kick = max(0, sin(pi * (t - 66) / 14)) if t > 66 else 0
    if t > 66: R = upright(0, 0, -7 * kick * cos((t - 66) * .7))
    W = stand(R, .0, 0, .06 * max(0, sin(pi * (t - 66) / 6)) if 66 < t < 72 else 0); u1, u2 = smoothstep(6, 20, t), smoothstep(60, 67, t)
    if t < 22:
        draped(arm, 0); carry(arm, W); A = cap_(arm)
        B1 = on_feet(arm, -1.62, 0, 90, body=(14, 0, 0), head=(6, 0, 0), chest=(8, 0, 0), ua=((-.55, -.45, -.70), (.55, -.45, -.70)), fa=((-.15, -.90, -.30), (.15, -.90, -.30)), th=((-.22, -.45, -.86), (.22, -.45, -.86)), ca=((-.05, .45, -.88), (.05, .45, -.88)))
        C = mix_(A, B1, u1); C['pelvis'] = (C['pelvis'][0] + ARM.data.bones['pelvis'].matrix_local.to_3x3().transposed() @ V((0, 0, .42 * sin(pi * u1))), C['pelvis'][1], C['pelvis'][2]); put_(arm, C); wheel_at(arm, W); return
    # behind the wheel: down for the edge, up with it, and then forward with a jump
    dn = ease([(20, .35), (29, 1), (36, .75), (48, 0), (54, 0), (59, .55), (62, 0), (80, 0)], t); x = ease([(20, -1.62), (30, -1.55), (48, -.98), (56, -1.02), (60, -.98), (80, -.98)], t); puffed = max(0, sin(pi * (t - 48) / 9)) if 48 < t < 57 else 0
    S1 = on_feet(arm, x, 0, 90, body=(10 + 44 * dn - 8 * puffed, 0, 0), chest=(6 + 10 * dn - 8 * puffed, 0, 0), head=(-30 * dn - 10 * puffed, 7 * shake, 24 * puffed), ua=((-.45, -.55, -.62), (.45, -.55, -.62)), fa=((-.25, -.92, -.10 - .5 * puffed), (.25, -.92, -.10 - .5 * puffed)), th=((-.24, -.12 - .62 * dn, -.96 + .3 * dn), (.24, -.12 - .62 * dn, -.96 + .3 * dn)), ca=((-.06, .14 + .55 * dn, -.98 + .2 * dn), (.06, .14 + .55 * dn, -.98 + .2 * dn)), foot=((0, 0, -14), (0, 0, 14)))
    wheel_at(arm, W); v = smoothstep(24, 30, t) * (1 - smoothstep(49, 53, t)); w2 = smoothstep(56, 59, t) * (1 - smoothstep(60, 63, t))
    if v > 0 or w2 > 0:
        # hands on the edge, sliding down its back while it stands up
        z = ease([(28, 1.17), (36, 1.06), (47, .22), (60, .10)], t); 
        for sd, s in (('R', -1), ('L', 1)):
            P = W @ V((s * .30, .28 if z > .9 else .44, z)); H0 = arm.pose.bones['hand.' + sd].head.copy(); grab(arm, sd, H0.lerp(P, max(v, w2)), (-.3, s * -.8, -.6))
        S1 = cap_(arm)
    if u2 > 0:
        inside(arm, (0, -1), .5 * kick, .6 * kick, t * .4); carry(arm, W); I_ = cap_(arm); C = mix_(S1, I_, u2); m = ARM.data.bones['pelvis'].matrix_local.to_3x3().transposed(); C['pelvis'] = (C['pelvis'][0] + m @ V((0, 0, .30 * sin(pi * u2))), C['pelvis'][1], C['pelvis'][2]); put_(arm, C); wheel_at(arm, W)
def t_crash(arm, f):
    # hits the tank on frame 5, flies back, and rolls at it again. The last frame is the first one, so he can go on like this
    t = (f - 1) % 60; y = -.075 * t if t < 4 else -.30 + 1.8 * (1 - (1 - (t - 4) / 24) ** 2) if t < 28 else 1.5 * (1 - ((t - 28) / 32) ** 2); z = .50 * max(0, sin(pi * (t - 4) / 15)) if 4 < t < 19 else .14 * sin(pi * (t - 19) / 8) if 19 <= t < 27 else 0; q = 0 if t < 3 else smoothstep(2, 5, t) * (1 - smoothstep(7, 34, t)); w = sin((t - 4) * .62) * q
    R = upright(-y / RAD, 9 * w, 12 * w); g = down_in(upright(-y / RAD)); inside(arm, (g[0] * (1 - q), -1 if 0 else g[1] * (1 - q) - .2 * q), q, .9 * q, t * .8); carry(arm, stand(R, 0, y, z))
SPOT_ = V((1.30, 0, 0)); TRIP = [(0, 0), (-.05, -1.5), (-.75, -2.75), (-2.05, -2.95), (-2.95, -2.05), (-2.75, -.75), (-1.75, -.10), (-.95, 0), (-.20, 0)]
def trip():
    p = catmull([V((*q, 0)) for q in TRIP], 24); s = [0]
    for a, b in zip(p, p[1:]): s.append(s[-1] + (b - a).length)
    return p, s
WAY, FAR = trip()
def along(u):
    s = u * FAR[-1]; i = next((k for k in range(1, len(FAR)) if FAR[k] >= s), len(FAR) - 1); a = (s - FAR[i - 1]) / max(1e-6, FAR[i] - FAR[i - 1]); p = WAY[i - 1].lerp(WAY[i], a); j, k = max(0, i - 8), min(len(WAY) - 1, i + 8); d = WAY[k] - WAY[j]; e = WAY[min(len(WAY) - 1, i + 20)] - WAY[max(0, i - 20)]; return p, degrees(atan2(d.x, -d.y)), s
def flat_out(arm, t):
    """on his back on the ground, facing the sky"""
    b_ = .10 * max(0, sin(pi * (t - 24) / 7)) if 24 < t < 31 else 0; up = smoothstep(38, 46, t) * (1 - smoothstep(72, 76, t)); w = sin(t * .55) * up; sq = max(0, sin(pi * (t - 77) / 6)) if 77 < t < 83 else 0; r_ = 9 * sin(t * .21) * smoothstep(84, 92, t) * (1 - smoothstep(100, 112, t))
    k = smoothstep(62, 75, t)      # he sees it coming and pulls his feet in, or they would stick out through the tire
    pose(arm, (-90, 0, 0), (0, 0, 0), (0, 0, 0), (3, 0, 0), (2, 0, 12 * w + r_), ua=((-.80, .08, -.12), (.80 * (1 - up) + .15 * up, .08 - 1.0 * up, -.12 + .25 * up)), fa=((-.55, .04, .60), (.55 * (1 - up) + (.05 + .22 * w) * up, .04 - 1.0 * up, .60 * (1 - up) + .10 * up)), th=((-.80 + .3 * sq, -.30 - .7 * sq - .40 * k, -.40 + .28 * k), (.80 - .3 * sq, -.30 - .7 * sq - .40 * k, -.40 + .28 * k)), ca=((.22 + .16 * k, .26 + .3 * sq + .30 * k, -.90 + .16 * k), (-.22 - .16 * k, .26 + .3 * sq + .30 * k, -.90 + .16 * k)), foot=((30, 0, -40), (30, 0, 40)))
    ground(arm, b_); upd(); D = Matrix.Translation(SPOT_ + V((0, -.45, 0))); set_world(arm, {p.name: D @ p.matrix for p in arm.pose.bones if p.name not in ('root', 'board')}); return cap_(arm)
def t_down(arm, f):
    # the wheel hits a stone and throws him out on frame 8. It goes on without him, turns around, and comes back for him on frame 78
    t = f - 1; hop = .30 * max(0, sin(pi * t / 13)) if t < 13 else 0; p, h, s = along(ease([(0, 0), (12, .10), (60, 1)], t) if t < 60 else 1); lean = 15 * smoothstep(12, 22, t) * (1 - smoothstep(42, 56, t)); R = upright(s / RAD, h, lean); W = stand(R, p.x, p.y, hop); end = s / RAD
    if t >= 60:       # over him it goes
        u = (t - 60) / 17; R1 = RX(-radians(90 * smoothstep(0, 1, min(1, u * 1.05)))) @ upright(FAR[-1] / RAD + .9 * min(1, u), 90, 0); c = V((-.20, 0, 0)).lerp(SPOT_, smoothstep(0, .75, u)); z = ease([(60, RAD), (69, 2.25), (71, 2.22), (77, .40), (120, .40)], t) if t < 71 else 2.22 - 1.82 * min(1, (t - 71) / 6) ** 2; W = Matrix.Translation((c.x, c.y, z)) @ R1
        if t >= 77: q = t - 77; k = exp(-q * .16) * abs(sin(q * .55)); R1 = Matrix.Rotation(radians(9 * k), 4, V((cos(q * .9), sin(q * .9), 0))) @ R1; W = Matrix.Translation((SPOT_.x, SPOT_.y, height(R1) + .10 * k)) @ R1
    if t < 26:
        inside(arm, (0, -1), smoothstep(0, 7, t), .6 * smoothstep(0, 7, t), t * .5); W0 = stand(upright(min(s, 1.0) / RAD, h, 0), p.x if t < 8 else 0, max(p.y, -.6), hop); carry(arm, W0); A = cap_(arm); u = smoothstep(6, 24, t); B2 = flat_out(arm, 24); C = mix_(A, B2, u); put_(arm, C)
        if u > 0:      # one somersault on the way
            up = .95 * sin(pi * min(1, max(0, (t - 7) / 17))); c = arm.pose.bones['chest'].head.copy(); M = Matrix.Translation(c + V((0, 0, up))) @ RY(radians(360 * u)) @ Matrix.Translation(-c); set_world(arm, {q.name: M @ q.matrix for q in arm.pose.bones if q.name != 'root'})
    else: flat_out(arm, t)
    wheel_at(arm, W)
ROLLER = {'Tire_Roll': (TURN + 1, t_roll), 'Tire_Hit': (TURN + 1, t_hit), 'Tire_Wobble': (76, t_wobble), 'Tire_Dizzy': (61, t_dizzy), 'Tire_Up': (81, t_up), 'Tire_Crash': (61, t_crash), 'Tire_Down': (106, t_down)}
LOOPED = ('Tire_Roll', 'Tire_Hit', 'Tire_Dizzy', 'Tire_Crash')
