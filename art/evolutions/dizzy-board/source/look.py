"""Small check pictures straight from the build scripts: python look.py <file> <piece> <clip> <frame:azimuth:height[:zoom[:x:y:z]]> ... -> work/look.png

SIZE and AT (x,y,z) set the view in metres and its middle.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); FILE, PIECE, CLIP, JOBS = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:]
exec(open(HERE + '/kit.py', encoding='utf8').read())
exec(open(HERE + '/%s.py' % FILE, encoding='utf8').read())
S = begin(); collection(PIECE); r = globals()[PIECE]()
rig = next((o for o in r.children_recursive if o.type == 'ARMATURE'), None)
if rig:
    for t in rig.animation_data.nla_tracks: t.mute = t.name != CLIP
for o in bpy.data.objects:
    if o.type == 'MESH': print('OUT', o.name, tris(o), 'triangles', len(rig.data.bones) if rig else 0, 'bones')


def sun(e, c, turn_, soft):
    l = bpy.data.lights.new('L', 'SUN'); l.energy = e; l.color = c; l.angle = soft; o = bpy.data.objects.new('L', l); S.collection.objects.link(o); o.rotation_euler = [radians(a) for a in turn_]


sun(4, (1, .94, .84), (46, 0, -34), .3); sun(1.3, (.75, .88, 1), (58, 0, 55), .3); sun(2.6, (.8, .95, 1), (-62, 0, 20), .3)
S.world.use_nodes = True; w = S.world.node_tree.nodes['Background']; w.inputs[0].default_value = (.6, .78, 1, 1); w.inputs[1].default_value = .7
size, at_, low = float(os.getenv('SIZE', '7')), [float(v) for v in os.getenv('AT', '0,0,0').split(',')], float(os.getenv('FLOOR', '-2'))
g = bpy.data.meshes.new('floor'); g.from_pydata([(-90, -90, low), (90, -90, low), (90, 90, low), (-90, 90, low)], [], [(0, 1, 2, 3)]); fl = bpy.data.objects.new('floor', g); S.collection.objects.link(fl)
m = bpy.data.materials.new('floor'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.42, .36, .20, 1); m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .9; g.materials.append(m)
px = int(os.getenv('PX', '460')); S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.samples = int(os.getenv('SPP', '8')); S.cycles.use_denoising = True; S.cycles.max_bounces = 3; S.render.use_persistent_data = True
S.render.resolution_x = S.render.resolution_y = px; S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.view_settings.exposure = -.1
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); S.collection.objects.link(cam); S.camera = cam; cam.data.lens = 60; cam.data.clip_end = 500
OUT = os.getenv('OUT', ROOT + '/work'); os.makedirs(OUT, exist_ok=True); files = []
for k, j in enumerate(JOBS):
    q = [float(a) for a in j.split(':')]; S.frame_set(int(q[0])); a, e = radians(q[1]), radians(q[2]); zoom = q[3] if len(q) > 3 else 1; mid = V(q[4:7]) if len(q) > 6 else V(at_)
    v = V((sin(a) * cos(e), -cos(a) * cos(e), sin(e))); cam.location = mid + v * size / zoom * 1.9; cam.rotation_euler = (-v).to_track_quat('-Z', 'Y').to_euler()
    S.render.filepath = OUT + '/look_%d.png' % k; bpy.ops.render.render(write_still=True); files.append(S.render.filepath)
from PIL import Image
sheet_ = Image.new('RGB', (px * min(4, len(files)), px * ((len(files) + 3) // 4)))
for k, f in enumerate(files): sheet_.paste(Image.open(f).convert('RGB'), (k % 4 * px, k // 4 * px))
sheet_.save(OUT + '/look.png')
