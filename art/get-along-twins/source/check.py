"""Checks a finished file.  python check.py -- coast | desert | dam | clips
Measures how far the two halves of the shirt are apart in every clip, whether loops close and whether feet go through the ground, compares the skeleton with the crowd's, and loads the .glb again."""
import os, sys
import numpy as np
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf8').read())
WHAT = ARGS[0]; D = bpy.data; bad = []; NAME = 'twins-crowd-clips' if WHAT == 'clips' else 'twins-' + WHAT; LOOPS = ('Twin_Run', 'Twin_Fight', 'Twin_DragLeft', 'Twin_DragRight')
def rig_(): return next(o for o in D.objects if o.type == 'ARMATURE')
bpy.ops.wm.open_mainfile(filepath=ART + '/surfers/crowd/surfer-crowd.blend', load_ui=False); CROWD = {b.name: b.matrix_local.copy() for b in rig_().data.bones}
bpy.ops.wm.open_mainfile(filepath=ROOT + '/%s.blend' % NAME, load_ui=False); A = rig_(); S = bpy.context.scene
if {b.name for b in A.data.bones} != set(CROWD) or max((b.matrix_local - CROWD[b.name]).to_translation().length for b in A.data.bones) > 1e-5: bad.append('skeleton differs')
for o in D.objects: o.hide_viewport = False; o.hide_set(False)
def act(a, f):
    k = A.animation_data_create(); k.use_nla = False
    if k.action is not a: k.action = a; k.action_slot = a.slots[0]
    S.frame_set(int(f)); bpy.context.view_layer.update()
def points(o): m = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); p = np.empty(len(m.vertices) * 3, 'f'); m.vertices.foreach_get('co', p); return p.reshape(-1, 3).copy()
def find(a): return next((x for x in D.actions if x.name.split('.')[0].split('_surfer-crowd')[0] == a), None)
T0 = {o.name: tris(o) for o in D.objects if o.type == 'MESH'}; levels = sorted({n[-1] for n in T0}); edge = {}
for n in T0:      # points on the edge, in the same order on both sides
    s = 1 if 'left' in n else -1; P = np.array([v.co for v in D.objects[n].data.vertices]); i = np.where(np.abs(P[:, 0] + s * HALF) < 1e-5)[0]; edge[n] = i[np.lexsort((np.round(P[i, 2], 4), np.round(P[i, 1], 4)))]
for l in levels:
    a, b = ('twin-%s_LOD%s' % (w, l) for w in SIDE)
    if len(edge[a]) != len(edge[b]): bad.append('edges differ at LOD' + l)
    P, Q = (np.array([v.co for v in D.objects[n].data.vertices])[edge[n]] for n in (a, b)); print('RESULT edge at LOD%s: %d points, at rest %.6f m apart' % (l, len(P), np.abs(P[:, 1:] - Q[:, 1:]).max()))
worst = {}; under = {}; pairs = sorted({a.name[:-2] for a in D.actions}); look = levels if WHAT != 'clips' else levels[:1]; sample = {}
for c in pairs:
    a, b = D.actions[c + '_L'], D.actions[c + '_R']; n = int(a.frame_range[1])
    if n != int(b.frame_range[1]): bad.append('length ' + c)
    G = {}
    for who, x, s in (('left', a, 1), ('right', b, -1)):
        for f in sorted({*range(1, n + 1, 2 if WHAT != 'clips' else 4), n}):
            act(x, f)
            for l in look: p = points(D.objects['twin-%s_LOD%s' % (who, l)]); G[who, f, l] = p; under[c] = min(under.get(c, 9), float(p[:, 2].min()))
            if f in (1, n): sample[x.name, f] = G[who, f, look[0]]
    for (who, f, l), p in G.items():
        if who == 'left': q = G['right', f, l]; e = p[edge['twin-left_LOD' + l]] + (HALF, 0, 0) - (q[edge['twin-right_LOD' + l]] - (HALF, 0, 0)); worst[c] = max(worst.get(c, 0), float(np.linalg.norm(e, axis=1).max()))
    if c in LOOPS:
        for who in SIDE:
            g = float(np.abs(G[who, 1, look[0]] - G[who, n, look[0]]).max())
            if g > .002: bad.append('loop %s jumps %.3f' % (c, g))
print('RESULT widest gap in the shirt %.5f m' % max(worst.values()), 'in', max(worst, key=worst.get)); print('RESULT lowest points', {k: round(v, 2) for k, v in sorted(under.items(), key=lambda a: a[1])[:12]})
if max(worst.values()) > .002: bad.append('gap ' + str({k: round(v, 3) for k, v in worst.items() if v > .002}))
if WHAT != 'clips':
    names = {a.name for a in D.actions}; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps = 30; bpy.ops.import_scene.gltf(filepath=ROOT + '/%s.glb' % NAME); A = rig_(); S = bpy.context.scene; M = {o.name: o for o in D.objects if o.type == 'MESH'}
    for n, t in T0.items():
        if n not in M or abs(tris(M[n]) - t) > 4: bad.append('GLB mesh ' + n)
    if {b.name for b in A.data.bones} != set(CROWD): bad.append('GLB bones')
    off = 0
    for (n, f), p in sample.items():
        x = find(n)
        if not x: bad.append('GLB clip lost ' + n); continue
        act(x, f + x.frame_range[0] - 1); q = points(M['twin-%s_LOD0' % ('left' if n.endswith('_L') else 'right')]); off = max(off, float(max(np.abs(p.min(0) - q.min(0)).max(), np.abs(p.max(0) - q.max(0)).max())))
    print('RESULT GLB poses differ by at most %.4f m' % off); off > .01 and bad.append('GLB poses')
print('RESULT', NAME, T0, len(pairs), 'pairs of clips'); print('RESULT PROBLEMS', bad)
