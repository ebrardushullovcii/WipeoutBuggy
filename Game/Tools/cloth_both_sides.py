"""Gives the cloth of a map that is already imported both sides, without importing its pieces again. Which pieces are cloth is CLOTH in build_content.py.

Run it in the editor like build_content.py, with WB_MAP for another map than the Coast:
    UnrealEditor-Cmd WipeoutBuggy.uproject -ExecutePythonScript=Game/Tools/cloth_both_sides.py
The log says "WB: OK cloth" and names every piece it changed. A piece that has both sides already is left alone and not saved again."""
import os
os.environ['WB_STAGES'] = 'none'
exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'build_content.py'), encoding='utf8').read(), 'build_content.py', 'exec'))
try:
    changed = []
    for path in sorted(EAL.list_assets(MESH, recursive=False)) if EAL.does_directory_exist(MESH) else []:
        name = path.split('/')[-1].split('.')[0]
        if not re.search(CLOTH, name, re.I): continue
        mesh = EAL.load_asset(path)
        if not isinstance(mesh, ue.StaticMesh): continue
        for i, slot in enumerate(mesh.get_editor_property('static_materials')):
            mi = slot.get_editor_property('material_interface')
            if not isinstance(mi, ue.MaterialInstanceConstant) or mi.get_name().endswith('_Both'): continue
            over = mi.get_editor_property('base_property_overrides')
            if over.get_editor_property('override_two_sided') and over.get_editor_property('two_sided'): continue
            both = EAL.load_asset(f'{MATS}/{mi.get_name()}_Both') or both_sides(mi)
            mesh.set_material(i, both); changed.append(f'{name}: {mi.get_name()} -> {both.get_name()}')
        if changed and changed[-1].startswith(name + ':'): EAL.save_loaded_asset(mesh, only_if_is_dirty=False)
    EAL.save_directory(MATS, only_if_is_dirty=True, recursive=False)
    for line in changed: ue.log_warning('WB: CLOTH ' + line)
    say('OK', 'cloth', len(changed), 'paints changed on', MAP)
except Exception:
    ue.log_error('WB: FAILED cloth\n' + traceback.format_exc())
