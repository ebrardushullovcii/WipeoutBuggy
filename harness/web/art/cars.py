"""One of the game's cars for the page, light and with small pictures. python cars.py <repo> <name from data/cars.csv> <out folder>

Which meshes belong to a car comes from the game's own Game/Tools/export_cars.py. Racks, digits and other things that wait for their moment stay at home.
"""
import bpy, os, re, sys
repo, name, out = sys.argv[1:4]; repo, out = os.path.abspath(repo), os.path.abspath(out); MOST = 15000
code = open(os.path.join(repo, 'Game', 'Tools', 'export_cars.py'), encoding='utf-8').read(); space = {}; exec(code[code.index('CARS = {'):code.index('\nname, cache =')], space); car = dict(space['CARS'], Buggy=dict(collection='HERO BUGGY')).get(name)
folder = {'Buggy': 'hero-buggy'}.get(name) or re.sub(r'(?<=[a-z])(?=[A-Z])', '-', name).lower(); file = os.path.join(repo, 'art', folder, folder + '.blend')
if name == 'Buggy' and not os.path.exists(file): file = os.path.join(repo, 'art', folder, 'buggy.blend')
bpy.ops.wm.open_mainfile(filepath=file, load_ui=False)
def top(o):
    while o.parent: o = o.parent
    return o
for c in bpy.data.collections: c.hide_viewport = False
layers = [bpy.context.view_layer.layer_collection]
while layers: l = layers.pop(); l.exclude = False; l.hide_viewport = False; layers += list(l.children)
keep = [o for o in (bpy.data.collections[car['collection']].all_objects if 'collection' in car else [o for o in bpy.data.objects if top(o).name == car['root']]) if o.type == 'MESH' and not o.hide_render and not re.search(r'_LOD\d|^Rack_|^Count_|Umbrella_|^Smoke_', o.name) and len(o.data.polygons)]
for m in bpy.data.materials:
    if not m.node_tree: continue
    for l in list(m.node_tree.links):
        if l.to_node.type == 'BSDF_PRINCIPLED' and l.to_socket.name in ('Normal', 'Metallic', 'Roughness'): m.node_tree.links.remove(l)
    for n in m.node_tree.nodes:
        if n.type == 'BSDF_PRINCIPLED': n.inputs['Metallic'].default_value *= .4
most = 256 if name == 'Buggy' else 512
for i in bpy.data.images:
    if max(i.size) > most: k = most / max(i.size); i.scale(max(1, int(i.size[0] * k)), max(1, int(i.size[1] * k)))
total = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in keep); share = min(1, MOST / total) if name != 'Buggy' else .45
for o in bpy.context.view_layer.objects: o.select_set(False)
for o in keep:
    o.hide_viewport = False; o.hide_set(False); o.select_set(True)
    if o.data.shape_keys: bpy.context.view_layer.objects.active = o; o.shape_key_clear()
    d = o.modifiers.new('Less', 'DECIMATE'); d.ratio = share
bpy.ops.export_scene.gltf(filepath=os.path.join(out, f'car-{name}.glb'), use_selection=True, export_apply=True, export_animations=False, export_image_format='JPEG', export_yup=True)
print('CAR', name, len(keep), 'parts', total, 'triangles, times', round(share, 2), round(os.path.getsize(os.path.join(out, f'car-{name}.glb')) / 1e6, 2), 'MB', [round(max((o.matrix_world @ __import__('mathutils').Vector(c))[i] for o in keep for c in o.bound_box), 2) for i in range(3)])
