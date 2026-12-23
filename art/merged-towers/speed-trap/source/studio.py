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
    'tower': ('SpeedTrap_Idle', 1, -16, 4, None, None, 1.3),
    'back': ('SpeedTrap_Idle', 1, 163, 7, None, None, 1.3),
    'glare': ('SpeedTrap_Idle', 1, -22, 3, (-9.4, 0, 16.4), 11.5, 1),
    'glare-back': ('SpeedTrap_Idle', 1, 205, 8, (-9.8, 0, 15.6), 12.5, 1),
    'whistler': ('SpeedTrap_Idle', 1, 12, 2, (4.6, 0, 13.6), 13.6, 1),
    'face': ('SpeedTrap_Idle', 1, 16, -4, (4.6, -1, 15.4), 7.0, 1),
    'photo': ('SpeedTrap_Attack', 43, -20, 0, (-8.2, -1, 14.6), 9.5, 1),
    'wall': ('SpeedTrap_Attack', 70, -12, 2, (-2.5, 1.5, 10.4), 7.4, 1),
    'writing': ('SpeedTrap_Attack', 76, -14, 6, (4.2, -1, 13.4), 11.5, 1),
    'ticket': ('SpeedTrap_Attack', 116, 8, 2, (5.6, -1, 13.6), 11.5, 1),
    'signs': ('SpeedTrap_Idle', 1, -8, 3, (.4, -3, 6.4), 17.0, 1.7),
    'ground': ('SpeedTrap_Idle', 1, -26, 9, (-9, 0, 2.5), 10.0, 1.2),
    'legs': ('SpeedTrap_Idle', 1, 30, 7, (9.5, 0, 3.6), 11.5, 1.2),
    'knocked-out': ('SpeedTrap_KnockedOut', 49, -10, 4, (-1, 0, 13), 23.0, 1.5),
    'surfer': ('Surfer_Guilty', 48, -24, 3, None, None, 1),
    'surfer-back': ('Surfer_Guilty', 10, 150, 8, None, None, 1),
    'surfer-caught': ('Surfer_Caught', 8, -18, 2, None, None, 1),
    'surfer-ticket': (None, 1, -12, 4, None, None, .8),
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


for name in WANT or VIEWS:
    clip, frame, az, el, target, view, aspect = VIEWS[name]
    file = 'surfer-guilty' if clip and clip.startswith('Surfer') else 'speed-trap'
    bpy.ops.wm.open_mainfile(filepath='%s/%s.blend' % (HOME, file), load_ui=False)
    s = bpy.context.scene
    for c in bpy.data.collections: c.hide_viewport = c.hide_render = False
    show = ['Kip'] if file == 'surfer-guilty' else ['SurferTicket'] if clip is None else ['SpeedTrap_Mesh' + LOD, 'SpeedTrap_Flash' + LOD]
    for o in bpy.data.objects:
        o.hide_viewport = False
        if o.type == 'MESH': o.hide_render = o.name not in show
    if clip:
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
    sweep(az, min(0, min(p.z for p in seen)) - .002 * view if clip else min(p.z for p in seen) - .01, max(.02, max(view, 24 if file == 'speed-trap' and clip else 0) / 18))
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
