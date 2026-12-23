"""Opens planet-gouda.blend, then the exported .glb fresh, and compares them. python check.py"""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from base import *
bad = 0
def facts(): return next(o for o in bpy.data.objects if o.type == 'ARMATURE'), {o.name: o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('PG_S')}
def bounds(A, M, c, f):
    """Lowest and highest corner of the LOD1 parts of the step this clip belongs to."""
    s = '3' if c.startswith('Tiny') else '0'; my.use(A, c, f); dg = bpy.context.evaluated_depsgraph_get(); out = {}
    for k, o in M.items():
        if s not in k.split('_')[1] or not k.endswith('LOD1'): continue
        e = o.evaluated_get(dg); a = np.empty(len(e.data.vertices) * 3, F); e.data.vertices.foreach_get('co', a); m = np.array(e.matrix_world); a = a.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]; out[k] = np.r_[a.min(0), a.max(0)]
    return out
def only(M):
    for k, o in M.items(): o.hide_set(False); o.hide_viewport = not k.endswith('LOD1')
bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT, 'planet-gouda.blend')); A, M = facts(); only(M)
loose = [i.name for i in bpy.data.images if i.type == 'IMAGE' and i.name != 'Render Result' and not i.packed_file]; bad += bool(loose); print('BLEND parts', len(M), 'bones', len(A.data.bones), 'pictures', [(i.name, tuple(i.size)) for i in bpy.data.images if i.type == 'IMAGE'], 'not packed', loose or 'none')
w = [(len([g for g in v.groups if g.weight > 0]), sum(g.weight for g in v.groups)) for o in M.values() for v in o.data.vertices]; print('WEIGHTS most per vertex', max(q for q, _ in w), 'sum', round(min(q for _, q in w), 3), round(max(q for _, q in w), 3)); bad += max(q for q, _ in w) > 3 or min(q for _, q in w) < .99 or len(A.data.bones) > 45
T = A.animation_data.nla_tracks; clips = {t.name: int(t.strips[0].frame_end) for t in T}; loops = [t.name for t in T if t.strips[0].action.use_cyclic]; tris = {k: tri_count(o) for k, o in M.items()}; bones = sorted(b.name for b in A.data.bones); print('CLIPS', {k: v - 1 for k, v in clips.items()}, 'loops', loops, 'materials', sorted({m.name for o in M.values() for m in o.data.materials}))
for l in '012': print('LOD' + l, {s: sum(t for k, t in tris.items() if s in k.split('_')[1] and k.endswith(l)) for s in '0123'}, 'triangles per step')
hold = lambda c, f: (my.use(A, c, f), [b.matrix.copy() for b in A.pose.bones if b.name != 'moons'])[1]; gap = lambda p, q: max((a - b).to_translation().length for a, b in zip(p, q))
for c in loops: s = gap(hold(c, 1), hold(c, clips[c])); bad += s > .002; print('LOOP', c, 'seam %.4f m' % s)
home = hold('Bounce_Walk', 1)
for a, b in (('Inhale_In', 'Inhale_Loop'), ('Inhale_Loop', 'Swallow'), ('Swallow', 'Burp'), ('Flat', 'Air'), ('Air', 'Land'), ('Belly_In', 'Belly_Loop'), ('Belly_Loop', 'Belly_Out'), ('Tiny_Land', 'Tiny_Loop')): s = gap(hold(a, clips[a]), hold(b, 1)); bad += s > .002; print('JOIN', a, b, '%.4f m' % s)
for c in clips:
    if c.startswith('Tiny') or c in ('Inhale_Loop', 'Air', 'Belly_Loop', 'Float', 'Stunned'): continue
    a, b = gap(hold(c, 1), home), gap(hold(c, clips[c]), home); print('HOME', c, 'starts %.3f' % a, 'ends %.3f' % b)
print('POINTS', {o.name: (o.parent_bone, tuple(round(x, 2) for x in (o.matrix_world.translation))) for o in bpy.data.objects if o.type == 'EMPTY'} if (my.use(A, 'Bounce_Walk', 1), 1) else 0)
ref = {(c, f): bounds(A, M, c, f) for c, e in clips.items() for f in (1, e // 3, 2 * e // 3, e)}; h = np.array(list(bounds(A, M, 'Bounce_Walk', 20).values())); print('SIZE at the top of the bounce', (h[:, 3:].max(0) - h[:, :3].min(0)).round(2), 'lowest', h[:, 2].min().round(2))
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps = 30; bpy.ops.import_scene.gltf(filepath=WORK + '/planet-gouda.glb'); A, M = facts(); only(M); A.animation_data.action = None; got = {t.name: t for t in A.animation_data.nla_tracks}
diff = {k: (t, tri_count(M[k]) if k in M else None) for k, t in tris.items() if k not in M or tri_count(M[k]) != t}; same = sorted(b.name for b in A.data.bones) == bones; bad += bool(diff) or not same or sorted(got) != sorted(clips); print('GLB parts', len(M), 'bones the same', same, 'clips the same', sorted(got) == sorted(clips), 'triangle differences', diff or 'none'); worst = (0, '')
for (c, f), b in ref.items():
    q = bounds(A, M, c, f - 1 + got[c].strips[0].frame_start)
    for k in b: worst = max(worst, (float(np.abs(q[k] - b[k]).max()), '%s %d %s' % (c, f, k)))
bad += worst[0] > .02; print('GLB pose difference, worst %.4f m' % worst[0], worst[1]); print('CHECK', 'PASSED' if not bad else 'FAILED')
