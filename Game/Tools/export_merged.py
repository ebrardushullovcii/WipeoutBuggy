"""Writes the merged towers' .blend files as GLB with every clip, and what the car bumps into as plain points: blender -b --factory-startup -P export_merged.py -- <art folder> <output folder> [name ...]

Doesn't touch the art. A file is only written again when its .blend is newer. bake_merged.py takes it from there.
"""
import bpy, json, os, sys

art, out = sys.argv[sys.argv.index('--') + 1:][:2]
only = sys.argv[sys.argv.index('--') + 3:]
FILES = ['slushie-machine', 'frankenfridge', 'frankenfridge/snowman', 'eel-of-fortune', 'bad-hair-day', 'car-wash', 'snow-globe', 'dunk-tank', 'wacky-walter', 'flume-of-doom', 'speed-trap', 'bug-zapper', 'free-samples',
         'go-with-the-flow', 'go-with-the-flow/surfer-flow', 'good-coach-bad-coach']
os.makedirs(out, exist_ok=True)
for path in FILES:
    name = path.split('/')[-1]; src, dst = os.path.join(art, 'merged-towers', path.split('/')[0], name + '.blend'), os.path.join(out, name + '.glb')
    if only and name not in only: continue
    if not os.path.exists(src): print('MERGED missing', src); continue
    if os.path.exists(dst) and os.path.getmtime(dst) > os.path.getmtime(src): continue
    bpy.ops.wm.open_mainfile(filepath=src, load_ui=False)
    bpy.context.scene.frame_set(1)
    todo = [bpy.context.view_layer.layer_collection]  # the lighter versions, the loose pieces and the solid shapes are in collections that are switched off
    while todo: c = todo.pop(); c.exclude = False; c.hide_viewport = False; c.collection.hide_viewport = False; todo += c.children
    bpy.context.view_layer.update()
    chosen, solid = [], {}
    for o in bpy.data.objects:
        if o.name not in bpy.context.view_layer.objects: continue
        o.hide_viewport = False; o.hide_set(False); o.select_set(False)
        if o.type == 'MESH' and '_Col_' in o.name:
            bpy.context.view_layer.update(); solid[o.name] = [[round(c, 4) for c in o.matrix_world @ v.co] for v in o.data.vertices]
            continue
        if o.type not in ('MESH', 'ARMATURE', 'EMPTY') or any('Studio' in c.name for c in o.users_collection): continue
        o.select_set(True); chosen.append(o)
    for o in chosen:
        for t in o.animation_data.nla_tracks if o.animation_data else (): t.mute = False
    bpy.context.scene.frame_set(1); bpy.context.view_layer.update()
    bpy.ops.export_scene.gltf(filepath=dst + '.tmp.glb', export_format='GLB', use_selection=True, export_yup=True, export_animations=True, export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_apply=False, export_morph=False,
                              export_optimize_animation_size=False, export_optimize_animation_keep_anim_object=True, export_optimize_animation_keep_anim_armature=True, export_image_format='AUTO')
    json.dump(solid, open(os.path.join(out, name + '-solid.json'), 'w'), separators=(',', ':'))
    os.replace(dst + '.tmp.glb', dst)
    print('MERGED', name, len(chosen), 'objects,', len(solid), 'solid,', os.path.getsize(dst) // 1024, 'KB', flush=True)
