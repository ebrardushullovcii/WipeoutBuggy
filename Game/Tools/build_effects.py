"""The picture strips: splashes, sand, fire, smoke, lightning. Part of build_content.py, which runs this file with its own helpers and those of build_round.py.

Makes /Game/Art/Effects: one material for all strips, and for each one its picture and a material instance MI_<Name>. FxStrips.cpp finds them by that name.
The numbers come from data/strips.csv, the same file the game reads. The pictures come from bake_effects.py."""
import csv

FX = '/Game/Art/Effects'


def strip_picture(name, path):
    full = f'{FX}/{name}'; recipe = ['strip 1']
    if changed(full, path, recipe):
        import_files([path], FX)
        t = EAL.load_asset(full)
        if not t: raise RuntimeError('no texture from ' + path)
        # Numbers, not colors. Always sharp: Unreal can't tell how close instanced quads are, and would keep them blurry.
        for k, v in dict(srgb=False, compression_settings=TEX.TC_BC7, address_x=ue.TextureAddress.TA_CLAMP, address_y=ue.TextureAddress.TA_CLAMP, never_stream=True).items(): t.set_editor_property(k, v)
        done(full, path, recipe)
    return EAL.load_asset(full)


def strip_material(first):
    """Reads which picture to show, and all of its colors, from the instance: main color (3), glow, how solid, picture, bright color (3), shade (3)."""
    m = fresh('M_Strip', FX, ue.Material, ue.MaterialFactoryNew()); g = Graph(m)
    for k, v in dict(used_with_instanced_static_meshes=True, two_sided=True, shading_model=ue.MaterialShadingModel.MSM_UNLIT, blend_mode=ue.BlendMode.BLEND_ALPHA_COMPOSITE).items(): m.set_editor_property(k, v)
    hlsl = lambda f: open(os.path.join(ART, 'effects', f), encoding='utf8').read()
    one, three = lambda i: g.node('PerInstanceCustomData', data_index=i), lambda i: g.node('PerInstanceCustomData3Vector', data_index=i)
    # Where on the quad, from its own shape: X runs to the right through the picture and Y down. So it doesn't matter how the engine's plane is unwrapped.
    pos = g.node('TransformPosition', transform_source_type=ue.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_WORLD, transform_type=ue.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_INSTANCE)
    g.link(g.node('WorldPosition', world_position_shader_offset=ue.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS), pos)
    spot = g.node('VertexInterpolator'); g.link(custom(g, 'return P.xy / 100 + 0.5;', [('P', pos)], 2, 'Spot'), spot)
    uv = custom(g, hlsl('strip_uv.hlsl'), [('Uv', spot), ('Frame', one(5)), ('Grid', g.mask(g.vector('Grid', (8, 4, 0, 0)), 'rg'))], 2, 'StripUv')
    tex = g.node('TextureSampleParameter2D', parameter_name='Strip', texture=first, sampler_type=ue.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR); g.link(uv, tex, 'UVs')
    c = custom(g, hlsl('strip.hlsl'), [('T', (tex, 'RGBA')), ('Main', three(0)), ('Glow', one(3)), ('Solid', one(4)), ('PixelZ', g.node('PixelDepth')), ('Shade', three(9)), ('Bright', three(6)), ('Clear', g.scalar('Clear', 0))], 4, 'Strip')
    g.out(g.mask(c, 'rgb'), 'EMISSIVE_COLOR'); g.out(g.mask(c, 'a'), 'OPACITY')
    MEL.recompile_material(m); return m


def make_effects():
    with open(os.path.join(ROOT, '..', 'data', 'strips.csv'), encoding='utf8', newline='') as f: rows = list(csv.DictReader(f))
    src = os.path.join(CACHE, 'effects'); path = lambda r: os.path.join(src, r['Name'] + '.tga')
    missing = [r['Name'] for r in rows if not os.path.exists(path(r))]
    if missing: raise RuntimeError('no picture for ' + ', '.join(missing) + '. Run Import-Art.ps1 -Only effects')
    pictures = {r['Name']: strip_picture(r['Name'], path(r)) for r in rows}
    parent = strip_material(pictures[rows[0]['Name']])
    for r in rows:
        mi = fresh('MI_' + r['Name'], FX, ue.MaterialInstanceConstant, ue.MaterialInstanceConstantFactoryNew())
        MEL.set_material_instance_parent(mi, parent)
        MEL.set_material_instance_texture_parameter_value(mi, 'Strip', pictures[r['Name']])
        MEL.set_material_instance_vector_parameter_value(mi, 'Grid', ue.LinearColor(float(r['Columns']), float(r['Rows']), 0, 0)); MEL.update_material_instance(mi)
    shutil.rmtree(src)  # 170 MB nobody needs again
    say('effects', len(rows), 'strips')


EFFECT_STAGES = (('effects', make_effects),)
