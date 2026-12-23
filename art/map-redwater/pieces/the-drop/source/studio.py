"""Large pictures of single pieces on a plain background. python studio.py sheet.json: a list of {file, show, place, clip, frame, az, el, at, size, out, px}."""
import bpy, sys, json, os
from math import *
from mathutils import Vector as V
X, Y = V((1, 0, 0)), V((0, 1, 0))


def ray(az, el): a, e = radians(az), radians(el); return V((sin(a) * cos(e), -cos(a) * cos(e), sin(e)))


def soft(target, size, az, el, energy, colour, width):
    v = ray(az, el); l = bpy.data.lights.new('L', 'AREA'); l.shape = 'DISK'; l.size = size * width; l.energy = energy * size * size; l.color = colour
    o = bpy.data.objects.new('L', l); bpy.context.scene.collection.objects.link(o); o.location = target + v * size * 2.2; o.rotation_euler = (-v).to_track_quat('-Z', 'Y').to_euler()


def shot(j):
    if j.get('file') and bpy.data.filepath != j['file']: bpy.ops.wm.open_mainfile(filepath=j['file'])
    s = bpy.context.scene
    for n, (x, y, z, r) in j.get('place', {}).items(): s.objects[n].location = (x, y, z); s.objects[n].rotation_euler.z = radians(r)
    for o in s.objects:
        if o.type in ('MESH', 'LIGHT'): o.hide_render = o.type == 'LIGHT' or o.name not in j['show']
        if o.type == 'ARMATURE' and o.animation_data:
            o.animation_data.action = None
            for t in o.animation_data.nla_tracks: t.mute = t.name != j.get('clip')
    s.frame_set(j.get('frame', 1)); dg = bpy.context.evaluated_depsgraph_get(); pts = []
    for n in j['show']: e = s.objects[n].evaluated_get(dg); m = e.to_mesh(); pts += [e.matrix_world @ v.co for v in m.vertices]
    v = ray(j['az'], j['el']); q = (-v).to_track_quat('-Z', 'Y').to_matrix(); right, up = q @ X, q @ Y; target, size = j.get('at'), j.get('size')
    if target is None:
        a = [p.dot(right) for p in pts]; b = [p.dot(up) for p in pts]; mid = sum(pts, V()) / len(pts); target = mid + right * ((min(a) + max(a)) / 2 - mid.dot(right)) + up * ((min(b) + max(b)) / 2 - mid.dot(up)); size = size or max(max(a) - min(a), max(b) - min(b)) * 1.08
    target = V(target); before = set(bpy.data.objects); n = 24; R = 12 * size; low = min(p.z for p in pts) - .002 * size
    prof = [(-R, 0)] + [(R / 3 + R / 4 * sin(t), R / 4 - R / 4 * cos(t)) for t in [pi / 2 * k / n for k in range(n + 1)]] + [(R / 3 + R / 4, 3 * R)]; g = bpy.data.meshes.new('floor')
    g.from_pydata([(x, y, z) for y, z in prof for x in (-3 * R, 3 * R)], [], [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(len(prof) - 1)]); g.polygons.foreach_set('use_smooth', [True] * len(g.polygons)); f = bpy.data.objects.new('floor', g); s.collection.objects.link(f); f.rotation_euler.z = radians(j['az']); f.location = (target.x, target.y, low)
    m = bpy.data.materials.new('floor'); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; p.inputs[0].default_value = (*j.get('floor', (.40, .50, .60)), 1); p.inputs['Roughness'].default_value = .95; g.materials.append(m)
    s.world = s.world or bpy.data.worlds.new('w'); s.world.use_nodes = True; w = s.world.node_tree.nodes['Background']; w.inputs[0].default_value = (.80, .88, 1, 1); w.inputs[1].default_value = .55
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = .32; big = size * 1.3
    soft(target, big, j['az'] - 42, 40, 38, (1, .95, .87), 1.); soft(target, big, j['az'] + 58, 16, 13, (.8, .9, 1), 1.4); soft(target, big, j['az'] + 172, 46, 34, (1, 1, 1), .9)
    c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(c); s.camera = c; c.data.lens = 85; c.data.clip_end = 5000; c.data.clip_start = .01; w_, h_ = j.get('px', (500, 500)); k = 85 / 36 * size * (1 if w_ >= h_ else 1) * (max(w_, h_) / min(w_, h_) if j.get('fit') else 1); c.location = target + v * k; c.rotation_euler = (-v).to_track_quat('-Z', 'Y').to_euler()
    s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = j.get('spp', 16); s.cycles.use_denoising = True; s.cycles.denoiser = 'OPENIMAGEDENOISE'; s.cycles.max_bounces = 6
    s.render.resolution_x, s.render.resolution_y = w_, h_; s.render.resolution_percentage = 100; s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGB'; s.render.filepath = j['out']; bpy.ops.render.render(write_still=True)
    for o in set(bpy.data.objects) - before: bpy.data.objects.remove(o)


if __name__ == '__main__':
    for j in json.load(open(sys.argv[1])): shot(j)
