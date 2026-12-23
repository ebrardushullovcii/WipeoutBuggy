"""Bakes the paint and writes dragster.blend and dragster.glb.   package.py [draft]"""
import sys, os, time, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place import *
import export, lods
k = 4 if 'draft' in sys.argv else 1; t0 = time.time(); bpy.context.preferences.filepaths.save_version = 0
s = reset(); A, R = parts()
for o, q in ((A['Cockpit'], .8), (A['Engine'], .85), (R['Shaft'], .7), (R['LinkF'], .7), (R['LinkR'], .7), (R['CaliperR'], .7), *((R['Rack' + q], .6) for q in RACK)): o['texel'] = q
R['WheelR'].location = (RX, RY, RR); R['WheelF'].location = (FX, FY, FR); bpy.context.view_layer.update()      # the sidewall lettering is projected here
bake_atlas('Dragster_Body', list(A.values()), 4096 // k, 12, 9 if k == 1 else 1); print('RESULT baked body %ds' % (time.time() - t0), flush=True)
bake_atlas('Dragster_Running', list(R.values()), 2048 // k, 12, 5 if k == 1 else 1); print('RESULT baked running gear %ds' % (time.time() - t0), flush=True)
for m in bpy.data.materials: m.name = m.name.replace(' | atlas', '')
for o in list(bpy.data.objects):
    if o.name.startswith('PROJ_'): bpy.data.objects.remove(o)
R['WheelR'].location = R['WheelF'].location = (0, 0, 0)
for o in [*A.values(), *R.values()]:
    if 'texel' in o: del o['texel']
O = place(A, R); keys(O['Umbrella']); c = bpy.data.collections.new('DRAGSTER'); s.collection.children.link(c); root = bpy.data.objects.new('Dragster', None); root.empty_display_size = .5; c.objects.link(root)
for n, o in O.items():
    for q in list(o.users_collection): q.objects.unlink(o)
    c.objects.link(o); o.name = n
for n, o in O.items():
    o.parent = O[UNDER[n]] if n in UNDER else root if n in STAYS or n == 'Nose' else O['Nose']
    if n.startswith('Wheel'): o['radius_m'] = FR if n[6] == 'F' else RR
pose(O)


def spot(n, p, rz=0, parent=None, size=.2):
    e = bpy.data.objects.new(n, None); c.objects.link(e); e.empty_display_size = size; e.empty_display_type = 'ARROWS'; e.parent = parent or O['Nose']; e.location = p; e.rotation_euler.z = radians(rz)


spot('Spot_Driver', C, 0, None, .3); spot('Spot_Aerial', AERIAL); spot('Umbrella_Tip', UD * (POLE + .08), 0, O['Umbrella'])
for i, (x, y) in enumerate(((-1, 0), (1, 0))): spot('Smoke_' + 'RL'[i], (x * RX, RY + .55, .05), 0, root)
for sd, n in ((-1, 'R'), (1, 'L')):
    for i in range(4): spot('Pipe_%s%d' % (n, i + 1), V(tuple(PIPE(i, sd))) - ENG, 0, O['Engine'], .1)
f = ROOT + '/places.json'
if os.path.exists(f):
    for n, q in json.load(open(f))['parts'].items():
        for i, p in enumerate(q['places']): spot('Spot_' + n + ('' if i == 0 else '_%d' % (i + 1)), p['at'], p['turn_z'])
for me in bpy.data.meshes: me.name = me.name.split('.')[0]
for _ in range(2):
    for block in (bpy.data.meshes, bpy.data.materials, bpy.data.images, bpy.data.objects):
        for q in list(block):
            if q.users == 0: block.remove(q)
for i in bpy.data.images:
    if not i.packed_file: i.pack()
seen = [o for o in O.values() if o.type == 'MESH']; print('RESULT triangles', sum(tri_count(o) for o in seen if not o.name.startswith('Rack')), 'and racks', sum(tri_count(o) for o in seen if o.name.startswith('Rack')), 'meshes', len(seen), 'materials', [m.name for m in bpy.data.materials], 'images', [(i.name, i.size[0]) for i in bpy.data.images])
print('RESULT lighter versions', lods.add(O)); pose(O)
name = '/work/draft.blend' if k > 1 else '/dragster.blend'
export.no_paths(); bpy.ops.wm.save_as_mainfile(filepath=ROOT + name, compress=True); export.run(); print('RESULT saved %ds' % (time.time() - t0))
