"""Exports both files as GLB into work, reads them back and compares. python check.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
import json, struct, tools
FROM_HOME = dict(Walk=1, Belt=0); bad = []
def note(ok, *t):
    print('ok  ' if ok else 'BAD ', *t)
    if not ok: bad.append(t)
def pose_at(A, act, f, obs):
    A.animation_data.action = act; A.animation_data.action_slot = act.slots[0]; bpy.context.scene.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); out = []
    for o in obs: ev = o.evaluated_get(dg); me = ev.to_mesh(); c = np.empty(len(me.vertices) * 3, F); me.vertices.foreach_get('co', c); c = c.reshape(-1, 3) @ np.array(ev.matrix_world.to_3x3()).T + np.array(ev.matrix_world.translation); out.append((c.min(0), c.max(0), c.mean(0))); ev.to_mesh_clear()
    return np.array(out)
def bones_at(A, act, f): A.animation_data.action = act; A.animation_data.action_slot = act.slots[0]; bpy.context.scene.frame_set(f); return np.array([np.array(b.matrix) for b in A.pose.bones])
for name, rig_, home in (('excess-baggage', 'EB_Rig', dict(Mid_='Mid_Roll', Small_='Small_Run')), ('baggage-props', 'Granny_Rig', {})):
    if len(sys.argv) > 1 and sys.argv[1] not in name: continue
    bpy.ops.wm.open_mainfile(filepath=ROOT + '/%s.blend' % name); A = D.objects[rig_]; A.animation_data.use_nla = False; obs = sorted([o for o in D.objects if o.type == 'MESH'], key=lambda o: o.name); size = os.path.getsize(ROOT + '/%s.blend' % name) / 1e6; note(size < 100, name, 'file %.1f MB' % size); note(len(A.data.bones) <= 45, len(A.data.bones), 'bones')
    for o in obs: w = max((len([g for g in v.groups if g.weight > 1e-4]) for v in o.data.vertices), default=0); s = [sum(g.weight for g in v.groups) for v in o.data.vertices]; skinned = any(m.type == 'ARMATURE' for m in o.modifiers); note(w <= 3 and len(o.data.materials) == 1 and len(o.data.uv_layers) == 1 and (not skinned or min(s) > .99), o.name, tri_count(o), 'triangles,', w, 'bones per point, size', [round(x, 2) for x in o.dimensions])
    acts = {a.name: tuple(int(x) for x in a.frame_range) for a in D.actions}
    if name == 'excess-baggage':
        B = {n: (bones_at(A, D.actions[n], r[0]), bones_at(A, D.actions[n], r[1])) for n, r in acts.items()}
        for n, r in acts.items():
            h = next((v for k, v in home.items() if n.startswith(k)), 'Walk'); a, b = B[n]; loop = n in ('Walk', 'Belt', 'Timber_Loop', 'Mid_Roll', 'Small_Run', 'Small_Hang', 'Souvenir', 'Wash', 'Mid_Souvenir', 'Mid_Wash') or 'Stunned' in n; who = 'mid_' if n.startswith(('Mid_', 'Burst_2')) else 'small_' if n.startswith(('Small_', 'Wipe')) else 'big_'; mine = np.array([b.name.startswith(who) or b.name == 'tail' for b in A.pose.bones]); seen = lambda x: mine & (np.linalg.norm(x[:, :3, 0], axis=1) > .01); gap = lambda x, y: float((np.abs(x - y).max((1, 2)) * (seen(x) | seen(y))).max())
            if loop: note(gap(a, b) < .002, n, r[1], 'loop closes, off by %.4f' % gap(a, b))
            start, end = {'Entrance': (None, 'Walk'), 'Burst_1': ('Walk', 'Mid_Roll'), 'Burst_2': ('Mid_Roll', 'Small_Run'), 'Timber': ('Walk', 'Timber_Loop'), 'Timber_Up': ('Timber_Loop', 'Walk'), 'Wipeout': ('Small_Run', None)}.get(n, (h, h))
            if n.endswith(('Stunned', 'Hang', 'Belt', 'Timber_Loop')): continue
            for q, x, w in ((start, a, 'starts on'), (end, b, 'ends on')):
                if q: note(gap(x, B[q][0]) < .02, n, r[1], w, q, 'off by %.4f' % gap(x, B[q][0]), A.pose.bones[int((np.abs(x - B[q][0]).max((1, 2)) * (seen(x) | seen(B[q][0]))).argmax())].name if gap(x, B[q][0]) >= .02 else '')
        for e in sorted([o for o in D.objects if o.type == 'EMPTY'], key=lambda o: o.name): A.data.pose_position = 'REST'; bpy.context.view_layer.update(); print('     ', e.name, 'on', e.parent_bone, [round(x, 2) for x in e.matrix_world.translation]); A.data.pose_position = 'POSE'
    probe = [(n, f) for n, r in list(acts.items())[::3] for f in (r[0], (r[0] + r[1]) // 2)]; lod = [o for o in obs if o.name.endswith('LOD2') or name != 'excess-baggage']; names = [o.name for o in lod]; was = {q: pose_at(A, D.actions[q[0]], q[1], lod) for q in probe}
    A.animation_data.action = None; A.animation_data.use_nla = True; path = WORK + '/%s.glb' % name; tools.export(path, [o for o in D.objects if o.type in ('MESH', 'ARMATURE', 'EMPTY')]); g = open(path, 'rb').read(); J = json.loads(g[20:20 + struct.unpack('<I', g[12:16])[0]]); note(len(J['animations']) == len(acts), len(J['animations']), 'moves in the GLB,', len(J['materials']), 'material,', len(J['images']), 'pictures, %.1f MB' % (len(g) / 1e6)); note(sorted(m['name'] for m in J['nodes'] if 'mesh' in m) == [o.name for o in obs], 'all meshes by name')
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps = 30; bpy.ops.import_scene.gltf(filepath=path); A = next(o for o in D.objects if o.type == 'ARMATURE'); A.animation_data.use_nla = False; new = [D.objects[n] for n in names]
    worst = 0
    for q, a in was.items():
        act = next(x for x in D.actions if x.name == q[0] or x.name.startswith(q[0] + '_' + rig_)); f0 = act.frame_range[0]; b = pose_at(A, act, round(f0) + q[1] - 1, new); worst = max(worst, float(np.abs(a - b)[:, :2].max()))
    note(worst < .02, 'after the way out and back every move sits within %.3f m' % worst, 'checked', len(probe), 'poses that differ by up to %.1f m' % max(float(np.abs(x - y).max()) for x in was.values() for y in was.values()))
print('ALL GOOD' if not bad else '%d PROBLEMS' % len(bad))
