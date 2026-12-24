"""Large pictures of the hats alone on a plain background: python studio.py <view ...> -> ../work/studio-<view>.png    PX=1600 SPP=48. LOD=1 or 2 for the lighter versions."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); WANT = sys.argv[1:]
for f in ('kit', 'hats'): exec(open(HERE + '/%s.py' % f, encoding='utf8').read())
PX = int(os.getenv('PX', '1600'))
# name: hat, azimuth, height of the view, what it looks at (None: middle), size of the view in metres (None: all of it)
VIEWS = {'sun-hat': ('SunHat', -48, 24, None, None), 'sun-hat-tag': ('SunHat', -52, 16, (4.0, -5.4, .3), 9), 'ice-cream-cone': ('IceCreamCone', -36, 10, None, None), 'moon-cheese': ('MoonCheese', -76, 14, None, None), 'cowboy-hat': ('CowboyHat', -62, 20, None, None),
         'cactus': ('Cactus', -34, 14, None, None), 'cactus-hat': ('Cactus', -50, 16, (.3, -.5, 9.8), 8.5), 'shark-fin': ('SharkFin', -28, 18, None, None), 'hard-hat': ('HardHat', -66, 16, None, None), 'shower-cap': ('ShowerCap', -60, 14, None, None), 'crown': ('Crown', -90, 22, None, None),
         'from-below': (None, -60, -32, None, None), 'lods': (None, -50, 20, None, None), 'with-kelvin': ('Crown', -90, 7, None, None)}


def floor(az, size, z):
    prof = [(-400, 0)] + [(60 + 30 * sin(t), 30 - 30 * cos(t)) for t in [pi / 2 * k / 24 for k in range(25)]] + [(90, 300)]; g = bpy.data.meshes.new('floor')
    g.from_pydata([(x, y, q) for y, q in prof for x in (-500, 500)], [], [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(len(prof) - 1)]); g.polygons.foreach_set('use_smooth', [True] * len(g.polygons)); o = bpy.data.objects.new('floor', g); S.collection.objects.link(o)
    m = bpy.data.materials.new('floor'); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; p.inputs[0].default_value = (.40, .50, .60, 1); p.inputs['Roughness'].default_value = .95; g.materials.append(m); o.rotation_euler.z = radians(az + 90); o.scale = (max(.2, size / 18),) * 3; o.location.z = z


def light(target, size, az, el, energy, colour, width):
    a, e = radians(az), radians(el); v = V((cos(a) * cos(e), sin(a) * cos(e), sin(e))); l = bpy.data.lights.new('L', 'AREA'); l.shape = 'DISK'; l.size = size * width; l.energy = energy * size * size; l.color = colour; o = bpy.data.objects.new('L', l); S.collection.objects.link(o); o.location = target + v * size * 2.2; o.rotation_euler = (-v).to_track_quat('-Z', 'Y').to_euler()


for view in WANT or VIEWS:
    name, az, el, target, size = VIEWS[view]; bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; level = int(os.getenv('LOD', '0')); obs = []; w, h = PX, PX
    def put(n, x=0, y=0, l=level): o = bpy.data.objects.new(n, mesh_of(n, l)); S.collection.objects.link(o); o.location = (x, y, 0); obs.append(o); return o
    if view == 'from-below':
        for i, n in enumerate(HATS): put(n, (i % 5) * 19 * .87 + 8 * (i // 5), (i % 5) * 19 * .5 - (i // 5) * 0, ).location.z = -(i // 5) * 24
        h = PX // 2
    elif view == 'lods':
        d = V((-sin(radians(az)), cos(radians(az)), 0))
        for i, n in enumerate(HATS):
            for l in range(3): put(n, l=l).location = d * i * 18 + Z * -(l * 17)
        h = int(PX * .36)
    else: put(name)
    if view == 'with-kelvin':
        with bpy.data.libraries.load(ART + '/bosses/surfer-king/surfer-king.blend') as (a, b): b.objects = ['KK_S0_Crown']
        k = b.objects[0]; k.parent = None; k.modifiers.clear(); S.collection.objects.link(k); k.matrix_world = Matrix.Translation((18, 0, 0)) @ Matrix.Scale(4.55, 4) @ Matrix.Translation((0, -.05, -15.15)); obs.append(k); h = int(PX * .5)
    bpy.context.view_layer.update(); pts = [o.matrix_world @ v.co for o in obs for v in o.data.vertices]; a, e = radians(az), radians(el); v = V((cos(a) * cos(e), sin(a) * cos(e), sin(e))); q = (-v).to_track_quat('-Z', 'Y').to_matrix(); right, up = q @ X, q @ Y
    if target is None: s, t = [p.dot(right) for p in pts], [p.dot(up) for p in pts]; mid = sum(pts, V()) / len(pts); target = mid + right * ((min(s) + max(s)) / 2 - mid.dot(right)) + up * ((min(t) + max(t)) / 2 - mid.dot(up)); size = max(max(s) - min(s), (max(t) - min(t)) * w / h) * 1.09
    target = V(target); big = size * 1.3
    if view not in ('from-below', 'lods'): floor(az, size, min(p.z for p in pts))
    S.world = bpy.data.worlds.new('w'); S.world.use_nodes = True; b = S.world.node_tree.nodes['Background']; b.inputs[0].default_value = (.80, .88, 1, 1) if view not in ('from-below', 'lods') else (.42, .55, .68, 1); b.inputs[1].default_value = .42 if view not in ('from-below', 'lods') else .9
    light(target, big, az - 42, 40, 30, (1, .95, .87), 1.); light(target, big, az + 58, 16, 10, (.8, .9, 1), 1.4); light(target, big, az + 172, 46, 26, (1, 1, 1), .9)
    S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.samples = int(os.getenv('SPP', '48')); S.cycles.use_denoising = True; S.cycles.max_bounces = 5; S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.view_settings.exposure = .1
    cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); S.collection.objects.link(cam); S.camera = cam; cam.data.lens = 85; cam.data.clip_end = 5000; cam.location = target + v * size * 85 / 36 * 1.02; cam.rotation_euler = q.to_euler(); S.render.resolution_x, S.render.resolution_y = w, h
    os.makedirs(HOME + '/work', exist_ok=True); S.render.filepath = HOME + '/work/studio-%s.png' % view; bpy.ops.render.render(write_still=True); print('OUT', view, flush=True)
