"""Exports the giant scoop for the car tricks: blender -b --factory-startup -P export_tricks.py -- <art folder> <output folder>

One GLB for each stage, the splat and the blob. The paint is in the points, so there are no pictures. Reads the .blend without changing it.
"""
import os, sys
import bpy

art, out = sys.argv[sys.argv.index('--') + 1:][:2]
NAMES = {'Giant Scoop 1': 'Scoop_1', 'Giant Scoop 2': 'Scoop_2', 'Giant Scoop 3': 'Scoop_3', 'Giant Scoop Splat': 'Scoop_Splat', 'Giant Scoop Blob': 'Scoop_Blob'}
os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
with bpy.data.libraries.load(os.path.join(os.path.abspath(art), 'car-tricks', 'giant-scoop', 'giant-scoop.blend')) as (have, want): want.meshes = list(NAMES)
for me in want.meshes:
    me.validate(); me.color_attributes.active_color = me.color_attributes['Dye']
    o = bpy.data.objects.new(me.name, me); bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update(); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.export_scene.gltf(filepath=os.path.join(os.path.abspath(out), NAMES[me.name] + '.glb'), export_format='GLB', use_selection=True, export_yup=True, export_normals=True,
                              export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_animations=False)
    print('TRICKS', NAMES[me.name], len(me.polygons), 'faces', [round(v, 2) for v in o.dimensions], flush=True)
    bpy.data.objects.remove(o)
