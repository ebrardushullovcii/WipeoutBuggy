"""Bakes the paint and writes lawnmower.blend and lawnmower.glb.   package.py [draft]"""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place import *
import export, lods
k = 4 if 'draft' in ARGS else 1; t0 = time.time(); bpy.context.preferences.filepaths.save_version = 0
s = reset(); A, R = parts()
for o, q in ((A['Cockpit'], .8), (A['Deck'], .8), (R['WheelF'], .9), (R['Blades'], .7), (R['CaliperF'], .6), (R['CaliperR'], .6)): o['texel'] = q
R['WheelF'].location = (FX, FY, FR); R['WheelR'].location = (RX, RY, RR); R['Blades'].location = BLADE; bpy.context.view_layer.update()      # the sidewall lettering is projected here
bake_atlas('Mower_Body', list(A.values()), 4096 // k, 12); print('RESULT baked body %ds' % (time.time() - t0), flush=True)
bake_atlas('Mower_Running', list(R.values()), 2048 // k, 12); print('RESULT baked running gear %ds' % (time.time() - t0), flush=True)
for m in bpy.data.materials: m.name = m.name.replace(' | atlas', '')
for o in list(bpy.data.objects):
    if o.name.startswith('PROJ_'): bpy.data.objects.remove(o)
for o in [*A.values(), *R.values()]:
    if o in R.values(): o.location = (0, 0, 0)
    if 'texel' in o: del o['texel']
O = place(A, R); c = bpy.data.collections.new('LAWNMOWER'); s.collection.children.link(c); far = {}
for l in lods.SHARE: far[l] = bpy.data.collections.new('LAWNMOWER_LOD%d' % l); s.collection.children.link(far[l])
root = bpy.data.objects.new('Mower', None); root.empty_display_size = .5; c.objects.link(root)
for n, o in O.items():
    for q in list(o.users_collection): q.objects.unlink(o)
    c.objects.link(o); M = o.matrix_world.copy(); o.parent = root; o.matrix_world = M; o.name = n
    if n.startswith('Wheel'): o['radius_m'] = FR if n[6] == 'F' else RR
e = bpy.data.objects.new('Spot_Driver', None); c.objects.link(e); e.parent = root; e.location = C; e.empty_display_size = .3
for n, (at, turn) in SPOTS.items():
    e = bpy.data.objects.new('Spot_' + n, None); c.objects.link(e); e.parent = root; e.location = at; e.rotation_euler.z = radians(turn); e.empty_display_size = .15; e.empty_display_type = 'ARROWS'
bpy.context.view_layer.update()
for o in O.values(): o.data.name = o.data.name.split('.')[0]
light = lods.make(O, lambda o: far[int(o.name[-1])].objects.link(o), root)
for q in far.values(): q.hide_render = q.hide_viewport = True
for me in bpy.data.meshes: me.name = me.name.split('.')[0]
for _ in range(2):
  for block in (bpy.data.meshes, bpy.data.materials, bpy.data.images, bpy.data.objects):
    for q in list(block):
        if q.users == 0: block.remove(q)
print('RESULT triangles', sum(tri_count(o) for o in O.values()), 'lighter', light, 'materials', [m.name for m in bpy.data.materials], 'images', [(i.name, i.size[0]) for i in bpy.data.images])
for o in bpy.data.objects:
    if 'vehicle' in o: del o['vehicle']                    # the borrowed cockpit's old name
export.no_paths(); bpy.ops.wm.save_as_mainfile(filepath=ROOT + '/lawnmower.blend', compress=True); export.run(); print('RESULT saved %ds, %.1f MB' % (time.time() - t0, os.path.getsize(ROOT + '/lawnmower.blend') / 1e6))
