"""Loads the finished .blend files and their GLBs again and compares them. Also measures the way through for the car.

python verify.py        about a minute. Ends with OUT PROBLEMS []
"""
import os

import bpy
import numpy as np

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOOPS = ('CarWash_Idle', 'Surfer_Scrubbed', 'Sweeper_Roll')
HARD = ('root', 'light', 'free_wax', 'riptide_yaw', 'riptide_head', 'gusto_yaw', 'gusto_head', 'hand', 'arm', 'forearm')      # a car should never touch these
SOFT = ('brush_', 'roller', 'curtain')                                                                                      # and these are supposed to touch it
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


def lane(o, bones, wide, floor=.5):
    """The way of the car, looking only at the parts on these bones: lowest point above it (measured on 28 spots of every triangle) and the free width up to 4 m."""
    names = [g.name.startswith(bones) for g in o.vertex_groups]
    mine = np.array([names[q.groups[0].group] for q in o.data.vertices])
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    m = e.to_mesh()
    m.calc_loop_triangles()
    p = np.empty(len(m.vertices) * 3, np.float32)
    m.vertices.foreach_get('co', p)
    t = np.empty(len(m.loop_triangles) * 3, np.int32)
    m.loop_triangles.foreach_get('vertices', t)
    p, t = p.reshape(-1, 3), t.reshape(-1, 3)
    t = t[mine[t[:, 0]]]
    e.to_mesh_clear()
    low, left, right = 99, -99, 99
    for i in range(7):
        for j in range(7 - i):
            q = (p[t[:, 0]] * i + p[t[:, 1]] * j + p[t[:, 2]] * (6 - i - j)) / 6
            q = q[(abs(q[:, 1]) < 5) & (abs(q[:, 0]) < 7) & (q[:, 2] > floor)]
            over, beside = q[abs(q[:, 0]) < wide][:, 2], q[q[:, 2] < 4][:, 0]
            if len(over): low = min(low, over.min())
            if (beside < 0).any(): left = max(left, beside[beside < 0].max())
            if (beside > 0).any(): right = min(right, beside[beside > 0].min())
    return low, right - left


def size(p):
    return [f(q[i] for q in p) for i in range(3) for f in (min, max)]


def play(rig, clip):
    for t in rig.animation_data.nla_tracks: t.mute = t.name != clip
    rig.animation_data.action = None


def materials(o):
    return sorted(m.name.split('.')[0] for m in o.data.materials)


def check(name, rig_name, mesh_names, file, lighter=()):
    bpy.ops.wm.open_mainfile(filepath='%s/%s.blend' % (HOME, name), load_ui=False)
    s = bpy.context.scene
    for c in bpy.data.collections: c.hide_viewport = False
    need(not bpy.data.fonts or all(f.filepath == '<builtin>' for f in bpy.data.fonts), 'a font in ' + name)
    for i in bpy.data.images: need(i.packed_file or i.source != 'FILE', 'not packed ' + i.name)
    rig = bpy.data.objects[rig_name]
    info, poses = {}, {}
    for o in bpy.data.objects:
        if o.type != 'MESH' or not o.name.startswith(mesh_names): continue
        info[o.name] = triangles(o), materials(o)
        need(o.name == 'SurferFoam' or len(o.data.uv_layers) == 1, 'uv layers ' + o.name)
        if o.find_armature():
            bones, names = set(rig.data.bones.keys()), [g.name for g in o.vertex_groups]
            for v in o.data.vertices:
                g = [(x.weight, names[x.group]) for x in v.groups if x.weight > 0]
                if len(g) > 4 or abs(sum(w for w, _ in g) - 1) > .01 or any(b not in bones for _, b in g):
                    need(False, 'weights %s %d %s' % (o.name, v.index, g))
                    break
    clips = {t.name: int(t.strips[0].frame_end) for t in rig.animation_data.nla_tracks}
    skinned = [o for o in bpy.data.objects if o.name in info and 'LOD' not in o.name]
    first = {}
    for clip, last in clips.items():
        play(rig, clip)
        low = []
        for f in sorted({1, 18, last // 4, last // 2, 3 * last // 4, last} & set(range(1, last + 1))):
            s.frame_set(f)
            for o in skinned: poses[clip, f, o.name] = size(points(o))
        for o in skinned:
            gap = max(abs(a - b) for a, b in zip(poses[clip, 1, o.name], poses[clip, last, o.name]))
            need(clip not in LOOPS or gap < .003, 'seam %s %.3f' % (clip, gap))
        if rig_name == 'CarWash':
            first[clip] = poses[clip, 1, 'CarWash_Mesh']
            for f in range(1, last + 1, 6):
                s.frame_set(f)
                low.append(lane(bpy.data.objects['CarWash_Mesh'], HARD, 4.2, .9) + (lane(bpy.data.objects['CarWash_Mesh'], SOFT, 2.0)[0], lane(bpy.data.objects['CarWash_Mesh'], 'brush_', 2.0)[1]))      # the foam on the ground is lower than .9 m
            print('OUT %-18s hard parts: %.2f m high, %.2f m wide. Brushes and felt: %.2f m high, %.2f m wide' % (clip, *[min(q[k] for q in low) for k in range(4)]), flush=True)
    for clip, p in first.items(): need(max(abs(a - b) for a, b in zip(p, first['CarWash_Idle'])) < .003, 'does not start like the idle: ' + clip)
    if rig_name == 'CarWash': need(max(abs(a - b) for c in ('CarWash_Attack', 'CarWash_Wash') for a, b in zip(poses[c, clips[c], 'CarWash_Mesh'], first['CarWash_Idle'])) < .003, 'does not end like the idle')
    print('OUT size', ['%.2f' % x for x in poses[list(clips)[0], 1, skinned[0].name]])
    bones = sorted(b.name for b in rig.data.bones)

    for glb in (file,) + tuple(lighter):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        s = bpy.context.scene
        s.render.fps = 30
        bpy.ops.import_scene.gltf(filepath='%s/%s.glb' % (HOME, glb))
        got = [o for o in bpy.data.objects if o.type == 'MESH' and o.name in info]
        need(got, 'nothing in ' + glb)
        for o in got: need((triangles(o), materials(o)) == info[o.name], 'different: %s %s %s' % (o.name, info[o.name], (triangles(o), materials(o))))
        rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
        need(sorted(b.name for b in rig.data.bones) == bones, 'skeleton ' + glb)
        print('OUT', glb, 'loaded again:', [(o.name, triangles(o)) for o in got], len(bones), 'bones', flush=True)
        if glb != file: continue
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


check('car-wash', 'CarWash', ('CarWash_Mesh',), 'car-wash', ('car-wash-lod1', 'car-wash-lod2'))
check('car-wash', 'Sweeper', ('Sweeper_Mesh',), 'sweeper', ('sweeper-lod1', 'sweeper-lod2'))
check('surfer-scrubbed', 'surfer-crowd', ('Kip', 'SurferFoam'), 'surfer-scrubbed')
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=HOME + '/car-wash-collision.glb')
for o in bpy.data.objects:
    p = [o.matrix_world @ v.co for v in o.data.vertices]
    inside = all((q - o.matrix_world @ f.center).dot(f.normal) < .002 for f in o.data.polygons for q in p)
    need(inside, 'not convex ' + o.name)
    print('OUT', o.name, ['%.1f' % x for x in size(p)])
print('OUT PROBLEMS', bad)
