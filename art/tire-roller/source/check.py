"""Loads a finished .blend and its .glb again and compares them, and compares both with the coast's file and with the crowd: check.py -- Coast | Desert | Dam      (build.py for that map and for Coast first)
Also measures: triangles, weights, whether the loops close, whether anything sinks into the ground, and where the wheel is on the frames that the README names."""
import os; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py')).read())
WHERE = ARGS[0]; F = lambda w: 'tire-roller' + {'Coast': '', 'Desert': '-desert', 'Dam': '-dam'}[w]; D = bpy.data; bad = []; LIMIT = (14000, 5000, 1700, 670)
arm_ = lambda: next(o for o in D.objects if o.type == 'ARMATURE'); short = lambda n: n.split('.')[0].split('_surfer-crowd')[0]
def act(a, name, f):
    a.animation_data_create(); a.animation_data.use_nla = False; x = next(q for q in D.actions if short(q.name) == name); a.animation_data.action = x; a.animation_data.action_slot = x.slots[0]
    for p in a.pose.bones: p.matrix_basis = I4.copy()
    bpy.context.scene.frame_set(int(f + x.frame_range[0] - 1)); bpy.context.view_layer.update()
def points(o): e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = e.to_mesh(); r = [o.matrix_world @ v.co for v in m.vertices]; e.to_mesh_clear(); return r
box = lambda P: [f(p[i] for p in P) for i in range(3) for f in (min, max)]; gap = lambda p, q: max(abs(x - y) for a, b in zip(p, q) for x, y in zip(a, b))
def read(path):
    bpy.ops.wm.open_mainfile(filepath=path, load_ui=False); a = arm_(); C = {x.name: tuple(x.frame_range) for x in D.actions}; P = {}
    for n, (_, k) in C.items():
        if n.startswith('Tire'):
            for f in range(1, int(k) + 1, 3): act(a, n, f); P[n, f] = [b.matrix.copy() for b in a.pose.bones]
    return {b.name: (b.parent.name if b.parent else '', b.matrix_local.copy()) for b in a.data.bones}, C, sorted(o.name for o in D.objects if o.type == 'MESH'), P
crowd = read(ART + '/surfers/crowd/surfer-crowd.blend'); coast = read(ROOT + '/%s.blend' % F('Coast')); own = read(ROOT + '/%s.blend' % F(WHERE))
if list(crowd[0]) != list(own[0]) or any(crowd[0][b][0] != own[0][b][0] or gap(crowd[0][b][1], own[0][b][1]) > 1e-5 for b in own[0]): bad.append('skeleton differs from the crowd')
if coast[1] != own[1] or coast[2] != own[2] or any(gap(a, b) > 1e-4 for k in coast[3] for a, b in zip(coast[3][k], own[3][k])): bad.append('clips, names or poses differ from the coast')
A = arm_(); M = {o.name: o for o in D.objects if o.type == 'MESH'}; T_ = {n: tris(o) for n, o in M.items()}; [o.hide_set(False) for o in M.values()]
for d in range(4):
    t = T_['surfer-tire_LOD%d' % d] + T_.get('surfer-tire-dizzy_LOD%d' % d, 0); print('RESULT', WHERE, 'LOD%d' % d, T_['surfer-tire_LOD%d' % d], 'with spiral eyes', t, 'wheel alone', T_['tire_loose_LOD%d' % d])
    if T_['surfer-tire_LOD%d' % d] > LIMIT[d]: bad.append('too many triangles LOD%d' % d)
for n, o in M.items():
    w = [[g.weight for g in v.groups if g.weight > 0] for v in o.data.vertices]
    if 'loose' not in n and (max(map(len, w)) > 4 or min(map(sum, w)) < .99): bad.append('weights ' + n)
    if any(not -.001 <= q <= 1.001 for x in o.data.uv_layers.active.data for q in x.uv): bad.append('UVs outside the picture ' + n)
if len({m.name for o in M.values() for m in o.data.materials}) != 1: bad.append('materials')
if any(not i.packed_file for i in D.images if i.type == 'IMAGE' and i.size[0]): bad.append('pictures not packed')
W = {}; o = M['surfer-tire_LOD1']; gb = o.vertex_groups['board'].index; isw = [any(g.group == gb and g.weight > .5 for g in v.groups) for v in o.data.vertices]
for n, (_, k) in own[1].items():
    k = int(k); low = [9, 9]
    for f in sorted({1, k // 2, k} | set(range(1, k + 1, 4))):
        act(A, n, f); P = points(o); W[n, f] = box(P); low = [min(low[0], min(p.z for p, q in zip(P, isw) if q)), min(low[1], min(p.z for p, q in zip(P, isw) if not q))]
    j = max(abs(x - y) for x, y in zip(W[n, 1], W[n, k])); print('RESULT', n, k, 'frames, lowest point of wheel %.3f and of him %.3f m, last frame against first %.3f m' % (*low, j))
    if n in LOOPED and j > .003: bad.append('loop %s jumps %.3f' % (n, j))
    if min(low) < (-.16 if (WHERE, n) == ('Dam', 'Tire_Down') else -.07):      # the drum lands on its open side, and its foam gets squashed
        bad.append('%s sinks in %.3f' % (n, min(low)))
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps = 30; bpy.ops.import_scene.gltf(filepath=WORK + '/%s.glb' % F(WHERE)); A = arm_(); M = {o.name: o for o in D.objects if o.type == 'MESH'}; worst = 0
for n, t in T_.items():
    if n not in M: bad.append('missing ' + n)
    elif abs(tris(M[n]) - t) > 4: bad.append('triangles %s %d %d' % (n, t, tris(M[n])))
if sorted(b.name for b in A.data.bones) != sorted(own[0]): bad.append('bones differ')
have = {short(a.name) for a in D.actions}; bad += ['clip lost ' + c for c in own[1] if c not in have]
for (c, f), b in W.items():
    if c in have and f % 8 in (0, 1): act(A, c, f); worst = max(worst, max(abs(x - y) for x, y in zip(b, box(points(M['surfer-tire_LOD1'])))))
if worst > .02: bad.append('pose differs %.3f' % worst)
print('CHECK', WHERE, len(T_), 'meshes,', len(own[0]), 'bones,', len(own[3]), 'poses compared, .glb against .blend %.4f m,' % worst, 'FAILED %s' % bad if bad else 'PASSED')
