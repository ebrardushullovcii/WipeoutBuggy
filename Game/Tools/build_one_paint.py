"""Builds the paint that one_paint.py prepared, and the pieces that wear it. Runs in the Unreal editor like build_content.py.

WB_ONE names what to build, comma separated. For each there's a folder ArtCache/<name>-one from one_paint.py, and it goes to /Game/Art/One/<name>.
The pieces it replaces stay where they are, so the F1 menu can switch between the two.
"""
import os
import unreal as ue
os.environ['WB_STAGES'] = 'none'  # only its helpers
exec(compile(open(os.path.join(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir()), 'Tools', 'build_content.py'), encoding='utf8').read(), 'build_content.py', 'exec'))

ONE = '/Game/Art/One'


def pictures(src, dest, kind, count, srgb, compression):
    """The pictures of all looks in one stack. They have to be the same size, which one_paint.py sees to."""
    single = f'{dest}/Single'; tasks = []
    for i in range(count):
        t = ue.AssetImportTask()
        for k, v in dict(filename=os.path.join(src, f'{kind}_{i:02}.png'), destination_path=single, destination_name=f'T_{kind}_{i:02}', automated=True, replace_existing=True, save=False).items(): t.set_editor_property(k, v)
        tasks.append(t)
    TOOLS.import_asset_tasks(tasks)
    made = [EAL.load_asset(f'{single}/T_{kind}_{i:02}') for i in range(count)]
    for t in made: t.set_editor_property('srgb', srgb); t.set_editor_property('compression_settings', compression)
    path = f'{dest}/T_{kind}'
    if EAL.does_asset_exist(path): EAL.delete_asset(path)
    a = TOOLS.create_asset(f'T_{kind}', dest, ue.Texture2DArray, ue.Texture2DArrayFactory())
    a.set_editor_property('source_textures', made)
    a.set_editor_property('srgb', srgb); a.set_editor_property('compression_settings', compression)
    for axis in 'xy': a.set_editor_property('address_' + axis, ue.TextureAddress.TA_WRAP)
    return a


def hlsl(looks):
    """The numbers of every look, written into the shader. That's quicker than reading them from a picture, and exact."""
    row = lambda *v: 'float4(' + ', '.join(f'{x:.6g}' for x in v) + ')'
    table = lambda name, rows: f'static const float4 {name}[{len(rows)}] = {{ ' + ', '.join(rows) + ' };\n'
    return (table('ColorMetal', [row(*l['color'], l['metal']) for l in looks]) + table('GlowCoat', [row(*l['glow'], l['coat']) for l in looks])
            + table('Rest', [row(l['rough'], l['coat_rough'], 0, 0) for l in looks])
            + f'int i = clamp((int)round(Which.x), 0, {len(looks) - 1});\n'
            'float4 r = Rest4; float2 n = r.xy * 2 - 1;\n'
            'Metal = ColorMetal[i].w * r.z; Rough = Rest[i].x * r.w; Coat = GlowCoat[i].w; CoatRough = Rest[i].y; Glow = GlowCoat[i].xyz;\n'
            'Normal = float3(n, sqrt(saturate(1 - dot(n, n))));\nreturn ColorMetal[i].xyz * Color3;')


def paint(dest, name, looks, color, rest):
    m = fresh('M_' + name, dest, ue.Material, ue.MaterialFactoryNew()); g = Graph(m)
    m.set_editor_property('two_sided', True); m.set_editor_property('used_with_nanite', True); m.set_editor_property('used_with_instanced_static_meshes', True)
    m.set_editor_property('shading_model', ue.MaterialShadingModel.MSM_CLEAR_COAT)
    which = g.node('TextureCoordinate', coordinate_index=1); uv = g.node('TextureCoordinate', coordinate_index=0)
    where = g.node('AppendVector'); g.link(uv, where, 'A'); g.link(g.mask(which, 'g'), where, 'B')
    def sample(tex, kind):
        s = g.node('TextureSampleParameter2DArray', parameter_name=tex.get_name(), texture=tex, sampler_type=kind); g.link(where, s, 'UVs' if 'UVs' in [str(n) for n in MEL.get_material_expression_input_names(s)] else 'Coordinates'); return s
    c, r = sample(color, ue.MaterialSamplerType.SAMPLERTYPE_COLOR), sample(rest, ue.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
    n = g.node('Custom', code=hlsl(looks), description='one paint', output_type=ue.CustomMaterialOutputType.CMOT_FLOAT3)
    def pin(x): i = ue.CustomInput(); i.set_editor_property('input_name', x); return i
    def way(x, k): o = ue.CustomOutput(); o.set_editor_property('output_name', x); o.set_editor_property('output_type', getattr(ue.CustomMaterialOutputType, KIND[k])); return o
    n.set_editor_property('inputs', [pin(x) for x in ('Which', 'Color3', 'Rest4')])
    n.set_editor_property('additional_outputs', [way(*o) for o in (('Metal', 1), ('Rough', 1), ('Coat', 1), ('CoatRough', 1), ('Glow', 3), ('Normal', 3))])
    g.link(which, n, 'Which'); g.link((c, 'RGB'), n, 'Color3'); g.link((r, 'RGBA'), n, 'Rest4')
    for a, b in (('return', 'BASE_COLOR'), ('Metal', 'METALLIC'), ('Rough', 'ROUGHNESS'), ('Coat', 'CUSTOM_DATA0'), ('CoatRough', 'CUSTOM_DATA1'), ('Glow', 'EMISSIVE_COLOR'), ('Normal', 'NORMAL')): g.out((n, a), b)
    MEL.recompile_material(m); return m


def build(name):
    src = os.path.join(CACHE, name + '-one'); dest = f'{ONE}/{name}'; info = json.load(open(os.path.join(src, 'looks.json')))
    TC = ue.TextureCompressionSettings
    look = paint(dest, name, info['looks'], pictures(src, dest, 'color', info['layers'], True, TC.TC_DEFAULT), pictures(src, dest, 'rest', info['layers'], False, TC.TC_BC7))
    for piece, mesh in import_meshes(name + '-one', dest).items():
        for i in range(len(mesh.static_materials)): mesh.set_material(i, look)
        SM.remove_collisions(mesh); nanite(mesh, os.environ.get('WB_ONE_NANITE', '1') == '1', True)
        say('one paint', name, piece, mesh.get_num_triangles(0), 'triangles', len(mesh.static_materials), 'materials')
    EAL.save_directory(dest, only_if_is_dirty=True, recursive=True)


def build_plants():
    """The same plants as Nanite pieces with one paint, so the picture needs no drawing order for them and they get simpler by themselves."""
    dest = f'{ONE}/Plants'
    for name, tree in (('M_Plant', False), ('M_Plant_Tree', True)):
        if EAL.does_asset_exist(f'{dest}/{name}'): EAL.delete_asset(f'{dest}/{name}')
        m = EAL.duplicate_asset(f'{MATS}/{name}', f'{dest}/{name}'); m.set_editor_property('used_with_nanite', True); MEL.recompile_material(m)
    for path in EAL.list_assets(PLANTS):
        n = path.split('/')[-1].split('.')[0]; old = EAL.load_asset(path)
        if not isinstance(old, ue.StaticMesh) or n.startswith('Scatter'): continue
        if EAL.does_asset_exist(f'{dest}/{n}'): EAL.delete_asset(f'{dest}/{n}')
        mesh = EAL.duplicate_asset(path, f'{dest}/{n}'); tree = old.get_material(0).get_name() == 'M_Plant_Tree'
        s = SM.get_nanite_settings(mesh); s.set_editor_property('enabled', True)
        s.set_editor_property('shape_preservation', ue.NaniteShapePreservation.PRESERVE_AREA)  # or thin leaves vanish in the distance
        s.set_editor_property('fallback_target', ue.NaniteFallbackTarget.PERCENT_TRIANGLES); s.set_editor_property('fallback_percent_triangles', 1.0)
        SM.set_nanite_settings(mesh, s, True)
        for i in range(len(mesh.static_materials)): mesh.set_material(i, EAL.load_asset(dest + ('/M_Plant_Tree' if tree else '/M_Plant')))
        say('plant', n, 'tree' if tree else '', mesh.get_num_triangles(0))
    EAL.save_directory(dest, only_if_is_dirty=True, recursive=True)


def build_tank():
    """The round's water tank as Nanite pieces, each of which costs no drawing order. Pieces with glass or water in them stay, because Nanite can't draw those."""
    dest = f'{ONE}/Tank'; seen = {}
    def for_nanite(look):
        """The same paint, allowed on Nanite models. The original isn't touched."""
        base = look.get_base_material()
        if base.get_editor_property('blend_mode') not in (ue.BlendMode.BLEND_OPAQUE, ue.BlendMode.BLEND_MASKED): return None
        if base.get_editor_property('used_with_nanite'): return look
        if look.get_path_name() not in seen:
            for of in (base, look):
                if of.get_path_name() in seen: continue
                to = f'{dest}/{of.get_name()}'
                if EAL.does_asset_exist(to): EAL.delete_asset(to)
                new = seen[of.get_path_name()] = EAL.duplicate_asset(of.get_path_name(), to)
                if of is base: new.set_editor_property('used_with_nanite', True); MEL.recompile_material(new)
                else: MEL.set_material_instance_parent(new, seen[base.get_path_name()]); MEL.update_material_instance(new)
        return seen[look.get_path_name()]
    made = stay = 0
    for path in EAL.list_assets('/Game/Art/Tank'):
        old = EAL.load_asset(path)
        if not isinstance(old, ue.StaticMesh): continue
        looks = [for_nanite(s.material_interface) if s.material_interface else None for s in old.static_materials]
        n = old.get_name(); to = f'{dest}/{n}'
        if EAL.does_asset_exist(to): EAL.delete_asset(to)
        if None in looks or not looks: stay += 1; say('tank stays', n, len(looks)); continue
        mesh = EAL.duplicate_asset(path, to)
        for i, l in enumerate(looks): mesh.set_material(i, l)
        nanite(mesh, True, True); made += 1; say('tank', n, mesh.get_num_triangles(0), 'triangles', len(looks), 'orders less')
    EAL.save_directory(dest, only_if_is_dirty=True, recursive=True); say('tank pieces', made, 'stay as they are', stay)


def build_ground():
    """M_Painted with 2 looks at the noise picture instead of 6, and only 1 far away. Every MI_ of the map gets a twin with the same numbers and the same surface for the wheels."""
    dest = f'{ONE}/Paint'; m = fresh('M_Painted', dest, ue.Material, ue.MaterialFactoryNew()); g = Graph(m)
    m.set_editor_property('used_with_instanced_static_meshes', True); m.set_editor_property('used_with_nanite', True); m.set_editor_property('tangent_space_normal', False)
    pos = g.node('WorldPosition'); normal = g.node('VertexNormalWS'); depth = g.node('PixelDepth')
    n = g.node('Custom', code=open(os.path.join(SHADERS, 'one_paint_ground.hlsl'), encoding='utf8').read(), description='one paint ground', output_type=ue.CustomMaterialOutputType.CMOT_FLOAT3)
    ins = dict(Pos=g.op('TruncateLWC', pos), N=normal, Depth=depth, Freq=g.scalar('Freq', 1), Mottle=g.scalar('Mottle', 1), Bump=g.scalar('Bump', .5), WetHeight=g.scalar('WetHeight', 0), Rough=g.scalar('Rough', .6),
               High=g.op('Subtract', g.mask(pos, 'b'), water_height(g)), Dye=dye(g), Noise=g.node('TextureObject', texture=EAL.load_asset(MATS + '/T_Noise'), sampler_type=ue.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR))
    def pin(x): i = ue.CustomInput(); i.set_editor_property('input_name', x); return i
    def way(x, k): o = ue.CustomOutput(); o.set_editor_property('output_name', x); o.set_editor_property('output_type', getattr(ue.CustomMaterialOutputType, KIND[k])); return o
    n.set_editor_property('inputs', [pin(x) for x in ins]); n.set_editor_property('additional_outputs', [way('Shine', 1), way('Tilt', 3)])
    for k, v in ins.items(): g.link(v, n, k)
    col = (n, 'return'); g.out(col, 'BASE_COLOR'); g.out((n, 'Shine'), 'ROUGHNESS'); g.out((n, 'Tilt'), 'NORMAL'); g.out(g.num(.3), 'SPECULAR')
    glow = g.node('Multiply'); g.link(col, glow, 'A'); g.link(g.scalar('Glow', 0), glow, 'B'); g.out(glow, 'EMISSIVE_COLOR')
    MEL.recompile_material(m); made = 0
    for path in EAL.list_assets(MATS):
        old = EAL.load_asset(path)
        if not isinstance(old, ue.MaterialInstanceConstant) or not old.parent or old.parent.get_name() != 'M_Painted' or old.get_base_material().get_editor_property('two_sided') : continue
        n2 = old.get_name()
        if EAL.does_asset_exist(f'{dest}/{n2}'): EAL.delete_asset(f'{dest}/{n2}')
        mi = EAL.duplicate_asset(path, f'{dest}/{n2}'); MEL.set_material_instance_parent(mi, m); MEL.update_material_instance(mi); made += 1
    EAL.save_directory(dest, only_if_is_dirty=True, recursive=True); say('ground paints', made)


for _name in filter(None, os.environ.get('WB_ONE', '').split(',')):
    try: dict(plants=build_plants, ground=build_ground, tank=build_tank).get(_name, lambda: build(_name))(); say('OK one paint', _name)
    except Exception: ue.log_error('WB: FAILED one paint ' + _name + '\n' + traceback.format_exc())
