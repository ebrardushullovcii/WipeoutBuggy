"""Opens the saved .blend and .glb fresh and checks them against the brief: python check.py"""
from base import *
import anim, struct, json as js
from collections import defaultdict
LEN = dict(Entrance=110, Walk=40, Lay=75, Peck=72, Flap=100, Stare_In=14, Stare_Loop=60, Stare_Out=20, Attack=60, Stunned=60, Lifted=90, Wipeout=190, Souvenir=120, Wash=64, Refuse=90, Wrestled=150); LOOP = ('Walk', 'Stare_Loop', 'Stunned', 'Souvenir', 'Wash'); TOWER = ('Refuse', 'Wrestled'); bad = []


def ok(what, good, more=''):
    print(('OK   ' if good else 'BAD  ') + what, more, flush=True)
    if not good: bad.append(what)


def facts(): return next(o for o in D.objects if o.type == 'ARMATURE'), {o.name: o for o in D.objects if o.type == 'MESH' and o.name.startswith('BB_S')}


def points(M, names):
    """Where the skin really is, without waiting for hidden objects."""
    dg = bpy.context.evaluated_depsgraph_get(); out = []
    for k in names: e = M[k].evaluated_get(dg); a = np.empty(len(e.data.vertices) * 3, 'f'); e.data.vertices.foreach_get('co', a); w = np.array(e.matrix_world); out.append(a.reshape(-1, 3) @ w[:3, :3].T + w[:3, 3])
    return np.concatenate(out)


def pose(A): return {b.name: (A.matrix_world @ b.matrix).copy() for b in A.pose.bones}


def gap(p, q): return max(max(abs(a - b) for r, s in zip(p[n], q[n]) for a, b in zip(r, s)) for n in p)


bpy.ops.wm.open_mainfile(filepath='%s/%s.blend' % (ROOT, 'big-brenda')); A, M = facts(); [o.hide_set(False) for o in M.values()]
ok('bones', len(A.data.bones) <= 45, len(A.data.bones)); W = [[g.weight for g in v.groups if g.weight > 1e-6] for o in M.values() for v in o.data.vertices]; ok('weights', max(map(len, W)) <= 3 and min(map(sum, W)) > .999, 'at most %d per vertex, smallest sum %.4f' % (max(map(len, W)), min(map(sum, W))))
mats = {s.material.name for o in M.values() for s in o.material_slots}; ok('one material', len(mats) == 1, mats); ims = {i.name: (tuple(i.size), bool(i.packed_file)) for i in D.images if i.type == 'IMAGE'}; ok('images', len(ims) == 3 and all(a == (2048, 2048) and p for a, p in ims.values()), ims)
for l, m in enumerate((49000, 18000, 5500)): t = [sum(tri_count(o) for k, o in M.items() if str(s) in k.split('_')[1] and k.endswith('LOD%d' % l)) for s in range(4)]; ok('triangles LOD%d' % l, max(t) <= m, t)
clips = {t.name: t.strips[0] for t in A.animation_data.nla_tracks}; ok('clips', set(clips) == set(LEN), len(clips))
for n, s in clips.items():
    a = s.action.frame_range; want = LEN[n] + (n in LOOP); ok('length ' + n, a[0] == 1 and a[1] == want, tuple(a))
anim.use(A, 'Walk', 1); base = pose(A)
for n in LOOP: anim.use(A, n, 1); p = pose(A); anim.use(A, n, LEN[n] + 1); ok('loop ' + n, gap(p, pose(A)) < 1e-3, '%.5f' % gap(p, pose(A)))
for n in TOWER:
    for f in (1, LEN[n]): anim.use(A, n, f); g = gap(base, pose(A)); ok('%s frame %d is the walk' % (n, f), g < 2e-3, '%.5f' % g)
anim.use(A, 'Wrestled', 18); p = pose(A); anim.use(A, 'Wrestled', 108); g = gap(p, pose(A)); ok('hold repeats', g < .02, '%.4f' % g)
S0 = [k for k in M if '0' in k.split('_')[1] and k.endswith('LOD0')]; anim.use(A, 'Walk', 1); q = points(M, S0); print('SIZE', (q.max(0) - q.min(0)).round(2), 'lowest', q[:, 2].min().round(3))
near = [k for k in M if k.endswith('LOD1')]; low = {}; ref = {}
for n in LEN:
    for f in sorted({1, *range(5, LEN[n], 9), LEN[n]}):
        anim.use(A, n, f); s = '3' if n == 'Wipeout' and f >= 60 else '0'; q = points(M, [k for k in near if s in k.split('_')[1]]); low.setdefault(n, []).append((round(float(q[:, 2].min()), 2), f))
        if f in (1, LEN[n]) or (f - 5) % 27 == 0: ref[n, f] = np.r_[q.min(0), q.max(0)]
print('LOWEST', {n: min(v) for n, v in low.items()})
print('PECK', [(f, tuple(round(float(x), 2) for x in points(M, S0)[np.argmin(points(M, S0)[:, 1])])) for f in (32, 44, 56) if not anim.use(A, 'Peck', f)])
anim.use(A, 'Attack', 32); q = points(M, S0); print('ATTACK', q[np.argmin(q[:, 1])].round(2)); anim.use(A, 'Stare_Loop', 1); q = points(M, S0); q = q[q[:, 1] < -5.8]; print('STARE beak', q[np.argmin(q[:, 2])].round(2))
for o in D.objects:
    if o.name.startswith('Point_'): anim.use(A, 'Walk', 1); print('POINT', o.name, o.parent_bone, [round(v, 2) for v in o.matrix_world.translation])
names = set(M); tri = {k: tri_count(o) for k, o in M.items()}; nb = len(A.data.bones)
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps = 30; bpy.ops.import_scene.gltf(filepath='%s/%s.glb' % (ROOT, 'big-brenda')); A, M = facts(); A.animation_data.action = None; [o.hide_set(False) for o in M.values()]
got = {t.name: t for t in A.animation_data.nla_tracks}; ok('glb parts', set(M) == names and all(tri_count(o) == tri[k] for k, o in M.items())); ok('glb bones', len(A.data.bones) == nb, len(A.data.bones)); ok('glb clips', set(got) == set(LEN)); ok('glb points', sum(o.name.startswith('Point_') for o in D.objects) == 4); worst = (0, '')
for (n, f), b in ref.items():
    anim.use(A, n, got[n].strips[0].frame_start + f - 1); s = '3' if n == 'Wipeout' and f >= 60 else '0'; q = points(M, [k for k in M if k.endswith('LOD1') and s in k.split('_')[1]]); worst = max(worst, (float(np.abs(np.r_[q.min(0), q.max(0)] - b).max()), '%s %d' % (n, f)))
ok('glb same shape in every pose', worst[0] < .03, worst); print('BAD:', bad or 'nothing')
