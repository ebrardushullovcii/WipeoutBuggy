"""Large pictures of each part on its own, on a plain background, from the finished files: python studio.py [name ...] [px] -> work/studio-<name>.png

SPP sets the quality. LOD=1 or 2 shows the lighter versions.
"""
import os
import sys
from math import cos, pi, radians, sin

import bpy
from mathutils import Matrix, Vector as V

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WANT = [a for a in sys.argv[1:] if not a.isdigit()]
PX = next((int(a) for a in sys.argv[1:] if a.isdigit()), 1600)
LOD = '_LOD' + os.environ['LOD'] if os.getenv('LOD') else ''

# name: clip, frame, azimuth, height, target (None: middle), size of the view in metres (None: all of it), width : height
VIEWS = {
    'tower': ('BadHairDay_Idle', 1, -12, 4, (.3, 0, 14.3), 42.0, 1.32),
    'back': ('BadHairDay_Idle', 1, 166, 8, (.3, 0, 14.3), 42.0, 1.32),
    'boom': ('BadHairDay_Attack', 47, -6, 3, (1.6, 0, 15.0), 49.0, 1.4),
    'livewire': ('BadHairDay_Idle', 1, -10, 3, (9.6, 0, 16.6), 20.5, 1),
    'face': ('BadHairDay_Idle', 26, -8, 2, (9.0, -2, 15.0), 10.5, 1.1),
    'hair': ('BadHairDay_Attack', 62, 2, 6, (9, 0, 21.8), 25.0, 1.2),
    'gusto': ('BadHairDay_Idle', 1, -8, 2, (-9.2, 0, 14.2), 17.5, 1),
    'gusto-front': ('BadHairDay_Attack', 78, 6, 2, (-8.6, -2, 15.4), 14.5, 1),
    'chair': ('BadHairDay_Idle', 1, -16, 8, (9.3, 0, 5.8), 14.5, 1),
    'sign': ('BadHairDay_Idle', 1, -5, 3, (0, 2, 5.4), 12.5, 1.1),
    'sign-back': ('BadHairDay_Idle', 1, 178, 4, (0, 3, 6.6), 12.5, 1.3),
    'ground': ('BadHairDay_Idle', 1, -16, 8, (-11.0, 0, 4.3), 12.5, 1.1),
    'knocked-out': ('BadHairDay_KnockedOut', 61, -6, 3, (.3, 0, 12.2), 38.0, 1.35),
    'surfer': ('Surfer_Cling', 1, -22, 3, None, None, 1),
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
    o.location = target + v * size * 2.2
    o.rotation_euler = (-v).to_track_quat('-Z', 'Y').to_euler()


for name in WANT or VIEWS:
    clip, frame, az, el, target, view, aspect = VIEWS[name]
    file = 'surfer-charged' if clip.startswith('Surfer') else 'bad-hair-day'
    bpy.ops.wm.open_mainfile(filepath='%s/%s.blend' % (HOME, file), load_ui=False)
    s = bpy.context.scene
    for c in bpy.data.collections: c.hide_viewport = c.hide_render = False
    show = ['Kip', 'SurferFrizz_kip'] if file == 'surfer-charged' else ['BadHairDay_Mesh' + LOD, 'BadHairDay_Wind' + LOD, 'BadHairDay_Bolts' + LOD]
    for o in bpy.data.objects:
        o.hide_viewport = False
        if o.type == 'MESH': o.hide_render = o.name not in show
    rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
    for t in rig.animation_data.nla_tracks: t.mute = t.name != clip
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
    sweep(az, 0, max(view, 34 if file == 'bad-hair-day' else 0) / 18)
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
