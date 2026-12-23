"""Pictures from the finished files only (snow-globe.blend, surfer-shaken.blend), so they also show that those files work.

python shots.py coast [name ...]     on the coast map, with the buggy, the crowd and a finished tower next to it -> work/coast-<name>.png
python shots.py studio [name ...]    large close-ups on a plain background -> work/studio-<name>.png
Settings go in front: PX=1600 SPP=48, LOD=1 or 2 for the lighter versions, PAIR=09 for another marker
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
PX, SPP, PAIR = int(os.getenv('PX', '1000')), int(os.getenv('SPP', '12')), os.getenv('PAIR', '09')
LOD = '_LOD' + os.environ['LOD'] if os.getenv('LOD') else ''
LOOKS = ('kip', 'june', 'finn', 'coco', 'bo', 'luna')
RIDERS = 10


class Shot:
    """Loads and poses pieces in a scene of their own, then hangs finished copies into the picture."""

    def __init__(self, scene):
        self.scene, self.lab, self.ready = scene, bpy.data.scenes.new('lab'), {}
        self.people = None

    def bring(self, file, names, actions=()):
        with bpy.data.libraries.load(file) as (there, here):
            here.objects = [n for n in there.objects if names(n)]
            here.actions = [a for a in there.actions if a in actions]
        for o in here.objects:
            self.lab.collection.objects.link(o)
            o.hide_viewport = False
        return {o.name.split('.')[0]: o for o in here.objects}, {a.name.split('.')[0]: a for a in here.actions}

    def freeze(self, o, frame):
        self.lab.frame_set(int(frame))
        dg = self.lab.view_layers[0].depsgraph
        return bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)

    def put(self, mesh, matrix):
        o = bpy.data.objects.new(mesh.name, mesh)
        self.scene.collection.objects.link(o)
        o.matrix_world = matrix
        return o

    def tower(self, clip, frame, place=Matrix(), tag=LOD, crew=True):
        parts = [n + tag for n in ('SnowGlobe_Mesh', 'SnowGlobe_Glass', 'SnowGlobe_Wind')]
        got, _ = self.bring(HOME + '/snow-globe.blend', lambda n: n == 'SnowGlobe' or n in parts)
        rig = got['SnowGlobe']
        for t in rig.animation_data.nla_tracks: t.mute = t.name != 'SnowGlobe_' + clip
        for n in parts:
            if 'Wind' not in n or clip == 'Attack': self.put(self.freeze(got[n], frame), place)
        self.lab.frame_set(int(frame))
        posed = rig.evaluated_get(self.lab.view_layers[0].depsgraph)        # the rig itself keeps its old pose: this scene isn't the open one
        riders = [posed.pose.bones['rider_%d' % (i + 1)].matrix.copy() for i in range(RIDERS)]
        for i, m in enumerate(riders):
            if clip == 'Attack' and crew and m.to_scale().x > .5: self.put(self.surfer(LOOKS[i % 6], 'Surfer_Shaken', 1 + (i * 7 + int(frame)) % 24, face='screaming' if frame < 110 else 'dizzy'), place @ m)
        return rig

    def surfer(self, look, clip, frame, lod=0, face=None):
        """face: 'screaming' or 'dizzy', from the pictures that faces.py made"""
        key = look, clip, int(frame), lod, face
        if key not in self.ready:
            if not self.people:
                o, run = self.bring(ART + '/surfers/crowd/surfer-crowd.blend', lambda n: n == 'surfer-crowd' or n.endswith(('_LOD0', '_LOD1')), ('Run',))
                _, more = self.bring(HOME + '/surfer-shaken.blend', lambda n: False, ('Surfer_Shaken', 'Surfer_Trapped'))
                self.people, self.acts = o, {**run, **more}
                for t in o['surfer-crowd'].animation_data.nla_tracks: t.mute = True
            rig = self.people['surfer-crowd']
            for p in rig.pose.bones: p.matrix_basis = Matrix()
            rig.animation_data.action = self.acts[clip]
            rig.animation_data.action_slot = self.acts[clip].slots[0]
            me = self.ready[key] = self.freeze(self.people['surfer-%s_LOD%d' % (look, lod)], frame)
            if face:
                if face not in self.ready:
                    m = self.ready[face] = me.materials[0].copy()
                    next(n for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and 'color' in n.image.name).image = bpy.data.images.load('%s/work/crowd-%s.png' % (HOME, face))
                me.materials.clear()
                me.materials.append(self.ready[face])
                me.polygons.foreach_set('material_index', [0] * len(me.polygons))
        return self.ready[key]

    def small(self, look, frame, matrix, lod=0):
        """a surfer in a globe of his own"""
        if 'small' not in self.ready:
            o, _ = self.bring(HOME + '/snow-globe.blend', lambda n: n in ('SurferGlobe', 'SurferGlobe_Glass'))
            self.ready['small'] = [q.data for q in o.values()]
        for m in self.ready['small']: self.put(m, matrix)
        self.put(self.surfer(look, 'Surfer_Trapped', frame, lod, 'screaming'), matrix)

    def camera(self, at, target, lens):
        c = bpy.data.cameras.new('c')
        o = bpy.data.objects.new('c', c)
        self.scene.collection.objects.link(o)
        o.location, o.rotation_euler = at, (V(target) - V(at)).to_track_quat('-Z', 'Y').to_euler()
        c.lens, c.clip_start, c.clip_end = lens, .05, 4000
        self.scene.camera = o

    def render(self, name, w, h):
        s = self.scene
        s.render.engine, s.cycles.device = 'CYCLES', 'CPU'
        s.cycles.samples, s.cycles.use_denoising, s.cycles.denoiser = SPP, True, 'OPENIMAGEDENOISE'
        s.cycles.max_bounces, s.cycles.transparent_max_bounces = 4, 16
        s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = w, h, 100
        s.render.image_settings.file_format = 'PNG'
        os.makedirs(HOME + '/work', exist_ok=True)
        s.render.filepath = '%s/work/%s.png' % (HOME, name)
        bpy.ops.render.render(write_still=True)
        print('OUT', name, flush=True)


# ---------------------------------------------------------------- on the coast map
# clip, frame, camera, target, lens, how many surfers are in small globes
COAST = {
    'shake': ('Attack', 97, (-14, -41, 6.5), (-.4, 0, 10.8), 23),
    'wind': ('Attack', 50, (-14, -41, 6.5), (-.4, 0, 10.8), 23),
    'throw': ('Attack', 117, (9, -36, 3.2), (-.5, 0, 12.0), 22),
    'pour': ('Attack', 152, (15, -41, 6.0), (-6, 0, 10.2), 23),
    'road': ('Attack', 100, (6.0, -21.5, 2.4), (-2.0, -4, 6.4), 20),
    'before': (None, 0, (-14, -41, 6.5), (-.4, 0, 10.8), 23),
}


def coast(name):
    clip, frame, eye, target, lens = COAST[name]
    bpy.ops.wm.open_mainfile(filepath=ART + '/map-coast/map-coast.blend', load_ui=False)
    s = bpy.context.scene
    shot = Shot(s)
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
    place = Matrix.Translation(spot) @ Matrix.Rotation(angle, 4, 'Z')
    camera = place @ V(eye)
    if clip:
        shot.tower(clip, frame, place, '')
        r, placed = random.Random(4), []
        inside = place.inverted()
        for _ in range(900):                                        # from all sides now, not only along the road
            q = V((r.uniform(-34, 30), r.uniform(-34, -8.5), 0))
            p = place @ q
            wide = 3.1 if name != 'wind' or q.y < -20 else 2.0
            if len(placed) > (30 if name != 'wind' else 46) or (p - camera).length < 6.5 or any((p - o).length < wide for o in placed) or (abs(q.x - 7.5) < 3 and q.y > -12) or (abs(q.x + 5) < 4 and q.y > -10.5): continue
            if (q - V((13, -15, 0))).length < 4.6: continue        # the buggy
            placed.append(p.copy())
            p.z = height(p)
            lod = 0 if (p - camera).length < 24 else 1
            look = r.choice(LOOKS)
            if name == 'wind': shot.put(shot.surfer(look, 'Run', r.choice((2, 6, 10, 15)), lod), Matrix.Translation(p) @ Matrix.Rotation(angle + atan2(1, -q.x * .05) + pi / 2 + r.uniform(-.5, .5), 4, 'Z'))
            else:
                away = atan2(camera.y - p.y, camera.x - p.x) + pi / 2 + r.uniform(-.9, .9)
                shot.small(look, r.choice((4, 14, 22, 30, 42, 53)), Matrix.Translation(p) @ Matrix.Rotation(away, 4, 'Z') @ Matrix.Rotation(radians(r.uniform(-9, 9)), 4, 'Y') @ Matrix.Rotation(radians(r.uniform(-9, 9)), 4, 'X'), lod)
        print('OUT', len(placed), 'surfers', flush=True)
    else:
        for file, x, names in (('freezer', -9, lambda n: n.startswith(('Core_', 'Cap_', 'Bill_'))), ('giant-fan', 9, lambda n: n.startswith('GF_') and not (n[3] in 'HT' and n[4].isdigit()))):
            got, _ = shot.bring('%s/%s/%s.blend' % (ART, file, file), names)
            shot.lab.view_layers[0].update()
            for o in got.values():
                if o.type == 'MESH': shot.put(o.data, place @ Matrix.Translation((x, 0, 0)) @ o.matrix_world)
    # the finished lighthouse on the next squares to both sides, to compare
    got, _ = shot.bring(ART + '/lighthouse-tower/lighthouse-tower.blend', lambda n: n.startswith('GL_') and not any(k in n for k in ('_KO_', 'LOD', 'Col', 'Beam')))
    shot.lab.view_layers[0].update()
    inside, squares = place.inverted(), [o for o in bpy.data.objects if o.name.startswith('TowerSquare_')]
    for side in (-1, 1):
        p = min((o.matrix_world.translation.copy() for o in squares if (inside @ o.matrix_world.translation).x * side > 14), key=lambda p: (p - spot).length)
        p.z = height(p)
        print('OUT lighthouse on', [round(x) for x in inside @ p])
        for o in got.values():
            if o.type == 'MESH': shot.put(o.data, Matrix.Translation(p) @ Matrix.Rotation(atan2(camera.y - p.y, camera.x - p.x) + pi / 2, 4, 'Z') @ o.matrix_world)
    with bpy.data.libraries.load(ART + '/hero-buggy/buggy.blend') as (there, here): here.collections = ['HERO BUGGY']
    o = bpy.data.objects.new('Buggy', None)
    s.collection.objects.link(o)
    o.instance_type, o.instance_collection = 'COLLECTION', here.collections[0]
    p = place @ V((13, -15, 0))
    p.z = height(p)
    o.matrix_world = Matrix.Translation(p) @ Matrix.Rotation(angle + radians(-52), 4, 'Z')
    camera.z = max(camera.z, height(camera) + 1.6)
    shot.camera(camera, place @ V(target), lens)
    for o in bpy.data.objects:                                      # a flag right in front of the camera, and the map's loot that floats in the air
        if o.name.startswith(('Cache •', 'Salvage •')) or any(k.name.startswith('07') for k in o.users_collection) and (o.matrix_world.translation - camera).length < 24: o.hide_render = True
    for o in s.objects:                                             # plants between the camera and the tower
        if o.type in ('MESH', 'EMPTY') and any(k.name.startswith(('04', '05')) for k in o.users_collection):
            q = place.inverted() @ o.matrix_world.translation
            t = (q.y - eye[1]) / (0 - eye[1])
            if -.35 < t < 1.1 and abs(q.x - eye[0] * (1 - t)) < 4 + 18 * max(0, t): o.hide_render = True
    shot.render('coast-' + name, PX, round(PX * .625))


# ---------------------------------------------------------------- on a plain background
# clip, frame, azimuth, height, target, size of the view in metres, width : height
STUDIO = {
    'tower': ('Idle', 1, -10, 5, (-.6, 0, 10.6), 37, 1.45),
    'back': ('Idle', 66, 162, 9, (0, 0, 10.4), 37, 1.45),
    'penguin': ('Idle', 1, -14, 3, (-11.4, 0, 9.6), 13, 1),
    'awake': ('Attack', 100, -6, 2, (-10.6, 0, 11.4), 11.5, 1),
    'gusto': ('Idle', 1, 10, 2, (11.6, 0, 9.9), 12.5, 1),
    'beach': ('Idle', 1, 2, 9, (0, -1, 8.6), 10.5, 1.2),
    'signs': ('Idle', 1, 2, 6, (0, -3, 3.4), 18, 1.6),
    'shop': ('Idle', 1, -48, 13, (-5.4, -4, 2.6), 6.6, 1.2),
    'key': ('Idle', 1, 14, 6, (4.2, -4.6, 3.6), 7.4, 1.2),
    'hat': ('Idle', 1, -18, 12, (-.6, 0, 18.6), 10.5, 1.2),
    'deep-breath': ('Attack', 14, -12, 4, (0, 0, 12.2), 38, 1.45),
    'wind': ('Attack', 50, -12, 6, (0, -2, 11.6), 38, 1.45),
    'shake': ('Attack', 97, -4, 4, (0, 0, 12.4), 17, 1),
    'throw': ('Attack', 118, -8, 2, (-.6, 0, 12.4), 38, 1.45),
    'pour': ('Attack', 150, -20, 6, (-1, -3, 10.4), 24, 1.2),
    'wipe': ('Attack', 183, -10, 4, (-7.8, 0, 10.8), 15, 1.1),
    'knocked-out': ('KnockedOut', 51, -6, 5, (0, 0, 10.2), 36, 1.45),
    'surfer-globe': ('small', 22, -14, 6, (0, 0, 1.52), 3.9, 1),
    'distance': ('Idle', 1, 0, 5, (0, 0, 9.6), 122, 3.6),
}


def toward(az, el):
    a, e = radians(az), radians(el)
    return V((sin(a) * cos(e), -cos(a) * cos(e), sin(e)))


def studio(name):
    clip, frame, az, el, target, view, aspect = STUDIO[name]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    shot = Shot(s)
    if clip == 'small': shot.small('kip', frame, Matrix())
    elif name == 'distance':
        for k, tag in ((-1, ''), (0, '_LOD1'), (1, '_LOD2')): shot.tower(clip, frame, Matrix.Translation((k * 38, 0, 0)), tag)
    else: shot.tower(clip, frame)
    n, r = 24, 30.                                                  # floor and wall in one piece, so there is no horizon
    side = [(-300, 0)] + [(50 + r * sin(t), r - r * cos(t)) for t in [pi / 2 * k / n for k in range(n + 1)]] + [(50 + r, 400)]
    g = bpy.data.meshes.new('floor')
    g.from_pydata([(x, y, h) for y, h in side for x in (-500, 500)], [], [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(len(side) - 1)])
    g.polygons.foreach_set('use_smooth', [True] * len(g.polygons))
    m = bpy.data.materials.new('floor')
    m.use_nodes = True
    p = m.node_tree.nodes['Principled BSDF']
    p.inputs[0].default_value, p.inputs['Roughness'].default_value = (.27, .38, .50, 1), .95
    g.materials.append(m)
    o = shot.put(g, Matrix.Rotation(radians(az), 4, 'Z'))
    target = V(target)
    s.world = bpy.data.worlds.new('w')
    s.world.use_nodes = True
    w = s.world.node_tree.nodes['Background']
    w.inputs[0].default_value, w.inputs[1].default_value = (.80, .88, 1, 1), .55
    s.view_settings.view_transform, s.view_settings.look, s.view_settings.exposure = 'AgX', 'AgX - Medium High Contrast', .32
    big, middle = (34, V((0, 0, 11))) if clip != 'small' else (5, target)
    for a, e, energy, colour, wide in ((az - 42, 40, 38, (1, .95, .87), 1.0), (az + 58, 16, 13, (.80, .90, 1), 1.4), (az + 172, 46, 34, (1, 1, 1), .9)):
        l = bpy.data.lights.new('L', 'AREA')
        l.shape, l.size, l.energy, l.color = 'DISK', big * wide, energy * big * big, colour
        o = bpy.data.objects.new('L', l)
        s.collection.objects.link(o)
        v = toward(a, e)
        o.location, o.rotation_euler = middle + v * big * 2.2, (-v).to_track_quat('-Z', 'Y').to_euler()
        o.visible_glossy = o.visible_camera = False                 # or the globe shows three round lamps
    shot.camera(target + toward(az, el) * view * 85 / 36, target, 85)
    shot.render('studio-' + name + LOD.lower(), PX, round(PX / aspect))


if __name__ == '__main__':
    kind, names = sys.argv[1], sys.argv[2:]
    for n in names or (COAST if kind == 'coast' else STUDIO): (coast if kind == 'coast' else studio)(n)
