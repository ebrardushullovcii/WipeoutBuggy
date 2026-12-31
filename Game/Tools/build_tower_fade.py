"""The see-through paints for towers between the camera and the car, for TowerFade.cpp. Runs by itself inside the Unreal editor, after the towers and their joined meshes have been imported.

Each one is a copy of a tower's paint plus the pattern of dots that trees and houses have. The solid ones stay as they are, so a tower that hides nothing costs what it always did.
How much is seen stands in the part's own numbers: the first one, and the second one in joined meshes, whose first is their row. Writes nothing outside /Game/Art/TowerFade and takes about a minute.
"""
import os
os.environ['WB_STAGES'] = 'nothing'  # only the helpers
import unreal as ue
_tools = os.path.join(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir()), 'Tools')
exec(compile(open(os.path.join(_tools, 'build_content.py'), encoding='utf8').read(), 'build_content.py', 'exec'))

FADE = '/Game/Art/TowerFade'


def thin(kind, number):
    full = f'{FADE}/{kind}_Thin'
    if EAL.does_asset_exist(full + 'Both'): EAL.delete_asset(full + 'Both')
    if EAL.does_asset_exist(full): EAL.delete_asset(full)
    m = EAL.duplicate_asset(f'{MATS}/{kind}', full)
    if not m: raise RuntimeError(f'{kind} is not here. Import the towers first')
    g = Graph(m); g.y = 6000
    seen = g.node('PerInstanceCustomData', data_index=number, const_default_value=1.0)
    if m.get_editor_property('blend_mode') == ue.BlendMode.BLEND_TRANSLUCENT:
        was = MEL.get_material_property_input_node(m, ue.MaterialProperty.MP_OPACITY)
        g.out(g.mul(was, seen), 'OPACITY')
    else:
        m.set_editor_property('blend_mode', ue.BlendMode.BLEND_MASKED)
        g.out(near_fade(g, 170, 230, seen), 'OPACITY_MASK')  # as near as with the merged towers. The shadow stays whole
    MEL.recompile_material(m); EAL.save_loaded_asset(m)
    both = fresh(f'{kind}_ThinBoth', FADE, ue.MaterialInstanceConstant, ue.MaterialInstanceConstantFactoryNew())
    MEL.set_material_instance_parent(both, m)
    over = both.get_editor_property('base_property_overrides'); over.set_editor_property('override_two_sided', True); over.set_editor_property('two_sided', True)
    both.set_editor_property('base_property_overrides', over); MEL.update_material_instance(both); EAL.save_loaded_asset(both)
    say('see-through', kind)


try:
    thin('M_TowerSkin', 1)
    for kind in ('M_Atlas', 'M_AtlasGlass', 'M_AtlasWater', 'M_Painted'): thin(kind, 0)
    say('OK', 'tower fade')
except Exception:
    ue.log_error('WB: FAILED tower fade\n' + traceback.format_exc())
