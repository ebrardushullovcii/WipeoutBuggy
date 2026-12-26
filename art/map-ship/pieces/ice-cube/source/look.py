"""Pictures of the pieces: python look.py <out.jpg> <cube|cube-front|cracks|things|lods> [samples]"""
import bpy, sys
from math import *
from pathlib import Path
from mathutils import Vector as V
HERE = Path(__file__).resolve().parent; out, what = sys.argv[1:3]; n = int(sys.argv[3]) if len(sys.argv) > 3 else 40
bpy.ops.wm.open_mainfile(filepath=str(HERE.parent / 'ice-cube.blend')); D = bpy.data.objects; sc = bpy.context.scene
sets = {'cube': ([('Ice Cube 0', 0, 0, 0, 0)], (15, -24, 9), (0, 0, 4.6)), 'cube-front': ([('Ice Cube 2', 0, 0, 0, 0)], (34, -9, 9), (4, 0, 5)), 'cracks': ([(f'Ice Cube {i}', (i - 2) * 1., 0, 0, 0) for i in (4,)], (-6, -26, 7), (0, 0, 5)),
        'things': ([('Lounger Aqua', -1.4, 0, 0, .5), ('Lounger Coral', 1.4, .3, 0, 2.4), ('Loose Ball', 0, -1.2, .6, .4)], (.6, -5.6, 2.6), (0, 0, .5)), 'lods': ([(n_, x * 3 - 4.5 + 1.5, y * 1.6, .6 * (n_.startswith('Loose')), .6) for y, b in enumerate(('Lounger Aqua', 'Loose Ball')) for x, n_ in enumerate((b, b + '_LOD1', b + '_LOD2'))], (0, -8, 3.4), (0, .6, .4)),
        'cube-lods': ([('Ice Cube 3', -34, 0, 0, 0), ('Ice Cube 3_LOD1', 0, 0, 0, 0), ('Ice Cube 3_LOD2', 34, 0, 0, 0)], (0, -80, 26), (0, 0, 3)), 'melt': ([('Pool Melt', 0, 0, .1, 0)], (0, -50, 24), (0, 0, 0)), 'solid': ([('Ice Cube Solid', 0, 0, 0, 0)], (24, -24, 14), (0, 0, 4))}
put, eye, aim = sets[what]; put += [('Ice Inside' + n[10:], *q) for n, *q in put if n.startswith('Ice Cube') and 'Solid' not in n]
for o in D: o.hide_render = True
for name, x, y, z, t in put: o = D[name].copy(); sc.collection.objects.link(o); o.location = (x, y, z); o.rotation_euler.z = t; o.hide_render = False
bpy.ops.mesh.primitive_plane_add(size=900); f = bpy.context.object; m = bpy.data.materials.new('deck'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.62, .36, .17, 1); m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .7; f.data.materials.append(m)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.45, .72, .95, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .7
l = bpy.data.lights.new('s', 'SUN'); l.energy = 3.4; l.angle = .02; l.color = (1, .95, .85); q = bpy.data.objects.new('s', l); q.rotation_euler = (radians(40), radians(18), radians(20)); sc.collection.objects.link(q)
c = bpy.data.cameras.new('c'); c.lens = 38; o = bpy.data.objects.new('c', c); sc.collection.objects.link(o); o.location = eye; o.rotation_euler = (V(aim) - V(eye)).to_track_quat('-Z', 'Y').to_euler(); sc.camera = o; c.clip_end = 2000
r = sc.render; r.engine = 'CYCLES'; sc.cycles.samples = n; sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'; sc.cycles.max_bounces = 6; r.resolution_x, r.resolution_y = 1200, 750; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 88; sc.view_settings.view_transform = 'Standard'; r.filepath = str(Path(out).resolve()); bpy.ops.render.render(write_still=True)
