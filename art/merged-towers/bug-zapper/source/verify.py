"""Loads the finished .blend files and their GLBs again and compares them. Also measures the way through under the lamp, and how fast the feet of the walking surfer move.

python verify.py        about 20 seconds. Ends with OUT PROBLEMS []
"""
import os

import bpy
import numpy as np

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOOPS = ('BugZapper_Idle', 'BugZapper_BagWait', 'Surfer_LightWalk', 'Surfer_LightFly')
# clip: first and last frame of it, and the first frame of which other clip looks the same
FITS = {'BugZapper_Attack': ('BugZapper_Idle', 'BugZapper_Idle'), 'BugZapper_KnockedOut': ('BugZapper_Idle', None), 'BugZapper_BagUp': ('BugZapper_Idle', 'BugZapper_BagWait'), 'BugZapper_BagThrow': ('BugZapper_BagWait', 'BugZapper_Idle')}
ROAD = (-4.6, 4.6)                      # between the legs of the frame
bad = []


def need(ok, text):
    if not ok: bad.append(text)


def triangles(o):
    o.data.calc_loop_triangles()
    return len(o.data.loop_triangles)


def points(o):
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    m = e.to_mesh()
    p = [o.matrix_world @ v.co for v in m.vertices]
    e.to_mesh_clear()
    return p


def road_height(o):
    """Lowest point above the road, measured on 28 spots of every triangle."""
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    m = e.to_mesh()
    m.calc_loop_triangles()
    p = np.empty(len(m.vertices) * 3, np.float32)
    m.vertices.foreach_get('co', p)
    t = np.empty(len(m.loop_triangles) * 3, np.int32)
    m.loop_triangles.foreach_get('vertices', t)
    p, t = p.reshape(-1, 3), t.reshape(-1, 3)
    e.to_mesh_clear()
    low = 99
    for i in range(7):
        for j in range(7 - i):
            q = (p[t[:, 0]] * i + p[t[:, 1]] * j + p[t[:, 2]] * (6 - i - j)) / 6
            q = q[(q[:, 0] > ROAD[0]) & (q[:, 0] < ROAD[1]) & (abs(q[:, 1]) < 4.4) & (q[:, 2] > 2.2)]
            low = min(low, q[:, 2].min())
    return low


def size(p):
    return [f(q[i] for q in p) for i in range(3) for f in (min, max)]


def play(rig, clip):
    for t in rig.animation_data.nla_tracks: t.mute = t.name != clip
    rig.animation_data.action = None


def materials(o):
    return sorted(m.name.split('.')[0] for m in o.data.materials)


def check(name, lighter=()):
    bpy.ops.wm.open_mainfile(filepath='%s/%s.blend' % (HOME, name), load_ui=False)
    s = bpy.context.scene
    for c in bpy.data.collections: c.hide_viewport = False
    need(not bpy.data.fonts or all(f.filepath == '<builtin>' for f in bpy.data.fonts), 'a font in ' + name)
    for i in bpy.data.images: need(i.packed_file or i.source != 'FILE', 'not packed ' + i.name)
    rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
    info, poses = {}, {}
    for o in bpy.data.objects:
        if o.type != 'MESH' or 'collision' in o: continue
        info[o.name] = triangles(o), materials(o)
        need(len(o.data.uv_layers) == 1, 'uv layers ' + o.name)
        if o.find_armature():
            bones, names = set(rig.data.bones.keys()), [g.name for g in o.vertex_groups]
            for v in o.data.vertices:
                g = [(x.weight, names[x.group]) for x in v.groups if x.weight > 0]
                if len(g) > 4 or abs(sum(w for w, _ in g) - 1) > .01 or any(b not in bones for _, b in g):
                    need(False, 'weights %s %d %s' % (o.name, v.index, g))
                    break
    clips = {t.name: int(t.strips[0].frame_end) for t in rig.animation_data.nla_tracks}
    skinned = [o for o in bpy.data.objects if o.type == 'MESH' and o.find_armature() and 'LOD' not in o.name]
    low = 99
    for clip, last in clips.items():
        play(rig, clip)
        frames = sorted({1, 18, last // 4, last // 2, 3 * last // 4, last})
        for f in frames:
            s.frame_set(f)
            for o in skinned: poses[clip, f, o.name] = size(points(o))
        for o in skinned:
            gap = max(abs(a - b) for a, b in zip(poses[clip, 1, o.name], poses[clip, last, o.name]))
            need(clip not in LOOPS or gap < .003, 'seam %s %.3f' % (clip, gap))
        if name == 'bug-zapper':
            for f in range(1, last + 1, 6):
                s.frame_set(f)
                low = min(low, road_height(bpy.data.objects['BugZapper_Mesh']))
    if name == 'bug-zapper':
        wide = {c: [min(p[0] for (k, _, _), p in poses.items() if k == c), max(p[1] for (k, _, _), p in poses.items() if k == c)] for c in clips}
        print('OUT reach along X', {c: ['%.1f' % v for v in q] for c, q in wide.items()})
        print('OUT lowest point over the road in every clip %.2f m' % low)
    if name == 'bug-zapper':
        for level in ('', '_LOD1', '_LOD2'):
            p = points(bpy.data.objects['BugZapper_Mesh' + level])
            print('OUT size', level or 'full', ['%.2f' % x for x in size(p)])
        for clip, ends in FITS.items():
            for other, f in zip(ends, (1, clips[clip])):
                for o in skinned if other else ():
                    gap = max(abs(a - b) for a, b in zip(poses[clip, f, o.name], poses[other, 1, o.name]))
                    need(gap < .003, '%s does not fit %s at %d: %.3f %s' % (clip, other, f, gap, o.name))
    else:
        # a foot on the sand goes back one step while the other one comes forward. The game has to move him as fast as that
        play(rig, 'Surfer_LightWalk')
        y = []
        for f in range(1, clips['Surfer_LightWalk'] + 1):
            s.frame_set(f)
            y.append(rig.pose.bones['foot.R'].head.y)
        step = max(y) - min(y)
        print('OUT walking: %.2f m in one loop, %.2f m a second' % (2 * step, 2 * step / (clips['Surfer_LightWalk'] - 1) * 30))
    bones = sorted(b.name for b in rig.data.bones)

    for file in (name,) + tuple(lighter):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        s = bpy.context.scene
        s.render.fps = 30
        bpy.ops.import_scene.gltf(filepath='%s/%s.glb' % (HOME, file))
        got = [o for o in bpy.data.objects if o.type == 'MESH' and o.name in info]
        need(got, 'nothing in ' + file)
        for o in got:
            need((triangles(o), materials(o)) == info[o.name], 'different: %s %s %s' % (o.name, info[o.name], (triangles(o), materials(o))))
        rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
        need(sorted(b.name for b in rig.data.bones) == bones, 'skeleton ' + file)
        print('OUT', file, 'loaded again:', [(o.name, triangles(o)) for o in got], len(bones), 'bones')
        if file != name: continue
        need({t.name for t in rig.animation_data.nla_tracks} == set(clips), 'clips %s' % [t.name for t in rig.animation_data.nla_tracks])
        for clip in clips:
            play(rig, clip)
            shift = next(t for t in rig.animation_data.nla_tracks if t.name == clip).strips[0].frame_start - 1
            worst = 0
            for (c, f, o), before in poses.items():
                if c != clip: continue
                s.frame_set(int(round(f + shift)))
                worst = max([worst] + [abs(a - b) for a, b in zip(before, size(points(bpy.data.objects[o])))])
            print('OUT clip', clip, clips[clip], 'frames, GLB differs by %.4f m' % worst)
            need(worst < .01, 'pose %s %.3f' % (clip, worst))


check('bug-zapper', ('bug-zapper-lod1', 'bug-zapper-lod2'))
check('surfer-light')
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=HOME + '/bug-zapper-collision.glb')
for o in bpy.data.objects:
    p = [o.matrix_world @ v.co for v in o.data.vertices]
    inside = all((q - o.matrix_world @ f.center).dot(f.normal) < .002 for f in o.data.polygons for q in p)
    need(inside, 'not convex ' + o.name)
    print('OUT', o.name, ['%.1f' % x for x in size(p)])
print('OUT PROBLEMS', bad)
