"""Small check pictures straight from the build: python look.py "<azimuth>,<height angle>,<distance>,<x>,<y>,<z>" ... -> work/look.png

PROP and MOVE choose the tiers, POSE="walk:0.3" a moment of a move, SHOW and HIDE single parts, ONLY nothing but these, PX and SPP the quality.
"""
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
JOBS = sys.argv[1:] or ['-24,8,52,0,0,7.5']
bpy.ops.wm.read_factory_settings(use_empty=True)
from build import *  # noqa: E402,F403
import moves  # noqa: E402
import tiers  # noqa: E402

env = os.getenv
prop, move = int(env('PROP', '0')), int(env('MOVE', '0'))
on = set(env('ONLY').split()) if env('ONLY') else (set(tiers.visible(prop, move)) | set(env('SHOW', '').split())) - set(env('HIDE', '').split())
if not env('RAW'):
    from unstick import unstick
    unstick(P, tiers.together)
for n, o in P.items(): o.hide_render = n not in on
moves.setup(P)
moves.settle(P, tiers.house(prop, move))
if env('POSE'):
    n, t = env('POSE').split(':')
    if n == 'knocked_out': P['HC_KO_Shutter'].hide_render = False
    if n == 'home': P['HC_Cloth'].hide_render = False
    for k in ('Wow', 'Breath'): P['HC_Mouth_' + k].hide_render = False
    if n == 'ship': P['M6_Tape_Mouth'].hide_render = P['M6_FX_Tape'].hide_render = False
    moves.apply(P, n, float(t), tiers.mode(prop, move), tiers.house(prop, move))
s = bpy.context.scene
print('OUT', sum(tris(P[n]) for n in on if n in P), 'triangles')
w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (.60, .78, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .75
for r, e, c in (((44, 0, -32), 3.6, (1, .94, .84)), ((60, 0, 60), 1.0, (.8, .9, 1))):
    l = bpy.data.lights.new('L', 'SUN'); l.energy = e; l.color = c; l.angle = .1; o = bpy.data.objects.new('L', l); s.collection.objects.link(o); o.rotation_euler = [radians(q) for q in r]
g = bpy.data.meshes.new('g'); g.from_pydata([(-200, -200, -.02), (200, -200, -.02), (200, 200, -.02), (-200, 200, -.02)], [], [(0, 1, 2, 3)]); o = bpy.data.objects.new('g', g); s.collection.objects.link(o)
m = bpy.data.materials.new('sand'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.62, .47, .30, 1); g.materials.append(m)
s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = int(env('SPP', '10')); s.cycles.use_denoising = True; s.cycles.max_bounces = 4; s.render.use_persistent_data = True
s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'
px = int(env('PX', '700')); s.render.resolution_x = int(px * float(env('ASPECT', '1.1'))); s.render.resolution_y = px
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(cam); s.camera = cam; cam.data.lens = 60; cam.data.clip_end = 900
files = []
for k, j in enumerate(JOBS):
    a, e, d, x, y, z = [float(q) for q in j.split(',')]; t = V((x, y, z)); a, e = radians(a), radians(e)
    cam.location = t + V((sin(a) * cos(e), -cos(a) * cos(e), sin(e))) * d; cam.rotation_euler = (t - cam.location).to_track_quat('-Z', 'Y').to_euler()
    f = '%s/work/look%s_%d.png' % (HERE, env('OUT', ''), k); s.render.filepath = f; bpy.ops.render.render(write_still=True); files.append(f)
from PIL import Image
im = [Image.open(f).convert('RGB') for f in files]; n = min(int(env('COLS', '3')), len(im)); W, H_ = im[0].size
sheet = Image.new('RGB', (W * n, H_ * ((len(im) + n - 1) // n)))
for k, i in enumerate(im): sheet.paste(i, (k % n * W, k // n * H_))
sheet.save(HERE + '/work/look%s.png' % env('OUT', ''))
if env('COUNT'):
    for n in sorted(on, key=lambda q: -tris(P[q]))[:40]: print('OUT', n, tris(P[n]))
