"""Checks the finished files: python verify.py   Counts, names, weights, loops, first and last poses, jumps, hits and the exported GLB."""
import sys; sys.argv = sys.argv[:1]
from base import *
import lord, moves
bad = []
def ok(name, yes, info=''): print('ok  ' if yes else 'BAD ', name, info); yes or bad.append(name)
bpy.ops.wm.open_mainfile(filepath=HOME + '/lord-thermidor.blend'); S = bpy.context.scene; arm = D.objects['LT_Rig']; OBS = [o for o in D.objects if o.type == 'MESH']
for k in range(4): print('     step', k, [sum(tri_count(o) for o in OBS if str(k) in o.name.split('_')[1] and o.name.endswith('LOD%d' % l)) for l in range(3)])
ok('bones', len(arm.data.bones) <= 45, len(arm.data.bones)); ok('30 fps', S.render.fps == 30); ok('one material', len({m.name for o in OBS for m in o.data.materials}) == 1); ok('2048 pictures', sorted(i.size[0] for i in D.images if i.size[0]) == [2048] * 3)
ok('bones on a vertex', all(sum(g.weight > 1e-4 for g in v.groups) in (1, 2, 3) for o in OBS for v in o.data.vertices)); ok('weights are 1 together', all(abs(sum(g.weight for g in v.groups) - 1) < .01 for o in OBS for v in o.data.vertices))
P = {o.name: (o.parent_bone, tuple(round(c, 2) for c in o.matrix_world.translation)) for o in D.objects if o.type == 'EMPTY'}; ok('points', len(P) == 4 and all(b for b, _ in P.values()), P)
T = {t.name: t.strips[0].action for t in arm.animation_data.nla_tracks}; ok('clips', set(T) == {c[0] for c in moves.CLIPS}, len(T))
def pose(n, f): moves.anim.use(arm, n, f); return {b.name: b.matrix.copy() for b in arm.pose.bones}
def far(a, b): return max(max((a[n] @ q - b[n] @ q).length for q in (V((0, 0, 0)), V((0, 1, 0)), V((1, 0, 0)))) for n in a)
R1 = pose('Roll', 1)
for n, l, loop, _ in moves.CLIPS:
    e = int(round(T[n].frame_range[1])); L = l if not loop or n in ('Souvenir', 'Wash') else l + 1; ok(n + ' length', int(T[n].frame_range[0]) == 1 and e == L, e); a = prev = pose(n, 1); J = (0, 0)
    for f in range(2, e + 1): q = pose(n, f); J = max(J, (round(far(prev, q), 2), f)); prev = q
    print('     fastest', J)
    if loop: ok(n + ' closes', far(a, prev) < .01, round(far(a, prev), 4))
    if n in ('Souvenir', 'Wash', 'Refuse', 'Wrestled', 'Snip', 'Butter', 'Ring', 'Attack'): ok(n + ' starts and ends like Roll', max(far(a, R1), far(prev, R1)) < .02, (round(far(a, R1), 3), round(far(prev, R1), 3)))
for a, b in (('Entrance', 'Roll'), ('Tip', 'Belly_Loop'), ('Wipeout', 'Bath_Loop')): d = far(pose(a, int(T[a].frame_range[1])), pose(b, 1)); ok(a + ' goes into ' + b, d < .05, round(d, 3))
d = far(pose('Belly_Loop', 1), pose('Tip_Up', 1)); ok('Belly_Loop goes into Tip_Up', d < .05, round(d, 3)); d = far(pose('Tip_Up', 36), R1); ok('Tip_Up goes into Roll', d < .05, round(d, 3)); d = far(pose('Wrestled', 18), pose('Wrestled', 108)); ok('Wrestled 18 to 108 repeats', d < .05, round(d, 3))


def shape(rig, obs):
    dg = bpy.context.evaluated_depsgraph_get(); lo, hi = [], []
    for o in obs: e = o.evaluated_get(dg); v = np.empty(len(e.data.vertices) * 3, np.float32); e.data.vertices.foreach_get('co', v); v = v.reshape(-1, 3) @ np.array(e.matrix_world.to_3x3()).T + np.array(e.matrix_world.translation); lo.append(v.min(0)); hi.append(v.max(0))
    return np.r_[np.min(lo, 0), np.max(hi, 0)]
A = [('Roll', 1), ('Snip', 40), ('Butter', 36), ('Ring', 24), ('Attack', 34), ('Belly_Loop', 13), ('Bath_Loop', 20), ('Wrestled', 60), ('Slide_L', 9)]; now = lambda c, obs: [o for o in obs if ('3' if c == 'Bath_Loop' else '1') in o.name.split('_')[1] and o.name.split('.')[0].endswith('LOD0')]; ref = {}
for c, f in A: moves.anim.use(arm, c, f); ref[c] = shape(arm, now(c, OBS)); s = ref[c]; print('    ', c, f, 'x %.1f..%.1f  front %.1f  back %.1f  z %.1f..%.1f' % (s[0], s[3], s[1], s[4], s[2], s[5]))


bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps = 30; bpy.ops.import_scene.gltf(filepath=WORK + '/lord-thermidor.glb'); arm = next(o for o in D.objects if o.type == 'ARMATURE'); OBS = [o for o in D.objects if o.type == 'MESH' and o.name.startswith('LT_')]; ok('GLB clips', {t.name for t in arm.animation_data.nla_tracks} == set(T)); ok('GLB bones', len(arm.data.bones) == 45, len(arm.data.bones)); arm.animation_data.action = None
for c, f in A: moves.anim.use(arm, c, f - 0); d = np.abs(shape(arm, now(c, OBS)) - ref[c]).max(); ok('GLB %s %d is the same' % (c, f), d < .03, round(float(d), 3))
print('ALL GOOD' if not bad else 'BAD: %s' % bad)
