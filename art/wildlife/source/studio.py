"""A plain backdrop with soft light, for looking at one animal alone."""
import bpy, os, tempfile, math
from math import radians, pi, sin, cos
from mathutils import Vector as V
import numpy as np


def pose(rig, clip, frame):
    s = bpy.context.scene
    if clip in ('', '-', 'rest'):
        rig.animation_data.action = None
        for b in rig.pose.bones:
            b.location, b.rotation_quaternion, b.scale = (0, 0, 0), (1, 0, 0, 0), (1, 1, 1)
    else:
        a = bpy.data.actions[clip]
        rig.animation_data.action = a
        rig.animation_data.action_slot = a.slots[0]
    s.frame_set(int(frame))


def light(s, back='c9d6dc', floor=True, power=1., ground=0.):
    s.render.engine = 'CYCLES'
    if os.getenv("THREADS"):
        s.render.threads_mode, s.render.threads = "FIXED", int(os.environ["THREADS"])
    s.cycles.use_denoising = True
    s.cycles.denoiser = 'OPENIMAGEDENOISE'
    s.cycles.max_bounces = 4
    s.view_settings.view_transform = 'AgX'
    s.view_settings.look = 'AgX - Medium High Contrast'
    w = bpy.data.worlds.new('Studio')
    w.use_nodes = True
    rgb = [((int(back[i:i + 2], 16) / 255 + .055) / 1.055) ** 2.4 for i in (0, 2, 4)]
    w.node_tree.nodes['Background'].inputs[0].default_value = (*rgb, 1)
    w.node_tree.nodes['Background'].inputs[1].default_value = .75 * power
    s.world = w
    for name, at, size, e, col in (('key', (-3.5, -5, 6), 2.6, 620, (1, .93, .82)), ('fill', (5, -4, 2.5), 4, 170, (.80, .90, 1)), ('rim', (2.5, 5, 5), 2.5, 520, (1, .96, .9))):
        l = bpy.data.lights.new(name, 'AREA')
        l.energy, l.size, l.color = e * power, size, col
        o = bpy.data.objects.new(name, l)
        o.location = at
        o.rotation_euler = (V((0, 0, .9)) - V(at)).to_track_quat('-Z', 'Y').to_euler()
        s.collection.objects.link(o)
    if floor:
        m = bpy.data.materials.new('Backdrop')
        m.use_nodes = True
        b = m.node_tree.nodes['Principled BSDF']
        b.inputs['Base Color'].default_value = (*rgb, 1)
        b.inputs['Roughness'].default_value = .9
        v, f = [], []
        prof = [(-14, 0), (4, 0)] + [(4 + 3 * sin(a * pi / 16), 3 - 3 * cos(a * pi / 16)) for a in range(1, 9)] + [(7, 14)]
        for y, z in prof:
            v += [(-16, y, z), (16, y, z)]
        f = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(prof) - 1)]
        me = bpy.data.meshes.new('Backdrop')
        me.from_pydata(v, [], f)
        me.materials.append(m)
        me.polygons.foreach_set('use_smooth', [True] * len(f))
        o = bpy.data.objects.new('Backdrop', me)
        o.location.z = ground
        s.collection.objects.link(o)


def bounds(s):
    dg = bpy.context.evaluated_depsgraph_get()
    pts = []
    for o in s.objects:
        if o.type == 'MESH' and '_LOD' in o.name and not o.hide_render and not any(c.hide_render for c in o.users_collection):
            e = o.evaluated_get(dg)
            m = e.to_mesh()
            a = np.empty(len(m.vertices) * 3, np.float32)
            m.vertices.foreach_get('co', a)
            pts.append(a.reshape(-1, 3) @ np.array(o.matrix_world.to_3x3()).T + np.array(o.matrix_world.translation))
            e.to_mesh_clear()
    p = np.concatenate(pts)
    return V(p.min(0)), V(p.max(0))


VIEWS = dict(front=(0, 6), q=(-35, 12), q2=(35, 12), side=(-90, 6), side2=(90, 6), back=(180, 12), bq=(145, 18), top=(-20, 60), low=(-25, -4))


def camera(s, view, lens=60, target=None, wide=None, aspect=1.):
    cam = s.camera
    if not cam:
        cam = s.camera = bpy.data.objects.new('Eye', bpy.data.cameras.new('Eye'))
        s.collection.objects.link(cam)
    cam.data.lens = lens
    cam.data.clip_end = 500
    a, up = VIEWS[view] if isinstance(view, str) else view
    lo, hi = bounds(s)
    mid = V(target) if target else (lo + hi) / 2
    wall = bpy.data.objects.get('Backdrop')
    if wall:  # always behind the subject, and out of the way from below
        wall.rotation_euler.z, wall.hide_render = radians(a), up < 0
    a, up = radians(a - 90), radians(up)
    d = V((cos(a) * cos(up), sin(a) * cos(up), sin(up)))
    # Far enough that the whole box fits
    side = V((-sin(a), cos(a), 0))
    top = side.cross(d) * -1
    if wide is None:
        half_w = max(abs((V((x, y, z)) - mid).dot(side)) for x in (lo.x, hi.x) for y in (lo.y, hi.y) for z in (lo.z, hi.z))
        half_h = max(abs((V((x, y, z)) - mid).dot(top)) for x in (lo.x, hi.x) for y in (lo.y, hi.y) for z in (lo.z, hi.z))
        wide = 2 * max(half_w, half_h * aspect) * 1.06
        near = max((V((x, y, z)) - mid).dot(d) for x in (lo.x, hi.x) for y in (lo.y, hi.y) for z in (lo.z, hi.z)) * .6
    else:
        near = 0
    dist = wide / 2 / (18 / lens) + near
    cam.location = mid + d * dist
    cam.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()


def render(s, path, w, h, samples):
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = w, h, 100
    s.cycles.samples = samples
    s.render.image_settings.file_format = 'PNG'
    s.render.image_settings.compression = 15
    s.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


def sheet(s, rig, shots, out, size=480, samples=12, lod=0, ground=0.):
    from PIL import Image
    light(s, ground=ground)
    for i in range(4):
        c = bpy.data.collections['LOD%d' % i]
        c.hide_render = c.hide_viewport = i != lod
    shots = [x.split(',') for x in shots.split(';')]
    tiles = []
    for i, q in enumerate(shots):
        pose(rig, q[1], q[2] if len(q) > 2 else 0)
        kw = {}
        if len(q) > 6:
            kw = dict(target=(float(q[3]), float(q[4]), float(q[5])), wide=float(q[6]))
        view = q[0] if q[0] in VIEWS else tuple(float(x) for x in q[0].split('/'))
        camera(s, view, **kw)
        p = os.path.join(tempfile.gettempdir(), 'shot_%d_%d.png' % (os.getpid(), i))
        render(s, p, size, size, samples)
        tiles.append(Image.open(p).convert('RGB'))
    cols = min(len(tiles), 3 if len(tiles) != 4 else 2)
    im = Image.new('RGB', (cols * size, -(-len(tiles) // cols) * size))
    for i, t in enumerate(tiles):
        im.paste(t, (i % cols * size, i // cols * size))
    im.save(out, quality=90)
