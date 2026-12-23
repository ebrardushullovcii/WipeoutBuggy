"""Opens an evolution, imports its .glb files again and compares them: python verify.py <folder of the evolution> <file without .blend>

Triangles, weights, loop seams, the pose of every mesh at five moments of every clip, and how far anything reaches below the ground.
"""
import os
import sys

import bpy
import numpy as np

HOME, FILE = os.path.abspath(sys.argv[1]), sys.argv[2]; D = bpy.data; bad = []; ONCE = ('Tower_Fall', 'Tower_Snap', 'Tower_Build', 'Thief_Grab', 'Thief_Drop', 'FryBox_Toss', 'Surfer_Robbed')


def points(o):
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = e.to_mesh(); a = np.empty(len(m.vertices) * 3, 'f'); m.vertices.foreach_get('co', a); a = a.reshape(-1, 3)
    w = np.array(e.matrix_world); a = a @ w[:3, :3].T + w[:3, 3]; e.to_mesh_clear(); return a


def triangles(o): o.data.calc_loop_triangles(); return len(o.data.loop_triangles)


def only(clip):
    """Plays one clip on every rig that has it, straight from its action: tracks that get muted and unmuted don't always play again"""
    for o in D.objects:
        if not o.animation_data: continue
        t = next((t for t in o.animation_data.nla_tracks if t.name.split('.')[0] == clip), None)
        for x in o.animation_data.nla_tracks: x.mute = True
        o.animation_data.action = t.strips[0].action if t else None
        if t: o.animation_data.action_slot = t.strips[0].action_slot
        for b in (o.pose.bones if o.pose else ()): b.matrix_basis.identity()  # what the last clip moved and this one doesn't


def at(clip, f): only(clip); bpy.context.scene.frame_set(f + 1); bpy.context.scene.frame_set(f)  # there and back, or Blender doesn't pose again on the same frame


def box(a): return np.concatenate([a.min(0), a.max(0)])


def owner(o):
    while o:
        if o.animation_data and o.animation_data.nla_tracks: return {t.name for t in o.animation_data.nla_tracks}
        o = o.parent
    return set()


bpy.ops.wm.open_mainfile(filepath='%s/%s.blend' % (HOME, FILE), load_ui=False); s = bpy.context.scene
meshes = [o for o in D.objects if o.type == 'MESH' and (o.parent or o.find_armature())]; count = {o.name: triangles(o) for o in meshes}; clips = {}; want = {}
for i in D.images:
    if i.source == 'FILE' and not i.packed_files and not (i.filepath.startswith('//') and os.path.exists(bpy.path.abspath(i.filepath))): bad.append('picture missing ' + i.name)
for o in meshes:
    if o.find_armature():
        for v in o.data.vertices:
            if len(v.groups) > 4 or abs(sum(g.weight for g in v.groups) - 1) > .01: bad.append('weights ' + o.name); break
for o in D.objects:
    for t in (o.animation_data.nla_tracks if o.animation_data else ()): clips[t.name] = int(t.strips[0].frame_end)
for c, n in sorted(clips.items()):
    at(c, 1); own = [o for o in meshes if c in owner(o)]; low = 9
    for f in range(1, n + 1):
        s.frame_set(f)
        if f in {1, n // 4, n // 2, 3 * n // 4, n}:
            for o in own: want[c, f, o.name] = points(o)
        if FILE == 'wobbly-tower': low = min(low, min(points(o)[:, 2].min() for o in own if '_LOD' not in o.name))
    if c not in ONCE:
        g = max(np.abs(want[c, 1, o.name] - want[c, n, o.name]).max() for o in own)
        if g > .003: bad.append('loop %s jumps %.3f m' % (c, g))
    print('OUT clip', c, n, 'frames', [o.name for o in own if '_LOD' not in o.name], 'lowest %.2f' % low if low < 9 else '')
only('none')
for suffix in [x for x in ('', '-lod1', '-lod2') if os.path.exists('%s/%s%s.glb' % (HOME, FILE, x))]:
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.fps = 24; bpy.ops.import_scene.gltf(filepath='%s/%s%s.glb' % (HOME, FILE, suffix)); here = [o for o in D.objects if o.type == 'MESH' and o.name in count]; worst = 0
    for o in here:
        if abs(triangles(o) - count[o.name]) > 4: bad.append('triangles %s %d %d' % (o.name, count[o.name], triangles(o)))
    for o in D.objects:
        if o.animation_data: o.animation_data.action = None
    starts = [t.strips[0].frame_start for o in D.objects if o.animation_data for t in o.animation_data.nla_tracks]; shift = 0 if starts and min(starts) >= 1 else 1; now = None
    for (c, f, n), a in want.items():
        o = next((o for o in here if o.name == n), None)
        if o is None: continue
        if now != (c, f): at(c, f - shift); now = c, f
        g = np.abs(box(points(o)) - box(a)).max(); worst = max(worst, g)
        if g > .02: bad.append('pose %s %s %d %.3f' % (n, c, f, g))
    print('OUT glb', FILE + suffix, len(here), 'meshes, worst difference %.4f m' % worst, 'materials', sorted(m.name for m in D.materials))
print('OUT triangles', count); print('OUT PROBLEMS', bad)
