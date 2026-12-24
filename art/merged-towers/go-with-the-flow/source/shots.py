"""Pictures from the finished files only (go-with-the-flow.blend, moves.json, surfer-flow.blend), so they also show that those files work.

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
    O = load(HOME + '/go-with-the-flow.blend', [n + tag for n in names]); O = {n[:len(n) - len(tag)] if tag else n: o for n, o in O.items()}
    for n, o in O.items():
        link(o); o.animation_data_clear(); o.rotation_mode = 'QUATERNION'; p = J['parts'][n]; o.location = p['position']; r = p['rotation_xyzw']; o.rotation_quaternion = (r[3], *r[:3]); o.scale = p.get('size', (1, 1, 1)); o.hide_viewport = o.hide_render = False
    if clip:
        c = C[clip]; k = round(t * c['fps'])
        for n, e in c['parts'].items():
            if n in O: at = lambda v: v[min(k, len(v) - 1)]; o = O[n]; r = at(e['rot']); o.location = at(e['loc']); o.rotation_quaternion = (r[3], *r[:3]); o.scale = at(e.get('size', [[1, 1, 1]]))
    for n, o in O.items(): o.hide_render = o.scale.x < .01
    return O


def tower(place=Matrix(), clip=None, t=0., tag=''):
    O = posed([n for n in J['parts'] if n not in ROAD], clip, t, tag); O['GF_Base'].matrix_world = place; return O


def crew(spots):
    """spots: (matrix, clip of the surfer, frame, look, has a ring). Those in a ring also wear slices"""
    s = bpy.context.scene; b = load(ART + '/surfers/crowd/surfer-crowd.blend', lambda n: n.endswith('_LOD0') or n == 'surfer-crowd', True); rig = next(o for o in b.values() if o.type == 'ARMATURE'); looks = [o for o in b.values() if o.type == 'MESH']
    with bpy.data.libraries.load(HOME + '/surfer-flow.blend') as (a, c): c.actions = list(a.actions)
    acts = {a.name: a for a in bpy.data.actions}; ready = {}; own = load(HOME + '/go-with-the-flow.blend', ['GF_Ring', 'GF_Surfer_Slices'])
    for o in b.values(): link(o); o.hide_render = True
    for m, action, frame, look, ring in spots:
        key = look % 6, action, frame
        if key not in ready:
            rig.animation_data_clear(); d = rig.animation_data_create(); d.action = acts[action]; d.action_slot = acts[action].slots[0]; s.frame_set(frame); me = bpy.data.meshes.new_from_object(looks[key[0]].evaluated_get(bpy.context.evaluated_depsgraph_get())); g = looks[key[0]].vertex_groups.find('board')
            if ring:
                for v in looks[key[0]].data.vertices:        # no surfboard in the bath
                    if any(q.group == g and q.weight > .5 for q in v.groups): me.vertices[v.index].co = (0, 0, 0)
            ready[key] = me, rig.pose.bones['head'].matrix @ rig.data.bones['head'].matrix_local.inverted() @ Matrix.Translation((0, -.09, 1.313))
        me, head = ready[key]; add('Surfer', me, m)
        if ring: add('Ring', own['GF_Ring'].data, m if ring != 'left' else m @ Matrix.Rotation(.5, 4, 'X')); add('Slices', own['GF_Surfer_Slices'].data, m @ head)


def drifting(at, n, t, size=1.):
    """n surfers going round, clockwise from above, a little deeper with every turn. The last ones go down the hole"""
    L = []
    for i in range(n):
        u = (i + .5) / n; r = 10 * size * (.30 + .58 * u ** .7); a = i * 2.39996 - tau * t / 8 * (1.6 - .6 * u); h = .10 + .62 * (1 - max(0, 1 - r / size / 10) ** 2.4); p = V((r * cos(a), r * sin(a), h + .10)); L.append((at @ Matrix.Translation(p) @ Matrix.Rotation(a + i * 1.9, 4, 'Z') @ Matrix.Rotation(-.10, 4, 'X'), 'Surfer_Drift', 1 + i * 13 % 96, i, True))
    L.append((at @ Matrix.Translation((0, 0, .60)) @ Matrix.Rotation(-.3, 4, 'Z'), 'Surfer_DriftDown', 24, 3, 'left')); return L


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
    tower(place, clip, t); main(place, ground, t); e, q, lens = [eval('(%s)' % k) for k in os.environ['CAM'].split(';')] if 'CAM' in os.environ else V_['camera']; e, q = place @ V(e), place @ V(q); e.z = max(e.z, ground(e.x, e.y) + 1.3); camera(e, q, lens); render(name, PX, round(PX * .625))


def buggy(m):
    with bpy.data.libraries.load(ART + '/hero-buggy/buggy.blend') as (a, b): b.collections = ['HERO BUGGY']
    o = link(bpy.data.objects.new('Buggy', None)); o.instance_type = 'COLLECTION'; o.instance_collection = b.collections[0]; o.matrix_world = m


def lighthouse(square, look_at, ground):
    p = bpy.data.objects['TowerSquare_%02d' % square].matrix_world.translation; a = atan2(look_at.y - p.y, look_at.x - p.x) + pi / 2; m = Matrix.Translation((p.x, p.y, ground(p.x, p.y))) @ Matrix.Rotation(a, 4, 'Z')
    for o in load(ART + '/lighthouse-tower/lighthouse-tower.blend', lambda n: n.startswith('GL_')).values(): link(o); o.matrix_basis = m @ o.matrix_basis if not o.parent else o.matrix_basis


POOL_AT = (2.5, -23.5)


def main(place, ground, t):
    """the whirlpool lies along the road, the car goes round it, and the rest of the crowd is still surfing in"""
    R = random.Random(5); w = lambda x, y: place @ V((x, y, 0)); yaw = place.to_euler().z; x, y = POOL_AT; P = [w(x + dx, y + dy) for dx, dy in ((8, 0), (-8, 0), (0, 8), (0, -8))]; h = [ground(p.x, p.y) for p in P]
    ax, ay = (V((*P[0].xy, h[0])) - V((*P[1].xy, h[1]))).normalized(), (V((*P[2].xy, h[2])) - V((*P[3].xy, h[3]))).normalized(); n = ax.cross(ay).normalized(); m = Matrix((ax, n.cross(ax), n)).transposed().to_4x4(); c = w(x, y); top = max(ground((c + (ax * cos(q) + ay * sin(q)) * r).x, (c + (ax * cos(q) + ay * sin(q)) * r).y) - (sum(h) / 4 + (ax * cos(q) + ay * sin(q)).z * r) for q in [tau * i / 16 for i in range(16)] for r in (3, 6, 9.5)); m.translation = V((c.x, c.y, sum(h) / 4 + max(0, top) + .25))
    O = posed([k for k in ROAD if k.startswith('GF_Pool')], 'PoolFast', t % 4)
    for o in O.values(): o.matrix_world = m @ o.matrix_basis
    spots = drifting(m, 17, t)
    for i in range(16): p = w(x + 15 + 2.3 * (i % 8) + R.uniform(-.6, .6), y - 4.5 + 2.6 * (i // 8) + R.uniform(-.7, .7)); spots.append((Matrix.Translation((p.x, p.y, ground(p.x, p.y))) @ Matrix.Rotation(yaw - pi / 2 + R.uniform(-.3, .3), 4, 'Z'), 'Run', 1 + i * 7 % 18, i, False))
    crew(spots); lighthouse(33, w(20, -46), ground); p = w(x - 13.4, y + 1.0); buggy(Matrix.Translation((p.x, p.y, ground(p.x, p.y))) @ Matrix.Rotation(yaw + radians(BUGGY), 4, 'Z'))


BUGGY = 146
VIEWS = {'flow': dict(at=(9, 180, 'Faster', .4), camera=((-6, -60, 14), (-.5, -4, 9.8), 28)), 'pool': dict(at=(9, 180, 'Faster', .4), camera=((-15, -39, 11), (4, -18, 1.6), 27))}


# ---------------------------------------------------------------- on a plain background
def soft(target, size, az, el, energy, colour, width):
    a, e = radians(az), radians(el); v = V((sin(a) * cos(e), -cos(a) * cos(e), sin(e))); l = bpy.data.lights.new('L', 'AREA'); l.shape = 'DISK'; l.size = size * width; l.energy = energy * size * size; l.color = colour; o = link(bpy.data.objects.new('L', l)); o.location = target + v * size * 2.2; o.rotation_euler = (-v).to_track_quat('-Z', 'Y').to_euler()


# clip, second, azimuth, height, target, metres the picture is wide, width : height
STUDIO = {
    'front': ('Idle', .6, 6, 6, (0, 0, 13.3), 41, 1.25),
    'back': ('Idle', 1.2, 155, 12, (0, 0, 13.3), 41, 1.25),
    'gurgle': ('Idle', .4, 14, 5, (-3, -2, 11.6), 17, 1),
    'peek': ('Faster', .4, 8, 4, (-3, -2, 12.2), 15, 1),
    'max': ('Idle', 1.0, -10, 3, (10, -1, 10.2), 13.5, 1),
    'hush': ('Shush', .45, -14, 3, (9.6, -2, 11.2), 11, 1),
    'fountain': ('Idle', 1.62, -14, 5, (-12.2, 0, 16.2), 18, .8),
    'tub': ('Idle', 1.0, 12, 16, (.5, -3, 2.6), 17, 1.6),
    'bliss': (None, 0, 14, 40, (0, 0, .3), 26, 1.5),
    'ring': (None, 0, 20, 24, (0, 0, .55), 3.4, 1),
    'distance': ('Idle', .6, 0, 5, (0, 0, 13.8), 118, 3),
}


def studio(name):
    clip, t, az, el, target, wide, shape = STUDIO[name]; tag = os.getenv('LOD', ''); bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene
    if name == 'distance': [tower(Matrix.Translation((k * 38, 0, 0)), clip, t, q) for k, q in ((-1, ''), (0, '_LOD1'), (1, '_LOD2'))]
    elif name == 'bliss': posed([k for k in ROAD if k.startswith('GF_Pool')], 'PoolDrift', 1); crew(drifting(Matrix(), 17, 1))
    elif name == 'ring': crew([(Matrix.Translation((0, 0, .35)), 'Surfer_Drift', 20, 1, True)])
    else: tower(Matrix(), clip, t, tag and '_' + tag)
    n = 24; r_ = 30.; prof = [(-400, 0)] + [(60 + r_ * sin(pi / 2 * k / n), r_ - r_ * cos(pi / 2 * k / n)) for k in range(n + 1)] + [(60 + r_, 500)]        # floor and wall in one sweep, so there is no horizon
    g = bpy.data.meshes.new('floor'); g.from_pydata([(x, y, z) for y, z in prof for x in (-600, 600)], [], [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(len(prof) - 1)]); g.polygons.foreach_set('use_smooth', [True] * len(g.polygons)); o = link(bpy.data.objects.new('floor', g)); o.rotation_euler.z = radians(az)
    m = bpy.data.materials.new('floor'); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; p.inputs[0].default_value = (.40, .50, .60, 1); p.inputs['Roughness'].default_value = .95; g.materials.append(m)
    s.world = bpy.data.worlds.new('w'); s.world.use_nodes = True; w = s.world.node_tree.nodes['Background']; w.inputs[0].default_value = (.80, .88, 1, 1); w.inputs[1].default_value = .55
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = .32
    target = V(target); k = 1 if wide > 5 else .16; mid = V((0, 0, 13 * k)); big = 34 * k; soft(mid, big, az - 42, 40, 38, (1, .95, .87), 1.); soft(mid, big, az + 58, 16, 13, (.80, .90, 1), 1.4); soft(mid, big, az + 172, 46, 34, (1, 1, 1), .9)
    a, e = radians(az), radians(el); camera(target + V((sin(a) * cos(e), -cos(a) * cos(e), sin(e))) * wide * 70 / 36, target, 70); render('studio-' + name + ('-' + tag.lower() if tag else ''), PX, round(PX / shape))


if __name__ == '__main__':
    kind, names = sys.argv[1], sys.argv[2:]
    for n in names or (VIEWS if kind == 'coast' else STUDIO): (coast if kind == 'coast' else studio)(n)
