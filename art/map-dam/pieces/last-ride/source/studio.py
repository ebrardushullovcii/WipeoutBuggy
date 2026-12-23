"""A plain studio: a floor that runs up into the wall, one warm key light, a cool fill and a rim."""
from kit import *


def light(mid, size, samples=64, floor=None, colour=(.40, .50, .60)):
    s = bpy.context.scene; k = size / 6; n = 24; R = 14. * k; z0 = -size if floor is None else floor
    prof = [(-60 * k, 0)] + [(R + 8 * k * sin(t), 8 * k - 8 * k * cos(t)) for t in [pi / 2 * i / n for i in range(n + 1)]] + [(R + 8 * k, 90 * k)]
    g = bpy.data.meshes.new('floor'); g.from_pydata([(x * k, y, z) for y, z in prof for x in (-120, 120)], [], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(prof) - 1)]); g.polygons.foreach_set('use_smooth', [True] * len(g.polygons)); o = bpy.data.objects.new('floor', g); s.collection.objects.link(o); o.location = (mid.x, mid.y, z0)
    m = bpy.data.materials.new('floor'); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; p.inputs[0].default_value = (*colour, 1); p.inputs['Roughness'].default_value = .95; g.materials.append(m)
    s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = samples; s.cycles.use_denoising = True; s.cycles.max_bounces = 5
    s.world = bpy.data.worlds.new('w'); s.world.use_nodes = True; w = s.world.node_tree.nodes['Background']; w.inputs[0].default_value = (.80, .88, 1, 1); w.inputs[1].default_value = .55
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = .25
    rig = bpy.data.objects.new('lights', None); s.collection.objects.link(rig); rig.location = mid
    for az, el, energy, col, wide in ((-42, 40, 44, (1, .95, .87), 1.), (58, 16, 15, (.8, .9, 1), 1.4), (172, 46, 36, (1, 1, 1), .9)):
        v = away(az, el); l = bpy.data.lights.new('L', 'AREA'); l.shape = 'DISK'; l.size = size * wide; l.energy = energy * size * size; l.color = col; q = bpy.data.objects.new('L', l); s.collection.objects.link(q); q.parent = rig; q.location = v * size * 2.2; q.rotation_euler = (-v).to_track_quat('-Z', 'Y').to_euler()
    os.makedirs(HOME + '/work', exist_ok=True); return rig, o


def away(az, el): a, e = radians(az), radians(el); return V((sin(a) * cos(e), -cos(a) * cos(e), sin(e)))


def aim(target, az, el, view, lens=85, turn=True):
    """view: how many metres fit into the width of the picture. The room and its lights turn with the camera."""
    s = bpy.context.scene; c = bpy.data.objects.get('studio') or bpy.data.objects.new('studio', bpy.data.cameras.new('studio')); c.name in s.collection.objects or s.collection.objects.link(c); s.camera = c; c.data.lens = lens; c.data.clip_end = 4000; v = away(az, el); c.location = target + v * view * lens / 36 * 1.03; c.rotation_euler = (-v).to_track_quat('-Z', 'Y').to_euler()
    for n in ('lights', 'floor'):
        if turn and n in bpy.data.objects: bpy.data.objects[n].rotation_euler.z = radians(az)
