"""Small check pictures straight from the build: python look.py "<azimuth>,<height angle>,<distance>,<x>,<y>,<z>" ... -> work/look.png

SHOW="3,0 4,0" chooses the tiers, MOVE="Idle:1.5" a moment of a move, one for each picture. PX and SPP the quality.
"""
import os
import sys

JOBS = sys.argv[1:] or ['-14,4,52,0,0,8.6']
exec(open(os.path.dirname(os.path.abspath(__file__)) + '/build.py', encoding='utf8').read())
from PIL import Image                                                                # noqa: E402

os.makedirs(HOME + '/work', exist_ok=True)
s = bpy.context.scene
SHOWS = [tuple(map(int, q.split(','))) for q in os.getenv('SHOW', '0,0').split()]
extra = os.getenv('EXTRA', '').split()
rest_z = {n: P[n].location.z for n in tiers.LIFTED}
if os.path.exists(HERE + '/moves.py'):
    import moves
    moves.setup(globals())


def show(a, b, move=None):
    on = set(tiers.visible(a, b)) | set(extra)
    for n, o in P.items(): o.hide_render = n not in on
    if 'moves' in globals():
        moves.stand(P)
        if move: moves.apply(P, *(lambda q: (q[0], float(q[1])))(move.split(':')))
    for n in tiers.LIFTED: P[n].location.z += tiers.lift(a, b) if 'moves' in globals() else rest_z[n] + tiers.lift(a, b) - P[n].location.z


w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (.60, .78, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .75
for r, e, c in (((44, 0, -32), 3.6, (1, .94, .84)), ((60, 0, 60), 1.0, (.8, .9, 1))):
    l = bpy.data.lights.new('L', 'SUN'); l.energy = e; l.color = c; l.angle = .1; o = bpy.data.objects.new('L', l); s.collection.objects.link(o); o.rotation_euler = [radians(q) for q in r]
g = bpy.data.meshes.new('g'); g.from_pydata([(-200, -200, -.02), (200, -200, -.02), (200, 200, -.02), (-200, 200, -.02)], [], [(0, 1, 2, 3)]); o = bpy.data.objects.new('g', g); s.collection.objects.link(o)
m = bpy.data.materials.new('sand'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.62, .47, .30, 1); g.materials.append(m)
s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = int(os.getenv('SPP', '10')); s.cycles.use_denoising = True; s.cycles.max_bounces = 4; s.render.use_persistent_data = True
s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'
px = int(os.getenv('PX', '700')); s.render.resolution_x = int(px * float(os.getenv('ASPECT', '1'))); s.render.resolution_y = px
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(cam); s.camera = cam; cam.data.lens = 60; cam.data.clip_end = 900
files = []
MOVES = os.getenv('MOVE', '').split()
N = max(len(JOBS), len(SHOWS), len(MOVES))
pick = lambda l, k: l[k] if k < len(l) else l[-1] if l else None
for k in range(N):
    j = pick(JOBS, k); show(*pick(SHOWS, k), pick(MOVES, k))
    a, e, d, x, y, z = map(float, j.split(',')); t = V((x, y, z)); a, e = radians(a), radians(e)
    cam.location = t + V((sin(a) * cos(e), -cos(a) * cos(e), sin(e))) * d; cam.rotation_euler = (t - cam.location).to_track_quat('-Z', 'Y').to_euler()
    f = '%s/work/%s_%d.png' % (HOME, os.getenv('NAME', 'look'), k); s.render.filepath = f; bpy.ops.render.render(write_still=True); files.append(f)
im = [Image.open(f).convert('RGB') for f in files]; n = int(os.getenv('COLS', '3')); n = min(n, len(im)); W, H_ = im[0].size
sheet = Image.new('RGB', (W * n, H_ * ((len(im) + n - 1) // n)))
for k, i in enumerate(im): sheet.paste(i, (k % n * W, k // n * H_))
sheet.save('%s/work/%s.png' % (HOME, os.getenv('NAME', 'look')))
