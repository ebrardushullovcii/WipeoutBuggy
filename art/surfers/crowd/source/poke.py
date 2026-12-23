"""Plays every frame of all 11 clips on the near models and looks for hair, hats and boards going through anything.
blender -b -P poke.py -- look,look   Numbers are the frames where two parts touch, and the deepest touch in cm. The approved surfer is the yardstick."""
import os, sys, json, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stage import *
from mathutils.bvhtree import BVHTree
T0 = time.time(); want = sys.argv[sys.argv.index('--') + 1].split(','); bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT, 'surfer-crowd.blend')); arm = bpy.data.objects['surfer-crowd']; CL = {a.name: int(a.frame_range[1]) - 1 for a in bpy.data.actions}; bones = [b.name for b in arm.data.bones]; rest = {b.name: np.linalg.inv(np.array(b.matrix_local)) for b in arm.data.bones}; POSE = {}
for c, n in CL.items():
    for f in range(1, n + 1): pose(arm, c, f); POSE[c, f] = np.stack([np.array(arm.pose.bones[b].matrix) @ rest[b] for b in bones])
print('POSES', len(POSE), round(time.time() - T0, 1))
with bpy.data.libraries.load(os.path.join(os.path.dirname(ROOT), 'animated', 'surfer.blend')) as (x, y): y.objects = ['surfer_LOD0']
old = y.objects[0].data
for k in want:
    o = bpy.data.objects['surfer-%s_LOD0' % k]; me = o.data; n = len(me.vertices); v = np.empty(n * 3); me.vertices.foreach_get('co', v); v = np.c_[v.reshape(-1, 3), np.ones(n)]; gi = [bones.index(g.name) for g in o.vertex_groups]; W = np.zeros((n, len(bones)))
    for q in me.vertices:
        for g in q.groups: W[q.index, gi[g.group]] = g.weight
    top = W.argmax(1); part = []
    if k == 'kip': part = ['hair' if old.materials[p.material_index].name in ('Roots', 'Sunlit locks', 'Sun gloss') else 'x' for p in old.polygons]
    else:
        for name, c in json.loads(o['part']): part += [name] * c
    G = {g: [] for g in ('hair', 'board', 'arms', 'trunk', 'face')}
    for p, q in zip(me.polygons, part):
        b = bones[top[p.vertices[0]]]
        if b == 'neck' and min(v[i][2] for i in p.vertices) > 1.29: continue      # the end of the neck is hidden inside the head
        G['hair' if q == 'hair' else 'board' if b == 'board' else 'arms' if b.startswith(('upperarm', 'forearm', 'hand')) else 'face' if b == 'head' else 'trunk'].append(tuple(p.vertices))
    # skin at the shoulder and hip always overlaps, so only pairs that should stay apart are tested
    PAIRS = [('hair', 'arms'), ('hair', 'trunk'), ('hair', 'board'), ('board', 'face'), ('board', 'trunk'), ('board', 'arms')]; out = {q: {} for q in PAIRS}
    for (c, f), M in POSE.items():
        P = np.einsum('vb,bij,vj->vi', W, M[:, :3], v, optimize=True); L = [V(x) for x in P]; T = {g: BVHTree.FromPolygons(L, G[g]) for g in G}
        for a, b in PAIRS:
            h = T[a].overlap(T[b])
            if h:
                ids = {i for x, _ in h for i in G[a][x]}; d = 0
                for i in ids:       # depth: how far a point of a is behind the surface of b
                    co, no, _, r = T[b].find_nearest(L[i], .3)
                    if co and (L[i] - co).dot(no) < 0: d = max(d, r)
                e = out[a, b].setdefault(c, [0, 0, 0]); e[0] += 1; e[2] = e[2] if e[1] >= d else f; e[1] = max(e[1], d)
    for q, r in out.items(): print('POKE', k, '%s-%s' % q, ' '.join('%s:%d/%d,%.0fcm@%d' % (c, e[0], CL[c], 100 * e[1], e[2]) for c, e in sorted(r.items())) or 'never')
print('T', round(time.time() - T0, 1))
