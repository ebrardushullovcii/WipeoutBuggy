"""Writes the GLB files the game reads, like the coast's own export. blender -b -P export.py -- small-surfer kite-surfer crowd-carrier tower-breaker
Three of them get <name>-desert.glb with every clip, and -lod1.glb and -lod2.glb with the lighter meshes. The tower breaker is one file with four meshes and every clip."""
import bpy, os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import coast
ROOT = coast.ROOT
three = coast.load('export', [("os.path.basename(path)[:-6]", "os.path.basename(path)[:-13]"), ("name + ('.glb' if not i else '-lod%d.glb' % i)", "name + '-desert' + ('.glb' if not i else '-lod%d.glb' % i)")])


def breaker(path):
    bpy.ops.wm.open_mainfile(filepath=path); out = path[:-6] + '.glb'
    for o in bpy.data.objects: o.hide_set(False); o.hide_render = False
    bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_animations=True, export_skins=True, export_animation_mode='ACTIONS', export_frame_range=False, export_force_sampling=True, export_rest_position_armature=True, export_optimize_animation_size=False, export_anim_slide_to_zero=True, export_anim_single_armature=True)      # the settings of ../../surfers/animated/tools/export.py
    print('GLB', out, os.path.getsize(out) // 1024, 'KB', flush=True)


if __name__ == '__main__':
    for n in sys.argv[sys.argv.index('--') + 1:]: (breaker if n == 'tower-breaker' else three.run)(os.path.join(ROOT, n + '-desert.blend'))
