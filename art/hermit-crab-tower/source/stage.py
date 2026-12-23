"""Pictures on the coast map, from the finished files: python stage.py walk|home|hotel [percent] [samples] -> work/stage-<picture>.png

walk: he strolls over the buggy to a better place, his sign stays on the square. home: next to the finished Kicker. hotel: Property ladder 6, he sits on a crowd."""
import json
import os
import random
import sys
from math import atan2, cos, pi, radians, sin

import bpy
from mathutils import Matrix, Vector as V
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from finished import ART, HERE, tower  # noqa: E402

WHAT, PERCENT, SAMPLES = (sys.argv[1:] + ['walk', '40', '8'][len(sys.argv) - 1:])[:3]
PAIR = os.getenv('PAIR', '09')
# where he stands from the middle of the pair, which way he looks (0: to the road), tiers, moment; camera, target, lens; buggy: place and turn
SHOTS = {
    'walk': dict(him=(-7.5, -13, 12), tiers=(2, 2), pose='walk:.9', other=(10, -1, 0), post=(1.6, -4.0), eye=(-1, -41, 3.6), to=(.8, -8, 8.4), lens=25, car=(-6.9, -14.5, 18)),
    'home': dict(him=(-9, 0, 0), tiers=(0, 0), pose='home:1', other=(9, 0, 0), post=(-15.2, -2.2), eye=(-3, -36, 5.0), to=(-.5, 0, 7.4), lens=25, car=(2.0, -12, 158)),
    'hotel': dict(him=(-5, -9, 8), tiers=(6, 2), pose='check_in:1', other=(11, 2, 0), post=(-12, 3.0), eye=(9, -43, 5), to=(-1, -6, 11.4), lens=24, car=(7.5, -17, 190)),
}
A = SHOTS[WHAT]
bpy.ops.wm.open_mainfile(filepath=ART + '/map-coast/map-coast.blend', load_ui=False)
s = bpy.context.scene
stage = bpy.data.collections.new('Sublet picture')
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
if ((path[min(range(len(path)), key=lambda i: (path[i] - spot).length)] - spot) @ V((sin(angle), -cos(angle), 0))) < 0: angle += pi      # the front looks at the road
spot.z = height(spot)
PLACE = Matrix.Translation(spot) @ Matrix.Rotation(angle, 4, 'Z')
lab = bpy.data.scenes.new('lab')                                # pieces are posed on their own, so the map is never worked out again


def put(mesh, matrix):
    o = bpy.data.objects.new(mesh.name, mesh)
    stage.objects.link(o)
    o.matrix_world = matrix


def on_ground(x, y, turn=0):
    p = PLACE @ V((x, y, 0))
    p.z = height(p)
    return Matrix.Translation(p) @ Matrix.Rotation(angle + radians(turn), 4, 'Z')


def sublet():
    P, show = tower(lab, *A['tiers'], A['pose'])
    lab.view_layers[0].update()
    at = on_ground(*A['him'])
    at.translation.z += .05
    for o in show.values():
        if abs(o.matrix_world.determinant()) > 1e-6: put(o.data, at @ o.matrix_world)
    put(P['HC_Post'].data, on_ground(*A['post']))


def kicker(st=2, ki=2):
    """The finished tower next door."""
    J = json.load(open(ART + '/ramp-tower/parts.json'))
    names = J['visible']['%d,%d' % (st, ki)]
    with bpy.data.libraries.load(ART + '/ramp-tower/ramp-tower.blend') as (there, here): here.objects = list(names)
    for o in here.objects: lab.collection.objects.link(o)
    lab.view_layers[0].update()
    for o in here.objects:
        if o.type == 'MESH': put(o.data, on_ground(*A['other']) @ o.matrix_world)


def crowd(seed=3):
    with bpy.data.libraries.load(ART + '/surfers/crowd/surfer-crowd.blend') as (there, here):
        here.objects = [n for n in there.objects if n == 'surfer-crowd' or n.endswith(('_LOD0', '_LOD1'))]
    O = {o.name.split('.')[0]: o for o in here.objects}
    for o in here.objects:
        lab.collection.objects.link(o)
        o.hide_viewport = False
    rig = O['surfer-crowd']
    run = next((t.name for t in rig.animation_data.nla_tracks if 'run' in t.name.lower()), None)
    print('OUT clips', [t.name for t in rig.animation_data.nla_tracks][:20], 'uses', run)
    for t in rig.animation_data.nla_tracks: t.mute = t.name != run
    r, placed, made = random.Random(seed), [], {}
    him, car, eye = (V((*A[k][:2], 0)) for k in ('him', 'car', 'eye'))
    looks = sorted(n[:-5] for n in O if n.endswith('_LOD0'))
    for _ in range(3000):
        q = V((r.uniform(-24, 24), r.uniform(-32, -8), 0))
        if len(placed) > 46 or (q - eye).length < 9 or (q - him).length < 8.5 or (q - car).length < 4 or q.y > -6 and abs(q.x) > 4 or any((q - p).length < 1.9 for p in placed): continue
        t = (q - eye).dot(him - eye) / (him - eye).length_squared
        if 0 < t < 1 and (q - eye - (him - eye) * t).length < 3.2: continue                # nobody between the camera and him
        placed.append(q)
        look, f, lod = r.choice(looks), r.choice((1, 4, 7, 10, 13)), 0 if (q - eye).length < 24 else 1
        if (look, f, lod) not in made:
            lab.frame_set(f)
            dg = lab.view_layers[0].depsgraph
            made[look, f, lod] = bpy.data.meshes.new_from_object(O['%s_LOD%d' % (look, lod)].evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
        away = q - him
        put(made[look, f, lod], on_ground(q.x, q.y) @ Matrix.Rotation(atan2(away.y, away.x) + pi / 2 + r.uniform(-.4, .4), 4, 'Z') @ Matrix.Scale(r.uniform(.95, 1.06), 4))


def buggy(x, y, turn):
    with bpy.data.libraries.load(ART + '/hero-buggy/buggy.blend') as (there, here): here.collections = ['HERO BUGGY']
    o = bpy.data.objects.new('Buggy', None)
    stage.objects.link(o)
    o.instance_type, o.instance_collection = 'COLLECTION', here.collections[0]
    o.matrix_world = on_ground(x, y, turn)


sublet()
kicker()
crowd()
buggy(*A['car'])
c = bpy.data.cameras.new('c')
cam = bpy.data.objects.new('c', c)
stage.objects.link(cam)
eye, target = PLACE @ V(A['eye']), PLACE @ V(A['to'])
eye.z = max(eye.z, height(eye) + 1.6)
cam.location, cam.rotation_euler = eye, (target - eye).to_track_quat('-Z', 'Y').to_euler()
c.lens, c.clip_end = A['lens'], 3000
s.camera = cam
for o in s.objects:                                             # plants between the camera and the towers
    if o.type in ('MESH', 'EMPTY') and any(k.name.startswith(('04', '05')) for k in o.users_collection):
        q = PLACE.inverted() @ o.matrix_world.translation
        t = (q.y - A['eye'][1]) / (0 - A['eye'][1])
        if -.35 < t < 1 and abs(q.x - (A['eye'][0] * (1 - t))) < 4 + 17 * max(0, t): o.hide_render = True
s.render.engine, s.cycles.device = 'CYCLES', 'CPU'
s.cycles.samples, s.cycles.use_denoising, s.cycles.max_bounces = int(SAMPLES), True, 4
s.cycles.denoiser = 'OPENIMAGEDENOISE'
s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 1600, 1000, int(PERCENT)
s.render.image_settings.file_format = 'PNG'
s.render.filepath = '%s/work/stage-%s.png' % (HERE, WHAT)
bpy.ops.render.render(write_still=True)
print('OUT stage', WHAT, flush=True)
