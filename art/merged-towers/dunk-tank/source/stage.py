"""Pictures on the coast map, from the finished files: python stage.py <picture> [percent] [samples] -> work/stage-<picture>.png

pictures: line (they line up and throw), dunk (he drops, they get the water), road (the same, between the surfers), soaked (he's back on his seat, they aren't), before (the two old towers, same camera as dunk)
PAIR chooses the marker, for example PAIR=05.
"""
import os
import random
import sys
from math import atan2, cos, pi, sin

import bpy
from mathutils import Matrix, Vector as V
from mathutils.bvhtree import BVHTree

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.dirname(os.path.dirname(HOME))
WHAT, PERCENT, SAMPLES = (sys.argv[1:] + ['dunk', '40', '8'][len(sys.argv) - 1:])[:3]
PAIR = os.getenv('PAIR', '09')
GROUND = ('DunkWave', 'DunkPuddle', 'DunkBall')
CAMERAS = {'dunk': ((8, -44, 7.0), (0, -3, 13.6), 22), 'line': ((-9, -35, 5.0), (1.0, -3, 12.0), 20), 'road': ((3, -29, 2.6), (2.5, -4, 11.5), 18), 'soaked': ((14, -33, 4.4), (1.5, -4, 11.6), 20)}
CAMERAS['before'] = CAMERAS['dunk']
OLD = {'/water-cannon/water-cannon.blend': None, '/decoy-tower/decoy-tower.blend': lambda n: n.startswith('BP_') and n not in ('BP_Mouth_Wow', 'BP_FX_Sweat')}
LOOKS = ('kip', 'june', 'finn', 'coco', 'bo', 'luna')

bpy.ops.wm.open_mainfile(filepath=ART + '/map-coast/map-coast.blend', load_ui=False)
s = bpy.context.scene
stage = bpy.data.collections.new('Dunk Tank picture')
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


def tower(clip, frame):
    o, _ = bring(HOME + '/dunk-tank.blend', lambda n: n in ('DunkTank', 'DunkTank_Mesh', 'DunkTank_Glass', 'DunkTank_Water', 'DunkTank_Splash') + GROUND)
    rig = o['DunkTank']
    for t in rig.animation_data.nla_tracks: t.mute = t.name != clip
    for m in frozen(rig, [q for n, q in o.items() if q.type == 'MESH' and n not in GROUND], frame): put(m, PLACE)
    return [o[n].data for n in GROUND]


def old_towers():
    """The two towers of the start, on the two squares of the pair."""
    for file, x in (('/water-cannon/water-cannon.blend', -9), ('/decoy-tower/decoy-tower.blend', 9)):
        o, _ = bring(ART + file, OLD[file])
        lab.view_layers[0].update()
        for piece in o.values():
            if piece.type == 'MESH': put(piece.data, PLACE @ Matrix.Translation((x, 0, 0)) @ piece.matrix_world)


def laid(mesh, matrix):
    """A piece for the ground, laid over the bumps of the real ground."""
    m = mesh.copy()
    for v in m.vertices:
        p = matrix @ v.co
        v.co = V((p.x, p.y, height(p) + v.co.z * matrix.to_scale().z))
    put(m, Matrix.Identity(4))


def crowd(clip, frames, balls=None, puddle=None, seed=4):
    """Everybody on the road along the pair, in the finished clips."""
    o, _ = bring(ART + '/surfers/crowd/surfer-crowd.blend', lambda n: n == 'surfer-crowd' or n.endswith(('_LOD0', '_LOD1')))
    _, clips = bring(HOME + '/surfer-dunk.blend', lambda n: False, ('Surfer_BallThrow', 'Surfer_Dunked'))
    rig = o['surfer-crowd']
    for t in rig.animation_data.nla_tracks: t.mute = True
    action = clips[clip]
    rig.animation_data.action = action
    rig.animation_data.action_slot = action.slots[0]
    r = random.Random(seed)
    poses, hands = {}, {}
    for f in frames:
        poses[f] = dict(zip([(l, d) for l in LOOKS for d in (0, 1)], frozen(rig, [o['surfer-%s_LOD%d' % (l, d)] for l in LOOKS for d in (0, 1)], f)))
        hand = rig.evaluated_get(lab.view_layers[0].depsgraph).pose.bones['hand.R']
        hands[f] = rig.matrix_world @ hand.matrix @ V((0, hand.length * .8, 0))
    camera, placed = PLACE @ V(CAMERAS[WHAT][0]), []
    inverse, eye = PLACE.inverted(), PLACE @ V((-.35, -1.8, 11.5))
    for i in range(len(path) - 1):
        for _ in range(9):
            along = path[i + 1] - path[i]
            side = V((-along.y, along.x, 0)).normalized()
            p = path[i].lerp(path[i + 1], r.random()) + side * r.uniform(-4.6, 4.6)
            q = inverse @ p
            if abs(q.x) > 30 or (p - camera).length < (5.5 if WHAT == 'road' else 8) or any((p - o_).length < 2.3 for o_ in placed): continue
            placed.append(p.copy())
            p.z = height(p)
            if clip == 'Surfer_BallThrow':
                turn = atan2((eye - p).y, (eye - p).x) + pi / 2 + r.uniform(-.12, .12)
            else:                                               # the water comes from the tower, and takes them along
                look = camera if WHAT in ('soaked', 'road') and r.random() < .5 else eye      # half of them were turned right round
                turn = atan2((look - p).y, (look - p).x) + pi / 2 + r.uniform(-.7, .7)
            where = Matrix.Translation(p) @ Matrix.Rotation(turn, 4, 'Z') @ Matrix.Scale(r.uniform(.95, 1.06), 4)
            f = r.choice(frames)
            put(poses[f][r.choice(LOOKS), 0 if (p - camera).length < 24 else 1], where)
            if puddle and r.random() < .75: laid(puddle, Matrix.Translation((p.x, p.y, 0)) @ Matrix.Rotation(r.uniform(0, 6), 4, 'Z') @ Matrix.Diagonal((.5, .5, .5, 1)))
            if balls and f <= 23: put(balls, Matrix.Translation(where @ hands[f]) @ Matrix.Scale(.55, 4))
            elif balls and r.random() < .5:                     # on its way
                t = r.uniform(.1, .9)
                a, b = where @ hands[f], eye + V((r.uniform(-2, 2), 0, r.uniform(-2, 2)))
                put(balls, Matrix.Translation(a.lerp(b, t) + V((0, 0, 10 * t * (1 - t)))) @ Matrix.Rotation(r.uniform(0, 6), 4, 'X') @ Matrix.Scale(.9, 4))
    print('OUT', len(placed), 'surfers', flush=True)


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
    wave, puddle, ball = tower(*{'line': ('Dunk_Idle', 1), 'dunk': ('Dunk_Attack', 55), 'road': ('Dunk_Attack', 55), 'soaked': ('Dunk_Attack', 164)}[WHAT])
    if WHAT == 'line': crowd('Surfer_BallThrow', (6, 14, 19, 23, 27, 44, 52), balls=ball)
    if WHAT in ('dunk', 'road'):
        crowd('Surfer_Dunked', (4, 6, 8, 10, 12, 15))
        laid(wave, PLACE @ Matrix.Translation((4, 0, 0)) @ Matrix.Diagonal((1.75, 1.75, .85 if WHAT == 'road' else 1.25, 1)))
    if WHAT == 'soaked': crowd('Surfer_Dunked', (61,), puddle=puddle)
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
