"""Opens the finished .blend files and imports their .glb files into an empty scene: triangles, bones, clips, poses, loops, weights, packed pictures, and that the clips really move.
blender -b -P redwater_check.py -- shark-rider shark-fin sand-bulge sand-wake kite-captain"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tools import *
from anim import use
LOOPS = ('Swim', 'Stunned', 'Fin_Run', 'Wake', 'Fly', 'Dash', 'Fall', 'Down_Loop'); bad = 0
def facts(): return next(o for o in D.objects if o.type == 'ARMATURE'), {o.name.split('.')[0]: o for o in D.objects if o.type == 'MESH' and not o.name.startswith('Ico')}
def pts(o): e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); a = coords(e); m = np.array(e.matrix_world); return a @ m[:3, :3].T + m[:3, 3]
def box(A, M, c, f): use(A, c, f); return {k: (lambda a: np.r_[a.min(0), a.max(0)])(pts(o)) for k, o in M.items()}
for n in ARGS:
    bpy.ops.wm.open_mainfile(filepath=ROOT + '/%s.blend' % n); A, M = facts(); light = {k: tri_count(o) for k, o in M.items() if k[-1] in '12'}; M = {k: o for k, o in M.items() if k.endswith('LOD0')}
    for o in M.values(): o.hide_set(False); o.hide_viewport = False
    tris = {k: tri_count(o) for k, o in M.items()}; g = [([q.weight for q in v.groups if q.weight > 0]) for o in M.values() for v in o.data.vertices]; most, low = max(map(len, g)), min(map(sum, g)); clips = {t.name: int(t.strips[0].frame_end) for t in A.animation_data.nla_tracks}; bones = len(A.data.bones); loose = [i.name for i in D.images if i.type == 'IMAGE' and i.users and not i.packed_file]
    ref = {(c, f): box(A, M, c, f) for c, e in clips.items() for f in sorted({1, e // 4, e // 2, 3 * e // 4, e})}; seam = {}
    for c in clips:
        if c in LOOPS:
            use(A, c, 1); a = {k: pts(o) for k, o in M.items()}; use(A, c, clips[c]); seam[c] = round(max(float(np.abs(a[k] - pts(o)).max()) for k, o in M.items()), 4)
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps = 30; bpy.ops.import_scene.gltf(filepath=ROOT + '/%s.glb' % n); B, Q = facts(); B.animation_data.action = None; got = {t.name: t.strips[0].frame_start for t in B.animation_data.nla_tracks}; worst = (0, ''); run = {}
    for (c, f), r in ref.items():
        q = box(B, Q, c, f - 1 + got[c]) if c in got else {}
        if q: run.setdefault(c, []).append(np.concatenate([q[k] for k in sorted(q)]))
        for k in r: worst = max(worst, (float(np.abs(r[k] - q[k]).max()) if k in q else 99, '%s %s %d' % (k, c, f)))
    still = [c for c, v in run.items() if np.ptp(np.array(v), 0).max() < .05]; t2 = {k: tri_count(o) for k, o in Q.items()}; ok = t2 == tris and sorted(got) == sorted(clips) and len(B.data.bones) == bones and worst[0] < .02 and not still and not loose and most <= 4 and low > .98 and all(v < .02 for v in seam.values()); extra = []
    for k in (1, 2):
        p = ROOT + '/%s-lod%d.glb' % (n, k)
        if not os.path.exists(p): continue
        names = {b.name for b in B.data.bones} if k == 1 else names; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=p); L, R = facts(); same = {b.name for b in L.data.bones} == names; tl = {a: tri_count(o) for a, o in R.items()}; ok = ok and same and all(light.get(a) == t for a, t in tl.items()); extra.append((k, sum(tl.values()), 'same bones' if same else 'BONES DIFFER'))
    bad += not ok; print('CHECK', 'ok ' if ok else 'BAD', n, '| tris', tris, '' if t2 == tris else t2, '| light', extra, '| bones', bones, '| clips', clips, '| seams', seam, '| worst %.5f m %s' % worst, '| not moving', still or 'none', '| most weights', most, 'lowest sum', round(low, 3), '| unpacked', loose or 'none', '| glb MB %.1f' % (os.path.getsize(ROOT + '/%s.glb' % n) / 1e6), flush=True)
sys.exit(bad)
