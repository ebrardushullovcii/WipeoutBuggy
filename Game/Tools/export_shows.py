"""Writes the models of the two shows around the rising water as GLB files for bake_shows.py: the storm tide on the coast and The Drop in Redwater. Run by Import-Shows.ps1.

  blender -b --factory-startup -P export_shows.py -- <art folder> <output folder>

The .blend files themselves never change. Their lighter versions aren't needed, because the import makes its own.
"""
import os, sys
import bpy

FILES = {'storm-tide': 'map-coast/pieces/storm-tide/storm-tide', 'the-drop': 'map-redwater/pieces/the-drop/the-drop'}


def main(art, out):
    os.makedirs(out, exist_ok=True)
    for name, path in FILES.items():
        bpy.ops.wm.open_mainfile(filepath=os.path.join(art, path + '.blend'))
        used = [o for o in bpy.data.objects if o.type == 'MESH']
        bpy.ops.object.select_all(action='DESELECT')
        for o in used:
            for x in (o, o.parent):
                if x and x.name in bpy.context.view_layer.objects: x.hide_viewport = False; x.hide_set(False); x.select_set(True)
            i = o.data.color_attributes.find('Dye')
            if i < 0: raise SystemExit(f'{o.name} has no paint')
            o.data.color_attributes.active_color_index = o.data.color_attributes.render_color_index = i
        to = os.path.join(out, name + '.glb')
        bpy.ops.export_scene.gltf(filepath=to, export_format='GLB', use_selection=True, export_yup=True, export_animations=True, export_animation_mode='NLA_TRACKS', export_force_sampling=True,
                                  export_apply=False, export_vertex_color='ACTIVE', export_all_vertex_colors=False)
        print('SHOWS', name, len(used), 'meshes', sum(len(o.data.polygons) for o in used), 'faces', round(os.path.getsize(to) / 1e6, 1), 'MB')


if __name__ == '__main__': main(*sys.argv[sys.argv.index('--') + 1:][:2])
