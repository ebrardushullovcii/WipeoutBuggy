"""Quick coloured looks of the raw shapes, without a bake: blender -b -P look.py -- desert|dam near|far out.png     Four sides on one sheet"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import hidden
import base
from kit import *
import geese
a = sys.argv[sys.argv.index('--') + 1:]; place, which, out = a[:3]; views = [tuple(float(q) for q in v.split(',')) for v in a[3:]] or [(25, 8, 4.6, 0, -.3, 1.5), (90, 6, 4.8, 0, -.3, 1.5), (155, 14, 4.6, 0, -.1, 1.5), (12, 6, 2.0, 0, -.3, 2.3)]
S = reset(); base.pictures(); m = (geese.near if which == 'near' else geese.light)(place); m = hidden(m) if which == 'near' else m; ob = m.build('g')
for q in ob.data.materials:      # no bevel and no shadow nodes: ten times faster
    for n in [n for n in q.node_tree.nodes if n.type in ('BEVEL', 'AMBIENT_OCCLUSION')]: q.node_tree.nodes.remove(n)
for q in ob.data.materials:      # the game only draws the front of a face, so backs show up in pink
    nt = q.node_tree; o = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); s_ = o.inputs[0].links[0].from_socket; mx = nt.nodes.new('ShaderNodeMixShader'); e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (1, 0, 1, 1); nt.links.new(nt.nodes.new('ShaderNodeNewGeometry').outputs['Backfacing'], mx.inputs[0]); nt.links.new(s_, mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0])
gpu(S, 10); S.render.threads = 4; S.cycles.use_denoising = True; S.cycles.denoiser = 'OPENIMAGEDENOISE'; S.cycles.max_bounces = 2; S.render.use_persistent_data = True
w = S.world = bpy.data.worlds.new('W'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.75, .85, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .8; l = bpy.data.lights.new('s', 'SUN'); l.energy = 3.2; l.angle = .1; sun = bpy.data.objects.new('s', l); S.collection.objects.link(sun); c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); S.collection.objects.link(c); S.camera = c; c.data.lens = 85; S.view_settings.view_transform = 'Standard'; tiles = []
for i, (t, h, wide, x, y, z) in enumerate(views):
    t, h = radians(t), radians(h); d = V((sin(t) * cos(h), -cos(t) * cos(h), sin(h))); c.location = V((x, y, z)) + d * wide / (36 / 85); c.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); sun.rotation_euler = (.75, .1, t - .5); S.render.resolution_x, S.render.resolution_y = 800, 640; S.render.filepath = out + '.%d.png' % i; bpy.ops.render.render(write_still=True); tiles.append(S.render.filepath)
from PIL import Image
n = 2 if len(tiles) > 1 else 1; sheet = Image.new('RGB', (800 * n, 640 * ((len(tiles) + n - 1) // n)))
for i, p in enumerate(tiles): sheet.paste(Image.open(p).convert('RGB'), (800 * (i % n), 640 * (i // n))); os.remove(p)
sheet.save(out)
