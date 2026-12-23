"""Bakes the paint and writes stretch-limo.blend and red-carpet.blend with their GLBs.   package.py [draft]"""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place import *
import carpet, export
a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; k = 4 if 'draft' in a else 1; t0 = time.time(); bpy.context.preferences.filepaths.save_version = 0; tell = lambda *q: print('RESULT', *q, '%ds' % (time.time() - t0), flush=True)
s = reset(); A, R = parts(); guests = R.pop('Guests'); tell('built')
for o, q in ((A['Cockpit'], .85), (A['Plant'], 1.25), (A['Famous'], 1.2), (A['Flag'], 1.2), (R['Link'], .8), (R['Shaft'], .7)): o['texel'] = q
R['Wheel'].location = (WX, -AY, WR); bpy.context.view_layer.update()          # the sidewall lettering is projected here
bake_atlas('Limo_Body', list(A.values()), 4096 // k, 12); tell('baked body')
bake_atlas('Limo_Running', list(R.values()), 2048 // k, 12); tell('baked running gear')
bake_atlas('Limo_Guests', [guests], 1024 // k, 12); tell('baked guests')
for m in bpy.data.materials: m.name = m.name.replace(' | atlas', '')
for o in list(bpy.data.objects):
    if o.name.startswith('PROJ_'): bpy.data.objects.remove(o)
R['Wheel'].location = (0, 0, 0)
for o in [*A.values(), *R.values()]:
    if 'texel' in o: del o['texel']
R['Guests'] = guests; O, guests = place(A, R)


def into(name, obs):
    c = bpy.data.collections.new(name); s.collection.children.link(c)
    for o in obs:
        for q in list(o.users_collection): q.objects.unlink(o)
        c.objects.link(o)
    return c


def lighter(o, tag, ratio):
    """A copy with fewer triangles that wears the same paint."""
    q = bpy.data.objects.new(o.name + tag, o.data.copy()); s.collection.objects.link(q); q.shape_key_clear() if q.data.shape_keys else None
    n = tri_count(q); d = q.modifiers.new('d', 'DECIMATE'); d.ratio = max(ratio, 24 / n); bake_mods(q); q.data.name = q.name
    if q.data.has_custom_normals: q.data.normals_split_custom_set([(0, 0, 0)] * len(q.data.loops))
    q.data.shade_smooth(); q.data.set_sharp_from_angle(angle=radians(50)); q.matrix_world = o.matrix_world; return q


def clean():
    for me in bpy.data.meshes: me.name = me.name.split('.')[0]
    for _ in range(3):
        for block in (bpy.data.meshes, bpy.data.materials, bpy.data.images, bpy.data.objects, bpy.data.collections):
            for q in list(block):
                if q.users == 0: block.remove(q)
    for i in bpy.data.images:
        if not i.packed_file: i.pack()


root = bpy.data.objects.new('Limo', None); root.empty_display_size = .5; c = into('STRETCH LIMO', [*O.values(), root])
for n, o in O.items(): o.name = n; o.parent = O[UNDER[n]] if n in UNDER else root
for n, o in O.items():
    if n.startswith('Wheel'): o['radius_m'] = WR
pose(O)
for n, p in (('Spot_Driver', C), ('Spot_Aerial', AERIAL + Z * .06)): e = bpy.data.objects.new(n, None); c.objects.link(e); e.empty_display_size = .25; e.empty_display_type = 'ARROWS'; e.parent = root; e.location = p
HIDDEN = ('Spring', 'Shock', 'Link', 'Shaft', 'Caliper', 'Axle'); light = {}; count = {}
for tag, table in (('_LOD1', dict(Body=.34, Cockpit=.30, Wheel=.42, TubWater=.35, Famous=.30, Plant=.42, Flag=.45, CarpetRoll=.5, Axle=.35, Caliper=.4, Spring=.35)), ('_LOD2', dict(Body=.085, Cockpit=.06, Wheel=.12, TubWater=.07, Famous=.08, Plant=.13, Flag=.14, CarpetRoll=.14))):
    made = {}
    for n, o in O.items():
        k_ = n.split('_')[0]
        if tag == '_LOD2' and n.startswith(HIDDEN) or k_ not in table: continue
        key = o.data.name
        if key in made: q = bpy.data.objects.new(n + tag, made[key]); s.collection.objects.link(q); q.matrix_world = o.matrix_world
        else: q = lighter(o, tag, table[k_]); made[key] = q.data
        light[n + tag] = q; count[tag] = count.get(tag, 0) + tri_count(q)
into('STRETCH LIMO LODS', light.values()); bpy.context.view_layer.layer_collection.children['STRETCH LIMO LODS'].exclude = True
X_ = carpet.build(guests); into('RED CARPET', X_.values())
tell('triangles', sum(tri_count(o) for o in O.values()), 'in', len(O), 'meshes, lighter', count, 'carpet', {n: tri_count(o) for n, o in X_.items()})
# the limo without the carpet, then the carpet without the limo
keep = ROOT + '/work/both.blend'; clean(); bpy.ops.wm.save_as_mainfile(filepath=keep, compress=False)
for name, gone in (('stretch-limo', ('RED CARPET',)), ('red-carpet', ('STRETCH LIMO', 'STRETCH LIMO LODS'))):
    bpy.ops.wm.open_mainfile(filepath=keep)
    for g in gone:
        for o in list(bpy.data.collections[g].all_objects): bpy.data.objects.remove(o)
        bpy.data.collections.remove(bpy.data.collections[g])
    clean(); print('RESULT', name, [m.name for m in bpy.data.materials], [(i.name, i.size[0]) for i in bpy.data.images])
    export.no_paths(); bpy.ops.wm.save_as_mainfile(filepath=ROOT + '/%s.blend' % name, compress=True); export.run(); tell('saved', name)
