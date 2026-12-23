"""Writes surfer-crowd.glb from surfer-crowd.blend: 24 meshes, one skeleton, one material, 11 clips. blender -b -P export.py"""
import bpy, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT, 'surfer-crowd.blend'))
for o in bpy.context.scene.objects: o.hide_set(False); o.hide_render = False
bpy.ops.export_scene.gltf(filepath=os.path.join(ROOT, 'surfer-crowd.glb'), export_format='GLB', export_animations=True, export_skins=True, export_animation_mode='ACTIONS', export_frame_range=False, export_force_sampling=True, export_rest_position_armature=True, export_optimize_animation_size=False, export_anim_slide_to_zero=True, export_anim_single_armature=True, export_influence_nb=4)
print('GLB', round(os.path.getsize(os.path.join(ROOT, 'surfer-crowd.glb')) / 1e6, 1), 'MB')
