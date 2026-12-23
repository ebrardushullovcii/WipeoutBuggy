"""Crowned towers on the coast map, from the finished files: python stage.py <picture> [percent] [samples] -> work/stage-<picture>.png

pictures: road (from the ground), above (the building view), before (road without the crowns)
"""
import json
import os
import random
import sys
from math import atan2, cos, pi, radians, sin

import bpy
from mathutils import Matrix, Quaternion, Vector as V
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.dirname(HERE)
__file__ = HERE + '/towers.py'
exec(open(__file__, encoding='utf8').read())
WHAT, PERCENT, SAMPLES = (sys.argv[1:] + ['road', '40', '8'][len(sys.argv) - 1:])[:3]
PAIR = os.getenv('PAIR', '09')
# camera, target, lens in the space of the pair. The towers stand at x -9 and 9
CAMERAS = {'road': ((-13.5, -40, 5.0), (.2, -3, 12.6), 25), 'above': ((-24, -46, 40), (0, -4, 10.5), 36)}
CAMERAS['before'] = CAMERAS['road']
STAND = [x.split(':') for x in os.getenv('TOWERS', 'freezer:6:2:-9 whirlpool:2:6:9').split()]      # tower:first path:second path:x
BUGGY = (-1.5, -10.5, 150)
BACK = V((*BUGGY[:2], 0))
SIGHT = (V((*CAMERAS[WHAT][0][:2], 0)) - BACK).normalized()         # nobody runs between the camera and the buggy
LOOKS = ('kip', 'june', 'finn', 'coco', 'bo', 'luna')
ROWS = {(r['tower'], *r['show_tiers']): r for r in json.load(open(HOME + '/places.json'))['places']}

bpy.ops.wm.open_mainfile(filepath=ART + '/map-coast/map-coast.blend', load_ui=False)
s = bpy.context.scene
stage = bpy.data.collections.new('Crown picture')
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
path = min(paths, key=lambda path: min((p - spot).length for p in path))
if ((path[min(range(len(path)), key=lambda i: (path[i] - spot).length)] - spot) @ V((sin(angle), -cos(angle), 0))) < 0: angle += pi      # the fronts look at the road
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


def tower(key, a, b, x, turn=0):
    """One finished tower with its crown."""
    a, b, x = int(a), int(b), float(x)
    folder = TOWERS[key][0]
    obs, _ = bring('%s/%s/%s.blend' % (ART, folder, folder))
    on = rule(key, a, b)
    if key == 'fan': obs['GF_Yaw'].location.z = json.load(open(ART + '/giant-fan/parts.json'))['yaw_z_tailwind2']
    if key == 'lighthouse': obs['GL_Crane'].location.z += table('lighthouse-tower')['lift'](a, b)
    lab.view_layers[0].update()
    p = PLACE @ V((x, 0, 0))
    p.z = height(p)
    base = Matrix.Translation(p) @ Matrix.Rotation(angle + radians(turn), 4, 'Z')
    for n, o in obs.items():
        if o.type == 'MESH' and on(n): put(o.data, base @ o.matrix_world)
    if WHAT == 'before': return
    r = ROWS[TOWERS[key][1], a, b]
    crown, _ = bring(HOME + '/gold-crown.blend', lambda n: '_LOD' not in n)
    for o in crown.values():
        if o.animation_data:
            for t in o.animation_data.nla_tracks: t.mute = t.name != 'GC_Kick'
    lab.frame_set(4)
    m = base @ obs[r['parent']].matrix_world @ Matrix.LocRotScale(V(r['loc']), Quaternion([r['rot'][i] for i in (3, 0, 1, 2)]), V((r['scale'],) * 3))
    for n, o in crown.items():
        if n not in r['hide']: put(o.data, m @ o.matrix_world)


def crowd(seed=4):
    """Surfers running along the road, in the six looks."""
    r = random.Random(seed)
    o, own = bring(ART + '/surfers/crowd/surfer-crowd.blend', lambda n: n == 'surfer-crowd' or n.endswith(('_LOD0', '_LOD1')), ('Run',))
    rig = o['surfer-crowd']
    for t in rig.animation_data.nla_tracks: t.mute = True
    rig.animation_data.action = own['Run']
    rig.animation_data.action_slot = own['Run'].slots[0]
    frames = (1, 4, 8, 12)
    run = {(l, d, f): m for f in frames for d in (0, 1) for l, m in zip(LOOKS, frozen(rig, [o['surfer-%s_LOD%d' % (l, d)] for l in LOOKS], f))}
    camera, inverse, placed = PLACE @ V(CAMERAS[WHAT][0]), PLACE.inverted(), [(PLACE @ V((*BUGGY[:2], 0)), 4.2)]
    for i in range(len(path) - 1):
        for _ in range(5):
            along = path[i + 1] - path[i]
            p = path[i].lerp(path[i + 1], r.random()) + V((-along.y, along.x, 0)).normalized() * r.uniform(-4.4, 4.4)
            q = inverse @ p
            q.z = 0
            if abs(q.x) > 42 or (p - camera).length < 7.5 or ((q - BACK).length < 9 and abs((q - BACK).cross(SIGHT).z) < 2.6 and (q - BACK) @ SIGHT > 0) or any((p - a).length < (1.4 + b) / 2 for a, b in placed): continue
            placed.append((p.copy(), 1.4))
            p.z = height(p)
            put(run[r.choice(LOOKS), 0 if (p - camera).length < 22 else 1, r.choice(frames)], Matrix.Translation(p) @ Matrix.Rotation(atan2(along.y, along.x) + pi / 2 + r.uniform(-.2, .2), 4, 'Z'))
    print('OUT', len(placed) - 1, 'surfers', flush=True)


def buggy(x, y, turn):
    with bpy.data.libraries.load(ART + '/hero-buggy/buggy.blend') as (there, here): here.collections = ['HERO BUGGY']
    o = bpy.data.objects.new('Buggy', None)
    stage.objects.link(o)
    o.instance_type, o.instance_collection = 'COLLECTION', here.collections[0]
    p = PLACE @ V((x, y, 0))
    p.z = height(p)
    o.matrix_world = Matrix.Translation(p) @ Matrix.Rotation(angle + radians(turn), 4, 'Z')


at, to, lens = CAMERAS[WHAT]
for one in STAND: tower(*one)
crowd()
buggy(*BUGGY)
c = bpy.data.cameras.new('c')
cam = bpy.data.objects.new('c', c)
stage.objects.link(cam)
eye, target = PLACE @ V(at), PLACE @ V(to)
eye.z = max(eye.z, height(eye) + 1.6)
cam.location, cam.rotation_euler = eye, (target - eye).to_track_quat('-Z', 'Y').to_euler()
c.lens, c.clip_end = lens, 3000
s.camera = cam
for o in s.objects:                                             # plants between the camera and the towers
    if o.type in ('MESH', 'EMPTY') and any(k.name.startswith(('04', '05')) for k in o.users_collection):
        q = PLACE.inverted() @ o.matrix_world.translation
        t = (q.y - at[1]) / (0 - at[1])
        if -.35 < t < 1 and abs(q.x - (at[0] * (1 - t))) < 4 + 17 * max(0, t): o.hide_render = True
s.render.engine, s.cycles.device = 'CYCLES', 'CPU'
s.cycles.samples, s.cycles.use_denoising, s.cycles.max_bounces = int(SAMPLES), True, 4
s.cycles.denoiser = 'OPENIMAGEDENOISE'
s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 1600, 1000, int(PERCENT)
s.render.image_settings.file_format = 'PNG'
s.render.filepath = '%s/work/stage-%s.png' % (HOME, WHAT)
bpy.ops.render.render(write_still=True)
print('OUT stage', WHAT, flush=True)
