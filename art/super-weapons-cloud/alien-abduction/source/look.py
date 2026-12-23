"""Small check pictures straight from the build scripts: python look.py <piece> <clip> <frame:azimuth:height[:zoom[:x:y:z]]> ... -> work/look.png"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); WHICH, CLIP, JOBS = sys.argv[1], sys.argv[2], sys.argv[3:]
exec(open(HERE + '/kit.py', encoding='utf8').read())
exec(open(HERE + '/%s.py' % WHICH, encoding='utf8').read())
S = begin(); collection(WHICH); r = globals()[WHICH](); rig = next(o for o in r.children_recursive if o.type == 'ARMATURE')
for t in rig.animation_data.nla_tracks: t.mute = t.name != CLIP
for o in bpy.data.objects:
    if o.type == 'MESH': print('OUT', o.name, tris(o), 'triangles', len(rig.data.bones), 'bones')


def sun(e, c, turn_, soft):
    l = bpy.data.lights.new('L', 'SUN'); l.energy = e; l.color = c; l.angle = soft; o = bpy.data.objects.new('L', l); S.collection.objects.link(o); o.rotation_euler = [radians(a) for a in turn_]


sun(4, (1, .94, .84), (46, 0, -34), .3); sun(1.3, (.75, .88, 1), (58, 0, 55), .3); sun(2.6, (.8, .95, 1), (-62, 0, 20), .3)
S.world.use_nodes = True; w = S.world.node_tree.nodes['Background']; w.inputs[0].default_value = (.6, .78, 1, 1); w.inputs[1].default_value = .7
g = bpy.data.meshes.new('floor'); g.from_pydata([(-90, -90, 0), (90, -90, 0), (90, 90, 0), (-90, 90, 0)], [], [(0, 1, 2, 3)]); fl = bpy.data.objects.new('floor', g); S.collection.objects.link(fl)
m = bpy.data.materials.new('floor'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.42, .36, .20, 1); m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .9; g.materials.append(m)
px = int(os.getenv('PX', '640')); S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.samples = int(os.getenv('SPP', '12')); S.cycles.use_denoising = True; S.cycles.max_bounces = 4
S.render.resolution_x = S.render.resolution_y = px; S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.view_settings.exposure = -.1
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); S.collection.objects.link(cam); S.camera = cam; cam.data.lens = 60; cam.data.clip_end = 500
os.makedirs(ROOT + '/work', exist_ok=True); files = []
middle, size = ((0, 0, 8.2), 19) if WHICH == 'mothership' else ((0, 0, .6), 1.7)
for k, j in enumerate(JOBS):
    q = [float(a) for a in j.split(':')]; S.frame_set(int(q[0])); a, e = radians(q[1]), radians(q[2]); zoom = q[3] if len(q) > 3 else 1; at_ = V(q[4:7]) if len(q) > 6 else V(middle)
    v = V((sin(a) * cos(e), -cos(a) * cos(e), sin(e))); cam.location = at_ + v * size / zoom * 1.9; cam.rotation_euler = (-v).to_track_quat('-Z', 'Y').to_euler()
    S.render.filepath = ROOT + '/work/look_%d.png' % k; bpy.ops.render.render(write_still=True); files.append(S.render.filepath)
from PIL import Image
sheet_ = Image.new('RGB', (px * min(3, len(files)), px * ((len(files) + 2) // 3)))
for k, f in enumerate(files): sheet_.paste(Image.open(f).convert('RGB'), (k % 3 * px, k // 3 * px))
sheet_.save(ROOT + '/work/look.png')
