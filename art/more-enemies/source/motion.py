"""Contact sheets of the clips, drawn in a second. blender -b -P motion.py -- small-surfer[-raw] [clip,clip] [frames per clip] [angle]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
a = sys.argv[sys.argv.index('--') + 1:]; n = a[0]; raw = n.endswith('-raw'); bpy.ops.wm.open_mainfile(filepath=os.path.join(WORK if raw else ROOT, n + '.blend')); arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); S = bpy.context.scene
want = a[1].split(',') if len(a) > 1 and a[1] != 'all' else [t.name for t in arm.animation_data.nla_tracks]; N = int(a[2]) if len(a) > 2 else 8; ang = float(a[3]) if len(a) > 3 else -40
obs = [o for o in S.objects if o.type == 'MESH' and not o.hide_render]; o = obs[0]; h = max((v.co.z for v in o.data.vertices)); w = max(v.co.length for v in o.data.vertices); me = bpy.data.meshes.new('floor'); r = w * 3; me.from_pydata([(-r, -r, 0), (r, -r, 0), (r, r, 0), (-r, r, 0)], [], [(0, 1, 2, 3)]); g = bpy.data.objects.new('floor', me); S.collection.objects.link(g); fm = bpy.data.materials.new('floor'); fm.diffuse_color = (.6, .42, .25, 1); me.materials.append(fm); fm.use_nodes = True; fm.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.6, .42, .25, 1)
for c in want:
    e = next(t for t in arm.animation_data.nla_tracks if t.name == c).strips[0].frame_end
    for i in range(N):
        use(arm, c, round(1 + (e - 1) * i / (N - 1))); dg = bpy.context.evaluated_depsgraph_get(); ev = o.evaluated_get(dg); low = min((ev.matrix_world @ v.co).z for v in ev.data.vertices); print('LOW', c, S.frame_current, round(low, 3))
        t = V((0, 0, h * .55)); look(WORK + '/m-%s-%02d.png' % (c, i), t + V((sin(radians(ang)), -cos(radians(ang)), .22)) * w * 2.4, t, 50, (360, 360), 'MATERIAL' if raw else 'TEXTURE')
