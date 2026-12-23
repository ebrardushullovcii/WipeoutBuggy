"""Large pictures of each piece on its own, from the finished files: python look.py <name ...> [px] [samples]  -> work/<name>.png   Names are in VIEWS."""
from kit import *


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


C, W, B = 'Big Cheese', 'Storm Wave', 'Barry Barometer'
def corn(l=''): return [('Giant Popcorn %d' % i + l, None, 1, ((i - 2) * 2.7, 0, .8), .5 * i) for i in (1, 2, 3)]
def four(name, clip, frame, gap): return [(name + l, clip, frame, ((j - 1.5) * gap, 0, 0), 0) for j, l in enumerate(('', '_LOD1', '_LOD2', '_LOD3'))]
def row(name, moves, gap): return [(name, c, f, ((j - (len(moves) - 1) / 2) * gap, 0, 0), 0) for j, (c, f) in enumerate(moves)]
# name: [(piece, clip, frame, place, turn)], middle of the picture, metres across, azimuth, height, width : height, height of the floor
VIEWS = {
    'cheese': ([(C, 'Cheese_Wait', 1, (0, 0, 0), 0), ('Score 8', 'Cheese_Wait', 1, (0, 0, 0), 0)], (.5, 0, 14.6), 49, 10, 4, 1.4, -6), 'cheese-face': ([(C, 'Cheese_Watch', 1, (0, 0, 0), 0)], (0, -8, 18.2), 25, 14, 2, 1.4, -6), 'cheese-back': ([(C, 'Cheese_Watch', 1, (0, 0, 0), 0)], (0, 0, 14.6), 49, 150, 14, 1.4, -6),
    'cheese-moves-1': (row(C, [('Cheese_Peek', 15), ('Cheese_Come', 26), ('Cheese_Watch', 34)], 46), (0, 0, 14.6), 142, 0, 3, 2.9, -6), 'cheese-moves-2': (row(C, [('Cheese_Ooh', 20), ('Cheese_Score', 14), ('Cheese_Laugh', 18)], 46) + [('Score 9', 'Cheese_Laugh', 18, (46, 0, 0), 0)], (0, 0, 14.6), 142, 0, 3, 2.9, -6),
    'wave': ([(W, 'Wave_Run', 1, (0, 0, 0), 0)], (0, 0, 1.6), 41, 24, 13, 2, -.02), 'wave-close': ([(W, 'Wave_Run', 17, (0, 0, 0), 0)], (-3, -1, 3.0), 15, -24, 9, 1.6, -.02), 'wave-back': ([(W, 'Wave_Run', 1, (0, 0, 0), 0)], (0, 3, 1.6), 43, 156, 15, 2, -.02), 'wave-break': ([(W, 'Wave_Break', f, (0, -(j - 1.5) * 34, 0), 0) for j, f in enumerate((8, 15, 22, 30))], (0, -8, 0), 158, 62, 32, 2, -.02),
    'popcorn': (corn(), (0, 0, .8), 8.4, 10, 14, 2, 0), 'barry': ([(B, 'Barry_Puff', 61, (0, 0, 0), 0)], (0, 0, 3.4), 9.4, 14, 3, 1.15, 0), 'barry-face': ([(B, 'Barry_Hold', 1, (0, 0, 0), 0)], (0, -.4, 5.95), 5, 20, 3, 1.4, 0), 'barry-stages': (row(B, [('Barry_Puff', 1), ('Barry_Puff', 31), ('Barry_Puff', 61), ('Barry_Puff', 91), ('Barry_Pop', 26)], 4.9), (0, 0, 4.0), 26, 0, 2, 2.5, 0),
    'lighter-cheese': (four(C, 'Cheese_Watch', 1, 45), (0, 0, 14.6), 182, 0, 3, 3.6, -6), 'lighter-wave': (four(W, 'Wave_Run', 1, 38), (0, 0, 1), 156, 0, 16, 3.6, -.02), 'lighter-barry': (four(B, 'Barry_Puff', 61, 4.6), (0, 0, 3.4), 20, 0, 3, 2.4, 0)}


def show(name, px, spp):
    items, target, view, az, el, aspect, ground = VIEWS[name]; bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; made = {}
    for file in ('storm-tide.blend', 'storm-tide-light.blend'):
        want = {i[0] for i in items if ('_LOD' in i[0]) == ('light' in file)}
        if not want: continue
        with bpy.data.libraries.load(os.path.join(ROOT, file)) as (a, b): b.objects = [n for n in a.objects if n in want]
        for o in b.objects:
            s.collection.objects.link(o); made[o.name.split('.')[0]] = o
            if o.parent and o.parent.name not in s.objects: s.collection.objects.link(o.parent)
    for n, clip_, frame, p, turn in items:
        o = made[n]; o.hide_set(False); rig = o.parent
        if rig: rig.location = (0, 0, 0); play(rig, clip_, frame)
        else: o.location = (0, 0, 0)
        bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); q = bpy.data.objects.new('here', me); s.collection.objects.link(q); q.location = p; q.rotation_euler.z = turn
    for o in made.values(): o.hide_render = True
    stage(target, view, az, el, px, aspect, spp, ground=ground); s.render.filepath = os.path.join(ROOT, 'work', name + '.png'); bpy.ops.render.render(write_still=True); print('OUT', name, flush=True)


if __name__ == '__main__':
    num = [int(a) for a in sys.argv[1:] if a.isdigit()]
    for n in [a for a in sys.argv[1:] if not a.isdigit()] or VIEWS: show(n, num[0] if num else 1600, num[1] if len(num) > 1 else 32)
