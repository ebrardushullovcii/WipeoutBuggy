"""Does the baby fit wherever the other nine fit? python clearance.py
Moves all ten through both clips, with the head straight and turned 40 degrees to both sides, and looks for triangles that touch the seat, the buggy, Nana or a twin."""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__)); exec(compile(open(HERE + '/start.py', encoding='utf8').read(), 'start.py', 'exec'))
from mathutils.bvhtree import BVHTree

# these bones follow when the game turns the head. The pointing arm hangs on `spin`, so it comes along
HEAD = {'head', 'gun', 'lids', 'brows', 'spin', 'hair', 'jaw', 'paci'}; FRAMES = [('Baby_Suck', f) for f in (1, 16, 35, 44, 57)] + [('Baby_Fire', f) for f in (4, 6, 7, 9, 13)]; PARTS = ('Seat_Shell', 'Seat_Mobile', 'Mobile_Toys', 'Seat_Milk', 'Seat_Crown')
FILES = ((LAST + '/roof-tower.blend', ('Riptide', 'BrainFreeze', 'Gusto', 'Livewire', 'BigPhony', 'Kicker')), (BABIES_HOME + '/tower-babies.blend', ('Glare', 'Gurgle')), (ART + '/tower-baby-whistler/tower-baby-whistler.blend', ('Whistler',)), (HOME + '/tower-baby-max.blend', ('Max',)))


def tree(parts): p, f = [], []; [(f.extend([[i + len(p) for i in t] for t in q]), p.extend(v)) for v, q in parts]; return BVHTree.FromPolygons(p, f)
def frozen(o): bpy.context.view_layer.update(); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = e.to_mesh(); m.calc_loop_triangles(); r = ([e.matrix_world @ v.co for v in m.vertices], [tuple(t.vertices) for t in m.loop_triangles]); e.to_mesh_clear(); return r


def poses(file, names):
    bpy.ops.wm.open_mainfile(filepath=file); s = bpy.context.scene; O = bpy.data.objects; r, seat = {}, {}
    for n in names: O['Baby_%s_Rig' % n].location = (0, 0, 0)
    for clipname, f in FRAMES:
        play(clipname); poke = O.new('poke', None); s.collection.objects.link(poke); s.frame_set(f); seat[clipname, f] = {q: tree([frozen(O[q])]) for q in PARTS}
        for n in names:
            o = O['Baby_' + n]; group = {g.index: g.name in HEAD for g in o.vertex_groups}; top = [any(group[g.group] and g.weight > .5 for g in v.groups) for v in o.data.vertices]; p, t = frozen(o)
            for a in (-40, 0, 40): M = Matrix.Translation(NECK) @ T(r=(0, 0, a)) @ Matrix.Translation(-NECK); r[n, clipname, f, a] = ([M @ q if up else q for q, up in zip(p, top)], t)
        O.remove(poke)
    return r, seat


every = {}; seat = None
for file, names in FILES: r, q = poses(file, names); every.update(r); seat = seat or q
names = [n for _, group in FILES for n in group]
for n in names:
    touch = {}
    for k, m in every.items():
        if k[0] == n:
            b = tree([m])
            for part, q in seat[k[1:3]].items():
                c = len(b.overlap(q))
                if c: touch.setdefault(part, []).append((*k[1:], c))
    print('OUT touches the seat', n, {p: (len(v), 'of', len(FRAMES) * 3, 'most', max(v, key=lambda x: x[-1])) for p, v in touch.items()})
    fires = [tree([every[n, 'Baby_Fire', f, a]]) for f in (6, 9) for a in (-40, 0, 40)]; twins = [tree([([p + X * x for p in every[n, 'Baby_Suck', f, a][0]], every[n, 'Baby_Suck', f, a][1])]) for x in (-.47, .47) for f in (16, 57) for a in (-40, 0, 40)]
    print('OUT twins touch', n, sum(bool(a.overlap(b)) for a in fires for b in twins), 'of', len(fires) * len(twins))
# the ten places on the buggy, with Nana in her seat
bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; ROOT_, ROOT = ROOT, LAST; exec(open(LAST + '/source/cars.py').read()); car = [frozen(o) for o in car_meshes('buggy')]; ROOT = ROOT_
with bpy.data.libraries.load(ART + '/drivers/nana-nitro/nana-nitro.blend') as (a, b): b.objects = a.objects; b.actions = [x for x in a.actions if 'Seated' in x]
nana = [o for o in b.objects if o]; rig = next(o for o in nana if o.type == 'ARMATURE'); [s.collection.objects.link(o) for o in nana]
rig.animation_data_create(); rig.animation_data.use_nla = False; rig.animation_data.action = b.actions[0]; rig.animation_data.action_slot = b.actions[0].slots[0]; s.frame_set(1); car = tree(car + [frozen(o) for o in nana if o.type == 'MESH'])
for place in json.load(open(LAST + '/places.json'))['parts']['BabySeat']['places']:
    M = T(place['at'], (0, 0, place['turn_z'])); r = {n: max(len(car.overlap(tree([([M @ (p + X * x) for p in every[n, c, f, 0][0]], every[n, c, f, 0][1])]))) for x in (-.235, 0, .235) for c, f in (('Baby_Suck', 1), ('Baby_Fire', 6), ('Baby_Fire', 9))) for n in names}
    print('OUT on the car,', place['name'] + ', triangles that touch:', r)
