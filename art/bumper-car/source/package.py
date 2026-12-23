"""Bakes the paint, makes the lighter versions and writes bumper-car.blend and work/export/bumper-car.glb.   package.py [draft]"""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place import *
import export
a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; k = 4 if 'draft' in a else 1; t0 = time.time(); bpy.context.preferences.filepaths.save_version = 0; out = ROOT + ('/work/draft.blend' if k > 1 else '/bumper-car.blend')
s = reset(); A, R = parts(); A['Cockpit']['texel'] = .85
for n, o in R.items():
    if n.startswith('Rack_'): o['texel'] = .7
R['Wheel'].location = R['Caliper'].location = (WX, -AY, WR); bpy.context.view_layer.update()          # the sidewall lettering is projected here
bake_atlas('Bumper_Body', list(A.values()), 4096 // k, 12); print('RESULT baked body %ds' % (time.time() - t0), flush=True)
bake_atlas('Bumper_Running', list(R.values()), 2048 // k, 12); print('RESULT baked running gear %ds' % (time.time() - t0), flush=True)
for m in bpy.data.materials: m.name = m.name.replace(' | atlas', '')
for o in list(bpy.data.objects):
    if o.name.startswith('PROJ_'): bpy.data.objects.remove(o)
R['Wheel'].location = R['Caliper'].location = (0, 0, 0)
for o in [*A.values(), *R.values()]:
    if 'texel' in o: del o['texel']
O = place(A, R); c = bpy.data.collections.new('BUMPER CAR'); s.collection.children.link(c); root = bpy.data.objects.new('Bumper', None); root.empty_display_size = .5; c.objects.link(root)
for n, o in O.items():
    for q in list(o.users_collection): q.objects.unlink(o)
    c.objects.link(o); o.name = n
for n, o in O.items():
    o.parent = O[UNDER[n]] if n in UNDER else root
    if n.startswith('Wheel'): o['radius_m'] = WR
pose(O)


def spot(n, p, parent=root, size=.2): e = bpy.data.objects.new(n, None); c.objects.link(e); e.empty_display_size = size; e.empty_display_type = 'ARROWS'; e.parent = parent; e.location = p


spot('Spot_Driver', C, size=.3); spot('PoleTip', TIP + Y * .02 - JOINT, O['PoleTop']); spot('Spot_Aerial', (-.735, .66, 1.045))
# lighter versions of every part, with the same names, origins and paint
for lod, keep in ((1, .42), (2, .13)):
    cl = bpy.data.collections.new('BUMPER CAR LOD%d' % lod); s.collection.children.link(cl); made = {}; total = 0
    for n, o in O.items():
        me = o.data
        if me.name not in made:
            q = bpy.data.objects.new('x', me.copy()); s.collection.objects.link(q)
            if q.data.shape_keys: q.shape_key_clear()
            r = keep if tri_count(q) > 700 else max(keep, .3); d = q.modifiers.new('d', 'DECIMATE'); d.ratio = r; bake_mods(q); q.data.name = me.name + '_LOD%d' % lod; made[me.name] = q.data; bpy.data.objects.remove(q)
        q = bpy.data.objects.new('%s_LOD%d' % (n, lod), made[me.name]); cl.objects.link(q); q.matrix_world = o.matrix_world
        if n == 'Ring': ring_keys(q)
        if not n.startswith('Rack_'): total += tri_count(q)
    for q in cl.objects: q.hide_render = True; q.hide_set(True)
    print('RESULT LOD%d triangles without racks' % lod, total)
for me in bpy.data.meshes: me.name = me.name.split('.')[0]
for _ in range(2):
    for block in (bpy.data.meshes, bpy.data.materials, bpy.data.images, bpy.data.objects):
        for q in list(block):
            if q.users == 0: block.remove(q)
for i in bpy.data.images:
    if not i.packed_file: i.pack()
print('RESULT triangles', sum(tri_count(o) for n, o in O.items() if not n.startswith('Rack_')), 'and racks', sum(tri_count(o) for n, o in O.items() if n.startswith('Rack_')), 'materials', [m.name for m in bpy.data.materials], 'images', [(i.name, i.size[0]) for i in bpy.data.images])
export.no_paths(); bpy.ops.wm.save_as_mainfile(filepath=out, compress=True); print('RESULT saved %ds, %d MB' % (time.time() - t0, os.path.getsize(out) // 1048576))
if k == 1: export.run()
