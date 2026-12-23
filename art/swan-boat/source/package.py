"""Bakes the paint and writes swan-boat.blend and swan-boat.glb.   python3 package.py [draft]"""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place import *
from racks import RACKS, rack
import export
k = 4 if 'draft' in sys.argv else 1; t0 = time.time(); bpy.context.preferences.filepaths.save_version = 0
s = reset(); A, R = parts(); body = tree(A['Body']); L = {n: rack(n, body) for n in RACKS}
# the wheel's lettering is projected where the front wheel stands, and the lids, wings and wheels are painted once and copied afterwards
R['Wheel'].location = (WX, -AY, WR); A['Neck_3']['texel'] = 1.6; A['Beak']['texel'] = 1.4; A['Lid']['texel'] = 1.4; bpy.context.view_layer.update()
say = lambda t: print('RESULT %s %ds' % (t, time.time() - t0), flush=True)
bake_atlas('Swan_Body', list(A.values()), 4096 // k, 12); say('baked body'); bake_atlas('Swan_Running', list(R.values()), 2048 // k, 12); say('baked running gear'); bake_atlas('Swan_Racks', list(L.values()), 1024 // k, 12); say('baked racks')
for m in bpy.data.materials: m.name = m.name.replace(' | atlas', '')
for o in list(bpy.data.objects):
    if o.name.startswith('PROJ_'): bpy.data.objects.remove(o)
R['Wheel'].location = (0, 0, 0)
for o in [*A.values(), *R.values()]:
    if 'texel' in o: del o['texel']
O = place(A, R); c = bpy.data.collections.new('SWAN BOAT'); s.collection.children.link(c); root = bpy.data.objects.new('Swan', None); root.empty_display_size = .5; c.objects.link(root)
for n, o in [*O.items(), *L.items()]:
    for q in list(o.users_collection): q.objects.unlink(o)
    c.objects.link(o); o.name = n if n in O else 'Rack_' + n
for n, o in O.items():
    o.parent = O[UNDER[n]] if n in UNDER else root
    if n.startswith('Wheel'): o['radius_m'] = WR
for n, o in L.items(): o.parent = root; o['note'] = 'only shown while a weapon stands on it, see places.json'
pose(O)


def spot(n, p, rz=0, parent=root, size=.2):
    e = bpy.data.objects.new(n, None); c.objects.link(e); e.empty_display_size = size; e.empty_display_type = 'ARROWS'; e.parent = parent; e.location = p; e.rotation_euler.z = radians(rz)


spot('Spot_Driver', C, 0, root, .3); spot('Spot_Aerial', AERIAL); spot('Spot_Beak', TIP - N3, 0, O['Neck_3'])
for me in bpy.data.meshes: me.name = me.name.split('.')[0]
for _ in range(2):
    for block in (bpy.data.meshes, bpy.data.materials, bpy.data.images, bpy.data.objects):
        for q in list(block):
            if q.users == 0: block.remove(q)
for f in list(bpy.data.fonts): bpy.data.fonts.remove(f)
for l in list(bpy.data.libraries): bpy.data.libraries.remove(l)
for i in bpy.data.images:
    if not i.packed_file: i.pack()
print('RESULT triangles', sum(tri_count(o) for o in O.values()), 'and racks', sum(tri_count(o) for o in L.values()), 'meshes', len(O), '+', len(L), 'materials', [m.name for m in bpy.data.materials], 'images', [(i.name, i.size[0]) for i in bpy.data.images])
for o in L.values(): o.hide_render = True; o.hide_set(True)
export.no_paths(); s.render.filepath = '//'; bpy.ops.wm.save_as_mainfile(filepath=ROOT + '/swan-boat.blend', compress=True); export.run(); say('saved')
