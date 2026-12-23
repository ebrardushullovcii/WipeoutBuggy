"""Pictures on the coast map, from the finished files: python stage.py <picture> [percent] [samples] -> work/stage-<picture>.png

pictures: coast (he dries, it enjoys it), before (the two old towers, same camera), zap (the moment itself), clumps (the same, between the surfers)
PAIR chooses the marker, for example PAIR=05.
"""
import json
import os
import random
import sys
from math import atan2, cos, pi, radians, sin

import bpy
from mathutils import Matrix, Quaternion, Vector as V
from mathutils.bvhtree import BVHTree

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.dirname(os.path.dirname(HOME))
WHAT, PERCENT, SAMPLES = (sys.argv[1:] + ['zap', '40', '8'][len(sys.argv) - 1:])[:3]
PAIR = os.getenv('PAIR', '09')
CAMERAS = {'coast': ((-15.5, -38, 6.5), (.6, -3, 12.0), 22), 'zap': ((-13.5, -32, 3.4), (1.6, -4, 11.6), 19), 'clumps': ((2.5, -21.5, 2.2), (4.5, -4, 8.8), 18)}
CAMERAS['before'] = CAMERAS['coast']
BUGGY = (-.4, -7.5, 150)
LOOKS = ('kip', 'june', 'finn', 'coco', 'bo', 'luna')

bpy.ops.wm.open_mainfile(filepath=ART + '/map-coast/map-coast.blend', load_ui=False)
s = bpy.context.scene
stage = bpy.data.collections.new('Bad Hair Day picture')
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
    names = ('BadHairDay_Mesh', 'BadHairDay_Wind', 'BadHairDay_Bolts')
    o, _ = bring(HOME + '/bad-hair-day.blend', lambda n: n == 'BadHairDay' or n in names)
    rig = o['BadHairDay']
    for t in rig.animation_data.nla_tracks: t.mute = t.name != clip
    for m in frozen(rig, [o[n] for n in names], frame): put(m, PLACE)


def old_towers():
    """The two towers of the start, on the two squares of the pair."""
    o, _ = bring(ART + '/giant-fan/giant-fan.blend', lambda n: n in {'GF_' + p for p in ('Base', 'Pedestal', 'Yaw', 'Scarf', 'ScarfTail', 'Tilt', 'Shroud', 'Cage', 'Rotor', 'Face', 'Moustache', 'Brows')})
    a, _ = bring(ART + '/lightning-tower/lightning-tower.blend', lambda n: n.startswith('LW_'))
    lab.view_layers[0].update()
    for group, x in ((o, -9), (a, 9)):
        for piece in group.values():
            if piece.type == 'MESH': put(piece.data, PLACE @ Matrix.Translation((x, 0, 0)) @ piece.matrix_world)


SLOTS = [Matrix.Translation(k['place']) @ Quaternion([k['turn'][i] for i in (3, 0, 1, 2)]).to_matrix().to_4x4() for k in json.load(open(HOME + '/clump.json'))['slots']]


def people(clip, frames, wild):
    """The six looks in some moments of a clip, with their hair on end if wild: (look, distance, frame) -> meshes"""
    o, own = bring(ART + '/surfers/crowd/surfer-crowd.blend', lambda n: n == 'surfer-crowd' or n.endswith(('_LOD0', '_LOD1')), ('Run',))
    h, clips = bring(HOME + '/surfer-charged.blend', lambda n: n.startswith('SurferFrizz_'), ('Surfer_Charged', 'Surfer_Cling'))
    rig = o['surfer-crowd']
    for t in rig.animation_data.nla_tracks: t.mute = True
    action = own[clip] if clip in own else clips[clip]
    rig.animation_data.action = action
    rig.animation_data.action_slot = action.slots[0]
    for q in h.values():
        q.parent = rig
        q.modifiers[0].object = rig
        q.hide_render = False
    out = {}
    for f in frames:
        for d in (0, 1):
            bodies = frozen(rig, [o['surfer-%s_LOD%d' % (l, d)] for l in LOOKS], f)
            hair = frozen(rig, [h['SurferFrizz_' + l] for l in LOOKS], f) if wild else [None] * 6
            for l, b, w in zip(LOOKS, bodies, hair): out[l, d, f] = [m for m in (b, w) if m]
    return out


def crowd(seed=4):
    """Everybody on the road along the pair. In the attack they stick together in clumps of five, with some still on their way there."""
    r = random.Random(seed)
    wild = WHAT in ('zap', 'clumps')
    camera, placed, clumps = PLACE @ V(CAMERAS[WHAT][0]), [(PLACE @ V((*BUGGY[:2], 0)), 4.2)], 0
    inverse = PLACE.inverted()

    def spots(step, tries, wide, near_):
        for i in range(len(path) - 1):
            for _ in range(tries):
                along = path[i + 1] - path[i]
                side = V((-along.y, along.x, 0)).normalized()
                p = path[i].lerp(path[i + 1], r.random()) + side * r.uniform(-wide, wide)
                q = inverse @ p
                if abs(q.x) > 38 or (p - camera).length < near_ or any((p - o_).length < (step + s_) / 2 for o_, s_ in placed): continue
                placed.append((p.copy(), step))
                p.z = height(p)
                yield p, atan2(along.y, along.x) + pi / 2
    if wild:
        stuck = people('Surfer_Cling', (1, 4, 9, 13), True)
        with bpy.data.libraries.load(HOME + '/surfer-charged.blend') as (there, here): here.meshes = ['SurferZap_A', 'SurferZap_B']
        zaps = here.meshes
        for p, _ in spots(4.3, 6, 3.6, 7.5):
            base = Matrix.Translation(p) @ Matrix.Rotation(r.uniform(0, 2 * pi), 4, 'Z')
            looks = r.sample(LOOKS, 5)
            f, d = r.choice((1, 4, 9, 13)), 0 if (p - camera).length < 24 else 1
            for l, s_ in zip(looks, SLOTS):
                for m in stuck[l, d, f]: put(m, base @ s_)
            put(r.choice(zaps), base)
            clumps += 1
        loose = people('Surfer_Charged', (3, 5, 9), True)
        for p, ahead in spots(2.3, 14, 5.6, 6.5):
            f = r.choice((3, 5, 9))
            for m in loose[r.choice(LOOKS), 0 if (p - camera).length < 24 else 1, f]: put(m, Matrix.Translation(p) @ Matrix.Rotation(ahead + r.uniform(-.7, .7), 4, 'Z'))
    else:
        frames = (1, 4, 8, 12)
        run = people('Run', frames, False)
        for p, ahead in spots(1.4, 5, 4.4, 7.5):
            for m in run[r.choice(LOOKS), 0 if (p - camera).length < 22 else 1, r.choice(frames)]: put(m, Matrix.Translation(p) @ Matrix.Rotation(ahead + r.uniform(-.2, .2), 4, 'Z'))
    print('OUT', clumps, 'clumps', len(placed) - clumps - 1, 'others', flush=True)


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
elif WHAT == 'coast':
    tower('BadHairDay_Idle', 26)
else:
    tower('BadHairDay_Attack', 47)
    for x, y, z, power, colour in ((3, -7, 20, 7000, (.62, .42, 1)), (15, -6, 14, 5000, (1, .75, .3))):
        l = bpy.data.lights.new('flash', 'POINT')
        l.energy, l.color, l.shadow_soft_size = power, colour, 1.5
        o = bpy.data.objects.new('flash', l)
        stage.objects.link(o)
        o.location = PLACE @ V((x, y, z))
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
