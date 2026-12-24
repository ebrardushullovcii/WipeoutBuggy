"""The models and sounds of the dam's finale, baked by bake_finale.py. Run by Import-Finale.ps1 inside the Unreal editor.

It borrows the helpers of build_content.py without running any of its stages, so nothing else gets rebuilt.
"""
import os
import unreal as ue

os.environ['WB_STAGES'] = 'none'
HERE = os.path.join(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir()), 'Tools')
exec(compile(open(os.path.join(HERE, 'build_content.py'), encoding='utf8').read(), 'build_content.py', 'exec'))

# The bursting dam brings its own running water, written for a Custom node.
WATER = open(os.path.join(ART, 'map-dam', 'pieces', 'dam-burst', 'source', 'water.hlsl'), encoding='utf8').read()


def bend(g, bones):
    """Moves the points with the bones, like the weapons' pieces. The bones wait in the third to fifth layer of UVs here."""
    per = lambda i: g.node('PerInstanceCustomData', data_index=i); uv = lambda i: g.node('TextureCoordinate', coordinate_index=i)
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
    return per


def blank(name, sides=True, masked=True):
    m = fresh(name, MATS, ue.Material, ue.MaterialFactoryNew())
    for k, v in dict(used_with_instanced_static_meshes=True, tangent_space_normal=False, two_sided=sides, blend_mode=ue.BlendMode.BLEND_MASKED if masked else ue.BlendMode.BLEND_OPAQUE).items(): m.set_editor_property(k, v)
    return m, Graph(m)


def finale_materials(bones, flow):
    """Four looks. The first three are for pieces, with four numbers each: the frame, the frame before, how solid it is, and how much it flashes."""
    white, out = EAL.load_asset('/Engine/EngineResources/WhiteSquareTexture'), {}
    # Painted or with a picture, whatever the piece has
    m, g = blank('M_Finale'); per = bend(g, bones)
    pan = g.node('Panner', speed_x=0.0, speed_y=1.0); speed = g.scalar('Run', 0); g.link(g.mul(g.node('Time'), speed), pan, 'Time')
    base = g.node('TextureSampleParameter2D', parameter_name='Base', texture=white); g.link(pan, base, 'UVs')
    orm = g.node('TextureSampleParameter2D', parameter_name='ORM', texture=plain_white(), sampler_type=ue.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
    col = g.lerp(g.mul((base, 'RGB'), g.vector('Tint', (1, 1, 1, 1))), dye(g), g.scalar('Painted', 0))
    col = g.lerp(col, g.node('Constant3Vector', constant=ue.LinearColor(1, 1, 1)), g.mul(per(3), g.num(.7)))
    g.out(col, 'BASE_COLOR'); g.out(g.mul((orm, 'G'), g.scalar('Rough', .5)), 'ROUGHNESS'); g.out(g.mul((orm, 'B'), g.scalar('Metal', 0)), 'METALLIC'); g.out(g.num(.35), 'SPECULAR')
    g.out(g.mul(col, g.add(g.scalar('Glow', .06), g.mul(per(3), g.num(1.2)))), 'EMISSIVE_COLOR')
    g.out(near_fade(g, 40, 60, per(2)), 'OPACITY_MASK', 'Result')
    MEL.recompile_material(m); out['M_Finale'] = m
    # The running water of the bursting dam: one picture slides over it, see art/map-dam/pieces/dam-burst
    for name, tiles, torn, rough, glow in (('M_BurstWater', 2, 0, .17, .08), ('M_BurstJet', 3, 1, .20, .10)):
        m, g = blank(name, masked=bool(torn)); bend(g, bones)
        look = custom(g, WATER, [('Flow', g.node('TextureCoordinate', coordinate_index=0)), ('Foam', g.node('TextureCoordinate', coordinate_index=1)), ('Dye', g.mask(g.node('VertexColor'), 'rgb')),
                                 ('Map', g.node('TextureObject', texture=flow, sampler_type=ue.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)), ('Now', g.node('Time')), ('Tiles', g.num(tiles)), ('Torn', g.num(torn))], 3, 'Water', [('Mask', 1)])
        g.out((look, 'return'), 'BASE_COLOR'); g.out(g.num(rough), 'ROUGHNESS'); g.out(g.num(.28), 'SPECULAR'); g.out(g.mul((look, 'return'), g.num(glow)), 'EMISSIVE_COLOR')
        if torn: g.out((look, 'Mask'), 'OPACITY_MASK')
        MEL.recompile_material(m); out[name] = m
    # The king's great wave. FinaleWave.cpp sets the numbers: metres for Height, Lean and Shake.
    m, g = blank('M_GreatWave', masked=False)
    back, up, along = (g.mask(g.node('TextureCoordinate', coordinate_index=i), 'r') for i in (1, 2, 0))
    move = custom(g, '''float s = sin(Along * 47 + Now * 2.3) + 0.6 * sin(Along * 113 - Now * 3.7), h = Height * (1 + 0.02 * sin(Now * 0.698));
float y = Back * h - Lean * Up * Up * h, z = Up * h + Shake * s * saturate(Up);
return float3(0, -y, z) * 100;''', [('Back', back), ('Up', up), ('Along', along), ('Height', g.scalar('Height', 14)), ('Lean', g.scalar('Lean', 0)), ('Shake', g.scalar('Shake', 0)), ('Now', g.node('Time'))], 3, 'Wave')
    g.out(move, 'WORLD_POSITION_OFFSET')  # an only output has no name
    col = g.lerp(dye(g), g.mul(dye(g), g.node('Constant3Vector', constant=ue.LinearColor(.75, 1.35, .8))), g.scalar('Green', 0))
    g.out(col, 'BASE_COLOR'); g.out(g.num(.35), 'ROUGHNESS'); g.out(g.num(.35), 'SPECULAR'); g.out(g.mul(col, g.scalar('Glow', .06)), 'EMISSIVE_COLOR'); g.out(g.node('VertexNormalWS'), 'NORMAL')
    MEL.recompile_material(m); out['M_GreatWave'] = m
    return out


def make_finale():
    # The models live beside the weapons' pieces, because that folder is already on the list of what gets packaged.
    src = os.path.join(CACHE, 'finale', 'baked'); dest = '/Game/Art/Props'; parts = '/Game/Art/Parts/finale'; mats = {}
    flow = texture(os.path.join(ART, 'map-dam', 'pieces', 'dam-burst', 'source', 'maps', 'burst-flow.png'), parts, 'orm')
    kinds = finale_materials(texture(os.path.join(src, 'finale.exr'), dest, 'data'), flow)
    for name, s in json.load(open(os.path.join(src, 'materials.json'))).items():
        if name in ('Burst_water', 'Burst_jet'): mats[name] = kinds['M_BurstWater' if name == 'Burst_water' else 'M_BurstJet']; continue
        mi = fresh('MI_F_' + clean(name), dest, ue.MaterialInstanceConstant, ue.MaterialInstanceConstantFactoryNew()); MEL.set_material_instance_parent(mi, kinds['M_Finale'])
        file = lambda k: next(p for p in (os.path.join(src, 'pictures', s[k] + e) for e in ('.png', '.jpg')) if os.path.exists(p))
        if s.get('base'): MEL.set_material_instance_texture_parameter_value(mi, 'Base', texture(file('base'), parts))
        if s.get('orm'): MEL.set_material_instance_texture_parameter_value(mi, 'ORM', texture(file('orm'), parts, 'orm'))
        water = name == 'King_water'
        for k, v in dict(Painted=1 if s['painted'] else 0, Rough=s['rough'], Metal=s['metal'] if s.get('orm') else 0, Glow=min(max(s['glow'], .16 if water else .06), 3), Run=.35 if water else 0).items(): MEL.set_material_instance_scalar_parameter_value(mi, k, float(v))
        MEL.set_material_instance_vector_parameter_value(mi, 'Tint', ue.LinearColor(*s['color'][:3], 1)); MEL.update_material_instance(mi); mats[clean(name)] = mi
    files = sorted(glob.glob(os.path.join(src, 'pieces', '*.glb')))
    plain_meshes([f for f in files if 'GreatWave' in f], dest, dict(Great_Wave=kinds['M_GreatWave']), True); plain_meshes([f for f in files if 'GreatWave' not in f], dest, mats, True)
    if EAL.load_asset(dest + '/Fin_GreatWave').get_num_triangles(0) < 1000: raise RuntimeError('the great wave lost its triangles, because it is flat. Bake it again with bake_finale.py')
    os.makedirs(DATA, exist_ok=True); shutil.copy(os.path.join(src, 'finale.json'), DATA)
    say('finale', len(files), 'meshes,', len(mats), 'materials')


def make_cards():
    """The postcards' parts get a name of their own, because all pictures of the screens share one folder."""
    into = os.path.join(CACHE, 'finale', 'cards'); os.makedirs(into, exist_ok=True); n = 0
    for f in sorted(glob.glob(os.path.join(ART, 'map-dam', 'postcards', 'parts', '*.*'))):
        if clean_file(f) in ('king', 'king-photo', 'ring') or clean_file(f).startswith('lift-'): continue
        to = os.path.join(into, 'card-' + os.path.basename(f).replace('card-', '')); shutil.copy2(f, to); texture(to, '/Game/Art/Screens', 'ui'); n += 1
    say('cards', n)


def make_finale_sounds():
    """Every sound that the finale's code names, in all its versions. The rest of the table belongs to build_round.py."""
    dest = '/Game/Art/Sound'; src = os.path.join(ART, 'sound'); code = os.path.join(ROOT, 'Source', 'WipeoutBuggy'); used = set()
    for f in glob.glob(os.path.join(code, 'Finale*.cpp')) + [os.path.join(code, 'DamFinale.cpp')]: used |= set(re.findall(r'"([a-z]+(?:_[a-z0-9]+)+)(?:#[^"]*)?"', open(f, encoding='utf8').read()))
    files = [f for f in glob.glob(src + '/effects/*.wav') + glob.glob(src + '/music/*.wav') if clean_file(f) in used or re.sub(r'_\d\d$', '', clean_file(f)) in used]
    todo = [f for f in files if changed(f'{dest}/{clean_file(f)}', f, 'sound 1')]; import_files(todo, dest)
    loops = {l.split(',')[0] for l in open(os.path.join(src, 'sounds.csv'), encoding='utf8').read().splitlines() if l.split(',')[3:4] == ['True']}
    for f in todo:
        if clean_file(f) in loops: EAL.load_asset(f'{dest}/{clean_file(f)}').set_editor_property('looping', True)
        done(f'{dest}/{clean_file(f)}', f, 'sound 1')
    os.makedirs(DATA, exist_ok=True); shutil.copy(os.path.join(src, 'sounds.csv'), DATA)
    say('finale sounds', len(files), 'files,', len(todo), 'new')


try:
    make_finale(); make_cards(); make_finale_sounds()
    EAL.save_directory('/Game/Art', only_if_is_dirty=True, recursive=True)
    say('OK', 'finale')
except Exception:
    ue.log_error('WB: FAILED finale\n' + traceback.format_exc())
