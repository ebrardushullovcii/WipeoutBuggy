"""Large pictures of each part on its own, on a plain background, from the finished files: python studio.py [name ...] [px] -> work/studio-<name>.png

SPP sets the quality. LOD=1 or 2 shows the lighter versions."""
import os
import sys
from math import cos, pi, radians, sin

import bpy
from mathutils import Vector as V

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from finished import HERE, HOME, nightcap, tower  # noqa: E402

WANT = [a for a in sys.argv[1:] if not a.isdigit()]
PX = next((int(a) for a in sys.argv[1:] if a.isdigit()), 1600)
LOD = '_LOD' + os.environ['LOD'] if os.getenv('LOD') else ''
CLAW = ('HC_Claw_L', 'HC_Finger_L', 'P1_Knocker', 'P1_Ring', 'HC_Forearm_L')

# name: tiers (Property ladder, Always moving), moment, azimuth, height, target (None: middle), width of the view in metres (None: all of it), width : height, more settings
VIEWS = {
    'tower': (0, 0, 'idle:0', -26, 5, None, None, 1.0, {}),
    'back': (0, 0, 'idle:0', 152, 10, None, None, 1.0, {}),
    'home': (0, 0, 'home:1', -26, 7, None, None, 1.1, {'extra': ['HC_Post']}),
    'face': (0, 0, 'idle:0', -14, 2, (.2, -3, 8.1), 9.6, 1.0, {}),
    'eyes': (0, 0, 'idle:1.4', -8, 2, (0, -3, 10.2), 7.2, 1.3, {}),
    'clipboard': (0, 0, 'idle:0', -24, 4, (-4.2, -4.2, 9.0), 5.4, 1.0, {}),
    'breath': (0, 0, 'idle:3.3', -20, 4, (0, -1.5, 9.0), 13.0, 1.1, {}),
    'hut': (0, 0, 'idle:0', 62, 9, (0, 1.3, 11.6), 10.5, 1.0, {}),
    'knocker': (1, 0, 'idle:0', 16, 4, (4.7, -5, 10.4), 6.6, 1.0, {}),
    'coals': (2, 0, 'idle:0', 56, 16, (2.8, 2.0, 12.0), 9.0, 1.0, {}),
    'villa': (3, 0, 'idle:0', -30, 12, None, None, 1.0, {}),
    'pool': (3, 0, 'idle:0', -30, 30, (0, 1.6, 14.6), 12.0, 1.4, {}),
    'granny': (4, 0, 'idle:0', 66, 5, (5.6, 1.2, 11.9), 6.0, 1.0, {}),
    'grandpa': (4, 0, 'idle:0', -66, 5, (-5.6, 1.2, 11.9), 6.0, 1.0, {}),
    'extension': (5, 0, 'idle:0', -38, 14, (-.5, 1.4, 15.6), 17.5, 1.1, {}),
    'hotel': (6, 0, 'idle:0', -24, 7, None, None, .8, {}),
    'hotel-door': (6, 0, 'check_in:1', -8, 6, (0, -2.6, 7.6), 10.5, 1.2, {}),
    'chute': (6, 0, 'idle:0', -58, 8, (-3.8, 1.0, 20.0), 11.5, 1.0, {}),
    'shoes': (0, 1, 'walk:.3', -34, 5, (0, 0, 2.2), 13.0, 1.6, {}),
    'map': (0, 2, 'idle:0', -52, 8, (-3.4, 1.0, 9.6), 11.5, 1.0, {}),
    'van': (0, 3, 'drive:.3', -36, 10, None, None, 1.2, {}),
    'van-back': (0, 3, 'drive:.3', 148, 12, None, None, 1.2, {}),
    'keys': (0, 4, 'idle:0', 20, 3, (4.9, -4.8, 5.2), 6.0, .9, {}),
    'flatmates': (0, 5, 'drive:.6', -52, 16, (-.8, .6, 9.4), 12.5, 1.2, {}),
    'parcel': (0, 6, 'idle:0', -30, 6, None, None, .8, {}),
    'taped': (0, 6, 'ship:.55', -16, 3, (0, -2.5, 8.6), 11.0, 1.1, {}),
    'drill': (0, 6, 'ship:.62', -24, -6, (0, 1.0, 4.4), 12.5, 1.3, {}),
    'burst': (0, 6, 'ship:2.32', -28, 5, None, None, .8, {'extra': ['M6_Mound']}),
    'walk': (2, 2, 'walk:.3', -34, 6, None, None, 1.0, {}),
    'run': (2, 2, 'run:.15', -62, 5, None, None, 1.0, {}),
    'follow': (2, 2, 'follow:.5', -26, 5, None, None, 1.0, {}),
    'slam': (2, 2, 'slam:.44', -36, 7, None, None, 1.0, {}),
    'sit': (4, 2, 'sit:.74', -30, 6, None, None, 1.0, {}),
    'knocked-out': (2, 2, 'knocked_out:1.2', -28, 7, None, None, 1.0, {}),
    'sleep': (0, 0, 'home:1', -22, 6, (0, -1.6, 7.0), 13.5, 1.2, {'cap': True}),
    'sleep-hotel': (6, 0, 'home:1', -22, 6, (0, -1.6, 7.0), 13.5, 1.2, {'cap': True}),
    'post': (0, 0, None, -24, 7, None, None, 1.0, {'only': ['HC_Post']}),
    'pot-broken': (0, 0, None, -24, 22, None, None, 1.4, {'only': ['P4_Pot_Broken']}),
    'mound': (0, 0, None, -24, 20, None, None, 1.7, {'only': ['M6_Mound']}),
    'mates': (0, 0, None, -4, 6, None, None, 2.0, {'mates': True}),
}
# the rows of pictures: one scale each, so that sizes can be compared
for k in range(7):
    VIEWS['P%d' % k] = (k, 0, 'idle:0', -30, 7, (-.6, 0, 12.4), 27.5, .98, {})
    VIEWS['M%d' % k] = (0, k, 'idle:0', -30, 7, (-1.2, 0, 9.9), 23.0, .98, {})
MOMENTS = [(2, 2, 'home:1'), (2, 2, 'rise:.45'), (2, 2, 'idle:1.4'), (2, 2, 'walk:.3'), (2, 2, 'run:.15'), (2, 2, 'follow:.5'), (2, 2, 'slam:.27'), (2, 2, 'slam:.44'), (3, 2, 'sit:.5'), (3, 2, 'sit:.74'), (2, 2, 'knocked_out:.5'), (2, 2, 'knocked_out:1.2'),
           (2, 5, 'drive:.3'), (2, 5, 'slam:.44'), (2, 6, 'ship:.6'), (2, 6, 'ship:1.05'), (2, 6, 'ship:2.32'), (6, 2, 'check_in:1')]
for k, (a, b, pose) in enumerate(MOMENTS): VIEWS['move%02d' % k] = (a, b, pose, -34, 6, (-.4, 0, 10.6 if a < 6 else 11.6), 25.0, 1.0, {})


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
    p.inputs[0].default_value = (.40, .50, .60, 1)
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


def flatmates(s):
    with bpy.data.libraries.load(HOME + '/flatmates.blend') as (there, here): here.objects = ['Flatmate'] + ['Flatmate_%s_LOD0' % k for k in ('Teapot', 'Boot', 'Bucket')]
    rig, *bodies = here.objects
    for o in here.objects: s.collection.objects.link(o)
    out = []
    for k, (o, clip, f) in enumerate(zip(bodies, ('Walk', 'Pinch', 'Walk'), (4, 5, 11))):
        for t in rig.animation_data.nla_tracks: t.mute = t.name != 'Flatmate_' + clip
        s.frame_set(f)
        o.hide_viewport = False
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        q = bpy.data.objects.new('mate', bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg))
        s.collection.objects.link(q)
        q.location, q.rotation_euler = ((k - 1) * 2.3, .5 * (k != 1), 0), (0, 0, radians((-16, 0, 20)[k]))
        out.append(q)
    for o in bodies: o.hide_render = True
    return out


for name in WANT or [n for n in VIEWS if not n.startswith(('move', 'P', 'M'))]:
    prop, move, pose, az, el, target, view, aspect, more = VIEWS[name]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    if more.get('mates'): show = flatmates(s)
    else:
        P, parts = tower(s, prop, move, pose, LOD, more.get('only'), more.get('extra', ()))
        if 'HC_Post' in more.get('extra', ()): P['HC_Post'].location = (-6.4, -2.2, 0)
        show = list(parts.values()) + ([nightcap(s, P)] if more.get('cap') else [])
    s.frame_set(1)
    bpy.context.view_layer.update()
    seen = []
    dg = bpy.context.evaluated_depsgraph_get()
    for o in show:
        e = o.evaluated_get(dg)
        if abs(e.matrix_world.determinant()) > 1e-6: seen += [e.matrix_world @ v.co for v in list(e.data.vertices)[::3]]
    v = toward(az, el)
    q = (-v).to_track_quat('-Z', 'Y').to_matrix()
    right, up = q @ V((1, 0, 0)), q @ V((0, 1, 0))
    if target is None:
        a, b = [p.dot(right) for p in seen], [p.dot(up) for p in seen]
        middle = sum(seen, V((0, 0, 0))) / len(seen)
        target = middle + right * ((min(a) + max(a)) / 2 - middle.dot(right)) + up * ((min(b) + max(b)) / 2 - middle.dot(up))
        view = max(max(a) - min(a), (max(b) - min(b)) * aspect) * 1.07
    target = V(target)
    size = max(view, 16 if not (more.get('only') or more.get('mates')) else 0)
    sweep(az, max(.02, size / 18))
    s.render.engine, s.cycles.device = 'CYCLES', 'CPU'
    s.cycles.samples, s.cycles.use_denoising, s.cycles.max_bounces = int(os.getenv('SPP', '64')), True, 5
    s.world = bpy.data.worlds.new('w')
    s.world.use_nodes = True
    sky = s.world.node_tree.nodes['Background']
    sky.inputs[0].default_value, sky.inputs[1].default_value = (.80, .88, 1, 1), .55
    s.view_settings.view_transform, s.view_settings.look, s.view_settings.exposure = 'AgX', 'AgX - Medium High Contrast', .32 if size >= 16 else -.35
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
    os.makedirs(HERE + '/work', exist_ok=True)
    s.render.filepath = '%s/work/studio-%s%s.png' % (HERE, name, LOD.lower())
    bpy.ops.render.render(write_still=True)
    print('OUT studio', name, flush=True)
