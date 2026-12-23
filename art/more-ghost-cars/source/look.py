"""Quick look: python look.py <car,car,..> <clip:frame> <samples> <width> az:el ...    one row per angle, one column per car, with the car's own wheels -> work/look.png"""
import os

exec(compile(open(os.path.dirname(os.path.abspath(__file__)) + '/start.py', encoding='utf8').read(), 'start.py', 'exec')); exec(compile(open(HERE + '/cars.py', encoding='utf8').read(), 'cars.py', 'exec'))
cars, (clip_, f), spp, px, views = ARGS[0].split(','), ARGS[1].split(':'), int(ARGS[2]), int(ARGS[3]), [tuple(map(float, a.split(':'))) for a in ARGS[4:]]
s = begin(); D = bpy.data; got = {}
OLD = {'buggy': 'Ghost_Buggy', 'monster': 'Ghost_Monster', 'motorcycle': 'Ghost_Motorcycle'}
ALL = dict(CARS); exec(compile(open(LAST + '/source/cars.py', encoding='utf8').read().split('\ndef')[0], 'old', 'exec')); ALL.update(CARS); CARS = ALL
new = [c for c in cars if c not in OLD]
if new: exec(compile(open(HERE + '/ghosts.py', encoding='utf8').read(), 'ghosts.py', 'exec')); build(new)
for c in cars:
    if c in OLD:
        n = OLD[c]
        with D.libraries.load(LAST + '/ghost-cars.blend') as (a, b): b.objects = [x for x in a.objects if x in (n, n + '_Rig') or x.split('_')[-1] == n[6:] and 'Ghost' in x and 'LOD' not in x]
        for o in b.objects: s.collection.objects.link(o)
        D.objects[n].location = (0, 0, 0)
play(clip_); s.frame_set(int(f)); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
for c in cars:
    n = OLD.get(c) or 'Ghost_' + NAMES[c]; out = []
    for o in D.objects[n].children_recursive:
        if o.type == 'MESH' and not o.hide_render: e = o.evaluated_get(dg); m = D.meshes.new_from_object(e, depsgraph=dg); m.transform(e.matrix_world); out.append(m); print('RESULT', o.name, tris(o))
    got[c] = out
for o in list(D.objects): D.objects.remove(o)
for c in cars: got[c] += [(lambda m: (m.transform(o.matrix_world), m)[1])(o.data.copy()) for o in car_meshes(c) if o.name.startswith('Wheel')]
for o in list(D.objects): D.objects.remove(o)
W = 6.6; H = 4.4
for j, (az, el) in enumerate(views):
    for i, c in enumerate(cars):
        M = T((i * W, 0, -j * H)) @ T(r=(el, 0, 0)) @ T(r=(0, 0, -az)) @ T((0, 0, -1.4))
        for m in got[c]: o = D.objects.new('v', m); s.collection.objects.link(o); o.matrix_world = M
studio(); c = D.cameras.new('c'); c.type = 'ORTHO'; o = D.objects.new('c', c); s.collection.objects.link(o); s.camera = o; c.clip_end = 200; n, r = len(cars), len(views); c.ortho_scale = max(n * W, r * H); o.location = ((n - 1) * W / 2, -40, -(r - 1) * H / 2); o.rotation_euler = (pi / 2, 0, 0)
s.render.resolution_x = px; s.render.resolution_y = int(px * r * H / (n * W)); c.sensor_fit = 'HORIZONTAL'; c.ortho_scale = n * W; s.cycles.samples = spp; s.render.filepath = WORK + '/look.png'; bpy.ops.render.render(write_still=True)
