"""Shared stage for all pictures: builds the tower in memory, copies it at any pair of tiers, light, floor, camera."""
import sys, os, bpy
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
ART = os.path.dirname(os.path.dirname(HERE))
from mathutils import Vector as V, Matrix
from math import *


def model():
    'build.py runs in here, its names are returned'
    for o in list(bpy.data.objects):
        if o.name in ('Cube', 'Light', 'Camera'): bpy.data.objects.remove(o, do_unlink=True)
    g = {'__name__': 'model', '__file__': os.path.join(HERE, 'build.py')}
    exec(compile(open(g['__file__'], encoding='utf8').read(), 'build.py', 'exec'), g)
    for o in g['P'].values(): o.hide_render = True; o.hide_viewport = True
    return g


def tower(g, t, s, loc=(0, 0, 0), yaw=0, pose=None, show=(), hide=(), scale=1, only=None):
    'pose: {part: local matrix}. Returns the copies'
    P = g['P']; names = [n for n in g['visible'](t, s) if n not in hide] + [n for n in show if n not in g['visible'](t, s)]; out = {}; need = list(dict.fromkeys(names)); sc = bpy.context.scene
    if only: names = [n for n in names if n in only]
    for n in need:
        q = P[n].parent
        while q and q.name.split('.')[0] not in need: need.append(q.name.split('.')[0]); q = q.parent
    for n in need: o = bpy.data.objects.new('T ' + n, P[n].data if n in names else None); sc.collection.objects.link(o); out[n] = o
    for n, o in out.items():
        if P[n].parent: o.parent = out[P[n].parent.name.split('.')[0]]
        o.matrix_basis = (pose or {}).get(n, P[n].matrix_basis)
    r = out['TT_Ground']; r.matrix_basis = Matrix.Translation(loc) @ Matrix.Rotation(radians(yaw), 4, 'Z') @ Matrix.Scale(scale, 4); return out


def cpu(sc, spp):
    sc.render.engine = 'CYCLES'; c = sc.cycles; c.device = 'CPU'; c.samples = spp; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.max_bounces = 5; c.transparent_max_bounces = 16; c.sample_clamp_indirect = 4; c.use_adaptive_sampling = True


def studio(sc, target, view, az):
    'plain background without a horizon, three soft lights'
    target = V(target); g = bpy.data.meshes.new('floor'); n = 24; R_ = 60.; prof = [(-R_ * 2, 0)] + [(R_ + 30 * sin(t), 30 - 30 * cos(t)) for t in [pi / 2 * k / n for k in range(n + 1)]] + [(R_ + 30, 260)]
    g.from_pydata([(x, y, z) for y, z in prof for x in (-400, 400)], [], [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(len(prof) - 1)]); g.polygons.foreach_set('use_smooth', [True] * len(g.polygons))
    o = bpy.data.objects.new('floor', g); sc.collection.objects.link(o); o.rotation_euler.z = radians(az); m = bpy.data.materials.new('floor'); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; p.inputs[0].default_value = (.40, .50, .60, 1); p.inputs['Roughness'].default_value = .95; g.materials.append(m)
    sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True; w = sc.world.node_tree.nodes['Background']; w.inputs[0].default_value = (.80, .88, 1, 1); w.inputs[1].default_value = .55
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = .32; big = view * 1.3
    for a, el, en, col, wd in ((az - 42, 40, 38, (1, .95, .87), 1.), (az + 58, 16, 13, (.8, .9, 1), 1.4), (az + 172, 46, 34, (1, 1, 1), .9)):
        a, el = radians(a), radians(el); d = V((sin(a) * cos(el), -cos(a) * cos(el), sin(el))); l = bpy.data.lights.new('L', 'AREA'); l.shape = 'DISK'; l.size = big * wd; l.energy = en * big * big; l.color = col; q = bpy.data.objects.new('L', l); sc.collection.objects.link(q); q.location = target + d * big * 2.2; q.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()


def shoot(path, loc, tgt, lens, size, sc=None):
    sc = sc or bpy.context.scene; c = bpy.data.objects.get('Cam') or bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam'))
    if c.name not in sc.collection.objects: sc.collection.objects.link(c)
    loc, tgt = V(loc), V(tgt); c.location = loc; c.rotation_euler = (tgt - loc).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = lens; c.data.clip_end = 3000; sc.camera = c
    r = sc.render; r.resolution_x, r.resolution_y = size; r.resolution_percentage = 100; r.image_settings.file_format = 'JPEG' if path.endswith('jpg') else 'PNG'; r.image_settings.quality = 92; r.filepath = os.path.abspath(path); bpy.ops.render.render(write_still=True); print('SHOT', path, flush=True)


def around(path, target, view, az, el, size, sc=None, lens=85):
    'from a direction, view metres wide'
    a, e = radians(az), radians(el); d = V((sin(a) * cos(e), -cos(a) * cos(e), sin(e))); shoot(path, V(target) + d * view * lens / 36 * 1.03, target, lens, size, sc)
