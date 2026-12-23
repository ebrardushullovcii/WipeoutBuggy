"""Pictures from the finished files only (good-coach-bad-coach.blend, moves.json, surfer-coach.blend), so they also show that those files work.

python shots.py coast [name ...]     on the coast map, next to a finished tower, with the buggy and the crowd
python shots.py studio [name ...]    large close-ups on a plain background
Settings go in front: PX=2000 SPP=64 OUT=folder CAM="x,y,z;x,y,z;lens" """
import json
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import bpy
from math import *
from mathutils import Matrix, Quaternion
from mathutils import Vector as V

HOME = os.path.dirname(HERE); ART = os.path.normpath(HOME + '/../..'); PX = int(os.getenv('PX', '1000')); SPP = int(os.getenv('SPP', '16')); OUT = os.path.abspath(os.getenv('OUT', HERE + '/work'))
J = json.load(open(HOME + '/parts.json')); C = json.load(open(HOME + '/moves.json'))['clips']; X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1)); ROAD = [n for n, p in J['parts'].items() if p.get('own_root')]


def load(file, names, actions=False):
    with bpy.data.libraries.load(file) as (a, b):
        b.objects = list(names) if not callable(names) else [n for n in a.objects if names(n)]
        if actions: b.actions = list(a.actions)
    return {o.name.split('.')[0]: o for o in b.objects if o}


def link(o): bpy.context.scene.collection.objects.link(o); return o
def add(name, mesh, m): o = link(bpy.data.objects.new(name, mesh)); o.matrix_world = m; return o


def posed(names, clip, t, tag=''):
    """finished parts, placed by parts.json and moved by moves.json"""
    O = load(HOME + '/good-coach-bad-coach.blend', [n + tag for n in names]); O = {n[:len(n) - len(tag)] if tag else n: o for n, o in O.items()}
    for n, o in O.items():
        link(o); o.animation_data_clear(); o.rotation_mode = 'QUATERNION'; p = J['parts'][n]; o.location = p['position']; r = p['rotation_xyzw']; o.rotation_quaternion = (r[3], *r[:3]); o.scale = p.get('size', (1, 1, 1)); o.hide_viewport = o.hide_render = False
    if clip:
        c = C[clip]; k = round(t * c['fps'])
        for n, e in c['parts'].items():
            if n in O: at = lambda v: v[min(k, len(v) - 1)]; o = O[n]; r = at(e['rot']); o.location = at(e['loc']); o.rotation_quaternion = (r[3], *r[:3]); o.scale = at(e.get('size', [[1, 1, 1]]))
    for n, o in O.items(): o.hide_render = o.scale.x < .01
    return O


def tower(place=Matrix(), clip=None, t=0., tag=''):
    O = posed([n for n in J['parts'] if n not in ROAD], clip, t, tag); O['GB_Base'].matrix_world = place; return O


def crew(spots):
    """spots: (matrix, clip of the surfer, frame, look, keeps his board)"""
    s = bpy.context.scene; b = load(ART + '/surfers/crowd/surfer-crowd.blend', lambda n: n.endswith('_LOD0') or n == 'surfer-crowd', True); rig = next(o for o in b.values() if o.type == 'ARMATURE'); looks = [o for o in b.values() if o.type == 'MESH']
    with bpy.data.libraries.load(HOME + '/surfer-coach.blend') as (a, c): c.actions = list(a.actions)
    acts = {a.name: a for a in bpy.data.actions}; ready = {}
    for o in b.values(): link(o); o.hide_render = True
    for m, action, frame, look, board in spots:
        key = look % 6, action, frame, board
        if key not in ready:
            rig.animation_data_clear(); d = rig.animation_data_create(); d.action = acts[action]; d.action_slot = acts[action].slots[0]; s.frame_set(frame); me = bpy.data.meshes.new_from_object(looks[key[0]].evaluated_get(bpy.context.evaluated_depsgraph_get())); g = looks[key[0]].vertex_groups.find('board')
            if not board:
                for v in looks[key[0]].data.vertices:
                    if any(q.group == g and q.weight > .5 for q in v.groups): me.vertices[v.index].co = (0, 0, 0)
            ready[key] = me
        add('Surfer', ready[key], m)


def crowd(at, kind, up=lambda p: p):
    """both halves of the crowd, seen from the middle. kind: running towards each other, or the crash"""
    R = random.Random(8); L = []; put = lambda x, y, z=0: Matrix.Translation(up(at @ V((x, y, 0))) + V((0, 0, z))); yaw = at.to_euler().z; turn = lambda a: Matrix.Rotation(yaw + a, 4, 'Z')
    if kind == 'run':
        for s in (1, -1):
            for i in range(14):
                row = i % 4; x = 3.4 + 2.35 * (i // 4) + .5 * (row % 2) + R.uniform(-.5, .5); y = (-5.0, -3.5, 3.5, 5.0)[row] + R.uniform(-.35, .35); confused = i in (3, 9, 12); L.append((put(s * x, y) @ turn(-s * pi / 2 * (.25 if confused else 1) + R.uniform(-.25, .25)), 'Surfer_WhichWay' if confused else 'Run', (13 if s > 0 else 37) if confused else 1 + i * 7 % 18, i + (s > 0) * 2, not confused))
    else:
        for s in (1, -1):
            for i in range(7): x = .62 + .95 * (i % 3) + R.uniform(-.1, .15); y = -3.4 + 1.05 * i; L.append((put(s * x, y) @ turn(-s * pi / 2 + R.uniform(-.3, .3)), 'Surfer_Bonk', (8, 14, 11, 20, 9, 16, 26)[i], i * 2 + (s > 0), False))
            for i in range(5): x = 4.4 + 1.9 * i + R.uniform(-.4, .4); y = -2.6 + 1.7 * (i * 2 % 5) - 1; z = 1.3 + 2.4 * sin(pi * (i + .7) / 5.6); L.append((put(s * x, y, z) @ turn(-s * pi / 2 + R.uniform(-.4, .4)) @ Matrix.Rotation(-.7 - .5 * i, 4, 'X'), 'Surfer_Bonk', 31, i + (s > 0) * 3, False))
            for i in range(4): x = 12.6 + 1.7 * i; y = -3 + 2.1 * (i * 3 % 4); L.append((put(s * x, y) @ turn(-s * pi / 2 + R.uniform(-.3, .3)), 'Run', 1 + i * 5 % 18, i + 1, True))
    return L


def camera(at, target, lens):
    c = bpy.data.cameras.new('c'); o = link(bpy.data.objects.new('c', c)); o.location = at; o.rotation_euler = (V(target) - V(at)).to_track_quat('-Z', 'Y').to_euler(); c.lens = lens; c.clip_end = 4000; c.clip_start = .1; bpy.context.scene.camera = o


def render(name, w, h):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = SPP; s.cycles.use_denoising = True; s.cycles.denoiser = 'OPENIMAGEDENOISE'; s.cycles.max_bounces = 4; s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = w, h, 100
    os.makedirs(OUT, exist_ok=True); s.render.image_settings.file_format = 'PNG'; s.render.filepath = OUT + '/' + name + '.png'; bpy.ops.render.render(write_still=True); print('OUT', name, flush=True)


# ---------------------------------------------------------------- on the coast map
def coast(name):
    bpy.ops.wm.open_mainfile(filepath=ART + '/map-coast/map-coast.blend'); s = bpy.context.scene; g = bpy.data.objects['Sunbreak • ground']; gi = g.matrix_world.inverted()
    def ground(x, y): return (g.matrix_world @ g.ray_cast(gi @ V((x, y, 300)), V((0, 0, -1)))[1]).z
    for o in bpy.data.objects:
        if any(c.name.startswith('08') for c in o.users_collection): o.hide_render = True
    s.world.mist_settings.start = 60; s.world.mist_settings.depth = 700
    V_ = VIEWS[name]; group, turn, clip, t = V_['at']; m = bpy.data.objects['TowerGroup_%02d' % group].matrix_world; a = m.to_euler().z + radians(turn); c = m.translation; place = Matrix.Translation((c.x, c.y, ground(c.x, c.y) + .02)) @ Matrix.Rotation(a, 4, 'Z')
    tower(place, clip, t); main.name = name; main(place, ground, t); e, q, lens = [eval('(%s)' % k) for k in os.environ['CAM'].split(';')] if 'CAM' in os.environ else V_['camera']; e, q = place @ V(e), place @ V(q); e.z = max(e.z, ground(e.x, e.y) + 1.3); camera(e, q, lens); render(name, PX, round(PX * .625))


def buggy(m):
    with bpy.data.libraries.load(ART + '/hero-buggy/buggy.blend') as (a, b): b.collections = ['HERO BUGGY']
    o = link(bpy.data.objects.new('Buggy', None)); o.instance_type = 'COLLECTION'; o.instance_collection = b.collections[0]; o.matrix_world = m


def lighthouse(square, look_at, ground):
    p = bpy.data.objects['TowerSquare_%02d' % square].matrix_world.translation; a = atan2(look_at.y - p.y, look_at.x - p.x) + pi / 2; m = Matrix.Translation((p.x, p.y, ground(p.x, p.y))) @ Matrix.Rotation(a, 4, 'Z')
    for o in load(ART + '/lighthouse-tower/lighthouse-tower.blend', lambda n: n.startswith('GL_')).values(): link(o); o.matrix_basis = m @ o.matrix_basis if not o.parent else o.matrix_basis


CROWD_AT = (2.0, -19.5)


def main(place, ground, t):
    """the arrows lie on the road, the crowd believes both of them, and the car comes over the ramp"""
    w = lambda x, y: place @ V((x, y, 0)); yaw = place.to_euler().z; x, y = CROWD_AT; P = [w(x + dx, y + dy) for dx, dy in ((9, 0), (-9, 0), (0, 4), (0, -4))]; h = [ground(p.x, p.y) for p in P]; up = lambda p: V((p.x, p.y, ground(p.x, p.y)))
    ax, ay = (V((*P[0].xy, h[0])) - V((*P[1].xy, h[1]))).normalized(), (V((*P[2].xy, h[2])) - V((*P[3].xy, h[3]))).normalized(); n = ax.cross(ay).normalized(); m = Matrix((ax, n.cross(ax), n)).transposed().to_4x4(); c = w(x, y); lift = lambda dx, dy: ground(*(c + ax * dx + ay * dy).xy) - (c + ax * dx + ay * dy).z; m.translation = V((c.x, c.y, c.z + max(lift(dx, dy) for dx in range(-10, 11, 2) for dy in (-2, 0, 2)) + .06))
    view = VIEWS[main.name]; O = posed(ROAD, 'RoadOrders', view['road'])
    for o in O.values(): o.matrix_world = m @ o.matrix_basis
    crew(crowd(Matrix.Translation(c) @ Matrix.Rotation(yaw, 4, 'Z'), view['crowd'], up)); lighthouse(33, w(20, -46), ground); b = view['car']; g = ground(*w(b[0], b[1]).xy); buggy(Matrix.Translation((*w(b[0], b[1]).xy, g + b[2])) @ Matrix.Rotation(yaw + radians(b[3]), 4, 'Z') @ Matrix.Rotation(radians(b[4]), 4, 'X'))


# car: x, y, height above the ground, turned, nose up
VIEWS = {
    'orders': dict(at=(9, 180, 'Orders', .95), road=.5, crowd='run', car=(-16.5, -21.5, 0, 112, 0), camera=((-6, -57, 14.5), (.6, -4, 10.6), 27)),
    'crash': dict(at=(9, 180, 'Orders', 2.0), road=1.72, crowd='crash', car=(-19, -24, 0, 105, 0), camera=((-7, -46, 9), (.6, -10, 9.6), 25)),
    'score': dict(at=(9, 180, 'Score', 2.4), road=0, crowd='run', car=(.2, -9.5, 5.4, 4, -9), camera=((8.5, -38, 4.2), (.2, -4, 12.2), 25)),
}


# ---------------------------------------------------------------- on a plain background
def soft(target, size, az, el, energy, colour, width):
    a, e = radians(az), radians(el); v = V((sin(a) * cos(e), -cos(a) * cos(e), sin(e))); l = bpy.data.lights.new('L', 'AREA'); l.shape = 'DISK'; l.size = size * width; l.energy = energy * size * size; l.color = colour; o = link(bpy.data.objects.new('L', l)); o.location = target + v * size * 2.2; o.rotation_euler = (-v).to_track_quat('-Z', 'Y').to_euler()


# clip, second, azimuth, height, target, metres the picture is wide, width : height
STUDIO = {
    'front': ('Idle', 1.6, 6, 6, (.4, 0, 13.2), 39, 1.25),
    'back': ('Idle', 1.2, 160, 10, (.4, 0, 13.2), 39, 1.25),
    'heads': ('Idle', 1.3, 4, 2, (0, -1.5, 21.9), 16.5, 1.25),
    'kid': ('Idle', .3, 8, 6, (0, -4, 14.3), 11, 1),
    'shout': ('Orders', .85, 3, 1, (0, -1, 19.6), 27, 1.6),
    'bonk': ('Orders', 2.0, 5, 2, (0, -1, 20.4), 21, 1.25),
    'score': ('Score', 2.45, 3, 2, (0, -1, 18.6), 25, 1.25),
    'towel': ('KnockedOut', 3.0, 6, 4, (.4, -1.5, 17.2), 20, 1),
    'plan': ('Idle', 1.6, -6, 6, (-11.4, -3.3, 3.0), 9.5, 1.25),
    'coolers': ('Idle', 1.6, -4, 10, (12.9, -4.4, 2.2), 8.5, 1.25),
    'road': (None, 0, 0, 34, (0, 0, .6), 27.5, 1.9),
    'surfers': (None, 0, 0, 7, (0, 0, .95), 14.5, 4),
    'distance': ('Score', 2.0, 0, 5, (0, 0, 13.8), 118, 3),
}


def studio(name):
    clip, t, az, el, target, wide, shape = STUDIO[name]; tag = os.getenv('LOD', ''); bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene
    if name == 'distance': [tower(Matrix.Translation((k * 38, 0, 0)), clip, t, q) for k, q in ((-1, ''), (0, '_LOD1'), (1, '_LOD2'))]
    elif name == 'road': posed(ROAD, 'RoadOrders', .5); crew(crowd(Matrix(), 'run'))
    elif name == 'surfers': crew([(Matrix.Translation((-6.2 + 2.1 * i, 0, 0)) @ Matrix.Rotation(0 if i < 2 else 1.1, 4, 'Z'), *k, i, False) for i, k in enumerate((('Surfer_WhichWay', 13), ('Surfer_WhichWay', 37), ('Surfer_Bonk', 2), ('Surfer_Bonk', 8), ('Surfer_Bonk', 20), ('Surfer_Bonk', 27), ('Surfer_Bonk', 40)))])
    else: tower(Matrix(), clip, t, tag and '_' + tag)
    n = 24; r_ = 30.; prof = [(-400, 0)] + [(60 + r_ * sin(pi / 2 * k / n), r_ - r_ * cos(pi / 2 * k / n)) for k in range(n + 1)] + [(60 + r_, 500)]        # floor and wall in one sweep, so there is no horizon
    g = bpy.data.meshes.new('floor'); g.from_pydata([(x, y, z) for y, z in prof for x in (-600, 600)], [], [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(len(prof) - 1)]); g.polygons.foreach_set('use_smooth', [True] * len(g.polygons)); o = link(bpy.data.objects.new('floor', g)); o.rotation_euler.z = radians(az)
    m = bpy.data.materials.new('floor'); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; p.inputs[0].default_value = (.40, .50, .60, 1); p.inputs['Roughness'].default_value = .95; g.materials.append(m)
    s.world = bpy.data.worlds.new('w'); s.world.use_nodes = True; w = s.world.node_tree.nodes['Background']; w.inputs[0].default_value = (.80, .88, 1, 1); w.inputs[1].default_value = .55
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = .32
    target = V(target); k = 1 if wide > 5 else .16; mid = V((target.x, 0, 13 * k)) if wide > 12 else target; big = 34 * k; soft(mid, big, az - 42, 40, 38, (1, .95, .87), 1.); soft(mid, big, az + 58, 16, 13, (.80, .90, 1), 1.4); soft(mid, big, az + 172, 46, 34, (1, 1, 1), .9)
    a, e = radians(az), radians(el); camera(target + V((sin(a) * cos(e), -cos(a) * cos(e), sin(e))) * wide * 70 / 36, target, 70); render('studio-' + name + ('-' + tag.lower() if tag else ''), PX, round(PX / shape))


if __name__ == '__main__':
    kind, names = sys.argv[1], sys.argv[2:]
    for n in names or (VIEWS if kind == 'coast' else STUDIO): (coast if kind == 'coast' else studio)(n)
