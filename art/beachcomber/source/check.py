"""Checks a finished file: check.py coast | desert | dam. Skeleton, triangles, picture coordinates, loops, ground, hands, the crowd's and all weapons' clips, and the .glb read back in."""
import os; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf8').read())
import numpy as np
WHERE = ARGS[0]; NAME = 'beachcomber' + ('' if WHERE == 'coast' else '-' + WHERE); D = bpy.data; bad = []; LIMIT = (14000, 5000, 1700, 670)
def points(o): e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = e.to_mesh(); a = np.empty(len(m.vertices) * 3, 'f'); m.vertices.foreach_get('co', a); e.to_mesh_clear(); M = np.array(o.matrix_world); return a.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
def play(arm, a, f): arm.animation_data.use_nla = False; arm.animation_data.action = a; arm.animation_data.action_slot = a.slots[0]; bpy.context.scene.frame_set(int(f)); bpy.context.view_layer.update()
def rests(arm): return {b.name: (b.parent.name if b.parent else '', b.matrix_local.copy()) for b in arm.data.bones}
start(WHERE.capitalize()); crowd = rests(ARM); crowd_clips = [a.name for a in D.actions]
bpy.ops.wm.open_mainfile(filepath=ROOT + '/%s.blend' % NAME, load_ui=False); A = next(o for o in D.objects if o.type == 'ARMATURE'); mine = rests(A); M = {o.name: o for o in D.objects if o.type == 'MESH'}
for o in M.values(): o.hide_viewport = False; o.hide_set(False)
if set(crowd) != set(mine) or any(crowd[n][0] != mine[n][0] or max(abs(x) for r in crowd[n][1] - mine[n][1] for x in r) > 1e-4 for n in crowd): bad.append('skeleton differs from the crowd')
for d in range(4):
    g = lambda n: tris(M['%s_LOD%d' % (n, d)]) if '%s_LOD%d' % (n, d) in M else 0; body = g('surfer-beachcomber'); s = [g('sack_%d' % k) for k in (1, 2, 3, 4)]; full = body + max(max(s), g('sack_burst')) + max(g('spoon_neck'), g('spoon_hand')) + g('lamp_on')
    print('RESULT LOD%d body %d sacks %s burst %d spoon %d %d lamp %d, everything %d of %d' % (d, body, s, g('sack_burst'), g('spoon_neck'), g('spoon_hand'), g('lamp_on'), full, LIMIT[d])); full > LIMIT[d] and bad.append('LOD%d has %d triangles' % (d, full))
for n, o in M.items():
    u = np.empty(len(o.data.loops) * 2, 'f'); o.data.uv_layers[0].data.foreach_get('uv', u); (u.min() < 0 or u.max() > 1) and print('RESULT uv', n, u.reshape(-1, 2).min(0), u.reshape(-1, 2).max(0), o.data.vertices[o.data.loops[int(np.argmax(np.abs(u - .5))) // 2].vertex_index].co); (u.min() < 0 or u.max() > 1) and bad.append('picture coordinates ' + n); len(o.data.materials) != 1 and bad.append('materials ' + n); max(len([g for g in v.groups if g.weight > 0]) for v in o.data.vertices) > 4 and bad.append('more than 4 bones ' + n)
body, sk = M['surfer-beachcomber_LOD1'], M['sack_4_LOD1']; names = {g.index: g.name for g in body.vertex_groups}; main = [names[max(v.groups, key=lambda g: g.weight).group] for v in body.data.vertices]; own = np.array([n != 'board' for n in main]); CL = {a.name: int(a.frame_range[1]) for a in D.actions}; keep = {}
for c, n in CL.items():
    low = {'body': (9, 0), 'detector': (9, 0), 'sack': (9, 0)}; gap = 0
    for f in range(1, n + 1, 3 if n > 12 else 1):
        play(A, D.actions[c], f); p = points(body); keep[c, f] = p; s = points(M['sack_burst_LOD1'] if c == 'Comb_Burst' and f >= 18 else sk)
        for k, q in (('body', p[own]), ('detector', p[~own]), ('sack', s)): low[k] = min(low[k], (round(float(q[:, 2].min()), 3), f))
        gap = max(gap, max((A.pose.bones['hand.' + s_].matrix.translation - A.pose.bones['forearm.' + s_].tail).length for s_ in 'RL'))
    play(A, D.actions[c], n); e = points(body); play(A, D.actions[c], 1); jump = float(np.abs(points(body) - e).max()); c in ('Comb_Run', 'Comb_Flee') and jump > .003 and bad.append('loop %s jumps %.3f' % (c, jump)); print('RESULT', c, n, 'lowest', low, 'hand off the arm %.3f' % gap); (gap > .03 or low['body'][0] < (-.25 if c == 'Comb_Burst' else -.03) or low['detector'][0] < -.06) and bad.append('%s: ground or hands' % c)
# the crowd's clips and the weapons' clips are made for the same bones
n = 0
for f in ('surfers/crowd/surfer-crowd', 'more-weapons/surfer-actions', 'super-weapons/surfer-super', 'last-weapons/surfer-last'):
    with D.libraries.load(ART + '/' + f + '.blend') as (a, b): b.actions = [x for x in a.actions if x.startswith('Surfer_') or f.endswith('crowd')]
    for a in b.actions:
        n += 1; miss = {c.data_path.split('"')[1] for c in curves(a) if '"' in c.data_path} - set(mine); miss and bad.append('%s wants %s' % (a.name, miss)); play(A, a, a.frame_range[1] // 2); p = points(body); (not np.isfinite(p).all() or np.abs(p).max() > 6) and bad.append('explodes in ' + a.name)
print('RESULT', n, 'clips of crowd and weapons played')
T_ = {n: tris(o) for n, o in M.items()}; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps = 30; bpy.ops.import_scene.gltf(filepath=ROOT + '/work/%s.glb' % NAME); A = next(o for o in D.objects if o.type == 'ARMATURE'); G = {o.name: o for o in D.objects if o.type == 'MESH'}; worst = 0
for n, t in T_.items(): (n not in G or abs(tris(G[n]) - t) > 4) and bad.append('GLB mesh ' + n)
if {b.name for b in A.data.bones} != set(mine): bad.append('GLB bones')
for (c, f), p in keep.items():
    if f % 9 != 1: continue
    a = next((q for q in D.actions if q.name.split('.')[0].split('_surfer-crowd')[0] == c), None)
    if not a: bad.append('GLB clip ' + c); continue
    play(A, a, f + a.frame_range[0] - 1); q = points(G['surfer-beachcomber_LOD1']); worst = max(worst, *(abs(float(x - y)) for x, y in zip([*p.min(0), *p.max(0)], [*q.min(0), *q.max(0)])))
worst > .02 and bad.append('GLB pose %.3f' % worst); print('RESULT GLB: %d meshes, worst difference %.4f m' % (len(G), worst)); print('RESULT PROBLEMS', bad)
