"""Large pictures of each part on its own, on a plain background, from the finished files: python studio.py [name ...] [px] -> work/studio-<name>.png

SPP sets the quality. LOD=1 or 2 shows the lighter versions.
"""
import os
import sys
from math import cos, pi, radians, sin

import bpy
from mathutils import Matrix, Vector as V

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.dirname(os.path.dirname(HOME))
WANT = [a for a in sys.argv[1:] if not a.isdigit()]
PX = next((int(a) for a in sys.argv[1:] if a.isdigit()), 1600)
LOD = '_LOD' + os.environ['LOD'] if os.getenv('LOD') else ''

# name: clip, frame, azimuth, height, target (None: middle), size of the view in metres (None: all of it), width : height
VIEWS = {
    'tower': ('FreeSamples_Idle', 1, -12, 4, None, None, 1.1),
    'back': ('FreeSamples_Idle', 1, 162, 7, None, None, 1.1),
    'phony': ('FreeSamples_Idle', 40, -10, 3, (-9.2, -1, 15.0), 14.0, 1),
    'brrr': ('FreeSamples_Attack', 48, -8, 3, (-9.0, -1, 17.6), 20.0, 1),
    'ticklish': ('FreeSamples_Attack', 112, 10, 3, (-8.6, -1, 15.4), 16.0, 1),
    'wig': ('FreeSamples_Idle', 1, -14, 9, (-8.6, 0, 25.0), 14.5, 1),
    'cone': ('FreeSamples_Idle', 1, -18, 5, (-9.4, -1, 5.0), 13.0, 1),
    'cone-back': ('FreeSamples_Idle', 1, 140, 7, (-9.0, 1, 5.4), 13.5, 1),
    'penguin': ('FreeSamples_Idle', 130, 4, 3, (8.8, -1, 12.6), 13.0, 1),
    'sign': ('FreeSamples_Idle', 1, 0, 2, (.75, 0, 7.6), 12.0, 1.6),
    'sign-after': ('FreeSamples_Attack', 60, 0, 2, (.75, 0, 7.6), 12.0, 1.6),
    'bag-ready': ('FreeSamples_BagReady', 37, -26, 8, (9.3, -2, 5.0), 12.5, 1),
    'bag-throw': ('FreeSamples_BagThrow', 16, -52, 6, (9.3, -4.2, 5.4), 15.0, 1),
    'prices': ('FreeSamples_Idle', 1, 16, 3, (-16.7, -2.9, 3.2), 6.8, 1),
    'lost-tongues': ('FreeSamples_Idle', 1, 196, 3, (-16.7, -2.9, 3.2), 6.8, 1),
    'below': ('FreeSamples_Idle', 1, 4, -4, (.5, -2, 6.0), 16, 1.5),
    'knocked-out': ('FreeSamples_KnockedOut', 76, -8, 3, (-1.5, 0, 13.5), 34.0, 1.2),
    'surfer-lick': ('Surfer_Lick', 12, -86, 5, (0, -.95, 1.45), 3.7, 1),
    'surfer-stuck': ('Surfer_LickStuck', 40, -86, 5, (0, -.80, 1.45), 4.0, 1),
    'surfer-push': ('Surfer_LickStuck', 82, -78, 6, (0, -.95, 1.45), 3.7, 1),
    'surfer-face': ('Surfer_LickStuck', 8, -58, 3, (0, -.60, 1.45), 2.1, 1),
    'pieces': (None, 1, -20, 14, None, None, 1.9),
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
    p.inputs[0].default_value = (.40, .50, .60, 1)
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
    o.location = target + v * size * 2.2
    o.rotation_euler = (-v).to_track_quat('-Z', 'Y').to_euler()


def handbag(clip, frame):
    """The finished handbag with its frost: on the drawer, or beside the other loose pieces with the purse."""
    s = bpy.context.scene
    names = [n + q for n in ['HandbagBig'] + ['Purse'] * (clip is None) for q in ('', '_Rig', '_Mesh')]
    with bpy.data.libraries.load(ART + '/road-items/nanas-handbag.blend') as (there, here): here.objects = [n for n in names if n in there.objects]
    got = {o.name: o for o in here.objects}
    for o in got.values():
        s.collection.objects.link(o)
        if o.type == 'ARMATURE':
            o.animation_data_clear()
            for p in o.pose.bones: p.matrix_basis = Matrix()
    frost = bpy.data.objects['BagFrost']
    if clip is None:
        for n, x in (('SampleCone', -3.6), ('SampleIce', -3.6), ('BagFrost', 0), ('HandbagBig', 0), ('PurseIce', 3.4), ('Purse', 3.4)): bpy.data.objects[n].location = x, 0, .05
    else:
        rig = bpy.data.objects['FreeSamples']
        for t in rig.animation_data.nla_tracks: t.mute = t.name not in (clip, 'FreeSamples_Idle')
        s.frame_set(frame)
        p = rig.pose.bones['bag']
        m = p.matrix @ p.bone.matrix_local.inverted()
        for o in (frost, got['HandbagBig']): o.matrix_world = m @ Matrix.Translation(p.bone.head_local)
        return ['HandbagBig_Mesh', 'BagFrost']
    return [n for n in names if n.endswith('_Mesh')]


for name in WANT or VIEWS:
    clip, frame, az, el, target, view, aspect = VIEWS[name]
    surfer = bool(clip) and clip.startswith('Surfer')
    file = 'surfer-lick' if surfer else 'free-samples'
    bpy.ops.wm.open_mainfile(filepath='%s/%s.blend' % (HOME, file), load_ui=False)
    s = bpy.context.scene
    for c in bpy.data.collections: c.hide_viewport = c.hide_render = False
    show = ['Kip', 'SurferTongue_Mesh', 'SampleCone', 'SampleIce'] if surfer else ['SampleCone', 'SampleIce', 'BagFrost', 'PurseIce'] if clip is None else ['FreeSamples_%s%s' % (n, LOD) for n in ('Mesh', 'Ice')]
    if surfer:
        with bpy.data.libraries.load(HOME + '/free-samples.blend') as (there, here): here.objects = ['SampleCone'] + ['SampleIce'] * (clip != 'Surfer_Lick')
        for o in here.objects: s.collection.objects.link(o); o.location = 0, -1.93, 0; o.rotation_euler.z = radians(-70)
        show = show[:2] + [o.name for o in here.objects]
    if clip is None or 'Bag' in clip: show += handbag(clip, frame)
    bpy.context.view_layer.update()
    for o in bpy.data.objects:
        o.hide_viewport = False
        if o.type == 'MESH': o.hide_render = o.name not in show
    if clip:                                            # the bag's clips run on top of the idle
        for rig in [o for o in bpy.data.objects if o.type == 'ARMATURE' and o.animation_data]:
            for t in rig.animation_data.nla_tracks: t.mute = t.name not in (clip, clip.replace('Surfer', 'Tongue')) and not ('Bag' in clip and t.name == 'FreeSamples_Idle')
    s.frame_set(frame)
    seen = []
    for n in show:
        e = bpy.data.objects[n].evaluated_get(bpy.context.evaluated_depsgraph_get())
        seen += [e.matrix_world @ v.co for v in e.to_mesh().vertices]
    v = toward(az, el)
    q = (-v).to_track_quat('-Z', 'Y').to_matrix()
    right, up = q @ V((1, 0, 0)), q @ V((0, 1, 0))
    if target is None:
        a, b = [p.dot(right) for p in seen], [p.dot(up) for p in seen]
        middle = sum(seen, V((0, 0, 0))) / len(seen)
        target = middle + right * ((min(a) + max(a)) / 2 - middle.dot(right)) + up * ((min(b) + max(b)) / 2 - middle.dot(up))
        view = max(max(a) - min(a), (max(b) - min(b)) * aspect) * 1.07
    target = V(target)
    sweep(az, 0, max(.02, max(view, 24 if file == 'free-samples' and clip else 0) / 18))
    s.render.engine, s.cycles.device = 'CYCLES', 'CPU'
    s.cycles.samples, s.cycles.use_denoising, s.cycles.max_bounces = int(os.getenv('SPP', '64')), True, 6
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
    os.makedirs(HOME + '/work', exist_ok=True)
    s.render.filepath = '%s/work/studio-%s%s.png' % (HOME, name, LOD.lower())
    bpy.ops.render.render(write_still=True)
    print('OUT studio', name, flush=True)
