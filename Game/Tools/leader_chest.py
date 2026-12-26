"""The leader with his chest on his back. export_enemies.py and export_clothes.py use it inside Blender."""
import bpy
from mathutils import Matrix

CHEST_AT = Matrix.Translation((0, .62, 1.60))  # where it hangs in his rest pose, from the art's README


def add_chest(file):
    """The chest rides on one bone, so it can be part of his mesh. It keeps the first pose of Chest_Ride, which already makes it small enough."""
    with bpy.data.libraries.load(file) as (there, here):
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
