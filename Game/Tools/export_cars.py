"""Exports a car other than the buggy: one GLB for everything that is fixed, one per moving part, and car.json with where each part sits at rest.

  blender -b <car.blend> --factory-startup --python-exit-code 1 -P export_cars.py -- <name from data/cars.csv> <ArtCache>

Never saves the .blend. A new car needs one line in CARS, and its shape in Game/Source/WipeoutBuggy/CarModels.cpp.
"""
import bpy, json, os, re, sys

# Which meshes belong to the car, and which of them move on their own.
CARS = {
    'MonsterTruck': dict(collection='MONSTER TRUCK', moving=r'Wheel_|Caliper_|Axle_|Spring_|ShockTop_|ShockRod_|Link_|Shaft_|TenTon$|Jaw$|Flap_'),
    'ShoppingCart': dict(collection='find Cart', moving=r'Wheel_|Fork_'),
    'Motorcycle': dict(root='Scorchfin_Lean', moving=r'Steer$|Slider$|FrontWheel$|RearWheel$|Swingarm$|ShockTop_|ShockRod_'),
}
name, cache = sys.argv[sys.argv.index('--') + 1:][:2]
car = CARS[name]; out = os.path.join(os.path.abspath(cache), 'cars', name); os.makedirs(out, exist_ok=True)
for f in os.listdir(out): os.remove(os.path.join(out, f))


def top(o):
    while o.parent: o = o.parent
    return o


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


info = dict(parts={}, spots={o.name: dict(at=[round(v, 4) for v in o.matrix_world.translation], turn=round(o.matrix_world.to_euler().z, 4)) for o in everything if o.type == 'EMPTY' and o.name.startswith('Spot_')})
moving = [o for o in meshes if re.match(car['moving'], o.name)]
for o in moving:
    q = o.matrix_world.to_quaternion(); at = list(o.matrix_world.translation); size = o.matrix_world.to_scale()
    if max(abs(s - 1) for s in size) > 1e-4: raise SystemExit(f'{o.name} is scaled')
    info['parts'][o.name] = dict(at=[round(v, 5) for v in at], turn=[round(v, 5) for v in q], parent=o.parent.name if o.parent else '', **save(o.name, [(o.data, None)]))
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
json.dump(info, open(os.path.join(out, 'car.json'), 'w'), indent=1)
print('CAR', name, len(moving), 'moving parts, body', info['body'])
for k, v in info['parts'].items(): print('CAR  ', k, v['at'], v['turn'], v['parent'], v['faces'])
print('CAR   spots', {k: v['at'] for k, v in info['spots'].items()})
