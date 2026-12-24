"""Writes the newer enemies' .blend files as GLB with every clip, without touching the art: blender -b --factory-startup -P export_enemies.py -- <art folder> <output folder> [folder for things that aren't on somebody's bones]

The rubber surfer, the leader, the chain's clips and the gear of the tough ones all use the crowd's own bones. The leader comes twice: plain, and with his chest on his back.
The ones with a job of their own come once for each map. A model that isn't in the art yet is skipped.
"""
import bpy, os, sys
from mathutils import Matrix

art, out, *props = sys.argv[sys.argv.index('--') + 1:][:3]
src = os.path.join(art, 'new-enemies')
CHEST_AT = Matrix.Translation((0, .62, 1.60))  # where it hangs in his rest pose, from the art's README
os.makedirs(out, exist_ok=True)


def add_chest():
    """The chest rides on one bone, so it can be part of his mesh. It keeps the first pose of Chest_Ride, which already makes it small enough."""
    with bpy.data.libraries.load(os.path.join(src, 'leader-chest.blend')) as (there, here):
        here.objects = [n for n in there.objects if n == 'LootBox_Rig' or n.startswith(('Chest_LOD', 'Chest_Shades_LOD'))]; here.actions = ['Chest_Ride']
    mine = {a.name for a in bpy.data.actions if a.name.startswith('Leader_')}
    scene = bpy.context.scene; new = {o.name: o for o in here.objects}; rig = new['LootBox_Rig']; ride = here.actions[0]
    for o in new.values():
        scene.collection.objects.link(o); o.hide_set(False)
    data = rig.animation_data or rig.animation_data_create()
    for t in data.nla_tracks: t.mute = True
    data.action = ride; data.action_slot = ride.slots[0]
    scene.frame_set(1); bpy.context.view_layer.update(); deps = bpy.context.evaluated_depsgraph_get(); base = rig.matrix_world.inverted()
    for lod in range(4):
        him = bpy.data.objects[f'surfer-leader_LOD{lod}']; both = him.copy(); both.data = him.data.copy(); both.name = f'chest-leader_LOD{lod}'; scene.collection.objects.link(both); parts = [both]
        for name in (f'Chest_LOD{lod}', f'Chest_Shades_LOD{lod}'):
            o = new[name]; mesh = bpy.data.meshes.new_from_object(o.evaluated_get(deps)); mesh.transform(CHEST_AT @ base @ o.matrix_world)
            piece = bpy.data.objects.new(name + '_Worn', mesh); scene.collection.objects.link(piece); piece.vertex_groups.clear()
            piece.vertex_groups.new(name='chest').add(range(len(mesh.vertices)), 1., 'REPLACE'); parts.append(piece)
            # Joining keeps a picture's place only when the layers have the same name.
            mesh.uv_layers[0].name = both.data.uv_layers[0].name
        with bpy.context.temp_override(active_object=both, object=both, selected_objects=parts, selected_editable_objects=parts): bpy.ops.object.join()
    for o in new.values(): bpy.data.objects.remove(o)
    for a in [a for a in bpy.data.actions if a.name not in mine]: bpy.data.actions.remove(a)  # the chest's clips are for its own bones


MAPS = ('coast', 'desert', 'dam')
FILES = {**{n: 'new-enemies/' + n for n in ('rubber', 'leader', 'chain', 'tough-coast', 'tough-desert')},
         'worried-mum-coast': 'worried-mum/worried-mum', 'worried-mum-desert': 'worried-mum/worried-mum-desert', 'worried-mum-dam': 'worried-mum/worried-mum-dam',
         **{f'melon-dad-{m}': f'melon-dad/melon-dad-{m}' for m in MAPS}, **{f'lullaby-{m}': f'lullaby-singer/lullaby-{m}' for m in MAPS}, **{f'builder-{m}': f'sandcastle-builder/builder-{m}' for m in MAPS},
         **{f'twins-{m}': f'get-along-twins/twins-{m}' for m in MAPS}, 'twins-crowd-clips': 'get-along-twins/twins-crowd-clips',
         'beachcomber-coast': 'beachcomber/beachcomber', 'beachcomber-desert': 'beachcomber/beachcomber-desert', 'beachcomber-dam': 'beachcomber/beachcomber-dam',
         'tire-coast': 'tire-roller/tire-roller', 'tire-desert': 'tire-roller/tire-roller-desert', 'tire-dam': 'tire-roller/tire-roller-dam',
         'balloon-seller-coast': 'balloon-seller/balloon-seller', 'balloon-seller-desert': 'balloon-seller/balloon-seller-desert', 'balloon-seller-dam': 'balloon-seller/balloon-seller-dam',
         'sneak-coast': 'cardboard-sneak/cardboard-sneak', 'sneak-desert': 'cardboard-sneak/cardboard-sneak-desert', 'sneak-dam': 'cardboard-sneak/cardboard-sneak-dam', **{f'hitchhiker-{m}': f'hitchhiker/hitchhiker-{m}' for m in MAPS}}
for name, file in FILES.items():
    path = os.path.join(art, file + '.blend'); dst = os.path.join(out, name + '.glb')
    if not os.path.exists(path): print('ENEMIES not in the art yet:', file, flush=True); continue
    newest = max(os.path.getmtime(p) for p in (path, os.path.abspath(__file__), os.path.join(src, 'leader-chest.blend')) if os.path.exists(p))
    if os.path.exists(dst) and os.path.getmtime(dst) > newest: continue
    bpy.ops.wm.open_mainfile(filepath=path, load_ui=False)
    if name == 'leader': add_chest()
    rig = bpy.data.objects['surfer-crowd']
    for o in bpy.context.scene.objects:
        o.hide_set(False); o.hide_viewport = False; o.select_set(o == rig or o.parent == rig)
    bpy.context.scene.frame_set(1)
    bpy.ops.export_scene.gltf(filepath=dst + '.tmp.glb', export_format='GLB', use_selection=True, export_animations=True, export_skins=True, export_animation_mode='ACTIONS', export_frame_range=False, export_force_sampling=True,
                              export_rest_position_armature=True, export_optimize_animation_size=False, export_anim_slide_to_zero=True, export_anim_single_armature=True, export_influence_nb=4)
    os.replace(dst + '.tmp.glb', dst)
    print('ENEMIES', name, os.path.getsize(dst) // 1024, 'KB', flush=True)

# What stands, flies or lies around on its own goes to the weapons' things, for bake_props.py. Each map paints it in its own colours, so its material needs a name of its own.
# Some of it is in the same file as whoever drops it. Then only what starts with this name is taken.
ONLY = {**{f'cutout-{m}': 'cutout-loose' for m in MAPS}, **{f'tent-{m}': 'hitchhiker-tent' for m in MAPS}, **{f'tire-{m}': 'tire_loose' for m in MAPS}, **{f'pops-{m}': 'balloon_pop' for m in MAPS}}
for name, file in {**{f'melons-{m}': f'melon-dad/melons-{m}' for m in MAPS}, **{f'hotel-{m}': f'sandcastle-builder/hotel-{m}' for m in MAPS}, 'sleep': 'lullaby-singer/sleep',
                   **{f'cutout-{m}': FILES[f'sneak-{m}'] for m in MAPS}, **{f'tent-{m}': FILES[f'hitchhiker-{m}'] for m in MAPS}, **{f'tire-{m}': FILES[f'tire-{m}'] for m in MAPS}, **{f'pops-{m}': FILES[f'balloon-seller-{m}'] for m in MAPS}}.items() if props else ():
    path = os.path.join(art, file + '.blend'); dst = os.path.join(props[0], name + '.glb')
    if not os.path.exists(path): print('ENEMIES not in the art yet:', file, flush=True); continue
    if os.path.exists(dst) and os.path.getmtime(dst) > max(os.path.getmtime(path), os.path.getmtime(os.path.abspath(__file__))): continue
    os.makedirs(props[0], exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=path, load_ui=False)
    for m in bpy.data.materials: m.name = 'M_Enemy_' + name.replace('-', '_')
    for o in bpy.context.scene.objects:
        o.hide_set(False); o.hide_viewport = False; o.select_set(o.type in ('MESH', 'ARMATURE') and o.name.startswith(ONLY.get(name, '')))
    for a in bpy.data.actions if name not in ONLY else ():
        for slot in a.slots:
            rig = bpy.data.objects.get(slot.identifier[2:])
            if not rig: continue
            data = rig.animation_data or rig.animation_data_create(); track = data.nla_tracks.new(); track.name = a.name; strip = track.strips.new(a.name, 1, a); strip.action_slot = slot
    bpy.context.scene.frame_set(1); bpy.context.view_layer.update()
    bpy.ops.export_scene.gltf(filepath=dst + '.tmp.glb', export_format='GLB', use_selection=True, export_animations=True, export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_optimize_animation_size=False,
                              export_optimize_animation_keep_anim_armature=True, export_rest_position_armature=True)
    os.replace(dst + '.tmp.glb', dst)
    print('ENEMIES', name, os.path.getsize(dst) // 1024, 'KB', flush=True)
