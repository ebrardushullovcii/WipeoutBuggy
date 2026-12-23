"""Do the new babies fit wherever the first six fit? python clearance.py
Moves all eight through both clips, with the head straight and turned 40 degrees to both sides, and looks for triangles that touch the level parts of the seat, the buggy, Nana or a twin."""
import json
import os

exec(compile(open(os.path.dirname(os.path.abspath(__file__)) + '/start.py', encoding='utf8').read(), 'start.py', 'exec'))
from mathutils.bvhtree import BVHTree

HEAD = {'head', 'gun', 'lids', 'brows', 'spin', 'hair', 'jaw', 'paci'}; NECK = V((0, .03, .40)); FRAMES = [('Baby_Suck', f) for f in (1, 16, 35, 52)] + [('Baby_Fire', f) for f in (4, 6, 9, 13)]; SMALL = ('Seat_Mobile', 'Mobile_Toys', 'Seat_Milk', 'Seat_Crown')


def tree(parts): p, f = [], []; [(f.extend([[i + len(p) for i in t] for t in q]), p.extend(v)) for v, q in parts]; return BVHTree.FromPolygons(p, f)
def frozen(o, M=I4):
    bpy.context.view_layer.update(); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = e.to_mesh(); m.calc_loop_triangles(); r = ([M @ e.matrix_world @ v.co for v in m.vertices], [tuple(t.vertices) for t in m.loop_triangles]); e.to_mesh_clear(); return r


def poses(file, names):
    bpy.ops.wm.open_mainfile(filepath=file); s = bpy.context.scene; O = bpy.data.objects; poke = O.new('poke', None); s.collection.objects.link(poke); r = {}; toys = {}
    for n in names: O['Baby_%s_Rig' % n].location = (0, 0, 0)
    for clipname, f in FRAMES:
        play(clipname); O.remove(O['poke']); poke = O.new('poke', None); s.collection.objects.link(poke); s.frame_set(f); toys[clipname, f] = {q: frozen(O[q]) for q in SMALL if q in O}
        for n in names:
            o = O['Baby_' + n]; group = {g.index: g.name in HEAD for g in o.vertex_groups}; top = [any(group[g.group] and g.weight > .5 for g in v.groups) for v in o.data.vertices]; p, t = frozen(o)
            for a in (-40, 0, 40): M = Matrix.Translation(NECK) @ T(r=(0, 0, a)) @ Matrix.Translation(-NECK); r[n, clipname, f, a] = ([M @ q if up else q for q, up in zip(p, top)], t)
    return r, toys


old, toys = poses(LAST + '/roof-tower.blend', ('Riptide', 'BrainFreeze', 'Gusto', 'Livewire', 'BigPhony', 'Kicker')); new, _ = poses(HOME + '/tower-babies.blend', ('Glare', 'Gurgle')); every = {**old, **new}; names = list(dict.fromkeys(k[0] for k in every))
box = {n: [round(f(p[i] for k, (v, _) in every.items() if k[0] == n and k[3] == 0 for p in v), 3) for i in range(3) for f in (min, max)] for n in names}
for n in names: print('OUT size', n, box[n])
touch = {n: {} for n in names}
for k, m in every.items():
    b = tree([m])
    for part, q in toys[k[1], k[2]].items():
        c = len(b.overlap(tree([q])))
        if c: touch[k[0]].setdefault(part, []).append((*k[1:], c))
for n in names: print('OUT touches the seat parts', n, {p: (len(v), 'of', len(FRAMES) * 3, 'most', max(v, key=lambda x: x[-1])) for p, v in touch[n].items()})
for n in names:
    hit = 0
    for a in (-40, 0, 40):
        x = tree([every[n, 'Baby_Fire', 6, a]])
        for b in (-40, 0, 40): q = every[n, 'Baby_Suck', 16, b]; hit += bool(x.overlap(tree([([p + X * .47 for p in q[0]], q[1])])))
    print('OUT twins touch', n, hit, 'of 9')
# the ten places on the buggy, with Nana in her seat
bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; ROOT_, ROOT = ROOT, LAST; exec(open(LAST + '/source/cars.py').read()); car = [frozen(o) for o in car_meshes('buggy')]; ROOT = ROOT_
with bpy.data.libraries.load(ART + '/drivers/nana-nitro/nana-nitro.blend') as (a, b): b.objects = a.objects; b.actions = [x for x in a.actions if 'Seated' in x]
rig = next(o for o in b.objects if o and o.type == 'ARMATURE')
for o in b.objects:
    if o: s.collection.objects.link(o)
rig.animation_data_create(); rig.animation_data.use_nla = False; rig.animation_data.action = b.actions[0]; rig.animation_data.action_slot = b.actions[0].slots[0]; s.frame_set(1); car += [frozen(o) for o in b.objects if o and o.type == 'MESH']; car = tree(car)
for place in json.load(open(LAST + '/places.json'))['parts']['BabySeat']['places']:
    M = T(place['at'], (0, 0, place['turn_z'])); r = {}
    for n in names:
        for x in (-.235, 0, .235): r[n] = max(r.get(n, 0), max(len(car.overlap(tree([([M @ (p + X * x) for p in every[n, c, f, 0][0]], every[n, c, f, 0][1])]))) for c, f in (('Baby_Suck', 1), ('Baby_Fire', 6), ('Baby_Fire', 9))))
    print('OUT on the car,', place['name'] + ', triangles that touch:', r)
