"""Writes a boss's .glb beside its .blend, with every move, the way art/bosses/source/assemble.py does after building one.

  blender -b <boss.blend> --factory-startup --python-exit-code 1 -P export_boss.py

Never saves the .blend."""
import bpy, os

out = bpy.data.filepath[:-6] + '.glb'
for o in bpy.context.view_layer.objects: o.hide_viewport = False
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_animations=True, export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_skins=True, export_extras=True,
                          export_rest_position_armature=True, export_yup=True, export_image_format='AUTO')
print('BOSS', os.path.basename(out), os.path.getsize(out) // 1048576, 'MB')
