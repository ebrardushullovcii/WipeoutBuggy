"""Opens the .blend, then every GLB fresh, and compares them. blender -b -P check.py -- small-surfer"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
n = sys.argv[sys.argv.index('--') + 1]; bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT, n + '.blend')); bad = 0
def rigs(): A = [o for o in bpy.data.objects if o.type == 'ARMATURE']; assert len(A) == 1; return A[0]
def pts(ob): ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); a = np.empty(len(ev.data.vertices) * 3, np.float32); ev.data.vertices.foreach_get('co', a); m = np.array(ev.matrix_world); a = a.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]; return np.r_[a.min(0), a.max(0)]
A = rigs(); L = [bpy.data.objects['%s_LOD%d' % (n, i)] for i in range(3)]; bones = sorted(b.name for b in A.data.bones); clips = {t.name: int(t.strips[0].frame_end) for t in A.animation_data.nla_tracks}
for o in L: o.hide_set(False)
for i in bpy.data.images:
    if i.type == 'IMAGE' and i.name != 'Render Result': assert i.packed_file, i.name
W = [[g.weight for g in v.groups if g.weight > 0] for o in L for v in o.data.vertices]; assert max(map(len, W)) <= 4 and min(map(sum, W)) > .99, (max(map(len, W)), min(map(sum, W)))
T = [tri_count(o) for o in L]; ref = {}; low = {}
for c, e in clips.items():
    for f in sorted({1, 1 + e // 3, 1 + 2 * e // 3, e}): use(A, c, f); ref[c, f] = pts(L[0])
    lo = []
    for f in range(1, e + 1): use(A, c, f); lo.append(float(pts(L[0])[2]))
    low[c] = (round(min(lo), 2), round(max(lo), 2))
    if A.animation_data.nla_tracks[c].strips[0].action.use_cyclic:
        q = []
        for f in (1, e): use(A, c, f); q.append([b.matrix.copy() for b in A.pose.bones])
        s = max((a - b).to_translation().length for a, b in zip(*q)); bad += s > .002; print('LOOP', c, 'seam %.4f m' % s)
for b in A.pose.bones: b.matrix_basis = Matrix()
print('BLEND', n, 'tris', T, 'bones', len(bones), 'materials', len(L[0].data.materials), 'clips', {k: v - 1 for k, v in clips.items()}); print('LOWEST POINT', low)
for i in range(3):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps = 30; p = os.path.join(ROOT, n + ('' if not i else '-lod%d' % i) + '.glb'); bpy.ops.import_scene.gltf(filepath=p); A = rigs(); M = [o for o in bpy.data.objects if o.type == 'MESH' and o.find_armature()]
    ok = len(M) == 1 and tri_count(M[0]) == T[i] and sorted(b.name for b in A.data.bones) == bones and len(M[0].data.materials) == 1; line = ['GLB', os.path.basename(p), 'tris', tri_count(M[0]), 'bones', len(A.data.bones), 'pictures', [(q.name, tuple(q.size)) for q in bpy.data.images if q.type == 'IMAGE' and q.size[0]]]
    if not i:
        A.animation_data.action = None; got = {t.name: t for t in A.animation_data.nla_tracks}; ok &= sorted(got) == sorted(clips); worst = 0
        for (c, f), r in ref.items(): use(A, c, f - 1 + got[c].strips[0].frame_start); worst = max(worst, float(np.abs(pts(M[0]) - r).max()))
        ok &= worst < .01; line += ['worst pose difference %.4f m' % worst]
    bad += not ok; print(*line, 'OK' if ok else 'BAD')
print('CHECK', n, 'PASSED' if not bad else 'FAILED')
