"""Exports what towers stand on where it's steep: blender -b --factory-startup -P export_bases.py -- <art folder> <output folder>

One GLB for each base and each lighter version, and bases.json with the corners of the block that stops the car. The paint is in the points, so there are no pictures.
Reads the .blend files without changing them.
"""
import glob, json, os, re, sys
import bpy

art, out = sys.argv[sys.argv.index('--') + 1:][:2]
src, out = os.path.join(os.path.abspath(art), 'tower-bases'), os.path.abspath(out)
os.makedirs(out, exist_ok=True)
for f in os.listdir(out):
    if f.endswith(('.glb', '.json')): os.remove(os.path.join(out, f))
bpy.ops.wm.read_factory_settings(use_empty=True)
meshes = []
for file in sorted(glob.glob(os.path.join(src, '*.blend'))):
    with bpy.data.libraries.load(file) as (have, want): want.meshes = list(have.meshes)
    meshes += want.meshes
# Every file brings its own paint, and Blender numbers all but the first. The game goes by the name.
for me in meshes:
    for i, m in enumerate(me.materials): me.materials[i] = bpy.data.materials.get(re.sub(r'\.\d{3}$', '', m.name), m)
bases = {}
for me in sorted(meshes, key=lambda m: m.name):
    # "Tower Base Coast_LOD1" becomes TowerBase_Coast_LOD1.
    label, solid = re.sub(r' Solid$', '', me.name), me.name.endswith(' Solid')
    name, lod = re.fullmatch(r'Tower Base (.+?)(?:_LOD(\d))?', label).groups()
    name = 'TowerBase_' + name.replace(' ', '')
    base = bases.setdefault(name, dict(name=name, lods=0, solid=[]))
    if solid:
        base['solid'] = sorted({(round(v.co.x * 100, 1), round(-v.co.y * 100, 1), round(v.co.z * 100, 1)) for v in me.vertices})  # as Unreal sees it
        continue
    # The game changes to a lighter one twice, at the same distances as the towers. The third version isn't needed.
    if lod and int(lod) > 2: continue
    if lod: base['lods'] = max(base['lods'], int(lod))
    me.validate(); me.color_attributes.active_color = me.color_attributes['Dye']
    o = bpy.data.objects.new(me.name, me); bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update(); o.select_set(True); bpy.context.view_layer.objects.active = o
    file = name + (f'_LOD{lod}' if lod else '')
    bpy.ops.export_scene.gltf(filepath=os.path.join(out, file + '.glb'), export_format='GLB', use_selection=True, export_yup=True, export_normals=True,
                              export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_animations=False)
    print('BASES', file, len(me.polygons), 'faces', [round(v, 2) for v in o.dimensions], [m.name for m in me.materials], flush=True)
    bpy.data.objects.remove(o)
for b in bases.values():
    if not b['solid'] or b['lods'] != 2: raise SystemExit(f'{b["name"]} is not complete: {b["lods"]} lighter versions, {len(b["solid"])} corners')
json.dump(list(bases.values()), open(os.path.join(out, 'bases.json'), 'w', encoding='utf8'), indent=1)
