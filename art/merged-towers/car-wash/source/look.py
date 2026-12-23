"""Small check pictures straight from the build: python look.py "<azimuth>,<height angle>,<distance>,<x>,<y>,<z>" ... -> work/look.png

CLIP and FRAME choose a moment of a clip (Sweeper_Roll shows the brush for the road), PX and SPP the quality, COUNT lists the triangles.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
JOBS = sys.argv[1:] or ['-14,6,62,0,0,10']
if os.getenv('CLIP') == 'Sweeper_Roll':
    exec(open(HERE + '/rig.py', encoding='utf8').read())
    exec(open(HERE + '/sweeper.py', encoding='utf8').read())
    bpy.ops.wm.read_factory_settings(use_empty=True)
    materials()
    rig = assemble_sweeper()
    print('OUT sweeper', sum(tris(o) for o, _ in PARTS.values()))
    BONE_OF.update({o: b for o, b in PARTS.values()})
    skin(rig, [o for o, b in PARTS.values()], 'Sweeper_Mesh')
    sweep_pose(rig, float(os.getenv('FRAME', '1')))
elif os.getenv('CLIP'):
    exec(open(HERE + '/rig.py', encoding='utf8').read())
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rig = assemble()
    set_pose(rig, os.environ['CLIP'], float(os.getenv('FRAME', '1')))
else:
    exec(open(HERE + '/tower.py', encoding='utf8').read())
    bpy.ops.wm.read_factory_settings(use_empty=True)
    build()
    PARTS['CW_Water'][0].hide_render = True
s = bpy.context.scene
w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (.60, .78, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .75
for r, e, c in (((44, 0, -32), 3.6, (1, .94, .84)), ((60, 0, 60), 1.0, (.8, .9, 1))):
    l = bpy.data.lights.new('L', 'SUN'); l.energy = e; l.color = c; l.angle = .1; o = bpy.data.objects.new('L', l); s.collection.objects.link(o); o.rotation_euler = [radians(q) for q in r]
g = bpy.data.meshes.new('g'); g.from_pydata([(-200, -200, 0), (200, -200, 0), (200, 200, 0), (-200, 200, 0)], [], [(0, 1, 2, 3)]); o = bpy.data.objects.new('g', g); s.collection.objects.link(o)
m = bpy.data.materials.new('sand'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.62, .47, .30, 1); g.materials.append(m)
s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = int(os.getenv('SPP', '12')); s.cycles.use_denoising = True; s.cycles.max_bounces = 5; s.render.use_persistent_data = True
s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'
px = int(os.getenv('PX', '700')); s.render.resolution_x = int(px * float(os.getenv('ASPECT', '1.25'))); s.render.resolution_y = px
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(cam); s.camera = cam; cam.data.lens = 60; cam.data.clip_end = 900
files = []
for k, j in enumerate(JOBS):
    a, e, d, x, y, z = map(float, j.split(',')); t = V((x, y, z)); a, e = radians(a), radians(e)
    cam.location = t + V((sin(a) * cos(e), -cos(a) * cos(e), sin(e))) * d; cam.rotation_euler = (t - cam.location).to_track_quat('-Z', 'Y').to_euler()
    f = '%s/work/look_%d.png' % (HOME, k); s.render.filepath = f; bpy.ops.render.render(write_still=True); files.append(f)
from PIL import Image
im = [Image.open(f).convert('RGB') for f in files]; n = min(3, len(im)); W, H_ = im[0].size
sheet = Image.new('RGB', (W * n, H_ * ((len(im) + n - 1) // n)))
for k, i in enumerate(im): sheet.paste(i, (k % n * W, k // n * H_))
sheet.save(HOME + '/work/look.png')
if os.getenv('COUNT'):
    print('OUT', sum(tris(o) for o, _ in PARTS.values()), 'triangles')
    for n, (o, b) in sorted(PARTS.items(), key=lambda q: -tris(q[1][0]))[:45]: print('OUT', n, tris(o))
