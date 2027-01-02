"""Whole towers as one mesh each, for TowerSkin.cpp. Runs by itself inside the Unreal editor, after the towers have been imported.

Takes the parts of each tower as they are in the game and joins the ones a finished tower shows. What was a paint of its own becomes numbers in the points, so one material per picture is enough. Parts with glass stay on their own: what is behind what can only be sorted from part to part.
WB_SKINS=Bank,Decoy does only these towers, WB_SKINS=paints only the paint of all.
"""
import os
os.environ['WB_STAGES'] = 'nothing'  # only the helpers
import unreal as ue
_tools = os.path.join(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir()), 'Tools')
exec(compile(open(os.path.join(_tools, 'build_content.py'), encoding='utf8').read(), 'build_content.py', 'exec'))

SKINS = '/Game/Art/TowerSkins'
LOOKS = ('62', '26')  # the two finished ways
# Ways in between that neither of them covers well. Everything else uses the mesh that fits best, and what's missing there stays a part of its own. Together these leave a fifth of the single parts.
BETWEEN = {'Bank': '25 22 52', 'Decoy': '41 40', 'Freezer': '25 42', 'GiantFan': '52 13 12', 'HermitCrab': '25 50 52 22', 'LifeguardPost': '52', 'Lighthouse': '32 15 52 02', 'LightningTower': '23 12 42',
           'MaxVolume': '40 21', 'RampTower': '21', 'ShirtCannon': '41 15', 'Signpost': '25 52', 'UrchinNursery': '51 24 60', 'WaterCannon': '24 51', 'Whirlpool': '15'}
# These two say what they show by module instead of by 'when', see CannonModules and FreezerModules in TowerActor.cpp.
MODULES = {'WaterCannon': {'62': '01 02 RT F2 F3 F5 F6 P2 PR', '26': '01 02 RT P2 P3 PH P6 F2 FR6',
                           '24': '01 02 RT F2 P2 P3 PF P35 PH P4 FR', '51': '01 02 RT F2 F3 F35 F4 F5 FW PR'},
           'Freezer': {'62': 'Core Bill B1 B2 B4 B5 B6 E1 E2', '26': 'Core Cap B1 Gust B2 E1 E2 E4 E5 E6',
                       '25': 'Core Cap Gust B1 B2 E1 E2 E3 E4 E5', '42': 'Core Cap Bill Gust B1 B2 B3 Load B4 E1 E2'}}
# The versions for near, and from 25, 65, 120 and 200 m on: how many triangles stay where a tower has no lighter version of its own, what is too small to be seen from there (cm), how far labels come out (cm),
# pieces with how many triangles stay as they are (labels with three times as many), and how many a part keeps at least.
STEPS = [dict(zip(('keep', 'small', 'lift', 'simple', 'least'), s)) for s in ((1, 0, 0, 0, 0), (.45, 0, 4, 60, 160), (.2, 0, 8, 60, 80), (.08, 8, 12, 40, 32), (.02, 16, 16, 20, 16))]

LAMPS = {'Bank': .3, 'WaterCannon': 100}

MOVE = '''
int x = (int)(Part.x + 0.5) * 3, y = (int)(Row + 0.5);
float4 X = Poses.Load(int3(x, y, 0)), Y = Poses.Load(int3(x + 1, y, 0)), Z = Poses.Load(int3(x + 2, y, 0));
Turned = float3(dot(cross(Y.xyz, Z.xyz), Normal), dot(cross(Z.xyz, X.xyz), Normal), dot(cross(X.xyz, Y.xyz), Normal));
return float3(dot(X, float4(Pos, 1)), dot(Y, float4(Pos, 1)), dot(Z, float4(Pos, 1))) - Pos;
'''


def skin_material():
    white = EAL.load_asset('/Engine/EngineResources/WhiteSquareTexture')
    m = fresh('M_TowerSkin', MATS, ue.Material, ue.MaterialFactoryNew()); g = Graph(m)
    m.set_editor_property('used_with_instanced_static_meshes', True); m.set_editor_property('tangent_space_normal', False)
    tex = g.node('TextureObjectParameter', parameter_name='Poses', texture=plain_white(), sampler_type=ue.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
    pos = g.node('TransformPosition', transform_source_type=ue.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_WORLD, transform_type=ue.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_INSTANCE)
    g.link(g.node('WorldPosition', world_position_shader_offset=ue.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS), pos)
    nor = g.node('Transform', transform_source_type=ue.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_WORLD, transform_type=ue.MaterialVectorCoordTransform.TRANSFORM_INSTANCE)
    g.link(g.node('VertexNormalWS'), nor)
    # Two lines per tower: now, and one frame before.
    line = g.mul(g.node('PerInstanceCustomData', data_index=0), g.num(2)); row = g.node('PreviousFrameSwitch')
    g.link(line, row, 'Current Frame'); g.link(g.add(line, g.num(1)), row, 'Previous Frame')
    part, paint = g.node('TextureCoordinate', coordinate_index=1), g.node('TextureCoordinate', coordinate_index=2)
    move = custom(g, MOVE, [('Poses', tex), ('Row', row), ('Part', part), ('Pos', pos), ('Normal', nor)], 3, 'Poses', [('Turned', 3)])
    back = lambda src: (lambda t: (g.link(src, t), t)[1])(g.node('Transform', transform_source_type=ue.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_INSTANCE, transform_type=ue.MaterialVectorCoordTransform.TRANSFORM_WORLD))
    g.out(back((move, 'return')), 'WORLD_POSITION_OFFSET')
    through = g.node('VertexInterpolator'); g.link(back((move, 'Turned')), through)
    g.out(g.mul(g.op('Normalize', through), g.node('TwoSidedSign')), 'NORMAL')

    base = g.node('TextureSampleParameter2D', parameter_name='Base', texture=white)
    orm = g.node('TextureSampleParameter2D', parameter_name='ORM', texture=plain_white(), sampler_type=ue.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
    dyed = g.node('VertexColor')
    tint = custom(g, 'return C <= 0.04045 ? C / 12.92 : pow(max((C + 0.055) / 1.055, 0), 2.4);', [('C', (dyed, ''))], 3, 'Tint')
    col = g.mul(custom(g, 'return P.y >= 2 ? 1 : Base;', [('P', paint), ('Base', (base, 'RGB'))], 3, 'Picture'), tint)
    # Tower defense gives each kind its own colour. Lamps and everything that shines keep theirs, and one part may get another one.
    dressed = g.mul(col, custom(g, 'return Part.y > Lamps ? 1 : abs(Part.x - One.a) < 0.5 ? One.rgb : All;', [('Part', part), ('Lamps', g.scalar('DyeLamps', .01)), ('All', g.vector('Dye', (1, 1, 1, 1))), ('One', (g.vector('DyeOne', (1, 1, 1, -1)), 'RGBA'))], 3, 'Dye'))
    shine = custom(g, 'float v = P.y >= 2 ? P.y - 2 : P.y, o = step(1, v), metal = saturate((v - o - 0.25) * 2); return lerp(float2(1, 1), ORM.gb, o) * float2(P.x, metal);', [('P', paint), ('ORM', (orm, 'RGB'))], 2, 'Shine')
    g.out(dressed, 'BASE_COLOR'); g.out(g.mask(shine, 'r'), 'ROUGHNESS'); g.out(g.mask(shine, 'g'), 'METALLIC'); g.out(g.num(.4), 'SPECULAR')
    g.out(g.mul(col, g.mask(part, 'g')), 'EMISSIVE_COLOR')
    MEL.recompile_material(m)
    return m


def lamps(mi, tower):
    """From which glow on a paint is a lamp and is never dyed. The clam's pearl and everything on the water cannon only shimmer."""
    if tower in LAMPS: MEL.set_material_instance_scalar_parameter_value(mi, 'DyeLamps', LAMPS[tower])


def repaint():
    """WB_SKINS=paints: the paint anew, and the joined meshes stay as they are. Takes a minute. Run build_tower_fade.py after it, for the see-through copy."""
    mat = skin_material(); EAL.save_loaded_asset(mat)
    for path in EAL.list_assets(SKINS, False):
        mi = EAL.load_asset(path)
        if not isinstance(mi, ue.MaterialInstanceConstant): continue
        MEL.set_material_instance_parent(mi, mat); lamps(mi, mi.get_name().split('_')[2]); MEL.update_material_instance(mi); EAL.save_loaded_asset(mi)
        say('skin paint', mi.get_name())


def paint_of(mi):
    num, pic = lambda k: MEL.get_material_instance_scalar_parameter_value(mi, k), lambda k: MEL.get_material_instance_texture_parameter_value(mi, k)
    c, over = MEL.get_material_instance_vector_parameter_value(mi, 'Tint'), mi.get_editor_property('base_property_overrides')
    return dict(base=pic('Base'), orm=pic('ORM'), two=bool(over.get_editor_property('override_two_sided') and over.get_editor_property('two_sided')),
                rough=num('Rough'), metal=num('Metal'), glow=num('Glow'), tint=[c.r, c.g, c.b])


def has_glass(mesh):
    return any(mesh.get_material(i).get_base_material().get_name() == 'M_AtlasGlass' for i in range(len(mesh.get_editor_property('static_materials'))))


def join_tower(tower, parts, mat):
    mesh_of = {p['name']: EAL.load_asset(f'/Game/Art/Towers/{tower}/{p["name"]}') for p in parts}
    mesh_of = {n: m if m and not has_glass(m) else None for n, m in mesh_of.items()}
    paints = {}
    for mesh in mesh_of.values():
        for i in range(len(mesh.get_editor_property('static_materials')) if mesh else 0):
            mi = mesh.get_material(i); paints[mi.get_name()] = paint_of(mi)
    # One material per picture. A paint without a picture of its own goes along with any other.
    plain = lambda t: not t or t.get_name() in ('WhiteSquareTexture', 'T_White')
    slots = []
    for pic in sorted({p['base'].get_path_name() for p in paints.values() if not plain(p['base'])}) or ['']:
        use = [p for p in paints.values() if not plain(p['base']) and p['base'].get_path_name() == pic]
        orms = sorted({p['orm'].get_path_name() for p in use if not plain(p['orm'])})
        if len(orms) > 1: raise RuntimeError(f'{tower}: two shine pictures for {pic}')
        slots.append(dict(base=pic, orm=orms[0] if orms else '', two=any(p['two'] for p in use or paints.values())))
    for i, s in enumerate(slots):
        s['name'] = f'Paint{i}'
        mi = fresh(f'MI_Skin_{tower}_{s["name"]}', SKINS, ue.MaterialInstanceConstant, ue.MaterialInstanceConstantFactoryNew())
        MEL.set_material_instance_parent(mi, mat)
        for k in ('base', 'orm'):
            if s[k]: MEL.set_material_instance_texture_parameter_value(mi, 'Base' if k == 'base' else 'ORM', EAL.load_asset(s[k].split('.')[0]))
        over = mi.get_editor_property('base_property_overrides'); over.set_editor_property('override_two_sided', True); over.set_editor_property('two_sided', s['two'])
        mi.set_editor_property('base_property_overrides', over); lamps(mi, tower); MEL.update_material_instance(mi); EAL.save_loaded_asset(mi)
        s['material'] = mi.get_path_name()
    def slot(p):
        return next(i for i, s in enumerate(slots) if plain(p['base']) or s['base'] == p['base'].get_path_name())
    spec = {n: dict(slot=slot(p), rough=p['rough'], metal=p['metal'], glow=p['glow'], tint=p['tint'], orm=not plain(p['orm']), flat=plain(p['base'])) for n, p in paints.items()}

    out = []
    for look in (*LOOKS, *BETWEEN.get(tower, '').split()):
        mine = [(i, p) for i, p in enumerate(parts) if mesh_of[p['name']] and (look in p['when'] if 'when' in p else p['module'] in MODULES[tower][look].split())]
        if not mine or any(o['parts'] == [i for i, _ in mine] for o in out): continue
        # Where the parts are at rest, with room for arms that swing.
        lo, hi = [1e9] * 3, [-1e9] * 3
        for i, p in mine:
            b, q = mesh_of[p['name']].get_bounds(), p
            at, seen = ue.Vector(0, 0, 0), 0
            while q:
                at += ue.Vector(*q['pivot']); q = next((o for o in parts if o['name'] == q.get('parent')), None); seen += 1
                if seen > 60: raise RuntimeError(f'{tower}: parents go round in circles')
            r = b.sphere_radius + b.origin.length()
            for k, v in enumerate((at.x, at.y, at.z)): lo[k] = min(lo[k], v - r); hi[k] = max(hi[k], v + r)
        name = f'SM_{tower}_{look}'; full = f'{SKINS}/{name}'
        mesh = EAL.load_asset(full) if EAL.does_asset_exist(full) else ue.AssetToolsHelpers.get_asset_tools().create_asset(name, SKINS, ue.StaticMesh, None)
        tris = ue.TowerSkinTools.join(mesh, json.dumps(dict(parts=[dict(mesh=mesh_of[p['name']].get_path_name(), index=i) for i, p in mine], paints=spec,
                                                            slots=[dict(name=s['name'], material=s['material']) for s in slots], steps=STEPS, reach=lo + hi)))
        if len(tris) != len(STEPS): raise RuntimeError(f'{tower} {look}: not joined')
        EAL.save_loaded_asset(mesh)
        out.append(dict(mesh=f'{full}.{name}', parts=[i for i, _ in mine]))
        say('skin', tower, look, len(mine), 'parts,', len(slots), 'materials, triangles', '/'.join(str(t) for t in tris))
    return out


def make_skins():
    mat = skin_material()
    towers = json.load(open(os.path.join(DATA, 'tower_parts.json'))); file = os.path.join(DATA, 'tower_skins.json')
    only = [t for t in os.environ.get('WB_SKINS', '').split(',') if t]
    done_already = json.load(open(file)) if only and os.path.exists(file) else {}
    for tower, parts in towers.items():
        if only and tower not in only: continue
        done_already[tower] = join_tower(tower, [p for p in parts if 'solid' not in p], mat)
    with open(file, 'w', newline='\n') as f: json.dump(done_already, f)


try:
    (repaint if os.environ.get('WB_SKINS') == 'paints' else make_skins)(); EAL.save_directory(MATS, only_if_is_dirty=True, recursive=True); say('OK', 'tower skins')
except Exception:
    ue.log_error('WB: FAILED tower skins\n' + traceback.format_exc())
