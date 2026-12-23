# What Slip and slide does to a surfer: he gets a start number and finds himself on a coffin, or doing the camel spin of his life.
# Three clips on the shared 20-bone skeleton and a race bib skinned to it, so every look in the crowd can wear it. python run.py surfer_bob.py -> surfer-bob.blend and .glb
exec(open(__import__('os').path.dirname(__import__('os').path.abspath(__file__)) + '/slip_and_slide.py', encoding='utf8').read())
_a = sys.argv; sys.argv = ['x']; NS = {'__file__': ART + '/more-weapons/source/surfers.py', '__name__': 'poses'}; exec(open(NS['__file__'], encoding='utf8').read(), NS); sys.argv = _a; pose = NS['pose']
bpy.ops.wm.open_mainfile(filepath=ART + '/surfers/surfer.blend', load_ui=False); arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); arm.animation_data_clear(); kip = next(o for o in bpy.data.objects if o.name.startswith('Kip'))
for o in list(bpy.data.objects):
    if o not in (arm, kip): bpy.data.objects.remove(o, do_unlink=True)
for a in list(bpy.data.actions): bpy.data.actions.remove(a)
materials(); new_mouth(); S = bpy.context.scene; S.render.fps = 30; COL = S.collection
# ---- the bib: a band that follows the widest of the six looks at every point, so it fits them all
C0, NA, ZS = V((0, -.03, 0)), 28, (.87, .93, .98, 1.04, 1.10, 1.15)
def torso_shape():
    with bpy.data.libraries.load(ART + '/surfers/crowd/surfer-crowd.blend') as (x, y): y.objects = [n for n in x.objects if n.endswith('_LOD0')]
    W_ = [[0] * NA for _ in ZS]
    for o in y.objects:
        g = {v.index: v.name for v in o.vertex_groups}
        for v in o.data.vertices:
            n = g[max(v.groups, key=lambda a: a.weight).group] if len(v.groups) else ''; p = o.matrix_world @ v.co - C0
            if n not in ('spine', 'chest', 'pelvis') and not n.startswith('clavicle') or not .84 < p.z < 1.21: continue
            for i, z in enumerate(ZS):
                if abs(p.z - z) < .040: j = round(math_atan(p.x, -p.y) / tau * NA) % NA; W_[i][j] = max(W_[i][j], (p.x ** 2 + p.y ** 2) ** .5)
    for o in y.objects:
        if o.users == 0 or not o.users_collection: bpy.data.objects.remove(o)
    for r in W_:
        for j in range(NA):
            if r[j] == 0: k = [r[(j + d) % NA] for d in (-3, -2, -1, 1, 2, 3) if r[(j + d) % NA] > 0]; r[j] = sum(k) / len(k) if k else .17
    cap = [.215 - .035 * abs(cos(tau * j / NA)) for j in range(NA)]; W_ = [[min(k, cap[j]) for j, k in enumerate(r)] for r in W_]
    for _ in range(2): W_ = [[max(r[j] * .985, .5 * r[j] + .25 * (r[j - 1] + r[(j + 1) % NA])) for j in range(NA)] for r in W_]
    return W_
math_atan = lambda x, y: atan2(x, y) % tau
SHAPE = torso_shape()
def bib(name, lite):
    b = B(); st = 2 if lite else 1; js = list(range(0, NA, st)); zs = [0, 2, 5] if lite else range(len(ZS)); wt = lambda z: (lambda k: {'chest': 1} if k >= 1 else {'spine': 1} if k <= 0 else {'spine': 1 - k, 'chest': k})(smoothstep(.90, 1.10, z))
    def pt(i, j):
        a = tau * j / NA; side = abs(sin(a)); z = ZS[i] - (.115 * smoothstep(.55, .95, side) * (i / (len(ZS) - 1))); r = SHAPE[i][j % NA] + .020; return C0 + V((r * sin(a), -r * cos(a), z))
    G = [[pt(i, j) for j in js] for i in zs]; m = len(js); q = NA // st // 4
    v0, f0 = len(b.v), len(b.f); I = [[b.vt(p, wt(p.z)) for p in r] for r in G]
    for i in range(len(G) - 1):
        for j in range(m):
            k = (j + 1) % m; f = (j / m) % 1; front, back = f < .19 or f >= .81, .31 <= f < .69
            if front or back:     # the print is projected straight on, so the number stays a number
                u = lambda p: max(0, min(1, .5 + (1 if front else -1) * p.x / .37)); Q = [(i, j), (i, k), (i + 1, k), (i + 1, j)]; b.fc([I[x][y] for x, y in Q], 'bib', [(u(G[x][y]), max(0, min(1, (G[x][y].z - ZS[0]) / (ZS[-1] - ZS[0])))) for x, y in Q])
            else: b.fc([I[i][j], I[i][k], I[i + 1][k], I[i + 1][j]], 'blue')
    b.close(v0, f0)
    if not lite:
        for r in (G[0], G[-1]): b.tube([p + (p - C0 - Z * p.z).normalized() * .002 for p in r], .010, 'gold', 5, closed=True, ws=[wt(p.z) for p in r])
    for s in (-1, 1): f, k = pt(5, 3 * s % NA), pt(5, (NA // 2 - 3 * s) % NA); b.bone = 'chest'; b.tube([f, f.lerp(k, .25) + Z * .085 + X * s * .015, f.lerp(k, .7) + Z * .085 + X * s * .015, k], [(.034, .011)] * 4, 'blue', 4 if lite else 6, sm=0 if lite else 3, up=Z)
    return b.make(name, rig=arm, sharp=60)
bib('Extra_Bib', 0); bib('Extra_Bib_LOD1', 1)
# ---- the clips
def ground():
    bpy.context.view_layer.update(); e = kip.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = e.to_mesh(); z = min((e.matrix_world @ v.co).z for v in m.vertices); e.to_mesh_clear(); p = arm.pose.bones['pelvis']; p.location = p.location + p.bone.matrix_local.to_3x3().transposed() @ V((0, 0, -z))
s_, c_ = sin, cos
def ride(f):        # both arms up, best day of his life. Root where he sits
    w = tau * (f - 1) / 24; q = s_(w)
    pose(arm, (-12 + 5 * s_(2 * w), 9 * q, 0), (0, .06, -.58 + .06 * abs(s_(2 * w))), (-5, 5 * q, 0), (-8, 6 * q, 5 * q), (-10 + 7 * s_(2 * w), -10 * q, 6 * q), ua=((-.84, -.06, .60 + .18 * s_(2 * w)), (.84, -.06, .60 - .18 * s_(2 * w))), fa=((-.50 + .30 * s_(4 * w), -.10, 1), (.50 + .30 * s_(4 * w), -.10, 1)),
         th=((-.42, -.92, .22), (.42, -.92, .22)), ca=((-.05, -.62, -.78), (.05, -.62, -.78)), foot=((-10, 0, -14), (-10, 0, 14)))
def cling(f):       # the other kind of passenger: leans back as far as he can, one hand on his head and one on the coffin
    w = tau * (f - 1) / 24; q = s_(w); j = s_(6 * w)
    pose(arm, (-30 + 4 * s_(2 * w), 8 * q, 0), (0, .10, -.56 + .05 * abs(s_(2 * w))), (-4, 4 * q, 0), (4, 5 * q, 0), (16 + 3 * j, -8 * q, 10 * q), ua=((-.90, -.05, .44), (.86, .10, -.46)), fa=((.52, -.02, .86), (.62, .10, -.62)), hand=((0, 70, 0), (0, 0, 0)),
         th=((-.30, -.80, .52 + .06 * j), (.30, -.80, .52 - .06 * j)), ca=((-.16, -.95, .10), (.16, -.95, .10)), foot=((-34, 0, -10), (-34, 0, 10)))
def camel(f):       # figure skating: flat as a table, one leg behind him, arms like a propeller. One full turn
    t = (f - 1) / 24; w = tau * t; R0 = Euler([radians(a) for a in (76 + 4 * s_(2 * w), 5 * s_(w), 0)]).to_matrix(); dn = lambda x, y, z: tuple(R0.transposed() @ V((x, y, z)).normalized())
    pose(arm, (76 + 4 * s_(2 * w), 5 * s_(w), 360 * t), (0, 0, 0), (-6, 0, 0), (-10, 0, 0), (-50 + 5 * s_(2 * w), 0, 10 * s_(w)), ua=((-.98, .02, .10 + .16 * s_(2 * w)), (.98, .02, .10 - .16 * s_(2 * w))), fa=((-.96, -.10, .16 + .22 * s_(2 * w - .6)), (.96, -.10, .16 - .22 * s_(2 * w - .6))),
         th=(dn(.02, .02, -1), (.14, .34 + .06 * s_(2 * w), -.94)), ca=(dn(.02, .10, -1), (.08, .46 + .08 * s_(2 * w - .5), -.90)), foot=((-76, 0, 0), (52, 0, 0))); ground()
for n, fn in (('Surfer_BobRide', ride), ('Surfer_BobCling', cling), ('Surfer_CamelSpin', camel)):
    if arm.animation_data:
        for t_ in arm.animation_data.nla_tracks: t_.mute = True
    S.frame_set(1); clip(arm, n, 25, fn, 1)
rest(arm); ch = [o for o in bpy.data.objects if o.name.startswith('Extra')]
for o in ch: print('OUT', o.name, tris(o)); o.hide_render = o.name.endswith('LOD1'); o.hide_set(o.hide_render)
for a in bpy.data.actions: a.use_fake_user = True
if not S.world: S.world = bpy.data.worlds.new('World')
S.world.use_nodes = True; bg = S.world.node_tree.nodes['Background']; bg.inputs[0].default_value = (.6, .78, 1, 1); bg.inputs[1].default_value = .6
for n, e, r in (('Key', 3.6, (.8, 0, -.6)), ('Rim', 2, (-1, 0, .35))): l = bpy.data.lights.new(n, 'SUN'); l.energy = e; l.angle = .2; q = bpy.data.objects.new(n, l); COL.objects.link(q); q.rotation_euler = r
S.frame_end = 25; arm.animation_data.nla_tracks[0].mute = False; bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.ops.file.pack_all()
TD = {'__name__': 'tidy', '__file__': 'x'}; exec(open(os.path.join(SUPER, 'tidy.py'), encoding='utf8').read(), TD); TD['tidy_save'](ROOT + '/surfer-bob.blend')
for o in ch: o.hide_set(False)
bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in [arm] + ch]
bpy.ops.export_scene.gltf(filepath=ROOT + '/surfer-bob.glb', export_format='GLB', use_selection=True, export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_image_format='AUTO'); print('OUT saved surfer-bob')
