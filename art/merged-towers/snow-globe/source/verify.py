"""Loads the finished .blend files and their GLBs again and compares them. Also measures how deep arms and faces go into the glass.

python verify.py        about 40 seconds. Ends with OUT PROBLEMS []
"""
import os
import sys

import bpy
import numpy as np
from mathutils import Vector as V

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOOPS = ('SnowGlobe_Idle', 'Surfer_Shaken', 'Surfer_Trapped')
sys.dont_write_bytecode = True
sys.path.insert(0, HOME + '/source')
import moves                                                                        # noqa: E402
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


def clear_of_glass(s, rig, clip, last):
    """How deep his arms, mittens and head go into the globe, and how close the ten tourists get to the glass."""
    mesh = bpy.data.objects['SnowGlobe_Mesh']
    names = [g.name for g in mesh.vertex_groups]
    main = [names[max(v.groups, key=lambda g: g.weight).group] for v in mesh.data.vertices]
    rows = {k: np.array([i for i, n in enumerate(main) if n.startswith(k)]) for k in ('arm_', 'hand_', 'penguin_', 'gusto_')}
    deep, wide = {k: (0, 0) for k in rows}, (0, 0)
    for f in range(1, last + 1, 4):
        s.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        e = mesh.evaluated_get(dg)
        p = np.empty(len(e.data.vertices) * 3, np.float32)
        e.data.vertices.foreach_get('co', p)
        centre = np.array(rig.pose.bones['globe'].matrix @ bpy.data.objects['SnowGlobe'].data.bones['globe'].matrix_local.inverted() @ moves.CENTRE)
        d = np.linalg.norm(p.reshape(-1, 3) - centre, axis=1)
        for k, r in rows.items(): deep[k] = max(deep[k], (round(float(moves.R - d[r].min()), 2), f))
        if clip == 'SnowGlobe_Attack' and moves.SHUT <= f < 140:
            for q in range(1, moves.RIDERS + 1): wide = max(wide, (round((rig.pose.bones['rider_%d' % q].matrix.translation - V(centre)).length, 2), f))
    print('OUT', clip, 'deepest into the glass', deep, 'furthest tourist from the middle', wide, 'of', moves.R)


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
    for clip, last in clips.items():
        play(rig, clip)
        frames = sorted({1, 18, last // 4, last // 2, 3 * last // 4, last})
        for f in frames:
            s.frame_set(f)
            for o in skinned: poses[clip, f, o.name] = size(points(o))
        for o in skinned:
            gap = max(abs(a - b) for a, b in zip(poses[clip, 1, o.name], poses[clip, last, o.name]))
            need(clip not in LOOPS or gap < .003, 'seam %s %.3f' % (clip, gap))
        if name == 'snow-globe':
            clear_of_glass(s, rig, clip, last)
            every = [poses[k] for k in poses if k[0] == clip and k[2] == 'SnowGlobe_Mesh']
            print('OUT', clip, 'reaches', ['%.1f' % f(p[i] for p in every) for i, f in enumerate((min, max) * 3)])
    if name == 'snow-globe':
        play(rig, 'SnowGlobe_Idle')
        s.frame_set(1)
        for o in bpy.data.objects:
            if o.type == 'MESH' and 'collision' not in o: print('OUT size', o.name, info[o.name][0], ['%.2f' % x for x in size(points(o))])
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


check('snow-globe', ('snow-globe-lod1', 'snow-globe-lod2'))
check('surfer-shaken')
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=HOME + '/snow-globe-collision.glb')
for o in bpy.data.objects:
    p = [o.matrix_world @ v.co for v in o.data.vertices]
    inside = all((q - o.matrix_world @ f.center).dot(f.normal) < .002 for f in o.data.polygons for q in p)
    need(inside, 'not convex ' + o.name)
    print('OUT', o.name, ['%.1f' % x for x in size(p)])
print('OUT PROBLEMS', bad)
