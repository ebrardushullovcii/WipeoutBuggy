"""Pictures of what the player would have seen: the map's own art, the car where it was, and the camera of the game.

    python picture.py Coast ../../work/drive frames.json out_folder [--width 1280] [--samples 24]

frames.json is a list of dicts: file (name of the picture), car, and one frame of a filmed drive (at, q, lift, steer, eye, look, fov, all as drive.cpp writes them).
The light and the plants are those of the .blend, so it looks a bit different from the game. Needs bpy 5.3.
"""
import json, math, os, re, sys, time
import bpy
from mathutils import Matrix, Quaternion, Vector

FADES = re.compile('Town.house|Roof.wedge|Roof.bridge|Salt.Rush.arch|Wind.pump|Sunbreak.Light|Derby.far.grid')  # the game fades these when they hide the car
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.normpath(HERE + '/../..'); ART = REPO + '/art'
CARS = {  # where each car's art is, and how high the middle of its box is over the ground (HullHeight in the game)
    'Buggy': ('hero-buggy/buggy.blend', 'HERO BUGGY', .82), 'MonsterTruck': ('monster-truck/monster-truck.blend', 'MONSTER TRUCK', 1.28), 'Motorcycle': ('motorcycle/motorcycle.blend', None, .66),
    'Lawnmower': ('lawnmower/lawnmower.blend', 'LAWNMOWER', .74), 'BumperCar': ('bumper-car/bumper-car.blend', 'BUMPER CAR', .64), 'SwanBoat': ('swan-boat/swan-boat.blend', 'SWAN BOAT', .80),
    'StretchLimo': ('stretch-limo/stretch-limo.blend', 'STRETCH LIMO', .88), 'ShoppingCart': ('finds/shopping-cart.blend', 'find Cart', .92)}


def rider(car):
    """Loads a car once. Returns the empty that carries it, and its wheels."""
    file, group, high = CARS.get(car, CARS['Buggy'])
    with bpy.data.libraries.load(f'{ART}/{file}') as (have, want):
        if group: want.collections = [c for c in have.collections if c == group]
        else: want.objects = [o for o in have.objects if o not in ('Camera',)]
    objs = list(want.collections[0].all_objects) if group else [o for o in want.objects if o]
    if not group:
        def top(o):
            while o.parent: o = o.parent
            return o
        objs = [o for o in objs if top(o).name.startswith('Scorchfin_Lean')]
    root = bpy.data.objects.new('Ride ' + car, None); bpy.context.scene.collection.objects.link(root)
    for o in objs:
        if o.name not in bpy.context.scene.objects: bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    for o in objs:
        if '_LOD' in o.name or o.name.startswith(('Rack_', 'UCX_')): o.hide_render = True
        if o.parent is None or o.parent not in objs: m = o.matrix_world.copy(); o.parent = root; o.matrix_parent_inverse = Matrix(); o.matrix_basis = m
    wheels = {k: next((o for o in objs if re.match('Wheel_' + k, o.name)), None) for k in ('FR', 'FL', 'RR', 'RL')}  # the art names sides as seen from the front, in the game's order
    rest = {k: o.matrix_basis.copy() for k, o in wheels.items() if o}; return dict(root=root, wheels=wheels, rest=rest, high=high, parts=objs)


def clear_view(eye, car, mine):
    """Hides what the game would fade between the camera and the car. Returns it, to show it again."""
    gone = []
    for up in (.2, 1.0):
        goal = car + Vector((0, 0, up))
        for _ in range(12):
            bpy.context.view_layer.update(); way = goal - eye; hit, _, _, _, o, _ = bpy.context.scene.ray_cast(bpy.context.evaluated_depsgraph_get(), eye, way.normalized(), distance=max(way.length - .5, .1)); o = o and o.original
            if not hit or o in mine or not FADES.search(o.name): break
            o.hide_render = o.hide_viewport = True; gone.append(o)
    return gone


def main():
    a = sys.argv[1:]; opt = dict(width=1280, samples=24)
    while any(x.startswith('--') for x in a): i = next(i for i, x in enumerate(a) if x.startswith('--')); opt[a[i][2:]] = int(a[i + 1]); del a[i:i + 2]
    name, work, frames, out = a; d = json.load(open(f"{work}/{name.split('@')[0]}.json")); frames = json.load(open(frames)); os.makedirs(out, exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=f"{REPO}/{d['blend']}", load_ui=False); s = bpy.context.scene; r = s.render
    r.engine = 'CYCLES'; c = s.cycles; c.device = 'CPU'; c.samples = opt['samples']; c.use_adaptive_sampling = True; c.adaptive_threshold = .08; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.max_bounces = 4; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.transmission_bounces = 3; c.transparent_max_bounces = 6; c.volume_bounces = 0
    r.use_persistent_data = True; r.resolution_x = opt['width']; r.resolution_y = opt['width'] * 9 // 16; r.resolution_percentage = 100; r.use_motion_blur = False; r.use_border = False; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 90
    cam = bpy.data.objects.new('Player', bpy.data.cameras.new('Player')); s.collection.objects.link(cam); s.camera = cam; cam.data.clip_start = .1; cam.data.clip_end = 3000; cam.data.dof.use_dof = False
    if '@' in name:  # another height of the lake: the sheet of water goes with it
        for o in bpy.data.objects:
            if re.search('water|lake', o.name, re.I) and o.type == 'MESH' and abs(o.matrix_world.translation.z + max(v[2] for v in o.bound_box) - d['water']) < 1: o.location.z += float(name.split('@')[1]) - d['water']
    rides = {}; S = Matrix.Diagonal((1, -1, 1)).to_4x4(); A = Matrix(((0, -1, 0, 0), (-1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1))); flip = lambda p: Vector((p[0], -p[1], p[2]))
    for f in frames:
        car = f['car'] if f['car'] in CARS else 'Buggy'
        if car not in rides: rides[car] = rider(car)
        for k, q in rides.items():
            for o in q['parts']: o.hide_render = k != car or '_LOD' in o.name or o.name.startswith(('Rack_', 'UCX_'))
        R = rides[car]; x, y, z, w = f['q']; body = Quaternion((w, x, y, z)).to_matrix().to_4x4()
        R['root'].matrix_world = Matrix.Translation(flip(f['at'])) @ S @ body @ A @ Matrix.Translation((0, 0, -R['high']))
        for i, k in enumerate(('FR', 'FL', 'RR', 'RL')):
            if R['wheels'][k]:
                m = R['rest'][k].copy(); at = m.translation.copy(); m.translation = (0, 0, 0); turn = Matrix.Rotation(math.radians(-f['steer']) if i < 2 else 0, 4, 'Z'); R['wheels'][k].matrix_basis = Matrix.Translation(at + Vector((0, 0, f['lift'][i]))) @ turn @ m
        eye, look = flip(f['eye']), flip(f['look']); cam.matrix_world = Matrix.Translation(eye) @ (look - eye).to_track_quat('-Z', 'Y').to_matrix().to_4x4(); cam.data.sensor_fit = 'HORIZONTAL'; cam.data.angle = math.radians(f['fov'])
        gone = clear_view(eye, flip(f['at']), set(R['parts'])); t = time.time(); r.filepath = f"{os.path.abspath(out)}/{f['file']}"; bpy.ops.render.render(write_still=True); print('PICTURE', f['file'], round(time.time() - t, 1), 's', 'faded: ' + ', '.join(o.name for o in gone) if gone else '', flush=True)
        for o in gone: o.hide_render = o.hide_viewport = False


if __name__ == '__main__': main()
