"""Measures the finished clips in runaway-chest.blend: python check.py
Sitting is the same as the normal chest, feet neither slide nor sink, loops close, clips fit onto each other, nothing sticks out of the ground while it's gone."""
import chest
from look import load, play
from chest import *
from moves import STRIDE, RUN, STANCE, CLIPS as C, BURST, SLIDE
O = load(); s = bpy.context.scene; o = O['RunawayChest_LOD0']; arm = O['RunawayChest']; END = {n: k + 1 for n, k, *_ in C}
def pts(o): dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg); m = e.to_mesh(); a = np.empty(len(m.vertices) * 3, F); m.vertices.foreach_get('co', a); a = a.reshape(-1, 3); w = np.array(o.matrix_world); e.to_mesh_clear(); return a @ w[:3, :3].T + w[:3, 3]
def at(clip, f): play(O, clip, f); return pts(o)
g = {q.index: q.name for q in o.vertex_groups}; main = np.array([g[max(v.groups, key=lambda x: x.weight).group] for v in o.data.vertices]); feet = {n: main == 'foot.' + n for n in 'LR'}; legs_ = np.array([m.split('.')[0] in ('thigh', 'shin', 'foot') for m in main])
print('RESULT size of the mesh', {n: [round(float(x), 2) for x in np.ptp(at(c, f)[~legs_] if n == 'sitting' else at(c, f), 0)] for n, c, f in (('sitting', 'Chest_Sit', 1), ('running', 'Chest_Run', 3))}, 'highest while running %.2f' % max(at('Chest_Run', f)[:, 2].max() for f in range(1, RUN + 1)), flush=True)
# 1 the normal chest, next to it, point by point
with bpy.data.libraries.load(os.path.join(ART, 'weapons-and-items', 'items.blend')) as (a, b): b.objects = ['LootBox_Mesh', 'LootBox_Shades', 'LootBox_Rig']
B = {x.name.split('.')[0]: x for x in b.objects}; r = B['LootBox_Rig']; r.parent = None; r.matrix_world = Matrix.Identity(4)
for x in B.values(): s.collection.objects.link(x)
r.animation_data.use_nla = False; act = next(t.strips[0].action for t in r.animation_data.nla_tracks if t.name == 'Loot_Idle'); r.animation_data.action = act; r.animation_data.action_slot = act.slots[0]; worst = 0; from mathutils.kdtree import KDTree
for f in range(1, 62, 6):
    a = at('Chest_Sit', f)[~legs_]; k = 1 + ((f - 1) % 60) * .8; s.frame_set(int(k), subframe=k % 1); old = np.concatenate([pts(B['LootBox_Mesh']), pts(B['LootBox_Shades'])]); assert len(a) == len(old), (len(a), len(old)); worst = max(worst, float(np.abs(a - old).max()))
print('RESULT sitting: largest difference to the normal chest %.2f mm' % (worst * 1000), flush=True); assert worst < .002
for f in (1, 30): a = at('Chest_Sit', f); print('RESULT legs hidden inside, size %.4f m at' % np.ptp(a[legs_], 0).max(), np.round(a[legs_].mean(0), 2)) if f == 1 else 0
[bpy.data.objects.remove(x) for x in B.values()]
# 2 loops, and clips that follow each other
for n, k, _, loop, _ in C:
    if loop: d = np.abs(at(n, 1) - at(n, k + 1)).max(); step = max(np.abs(at(n, f) - at(n, f + 1)).max() for f in (1, k)); print('RESULT loop', n, 'gap %.3f mm' % (d * 1000), 'step over the seam %.0f mm' % (step * 1000)); assert d < 1e-4
for a, b in (('Chest_Sit', 'Chest_Notice'), ('Chest_Notice', 'Chest_Run'), ('Chest_Run', 'Chest_Skid'), ('Chest_Skid', 'Chest_Run'), ('Chest_Run', 'Chest_Trip'), ('Chest_Trip', 'Chest_Spilled'), ('Chest_Run', 'Chest_Dig')): d = np.abs(at(a, END[a]) - at(b, 1)).max(); print('RESULT', a, '->', b, '%.2f mm' % (d * 1000)); assert d < .002, (a, b, d)
# 3 the ground
for n, k, *_ in C:
    if n == 'Chest_Dig': continue
    low = {}
    for f in range(1, k + 2):
        z = at(n, f)[:, 2]
        for m in set(main):
            v = float(z[main == m].min())
            if v < low.get(m, (0, 0))[0]: low[m] = (v, f)
    print('RESULT', n, 'under the ground (cm, frame):', {m: (round(v * 100), f) for m, (v, f) in sorted(low.items(), key=lambda x: x[1]) if v < -.01}, flush=True)
sl = []
for n, ph in (('L', 0), ('R', .5)):      # the foot on the ground moves back exactly as fast as the chest runs
    y = []
    for i in range(RUN):
        p = (i / RUN + ph) % 1
        if .06 < p < STANCE * .75: a = at('Chest_Run', i + 1)[feet[n]]; y.append((p, float(np.median(a[:, 1]))))
    y.sort(); sl += [(b[1] - a[1]) / (b[0] - a[0]) for a, b in zip(y, y[1:])]
print('RESULT one loop of running is %.2f m, feet measured %.2f to %.2f m, so 12 m/s at size 1.7 needs %.2f times the normal speed' % (STRIDE, min(sl), max(sl), 12 / 1.7 / (STRIDE / (RUN / 30))), flush=True)
a = at('Chest_Dig', END['Chest_Dig']); print('RESULT after digging the highest point is %.2f m' % a[:, 2].max()); assert a[:, 2].max() < 0
play(O, 'Chest_Trip', BURST + 1); a = pts(O['Spill_LOD0']); play(O, 'Chest_Trip', BURST + 3); b = pts(O['Spill_LOD0']); print('RESULT spill before the burst %.3f m, two frames later %.2f m' % (np.ptp(a, 0).max(), np.ptp(b, 0).max())); play(O, 'Chest_Spilled', 1); a = pts(O['Spill_LOD0']); print('RESULT things lie from', np.round(a.min(0), 2), 'to', np.round(a.max(0), 2)); print('RESULT weights a point', max(len([x for x in v.groups if x.weight > .001]) for v in o.data.vertices), 'bones', len(arm.data.bones)); print('RESULT CHECK PASSED')
