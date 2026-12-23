"""Redwater under water, for the pictures: the finished map, the flood at any height, the buggy and the tank. Changes no map file.

  python scene.py <view> [percent] [samples]          writes work/<view>.png
"""
import bpy, os, sys, numpy as np
from math import *
from mathutils import Matrix, Vector as V

HERE = os.path.dirname(os.path.abspath(__file__)); MAP = os.path.abspath(HERE + '/../../..'); ART = os.path.dirname(MAP); WORK = os.path.abspath(HERE + '/../work')
sys.path.insert(0, HERE); os.makedirs(WORK, exist_ok=True)
FULL = 4.7                                       # the flood, in metres
X0, Y0, NX, NY = -352, -268, 705, 561


def open_map(tank=True):
    bpy.ops.wm.open_mainfile(filepath=MAP + '/redwater-look.blend'); s = bpy.context.scene
    if tank:
        with bpy.data.libraries.load(ART + '/map-coast/map-coast.blend', link=True) as (a, b): b.collections = [n for n in a.collections if n.startswith('12')]; b.objects = ['Tank']
        t = bpy.data.objects.new('tank', None); s.collection.objects.link(t); t.instance_type = 'COLLECTION'; t.instance_collection = b.collections[0]; t.location = s.objects['Tank'].location - b.objects[0].location
        for o in next(c for c in s.collection.children if c.name.startswith('12')).objects[:]: o.hide_render = True
    with bpy.data.libraries.load(ART + '/hero-buggy/buggy.blend') as (a, b): b.collections = ['HERO BUGGY']
    return s


def heights():
    me = bpy.data.objects['Redwater • ground'].data; a = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', a); a = a.reshape(-1, 3); Z = np.zeros((NY, NX))
    Z[np.round(a[:, 1] - Y0).astype(int), np.round(a[:, 0] - X0).astype(int)] = a[:, 2]; return Z


def ground(Z, x, y):
    u, v = min(max(x - X0, 0), NX - 1.01), min(max(y - Y0, 0), NY - 1.01); i, j = int(u), int(v); a, b = u - i, v - j
    return float((1 - a) * ((1 - b) * Z[j, i] + b * Z[j + 1, i]) + a * ((1 - b) * Z[j, i + 1] + b * Z[j + 1, i + 1]))


def water_material():
    """Stands in for the game's own water: turquoise and clear in the shallows, blue where it's deep, foam along the shore. Depth is in 'depth'."""
    m = bpy.data.materials.new('Flood for pictures'); m.use_nodes = True; t = m.node_tree; N, L = t.nodes, t.links; b = N['Principled BSDF']
    def node(k, **p):
        n = N.new(k)
        for a, v in p.items(): setattr(n, a, v)
        return n
    dep = node('ShaderNodeAttribute', attribute_name='depth').outputs['Fac']; geo = node('ShaderNodeNewGeometry').outputs['Position']
    def noise(f, d=3):
        n = node('ShaderNodeTexNoise'); L.new(geo, n.inputs['Vector']); n.inputs['Scale'].default_value = f; n.inputs['Detail'].default_value = d; return n.outputs[0]
    def math(op, a, c):
        n = node('ShaderNodeMath', operation=op)
        for i, v in enumerate((a, c)):
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: L.new(v, n.inputs[i])
        return n.outputs[0]
    def ramp(x, stops):
        n = node('ShaderNodeValToRGB'); L.new(x, n.inputs[0]); r = n.color_ramp
        while len(r.elements) < len(stops): r.elements.new(.5)
        for e, (p, c) in zip(r.elements, stops): e.position = p
        for e, (p, c) in zip(r.elements, stops): e.color = (*c, 1)
        return n.outputs[0]
    base = ramp(math('DIVIDE', dep, 9.), [(0., (.20, .74, .66)), (.14, (.03, .56, .60)), (.42, (.008, .29, .52)), (1., (.004, .13, .38))])
    wob = math('ADD', dep, math('MULTIPLY', math('SUBTRACT', noise(.55), .5), .9)); foam = ramp(math('DIVIDE', wob, 1.), [(0., (1, 1, 1)), (.16, (1, 1, 1)), (.22, (0, 0, 0)), (.4, (0, 0, 0)), (.44, (.55,) * 3), (.5, (0, 0, 0))])
    mix = node('ShaderNodeMix', data_type='RGBA'); L.new(foam, mix.inputs[0]); L.new(base, mix.inputs[6]); mix.inputs[7].default_value = (.93, .96, .95, 1); L.new(mix.outputs[2], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = .16; b.inputs['Specular IOR Level'].default_value = .22; b.inputs['IOR'].default_value = 1.33
    alpha = ramp(math('DIVIDE', dep, 4.), [(0., (.3,) * 3), (.12, (.55,) * 3), (.45, (.86,) * 3), (.8, (.96,) * 3)]); L.new(math('MAXIMUM', alpha, foam), b.inputs['Alpha'])
    bump = node('ShaderNodeBump'); bump.inputs['Strength'].default_value = .5; bump.inputs['Distance'].default_value = .35
    L.new(math('ADD', noise(.28, 4), math('MULTIPLY', noise(1.7, 2), .22)), bump.inputs['Height']); L.new(bump.outputs[0], b.inputs['Normal']); return m


def flood(Z, level=FULL, name='Flood'):
    """The water as one flat sheet, only where it covers the ground, and on to the horizon."""
    D = level - Z; q = np.stack([D[:-1, :-1], D[:-1, 1:], D[1:, 1:], D[1:, :-1]], -1).max(-1) > -.6; j, i = np.where(q)
    f = np.stack([j * NX + i, j * NX + i + 1, (j + 1) * NX + i + 1, (j + 1) * NX + i], -1); use, inv = np.unique(f, return_inverse=True)
    P = np.stack([use % NX + X0, use // NX + Y0, np.full(len(use), level)], -1).astype(float); dep = D.ravel()[use]
    k = len(P); R = 2500.; a, b, c, d = X0, X0 + NX - 1, Y0, Y0 + NY - 1
    ring = [(a, c), (b, c), (b, d), (a, d), (-R, -R), (R, -R), (R, R), (-R, R)]; P = np.vstack([P, [(x, y, level - .02) for x, y in ring]]); dep = np.r_[dep, [6.] * 8]
    F = [tuple(x) for x in inv.reshape(f.shape)] + [tuple(k + n for n in q) for q in ((4, 5, 1, 0), (5, 6, 2, 1), (6, 7, 3, 2), (7, 4, 0, 3))]
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in P], [], F); me.polygons.foreach_set('use_smooth', [True] * len(F))
    at = me.attributes.new('depth', 'FLOAT', 'POINT'); at.data.foreach_set('value', dep.astype('f')); me.materials.append(water_material())
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o


def float_up(Z, level=FULL):
    """Everything in Redwater that has waited for this moment."""
    for o in bpy.context.scene.objects:
        n = o.data.name if o.type == 'MESH' else ''
        lift = {'Fishing boat Hope': 1.15, 'Bathtub': .55, 'Rubber duck': 1.3}.get(n, .42 if n.startswith('Rowing boat') else .5 if n.startswith('Drum b') and 'hut' not in n else None)
        if lift is None or ground(Z, o.location.x, o.location.y) > level - .3: continue
        o.location.z = level - lift; r = o.rotation_euler.z; o.rotation_euler = (radians(3), radians(-2), r)


def seat(s, Z, x, y, deg, up, level=None, lens=22.2, back=6.6, high=2.9, car=True):
    """The driver's view, like in the game: the car on the ground, or on the water if that's higher."""
    t = radians(deg); h = [ground(Z, x + cos(t) * i - sin(t) * j, y + sin(t) * i + cos(t) * j) for i in (1.05, -1.05) for j in (-1, 1)]; z = sum(h) / 4; on = level is not None and level > z
    e = (x - back * cos(t), y - back * sin(t)); z0 = level if on else z
    cam = bpy.data.objects.new('eye', bpy.data.cameras.new('eye')); s.collection.objects.link(cam); cam.data.lens = lens; cam.data.clip_end = 4000; s.camera = cam
    cam.location = (*e, max(z0 + high, ground(Z, *e) + 1.5)); look = V((x + 9 * cos(t), y + 9 * sin(t), z0 + up)); cam.rotation_euler = (look - cam.location).to_track_quat('-Z', 'Y').to_euler()
    if not car: return cam, None
    c = bpy.data.objects.new('car', None); s.collection.objects.link(c); c.instance_type = 'COLLECTION'; c.instance_collection = bpy.data.collections['HERO BUGGY']; c.location = (x, y, z0 - (.12 if on else 0))
    c.rotation_euler = (Matrix.Rotation(t + pi / 2, 3, 'Z') @ (Matrix.Rotation(radians(-3), 3, 'X') if on else Matrix.Rotation(-atan((h[0] + h[1] - h[2] - h[3]) / 4.2), 3, 'X') @ Matrix.Rotation(-atan((h[1] + h[3] - h[0] - h[2]) / 4), 3, 'Y'))).to_euler(); return cam, c


def look(s, eye, at, lens=35):
    cam = bpy.data.objects.new('eye', bpy.data.cameras.new('eye')); s.collection.objects.link(cam); cam.data.lens = lens; cam.data.clip_end = 6000; s.camera = cam; cam.location = eye; cam.rotation_euler = (V(at) - V(eye)).to_track_quat('-Z', 'Y').to_euler(); return cam


def shoot(s, name, pct=50, spp=16, size=(1600, 900)):
    s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = spp; s.cycles.use_denoising = True; s.cycles.denoiser = 'OPENIMAGEDENOISE'; s.cycles.max_bounces = 5; s.cycles.diffuse_bounces = 2; s.cycles.transparent_max_bounces = 8
    s.render.resolution_x, s.render.resolution_y = size; s.render.resolution_percentage = pct; s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGB'; s.render.filepath = f'{WORK}/{name}.png'; bpy.ops.render.render(write_still=True)
