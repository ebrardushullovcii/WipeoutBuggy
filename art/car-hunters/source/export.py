"""Writes the GLB files the game reads, like the coast's own export: export.py -- desert dam coast
car-hunter-<place>.glb has the full goose and every clip, -lod1 to -lod3 have the lighter ones. For the coast it is only the lightest, car-hunter-coast-lod3.glb."""
import bpy, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def run(place):
    path = os.path.join(ROOT, 'car-hunter-coast-lod3.blend' if place == 'coast' else 'car-hunter-%s.blend' % place)
    for i in range(3 if place == 'coast' else 0, 4):
        bpy.ops.wm.open_mainfile(filepath=path); arm, keep = bpy.data.objects['car-hunter'], bpy.data.objects['car-hunter_LOD%d' % i]
        for o in list(bpy.data.objects):
            if o not in (arm, keep): bpy.data.objects.remove(o, do_unlink=True)
        keep.hide_render = False; keep.hide_set(False)
        if arm.animation_data:
            arm.animation_data.action = None
            for t in list(arm.animation_data.nla_tracks):
                t.mute = False
                if i: arm.animation_data.nla_tracks.remove(t)
        for b in arm.pose.bones: b.matrix_basis.identity()
        out = os.path.join(ROOT, 'car-hunter-%s%s.glb' % (place, '-lod%d' % i if i else ''))
        bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_animations=not i, export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_skins=True, export_rest_position_armature=True, export_yup=True, export_extras=True, export_image_format='AUTO', export_influence_nb=4); print('GLB', os.path.basename(out), os.path.getsize(out) // 1024, 'KB', flush=True)


if __name__ == '__main__':
    for p in sys.argv[sys.argv.index('--') + 1:]: run(p)
