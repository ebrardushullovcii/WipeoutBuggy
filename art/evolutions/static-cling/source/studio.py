"""Large pictures on a plain background: python studio.py <evolution> <view ...> [pixels]   -> work/studio-<view>.png

Close-ups of the pieces, level 5 next to the evolution, and the parts on all five cars. SPP sets the samples.
"""
exec(open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), 'kit.py'), encoding='utf8').read())
import json
PX = next((int(a) for a in ARGS[1:] if a.isdigit()), 1600); EVO = ART + '/evolutions'; LINK, LASER = LAST + '/lightning-link.blend', MORE + '/laser-headlights.blend'
CLING, HALL = EVO + '/static-cling/static-cling.blend', EVO + '/hall-of-mirrors/hall-of-mirrors.blend'
NO_BOWS = ('Bow_2', 'Bow_3', 'Bow_4'); SURFER, KNUCKLES, ADMIRER = EVO + '/static-cling/surfer-cling.blend', EVO + '/static-cling/breaker-cling.blend', EVO + '/hall-of-mirrors/surfer-mirror.blend'
PEG = T((0, 0, 3.0)); BITE = PEG @ T((0, 0, -1.02 * 1.5)); line = lambda c, n, z=3.0: [(CLING, 'ClingLine_%d' % c, 'Line_Hum', 1, T((-n + 2 * i, 0, z), (0, 0, 90)), ()) for i in range(n)]


def hanger(x, bow=1, k=1.5, f=1): return CLING, 'ClingPeg', 'Peg_Hold', f, T((x, 0, 3.0), s=k), tuple(b for b in ('Bow_1', 'Bow_2', 'Bow_3', 'Bow_4') if b != 'Bow_%d' % bow)


def zig(points, first=1):
    """Beams between points, with a flash at every bend."""
    out = []
    for i, (a, b) in enumerate(zip(points, points[1:])): v = V(b) - V(a); out.append((HALL, 'RainbowBeam_%d' % (first + i), 'Beam_Run', 5, Matrix.Translation(a) @ v.to_track_quat('-Y', 'Z').to_matrix().to_4x4() @ T(s=(.5, v.length / 8, .5)), ()))
    return out + [(HALL, 'BounceFlash', 'Flash_Pop', 5, T(V(p) + V((0, -.3, 0)), s=.5), ()) for p in points[1:-1]]


# view: pieces (file, root, clip, frame, matrix, parts to hide), azimuth, height, zoom (1 shows everything), width : height, target or None for the middle
VIEWS = {
    'cat': ([(CLING, 'FluffCat', 'Fluff_Zap', 1, I4, ())], 14, 7, 1, 1, None), 'cat-back': ([(CLING, 'FluffCat', 'Fluff_Zap', 1, I4, ())], 150, 12, 1, 1, None), 'cat-face': ([(CLING, 'FluffCat', 'Fluff_Grumble', 1, I4, ())], 8, 4, 2.6, 1, (0, -.3, .57)),
    'peg': ([(CLING, 'ClingPeg', 'Peg_Hold', 1, I4, NO_BOWS)], 16, 4, 1, 1, None),
    'washing-line': (line(1, 5) + [hanger(-3.4, f=8), hanger(-1.2, f=30), hanger(.9, f=1), hanger(3.3, 1, 1.9, 12), (SURFER, 'surfer', 'Surfer_Cling_Toe', 1, BITE @ T((-3.4, 0, 0), (0, 0, 14)), ('XRay',)), (SURFER, 'surfer', 'Surfer_Cling_Shorts', 8, BITE @ T((-1.2, 0, 0), (0, 0, -34)), ()),
                     (CLING, 'OddSock', 'Sock_Flap', 1, BITE @ T((.9, 0, 0)), ()), (KNUCKLES, 'tower-breaker', 'Breaker_Cling', 12, T((3.3, 0, 3 - 1.02 * 1.9), (0, 0, -16)), ('XRay',))], 6, 4, 1, 1.9, None),
    'plop': ([(SURFER, 'surfer', 'Surfer_Plop', f, T((1.9 * i, 0, 0), (0, 0, 10)), ()) for i, f in enumerate((1, 4, 11, 29))], 8, 6, 1, 2.6, None),
    'level-5-and-static-cling': ([(LINK, 'Cat', 'Cat_Zap', 1, T((-.95, 0, 0)), ('Paw', 'LOD')), (CLING, 'FluffCat', 'Fluff_Zap', 1, T((.75, 0, 0)), ())], 6, 7, 1, 1.5, None),
    'mirror-ant': ([(HALL, 'MirrorAnt_L', 'MirrorAnt_L_Aim', 9, I4, ('Light',))], 28, 5, 1, 1, None), 'mirror-ant-back': ([(HALL, 'MirrorAnt_L', 'MirrorAnt_L_Aim', 9, I4, ('Light',))], 158, 8, 1, 1, None),
    'mirror-ant-vain': ([(HALL, 'MirrorAnt_R', 'MirrorAnt_R_Preen', 26, I4, ('Light',))], 170, 7, 1, 1, None),
    'beam': ([(HALL, 'MirrorAnt_L', 'MirrorAnt_L_Flash', 3, T((-5.6, 0, 0), (0, 0, 40)), ('Light',))] + zig([(-5.4, -.3, 1.3), (-2.2, 1.6, 1.9), (.4, -1.2, .8), (3.0, 1.2, 2.0), (5.8, -.8, 1.0)]), 0, 16, 1, 2.7, None),
    'admirer': ([(ADMIRER, 'surfer', 'Surfer_Admire', 13, I4, ())], -36, 6, 1, 1, None), 'dazzled': ([(ADMIRER, 'surfer', 'Surfer_Admire', 13, T((-.9, 0, 0)), ()), (ADMIRER, 'surfer', 'Surfer_Dazzled', 14, T((1.2, 0, 0), (0, 0, 14)), ('Extra',))], -8, 6, 1, 1.4, None),
    'level-5-and-hall-of-mirrors': ([(LASER, 'Ant_L', 'Ant_L_Aim', 5, T((-1.7, 0, 0), (0, 0, 0)), ()), (LASER, 'Ant_R', 'Ant_R_Aim', 5, T((-.95, 0, 0)), ()), (HALL, 'MirrorAnt_L', 'MirrorAnt_L_Aim', 9, T((.35, 0, 0), s=.8), ('Light',)), (HALL, 'MirrorAnt_R', 'MirrorAnt_R_Aim', 9, T((1.10, 0, 0), s=.8), ('Light',))], 10, 5, 1, 1.5, None),
}
CARS = {'buggy': ('hero-buggy/buggy.blend', 'HERO BUGGY', (0, 0, 0)), 'motorcycle': ('motorcycle/motorcycle.blend', None, (0, 0, 0)), 'monster-truck': ('monster-truck/monster-truck.blend', 'MONSTER TRUCK', (0, .12, .90)), 'ice-cream-truck': ('ice-cream-truck/ice-cream-truck.blend', 'ICE CREAM TRUCK', (0, .42, .22)), 'tow-truck': ('tow-truck/tow-truck.blend', 'TOW TRUCK', (0, -.10, .32))}


def bring(file, root, clip_, f, M, hide):
    """A posed copy of one piece as plain meshes."""
    s = bpy.context.scene
    with bpy.data.libraries.load(file) as (a, b): b.objects = [n for n in a.objects if n not in ('Key', 'Rim', 'Fill')]
    obs = [o for o in b.objects if o]; [s.collection.objects.link(o) for o in obs]; r = next(o for o in obs if o.name.split('.')[0] == root); kids = list(r.children_recursive); kids += [r] if r.type == 'MESH' else []
    for o in obs:
        if o.animation_data:
            for t in o.animation_data.nla_tracks: t.mute = t.name != clip_
        o.update_tag()
    s.frame_set(0); s.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); inv = r.matrix_world.inverted(); out = []
    for o in kids:
        if o.type == 'MESH' and '_LOD' not in o.name and 'XRay' not in o.name and not any(h in o.name for h in hide): e = o.evaluated_get(dg); m = bpy.data.meshes.new_from_object(e); m.transform(M @ inv @ e.matrix_world); out.append(m)
    for o in obs: bpy.data.objects.remove(o)
    return out


def car(name, x):
    """The car with Nana, the cat at its first place and the ants on the headlights."""
    file, coll, seat = CARS[name]; s = bpy.context.scene; M = T((x, 0, 0)); bike = name == 'motorcycle'
    with bpy.data.libraries.load(ART + '/' + file) as (a, b):
        if coll: b.collections = [coll]
        else: b.objects = a.objects
    obs = list(b.collections[0].all_objects) if coll else [o for o in b.objects if o]
    if coll: s.collection.children.link(b.collections[0])
    else: [s.collection.objects.link(o) for o in obs]
    bpy.context.view_layer.update(); out = []; dg = bpy.context.evaluated_depsgraph_get()
    for o in obs:
        if o.type == 'MESH' and not o.hide_render and 'LOD' not in o.name: e = o.evaluated_get(dg); m = bpy.data.meshes.new_from_object(e); m.transform(M @ e.matrix_world); out.append(m)
    for o in obs: bpy.data.objects.remove(o)
    with bpy.data.libraries.load(ART + '/drivers/nana-nitro/nana-nitro.blend') as (a, b): b.objects = a.objects
    with bpy.data.libraries.load(ART + ('/motorcycle/riding-actions.blend' if bike else '/drivers/nana-nitro/nana-nitro.blend')) as (a, c): c.actions = [n for n in a.actions if ('Nana_Saddle' if bike else 'Seated') in n]
    nana = [o for o in b.objects if o]; [s.collection.objects.link(o) for o in nana]; r = next(o for o in nana if o.type == 'ARMATURE'); r.animation_data.use_nla = False; r.animation_data.action = c.actions[0]; r.animation_data.action_slot = c.actions[0].slots[0]; s.frame_set(1); dg = bpy.context.evaluated_depsgraph_get()
    for o in nana:
        if o.type == 'MESH': e = o.evaluated_get(dg); m = bpy.data.meshes.new_from_object(e); m.transform(M @ Matrix.Translation(seat) @ e.matrix_world); out.append(m)
    for o in nana: bpy.data.objects.remove(o)
    p = json.load(open(EVO + '/static-cling/places.json'))['cars'][name][0]; out += bring(CLING, 'FluffCat', 'Fluff_Zap', 1, M @ T(p['at'], (0, 0, p['turn_z']), p['size']), ())
    q = json.load(open(EVO + '/hall-of-mirrors/places.json'))['cars'][name][0]
    for n, side in (('MirrorAnt_L', 1), ('MirrorAnt_R', -1)): out += bring(HALL, n, n + '_Aim', 9, M @ T((side * q['at'][0], q['at'][1], q['at'][2]), s=q['size']), ('Light',))
    return out


for view in [a for a in ARGS[1:] if not a.isdigit()]:
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.fps = 24
    if view.startswith('cars'):
        front = view == 'cars-front'; x, ms = 0, []
        for n in (CARS if view in ('cars', 'cars-front') else [view[5:]]): ms += car(n, x); x += {'motorcycle': 3.4}.get(n, 4.3)
        az, el, zoom, aspect, target = (-20 if front else 160), (10 if front else 14), 1, (2.6 if view in ('cars', 'cars-front') else 1.2), None
    else:
        pieces, az, el, zoom, aspect, target = VIEWS[view]; ms = [m for p in pieces for m in bring(*p)]
    for m in ms: s.collection.objects.link(bpy.data.objects.new('v', m))
    # frame everything, on a floor that sweeps up into the wall
    a, e = radians(az), radians(el); out = V((sin(a) * cos(e), -cos(a) * cos(e), sin(e))); q = out.to_track_quat('Z', 'Y'); right, up = q @ X, q @ Y; P = [v.co for m in ms for v in m.vertices]; low = min(p.z for p in P)
    r0, r1, u0, u1 = min(p.dot(right) for p in P), max(p.dot(right) for p in P), min(p.dot(up) for p in P), max(p.dot(up) for p in P); size = max(r1 - r0, (u1 - u0) * aspect) * 1.10 / zoom; mid = sum(P, V((0, 0, 0))) / len(P)
    at = V(target) if target else mid + right * ((r0 + r1) / 2 - mid.dot(right)) + up * ((u0 + u1) / 2 - mid.dot(up)); k = size / 6
    prof = [(-80, 0)] + [(9 + 8 * sin(pi / 2 * i / 20), 8 - 8 * cos(pi / 2 * i / 20)) for i in range(21)] + [(17, 200)]; g = bpy.data.meshes.new('floor'); g.from_pydata([(x, y, z) for y, z in prof for x in (-300, 300)], [], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(prof) - 1)]); g.polygons.foreach_set('use_smooth', [True] * len(g.polygons))
    m = bpy.data.materials.new('floor'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs[0].default_value = (.40, .50, .60, 1); b.inputs['Roughness'].default_value = .95; g.materials.append(m); f = bpy.data.objects.new('floor', g); s.collection.objects.link(f); f.rotation_euler.z = a; f.scale = (k,) * 3; f.location = (at.x, at.y, low - .001 * size)
    s.world = bpy.data.worlds.new('w'); s.world.use_nodes = True; w = s.world.node_tree.nodes['Background']; w.inputs[0].default_value = (.80, .88, 1, 1); w.inputs[1].default_value = .55
    for az_, el_, power, colour, wide in ((az - 42, 40, 38, (1, .95, .87), 1.0), (az + 58, 16, 13, (.80, .90, 1), 1.4), (az + 172, 46, 34, (1, 1, 1), .9)):
        t, h = radians(az_), radians(el_); d = V((sin(t) * cos(h), -cos(t) * cos(h), sin(h))); l = bpy.data.lights.new('l', 'AREA'); l.shape = 'DISK'; big = size * 1.3; l.size = big * wide; l.energy = power * big * big; l.color = colour; o = bpy.data.objects.new('l', l); s.collection.objects.link(o); o.location = at + d * big * 2.2; o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); s.collection.objects.link(o); s.camera = o; c.lens = 85; c.clip_start = .01; c.clip_end = 3000; o.location = at + out * size * 85 / 36 * 1.05; o.rotation_euler = q.to_euler()
    s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = int(os.getenv('SPP', '64')); s.cycles.use_denoising = True; s.cycles.max_bounces = 6; s.cycles.transparent_max_bounces = 16; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = .32
    s.render.resolution_x, s.render.resolution_y = PX, int(PX / aspect); s.render.filepath = f'{WORK}/studio-{view}.png'; bpy.ops.render.render(write_still=True); print('OUT studio', view, flush=True)
