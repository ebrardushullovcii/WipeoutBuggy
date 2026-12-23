"""Writes the GLB files of a finished .blend. blender -b -P export.py -- small-surfer [more names]
<name>.glb has the full model and every clip. <name>-lod1.glb and -lod2.glb have the same skeleton and lighter meshes."""
import bpy, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def run(path):
    name = os.path.basename(path)[:-6]
    for i in range(3):
        bpy.ops.wm.open_mainfile(filepath=path); arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); keep = bpy.data.objects.get('%s_LOD%d' % (name, i))
        if not keep: continue
        for o in list(bpy.data.objects):
            if o not in (arm, keep): bpy.data.objects.remove(o, do_unlink=True)
        keep.hide_render = False; keep.hide_set(False); arm.animation_data.action = None
        for t in arm.animation_data.nla_tracks: t.mute = False
        if i:
            for t in list(arm.animation_data.nla_tracks): arm.animation_data.nla_tracks.remove(t)
        for b in arm.pose.bones: b.matrix_basis.identity()
        out = os.path.join(ROOT, name + ('.glb' if not i else '-lod%d.glb' % i))
        bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_animations=not i, export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_skins=True, export_rest_position_armature=True, export_yup=True, export_extras=True, export_image_format='AUTO', export_influence_nb=4); print('GLB', out, os.path.getsize(out) // 1024, 'KB', flush=True)


if __name__ == '__main__':
    for n in sys.argv[sys.argv.index('--') + 1:]: run(os.path.join(ROOT, n + '.blend'))
