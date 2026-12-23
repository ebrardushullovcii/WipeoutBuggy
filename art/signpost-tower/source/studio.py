"""Large pictures on a plain background, from the finished file: python studio.py [name ...] [px] -> work/studio-<name>.png

SPP sets the quality. LOD=1 or 2 shows the lighter versions.
"""
import os
import sys
from math import cos, pi, radians, sin

import bpy
from mathutils import Matrix, Vector as V

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
import pose                                                                          # noqa: E402

HOME = pose.HOME
WANT = [a for a in sys.argv[1:] if not a.isdigit()]
PX = next((int(a) for a in sys.argv[1:] if a.isdigit()), 1600)
LOD = '_LOD' + os.environ['LOD'] if os.getenv('LOD') else ''
# name: what stands there: (scenic, rush, move, second, x) or a loose piece (name, x, y, z, turn), then azimuth, height, target (None: middle), size of the view in metres (None: all of it), width : height
VIEWS = {
    'tower': ([(0, 0, 'Idle', 0, 0)], -14, 4, None, None, .8),
    'back': ([(0, 0, 'Idle', 0, 0)], 160, 8, None, None, .8),
    'face': ([(0, 0, 'Idle', 0, 0)], -10, 2, (0, -1.5, 7.55), 6.4, 1.4),
    'map': ([(0, 0, 'Idle', 3.4, 0)], -8, 3, (-.3, -1.5, 6.6), 8.6, 1.2),
    'explain': ([(0, 0, 'Explain', .85, 0)], -8, 3, (-.9, -1, 7.0), 9.6, 1.2),
    'point': ([(0, 2, 'Point', .24, 0)], -8, 3, (0, -1, 8.2), 11.5, 1.1),
    'arrows': ([(0, 0, 'Idle', 0, 0)], -14, 2, (0, 0, 13.6), 12.5, 1.3),
    'iron': ([(0, 1, 'Idle', 0, 0)], -14, 2, (-.6, 0, 13.6), 12.5, 1.3),
    'scenic': ([(1, 0, 'Idle', 0, 0), (2, 0, 'Idle', 0, 16), (3, 0, 'Idle', 0, 34)], -10, 4, None, None, 2.2),
    'scenic-late': ([(4, 0, 'Idle', 0, 0), (5, 0, 'Idle', 0, 19), (6, 0, 'Idle', 0, 40)], -10, 4, None, None, 2.0),
    'rush': ([(0, 1, 'Idle', 0, 0), (0, 2, 'Idle', 0, 15), (0, 3, 'Idle', 0, 31)], -10, 4, None, None, 2.2),
    'rush-late': ([(0, 4, 'Idle', 0, 0), (0, 5, 'Idle', 0, 18), (0, 6, 'Hail', .42, 36)], -10, 4, None, None, 2.0),
    'roundabout': ([(3, 0, 'Idle', 0, 0)], -16, 6, None, None, 1),
    'coach-parties': ([(5, 2, 'Idle', 3.4, 0)], -10, 5, None, None, 1.15),
    'spaghetti': ([(6, 0, 'Idle', 0, 0)], -26, 7, None, None, .85),
    'spaghetti-close': ([(6, 2, 'Idle', 0, 0)], -14, 3, (0, -1, 6.6), 17, 1.2),
    'rush-hour': ([(0, 6, 'Hail', .42, 0)], -24, 5, None, None, .75),
    'station': ([(0, 6, 'Idle', 0, 0)], -30, 5, (0, 0, 3.4), 12, 1.3),
    'clock': ([(0, 6, 'Idle', 0, 0)], -30, 3, (0, 0, 20.5), 10, 1),
    'shelter': ([(0, 5, 'Idle', 0, 0)], 205, 8, (-.6, 2, 5.6), 14, 1.15),
    'request-stop': ([(0, 4, 'Hail', .63, 0)], -8, 4, (1.6, 0, 6.4), 12.5, 1.2),
    'telescope': ([(2, 0, 'Idle', 0, 0)], 20, 5, (1.6, -2, 4.0), 11.5, 1.25),
    'knocked-out': ([(0, 0, 'KnockedOut', 1.6, 0)], -30, 14, None, None, 1.5),
    'knocked-out-big': ([(3, 0, 'KnockedOut_Big', 1.5, 0), (6, 0, 'KnockedOut_Big', 1.5, 21), (0, 6, 'KnockedOut_Big', 1.5, 40)], -10, 4, None, None, 1.9),
    'fall': ([(0, 0, 'KnockedOut', .2, 0), (0, 0, 'KnockedOut', .8, 17), (0, 0, 'KnockedOut', 1.6, 40)], -8, 5, None, None, 2.4),
    'bus': ([('Bus', 0, 0, 0, 0)], -34, 9, None, None, 1.4),
    'bus-driver': ([('Bus', 0, 0, 0, 0)], 6, 3, (.1, -4, 2.6), 5.2, 1.3),
    'bus-double': ([('Bus_Double', 0, 0, 0, 0)], -32, 12, None, None, 1.2),
    'pieces': ([('Sign_Ground', -2.7, 0, 0, 6), ('Sign_Ground_2', 0, .3, 0, -8), ('Sign_Ground_3', 2.7, 0, 0, 5), ('Guide_Umbrella', 5.2, 0, 1.6, 20)], -6, 6, None, None, 2.4),
}


def toward(az, el):
    a, e = radians(az), radians(el)
    return V((sin(a) * cos(e), -cos(a) * cos(e), sin(e)))


def sweep(az, scale):
    """Floor and wall in one piece, so there is no horizon."""
    n, r = 24, 60.
    side = [(-r * 2, 0)] + [(r + 30 * sin(t), 30 - 30 * cos(t)) for t in [pi / 2 * k / n for k in range(n + 1)]] + [(r + 30, 260)]
    g = bpy.data.meshes.new('floor')
    g.from_pydata([(x, y, h) for y, h in side for x in (-400, 400)], [], [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(len(side) - 1)])
    g.polygons.foreach_set('use_smooth', [True] * len(g.polygons))
    m = bpy.data.materials.new('floor'); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']
    p.inputs[0].default_value = (.55, .50, .42, 1); p.inputs['Roughness'].default_value = .95
    g.materials.append(m)
    o = bpy.data.objects.new('floor', g); s.collection.objects.link(o); o.rotation_euler.z, o.scale = radians(az), (scale,) * 3
    return o


def light(target, size, az, el, energy, colour, width):
    v = toward(az, el)
    l = bpy.data.lights.new('L', 'AREA'); l.shape, l.size, l.energy, l.color = 'DISK', size * width, energy * size * size, colour
    o = bpy.data.objects.new('L', l); s.collection.objects.link(o); o.location = target + v * size * 2.2; o.rotation_euler = (-v).to_track_quat('-Z', 'Y').to_euler()
    return o


bpy.ops.wm.open_mainfile(filepath=HOME + '/signpost-tower.blend', load_ui=False)
s = bpy.context.scene
data = {o.name: o.data for o in bpy.data.objects if o.type == 'MESH'}
for o in list(s.collection.all_objects): bpy.data.objects.remove(o)
s.render.engine, s.cycles.device = 'CYCLES', 'CPU'
s.cycles.samples, s.cycles.use_denoising, s.cycles.max_bounces = int(os.getenv('SPP', '64')), True, 6
s.world = bpy.data.worlds.new('w'); s.world.use_nodes = True
sky = s.world.node_tree.nodes['Background']; sky.inputs[0].default_value, sky.inputs[1].default_value = (.80, .88, 1, 1), .55
s.view_settings.view_transform, s.view_settings.look, s.view_settings.exposure = 'AgX', 'AgX - Medium High Contrast', .32
os.makedirs(HOME + '/work', exist_ok=True)
for name in WANT or VIEWS:
    what, az, el, target, view, aspect = VIEWS[name]
    seen, made = [], []
    for w in what:
        if isinstance(w[0], str):
            place = Matrix.Translation(w[1:4]) @ Matrix.Rotation(radians(w[4]), 4, 'Z')
            m = {n: q for n, q in pose.matrices(parts=pose.J['pieces']).items() if n in pose.J['piece_parts'][w[0]]}
        else: place = Matrix.Translation((w[4], 0, 0)); m = pose.matrices(*w[:4])
        for n, q in m.items():
            if n + LOD not in data: continue
            o = bpy.data.objects.new(n, data[n + LOD]); s.collection.objects.link(o); o.matrix_world = place @ q; made.append(o)
            if n not in ('R2_Line', 'NB_Mouth', 'NB_Mouth_Talk'): seen += [o.matrix_world @ v.co for v in list(o.data.vertices)[::3]]
    v = toward(az, el); q = (-v).to_track_quat('-Z', 'Y').to_matrix(); right, up = q @ V((1, 0, 0)), q @ V((0, 1, 0))
    if target is None:
        a, b = [p.dot(right) for p in seen], [p.dot(up) for p in seen]
        middle = sum(seen, V((0, 0, 0))) / len(seen)
        target = middle + right * ((min(a) + max(a)) / 2 - middle.dot(right)) + up * ((min(b) + max(b)) / 2 - middle.dot(up))
        view = max(max(a) - min(a), (max(b) - min(b)) * aspect) * 1.07
    target = V(target); big = view * 1.3
    made.append(sweep(az, max(.02, max(view, 10) / 18)))
    made += [light(target, big, az - 42, 40, 38, (1, .95, .87), 1.0), light(target, big, az + 58, 16, 13, (.80, .90, 1), 1.4), light(target, big, az + 172, 46, 34, (1, 1, 1), .9)]
    cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(cam); s.camera = cam; made.append(cam)
    cam.data.sensor_fit = 'HORIZONTAL'; cam.data.lens, cam.data.clip_start, cam.data.clip_end = 85, .01, 2000
    cam.location = target + v * view * 85 / 36 * 1.03; cam.rotation_euler = q.to_euler()
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = PX, int(PX / aspect), 100
    s.render.filepath = '%s/work/studio-%s%s.png' % (HOME, name, LOD.lower())
    bpy.ops.render.render(write_still=True)
    print('OUT studio', name, flush=True)
    for o in made: bpy.data.objects.remove(o)
