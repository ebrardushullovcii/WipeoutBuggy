"""Large pictures of each part on a plain background, from the finished files: python studio.py [name ...] [px] -> work/studio-<name>.png

SPP sets the quality. LOD=1 or 2 shows the lighter versions."""
import os
import sys
from math import cos, pi, radians, sin

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
from finished import *                                                    # noqa: E402,F401,F403

WANT = [a for a in sys.argv[1:] if not a.isdigit()]
PX = next((int(a) for a in sys.argv[1:] if a.isdigit()), 1600)
LOD = '_LOD' + os.environ['LOD'] if os.getenv('LOD') else ''

# name: mix, move, seconds, azimuth, height, target (None: middle), width of the view in metres (None: all of it), width : height
VIEWS = {
    'tower': ((0, 0), 'idle', .55, -18, 6, None, None, 1), 'back': ((0, 0), None, 0, 150, 8, None, None, 1), 'face': ((0, 0), 'idle', .1, -9, 2, (0, -2, 7.0), 9.2, 1.15),
    'sign': ((0, 0), None, 0, 8, 6, (.6, -4, 2.2), 9.2, 1.4), 'hats': ((0, 0), None, 0, -64, 14, (-3.0, .4, 1.5), 4.6, 1.4), 'little-slide': ((0, 0), None, 0, 62, 14, (2.8, .4, 1.8), 7, 1.4),
    'send': ((0, 0), 'send', .48, -14, 3, (0, -2, 6.2), 11.5, 1.15), 'send-2': ((0, 0), 'send', .84, -14, 3, (0, -2, 6.0), 11.5, 1.15), 'oops': ((0, 0), 'oops', .45, -10, 3, (0, -2, 7), 12.5, 1.15), 'asleep': ((0, 0), 'asleep', 0, -12, 4, (0, -2, 7), 12.5, 1.15),
    'knocked-out': ((0, 0), 'knocked_out', 1.2, -24, 8, None, None, 1.15), 'knocked-out-side': ((0, 0), 'knocked_out', 1.2, 78, 6, None, None, 1.15),
    'bell': ((4, 0), 'bell', .36, -14, 4, (1, 0, 15.5), 17, 1.15), 'wave': ((6, 0), 'wave', .35, -12, 4, (0, 0, 18), 17, 1.15),
    **{'playtime-%d' % k: ((k, 0), 'idle', 3.5, -24, 7, (.5, 0, 12.4), 20.5, .78) for k in range(1, 7)}, **{'lessons-%d' % k: ((0, k), 'idle', 1.4, -20, 7, (.5, 0, 12.4), 20.5, .78) for k in range(1, 7)},
    'bunk': ((1, 0), None, 0, -78, 8, (-3.5, 2, 6.2), 13.5, 1), 'rope': ((2, 0), None, 0, -10, 4, (0, -4.6, 2.6), 10.5, 1.5), 'frame': ((3, 0), None, 0, -30, 10, (0, 0, 4.0), 14.5, 1.3), 'tent': ((5, 0), None, 0, 8, 8, (0, -2, 3.6), 14.5, 1.3),
    'school': ((6, 0), None, 0, -10, 6, (.4, 0, 6.0), 13.5, 1.05), 'clock': ((6, 0), None, 0, -16, 3, (6.2, 3, 20.2), 9, .8), 'roof': ((6, 0), 'wave', .3, -14, 12, (.6, 0, 16.4), 16, 1.15),
    'sharpener': ((0, 1), None, 0, 34, 14, (5.4, .4, 5.2), 7.5, 1.3), 'splinters': ((0, 2), None, 0, -8, 4, (0, -2, 7.6), 14.5, 1.15), 'big-sister-lap': ((0, 3), None, 0, -4, 5, (1.0, -4, 5.6), 7.5, 1.15), 'mohawk': ((0, 3), None, 0, -56, 5, None, None, .9),
    'chart': ((0, 4), None, 0, 6, 4, (4.6, 2, 10.5), 14, .8), 'shoes': ((0, 5), None, 0, -36, 5, (-5, 1, 7), 12, .9), 'iron': ((0, 5), None, 0, -14, 6, (0, 0, 12.6), 14, 1), 'headmistress': ((0, 6), None, 0, -12, 3, (0, -1, 14.6), 15, 1),
    'throne': ((0, 6), None, 0, -14, 7, (0, -1, 4.6), 13, 1.2), 'mix-6-2': ((6, 2), 'idle', 3.5, -22, 7, None, None, .86), 'mix-2-6': ((2, 6), 'idle', .5, -22, 7, None, None, .86), 'mix-6-0-out': ((6, 2), 'knocked_out', 1.2, -22, 7, None, None, .86),
    'mix-0-6-out': ((0, 6), 'knocked_out', 1.2, -22, 7, None, None, .86), 'mix-3-out': ((3, 0), 'knocked_out', 1.2, -22, 7, None, None, .86)}
# name: [(mesh, clip, frame, x, y, turn, size)], azimuth, height, target, width, width : height
LOOSE = {
    'small': ([('Urchin_Small', 'Urchin_Waddle', 7, -1.05, 0, 0, 1), ('Urchin_Small', 'Urchin_Sleep', 1, 0, 0, -10, 1), ('Urchin_Yellow', 'Urchin_Waddle', 19, 1.05, 0, 10, 1)], -8, 12, None, None, 2.1),
    'small-moves': ([('Urchin_Small', c, f, -3.4 + 1.12 * k, 0, 8, 1) for k, (c, f) in enumerate((('Urchin_Waddle', 7), ('Urchin_Waddle', 19), ('Urchin_LieDown', 14), ('Urchin_Sleep', 16), ('Urchin_Stepped', 3), ('Urchin_Stepped', 12), ('Urchin_Pop', 6)))], 0, 10, None, None, 4.6),
    'sister': ([('Urchin_Sister', 'Sister_Idle', 1, 0, 0, 0, 1)], -16, 6, None, None, 1.05), 'sister-moves': ([('Urchin_Sister', c, f, 4.2 * k, 0, 0, 1) for k, (c, f) in enumerate((('Sister_Idle', 44), ('Sister_Stepped', 3), ('Sister_Stepped', 13), ('Sister_Leave', 36)))], 0, 7, None, None, 3.6),
    'beanbag': ([('Urchin_Beanbag', None, 1, 0, 0, 0, 1), ('Urchin_Beanbag_Popped', None, 1, 10.6, 0, 0, 1)], -6, 14, None, None, 2.1),
    'far-away': ([('Urchin_Small' + l, 'Urchin_Waddle', 7, 1.1 * k, 0, 0, 1) for k, l in enumerate(('', '_LOD1', '_LOD2'))] + [('Urchin_Sister' + l, 'Sister_Idle', 1, 5.3 + 3.9 * k, 0, 0, 1) for k, l in enumerate(('', '_LOD1', '_LOD2'))], -10, 8, None, None, 3.8)}
HOPS = (1, 5, 8, 12, 19, 24)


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
    m = bpy.data.materials.new('floor')
    m.use_nodes = True
    p = m.node_tree.nodes['Principled BSDF']
    p.inputs[0].default_value = (.46, .56, .62, 1)
    p.inputs['Roughness'].default_value = .95
    g.materials.append(m)
    o = bpy.data.objects.new('floor', g)
    bpy.context.scene.collection.objects.link(o)
    o.rotation_euler.z, o.scale = radians(az), (scale,) * 3


def light(target, size, az, el, energy, colour, width):
    v = toward(az, el)
    l = bpy.data.lights.new('L', 'AREA')
    l.shape, l.size, l.energy, l.color = 'DISK', size * width, energy * size * size, colour
    o = bpy.data.objects.new('L', l)
    bpy.context.scene.collection.objects.link(o)
    o.location = target + v * size * 2.2
    o.rotation_euler = (-v).to_track_quat('-Z', 'Y').to_euler()


def new():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.fps = 30
    return s


def tower(mix, move, t):
    s = new()
    o = bring(s, HOME + '/urchin-tower.blend', lambda n: '_Col_' not in n and (n.endswith(LOD) if LOD else '_LOD' not in n))
    show = pose(o, mix, move, t, LOD)
    for n, q in o.items(): q.hide_render = n not in show
    return s, [o[n] for n in show if o[n].type == 'MESH']


def loose(pieces):
    s, show = new(), []
    for mesh, clip, frame, x, y, turn, size in pieces:
        rig_name = 'UrchinSister' if 'Sister' in mesh else 'Urchin' if clip else None
        o = bring(s, HOME + '/urchins.blend', lambda n: n in (mesh, rig_name))
        s.frame_set(frame)
        if rig_name:
            rig = o[rig_name]
            play(rig, clip)
            rig.location = (0, 0, 0)
        o[mesh].hide_render = False
        if not rig_name: o[mesh].location = (0, 0, 0)
        s.frame_set(frame)
        dg = bpy.context.evaluated_depsgraph_get()
        m = bpy.data.meshes.new_from_object(o[mesh].evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
        for q in o.values(): bpy.data.objects.remove(q)
        q = bpy.data.objects.new('piece', m)
        s.collection.objects.link(q)
        q.location, q.rotation_euler, q.scale = (x, y, 0), (0, 0, radians(turn)), (size,) * 3
        show.append(q)
    return s, show


def hops():
    s, show = new(), []
    o = bring(s, HOME + '/surfer-hop.blend')
    rig = next(q for q in o.values() if q.type == 'ARMATURE')
    kip = next(q for q in o.values() if q.type == 'MESH')
    play(rig, 'Surfer_Hop')
    for k, f in enumerate(HOPS):
        s.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        q = bpy.data.objects.new('hop', bpy.data.meshes.new_from_object(kip.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg))
        s.collection.objects.link(q)
        q.location.x, q.rotation_euler.z = k * 1.75, radians(-24)
        show.append(q)
    for q in o.values(): q.hide_render = True
    return s, show


def shoot(s, show, name, az, el, target, view, aspect):
    seen = corners(show)
    v = toward(az, el)
    q = (-v).to_track_quat('-Z', 'Y').to_matrix()
    right, up = q @ V((1, 0, 0)), q @ V((0, 1, 0))
    if target is None:
        a, b = [p.dot(right) for p in seen], [p.dot(up) for p in seen]
        middle = sum(seen, V((0, 0, 0))) / len(seen)
        target = middle + right * ((min(a) + max(a)) / 2 - middle.dot(right)) + up * ((min(b) + max(b)) / 2 - middle.dot(up))
        view = max(max(a) - min(a), (max(b) - min(b)) * aspect) * 1.08
    target = V(target)
    sweep(az, max(.02, max(view, 14 if len(show) > 9 else 0) / 18))
    s.render.engine, s.cycles.device = 'CYCLES', 'CPU'
    s.cycles.samples, s.cycles.use_denoising, s.cycles.max_bounces = int(os.getenv('SPP', '48')), True, 6
    s.world = bpy.data.worlds.new('w')
    s.world.use_nodes = True
    sky = s.world.node_tree.nodes['Background']
    sky.inputs[0].default_value, sky.inputs[1].default_value = (.80, .88, 1, 1), .55
    s.view_settings.view_transform, s.view_settings.look, s.view_settings.exposure = 'AgX', 'AgX - Medium High Contrast', .32
    big = view * 1.3
    light(target, big, az - 42, 40, 38, (1, .95, .87), 1.0)
    light(target, big, az + 58, 16, 13, (.80, .90, 1), 1.4)
    light(target, big, az + 172, 46, 34, (1, 1, 1), .9)
    cam = bpy.data.objects.new('c', bpy.data.cameras.new('c'))
    s.collection.objects.link(cam)
    s.camera = cam
    cam.data.sensor_fit = 'HORIZONTAL'
    cam.data.lens, cam.data.clip_start, cam.data.clip_end = 85, .01, 2000
    cam.location = target + v * view * 85 / 36 * 1.03
    cam.rotation_euler = q.to_euler()
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = PX, int(PX / aspect), 100
    s.render.filepath = '%s/work/studio-%s%s.png' % (HOME, name, LOD.lower())
    bpy.ops.render.render(write_still=True)
    print('OUT studio', name, flush=True)


os.makedirs(HOME + '/work', exist_ok=True)
for name in WANT or list(VIEWS) + list(LOOSE) + ['hop']:
    if name in VIEWS:
        mix, move, t, *cam = VIEWS[name]
        shoot(*tower(mix, move, t), name, *cam)
    elif name == 'hop': shoot(*hops(), name, -4, 5, None, None, 3.0)
    else:
        pieces, *cam = LOOSE[name]
        shoot(*loose(pieces), name, *cam)
