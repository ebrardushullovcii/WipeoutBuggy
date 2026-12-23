"""Pictures on the coast map, from the finished file: python stage.py <picture> [percent] [samples] -> work/stage-<picture>.png

pictures: wash (the buggy drives through), sweep (the brush pushes everybody back to the beach), seat (what the driver sees), before (the two old towers, same camera as wash)
PAIR chooses the marker, for example PAIR=05.
"""
import os
import random
import sys
from math import atan2, cos, pi, radians, sin

import bpy
from mathutils import Matrix, Vector as V
from mathutils.bvhtree import BVHTree

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.dirname(os.path.dirname(HOME))
WHAT, PERCENT, SAMPLES = (sys.argv[1:] + ['wash', '40', '8'][len(sys.argv) - 1:])[:3]
PAIR = os.getenv('PAIR', '09')
CAMERAS = {'wash': ((-13.5, -34, 6.2), (-.6, -2, 9.0), 24), 'sweep': None, 'seat': ((-1.6, -27, 5.4), (.2, 0, 7.4), 23)}
CAMERAS['before'] = CAMERAS['wash']
LOOKS = ('kip', 'june', 'finn', 'coco', 'bo', 'luna')

bpy.ops.wm.open_mainfile(filepath=ART + '/map-coast/map-coast.blend', load_ui=False)
s = bpy.context.scene
stage = bpy.data.collections.new('Car Wash picture')
s.collection.children.link(stage)
for o in bpy.data.objects:                                      # the map's own cars and people
    if any(c.name.startswith('08') for c in o.users_collection): o.hide_render = True
ground = bpy.data.objects['Sunbreak • ground']
tree = BVHTree.FromPolygons([ground.matrix_world @ v.co for v in ground.data.vertices], [p.vertices[:] for p in ground.data.polygons])


def height(p):
    hit = tree.ray_cast(V((p.x, p.y, 300)), V((0, 0, -1)))[0]
    return hit.z if hit else 0


marker = bpy.data.objects['TowerGroup_' + PAIR]
spot, angle = marker.matrix_world.translation.copy(), marker.matrix_world.to_euler().z
paths = [bpy.data.objects['SurferPath_0%d' % k] for k in range(1, 5)]
paths = [[p.matrix_world @ V(q.co[:3]) for q in p.data.splines[0].points] for p in paths]
near = lambda path: min((p - spot).length for p in path)
path = min(paths, key=near)
if ((path[min(range(len(path)), key=lambda i: (path[i] - spot).length)] - spot) @ V((sin(angle), -cos(angle), 0))) < 0: angle += pi      # her front looks at the road
spot.z = height(spot)
PLACE = Matrix.Translation(spot) @ Matrix.Rotation(angle, 4, 'Z')


def put(mesh, matrix):
    o = bpy.data.objects.new(mesh.name, mesh)
    stage.objects.link(o)
    o.matrix_world = matrix
    return o


lab = bpy.data.scenes.new('lab')                                # pieces are posed on their own, so the map is never worked out again


def bring(file, names=None, actions=()):
    with bpy.data.libraries.load(file) as (there, here):
        here.objects = [n for n in there.objects if names is None or names(n)]
        here.actions = [a for a in there.actions if a in actions]
    for o in here.objects:
        lab.collection.objects.link(o)
        o.hide_viewport = False
    return {o.name.split('.')[0]: o for o in here.objects}, {a.name.split('.')[0]: a for a in here.actions}


def frozen(rig, meshes, frame):
    lab.frame_set(frame)
    dg = lab.view_layers[0].depsgraph
    return [bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg) for o in meshes]


def show(name, clip, frame, place):
    o, _ = bring(HOME + '/car-wash.blend', lambda n: n in (name, name + '_Mesh'))
    rig = o[name]
    for t in rig.animation_data.nla_tracks: t.mute = t.name != clip
    put(frozen(rig, [o[name + '_Mesh']], frame)[0], place)


def old_towers():
    """The two towers of the start, on the two squares of the pair."""
    o, _ = bring(ART + '/water-cannon/water-cannon.blend')
    a, _ = bring(ART + '/giant-fan/giant-fan.blend', lambda n: n.startswith('GF_') and not (n[3] in 'HT' and n[4].isdigit()))
    lab.view_layers[0].update()
    for group, x in ((o, -9), (a, 9)):
        for piece in group.values():
            if piece.type == 'MESH': put(piece.data, PLACE @ Matrix.Translation((x, 0, 0)) @ piece.matrix_world)


def along(offset):
    """A place on the road, this many metres from the point in front of the tower, and the way the surfers run there."""
    k = min(range(len(path)), key=lambda i: (path[i] - spot).length)
    steps = range(k, len(path) - 1) if offset > 0 else range(k, 0, -1)
    left = abs(offset)
    for i in steps:
        p, q = path[i], path[i + 1 if offset > 0 else i - 1]
        if (q - p).length >= left:
            d = (q - p).normalized()
            return p + d * left, d * (1 if offset > 0 else -1)
        left -= (q - p).length
    return path[k].copy(), (path[k + 1] - path[k - 1]).normalized()


def crowd(brush=None, seed=4):
    """Surfers running to the tank. In front of the brush they are on their way back, with foam on their heads."""
    r = random.Random(seed)
    o, _ = bring(ART + '/surfers/crowd/surfer-crowd.blend', lambda n: n == 'surfer-crowd' or n.endswith('_LOD0'))
    f, clips = bring(HOME + '/surfer-scrubbed.blend', lambda n: n == 'SurferFoam', ('Surfer_Scrubbed',))
    rig, foam = o['surfer-crowd'], f['SurferFoam'].data
    looks = [o['surfer-%s_LOD0' % l] for l in LOOKS]
    here = f['SurferFoam'].matrix_world.copy()
    poses, heads = {}, {}
    for t in rig.animation_data.nla_tracks: t.mute = True
    for clip, frames in (('Run', (1, 5, 9, 14)), ('Surfer_Scrubbed', (3, 9, 16, 26))):
        action = clips.get(clip) or bpy.data.actions['Run']
        rig.animation_data.action = action
        rig.animation_data.action_slot = action.slots[0]
        for q in frames:
            poses[clip, q] = frozen(rig, looks, q)
            b = rig.pose.bones['head']
            heads[clip, q] = b.matrix @ b.bone.matrix_local.inverted() @ Matrix.Translation(b.bone.head_local)
    placed = []
    eye = (PLACE @ V(CAMERAS[WHAT][0])) if CAMERAS[WHAT] else None

    def place(p, d, clip):
        p = p.copy()
        p.z = height(p)
        i, q = r.randrange(6), r.choice([k[1] for k in poses if k[0] == clip])
        turn = atan2(d.y, d.x) + pi / 2 + r.uniform(-.2, .2)
        m = Matrix.Translation(p) @ Matrix.Rotation(turn, 4, 'Z') @ Matrix.Scale(r.uniform(.96, 1.06), 4)
        put(poses[clip, q][i], m)
        if clip != 'Run': put(foam, m @ heads[clip, q])
        placed.append(p)
    for k in range(700 if brush else 260):
        far = r.uniform(-46, 34)
        p, d = along(far)
        p = p + V((-d.y, d.x, 0)) * r.uniform(-4.3, 4.3)
        if any((p - q).length < (1.45 if brush else 1.3) for q in placed) or (eye and (p - eye).length < 8): continue
        if brush is None: place(p, d, 'Run')
        else:                                                       # the brush drives against the way they run
            ahead = brush - far
            if 3.7 < ahead < 15: place(p, d, 'Surfer_Scrubbed')
            elif 19 < ahead < 40: place(p, d, 'Run')
    print('OUT', len(placed), 'surfers', flush=True)


def buggy(x, y, turn):
    with bpy.data.libraries.load(ART + '/hero-buggy/buggy.blend') as (there, here): here.collections = ['HERO BUGGY']
    o = bpy.data.objects.new('Buggy', None)
    stage.objects.link(o)
    o.instance_type, o.instance_collection = 'COLLECTION', here.collections[0]
    p = PLACE @ V((x, y, 0))
    p.z = max(height(p), spot.z)
    o.matrix_world = Matrix.Translation(p) @ Matrix.Rotation(angle + radians(turn), 4, 'Z')


BRUSH = -4.
if CAMERAS[WHAT] is None:                                       # beside the crowd that is being swept, the tower behind them
    p, d = along(BRUSH - 4)
    q, _ = along(BRUSH - 7)
    away = (PLACE.to_3x3() @ V((0, -1, 0)))
    CAMERAS[WHAT] = tuple(PLACE.inverted() @ (p + away * 14 + V((0, 0, 3.2)))), tuple(PLACE.inverted() @ (q.lerp(spot, .34) + V((0, 0, 5.2)))), 20
at, to, lens = CAMERAS[WHAT]
if WHAT == 'before':
    old_towers()
elif WHAT == 'sweep':
    show('CarWash', 'CarWash_Attack', 78, PLACE)
    p, d = along(BRUSH)
    p.z = height(p)
    show('Sweeper', 'Sweeper_Roll', 8, Matrix.Translation(p) @ Matrix.Rotation(atan2(d.y, d.x) - pi / 2, 4, 'Z'))
    crowd(BRUSH)
elif WHAT == 'seat':
    show('CarWash', 'CarWash_Idle', 12, PLACE)
    buggy(.2, -14.5, 180)
else:
    show('CarWash', 'CarWash_Wash', 57, PLACE)
    crowd()
if WHAT in ('wash', 'before'): buggy(.1, -4.6 if WHAT == 'wash' else -6.5, 180 if WHAT == 'wash' else 150)
c = bpy.data.cameras.new('c')
cam = bpy.data.objects.new('c', c)
stage.objects.link(cam)
eye, target = PLACE @ V(at), PLACE @ V(to)
eye.z = max(eye.z, height(eye) + 1.6)
cam.location, cam.rotation_euler = eye, (target - eye).to_track_quat('-Z', 'Y').to_euler()
c.lens, c.clip_end = lens, 3000
s.camera = cam
hidden = 0
for o in s.objects:                                             # plants between the camera and the tower
    if o.type in ('MESH', 'EMPTY') and any(k.name.startswith(('04', '05')) for k in o.users_collection):
        q = PLACE.inverted() @ o.matrix_world.translation
        t = (q.y - at[1]) / (0 - at[1])
        if -.35 < t < 1 and abs(q.x - (at[0] * (1 - t))) < 4 + 17 * max(0, t):
            o.hide_render = True
            hidden += 1
print('OUT', hidden, 'plants hidden', flush=True)
s.render.engine, s.cycles.device = 'CYCLES', 'CPU'
s.cycles.samples, s.cycles.use_denoising, s.cycles.max_bounces = int(SAMPLES), True, 4
s.cycles.denoiser = 'OPENIMAGEDENOISE'
s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 1600, 1000, int(PERCENT)
s.render.image_settings.file_format = 'PNG'
s.render.filepath = '%s/work/stage-%s.png' % (HOME, WHAT)
bpy.ops.render.render(write_still=True)
print('OUT stage', WHAT, flush=True)
