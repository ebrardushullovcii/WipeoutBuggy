"""How the Beachcomber moves: 30 fps, frame 1 first, on the crowd's 21 bones, always on the spot. Pose helpers come from ../../new-enemies/source/moves.py."""
exec(borrow('moves.py'))


def soles():
    """His body and sandals without the things he carries: `ground` measures how low these are."""
    b = B(); person(b, 1, feet=False); socks_sandals(b, 1); return b.make('soles', None, rig=ARM)


# ---------------------------------------------------------------- helpers
def turn_(arm, tag, *r): world_turn(arm, tag, E3(*r))
def move(arm, x=0, y=0, z=0): p = arm.pose.bones['pelvis']; p.location += p.bone.matrix_local.to_3x3().transposed() @ V((x, y, z)); upd()
def point(arm, tag, p): b = arm.pose.bones[tag]; return b.matrix @ b.bone.matrix_local.inverted() @ V(p)
def reach(arm, sd, hand, pole):
    """Two-bone arm: the hand ends up exactly where the matrix `hand` says. Returns what is missing."""
    upd(); S = arm.pose.bones['upperarm.' + sd].head.copy(); a = arm.data.bones['upperarm.' + sd].length; c = arm.data.bones['forearm.' + sd].length; T_ = hand.translation; d = T_ - S; L = min(d.length, (a + c) * .999); w = d.normalized()
    x = (a * a - c * c + L * L) / (2 * L); h = sqrt(max(0, a * a - x * x)); q = V(pole); q = (q - w * q.dot(w)).normalized(); E_ = S + w * x + q * h; bone_to(arm, 'upperarm.' + sd, E_ - S); bone_to(arm, 'forearm.' + sd, S + w * L - E_)
    m = hand.copy(); m.translation = arm.pose.bones['forearm.' + sd].tail; set_world(arm, {'hand.' + sd: m}); return (S + w * L - T_).length
def wand(arm, grip, tilt=None, yaw=0, roll=0, wrist=18, pole=(.55, .75, -.2), hold=True, carry=False):
    """The detector: his fist at `grip`, the shaft leaning back towards him by `tilt` degrees. At TILT the disc lies flat. The left hand goes with it; carry = held from above, like a suitcase."""
    tilt = TILT if tilt is None else tilt; g = V(grip); R_ = E3(0, 0, yaw) @ E3(0, roll, 0) @ E3(-tilt, 0, 0); e = 0
    for i in range(12):
        D_ = Matrix.Translation(g) @ R_.to_4x4() @ detector_frame().inverted(); set_world(arm, {'board': D_ @ arm.data.bones['board'].matrix_local})
        if not hold: return 0
        H = Matrix.Translation(g) @ (D_.to_3x3() @ Matrix.Rotation(pi if carry else 0, 3, LEAN) @ E3(wrist, 0, 0)).to_4x4() @ Matrix.Translation(-GRIP) @ arm.data.bones['hand.L'].matrix_local; e = reach(arm, 'L', H, E3(0, 0, yaw) @ V(pole))
        if e < .004: break
        d = arm.pose.bones['upperarm.L'].head - g; d.z = 0; g += d.normalized() * e * 1.6      # too far away: closer to him
    return e
def listen(arm, press=0):
    """Right fist on the headphone, elbow out: is there something?"""
    h = arm.pose.bones['head']; H = h.matrix @ h.bone.matrix_local.inverted(); g, u = hand_map()[0](GRIP), hand_map()[1](LEAN); T_ = H @ V((-.530 + .02 * press, -.085, 1.450)); R_ = H.to_3x3() @ E3(-62, 0, 0) @ E3(0, 0, -58)
    return reach(arm, 'R', Matrix.Translation(T_) @ R_.to_4x4() @ Matrix.Translation(-g) @ arm.data.bones['hand.R'].matrix_local, (-.8, .1, -.6))
def legs(arm, f, speed=1.0):
    """The crowd's running legs, also between two frames."""
    t = ((f - 1) * speed) % 18; i = int(t); base(arm, 'Run', i + 1); A = {p.name: p.matrix_basis.copy() for p in arm.pose.bones}; base(arm, 'Run', (i + 1) % 18 + 1); u = t - i
    for p in arm.pose.bones: p.matrix_basis = A[p.name].lerp(p.matrix_basis, u)
    upd()
def stoop(arm, body, at=(0, 0, 0), spine=(0, 0, 0), chest=(0, 0, 0), head=(0, 0, 0)):
    """Bend the upper body and leave the legs of the run where they are."""
    upd(); L = {n: arm.pose.bones[n].matrix.copy() for n in ('thigh.R', 'thigh.L', 'calf.R', 'calf.L', 'foot.R', 'foot.L')}; R0 = E3(*body); q = arm.pose.bones['pelvis']; move(arm, *at); turn_(arm, 'pelvis', body[0] * .35, body[1], body[2] * .5)
    for s in 'RL':
        k = V(at) * .6
        for n in ('thigh.', 'calf.', 'foot.'): world_turn(arm, n + s, L[n + s].to_3x3() @ arm.data.bones[n + s].matrix_local.to_3x3().transposed())
    turn_(arm, 'spine', body[0] * .7 + spine[0], body[1] + spine[1], body[2] + spine[2]); C = R0 @ E3(*chest); world_turn(arm, 'chest', C); turn_(arm, 'head', *head)


# ---------------------------------------------------------------- run: search, search, search
def comb_run(arm, f):
    """Two running steps for one sweep, so the disc is never where the foot is."""
    a = tau * (f - 1) / 36; s = sin(a); legs(arm, f); stoop(arm, (17, 0, 9 * s), chest=(3, -3 * s, 7 * s), head=(16 + 4 * sin(4 * a), 6 * s, 24 * sin(a - .35)))
    yaw = 5 + 30 * s; p = V((.24, -.40, 0)); p = E3(0, 0, 18 * s) @ p; bob = .012 * sin(4 * a)
    return max(wand(arm, (p.x + .03, p.y, .770 + bob), yaw=yaw, roll=-5 * cos(a)), listen(arm, .5 + .5 * sin(4 * a)))


# ---------------------------------------------------------------- beep: it is an XP star. It is ALWAYS an XP star. He is every time as surprised as the first time
LOOKING = dict(body=(20, 0, 6), at=(0, 0, 0), spine=(4, 0, 0), chest=(6, 0, 4), head=(8, 0, 6), ua=((-.6, -.2, -.7), (.6, -.3, -.7)), fa=((-.1, -.9, .3), (.1, -.9, .1)), th=((-.24, -.34, -.92), (.24, -.16, -.95)), ca=((-.05, .34, -.94), (.05, .30, -.95)), foot=((0, 0, -14), (0, 0, 14)))
def scoop_at(t): return V((-.02, -.80, .10))
def comb_beep(arm, f):
    t = f - 1; mad = smoothstep(3, 8, t) * (1 - smoothstep(24, 29, t)); j = lambda k, ph=0: mad * sin(t * k + ph)
    A = LOOKING; J = dict(A, body=(-6, 0, 4), chest=(-4, 0, 0), head=(-4, 0, 6), th=((-.34, -.30, -.90), (.34, -.30, -.90)), ca=((-.10, .30, -.95), (.10, .30, -.95))); D_ = dict(A, body=(44, 0, -4), spine=(8, 0, 0), chest=(14, 0, 14), head=(-2, 0, -2), th=((-.24, -.80, -.55), (.26, -.10, -.96)), ca=((-.05, .42, -.90), (.05, .72, -.69)), foot=((0, 0, -12), (30, 0, 12)))
    U = dict(A, body=(-2, 0, -6), chest=(-6, 0, -16), head=(-14, 0, -14)); q = keyed(t, (0, A), (5, A), (10, J), (24, J), (32, D_), (36, D_), (45, U), (50, U), (60, A))
    b_ = q['body']; pose(arm, **dict(q, body=(b_[0] + 4 * j(2.6), b_[1] + 6 * j(1.9), b_[2] + 8 * j(1.4)))); hop = .10 * mad * abs(sin(t * .62)); ground(arm, hop)
    # the disc pulls, jumps and wags like a dog that has smelled a sausage
    g = V((.33, -.46, .735)) + V((.09 * j(2.3), .05 * j(3.1), .10 * mad * abs(sin(t * 1.25)))); low = smoothstep(26, 32, t) * (1 - smoothstep(37, 46, t)); g = g.lerp(V((.44, -.46, .70)), low); g.z += .26 * abs(j(2.0)) * .24 + .30 * abs(j(2.9)) * .28; e = wand(arm, g, tilt=TILT + 14 * j(2.0), yaw=10 + 26 * j(1.7) + 14 * low, roll=16 * j(2.9))
    # right hand: on the headphone, then down to the ground, and over the shoulder into the sack
    if t < 27: k = smoothstep(9, 13, t); return max(e, listen(arm, .5 * mad * sin(t * 2.6))) if k == 0 else max(e, grab(arm, 'R', point(arm, 'chest', (-.52, -.22, 1.30 + .10 * j(2.2))).lerp(point(arm, 'head', (-.53, -.11, 1.45)), 1 - k), (-.8, .2, -.5)))
    P = [(27, point(arm, 'chest', (-.52, -.22, 1.30))), (33, scoop_at(t)), (36, scoop_at(t) + V((.03, .02, .02))), (41, point(arm, 'chest', (-.50, -.45, 1.35))), (46, point(arm, 'chest', (-.60, .06, 1.50))), (50, point(arm, 'chest', (-.56, .16, 1.46))), (60, point(arm, 'head', (-.525, -.11, 1.445)))]
    p = P[0][1]
    for (x, u), (y, v) in zip(P, P[1:]):
        if x <= t <= y: p = u.lerp(v, smoothstep(x, y, t))
    if t < 57: return max(e, 0 if grab(arm, 'R', p, (-.8, .3, -.3)) < .02 else .02)
    return max(e, listen(arm))


# ---------------------------------------------------------------- full: nobody saw that. Right?
def comb_full(arm, f):
    t = f - 1; S0 = LOOKING; I_ = dict(S0, body=(0, 0, 0), spine=(-2, 0, 14), chest=(-4, 4, 26), head=(4, 6, 52), th=((-.24, -.12, -.96), (.24, -.12, -.96)), ca=((-.06, .16, -.98), (.06, .16, -.98)))      # looks into the sack, over his left shoulder
    G = dict(I_, body=(-7, 0, 0), spine=(-6, 0, 0), chest=(-10, 0, 0), head=(-6, 0, 0)); R_ = dict(S0, body=(14, 0, -6), chest=(12, 0, -12), head=(-4, 4, -62), th=((-.20, -.42, -.88), (.20, -.42, -.88)), ca=((-.05, .52, -.85), (.05, .52, -.85))); L_ = dict(R_, body=(14, 0, 6), chest=(12, 0, 12), head=(-4, -4, 62))
    T_ = dict(S0, body=(20, 0, 0), spine=(6, 0, 0), chest=(12, 0, 0), head=(-20, 0, -8), th=((-.16, -.92, -.36), (.16, -.20, -.97)), ca=((-.04, .30, -.95), (.05, .66, -.75)), foot=((34, 0, -6), (38, 0, 6)))
    q = keyed(t, (0, S0), (9, I_), (20, I_), (26, G), (31, G), (37, R_), (44, R_), (49, L_), (55, L_), (63, T_), (72, T_)); n = .5 * sin(t * .9) * smoothstep(9, 12, t) * (1 - smoothstep(18, 21, t)); h = q['head']; pose(arm, **dict(q, head=(h[0] + 8 * n, h[1], h[2]))); ground(arm, .03 * ease([(0, 0), (22, 0), (26, 1), (29, 0), (72, 0)], t)); up = smoothstep(55, 63, t)
    g = V((.36, -.44, .735)).lerp(point(arm, 'chest', (.40, -.42, 1.06)), smoothstep(28, 36, t)); g.z = max(g.z, .735 + .30 * smoothstep(26, 33, t)); e = wand(arm, g, tilt=TILT + (6 - TILT) * smoothstep(28, 36, t), yaw=10, roll=-8 * up, pole=(.7, .5, -.5))
    P = [(0, point(arm, 'head', (-.525, -.11, 1.445))), (9, point(arm, 'chest', (-.40, .10, 1.15))), (24, point(arm, 'chest', (-.40, .10, 1.10))), (33, point(arm, 'head', (-.13, -.50, 1.37))), (55, point(arm, 'head', (-.13, -.50, 1.37))), (63, point(arm, 'chest', (-.34, -.50, 1.18))), (72, point(arm, 'chest', (-.34, -.50, 1.18)))]; p = P[0][1]
    for (x, u), (y, v) in zip(P, P[1:]):
        if x <= t <= y: p = u.lerp(v, smoothstep(x, y, t))
    if t < 1: return max(e, listen(arm))
    return max(e, 0 if grab(arm, 'R', p, (-.8, .3, -.5)) < .02 else .02)


# ---------------------------------------------------------------- flee: home, home, home
FLEE = 51      # frames, five times both feet: 7 m/s
def flee_body(arm, f, back=None, dip=0, wob=0):
    a = tau * (f - 1) * 5 / FLEE; t = (f - 1) % FLEE; k = (smoothstep(3, 8, t) * (1 - smoothstep(31, 36, t))) if back is None else back; b_ = sin(2 * a); legs(arm, f, 90 / FLEE)
    stoop(arm, (33 + 3 * b_ + dip, 5 * sin(a) + wob, 0), at=(0, 0, -.045), chest=(4, 0, -10 * k), head=(4 + 20 * (1 - k) * .2 - 14 * k + 4 * b_, 10 * k, -78 * k)); move(arm, 0, 0, .02 * abs(cos(a))); move(arm, 0, 0, max(0, -lowest(arm)))
    e = wand(arm, point(arm, 'chest', (.44, -.16, .72 + .02 * b_)), tilt=78 + 5 * sin(a), yaw=-6 + 8 * sin(a), wrist=0, pole=(.6, .8, 0), carry=True)
    return max(e, 0 if grab(arm, 'R', point(arm, 'chest', (-.235, -.255, 1.205)), (-.8, .2, -.5)) < .03 else .03)
def comb_flee(arm, f): return flee_body(arm, f)


# ---------------------------------------------------------------- burst: thirty years of work, and one spoon
BURST = 18; SWAP_SPOON = 57
def comb_burst(arm, f):
    t = f - 1
    if t == 0: return flee_body(arm, 1)
    FLY = dict(body=(62, 0, 0), at=(0, 0, 0), spine=(-6, 0, 0), chest=(-10, 0, 0), head=(-34, 0, 0), ua=((-.45, -.85, .10), (.45, -.85, .10)), fa=((-.25, -.95, .20), (.25, -.95, .20)), th=((-.20, .55, -.80), (.20, .10, -.97)), ca=((-.10, .75, -.65), (.10, .60, -.80)), foot=((40, 0, 0), (40, 0, 0)))
    LIE = dict(FLY, body=(88, 0, 0), spine=(-3, 0, 0), chest=(-4, 0, 0), head=(-26, 0, 0), ua=((-.70, .10, .68), (.70, .10, .68)), fa=((-.45, -.05, .90), (.45, -.05, .90)), th=((-.24, .02, -.97), (.24, .02, -.97)), ca=((-.16, .10, -.98), (.16, .10, -.98)), foot=((60, 0, 0), (60, 0, 0))); UPF = dict(LIE, head=(-10, 0, 0), ca=((-.10, .95, .30), (.10, .95, .30)))
    KN = dict(FLY, body=(38, 0, 0), spine=(4, 0, 0), chest=(6, 0, 0), head=(10, 0, 0), ua=((-.35, -.55, -.75), (.35, -.55, -.75)), fa=((-.10, -.55, -.80), (.10, -.55, -.80)), th=((-.26, -.75, -.60), (.26, -.75, -.60)), ca=((-.10, .85, -.52), (.10, .85, -.52)), foot=((50, 0, 0), (50, 0, 0)))
    SIT = dict(FLY, body=(-6, 0, 0), spine=(4, 0, 0), chest=(10, 0, 0), head=(18, 0, 0), ua=((-.50, -.30, -.80), (.50, -.30, -.80)), fa=((-.20, -.70, -.60), (.20, -.70, -.60)), th=((-.36, -.93, -.02), (.36, -.93, -.02)), ca=((-.30, -.95, -.10), (.30, -.95, -.10)), foot=((-70, 0, -24), (-70, 0, 24)), hand=None); SIT.pop('hand')
    PROUD = dict(SIT, body=(-10, 0, 0), chest=(-4, 0, -4), head=(-16, 8, -18), ua=((-.45, -.30, .84), (.55, -.10, -.80)), fa=((-.10, -.25, .96), (.10, -.55, -.80)))
    q = keyed(t, (2, FLY), (9, FLY), (15, LIE), (17, UPF), (22, LIE), (30, LIE), (38, KN), (46, SIT), (56, SIT), (63, PROUD), (90, PROUD)); h = q['head']; sad = smoothstep(46, 48, t) * (1 - smoothstep(55, 57, t)); wag = smoothstep(63, 66, t) * (1 - smoothstep(80, 84, t)); q = dict(q, head=(h[0], h[1], h[2] + 26 * sad * sin((t - 46) * .7) + 5 * wag * sin(t * .75)))
    if t < 3:      # from the last step into the air
        flee_body(arm, f, back=0); A = {p.name: p.matrix_basis.copy() for p in arm.pose.bones}; pose(arm, **q); u = smoothstep(0, 3, t)
        for p in arm.pose.bones: p.matrix_basis = A[p.name].lerp(p.matrix_basis, u)
        upd()
    else: pose(arm, **q)
    ground(arm, max(0, ease([(0, 0), (3, .10), (8, .50), (11, .46), (15, 0), (18, .10), (22, 0), (90, 0)], t))); move(arm, 0, ease([(0, 0), (15, -.35), (26, -.62), (38, -.45), (90, -.45)], t), 0)
    if t >= 56:      # the spoon goes up: in his right hand from here on
        u = smoothstep(56, 63, t); C = point(arm, 'chest', (-.02, -.34, 1.06)); T_ = C.lerp(point(arm, 'chest', (-.36, -.30, 1.74 + .02 * wag * sin(t * .9))), u); grab(arm, 'R', T_, (-.8, .0, -.5)); turnw = E3(0, 14 * wag * sin(t * .75), 0); m = arm.pose.bones['hand.R']; at, to = hand_map(); want = turnw @ V((-.10, -.12, 1)).normalized(); have = (m.matrix.to_3x3() @ m.bone.matrix_local.to_3x3().transposed()) @ to(LEAN).normalized(); R1 = have.rotation_difference(want).to_matrix() @ (m.matrix.to_3x3() @ m.bone.matrix_local.to_3x3().transposed()); mm = (R1 @ m.bone.matrix_local.to_3x3()).to_4x4(); mm.translation = m.matrix.translation; set_world(arm, {'hand.R': mm})
    elif t > 46: grab(arm, 'R', point(arm, 'chest', (-.30, -.42, .80)).lerp(point(arm, 'chest', (-.02, -.34, 1.06)), smoothstep(49, 55, t)), (-.8, .0, -.5))
    # the detector flies on, lands on frame 18 and lies there. The lamp still blinks
    d_ = min(1, max(0, (t - 3) / 14)); G0 = V((.44, -.46, .62)); G1 = V((1.22, -.90, .165)); b_ = .10 * max(0, sin(pi * (t - 17) / 6)) if 17 < t < 23 else 0
    wand(arm, G0.lerp(G1, d_) + Z * (3.0 * d_ * (1 - d_) + b_), tilt=78 - 338 * d_, yaw=-6 + 46 * d_, hold=t < 4, carry=True, wrist=0, pole=(.6, .8, 0))
    return 0


# ---------------------------------------------------------------- attack: it is not made for this
WHACK = 17; WRIST = -70
def comb_attack(arm, f):
    """Over his head and down, disc first. It beeps when it hits."""
    t = f - 1; UPP = dict(LOOKING, body=(-14, 0, -4), at=(0, 0, 0), chest=(-10, 0, -10), head=(-4, 0, 8), th=((-.28, .10, -.95), (.28, -.42, -.86)), ca=((-.08, .30, -.95), (.08, .30, -.95))); DOWN = dict(LOOKING, body=(36, 0, 6), at=(0, 0, 0), chest=(16, 0, 10), head=(-26, 0, -6), th=((-.24, -.10, -.97), (.26, -.86, -.44)), ca=((-.06, .55, -.83), (.06, .20, -.98)))
    q = keyed(t, (0, LOOKING), (9, UPP), (12, UPP), (16, DOWN), (22, DOWN), (36, LOOKING)); pose(arm, **q); j = ease([(0, 0), (16, 0), (18, 1), (20, -.7), (22, .4), (25, 0), (36, 0)], t); ground(arm, .05 * ease([(0, 0), (11, 0), (13, 1), (16, 0), (36, 0)], t))
    u = ease([(0, 0), (9, 1), (12, 1.06), (16, 2), (22, 2), (36, 3)], t); A, B_, C = V((.33, -.46, .735)), point(arm, 'chest', (.36, -.16, 1.52)), V((.22, -.74, .62)); k = min(1, u); g = A.lerp(B_, k) if u <= 1 else B_.lerp(C, min(1, u - 1)) if u <= 2 else C.lerp(A, u - 2)
    tilt = TILT + (205 - TILT) * u if u <= 1 else 205 + (58 - 205) * (u - 1) if u <= 2 else 58 + (TILT - 58) * (u - 2); return wand(arm, g + Z * .03 * j, tilt=tilt + 5 * j, yaw=10 * (1 - min(1, u)) + 10 * max(0, u - 2), wrist=18 + (WRIST - 18) * (min(1, u) if u <= 2 else 3 - u), pole=(.8, .2, -.4))


# ---------------------------------------------------------------- small hits: his legs do not stop, he is working
def comb_hit(side):
    s = -1 if side == 'A' else 1
    def fn(arm, f):
        t = f - 1; d = ease([(0, 0), (2, 1), (4, -.6), (6, .35), (9, 0)], t); legs(arm, f + (0 if side == 'A' else 9)); stoop(arm, (17 - 26 * d, 13 * s * d, 14 * s * d), chest=(3 - 8 * d, 0, 16 * s * d), head=(16 - 20 * d, -16 * s * d, -20 * s * d))
        return max(wand(arm, (.27 + .10 * s * d, -.40, .735 + .16 * max(0, d)), tilt=TILT - 20 * d, yaw=5 + 34 * s * d, roll=18 * s * d), listen(arm))
    return fn
def flee_hit(arm, f):
    """The sack takes most of it."""
    t = f - 1; d = ease([(0, 0), (2, 1), (4, -.6), (6, .35), (9, 0)], t); return flee_body(arm, f, back=0, dip=13 * d, wob=11 * d)


CLIPS = {'Comb_Attack': (37, comb_attack), 'Comb_Run': (37, comb_run), 'Comb_Beep': (61, comb_beep), 'Comb_Full': (73, comb_full), 'Comb_Flee': (FLEE + 1, comb_flee), 'Comb_Burst': (91, comb_burst), 'Comb_Hit_A': (10, comb_hit('A')), 'Comb_Hit_B': (10, comb_hit('B')), 'Comb_Flee_Hit': (10, flee_hit)}
LOOPED = ('Comb_Run', 'Comb_Flee')      # `bake` closes these
def pose_for(clip_, f):
    global FEET
    if FEET is None or FEET.name not in bpy.data.objects: FEET = soles(); FEET.hide_render = True
    ARM.animation_data.use_nla = False
    if clip_ in CLIPS: e = CLIPS[clip_][1](ARM, f); ARM.animation_data.action = None; e and e > .012 and print('RESULT arm too short', clip_, f, round(e, 3)); return
    base(ARM, clip_, f); ARM.animation_data.action = None; upd()
