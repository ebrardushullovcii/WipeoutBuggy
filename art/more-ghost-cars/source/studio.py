"""Large pictures on a plain background, with the cars' own wheels: python studio.py [name ...] [px]    -> work/studio-<name>.png    SPP sets the samples"""
import os

exec(compile(open(os.path.dirname(os.path.abspath(__file__)) + '/start.py', encoding='utf8').read(), 'start.py', 'exec')); exec(compile(open(HERE + '/cars.py', encoding='utf8').read(), 'cars.py', 'exec'))
WANT = [a for a in ARGS if not a.isdigit()]; PX = next((int(a) for a in ARGS if a.isdigit()), 1600); KEY = {'TowTruck': 'tow', 'IceCreamTruck': 'icecream', 'ShoppingCart': 'cart'}; D = bpy.data
T_, I_, S_ = KEY
# name: pieces (car, clip, frame, sheet, version, x, y, turned), azimuth, height, target, size of the view in metres, width : height
one = lambda car, clip_='Ghost_Drift', f=1, sheet='White', l='', x=0, y=0, a=0: (car, clip_, f, sheet, l, x, y, a)
VIEWS = {
    'tow-truck': ((one(T_),), 32, 15, (0, .1, 1.42), 6.3, 1.25), 'tow-truck-back': ((one(T_, f=14),), 150, 16, (0, .1, 1.40), 6.3, 1.25), 'tow-truck-paws': ((one(T_),), 28, 36, (.15, -1.35, 1.65), 2.9, 1.25),
    'ice-cream-truck': ((one(I_),), 32, 15, (0, .1, 1.32), 6.3, 1.25), 'ice-cream-truck-back': ((one(I_, f=14),), 152, 14, (0, .1, 1.30), 6.3, 1.25), 'ice-cream-truck-scoops': ((one(I_),), 158, 16, (.75, 2.4, 2.05), 2.7, 1.25),
    'shopping-cart': ((one(S_),), 38, 13, (0, .1, 1.28), 5.6, 1.25), 'shopping-cart-back': ((one(S_, f=14),), 146, 16, (0, .1, 1.28), 5.6, 1.25), 'shopping-cart-face': ((one(S_),), 16, 6, (0, -2.2, 1.45), 2.6, 1.25),
    'sheets': ((one(T_, sheet='Roses', x=-4.6, a=-6), one(I_, sheet='Picnic'), one(S_, sheet='Roses', x=4.4, a=6)), 14, 15, (-.1, 0, 1.15), 14.2, 2.6),
    'moves': ((one(I_, 'Ghost_Appear', 7, x=-7.2), one(I_, 'Ghost_Drift', 9, x=-2.4), one(I_, 'Ghost_Boo', 6, x=2.4), one(I_, 'Ghost_Vanish', 12, x=7.2)), 20, 13, (0, 0, 1.45), 19.6, 3.2),
    'levels': (tuple(one(c, l=l, x=x + .1, y=-y) for c, y in ((T_, 0), (I_, 7.0), (S_, 14.0)) for l, x in (('', -5), ('_LOD1', 0), ('_LOD2', 5))), 18, 42, (0, -7, .9), 19.5, 1.0),
}


def light(target, size, az, el, energy, colour, width):
    a, e = radians(az), radians(el); v = V((sin(a) * cos(e), -cos(a) * cos(e), sin(e))); l = D.lights.new('L', 'AREA'); l.shape = 'DISK'; l.size = size * width; l.energy = energy * size * size; l.color = colour
    o = D.objects.new('L', l); bpy.context.scene.collection.objects.link(o); o.location = target + v * size * 2.2; o.rotation_euler = (-v).to_track_quat('-Z', 'Y').to_euler()


for name in WANT or VIEWS:
    pieces, az, el, target, view, aspect = VIEWS[name]; bpy.ops.wm.open_mainfile(filepath=HOME + '/more-ghost-cars.blend'); s = bpy.context.scene; O = D.objects; out = []
    for car, clip_, f, sheet, l, x, y, a in pieces:
        root = O['Ghost_' + car]; root.location = (0, 0, 0); play(clip_); poke = O.new('poke', None); s.collection.objects.link(poke); s.frame_set(f); bpy.context.view_layer.update(); M = T((x, y, 0), (0, 0, a))
        for o in root.children_recursive:
            if o.type != 'MESH' or not (o.name.endswith(l) if l else '_LOD' not in o.name): continue
            o.hide_set(False); bpy.context.view_layer.update(); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = D.meshes.new_from_object(e); m.transform(M @ e.matrix_world)
            if sheet != 'White' and 'Sheet' in o.name:
                c = m.materials[0].copy(); picture = D.images.load(LAST + '/source/maps/Sheet_%s.png' % sheet); [setattr(n, 'image', picture) for n in c.node_tree.nodes if n.type == 'TEX_IMAGE']; m.materials[0] = c
            out.append(m)
        if clip_ == 'Ghost_Vanish': continue                          # its wheels are gone from the first frame
        C = CARS[KEY[car]]
        with D.libraries.load(ART + '/' + C['file']) as (p, q): q.objects = [n for n in p.objects if n in ('Wheel_FL', 'Wheel_FR', 'Wheel_RL', 'Wheel_RR', 'Truck')]
        for o in q.objects: s.collection.objects.link(o)
        bpy.context.view_layer.update()
        for o in q.objects:
            if o.type == 'MESH': m = o.data.copy(); m.transform(M @ o.matrix_world); out.append(m)
        for o in q.objects: O.remove(o)
    for o in list(O): O.remove(o)
    for m in out: s.collection.objects.link(O.new(m.name, m))
    target = V(target); a, e = radians(az), radians(el); v = V((sin(a) * cos(e), -cos(a) * cos(e), sin(e))); q = (-v).to_track_quat('-Z', 'Y'); n = 20; k = max(view, 5)
    prof = [(-6 * k, 0)] + [(1.6 * k + 1.2 * k * sin(t), 1.2 * k - 1.2 * k * cos(t)) for t in (pi / 2 * i / n for i in range(n + 1))] + [(2.8 * k, 9 * k)]; g = D.meshes.new('floor'); g.from_pydata([(x, y, z) for y, z in prof for x in (-14 * k, 14 * k)], [], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(prof) - 1)]); g.polygons.foreach_set('use_smooth', [True] * len(g.polygons))
    floor = O.new('floor', g); s.collection.objects.link(floor); floor.rotation_euler.z = a; m = D.materials.new('floor'); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; p.inputs[0].default_value = (.30, .42, .54, 1); p.inputs['Roughness'].default_value = .95; g.materials.append(m)
    s.render.engine = 'CYCLES'; gpu(); s.cycles.samples = int(os.getenv('SPP', '48')); s.cycles.use_denoising = True; s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = .04; s.cycles.max_bounces = 4
    s.world = D.worlds.new('w'); s.world.use_nodes = True; w = s.world.node_tree.nodes['Background']; w.inputs[0].default_value = (.80, .88, 1, 1); w.inputs[1].default_value = .42; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = .0
    big = max(view, 5) * 1.3; light(target, big, az - 48, 36, 34, (1, .95, .87), .8); light(target, big, az + 58, 16, 9, (.8, .9, 1), 1.4); light(target, big, az + 172, 46, 26, (1, 1, 1), .9)
    cam = O.new('c', D.cameras.new('c')); s.collection.objects.link(cam); s.camera = cam; cam.data.lens = 85; cam.data.clip_end = 2000; cam.location = target + v * view * 85 / 36 * 1.03; cam.rotation_euler = q.to_euler()
    s.render.resolution_x, s.render.resolution_y = PX, int(PX / aspect); s.render.resolution_percentage = 100; s.render.filepath = WORK + '/studio-%s.png' % name; bpy.ops.render.render(write_still=True); print('OUT studio', name, flush=True)
