"""Pictures on the coast map, from the finished files: python stage.py <picture> [percent] [samples] -> work/stage-<picture>.png

pictures: shock (everybody wet gets it), spin (the wheel turns, Riptide makes them wet), road (the shock, between the surfers), before (the two old towers, same camera as spin), finished (Speed Trap, same camera)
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
WHAT, PERCENT, SAMPLES = (sys.argv[1:] + ['spin', '40', '8'][len(sys.argv) - 1:])[:3]
PAIR = os.getenv('PAIR', '09')
CAMERAS = {'spin': ((-15.0, -46.0, 11.5), (1.2, -6, 13.6), 20.5), 'shock': ((8.5, -43.0, 10.0), (-.6, -4, 15.0), 20), 'road': ((-5.5, -27.5, 3.4), (.6, -3, 13.2), 15.5)}
CAMERAS['before'] = CAMERAS['finished'] = CAMERAS['spin']
WET = .62                                                       # the share that Riptide got
LOOKS = ('kip', 'june', 'finn', 'coco', 'bo', 'luna')

bpy.ops.wm.open_mainfile(filepath=ART + '/map-coast/map-coast.blend', load_ui=False)
s = bpy.context.scene
stage = bpy.data.collections.new('Eel of Fortune picture')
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


def tower(clip, frame, file='eel-of-fortune', name='EelOfFortune', extra='Zap'):
    o, _ = bring('%s/../%s/%s.blend' % (HOME, file, file), lambda n: n in (name, name + '_Mesh', name + '_' + extra))
    rig = o[name]
    for t in rig.animation_data.nla_tracks: t.mute = t.name != clip
    for m in frozen(rig, [o[name + '_Mesh'], o[name + '_' + extra]], frame): put(m, PLACE)
    return rig


def old_towers():
    """The water cannon and the lightning tower, on the two squares of the pair."""
    a, _ = bring(ART + '/water-cannon/water-cannon.blend', lambda n: n.startswith(('01 •', '02 •', '03 •')))
    b, _ = bring(ART + '/lightning-tower/lightning-tower.blend', lambda n: n.startswith('LW_') and 'LOD' not in n and 'Col' not in n and n not in ('LW_FX_Zap', 'LW_FX_Attack'))
    lab.view_layers[0].update()
    for group, x in ((a, -9), (b, 9)):
        print('OUT', sorted(group), flush=True)
        for piece in group.values():
            if piece.type == 'MESH' and not piece.hide_render: put(piece.data, PLACE @ Matrix.Translation((x, 0, 0)) @ piece.matrix_world)


def paint(name, colour, rough, strength=0., clear=0.):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value, p.inputs['Roughness'].default_value = (*colour, 1), rough
    p.inputs['Transmission Weight'].default_value, p.inputs['IOR'].default_value = clear, 1.2
    p.inputs['Emission Color'].default_value, p.inputs['Emission Strength'].default_value = (*colour, 1), strength
    return m


def crowd(moment, seed=4):
    """Everybody on the road along the pair, in finished clips. At the shock the wet ones light up, every second one as an X-ray."""
    o, walks = bring(ART + '/surfers/crowd/surfer-crowd.blend', lambda n: n == 'surfer-crowd' or n.endswith(('_LOD0', '_LOD1')), ('Run',))
    last, zapped = bring(ART + '/last-weapons/surfer-last.blend', lambda n: n in ('surfer', 'XRay_Surfer_Body', 'XRay_Surfer_Bones'), ('Surfer_Zapped',))
    rig = o['surfer-crowd']

    def poses(rig, meshes, action, frames):
        for t in rig.animation_data.nla_tracks: t.mute = True
        rig.animation_data.action = action
        rig.animation_data.action_slot = action.slots[0]
        return [frozen(rig, meshes, f) for f in frames]
    bodies = [o['surfer-%s_LOD%d' % (l, d)] for l in LOOKS for d in (0, 1)]
    walk = poses(rig, bodies, walks['Run'], (2, 9, 15, 22))
    if moment == 'shock':
        zap = poses(rig, bodies, zapped['Surfer_Zapped'], (1, 4, 7, 10))
        xray = poses(last['surfer'], [last['XRay_Surfer_Body'], last['XRay_Surfer_Bones']], zapped['Surfer_Zapped'], (2, 8))
    puddle = bpy.data.meshes.new('puddle')
    puddle.from_pydata([(cos(t) * (1.05 + .16 * sin(3 * t) + .1 * cos(5 * t)), sin(t) * (.95 + .13 * cos(4 * t)), .03) for t in [2 * pi * k / 40 for k in range(40)]], [], [list(range(40))])
    puddle.materials.append(paint('puddle', (.10, .25, .32), .04))
    r = random.Random(seed)
    camera, placed, wet = PLACE @ V(CAMERAS[WHAT][0]), [], 0
    inverse = PLACE.inverted()
    for i in range(len(path) - 1):
        for _ in range(9):
            along = path[i + 1] - path[i]
            side = V((-along.y, along.x, 0)).normalized()
            p = path[i].lerp(path[i + 1], r.random()) + side * r.uniform(-4.6, 4.6)
            q = inverse @ p
            if abs(q.x) > 32 or (p - camera).length < (4.2 if WHAT == 'road' else 8) or any((p - o_).length < 1.6 for o_ in placed) or (q - V((.3, -5.5, 0))).xy.length < 4.2: continue
            placed.append(p.copy())
            p.z = height(p)
            soaked = -17 < q.x < 15 and r.random() < WET + .2 * (WHAT == 'road')
            look, near_ = r.randrange(len(LOOKS)), 0 if (p - camera).length < 24 else 1
            turn = atan2(along.y, along.x) + pi / 2 + r.uniform(-.25, .25)
            wet += soaked
            if soaked: put(puddle, Matrix.Translation(p) @ Matrix.Rotation(r.uniform(0, 6), 4, 'Z'))
            if soaked and moment == 'shock':
                turn = atan2((camera - p).y, (camera - p).x) + pi / 2 + r.uniform(-.8, .8)
                at = Matrix.Translation(p + V((0, 0, .15))) @ Matrix.Rotation(turn, 4, 'Z')
                for m in r.choice(xray) if wet % 2 else [r.choice(zap)[look * 2 + near_]]: put(m, at)
            else: put(r.choice(walk)[look * 2 + near_], Matrix.Translation(p) @ Matrix.Rotation(turn, 4, 'Z') @ Matrix.Scale(r.uniform(.95, 1.06), 4))
    print('OUT', len(placed), 'surfers', wet, 'wet', flush=True)


def jet(rig):
    """Riptide's water, from the barrel to the road. Only for this picture, the game has its own."""
    b = rig.pose.bones['riptide_gun']
    m = PLACE @ b.matrix @ b.bone.matrix_local.inverted()
    start, d = m @ V((-9, -5.7, 12.02)), (m.to_3x3() @ V((0, -1, 0))).normalized()
    pts = []
    for k in range(60):
        t = k / 30
        p = start + d * 15 * t - V((0, 0, 9.0)) * t * t
        pts.append(p)
        if p.z < height(p) + .1: break
    r, vs, fs, n = random.Random(2), [], [], 14
    for strand in range(5):
        base, a0 = len(vs), 2 * pi * strand / 5
        for k, p in enumerate(pts):
            w = (pts[min(k + 1, len(pts) - 1)] - pts[max(0, k - 1)]).normalized()
            u = w.cross(V((0, 0, 1))).normalized()
            v = u.cross(w)
            t = k / len(pts)
            c = p + (u * cos(a0 + 5 * t) + v * sin(a0 + 5 * t)) * (.42 + .5 * t)
            size = (.52 - .16 * t) * (1 + .22 * sin(k * 1.7 + strand))
            vs += [c + (u * cos(2 * pi * j / n) + v * sin(2 * pi * j / n)) * size for j in range(n)]
        fs += [[base + k * n + j, base + k * n + (j + 1) % n, base + (k + 1) * n + (j + 1) % n, base + (k + 1) * n + j] for k in range(len(pts) - 1) for j in range(n)]
    me = bpy.data.meshes.new('jet')
    me.from_pydata(vs, [], fs)
    me.polygons.foreach_set('use_smooth', [True] * len(fs))
    me.materials.append(paint('water', (.35, .78, .95), .08, .12, .35))
    put(me, Matrix())
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1)
    drop = bpy.data.meshes.new('drop')
    bm.to_mesh(drop)
    drop.polygons.foreach_set('use_smooth', [True] * len(drop.polygons))
    drop.materials.append(paint('foam', (.85, .96, 1), .25, .15))
    for k in range(420):                                            # drops along the way, and a splash where it lands
        if k < 150: p = r.choice(pts) + V([r.gauss(0, .55) for _ in range(3)])
        else:
            a, l = r.uniform(0, 2 * pi), abs(r.gauss(0, 2.1))
            p = pts[-1] + V((cos(a) * l, sin(a) * l, max(.1, r.uniform(0, 3.4) * (1 - l / 6))))
        put(drop, Matrix.Translation(p) @ Matrix.Scale(r.uniform(.05, .20), 4))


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
elif WHAT == 'finished':
    tower('SpeedTrap_Idle', 1, 'speed-trap', 'SpeedTrap', 'Flash')
elif WHAT == 'spin':
    jet(tower('EelOfFortune_Spin', 40))
    crowd('spin')
else:
    tower('EelOfFortune_Spin', 123)
    crowd('shock')
    for x, y, z, e in ((0, -13, 24.6, 9000), (0, -10, 5, 7000)):    # the lightning lights up the road
        l = bpy.data.lights.new('shock', 'POINT')
        l.energy, l.color, l.shadow_soft_size = e, (.74, .66, 1), 2.
        o = bpy.data.objects.new('shock', l)
        stage.objects.link(o)
        o.location = PLACE @ V((x, y, z))
if WHAT not in ('before', 'finished'): buggy(.3, -4.5, 172)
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
