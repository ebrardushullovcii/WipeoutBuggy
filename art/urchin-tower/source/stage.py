"""Pictures on the coast map, from the finished files: python stage.py <picture> [percent] [samples] -> work/stage-<picture>.png

pictures: coast (the first tower next to Big Phony, a nap in the road and people who found out), sixes (both paths at tier 6, Big Sister and the beanbag), driver (60 small ones from behind the wheel), belts (three of them on the bumper)
PAIR chooses the marker, for example PAIR=05.
"""
import os
import random
import sys
from math import pi, radians, sin, cos

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
import bpy                                                                 # noqa: E402,F401
from mathutils import Matrix                                               # noqa: E402
from mathutils.bvhtree import BVHTree                                      # noqa: E402
from finished import *                                                    # noqa: E402,F401,F403

WHAT, PERCENT, SAMPLES = (sys.argv[1:] + ['coast', '40', '8'][len(sys.argv) - 1:])[:3]
PAIR = os.getenv('PAIR', '09')
# eye, target, lens, in the space of the pair of squares: her front is -Y, the squares are at x -9 and 9
CAMERAS = {'coast': ((3, -34, 4.2), (.4, -2, 7.4), 25), 'sixes': ((-5, -44, 5.0), (0, -2, 11.6), 25), 'driver': ((-24.5, -14.6, 3.5), (2, -10.8, 1.6), 24), 'belts': ((-4.6, -19.4, 2.3), (-1.0, -12.6, 1.25), 38)}
LOOKS = ('kip', 'june', 'finn', 'coco', 'bo', 'luna')

bpy.ops.wm.open_mainfile(filepath=ART + '/map-coast/map-coast.blend', load_ui=False)
s = bpy.context.scene
stage = bpy.data.collections.new('Auntie Ouch picture')
s.collection.children.link(stage)
for o in bpy.data.objects:                                                 # the map's own cars and people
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
if ((path[min(range(len(path)), key=lambda i: (path[i] - spot).length)] - spot) @ V((sin(angle), -cos(angle), 0))) < 0: angle += pi      # her front looks at the road
spot.z = height(spot)
PLACE = Matrix.Translation(spot) @ Matrix.Rotation(angle, 4, 'Z')
lab = bpy.data.scenes.new('lab')                                           # pieces are posed on their own, so the map is never worked out again


def put(mesh, matrix):
    o = bpy.data.objects.new(mesh.name, mesh)
    stage.objects.link(o)
    o.matrix_world = matrix
    return o


def on_ground(x, y, turn=0, size=1, up=0):
    p = PLACE @ V((x, y, 0))
    p.z = height(p) + up
    return Matrix.Translation(p) @ Matrix.Rotation(angle + radians(turn), 4, 'Z') @ Matrix.Scale(size, 4)


def frozen(objects, frame=1):
    lab.frame_set(frame)
    dg = lab.view_layers[0].depsgraph
    return [bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg) for o in objects]


def auntie(x, mix, move, t):
    o = bring(lab, HOME + '/urchin-tower.blend', lambda n: '_Col_' not in n and '_LOD' not in n)
    show = pose(o, mix, move, t)
    lab.view_layers[0].update()
    for n in show: put(o[n].data, PLACE @ Matrix.Translation((x, 0, 0)) @ o[n].matrix_world)
    for q in o.values(): lab.collection.objects.unlink(q)


def phony(x):
    o = bring(lab, ART + '/decoy-tower/decoy-tower.blend', lambda n: n.startswith('BP_') and n not in ('BP_Mouth_Wow', 'BP_FX_Sweat'))
    lab.view_layers[0].update()
    for q in o.values():
        if q.type == 'MESH': put(q.data, PLACE @ Matrix.Translation((x, 0, 0)) @ q.matrix_world)
    for q in o.values(): lab.collection.objects.unlink(q)


loose = bring(lab, HOME + '/urchins.blend')
for q in loose.values(): q.location = (0, 0, 0)
cache = {}


def urchin(mesh, clip, frame):
    if (mesh, clip, frame) not in cache:
        rig = loose['UrchinSister' if 'Sister' in mesh else 'Urchin']
        if clip: play(rig, clip)
        cache[mesh, clip, frame] = frozen([loose[mesh]], frame)[0]
    return cache[mesh, clip, frame]


crowd = bring(lab, ART + '/surfers/crowd/surfer-crowd.blend', lambda n: n == 'surfer-crowd' or n.endswith(('_LOD0', '_LOD1')))
with bpy.data.libraries.load(HOME + '/surfer-hop.blend') as (there, here): here.actions = ['Surfer_Hop']
with bpy.data.libraries.load(ART + '/surfers/crowd/surfer-crowd.blend') as (there, here3): here3.actions = ['Run']
CLIP = {'Surfer_Hop': here.actions[0], 'Run': here3.actions[0]}
rider = crowd['surfer-crowd']
RUN = 'Run'


def surfer(clip, frame, look):
    if (clip, frame, look) not in cache:
        rider.animation_data.action = CLIP[clip]
        rider.animation_data.action_slot = CLIP[clip].slots[0]
        cache[clip, frame, look] = frozen([crowd['surfer-%s_LOD0' % look]], frame)[0]
    return cache[clip, frame, look]


def buggy(x, y, turn, riders=True):
    with bpy.data.libraries.load(ART + '/hero-buggy/buggy.blend') as (there, here): here.collections = ['HERO BUGGY']
    o = bpy.data.objects.new('Buggy', None)
    stage.objects.link(o)
    o.instance_type, o.instance_collection = 'COLLECTION', here.collections[0]
    m = on_ground(x, y, turn)
    wheel = {q: m @ V((*q, 0)) for q in ((-1, -1.1), (1, -1.1), (-1, 1.1), (1, 1.1))}
    for q in wheel.values(): q.z = height(q)
    ahead, side = wheel[-1, 1.1] + wheel[1, 1.1] - wheel[-1, -1.1] - wheel[1, -1.1], wheel[1, -1.1] + wheel[1, 1.1] - wheel[-1, -1.1] - wheel[-1, 1.1]
    up = side.cross(ahead).normalized()
    ahead.normalize()
    m = o.matrix_world = Matrix.Translation(sum(wheel.values(), V((0, 0, 0))) / 4) @ Matrix((ahead.cross(up), ahead, up)).transposed().to_4x4()
    if riders:
        for k in (1, 2, 3):
            seat = loose['Seat_%d' % k]
            seat = m @ Matrix.LocRotScale(V(seat.location), seat.rotation_euler, V(seat.scale))
            put(urchin('Urchin_Small' if k != 2 else 'Urchin_Yellow', 'Urchin_Ride', (5, 20, 36)[k - 1]), seat)
            put(loose['Urchin_SeatBelt'].data, seat)


r = random.Random(4)
with bpy.data.libraries.load(HOME + '/urchins.blend') as (there, here2): here2.objects = ['Seat_1', 'Seat_2', 'Seat_3']
for q in here2.objects: loose[q.name.split('.')[0]] = q


def naps(count, area, keep=(), size=1.):
    done = []
    for _ in range(4000):
        x, y = r.uniform(*area[0]), r.uniform(*area[1])
        if len(done) >= count: break
        if any((x - a) ** 2 + (y - b) ** 2 < 1.5 ** 2 for a, b in done) or any((x - a) ** 2 + (y - b) ** 2 < c * c for a, b, c in keep): continue
        done.append((x, y))
        put(urchin(r.choice(('Urchin_Small', 'Urchin_Small', 'Urchin_Yellow')), 'Urchin_Sleep', r.choice((1, 16, 31, 46))), on_ground(x, y, r.uniform(-50, 50), size))
    return done


at, to, lens = CAMERAS[WHAT]
if WHAT == 'coast':
    phony(-9)
    auntie(9, (0, 0), 'oops', .45)
    buggy(-9.2, -16.5, 128)
    people = [(-3.4, -11.5, 20), (1.0, -13.8, -25), (5.4, -11.8, 10), (-1.0, -9.2, 0), (9.0, -13.2, -30), (3.4, -18.4, 12), (-5.6, -7.4, 15), (12.6, -11.4, -15)]
    for k, (x, y, t) in enumerate(people): put(surfer('Surfer_Hop', (1, 6, 9, 13, 20, 24, 11, 27)[k], LOOKS[k % 6]), on_ground(x, y, t))
    for x, y, t, f in ((-1.9, -12.6, 40, 13), (2.7, -14.6, -30, 12), (6.6, -13.3, 25, 14), (4.6, -19.6, -20, 13)): put(urchin('Urchin_Small', 'Urchin_Stepped', f), on_ground(x, y, t))
    for x, y, t, f in ((6.6, -6.0, 10, 7), (8.4, -7.6, -14, 19), (4.6, -7.4, 25, 13)): put(urchin('Urchin_Yellow', 'Urchin_Waddle', f), on_ground(x, y, t))
    naps(20, ((-13, 15), (-24, -7)), [(x, y, 1.6) for x, y, _ in people] + [(-9.2, -16.5, 4), (3, -34, 9)])
    for k in range(9): put(surfer(RUN, 1 + 3 * k, LOOKS[k % 6]), on_ground(r.uniform(-20, -13) if k % 2 else r.uniform(15, 24), r.uniform(-15, -7), 90))
elif WHAT == 'sixes':
    auntie(-9, (6, 0), 'wave', .35)
    auntie(9, (0, 6), 'idle', .6)
    put(loose['Urchin_Beanbag'].data, on_ground(-1.6, -13, 0))
    put(loose['Urchin_Beanbag_Popped'].data, on_ground(12.5, -16.5, 20))
    put(urchin('Urchin_Sister', 'Sister_Idle', 1), on_ground(-13.6, -15.5, 12))
    for k, (x, y, t) in enumerate(((3.9, -18, -20), (-7.6, -18.4, 15), (-9.6, -11.4, 30), (4.8, -11.6, -15), (-16.8, -19.4, 25), (6.8, -20.6, 5))): put(surfer('Surfer_Hop', (1, 6, 9, 13, 20, 24)[k], LOOKS[k]), on_ground(x, y, t))
    for k in range(16): put(urchin(('Urchin_Yellow', 'Urchin_Small')[k % 3 == 0], 'Urchin_Waddle', 1 + 3 * (k % 8)), on_ground(-9 + 1.05 * (k % 6) - 2.6 + .3 * (k // 6), -6.4 - 1.25 * (k // 6), r.uniform(-20, 20)))
elif WHAT == 'driver':
    auntie(9, (3, 1), 'idle', 1)
    phony(-9)
    buggy(-16.5, -13.2, 98)
    naps(60, ((-11, 24), (-22, -6)))
    for k in range(5): put(surfer('Surfer_Hop', 1 + 5 * k, LOOKS[k]), on_ground(-2 + 3.6 * k, r.uniform(-16, -8), -90 + r.uniform(-30, 30)))
else:
    buggy(-1, -11.5, -20)
    auntie(9, (0, 0), 'idle', 1)
    naps(16, ((-8, 9), (-10, -4)), [(-1, -11.5, 3)])
c = bpy.data.cameras.new('c')
cam = bpy.data.objects.new('c', c)
stage.objects.link(cam)
eye, target = PLACE @ V(at), PLACE @ V(to)
eye.z = max(eye.z, height(eye) + 1.6)
if WHAT in ('driver', 'belts'):
    eye.z, target.z = height(eye) + at[2], height(target) + to[2]
cam.location, cam.rotation_euler = eye, (target - eye).to_track_quat('-Z', 'Y').to_euler()
c.lens, c.clip_end = lens, 3000
s.camera = cam
hidden = 0
for o in s.objects:                                                        # plants between the camera and the tower
    if o.type in ('MESH', 'EMPTY') and any(k.name.startswith(('04', '05')) for k in o.users_collection):
        q = PLACE.inverted() @ o.matrix_world.translation
        t = (q.y - at[1]) / (0 - at[1])
        if (V((q.x, q.y)) - V((-19, -13.5))).length < 7 and WHAT == 'driver' or -.35 < t < 1.1 and abs(q.x - (at[0] * (1 - t))) < 4 + 17 * max(0, t):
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
