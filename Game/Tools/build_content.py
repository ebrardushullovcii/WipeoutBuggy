"""Rebuilds everything under /Game/Art and /Game/Maps from ArtCache. Run by Import-Art.ps1 inside the Unreal editor.

Stages (environment variable WB_STAGES, comma separated): materials, car, driver, meshes, crowd, round, screens, sounds, map
Imported assets are never edited by hand: change this script or map_settings.json and run it again.
"""
import hashlib, json, math, os, re, traceback
import unreal as ue

ROOT = ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir())
CACHE = os.path.join(ROOT, 'ArtCache')
STAGES = os.environ.get('WB_STAGES', 'materials,car,driver,meshes,map').split(',')
SETTINGS = json.load(open(os.path.join(ROOT, 'Tools', 'map_settings.json'), encoding='utf8'))
EAL, MEL = ue.EditorAssetLibrary, ue.MaterialEditingLibrary
TOOLS = ue.AssetToolsHelpers.get_asset_tools()
SM = ue.get_editor_subsystem(ue.StaticMeshEditorSubsystem)
MATS, CAR, DRIVER, MESH = '/Game/Art/Materials', '/Game/Art/Car', '/Game/Art/Driver', '/Game/Art/Map'


def say(*a): ue.log('WB: ' + ' '.join(str(x) for x in a))


# ---------------------------------------------------------------- materials
def fresh(name, path, cls, factory):
    full = f'{path}/{name}'
    if EAL.does_asset_exist(full):
        a = EAL.load_asset(full)
        if isinstance(a, ue.Material): MEL.delete_all_material_expressions(a)
        return a
    return TOOLS.create_asset(name, path, cls, factory)


class Graph:
    """A few shortcuts for wiring material nodes in code."""
    def __init__(self, mat): self.m, self.y = mat, 0
    def node(self, cls, **props):
        self.y += 90
        e = MEL.create_material_expression(self.m, getattr(ue, 'MaterialExpression' + cls), -900, self.y)
        for k, v in props.items(): e.set_editor_property(k, v)
        return e
    def link(self, a, b, pin='', out=''):
        if isinstance(a, tuple): a, out = a
        if not MEL.connect_material_expressions(a, out, b, pin): raise RuntimeError(f'link {a.get_name()}.{out} -> {b.get_name()}.{pin}')
    def op(self, cls, a, b=None, **props):
        e = self.node(cls, **props)
        pins = [str(n) for n in MEL.get_material_expression_input_names(e)]
        self.link(a, e, pins[0] if b is not None else '')
        if b is not None: self.link(b, e, pins[1])
        return e
    def num(self, v): return self.node('Constant', r=float(v))
    def scalar(self, name, v): return self.node('ScalarParameter', parameter_name=name, default_value=float(v))
    def vector(self, name, c): return self.node('VectorParameter', parameter_name=name, default_value=ue.LinearColor(*c))
    def mul(self, a, b): return self.op('Multiply', a, b)
    def add(self, a, b): return self.op('Add', a, b)
    def lerp(self, a, b, t):
        e = self.node('LinearInterpolate'); self.link(a, e, 'A'); self.link(b, e, 'B'); self.link(t, e, 'Alpha'); return e
    def mask(self, src, chans):
        e = self.node('ComponentMask', **{c: c in chans for c in 'rgba'}); self.link(src, e); return e
    def out(self, a, prop, pin=''):
        if isinstance(a, tuple): a, pin = a
        if not MEL.connect_material_property(a, pin, getattr(ue.MaterialProperty, 'MP_' + prop)): raise RuntimeError('output ' + prop)


def dye(g):
    """Painted vertex colour, turned back into linear light."""
    v = g.node('VertexColor')
    return g.op('Power', (v, ''), g.scalar('DyeGamma', SETTINGS['look']['dye_gamma']))


def noise(g, freq, flow=None):
    """The shared noise, projected from the three axes so it never stretches. 8 cells per tile."""
    tex = EAL.load_asset(MATS + '/T_Noise')
    pos = g.mul(g.node('WorldPosition'), g.op('Divide', freq, g.num(800.0)))
    if flow is not None: pos = g.add(pos, flow)
    n = g.op('Abs', g.node('VertexNormalWS'))
    sharp = g.op('Power', n, g.num(4))
    total = g.op('DotProduct', sharp, g.node('Constant3Vector', constant=ue.LinearColor(1, 1, 1)))
    w = g.op('Divide', sharp, total)
    parts = []
    for uv, ch in (('gb', 'r'), ('rb', 'g'), ('rg', 'b')):
        s = g.node('TextureSample', texture=tex, sampler_type=ue.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
        g.link(g.mask(pos, uv), s, 'UVs')
        parts.append(g.mul((s, 'RGB'), g.mask(w, ch)))
    return g.add(g.add(parts[0], parts[1]), parts[2])


def ramp(g, n, low):
    """Blender's colour ramp between 0.31 and 0.69."""
    t = g.op('Saturate', g.op('Divide', g.op('Subtract', g.mask(n, 'r'), g.num(.31)), g.num(.38)))
    return g.lerp(g.num(low), g.num(1), t)


def near_fade(g, start=220, over=330, times=None):
    """Leaves right in front of the camera dissolve, so they never hide the car."""
    d = g.node('PixelDepth')
    f = g.op('Saturate', g.op('Divide', g.op('Subtract', d, g.num(start)), g.num(over)))
    if times is not None: f = g.mul(f, times)
    fn = g.node('MaterialFunctionCall')
    fn.set_editor_property('material_function', EAL.load_asset('/Engine/Functions/Engine_MaterialFunctions02/Utility/DitherTemporalAA'))
    g.link(f, fn, 'Alpha Threshold')
    return fn


def make_materials():
    task = ue.AssetImportTask()
    for k, v in dict(filename=os.path.join(CACHE, 'noise.png'), destination_path=MATS, destination_name='T_Noise', automated=True, replace_existing=True, save=False).items():
        task.set_editor_property(k, v)
    TOOLS.import_asset_tasks([task])
    t = EAL.load_asset(MATS + '/T_Noise')
    t.set_editor_property('srgb', False)
    t.set_editor_property('compression_settings', ue.TextureCompressionSettings.TC_VECTOR_DISPLACEMENTMAP)

    # Painted: rocks, wood, enamel, soil, foliage. Differences are parameters.
    for name, leafy in (('M_Painted', False), ('M_Leaf', True)):
        m = fresh(name, MATS, ue.Material, ue.MaterialFactoryNew()); g = Graph(m)
        m.set_editor_property('two_sided', leafy)
        m.set_editor_property('used_with_instanced_static_meshes', True)
        m.set_editor_property('used_with_nanite', True)
        col = dye(g)
        if leafy:
            m.set_editor_property('blend_mode', ue.BlendMode.BLEND_MASKED)
            g.out(near_fade(g), 'OPACITY_MASK', 'Result')
        else:
            f = g.scalar('Freq', 1); a, b = noise(g, f), noise(g, g.mul(f, g.num(16)))
            use = g.scalar('Mottle', 1)
            shade = g.mul(ramp(g, a, .55), ramp(g, b, .71))
            col = g.mul(col, g.lerp(g.num(1), shade, use))
            # Small bumps from the fine noise, faded out with distance so the ground stays calm.
            tilt = g.op('Subtract', (b, ''), g.num(.5))
            v = g.node('AppendVector'); g.link(g.mask(tilt, 'g'), v, 'A'); g.link(g.mask(tilt, 'b'), v, 'B')
            v3 = g.node('AppendVector'); g.link(v, v3, 'A'); g.link(g.num(0), v3, 'B')
            near = g.op('Saturate', g.op('Divide', g.num(1800), g.node('PixelDepth')))
            bump = g.mul(g.mul(v3, g.scalar('Bump', .5)), near)
            m.set_editor_property('tangent_space_normal', False)
            g.out(g.op('Normalize', g.add(g.node('VertexNormalWS'), bump)), 'NORMAL')
        g.out(col, 'BASE_COLOR')
        g.out(g.scalar('Rough', .6), 'ROUGHNESS')
        g.out(g.num(.3), 'SPECULAR')
        g.out(g.mul(col, g.scalar('Glow', 0)), 'EMISSIVE_COLOR')
        MEL.recompile_material(m)

    # Water: painted colour, drifting ripples and a little sparkle.
    m = fresh('M_Water', MATS, ue.Material, ue.MaterialFactoryNew()); g = Graph(m)
    m.set_editor_property('used_with_nanite', True)
    m.set_editor_property('tangent_space_normal', False)
    time = g.node('Time')
    drift = lambda x, y: g.mul(time, g.node('Constant3Vector', constant=ue.LinearColor(x, y, 0)))
    a, b = noise(g, g.num(.24), drift(.006, .010)), noise(g, g.num(2.4), drift(-.05, .035))
    c = noise(g, g.num(5.5), drift(.07, .05))
    col = g.mul(dye(g), g.mul(ramp(g, a, .62), ramp(g, b, .8)))
    tilt = g.op('Subtract', g.mul(g.add(b, c), g.num(.5)), g.num(.5))
    v = g.node('AppendVector'); g.link(g.mask(tilt, 'g'), v, 'A'); g.link(g.mask(tilt, 'b'), v, 'B')
    v3 = g.node('AppendVector'); g.link(v, v3, 'A'); g.link(g.num(0), v3, 'B')
    far = g.op('Saturate', g.op('Divide', g.num(4000), g.node('PixelDepth')))
    g.out(g.op('Normalize', g.add(g.node('VertexNormalWS'), g.mul(g.mul(v3, g.num(.9)), far))), 'NORMAL')
    g.out(col, 'BASE_COLOR'); g.out(g.num(.22), 'ROUGHNESS'); g.out(g.num(.35), 'SPECULAR')
    g.out(g.mul(col, g.scalar('Glow', .28)), 'EMISSIVE_COLOR')
    MEL.recompile_material(m)

    # Falling water: the painted falls with bands sliding down them.
    m = fresh('M_Falls', MATS, ue.Material, ue.MaterialFactoryNew()); g = Graph(m)
    m.set_editor_property('two_sided', True); m.set_editor_property('used_with_nanite', True)
    m.set_editor_property('blend_mode', ue.BlendMode.BLEND_MASKED)
    g.out(near_fade(g, 500, 700), 'OPACITY_MASK', 'Result')
    n = noise(g, g.num(.9), g.mul(g.node('Time'), g.node('Constant3Vector', constant=ue.LinearColor(0, 0, .55))))
    col = g.mul(dye(g), ramp(g, n, .74))
    g.out(col, 'BASE_COLOR'); g.out(g.num(.37), 'ROUGHNESS'); g.out(g.mul(col, g.scalar('Glow', .53)), 'EMISSIVE_COLOR')
    MEL.recompile_material(m)

    # Dust, spray and flames, coloured per piece.
    m = fresh('M_Puff', MATS, ue.Material, ue.MaterialFactoryNew()); g = Graph(m)
    m.set_editor_property('used_with_instanced_static_meshes', True)
    d3 = g.node('PerInstanceCustomData3Vector', data_index=0); d1 = g.node('PerInstanceCustomData', data_index=3)
    m.set_editor_property('blend_mode', ue.BlendMode.BLEND_MASKED)
    g.out(near_fade(g, 250, 350, g.node('PerInstanceCustomData', data_index=4)), 'OPACITY_MASK', 'Result')
    g.out(d3, 'BASE_COLOR'); g.out(g.num(.8), 'ROUGHNESS'); g.out(g.num(.1), 'SPECULAR')
    g.out(g.mul(d3, d1), 'EMISSIVE_COLOR')
    MEL.recompile_material(m)

    # Sky: the same two colours as the Blender world.
    m = fresh('M_Sky', MATS, ue.Material, ue.MaterialFactoryNew()); g = Graph(m)
    m.set_editor_property('shading_model', ue.MaterialShadingModel.MSM_UNLIT); m.set_editor_property('two_sided', True)
    m.set_editor_property('is_sky', True)
    up = g.op('Saturate', g.mask(g.op('Normalize', g.node('WorldPosition')), 'b'))
    k = g.op('Power', up, g.num(SETTINGS['look']['sky_power']))
    g.out(g.lerp(g.vector('Horizon', SETTINGS['look']['sky_horizon'] + [1]), g.vector('Top', SETTINGS['look']['sky_top'] + [1]), k), 'EMISSIVE_COLOR')
    MEL.recompile_material(m)

    for i, s in enumerate(('Dirt', 'Grass', 'Sand', 'Mud', 'Wood')):
        p = fresh('PM_' + s, MATS, ue.PhysicalMaterial, ue.PhysicalMaterialFactoryNew())
        p.set_editor_property('surface_type', getattr(ue.PhysicalSurface, f'SURFACE_TYPE{i + 1}'))
        p.set_editor_property('friction', .5)

    shaders = json.load(open(os.path.join(CACHE, 'map', 'layout.json'), encoding='utf8'))['shaders']
    for name, s in shaders.items():
        low = name.lower()
        parent = ('M_Water' if 'ripples' in low else 'M_Falls' if 'ice' in low else
                  'M_Leaf' if 'canopy' in low else 'M_Painted')
        surf = name.split('_')[1] if name.startswith('Ground_') else 'Wood' if 'cedar' in low else 'Dirt'
        # Each road has its own copy of the soil material, so those come out as Ground_Dirt.001 and so on.
        mi = fresh('MI_' + clean(name), MATS, ue.MaterialInstanceConstant, ue.MaterialInstanceConstantFactoryNew())
        MEL.set_material_instance_parent(mi, EAL.load_asset(f'{MATS}/{parent}'))
        for k, v in dict(Freq=s['freq'] or 1, Mottle=1 if s['freq'] else 0, Rough=s['rough'], Glow=s['glow'] * SETTINGS['look']['glow_scale'],
                         Bump=min(s['bump'] * 14, .8)).items():
            MEL.set_material_instance_scalar_parameter_value(mi, k, v)
        mi.set_editor_property('phys_material', EAL.load_asset(f'{MATS}/PM_{surf.split(".")[0]}'))
        MEL.update_material_instance(mi)
    say('materials', len(shaders))


def clean(name):
    import unicodedata
    s = unicodedata.normalize('NFKD', name).encode('ascii', 'ignore').decode()
    return re.sub(r'[^A-Za-z0-9]+', '_', s).strip('_')


# ---------------------------------------------------------------- imports
def import_files(files, dest):
    tasks = []
    for f in files:
        t = ue.AssetImportTask()
        for k, v in dict(filename=f, destination_path=dest, automated=True, replace_existing=True, replace_existing_settings=True, save=False).items():
            t.set_editor_property(k, v)
        tasks.append(t)
    TOOLS.import_asset_tasks(tasks)


def import_meshes(folder, dest, names=None):
    """Imports each GLB into its own Parts folder, then moves the mesh to dest/<file name>. Its textures and materials stay in Parts."""
    src = os.path.join(CACHE, folder)
    done = {}
    for f in sorted(os.listdir(src)):
        if not f.endswith('.glb') or (names and f[:-4] not in names): continue
        name = f[:-4]; tmp = f'/Game/Art/Parts/{folder}/{name}'
        import_files([os.path.join(src, f)], tmp)
        meshes = [EAL.load_asset(p) for p in EAL.list_assets(tmp) if EAL.find_asset_data(p).asset_class_path.asset_name == 'StaticMesh']
        if not meshes: raise RuntimeError('no mesh in ' + f)
        mesh, full = meshes[0], f'{dest}/{name}'
        if EAL.does_asset_exist(full): EAL.delete_asset(full)
        if not EAL.rename_asset(mesh.get_path_name(), full): raise RuntimeError('cannot move ' + name)
        done[name] = EAL.load_asset(full)
    return done


def nanite(mesh, on, keep_shape):
    s = SM.get_nanite_settings(mesh)
    s.set_editor_property('enabled', on)
    if keep_shape:
        s.set_editor_property('fallback_target', ue.NaniteFallbackTarget.PERCENT_TRIANGLES)
        s.set_editor_property('fallback_percent_triangles', 1.0)
    SM.set_nanite_settings(mesh, s, True)


def make_car():
    for name, mesh in import_meshes('car', CAR).items(): nanite(mesh, False, True)
    say('car', len(EAL.list_assets(CAR)))


def make_driver():
    # Skeleton, mesh and animation refer to each other, so they are imported in place rather than moved.
    if EAL.does_directory_exist(DRIVER): EAL.delete_directory(DRIVER)
    import_files([os.path.join(CACHE, 'driver', 'Driver.glb')], DRIVER)
    found = {}
    for p in EAL.list_assets(DRIVER, recursive=True):
        found.setdefault(str(EAL.find_asset_data(p).asset_class_path.asset_name), []).append(p.split('.')[0])
    say('driver files', found)
    for kind, name in (('SkeletalMesh', 'Driver'), ('AnimSequence', 'Nitro_Drive')):
        if found[kind][0] != f'{DRIVER}/{name}': EAL.rename_asset(found[kind][0], f'{DRIVER}/{name}')
    mesh = EAL.load_asset(f'{DRIVER}/Driver')
    if not mesh.get_editor_property('skeleton'): raise RuntimeError('the driver has no skeleton')


MESH_RECIPE = 3  # raise this when the import settings below change


def make_meshes():
    layout = json.load(open(os.path.join(CACHE, 'map', 'layout.json'), encoding='utf8'))
    info = {m['file']: m for m in layout['meshes'].values()}
    # Importing is slow, so pieces whose file and settings are the same as last time are left alone.
    memo = os.path.join(CACHE, 'imported.json')
    old = json.load(open(memo)) if os.path.exists(memo) else {}
    new = {n: hashlib.sha1(open(os.path.join(CACHE, 'map', n + '.glb'), 'rb').read() + json.dumps([MESH_RECIPE + (i['role'] == 'tank_trim'), i['role'], i['material']]).encode()).hexdigest() for n, i in info.items()}
    have = {p.split('/')[-1].split('.')[0] for p in EAL.list_assets(MESH)} if EAL.does_directory_exist(MESH) else set()
    todo = {n for n in new if old.get(n) != new[n] or n not in have}
    for gone in have - set(new): EAL.delete_asset(f'{MESH}/{gone}')
    if todo: say('importing', len(todo), 'of', len(new), 'pieces')
    for name, mesh in (import_meshes('map', MESH, todo) if todo else {}).items():
        role = info[name]['role']
        solid = role in ('ground', 'solid', 'tank', 'gate')
        slots = mesh.get_editor_property('static_materials') if info[name]['painted'] else []
        for i, s in enumerate(slots):
            label = str(s.get_editor_property('imported_material_slot_name')) or str(s.get_editor_property('material_slot_name'))
            mi = EAL.load_asset(f'{MATS}/MI_{clean(label)}') or EAL.load_asset(f'{MATS}/MI_{clean(info[name]["material"])}')
            if not mi: raise RuntimeError(f'no material for {name}: {label}')
            mesh.set_material(i, mi)
        nanite(mesh, role not in ('water', 'tank_trim'), solid)  # Nanite can't draw the tank's glass
        body = mesh.get_editor_property('body_setup')
        if solid:
            body.set_editor_property('collision_trace_flag', ue.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        else:
            SM.remove_collisions(mesh)
            if role == 'knock': SM.add_simple_collisions(mesh, ue.ScriptCollisionShapeType.NDOP18)
    EAL.save_directory('/Game/Art', only_if_is_dirty=True, recursive=True)
    json.dump(new, open(memo, 'w'))
    say('meshes', len(info))


# ---------------------------------------------------------------- the level
def transform(m):
    """Blender matrix (metres, right-handed, Z up) to an Unreal transform: mirror Y and scale to centimetres."""
    s = (1, -1, 1)
    r = [[m[i][j] * s[i] * s[j] for j in range(3)] for i in range(3)]
    axes = [ue.Vector(r[0][j], r[1][j], r[2][j]) for j in range(3)]
    size = [a.length() for a in axes]
    det = axes[0].cross(axes[1]).dot(axes[2])
    if det < 0: size[0] = -size[0]
    x, z = axes[0] / size[0], axes[2] / size[2]
    return ue.Transform(location=ue.Vector(m[0][3] * 100, -m[1][3] * 100, m[2][3] * 100),
                        rotation=ue.MathLibrary.make_rot_from_xz(x, z), scale=ue.Vector(*size))


def heading(m):
    """A gameplay marker. Travel is along its local +Y in Blender, which becomes forward in Unreal."""
    return ue.Transform(location=ue.Vector(m[0][3] * 100, -m[1][3] * 100, m[2][3] * 100), rotation=ue.Rotator(0, 0, math.degrees(math.atan2(-m[1][1], m[0][1]))))


def make_map():
    layout = json.load(open(os.path.join(CACHE, 'map', 'layout.json'), encoding='utf8'))
    info = {m['file']: m for m in layout['meshes'].values()}
    look = SETTINGS['look']
    levels = ue.get_editor_subsystem(ue.LevelEditorSubsystem)
    actors = ue.get_editor_subsystem(ue.EditorActorSubsystem)
    path = '/Game/Maps/Coast'
    if EAL.does_asset_exist(path):
        levels.load_level(path)
        actors.destroy_actors([a for a in actors.get_all_level_actors() if not isinstance(a, ue.WorldSettings)])
    else:
        levels.new_level(path)

    def spawn(cls, label, loc=ue.Vector(), rot=ue.Rotator()):
        a = actors.spawn_actor_from_class(cls, loc, rot); a.set_actor_label(label); return a

    def place(mesh, t, label, collide, move=False, shadow=True):
        a = spawn(ue.StaticMeshActor, label, t.translation, t.rotation.rotator()); a.set_actor_scale3d(t.scale3d)
        c = a.static_mesh_component
        c.set_mobility(ue.ComponentMobility.MOVABLE if move else ue.ComponentMobility.STATIC)
        c.set_static_mesh(mesh); c.set_collision_profile_name(collide); c.set_editor_property('cast_shadow', shadow)
        return a

    batches, spring, geyser = {}, None, None
    trunks = []
    for p in layout['places']:
        mesh = EAL.load_asset(f'{MESH}/{p["mesh"]}'); role = p['role']; t = transform(p['matrix'])
        if role in ('ground', 'skin', 'water', 'effect', 'tank', 'tank_trim', 'gate'):
            place(mesh, t, p['mesh'], 'BlockAll' if role in ('ground', 'tank', 'gate') else 'NoCollision', move=role == 'gate', shadow=role not in ('water', 'effect', 'skin', 'tank_trim'))
        elif role == 'geyser':
            spring, geyser = place(mesh, t, 'Geyser spring', 'NoCollision', move=True, shadow=False), (t, p['trigger_radius_m'])
        elif role == 'knock':
            a = place(mesh, t, p['mesh'], 'PhysicsActor', move=True); c = a.static_mesh_component
            c.set_simulate_physics(True); c.set_mass_override_in_kg('None', 35, True)
        else:
            batches.setdefault((p['mesh'], role), []).append(t)
            if role == 'palm':
                k = info[p['mesh']]['trunk']
                a, b = (t.transform_location(ue.Vector(v[0] * 100, -v[1] * 100, v[2] * 100)) for v in (k['a'], k['b']))
                trunks.append((a, b, k['r'] * 100 * t.scale3d.z))
    held = spawn(ue.ArtInstances, 'Plants, rocks and props')
    for (name, role), ts in sorted(batches.items()):
        cull = look['small_plant_distance'] * 100 if role == 'foliage' else 0
        held.add_batch(EAL.load_asset(f'{MESH}/{name}'), ts, 'BlockAll' if role == 'solid' else 'NoCollision', cull,
                       (role != 'backdrop' or 'Tuff' in name) and not (role == 'foliage' and re.search('oats|Shingle', name)))
    for i, (a, b, r) in enumerate(trunks):
        c = spawn(ue.StaticMeshActor, f'Trunk {i}', (a + b) * .5, ue.MathLibrary.make_rot_from_z(b - a))
        smc = c.static_mesh_component; smc.set_static_mesh(EAL.load_asset('/Engine/BasicShapes/Cylinder'))
        c.set_actor_scale3d(ue.Vector(r / 50, r / 50, (b - a).length() / 100)); smc.set_visibility(False); c.set_actor_hidden_in_game(True)
        smc.set_collision_profile_name('InvisibleWallDynamic')
        smc.set_collision_response_to_channel(ue.CollisionChannel.ECC_CAMERA, ue.CollisionResponseType.ECR_IGNORE)  # a trunk passing by shouldn't yank the view

    ground = next(m for m in info.values() if m['role'] == 'ground')
    box = EAL.load_asset(f'{MESH}/{ground["file"]}').get_bounding_box()
    edge = SETTINGS['edge_margin_m'] * 100
    dm = spawn(ue.DriveMap, 'Drive map')
    dm.set_editor_property('play_min', ue.Vector(box.min.x + edge, box.min.y + edge, -1500))
    dm.set_editor_property('play_max', ue.Vector(box.max.x - edge, box.max.y - edge, 20000))
    dm.set_editor_property('water_level', SETTINGS['water_level_m'] * 100)
    dm.set_editor_property('start', heading(layout['markers']['PlayerStart']['matrix']))
    dm.set_editor_property('recovery', [heading(m['matrix']) for n, m in sorted(layout['markers'].items()) if n.startswith('Recovery')])
    # The rest of the named points wait in the level for the waves, towers, loot and race.
    for name, m in layout['markers'].items():
        if 'points' in m or name.startswith('Recovery'): continue
        a = spawn(ue.TargetPoint, name); t = heading(m['matrix'])
        a.set_actor_location_and_rotation(t.translation, t.rotation.rotator(), False, False); a.set_editor_property('tags', [name.split('_')[0], name])

    if geyser:
        g = spawn(ue.Geyser, 'Geyser', geyser[0].translation)
        v = SETTINGS['geyser_launch_mps']
        g.set_editor_property('launch', ue.Vector(v[0] * 100, -v[1] * 100, v[2] * 100))
        g.set_editor_property('radius', geyser[1] * 100); g.set_editor_property('spring', spring)

    # Light. The sun keeps the angle it has in Blender.
    m = layout['suns'][0]['matrix']; d = ue.Vector(-m[0][2], m[1][2], -m[2][2])
    sun = spawn(ue.DirectionalLight, 'Sun', ue.Vector(0, 0, 5000), ue.MathLibrary.make_rot_from_x(d))
    c = sun.light_component; c.set_mobility(ue.ComponentMobility.MOVABLE)
    c.set_intensity(look['sun']); c.set_light_color(ue.LinearColor(*look['sun_color'], 1), True)
    c.set_editor_property('light_source_angle', 1.2)
    sky = place(EAL.load_asset('/Engine/EngineSky/SM_SkySphere'), ue.Transform(scale=ue.Vector(400, 400, 400)), 'Sky', 'NoCollision', shadow=False)
    sky.static_mesh_component.set_material(0, EAL.load_asset(MATS + '/M_Sky'))
    amb = spawn(ue.SkyLight, 'Sky light', ue.Vector(0, 0, 3000)); c = amb.light_component
    c.set_mobility(ue.ComponentMobility.MOVABLE); c.set_intensity(look['sky_light']); c.set_light_color(ue.LinearColor(*look['sky_light_color'], 1)); c.set_editor_property('lower_hemisphere_is_black', False)
    c.set_editor_property('lower_hemisphere_color', ue.LinearColor(*look['ground_bounce'], 1))
    fog = spawn(ue.ExponentialHeightFog, 'Sea haze', ue.Vector(0, 0, 0)); c = fog.component
    c.set_editor_property('fog_density', look['haze']); c.set_editor_property('fog_height_falloff', .02)
    c.set_editor_property('fog_inscattering_luminance', ue.LinearColor(*look['haze_color'], 1)); c.set_editor_property('start_distance', 9000)
    c.set_editor_property('fog_max_opacity', .8)
    pp = spawn(ue.PostProcessVolume, 'Look'); pp.set_editor_property('unbound', True)
    s = pp.get_editor_property('settings')
    for k, v in dict(auto_exposure_method=ue.AutoExposureMethod.AEM_MANUAL, auto_exposure_apply_physical_camera_exposure=False, auto_exposure_bias=look['exposure'],
                     bloom_intensity=.35, vignette_intensity=.18, ambient_occlusion_intensity=.6, ambient_occlusion_radius=120., motion_blur_amount=0.,
                     color_saturation=ue.Vector4(1, 1, 1, look['saturation']), color_contrast=ue.Vector4(1, 1, 1, look['contrast']),
                     film_slope=look['film_slope'], expand_gamut=0., white_temp=look['warmth'], white_tint=look['tint'], blue_correction=.6, film_toe=look['film_toe']).items():
        s.set_editor_property('override_' + k, True); s.set_editor_property(k, v)
    pp.set_editor_property('settings', s)
    levels.save_current_level()
    say('map', len(layout['places']), 'placements,', len(batches), 'batches,', len(trunks), 'palm trunks')


exec(compile(open(os.path.join(ROOT, 'Tools', 'build_round.py'), encoding='utf8').read(), 'build_round.py', 'exec'))
for stage, fn in (('materials', make_materials), ('car', make_car), ('driver', make_driver), ('meshes', make_meshes), *ROUND_STAGES, ('map', make_map)):
    if stage not in STAGES: continue
    try:
        fn()
        EAL.save_directory('/Game/Art', only_if_is_dirty=True, recursive=True)
        say('OK', stage)
    except Exception:
        ue.log_error('WB: FAILED ' + stage + '\n' + traceback.format_exc())
        if stage not in dict(ROUND_STAGES): break  # these stand on their own, so the others still run
