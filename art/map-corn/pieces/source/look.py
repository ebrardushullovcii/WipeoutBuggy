"""Quick pictures while modelling: python pieces/source/look.py <picture> [px] [samples]   -> pieces/work/<picture>.png. From art/map-corn."""
from rig import *
import importlib


def stage(target, view, az, el, px, aspect=1.5, spp=20, lens=60, floor='d9b26a', ground=0.):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = spp; s.cycles.use_denoising = True; s.cycles.denoiser = 'OPENIMAGEDENOISE'; s.cycles.max_bounces = 4; s.render.use_persistent_data = True
    from evening import evening
    c = bpy.data.collections.new('10 light'); s.collection.children.link(c); evening(s)
    g = bpy.data.meshes.new('floor'); q = 4000; g.from_pydata([(-q, -q, ground), (q, -q, ground), (q, q, ground), (-q, q, ground)], [], [(0, 1, 2, 3)]); o = bpy.data.objects.new('floor', g); s.collection.objects.link(o); m = bpy.data.materials.new('floor'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (*(rgb(floor) ** 2.2), 1); m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .95; g.materials.append(m)
    P = V((sin(radians(az)) * cos(radians(el)), -cos(radians(az)) * cos(radians(el)), sin(radians(el)))); t = V(target); cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(cam); s.camera = cam; cam.data.lens = lens; cam.data.clip_end = 9000; cam.location = t + P * view * lens / 36; cam.rotation_euler = (-P).to_track_quat('-Z', 'Y').to_euler(); s.render.resolution_x = px; s.render.resolution_y = int(px / aspect)
    for l in [o for o in s.objects if o.type == 'LIGHT']: l.rotation_euler = (V((sin(radians(az - 52)), -cos(radians(az - 52)), .75))).to_track_quat('Z', 'Y').to_euler()


def shoot(name, px, spp, items, target, view, az, el, aspect=1.5, lens=60):
    """items: (model, clip, frame, place, turn, size)"""
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; mat = county_paint(); made = {m.name: m.build(mat) for m in {i[0].name: i[0] for i in items}.values()}; paint_all()
    for m, clip, frame, p, t, k in items:
        o, rig = made[m.name]
        if clip: pose(rig, clip, frame)
        else: s.frame_set(1)
        bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); q = bpy.data.objects.new('here', me); s.collection.objects.link(q); q.matrix_world = shift(*p) @ rot('Z', t) @ Matrix.Diagonal((*((k,) * 3 if isinstance(k, (int, float)) else k), 1))
    for o, rig in made.values(): o.hide_render = True
    stage(target, view, az, el, px, aspect, spp, lens, ground=-9. if name.startswith('critics') else 0.); os.makedirs('pieces/work', exist_ok=True); s.render.filepath = os.path.abspath(f'pieces/work/{name}.png'); bpy.ops.render.render(write_still=True); print('OUT', name, flush=True)


def combine_items(up=0.):
    from combine import combine, wheel, leg
    w, l = wheel(), leg(); out = [(combine(), 'Combine_Drive', 30, (0, 0, up), 0, 1.)]
    for x in (-7.25, 7.25):
        for y, r in ((-1.9, 2.3), (4.7, 1.75)):
            out.append((w, None, 1, (x, y, r), 0, (1.6, r, r)))
            if up: out.append((l, None, 1, (x, y, r), 0, (.9, .9, up)))
    return out


def critics_items(clip, frame):
    from critics import critics, card
    c = critics(); return [(c, clip, frame, (0, 0, 0), 0, 1.)]


def board_items():
    from critics import board, card
    return [(board(), None, 1, (0, 0, 0), 0, 1.), (card(8), None, 1, (1.55, -.14, 3.), 0, .72)]


def animal_items():
    from animals import crow, hen, pig
    c, h, p = crow(), hen(), pig(); return [(c, 'Crow_Sit', 1, (-4.2, 0, 0), 20, 1.), (h, 'Hen_Peck', 60, (-1.8, 0, 0), 25, 1.), (p, 'Pig_Sun', 10, (1.6, 0, 0), 30, 1.)]


def animal_items2():
    from animals import crow, hen, pig
    c, h, p = crow(), hen(), pig(); return [(c, 'Crow_Photo', 11, (-4.2, 0, 0), 20, 1.), (h, 'Hen_Run', 3, (-1.8, 0, 0), 25, 1.), (p, 'Pig_Run', 4, (1.6, 0, 0), 30, 1.)]


def animal_items3():
    from animals import crow, hen, pig
    c, h, p = crow(), hen(), pig(); return [(c, 'Crow_Fly', 5, (-4.2, 0, 1), 20, 1.), (h, 'Hen_Startle', 9, (-1.8, 0, 0), 25, 1.), (p, 'Pig_Up', 10, (1.6, 0, 0), 30, 1.)]


def king_items(frame=40):
    from king import assistant
    return [(assistant(), 'Kelvin_Work', frame, (0, 0, 0), 0, 1.)]


def views():
    from combine import car_bale, hay_bale
    return {'king': (king_items, (0, 0, 4.6), 12.5, 16, 8, 1.2), 'king2': (lambda: king_items(198), (0, 0, 4.2), 11., 150, 8, 1.2), 'king-face': (lambda: king_items(150), (0, 0, 6.2), 4.6, -10, 4, 1.2), 'animals': (animal_items, (-1.2, 0, .8), 8.6, 10, 14, 2.2), 'animals2': (animal_items2, (-1.2, 0, .8), 8.6, 10, 14, 2.2), 'animals3': (animal_items3, (-1.2, 0, 1.1), 8.6, 10, 14, 2.2), 'board': (board_items, (0, 0, 2.3), 8, 18, 8, 1.4), 'critics': (lambda: critics_items('Critics_Look', 20), (0, -2, 1.5), 24, 20, 8, 1.5), 'critics-score': (lambda: critics_items('Critics_Hold', 10), (0, -5, 3.2), 14, 14, 4, 1.5), 'hay-bale': (lambda: [(hay_bale(), None, 1, (0, 0, .5), 0, 1.)], (0, 0, .5), 2.2, 32, 14, 1.4), 'combine': (combine_items, (0, 2, 5.6), 34, 32, 14, 1.5), 'combine-back': (combine_items, (0, 6, 5), 38, 148, 20, 1.5), 'combine-cab': (combine_items, (0, -1.5, 10.6), 9.5, 24, 6, 1.4), 'combine-up': (lambda: combine_items(12.), (0, 2, 11), 46, 38, 6, 1.3), 'car-bale': (lambda: [(car_bale(), None, 1, (0, 0, 2.1), 0, 1.)], (0, 0, 2.2), 9, 32, 14, 1.4)}


if __name__ == '__main__':
    num = [int(a) for a in sys.argv[1:] if a.isdigit()]
    for n in [a for a in sys.argv[1:] if not a.isdigit()]:
        items, target, view, az, el, aspect = views()[n]; shoot(n, num[0] if num else 900, num[1] if len(num) > 1 else 16, items(), target, view, az, el, aspect)
