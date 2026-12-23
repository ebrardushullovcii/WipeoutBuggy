"""Export all five actions from the active Blender master."""
import bpy,os
bpy.ops.export_scene.gltf(filepath=os.path.splitext(bpy.data.filepath)[0]+'.glb',export_format='GLB',export_animations=True,export_animation_mode='ACTIONS',export_frame_range=False,export_force_sampling=True,export_optimize_animation_size=False,export_rest_position_armature=True)
