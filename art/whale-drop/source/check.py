"""Opens every finished .blend, then imports its .glb into an empty scene and compares meshes, bones, clips and poses. blender -b -P check.py -- [names...]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from anim import use
def facts(): return next((o for o in D.objects if o.type == 'ARMATURE'), None), {o.name.split('.')[0]: o for o in D.objects if o.type == 'MESH' and not o.name.startswith('Ico')}
def pose(A, M, c, f):
    if A: use(A, c, f)
    dg = bpy.context.evaluated_depsgraph_get(); r = {}
    for k, o in M.items(): e = o.evaluated_get(dg); a = coords(e); m = np.array(e.matrix_world); a = a @ m[:3, :3].T + m[:3, 3]; r[k] = np.r_[a.min(0), a.max(0)]
    return r
def mats(M): return {k: [m.name for m in o.data.materials] for k, o in M.items()}
bad = 0
for n in [a for a in ARGS if a != 'light'] or ([] if ARGS else ['whale', 'squashed-surfer', 'marks', 'splash', 'whale-signal']):
    bpy.ops.wm.open_mainfile(filepath=ROOT + '/%s.blend' % n); A, M = facts(); M = {k: o for k, o in M.items() if 'LOD1' not in k}; tris = {k: tri_count(o) for k, o in M.items()}; loose = [i.name for i in D.images if i.type == 'IMAGE' and i.users and not i.packed_file]
    if n == 'marks':
        for o in M.values(): o.location = (0, 0, 0)
    W = max([len([g for g in v.groups if g.weight > 0]) for o in M.values() for v in o.data.vertices] or [0]); clips = {t.name: int(t.strips[0].frame_end) for t in A.animation_data.nla_tracks} if A else {'-': 1}; at = lambda e: sorted({1, 1 + e // 5, e // 3, e // 2, 2 * e // 3, e})
    bones = len(A.data.bones) if A else 0; ref = {(c, f): pose(A, M, c, f) for c, e in clips.items() for f in at(e)}; seam = {}
    for c in clips:
        if 'Loop' in c or 'Walk' in c or 'Flutter' in c: a, b = ref[c, 1], ref[c, clips[c]]; seam[c] = round(max(float(np.abs(a[k] - b[k]).max()) for k in a), 4)
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps = 30; bpy.ops.import_scene.gltf(filepath=ROOT + '/%s.glb' % n); A2, M2 = facts(); worst = (0, '')
    if A2: A2.animation_data.action = None
    got = {t.name: t.strips[0].frame_start for t in A2.animation_data.nla_tracks} if A2 else {'-': 1}
    moved = {}
    for (c, f), r in ref.items():
        q = pose(A2, M2, c, f - 1 + got[c]) if c in got else {}
        if q: moved.setdefault(c, []).append(np.concatenate([q[k] for k in sorted(q)]))
        for k in r: worst = max(worst, (float(np.abs(r[k] - q[k]).max()) if k in q else 99, '%s %s %d' % (k, c, f)))
    moved = {c: round(float(np.ptp(np.array(v), 0).max()), 2) for c, v in moved.items()}      # how far the imported clip really travels
    t2 = {k: tri_count(o) for k, o in M2.items()}; ok = t2 == tris and sorted(got) == sorted(clips) and bones == (len(A2.data.bones) if A2 else 0) and worst[0] < .03 and not loose and W <= 4 and (not A or all(v > .02 for c, v in moved.items() if 'Rest' not in c)); bad += not ok
    print('CHECK', 'ok ' if ok else 'BAD', n, '| tris', tris, '' if t2 == tris else t2, '| bones', bones, '| weights per vertex', W, '| clips', clips, '| seams', seam, '| worst pose difference %.7f m %s' % worst, '| imported clips move', moved, '| unpacked', loose or 'none', '| MB %.1f' % (os.path.getsize(ROOT + '/%s.glb' % n) / 1e6), flush=True)
if not ARGS or 'light' in ARGS:       # the light surfer must fit the full one's skeleton and clips
    R = []
    for n in ('squashed-surfer', 'squashed-surfer_LOD1'):
        bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=ROOT + '/%s.glb' % n); A, M = facts(); o = next(iter(M.values()))
        R.append(({b.name: [round(v, 4) for v in b.head_local] for b in A.data.bones}, tri_count(o), [round(float(v), 2) for v in np.ptp(coords(o), 0)], {g.name for g in o.vertex_groups}, min(sum(g.weight for g in v.groups) for v in o.data.vertices), bool(o.data.materials)))
    (b0, _, d0, _, _, _), (b1, t1, d1, g1, w1, m1) = R; ok = b0 == b1 and max(abs(a - b) for a, b in zip(d0, d1)) < .08 and g1 <= set(b1) and w1 > .99 and m1; bad += not ok; print('CHECK', 'ok ' if ok else 'BAD', 'light surfer | tris', t1, '| same bones', b0 == b1, '| sizes', d0, d1, '| lowest weight sum', round(w1, 3), flush=True)
sys.exit(bad)
