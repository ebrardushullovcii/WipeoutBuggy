"""The merged towers, baked by bake_merged.py. Import-Merged.ps1 runs this file by itself inside the Unreal editor.

It borrows the helpers of build_content.py and build_round.py by running them without any of their stages, so nothing in those files has to change.
Materials work like those of the weapons in build_weapons.py, with two more numbers per piece: the frame it comes from, and how far it has got from there to the new one.
That way a tower slides from its idle into the attack instead of jumping.
"""
import os
os.environ['WB_STAGES'] = 'nothing'  # only the helpers
import unreal as ue
_tools = os.path.join(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir()), 'Tools')
exec(compile(open(os.path.join(_tools, 'build_content.py'), encoding='utf8').read(), 'build_content.py', 'exec'))

MERGED = '/Game/Art/Merged'


def full_texture(path, dest):
    """The picture of the movements, in full numbers. Half ones are only good to 2 cm at the top of a tower."""
    name = clean_file(path); full = f'{dest}/{name}'
    if changed(full, path, 'bones 1'):
        import_files([path], dest); t = EAL.load_asset(full)
        if not t: raise RuntimeError('no texture from ' + path)
        for k, v in dict(srgb=False, compression_settings=TEX.TC_HDR_F32, never_stream=True, filter=ue.TextureFilter.TF_NEAREST, mip_gen_settings=ue.TextureMipGenSettings.TMGS_NO_MIPMAPS).items(): t.set_editor_property(k, v)
        done(full, path, 'bones 1')
    return EAL.load_asset(full)


def merged_materials(bones):
    """Solid and see-through. Six numbers per piece: the frame, the frame before, the frame it comes from, how far it is from there to the new one, how much it flashes, and how solid it is."""
    white, out = EAL.load_asset('/Engine/EngineResources/WhiteSquareTexture'), {}
    for kind in ('M_Merged', 'M_MergedFar', 'M_MergedGlass'):
        m = fresh(kind, MATS, ue.Material, ue.MaterialFactoryNew()); g = Graph(m)
        m.set_editor_property('used_with_instanced_static_meshes', True); m.set_editor_property('tangent_space_normal', False); m.set_editor_property('two_sided', True)
        per = lambda i: g.node('PerInstanceCustomData', data_index=i)
        tex = g.node('TextureObject', texture=bones, sampler_type=ue.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
        pos = g.node('TransformPosition', transform_source_type=ue.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_WORLD, transform_type=ue.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_INSTANCE)
        g.link(g.node('WorldPosition', world_position_shader_offset=ue.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS), pos)
        nor = g.node('Transform', transform_source_type=ue.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_WORLD, transform_type=ue.MaterialVectorCoordTransform.TRANSFORM_INSTANCE)
        g.link(g.node('VertexNormalWS'), nor)
        now = g.node('PreviousFrameSwitch'); g.link(per(0), now, 'Current Frame'); g.link(per(1), now, 'Previous Frame')
        move = custom(g, BONES, [('Bones', tex), ('FrameA', per(2)), ('FrameB', now), ('Blend', per(3)), ('AB', g.node('TextureCoordinate', coordinate_index=1)), ('W', g.node('TextureCoordinate', coordinate_index=2)),
                                 ('C', g.node('TextureCoordinate', coordinate_index=3)), ('Pos', pos), ('Normal', nor)], 3, 'Bones', [('Turned', 3)])
        back = lambda src: (lambda t: (g.link(src, t), t)[1])(g.node('Transform', transform_source_type=ue.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_INSTANCE, transform_type=ue.MaterialVectorCoordTransform.TRANSFORM_WORLD))
        g.out(back((move, 'return')), 'WORLD_POSITION_OFFSET')
        through = g.node('VertexInterpolator'); g.link(back((move, 'Turned')), through); g.out(g.op('Normalize', through), 'NORMAL')

        base = g.node('TextureSampleParameter2D', parameter_name='Base', texture=white)
        orm = g.node('TextureSampleParameter2D', parameter_name='ORM', texture=plain_white(), sampler_type=ue.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
        flash, fade = per(4), per(5)
        col = g.lerp(g.mul((base, 'RGB'), g.vector('Tint', (1, 1, 1, 1))), g.node('Constant3Vector', constant=ue.LinearColor(1, 1, 1)), g.mul(flash, g.num(.7)))
        g.out(col, 'BASE_COLOR')
        g.out(g.mul((orm, 'G'), g.scalar('Rough', .5)), 'ROUGHNESS'); g.out(g.mul((orm, 'B'), g.scalar('Metal', 0)), 'METALLIC'); g.out(g.num(.4), 'SPECULAR')
        g.out(g.mul(col, g.add(g.scalar('Glow', 0), g.mul(flash, g.num(1.2)))), 'EMISSIVE_COLOR')
        if kind == 'M_MergedGlass':
            m.set_editor_property('blend_mode', ue.BlendMode.BLEND_TRANSLUCENT); m.set_editor_property('translucency_lighting_mode', ue.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
            g.out(g.mul(g.mul(g.lerp(g.num(1), (base, 'A'), g.scalar('AlphaPainted', 0)), g.scalar('Alpha', .3)), fade), 'OPACITY')
        elif kind == 'M_Merged':
            m.set_editor_property('blend_mode', ue.BlendMode.BLEND_MASKED)
            g.out(near_fade(g, 170, 230, fade), 'OPACITY_MASK', 'Result')  # the camera follows the car through the towers
        MEL.recompile_material(m); out[kind] = m
    return out


def make_merged():
    src = os.path.join(CACHE, 'merged', 'baked'); parts = '/Game/Art/Parts/merged'
    kinds = merged_materials(full_texture(os.path.join(src, 'merged_bones.exr'), MERGED)); mats, far_mats = {}, {}
    for name, s in json.load(open(os.path.join(src, 'materials.json'))).items():
        file = lambda k: next(p for p in (os.path.join(src, 'pictures', s[k] + e) for e in ('.png', '.jpg')) if os.path.exists(p))
        # Some lamps have no colour of their own, only a glow.
        base, tint = 'base' if s.get('base') else 'glow_map' if s.get('glow_map') else None, s['color'][:3]
        if s['glow'] and max(tint) < .3: top = max(s['glow_color']) or 1; tint = [c / top for c in s['glow_color']]
        base_tex = texture(file(base), parts, max_size=2048) if base else None
        orm_tex = texture(file('orm'), parts, 'orm', max_size=1024) if s.get('orm') else None
        values = dict(Rough=s['rough'], Metal=s['metal'] if s.get('orm') else min(s['metal'], .2), Glow=min(s['glow'], 5), Alpha=min(s['color'][3], .6 if s['glow'] else .34), AlphaPainted=0)
        def make_mi(prefix, parent):
            mi = fresh(prefix + clean(name), MERGED, ue.MaterialInstanceConstant, ue.MaterialInstanceConstantFactoryNew())
            MEL.set_material_instance_parent(mi, parent)
            if base_tex: MEL.set_material_instance_texture_parameter_value(mi, 'Base', base_tex)
            if orm_tex: MEL.set_material_instance_texture_parameter_value(mi, 'ORM', orm_tex)
            for k, v in values.items(): MEL.set_material_instance_scalar_parameter_value(mi, k, float(v))
            MEL.set_material_instance_vector_parameter_value(mi, 'Tint', ue.LinearColor(*tint, 1)); MEL.update_material_instance(mi)
            return mi
        mi = make_mi('MI_G_', kinds['M_MergedGlass' if s.get('see') else 'M_Merged'])
        mats[clean(name)] = mi
        far_mats[clean(name)] = mi if s.get('see') else make_mi('MI_GF_', kinds['M_MergedFar'])
    models = json.load(open(os.path.join(src, 'merged.json')))['models']; files = sorted(glob.glob(os.path.join(src, 'pieces', '*.glb'))); n = len(files)
    far_names = {p['mesh'].split('.')[-1] + '.glb' for m in models.values() for p in m['pieces'] if p.get('lod', 0) > 0}
    near_files = [p for p in files if os.path.basename(p) not in far_names]
    far_files = [p for p in files if os.path.basename(p) in far_names]
    new = plain_meshes(near_files, MERGED, mats, True) + plain_meshes(far_files, MERGED, far_mats, True)
    # What the car bumps into: one invisible shape per tower, made of a few simple blocks.
    for name, m in models.items():
        if not m['solid']: continue
        mesh = plain_mesh(os.path.join(src, 'solid', name + '_Solid.glb'), MERGED, dict(Solid=next(iter(mats.values()))))
        ue.ArtInstances.set_hulls(mesh, [ue.Vector(*v) for h in m['solid'] for v in h], [len(h) for h in m['solid']]); EAL.save_loaded_asset(mesh)
    os.makedirs(DATA, exist_ok=True); shutil.copy(os.path.join(src, 'merged.json'), DATA)
    say('merged', n, 'pieces,', new, 'new,', len(mats), 'materials,', len(models), 'models')


try:
    make_merged(); EAL.save_directory('/Game/Art', only_if_is_dirty=True, recursive=True); say('OK', 'merged')
except Exception:
    ue.log_error('WB: FAILED merged\n' + traceback.format_exc())
