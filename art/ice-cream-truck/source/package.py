"""Bakes the paint and writes ice-cream-truck.blend and ice-cream-truck.glb.   package.py [draft]"""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place import *
import export, spots
a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; k = 4 if 'draft' in a else 1; t0 = time.time(); bpy.context.preferences.filepaths.save_version = 0; s = reset(); A, R = parts()
for o, q in ((A['Cockpit'], .8), (R['Link'], .8), (R['Shaft'], .7), (R['Reel'], 1.5), (R['Wheel_R'], .85), (R['Wheel_F'], .9)): o['texel'] = q
bpy.context.view_layer.update()
bake_atlas('Ice_Body', list(A.values()), 4096 // k, 12); print('RESULT baked body %ds' % (time.time() - t0), flush=True)
bake_atlas('Ice_Running', list(R.values()), 2048 // k, 12); print('RESULT baked moving parts %ds' % (time.time() - t0), flush=True)
for m in bpy.data.materials: m.name = m.name.replace(' | atlas', '')
for o in list(bpy.data.objects):
    if o.name.startswith('PROJ_'): bpy.data.objects.remove(o)
for o in [*A.values(), *R.values()]:
    if 'texel' in o: del o['texel']
O = place(A, R); c = bpy.data.collections.new('ICE CREAM TRUCK'); s.collection.children.link(c); root = bpy.data.objects.new('Truck', None); root.empty_display_size = .5; c.objects.link(root)
for n, o in O.items():
    for q in list(o.users_collection): q.objects.unlink(o)
    c.objects.link(o); M = o.matrix_world.copy(); o.parent = root; o.matrix_world = M; o.name = n
    if n.startswith('Wheel'): o['radius_m'] = END[n[-2]][2]


def spot(n, p, rz=0, kind='ARROWS', size=.2): e = bpy.data.objects.new(n, None); c.objects.link(e); e.parent = root; e.location = p; e.rotation_euler.z = radians(rz); e.empty_display_size = size; e.empty_display_type = kind


spot('Spot_Driver', C, 0, 'PLAIN_AXES', .3)
for n, q in spots.PLACES.items():
    for i, (p, rz, _) in enumerate(q): spot('Spot_%s_%d' % (n, i + 1), p, rz)
for me in bpy.data.meshes: me.name = me.name.split('.')[0]
for _ in range(2):
    for block in (bpy.data.meshes, bpy.data.materials, bpy.data.images, bpy.data.objects):
        for q in list(block):
            if q.users == 0: block.remove(q)
print('RESULT triangles', sum(tri_count(o) for o in O.values()), len(O), 'meshes, materials', [m.name for m in bpy.data.materials], 'images', [(i.name, i.size[0]) for i in bpy.data.images])
export.no_paths(); bpy.ops.wm.save_as_mainfile(filepath=ROOT + '/ice-cream-truck.blend', compress=True); export.run(); print('RESULT saved %ds' % (time.time() - t0))
