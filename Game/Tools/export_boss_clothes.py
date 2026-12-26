"""Writes the bosses who come back halfway in new clothes as GLB: blender -b --factory-startup -P export_boss_clothes.py -- <art folder> <output folder> [only these]

They keep the bones and moves of the boss they are, so only the meshes and the pictures come along. bake_boss_clothes.py does the rest. boss_clothes.py says who wears what."""
import bpy, os, sys

art, out, *only = sys.argv[sys.argv.index('--') + 1:]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import boss_clothes

os.makedirs(out, exist_ok=True); sys.argv = sys.argv[:sys.argv.index('--')]
for name, how in boss_clothes.BOSSES.items():
    if only and name not in only: continue
    boss, parts = os.path.join(art, 'bosses', how['boss'] + '.blend'), os.path.join(art, how['parts'] + '.blend'); dst = os.path.join(out, name + '.glb')
    if not os.path.exists(parts): print('BOSS CLOTHES missing', name); continue
    if os.path.exists(dst) and os.path.getmtime(dst) > max(os.path.getmtime(p) for p in (boss, parts, boss_clothes.__file__, os.path.abspath(__file__))): continue
    rig = boss_clothes.dress(name, art)
    for o in bpy.context.scene.objects: o.hide_set(False); o.hide_viewport = False; o.select_set(o == rig or (o.type == 'MESH' and o.parent == rig))
    bpy.ops.export_scene.gltf(filepath=dst + '.tmp.glb', export_format='GLB', use_selection=True, export_animations=False, export_skins=True, export_rest_position_armature=True, export_influence_nb=4, export_vertex_color='MATERIAL')
    os.replace(dst + '.tmp.glb', dst); print('BOSS CLOTHES', name, os.path.getsize(dst) // 1024, 'KB', flush=True)
