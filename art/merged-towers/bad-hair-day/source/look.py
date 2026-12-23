"""Small check pictures straight from the build: python look.py "<azimuth>,<height angle>,<distance>,<x>,<y>,<z>[,<clip>,<frame>]" ... -> work/look.png

CLIP and FRAME choose the moment of all views that don't name one (Idle, Attack or KnockedOut). PX and SPP set the quality, COUNT=1 lists the heaviest parts.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
JOBS = sys.argv[1:] or ['-14,6,75,0,0,13']
exec(open(HERE + '/rig.py', encoding='utf8').read())
bpy.ops.wm.read_factory_settings(use_empty=True)
if os.getenv('COUNT'):
    build()
    for n, (o, b) in sorted(PARTS.items(), key=lambda q: -tris(q[1][0]))[:40]: print('OUT', n, tris(o))
    print('OUT', sum(tris(o) for o, _ in PARTS.values()), 'triangles')
    raise SystemExit
rig = assemble()
s = bpy.context.scene
w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (.60, .78, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .75
for r, e, c in (((44, 0, -32), 3.6, (1, .94, .84)), ((60, 0, 60), 1.0, (.8, .9, 1))):
    l = bpy.data.lights.new('L', 'SUN'); l.energy = e; l.color = c; l.angle = .1; o = bpy.data.objects.new('L', l); s.collection.objects.link(o); o.rotation_euler = [radians(q) for q in r]
g = bpy.data.meshes.new('g'); g.from_pydata([(-200, -200, 0), (200, -200, 0), (200, 200, 0), (-200, 200, 0)], [], [(0, 1, 2, 3)]); o = bpy.data.objects.new('g', g); s.collection.objects.link(o)
m = bpy.data.materials.new('sand'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.62, .47, .30, 1); g.materials.append(m)
s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = int(os.getenv('SPP', '12')); s.cycles.use_denoising = True; s.cycles.max_bounces = 4
s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'
px = int(os.getenv('PX', '700')); s.render.resolution_x = int(px * float(os.getenv('ASPECT', '1.25'))); s.render.resolution_y = px
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(cam); s.camera = cam; cam.data.lens = 60; cam.data.clip_end = 900
files = []
os.makedirs(HOME + '/work', exist_ok=True)
for k, j in enumerate(JOBS):
    j = j.split(',')
    a, e, d, x, y, z = map(float, j[:6])
    clip, frame_ = (j[6], j[7]) if len(j) > 6 else (os.getenv('CLIP', 'Idle'), os.getenv('FRAME', '1'))
    set_pose(rig, 'BadHairDay_' + clip, float(frame_))
    t = V((x, y, z)); a, e = radians(a), radians(e)
    cam.location = t + V((sin(a) * cos(e), -cos(a) * cos(e), sin(e))) * d; cam.rotation_euler = (t - cam.location).to_track_quat('-Z', 'Y').to_euler()
    f = '%s/work/look_%d.png' % (HOME, k); s.render.filepath = f; bpy.ops.render.render(write_still=True); files.append(f)
from PIL import Image
im = [Image.open(f).convert('RGB') for f in files]; n = min(int(os.getenv('COLS', '3')), len(im)); W, H_ = im[0].size
sheet = Image.new('RGB', (W * n, H_ * ((len(im) + n - 1) // n)))
for k, i in enumerate(im): sheet.paste(i, (k % n * W, k // n * H_))
sheet.save(HOME + '/work/' + os.getenv('OUT', 'look') + '.png')
