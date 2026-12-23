"""Bakes the paint and writes tow-truck.blend and tow-truck.glb.   package.py [draft]"""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place import *
from spots import SPOTS
from trail import TRAIL
import export
a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; k = 4 if 'draft' in a else 1; t0 = time.time(); bpy.context.preferences.filepaths.save_version = 0
s = reset(); A, R, D = parts()
for o, q in ((A['Cockpit'], .85), (R['Link'], .8), (R['Shaft'], .7)): o['texel'] = q
R['WheelF'].location = (FX, -AY, FR); R['WheelR'].location = (RX, AY, RR); bpy.context.view_layer.update()          # the sidewall lettering is projected here
bake_atlas('Truck_Body', list(A.values()), 4096 // k, 12); print('RESULT baked body %ds' % (time.time() - t0), flush=True)
bake_atlas('Truck_Running', list(R.values()), 2048 // k, 12); print('RESULT baked running gear %ds' % (time.time() - t0), flush=True)
for m in bpy.data.materials: m.name = m.name.replace(' | atlas', '')
for o in list(bpy.data.objects):
    if o.name.startswith('PROJ_'): bpy.data.objects.remove(o)
for w in ('WheelF', 'WheelR'): R[w].location = (0, 0, 0)
for o in [*A.values(), *R.values()]:
    if 'texel' in o: del o['texel']
O = place(A, R, D); c = bpy.data.collections.new('TOW TRUCK'); s.collection.children.link(c); root = bpy.data.objects.new('Truck', None); root.empty_display_size = .5; c.objects.link(root)
for n, o in O.items():
    for q in list(o.users_collection): q.objects.unlink(o)
    c.objects.link(o); o.name = n
for n, o in O.items():
    o.parent = O[UNDER[n]] if n in UNDER else root
    if n.startswith('Wheel'): o['radius_m'] = FR if n[6] == 'F' else RR
pose(O)


def spot(n, p, rz=0, parent=root, size=.2):
    e = bpy.data.objects.new(n, None); c.objects.link(e); e.empty_display_size = size; e.empty_display_type = 'ARROWS'; e.parent = parent; e.location = p; e.rotation_euler.z = radians(rz)


spot('Spot_Driver', C, 0, root, .3); spot('Chain_Start', (0, 0, -.62), 0, O['Hook']); spot('Chain_Roller', (0, 2.365, 1.59))
for i, (x, y) in enumerate(TRAIL): spot('Trail_%02d' % (i + 1), (x, y, 0))
for n, q in SPOTS.items():
    for i, (p, rz, _) in enumerate(q): spot('Spot_' + n + ('' if i == 0 else '_%d' % (i + 1)), p, rz)
for me in bpy.data.meshes: me.name = me.name.split('.')[0]
for _ in range(2):
    for block in (bpy.data.meshes, bpy.data.materials, bpy.data.images, bpy.data.objects):
        for q in list(block):
            if q.users == 0: block.remove(q)
for i in bpy.data.images:
    if not i.packed_file: i.pack()
print('RESULT triangles', sum(tri_count(o) for o in O.values()), 'meshes', len(O), 'materials', [m.name for m in bpy.data.materials], 'images', [(i.name, i.size[0]) for i in bpy.data.images])
export.no_paths(); bpy.ops.wm.save_as_mainfile(filepath=ROOT + '/tow-truck.blend', compress=True); export.run(); print('RESULT saved %ds' % (time.time() - t0))
