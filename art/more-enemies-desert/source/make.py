"""Builds one enemy: shapes, one baked picture, distance versions, and the coast's own skeleton with its clips. Bake and save happen in one run, so picture and layout always belong together.
blender -b -P make.py -- small|kite|carrier [raw]      raw skips the bake and saves work/<name>-raw.blend"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import coast
from kit import *
a = sys.argv[sys.argv.index('--') + 1:]; which = a[0]; raw = 'raw' in a; T0 = time.time(); S = reset(); coast.pictures(); E = __import__({'kite': 'vulture', 'carrier': 'cactus'}.get(which, which)).ENEMY; name = E['name']
old = os.path.join(coast.COAST, name + '.blend')
with bpy.data.libraries.load(old) as (x, y): y.objects = [n for n in x.objects if '_LOD' in n]
LIMIT = [tri_count(next(o for o in y.objects if o.name.endswith('_LOD%d' % i))) for i in range(3)]; [bpy.data.objects.remove(o) for o in y.objects]; bpy.data.orphans_purge(do_recursive=True); coast.pictures()
ob = coast.hidden(E['build']()).build(name + '_LOD0', E['bones']); print('BOUNDS', [round(min(v.co[i] for v in ob.data.vertices), 2) for i in range(3)], [round(max(v.co[i] for v in ob.data.vertices), 2) for i in range(3)], 'TRIS', tri_count(ob), 'LIMIT', LIMIT)
if not raw:
    assert tri_count(ob) <= LIMIT[0]; bake(ob, name + '-desert', E['size'], 24, E.get('looks'))
lods = [ob] + ([] if raw else [simpler(ob, '%s_LOD%d' % (name, i), LIMIT[i] / 1.02) for i in (1, 2)])
with bpy.data.libraries.load(old) as (x, y): y.objects = [name]
arm = y.objects[0]; S.collection.objects.link(arm); assert arm.name == name
for t in arm.animation_data.nla_tracks: t.strips[0].action.use_fake_user = True
assert {b.name for b in arm.data.bones} == set(E['bones'])
for o in lods: bind(o, arm)
S.render.fps = 30; S.frame_start = 1; use(arm, E['opens'], 1); S.frame_end = int(arm.animation_data.nla_tracks[E['opens']].strips[0].frame_end) - 1
for o in lods[1:]: o.hide_render = True; o.hide_set(True)
for c in [o for o in bpy.data.objects if o not in lods + [arm]]: bpy.data.objects.remove(c)
bpy.data.orphans_purge(do_recursive=True); bpy.context.preferences.filepaths.save_version = 0
for i in bpy.data.images:
    if i.packed_file: i.filepath_raw = '//source/maps/' + i.name + '.png'; [q.__setattr__('filepath', i.filepath_raw) for q in i.packed_files]
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(WORK, name + '-raw.blend') if raw else os.path.join(ROOT, name + '-desert.blend'), compress=not raw); print('DONE', which, round(time.time() - T0, 1), 's', flush=True)
