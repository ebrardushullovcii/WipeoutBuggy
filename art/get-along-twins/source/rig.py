"""Moves for two bodies in one shirt, worked out with plain matrices. Needs base.py.
A pose is a dictionary bone -> D, the movement of that bone from its rest place, in the space of one body. The pair stands at x = +0.5 (left) and -0.5 (right).
The three bones of the arm inside the shirt hold the edge in the middle. They get the same movement in the pair's space for both, and that is why the shirt never opens."""
import json
BONES = {}; ORDER = []; GLUED = []


def learn(arm):
    # Blender ignores the place of a bone that is glued to the one before it. The rest pose stays exactly the same
    GLUED.extend(b.name for b in arm.data.bones if b.use_connect); bpy.context.view_layer.objects.active = arm; arm.hide_set(False); arm.hide_viewport = False; bpy.ops.object.mode_set(mode='EDIT')
    for b in arm.data.edit_bones:
        if b.name.split('.')[0] in ('upperarm', 'forearm', 'hand'): b.use_connect = False
    bpy.ops.object.mode_set(mode='OBJECT')
    todo = [b for b in arm.data.bones if not b.parent]
    while todo:
        b = todo.pop(0); todo += list(b.children); ORDER.append(b.name); BONES[b.name] = dict(up=b.parent.name if b.parent else None, M=b.matrix_local.copy(), h=b.head_local.copy(), t=b.tail_local.copy())


def fk(R, at=(0, 0, 0), extra=None):
    """R: bone -> turn in the world. A bone left out follows its parent. extra: bone -> finished movement."""
    D = {}
    for n in ORDER:
        b = BONES[n]; P = D[b['up']] if b['up'] else I4
        if extra and n in extra: D[n] = extra[n]; continue
        if n not in R: D[n] = P.copy(); continue
        p = P @ b['h'] + (V(at) if n == 'pelvis' else V((0, 0, 0))); D[n] = Matrix.Translation(p) @ R[n].to_4x4() @ Matrix.Translation(-b['h'])
    return D


def to(n, d, R0): b = BONES[n]; q = R0 @ (b['t'] - b['h']); return q.rotation_difference(R0 @ V(d)).to_matrix() @ R0


def pose(body=(0, 0, 0), at=(0, 0, 0), spine=(0, 0, 0), chest=(0, 0, 0), head=(0, 0, 0), ua=None, fa=None, th=None, ca=None, foot=((0, 0, 0), (0, 0, 0)), hand=None, drop=True):
    """The same words as in ../../new-enemies/source/moves.py. Right side first, limb directions in his own space."""
    R0 = E3(*body); C = R0 @ E3(*chest); R = dict(pelvis=R0, spine=R0 @ E3(*spine), chest=C, neck=C @ E3(*(k * .4 for k in head)), head=C @ E3(*head))
    for k, s in enumerate('RL'):
        for a, n in ((ua, 'upperarm.'), (fa, 'forearm.'), (th, 'thigh.'), (ca, 'calf.')):
            if a: R[n + s] = to(n + s, a[k], R0)
        if hand: R['hand.' + s] = (R['forearm.' + s] if fa else R0) @ E3(*hand[k])
        R['foot.' + s] = R0 @ E3(*foot[k])
    D = fk(R, at); return ground(D) if drop else D


# the light body measures the ground
SKIN = {}
def light(ob):
    me = ob.data; names = [g.name for g in ob.vertex_groups]; keep = []
    for v in me.vertices:
        w = {names[g.group]: g.weight for g in v.groups if g.weight > .01}
        if w.get('board', 0) > .5: continue
        keep.append((v.co.copy(), w))
    SKIN['co'] = np.array([[*c, 1] for c, _ in keep]); SKIN['w'] = np.zeros((len(keep), len(ORDER)))
    for i, (_, w) in enumerate(keep):
        t = sum(w.values())
        for n, q in w.items(): SKIN['w'][i, ORDER.index(n)] = q / t
    SKIN['no'] = np.array([sum(w.get(n + s, 0) for n in ('upperarm.', 'forearm.', 'hand.') for s in 'LR') < .5 for _, w in keep])


def lowest(D, arms=False):
    M = np.array([[list(r) for r in D[n]] for n in ORDER]); p = np.einsum('vb,bij,vj->vi', SKIN['w'], M, SKIN['co']); return float((p if arms else p[SKIN['no']])[:, 2].min())


def moved(D, v): T_ = Matrix.Translation(V(v)); return {n: T_ @ m for n, m in D.items()}
def ground(D, h=0): return moved(D, (0, 0, h - lowest(D)))
def lay(D, h=0): return moved(D, (0, 0, h - lowest(D, True)))


def reach_to(D, s, target, pole=(0, .35, -1)):
    """Hand to a point, elbow in between."""
    D = dict(D); u, f, h = (BONES[n + s] for n in ('upperarm.', 'forearm.', 'hand.')); S = D['clavicle.' + s] @ u['h']; a = (u['t'] - u['h']).length; b = (f['t'] - f['h']).length + .075; d = V(target) - S; L = min(d.length, (a + b) * .998); w = d.normalized(); x = (a * a - b * b + L * L) / (2 * L); q = V(pole); q = (q - w * q.dot(w)).normalized(); E = S + w * x + q * sqrt(max(0, a * a - x * x)); H = S + w * L
    def put(b, p, d_): r = (b['t'] - b['h']).rotation_difference(d_).to_matrix(); return Matrix.Translation(p) @ r.to_4x4() @ Matrix.Translation(-b['h'])
    D['upperarm.' + s] = put(u, S, E - S); D['forearm.' + s] = put(f, E, H - E); e = D['forearm.' + s] @ f['t']; D['hand.' + s] = put(h, e, w); return D


GRIP_ = V((.415, -.300, 1.0))
def hold_board(D, d=(0, 0, 0), r=(0, 0, 0)):
    """The board follows the left hand."""
    p = D['hand.L'] @ GRIP_; D = dict(D); D['board'] = Matrix.Translation(p + V(d)) @ E3(*r).to_4x4() @ Matrix.Translation(-GRIP_); return D


def mean(A, B, t=.5):
    a, b = A.to_quaternion(), B.to_quaternion(); b = -b if a.dot(b) < 0 else b; return a.slerp(b, t).to_matrix()


def shared(DL, DR, push=None):
    """The edge of the shirt hangs in the middle between the two. push: how much each of its three points moves on top of that."""
    O = V((HALF, 0, 0)); out = {}
    for (arm, z), bone in zip(SEAM, ('chest', 'spine', 'pelvis')):
        s = V((0, 0, z)); L = Matrix.Translation(O) @ DL[bone] @ Matrix.Translation(-O); Q = Matrix.Translation(-O) @ DR[bone] @ Matrix.Translation(O); p = (L @ s + Q @ s) / 2; r = mean(L, Q)
        if bone == 'pelvis':       # the hem follows the four knees a little
            k = [a['thigh.' + n] @ BONES['thigh.' + n]['t'] - (a['pelvis'] @ BONES['thigh.' + n]['t']) for a in (DL, DR) for n in 'LR']; p += sum(k, V((0, 0, 0))) / 4 * .45
        if push: p += V(push.get(arm, (0, 0, 0)))
        out[arm] = Matrix.Translation(p) @ r.to_4x4() @ Matrix.Translation(-s)
    DL, DR = dict(DL), dict(DR); o = Matrix.Translation(O)
    for arm, M in out.items(): DL[arm + 'R'] = o.inverted() @ M @ o; DR[arm + 'L'] = o @ M @ o.inverted()
    if 'board' not in DL: DL['board'] = I4.copy()
    return DL, DR


def basis(D):
    """From movements to what is keyed."""
    out = {}
    for n in ORDER:
        b = BONES[n]; P = D[b['up']] if b['up'] else I4; out[n] = (b['M'].inverted() @ P.inverted() @ D[n] @ b['M']).decompose()
    return out


def write(name, frames):
    """One action from a list of poses. Channels that never move get a single key."""
    a = bpy.data.actions.new(name); a.use_fake_user = True; sl = a.slots.new('OBJECT', 'surfer-crowd'); st = a.layers.new('Layer').strips.new(type='KEYFRAME'); bag = st.channelbag(sl, ensure=True); K = [basis(D) for D in frames]; n = len(K); fr = np.arange(1, n + 1, dtype='f')
    for b in ORDER:
        g = bag.groups.new(b); q = [k[b][1].copy() for k in K]
        for i in range(1, n):
            if q[i - 1].dot(q[i]) < 0: q[i].negate()
        for path, rows in (('location', [k[b][0] for k in K]), ('rotation_quaternion', q), ('scale', [(1, 1, 1)] * n)):
            A = np.array([list(r) for r in rows], dtype='f')
            if path == 'location' and np.abs(A).max() < 2e-5: A[:] = 0
            for i in range(A.shape[1]):
                fc = bag.fcurves.new('pose.bones["%s"].%s' % (b, path), index=i); fc.group = g; col = A[:, i]; still = float(np.ptp(col)) < 1e-6; m = 1 if still else n; fc.keyframe_points.add(m); fc.keyframe_points.foreach_set('co', np.stack([fr[:m], col[:m]], 1).ravel()); fc.keyframe_points.foreach_set('interpolation', [bpy.types.Keyframe.bl_rna.properties['interpolation'].enum_items['LINEAR'].value] * m); fc.update()
    a.use_frame_range = True; a.frame_start = 1; a.frame_end = n; return a


CLIPS = {}
def crowd_clip(name, file=None):
    """One of the crowd's own clips as movements, frame by frame."""
    if name in CLIPS: return CLIPS[name]
    if name not in bpy.data.actions:
        with bpy.data.libraries.load(file) as (a, b): b.actions = [name]
    a = bpy.data.actions[name]; k = ARM.animation_data_create(); k.use_nla = False; k.action = a; k.action_slot = a.slots[0]; out = []
    for p in ARM.pose.bones: p.matrix_basis = I4.copy()
    for f in range(1, int(a.frame_range[1]) + 1):
        bpy.context.scene.frame_set(f)
        for n in GLUED: ARM.pose.bones[n].location = (0, 0, 0)          # these keys do nothing in the crowd's files
        bpy.context.view_layer.update(); out.append({p.name: p.matrix @ p.bone.matrix_local.inverted() for p in ARM.pose.bones})
    k.action = None; CLIPS[name] = out; return out
