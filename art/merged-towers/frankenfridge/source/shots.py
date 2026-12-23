"""Pictures from the finished files only (frankenfridge.blend, snowman.blend, surfer-hugged.blend, moves.json), so they also show that those files work.

python shots.py coast [name ...]     on the coast map, with the buggy, the crowd and a finished tower
python shots.py studio [name ...]    large close-ups on a plain background
Settings go in front: PX=2000 SPP=64 OUT=folder"""
import json
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import bpy
from math import *
from mathutils import Matrix
from mathutils import Vector as V

HOME = os.path.dirname(HERE); ART = os.path.normpath(HOME + '/../..'); PX = int(os.getenv('PX', '900')); SPP = int(os.getenv('SPP', '12')); OUT = os.path.abspath(os.getenv('OUT', HERE + '/work'))
J = json.load(open(HOME + '/parts.json')); C = json.load(open(HOME + '/moves.json'))['clips']; LOOKS = ('Topper', 'Sparky', 'Bobble'); FLIP = Matrix.Rotation(pi, 4, 'Z')


def load(file, names):
    with bpy.data.libraries.load(file) as (a, b): b.objects = [n for n in a.objects if names(n)]
    return {o.name.split('.')[0]: o for o in b.objects if o}


def link(o): bpy.context.scene.collection.objects.link(o); return o
def add(name, mesh, m): o = link(bpy.data.objects.new(name, mesh)); o.matrix_world = m; return o


def tower(place=Matrix(), clip='Idle', t=0., tag='', only=None):
    """the finished tower, posed from moves.json"""
    want = {n + tag for n in J['parts']}; O = load(HOME + '/frankenfridge.blend', lambda n: n in want); O = {n[:len(n) - len(tag)] if tag else n: o for n, o in O.items()}; c = C[clip]; k = round(t * c['fps'])
    for n, o in O.items():
        link(o); o.animation_data_clear(); o.rotation_mode = 'QUATERNION'; p = J['parts'][n]; e = c['parts'].get(n, {}); at = lambda v: v[min(k, len(v) - 1)]; r = at(e['rot']) if e else p['rotation_xyzw']; o.location = at(e['loc']) if e else p['position']; o.rotation_quaternion = (r[3], *r[:3]); o.scale = at(e.get('size', [[1, 1, 1]])) if e else p.get('size', (1, 1, 1)); o.hide_viewport = False
        o.hide_render = o.scale.x < .02 or ('hidden_except' in p and clip != 'Attack') or bool(only and not n.startswith(only))
    O['FF_Base'].matrix_world = place; return O


class Cast:
    """snowmen and surfers, frozen in one frame of their clips. people: (matrix, look, clip, frame)"""
    def __init__(self):
        self.ready = {}
        with bpy.data.libraries.load(HOME + '/snowman.blend') as (a, b): b.objects = ['Snowman'] + ['Snowman_' + n for n in LOOKS]; b.actions = list(a.actions)
        self.snow = b.objects[0]; self.men = b.objects[1:]
        with bpy.data.libraries.load(ART + '/surfers/crowd/surfer-crowd.blend') as (a, b): b.objects = ['surfer-crowd'] + sorted(n for n in a.objects if n.endswith('_LOD0')); b.actions = list(a.actions)
        self.rig = b.objects[0]; self.surfers = b.objects[1:]
        with bpy.data.libraries.load(HOME + '/surfer-hugged.blend') as (a, b): b.actions = list(a.actions)
        for o in (self.snow, *self.men, self.rig, *self.surfers): link(o); o.hide_render = True; o.hide_viewport = False
        self.acts = {a.name: a for a in bpy.data.actions}

    def body(self, rig, mesh, clip, frame):
        key = mesh.name, clip, frame
        if key not in self.ready:
            rig.animation_data_clear(); d = rig.animation_data_create(); d.action = self.acts[clip]; d.action_slot = self.acts[clip].slots[0]; bpy.context.scene.frame_set(frame); self.ready[key] = bpy.data.meshes.new_from_object(mesh.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        return self.ready[key]

    def man(self, m, look, clip, frame): return add('Snowman', self.body(self.snow, self.men[look], 'Snowman_' + clip, frame), m)
    def surfer(self, m, look, clip, frame): return add('Surfer', self.body(self.rig, self.surfers[look % 6], clip, frame), m)
    def hug(self, m, look, who, frame): self.man(m, look, 'Hug', frame); self.surfer(m @ FLIP, who, 'Surfer_Hugged', 1 + frame * 5 % 24)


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
    s.world.mist_settings.start = 60; s.world.mist_settings.depth = 700; v = VIEWS[name]; m = bpy.data.objects['TowerGroup_09'].matrix_world; c = m.translation; place = Matrix.Translation((c.x, c.y, ground(c.x, c.y) + .02)) @ Matrix.Rotation(m.to_euler().z + pi, 4, 'Z')
    v['scene'](place, ground); e, q, lens = v['camera']; e, q = place @ V(e), place @ V(q); e.z = max(e.z, ground(e.x, e.y) + 1.2); camera(e, q, lens); render(name, PX, round(PX * .625))


def buggy(m):
    with bpy.data.libraries.load(ART + '/hero-buggy/buggy.blend') as (a, b): b.collections = ['HERO BUGGY']
    o = link(bpy.data.objects.new('Buggy', None)); o.instance_type = 'COLLECTION'; o.instance_collection = b.collections[0]; o.matrix_world = m


def lighthouse(square, look_at, ground):
    p = bpy.data.objects['TowerSquare_%02d' % square].matrix_world.translation; a = atan2(look_at.y - p.y, look_at.x - p.x) + pi / 2; m = Matrix.Translation((p.x, p.y, ground(p.x, p.y))) @ Matrix.Rotation(a, 4, 'Z')
    for o in load(ART + '/lighthouse-tower/lighthouse-tower.blend', lambda n: n.startswith('GL_')).values(): link(o); o.matrix_basis = m @ o.matrix_basis if not o.parent else o.matrix_basis


def on(place, ground, x, y, turn): p = place @ V((x, y, 0)); return Matrix.Translation((p.x, p.y, ground(p.x, p.y))) @ Matrix.Rotation(place.to_euler().z + radians(turn), 4, 'Z')


def march(place, ground, t=2.0):
    """three jump, the ones before them are already hugging"""
    tower(place, 'Attack', t); c = Cast(); R = random.Random(4); w = lambda x, y, a: on(place, ground, x, y, a)
    for i, (x, y, a, look, f) in enumerate(((-13.5, -17.5, -28, 0, 21), (-6.2, -19.5, 14, 2, 27), (1.6, -17.2, -22, 1, 33))): c.hug(w(x, y, a), look, (1, 4, 3)[i], f)
    for x, y, a, look, f in ((-9.8, -14.6, -8, 1, 8), (-2.6, -15.0, 6, 0, 22), (6.4, -15.5, 12, 2, 14)): c.man(w(x, y, a), look, 'March', f)
    spots = [(-13.5, -17.5), (-6.2, -19.5), (1.6, -17.2)]
    for i in range(34):
        for _ in range(60):
            x, y = R.uniform(-20, 9), R.uniform(-29, -18.5)
            if all(hypot(x - a, y - b) > 1.45 for a, b in spots) and not (y > -21 and hypot(x + 6.2, y + 19.5) < 2.6): break
        spots.append((x, y)); c.surfer(w(x, y, 180 + R.uniform(-28, 28)), i, 'Run', 1 + i * 7 % 18)
    buggy(w(12.5, -21, -62)); p = place @ V((-12, -60, 0)); lighthouse(33, p, ground)


def before(place, ground):
    """the same place with the two finished towers it is made of"""
    for x, file, keep in ((-9, 'freezer/freezer.blend', lambda n: n.startswith(('Core_', 'Cap_', 'Bill_'))), (9, 'lightning-tower/lightning-tower.blend', lambda n: n in ('LW_Body', 'LW_Lever', 'LW_Neck', 'LW_Head', 'LW_Jaw', 'LW_Brow_L', 'LW_Brow_R', 'LW_Eye_L', 'LW_Eye_R', 'LW_Ears', 'LW_Hair', 'LW_Electrode', 'LW_FX_Mouth', 'LW_FX_Idle'))):
        for o in load(ART + '/' + file, keep).values():
            link(o); o.hide_render = o.hide_viewport = False
            if not o.parent: o.matrix_basis = place @ Matrix.Translation((x, 0, 0)) @ o.matrix_basis
def after(place, ground): tower(place, 'Idle', 3.0)


VIEWS = {'march': dict(scene=march, camera=((3, -52, 5), (-7.5, 0, 13.0), 28)), 'street': dict(scene=lambda p, g: march(p, g, 1.9), camera=((-25, -31, 2.6), (-1.5, -8.0, 12.4), 23)), 'before': dict(scene=before, camera=((-6, -50, 5), (0, 0, 13), 30)), 'after': dict(scene=after, camera=((-6, -50, 5), (0, 0, 13), 30))}


# ---------------------------------------------------------------- on a plain background
def soft(target, size, az, el, energy, colour, width):
    a, e = radians(az), radians(el); v = V((sin(a) * cos(e), -cos(a) * cos(e), sin(e))); l = bpy.data.lights.new('L', 'AREA'); l.shape = 'DISK'; l.size = size * width; l.energy = energy * size * size; l.color = colour; o = link(bpy.data.objects.new('L', l)); o.location = target + v * size * 2.2; o.rotation_euler = (-v).to_track_quat('-Z', 'Y').to_euler()


def three(clip, frames): return lambda c: [c.man(Matrix.Translation((x, y, 0)) @ Matrix.Rotation(radians(a), 4, 'Z'), i, clip, f) for i, (x, y, a, f) in enumerate(((-2.7, 0, 10, frames[0]), (0, -.2, 0, frames[1]), (2.7, 0, -10, frames[2])))]
def hugs(c): c.hug(Matrix.Translation((-1.5, 0, 0)) @ Matrix.Rotation(radians(62), 4, 'Z'), 0, 4, 20); c.hug(Matrix.Translation((1.7, .3, 0)) @ Matrix.Rotation(radians(-58), 4, 'Z'), 2, 1, 30)
def life(c):
    for i, (clip, f) in enumerate((('Jump', 14), ('Jump', 32), ('March', 8), ('Hug', 8), ('Melt', 22), ('Melt', 46))): c.man(Matrix.Translation((-8.75 + 3.5 * i, 0, 1.0 if i == 0 else 0)), (0, 1, 2, 0, 1, 0)[i], clip, f)


# clip, second, azimuth, height, target, metres the picture is wide, width : height, only parts that start with, extra people
STUDIO = {
    'front': ('Idle', 3.0, -8, 5, (0, 0, 14.4), 35, 1., None, None), 'back': ('Idle', 1, 152, 12, (0, 0, 14.4), 36, 1., None, None),
    'face': ('Idle', 3.0, -6, 3, (.1, -2, 23.6), 12.4, 1.1, None, None), 'face-awake': ('Attack', 1.0, -4, 4, (.1, -2, 24.1), 13.5, 1.1, None, None), 'sleepy-side': ('Idle', 2.2, -52, 6, (-.6, -1, 23.4), 12.5, 1.1, None, None), 'awake-side': ('Idle', 3.2, 44, 5, (.9, -1, 24.0), 13, 1.1, None, None),
    'fridge': ('Attack', 1.45, -10, 6, (.9, -3, 13.8), 14.5, 1.25, None, None), 'door': ('Idle', 0, 0, 2, (0, -3.5, 14.0), 10, 1., None, None), 'arms': ('Idle', 3.0, -34, 4, (-6.6, -2, 13.2), 12, 1., None, None), 'clip': ('Idle', 3.0, -46, 4, (9.3, -2, 20.2), 10.5, 1., None, None),
    'cold-foot': ('Idle', 0, -14, 20, (-6.6, -1, 2.9), 13, 1.25, None, None), 'tyre-foot': ('Idle', 0, 6, 16, (7.8, -1, 2.6), 13.5, 1.25, None, None), 'lightning': ('Attack', .6, -10, 3, (0, 0, 19.5), 42, 1., None, None), 'knocked-out': ('KnockedOut', 1.6, -10, 6, (0, 0, 12.8), 34, 1., None, None),
    'snowmen': (None, 0, -8, 7, (0, 0, 1.95), 8.6, 1.6, None, three('March', (8, 1, 24))), 'snowman-face': (None, 0, -14, 4, (0, -.4, 2.75), 2.5, 1., None, lambda c: c.man(Matrix(), 0, 'March', 1)), 'hug': (None, 0, 0, 6, (.1, -.2, 1.85), 6.6, 1.5, None, hugs), 'life-of-a-snowman': (None, 0, 0, 7, (.6, 0, 2.2), 24, 3.6, None, life),
    'distance': ('Idle', 0, 0, 5, (0, 0, 14.8), 98, 2.9, None, None),
}


def studio(name):
    clip, t, az, el, target, wide, shape, only, extra = STUDIO[name]; tag = os.getenv('LOD', ''); bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene
    if name == 'distance': [tower(Matrix.Translation((k * 31, 0, 0)), clip, t, q) for k, q in ((-1, ''), (0, '_LOD1'), (1, '_LOD2'))]
    elif clip: tower(Matrix(), clip, t, tag and '_' + tag, only)
    if extra: extra(Cast())
    k_ = 1. if clip else .2; n = 24; r_ = 30.; prof = [(-400, 0)] + [(60 + r_ * sin(pi / 2 * k / n), r_ - r_ * cos(pi / 2 * k / n)) for k in range(n + 1)] + [(60 + r_, 500)]        # floor and wall in one sweep, so there is no horizon
    g = bpy.data.meshes.new('floor'); g.from_pydata([(x * k_, y * k_, z * k_) for y, z in prof for x in (-600, 600)], [], [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(len(prof) - 1)]); g.polygons.foreach_set('use_smooth', [True] * len(g.polygons)); o = link(bpy.data.objects.new('floor', g)); o.rotation_euler.z = radians(az)
    m = bpy.data.materials.new('floor'); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; p.inputs[0].default_value = (.40, .50, .60, 1); p.inputs['Roughness'].default_value = .95; g.materials.append(m); s.world = bpy.data.worlds.new('w'); s.world.use_nodes = True; w = s.world.node_tree.nodes['Background']; w.inputs[0].default_value = (.80, .88, 1, 1); w.inputs[1].default_value = .55
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = .32; target = V(target); big = 34 * k_; mid = V((0, 0, 13 * k_)); soft(mid, big, az - 42, 40, 38, (1, .95, .87), 1.); soft(mid, big, az + 58, 16, 13, (.80, .90, 1), 1.4); soft(mid, big, az + 172, 46, 34, (1, 1, 1), .9)
    a, e = radians(az), radians(el); camera(target + V((sin(a) * cos(e), -cos(a) * cos(e), sin(e))) * wide * 70 / 36, target, 70); render('studio-' + name + ('-' + tag.lower() if tag else ''), PX, round(PX / shape))


if __name__ == '__main__':
    kind, names = sys.argv[1], sys.argv[2:]
    for n in names or (VIEWS if kind == 'coast' else STUDIO): (coast if kind == 'coast' else studio)(n)
