"""Checks ../effect-charms.blend: triangles, one material and one picture, closed loops, nothing swings out of the room that places.py keeps free, and a GLB that comes back the same. python verify.py"""
import os, sys, tempfile
exec(open(os.path.dirname(os.path.abspath(__file__)) + '/studio.py').read().replace("if __name__ == '__main__'", 'if False'))
import numpy as np
from mathutils.kdtree import KDTree
sys.path.insert(0, HERE); import places
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps = 30; O = pieces(); S = bpy.context.scene; bad = []
def say(ok, *a): print('RESULT', 'ok  ' if ok else 'FAIL', *a); ok or bad.append(a)
def count(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)
for n in CHARMS: say(count(O[n]) <= 700 and count(O[n + '_LOD1']) <= 250, n, count(O[n]), 'and', count(O[n + '_LOD1']), 'triangles')
M = {m.name for o in O.values() if o.type == 'MESH' for m in o.data.materials}; say(len(M) == 1, 'materials', M); I = [i for i in bpy.data.images if i.size[0]]; say(len(I) == 1 and tuple(I[0].size) == (1024, 1024), 'pictures', [i.name for i in I])
# Score_Pop starts and ends at 2 % of its size, turned differently, which nobody sees
ONCE = ('Aerial_Land', 'Grudge_Write', 'ShowOff_Score', 'Snacks_Eat', 'CactusHug_Hug', 'Score_Pop')
RIG = {t.name: o for o in O.values() if o.type == 'ARMATURE' and o.animation_data for t in o.animation_data.nla_tracks}
def pose(r, c, f):
    for t in r.animation_data.nla_tracks: t.mute = t.name != c
    S.frame_set(f); bpy.context.view_layer.update(); return {q.name: q.matrix.copy() for q in r.pose.bones}
for c, r in sorted(RIG.items()):
    t = r.animation_data.nla_tracks[c].strips[0]; a, b, n = pose(r, c, 1), pose(r, c, int(t.frame_end)), pose(r, c, 2); e = max(abs(x - y) for k in a for x, y in zip(sum(map(list, a[k]), []), sum(map(list, b[k]), []))); say(t.frame_start == 1 and (e < .002 or c == 'Score_Pop'), c, 'frames 1 to %d' % t.frame_end, 'played once' if c in ONCE else 'loop', 'ends %.4f from its first frame' % e)
# the room: the aerial in all its clips with every charm on every hook at level 3, against the points of places.needs
# a cube of places.py is 4 cm, 6.9 cm from corner to corner
E = (places.needs(0, 1) + .5) * places.CELL; K = KDTree(len(E)); [K.insert(p, i) for i, p in enumerate(E)]; K.balance(); far = {}
C = {}
for n in CHARMS:
    for c, r in RIG.items():
        if r.name == n + '_Rig':
            end = int(r.animation_data.nla_tracks[c].strips[0].frame_end)
            wet = {v.index for v in O[n].data.vertices for g in v.groups if O[n].vertex_groups[g.group].name.startswith('drip')}           # falling drops may touch the car
            for f in range(1, end + 1, 3): m = frozen(n, c, f).data; C.setdefault(n, []).append((c, f, np.array([v.co for v in m.vertices if v.index not in wet]) * 1.3))
R = O['Aerial_Rig']; base = R.matrix_world.inverted()
for c, end in (('Aerial_Idle', 61), ('Aerial_Drive', 41), ('Aerial_Land', 37)):
    for f in range(1, end, 6):
        pose(R, c, f); H = [np.array((base @ O['Hook_%d' % i].matrix_world).translation) for i in range(1, 7)]
        for n, L in C.items():
            for cc, ff, v in L[::2]:
                for h in H:
                    for p in (v * (-1, -1, 1) + h)[::5]: d = K.find(p)[2]; far[cc] = max(far.get(cc, (0,)), (round(d, 3), c, f, ff, [round(float(x), 2) for x in p]))
for c, d in sorted(far.items()): say(d[0] <= .069, 'room', c, 'at most %.3f m from the kept room' % d[0], d[1:])
# out and back
p = tempfile.mkdtemp() + '/x.glb'; A = {o.name: (count(o), tuple(round(x, 3) for x in o.dimensions)) for o in O.values() if o.type == 'MESH' and '_LOD' not in o.name}; clips = {c for c in RIG}
for r in {r.name: r for r in RIG.values()}.values():
    for t in r.animation_data.nla_tracks: t.mute = False
for o in list(S.collection.all_objects): o.hide_render = False; o.hide_set(False); o.select_set(o.name in O and '_LOD' not in o.name)
bpy.ops.export_scene.gltf(filepath=p, use_selection=True, export_animation_mode='NLA_TRACKS'); size = os.path.getsize(p); bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=p); os.remove(p)
B_ = {o.name: count(o) for o in bpy.data.objects if o.type == 'MESH'}; lost = {n: (a[0], B_.get(n)) for n, a in A.items() if B_.get(n) != a[0]}; say(not lost, 'GLB of %.1f MB, back again with the same triangles' % (size / 1e6), lost or '')
got = {a.name for a in bpy.data.actions}; say(all(any(g.startswith(c) for g in got) for c in clips), 'clips back', len(got), [c for c in clips if not any(g.startswith(c) for g in got)] or ''); print('RESULT', 'ALL GOOD' if not bad else '%d TO FIX' % len(bad))
