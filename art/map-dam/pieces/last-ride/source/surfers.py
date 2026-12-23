"""What the surfers do on the last ride: five clips on the shared 21-bone skeleton, so all six looks of every map can play them.

python surfers.py          -> ../surfer-last-ride.blend. The surfer in the file is only there to look at."""
from kit import *

SURF = os.path.join(ART, 'surfers', 'crowd-dam', 'surfer-dam.blend')
_t = open(os.path.join(ART, 'more-weapons', 'source', 'surfers.py'), encoding='utf8').read(); I4 = Matrix.Identity(4); E3 = lambda x, y, z: brush.Matrix.Rotation(radians(z), 3, 'Z') @ brush.Matrix.Rotation(radians(y), 3, 'Y') @ brush.Matrix.Rotation(radians(x), 3, 'X')
exec(_t[_t.index('def world_turn'):_t.index('def spun(')])                                 # world_turn, bone_to and pose, the helpers of the other weapons


def bring(names):
    """Links the crowd's skeleton with its own clips, and the wanted meshes."""
    with bpy.data.libraries.load(SURF) as (x, y): y.objects = ['surfer-dam', *names]; y.actions = ['Idle', 'Ride']
    for o in y.objects: bpy.context.scene.collection.objects.link(o); o.hide_set(False); o.hide_render = False; o.animation_data and o.animation_data.nla_tracks and [o.animation_data.nla_tracks.remove(t) for t in list(o.animation_data.nla_tracks)]
    arm = y.objects[0]
    for p in arm.pose.bones: p.rotation_mode = 'QUATERNION'
    return arm, y.objects[1:], dict(zip(('Idle', 'Ride'), y.actions))


class Poses:
    def __init__(s, arm, own):
        s.arm = arm; s.own = own; s.b = arm.pose.bones; s.take('Idle', 1); s.grip = s.b['hand.L'].matrix.inverted() @ s.b['board'].matrix
        s.take('Ride', 1); s.flat = s.b['board'].matrix.copy()
    def up(s): bpy.context.view_layer.update()
    def take(s, name, frame):
        """The surfer's own clip at a frame, frozen, to build on."""
        a = s.own[name]; s.arm.animation_data_create(); s.arm.animation_data.action = a; s.arm.animation_data.action_slot = a.slots[0]; k = floor(frame); bpy.context.scene.frame_set(k, subframe=frame - k); s.up(); q = {p.name: p.matrix_basis.copy() for p in s.b}; s.arm.animation_data.action = None; s.give(q)
    def give(s, q):
        for p in s.b: p.matrix_basis = q[p.name]
        s.up()
    def keep(s): return {p.name: p.matrix_basis.copy() for p in s.b}
    def blend(s, a, c, t):
        for p in s.b:
            (l0, r0, k0), (l1, r1, k1) = a[p.name].decompose(), c[p.name].decompose(); p.matrix_basis = Matrix.LocRotScale(l0.lerp(l1, t), r0.slerp(r1, t), k0.lerp(k1, t))
        s.up()
    def arms(s, ua, fa, R=None):
        R = R or Matrix.Identity(3)
        for k, q in enumerate('RL'):
            if ua[k]: bone_to(s.arm, 'upperarm.' + q, ua[k], R); bone_to(s.arm, 'forearm.' + q, fa[k], R)
    def twist(s, bone, *e): p = s.b[bone]; m = p.matrix.to_3x3() @ p.bone.matrix_local.to_3x3().inverted(); world_turn(s.arm, bone, E3(*e) @ m)
    def board(s, M): s.b['board'].matrix = M; s.up()
    def hop(s, z, x=0., y=0.):
        for n in ('pelvis', 'board'): p = s.b[n]; p.location = p.location + p.bone.matrix_local.to_3x3().transposed() @ V((x, y, z))
        s.up()


def make(P):
    arm = P.arm; S = lambda x: sin(tau * x); acts = []
    def loop(name, n, fn, step=2): _clip(arm, name, n, fn, step)
    # ---- hitchhiking. The hand already makes the right sign
    def wait(f):
        t = (f - 1) / 66; P.take('Idle', f); w = .5 - .5 * cos(tau * 2 * t); sw = ease(w); h = .11 * max(0, sin(tau * 4 * t - 1.0)) ** 2 * (1 if (t * 2) % 1 < .62 else .35)
        P.twist('chest', 0, 3 * S(2 * t), 5 * S(t)); P.twist('head', -3 + 4 * S(2 * t + .2), 9 * S(2 * t), -8 + 12 * S(t))
        P.arms(((-.86, -.42, -.10 + .30 * sw), None), ((-.50 - .55 * sw, -.62 + .25 * sw, .95 - .50 * sw), None)); P.hop(h)
    loop('Lift_Wait', 67, wait)
    # ---- on the king's board: his own board flat on the carpet, both arms up
    LOW = -.13
    def party(f):
        t = (f - 1) / 42; P.take('Ride', f); a = S(2 * t); c = abs(S(2 * t)); P.twist('chest', -8, 6 * a, 0); P.twist('head', -10 + 7 * c, 10 * S(2 * t + .1), 6 * S(t)); u = .22 * a
        P.arms(((-.46 - u, -.22, .86), (.46 - u, -.22, .86)), ((-.12 - u + .18 * a, -.20, .97), (.12 - u + .18 * a, -.20, .97)))
        m = P.flat.copy(); m.translation = (0, 0, P.flat.translation.z); dz = P.b['board'].matrix.translation.z - m.translation.z; tilt = P.b['board'].matrix.copy(); P.hop(LOW - dz + .0)
    loop('Lift_Party', 43, party)
    # ---- the jump: crouch, up on frame 9, one turn in the air, down on frame 24, party
    feet = lambda: min(P.b['foot.' + q].matrix.translation.z for q in 'RL')
    wait(1); A = P.keep(); f0 = feet(); party(1); Z1 = P.keep(); hold = P.b['board'].matrix.copy(); f1 = feet()
    def jump(f):
        air = clamp((f - 9) / 15); turn = 360 * ease(air); z = 1.25 * 4 * air * (1 - air); duck = keys(f, ((1, 0), (6, 1), (9, 0), (23, 0), (26, .85), (31, 0)))
        P.blend(A, Z1, ease((f - 9) / 14)); go = sin(pi * air); held = P.grip
        base = P.keep(); hip = P.b['pelvis'].matrix.translation.copy(); fly = clamp(go * 1.5)
        pose(arm, (-10 * go, 0, 0), (hip.x, hip.y, hip.z - .61 - .20 * duck), (4 * duck - 12 * go, 0, 0), (18 * duck - 16 * go, 0, 0), (-16 * duck - 6 * go, 0, 0),
             ua=((-.62, -.30 + .9 * duck, -.55 + 1.5 * fly), (.62, -.30 + .9 * duck, -.55 + 1.5 * fly)), fa=((-.45, -.55 + .9 * duck, .10 + .9 * fly), (.45, -.55 + .9 * duck, .10 + .9 * fly)),
             th=((-.30 - .55 * go, -.50 * duck - .35 * go, -.92 + .25 * go), (.30 + .55 * go, -.50 * duck - .35 * go, -.92 + .25 * go)), ca=((-.05, .55 * duck + .45 * go, -.95 + .3 * go), (.05, .55 * duck + .45 * go, -.95 + .3 * go)), foot=((22 * go, 0, -12), (22 * go, 0, 12))); full = P.keep()
        w = keys(f, ((1, 0), (5, 1), (22, 1), (31, 0))); P.blend(base, full, w); p = P.b['pelvis']; p.location = p.location + p.bone.matrix_local.to_3x3().transposed() @ V((0, 0, f0 + (f1 - f0) * ease((f - 12) / 10) - feet())); P.up()       # his feet stay on whatever carries him
        inhand = P.b['hand.L'].matrix @ held; k = ease((f - 10) / 11); q0, q1 = inhand.to_quaternion(), hold.to_quaternion(); land = hold.translation
        P.board(Matrix.LocRotScale(inhand.translation.lerp(land, k), q0.slerp(q1, k), V((1, 1, 1))))
        r = Matrix.Rotation(radians(turn), 4, 'Z')
        if 0 < air < 1: pm = r @ P.b['pelvis'].matrix; bm = r @ P.b['board'].matrix; pm.translation.z += z; bm.translation.z += z; P.b['pelvis'].matrix = pm; P.up(); P.board(bm)
    loop('Lift_Jump', 31, jump, 1)
    # ---- everybody else on the wave. Here -Y is where the wave goes, so the boards point that way
    def along():
        r = Matrix.Rotation(radians(-73), 4, 'Z'); pm = r @ P.b['pelvis'].matrix; bm = r @ P.b['board'].matrix; P.b['pelvis'].matrix = pm; P.up(); P.board(bm)
    def cheer(f):
        t = (f - 1) / 42; P.take('Ride', f); a = S(3 * t); P.twist('chest', -4, 5 * S(t), 8 * S(t)); P.twist('head', -8, 6 * S(2 * t), 26 + 14 * S(t)); P.arms(((-.55, -.30, .78 + .2 * a), None), ((-.10, -.28, .95 + .3 * a), None)); along()
    loop('Wave_Cheer', 43, cheer)
    def belly(f):
        """Flat on the board like a superhero, kicking, one fist first, then the other."""
        t = (f - 1) / 48; a = S(t); k = S(4 * t); u = ease(.5 + 1.2 * S(t)); top = .335
        pose(arm, (80 + 3 * S(2 * t), 5 * a, 3 * a), (0, .30, top + .03 - .61), (-10, 0, 3 * a), (-20, 0, 0), (-34 + 5 * S(2 * t), 6 * S(2 * t), 10 * a),
             ua=((-.42 - .3 * (1 - u), -.25 - .5 * (1 - u) * 0, 1.0 * u - .15), (.42 + .3 * u, -.25, 1.0 * (1 - u) - .15)), fa=((-.16 - .5 * (1 - u), -.10 - .35 * (1 - u), 1.0 * u + .1), (.16 + .5 * u, -.10 - .35 * u, 1.0 * (1 - u) + .1)),
             th=((-.17, .10 + .16 * k, -.97), (.17, .10 - .16 * k, -.97)), ca=((-.10, .45 + .35 * k, -.85), (.10, .45 - .35 * k, -.85)), foot=((40, 0, 0), (40, 0, 0)))
        P.board(Matrix.Translation((0, -.02, P.flat.translation.z + .02 * S(2 * t))) @ Matrix.Rotation(radians(5 * a), 4, 'Y') @ Matrix.Rotation(pi, 4, 'Z'))
    loop('Wave_Belly', 49, belly)


def _clip(rig, name, n, fn, step):
    """Like kit.clip, but the poses build on the surfer's own clips, which need the action slot while they are read."""
    rows = []
    for f in sorted({*range(1, n + 1, step), n}): fn(f); rows.append((f, {p.name: p.matrix_basis.copy() for p in rig.pose.bones}))
    a = bpy.data.actions.new(name); a.use_fake_user = True; rig.animation_data.action = a; last = {}
    for f, q in rows:
        for p in rig.pose.bones:
            p.matrix_basis = q[p.name]
            if p.name in last and p.rotation_quaternion.dot(last[p.name]) < 0: p.rotation_quaternion = -p.rotation_quaternion
            last[p.name] = p.rotation_quaternion.copy()
            for c in ('location', 'rotation_quaternion'): p.keyframe_insert(c, frame=f, group=p.name)
    rig.animation_data.action = None; t = rig.animation_data.nla_tracks.new(); t.name = name; t.strips.new(name, 1, a); t.mute = True


def solo(rig, name, frame): play(rig, name, frame)


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.fps = 30; arm, (kip,), own = bring(['surfer-kip_LOD0']); make(Poses(arm, own))
    for a in own.values(): bpy.data.actions.remove(a)
    play(arm, 'Lift_Wait', 1)
