"""Shared by all pictures: the tower at any pair of tiers and in any pose, light, a camera, and where the borrowed art is."""
import os
import sys
from math import *
import bpy
from mathutils import Matrix, Vector as V
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
ART = os.environ.get('ART', os.path.dirname(os.path.dirname(HERE)))             # ART=... if the rest of the art is in another folder
WORK = os.path.join(HERE, '..', 'work'); os.makedirs(WORK, exist_ok=True)


def model():
    'build.py run in here. Gives its names back'
    g = {'__name__': 'model', '__file__': os.path.join(HERE, 'build.py')}; exec(compile(open(g['__file__'], encoding='utf8').read(), 'build.py', 'exec'), g)
    for o in g['P'].values(): o.hide_render = o.hide_viewport = True
    return g


def tower(g, s, l, loc=(0, 0, 0), yaw=0, pose=None, show=(), hide=(), scale=1, names=None):
    'a copy of the tower. pose: {part: local matrix}. Returns the copies'
    P = g['P']; names = [n for n in (names or g['visible'](s, l)) if n not in hide] + [n for n in show if n not in g['visible'](s, l)]; need = list(names); out = {}
    for n in need:
        q = P[n].parent
        if q and q.name.split('.')[0] not in need: need.append(q.name.split('.')[0])
    for n in need: o = bpy.data.objects.new('T ' + n, P[n].data if n in names else None); bpy.context.scene.collection.objects.link(o); out[n] = o
    for n, o in out.items():
        if P[n].parent: o.parent = out[P[n].parent.name.split('.')[0]]
        o.matrix_basis = (pose or {}).get(n, P[n].matrix_basis)
    if 'CL_Head' in out:
        up, k = g['place'](s, l); b = out['CL_Head'].matrix_basis.copy(); out['CL_Head'].matrix_basis = Matrix.Translation(up) @ b @ Matrix.Scale(k, 4)
    for n, o in out.items():
        if not P[n].parent: o.matrix_basis = Matrix.Translation(loc) @ Matrix.Rotation(radians(yaw), 4, 'Z') @ Matrix.Scale(scale, 4) @ (o.matrix_basis if n != 'CL_Ground' else Matrix())
    return out


def cycles(sc, samples):
    sc.render.engine = 'CYCLES'; c = sc.cycles; c.samples = samples; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.max_bounces = 5; c.transparent_max_bounces = 16; c.device = 'CPU'; c.sample_clamp_indirect = 4


def plain(sc, floor=True):
    'simple daylight for quick looks'
    w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (.55, .74, .95, 1); b.inputs[1].default_value = .75
    q = bpy.data.lights.new('sun', 'SUN'); q.energy = 3.8; q.angle = .05; q.color = (1, .92, .80); o = bpy.data.objects.new('sun', q); sc.collection.objects.link(o); o.rotation_euler = (.86, 0, -.62)
    if floor:
        me = bpy.data.meshes.new('floor'); me.from_pydata([(-260, -260, 0), (260, -260, 0), (260, 260, 0), (-260, 260, 0)], [], [(0, 1, 2, 3)]); f = bpy.data.objects.new('floor', me); sc.collection.objects.link(f)
        m = bpy.data.materials.new('sand'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.62, .44, .26, 1); m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .95; me.materials.append(m)
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = -.05


def shoot(path, loc, target, lens, size, sc=None):
    sc = sc or bpy.context.scene; c = bpy.data.objects.get('Cam') or bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam'))
    if c.name not in sc.collection.objects: sc.collection.objects.link(c)
    loc, target = V(loc), V(target); c.location = loc; c.rotation_euler = (target - loc).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = lens; c.data.clip_end = 3000; sc.camera = c
    sc.render.resolution_x, sc.render.resolution_y = size; sc.render.resolution_percentage = 100; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.compression = 15; sc.render.filepath = os.path.abspath(path)
    bpy.ops.render.render(write_still=True); print('SHOT', path, flush=True)
