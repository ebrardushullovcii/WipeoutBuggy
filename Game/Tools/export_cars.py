"""Exports a car other than the buggy: one GLB for everything that is fixed, one per moving part, and car.json with where each part sits at rest.

  blender -b <car.blend> --factory-startup --python-exit-code 1 -P export_cars.py -- <name from data/cars.csv> <ArtCache>

Never saves the .blend. A new car needs one line in CARS, and its shape in Game/Source/WipeoutBuggy/CarModels.cpp.
"""
import bpy, json, os, re, sys
import numpy as np

# Which meshes belong to the car, and which of them move on their own. more: a second file with parts, like racks.
CARS = {
    'MonsterTruck': dict(collection='MONSTER TRUCK', moving=r'Wheel_|Caliper_|Axle_|Spring_|ShockTop_|ShockRod_|Link_|Shaft_|TenTon$|Jaw$|Flap_'),
    'ShoppingCart': dict(collection='find Cart', moving=r'Wheel_|Fork_'),
    'Motorcycle': dict(root='Scorchfin_Lean', moving=r'Steer$|Slider$|FrontWheel$|RearWheel$|Swingarm$|ShockTop_|ShockRod_'),
    'Lawnmower': dict(collection='LAWNMOWER', moving=r'Wheel_|Caliper_|Axle_|Blades$|Deck$|ChuteFlap$|GrassBag$|Gnome$|Rack_', more='lawnmower-racks.blend'),
    'BumperCar': dict(collection='BUMPER CAR', moving=r'Wheel_|Caliper_|Ring$|Pole$|PoleTop$|Canopy$|Bell$|Rack_'),
    'SwanBoat': dict(collection='SWAN BOAT', moving=r'Wheel_|Caliper_|Neck_|Beak$|Lid_|Crown$|Wing|Pedals$|Tail$|Sign$|Rope$|Rack_'),
    'StretchLimo': dict(collection='STRETCH LIMO', moving=r'Wheel_|Caliper_|Axle_|Spring_|ShockTop_|ShockRod_|Link_|Shaft_|CarpetRoll$|TubWater$|Famous$|Flag_|Plant$'),
    'Dragster': dict(collection='DRAGSTER', moving=r'Wheel_|Caliper_|Axle_|Spring_|ShockTop_|ShockRod_|Link_|Shaft_|Engine$|Blower$|SunHat$|Umbrella$|Rack_', points=r'Nose$|Pipe_|Smoke_|Umbrella_Tip$',
                     # The umbrella opens with shape keys, which the game doesn't have. So it comes in seven poses, and the game shows one at a time.
                     steps={'Umbrella': dict(Umbrella_1=dict(Open=.25, Halfway=.75), Umbrella_2=dict(Open=.5, Halfway=1), Umbrella_3=dict(Open=.75, Halfway=.75), Umbrella_Open=dict(Open=1), Umbrella_Blown=dict(Open=1, InsideOut=.5), Umbrella_InsideOut=dict(Open=1, InsideOut=1))}),
    # The five at home on one map. One paint each, and every part has two lighter versions for the distance.
    'SnowCat': dict(collection='SNOW CAT', moving=r'Wheel_|Head$|Tail$'),
    'PopcornHarvester': dict(collection='POPCORN HARVESTER', moving=r'Wheel_|Reel$|Popcorn$'),
    'RunawayPiano': dict(collection='RUNAWAY PIANO', moving=r'Wheel_|Lid$|Pendulum$|Rack_'),
    'LostLuggage': dict(collection='LOST LUGGAGE', moving=r'Wheel_|Lid$|Tag$'),
    'FlyingSaucer': dict(collection='FLYING SAUCER', moving=r'Wheel_|Spoon$|TeaTag$'),
}
name, cache = sys.argv[sys.argv.index('--') + 1:][:2]
car = CARS[name]; out = os.path.join(os.path.abspath(cache), 'cars', name); os.makedirs(out, exist_ok=True)
for f in os.listdir(out): os.remove(os.path.join(out, f))


def top(o):
    while o.parent: o = o.parent
    return o


if 'more' in car:  # parts that wait in a second file beside the car's own
    with bpy.data.libraries.load(os.path.join(os.path.dirname(bpy.data.filepath), car['more'])) as (have, want): want.objects = [o for o in have.objects if re.match(car['moving'], o)]
    for o in want.objects: bpy.data.collections[car['collection']].objects.link(o); o.parent = None
for o in bpy.data.objects: o.hide_viewport = False  # racks are hidden, and hidden parts don't know where they stand
bpy.context.view_layer.update()
everything = list(bpy.data.collections[car['collection']].all_objects) if 'collection' in car else [o for o in bpy.data.objects if top(o).name == car['root']]
meshes = [o for o in everything if o.type == 'MESH' and '_LOD' not in o.name]
if not meshes: raise SystemExit('no meshes found for ' + name)
stage = bpy.data.scenes.new('Export'); bpy.context.window.scene = stage


def save(label, pieces, pictures=False):
    """Joins the pieces, each a mesh and where it goes, into one GLB with one set of texture coordinates."""
    made = []
    for me, place in pieces:
        me = me.copy()
        if place: me.transform(place)
        for uv in me.uv_layers[:1]: uv.name = 'UVMap'
        o = bpy.data.objects.new(label, me); stage.collection.objects.link(o); made.append(o)
    bpy.context.view_layer.update()
    for o in bpy.context.view_layer.objects: o.select_set(o in made)
    bpy.context.view_layer.objects.active = made[0]
    if len(made) > 1: bpy.ops.object.join()
    o = made[0]; o.name = label
    bpy.ops.export_scene.gltf(filepath=os.path.join(out, label + '.glb'), export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_animations=False, export_extras=False, use_active_scene=True, **({} if pictures else dict(export_image_format='NONE')))
    lo, hi = ([f(c[i] for c in o.bound_box) for i in range(3)] for f in (min, max)); n = len(o.data.polygons)
    bpy.data.objects.remove(o); return dict(low=[round(v, 4) for v in lo], high=[round(v, 4) for v in hi], faces=n)



def step(o, keys):
    """A copy of its mesh with some of its shape keys pushed in for good."""
    of = lambda k: np.array([p.co[:] for p in k.data]); all_ = o.data.shape_keys.key_blocks; rest = of(all_[0]); at = rest + sum(v * (of(all_[k]) - rest) for k, v in keys.items())
    me = o.data.copy(); t = bpy.data.objects.new('t', me); t.shape_key_clear(); bpy.data.objects.remove(t); me.vertices.foreach_set('co', at.astype(np.float32).ravel()); me.update(); return me


info = dict(parts={}, spots={o.name: dict(at=[round(v, 4) for v in o.matrix_world.translation], turn=round(o.matrix_world.to_euler().z, 4)) for o in everything if o.type == 'EMPTY' and (o.name.startswith('Spot_') or re.match(car.get('points', '$^'), o.name))})
moving = [o for o in meshes if re.match(car['moving'], o.name)]
for o in moving:
    q = o.matrix_world.to_quaternion(); at = list(o.matrix_world.translation); size = o.matrix_world.to_scale()
    if max(abs(s - 1) for s in size) > 1e-4: raise SystemExit(f'{o.name} is scaled')
    info['parts'][o.name] = dict(at=[round(v, 5) for v in at], turn=[round(v, 5) for v in q], parent=o.parent.name if o.parent else '', **save(o.name, [(o.data, None)]))
    for new, keys in car.get('steps', {}).get(o.name, {}).items(): info['parts'][new] = dict(info['parts'][o.name], **save(new, [(step(o, keys), None)]))
# All parts share a few large textures. They travel once, on a scrap of geometry that wears every material.
looks = []
for o in meshes:
    for m in o.data.materials:
        if m and m not in looks: looks.append(m)
me = bpy.data.meshes.new('Look'); me.from_pydata([(i + dx, dy, 0) for i in range(len(looks)) for dx, dy in ((0, 0), (.5, 0), (0, .5))], [], [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(len(looks))])
me.uv_layers.new(name='UVMap')
for i, m in enumerate(looks): me.materials.append(m); me.polygons[i].material_index = i
save('Look', [(me, None)], pictures=True); info['looks'] = [m.name for m in looks]
info['body'] = save('Body', [(o.data, o.matrix_world) for o in meshes if o not in moving])
# Lighter versions for the distance, where the car has them: <part>_LOD1 and _LOD2, built around the same middle as the part.
light = {o.name: o for o in bpy.data.objects if o.type == 'MESH' and re.search(r'_LOD[12]$', o.name) and any(c.name.startswith(car.get('collection', '-') + ' LOD') for c in o.users_collection)}
if light:
    fixed = [o.name for o in meshes if o not in moving]
    for k in '12':
        for o in moving:
            if o.name + '_LOD' + k in light: save(o.name + '_LOD' + k, [(light[o.name + '_LOD' + k].data, None)])
        rest = [light[n + '_LOD' + k] for n in fixed if n + '_LOD' + k in light]
        if rest: save('Body_LOD' + k, [(o.data, o.matrix_world) for o in rest])
    print('CAR   lighter versions', len(light))
json.dump(info, open(os.path.join(out, 'car.json'), 'w'), indent=1)
print('CAR', name, len(moving), 'moving parts, body', info['body'])
for k, v in info['parts'].items(): print('CAR  ', k, v['at'], v['turn'], v['parent'], v['faces'])
print('CAR   spots', {k: v['at'] for k, v in info['spots'].items()})
