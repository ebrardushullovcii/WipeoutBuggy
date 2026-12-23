"""Does the loop close, does anything reach the ride or its rings, do the toys stay clear of the waves, and does the GLB match? python check.py [glb]
Without glb it checks the .blend, with it the three exported files."""
import json
import os
import sys

import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); DAM = os.path.join(ROOT, '..', '..'); bad = []
LOOPS = {'Whirl_Loop': ('PlugholeWhirl', 71), 'Toys_Loop': ('PlugholeToys', 631)}; ENDS = {'Whirl_Empty': ('PlugholeWhirl', 421), 'Toys_Empty': ('PlugholeToys', 421)}; MIDDLE = np.array([188, 238, 26.5])


def need(ok, what):
    if not ok: bad.append(what)


def tris(o): o.data.calc_loop_triangles(); return len(o.data.loop_triangles)


def points(o, clip, f):
    a = o.find_armature(); a.animation_data.action = None
    for t in a.animation_data.nla_tracks: t.mute = t.name != clip
    bpy.context.scene.frame_set(f + 1); bpy.context.scene.frame_set(f); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = e.to_mesh(); p = np.empty(len(m.vertices) * 3, 'f'); m.vertices.foreach_get('co', p); e.to_mesh_clear(); return p.reshape(-1, 3)


def owner(o): g = [x.name for x in o.vertex_groups]; return np.array([g[max(v.groups, key=lambda a: a.weight).group] for v in o.data.vertices])


bpy.ops.wm.open_mainfile(filepath=ROOT + '/plughole-whirlpool.blend'); O = bpy.data.objects
if 'glb' not in sys.argv:
    for o in [o for o in O if o.type == 'MESH']:
        names = {b.name for b in o.find_armature().data.bones}; g = [x.name for x in o.vertex_groups]; need(all(1 <= len(v.groups) <= 4 and abs(sum(a.weight for a in v.groups) - 1) < .01 and all(g[a.group] in names for a in v.groups) for v in o.data.vertices), 'weights ' + o.name)
    w, t = O['PlugholeWhirl_Mesh'], O['PlugholeToys_Mesh']; a, b = points(w, 'Whirl_Loop', 1), points(w, 'Whirl_Loop', 71); who = owner(w)
    # a ring ends where the ring ten places on began: compare the clouds of points of the two
    from mathutils.kdtree import KDTree
    k = KDTree(len(a)); [k.insert(p, i) for i, p in enumerate(a)]; k.balance(); last = {}
    for n in set(who):
        if n[:4] in ('lake', 'funn', 'thro'): z, i = n.split('_'); last[z] = max(last.get(z, 0), int(i))
    inside = np.array([not (n[:4] in ('lake', 'funn', 'thro') and int(n.split('_')[1]) > last[n.split('_')[0]] - 10) for n in who]) & ~np.char.startswith(who, 'spit') & (who != 'burp'); d = np.array([k.find(p)[2] for p in b[inside][::7]]); print('OUT the water closes its loop: %.4f m off at most, %d points' % (d.max(), len(d))); need(d.max() < .05, 'loop of the water')
    p, q = points(t, 'Toys_Loop', 1), points(t, 'Toys_Loop', 631); print('OUT the toys close theirs: %.4f m' % np.abs(p - q).max()); need(np.abs(p - q).max() < .01, 'loop of the toys')
    p = points(w, 'Whirl_Empty', 1); print('OUT the end starts where the loop starts: %.4f m' % np.abs(p - a)[(who != 'burp') & ~np.char.startswith(who, 'spit')].max()); need(np.abs(p - a)[(who != 'burp') & ~np.char.startswith(who, 'spit')].max() < .02, 'start of the end')
    p, q = points(t, 'Toys_Loop', 421), points(t, 'Toys_Empty', 1); print('OUT and the toys: %.4f m' % np.abs(p - q).max()); need(np.abs(p - q).max() < .02, 'start of the end, toys')
    ride = np.array([b[1:] for b in json.load(open(DAM + '/finale.json'))['board'] if 11 <= b[0] <= 22]) - MIDDLE; rings = [np.array([x['x'], x['y']]) - MIDDLE[:2] for x in json.load(open(DAM + '/pieces/last-ride/last-ride.json'))['places'] if x['second'] <= 22]; high = 0; near = 99; ring = 99; crash = 99; tw = owner(t)
    for f in range(1, 631, 21):
        P = points(w, 'Whirl_Loop', (f - 1) % 70 + 1); Q = points(t, 'Toys_Loop', f); r = np.hypot(P[:, 0], P[:, 1]); high = max(high, P[r > 50][:, 2].max())
        U = np.r_[P[P[:, 2] > .45], Q[Q[:, 2] > .3]]; near = min(near, min(np.hypot(*(U[:, :2] - c[:2]).T).min() for c in ride)); ring = min(ring, min(np.hypot(*(U[:, :2] - c).T).min() for c in rings)); C = P[(who == 'crests') & (P[:, 2] > 4)]
        for n in ('ferry', 'piano', 'boot_1', 'boot_2', 'boot_3'):
            c = Q[tw == n]; c = c.mean(0)
            if np.hypot(*c[:2]) > 21: crash = min(crash, np.linalg.norm(C - c, axis=1).min())
    print('OUT water outside 50 m stands %.2f m over the lake at most. Anything higher than 0.45 m stays %.1f m from the middle of the board and %.1f m from the middle of a ring. A wave comes within %.1f m of the middle of a toy' % (high, near, ring, crash)); need(high < .45, 'height'); need(near > 12, 'board'); need(ring > 8, 'ring')
else:
    info = {o.name: (tris(o), len(o.data.materials), {b.name for b in o.find_armature().data.bones}) for o in O if o.type == 'MESH'}; box = lambda p: np.r_[p.min(0), p.max(0)]; ref = {(k, c, f): box(points(O[k + '_Mesh'], c, f)) for c, (k, n) in {**LOOPS, **ENDS}.items() for f in (1, n // 3, 2 * n // 3)}
    for name, tail in (('', '_Mesh'), ('-lod1', '_LOD1'), ('-lod2', '_LOD2')):
        bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps = 30; bpy.ops.import_scene.gltf(filepath=ROOT + '/plughole-whirlpool%s.glb' % name); O = bpy.data.objects
        for k in ('PlugholeWhirl', 'PlugholeToys'):
            o = O.get(k + tail); need(o, 'missing ' + k + tail)
            if not o: continue
            n, m, bones = info[k + tail]; need(abs(tris(o) - n) <= n * .002, '%s triangles %d, now %d' % (k + tail, n, tris(o))); need(len(o.data.materials) == m, 'materials ' + k + tail); need(len(o.data.color_attributes) == 1, 'colour ' + k + tail); need(bones == {b.name for b in o.find_armature().data.bones}, 'bones ' + k + tail)
        if not name:
            worst = 0
            for (k, c, f), q in ref.items(): s = O[k + '_Mesh'].find_armature().animation_data.nla_tracks[c].strips[0]; worst = max(worst, float(np.abs(box(points(O[k + '_Mesh'], c, round(f + s.frame_start - 1))) - q).max()))
            print('OUT the GLB differs by %.4f m at most, at %d moments' % (worst, len(ref))); need(worst < .03, 'GLB differs')
    print('OUT', {k: v[:2] for k, v in info.items()})
print('OUT PROBLEMS', bad)
