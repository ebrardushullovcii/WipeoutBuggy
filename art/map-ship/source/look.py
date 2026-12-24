"""Pictures of the plain gray ship: from above, from the side and from driving height, with the buggy for scale.
python source/look.py [names]   writes work/look/*.png (needs bpy). plan.py turns the first one into the labelled plan."""
import os, sys
from math import *
from pathlib import Path
import bpy, numpy as np
from mathutils import Vector as V, Matrix
HERE = Path(__file__).resolve().parent; ROOT = (HERE / '..').resolve(); DRAFT = 'DRAFT' in os.environ; OUT = ROOT / 'work' / ('draft' if DRAFT else 'look'); OUT.mkdir(parents=True, exist_ok=True); sys.path[:0] = [str(HERE)]
import design as d, parts
bpy.ops.wm.open_mainfile(filepath=str(ROOT / 'map-ship.blend')); s = bpy.context.scene; db = bpy.data
Z = np.load(ROOT / 'work' / 'map.npz')['z']; ht = lambda x, y: float(Z[int(round(y - d.Y0)), int(round(x - d.X0))])
def plain(n, c, rough=.9):
    m = db.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = rough; return m
def slab(n, w, z, m):
    me = db.meshes.new(n); me.from_pydata([(-w, -w, 0), (w, -w, 0), (w, w, 0), (-w, w, 0)], [], [(0, 1, 2, 3)]); me.materials.append(m); o = db.objects.new(n, me); o.location.z = z; s.collection.objects.link(o); return o
sea = slab('Sea', 6000, d.SEA, plain('Sea', (.20, .30, .38), .5)); person = plain('Surfer', (.75, .25, .12)); s.collection.children.link(db.collections.new('Look')); extra = db.collections['Look']
with db.libraries.load(str(ROOT / '..' / 'hero-buggy' / 'buggy.blend')) as (a, b): b.collections = ['HERO BUGGY']
car = db.objects.new('Car', None); car.instance_type = 'COLLECTION'; car.instance_collection = b.collections[0]; extra.objects.link(car)
def ground(x, y): return max(ht(x, y), *(ht(x + a, y + b) for a in (-1, 1) for b in (-1, 1)))
def stand(x, y, a, z=None, pitch=0.):
    """The buggy at x, y, looking along a. In its own file it looks along -Y."""
    turn = radians(a) + pi / 2; f = V((cos(radians(a)), sin(radians(a)), 0)); r = V((-f.y, f.x, 0))
    if z is None: h = lambda k, q: ht(x + f.x * k + r.x * q, y + f.y * k + r.y * q); z = (h(1.4, 0) + h(-1.4, 0)) / 2 + .03; up = (V((f.x * 2.8, f.y * 2.8, h(1.4, 0) - h(-1.4, 0)))).cross(V((r.x * 2, r.y * 2, h(0, 1) - h(0, -1)))).normalized()
    else: up = (V((-sin(pitch) * f.x, -sin(pitch) * f.y, cos(pitch))))
    q = V((0, 0, 1)).rotation_difference(up).to_matrix() @ Matrix.Rotation(turn, 3, 'Z'); car.matrix_world = Matrix.Translation((x, y, z)) @ q.to_4x4()
crowd = []
def surfers(points):
    """Plain figures, 1.8 m tall, where the crowd would walk."""
    while crowd: db.objects.remove(crowd.pop())
    if 'Figure' not in db.meshes: v, f, c = parts.drum(0, 0, 0, .34, 1.8, 8, taper=.6); m = db.meshes.new('Figure'); m.from_pydata([tuple(q) for q in v], [], f); m.materials.append(person)
    for x, y in points: o = db.objects.new('Surfer', db.meshes['Figure']); o.location = (x, y, ht(x, y)); extra.objects.link(o); crowd.append(o)
w = db.worlds.new('Sky'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.62, .72, .82, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .75
sun = db.objects.new('Sun', db.lights.new('Sun', 'SUN')); sun.data.energy = 2.7; sun.data.angle = .02; sun.rotation_euler = (radians(48), 0, radians(-140)); s.collection.objects.link(sun)
cam = db.objects.new('Camera', db.cameras.new('Camera')); s.collection.objects.link(cam); s.camera = cam; cam.data.clip_end = 9000
s.render.engine = 'CYCLES'; s.cycles.samples = 5 if DRAFT else 20; s.cycles.use_denoising = True; s.cycles.max_bounces = 3; s.view_settings.view_transform = 'Standard'; s.render.image_settings.file_format = 'PNG'
def shoot(n, at, to, lens=24, size=(1600, 900), roll=0., ortho=None):
    cam.location = at; q = (V(to) - V(at)).to_track_quat('-Z', 'Y').to_matrix() if ortho is None else Matrix.Identity(3); cam.matrix_world = Matrix.Translation(at) @ (q @ Matrix.Rotation(radians(roll), 3, 'Z')).to_4x4(); cam.data.lens = lens
    cam.data.type = 'PERSP' if ortho is None else 'ORTHO'; cam.data.ortho_scale = ortho or 1; s.render.resolution_x, s.render.resolution_y = size; s.render.resolution_percentage = 35 if DRAFT else 100; s.render.filepath = str(OUT / (n + '.png')); bpy.ops.render.render(write_still=True)
def chase(x, y, a, back=9.5, up=4.2, ahead=16, side=0., **k):
    """The game's camera: behind and above the car."""
    f = V((cos(radians(a)), sin(radians(a)))); z = car.matrix_world.translation.z; return dict(at=(x - f.x * back - f.y * side, y - f.y * back + f.x * side, max(z + up, ht(x - f.x * back, y - f.y * back) + 2.2)), to=(x + f.x * ahead, y + f.y * ahead, z + .6), **k)
g = np.random.default_rng(6); crowd_at = lambda x, y, n, sx, sy: [(x + a * sx, y + b * sy) for a, b in g.uniform(-1, 1, (n, 2))]
def road(i, k0, k1, n): q = d.paths[i]; return [tuple(q[int(len(q) * g.uniform(k0, k1))] + g.uniform(-6, 6, 2)) for _ in range(n)]
SHOTS = {}
def shot(f): SHOTS[f.__name__] = f; return f
@shot
def above(): surfers([]); car.hide_render = True; shoot('above', (0, 0, 400), None, size=(2400, 1440), ortho=800); car.hide_render = False
@shot
def overview(): surfers([]); stand(0, -36, 90); shoot('overview', (-430, -330, 235), (-20, -20, 0), 25)
@shot
def bow(): surfers([]); stand(0, -36, 90); shoot('bow', (440, 270, 150), (40, 10, 0), 25)
@shot
def gangway(): stand(-198, 192, -90); surfers(road(0, .16, .55, 60)); shoot('gangway', **chase(-198, 192, -90, up=4.6))
@shot
def tank(): stand(-58, 82, -40); surfers(road(0, .7, .95, 24)); shoot('tank', **chase(-58, 82, -48, up=4.4))
@shot
def waves(): stand(-30, -100, 5); surfers(crowd_at(40, -92, 40, 34, 30)); shoot('waves', **chase(-30, -100, 5, up=4.4))
@shot
def cake(): stand(68, -30, 38); surfers(crowd_at(120, 0, 16, 14, 20)); shoot('cake', **chase(68, -30, 34, up=4.2))
@shot
def cabins(): x, y, z, a = d.cabins[1]; stand(x + 13, y + 6.5, a - 6, z + 2.1, -.12); surfers(crowd_at(-216, 48, 26, 14, 22)); shoot('cabins', (x - 14, y - 9, z + 7.4), (x + 30, y + 15, z - 5), 22)
@shot
def slide(): stand(-139, -12, 12); surfers([]); shoot('slide', (-128, -34, 24), (-176, 24, 26), 20)
@shot
def pool(): stand(-92, -92, 90, high + .1 if (high := d.DECK + .8 + d.high_dive[3]) else 0, .3); surfers(crowd_at(-92, -60, 14, 14, 8)); shoot('pool', (-106, -112, 24), (-90, -58, 11), 22)
@shot
def net():
    """At a full lean to port, as the game would show it: the picture tilts, the ship stays."""
    stand(-60, 158, 20); surfers(crowd_at(-30, 140, 20, 26, 8)); shoot('net', **chase(-60, 158, 8, up=4.6), roll=-6.)
@shot
def rail(): stand(-12, 139, 32); surfers(crowd_at(20, 132, 12, 10, 8)); shoot('rail', **chase(-12, 139, 22, up=4.4))
@shot
def cube():
    """Wave 10, leaning 12 degrees to starboard."""
    for q in db.objects:
        if q.name.startswith('Ice Cube'): q.hide_render = True
    x, y, size, _ = d.ICE; v, f, c = parts.ice(size); y = -46; me = db.meshes.new('Cube'); me.from_pydata([tuple(q) for q in v], [], f); me.materials.append(plain('Ice', (.62, .78, .86), .25)); o = db.objects.new('Cube', me); o.location = (x, y, max(ht(x + a, y + b) for a in (-6, 0, 6) for b in (-6, 0, 6)) - .4); extra.objects.link(o)
    stand(181, -41, -8); surfers(crowd_at(206, -66, 16, 9, 7)); shoot('cube', **chase(181, -41, -6, up=4.8), roll=12.); db.objects.remove(o)
if __name__ == '__main__':
    for n in sys.argv[1:] or SHOTS: SHOTS[n]()
