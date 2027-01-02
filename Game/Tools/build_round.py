"""The art for a round: crowd, towers, tank, items, screens and sounds. Part of build_content.py, which runs this file with its own helpers.

Every stage remembers what it imported last time (ArtCache/round.json) and only does what changed. WB_ANEW=1 imports everything again, that's -Anew in the PowerShell scripts.
It also remembers what each imported file looked like, and imports again what is no longer the file it saved, see import_memory.py.
"""
import csv, glob, shutil, struct, sys
sys.path.insert(0, os.path.join(ROOT, 'Tools'))
import import_memory, lighten_models, picture_size, sound_names

ART = os.environ.get('WB_ART') or os.path.normpath(os.path.join(ROOT, '..', 'art'))
DATA = os.path.join(ROOT, 'Content', 'Data')
MEMO = os.path.join(CACHE, 'round.json')
TEX = ue.TextureCompressionSettings


ANEW = os.environ.get('WB_ANEW') == '1'
_memo = {}
_screen_sizes = {}
_seen, _fresh = {}, set()  # files looked at for the first time, and what this run imported itself. settle() writes both down


def memory():
    """The list of everything imported so far. Read once, because it has thousands of lines."""
    if not _memo and os.path.exists(MEMO): _memo.update(json.load(open(MEMO)))
    return _memo


def stamp(path, recipe): return hashlib.sha1(open(path, 'rb').read() + str(recipe).encode()).hexdigest()


def remember(stamps):
    """Writes them down in one go. First beside the list, so that a crash never leaves half of one. Another import may have written in the meantime, so it reads the list again."""
    _memo.clear(); memory().update(stamps)
    # What their files looked like before is no longer true. settle() writes the new look down once they are saved.
    for key in stamps: _memo.pop(import_memory.MARK + key, None); _seen.pop(import_memory.MARK + key, None); _fresh.add(key)
    with open(MEMO + '.new', 'w') as f: json.dump(_memo, f, indent=0)
    os.replace(MEMO + '.new', MEMO)


def same_file(key):
    """Whether the file in Content is still the one the import saw last. A file that was put there by hand is not, and gets imported again.
    A file without a note is taken as it is: that's every file the first time, and one the last run imported and never got to write down."""
    path = import_memory.file_of(os.path.join(ROOT, 'Content'), key); mark = import_memory.MARK + key
    if key in _fresh or not os.path.exists(path): return True  # made in this run, and maybe not saved yet
    old = _seen.get(mark) or memory().get(mark)
    if not old: _seen[mark] = import_memory.look(path); return True
    still, new = import_memory.same(old, path)
    if not still and os.stat(path).st_mtime_ns >= import_memory.START: still, new = True, import_memory.look(path)  # this run saved it itself, a moment ago
    if new: _seen[mark] = new
    if not still: say(key, "is not the file the import saved, so it is imported again")
    return still


def kept(key, mark):
    """True when the import made this with exactly this mark, and it's still there as it was saved. WB_ANEW=1 keeps nothing."""
    return not ANEW and memory().get(key) == mark and EAL.does_asset_exist(key) and same_file(key)


def settle(last=False):
    """Writes down what the imported files look like, once they are saved: those of this run, and those it saw for the first time. Runs after every stage and when the editor closes.
    last: nothing gets saved after this. What this run imported and never saved is forgotten again, so the next run imports it. Before, a stage that failed halfway left such files remembered as imported."""
    picture_size.save_sizes(os.path.join(DATA, 'screen-sizes.csv'), _screen_sizes)
    _screen_sizes.clear()
    new = import_memory.settle(MEMO, os.path.join(ROOT, 'Content'), _seen); _seen.clear(); _memo.clear()
    _fresh.difference_update(k[len(import_memory.MARK):] for k in new)
    if last and _fresh:
        memory()
        for key in _fresh: _memo.pop(key, None)
        with open(MEMO + '.new', 'w') as f: json.dump(_memo, f, indent=0)
        os.replace(MEMO + '.new', MEMO)
        say(len(_fresh), 'imported and never saved, so the next import does them again:', ' '.join(sorted(_fresh)[:8]) + (' ...' if len(_fresh) > 8 else '')); _fresh.clear()


_at_the_end = ue.register_python_shutdown_callback(lambda: settle(True))


def changed(key, path, recipe):
    """True when this file or its settings are new, or when the imported file is no longer the one the import saved. Call done() with the same words once it is imported."""
    return not kept(key, stamp(path, recipe))


def done(key, path, recipe): remember({key: stamp(path, recipe)})


def texture(path, dest, kind='color', max_size=0):
    name = clean_file(path); full = f'{dest}/{name}'
    recipe = ['texture 5' if kind == 'ui' else 'texture 4', kind] + ([max_size] if max_size else [])
    # Only Slate knows how to crop the padding. Materials and their UVs stay untouched.
    screen = dest == '/Game/Art/Screens' and kind in ('ui', 'photo')
    more = picture_size.missing(path) if screen else None
    if more: recipe.append('whole blocks 2')
    if changed(full, path, recipe):
        file = path
        if more:
            file = os.path.join(CACHE, 'whole_blocks', name + '.png'); os.makedirs(os.path.dirname(file), exist_ok=True); picture_size.add_dots(path, file)
        import_files([file], dest)
        t = EAL.load_asset(full)
        if not t: raise RuntimeError('no texture from ' + path)
        t.set_editor_property('srgb', kind in ('color', 'ui', 'photo', 'crowd', 'strip'))
        t.set_editor_property('compression_settings', {'color': TEX.TC_DEFAULT, 'crowd': TEX.TC_DEFAULT, 'orm': TEX.TC_DEFAULT, 'ui': TEX.TC_BC7, 'photo': TEX.TC_BC7, 'strip': TEX.TC_BC7, 'data': TEX.TC_HDR}[kind])
        if max_size: t.set_editor_property('max_texture_size', max_size)
        if kind in ('ui', 'photo'):
            t.set_editor_property('lod_group', ue.TextureGroup.TEXTUREGROUP_UI); t.set_editor_property('never_stream', True)
            t.set_editor_property('mip_gen_settings', ue.TextureMipGenSettings.TMGS_SIMPLE_AVERAGE)
        if kind == 'strip':  # many pictures in one, shown at about their own size. Smaller copies would only take a third more memory
            t.set_editor_property('lod_group', ue.TextureGroup.TEXTUREGROUP_UI); t.set_editor_property('never_stream', True)
            t.set_editor_property('mip_gen_settings', ue.TextureMipGenSettings.TMGS_NO_MIPMAPS)
        if kind == 'crowd': t.set_editor_property('never_stream', True)  # Unreal can't tell how close instanced surfers are, and would keep it blurry
        if kind == 'data':
            t.set_editor_property('never_stream', True); t.set_editor_property('filter', ue.TextureFilter.TF_NEAREST)
            t.set_editor_property('mip_gen_settings', ue.TextureMipGenSettings.TMGS_NO_MIPMAPS)
        done(full, path, recipe)
    if screen:
        if more:
            with open(path, 'rb') as source: _screen_sizes[name] = struct.unpack('>II', source.read(24)[16:24])
        else: _screen_sizes[name] = None
    return EAL.load_asset(full)


def clean_file(path): return os.path.splitext(os.path.basename(path))[0]


def mesh_recipe(path, mats, full_uvs, use_nanite=False):
    """What the import of a shape depends on, besides its file: the materials it wears itself. Those of all others are none of its business, or one new weapon would import every old one again."""
    used = sorted(mats)
    if len(mats) > 1:
        with open(path, 'rb') as f: n = struct.unpack('<I', f.read(20)[12:16])[0]; used = sorted({clean(m.get('name', '')) for m in json.loads(f.read(n)).get('materials', [])})
    return ['mesh 6', used, full_uvs] + (['nanite'] if use_nanite else [])


def without_nanite(files, dest):
    """Nothing that bends with a picture of movements can be Nanite, and building it anyway takes most of an import's time. The setting is only changed in memory."""
    pipe = EAL.load_asset('/Interchange/Pipelines/DefaultGLTFAssetsPipeline'); m = pipe.get_editor_property('mesh_pipeline') if pipe else None
    was = m and m.get_editor_property('build_nanite')
    if was: m.set_editor_property('build_nanite', False)
    try: import_files(files, dest)
    finally:
        if was: m.set_editor_property('build_nanite', True)


def let_go(paths):
    """Saves these and throws them out of memory. Hundreds of open models need more than a PC with 16 GB has."""
    packages = []
    for p in paths:
        a = EAL.load_asset(p)
        if not a: continue
        if not EAL.save_loaded_asset(a, False): raise RuntimeError('cannot save ' + p)
        packages.append(a.get_outermost())
    a = None
    if packages: ue.EditorLoadingAndSavingUtils.unload_packages(packages)
    packages.clear(); ue.SystemLibrary.collect_garbage()


def import_shape(path, dest, mats, full_uvs=False, use_nanite=False):
    """Imports one shape if it's new. Returns its place and its stamp for remember(), or None if it was there already."""
    name = clean_file(path); full = f'{dest}/{name}'; recipe = mesh_recipe(path, mats, full_uvs, use_nanite)
    if dest == '/Game/Art/Props' and name in lighten_models.ROOF_BABIES: recipe.append(lighten_models.BABY_OFF)
    if changed(full, path, recipe):
        tmp = f'/Game/Art/Parts/round/{dest.split("/")[-1]}/{name}'
        without_nanite([path], tmp)
        mesh = next(EAL.load_asset(p) for p in EAL.list_assets(tmp) if EAL.find_asset_data(p).asset_class_path.asset_name == 'StaticMesh')
        if EAL.does_asset_exist(full): EAL.delete_asset(full)
        if not EAL.rename_asset(mesh.get_path_name(), full): raise RuntimeError('cannot move ' + name)
        mesh = EAL.load_asset(full)
        SM.remove_collisions(mesh)
        b = SM.get_lod_build_settings(mesh, 0)
        b.set_editor_property('generate_lightmap_u_vs', False); b.set_editor_property('recompute_normals', False)
        if full_uvs: b.set_editor_property('use_full_precision_u_vs', True)
        SM.set_lod_build_settings(mesh, 0, b)
        assigned = []
        for i, s in enumerate(mesh.get_editor_property('static_materials')):
            label = clean(str(s.get_editor_property('imported_material_slot_name')) or str(s.get_editor_property('material_slot_name')))
            m = mats.get(label) or (next(iter(mats.values())) if len(mats) == 1 or '_Col_' in name else None)  # nobody sees what only stops the car, so any paint will do
            if not m: raise RuntimeError(f'{name}: no material called {label}, have {sorted(mats)}')
            mesh.set_material(i, m); assigned.append(m)
        can_nanite = use_nanite and '_Col_' not in name and all(m.get_base_material().get_name() != 'M_AtlasGlass' for m in assigned)
        if can_nanite != bool(SM.get_nanite_settings(mesh).get_editor_property('enabled')): nanite(mesh, can_nanite, False)
        if (dest in lighten_models.PLACES or dest.startswith(lighten_models.PIECES + '/')) and not lighten_models.leave(full, lambda other: os.path.exists(os.path.join(os.path.dirname(path), other.rsplit('/', 1)[-1] + '.glb'))): lighten_models.lighten(mesh, name)
        EAL.delete_directory(tmp)
        return full, stamp(path, recipe)


def plain_mesh(path, dest, mats, full_uvs=False, use_nanite=False):
    """Imports shapes only and puts our own materials on them, by slot name."""
    new = import_shape(path, dest, mats, full_uvs, use_nanite)
    if new: remember(dict([new]))
    return EAL.load_asset(f'{dest}/{clean_file(path)}')


def plain_meshes(paths, dest, mats, full_uvs=False, at_once=50, use_nanite=False):
    """The same for many. What hasn't changed isn't even opened, and the new ones are saved and closed again every so often. Returns how many were new."""
    new, n = {}, 0
    for path in paths:
        made = import_shape(path, dest, mats, full_uvs, use_nanite)
        if made: new.update([made]); n += 1
        if len(new) == at_once: let_go(new); remember(new); new = {}
    if new: let_go(new); remember(new)
    return n


def filled(what, **k):
    for n, v in k.items(): what.set_editor_property(n, v)
    return what


def custom(g, code, inputs, size=3, name='Bones', more=()):
    e = g.node('Custom', code=code, description=name, output_type=getattr(ue.CustomMaterialOutputType, f'CMOT_FLOAT{size}'))
    e.set_editor_property('inputs', [filled(ue.CustomInput(), input_name=n) for n, _ in inputs])
    if more: e.set_editor_property('additional_outputs', [filled(ue.CustomOutput(), output_name=n, output_type=getattr(ue.CustomMaterialOutputType, f'CMOT_FLOAT{s}')) for n, s in more])
    for n, src in inputs: g.link(src, e, n)
    return e


def plain_white():
    """White that isn't colour: the stand-in for a missing shine picture."""
    full = MATS + '/T_White'
    if not EAL.does_asset_exist(full): EAL.duplicate_asset('/Engine/EngineResources/WhiteSquareTexture', full)
    t = EAL.load_asset(full); t.set_editor_property('srgb', False); return t


def round_materials():
    white, black = '/Engine/EngineResources/WhiteSquareTexture', '/Engine/EngineResources/Black'
    # Painted pieces that share a picture: towers, tank, waves, stars.
    for name, see in (('M_Atlas', False), ('M_AtlasGlass', True)):
        m = fresh(name, MATS, ue.Material, ue.MaterialFactoryNew()); g = Graph(m)
        m.set_editor_property('used_with_instanced_static_meshes', True)
        if not see: m.set_editor_property('used_with_nanite', True)
        base = g.node('TextureSampleParameter2D', parameter_name='Base', texture=EAL.load_asset(white))
        orm = g.node('TextureSampleParameter2D', parameter_name='ORM', texture=plain_white(), sampler_type=ue.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
        col = g.mul((base, 'RGB'), g.vector('Tint', (1, 1, 1, 1)))
        g.out(col, 'BASE_COLOR')
        g.out(g.mul((orm, 'G'), g.scalar('Rough', .5)), 'ROUGHNESS'); g.out(g.mul((orm, 'B'), g.scalar('Metal', 0)), 'METALLIC'); g.out(g.num(.4), 'SPECULAR')
        glow = g.lerp(g.vector('GlowColor', (1, 1, 1, 1)), col, g.scalar('GlowPainted', 1))
        g.out(g.mul(glow, g.scalar('Glow', 0)), 'EMISSIVE_COLOR')
        if see:
            m.set_editor_property('blend_mode', ue.BlendMode.BLEND_TRANSLUCENT); m.set_editor_property('translucency_lighting_mode', ue.TranslucencyLightingMode.TLM_SURFACE)
            g.out(g.scalar('Alpha', .3), 'OPACITY')
        MEL.recompile_material(m)

    # Water made of a picture, sliding slowly down.
    m = fresh('M_AtlasWater', MATS, ue.Material, ue.MaterialFactoryNew()); g = Graph(m)
    m.set_editor_property('used_with_instanced_static_meshes', True); m.set_editor_property('used_with_nanite', True); m.set_editor_property('two_sided', True)
    pan = g.node('Panner', speed_x=0.0, speed_y=0.0)
    base = g.node('TextureSampleParameter2D', parameter_name='Base', texture=EAL.load_asset(white)); g.link(pan, base, 'UVs')
    col = g.mul((base, 'RGB'), g.vector('Tint', (1, 1, 1, 1)))
    g.out(col, 'BASE_COLOR'); g.out(g.num(.16), 'ROUGHNESS'); g.out(g.num(.5), 'SPECULAR'); g.out(g.mul(col, g.num(.22)), 'EMISSIVE_COLOR')
    MEL.recompile_material(m)

    # Rings and reach on the ground: bright at the edge, faint inside.
    m = fresh('M_Disc', MATS, ue.Material, ue.MaterialFactoryNew()); g = Graph(m)
    m.set_editor_property('used_with_instanced_static_meshes', True); m.set_editor_property('two_sided', True)
    m.set_editor_property('blend_mode', ue.BlendMode.BLEND_TRANSLUCENT); m.set_editor_property('shading_model', ue.MaterialShadingModel.MSM_UNLIT); m.set_editor_property('disable_depth_test', False)
    uv = g.node('TextureCoordinate'); a = g.node('PerInstanceCustomData', data_index=4)
    shape = custom(g, 'float d = length(UV - 0.5) * 2; float e = max(fwidth(d), 0.0005); float edge = smoothstep(0.955 - e, 0.955, d) * (1 - smoothstep(1 - e, 1, d)); return (edge * 3.2 + (d < 0.955 ? 0.75 : 0)) * Alpha;', [('UV', uv), ('Alpha', a)], 1, 'Disc')
    g.out(g.node('PerInstanceCustomData3Vector', data_index=0), 'EMISSIVE_COLOR'); g.out(g.op('Saturate', shape), 'OPACITY')
    MEL.recompile_material(m)

    # See-through look of a tower that isn't built yet.
    m = fresh('M_Ghost', MATS, ue.Material, ue.MaterialFactoryNew()); g = Graph(m)
    m.set_editor_property('blend_mode', ue.BlendMode.BLEND_TRANSLUCENT); m.set_editor_property('shading_model', ue.MaterialShadingModel.MSM_UNLIT)
    g.out(g.vector('Tint', (1, 1, 1, 1)), 'EMISSIVE_COLOR'); g.out(g.num(.55), 'OPACITY'); MEL.recompile_material(m)
    for n, c in (('MI_GhostYes', (.1, .85, .6, 1)), ('MI_GhostNo', (1, .12, .05, 1))):
        mi = fresh(n, MATS, ue.MaterialInstanceConstant, ue.MaterialInstanceConstantFactoryNew()); MEL.set_material_instance_parent(mi, EAL.load_asset(MATS + '/M_Ghost'))
        MEL.set_material_instance_vector_parameter_value(mi, 'Tint', ue.LinearColor(*c)); MEL.update_material_instance(mi)


BONES = '''
struct FBones {
  Texture2D T;
  float3x4 One(float b, float f) { int x = (int)(b + 0.5) * 3, y = (int)f; return float3x4(T.Load(int3(x, y, 0)), T.Load(int3(x + 1, y, 0)), T.Load(int3(x + 2, y, 0))); }
  float3x4 At(float b, float f) { float a = frac(f); float3x4 m = One(b, f); if (a > 0.02) m = m * (1 - a) + One(b, f + 1) * a; return m; }
  float3x4 All(float f, float2 AB, float2 W, float2 C) { float3x4 m = At(AB.x, f) * W.x; if (W.y > 0.01) m += At(AB.y, f) * W.y; if (C.y > 0.01) m += At(C.x, f) * C.y; return m; }
};
FBones B; B.T = Bones;
float3x4 M = B.All(FrameB, AB, W, C);
if (Blend < 0.99) M = B.All(FrameA, AB, W, C) * (1 - Blend) + M * Blend;
Turned = mul((float3x3)M, Normal);
return mul(M, float4(Pos * 0.01, 1)) * 100 - Pos;
'''


FACES = os.path.join(ART, 'surfers', 'faces')  # frozen, screaming and dizzy for the six basic looks


def crowd_material(bones, water=False, opaque=False, faces=None, glass=False):
    """Moves every point with its bones, on the graphics card. Nine numbers per surfer say which frame, and how wet, icy or hurt it is.
    water: the one for the surfer king's wave. faces: the picture of art/surfers/faces. Only the near one paints them, and only on paints whose number Faces is 1. opaque: LOD2+ meshes >30 m away skip masked near-fade to restore Early-Z and fast shadow depth.
    glass: see-through, like the bowl on the king's head on the moon. Its colour and how solid it is are in the points."""
    m = fresh('M_CrowdGlass' if glass else 'M_CrowdWater' if water else 'M_CrowdFar' if opaque else 'M_Crowd', MATS, ue.Material, ue.MaterialFactoryNew()); g = Graph(m)
    m.set_editor_property('used_with_instanced_static_meshes', True); m.set_editor_property('tangent_space_normal', False)
    per = lambda i: g.node('PerInstanceCustomData', data_index=i)
    tex = g.node('TextureObjectParameter', parameter_name='Bones', texture=bones, sampler_type=ue.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
    pos = g.node('TransformPosition', transform_source_type=ue.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_WORLD, transform_type=ue.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_INSTANCE)
    g.link(g.node('WorldPosition', world_position_shader_offset=ue.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS), pos)
    nor = g.node('Transform', transform_source_type=ue.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_WORLD, transform_type=ue.MaterialVectorCoordTransform.TRANSFORM_INSTANCE)
    g.link(g.node('VertexNormalWS'), nor)
    now = g.node('PreviousFrameSwitch'); g.link(per(1), now, 'Current Frame'); g.link(per(3), now, 'Previous Frame')
    move = custom(g, BONES, [('Bones', tex), ('FrameA', per(0)), ('FrameB', now), ('Blend', per(2)), ('AB', g.node('TextureCoordinate', coordinate_index=1)), ('W', g.node('TextureCoordinate', coordinate_index=2)),
                             ('C', g.node('TextureCoordinate', coordinate_index=3)), ('Pos', pos), ('Normal', nor)], 3, 'Bones', [('Turned', 3)])
    back = lambda src: (lambda t: (g.link(src, t), t)[1])(g.node('Transform', transform_source_type=ue.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_INSTANCE, transform_type=ue.MaterialVectorCoordTransform.TRANSFORM_WORLD))
    g.out(back((move, 'return')), 'WORLD_POSITION_OFFSET')
    through = g.node('VertexInterpolator'); g.link(back((move, 'Turned')), through)
    g.out(g.op('Normalize', through), 'NORMAL')
    base = g.node('TextureSampleParameter2D', parameter_name='Base', texture=EAL.load_asset('/Engine/EngineResources/WhiteSquareTexture'))
    if water: pan = g.node('Panner', speed_x=0.0, speed_y=1.0); g.link(g.mul(g.node('Time'), g.num(.35)), pan, 'Time'); g.link(pan, base, 'UVs')
    flash, ice, wet, fade = per(4), per(5), per(6), per(8)
    skin, thin = dye(g) if glass else g.mul((base, 'RGB'), dye(g)) if water else (base, 'RGB'), g.num(.72)
    if faces and not water and not opaque:
        # Number 8 of each surfer says which face. The ice stays thin there, or the teeth disappear under it.
        face = custom(g, open(os.path.join(FACES, 'source', 'faces.hlsl'), encoding='utf8').read(),
                      [('Base', (base, 'RGB')), ('UV', g.node('TextureCoordinate', coordinate_index=0)), ('Faces', g.node('TextureObjectParameter', parameter_name='FacesPicture', texture=faces)),
                       ('Face', g.mul(per(7), g.node('ScalarParameter', parameter_name='Faces', default_value=0.0))), ('Time', g.node('Time'))], 4, 'Faces')
        skin, thin = g.mask(face, 'rgb'), g.lerp(g.num(.72), g.num(.36), g.mask(face, 'a'))
    col = g.lerp(skin, g.node('Constant3Vector', constant=ue.LinearColor(.35, .78, 1)), g.mul(ice, thin))
    col = g.lerp(col, g.node('Constant3Vector', constant=ue.LinearColor(1, 1, 1)), g.mul(flash, g.num(.75)))
    g.out(col, 'BASE_COLOR')
    g.out(g.op('Saturate', g.op('Subtract', g.num(.12 if glass else .2 if water else .62), g.mul(g.add(wet, ice), g.num(.4)))), 'ROUGHNESS'); g.out(g.num(.35), 'SPECULAR')
    g.out(g.mul(col, g.add(g.mul(flash, g.num(.9)), g.mul(ice, g.num(.12))) if not water else g.add(g.mul(flash, g.num(.9)), g.num(.16))), 'EMISSIVE_COLOR')
    if glass:
        m.set_editor_property('two_sided', True); m.set_editor_property('blend_mode', ue.BlendMode.BLEND_TRANSLUCENT); m.set_editor_property('translucency_lighting_mode', ue.TranslucencyLightingMode.TLM_SURFACE)
        g.out(g.mul(g.op('Saturate', g.add((g.node('VertexColor'), 'A'), g.mul(ice, g.num(.4)))), fade), 'OPACITY')
    elif not opaque:
        m.set_editor_property('blend_mode', ue.BlendMode.BLEND_MASKED)
        g.out(near_fade(g, 90, 160, fade), 'OPACITY_MASK')
    MEL.recompile_material(m)
    return m


def make_crowd():
    src = os.path.join(CACHE, 'crowd'); dest = '/Game/Art/Crowd'; about = json.load(open(os.path.join(src, 'crowd.json'))); parent = far_parent = water = None
    only = os.environ.get('WB_KINDS', '').split(',') if os.environ.get('WB_KINDS') else None  # only these, in a project that has the crowd already
    if only: parent, far_parent = (EAL.load_asset(f'{MATS}/{n}') for n in ('M_Crowd', 'M_CrowdFar'))
    for kind, k in sorted(about['kinds'].items(), key=lambda x: x[0] != 'Surfer'):
        if only and kind not in only: continue
        at = os.path.join(src, kind); bones = texture(os.path.join(at, f'bones_{kind}.exr'), dest, 'data')
        parent = parent or crowd_material(bones, faces=texture(os.path.join(FACES, 'maps', 'surfer-faces.png'), dest, 'crowd') if os.path.exists(os.path.join(FACES, 'maps', 'surfer-faces.png')) else None)
        far_parent = far_parent or crowd_material(bones, False, True)
        for look in k['looks']:
            mats, far_mats = {}, {}
            for slot, picture in dict(Crowd=look['picture'], **look.get('more', {})).items():
                if slot == 'Crowd_water': water = water or crowd_material(bones, True)
                tex = texture(os.path.join(at, f'T_{picture}_Base.png'), dest, 'crowd')
                mi = mats[slot] = fresh('MI_' + picture, dest, ue.MaterialInstanceConstant, ue.MaterialInstanceConstantFactoryNew()); MEL.set_material_instance_parent(mi, water if slot == 'Crowd_water' else parent)
                MEL.set_material_instance_texture_parameter_value(mi, 'Base', tex)
                if kind == 'Surfer' and slot == 'Crowd': MEL.set_material_instance_scalar_parameter_value(mi, 'Faces', 1.0)  # the six basic looks, see art/surfers/faces
                MEL.set_material_instance_texture_parameter_value(mi, 'Bones', bones); MEL.update_material_instance(mi)
                if slot == 'Crowd_water': far_mats[slot] = mi
                else:
                    fi = far_mats[slot] = fresh('MI_' + picture + '_Far', dest, ue.MaterialInstanceConstant, ue.MaterialInstanceConstantFactoryNew()); MEL.set_material_instance_parent(fi, far_parent)
                    MEL.set_material_instance_texture_parameter_value(fi, 'Base', tex)
                    MEL.set_material_instance_texture_parameter_value(fi, 'Bones', bones); MEL.update_material_instance(fi)
            all_glbs = sorted(glob.glob(os.path.join(at, look['name'] + '_*.glb')))
            near_glbs = [p for p in all_glbs if not p.endswith(('_2.glb', '_3.glb'))]
            far_glbs = [p for p in all_glbs if p.endswith(('_2.glb', '_3.glb'))]
            plain_meshes(near_glbs, dest, mats)
            plain_meshes(far_glbs, dest, far_mats)
        say('crowd', kind, [l['name'] for l in k['looks']])
    os.makedirs(DATA, exist_ok=True); shutil.copy(os.path.join(src, 'crowd.json'), DATA)


TOWERS = {'WaterCannon': None, 'Freezer': None, 'GiantFan': None, 'LightningTower': None, 'RampTower': 'ramp-tower', 'Decoy': 'decoy-tower', 'Whirlpool': 'whirlpool-tower', 'Lighthouse': 'lighthouse-tower', 'LifeguardPost': 'lifeguard-tower', 'UrchinNursery': 'urchin-tower', 'MaxVolume': 'speaker-tower', 'ShirtCannon': 'shirt-tower', 'Bank': 'bank-tower', 'HermitCrab': 'hermit-crab-tower', 'Signpost': 'signpost-tower'}  # and the folder in the art, if it comes with moves


def tower_mesh(src, dest, p, mats):
    """A part of a tower, with its lighter versions, or a shape that only stops the car. Returns the places of whatever is new."""
    name = p['name']; use_nanite = not p.get('lods') and 'solid' not in p
    new = import_shape(os.path.join(src, name + '.glb'), dest, mats, use_nanite=use_nanite); made = [new[0]] if new else []
    if new: remember(dict([new]))
    files = [os.path.join(src, f'{name}{x}.glb') for x in [''] + [f'_LOD{k + 1}' for k in range(p.get('lods', 0))]]
    if not p.get('lods') and 'solid' not in p: return made
    memo = os.path.join(CACHE, 'tower_lods.json'); old = json.load(open(memo)) if os.path.exists(memo) else {}
    now = hashlib.sha1(b''.join(open(f, 'rb').read() for f in files) + json.dumps(['2', p.get('solid')]).encode()).hexdigest()
    if old.get(f'{dest}/{name}') == now and not new: return made
    mesh = EAL.load_asset(f'{dest}/{name}'); made = [f'{dest}/{name}', *(f'{dest}/Far/{clean_file(f)}' for f in files[1:])]
    if 'solid' in p:
        if p['solid']: ue.ArtInstances.set_hulls(mesh, [ue.Vector(*v) for v in p['solid']], [len(p['solid'])])
        else: mesh.get_editor_property('body_setup').set_editor_property('collision_trace_flag', ue.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    for k, f in enumerate(files[1:], 1):
        if SM.set_lod_from_static_mesh(mesh, k, plain_mesh(f, dest + '/Far', mats), 0, True) < 0: raise RuntimeError('no distance version for ' + name)
    if len(files) > 1:
        # Every part of a tower changes at the same distance, 25 and 65 m, however small it is.
        r = mesh.get_bounds().sphere_radius; SM.set_lod_screen_sizes(mesh, [2.] + [min(2.19 * r / d, 1.9 / k) for k, d in ((1, 2500.), (2, 6500.))][:len(files) - 1])
        for i in range(len(mesh.get_editor_property('static_materials'))): mesh.set_material(i, mesh.get_material(0) if len(mats) == 1 else mats.get(clean(str(mesh.get_editor_property('static_materials')[i].get_editor_property('material_slot_name'))), mesh.get_material(i)))
    EAL.save_loaded_asset(mesh)
    old[f'{dest}/{name}'] = now; json.dump(old, open(memo, 'w'), indent=0)
    return made


def make_moves():
    """The moves of all towers in one file and one form: Unreal's axes and centimetres, one key per frame, or a single one if nothing changes."""
    place = lambda v: [round(v[0] * 100, 2), round(-v[1] * 100, 2), round(v[2] * 100, 2)]
    turn = lambda x, y, z, w: [round(v, 5) for v in (-x, y, -z, w)]
    def even(keys, seconds, fps, spin):
        """Keys at uneven times become one per frame."""
        if len(keys) == 1: return [keys[0][1:]]
        out = []; i = 0
        for f in range(round(seconds * fps) + 1):
            t = f / fps
            while i < len(keys) - 2 and keys[i + 1][0] <= t: i += 1
            a, b = keys[i], keys[i + 1]; q = min(max((t - a[0]) / max(b[0] - a[0], 1e-6), 0), 1); b = b[1:]; a = a[1:]
            if spin and sum(x * y for x, y in zip(a, b)) < 0: b = [-x for x in b]
            v = [x + (y - x) * q for x, y in zip(a, b)]
            if spin: n = math.sqrt(sum(x * x for x in v)); v = [x / n for x in v]
            out.append(v)
        return out
    done = {}
    for tower, folder in TOWERS.items():
        if not folder or not os.path.exists(os.path.join(ART, folder, 'moves.json')): continue  # Glare's moves are in GlareAct.cpp
        m = json.load(open(os.path.join(ART, folder, 'moves.json'), encoding='utf8')); moves = {}
        if 'clips' in m:
            src_fps = m.get('fps', 30)
            out_fps = 30 if tower == 'Decoy' else src_fps
            def resamp_clip(clip_name, c, cfps):
                if 'fps' in c:  # Tank Topps: every move has a rate of its own, and scale stands where the others have size
                    rows = lambda v, spin: even([[i / c['fps'], *x] for i, x in enumerate(v)], c['seconds'], 30, spin)
                    c = dict(c, parts={p: {('size' if q == 'scale' else q): rows(v, q == 'rot') for q, v in k.items()} for p, k in c['parts'].items()})
                elif cfps != out_fps:
                    rows = lambda v, spin: even([[i / cfps, *x] for i, x in enumerate(v)], c['seconds'], out_fps, spin)
                    c = dict(c, parts={p: {('size' if q == 'scale' else q): (rows(v, q == 'rot') if q in ('loc', 'rot', 'scale', 'size') else [x[0] for x in even([[i / cfps, x] for i, x in enumerate(v)], c['seconds'], out_fps, False)]) for q, v in k.items()} for p, k in c['parts'].items()})
                    if c.get('tilt'):
                        c['tilt'] = [round(x[0], 4) for x in even([[i / cfps, x] for i, x in enumerate(c['tilt'])], c['seconds'], out_fps, False)]
                parts = {p: dict(loc=[place(v) for v in k['loc']], rot=[turn(*v) for v in k['rot']], **({'size': [[1, 1, round(v, 4)] for v in k['stretch_z']]} if 'stretch_z' in k else {'size': [[round(x, 4) for x in v] for v in k['size']]} if 'size' in k else {})) for p, k in c['parts'].items()}
                entry = dict(seconds=c['seconds'], loop=c['loop'], hold=clip_name == 'KnockedOut', parts=parts, show=c.get('show', {}), hide=c.get('hide', {}), tilt=c.get('tilt', []))
                if 'bag' in c:
                    b = c['bag']
                    bag_out = dict(on=b['on'], starts=b.get('starts', 0.0), tracks={
                        bn: dict(loc=[place(v) for v in tr['loc']], rot=[turn(*v) for v in tr['rot']], size=[[round(x, 4) for x in v] for v in tr.get('scale', tr.get('size', []))])
                        for bn, tr in b.get('tracks', {}).items()
                    })
                    if b.get('let_go') is not None: bag_out['let_go'] = b['let_go']
                    if b.get('flight'):
                        bag_out['flight'] = {bn: dict(root=place(fl['root']), fly_frame=fl['fly_frame']) for bn, fl in b['flight'].items()}
                    entry['bag'] = bag_out
                return entry
            for n, c in m['clips'].items():
                for way in ('show', 'hide') if tower == 'Bank' else ():  # Clamantha: from when to when. The game wants to know every change, and what lasts until the end stays
                    c = dict(c, **{way: {p: [[0, 0], [a, 1], *([[b, 0]] if b < c['seconds'] else [])] for p, (a, b) in c.get(way, {}).items()}})
                moves[n] = resamp_clip(n, c, src_fps)
            if tower == 'Decoy':
                bag_path = os.path.join(ART, 'road-items', 'phony-bag-moves.json')
                if os.path.exists(bag_path):
                    bm = json.load(open(bag_path, encoding='utf8'))
                    bfps = bm.get('fps', 30)
                    for n, c in bm['clips'].items():
                        moves[n] = resamp_clip(n, c, bfps)
            done[tower] = dict(fps=out_fps, moves=moves, support=[[x * 100, -y * 100] for x, y in m.get('support', [])], ball=m.get('ball_radius', 0) * 100)
        else:
            fps = 40 if tower in ('HermitCrab', 'Signpost') else 30  # their hits don't fall on a thirtieth
            if tower == 'HermitCrab':  # Sublet's legs move differently under a hotel, in a van and in a parcel: one move for each, like walk_hotel, with what they share
                m = dict(m, moves={n + ('' if len(c['modes']) == 1 else '_' + mode): dict(c, parts={p: {**c['parts'].get(p, {}), **own.get(p, {})} for p in [*c['parts'], *(p for p in own if p not in c['parts'])]}) for n, c in m['moves'].items() for mode, own in c['modes'].items()})
            for n, c in m['moves'].items():
                if tower == 'MaxVolume': n = ''.join(w.capitalize() for w in n.split('_'))  # his tape_throw is TapeThrow in the code. The others keep theirs
                parts = {}
                for p, k in c['parts'].items():
                    e = parts[p] = {}; s = c['seconds']
                    if 'position' in k: e['loc'] = [place(v) for v in even(k['position'], s, fps, False)]
                    if 'rotation_wxyz' in k: e['rot'] = [turn(v[1], v[2], v[3], v[0]) for v in even(k['rotation_wxyz'], s, fps, True)]
                    if 'scale' in k: e['size'] = [[round(x, 4) for x in v] for v in even(k['scale'], s, fps, False)]
                moves[n] = dict(seconds=c['seconds'], loop=c['loop'], hold=bool(c.get('hold', c.get('holds_last_pose', False))), events=c.get('events', {}), parts=parts)
                for p in [p for p in parts if p.endswith(' (throne)')]:  # Auntie Ouch's last chair rocks in its own way
                    other = parts.pop(p); moves[n + '_throne'] = {**moves[n], 'parts': {**parts, p[:-9]: other}}
            done[tower] = dict(fps=fps, moves=moves)
    data('tower_moves.json', done); say('moves', {k: len(v['moves']) for k, v in done.items()})


def make_round():
    round_materials()
    towers = {}
    for folder in sorted(os.listdir(os.path.join(CACHE, 'round'))):
        src = os.path.join(CACHE, 'round', folder); info = json.load(open(os.path.join(src, 'pieces.json'), encoding='utf8'))
        dest = '/Game/Art/Towers/' + folder if folder in TOWERS else '/Game/Art/Tank' if folder == 'tank' else '/Game/Art/Items'
        mats = {}; pics = '/Game/Art/Parts/round/' + ('Freezer' if folder == 'snowman' else folder)  # the snowman wears the freezer's paint
        for name, s in info['materials'].items():
            if TOWERS.get(folder) and 'base' not in s and 'glow_map' in s: s['base'] = s['glow_map']  # lamps and flames glow in the colors they are painted in
            low = name.lower(); water, glass = 'water' in low, 'glass' in low or 'beam' in low
            mi = fresh(f'MI_{folder}_{clean(name)}', MATS, ue.MaterialInstanceConstant, ue.MaterialInstanceConstantFactoryNew())
            MEL.set_material_instance_parent(mi, EAL.load_asset(MATS + ('/M_AtlasWater' if water else '/M_AtlasGlass' if glass else '/M_Atlas')))
            if 'base' in s: MEL.set_material_instance_texture_parameter_value(mi, 'Base', texture(os.path.join(src, s['base'] + '.png'), pics))
            if 'orm' in s: MEL.set_material_instance_texture_parameter_value(mi, 'ORM', texture(os.path.join(src, s['orm'] + '.png'), pics, 'orm'))
            values = dict(Rough=1 if 'orm' in s else s['rough'], Metal=1 if 'orm' in s else s['metal'], Glow=min(s['glow'], 6) if max(s['glow_color'][:3]) > 0 else 0, GlowPainted=1 if 'glow_map' in s else 0, Alpha=min(s['alpha'], .32))
            for k, v in values.items(): MEL.set_material_instance_scalar_parameter_value(mi, k, float(v))
            MEL.set_material_instance_vector_parameter_value(mi, 'Tint', ue.LinearColor(1, 1, 1, 1) if 'base' in s else ue.LinearColor(*s['color']))
            MEL.set_material_instance_vector_parameter_value(mi, 'GlowColor', ue.LinearColor(*s['glow_color'])); MEL.update_material_instance(mi)
            if TOWERS.get(folder) and not glass:  # some thin parts show their inside
                o = mi.get_editor_property('base_property_overrides'); o.set_editor_property('override_two_sided', True); o.set_editor_property('two_sided', True); mi.set_editor_property('base_property_overrides', o); MEL.update_material_instance(mi)
            mats[clean(name)] = mi
        if not TOWERS.get(folder): plain_meshes(sorted(glob.glob(os.path.join(src, '*.glb'))), dest, mats, use_nanite=(folder in TOWERS))
        new = []
        for p in info['pieces'] if TOWERS.get(folder) else ():
            if os.path.exists(os.path.join(src, p['name'] + '.glb')): new += tower_mesh(src, dest, p, mats)  # her joints have no shape
            if len(new) >= 50: let_go(new); new = []
        if new: let_go(new)
        if folder == 'tank': data('tank_parts.json', dict(parts=info['pieces']))
        elif dest.startswith('/Game/Art/Towers'): towers[folder] = info['pieces']
        say('round', folder, len(info['pieces']), 'pieces')
    data('tower_parts.json', towers); make_moves()


def data(name, what): os.makedirs(DATA, exist_ok=True); json.dump(what, open(os.path.join(DATA, name), 'w', encoding='utf8'))


def make_cards():
    """The parts of the finale's postcards get a name of their own, because all pictures of the screens share one folder."""
    into = os.path.join(CACHE, 'finale', 'cards'); os.makedirs(into, exist_ok=True); n = 0
    for f in sorted(glob.glob(os.path.join(ART, 'map-dam', 'postcards', 'parts', '*.*'))):
        if clean_file(f) in ('king', 'king-photo', 'ring') or clean_file(f).startswith('lift-'): continue
        to = os.path.join(into, 'card-' + os.path.basename(f).replace('card-', '')); shutil.copy2(f, to); texture(to, '/Game/Art/Screens', 'ui'); n += 1
    say('cards', n)


def named_picture(folder, name, art):
    """A picture from anywhere in the art folder, under a name of its own."""
    into = os.path.join(CACHE, folder); os.makedirs(into, exist_ok=True)
    to = os.path.join(into, name + os.path.splitext(art)[1]); shutil.copy2(os.path.join(ART, art), to); texture(to, '/Game/Art/Screens', 'ui')


def make_item_pictures():
    """The two round pictures at the bottom of the screen."""
    for name, f in (('item-grandpa', 'road-items/icons/grandpas-nap.png'), ('item-goat', 'angry-goat/icons/angry-goat.png')): named_picture('items', name, f)


def make_trophies():
    for metal in ('gold', 'silver', 'bronze'): named_picture('items', f'trophy-{metal}', f'race-club/icons/trophy-{metal}.png')


def make_big_chest(): named_picture('weapons', 'chest-big', 'screens/img/props/chest.png')


def make_title_car():
    """The car that jumps on the title. Its pictures aren't in Git, see art/screens/README.md. Without them the title shows the still one."""
    folder = os.path.join(ART, 'screens', 'alive'); names = ['title-alive-' + p for p in ('ground', 'back', 'car', 'front')]
    missing = [n for n in [f'{n}.png' for n in names] + ['title-alive.json'] if not os.path.exists(os.path.join(folder, n))]
    if missing: say('the title keeps its still car, because art/screens/alive has no', ' '.join(missing)); return
    for n in names: texture(os.path.join(folder, n + '.png'), '/Game/Art/Screens', 'strip')
    os.makedirs(DATA, exist_ok=True); shutil.copyfile(os.path.join(folder, 'title-alive.json'), os.path.join(DATA, 'title-alive.json')); say('title car', len(names))


def make_trip_models():
    """For models that were imported before a Road Trip used them. See trip_models."""
    n = 0
    for full in sorted(TRIP_MODELS):
        mesh = EAL.load_asset(full) if EAL.does_asset_exist(full) else None
        if not isinstance(mesh, ue.StaticMesh): continue
        s = SM.get_nanite_settings(mesh)
        if not s.get_editor_property('enabled') or s.get_editor_property('fallback_target') == ue.NaniteFallbackTarget.PERCENT_TRIANGLES and s.get_editor_property('fallback_percent_triangles') > .99: continue
        before = mesh.get_num_triangles(0); nanite(mesh, True, True); EAL.save_loaded_asset(mesh); n += 1
        say('letters kept', full, before, 'to', mesh.get_num_triangles(0))
    say('models of a Road Trip with all their letters', n)


def make_trip_pictures():
    """A Road Trip's lands, for the moment between two of them. Taken in the game with -TripPlaces and -Postcards."""
    files = sorted(glob.glob(os.path.join(ART, 'road-trip', 'lands', 'trip-*.jpg')))
    for f in files: texture(f, '/Game/Art/Screens', 'photo')
    say('pictures of the lands', len(files))


def make_screens():
    dest = '/Game/Art/Screens'; n = 0
    img = os.path.join(ART, 'screens')
    # The menus' full pictures.
    for f in ['title', 'overview', 'race-finish', 'race-map', 'race-start', 'attack', 'nana', 'drive-jump', 'drive-open', 'buggy-side', 'garage', 'build-clean-5', 'late']:
        texture(os.path.normpath(f'{img}/img/bg/{f}.jpg'), dest, 'photo'); n += 1
    # The postcards of the ways to play (way-*), and of Tower Defense's islands (place-*).
    for f in sorted(glob.glob(f'{img}/ways/*.jpg') + glob.glob(f'{img}/islands/*.jpg')): texture(os.path.normpath(f), dest, 'photo'); n += 1
    texture(os.path.normpath(img + '/img/props/title-car.png'), dest, 'ui'); n += 1
    # The other maps, for their cards
    for name, f in (('map-redwater', 'map-redwater/renders/look-harbour.png'), ('map-dam', 'map-dam/renders/look-01-town-and-dam.jpg'),
                    *((f'map-{m}', f'map-{m}/renders/overview.jpg') for m in ('ship', 'corn', 'airport', 'ski', 'moon'))):
        if not os.path.exists(f'{ART}/{f}'): say('no picture yet for the card of', name); continue
        os.makedirs(os.path.join(CACHE, 'photos'), exist_ok=True); to = os.path.join(CACHE, 'photos', name + os.path.splitext(f)[1])
        shutil.copy(f'{ART}/{f}', to); texture(to, dest, 'photo'); n += 1
    # Every race in race_tracks.csv, for its card: the picture of its start
    for row in csv.DictReader(open(os.path.join(ROOT, '..', 'data', 'race_tracks.csv'), encoding='utf-8-sig')):
        shots = [f for f in (os.path.join(ART, os.path.dirname(row['Art']), 'renders', shot) for shot in ('1-start.jpg', 'start.png')) if os.path.exists(f)] if row.get('Art') else []
        if row['Name'] == 'SaltRush': continue  # shows race-start from above
        if not shots: say('no picture yet for the card of the race', row['Name']); continue
        os.makedirs(os.path.join(CACHE, 'photos'), exist_ok=True); to = os.path.join(CACHE, 'photos', f"race-{row['Name'].lower()}" + os.path.splitext(shots[0])[1])
        shutil.copy(shots[0], to); texture(to, dest, 'photo'); n += 1
    # Every driver on the beach. The files are all called hero.png, so they get names here.
    os.makedirs(os.path.join(CACHE, 'photos'), exist_ok=True)
    for f in sorted(glob.glob(ART + '/drivers/*/renders/hero.png')):
        who = os.path.basename(os.path.dirname(os.path.dirname(f)))
        if who == 'nana-nitro': continue
        shutil.copy(f, os.path.join(CACHE, 'photos', f'photo-{who}.png')); texture(os.path.join(CACHE, 'photos', f'photo-{who}.png'), dest, 'photo'); n += 1
    # The other cars, from the side for the garage and in full for the driver page.
    for car in ('buggy', 'motorcycle', 'monster-truck', 'tow-truck', 'ice-cream-truck', 'lawnmower', 'bumper-car', 'swan-boat', 'dragster', 'stretch-limo', 'snow-cat', 'popcorn-harvester', 'runaway-piano', 'lost-luggage', 'flying-saucer', 'shopping-cart'):
        for shot, name in (('side', 'side-'), ('hero', 'photo-')):
            f = f'{img}/cars/{name}{car}.png'  # one that leaves room for the menus' signs, from art/icons/source/menu_cars.py
            if not os.path.exists(f): f = f'{ART}/{car}/renders/{shot}.png'
            if not os.path.exists(f): continue
            shutil.copy(f, os.path.join(CACHE, 'photos', f'{name}{car}.png')); texture(os.path.join(CACHE, 'photos', f'{name}{car}.png'), dest, 'photo'); n += 1
    for f in glob.glob(img + '/unreal/*.png') + glob.glob(img + '/img/icons/*.png') + glob.glob(img + '/unreal/towers/*.png') + glob.glob(ART + '/tank-hats/icons/*.png') + [ART + '/finds/icons/dustin.png'] + [img + '/img/props/buggy.png', img + '/img/props/tank-3.png', img + '/img/props/qbox.png']:
        if any(k in os.path.basename(f) for k in ('race',)) or os.path.basename(f) == 'logo.png': continue
        texture(os.path.normpath(f), dest, 'ui'); n += 1
    fonts = os.path.join(ROOT, 'Content', 'UI', 'Fonts'); os.makedirs(fonts, exist_ok=True)
    for f in glob.glob(img + '/fonts/*'): shutil.copy(f, fonts)
    # These belong to other imports too. Here they get new settings along with all other pictures, without their models.
    make_cards(); make_item_pictures(); make_trophies(); make_big_chest(); make_title_car()
    loose = [p.split('.')[-1] for p in EAL.list_assets(dest) if (t := EAL.load_asset(p)) and isinstance(t, ue.Texture2D) and t.get_editor_property('compression_settings') == TEX.TC_EDITOR_ICON]
    if loose: say('still not compressed, because this import no longer makes them:', ' '.join(sorted(loose)))
    say('screens', n)


def make_sounds():
    dest = '/Game/Art/Sound'; src = os.path.join(ART, 'sound'); rows = open(os.path.join(src, 'sounds.csv'), encoding='utf8').read()
    # Only what the game plays, in all its versions. sound_names.py says how it finds them.
    used = sound_names.wanted(rows, os.path.join(ROOT, 'Source', 'WipeoutBuggy'), os.path.join(ROOT, '..', 'data'))
    files = [f for f in glob.glob(src + '/effects/*.wav') + glob.glob(src + '/music/*.wav') if clean_file(f) in used or re.sub(r'_\d\d$', '', clean_file(f)) in used]
    todo = [f for f in files if changed(f'{dest}/{clean_file(f)}', f, 'sound 1')]
    import_files(todo, dest)
    # The songs from Flow Music are out of the game. The whole folder gets cooked, so what an earlier import left behind would still be sold.
    for p in EAL.list_assets(dest):
        if re.fullmatch(r'music_(\w+_new_\d_\w+|title_new)', p.split('.')[-1]): EAL.delete_asset(p); say('deleted', p)
    loops = {l.split(',')[0] for l in rows.splitlines() if l.split(',')[3:4] == ['True']}
    for f in todo:
        s = EAL.load_asset(f'{dest}/{clean_file(f)}')
        if clean_file(f) in loops: s.set_editor_property('looping', True)
    for f in todo: done(f'{dest}/{clean_file(f)}', f, 'sound 1')
    os.makedirs(DATA, exist_ok=True); shutil.copy(os.path.join(src, 'sounds.csv'), DATA)
    # The cars' engines are mixed by EngineSound.cpp from the plain files, so they travel as they are.
    shutil.copy(os.path.join(src, 'engines.csv'), DATA); into = os.path.join(DATA, 'engines'); shutil.rmtree(into, ignore_errors=True); os.makedirs(into)
    for l in open(os.path.join(src, 'engines.csv'), encoding='utf8').read().splitlines()[1:]:
        for f in glob.glob(os.path.join(src, 'effects', l.split(',')[1] + '_*.wav')): shutil.copy(f, into)
    say('sounds', len(files), 'files,', len(todo), 'new')


exec(compile(open(os.path.join(ROOT, 'Tools', 'build_trip_lands.py'), encoding='utf8').read(), 'build_trip_lands.py', 'exec'))

ROUND_STAGES = (('crowd', make_crowd), ('round', make_round), ('screens', make_screens), ('trip_pictures', make_trip_pictures), ('trip_models', make_trip_models), ('trip_lands', make_trip_lands), ('sounds', make_sounds))
exec(compile(open(os.path.join(ROOT, 'Tools', 'build_weapons.py'), encoding='utf8').read(), 'build_weapons.py', 'exec'))
exec(compile(open(os.path.join(ROOT, 'Tools', 'build_finds.py'), encoding='utf8').read(), 'build_finds.py', 'exec'))
exec(compile(open(os.path.join(ROOT, 'Tools', 'build_tricks.py'), encoding='utf8').read(), 'build_tricks.py', 'exec'))
exec(compile(open(os.path.join(ROOT, 'Tools', 'build_items.py'), encoding='utf8').read(), 'build_items.py', 'exec'))
exec(compile(open(os.path.join(ROOT, 'Tools', 'build_pieces.py'), encoding='utf8').read(), 'build_pieces.py', 'exec'))
exec(compile(open(os.path.join(ROOT, 'Tools', 'build_bosses.py'), encoding='utf8').read(), 'build_bosses.py', 'exec'))
exec(compile(open(os.path.join(ROOT, 'Tools', 'build_enemies.py'), encoding='utf8').read(), 'build_enemies.py', 'exec'))
exec(compile(open(os.path.join(ROOT, 'Tools', 'build_clothes.py'), encoding='utf8').read(), 'build_clothes.py', 'exec'))
exec(compile(open(os.path.join(ROOT, 'Tools', 'build_boss_clothes.py'), encoding='utf8').read(), 'build_boss_clothes.py', 'exec'))
exec(compile(open(os.path.join(ROOT, 'Tools', 'build_haze.py'), encoding='utf8').read(), 'build_haze.py', 'exec'))
exec(compile(open(os.path.join(ROOT, 'Tools', 'build_tide.py'), encoding='utf8').read(), 'build_tide.py', 'exec'))
