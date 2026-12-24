"""Pictures of the finished ship, with the buggy and the real tank. python source/photo.py [names]   writes work/look/*.png. DRAFT=1 for small quick ones."""
import os, sys
from math import *
from pathlib import Path
import bpy, numpy as np
from mathutils import Matrix, Vector as V
HERE = Path(__file__).resolve().parent; ROOT = (HERE / '..').resolve(); DRAFT = 'DRAFT' in os.environ; OUT = ROOT / 'work' / ('draft' if DRAFT else 'look'); OUT.mkdir(parents=True, exist_ok=True); sys.path[:0] = [str(HERE)]
import design as d
bpy.ops.wm.open_mainfile(filepath=str(ROOT / os.getenv('BLEND', 'map-ship.blend'))); s = bpy.context.scene; data = bpy.data
Z = np.load(ROOT / 'work' / 'map.npz')['z']; ht = lambda x, y: float(Z[int(round(y - d.Y0)), int(round(x - d.X0))])
extra = data.collections.new('Pictures'); s.collection.children.link(extra)
for o in s.objects:
    if o.name.startswith(('Ice Cube', 'Blowhole', 'Cache')) or o.name.endswith(' Solid'): o.hide_render = True
def node_material(n): m = data.materials.new(n); m.use_nodes = True; return m, m.node_tree, m.node_tree.nodes['Principled BSDF']
m, nt, b = node_material('Sea'); b.inputs['Roughness'].default_value = .08; b.inputs['IOR'].default_value = 1.33; w = nt.nodes.new('ShaderNodeTexNoise'); w.inputs['Scale'].default_value = .11; w.inputs['Detail'].default_value = 5; g = nt.nodes.new('ShaderNodeNewGeometry'); nt.links.new(g.outputs['Position'], w.inputs['Vector'])
u = nt.nodes.new('ShaderNodeBump'); u.inputs['Strength'].default_value = .35; u.inputs['Distance'].default_value = 1.2; nt.links.new(w.outputs[0], u.inputs['Height']); nt.links.new(u.outputs[0], b.inputs['Normal']); r = nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = (.0, .10, .30, 1); r.color_ramp.elements[1].color = (.0, .30, .46, 1); r.color_ramp.elements[0].position = .35; r.color_ramp.elements[1].position = .7; nt.links.new(w.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs['Base Color'])
me = data.meshes.new('Sea'); me.from_pydata([(-9000, -9000, 0), (9000, -9000, 0), (9000, 9000, 0), (-9000, 9000, 0)], [], [(0, 1, 2, 3)]); me.materials.append(m); o = data.objects.new('Sea', me); extra.objects.link(o)
m, nt, b = node_material('Pool water'); b.inputs['Base Color'].default_value = (.10, .72, .74, 1); b.inputs['Roughness'].default_value = .06
for o in s.objects:
    if o.name.startswith('Pool water'): o.data.materials[0] = m
with data.libraries.load(str(ROOT / '..' / 'hero-buggy' / 'buggy.blend')) as (a, b): b.collections = ['HERO BUGGY']
car = data.objects.new('Car', None); car.instance_type = 'COLLECTION'; car.instance_collection = b.collections[0]; extra.objects.link(car)
with data.libraries.load(str(ROOT / '..' / 'map-coast' / 'map-coast.blend')) as (a, b): b.collections = [n for n in a.collections if n.startswith('12 ')]; b.objects = ['Tank']      # the coast's tank and garage, which the ship borrows
root = data.objects.new('tank here', None); extra.objects.link(root); there = b.objects[0].location; root.location = V((0, 0, d.DECK + .8)) - there
for o in s.objects:
    if o.name.startswith(('Garage', 'Tank ')) and o.type == 'MESH': o.hide_render = True
s.collection.children.link(b.collections[0])
for o in b.collections[0].all_objects:
    if o.parent is None: o.parent = root
def stand(x, y, a, z=None):
    """The buggy at x, y, looking along a. In its own file it looks along -Y."""
    f = V((cos(radians(a)), sin(radians(a)), 0)); r = V((-f.y, f.x, 0)); h = lambda k, q: ht(x + f.x * k + r.x * q, y + f.y * k + r.y * q); up = V((f.x * 2.8, f.y * 2.8, h(1.4, 0) - h(-1.4, 0))).cross(V((r.x * 2, r.y * 2, h(0, 1) - h(0, -1)))).normalized()
    if z is None: z = (h(1.4, 0) + h(-1.4, 0)) / 2 + .05
    car.matrix_world = Matrix.Translation((x, y, z)) @ (V((0, 0, 1)).rotation_difference(up).to_matrix() @ Matrix.Rotation(radians(a) + pi / 2, 3, 'Z')).to_4x4()
w = data.worlds.new('Noon'); s.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']; tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); r = nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(tc.outputs['Generated'], sp.inputs[0]); nt.links.new(sp.outputs[2], r.inputs[0]); nt.links.new(r.outputs[0], bg.inputs[0])
r.color_ramp.elements[0].color = (.52, .82, .98, 1); r.color_ramp.elements[1].color = (.03, .20, .72, 1); r.color_ramp.elements[1].position = .55; q = r.color_ramp.elements.new(.12); q.color = (.22, .58, .95, 1); bg.inputs[1].default_value = .95
cam = data.objects.new('Camera', data.cameras.new('Camera')); extra.objects.link(cam); s.camera = cam; cam.data.clip_end = 20000
s.render.engine = 'CYCLES'; s.cycles.samples = 10 if DRAFT else 40; s.cycles.use_denoising = True; s.cycles.denoiser = 'OPENIMAGEDENOISE'; s.cycles.max_bounces = 4; s.cycles.diffuse_bounces = 2; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Punchy'; s.view_settings.exposure = .35; s.render.image_settings.file_format = 'PNG'; s.render.use_persistent_data = True
def shoot(n, at, to, lens=24, size=(1600, 900)):
    cam.matrix_world = Matrix.Translation(at) @ (V(to) - V(at)).to_track_quat('-Z', 'Y').to_matrix().to_4x4(); cam.data.lens = lens; s.render.resolution_x, s.render.resolution_y = size; s.render.resolution_percentage = 50 if DRAFT else 100; s.render.filepath = str(OUT / (n + '.png')); bpy.ops.render.render(write_still=True); print('shot', n, flush=True)
def chase(n, x, y, a, up=3.6, back=8.5, ahead=14, look=1.6, lens=22):
    """The game's camera: behind and above the car."""
    stand(x, y, a); f = V((cos(radians(a)), sin(radians(a)))); z = car.matrix_world.translation.z; shoot(n, (x - f.x * back, y - f.y * back, max(z + up, ht(x - f.x * back, y - f.y * back) + 2.2)), (x + f.x * ahead, y + f.y * ahead, z + look), lens)
SHOTS = dict(overview=lambda: (stand(0, -36, 90), shoot('overview', (-430, -360, 230), (0, -10, 0), 27)), bow=lambda: (stand(0, -36, 90), shoot('bow', (450, 270, 130), (40, 10, 0), 27)), above=lambda: shoot('above', (0, -1, 640), (0, 0, 0), 28, (1600, 1000)),
    deck=lambda: chase('deck', -52, -34, 158, look=8), pool=lambda: chase('pool', -36, 34, 158, look=5), cake=lambda: chase('cake', 58, -22, 22, look=6), gangway=lambda: chase('gangway', -198, 190, -90, look=5), net=lambda: chase('net', 20, -162, 172, look=2.2),
    ledge=lambda: shoot('ledge', (-203, 58, 27), (-187, 32, 18), 26), slide=lambda: shoot('slide', (-118, -26, 27), (-176, 24, 37), 21), cabins=lambda: shoot('cabins', (-214, -8, 31), (-268, 48, 19), 24), stern=lambda: chase('stern', -286, 0, 0, look=6), helipad=lambda: chase('helipad', 214, -14, 24, look=3), lifeboat=lambda: chase('lifeboat', -14, 104, 128, look=3),
    bottle=lambda: shoot('bottle', (-232, -138, 26), (-262, -116, 15), 24), drypool=lambda: chase('drypool', -92, -108, 90, look=2, up=5), hull=lambda: shoot('hull', (30, 330, 16), (-20, 180, 14), 24), tank=lambda: chase('tank', 62, -62, 134, look=7), kelvin=lambda: shoot('kelvin', (-150, 34, 18), (-163.4, 28.4, 17.2), 30), side=lambda: shoot('side', (60, -520, 60), (0, 0, 14), 30))
if __name__ == '__main__':
    for n in sys.argv[1:] or SHOTS: SHOTS[n]()
