"""Opens the .blend, then the .glb fresh, and compares them. blender -b -P check.py -- surfer-king|kings-wave"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
n = sys.argv[sys.argv.index('--') + 1]; pre = {'surfer-king': 'KK_S', 'kings-wave': 'KW_'}[n]; KING = pre == 'KK_S'; bad = 0
def facts(): return next(o for o in bpy.data.objects if o.type == 'ARMATURE'), {o.name: o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith(pre)}
def step(c): return '3' if c in ('Wipeout', 'Puddle_Wave', 'Float') else '0'
def bounds(A, M, c, f, only=None):
    """Lowest and highest corner of every visible part."""
    my.use(A, c, f); dg = bpy.context.evaluated_depsgraph_get(); out = {}
    for k, o in M.items():
        if KING and (only or step(c)) not in k.split('_')[1]: continue
        e = o.evaluated_get(dg); a = np.empty(len(e.data.vertices) * 3, F); e.data.vertices.foreach_get('co', a); m = np.array(e.matrix_world); a = a.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]; out[k] = np.r_[a.min(0), a.max(0)]
    return out
bpy.ops.wm.open_mainfile(filepath=ROOT + '/%s.blend' % n); A, M = facts()
for o in M.values(): o.hide_set(False)
loose = [i.name for i in bpy.data.images if i.type == 'IMAGE' and i.name != 'Render Result' and not i.packed_file]; bad += bool(loose); print('BLEND parts', len(M), 'bones', len(A.data.bones), 'pictures', [(i.name, tuple(i.size)) for i in bpy.data.images if i.type == 'IMAGE'], 'not packed', loose or 'none')
w = [(len([g for g in v.groups if g.weight > 0]), sum(g.weight for g in v.groups)) for o in M.values() for v in o.data.vertices]; print('WEIGHTS most per vertex', max(q for q, _ in w), 'sum', round(min(q for _, q in w), 3), round(max(q for _, q in w), 3)); bad += max(q for q, _ in w) > 4 or min(q for _, q in w) < .99
clips = {t.name: int(t.strips[0].frame_end) for t in A.animation_data.nla_tracks}; loops = [t.name for t in A.animation_data.nla_tracks if t.strips[0].action.use_cyclic]; tris = {k: tri_count(o) for k, o in M.items()}; bones = sorted(b.name for b in A.data.bones); mats = sorted({m.name for o in M.values() for m in o.data.materials}); print('CLIPS', {k: v - 1 for k, v in clips.items()}, 'loops', loops, 'materials', mats)
if KING:
    for s in '0123': print('STEP', s, sum(t for k, t in tris.items() if s in k.split('_')[1]), 'triangles')
for c in loops:
    t = []
    for f in (1, clips[c]): my.use(A, c, f); t.append([b.matrix.copy() for b in A.pose.bones])
    s = max((p - q).to_translation().length for p, q in zip(*t)); bad += s > .002; print('LOOP', c, 'seam %.4f m' % s)
if KING:      # every clip leaves from the ride and comes back to it
    my.use(A, 'Ride', 1); home = [b.matrix.copy() for b in A.pose.bones]
    for c in clips:
        for f, tag in ((1, 'start'), (clips[c], 'end')):
            if c in ('Ride', 'Cheer', 'Float', 'Puddle_Wave') or (c, tag) in (('Entrance', 'start'), ('Wipeout', 'end')): continue
            my.use(A, 'Ride', 1 + (f - 1) % 48); home = [b.matrix.copy() for b in A.pose.bones]; my.use(A, c, f); s = max((p.matrix - q).to_translation().length for p, q in zip(A.pose.bones, home)); print('JOIN', c, tag, 'off by %.3f m from the ride at frame %d' % (s, (f - 1) % 48))
h = np.array(list(bounds(A, M, list(clips)[0], 1).values())); lo, hi = h[:, :3].min(0), h[:, 3:].max(0); print('SIZE', (hi - lo).round(2), 'lowest', lo[2].round(2), 'top', hi[2].round(2)); ref = {(c, f): bounds(A, M, c, f) for c, e in clips.items() for f in (1, e // 3, 2 * e // 3, e)}
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps = 30; bpy.ops.import_scene.gltf(filepath=ROOT + '/%s.glb' % n); A, M = facts(); A.animation_data.action = None; got = {t.name: t for t in A.animation_data.nla_tracks}
diff = {k: (t, tri_count(M[k]) if k in M else None) for k, t in tris.items() if k not in M or tri_count(M[k]) != t}; same = sorted(b.name for b in A.data.bones) == bones; bad += bool(diff) or not same or sorted(got) != sorted(clips); print('GLB parts', len(M), 'bones the same', same, 'clips the same', sorted(got) == sorted(clips), 'triangle differences', diff or 'none')
worst = (0, '')
for (c, f), b in ref.items():
    q = bounds(A, M, c, f - 1 + got[c].strips[0].frame_start)
    for k in b: worst = max(worst, (float(np.abs(q[k] - b[k]).max()), '%s %d %s' % (c, f, k)))
bad += worst[0] > .02; print('GLB pose difference, worst %.4f m' % worst[0], worst[1]); print('CHECK', n, 'PASSED' if not bad else 'FAILED')
