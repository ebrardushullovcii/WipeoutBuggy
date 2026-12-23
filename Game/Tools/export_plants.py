"""Exports the shared plants: blender -b --factory-startup -P export_plants.py -- <art folder>/plants <ArtCache>

One GLB per plant and distance version, plus plants.json with the versions and the trunk colliders of every plant.
A race takes them from several folders, joined with |, and only the kinds it has: export_race.py has to run first.
  ... -- "<art folder>/plants-dam|<art folder>/map-redwater/look/plants" <ArtCache> PipeDream race_PipeDream

Reads the blends without changing them. Vertex colour RGB is paint, alpha is how far the wind moves a point.
"""
import glob, json, os, re, sys
import bpy
import numpy as np

src, out, *more = sys.argv[sys.argv.index('--') + 1:]
out = os.path.join(os.path.abspath(out), f'plants-{more[0]}' if more else 'plants'); os.makedirs(out, exist_ok=True)
only = {p['mesh'] for p in json.load(open(os.path.join(os.path.dirname(out), more[1], 'layout.json')))['places'] if p['role'] == 'plant'} if len(more) > 1 else None
bpy.ops.wm.read_factory_settings(use_empty=True)
plain = bpy.data.materials.new('Plant')
info = {}
for file in [f for folder in src.split('|') for f in sorted(glob.glob(os.path.join(os.path.abspath(folder), '*.blend')))]:
    with bpy.data.libraries.load(file) as (have, want): want.meshes = [n for n in have.meshes if ('_LOD' in n or n.startswith('UCX_')) and (only is None or re.sub(r'^UCX_|_LOD\d+$|(?<=\d)_\d+$', '', n) in only)]
    for me in want.meshes:
        co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
        if me.name.startswith('UCX_'):
            base = me.name[4:].rsplit('_', 1)[0]
            info.setdefault(base, dict(lods={}, hulls=[]))['hulls'].append(co.round(4).tolist()); continue
        base, lod = me.name.rsplit('_LOD', 1)
        info.setdefault(base, dict(lods={}, hulls=[]))['lods'][int(lod)] = me.name
        me.materials.clear(); me.materials.append(plain)
        me.color_attributes.active_color = me.color_attributes['Dye']
        o = bpy.data.objects.new(me.name, me); bpy.context.scene.collection.objects.link(o)
        bpy.context.view_layer.update(); o.select_set(True); bpy.context.view_layer.objects.active = o
        bpy.ops.export_scene.gltf(filepath=os.path.join(out, me.name + '.glb'), export_format='GLB', use_selection=True, export_yup=True, export_normals=True,
                                  export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_animations=False)
        bpy.data.objects.remove(o)
for base, e in info.items(): e['lods'] = [e['lods'][k] for k in sorted(e['lods'])]
json.dump(info, open(os.path.join(out, 'plants.json'), 'w'))
if only: assert only <= set(info), f'no plant called {sorted(only - set(info))}'
print('PLANTS', len(info), 'plants', sum(len(e['lods']) for e in info.values()), 'meshes', sum(len(e['hulls']) for e in info.values()), 'trunk hulls')
