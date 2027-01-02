"""The table on which the icons of Road Trip's own weapons are set up: models the game already has, toon eyes, and the light of every other icon.

Needs Blender's Python (bpy 5.3). icons.py and merges.py use it."""
import bpy, math, pathlib, sys
from mathutils import Matrix, Vector as V, Euler

ART = pathlib.Path(__file__).resolve().parents[2]
RAW = ART / 'trip-arms/work'
FILES = {'burps': 'small-surprises/plughole-burps/plughole-burps', 'norbert': 'signpost-tower/signpost-tower', 'goose': 'small-surprises/new-maps/goose-control/goose-control', 'mice': 'small-surprises/new-maps/crater-mice/crater-mice',
         'corn': 'small-surprises/new-maps/hot-buttered/hot-buttered', 'bank': 'bank-tower/bank-tower'}
rad = math.radians


def begin():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.render.fps = 30
    s.cycles.device = 'CPU'; s.cycles.use_denoising = True; s.cycles.max_bounces = 5
    s.render.film_transparent = True; s.render.image_settings.color_mode = 'RGBA'
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = -.12
    s.world = bpy.data.worlds.new('World'); s.world.use_nodes = True
    q = s.world.node_tree.nodes.get('Background') or s.world.node_tree.nodes.new('ShaderNodeBackground'); q.inputs[0].default_value = (.72, .85, 1, 1); q.inputs[1].default_value = .75
    for turn, power, colour, soft in (((46, 0, -34), 4., (1, .94, .84), .25), ((58, 0, 55), 1.3, (.75, .88, 1), .6), ((-62, 0, 20), 3.2, (.8, .95, 1), .3)):
        l = bpy.data.lights.new('L', 'SUN'); l.energy = power; l.color = colour; l.angle = soft
        o = bpy.data.objects.new('L', l); s.collection.objects.link(o); o.rotation_euler = [rad(x) for x in turn]
    c = bpy.data.cameras.new('icon'); o = bpy.data.objects.new('icon', c); s.collection.objects.link(o); s.camera = o; c.lens = 85; c.clip_end = 3000


_open = {}


def model(file, name, at=(0, 0, 0), turn=(0, 0, 0), size=1., clip=None, frame=0., only=None):
    """One model as a plain mesh, in metres, with its middle on the ground at 0. Clip and frame pose whatever has bones."""
    path = str(ART / (FILES.get(file, file) + '.blend'))
    if path not in _open:
        with bpy.data.libraries.load(path) as (have, want): want.objects = [n for n in have.objects if not n.startswith('Key') and '_Col' not in n]; want.actions = have.actions
        _open[path] = {o.name: o for o in want.objects}
        for o in want.objects:
            if o.type in ('MESH', 'ARMATURE', 'EMPTY'): bpy.context.scene.collection.objects.link(o); o.hide_render = True
            else: _open[path].pop(o.name)
    O = _open[path]
    root = O.get(name) or next(o for n, o in O.items() if n.split('.')[0] == name)
    def under(o):
        yield o
        for c in o.children: yield from under(c)
    mine = [o for o in under(root) if o.type == 'MESH' and not any(x in o.name for x in ('LOD1', 'LOD2', 'LOD3')) and (not only or only(o.name))]
    arm = next((o for o in under(root) if o.type == 'ARMATURE'), None) or next((m.find_armature() for m in mine if m.find_armature()), None)
    if arm and clip:
        a = bpy.data.actions[clip]; arm.animation_data_create()
        for t in arm.animation_data.nla_tracks: t.mute = True
        arm.animation_data.action = a
        if a.slots: arm.animation_data.action_slot = a.slots[0]
    elif arm and arm.animation_data and not clip: arm.animation_data.action = None
    bpy.context.scene.frame_set(int(frame)); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    M = Matrix.LocRotScale(V(at), Euler([rad(x) for x in turn]), V((size,) * 3)); out = []
    parts = []
    for o in mine:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.transform(o.matrix_world); parts.append(me)
    P = [v.co for me in parts for v in me.vertices]
    mid = V(((min(p.x for p in P) + max(p.x for p in P)) / 2, (min(p.y for p in P) + max(p.y for p in P)) / 2, min(p.z for p in P)))
    for me in parts:
        me.transform(Matrix.Translation(-mid)); n = bpy.data.objects.new(name + ' icon', me); bpy.context.scene.collection.objects.link(n); n.matrix_world = M; out.append(n)
    return out


_paint = {}


def paint(colour, rough=.35):
    k = (colour, rough)
    if k not in _paint:
        m = _paint[k] = bpy.data.materials.new(colour); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
        b.inputs['Base Color'].default_value = (*[(int(colour[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)], 1); b.inputs['Roughness'].default_value = rough
    return _paint[k]


def ball(at, r, colour, rough=.35, turn=(0, 0, 0)):
    """r: one radius or three."""
    bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=24, location=at, rotation=[rad(x) for x in turn]); o = bpy.context.object
    o.scale = r if isinstance(r, (tuple, list)) else (r,) * 3; o.data.materials.append(paint(colour, rough)); bpy.ops.object.shade_smooth(); return [o]


def tube(points, r, colour, rough=.35, smooth=True):
    c = bpy.data.curves.new('tube', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = 6; c.use_fill_caps = True
    s = c.splines.new('NURBS' if smooth else 'POLY'); s.points.add(len(points) - 1)
    for p, q in zip(s.points, points): p.co = (*q, 1)
    if smooth: s.use_endpoint_u = True; s.order_u = 4; s.resolution_u = 12
    o = bpy.data.objects.new('tube', c); o.data.materials.append(paint(colour, rough)); bpy.context.scene.collection.objects.link(o); return [o]


def eyes(at, r, facing=(0, -1, 0), gap=1.02, look=(0, 0), brow=18, iris='22a7a0', brows='14202e', up=(0, 0, 1)):
    """Two big toon eyes on a face. Facing is where they look from, look moves the pupils (right, up), brow is how cross they are in degrees."""
    f = V(facing).normalized(); side = V(up).cross(f).normalized(); u = f.cross(side); out = []; B = Matrix((side, u, f)).transposed()
    R = B.to_euler(); D = [math.degrees(x) for x in R]
    for s in (-1, 1):
        c = V(at) + side * s * r * gap
        out += ball(c, (r * 1.08, r * 1.2, r * .55), 'fffdf6', .12, D)
        q = c + f * r * .36 + side * (look[0] * r * .4 - s * r * .1) + u * look[1] * r * .4
        out += ball(q, (r * .66, r * .72, r * .30), '0f2c3a', .2, D)
        out += ball(q + f * r * .06, (r * .55, r * .61, r * .285), iris, .2, D)
        out += ball(q + f * r * .12, (r * .31, r * .35, r * .25), '0a141c', .1, D)
        out += ball(q + f * r * .33 + side * r * -.2 + u * r * .24, (r * .13, r * .14, r * .06), 'ffffff', .1, D)
        if brow is not None:
            t = math.tan(rad(brow)) * s; b0 = c + u * r * 1.42 + f * r * .36
            out += tube([b0 - side * r * .95 - u * t * r * .95, b0 + u * r * .16, b0 + side * r * .95 + u * t * r * .95], r * .24, brows, .5)
    return out


def handset(at, size=1., turn=(0, 0, 0), colour='dc3b35'):
    M = Matrix.LocRotScale(V(at), Euler([rad(x) for x in turn]), V((size,) * 3)); w = lambda p: M @ V(p)
    out = tube([w((-.5, 0, 0)), w((-.45, 0, .28)), w((0, 0, .38)), w((.45, 0, .28)), w((.5, 0, 0))], .12 * size, colour)
    for s in (-1, 1): out += ball(w((s * .5, 0, -.04)), (.2 * size, .2 * size, .15 * size), colour, .35, turn); out += ball(w((s * .5, 0, -.14)), (.15 * size, .15 * size, .08 * size), '2a3a48', .6, turn)
    return out


def coil(a, b, loops, wide, r, colour, sag=0.):
    """A telephone cord from a to b."""
    a, b = V(a), V(b); d = (b - a).normalized(); s = d.cross(V((0, 0, 1))).normalized(); u = s.cross(d); n = loops * 8; P = []
    for i in range(n + 1):
        t = i / n; w = wide * min(1, t * 8, (1 - t) * 8); P.append(a.lerp(b, t) - V((0, 0, sag * 4 * t * (1 - t))) + s * math.cos(t * loops * math.tau) * w + u * math.sin(t * loops * math.tau) * w)
    return tube(P, r, colour)


def snap(name, obs, az, el, px=768, spp=32, pad=1.1):
    s = bpy.context.scene; s.render.resolution_x = s.render.resolution_y = px; s.cycles.samples = spp
    v = V((math.sin(rad(az)) * math.cos(rad(el)), -math.cos(rad(az)) * math.cos(rad(el)), math.sin(rad(el)))); cam = s.camera; cam.rotation_euler = (-v).to_track_quat('-Z', 'Y').to_euler(); R = cam.rotation_euler.to_matrix().transposed()
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); L = []
    for o in obs:
        e = o.evaluated_get(dg); me = e.to_mesh(); L += [R @ (o.matrix_world @ me.vertices[i].co) for i in range(0, len(me.vertices), 3 if len(me.vertices) > 300 else 1)]; e.to_mesh_clear()
    mid = V([(min(p[k] for p in L) + max(p[k] for p in L)) / 2 for k in range(3)]); h = max(max(p[k] for p in L) - min(p[k] for p in L) for k in (0, 1))
    cam.location = R.transposed() @ mid + v * (h / 2 / (18 / 85) * pad + max(p.z for p in L) - mid.z)
    RAW.mkdir(exist_ok=True); s.render.filepath = str(RAW / (name + '.png')); bpy.ops.render.render(write_still=True)
    for o in obs: bpy.data.objects.remove(o)
