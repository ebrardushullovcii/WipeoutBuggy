"""Pictures on the coast map, from the finished files: python stage.py <picture> [percent] [samples] -> work/stage-<picture>.png

pictures: guilty (he shows the ticket, the whole road looks guilty), road (the same, between the surfers), flash (the moment itself), before (the two old towers, same camera as guilty)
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
WHAT, PERCENT, SAMPLES = (sys.argv[1:] + ['guilty', '40', '8'][len(sys.argv) - 1:])[:3]
PAIR = os.getenv('PAIR', '09')
CAMERAS = {'guilty': ((-16.5, -33.5, 6.0), (-1.4, -3, 9.4), 23), 'road': ((3.5, -22.5, 2.3), (-1.5, -4, 7.4), 19), 'flash': ((9.5, -27.5, 3.2), (-3.2, -4, 9.0), 22)}
CAMERAS['before'] = CAMERAS['guilty']
LOOKS = ('kip', 'june', 'finn', 'coco', 'bo', 'luna')

bpy.ops.wm.open_mainfile(filepath=ART + '/map-coast/map-coast.blend', load_ui=False)
s = bpy.context.scene
stage = bpy.data.collections.new('Speed Trap picture')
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
    o, _ = bring(HOME + '/speed-trap.blend', lambda n: n in ('SpeedTrap', 'SpeedTrap_Mesh', 'SpeedTrap_Flash'))
    rig = o['SpeedTrap']
    for t in rig.animation_data.nla_tracks: t.mute = t.name != clip
    for m in frozen(rig, [o['SpeedTrap_Mesh'], o['SpeedTrap_Flash']], frame): put(m, PLACE)
    return PLACE @ rig.pose.bones['glare_bulb'].matrix.translation


def old_towers():
    """The two towers of the start, on the two squares of the pair."""
    sys.path.insert(0, ART + '/lifeguard-tower/source')
    import tiers
    names = set(tiers.visible(0, 0))
    o, _ = bring(ART + '/lifeguard-tower/lifeguard-tower.blend', lambda n: n in names)
    a, _ = bring(ART + '/lighthouse-tower/lighthouse-tower.blend', lambda n: n.startswith('GL_') and '_KO_' not in n and 'LOD' not in n and 'Col' not in n and 'Beam' not in n)
    lab.view_layers[0].update()
    for group, x in ((o, 9), (a, -9)):
        for piece in group.values():
            if piece.type == 'MESH': put(piece.data, PLACE @ Matrix.Translation((x, 0, 0)) @ piece.matrix_world)


def crowd(clip, frame, seed=4):
    """Everybody on the road along the pair, in the finished clips, turned towards the camera that caught them."""
    o, _ = bring(ART + '/surfers/crowd/surfer-crowd.blend', lambda n: n == 'surfer-crowd' or n.endswith(('_LOD0', '_LOD1')))
    _, clips = bring(HOME + '/surfer-guilty.blend', lambda n: False, ('Surfer_Caught', 'Surfer_Guilty'))
    rig = o['surfer-crowd']
    for t in rig.animation_data.nla_tracks: t.mute = True
    action = clips[clip]
    rig.animation_data.action = action
    rig.animation_data.action_slot = action.slots[0]
    r = random.Random(seed)
    frames = [frame + k for k in (0, 12, 26, 41, 55)] if clip == 'Surfer_Guilty' else [frame, frame + 1, frame + 3]
    poses = {f: dict(zip([(l, d) for l in LOOKS for d in (0, 1)], frozen(rig, [o['surfer-%s_LOD%d' % (l, d)] for l in LOOKS for d in (0, 1)], f))) for f in frames}
    camera, placed = PLACE @ V(CAMERAS[WHAT][0]), []
    inverse = PLACE.inverted()
    for i in range(len(path) - 1):
        for _ in range(9):
            along = path[i + 1] - path[i]
            side = V((-along.y, along.x, 0)).normalized()
            p = path[i].lerp(path[i + 1], r.random()) + side * r.uniform(-4.6, 4.6)
            q = inverse @ p
            if abs(q.x) > 30 or (p - camera).length < (3.6 if WHAT == 'road' else 7.5) or any((p - o_).length < 1.25 for o_ in placed): continue
            placed.append(p.copy())
            p.z = height(p)
            to = (PLACE @ V((-6, 0, 0))) - p
            away = atan2(to.y, to.x) + pi / 2
            ahead = atan2(along.y, along.x) + pi / 2
            if r.random() < (.8 if WHAT == 'road' else .42): away += pi * r.choice((-.8, .8, 1))           # it wasn't me: looks the other way
            turn = away + r.uniform(-.55, .55) if clip == 'Surfer_Guilty' else ahead + r.uniform(-.2, .2)
            put(poses[r.choice(frames)][r.choice(LOOKS), 0 if (p - camera).length < 22 else 1], Matrix.Translation(p) @ Matrix.Rotation(turn, 4, 'Z') @ Matrix.Scale(r.uniform(.95, 1.06), 4))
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
elif WHAT == 'flash':
    lamp = tower('SpeedTrap_Attack', 19)
    crowd('Surfer_Caught', 6)
    l = bpy.data.lights.new('flash', 'POINT')
    l.energy, l.color, l.shadow_soft_size = 260000, (1, .95, .82), 1.2
    o = bpy.data.objects.new('flash', l)
    stage.objects.link(o)
    o.location = lamp + PLACE.to_3x3() @ V((0, -2.2, 0))
else:
    tower('SpeedTrap_Attack', 116)
    crowd('Surfer_Guilty', 1)
if WHAT != 'before': buggy(-.4, -2.5, 168)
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
