"""Merged towers with one paint each, for MergedArt.cpp. Runs by itself inside the Unreal editor, after the merged towers have been imported (Import-Merged.ps1).

Every piece of a merged tower had up to eight paints, and each of them costs an order to the graphics card in every pass. Here they become one: the points carry the number of their paint, and the material
holds a small table with what the paint was. It looks into the same pictures as before, so nothing new has to be loaded. Glass keeps its own paint, because it is drawn after everything else.
The towers also get two lighter versions for far away. The old ones keep their triangles, but come sooner.
WB_MERGED=CarWash,SnowGlobe does only these. Writes Content/Data/merged_one.json; without that file the game draws the towers as before.
"""
import os
os.environ['WB_STAGES'] = 'nothing'  # only the helpers
import unreal as ue
_tools = os.path.join(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir()), 'Tools')
exec(compile(open(os.path.join(_tools, 'build_content.py'), encoding='utf8').read(), 'build_content.py', 'exec'))

ONE = '/Game/Art/Merged/One'
PICTURES, PAINTS = 5, 8  # the most that one tower has
# For each version: which old one it is made from, how much of it stays, what is too small to be seen from there (cm), how far labels come out (cm), pieces with how many triangles stay as they are, and from how many cm on it shows.
TOWER = [(0, 1, 0, 0, 0, 0), (1, 1, 0, 0, 0, 4000), (2, 1, 0, 0, 0, 7500), (2, .3, 15, 6, 14, 14000), (2, .1, 45, 12, 6, 23000)]
SMALL = [(0, 1, 0, 0, 0, 0), (1, 1, 0, 0, 0, 5200), (2, 1, 0, 0, 0, 11800)]  # what they send out keeps its versions

LOOK = '''
int i = clamp((int)(Which + 0.5), 0, 7);
float4 P[8] = { P0, P1, P2, P3, P4, P5, P6, P7 }, T[8] = { T0, T1, T2, T3, T4, T5, T6, T7 };
float2 dx = ddx(UV) * View.MaterialTextureDerivativeMultiply, dy = ddy(UV) * View.MaterialTextureDerivativeMultiply;
float3 C = 1; float2 S = 1;
int k = (int)(P[i].w + 0.5) - 1;
bool o = T[i].w > 0.5;
[branch] if (k == 0) { C = B0.SampleGrad(B0Sampler, UV, dx, dy).rgb; [branch] if (o) S = O0.SampleGrad(O0Sampler, UV, dx, dy).gb; }
else [branch] if (k == 1) { C = B1.SampleGrad(B0Sampler, UV, dx, dy).rgb; [branch] if (o) S = O1.SampleGrad(O0Sampler, UV, dx, dy).gb; }
else [branch] if (k == 2) { C = B2.SampleGrad(B0Sampler, UV, dx, dy).rgb; [branch] if (o) S = O2.SampleGrad(O0Sampler, UV, dx, dy).gb; }
else [branch] if (k == 3) { C = B3.SampleGrad(B0Sampler, UV, dx, dy).rgb; [branch] if (o) S = O3.SampleGrad(O0Sampler, UV, dx, dy).gb; }
else [branch] if (k == 4) { C = B4.SampleGrad(B0Sampler, UV, dx, dy).rgb; [branch] if (o) S = O4.SampleGrad(O0Sampler, UV, dx, dy).gb; }
Shine = float3(S * P[i].xy, P[i].z);
return C * T[i].rgb;
'''


def one_materials():
    """Like merged_materials in build_merged.py, only that the paint comes out of the table."""
    white, bones, out = EAL.load_asset('/Engine/EngineResources/WhiteSquareTexture'), EAL.load_asset('/Game/Art/Merged/merged_bones'), {}
    if not bones: raise RuntimeError('no merged_bones, run Import-Merged.ps1 first')
    for kind in ('M_MergedOne', 'M_MergedOneFar'):
        m = fresh(kind, MATS, ue.Material, ue.MaterialFactoryNew()); g = Graph(m)
        m.set_editor_property('used_with_instanced_static_meshes', True); m.set_editor_property('tangent_space_normal', False); m.set_editor_property('two_sided', True)
        per = lambda i: g.node('PerInstanceCustomData', data_index=i)
        tex = g.node('TextureObject', texture=bones, sampler_type=ue.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
        pos = g.node('TransformPosition', transform_source_type=ue.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_WORLD, transform_type=ue.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_INSTANCE)
        g.link(g.node('WorldPosition', world_position_shader_offset=ue.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS), pos)
        nor = g.node('Transform', transform_source_type=ue.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_WORLD, transform_type=ue.MaterialVectorCoordTransform.TRANSFORM_INSTANCE)
        g.link(g.node('VertexNormalWS'), nor)
        now = g.node('PreviousFrameSwitch'); g.link(per(0), now, 'Current Frame'); g.link(per(1), now, 'Previous Frame')
        much, last = g.node('TextureCoordinate', coordinate_index=2), g.node('TextureCoordinate', coordinate_index=3)
        # The last channel holds the paint's number now, so the third bone's share is what the other two leave.
        third = custom(g, 'return float2(L.x, saturate(1 - W.x - W.y));', [('W', much), ('L', last)], 2, 'Third')
        move = custom(g, BONES, [('Bones', tex), ('FrameA', per(2)), ('FrameB', now), ('Blend', per(3)), ('AB', g.node('TextureCoordinate', coordinate_index=1)), ('W', much), ('C', third), ('Pos', pos), ('Normal', nor)], 3, 'Bones', [('Turned', 3)])
        back = lambda src: (lambda t: (g.link(src, t), t)[1])(g.node('Transform', transform_source_type=ue.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_INSTANCE, transform_type=ue.MaterialVectorCoordTransform.TRANSFORM_WORLD))
        g.out(back((move, 'return')), 'WORLD_POSITION_OFFSET')
        through = g.node('VertexInterpolator'); g.link(back((move, 'Turned')), through); g.out(g.op('Normalize', through), 'NORMAL')

        # The number is the same for all three corners of a triangle.
        given = [('UV', g.node('TextureCoordinate')), ('Which', g.mask(last, 'g'))]
        for i in range(PICTURES):
            given.append((f'B{i}', g.node('TextureObjectParameter', parameter_name=f'Base{i}', texture=white)))
            given.append((f'O{i}', g.node('TextureObjectParameter', parameter_name=f'ORM{i}', texture=plain_white(), sampler_type=ue.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)))
        full = lambda node: (node, 'RGBA')
        for i in range(PAINTS): given += [(f'P{i}', full(g.vector(f'Paint{i}', (.5, 0, 0, 0)))), (f'T{i}', full(g.vector(f'Tint{i}', (1, 1, 1, 0))))]
        look = custom(g, LOOK, given, 3, 'Look', [('Shine', 3)])
        flash, fade, shine = per(4), per(5), (look, 'Shine')
        col = g.lerp((look, 'return'), g.node('Constant3Vector', constant=ue.LinearColor(1, 1, 1)), g.mul(flash, g.num(.7)))
        g.out(col, 'BASE_COLOR'); g.out(g.mask(shine, 'r'), 'ROUGHNESS'); g.out(g.mask(shine, 'g'), 'METALLIC'); g.out(g.num(.4), 'SPECULAR')
        g.out(g.mul(col, g.add(g.mask(shine, 'b'), g.mul(flash, g.num(1.2)))), 'EMISSIVE_COLOR')
        if kind == 'M_MergedOne':
            m.set_editor_property('blend_mode', ue.BlendMode.BLEND_MASKED)
            g.out(near_fade(g, 170, 230, fade), 'OPACITY_MASK')  # the camera follows the car through the towers
        MEL.recompile_material(m); out[kind] = m
    return out


def paint_of(mi):
    num, pic = lambda k: MEL.get_material_instance_scalar_parameter_value(mi, k), lambda k: MEL.get_material_instance_texture_parameter_value(mi, k)
    c, plain = MEL.get_material_instance_vector_parameter_value(mi, 'Tint'), lambda t: not t or t.get_name() in ('WhiteSquareTexture', 'T_White')
    return dict(base=None if plain(pic('Base')) else pic('Base'), orm=None if plain(pic('ORM')) else pic('ORM'), rough=num('Rough'), metal=num('Metal'), glow=num('Glow'), tint=(c.r, c.g, c.b))


def materials_of(mesh):
    return [mesh.get_material(i) for i in range(len(mesh.get_editor_property('static_materials')))]


def join_model(name, model, kinds):
    old = {(p['lod'], p['aim']): EAL.load_asset(p['mesh'].split('.')[0]) for p in model['pieces']}
    plain, glass = {}, {}  # by the name without what says near or far
    short = lambda mi: re.sub(r'^MI_GF?_', '', mi.get_name())
    for (k, _), mesh in sorted(old.items()):
        for mi in materials_of(mesh):
            (glass if mi.get_base_material().get_name() == 'M_MergedGlass' else plain).setdefault(short(mi), mi)
    if len(plain) < 2 and not model['solid']: return None  # nothing to win
    order = sorted(plain); paints = [paint_of(plain[n]) for n in order]
    pics = {}
    for p in paints:
        if p['base']: pics.setdefault(p['base'].get_path_name(), []).append(p)
    if len(pics) > PICTURES or len(paints) > PAINTS: raise RuntimeError(f'{name}: {len(pics)} pictures and {len(paints)} paints, more than the material holds')
    mine = {}
    for kind, parent in kinds.items():
        mi = fresh(f'MI_One_{name}{"Far" if kind.endswith("Far") else ""}', ONE, ue.MaterialInstanceConstant, ue.MaterialInstanceConstantFactoryNew())
        MEL.clear_all_material_instance_parameters(mi); MEL.set_material_instance_parent(mi, parent)
        for i, (path, users) in enumerate(pics.items()):
            orms = {p['orm'].get_path_name(): p['orm'] for p in users if p['orm']}
            if len(orms) > 1: raise RuntimeError(f'{name}: two shine pictures for {path}')
            MEL.set_material_instance_texture_parameter_value(mi, f'Base{i}', users[0]['base'])
            if orms: MEL.set_material_instance_texture_parameter_value(mi, f'ORM{i}', next(iter(orms.values())))
        for i, p in enumerate(paints):
            pic = 1 + list(pics).index(p['base'].get_path_name()) if p['base'] else 0
            MEL.set_material_instance_vector_parameter_value(mi, f'Paint{i}', ue.LinearColor(p['rough'], p['metal'], p['glow'], pic))
            MEL.set_material_instance_vector_parameter_value(mi, f'Tint{i}', ue.LinearColor(*p['tint'], 1 if p['orm'] else 0))
        MEL.update_material_instance(mi); EAL.save_loaded_asset(mi); mine[kind] = mi
    most = max(k for k, _ in old); steps = (TOWER if model['solid'] and most == 2 else SMALL)
    steps = [s for s in steps if s[0] <= most]
    pieces, counts = [], []
    for step, (src, keep, small, lift, simple, _) in enumerate(steps):
        total = 0
        for aim in (False, True):
            mesh = old.get((src, aim))
            if not mesh: continue
            see = sorted({short(mi) for mi in materials_of(mesh) if short(mi) in glass})
            slots = [dict(name='Paint', material=mine['M_MergedOneFar' if step else 'M_MergedOne'].get_path_name())] + [dict(name=n, material=glass[n].get_path_name()) for n in see]
            table = {mi.get_name(): dict(slot=1 + see.index(short(mi)), paint=-1) if short(mi) in see else dict(slot=0, paint=order.index(short(mi))) for mi in materials_of(mesh)}
            label = f'{name}{"_Aim" if aim else ""}_One{step}'; full = f'{ONE}/{label}'
            into = EAL.load_asset(full) if EAL.does_asset_exist(full) else TOOLS.create_asset(label, ONE, ue.StaticMesh, None)
            tris = ue.TowerSkinTools.join_merged(into, json.dumps(dict(mesh=mesh.get_path_name(), paints=table, slots=slots, keep=keep, small=small, lift=lift, simple=simple)))
            if not tris: raise RuntimeError(f'{label}: not joined')
            EAL.save_loaded_asset(into); total += tris
            pieces.append(dict(mesh=f'{full}.{label}', lod=step, aim=aim))
        counts.append(total)
    say('merged one', name, len(paints), 'paints,', len(pics), 'pictures,', len(glass), 'glass, triangles', '/'.join(map(str, counts)))
    # What a lamp needs to change its glow while playing: its line in the table and the numbers next to the glow.
    lamps = {n: [i, p['rough'], p['metal'], 1 + list(pics).index(p['base'].get_path_name()) if p['base'] else 0] for i, (n, p) in enumerate(zip(order, paints))}
    return dict(pieces=pieces, **{'from': [s[5] for s in steps]}, lamps=lamps)


def make_one():
    kinds = one_materials(); file = os.path.join(DATA, 'merged_one.json')
    models = json.load(open(os.path.join(DATA, 'merged.json')))['models']
    only = [t for t in os.environ.get('WB_MERGED', '').split(',') if t]
    out = json.load(open(file)) if only and os.path.exists(file) else {}
    for name, model in models.items():
        if only and name not in only: continue
        done_one = join_model(name, model, kinds)
        if done_one: out[name] = done_one
    with open(file, 'w', newline='\n') as f: json.dump(out, f, separators=(',', ':'))
    say(len(out), 'models with one paint')


try:
    make_one(); EAL.save_directory(MATS, only_if_is_dirty=True, recursive=True); say('OK', 'merged one')
except Exception:
    ue.log_error('WB: FAILED merged one\n' + traceback.format_exc())
