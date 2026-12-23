"""Every face straight from the front, up close and from 10 metres. blender -b -P faces.py -- file.blend out-name mesh,mesh [close|far|both]"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stage import *
a = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.open_mainfile(filepath=os.path.abspath(a[0])); S = bpy.context.scene; how = a[3] if len(a) > 3 else 'both'; arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); arm.animation_data and setattr(arm.animation_data, 'action', None)
for t in (arm.animation_data.nla_tracks if arm.animation_data else ()): t.mute = True
for b in arm.pose.bones: b.matrix_basis = Matrix()
names = a[2].split(','); W = 1.0 if 'breaker' in a[0] else .74; obs = []
for o in bpy.data.objects: o.hide_render = True
for n in names: o = bpy.data.objects[n]; o.hide_set(False); o.hide_viewport = False
bpy.context.view_layer.update()
for i, n in enumerate(names): obs.append(put(freeze(bpy.data.objects[n]), ((i - (len(names) - 1) / 2) * W, 0, 0)))
plain(); gpu(S, 48); z = 2.12 if 'breaker' in a[0] else 1.5; w = W * len(names)
if how != 'far': c = aim((0, -9, z), (0, 0, z), 85); c.data.type = 'ORTHO'; c.data.ortho_scale = w; shoot(ROOT + '/work/%s-close.png' % a[1], (int(620 * len(names)), 620) if len(names) > 1 else (1000, 1000))
if how != 'close': 
    for i, o in enumerate(obs): o.location.x = (i - (len(names) - 1) / 2) * (2.6 if 'breaker' in a[0] else 1.6)
    c = aim((0, -10, 1.6), (0, 0, 1.15), 50); c.data.type = 'PERSP'; c.data.sensor_width = 36; shoot(ROOT + '/work/%s-far.png' % a[1], (1600, 600))
