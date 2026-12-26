"""Lets the paints that came in with a model be drawn on instanced meshes, by giving them parents of our own.

A model imported from a .glb brings its paints as instances of Unreal's own glTF materials (/InterchangeAssets/gltf). Those aren't allowed on instanced meshes,
and only a material itself can allow that, not an instance of it. In the editor Unreal allows it quietly when it is needed. The packed game can't, and draws its default gray instead.
That is what the ghost cars' wheels were: the wheels of the player's car, drawn instanced. Every car's paints are of this kind, and the race's rivals and items too.

So each of Unreal's glTF materials that a model of ours wears gets a copy in /Game/Art/Materials/Gltf that allows it, and the paints point to the copy.
The copy is the same material, so nothing looks different. Paints that only people wear stay as they are: their models have bones and are never drawn instanced.

The import does both by itself: build_content.py gives a model its parents right after bringing it in, and looks through everything that is imported already at its end.
So nothing has to be imported again, and running it again finds nothing to do. By itself it runs inside the Unreal editor: -ExecutePythonScript=instanced_paints.py
"""
import unreal as ue

EAL, MEL = ue.EditorAssetLibrary, ue.MaterialEditingLibrary
OURS, THEIRS = '/Game/Art/Materials/Gltf', '/InterchangeAssets/'


def own(parent):
    """Our copy of one of Unreal's materials, or of one of its instances with the copy of its own parent. Made and saved if it isn't there yet."""
    full = f'{OURS}/{parent.get_name()}'
    if EAL.does_asset_exist(full): return EAL.load_asset(full)
    copy = EAL.duplicate_asset(parent.get_path_name().split('.')[0], full)
    if not copy: raise RuntimeError('cannot copy ' + parent.get_path_name())
    if isinstance(copy, ue.MaterialInstanceConstant): MEL.set_material_instance_parent(copy, own(copy.get_editor_property('parent'))); MEL.update_material_instance(copy)
    else: copy.set_editor_property('used_with_instanced_static_meshes', True); MEL.recompile_material(copy)
    if not EAL.save_loaded_asset(copy, False): raise RuntimeError('cannot save ' + full)
    return copy


def theirs(paint):
    parent = paint.get_editor_property('parent') if isinstance(paint, ue.MaterialInstanceConstant) else None
    return parent if parent and parent.get_path_name().startswith(THEIRS) else None


def allow_models(paths):
    """The paints of the models among these freshly imported things. Saves only our copies: the import saves what it brought, as it always did. Returns how many it changed."""
    n = 0
    for path in paths:
        mesh = EAL.load_asset(str(path).split('.')[0])
        for slot in mesh.get_editor_property('static_materials') if isinstance(mesh, ue.StaticMesh) else []:
            paint = slot.get_editor_property('material_interface'); parent = theirs(paint)
            if parent: MEL.set_material_instance_parent(paint, own(parent)); MEL.update_material_instance(paint); n += 1
    return n


def allow(root='/Game/Art'):
    """Every paint below root that a model without bones wears and that still hangs on one of Unreal's materials. Returns their places.
    It asks Unreal's list of files for each paint's parent, so a paint that is fine already is never opened."""
    ar = ue.AssetRegistryHelpers.get_asset_registry(); done = []
    hard = ue.AssetRegistryDependencyOptions(include_soft_package_references=False, include_hard_package_references=True, include_searchable_names=False, include_soft_management_references=False, include_hard_management_references=False)
    kind = lambda package: next((str(d.asset_class_path.asset_name) for d in ar.get_assets_by_package_name(package)), '')
    for a in ar.get_assets_by_path(root, recursive=True):
        if str(a.asset_class_path.asset_name) != 'MaterialInstanceConstant' or THEIRS not in str(a.get_tag_value('Parent') or ''): continue
        if not any(kind(user) == 'StaticMesh' for user in ar.get_referencers(a.package_name, hard) or []): continue
        paint = EAL.load_asset(str(a.package_name)); parent = theirs(paint)
        if not parent: continue
        MEL.set_material_instance_parent(paint, own(parent)); MEL.update_material_instance(paint)
        if not EAL.save_loaded_asset(paint, False): raise RuntimeError('cannot save ' + str(a.package_name))
        done.append(str(a.package_name))
    return done


if __name__ == '__main__':
    import os, sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import import_memory  # Tools isn't on Unreal's list
    made = allow(); import_memory.after_tool()
    for folder in sorted({p.rsplit('/', 3)[0] for p in made}): ue.log(f'WB: {folder}: {sum(p.startswith(folder + "/") for p in made)} paints')
    ue.log(f'WB: OK instanced paints, {len(made)} of them got a parent of ours')
