"""The models of the storm tide and The Drop, baked by bake_shows.py. Run by Import-Shows.ps1 inside the Unreal editor.

It borrows the helpers of build_content.py without running any of its stages, so nothing else gets rebuilt. The shows' sounds come with the stage "sounds" of build_content.py, like all others.
"""
import os
import unreal as ue

os.environ['WB_STAGES'] = 'none'
HERE = os.path.join(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir()), 'Tools')
exec(compile(open(os.path.join(HERE, 'build_content.py'), encoding='utf8').read(), 'build_content.py', 'exec'))


def show_material(bones):
    """One look for every piece. It's painted in its points, and four numbers come with each: the frame, the frame before, how solid it is, and how much it flashes. The paint's fourth number makes parts of it dissolve."""
    m = fresh('M_Show', MATS, ue.Material, ue.MaterialFactoryNew()); g = Graph(m)
    for k, v in dict(used_with_instanced_static_meshes=True, tangent_space_normal=False, two_sided=True, blend_mode=ue.BlendMode.BLEND_MASKED).items(): m.set_editor_property(k, v)
    per = lambda i: g.node('PerInstanceCustomData', data_index=i); uv = lambda i: g.node('TextureCoordinate', coordinate_index=i)
    # The points move with their bones, as in finale_materials(). The bones wait in the third to fifth layer of UVs.
    tex = g.node('TextureObject', texture=bones, sampler_type=ue.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
    pos = g.node('TransformPosition', transform_source_type=ue.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_WORLD, transform_type=ue.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_INSTANCE)
    g.link(g.node('WorldPosition', world_position_shader_offset=ue.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS), pos)
    nor = g.node('Transform', transform_source_type=ue.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_WORLD, transform_type=ue.MaterialVectorCoordTransform.TRANSFORM_INSTANCE)
    g.link(g.node('VertexNormalWS'), nor)
    now = g.node('PreviousFrameSwitch'); g.link(per(0), now, 'Current Frame'); g.link(per(1), now, 'Previous Frame')
    move = custom(g, BONES, [('Bones', tex), ('FrameA', now), ('FrameB', now), ('Blend', g.num(1)), ('AB', uv(2)), ('W', uv(3)), ('C', uv(4)), ('Pos', pos), ('Normal', nor)], 3, 'Bones', [('Turned', 3)])
    back = lambda src: (lambda t: (g.link(src, t), t)[1])(g.node('Transform', transform_source_type=ue.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_INSTANCE, transform_type=ue.MaterialVectorCoordTransform.TRANSFORM_WORLD))
    g.out(back((move, 'return')), 'WORLD_POSITION_OFFSET')
    through = g.node('VertexInterpolator'); g.link(back((move, 'Turned')), through); g.out(g.op('Normalize', through), 'NORMAL')
    col = g.lerp(dye(g), g.node('Constant3Vector', constant=ue.LinearColor(1, 1, 1)), g.mul(per(3), g.num(.7)))
    g.out(col, 'BASE_COLOR'); g.out(g.scalar('Rough', .5), 'ROUGHNESS'); g.out(g.num(.35), 'SPECULAR')
    g.out(g.mul(col, g.add(g.scalar('Glow', .06), g.mul(per(3), g.num(1.2)))), 'EMISSIVE_COLOR')
    g.out(near_fade(g, 40, 60, g.mul(per(2), (g.node('VertexColor'), 'A'))), 'OPACITY_MASK')
    MEL.recompile_material(m); return m


def make_shows():
    # The models live beside the weapons' pieces, because that folder is already on the list of what gets packaged.
    src = os.path.join(CACHE, 'shows', 'baked'); dest = '/Game/Art/Props'; mats = {}
    parent = show_material(texture(os.path.join(src, 'shows.exr'), dest, 'data'))
    glow = dict(Storm_water=.12, Storm_foam=.12, Redwater_drop=.12, Redwater_foam=.12)  # as much as the finale's water, so waves stay readable in the shade
    for name, rough in json.load(open(os.path.join(src, 'materials.json'))).items():
        mi = fresh('MI_S_' + clean(name), dest, ue.MaterialInstanceConstant, ue.MaterialInstanceConstantFactoryNew()); MEL.set_material_instance_parent(mi, parent)
        for k, v in dict(Rough=rough, Glow=glow.get(name, .06)).items(): MEL.set_material_instance_scalar_parameter_value(mi, k, float(v))
        MEL.update_material_instance(mi); mats[clean(name)] = mi
    files = sorted(glob.glob(os.path.join(src, 'pieces', '*.glb'))); solid = [f for f in files if '_Col_' in f]
    new = plain_meshes([f for f in files if f not in solid], dest, mats, True) + plain_meshes(solid, dest, mats)
    for f in solid:
        mesh = EAL.load_asset(f'{dest}/{clean_file(f)}')
        mesh.get_editor_property('body_setup').set_editor_property('collision_trace_flag', ue.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE); EAL.save_loaded_asset(mesh, False)
    os.makedirs(DATA, exist_ok=True)
    for f in ('storm.json', 'drop.json'): shutil.copy(os.path.join(src, f), DATA)
    say('shows', len(files), 'meshes,', new, 'new,', len(mats), 'materials')


try:
    make_shows()
    EAL.save_directory('/Game/Art', only_if_is_dirty=True, recursive=True)
    say('OK', 'shows')
except Exception:
    ue.log_error('WB: FAILED shows\n' + traceback.format_exc())
