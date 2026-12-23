"""blender -b -P assemble.py -- van|giant bake [atlas size]   model and bake to work/<name>-baked.blend
blender -b -P assemble.py -- van|giant rig [raw]            rig, animate, save .blend and .glb (raw = quick test, unbaked, into work/)"""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
a = sys.argv[sys.argv.index('--') + 1:]; which, step = a[0], a[1]; T0 = time.time()
import anim
S = __import__(which); pre, name = {'van': ('SV', 'surf-van'), 'giant': ('BG', 'board-giant')}[which]; W = os.path.join(ROOT, 'work', name)
if step == 'bake':
    M, obs = S.make()
    for o in obs:
        n = o.name
        if which == 'van': o['texel'] = {'SV_S23_Body': .6, 'SV_S0123_Chassis': .6, 'SV_S0123_Cabin': .6, 'SV_S3_Foam': .5, 'SV_S0123_Wheel_FL': .8}.get(n, 1.6 if 'Sign' in n or 'Ramp' in n else 1)
        else: o['texel'] = 1.9 if any(k in n for k in ('Eye', 'Head', 'Teeth', 'Lid')) else 1.25 if 'Board_Lower' in n or 'Note' in n else .7 if 'Gull' in n or 'Seaweed' in n else 1
    bake_atlas(name, obs, int(a[2]) if len(a) > 2 else 4096, 12)
    bpy.ops.wm.save_as_mainfile(filepath=W + '-baked.blend')
else:
    raw = 'raw' in a
    bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT, 'work', which + '-raw.blend') if raw else W + '-baked.blend')
    obs = [o for o in bpy.data.objects if o.name.startswith(pre + '_S')]
    if which == 'van':      # 6% smaller than drawn, so it has real room on the bridge
        K = .94
        for me in {o.data for o in obs}: me.transform(Matrix.Scale(K, 4))
        for o in obs: o.location *= K
        anim.SC = K
    if which == 'van': arm = anim.van_rig(obs); anim.van_clips(arm)
    else:
        S.bones(); arm = bpy.data.objects.get('BG_Rig') or S.rig(); import giant_anim; giant_anim.clips(arm)
    s = bpy.context.scene; s.render.fps = 30; s.frame_start, s.frame_end = 1, 121; s.unit_settings.system = 'METRIC'
    c = bpy.data.collections.new(name); s.collection.children.link(c)
    for o in [arm] + obs:
        for q in list(o.users_collection): q.objects.unlink(o)
        c.objects.link(o)
        if 'texel' in o: del o['texel']
        if o is not arm: v = '0' in o.name.split('_')[1]; o.hide_render = not v; o['damage_steps'] = o.name.split('_')[1][1:]
    arm['forward'] = '-Y'; arm['scale'] = '1 unit = 1 m'
    if not raw:
        bpy.data.orphans_purge(do_recursive=True)
        bpy.ops.export_scene.gltf(filepath=os.path.join(ROOT, name + '.glb'), export_format='GLB', export_animations=True, export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_skins=True, export_extras=True, export_rest_position_armature=True, export_yup=True, export_image_format='AUTO')
    for pb in arm.pose.bones: pb.matrix_basis = Matrix()
    anim.use(arm, 'Drive' if which == 'van' else 'Walk', 1)      # opens healthy, playing its basic loop
    for o in obs: o.hide_set('0' not in o.name.split('_')[1])
    bpy.ops.wm.save_as_mainfile(filepath=W + '-test.blend' if raw else os.path.join(ROOT, name + '.blend'), compress=not raw)
    for k in range(4): print('STATE', k, sum(tri_count(o) for o in obs if str(k) in o.name.split('_')[1]))
print('T', step, round(time.time() - T0, 1))
