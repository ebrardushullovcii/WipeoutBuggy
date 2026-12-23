"""Pictures on the coast map, from the finished files: python stage.py <picture> [percent] [samples] -> work/stage-<picture>.png

pictures: zap (his finger is on the lamp), light (they all want to look at it, and the handbag is ready), road (the same, between the surfers), bag (it flies), before (the two old towers, same camera as zap)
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
WHAT, PERCENT, SAMPLES = (sys.argv[1:] + ['zap', '40', '8'][len(sys.argv) - 1:])[:3]
PAIR = os.getenv('PAIR', '09')
CAMERAS = {'zap': ((7, -40, 6.0), (.6, -3, 11.6), 22), 'light': ((-13, -40, 7), (.5, -3, 11.6), 23), 'road': ((-6, -27, 2.4), (1.2, -4, 10.6), 18), 'bag': ((6, -42, 4.5), (-1, -8, 13.4), 21)}
CAMERAS['before'] = CAMERAS['zap']
OLD = {'/lightning-tower/lightning-tower.blend': lambda n: n.startswith('LW_'), '/decoy-tower/decoy-tower.blend': lambda n: n.startswith('BP_') and n not in ('BP_Mouth_Wow', 'BP_FX_Sweat')}
LOOKS = ('kip', 'june', 'finn', 'coco', 'bo', 'luna')

bpy.ops.wm.open_mainfile(filepath=ART + '/map-coast/map-coast.blend', load_ui=False)
s = bpy.context.scene
stage = bpy.data.collections.new('Bug Zapper picture')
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
    o, _ = bring(HOME + '/bug-zapper.blend', lambda n: n in ('BugZapper', 'BugZapper_Mesh', 'BugZapper_Halo') or n == 'BugZapper_Zap' and clip == 'BugZapper_Attack')
    rig = o['BugZapper']
    for t in rig.animation_data.nla_tracks: t.mute = t.name != clip
    for m in frozen(rig, [q for n, q in o.items() if q.type == 'MESH'], frame): put(m, PLACE)
    return rig.evaluated_get(lab.view_layers[0].depsgraph).pose.bones['bag'].head.copy()


def handbag(matrix, clip='HandbagBig_Idle', frame=6):
    o, _ = bring(ART + '/road-items/nanas-handbag.blend', lambda n: n in ('HandbagBig_Rig', 'HandbagBig_Mesh'))
    rig = o['HandbagBig_Rig']
    for t in rig.animation_data.nla_tracks: t.mute = t.name != clip
    put(frozen(rig, [o['HandbagBig_Mesh']], frame)[0], PLACE @ matrix)


def old_towers():
    """The two towers of the start, on the two squares of the pair."""
    for file, x in (('/lightning-tower/lightning-tower.blend', -9), ('/decoy-tower/decoy-tower.blend', 9)):
        o, _ = bring(ART + file, OLD[file])
        lab.view_layers[0].update()
        for piece in o.values():
            if piece.type == 'MESH': put(piece.data, PLACE @ Matrix.Translation((x, 0, 0)) @ piece.matrix_world)


def crowd(seed=7):
    """Everybody in front of the lamp, in the new clips, on their way to the light. Some are nearly there, some just were."""
    o, _ = bring(ART + '/surfers/crowd/surfer-crowd.blend', lambda n: n == 'surfer-crowd' or n.endswith(('_LOD0', '_LOD1')))
    _, clips = bring(HOME + '/surfer-light.blend', lambda n: False, ('Surfer_LightWalk', 'Surfer_LightFly', 'Surfer_LightZap'))
    rig = o['surfer-crowd']
    for t in rig.animation_data.nla_tracks: t.mute = True
    r = random.Random(seed)
    poses = {}

    def pose(clip, frame, look, lod):
        if (clip, frame, look, lod) not in poses:
            rig.animation_data.action = clips['Surfer_' + clip]
            rig.animation_data.action_slot = clips['Surfer_' + clip].slots[0]
            poses[clip, frame, look, lod] = frozen(rig, [o['surfer-%s_LOD%d' % (look, lod)]], frame)[0]
        return poses[clip, frame, look, lod]
    camera, placed = V(CAMERAS[WHAT][0]), []
    shock = WHAT == 'zap'

    def one(clip, frames, q, up=0, wild=.25):
        p = PLACE @ V((q.x, q.y, 0))
        p.z = height(p) + up
        look = angle + atan2(-q.y, -q.x) + pi / 2 + r.uniform(-wild, wild)           # to the lamp
        put(pose(clip, r.choice(frames), r.choice(LOOKS), 0 if (q - camera).length < 24 else 1), Matrix.Translation(p) @ Matrix.Rotation(look, 4, 'Z') @ Matrix.Scale(r.uniform(.95, 1.06), 4))
    for _ in range(2600):
        q = V((r.uniform(-27, 27), r.uniform(-34, -4.6), 0))
        far = V((q.x * .8, q.y, 0)).length
        if r.random() > 1.25 - far / 34 or (q - V((camera.x, camera.y, 0))).length < (4.6 if WHAT == 'road' else 9) or abs(q.x + 14.9) < 2.6 and q.y > -4.5 or abs(q.x - .2) < 2.4 and q.y > -10.5: continue
        if q.y > -5.6 and abs(q.x) > 4 or any((q - p).length < 1.8 for p in placed) or len(placed) > 95: continue
        placed.append(q)
        if shock and far < 15: one('LightZap', (4, 5, 8, 13) if r.random() < .72 else (61,), q, 0, .7 if far < 9 else .3)
        else: one('LightWalk', (1, 5, 9, 13, 17, 21), q)
    for k, (x, y, z) in enumerate(((-2.4, -7.0, 12.4), (-2.6, -8.4, 14.0), (3.4, -7.6, 15.0), (.6, -7.2, 9.6), (-6.8, -9.4, 5.6), (4.6, -9.4, 6.6), (-1.4, -11.0, 5.4), (5.4, -12.0, 3.4), (-6.4, -9.6, 17.2), (1.8, -12.6, 11.8))):
        one('LightZap' if shock else 'LightFly', (3, 4, 7, 10) if shock else (2, 4, 7, 10), V((x, y, 0)), z - (0 if not shock else 1), .35)
    print('OUT', len(placed), 'surfers', flush=True)


def glow(at, power, size, colour=(.52, .22, 1)):
    """The game needs a light in the lamp too."""
    l = bpy.data.lights.new('glow', 'POINT')
    l.energy, l.color, l.shadow_soft_size = power, colour, size
    k = bpy.data.objects.new('glow', l)
    stage.objects.link(k)
    k.location = PLACE @ V(at)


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
    if WHAT == 'zap':
        tower('BugZapper_Attack', 49)
        glow((0, -7.5, 9), 11000, 3.0)
    elif WHAT == 'bag':
        tower('BugZapper_BagThrow', 18)
        handbag(Matrix.Translation((-4.6, -9.5, 22.5)) @ Matrix.Rotation(radians(-28), 4, 'Y') @ Matrix.Rotation(radians(24), 4, 'X'))
        glow((0, 0, 22), 4000, 1.0)
        glow((-5.6, -13, 22), 2500, 1.0)
    else:
        handbag(Matrix.Translation(tower('BugZapper_BagWait', 46)))
        glow((0, -6, 11), 9000, 3.0)
    crowd()
    buggy(.2, -6.5 if WHAT != 'road' else -3, 172)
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
