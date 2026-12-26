"""Pictures of the pieces: python photo.py [piece|scene ...]. The scene is the real valley from ../ski-look.blend with an avalanche halfway down the west slope and the buggy in front of it."""
import os, sys, random
from math import *
from pathlib import Path
import bpy
from mathutils import Matrix, Vector as V
HERE = Path(__file__).resolve().parent; MAP = HERE.parent; sys.path[:0] = [str(MAP / 'look'), str(MAP.parent / 'map-redwater/look')]
want = sys.argv[1:] or ['pieces', 'scene']


def stage(s, spp, pct):
    s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = spp; s.cycles.use_denoising = True; s.cycles.denoiser = 'OPENIMAGEDENOISE'; s.cycles.max_bounces = 4; s.cycles.diffuse_bounces = 2; s.render.resolution_x, s.render.resolution_y = 1600, 900; s.render.resolution_percentage = pct
    s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 88; e = bpy.data.objects.new('eye', bpy.data.cameras.new('eye')); s.collection.objects.link(e); s.camera = e; e.data.clip_end = 6000; return e


def shoot(s, eye, p, to, lens, name):
    eye.location = p; eye.data.lens = lens; eye.rotation_euler = (V(to) - V(p)).to_track_quat('-Z', 'Y').to_euler(); s.render.filepath = str(HERE / 'renders' / (name + '.jpg')); bpy.ops.render.render(write_still=True); print('PICTURE', name)


def meshes():
    with bpy.data.libraries.load(str(HERE / 'events.blend')) as (a, b): b.meshes = [m for m in a.meshes if m.split('_')[0] in ('Avalanche', 'Slope', 'Head')]
    return {m.name: m for m in b.meshes}


def put(s, me, M): o = bpy.data.objects.new(me.name, me); s.collection.objects.link(o); o.matrix_world = M; return o


if 'pieces' in want:
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; import light
    c = bpy.data.collections.new('10 light'); s.collection.children.link(c); light.light(s); M = meshes(); eye = stage(s, 24, int(os.getenv('PCT', '60')))
    b = bpy.data.meshes.new('floor'); b.from_pydata([(-200, -200, 0), (200, -200, 0), (200, 200, 0), (-200, 200, 0)], [], [(0, 1, 2, 3)]); m = bpy.data.materials.new('floor'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.62, .74, .9, 1); b.materials.append(m); put(s, b, Matrix())
    at = Matrix.Translation
    put(s, M['Avalanche_Front_A'], at((0, -4.2, 0))); put(s, M['Avalanche_Front_B'], at((0, 4.2, 0))); put(s, M['Avalanche_Catch'], at((5, -10.5, 1.5)) @ Matrix.Scale(1.5, 4)); put(s, M['Avalanche_Lump'], at((5, 11, 1.2)) @ Matrix.Scale(1.4, 4))
    put(s, M['Slope_Crack'], at((8, -4, 0))); put(s, M['Slope_Crack'], at((8, 0, 0))); put(s, M['Slope_Pennant'], at((8, 3.5, 0))); put(s, M['Head_Groove'], at((9, 9, 0)))
    shoot(s, eye, (27, -9, 9), (0, 0.5, 1.6), 30, 'pieces')
if 'scene' in want:
    bpy.ops.wm.open_mainfile(filepath=str(MAP / 'ski-look.blend')); s = bpy.context.scene; bpy.context.view_layer.update(); g = next(o for o in s.objects if o.name.endswith('ground')); M = meshes()
    for o in s.objects:
        if o.type == 'MESH' and (o.data.name.split('.')[0].endswith(' Solid') or o.data.name.startswith(('Cache', 'Snow cannon • spring')) or o.name.startswith(('Garage', 'Tank '))): o.hide_render = True
    def ground(x, y): h = g.ray_cast(V((x, y, 200)), V((0, 0, -1))); return h[1].z
    def lies(x, y, yaw):
        e = 1.5; n = V((ground(x - e, y) - ground(x + e, y), ground(x, y - e) - ground(x, y + e), 2 * e)).normalized(); f = V((cos(yaw), sin(yaw), 0)); r = n.cross(f).normalized(); f = r.cross(n); return Matrix.Translation((x, y, ground(x, y))) @ Matrix((f, r, n)).transposed().to_4x4()
    A, B = V((0., 208.)), V((0., 104.)); d = (B - A).normalized(); side = V((-d.y, d.x)); yaw = atan2(d.y, d.x); half = 23.; front = 52; r = random.Random(3)
    for i in range(6):
        v = -half + (i + .5) * 46 / 6; p = A + d * (front - abs(v) * .12 + r.uniform(-.8, .8)) + side * v; put(s, M['Avalanche_Front_' + 'AB'[i % 2]], lies(*p, yaw))
    for i in range(14):
        p = A + d * (front + 3 + r.uniform(0, 4)) + side * r.uniform(-half, half); k = r.uniform(.6, 1.5); put(s, M['Avalanche_Catch' if i % 5 == 0 else 'Avalanche_Lump'], Matrix.Translation((*p, ground(*p) + k * .8)) @ Matrix.Rotation(r.random() * 6, 4, V((1, .4, .2)).normalized()) @ Matrix.Scale(k, 4))
    for i in range(12): p = A + side * (-half + i * 4.18); put(s, M['Slope_Crack'], lies(*p, yaw))
    for v in (-1, -.33, .33, 1): p = A + side * v * half; put(s, M['Slope_Pennant'], Matrix.Translation((*p, ground(*p))) @ Matrix.Rotation(yaw, 4, 'Z'))
    with bpy.data.libraries.load(str(MAP.parent / 'hero-buggy/buggy.blend')) as (a, b): b.collections = ['HERO BUGGY']
    car = bpy.data.objects.new('car', None); s.collection.objects.link(car); car.instance_type = 'COLLECTION'; car.instance_collection = bpy.data.collections['HERO BUGGY']
    p = A + d * (front + 20); car.matrix_world = lies(*p, yaw) @ Matrix.Rotation(pi / 2, 4, 'Z')
    eye = stage(s, 14, int(os.getenv('PCT', '60'))); q = p + d * 17 + side * 6; shoot(s, eye, (*q, ground(*q) + 5), (*(A + d * (front - 4)), ground(*(A + d * front)) + 3), 24, 'avalanche')
    q = A - d * 9 + side * 9; shoot(s, eye, (*q, ground(*q) + 5.5), (*(A + d * 14 - side * 4), ground(*(A + d * 14))), 22, 'crack')
