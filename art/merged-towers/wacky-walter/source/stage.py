"""Pictures on the coast map, from the finished files: python stage.py <picture> [percent] [samples] -> work/stage-<picture>.png

pictures: dance (he waves the bag, the road dances along), slap (his hand comes down on them), road (between the dancing surfers), before (the two old towers, same camera as dance), next (the finished Speed Trap beside him)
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
WHAT, PERCENT, SAMPLES = (sys.argv[1:] + ['dance', '40', '8'][len(sys.argv) - 1:])[:3]
PAIR = os.getenv('PAIR', '09')
CAMERAS = {'dance': ((10, -44, 6.0), (0, -3, 14.5), 21), 'slap': ((-19, -40, 7), (0, -4, 13), 21), 'road': ((5, -30, 2.6), (.5, -4, 13), 18), 'next': ((14, -56, 8), (21, -3, 14), 21)}
CAMERAS['before'] = CAMERAS['dance']
OLD = {'/giant-fan/giant-fan.blend': lambda n: n[:4] not in ('GF_T', 'GF_H') or n == 'GF_Tilt', '/decoy-tower/decoy-tower.blend': lambda n: n.startswith('BP_') and not n.startswith(('BP_FX', 'BP_Mouth_Wow'))}
LOOKS = ('kip', 'june', 'finn', 'coco', 'bo', 'luna')

bpy.ops.wm.open_mainfile(filepath=ART + '/map-coast/map-coast.blend', load_ui=False)
s = bpy.context.scene
stage = bpy.data.collections.new('Wacky Walter picture')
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
if ((path[min(range(len(path)), key=lambda i: (path[i] - spot).length)] - spot) @ V((sin(angle), -cos(angle), 0))) < 0: angle += pi      # his front looks at the road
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
    o, _ = bring(HOME + '/wacky-walter.blend', lambda n: n in ('WackyWalter', 'WackyWalter_Mesh'))
    rig = o['WackyWalter']
    for t in rig.animation_data.nla_tracks: t.mute = t.name != clip
    for m in frozen(rig, [q for n, q in o.items() if q.type == 'MESH'], frame): put(m, PLACE)
    return rig


def old_towers():
    """The two towers of the start, on the two squares of the pair."""
    for (file, wanted), x in zip(OLD.items(), (-9, 9)):
        o, _ = bring(ART + file, wanted)
        lab.view_layers[0].update()
        for piece in o.values():
            if piece.type == 'MESH': put(piece.data, PLACE @ Matrix.Translation((x, 0, 0)) @ piece.matrix_world)


def neighbour():
    """The finished Speed Trap, on the grass to his left."""
    o, _ = bring(ART + '/merged-towers/speed-trap/speed-trap.blend', lambda n: 'LOD' not in n and '_Col' not in n)
    rig = next(q for q in o.values() if q.type == 'ARMATURE')
    for t in rig.animation_data.nla_tracks: t.mute = t.name != 'SpeedTrap_Idle'
    p = PLACE @ V((42, 0, 0))
    p.z = height(p)
    for m in frozen(rig, [q for q in o.values() if q.type == 'MESH' and q.find_armature()], 1): put(m, Matrix.Translation(p) @ Matrix.Rotation(angle, 4, 'Z'))


BAG = V((0, 0, -3.3))                                           # where the handle hangs in his hand


def bag(rig):
    """Nana's Handbag on the bone the game uses."""
    o, _ = bring(ART + '/road-items/nanas-handbag.blend', lambda n: n in ('HandbagBig_Mesh', 'HandbagBig_Rig'))
    for t in o['HandbagBig_Rig'].animation_data.nla_tracks: t.mute = t.name != 'HandbagBig_Idle'
    lab.view_layers[0].update()
    b = rig.pose.bones['bag']
    where = b.matrix @ b.bone.matrix_local.to_3x3().to_4x4().inverted()
    put(frozen(rig, [o['HandbagBig_Mesh']], lab.frame_current)[0], PLACE @ where @ Matrix.Translation(BAG))


def crowd(seed=4):
    """Everybody on the road along the pair, in the finished clips. When he slaps, the ones under his hand fly."""
    o, _ = bring(ART + '/surfers/crowd/surfer-crowd.blend', lambda n: n == 'surfer-crowd' or n.endswith(('_LOD0', '_LOD1')))
    _, clips = bring(HOME + '/surfer-wacky.blend', lambda n: False, ('Surfer_Look', 'Surfer_Copycat'))
    _, more = bring(ART + '/surfers/crowd/surfer-crowd.blend', lambda n: False, ('Wipeout_A', 'Wipeout_B', 'Wipeout_C'))
    clips.update(more)
    rig = o['surfer-crowd']
    for t in rig.animation_data.nla_tracks: t.mute = True
    r = random.Random(seed)
    moments = [('Surfer_Copycat', f) for f in (1, 13, 25, 37, 61, 74, 85)] + [('Surfer_Look', f) for f in (8, 12)]
    flying = [(c, 9) for c in ('Wipeout_A', 'Wipeout_B', 'Wipeout_C')]
    poses = {}
    for clip, f in moments + (flying if WHAT == 'slap' else []):
        rig.animation_data.action = clips[clip]
        rig.animation_data.action_slot = clips[clip].slots[0]
        poses[clip, f] = dict(zip([(l, d) for l in LOOKS for d in (0, 1)], frozen(rig, [o['surfer-%s_LOD%d' % (l, d)] for l in LOOKS for d in (0, 1)], f)))
    camera, placed = PLACE @ V(CAMERAS[WHAT][0]), []
    inverse = PLACE.inverted()
    for i in range(len(path) - 1):
        for _ in range(9):
            along = path[i + 1] - path[i]
            side = V((-along.y, along.x, 0)).normalized()
            p = path[i].lerp(path[i + 1], r.random()) + side * r.uniform(-4.6, 4.6)
            q = inverse @ p
            if q.x < -30 or q.x > (62 if WHAT == 'next' else 30) or (p - camera).length < (5.5 if WHAT == 'road' else 7.5) or any((p - o_).length < 1.9 for o_ in placed): continue
            hand = inverse @ PLACE @ V((-1, -14, 0))
            hit = WHAT == 'slap' and (q.xy - hand.xy).length < 7.5
            if WHAT == 'slap' and (q.xy - hand.xy).length < 3.2: continue
            placed.append(p.copy())
            p.z = height(p) + (r.uniform(1.2, 4.2) if hit else 0)
            tower_ = PLACE @ V((0, 0, 0))
            seen = atan2((camera - p).y, (camera - p).x) + pi / 2
            looks = atan2((tower_ - p).y, (tower_ - p).x) + pi / 2
            what = r.choice(flying if hit else moments)
            turn = (looks if what[0] == 'Surfer_Look' or r.random() < .5 else seen) + r.uniform(-.7, .7)
            put(poses[what][r.choice(LOOKS), 0 if (p - camera).length < 24 else 1], Matrix.Translation(p) @ Matrix.Rotation(turn, 4, 'Z') @ Matrix.Scale(r.uniform(.95, 1.06), 4))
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
    rig_ = tower(*{'dance': ('Walter_Idle', 24), 'road': ('Walter_Idle', 50), 'slap': ('Walter_Attack', 44), 'next': ('Walter_Idle', 100)}[WHAT])
    if WHAT == 'next': neighbour()
    if WHAT == 'dance': bag(rig_)
    crowd()
    buggy(-.4, -2.5, 168)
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
