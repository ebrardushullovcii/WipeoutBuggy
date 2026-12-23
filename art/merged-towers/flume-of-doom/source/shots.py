"""Pictures from the finished files only (flume-of-doom.blend, moves.json, surfer-flume.blend), so they also show that those files work.

python shots.py coast [name ...]     on the coast map, next to a finished tower, with the buggy and the crowd
python shots.py studio [name ...]    large close-ups on a plain background
Settings go in front: PX=2000 SPP=64 OUT=folder"""
import json
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import bpy
from math import *
from mathutils import Matrix, Quaternion
from mathutils import Vector as V

import clips
import path

HOME = os.path.dirname(HERE); ART = os.path.normpath(HOME + '/../..'); PX = int(os.getenv('PX', '1000')); SPP = int(os.getenv('SPP', '16')); OUT = os.path.abspath(os.getenv('OUT', HERE + '/work'))
J = json.load(open(HOME + '/parts.json')); C = json.load(open(HOME + '/moves.json'))['clips']; X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1))


def load(file, names, actions=False):
    with bpy.data.libraries.load(file) as (a, b):
        b.objects = list(names) if not callable(names) else [n for n in a.objects if names(n)]
        if actions: b.actions = list(a.actions)
    return {o.name.split('.')[0]: o for o in b.objects if o}


def link(o): bpy.context.scene.collection.objects.link(o); return o
def add(name, mesh, m): o = link(bpy.data.objects.new(name, mesh)); o.matrix_world = m; return o


def tower(place=Matrix(), clip=None, t=0., tag='', only=None):
    """the finished tower, posed from moves.json"""
    O = load(HOME + '/flume-of-doom.blend', [n + tag for n in J['parts']]); O = {n[:len(n) - len(tag)] if tag else n: o for n, o in O.items()}; shown = {}
    for n, o in O.items():
        link(o); o.animation_data_clear(); o.rotation_mode = 'QUATERNION'; p = J['parts'][n]; o.location = p['position']; r = p['rotation_xyzw']; o.rotation_quaternion = (r[3], *r[:3]); o.scale = p.get('size', (1, 1, 1)); o.hide_viewport = False
    if clip:
        c = C[clip]; k = round(t * c['fps'])
        for n, e in c['parts'].items():
            at = lambda v: v[min(k, len(v) - 1)]; o = O[n]; r = at(e['rot']); o.location = at(e['loc']); o.rotation_quaternion = (r[3], *r[:3]); o.scale = at(e.get('size', [[1, 1, 1]]))
    for n, o in O.items():
        q = o; big = 1.
        while q and 'hidden_except' in J['parts'][n]: big = min(big, q.scale.x); q = q.parent
        o.hide_render = ('hidden_except' in J['parts'][n] and (clip != 'Ride' or big < .02)) or bool(only and not n.startswith(only))
    O['FD_Base'].matrix_world = place; return O


def crew(place, t, flyers=True, ride=True, crowd=()):
    """six different surfers on the slide and in the air. crowd: (x, y, z, way they look in degrees, clip) for others"""
    s = bpy.context.scene; b = load(ART + '/surfers/crowd/surfer-crowd.blend', lambda n: n.endswith('_LOD0') or n == 'surfer-crowd', True); rig = next(o for o in b.values() if o.type == 'ARMATURE'); looks = [o for o in b.values() if o.type == 'MESH']
    with bpy.data.libraries.load(HOME + '/surfer-flume.blend') as (a, c): c.actions = list(a.actions)
    acts = {a.name: a for a in bpy.data.actions}; ready = {}
    for o in b.values(): link(o); o.hide_render = True

    def body(look, action, frame):
        key = look, action, frame
        if key not in ready:
            rig.animation_data_clear(); d = rig.animation_data_create(); d.action = acts[action]; d.action_slot = acts[action].slots[0]; s.frame_set(frame); me = bpy.data.meshes.new_from_object(looks[look].evaluated_get(bpy.context.evaluated_depsgraph_get())); g = looks[look].vertex_groups.find('board')
            for v in looks[look].data.vertices:                # no surfboard on a water slide
                if any(q.group == g and q.weight > .5 for q in v.groups): me.vertices[v.index].co = (0, 0, 0)
            ready[key] = me
        return ready[key]
    for i, (x, y, z, way, action) in enumerate(crowd): add('Surfer', body(i % 6, action, 1 + i * 7 % 18), Matrix.Translation((x, y, z)) @ Matrix.Rotation(radians(way), 4, 'Z'))
    for i in range(clips.RIDERS if ride else 0):
        m = clips.rider(i, t); f = 1 + int(t * 30 + i * 5) % 24; u = t - clips.OUT[i]
        if m.to_scale().x > .5: add('Rider', body(i % 6, 'Surfer_FlumeRide', f), place @ m)
        if u > 0 and flyers:                                  # a hundred metres in about three seconds
            d = V((sin(i * 2.4) * .22, -1, .40)).normalized() * 36; add('Flyer', body(i % 6, 'Surfer_FlumeOut', f), place @ Matrix.Translation(path.RIDE.at(path.RIDE.length)[0] + d * u - Z * 6 * u * u) @ Matrix.Rotation(i * 1.3, 4, 'Z'))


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
    tower(place, clip, t)
    if name == 'top':
        camera((c.x, c.y, 200), (c.x, c.y + .01, 0), 40); render(name, PX, PX); return
    V_['more'](place, ground, t); e, q, lens = V_['camera']; e, q = place @ V(e), place @ V(q); e.z = max(e.z, ground(e.x, e.y) + 1.3); camera(e, q, lens); render(name, PX, round(PX * .625))


def buggy(m):
    with bpy.data.libraries.load(ART + '/hero-buggy/buggy.blend') as (a, b): b.collections = ['HERO BUGGY']
    o = link(bpy.data.objects.new('Buggy', None)); o.instance_type = 'COLLECTION'; o.instance_collection = b.collections[0]; o.matrix_world = m


def lighthouse(square, look_at, ground):
    p = bpy.data.objects['TowerSquare_%02d' % square].matrix_world.translation; a = atan2(look_at.y - p.y, look_at.x - p.x) + pi / 2; m = Matrix.Translation((p.x, p.y, ground(p.x, p.y))) @ Matrix.Rotation(a, 4, 'Z')
    for o in load(ART + '/lighthouse-tower/lighthouse-tower.blend', lambda n: n.startswith('GL_')).values(): link(o); o.matrix_basis = m @ o.matrix_basis if not o.parent else o.matrix_basis


def main(place, ground, t):
    """he sucks them off the road"""
    R = random.Random(6); w = lambda x, y: place @ V((x, y, 0)); crowd = []; mouth = w(-9, -7.6)
    for i in range(26):
        p = w(-9 + R.uniform(-9, 8), -11.5 - i * .42 - R.uniform(0, 1.5)); crowd.append((p.x, p.y, ground(p.x, p.y), degrees(atan2(mouth.y - p.y, mouth.x - p.x)) + 90 + R.uniform(-25, 25), 'Run'))
    crew(place, t, crowd=crowd); lighthouse(33, w(20, -46), ground); p = w(11, -21); buggy(Matrix.Translation((p.x, p.y, ground(p.x, p.y))) @ Matrix.Rotation(place.to_euler().z + radians(-60), 4, 'Z'))


VIEWS = {'top': dict(at=(9, 0, None, 0)),
    'ride': dict(at=(9, 180, 'Ride', 2.5), more=main, camera=((5, -53.5, 6), (-3.2, 0, 14.6), 27)),
    'riders': dict(at=(9, 180, 'Ride', 1.93), more=main, camera=((-27, 27, 36), (-3, 1.0, 18), 30))}


# ---------------------------------------------------------------- on a plain background
def soft(target, size, az, el, energy, colour, width):
    a, e = radians(az), radians(el); v = V((sin(a) * cos(e), -cos(a) * cos(e), sin(e))); l = bpy.data.lights.new('L', 'AREA'); l.shape = 'DISK'; l.size = size * width; l.energy = energy * size * size; l.color = colour; o = link(bpy.data.objects.new('L', l)); o.location = target + v * size * 2.2; o.rotation_euler = (-v).to_track_quat('-Z', 'Y').to_euler()


# clip, second, azimuth, height, target, metres the picture is wide, width : height, only parts that start with
STUDIO = {
    'front': ('Idle', 0, 8, 7, (0, 0, 14.2), 42, 1.25, None),
    'back': ('Idle', 1, 155, 12, (0, 0, 14), 42, 1.25, None),
    'gurgle': ('Idle', 4.3, 24, 7, (-9, -3, 7.9), 20, 1, None),
    'gurgle-sucks': ('Ride', 1.3, 30, 14, (-9, -4, 6.8), 18, 1, None),
    'kicker': ('Idle', .4, -14, 5, (9, -1, 10.6), 17, 1, None),
    'kicker-six': ('Ride', 3.0, 14, 3, (9, -1, 12.6), 13.5, 1, None),
    'kid': ('Idle', 1.6, -32, 8, (8.9, -2.6, 11.15), 5.2, 1, None),
    'ruler': ('Idle', 0, 10, 4, (3.4, 0, 22.6), 12, 1, None),
    'megaphone': ('Ride', 2.5, -38, 6, (-1.8, -7, 26.2), 14, 1, None),
    'riders': ('Ride', 1.93, -30, 42, (-13.2, 0, 22), 11, 1.25, None),
    'elbow': ('Idle', 0, 150, 16, (-8, 4, 6), 17, 1, None),
    'distance': ('Idle', 0, 0, 5, (0, 0, 14.5), 128, 3, None),
    'queue': ('Idle', 0, 4, 9, (-10.6, -6, 2.9), 10, 1, None),
}


def studio(name):
    clip, t, az, el, target, wide, shape, only = STUDIO[name]; tag = os.getenv('LOD', ''); bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene
    if name == 'distance': [tower(Matrix.Translation((k * 41, 0, 0)), clip, t, q) for k, q in ((-1, ''), (0, '_LOD1'), (1, '_LOD2'))]
    else: tower(Matrix(), clip, t, tag and '_' + tag, only)
    if clip == 'Ride': crew(Matrix(), t)
    n = 24; r_ = 30.; prof = [(-400, 0)] + [(60 + r_ * sin(pi / 2 * k / n), r_ - r_ * cos(pi / 2 * k / n)) for k in range(n + 1)] + [(60 + r_, 500)]        # floor and wall in one sweep, so there is no horizon
    g = bpy.data.meshes.new('floor'); g.from_pydata([(x, y, z) for y, z in prof for x in (-600, 600)], [], [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(len(prof) - 1)]); g.polygons.foreach_set('use_smooth', [True] * len(g.polygons)); o = link(bpy.data.objects.new('floor', g)); o.rotation_euler.z = radians(az)
    m = bpy.data.materials.new('floor'); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; p.inputs[0].default_value = (.40, .50, .60, 1); p.inputs['Roughness'].default_value = .95; g.materials.append(m)
    s.world = bpy.data.worlds.new('w'); s.world.use_nodes = True; w = s.world.node_tree.nodes['Background']; w.inputs[0].default_value = (.80, .88, 1, 1); w.inputs[1].default_value = .55
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = .32
    target = V(target); big = 34; mid = V((0, 0, 13)); soft(mid, big, az - 42, 40, 38, (1, .95, .87), 1.); soft(mid, big, az + 58, 16, 13, (.80, .90, 1), 1.4); soft(mid, big, az + 172, 46, 34, (1, 1, 1), .9)
    a, e = radians(az), radians(el); camera(target + V((sin(a) * cos(e), -cos(a) * cos(e), sin(e))) * wide * 70 / 36, target, 70); render('studio-' + name + ('-' + tag.lower() if tag else ''), PX, round(PX / shape))


if __name__ == '__main__':
    kind, names = sys.argv[1], sys.argv[2:]
    for n in names or [k for k in (VIEWS if kind == 'coast' else STUDIO) if k != 'top']: (coast if kind == 'coast' else studio)(n)
