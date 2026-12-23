"""Finishes the two Redwater bosses. blender -b -P redwater.py -- shark|kite bake [atlas size]
blender -b -P redwater.py -- shark|kite rig      merges the parts by damage step, makes clips, light versions, .blend and .glb"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tools import *
import anim
WHICH, STEP = ARGS[:2]; RAW, NAME, PRE, RIG, FIRST, LESS = dict(shark=('shark-raw', 'shark-rider', 'SR', 'SR_Rig', 'Swim', (.42, .13)), kite=('kite-raw', 'kite-captain', 'KC', 'KC_Rig', 'Fly', (.42, .13)))[WHICH]
bpy.ops.wm.open_mainfile(filepath=WORK + ('/%s.blend' % RAW if STEP == 'bake' else '/%s-baked.blend' % NAME)); quick_clear(); S = bpy.context.scene; S.render.fps = 30; obs = [o for o in D.objects if o.name.startswith(PRE + '_S')]; model = __import__(WHICH)
if 'SR_S0123_Reins' in D.objects: D.objects['SR_S0123_Reins'].name = 'SR_S012_Reins'       # she lets go of them when she's beaten
if STEP == 'bake':
    for o in obs: o.hide_render = False; o['texel'] = next((k for n, k in model.TEXEL if n in o.name), 1)
    bake_atlas(NAME, obs, int(ARGS[2]) if len(ARGS) > 2 else 4096, 12)
    for o in obs: del o['texel']
    bpy.ops.wm.save_as_mainfile(filepath=WORK + '/%s-baked.blend' % NAME); sys.exit()
names = dict(shark=['SR_S012_J_Grin'], kite=[])[WHICH]       # small shape fixes made after the bake: same points, new places
if names:
    with D.libraries.load(WORK + '/%s.blend' % RAW) as (a, b): b.objects = list(names)
    for n, r in zip(names, b.objects):
        o = D.objects[n]; assert len(o.data.vertices) == len(r.data.vertices), n; c = coords(r); print('REFIT', n, 'moved up to %.3f m' % np.abs(c - coords(o)).max()); o.data.vertices.foreach_set('co', c.ravel()); o.data.update()
    D.batch_remove([r for r in b.objects])
clips = __import__(WHICH + '_anim').clips; code = lambda o: o.name.split('_')[1]; full = []
groups = {}; [groups.setdefault(code(o), []).append(o) for o in obs]
for c in sorted(groups): full.append(join('%s_%s_LOD0' % (PRE, c), groups[c]))
light = [[lighter(o, o.name[:-1] + str(k + 1), max(40, int(tri_count(o) * r))) for o in full] for k, r in enumerate(LESS)]
arm = rig(RIG, model.BONES, full + light[0] + light[1]); clips(arm); col = D.collections.new(NAME); S.collection.children.link(col)
for o in [arm] + full + light[0] + light[1]:
    for q in list(o.users_collection): q.objects.unlink(o)
    col.objects.link(o)
    if o is not arm: o['damage_steps'] = code(o)[1:]
arm['forward'] = '-Y'; arm['scale'] = '1 unit = 1 m'; S.frame_start, S.frame_end = 1, 1 + max(int(t.strips[0].frame_end) for t in arm.animation_data.nla_tracks); D.orphans_purge(do_recursive=True)
export(ROOT + '/%s.glb' % NAME, [arm] + full); [export(ROOT + '/%s-lod%d.glb' % (NAME, k + 1), [arm] + l, False, 'NONE') for k, l in enumerate(light)]       # they use the full model's material
for pb in arm.pose.bones: pb.matrix_basis = Matrix()
anim.use(arm, FIRST, 1)
for o in full + light[0] + light[1]: v = '0' in code(o) and o in full; o.hide_render = not v; o.hide_set(not v)
bpy.ops.file.pack_all(); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=ROOT + '/%s.blend' % NAME, compress=True)
for k in range(4): print('STATE', k, [sum(tri_count(o) for o in l if str(k) in code(o)) for l in [full] + light], 'meshes', sum(str(k) in code(o) for o in full))
print('BONES', len(arm.data.bones), 'IMAGES', [(i.name, tuple(i.size)) for i in D.images if i.type == 'IMAGE'], 'MATERIALS', sorted({m.name for o in full for m in o.data.materials}))
