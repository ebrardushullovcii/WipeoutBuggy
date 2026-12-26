"""Optional opaque counterparts for the F1 speed comparisons. Run with Unreal's Python commandlet."""
import os
import sys
import unreal as ue

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import import_memory

ROOT = '/Game/Art/Materials'
DEST = ROOT + '/Solid'
NAMES = ('M_Crowd', 'M_Prop', 'M_PropWater', 'M_Puff')
assets = ue.EditorAssetLibrary
tools = ue.AssetToolsHelpers.get_asset_tools()
ue.AssetRegistryHelpers.get_asset_registry().wait_for_completion()

for name in NAMES:
    source = assets.load_asset(f'{ROOT}/{name}')
    if not isinstance(source, ue.Material) or source.get_editor_property('blend_mode') != ue.BlendMode.BLEND_MASKED:
        raise RuntimeError(f'Expected the original masked {name}. Check the art import first.')
    # The map-specific outfits refer to this exact UMaterial package. Keep any
    # existing full import intact. Duplicating the graph retains its bone animation.
    if name == 'M_Crowd':
        path = f'{ROOT}/M_CrowdFar'
        if assets.does_asset_exist(path):
            far = assets.load_asset(path)
            if not isinstance(far, ue.Material) or far.get_editor_property('blend_mode') != ue.BlendMode.BLEND_OPAQUE:
                raise RuntimeError(f'Expected an opaque material at {path}')
        else:
            far = assets.duplicate_asset(f'{ROOT}/{name}', path)
            far.set_editor_property('blend_mode', ue.BlendMode.BLEND_OPAQUE)
            ue.MaterialEditingLibrary.recompile_material(far)
            if not assets.save_loaded_asset(far, False):
                raise RuntimeError(f'Could not save {path}')
        ue.log(f'Solid paint ready: {path}')
        continue
    # For the other three paints only the blend mode changes.
    # Instance parameters for the individual looks are copied at runtime.
    path = f'{DEST}/{name}_Solid'
    if assets.does_asset_exist(path):
        twin = assets.load_asset(path)
        if not isinstance(twin, ue.MaterialInstanceConstant) or twin.get_editor_property('parent') != source:
            raise RuntimeError(f'Unexpected asset at {path}')
    else:
        twin = tools.create_asset(name + '_Solid', DEST, ue.MaterialInstanceConstant, ue.MaterialInstanceConstantFactoryNew())
        ue.MaterialEditingLibrary.set_material_instance_parent(twin, source)
    settings = twin.get_editor_property('base_property_overrides')
    settings.set_editor_property('override_blend_mode', True)
    settings.set_editor_property('blend_mode', ue.BlendMode.BLEND_OPAQUE)
    twin.set_editor_property('base_property_overrides', settings)
    ue.MaterialEditingLibrary.update_material_instance(twin)
    if not assets.save_loaded_asset(twin):
        raise RuntimeError(f'Could not save {path}')
    ue.log(f'Solid paint ready: {path}')

import_memory.after_tool()
