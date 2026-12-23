"""Loads the saved .blend and the .glb fresh and compares them. blender -b -P check.py -- surf-van|board-giant"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import anim
n = sys.argv[sys.argv.index('--') + 1]; pre = {'surf-van': 'SV', 'board-giant': 'BG'}[n]
def facts():
    A = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); M = {o.name: o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith(pre + '_S')}; return A, M
def bounds(A, M, c, f):
    anim.use(A, c, f); dg = bpy.context.evaluated_depsgraph_get(); out = []
    for k, o in M.items():
        if '0' not in k.split('_')[1]: continue
        e = o.evaluated_get(dg); a = np.empty(len(e.data.vertices) * 3, F); e.data.vertices.foreach_get('co', a); m = np.array(e.matrix_world); a = a.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]; out.append(a)
    a = np.concatenate(out); return np.r_[a.min(0), a.max(0)]
bpy.ops.wm.open_mainfile(filepath=ROOT + '/%s.blend' % n); A, M = facts()
for o in M.values(): o.hide_set(False)
print('BLEND parts', len(M), 'bones', len(A.data.bones), 'images', [(i.name, tuple(i.size), bool(i.packed_file)) for i in bpy.data.images if i.type == 'IMAGE'])
assert all(i.packed_file for i in bpy.data.images if i.source == 'FILE' or i.type == 'IMAGE')
w = [(len([g for g in v.groups if g.weight > 0]), sum(g.weight for g in v.groups)) for o in M.values() for v in o.data.vertices]; print('WEIGHTS most per vertex', max(a for a, b in w), 'sum', round(min(b for a, b in w), 3), round(max(b for a, b in w), 3))
clips = {t.name: int(t.strips[0].frame_end) for t in A.animation_data.nla_tracks}; tris = {k: tri_count(o) for k, o in M.items()}; ref = {(c, f): bounds(A, M, c, f) for c, e in clips.items() for f in (1, e // 2, e)}
for c, e in clips.items():
    if any(k in c for k in ('Loop', 'Walk', 'Drive', 'Stunned')):
        t = [None, None]
        for i, f in enumerate((1, e)): anim.use(A, c, f); t[i] = [(A.matrix_world @ b.matrix).copy() for b in A.pose.bones]
        print('LOOP', c, 'largest seam %.4f' % max((a.translation - b.translation).length + (a.to_quaternion().rotation_difference(b.to_quaternion()).angle % (2 * pi - .0001)) * .0 for a, b in zip(*t)))
A_, h = None, bounds(A, M, list(clips)[0], 1); print('SIZE', (h[3:] - h[:3]).round(2), 'ground', h[2].round(2))
if pre == 'BG':
    for f in range(1, 50, 6): anim.use(A, 'Walk', f); print('FOOT', f, [tuple(round(v, 2) for v in (A.pose.bones['foot_' + s].head - A.data.bones['foot_' + s].head_local).yz) for s in 'LR'])
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps = 30; bpy.ops.import_scene.gltf(filepath=ROOT + '/%s.glb' % n); A, M = facts(); A.animation_data.action = None   # the importer leaves one clip switched on
got = {t.name: t for t in A.animation_data.nla_tracks} if A.animation_data else {}; print('GLB parts', len(M), 'bones', len(A.data.bones), 'clips', sorted(got) == sorted(clips), sorted(got)); bad = {k: (tris[k], tri_count(M[k])) for k in tris if k not in M or tri_count(M[k]) != tris[k]}; print('GLB triangle differences', bad or 'none')
worst = 0
for (c, f), b in ref.items():
    if c in got: o = got[c].strips[0].frame_start; worst = max(worst, float(np.abs(bounds(A, M, c, f - 1 + o) - b).max()))
print('GLB pose difference, all clips, worst %.3f m' % worst)
