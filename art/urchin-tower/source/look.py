"""Small check pictures straight from the build, without a beach.

python look.py "<playtime><lessons>:<azimuth>,<height angle>,<distance>,<x>,<y>,<z>[:<move>@<seconds>]" ...   -> work/look.png
Env: PX, SPP, ASPECT, HIDE (part names), ONLY (which files to build)"""
import os
import sys

JOBS = [a for a in sys.argv[1:]] or ['00:-16,8,52,0,0,7']
sys.argv = sys.argv[:1]
exec(open(os.path.dirname(os.path.abspath(__file__)) + '/build.py', encoding='utf8').read())
os.makedirs(HOME + '/work', exist_ok=True)
s = bpy.context.scene
w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (.60, .78, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .75
for r, e, c in (((44, 0, -32), 3.6, (1, .94, .84)), ((60, 0, 60), 1.0, (.8, .9, 1))):
    l = bpy.data.lights.new('L', 'SUN'); l.energy = e; l.color = c; l.angle = .1; o = bpy.data.objects.new('L', l); s.collection.objects.link(o); o.rotation_euler = [radians(q) for q in r]
g = bpy.data.meshes.new('g'); g.from_pydata([(-200, -200, -.02), (200, -200, -.02), (200, 200, -.02), (-200, 200, -.02)], [], [(0, 1, 2, 3)]); o = bpy.data.objects.new('g', g); s.collection.objects.link(o)
m = bpy.data.materials.new('sand'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.62, .47, .30, 1); g.materials.append(m)
s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = int(os.getenv('SPP', '10')); s.cycles.use_denoising = True; s.cycles.max_bounces = 5
s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'
px = int(os.getenv('PX', '620')); s.render.resolution_x = int(px * float(os.getenv('ASPECT', '1.0'))); s.render.resolution_y = px
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(cam); s.camera = cam; cam.data.lens = 60; cam.data.clip_end = 900
files = []
for k, j in enumerate(JOBS):
    mix, view, *move = j.split(':')
    show = set(tiers.visible(int(mix[0]), int(mix[1]))) - set(os.getenv('HIDE', '').split())
    moves.stand(int(mix[0]), int(mix[1])) if 'moves' in globals() else None
    P['AO_Lift'].location.z = tiers.lift(int(mix[0]), int(mix[1]))
    if move: moves.apply(P, move[0].split('@')[0], float(move[0].split('@')[1]), int(mix[0]), int(mix[1]))
    for n in MESHES: P[n].hide_render = n not in show or (P[n].scale.x < .01) or ('moves' not in globals() and 'rest_scale' in P[n])
    a, e, d, x, y, z = map(float, view.split(',')); t = V((x, y, z)); a, e = radians(a), radians(e)
    cam.location = t + V((sin(a) * cos(e), -cos(a) * cos(e), sin(e))) * d; cam.rotation_euler = (t - cam.location).to_track_quat('-Z', 'Y').to_euler()
    f = '%s/work/look_%d.png' % (HOME, k); s.render.filepath = f; bpy.ops.render.render(write_still=True); files.append(f)
from PIL import Image
im = [Image.open(f).convert('RGB') for f in files]; n = min(int(os.getenv('COLS', '3')), len(im)); W, H_ = im[0].size
sheet_ = Image.new('RGB', (W * n, H_ * ((len(im) + n - 1) // n)))
for k, i in enumerate(im): sheet_.paste(i, (k % n * W, k // n * H_))
sheet_.save(HOME + '/work/look.png')
