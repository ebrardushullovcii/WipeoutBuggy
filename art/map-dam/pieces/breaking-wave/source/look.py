"""Large pictures of each piece on its own, from the finished file: python look.py <name ...> [px] [samples]  -> work/<name>.png   Names are in VIEWS."""
from foam import *


def stage(target, view, az, el, px, aspect=1.6, spp=24, lens=70, floor=(.33, .50, .56), ground=0.):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = spp; s.cycles.use_denoising = True; s.cycles.denoiser = 'OPENIMAGEDENOISE'; s.cycles.max_bounces = 5; s.render.use_persistent_data = True
    n = 24; R = 60.; prof = [(-R * 3, 0)] + [(R + 30 * sin(t), 30 - 30 * cos(t)) for t in [pi / 2 * k / n for k in range(n + 1)]] + [(R + 30, 300)]
    g = bpy.data.meshes.new('floor'); g.from_pydata([(x, y, z) for y, z in prof for x in (-500, 500)], [], [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(len(prof) - 1)]); g.polygons.foreach_set('use_smooth', [True] * len(g.polygons)); o = bpy.data.objects.new('floor', g); s.collection.objects.link(o)
    m = bpy.data.materials.new('floor'); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; p.inputs[0].default_value = (*floor, 1); p.inputs['Roughness'].default_value = .95; g.materials.append(m)
    k = max(.05, view / 18); o.scale = (k,) * 3; o.rotation_euler.z = radians(az); o.location = (target[0], target[1], ground)
    s.world = bpy.data.worlds.new('w'); s.world.use_nodes = True; w = s.world.node_tree.nodes['Background']; w.inputs[0].default_value = (.74, .87, 1, 1); w.inputs[1].default_value = .6
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = .1
    P = lambda a, e: V((sin(radians(a)) * cos(radians(e)), -cos(radians(a)) * cos(radians(e)), sin(radians(e)))); t = V(target); big = view * 1.3
    for a, e, power, c, wide in ((az - 48, 42, 40, (1, .93, .82), .8), (az + 60, 18, 10, (.78, .9, 1), 1.4), (az + 165, 40, 26, (1, .97, .9), .9)):
        l = bpy.data.lights.new('L', 'AREA'); l.shape = 'DISK'; l.size = big * wide; l.energy = power * big * big; l.color = c; q = bpy.data.objects.new('L', l); s.collection.objects.link(q); v = P(a, e); q.location = t + v * big * 2.2; q.rotation_euler = (-v).to_track_quat('-Z', 'Y').to_euler()
    cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(cam); s.camera = cam; cam.data.lens = lens; cam.data.clip_end = 5000; v = P(az, el); cam.location = t + v * view * lens / 36 * 1.03; cam.rotation_euler = (-v).to_track_quat('-Z', 'Y').to_euler(); s.render.resolution_x = px; s.render.resolution_y = int(px / aspect); s.render.resolution_percentage = 100


def shoot(name):
    folder = os.path.join(ROOT, os.getenv('OUT', 'work')); os.makedirs(folder, exist_ok=True); s = bpy.context.scene; s.render.filepath = os.path.join(folder, name + '.png'); bpy.ops.render.render(write_still=True); print('OUT', name, flush=True)


# name: file, [(piece, frame, place, turn)], middle of the picture, metres across, azimuth, height, width : height, height of the floor
ROW = [('Foam Roll 1', 1, (-24, 0, 0), 0), ('Foam Roll 2', 25, (0, 0, 0), 0), ('Foam Roll 3', 49, (24, 0, 0), 0)]
VIEWS = {
    'roll': ('', [ROW[1]], (0, -2, 3.6), 34, 28, 13, 1.6, 0), 'roll-close': ('', [ROW[1]], (-2, -6, 5.6), 14, 38, 6, 1.6, 0), 'roll-back': ('', [ROW[1]], (0, 1, 3.2), 34, 152, 20, 1.6, 0),
    'row-with-buggy': ('', ROW, (3, -7, 4.2), 62, 24, 10, 2., 0), 'crest': ('', [('Foam Crest 1', 9, (-12, 0, 0), 0), ('Foam Crest 2', 41, (12, 0, 0), 0)], (0, -8, 25.5), 52, 30, 3, 1.6, -40),
    'carpet': ('', [('Foam Trail Thick', 1, (-12, -12, 0), 0), ('Foam Trail Thick', 1, (12, -12, 0), 0), ('Foam Trail Thin', 1, (-12, 12, 0), 0), ('Foam Trail Thin', 1, (12, 12, 0), 0)], (0, 0, 0), 56, 24, 38, 1.6, -.02),
    'soap-surfer': ('', [('Soap Surfer', 8, (0, 0, 0), 0)], (0, -.2, 2.75), 8.6, 22, 8, 1, -.9), 'soap-surfer-face': ('', [('Soap Surfer', 1, (0, 0, 0), 0)], (0, -.3, 4.2), 4.6, -14, 4, 1, -.9), 'soap-surfer-back': ('', [('Soap Surfer', 30, (0, 0, 0), 0)], (0, 0, 2.75), 8.6, 158, 10, 1, -.9),
    'bottle': ('', [('Bubble Bath Bottle', 1, (0, 0, 0), 0)], (.2, 0, 1.6), 9.4, 12, 6, 1, -3), 'bottle-back': ('', [('Bubble Bath Bottle', 1, (0, 0, 0), 0)], (.2, 0, 1.6), 9.4, 190, 6, 1, -3), 'sign': ('', [('Found Sign', 1, (0, 0, 0), 0)], (0, 0, 1.0), 13.6, 12, 5, 1.6, -3.4),
    'lighter': ('light', [(n + l, 1, ((j - 1.5) * 27 if i == 0 else (j - 1.5) * 27, -i * 24, 0), 0) for i, n in enumerate(('Foam Roll 2', 'Soap Surfer')) for j, l in enumerate(('', '_LOD1', '_LOD2', '_LOD3'))], (0, -12, 1), 112, 8, 22, 2.2, 0)}


def show(name, px, spp):
    light, items, target, view, az, el, aspect, ground = VIEWS[name]; bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; made = []
    for file in ('breaking-wave.blend', *(['breaking-wave-light.blend'] if light else [])):
        want = {i[0] for i in items if ('_LOD' in i[0]) == ('light' in file)}
        with bpy.data.libraries.load(os.path.join(ROOT, file)) as (a, b): b.objects = [n for n in a.objects if n in want]
        for o in b.objects:
            s.collection.objects.link(o)
            if o.parent and o.parent.name not in s.objects: s.collection.objects.link(o.parent)
            made.append((o.name.split('.')[0], o))
    for n, frame, p, turn in items:
        o = next(q for m, q in made if m == n); rig = o.parent
        if rig: rig.location = (0, 0, 0); play(rig, next(t.name for t in rig.animation_data.nla_tracks), frame)
        else: o.location = (0, 0, 0)
        bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); q = bpy.data.objects.new('here', me); s.collection.objects.link(q); q.location = p; q.rotation_euler.z = turn
    for _, o in made: o.hide_render = True
    if name == 'row-with-buggy':
        with bpy.data.libraries.load(ART + '/hero-buggy/buggy.blend') as (a, b): b.collections = ['HERO BUGGY']
        o = bpy.data.objects.new('car', None); s.collection.objects.link(o); o.instance_type = 'COLLECTION'; o.instance_collection = bpy.data.collections['HERO BUGGY']; o.location = (8, -21, 0); o.rotation_euler.z = radians(36)
    if name == 'crest':                         # the map's own wave, 32 m high, only for the picture
        prof = smooth([(-1.2, 0), (-.8, .05), (-.42, .22), (-.17, .47), (-.08, .72), (-.12, .83), (-.2, .91), (-.31, .95), (-.41, .93), (-.47, .86), (-.44, .95), (-.34, 1.03), (-.18, 1.06), (0, 1.03), (.25, .9), (.7, .5)], 3) * 32; w = loft([[V((x, y, z)) for y, z in prof] for x in (-60, 60)], False, False); w.f = w.f if w.normals()[len(prof) // 6, 1] < 0 else w.f[:, ::-1]; n = len(prof); u = np.tile(np.arange(n), 2); w.c = mix('08777f', '3fe0bd', w.v[:, 2] / 34); w.c[u >= 27] = rgb('ffffff'); Piece('wave').add(w, water_mat()).build()
    stage(target, view, az, el, px, aspect, spp, ground=ground); shoot(name)


if __name__ == '__main__':
    num = [int(a) for a in sys.argv[1:] if a.isdigit()]
    for n in [a for a in sys.argv[1:] if not a.isdigit()] or VIEWS: show(n, num[0] if num else 1600, num[1] if len(num) > 1 else 48)
