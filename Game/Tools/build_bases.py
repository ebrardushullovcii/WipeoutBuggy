"""What towers stand on where it's steep, from export_bases.py. Run by Import-Bases.ps1 inside the Unreal editor.

It borrows the helpers of build_content.py without running any of its stages, so nothing else gets rebuilt.
"""
import os
import unreal as ue

os.environ['WB_STAGES'] = 'none'
HERE = os.path.join(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir()), 'Tools')
exec(compile(open(os.path.join(HERE, 'build_content.py'), encoding='utf8').read(), 'build_content.py', 'exec'))

# The same paint as on each map: size of the pattern, how rough it is, how deep its bumps are, and what it sounds and feels like. From art/tower-bases/build.py.
PAINT = {
    'Salted cedar': (1.5, .61, .024, 'Wood'), 'Marine enamel': (.98, .38, .014, 'Wood'),
    'Redwater stone': (.43, .82, .05, 'Dirt'), 'Redwater cedar': (1.5, .66, .024, 'Wood'), 'Redwater enamel': (.98, .42, .014, 'Wood'), 'Redwater brass': (.7, .27, .01, 'Wood'),
    'Concrete • wet': (.35, .62, .03, 'Dirt'), 'Dam enamel': (.8, .36, .014, 'Wood'), 'Rusty steel': (1.3, .58, .03, 'Wood'),
}


def make_bases():
    # Beside the towers, because that folder is already on the list of what gets packaged.
    src, dest, mats = os.path.join(CACHE, 'bases'), '/Game/Art/Towers/Bases', {}
    for name, (freq, rough, bump, feel) in PAINT.items():
        mi = fresh('MI_Base_' + clean(name), MATS, ue.MaterialInstanceConstant, ue.MaterialInstanceConstantFactoryNew())
        MEL.set_material_instance_parent(mi, EAL.load_asset(f'{MATS}/M_Painted'))
        for k, v in dict(Freq=freq, Mottle=1, Rough=rough, Glow=0, Bump=min(bump * 14, .8), WetHeight=85).items(): MEL.set_material_instance_scalar_parameter_value(mi, k, v)
        mi.set_editor_property('phys_material', EAL.load_asset(f'{MATS}/PM_{feel}'))
        MEL.update_material_instance(mi); mats[clean(name)] = mi
    bases = json.load(open(os.path.join(src, 'bases.json'), encoding='utf8'))
    for b in bases:
        tower_mesh(src, dest, b, mats)
        mesh = EAL.load_asset(f'{dest}/{b["name"]}')
        size = mesh.get_bounding_box(); say(b['name'], SM.get_lod_count(mesh), 'versions, top at', round(size.max.z, 1), 'down to', round(size.min.z), 'cm')
        if SM.get_lod_count(mesh) != b['lods'] + 1 or abs(size.max.z) > 5: raise RuntimeError(b['name'] + ' came out wrong')
    say('bases', len(bases), 'models')


try:
    make_bases()
    EAL.save_directory('/Game/Art', only_if_is_dirty=True, recursive=True)
    say('OK', 'bases')
except Exception:
    ue.log_error('WB: FAILED bases\n' + traceback.format_exc())
