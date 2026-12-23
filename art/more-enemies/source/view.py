"""Small lit check pictures. blender -b -P view.py -- <name> <clip> <frame> <angles, comma> [size] [looks a,b,c | lod] [zoom] [height 0-1]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
a = sys.argv[sys.argv.index('--') + 1:] + [''] * 8; n, c, f = a[0], a[1], float(a[2]); bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT, n + '.blend')); S = bpy.context.scene; arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); use(arm, c, f)
L = [bpy.data.objects['%s_LOD%d' % (n, i)] for i in range(3)]; o = L[0]; mode = a[5]; W0 = max(v.co.length for v in o.data.vertices); H = max(v.co.z for v in o.data.vertices)
def put(ob, x, m=None):
    dg = bpy.context.evaluated_depsgraph_get(); ob.hide_set(False); ob.hide_viewport = False; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), depsgraph=dg); q = bpy.data.objects.new('P', me); S.collection.objects.link(q); q.location.x = x
    if m: me.materials.clear(); me.materials.append(m)
ms = [None] if not mode else [bpy.data.materials[n], bpy.data.materials[n + '-b'], bpy.data.materials[n + '-c']] if mode == 'looks' else L
for i, m in enumerate(ms): x = (i - (len(ms) - 1) / 2) * W0 * (1.0 if n == 'small-surfer' else 1.6); put(m if mode == 'lod' else o, x, m if mode == 'looks' else None)
for q in L: q.hide_render = True
gpu(S, 40); S.cycles.use_denoising = True; S.cycles.max_bounces = 4; S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.view_settings.exposure = -.1
w = bpy.data.worlds.new('W'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.5, .72, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .75
l = bpy.data.lights.new('sun', 'SUN'); l.energy = 4.2; l.angle = .06; l.color = (1, .9, .76); s = bpy.data.objects.new('sun', l); S.collection.objects.link(s)
me = bpy.data.meshes.new('fl'); me.from_pydata([(-90, -90, 0), (90, -90, 0), (90, 90, 0), (-90, 90, 0)], [], [(0, 1, 2, 3)]); g = bpy.data.objects.new('fl', me); S.collection.objects.link(g); m = bpy.data.materials.new('sand'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs[0].default_value = rgb('d8b183'); m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .9; me.materials.append(m)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); S.collection.objects.link(cam); S.camera = cam; cam.data.lens = 55; px = int(a[4] or 600); z = float(a[6] or 1); S.render.resolution_x = int(px * (1.6 if mode else 1)); S.render.resolution_y = px; S.render.resolution_percentage = 100
for k, ang in enumerate(a[3].split(',')):
    r = radians(float(ang)); t = V((0, 0, H * float(a[7] or .5))); p = t + V((sin(r), -cos(r), .2)) * W0 * (4 if mode else 2.5) / z; cam.location = p; cam.rotation_euler = (t - p).to_track_quat('-Z', 'Y').to_euler(); s.rotation_euler = (.85, .1, r - .6 + .2); S.render.filepath = WORK + '/v%d.png' % k; bpy.ops.render.render(write_still=True)
