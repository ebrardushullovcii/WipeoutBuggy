"""Large pictures on a plain background, from the finished files: python studio.py [name ...] [px] -> work/studio-<name>.png

name: one from VIEWS, or a tower and its tiers like freezer-62. SPP sets the quality.
"""
import json
import os
import sys
from math import cos, pi, radians, sin

import bpy
from mathutils import Matrix, Quaternion, Vector as V

HERE = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.dirname(HERE)
__file__ = HERE + '/towers.py'
exec(open(__file__, encoding='utf8').read())
WANT = [a for a in sys.argv[1:] if not a.isdigit()]
PX = next((int(a) for a in sys.argv[1:] if a.isdigit()), 1600)
SPP = int(os.getenv('SPP', '48'))
ROWS = {(r['tower'], *r['show_tiers']): r for r in json.load(open(HOME + '/places.json'))['places']}

# name: crowns (x, turn, clip, frame, lod), azimuth, height, target, size of the view in metres, width : height
ONE = [(0, 0, 'GC_Kick', 4, 0)]
VIEWS = {
    'crown': (ONE, -14, 14, (0, 0, 1.6), 6.1, 1.15),
    'back': (ONE, 160, 14, (0, 0, 1.6), 6.1, 1.15),
    'top': (ONE, 12, 52, (0, 0, 1.4), 6.2, 1.15),
    'surfer': (ONE, 8, 24, (-.05, -.2, 2.5), 2.9, 1),
    'jewel': (ONE, 30, 6, (.75, -1.5, .95), 2.5, 1.2),
    'wave': (ONE, 4, 12, (.12, -1.7, 1.2), 2.3, 1.2),
    'words': ([(5.2 * (i - 2), -72 * i, 'GC_Kick', 1, 0) for i in range(5)], 0, 6, (0, 0, 1.6), 26, 4.6),
    'landing': ([(6.4 * i, 0, 'GC_Land', f, 0) for i, f in enumerate((9, 13, 18, 25, 51))], 0, 7, (12.8, 0, 3.9), 32, 2.7),
    'lighter': ([(5.4 * (i - 1), 0, 'GC_Kick', 4, i) for i in range(3)], -8, 12, (0, 0, 1.7), 16.2, 2.9),
}


def toward(az, el):
    a, e = radians(az), radians(el)
    return V((sin(a) * cos(e), -cos(a) * cos(e), sin(e)))


def sweep(az, z, scale):
    """Floor and wall in one piece, so there is no horizon."""
    n, r = 24, 60.
    side = [(-r * 2, 0)] + [(r + 30 * sin(t), 30 - 30 * cos(t)) for t in [pi / 2 * k / n for k in range(n + 1)]] + [(r + 30, 260)]
    g = bpy.data.meshes.new('floor')
    g.from_pydata([(x, y, h) for y, h in side for x in (-400, 400)], [], [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(len(side) - 1)])
    g.polygons.foreach_set('use_smooth', [True] * len(g.polygons))
    m = bpy.data.materials.new('floor')
    m.use_nodes = True
    p = m.node_tree.nodes['Principled BSDF']
    p.inputs[0].default_value = (.36, .52, .60, 1)
    p.inputs['Roughness'].default_value = .95
    g.materials.append(m)
    o = bpy.data.objects.new('floor', g)
    bpy.context.scene.collection.objects.link(o)
    o.rotation_euler.z, o.location.z, o.scale = radians(az), z, (scale,) * 3


def light(target, size, az, el, energy, colour, width):
    v = toward(az, el)
    l = bpy.data.lights.new('L', 'AREA')
    l.shape, l.size, l.energy, l.color = 'DISK', size * width, energy * size * size, colour
    o = bpy.data.objects.new('L', l)
    bpy.context.scene.collection.objects.link(o)
    o.location, o.rotation_euler = target + v * size * 2.2, (-v).to_track_quat('-Z', 'Y').to_euler()


def bring():
    """Every piece of the finished crown, posed on its own."""
    with bpy.data.libraries.load(HOME + '/gold-crown.blend') as (x, y): y.objects = list(x.objects)
    out = {o.name.split('.')[0]: o for o in y.objects}
    for o in out.values():
        bpy.context.scene.collection.objects.link(o)
        o.hide_render = True
    return out


def crown_at(pieces, matrix, clip='GC_Kick', frame=1, lod=0, hide=()):
    """Puts a frozen copy of the crown somewhere."""
    for o in pieces.values():
        if o.animation_data:
            for t in o.animation_data.nla_tracks: t.mute = t.name != clip
    bpy.context.scene.frame_set(frame)
    bpy.context.view_layer.update()
    for name in ('GC_Crown', 'GC_Cushion', 'GC_Leg_L', 'GC_Leg_R'):
        if name in hide: continue
        o = bpy.data.objects.new('put', pieces[name + ('_LOD%d' % lod if lod else '')].data)
        bpy.context.scene.collection.objects.link(o)
        o.matrix_world = matrix @ pieces[name].matrix_world


def place(r):
    return Matrix.LocRotScale(V(r['loc']), Quaternion([r['rot'][i] for i in (3, 0, 1, 2)]), V((r['scale'],) * 3))


def shoot(name, az, el, target, view, aspect, floor=None):
    s, target, v = bpy.context.scene, V(target), toward(az, el)
    if floor is not None: sweep(az, floor, max(.05, view / 18))
    s.render.engine, s.cycles.device, s.cycles.samples = 'CYCLES', 'CPU', SPP
    s.cycles.use_denoising, s.cycles.denoiser, s.cycles.max_bounces = True, 'OPENIMAGEDENOISE', 6
    s.world = bpy.data.worlds.new('w')
    s.world.use_nodes = True
    w = s.world.node_tree.nodes['Background']
    w.inputs[0].default_value, w.inputs[1].default_value = (.70, .84, 1, 1), .55
    s.view_settings.view_transform, s.view_settings.look, s.view_settings.exposure = 'AgX', 'AgX - Medium High Contrast', .32
    big = view * 1.3 if aspect < 2 else view * .55
    light(target, big, az - 42, 40, 38, (1, .95, .87), 1.0)
    light(target, big, az + 58, 16, 13, (.80, .90, 1), 1.4)
    light(target, big, az + 172, 46, 34, (1, 1, 1), .9)
    cam = bpy.data.objects.new('c', bpy.data.cameras.new('c'))
    s.collection.objects.link(cam)
    s.camera, cam.data.lens, cam.data.clip_end, cam.data.clip_start = cam, 85, 2000, .01
    cam.location, cam.rotation_euler = target + v * view * 85 / 36 * 1.03, (-v).to_track_quat('-Z', 'Y').to_euler()
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = PX, int(PX / aspect), 100
    s.render.filepath = '%s/work/studio-%s.png' % (HOME, name)
    bpy.ops.render.render(write_still=True)
    print('OUT studio', name, flush=True)


for name in WANT or VIEWS:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    pieces = bring()
    if name in VIEWS:
        crowns, az, el, target, view, aspect = VIEWS[name]
        for x, turn, clip, f, lod in crowns: crown_at(pieces, Matrix.Translation((x, 0, 0)) @ Matrix.Rotation(radians(turn), 4, 'Z'), clip, f, lod)
        shoot(name, az, el, target, view, aspect, -.26)
        continue
    whole = name.endswith('-whole')                      # freezer-62 shows the head, freezer-62-whole all of it
    key, tiers = name.removesuffix('-whole').split('-')
    a, b = int(tiers[0]), int(tiers[1])
    obs = load(key)
    dress(key, obs, a, b)
    r = ROWS[TOWERS[key][1], a, b]
    crown_at(pieces, obs[r['parent']].matrix_world @ place(r), 'GC_Hover' if r['hover'] else 'GC_Kick', 4, 0, r['hide'])
    x, y, z = r['on_the_tower']
    if whole: shoot(name, -20, 7, (0, 0, 13.8), 31.5, 1, 0)
    else: shoot(name, -20, 10, (x * .5, y, z - .9), 12.5, 1)
