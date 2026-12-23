"""Loads the finished .blend files and their GLBs again and compares them. Also measures the way through under the sign.

python verify.py        about a minute. Ends with OUT PROBLEMS []
"""
import os

import bpy
import numpy as np

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOOPS = ('FreeSamples_Idle', 'Surfer_Lick', 'Surfer_LickStuck', 'Tongue_Lick', 'Tongue_LickStuck')
IDLE = 'FreeSamples_Idle'
# (clip, frame) that must look like (clip, frame). -1 is the last one
SAME = ((('FreeSamples_Attack', 1), (IDLE, 1)), (('FreeSamples_Attack', -1), (IDLE, 1)), (('FreeSamples_KnockedOut', 1), (IDLE, 1)), (('FreeSamples_BagReady', 1), (IDLE, 1)),
        (('FreeSamples_BagThrow', 1), ('FreeSamples_BagReady', -1)), (('FreeSamples_BagThrow', -1), (IDLE, 1)), (('Surfer_Lick', 1), ('Surfer_LickStuck', 1)), (('Tongue_Lick', 1), ('Tongue_LickStuck', 1)))
ROAD = (-3.5, 5.15)                     # between the drips on the cone and the freezer, 8.65 m
FRIDGE = ('fridge_door', 'bag_tray', 'bag_kick', 'bag')  # all that the bag's clips move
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
            q = q[(q[:, 0] > ROAD[0]) & (q[:, 0] < ROAD[1]) & (abs(q[:, 1]) < 8) & (q[:, 2] > .45)]
            low = min(low, q[:, 2].min())
    return low


def size(p):
    return [f(q[i] for q in p) for i in range(3) for f in (min, max)]


def play(rig, clip):
    """The bag's clips only move the fridge, so they run on top of the idle."""
    for b in rig.pose.bones: b.matrix_basis.identity()
    for t in rig.animation_data.nla_tracks: t.mute = t.name != clip and not ('Bag' in clip and t.name == IDLE)
    rig.animation_data.action = None


def materials(o):
    return sorted(m.name.split('.')[0] for m in o.data.materials)


def check(name, lighter=()):
    bpy.ops.wm.open_mainfile(filepath='%s/%s.blend' % (HOME, name), load_ui=False)
    s = bpy.context.scene
    for c in bpy.data.collections: c.hide_viewport = False
    need(not bpy.data.fonts or all(f.filepath == '<builtin>' for f in bpy.data.fonts), 'a font in ' + name)
    for i in bpy.data.images: need(i.packed_file or i.source != 'FILE', 'not packed ' + i.name)
    rigs = [o for o in bpy.data.objects if o.type == 'ARMATURE']
    info, poses, clips, fridge = {}, {}, {}, {}
    for o in bpy.data.objects:
        if o.type != 'MESH' or 'collision' in o: continue
        info[o.name] = triangles(o), materials(o)
        need(len(o.data.uv_layers) == 1, 'uv layers ' + o.name)
        rig = o.find_armature()
        if rig:
            bones, names = set(rig.data.bones.keys()), [g.name for g in o.vertex_groups]
            for v in o.data.vertices:
                g = [(x.weight, names[x.group]) for x in v.groups if x.weight > 0]
                if len(g) > 4 or abs(sum(w for w, _ in g) - 1) > .01 or any(b not in bones for _, b in g):
                    need(False, 'weights %s %d %s' % (o.name, v.index, g))
                    break
    low = 99
    for rig in rigs:
        mine = [o for o in bpy.data.objects if o.type == 'MESH' and o.find_armature() == rig and 'LOD' not in o.name]
        for t in rig.animation_data.nla_tracks: clips[t.name] = rig.name, int(t.strips[0].frame_end)
        for clip in [t.name for t in rig.animation_data.nla_tracks]:
            last = clips[clip][1]
            play(rig, clip)
            for f in sorted({1, 18, last // 4, last // 2, 3 * last // 4, last}):
                s.frame_set(f)
                fridge[clip, f] = [x for b in FRIDGE if b in rig.pose.bones for row in rig.pose.bones[b].matrix for x in row]
                for o in mine: poses[clip, f, o.name] = size(points(o))
            for o in mine:
                gap = max(abs(a - b) for a, b in zip(poses[clip, 1, o.name], poses[clip, last, o.name]))
                need(clip not in LOOPS or gap < .003, 'seam %s %.3f' % (clip, gap))
            if name == 'free-samples':
                for f in range(1, last + 1, 6):
                    s.frame_set(f)
                    low = min(low, road_height(bpy.data.objects['FreeSamples_Mesh']))
        for (a, f), (b, g) in SAME:
            if a not in clips or clips[a][0] != rig.name: continue
            for o in mine:
                x, y = (poses[c, h if h > 0 else clips[c][1], o.name] for c, h in ((a, f), (b, g)))
                gap = max(abs(p - q) for p, q in zip(x, y)) if 'Bag' not in a else max(abs(p - q) for p, q in zip(*(fridge[c, h if h > 0 else clips[c][1]] for c, h in ((a, f), (b, g)))))
                need(gap < .003, '%s %d is not %s %d: %.3f %s' % (a, f, b, g, gap, o.name))
        if name == 'free-samples':
            print('OUT lowest point over the road in every clip %.2f m' % low)
            play(rig, IDLE)
            s.frame_set(1)
            for level in ('', '_LOD1', '_LOD2'): print('OUT size', level or 'full', ['%.2f' % x for x in size(points(bpy.data.objects['FreeSamples_Mesh' + level]))])
    bones = {rig.name: sorted(b.name for b in rig.data.bones) for rig in rigs}

    for file in (name,) + tuple(lighter):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        s = bpy.context.scene
        s.render.fps = 30
        bpy.ops.import_scene.gltf(filepath='%s/%s.glb' % (HOME, file))
        got = [o for o in bpy.data.objects if o.type == 'MESH' and o.name in info]
        need(got, 'nothing in ' + file)
        for o in got: need((triangles(o), materials(o)) == info[o.name], 'different: %s %s %s' % (o.name, info[o.name], (triangles(o), materials(o))))
        rigs = [o for o in bpy.data.objects if o.type == 'ARMATURE']
        for rig in rigs: need(sorted(b.name for b in rig.data.bones) == bones[rig.name], 'skeleton ' + file)
        print('OUT', file, 'loaded again:', [(o.name, triangles(o)) for o in got], [len(b) for b in bones.values()], 'bones')
        if file != name: continue
        for rig in rigs:
            want = {c for c, (r, _) in clips.items() if r == rig.name}
            need({t.name for t in rig.animation_data.nla_tracks} >= want, 'clips %s' % [t.name for t in rig.animation_data.nla_tracks])
            for clip in sorted(want):
                play(rig, clip)
                shift = next(t for t in rig.animation_data.nla_tracks if t.name == clip).strips[0].frame_start - 1
                worst = 0
                for (c, f, o), before in poses.items():
                    if c != clip: continue
                    s.frame_set(int(round(f + shift)))
                    worst = max([worst] + [abs(a - b) for a, b in zip(before, size(points(bpy.data.objects[o])))])
                print('OUT clip', clip, clips[clip][1], 'frames, GLB differs by %.4f m' % worst)
                need(worst < .01, 'pose %s %.3f' % (clip, worst))


check('free-samples', ('free-samples-lod1', 'free-samples-lod2'))
check('surfer-lick')
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=HOME + '/free-samples-collision.glb')
for o in bpy.data.objects:
    p = [o.matrix_world @ v.co for v in o.data.vertices]
    inside = all((q - o.matrix_world @ f.center).dot(f.normal) < .002 for f in o.data.polygons for q in p)
    need(inside, 'not convex ' + o.name)
    print('OUT', o.name, ['%.1f' % x for x in size(p)])
print('OUT PROBLEMS', bad)
