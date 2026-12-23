"""Builds one enemy. blender -b -P make.py -- small|carrier|hunter|kite bake   shapes, UVs and pictures into work/ (the slow part)
blender -b -P make.py -- small|carrier|hunter|kite rig    skeleton, clips, distance versions, <name>.blend and the .glb files
Add raw to rig for a fast unbaked test."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import export
a = sys.argv[sys.argv.index('--') + 1:]; which, step = a[:2]; T0 = time.time(); raw = 'raw' in a
E = __import__({'small': 'kids'}.get(which, which)).ENEMY; name = E['name']; baked = os.path.join(WORK, name + '-baked.blend')
if step == 'bake' or raw:
    S = reset(); ob = E['build']().build(name + '_LOD0', E['bones']); print('BOUNDS', [round(min(v.co[i] for v in ob.data.vertices), 2) for i in range(3)], [round(max(v.co[i] for v in ob.data.vertices), 2) for i in range(3)])
    if not raw: bake(ob, name, E['size'], 24, E.get('looks')); bpy.ops.wm.save_as_mainfile(filepath=baked)
else: bpy.ops.wm.open_mainfile(filepath=baked); S = bpy.context.scene; ob = bpy.data.objects[name + '_LOD0']
if step == 'rig':
    S.render.fps = 30; S.unit_settings.system = 'METRIC'; lods = [ob] + ([] if raw else [simpler(ob, '%s_LOD%d' % (name, i + 1), n) for i, n in enumerate(E['lods'])]); arm = skeleton(name, E['bones'])
    for o in lods: bind(o, arm)
    skin_from(ob); E['clips'](arm); S.frame_start = 1; S.frame_end = 30; use(arm, E['opens'], 1); S.frame_end = int(next(t for t in arm.animation_data.nla_tracks if t.name == E['opens']).strips[0].frame_end) - 1
    for o in lods[1:]: o.hide_render = True; o.hide_set(True)
    if raw: bpy.ops.wm.save_as_mainfile(filepath=os.path.join(WORK, name + '-raw.blend'))
    else:
        bpy.context.preferences.filepaths.save_version = 0; p = os.path.join(ROOT, name + '.blend'); bpy.ops.wm.save_as_mainfile(filepath=p, compress=True); export.run(p)
print('DONE', which, step, round(time.time() - T0, 1), 's', flush=True)
