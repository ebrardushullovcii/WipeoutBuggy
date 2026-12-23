"""Small check pictures straight from the build: python look.py "@<azimuth>,<height angle>,<distance>,<x>,<y>,<z>" ... -> work/look.png

CLIP and FRAME choose a moment (FRAME=1,20,40 makes one picture per frame), PX and SPP the quality, CREW=1 shows the tourists.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
JOBS = [a.lstrip('@') for a in sys.argv[1:]] or ['-14,6,74,0,0,11']
exec(open(HERE + '/rig.py', encoding='utf8').read())
bpy.ops.wm.read_factory_settings(use_empty=True)
rig = assemble()
s = bpy.context.scene
clip, frames = 'SnowGlobe_' + os.getenv('CLIP', 'Idle'), [float(f) for f in os.getenv('FRAME', '1').split(',')]
print('OUT', {o.name: tris(o) for o in s.objects if o.type == 'MESH'})
w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (.60, .78, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .75
for r, e, c in (((44, 0, -32), 3.6, (1, .94, .84)), ((60, 0, 60), 1.0, (.8, .9, 1))):
    l = bpy.data.lights.new('L', 'SUN'); l.energy = e; l.color = c; l.angle = .1; o = bpy.data.objects.new('L', l); s.collection.objects.link(o); o.rotation_euler = [radians(q) for q in r]
g = bpy.data.meshes.new('g'); g.from_pydata([(-200, -200, 0), (200, -200, 0), (200, 200, 0), (-200, 200, 0)], [], [(0, 1, 2, 3)]); s.collection.objects.link(bpy.data.objects.new('g', g))
m = bpy.data.materials.new('sand'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.62, .47, .30, 1); g.materials.append(m)
s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = int(os.getenv('SPP', '8')); s.cycles.use_denoising = True; s.cycles.max_bounces = 4; s.cycles.transparent_max_bounces = 12
s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'
px = int(os.getenv('PX', '700')); s.render.resolution_x = int(px * float(os.getenv('ASPECT', '1.25'))); s.render.resolution_y = px
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(cam); s.camera = cam; cam.data.lens = 60; cam.data.clip_end = 900
crew = []
if os.getenv('CREW'):
    me = bpy.data.meshes.new('crew'); bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=.42, radius2=.3, depth=1.7); bm.to_mesh(me); bm.free()
    for i in range(moves.RIDERS): crew.append(bpy.data.objects.new('crew', me)); s.collection.objects.link(crew[-1])
files = []
for f in frames:
    set_pose(rig, clip, f)
    bpy.context.view_layer.update()
    for i, o in enumerate(crew): o.matrix_world = moves.world(clip, f)['rider_%d' % (i + 1)]
    for j in JOBS:
        a, e, d, x, y, z = map(float, j.split(',')); t = V((x, y, z)); a, e = radians(a), radians(e)
        cam.location = t + V((sin(a) * cos(e), -cos(a) * cos(e), sin(e))) * d; cam.rotation_euler = (t - cam.location).to_track_quat('-Z', 'Y').to_euler()
        p = '%s/work/look_%d.png' % (HOME, len(files)); s.render.filepath = p; bpy.ops.render.render(write_still=True); files.append(p)
from PIL import Image
im = [Image.open(f).convert('RGB') for f in files]; n = min(int(os.getenv('COLS', '3')), len(im)); W, H_ = im[0].size
sheet = Image.new('RGB', (W * n, H_ * ((len(im) + n - 1) // n)))
for k, i in enumerate(im): sheet.paste(i, (k % n * W, k // n * H_))
sheet.save(HOME + '/work/look.png')
if os.getenv('COUNT'):
    print('OUT', BONE_OF and sorted(((k, v) for k, v in COUNTS.items()), key=lambda q: -q[1])[:40])
