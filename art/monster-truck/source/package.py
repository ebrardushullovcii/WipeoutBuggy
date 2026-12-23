"""Bakes the paint and writes monster-truck.blend and monster-truck.glb.   package.py [draft]"""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place import *
from spots import SPOTS
import export
a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; k = 4 if 'draft' in a else 1; t0 = time.time(); bpy.context.preferences.filepaths.save_version = 0
s = reset(); A, R = parts()
for o, q in ((A['Cockpit'], .85), (R['Wheel'], .8), (R['Link'], .8), (R['Shaft'], .7)): o['texel'] = q
R['Wheel'].location = (WX, -AY, WR); bpy.context.view_layer.update()                        # the sidewall lettering is projected here
bake_atlas('Truck_Body', list(A.values()), 4096 // k, 12); print('RESULT baked body %ds' % (time.time() - t0), flush=True)
bake_atlas('Truck_Running', list(R.values()), 2048 // k, 12); print('RESULT baked running gear %ds' % (time.time() - t0), flush=True)
for m in bpy.data.materials: m.name = m.name.replace(' | atlas', '')
for o in list(bpy.data.objects):
    if o.name.startswith('PROJ_'): bpy.data.objects.remove(o)
R['Wheel'].location = (0, 0, 0)
for o in [*A.values(), *R.values()]:
    if 'texel' in o: del o['texel']
O = place(A, R); c = bpy.data.collections.new('MONSTER TRUCK'); s.collection.children.link(c)
root = bpy.data.objects.new('Truck', None); root.empty_display_size = .5; c.objects.link(root)
for n, o in O.items():
    for q in list(o.users_collection): q.objects.unlink(o)
    c.objects.link(o); M = o.matrix_world.copy(); o.parent = root; o.matrix_world = M; o.name = n
    if n.startswith('Wheel'): o['radius_m'] = WR
e = bpy.data.objects.new('Spot_Driver', None); c.objects.link(e); e.parent = root; e.location = C; e.empty_display_size = .3
for n, (p, rz) in SPOTS.items():
    e = bpy.data.objects.new('Spot_' + n, None); c.objects.link(e); e.parent = root; e.location = p; e.rotation_euler.z = radians(rz); e.empty_display_size = .2; e.empty_display_type = 'ARROWS'
for me in bpy.data.meshes: me.name = me.name.split('.')[0]
for _ in range(2):
  for block in (bpy.data.meshes, bpy.data.materials, bpy.data.images, bpy.data.objects):
    for q in list(block):
        if q.users == 0: block.remove(q)
for q in bpy.context.screen.areas if bpy.context.screen else ():
    if q.type == 'VIEW_3D': v = q.spaces.active; v.shading.type = 'MATERIAL'; v.region_3d.view_distance = 9; v.region_3d.view_location = (0, 0, 1.4)
print('RESULT triangles', sum(tri_count(o) for o in O.values()), 'materials', [m.name for m in bpy.data.materials], 'images', [(i.name, i.size[0]) for i in bpy.data.images])
export.no_paths(); bpy.ops.wm.save_as_mainfile(filepath=ROOT + '/monster-truck.blend', compress=True); export.run(); print('RESULT saved %ds' % (time.time() - t0))
