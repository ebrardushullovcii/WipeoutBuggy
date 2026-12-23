"""Small check pictures. python look.py <folder>/<script> <out name> <columns> <root:clip:frame:azimuth:height:x,y,z:size[:scene]> ...
Roots can be joined with +. scene=1 adds a buggy under the car part."""
import os
import sys

A = sys.argv[1:]
HOME = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', A[0].split('/')[0]); HOME = os.path.normpath(HOME)
exec(open(os.path.join(HOME, 'source', A[0].split('/')[1] + '.py'), encoding='utf8').read())
begin(); build(); S = bpy.context.scene
print('OUT tris', {o.name: tris(o) for o in bpy.data.objects if o.type == 'MESH'})
S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.samples = int(os.getenv('SPP', '10')); S.cycles.use_denoising = True; S.cycles.max_bounces = 3
S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'
S.world.use_nodes = True; w = S.world.node_tree.nodes['Background']; w.inputs[0].default_value = (.6, .78, 1, 1); w.inputs[1].default_value = .7
for r, e in (((46, 0, -34), 3.4), ((-60, 0, 20), 1.5), ((58, 0, 55), 1.)):
    l = bpy.data.lights.new('L', 'SUN'); l.energy = e; l.angle = .2; o = bpy.data.objects.new('L', l); S.collection.objects.link(o); o.rotation_euler = [radians(a) for a in r]
px = int(os.getenv('PX', '460')); cols = int(A[2]); cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); S.collection.objects.link(cam); S.camera = cam; cam.data.type = 'ORTHO'; cam.data.clip_end = 500
S.render.resolution_x = S.render.resolution_y = px; files = []
for k, q in enumerate(A[3:]):
    roots, clipname, f, az, el, target, size = q.split(':')[:7]
    R_ = [bpy.data.objects[n] for n in roots.split('+')]
    for o in bpy.data.objects:
        if o.parent is None and o.type == 'EMPTY': o.location = (0, 0, 0)
    show(R_)
    names = clipname.split('+')
    for o in bpy.data.objects:
        if o.animation_data:
            for t in o.animation_data.nla_tracks: t.mute = t.name not in names
    S.frame_set(int(f)); a, e = radians(float(az)), radians(float(el)); d = V((sin(a) * cos(e), -cos(a) * cos(e), sin(e)))
    cam.data.ortho_scale = float(size); cam.location = V([float(x) for x in target.split(',')]) + d * 60; cam.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    S.render.filepath = WORK + '/_%d.png' % k; bpy.ops.render.render(write_still=True); files.append(S.render.filepath)
from PIL import Image
rows = (len(files) + cols - 1) // cols; sheet = Image.new('RGB', (cols * px, rows * px))
for k, f in enumerate(files): sheet.paste(Image.open(f).convert('RGB'), (k % cols * px, k // cols * px))
sheet.save(WORK + '/' + A[1] + '.png'); print('OUT', WORK + '/' + A[1] + '.png')
