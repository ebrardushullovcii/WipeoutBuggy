"""Pictures on the coast map, from the finished files: python stage.py <picture> [percent] [samples] -> work/stage-<picture>.png

pictures: glare (next to the finished lighthouse), last (Spaghetti Junction and Rush Hour side by side), seat (from behind the buggy, about 60 m away), bus (number 9 in the crowd)
"""
import os
import random
import sys
from math import atan2, pi, radians, sin, cos

import bpy
from mathutils import Matrix, Vector as V
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
import pose                                                                          # noqa: E402

HOME = pose.HOME
ART = os.path.dirname(HOME)
WHAT, PERCENT, SAMPLES = (sys.argv[1:] + ['glare', '40', '8'][len(sys.argv) - 1:])[:3]
PAIR = os.getenv('PAIR', '09')
# camera, target, lens. Seen from the middle of the pair, the front is -Y
CAMERAS = {'glare': ((5, -40, 5.5), (0, 0, 9.4), 27), 'last': ((3, -46, 5.5), (0, 0, 12.4), 25), 'bus': ((-1.5, -27, 3.4), (-3, -4, 5.6), 24), 'seat': (None, None, 30)}
LOOKS = ('kip', 'june', 'finn', 'coco', 'bo', 'luna')

bpy.ops.wm.open_mainfile(filepath=ART + '/map-coast/map-coast.blend', load_ui=False)
s = bpy.context.scene
stage = bpy.data.collections.new('Norbert picture'); s.collection.children.link(stage)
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
path = min(paths, key=lambda l: min((p - spot).length for p in l))
near = min(range(len(path)), key=lambda i: (path[i] - spot).length)
if (path[near] - spot) @ V((sin(angle), -cos(angle), 0)) < 0: angle += pi            # his front looks at the road
spot.z = height(spot)
PLACE = Matrix.Translation(spot) @ Matrix.Rotation(angle, 4, 'Z')


def put(mesh, matrix):
    o = bpy.data.objects.new(mesh.name, mesh); stage.objects.link(o); o.matrix_world = matrix
    return o


lab = bpy.data.scenes.new('lab')                                # pieces are posed on their own, so the map is never worked out again


def bring(file, names):
    with bpy.data.libraries.load(file) as (there, here): here.objects = [n for n in there.objects if names(n)]
    for o in here.objects: lab.collection.objects.link(o); o.hide_viewport = False
    return {o.name.split('.')[0]: o for o in here.objects}


mine = None


def norbert(x, *mix):
    global mine
    mine = mine or bring(HOME + '/signpost-tower.blend', lambda n: n in pose.J['parts'] or n in pose.J['pieces'])
    for n, m in pose.matrices(*mix).items(): put(mine[n].data, PLACE @ Matrix.Translation((x, 0, 0)) @ m)


def glare(x):
    import json
    base = json.load(open(ART + '/lighthouse-tower/parts.json'))['base']
    o = bring(ART + '/lighthouse-tower/lighthouse-tower.blend', lambda n: n.startswith('GL_') and 'LOD' not in n)
    lab.view_layers[0].update()
    for n in base: put(o[n].data, PLACE @ Matrix.Translation((x, 0, 0)) @ o[n].matrix_world)


def bus(x, y, turn, which='Bus'):
    p = PLACE @ V((x, y, 0)); p.z = height(p)
    for n, m in pose.matrices(parts=pose.J['pieces']).items():
        if n in pose.J['piece_parts'][which]: put(mine[n].data, Matrix.Translation(p) @ Matrix.Rotation(angle + radians(turn), 4, 'Z') @ m)


def crowd(count, clear, seed=5):
    o = bring(ART + '/surfers/crowd/surfer-crowd.blend', lambda n: n == 'surfer-crowd' or n.endswith(('_LOD0', '_LOD1')))
    rig, poses, r, placed = o['surfer-crowd'], {}, random.Random(seed), []
    with bpy.data.libraries.load(ART + '/surfers/crowd/surfer-crowd.blend') as (there, here): here.actions = ['Run', 'Attack', 'Cheer']
    clips = dict(zip(('Run', 'Attack', 'Cheer'), here.actions))
    for t in rig.animation_data.nla_tracks: t.mute = True
    for _ in range(count * 30):
        q = V((r.uniform(-24, 26), r.uniform(-27, -6.5), 0))
        if len(placed) >= count or clear(q) or any((q - p).length < 1.7 for p in placed): continue
        placed.append(q)
        k = (r.choice(['Run'] * 5 + ['Attack', 'Cheer']), r.choice((3, 7, 11, 15)), r.choice(LOOKS))
        if k not in poses:
            a = clips[k[0]]; rig.animation_data.action = a; rig.animation_data.action_slot = a.slots[0]; lab.frame_set(k[1]); dg = lab.view_layers[0].depsgraph
            poses[k] = bpy.data.meshes.new_from_object(o['surfer-%s_LOD0' % k[2]].evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
        p = PLACE @ q; p.z = height(p)
        put(poses[k], Matrix.Translation(p) @ Matrix.Rotation(angle + radians(80) + r.uniform(-.5, .5), 4, 'Z'))


def buggy(p, turn):                                          # turn 0 looks to -Y
    with bpy.data.libraries.load(ART + '/hero-buggy/buggy.blend') as (there, here): here.collections = ['HERO BUGGY']
    o = bpy.data.objects.new('Buggy', None); stage.objects.link(o); o.instance_type, o.instance_collection = 'COLLECTION', here.collections[0]
    p = p.copy(); p.z = height(p); o.matrix_world = Matrix.Translation(p) @ Matrix.Rotation(turn, 4, 'Z')


at, to, lens = CAMERAS[WHAT]
if WHAT == 'glare':
    norbert(-9, 0, 0, 'Idle', 0); glare(9)
    crowd(34, lambda q: (q - V((5, -40, 0))).length < 15 or abs(q.x + 1) < 3 and q.y < -9); buggy(PLACE @ V((-1, -14, 0)), angle + radians(200))
elif WHAT == 'last':
    norbert(-9.5, 6, 2, 'Idle', 0); norbert(9.5, 2, 6, 'Hail', .42); crowd(34, lambda q: (q - V((3, -46, 0))).length < 21 or abs(q.x) < 3); buggy(PLACE @ V((0, -14, 0)), angle + radians(165))
elif WHAT == 'bus':
    norbert(-9, 0, 4, 'Hail', .42); glare(9); bus(1.5, -12.5, -62); crowd(26, lambda q: abs(q.x - 1.5) < 7 and abs(q.y + 12.5) < 4.5 or (q - V((-1.5, -27, 0))).length < 7 or q.x < -4 and q.y > -9)
else:                                                           # along the road, from behind the car
    norbert(-9, 0, 2, 'Idle', 0, 0); glare(9)
    here = PLACE @ V((-9, 0, 0)); front = lambda p: (PLACE.inverted() @ p).y
    car = min((p for l in paths for p in l if 50 < (p - here).length < 64 and front(p) < -30), key=lambda p: abs((p - here).length - 58), default=PLACE @ V((8, -56, 0)))
    ahead = here - car; ahead.z = 0; ahead.normalize()
    buggy(car, atan2(ahead.y, ahead.x) + pi / 2 + radians(8))
    eye = car - ahead * 8.5; eye.z = height(car) + 3.6; at = PLACE.inverted() @ eye; to = PLACE.inverted() @ (here + V((0, 0, 6)))
    print('OUT', round((here - car).length), 'm to the tower')
c = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', c); stage.objects.link(cam)
eye, target = PLACE @ V(at), PLACE @ V(to)
eye.z = max(eye.z, height(eye) + 1.6)
cam.location, cam.rotation_euler = eye, (target - eye).to_track_quat('-Z', 'Y').to_euler()
c.lens, c.clip_end = lens, 3000
s.camera = cam
hidden = 0
for o in s.objects:                                             # plants between the camera and the tower
    if WHAT != 'seat' and o.type in ('MESH', 'EMPTY') and any(k.name.startswith(('04', '05')) for k in o.users_collection):
        q = PLACE.inverted() @ o.matrix_world.translation; t = (q.y - at[1]) / (0 - at[1])
        if -.35 < t < 1 and abs(q.x - at[0] * (1 - t)) < 4 + 17 * max(0, t): o.hide_render = True; hidden += 1
print('OUT', hidden, 'plants hidden', flush=True)
s.render.engine, s.cycles.device = 'CYCLES', 'CPU'
s.cycles.samples, s.cycles.use_denoising, s.cycles.max_bounces = int(SAMPLES), True, 4
s.cycles.denoiser = 'OPENIMAGEDENOISE'
s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 1600, 1000, int(PERCENT)
s.render.image_settings.file_format = 'PNG'
s.render.filepath = '%s/work/stage-%s.png' % (HOME, WHAT)
bpy.ops.render.render(write_still=True)
print('OUT stage', WHAT, flush=True)
