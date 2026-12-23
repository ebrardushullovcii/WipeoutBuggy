# What the Grown-Up does to a surfer: BOO! And he is a baby again, wrapped up to the chin in one of the blankies, with a pacifier as big as his face.
# Two clips on the shared 20-bone skeleton and one wrap skinned to it, so every look in the crowd can wear it. python run.py surfer_swaddled.py -> surfer-swaddled.blend and .glb
exec(open(__import__('os').path.dirname(__import__('os').path.abspath(__file__)) + '/kit.py', encoding='utf8').read())
_a = sys.argv; sys.argv = ['x']; NS = {'__file__': ART + '/more-weapons/source/surfers.py', '__name__': 'poses'}; exec(open(NS['__file__'], encoding='utf8').read(), NS); sys.argv = _a; pose = NS['pose']
bpy.ops.wm.open_mainfile(filepath=ART + '/surfers/surfer.blend', load_ui=False); arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); arm.animation_data_clear(); kip = next(o for o in bpy.data.objects if o.name.startswith('Kip'))
for o in list(bpy.data.objects):
    if o not in (arm, kip): bpy.data.objects.remove(o, do_unlink=True)
for a in list(bpy.data.actions): bpy.data.actions.remove(a)
materials(); new_mouth(); S = bpy.context.scene; S.render.fps = 30; COL = S.collection
# ---- the wrap. Heights and half-widths of a parcel with a surfer in it: feet, knees, hips with the arms inside, shoulders, chin
SHAPE = ((-.02, .10, .12), (.02, .20, .22), (.14, .25, .25), (.34, .31, .30), (.55, .39, .37), (.76, .43, .39), (.95, .44, .37), (1.10, .42, .33), (1.20, .36, .27), (1.27, .27, .22), (1.30, .20, .17))
def carried(z):
    # one stiff parcel that bends a little at the knees and in the middle
    both = lambda n, w: {n + '.L': w / 2, n + '.R': w / 2}
    if z > 1.02: return {'chest': 1}
    if z > .80: k = smoothstep(.80, 1.02, z); return {'chest': k, 'pelvis': 1 - k}
    if z > .40: k = smoothstep(.40, .80, z); return {'pelvis': k, **both('calf', 1 - k)}
    return both('calf', 1)
def wrap(name, reg, lite):
    b = B(); n = 10 if lite else 22; rows = [r for i, r in enumerate(SHAPE) if not lite or i in (0, 2, 5, 7, 9, 10)]; C0 = V((0, -.03, 0)); v0, f0 = len(b.v), len(b.f); G_ = []
    for z, rx, ry in rows:
        r = []
        for j in range(n):
            a = tau * j / n; k = 1 if lite else 1 + .035 * sin(z * 19 + a * 2) + .02 * sin(z * 31 - a * 3); p = C0 + V((rx * k * sin(a), -ry * k * cos(a), z)); r.append(b.vt(p, carried(z)))
        G_.append(r)
    m = len(rows)
    for i in range(m - 1):
        for j in range(n):
            u, u1 = 2 * j / n % 1, 2 * j / n % 1 + 2 / n; v = lambda k: .14 + .82 * (rows[k][0] + .02) / 1.32; b.fc([G_[i][j], G_[i][(j + 1) % n], G_[i + 1][(j + 1) % n], G_[i + 1][j]], reg, [(u, v(i)), (u1, v(i)), (u1, v(i + 1)), (u, v(i + 1))])
    b.fc(G_[0][::-1], reg, [(.5, .2)] * n); b.close(v0, f0)
    at_ = lambda a, z, o=.0: (lambda i: C0 + V(((SHAPE[i][1] + (SHAPE[i + 1][1] - SHAPE[i][1]) * t_(i, z) + o) * sin(a), -(SHAPE[i][2] + (SHAPE[i + 1][2] - SHAPE[i][2]) * t_(i, z) + o) * cos(a), z)))(max(k for k in range(len(SHAPE) - 1) if SHAPE[k][0] <= z)); t_ = lambda i, z: (z - SHAPE[i][0]) / (SHAPE[i + 1][0] - SHAPE[i][0])
    # the loose corner goes round him once and ends in a knot in front
    P_ = [at_(a, z, .012) for a, z in [(-.3 + tau * k / 9, 1.13 - .62 * k / 9) for k in range(10)]]; b.tube(P_, [(.045, .02)] * 10, 'coral', 4 if lite else 6, sm=1 if lite else 2, ws=[carried(p.z) for p in P_])
    b.bone = 'chest'; k_ = at_(-.3, 1.10, .03); b.ball(k_, (.075, .055, .065), 'coral', 6 if lite else 10, 4 if lite else 6)
    for s in (-1, 1): b.tube([k_, k_ + V((s * .10, -.05, .07)), k_ + V((s * .20, -.03, .03))], [(.02, .03), (.05, .06), (.015, .04)], 'coral', 4 if lite else 7, sm=1 if lite else 2, ends=not lite)
    if not lite: b.tube([at_(tau * j / 18, 1.265, .012) for j in range(18)], .032, 'white', 6, closed=True)
    # the pacifier hangs on the head, so it nods and sucks with him
    b.bone = 'head'
    if lite: c = V(MOUTH); b.lathe([(0, -.012), (.115, -.01), (.12, .012), (0, .015)], 'coral', 8, aim(c, (0, -1, 0))); b.ring((0, 0, 0), .062, .018, 'yellow', 8, 3, M=frame(Y, Z, X, c + V((0, -.09, 0))))
    else: pacifier(b, V(MOUTH), .30)
    return b.make(name, rig=arm, sharp=60)
def mouth():
    # where the lips of the approved face are
    g = {v.index: v.name for v in kip.vertex_groups}; P_ = [kip.matrix_world @ v.co for v in kip.data.vertices if len(v.groups) and g[max(v.groups, key=lambda a: a.weight).group] == 'head']; Q = [p for p in P_ if abs(p.x) < .05 and 1.33 < p.z < 1.40]; y = min(p.y for p in Q); return (0, y - .035, 1.365)
MOUTH = mouth()
for i in (1, 2, 3, 4, 5, 6): wrap('Extra_Swaddle_%d' % i, 'bl%d' % i, 0); wrap('Extra_Swaddle_%d_LOD1' % i, 'bl%d' % i, 1)
# ---- the clips
def ground(z=0):
    bpy.context.view_layer.update(); e = bpy.data.objects['Extra_Swaddle_1'].evaluated_get(bpy.context.evaluated_depsgraph_get()); m = e.to_mesh(); lo = min((e.matrix_world @ v.co).z for v in m.vertices); e.to_mesh_clear(); p = arm.pose.bones['pelvis']; p.location = p.location + p.bone.matrix_local.to_3x3().transposed() @ V((0, 0, z - lo))
IN = dict(     # arms behind his back, out of the way
    ua=((-.16, .12, -1), (.16, .12, -1)), fa=((.42, .22, -.80), (-.42, .22, -.80)))
def hop(f):         # hopping is all he has left. Sucks on the pacifier while he does it
    w = tau * (f - 1) / 16; air = max(0, sin(w)); k = max(0, -sin(w)); pose(arm, (10 - 16 * air + 6 * k, 7 * sin(w / 1), 0), (0, 0, 0), (2, 0, 0), (4 * k, -5 * sin(w), 0), (-10 + 12 * air - 6 * k, -9 * sin(w), 0), th=((-.05, -.05 - .30 * k, -1), (.05, -.05 - .30 * k, -1)), ca=((-.03, .06 + .34 * k, -1), (.03, .06 + .34 * k, -1)), foot=((8, 0, 0), (8, 0, 0)), **IN); ground(.42 * air)
def rockabye(f):    # on his back, rocks from side to side, and nobody comes
    w = tau * (f - 1) / 36; q = sin(w); pose(arm, (-88 + 4 * sin(2 * w), 0, 26 * q), (0, 0, 0), (5, 0, 0), (8 + 4 * sin(2 * w), 0, 0), (24 + 6 * sin(4 * w), 16 * q, 0), th=((-.05, -.10, -1), (.05, -.10, -1)), ca=((-.03, .08, -1), (.03, .08, -1)), foot=((8, 0, 0), (8, 0, 0)), **IN); ground()
for n, l, fn in (('Surfer_SwaddleHop', 17, hop), ('Surfer_SwaddleRock', 37, rockabye)):
    if arm.animation_data:
        for t_ in arm.animation_data.nla_tracks: t_.mute = True
    S.frame_set(1); clip(arm, n, l, fn, 1)
rest(arm); ch = [o for o in bpy.data.objects if o.name.startswith('Extra')]
for o in ch: print('OUT', o.name, tris(o)); o.hide_render = o.name != 'Extra_Swaddle_1'; o.hide_set(o.hide_render)
for a in bpy.data.actions: a.use_fake_user = True
if not S.world: S.world = bpy.data.worlds.new('World')
S.world.use_nodes = True; bg = S.world.node_tree.nodes['Background']; bg.inputs[0].default_value = (.6, .78, 1, 1); bg.inputs[1].default_value = .6
for n, e, r in (('Key', 3.6, (.8, 0, -.6)), ('Rim', 2, (-1, 0, .35))): l = bpy.data.lights.new(n, 'SUN'); l.energy = e; l.angle = .2; q = bpy.data.objects.new(n, l); COL.objects.link(q); q.rotation_euler = r
S.frame_end = 37; arm.animation_data.nla_tracks[0].mute = False; bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.ops.file.pack_all()
TD = {'__name__': 'tidy', '__file__': 'x'}; exec(open(os.path.join(SUPER, 'tidy.py'), encoding='utf8').read(), TD); TD['tidy_save'](ROOT + '/surfer-swaddled.blend')
for o in ch: o.hide_set(False)
for t_ in arm.animation_data.nla_tracks: t_.mute = False
bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in [arm] + ch]
bpy.ops.export_scene.gltf(filepath=ROOT + '/surfer-swaddled.glb', export_format='GLB', use_selection=True, export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_image_format='AUTO'); print('OUT saved surfer-swaddled')
