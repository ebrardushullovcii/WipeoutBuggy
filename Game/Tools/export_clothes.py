"""Writes the crowd's clothes for every map that has some as GLB: blender -b --factory-startup -P export_clothes.py -- <art folder> <output folder> [only these files]

Everybody keeps the bones and the clips of the coast, so only the meshes and their picture come along. bake_clothes.py turns them into the crowd's plain meshes.
"""
import bpy, os, sys

art, out, *only = sys.argv[sys.argv.index('--') + 1:]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from clothes import FILES

os.makedirs(out, exist_ok=True)
sys.argv = sys.argv[:sys.argv.index('--')]
for name, file in FILES.items():
    if only and name not in only: continue
    path = os.path.join(art, file + '.blend')
    if not os.path.exists(path): print('CLOTHES missing', name); continue
    dst = os.path.join(out, name + '.glb'); chest = os.path.join(art, 'new-enemies', 'leader-chest.blend')
    if os.path.exists(dst) and os.path.getmtime(dst) > max(os.path.getmtime(p) for p in (path, os.path.abspath(__file__), chest)): continue
    bpy.ops.wm.open_mainfile(filepath=path, load_ui=False)
    if name == 'leader-dam':
        from leader_chest import add_chest
        add_chest(chest)
    rig = next(o for o in bpy.context.scene.objects if o.type == 'ARMATURE' and any(c.type == 'MESH' for c in o.children))
    for o in bpy.context.scene.objects:
        o.hide_set(False); o.hide_viewport = False; o.select_set(o == rig or (o.type == 'MESH' and o.parent == rig))
    bpy.ops.export_scene.gltf(filepath=dst + '.tmp.glb', export_format='GLB', use_selection=True, export_animations=False, export_skins=True, export_rest_position_armature=True, export_influence_nb=4)
    os.replace(dst + '.tmp.glb', dst)
    print('CLOTHES', name, os.path.getsize(dst) // 1024, 'KB', flush=True)
