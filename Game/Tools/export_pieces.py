"""Writes the .blend files that a map's own list names as GLB with every clip: blender -b --factory-startup -P export_pieces.py -- <art folder> <ArtCache> [map ...]

The lists are Tools/pieces/<Map>.py, see docs/map-pieces.md. Art that has its .glb beside it is skipped: that one is baked as it is. The others are only written again when their .blend is newer.
With --beside in place of <ArtCache> the .glb files go beside the .blend files, to be committed with them.
"""
import os, sys
import bpy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import map_pieces

art, cache, *only = sys.argv[sys.argv.index('--') + 1:]
for name in only or map_pieces.maps():
    for file in map_pieces.files(name):
        src, dst = os.path.join(art, file + '.blend'), map_pieces.glb(cache, name, file)
        if cache == '--beside': dst = os.path.join(art, file + '.glb')
        elif os.path.exists(os.path.join(art, file + '.glb')): continue
        if not os.path.exists(src) or os.path.exists(dst) and os.path.getmtime(dst) > os.path.getmtime(src): continue
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        bpy.ops.wm.open_mainfile(filepath=os.path.abspath(src), load_ui=False)
        bpy.context.scene.frame_set(1); chosen = []
        for o in bpy.data.objects:
            if o.name not in bpy.context.view_layer.objects: continue
            o.hide_set(False); o.select_set(False)
            # Cameras, lamps and floors for the pictures belong in a collection with Studio in its name.
            if o.type not in ('MESH', 'ARMATURE', 'EMPTY') or any('Studio' in c.name for c in o.users_collection): continue
            o.hide_viewport = False; o.select_set(True); chosen.append(o)
            for t in o.animation_data.nla_tracks if o.animation_data else (): t.mute = False
        bpy.context.view_layer.update()
        bpy.ops.export_scene.gltf(filepath=dst + '.tmp.glb', export_format='GLB', use_selection=True, export_yup=True, export_animations=True, export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_apply=False, export_morph=False,
                                  export_optimize_animation_size=False, export_optimize_animation_keep_anim_object=True, export_optimize_animation_keep_anim_armature=True)
        os.replace(dst + '.tmp.glb', dst)
        print('PIECES', name, file, len(chosen), 'objects', os.path.getsize(dst) // 1024, 'KB', flush=True)
