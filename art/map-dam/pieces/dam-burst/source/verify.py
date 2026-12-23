"""Opens dam-burst.blend and the three GLBs again and compares them. Also: do the clips join without a jump? python verify.py"""
import os

import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); bad = []
CLIPS = {'DamLeak': (('DamLeak_Run', 109), ('DamLeak_Loop', 49)), 'DamBurst': (('DamBurst_Break', 120), ('DamBurst_Pour', 49))}


def need(ok, what):
    if not ok: bad.append(what)


def tris(o): o.data.calc_loop_triangles(); return len(o.data.loop_triangles)


def points(o, clip, f):
    a = o.find_armature(); a.animation_data.action = None
    for t in a.animation_data.nla_tracks: t.mute = t.name != clip
    bpy.context.scene.frame_set(f + 1); bpy.context.scene.frame_set(f); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = e.to_mesh(); p = np.empty(len(m.vertices) * 3, 'f'); m.vertices.foreach_get('co', p); e.to_mesh_clear(); return p.reshape(-1, 3)


def run(o):
    """How the water runs: lowest, highest and mean of both layers, over the corners of the triangles."""
    o.data.calc_loop_triangles(); k = np.empty(len(o.data.loop_triangles) * 3, 'i'); o.data.loop_triangles.foreach_get('loops', k); out = []
    for l in o.data.uv_layers: q = np.empty(len(o.data.loops) * 2, 'f'); l.uv.foreach_get('vector', q); q = q.reshape(-1, 2)[k]; out += [q.min(0), q.max(0), q.mean(0)]
    return np.concatenate(out)


def box(p): return np.r_[p.min(0), p.max(0), p.mean(0) * 0]


bpy.ops.wm.open_mainfile(filepath=ROOT + '/dam-burst.blend'); info = {}; runs = {}; ref = {}; bones = {}
for o in [o for o in bpy.data.objects if o.type == 'MESH']:
    info[o.name] = (tris(o), len(o.data.materials)); runs[o.name] = run(o); names = {b.name for b in o.find_armature().data.bones}; bones[o.name] = names; groups = [g.name for g in o.vertex_groups]
    for v in o.data.vertices:
        g = [x.weight for x in v.groups if x.weight > 0]
        if len(g) > 4 or abs(sum(g) - 1) > .01 or any(groups[x.group] not in names for x in v.groups): need(False, 'weights %s point %d %s' % (o.name, v.index, g)); break
for k, clips in CLIPS.items():
    o = bpy.data.objects[k + '_Mesh']; (once, end), (loop, n) = clips; a = points(o, once, end); b = points(o, loop, 1); c = points(o, loop, n)
    j, l = float(np.abs(a - b).max()), float(np.abs(b - c).max()); print('OUT', k, 'jump into the loop %.4f m, loop seam %.4f m' % (j, l)); need(j < .01 and l < .01, 'seam ' + k)
    for clip, e in clips:
        for f in sorted({1, e // 4, e // 2, 3 * e // 4, e}): ref[(k, clip, f)] = box(points(o, clip, f))
for name, tail in (('dam-burst', '_Mesh'), ('dam-burst-lod1', '_LOD1'), ('dam-burst-lod2', '_LOD2')):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps = 30; bpy.ops.import_scene.gltf(filepath=ROOT + '/%s.glb' % name)
    for k in CLIPS:
        o = bpy.data.objects.get(k + tail); need(o, 'missing ' + k + tail)
        if not o: continue
        t, m = info[k + tail]; need(abs(tris(o) - t) <= t * .001, '%s triangles %d, now %d' % (k + tail, t, tris(o))); need(len(o.data.materials) == m, 'materials ' + k + tail); need(len(o.data.color_attributes) == 1, 'colour layer ' + k + tail); u = run(o); need(len(u) == len(runs[k + tail]) == 12 and np.abs(u - runs[k + tail]).max() < .001, 'how the water runs ' + k + tail); need(bones[k + tail] == {b.name for b in o.find_armature().data.bones}, 'skeleton ' + k + tail)
    if tail == '_Mesh':
        worst = 0
        for (k, clip, f), q in ref.items():
            o = bpy.data.objects[k + '_Mesh']; r = o.find_armature(); s = r.animation_data.nla_tracks[clip].strips[0]; p = points(o, clip, round(f + s.frame_start - 1)); w = float(np.abs(box(p) - q).max()); worst = max(worst, w)
            need(w < .02, '%s frame %d differs by %.3f m' % (clip, f, w))
        print('OUT the GLB differs by %.4f m at most, at %d moments' % (worst, len(ref)))
print('OUT', info); print('OUT PROBLEMS', bad)
