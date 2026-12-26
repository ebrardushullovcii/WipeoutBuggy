"""Exports the giant scoop and the belly flop's crater for the car tricks: blender -b --factory-startup -P export_tricks.py -- <art folder> <output folder>

One GLB for each stage of the scoop, the splat and the blob, one for the crater and one for its three judges. The paint is in the points, so there are no pictures. Reads the .blend files without changing them.
"""
import os, sys
import bpy

art, out = sys.argv[sys.argv.index('--') + 1:][:2]
NAMES = {'Giant Scoop 1': 'Scoop_1', 'Giant Scoop 2': 'Scoop_2', 'Giant Scoop 3': 'Scoop_3', 'Giant Scoop Splat': 'Scoop_Splat', 'Giant Scoop Blob': 'Scoop_Blob'}
# The crater in full, because it lies under the camera. The judges in their first lighter version: they stand at its sides.
CRATER = {'Belly Flop Crater': 'Crater'}; JUDGES = {'Belly Flop Judges_LOD1': 'Crater_Judges'}
os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
meshes = []
for names, file in ((NAMES, 'giant-scoop/giant-scoop'), (CRATER, 'belly-flop-crater/belly-flop-crater'), (JUDGES, 'belly-flop-crater/belly-flop-crater-lods')):
    with bpy.data.libraries.load(os.path.join(os.path.abspath(art), 'car-tricks', file + '.blend')) as (have, want): want.meshes = list(names)
    meshes += want.meshes
NAMES = {**NAMES, **CRATER, **JUDGES}
for me in meshes:
    me.validate(); me.color_attributes.active_color = me.color_attributes['Dye']
    o = bpy.data.objects.new(me.name, me); bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update(); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.export_scene.gltf(filepath=os.path.join(os.path.abspath(out), NAMES[me.name] + '.glb'), export_format='GLB', use_selection=True, export_yup=True, export_normals=True,
                              export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_animations=False)
    print('TRICKS', NAMES[me.name], len(me.polygons), 'faces', [round(v, 2) for v in o.dimensions], flush=True)
    bpy.data.objects.remove(o)
