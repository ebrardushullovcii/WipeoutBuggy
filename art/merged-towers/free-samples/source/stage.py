"""Pictures on the coast map, from the finished files: python stage.py <picture> [percent] [samples] -> work/stage-<picture>.png

pictures: stuck (everybody has had a lick), lick (the same, from close by), bag (the frosty handbag on its way), before and after (the two old towers and the merged one, same camera)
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
WHAT, PERCENT, SAMPLES = (sys.argv[1:] + ['blast', '40', '8'][len(sys.argv) - 1:])[:3]
PAIR = os.getenv('PAIR', '09')
CAMERAS = {'stuck': ((7, -37, 5.0), (-2.6, -2, 12.6), 21), 'lick': ((4.6, -19.6, 1.7), (1.4, -10.5, 2.9), 27), 'bag': ((25, -31, 5.0), (1.5, -5, 9.0), 21), 'after': ((10, -42, 6.0), (-.8, -3, 12.6), 22)}
CAMERAS['before'] = CAMERAS['after']
CLIPS = {'stuck': ('FreeSamples_Attack', 48), 'lick': ('FreeSamples_Attack', 100), 'bag': ('FreeSamples_Idle', 60), 'after': ('FreeSamples_Attack', 60)}
OLD = {'/decoy-tower/decoy-tower.blend': lambda n: n.startswith('BP_') and n not in ('BP_Mouth_Wow', 'BP_FX_Sweat'), '/freezer/freezer.blend': lambda n: n.startswith('Core_') or n in ('Cap_Beanie', 'Bill_ChillJet')}
LOOKS = ('kip', 'june', 'finn', 'coco', 'bo', 'luna')

bpy.ops.wm.open_mainfile(filepath=ART + '/map-coast/map-coast.blend', load_ui=False)
s = bpy.context.scene
stage = bpy.data.collections.new('Free Samples picture')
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
if ((path[min(range(len(path)), key=lambda i: (path[i] - spot).length)] - spot) @ V((sin(angle), -cos(angle), 0))) < 0: angle += pi      # the front looks at the road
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


def tower(clip, frame, bag=None):
    o, _ = bring(HOME + '/free-samples.blend', lambda n: n in ('FreeSamples', 'FreeSamples_Mesh', 'FreeSamples_Ice'))
    rig = o['FreeSamples']
    for t in rig.animation_data.nla_tracks: t.mute = t.name not in (clip, bag)
    for m in frozen(rig, [q for n, q in o.items() if q.type == 'MESH'], frame): put(m, PLACE)


def old_towers():
    """The two towers of the start, on the two squares of the pair."""
    for file, x in (('/decoy-tower/decoy-tower.blend', -9), ('/freezer/freezer.blend', 9)):
        o, _ = bring(ART + file, OLD[file])
        lab.view_layers[0].update()
        for piece in o.values():
            if piece.type == 'MESH': put(piece.data, PLACE @ Matrix.Translation((x, 0, 0)) @ piece.matrix_world)


camera, placed, r = PLACE @ V(CAMERAS[WHAT][0]), [], random.Random(6)


def people(clip, frames, file=None):
    """Every look in a few moments of a clip, with the tongue that belongs to it."""
    o, own = bring(ART + '/surfers/crowd/surfer-crowd.blend', lambda n: n == 'surfer-crowd' or n.endswith(('_LOD0', '_LOD1')), (clip,))
    tongue = None
    if file:
        t, own = bring(file, lambda n: n.startswith('SurferTongue'), (clip, clip.replace('Surfer', 'Tongue')))
        tongue = t['SurferTongue']
    for rig, name in ((o['surfer-crowd'], clip), (tongue, clip.replace('Surfer', 'Tongue'))):
        if not rig: continue
        for t_ in rig.animation_data.nla_tracks: t_.mute = True
        rig.animation_data.action = own[name]
        rig.animation_data.action_slot = own[name].slots[0]
    out = {}
    for f in frames:
        meshes = [o['surfer-%s_LOD%d' % (l, d)] for l in LOOKS for d in (0, 1)] + ([t['SurferTongue_Mesh']] if tongue else [])
        got = frozen(None, meshes, f)
        out[f] = dict(zip([(l, d) for l in LOOKS for d in (0, 1)] + ['tongue'], got))
    return out


def surfer(poses, p, turn):
    """One surfer who faces -Y after the turn."""
    p = p.copy()
    if (p - camera).length < 4.0 or WHAT == 'stuck' and abs((PLACE.inverted() @ p).x - 1) < 2.6 and -9.5 < (PLACE.inverted() @ p).y < 3 or any((p - q).length < 1.0 for q in placed): return
    placed.append(p.copy())
    p.z = height(p)
    pose = poses[r.choice(list(poses))]
    m = Matrix.Translation(p) @ Matrix.Rotation(turn, 4, 'Z')
    put(pose[r.choice(LOOKS), 0 if (p - camera).length < 24 else 1], m)
    if 'tongue' in pose: put(pose['tongue'], m)


def licking():
    """A ring around the big one, and a sample for every group that is too far away."""
    poses = people('Surfer_LickStuck', (14, 30, 48, 63, 78, 95), HOME + '/surfer-lick.blend')
    middle = V((-9, 0, 0))
    for k in range(27):
        a = 2 * pi * k / 27 + r.uniform(-.03, .03)
        if abs(cos(a) + .92) < .16 and sin(a) < .1: continue                # the price list
        surfer(poses, PLACE @ (middle + V((cos(a), sin(a), 0)) * 5.85), angle + a - pi / 2)
    o, _ = bring(HOME + '/free-samples.blend', lambda n: n in ('SampleCone', 'SampleIce'))
    spots = [(3.0, -12.5), (-9.5, -13.5), (10.5, -12), (-19, -11), (18.5, -10), (5.6, -18.5), (-4.0, -19.0), (-15, -19.5), (16, -18), (27, -14), (-27, -15), (0.5, 9), (12, 11), (-8, 14), (24, 4)]
    for x, y in spots:
        c = PLACE @ V((x, y, 0))
        if (c - camera).length < 6.5 or WHAT == 'lick' and y < -15: continue
        c.z = height(c)
        spin = r.uniform(0, 6)
        for n in ('SampleCone', 'SampleIce'): put(o[n].data, Matrix.Translation(c) @ Matrix.Rotation(angle + (spin if n == 'SampleIce' else r.uniform(-.4, .4)), 4, 'Z'))
        n = r.choice((4, 5, 5))
        around = [spin + 2 * pi * k / n for k in range(n)]
        if WHAT == 'lick' and (x, y) == spots[0]: around = [angle + radians(t) for t in (-5, 45, 100, 172)]    # nobody with their back to the camera
        for a in around:
            surfer(poses, c + V((cos(a), sin(a), 0)) * 1.93, a - pi / 2)


def running():
    """They come along the road, and don't know yet."""
    poses = people('Run', (1, 4, 8, 12, 15))
    for i in range(len(path) - 1):
        for _ in range(3):
            along = path[i + 1] - path[i]
            side = V((-along.y, along.x, 0)).normalized()
            p = path[i].lerp(path[i + 1], r.random()) + side * r.uniform(-4.2, 4.2)
            if not -26 < (PLACE.inverted() @ p).x < 12 or any((p - q).length < 1.7 for q in placed): continue
            surfer(poses, p, atan2(along.y, along.x) + pi / 2 + r.uniform(-.2, .2))


def handbag(at, spin):
    o, _ = bring(ART + '/road-items/nanas-handbag.blend', lambda n: n in ('HandbagBig', 'HandbagBig_Rig', 'HandbagBig_Mesh'))
    o['HandbagBig_Rig'].animation_data_clear()
    for p in o['HandbagBig_Rig'].pose.bones: p.matrix_basis = Matrix()
    f, _ = bring(HOME + '/free-samples.blend', lambda n: n == 'BagFrost')
    m = PLACE @ Matrix.Translation(at) @ spin @ Matrix.Translation((0, 0, -1.2))
    for mesh in frozen(None, [o['HandbagBig_Mesh']], 1) + [f['BagFrost'].data]: put(mesh, m)


def buggy(x, y, turn):
    with bpy.data.libraries.load(ART + '/hero-buggy/buggy.blend') as (there, here): here.collections = ['HERO BUGGY']
    o = bpy.data.objects.new('Buggy', None)
    stage.objects.link(o)
    o.instance_type, o.instance_collection = 'COLLECTION', here.collections[0]
    p = PLACE @ V((x, y, 0))
    p.z = height(p)
    o.matrix_world = Matrix.Translation(p) @ Matrix.Rotation(angle + radians(turn), 4, 'Z')


at, to, lens = CAMERAS[WHAT]
if WHAT == 'before':
    old_towers()
else:
    tower(*CLIPS[WHAT], **({'bag': 'FreeSamples_BagReady'} if WHAT == 'bag' else {}))
if WHAT in ('stuck', 'lick'): licking()
if WHAT == 'bag':
    running()
    handbag((-9.5, -14.5, 14.6), Matrix.Rotation(radians(24), 4, 'Z') @ Matrix.Rotation(radians(28), 4, 'X') @ Matrix.Rotation(radians(-14), 4, 'Y'))
if WHAT in ('stuck', 'bag', 'after'): buggy(1.0, {'stuck': -5.0, 'bag': 3, 'after': -2}[WHAT], 170)
print('OUT', len(placed), 'surfers', flush=True)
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
