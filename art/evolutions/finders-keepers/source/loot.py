"""What the thieves carry off on the other maps: python loot.py -> loot-desert.blend, loot-dam.blend and three .glb files each

The desert crowd's sandboards, and what the dam crowd took from the drowned town. Same skeleton, clips and names as in finders-keepers.blend, so the game only swaps the mesh.
"""
import os
import shutil

exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'finders_keepers.py'), encoding='utf8').read().split("if __name__ == '__main__':")[0])


def write(name, crowd, loot):
    s = bpy.context.scene; s.frame_start, s.frame_end = 1, 25; s.frame_set(1); s.render.filepath = '//'
    for a in D.actions: a.use_fake_user = True
    for m in list(D.materials):
        if not m.users: D.materials.remove(m)
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    for n in range(3):
        for o in D.objects: o.select_set(o.type != 'MESH' or o in loot[n])
        bpy.ops.export_scene.gltf(filepath='%s/%s%s.glb' % (HOME, name, '-lod%d' % n if n else ''), export_format='GLB', use_selection=True, export_yup=True, export_animations=True, export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_apply=False, export_optimize_animation_size=False, export_optimize_animation_keep_anim_object=True, export_optimize_animation_keep_anim_armature=True, export_image_format='AUTO')
    # the pictures stay where the crowd has them, 13 MB each. Only the way there is saved
    for i in D.images:
        if i.packed_file: i.unpack(method='REMOVE')
        i.filepath_raw = '//../../surfers/%s/source/maps/%s' % (os.path.dirname(crowd), os.path.basename(i.filepath_raw))
        if not os.path.exists(os.path.join(HOME, i.filepath_raw[2:])): raise SystemExit('no picture at ' + i.filepath_raw)
    t = '/tmp/%s.blend' % name; bpy.ops.wm.save_as_mainfile(filepath=t, compress=True, relative_remap=False, copy=True); shutil.move(t, '%s/%s.blend' % (HOME, name))


for name, crowd in (('loot-desert', 'crowd-desert/surfer-desert'), ('loot-dam', 'crowd-dam/surfer-dam')):
    begin(); collection('Loot'); rig = thief(); clips(rig); all_ = boards(rig, crowd)
    for o in [o for o in D.objects if o.type == 'MESH' and o not in all_]: D.objects.remove(o)
    write(name, crowd, [[o for o in all_ if ('_LOD%d' % n in o.name if n else '_LOD' not in o.name)] for n in range(3)])
    for o in all_: print('OUT', name, o.name, tris(o), [round(x, 2) for x in o.dimensions])
