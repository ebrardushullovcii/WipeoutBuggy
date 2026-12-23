"""Loads surfer-crowd.glb fresh and compares it with the .blend, and the approved surfer with ../animated/surfer.blend. blender -b -P check.py"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stage import *
def pts(o): e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); a = np.empty(len(e.data.vertices) * 3, np.float32); e.data.vertices.foreach_get('co', a); m = np.array(e.matrix_world); a = a.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]; return a
def tris(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)
bpy.ops.wm.open_mainfile(filepath=os.path.join(os.path.dirname(ROOT), 'animated', 'surfer.blend')); arm = bpy.data.objects['surfer']; CL = {a.name: int(a.frame_range[1]) for a in bpy.data.actions}; F = [(c, f) for c, n in CL.items() for f in (1, 1 + n // 3, 1 + 2 * n // 3)]; ref = {}
for o in bpy.data.objects: o.hide_set(False)
for q in F: pose(arm, *q); ref[q] = pts(bpy.data.objects['surfer_LOD0'])
base = [(tris(bpy.data.objects['surfer_LOD%d' % i]), np.array([v.co[:] for v in bpy.data.objects['surfer_LOD%d' % i].data.vertices])) for i in range(4)]; bones = sorted(b.name for b in arm.data.bones)
bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT, 'surfer-crowd.blend')); arm = bpy.data.objects['surfer-crowd']; assert sorted(b.name for b in arm.data.bones) == bones and {a.name: int(a.frame_range[1]) for a in bpy.data.actions} == CL; O = {o.name: o for o in bpy.data.objects if o.type == 'MESH'}; assert len(O) == 24
for i in range(4): o = O['surfer-kip_LOD%d' % i]; assert tris(o) == base[i][0] and np.array_equal(np.array([v.co[:] for v in o.data.vertices]), base[i][1])
W = [[g.weight for g in v.groups if g.weight > 0] for o in O.values() for v in o.data.vertices]; assert max(map(len, W)) <= 4 and min(map(sum, W)) > .999; assert len({m.name for o in O.values() for m in o.data.materials}) == 1
for o in O.values(): o.hide_set(False)
T = {n: tris(o) for n, o in O.items()}; box = {}; worst = 0; low = {}
for q in F:
    pose(arm, *q); worst = max(worst, float(np.abs(pts(O['surfer-kip_LOD0']) - ref[q]).max()))
    for n, o in O.items(): p = pts(o); box[n, q] = np.r_[p.min(0), p.max(0)]; low[n[:-5]] = min(low.get(n[:-5], 9), p[:, 2].min())
print('APPROVED surfer moves the same, worst %.5f m' % worst); assert worst < 1e-4
for k in LOOKS: print('LOOK', k, [T['surfer-%s_LOD%d' % (k, i)] for i in range(4)], 'height', round(float(max(v.co.z for v in O['surfer-%s_LOD0' % k].data.vertices)), 2), 'lowest point in any clip', round(float(low['surfer-' + k]), 3))
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps = 30; bpy.ops.import_scene.gltf(filepath=os.path.join(ROOT, 'surfer-crowd.glb')); arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); M = {o.name: o for o in bpy.data.objects if o.type == 'MESH' and o.name in T}
assert len(M) == 24 and all(tris(M[n]) == t for n, t in T.items()) and sorted(b.name for b in arm.data.bones) == bones and len({m.name for o in M.values() for m in o.data.materials}) == 1; assert len(bpy.data.actions) == 11; off = 0
for t in list(arm.animation_data.nla_tracks): t.mute = True
for q in F:
    a = next(a for a in bpy.data.actions if a.name.split('.')[0].split('_surfer')[0] == q[0]); pose(arm, q[0], q[1] - 1 + a.frame_range[0])
    for n, o in M.items(): p = pts(o); off = max(off, float(np.abs(np.r_[p.min(0), p.max(0)] - box[n, q]).max()))
print('GLB meshes', len(M), 'bones', len(arm.data.bones), 'clips', sorted(a.name for a in bpy.data.actions), 'pictures', [(i.name, tuple(i.size)) for i in bpy.data.images if i.size[0]], 'worst difference %.5f m' % off); assert off < .002; print('CHECK PASSED')
