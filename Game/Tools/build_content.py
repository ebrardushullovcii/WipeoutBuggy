"""Rebuilds everything under /Game/Art and /Game/Maps from ArtCache. Run by Import-Art.ps1 inside the Unreal editor.

Stages (environment variable WB_STAGES, comma separated): materials, paint, thin, plants, car, cars, driver, drivers, meshes, crowd, round, screens, sounds, effects, map
WB_MAP is the map to build, Coast if it isn't set. What differs from map_settings.json for a map is in Tools/maps/<name>.json.
Imported assets are never edited by hand: change this script or the settings and run it again.
"""
import csv, hashlib, json, math, os, re, shutil, sys, traceback
import unreal as ue

ROOT = ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir())
sys.path.insert(0, os.path.join(ROOT, 'Tools')); import extra_places, instanced_paints, lighten_models  # Tools isn't on Unreal's list
CACHE = os.path.join(ROOT, 'ArtCache')
STAGES = os.environ.get('WB_STAGES', 'materials,plants,car,driver,meshes,map').split(',')
SETTINGS = json.load(open(os.path.join(ROOT, 'Tools', 'map_settings.json'), encoding='utf8'))
USUAL = dict(SETTINGS['look'])  # the coast's, which shared things are made with, whatever map is built
# Which map this is about. The coast keeps the places it always had, every other map has folders of its own.
MAP = os.environ.get('WB_MAP') or 'Coast'
_own = os.path.join(ROOT, 'Tools', 'maps', MAP + '.json')
if os.path.exists(_own):
    for _k, _v in json.load(open(_own, encoding='utf8')).items(): SETTINGS[_k] = {**SETTINGS[_k], **_v} if isinstance(SETTINGS.get(_k), dict) else _v
elif MAP != 'Coast': raise RuntimeError(f'there is no Tools/maps/{MAP}.json')
MAP_CACHE = os.path.join(CACHE, 'map' if MAP == 'Coast' else f'map-{MAP}')
PLANT_CACHE = os.path.join(CACHE, 'plants' if MAP == 'Coast' else f'plants-{MAP}')
EAL, MEL = ue.EditorAssetLibrary, ue.MaterialEditingLibrary
TOOLS = ue.AssetToolsHelpers.get_asset_tools()
SM = ue.get_editor_subsystem(ue.StaticMeshEditorSubsystem)
MATS, CAR, DRIVER, MESH = '/Game/Art/Materials', '/Game/Art/Car', '/Game/Art/Driver', '/Game/Art/Map' if MAP == 'Coast' else f'/Game/Art/Maps/{MAP}/Meshes'
PAINT = MATS if MAP == 'Coast' else f'/Game/Art/Maps/{MAP}/Materials'  # what the map's own pieces are painted with
PLANTS = '/Game/Art/Plants' if MAP == 'Coast' else f'/Game/Art/Maps/{MAP}/Plants'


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


def near_fade(g, start=220, over=330, times=None, shadow=None):
    """Leaves right in front of the camera dissolve, so they never hide the car. Shadows skip DitherTemporalAA and stay solid (or use shadow)."""
    d = g.node('PixelDepth')
    f = g.op('Saturate', g.op('Divide', g.op('Subtract', d, g.num(start)), g.num(over)))
    if times is not None: f = g.mul(f, times)
    fn = g.node('MaterialFunctionCall')
    fn.set_editor_property('material_function', EAL.load_asset('/Engine/Functions/Engine_MaterialFunctions02/Utility/DitherTemporalAA'))
    g.link(f, fn, 'Alpha Threshold')
    solid = g.node('ShadowReplace')
    g.link((fn, 'Result'), solid, 'Default')
    g.link(g.num(1) if shadow is None else shadow, solid, 'Shadow')
    return solid


# Trees and tall plants across all 8 maps that can block the camera-to-car view; low ground cover stays opaque on M_Plant.
BIG_PLANTS = {
    'Palm', 'Citrus', 'Saguaro', 'Myrtle', 'Heliconia', 'Agave',
    'Blossom', 'Poplar', 'Azalea',
    'Apple', 'Oak', 'Corn', 'Hedge', 'Sunflower',
    'Birch', 'Fir', 'Maple', 'MapleGold', 'MapleRed', 'Bush', 'Reed',
    'Joshua', 'Ocotillo', 'Paddle',
    'Snowfir', 'Youngfir',
}
SMALL_PLANTS = {
    'Poppy', 'Oats', 'Dune', 'Scatter', 'Tulip', 'Meadow', 'Pumpkin', 'CornFlat',
    'Tuft', 'Fern', 'Moss', 'Barrel', 'Tumbleweed', 'Marigold', 'Goldgrass',
}


def ensure_tree_fade_mpc():
    """Camera and car positions plus fade settings in one shared collection, updated once a frame by TreeFade.cpp."""
    c = fresh('MPC_TreeFade', MATS, ue.MaterialParameterCollection, ue.MaterialParameterCollectionFactoryNew())
    want = (
        ('Eye', (0.0, 0.0, 0.0, 0.0)),
        ('Car', (0.0, 0.0, 0.0, 90.0)),
        # Default outside gameplay (editor/thumbnails): sightline off (Radius=0), original near-lens dissolve (220..550 cm).
        ('Fade', (1.0, 0.0, 220.0, 330.0)),
    )
    existing = [str(p.get_editor_property('parameter_name')) for p in c.get_editor_property('vector_parameters')]
    if existing != [k for k, _ in want]:
        params = []
        for pname, vals in want:
            p = ue.CollectionVectorParameter()
            p.set_editor_property('parameter_name', pname)
            p.set_editor_property('default_value', ue.LinearColor(*vals))
            params.append(p)
        c.set_editor_property('vector_parameters', params)
    return c


def tree_fade(g, pos=None):
    """Smooth sightline dissolve between camera and car plus near-lens dissolve via static 4x4 Bayer halftone. Shadows stay solid."""
    mpc = ensure_tree_fade_mpc()
    if pos is None:
        pos = g.node('WorldPosition', world_position_shader_offset=ue.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS)
    mask = code(g, ('tree_fade.hlsl',), dict(
        Pos=g.op('TruncateLWC', pos),
        Eye=g.node('CollectionParameter', collection=mpc, parameter_name='Eye'),
        Car=g.node('CollectionParameter', collection=mpc, parameter_name='Car'),
        Fade=g.node('CollectionParameter', collection=mpc, parameter_name='Fade'),
        PixDepth=g.node('PixelDepth'),
    ), 1)
    solid = g.node('ShadowReplace')
    g.link(mask, solid, 'Default')
    g.link(g.num(1), solid, 'Shadow')
    return solid


SHADERS = os.path.join(ROOT, 'Tools', 'shaders')
KIND = {1: 'CMOT_FLOAT1', 2: 'CMOT_FLOAT2', 3: 'CMOT_FLOAT3', 4: 'CMOT_FLOAT4'}


def code(g, files, inputs, size, outputs=()):
    """A node that runs the HLSL in Tools/shaders. inputs: name -> node, outputs: (name, size)."""
    n = g.node('Custom', code='\n'.join(open(os.path.join(SHADERS, f), encoding='utf8').read() for f in files), description=files[-1], output_type=getattr(ue.CustomMaterialOutputType, KIND[size]))
    def pin(name): c = ue.CustomInput(); c.set_editor_property('input_name', name); return c
    def way(name, k): o = ue.CustomOutput(); o.set_editor_property('output_name', name); o.set_editor_property('output_type', getattr(ue.CustomMaterialOutputType, KIND[k])); return o
    n.set_editor_property('inputs', [pin(k) for k in inputs])
    n.set_editor_property('additional_outputs', [way(*o) for o in outputs])
    for k, v in inputs.items(): g.link(v, n, k)
    return n


def rgba(g, name, c):
    """A vector parameter with all four numbers."""
    v = g.vector(name, c); a = g.node('AppendVector'); g.link((v, ''), a, 'A'); g.link((v, 'A'), a, 'B'); return a


def make_water_materials():
    import_files([os.path.join(CACHE, 'water.png')], MATS)
    tex = EAL.load_asset(MATS + '/water')
    for k, v in dict(srgb=False, compression_settings=ue.TextureCompressionSettings.TC_BC7).items(): tex.set_editor_property(k, v)
    look = SETTINGS['water']
    picture = lambda g, name: g.node('TextureObjectParameter', parameter_name=name, texture=tex, sampler_type=ue.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
    place = lambda g: g.node('WorldPosition', world_position_shader_offset=ue.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS)
    small = lambda g, x: g.op('TruncateLWC', x)

    # The sea and the pools above it. The engine colors it by how far light travels through it.
    m = fresh('M_Sea', MATS, ue.Material, ue.MaterialFactoryNew()); g = Graph(m)
    m.set_editor_property('shading_model', ue.MaterialShadingModel.MSM_SINGLE_LAYER_WATER)
    m.set_editor_property('tangent_space_normal', False)
    shared = dict(Pos=small(g, place(g)), T=g.node('Time'), Eye=small(g, g.node('CameraPositionWS')), Floor=picture(g, 'Floor'), Box=rgba(g, 'Box', (0, 0, 0, 0)),
                  Ripples=picture(g, 'Ripples'), Wake=rgba(g, 'Wake', (0, 0, 0, 0)), Open=g.scalar('Open', 0), Tall=g.scalar('Tall', 1), Hole=rgba(g, 'Hole', (0, 0, 0, 0)))
    g.out(code(g, ('sea_shared.hlsl', 'sea_move.hlsl'), shared, 3), 'WORLD_POSITION_OFFSET')
    n = code(g, ('sea_shared.hlsl', 'sea_look.hlsl'), dict(shared, Murk=g.scalar('Murk', 1), Soft=g.scalar('Soft', 0), Waves=picture(g, 'Waves'), SceneZ=g.node('SceneDepthWithoutWater'), PixelZ=g.node('PixelDepth'), ToEye=g.node('CameraVectorWS'),
             Sun=g.vector('Sun', (.5, .5, .7, 0)), Sun1=g.vector('SunColor', (1, .9, .7, 0)), Stream=g.vector('Stream', (0, 0, 0, 0)), Look=rgba(g, 'Look', look['color_depth_sparkle_sky'])), 3,
             (('Normal', 3), ('Cover', 1), ('Glow', 3), ('Scatter', 3), ('Absorb', 3), ('Behind', 1), ('Rough', 1)))
    g.out((n, 'return'), 'BASE_COLOR'); g.out((n, 'Normal'), 'NORMAL'); g.out((n, 'Cover'), 'OPACITY'); g.out((n, 'Glow'), 'EMISSIVE_COLOR'); g.out((n, 'Rough'), 'ROUGHNESS')
    g.out(g.num(look['shine']), 'SPECULAR')
    w = g.node('SingleLayerWaterMaterialOutput'); pins = [str(x) for x in MEL.get_material_expression_input_names(w)]
    for pin, src in zip(pins, ((n, 'Scatter'), (n, 'Absorb'), g.num(look['towards_sun']), (n, 'Behind'))): g.link(src, w, pin)
    MEL.recompile_material(m)
    pool = fresh('MI_Pool', MATS, ue.MaterialInstanceConstant, ue.MaterialInstanceConstantFactoryNew())
    MEL.set_material_instance_parent(pool, m); MEL.update_material_instance(pool)

    # Mist and spray: soft and see-through
    m = fresh('M_Mist', MATS, ue.Material, ue.MaterialFactoryNew()); g = Graph(m)
    for k, v in dict(shading_model=ue.MaterialShadingModel.MSM_UNLIT, blend_mode=ue.BlendMode.BLEND_TRANSLUCENT, used_with_instanced_static_meshes=True).items(): m.set_editor_property(k, v)
    g.out(g.mul(g.node('PerInstanceCustomData3Vector', data_index=0), g.add(g.num(1), g.node('PerInstanceCustomData', data_index=3))), 'EMISSIVE_COLOR')
    g.out(code(g, ('mist.hlsl',), dict(Up=g.node('VertexNormalWS'), ToEye=g.node('CameraVectorWS'), SceneZ=g.node('SceneDepth'), PixelZ=g.node('PixelDepth'), Solid=g.node('PerInstanceCustomData', data_index=4)), 1), 'OPACITY')
    MEL.recompile_material(m)

    # Drops: glossy little beads
    m = fresh('M_Drop', MATS, ue.Material, ue.MaterialFactoryNew()); g = Graph(m)
    m.set_editor_property('used_with_instanced_static_meshes', True)
    col = g.node('PerInstanceCustomData3Vector', data_index=0)
    g.out(col, 'BASE_COLOR'); g.out(g.num(.12), 'ROUGHNESS'); g.out(g.num(.5), 'SPECULAR'); g.out(g.mul(col, g.num(.45)), 'EMISSIVE_COLOR')
    MEL.recompile_material(m)

    # Falling water: a front sheet with gaps over a darker one behind it.
    m = fresh('M_Falls', MATS, ue.Material, ue.MaterialFactoryNew()); g = Graph(m)
    for k, v in dict(two_sided=True, blend_mode=ue.BlendMode.BLEND_MASKED).items(): m.set_editor_property(k, v)
    shared = dict(Uv=g.node('TextureCoordinate', coordinate_index=0), T=g.node('Time'), Waves=picture(g, 'Waves'), Back=g.scalar('Back', 0))
    n = code(g, ('falls.hlsl',), dict(shared, Part=g.node('TextureCoordinate', coordinate_index=1), Width=g.scalar('Width', 10)), 3, (('Normal', 3), ('Mask', 1), ('Glow', 3), ('Rough', 1)))
    g.out((n, 'return'), 'BASE_COLOR'); g.out((n, 'Normal'), 'NORMAL'); g.out((n, 'Glow'), 'EMISSIVE_COLOR'); g.out((n, 'Rough'), 'ROUGHNESS'); g.out(g.num(.6), 'SPECULAR')
    gap = g.op('Saturate', g.add((n, 'Mask'), g.num(.17)))
    g.out(near_fade(g, 300, 500, gap, gap), 'OPACITY_MASK')
    g.out(code(g, ('falls_move.hlsl',), dict(shared, Face=g.node('VertexNormalWS')), 3), 'WORLD_POSITION_OFFSET')
    MEL.recompile_material(m)
    back = fresh('MI_Falls_Back', MATS, ue.MaterialInstanceConstant, ue.MaterialInstanceConstantFactoryNew())
    MEL.set_material_instance_parent(back, m); MEL.set_material_instance_scalar_parameter_value(back, 'Back', 1); MEL.update_material_instance(back)


def make_plant_materials():
    """All plants share this one. Trees also dissolve right in front of the camera, so they never hide the car."""
    for name, tree in (('M_Plant', False), ('M_Plant_Tree', True)):
        m = fresh(name, MATS, ue.Material, ue.MaterialFactoryNew()); g = Graph(m)
        m.set_editor_property('used_with_instanced_static_meshes', True); m.set_editor_property('two_sided', True)
        root = g.node('TransformPosition', transform_source_type=ue.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_INSTANCE, transform_type=ue.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_WORLD)
        g.link(g.node('Constant3Vector', constant=ue.LinearColor(0, 0, 0)), root)
        pos = g.node('WorldPosition', world_position_shader_offset=ue.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS)
        paint = g.node('VertexColor')
        g.out(code(g, ('plant.hlsl',), dict(Pos=g.op('TruncateLWC', pos), Root=g.op('TruncateLWC', root), T=g.node('Time'), Sway=(paint, 'A'), Strength=g.scalar('Strength', SETTINGS['wind'])), 3), 'WORLD_POSITION_OFFSET')
        col = dye(g); g.out(col, 'BASE_COLOR'); g.out(g.num(.56), 'ROUGHNESS'); g.out(g.num(.3), 'SPECULAR'); g.out(g.mul(col, g.num(.12)), 'EMISSIVE_COLOR')
        if tree:
            m.set_editor_property('blend_mode', ue.BlendMode.BLEND_MASKED); g.out(tree_fade(g, pos), 'OPACITY_MASK')
        MEL.recompile_material(m)


def plant_rules(names):
    """How far each kind of plant is seen and whether it casts a shadow, from map_settings.json. A kind nobody has thought about stops the import."""
    rules = SETTINGS['plants']; new = sorted({n.split('_')[0] for n in names} - set(rules))
    if new: raise RuntimeError(f'no entry under "plants" in Tools/map_settings.json for: {", ".join(new)}. Without one they would be drawn from everywhere, with shadows')
    return {n: rules[n.split('_')[0]] for n in names}


def make_plants():
    """One mesh per plant with its lighter versions for the distance, and its trunk as the only thing that stops a car."""
    info = json.load(open(os.path.join(PLANT_CACHE, 'plants.json')))
    plant_rules([n for n in info if not n.startswith('Scatter')])  # the loose leaves aren't placed one by one
    memo = os.path.join(PLANT_CACHE + '_imported.json')
    old = json.load(open(memo)) if os.path.exists(memo) else {}
    new = {n: hashlib.sha1(b''.join(open(os.path.join(PLANT_CACHE, l + '.glb'), 'rb').read() for l in e['lods']) + json.dumps([1, e['hulls']]).encode()).hexdigest() for n, e in info.items()}
    todo = [n for n in new if old.get(n) != new[n] or not EAL.does_asset_exist(f'{PLANTS}/{n}_LOD0')]
    for n in todo:
        got = import_meshes(os.path.basename(PLANT_CACHE), PLANTS, set(info[n]['lods'])); names = info[n]['lods']; mesh = got[names[0]]
        nanite(mesh, False, True); SM.remove_collisions(mesh)
        for k, extra in enumerate(names[1:], 1):
            if SM.set_lod_from_static_mesh(mesh, k, got[extra], 0, True) < 0: raise RuntimeError('no distance version for ' + extra)
        if len(names) > 1: SM.set_lod_screen_sizes(mesh, [1., .22, .085, .032][:len(names)])
        hulls = info[n]['hulls']
        if hulls: ue.ArtInstances.set_hulls(mesh, [ue.Vector(p[0] * 100, -p[1] * 100, p[2] * 100) for h in hulls for p in h], [len(h) for h in hulls])
        for extra in names[1:]: EAL.delete_asset(f'{PLANTS}/{extra}')
    for n, e in info.items():
        mesh = EAL.load_asset(f'{PLANTS}/{n}_LOD0'); kind = n.split('_')[0]
        look = EAL.load_asset(MATS + ('/M_Plant_Tree' if (e['hulls'] or kind in BIG_PLANTS) else '/M_Plant'))
        # The distance versions bring their own slots along.
        for i in range(len(mesh.get_editor_property('static_materials'))): mesh.set_material(i, look)
    EAL.save_directory('/Game/Art', only_if_is_dirty=True, recursive=True)
    json.dump(new, open(memo, 'w'))
    say('plants', len(info), 'imported', len(todo))


def make_bird_materials():
    for name in ('Gull_Fly', 'Gull_Sit'):
        m = fresh('M_' + name, MATS, ue.Material, ue.MaterialFactoryNew()); g = Graph(m)
        m.set_editor_property('used_with_instanced_static_meshes', True); m.set_editor_property('two_sided', True)
        uv = lambda i: g.node('TextureCoordinate', coordinate_index=i)
        move = code(g, (name.lower() + '.hlsl',), dict(Uv=uv(0), Rest=uv(1), Bird=g.node('PerInstanceCustomData3Vector', data_index=0), T=g.node('Time')), 3)
        turn = g.node('Transform', transform_source_type=ue.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_INSTANCE, transform_type=ue.MaterialVectorCoordTransform.TRANSFORM_WORLD); g.link(move, turn)
        g.out(turn, 'WORLD_POSITION_OFFSET')
        col = dye(g); g.out(col, 'BASE_COLOR'); g.out(g.num(.62), 'ROUGHNESS'); g.out(g.num(.25), 'SPECULAR'); g.out(g.mul(col, g.num(.10)), 'EMISSIVE_COLOR')
        MEL.recompile_material(m)


def place_plants(groups, held, spawn):
    """groups: plant name -> transforms. Small ones disappear in the distance, trees never do."""
    if not groups: return  # a map still in plain shapes. Without plants there are no loose leaves either
    listed = os.path.join(PLANT_CACHE, 'plants.json')
    if os.path.exists(listed): info = json.load(open(listed))
    else:  # a race's longer version uses the plants that are there. The ones with a trunk that stops a car wear the paint for trees
        info = {n: dict(hulls=EAL.load_asset(f'{PLANTS}/{n}_LOD0').get_material(0).get_name() == 'M_Plant_Tree') for n in groups}
    rules = plant_rules(groups)
    for name, ts in sorted(groups.items()):
        mesh = EAL.load_asset(f'{PLANTS}/{name}_LOD0'); rule = rules[name]
        held.add_batch(mesh, ts, 'BlockAll' if info[name]['hulls'] else 'NoCollision', rule['seen_m'] * 100, rule['shadow'])
    if not SETTINGS.get('leaves', True): return
    leaves = spawn(ue.Leaves, 'Loose leaves')
    for part, n in (('green', 1), ('petals', 4)): leaves.get_editor_property(part).set_static_mesh(EAL.load_asset(f'/Game/Art/Plants/Scatter_0{n}_LOD0'))
    say('plants placed', sum(map(len, groups.values())), 'of', len(groups), 'kinds')


def place_birds(count, spawn):
    dest = '/Game/Art/Birds'
    # A race's longer version uses the birds that are there. Importing them again would change them for every other level.
    for name, mesh in ({} if os.environ.get('WB_LONG') and EAL.does_asset_exist(dest + '/Gull_Fly') else import_meshes('birds', dest)).items(): nanite(mesh, False, True); SM.remove_collisions(mesh); mesh.set_material(0, EAL.load_asset(f'{MATS}/M_{name}'))
    b = spawn(ue.Birds, 'Seagulls'); b.set_editor_property('count', count)
    for part, name in (('flying', 'Gull_Fly'), ('sitting', 'Gull_Sit')): b.get_editor_property(part).set_static_mesh(EAL.load_asset(f'{dest}/{name}'))


def water_height(g):
    """The height of the water in cm. MovingWater.cpp changes it during a round, for every material at once."""
    c = fresh('MPC_Water', MATS, ue.MaterialParameterCollection, ue.MaterialParameterCollectionFactoryNew())
    if not c.get_editor_property('scalar_parameters'):
        p = ue.CollectionScalarParameter(); p.set_editor_property('parameter_name', 'SeaLevel'); p.set_editor_property('default_value', SETTINGS['water_level_m'] * 100)
        c.set_editor_property('scalar_parameters', [p])
    return g.node('CollectionParameter', collection=c, parameter_name='SeaLevel')


def make_painted(names):
    """Painted: rocks, wood, enamel, soil, foliage. Differences are parameters. M_Thin is the paint of a house the camera looks through; M_Prop_Fade fades flags and parasols in the sightline."""
    for name in names:
        leafy, thin, prop_fade = name == 'M_Leaf', name == 'M_Thin', name == 'M_Prop_Fade'
        m = fresh(name, MATS, ue.Material, ue.MaterialFactoryNew()); g = Graph(m)
        m.set_editor_property('two_sided', leafy)
        m.set_editor_property('used_with_instanced_static_meshes', True)
        m.set_editor_property('used_with_nanite', True)
        col = dye(g)
        if leafy:
            m.set_editor_property('blend_mode', ue.BlendMode.BLEND_MASKED)
            g.out(tree_fade(g), 'OPACITY_MASK')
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
            if thin:
                m.set_editor_property('blend_mode', ue.BlendMode.BLEND_MASKED)
                fade = g.node('MaterialFunctionCall'); fade.set_editor_property('material_function', EAL.load_asset('/Engine/Functions/Engine_MaterialFunctions02/Utility/DitherTemporalAA'))
                g.link(g.scalar('Seen', 1), fade, 'Alpha Threshold')
                solid = g.node('ShadowReplace'); g.link((fade, 'Result'), solid, 'Default'); g.link(g.num(1), solid, 'Shadow')  # its shadow stays whole
                g.out(solid, 'OPACITY_MASK')
            elif prop_fade:
                m.set_editor_property('blend_mode', ue.BlendMode.BLEND_MASKED)
                g.out(tree_fade(g), 'OPACITY_MASK')
            g.out(g.op('Normalize', g.add(g.node('VertexNormalWS'), bump)), 'NORMAL')
            # Whatever stands in the sea is dark and shiny up to where the waves reach. The edge wobbles, so it never looks drawn.
            high = g.op('Subtract', g.mask(g.node('WorldPosition'), 'b'), water_height(g))
            line = g.add(g.scalar('WetHeight', 0), g.mul(g.mask(a, 'r'), g.scalar('WetHeight', 0)))
            wet = g.mul(g.op('Saturate', g.op('Divide', g.op('Subtract', line, high), g.num(45))), g.op('Saturate', g.scalar('WetHeight', 0)))
            col = g.mul(col, g.lerp(g.num(1), g.num(.42), wet))
        g.out(col, 'BASE_COLOR')
        rough = g.scalar('Rough', .6)
        g.out(rough if leafy else g.lerp(rough, g.num(.22), wet), 'ROUGHNESS')
        g.out(g.num(.3), 'SPECULAR')
        g.out(g.mul(col, g.scalar('Glow', 0)), 'EMISSIVE_COLOR')
        MEL.recompile_material(m)

def make_sky():
    """Every map colours it in its own way, see make_light."""
    # Sky: the same two colours as the Blender world.
    m = fresh('M_Sky', MATS, ue.Material, ue.MaterialFactoryNew()); g = Graph(m)
    m.set_editor_property('shading_model', ue.MaterialShadingModel.MSM_UNLIT); m.set_editor_property('two_sided', True)
    m.set_editor_property('is_sky', True)
    up = g.op('Saturate', g.mask(g.op('Normalize', g.node('WorldPosition')), 'b'))
    k = g.op('Power', up, g.scalar('Power', USUAL['sky_power']))
    # Three colours: horizon, middle and top. Peach and teal mixed directly only make grey.
    low, high, mid = USUAL['sky_horizon'], USUAL['sky_top'], g.scalar('MiddleAt', .5)
    middle = g.vector('Middle', [(a + b) / 2 for a, b in zip(low, high)] + [1])
    first = g.lerp(g.vector('Horizon', low + [1]), middle, g.op('Saturate', g.op('Divide', k, mid)))
    g.out(g.lerp(first, g.vector('Top', high + [1]), g.op('Saturate', g.op('Divide', g.op('Subtract', k, mid), g.op('Subtract', g.num(1), mid)))), 'EMISSIVE_COLOR')
    MEL.recompile_material(m)


def make_materials():
    task = ue.AssetImportTask()
    for k, v in dict(filename=os.path.join(CACHE, 'noise.png'), destination_path=MATS, destination_name='T_Noise', automated=True, replace_existing=True, save=False).items():
        task.set_editor_property(k, v)
    TOOLS.import_asset_tasks([task])
    t = EAL.load_asset(MATS + '/T_Noise')
    t.set_editor_property('srgb', False)
    t.set_editor_property('compression_settings', ue.TextureCompressionSettings.TC_VECTOR_DISPLACEMENTMAP)

    make_painted(('M_Painted', 'M_Leaf', 'M_Thin', 'M_Prop_Fade'))
    make_water_materials()

    make_bird_materials()
    make_plant_materials()

    # Dust, spray and flames, coloured per piece.
    m = fresh('M_Puff', MATS, ue.Material, ue.MaterialFactoryNew()); g = Graph(m)
    m.set_editor_property('used_with_instanced_static_meshes', True)
    d3 = g.node('PerInstanceCustomData3Vector', data_index=0); d1 = g.node('PerInstanceCustomData', data_index=3)
    m.set_editor_property('blend_mode', ue.BlendMode.BLEND_MASKED)
    g.out(near_fade(g, 250, 350, g.node('PerInstanceCustomData', data_index=4)), 'OPACITY_MASK')
    g.out(d3, 'BASE_COLOR'); g.out(g.num(.8), 'ROUGHNESS'); g.out(g.num(.1), 'SPECULAR')
    g.out(g.mul(d3, d1), 'EMISSIVE_COLOR')
    MEL.recompile_material(m)

    make_sky()

    for i, s in enumerate(('Dirt', 'Grass', 'Sand', 'Mud', 'Wood')):
        p = fresh('PM_' + s, MATS, ue.PhysicalMaterial, ue.PhysicalMaterialFactoryNew())
        p.set_editor_property('surface_type', getattr(ue.PhysicalSurface, f'SURFACE_TYPE{i + 1}'))
        p.set_editor_property('friction', .5)

    make_paint()


def make_paint():
    """One instance per material the map's .blend uses."""
    if MAP != 'Coast' and 'MiddleAt' not in [str(n) for n in MEL.get_scalar_parameter_names(EAL.load_asset(MATS + '/M_Sky'))]: make_sky()  # from before maps had skies of their own
    if 'ground' in SETTINGS: exec(compile(open(os.path.join(ROOT, 'Tools', SETTINGS['ground'] + '.py'), encoding='utf8').read(), SETTINGS['ground'] + '.py', 'exec'), globals())
    ground = make_ground_material() if 'ground' in SETTINGS else None
    shaders = json.load(open(os.path.join(MAP_CACHE, 'layout.json'), encoding='utf8'))['shaders']
    for name, s in shaders.items():
        low = name.lower()
        if 'ripples' in low: continue  # the sea has its own material
        parent = 'M_Leaf' if 'canopy' in low else 'M_Painted'
        surf = name.split('_')[1] if name.startswith('Ground_') else 'Wood' if 'cedar' in low else 'Dirt'
        # Each road has its own copy of the soil material, so those come out as Ground_Dirt.001 and so on.
        mi = fresh('MI_' + clean(name), PAINT, ue.MaterialInstanceConstant, ue.MaterialInstanceConstantFactoryNew())
        on_top = ground and name.endswith('.paint') and EAL.load_asset(f'{MATS}/{ground.get_name()}_Paint')  # paint that lies on the ground
        MEL.set_material_instance_parent(mi, on_top or (ground if ground and name.startswith('Ground_') else EAL.load_asset(f'{MATS}/{parent}')))
        for k, v in dict(DyeGamma=SETTINGS['look']['dye_gamma'], Freq=s['freq'] or 1, Mottle=1 if s['freq'] else 0, Rough=s['rough'], Glow=s['glow'] * SETTINGS['look']['glow_scale'],
                         Bump=min(s['bump'] * 14, .8), WetHeight=0 if name.startswith(('Ground', 'Trade')) else 85, SeaLevel=SETTINGS['water_level_m'] * 100).items():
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
    instanced_paints.allow_models(p for t in tasks for p in t.get_editor_property('imported_object_paths'))  # or the packed game draws them gray wherever they are instanced


def without_shape_keys(path):
    """Out of a model that can change its shape, Unreal makes a skeletal mesh, and car parts have to be static ones. So the other shapes go, in the file in ArtCache."""
    raw = open(path, 'rb').read(); n = int.from_bytes(raw[12:16], 'little'); j = json.loads(raw[20:20 + n]); found = False
    for m in j.get('meshes', []):
        found |= bool(m.pop('weights', None)); m.get('extras', {}).pop('targetNames', None)
        for p in m['primitives']: found |= bool(p.pop('targets', None))
    if not found: return
    text = json.dumps(j, separators=(',', ':')).encode(); text += b' ' * (-len(text) % 4); rest = raw[20 + n:]
    with open(path + '.new', 'wb') as f: f.write(raw[:8] + (20 + len(text) + len(rest)).to_bytes(4, 'little') + len(text).to_bytes(4, 'little') + raw[16:20] + text + rest)
    os.replace(path + '.new', path)


def import_meshes(folder, dest, names=None):
    """Imports each GLB into its own Parts folder, then moves the mesh to dest/<file name>. Its textures and materials stay in Parts."""
    src = os.path.join(CACHE, folder)
    done = {}
    files = [f for f in sorted(os.listdir(src)) if f.endswith('.glb') and (not names or f[:-4] in names)]
    # An import leaves pictures alone that are already there, and a new model would wear the old paint. So everything old goes first.
    for f in files:
        if EAL.does_asset_exist(f'{dest}/{f[:-4]}'): EAL.delete_asset(f'{dest}/{f[:-4]}')
    for f in files:
        if EAL.does_directory_exist(f'/Game/Art/Parts/{folder}/{f[:-4]}'): EAL.delete_directory(f'/Game/Art/Parts/{folder}/{f[:-4]}')
    for f in files:
        name = f[:-4]; tmp = f'/Game/Art/Parts/{folder}/{name}'
        without_shape_keys(os.path.join(src, f))
        import_files([os.path.join(src, f)], tmp)
        meshes = [EAL.load_asset(p) for p in EAL.list_assets(tmp) if EAL.find_asset_data(p).asset_class_path.asset_name == 'StaticMesh']
        if not meshes: raise RuntimeError('no mesh in ' + f)
        mesh, full = meshes[0], f'{dest}/{name}'
        if not EAL.rename_asset(mesh.get_path_name(), full): raise RuntimeError('cannot move ' + name)
        done[name] = EAL.load_asset(full)
    return done


def trip_models():
    """The models a Road Trip stands in its lands. Players come close to all of their signs, so the version that's drawn without Nanite keeps every letter."""
    found = set()
    for table in ('exits', 'scenery', 'places'):
        for row in csv.DictReader(open(os.path.join(ROOT, '..', 'data', f'trip_{table}.csv'), encoding='utf-8-sig')):
            found |= {'/Game/Art/' + p for p in (row.get('Part') or row.get('Models') or '').split('+') if '/' in p}
    return found


TRIP_MODELS = trip_models()


def nanite(mesh, on, keep_shape):
    s = SM.get_nanite_settings(mesh)
    s.set_editor_property('enabled', on)
    if keep_shape or on and mesh.get_path_name().split('.')[0] in TRIP_MODELS:
        s.set_editor_property('fallback_target', ue.NaniteFallbackTarget.PERCENT_TRIANGLES)
        s.set_editor_property('fallback_percent_triangles', 1.0)
    SM.set_nanite_settings(mesh, s, True)


def make_car():
    for name, mesh in import_meshes('car', CAR).items(): nanite(mesh, False, True); lighten_models.lighten_car(mesh)
    say('car', len(EAL.list_assets(CAR)))


def make_cars():
    """Every car besides the buggy. All parts of a car share the materials that came in with its Look mesh."""
    root = os.path.join(CACHE, 'cars')
    for car in sorted(os.listdir(root)) if os.path.isdir(root) else []:
        os.makedirs(os.path.join(ROOT, 'Content', 'Data', 'cars'), exist_ok=True); shutil.copy(os.path.join(root, car, 'car.json'), os.path.join(ROOT, 'Content', 'Data', 'cars', car + '.json'))  # where weapons go
        places = os.path.join(ART, re.sub('(?<!^)(?=[A-Z])', '-', car).lower(), 'places.json')  # every place for each part, and what blocks it
        if car == 'ShoppingCart': places = os.path.join(ART, 'finds', 'cart-places.json')
        if os.path.exists(places): json.dump(extra_places.car(places, ART), open(os.path.join(ROOT, 'Content', 'Data', 'cars', car + '_places.json'), 'w', encoding='utf8'), separators=(',', ':'))
        dest = f'/Game/Art/Cars/{car}'; made = import_meshes(f'cars/{car}', dest); looks = {}
        for slot in made['Look'].static_materials: looks[str(slot.material_slot_name)] = slot.material_interface
        for name, mesh in made.items():
            if name == 'Look': continue
            for i, slot in enumerate(mesh.static_materials):
                look = looks.get(str(slot.material_slot_name))
                if look: mesh.set_material(i, look)
                else: ue.log_warning(f'WB: {car} {name} has no material for {slot.material_slot_name}')
            nanite(mesh, False, True)
        # <part>_LOD1 and _LOD2 become the part's lighter versions, shown from about 20 and 45 metres away. Small parts look small from close by too, so their size counts.
        for name, mesh in made.items():
            far = [made[f'{name}_LOD{k}'] for k in (1, 2) if f'{name}_LOD{k}' in made]
            if not far: continue
            for k, light in enumerate(far, 1):
                if SM.set_lod_from_static_mesh(mesh, k, light, 0, True) < 0: raise RuntimeError(f'no lighter version {k} for {car} {name}')
            wide = mesh.get_bounds().sphere_radius / 100
            SM.set_lod_screen_sizes(mesh, [1., 1.78 * wide / 20, 1.78 * wide / 45][:len(far) + 1])
        light = [n for n in made if re.search('_LOD[12]$', n)]
        for name in light: EAL.delete_asset(f'{dest}/{name}'); EAL.delete_directory(f'/Game/Art/Parts/cars/{car}/{name}')  # with its copy of the paint
        made = {n: m for n, m in made.items() if n not in light}
        for mesh in made.values(): lighten_models.lighten_car(mesh)
        say('cars', car, len(made), 'meshes', list(looks))


def make_driver():
    make_person('driver', 'Driver', DRIVER, 'Nitro_Drive')
    make_person('rider', 'Rider', '/Game/Art/Rider', 'Nana_Ride')


def make_person(folder, file, dest, clip):
    # Skeleton, mesh and animation refer to each other, so they are imported in place rather than moved.
    src = os.path.join(CACHE, folder, file + '.glb')
    if not os.path.exists(src): return ue.log_warning(f'WB: {file}.glb is missing')
    if EAL.does_directory_exist(dest): EAL.delete_directory(dest)
    import_files([src], dest)
    found = {}
    for p in EAL.list_assets(dest, recursive=True):
        found.setdefault(str(EAL.find_asset_data(p).asset_class_path.asset_name), []).append(p.split('.')[0])
    say(folder, 'files', {k: len(v) for k, v in found.items()})
    for kind, name in (('SkeletalMesh', file), ('AnimSequence', clip)):
        if found[kind][0] != f'{dest}/{name}': EAL.rename_asset(found[kind][0], f'{dest}/{name}')
    mesh = EAL.load_asset(f'{dest}/{file}')
    if not mesh.get_editor_property('skeleton'): raise RuntimeError(f'the {folder} has no skeleton')
    lighten_models.lighten_person(dest)


def make_drivers():
    for who in sorted(os.listdir(os.path.join(CACHE, 'drivers'))):
        dest = '/Game/Art/Drivers/' + who
        import_files([os.path.join(CACHE, 'drivers', who, 'Driver.glb')], dest)
        found = {}
        for p in EAL.list_assets(dest, recursive=True):
            found.setdefault(str(EAL.find_asset_data(p).asset_class_path.asset_name), []).append(p.split('.')[0])
        wanted = [(found['SkeletalMesh'][0], 'Driver')]
        for name in ('Drive', 'Ride'): wanted += [(p, name) for p in found['AnimSequence'] if p.endswith(name)][:1]
        if not any(n == 'Drive' for _, n in wanted): raise RuntimeError(f'{who} has no Drive: ' + str(found['AnimSequence']))
        for p, name in wanted:
            if p != f'{dest}/{name}': EAL.rename_asset(p, f'{dest}/{name}')
        if not EAL.load_asset(f'{dest}/Driver').get_editor_property('skeleton'): raise RuntimeError(who + ' has no skeleton')
        lighten_models.lighten_person(dest)
        say('driver', who, {k: len(v) for k, v in found.items()})


MESH_RECIPE = 5  # raise this when the import settings below change


# Cloth that is a single sheet and seen from both sides. The Coast's umbrellas were missing here: from above they were only spokes, and so was their shadow.
CLOTH = 'sail|flag|pennant|parasol|curtain|windsock'


def both_sides(mi):
    """The same paint, seen from behind too. For cloth that is a single sheet."""
    name = mi.get_name() + '_Both'
    m = fresh(name, MATS, ue.MaterialInstanceConstant, ue.MaterialInstanceConstantFactoryNew())
    MEL.set_material_instance_parent(m, mi)
    o = m.get_editor_property('base_property_overrides')
    o.set_editor_property('override_two_sided', True); o.set_editor_property('two_sided', True)
    m.set_editor_property('base_property_overrides', o); MEL.update_material_instance(m)
    return m


def share_tank(folder):
    """The level's own tank is what a car hits. In a round nobody sees it, because the real tank with its moving parts stands in the same place.
    It wears that one's paint, so the same pictures aren't loaded twice."""
    for name in ('Water_tank', 'Water_tank_trim'):
        if not EAL.does_asset_exist(f'{folder}/{name}'): continue
        mesh = EAL.load_asset(f'{folder}/{name}'); slots = mesh.get_editor_property('static_materials')
        paint = [f"{MATS}/MI_tank_{clean(str(s.get_editor_property('imported_material_slot_name')) or str(s.get_editor_property('material_slot_name')))}" for s in slots]
        gone = [p for p in paint if not EAL.does_asset_exist(p)]
        if gone: say(name, 'keeps its own pictures, because the real tank is not imported yet:', *gone); continue
        if SM.get_nanite_settings(mesh).get_editor_property('enabled'): nanite(mesh, False, True)
        for i, p in enumerate(paint):
            if slots[i].get_editor_property('material_interface') != EAL.load_asset(p): mesh.set_material(i, EAL.load_asset(p))
        say(name, 'shares the paint of the real tank,', len(paint), 'kinds')


def make_meshes():
    layout = json.load(open(os.path.join(MAP_CACHE, 'layout.json'), encoding='utf8'))
    info = {m['file']: m for m in layout['meshes'].values() if not (SETTINGS.get('tank_from') and m['role'] in ('tank', 'tank_trim'))}  # a borrowed tank is there already
    # Importing is slow, so pieces whose file and settings are the same as last time are left alone.
    memo = os.path.join(CACHE, 'imported.json') if MAP == 'Coast' else MAP_CACHE + '_imported.json'
    old = json.load(open(memo)) if os.path.exists(memo) else {}
    new = {n: hashlib.sha1(open(os.path.join(MAP_CACHE, n + '.glb'), 'rb').read() + json.dumps([MESH_RECIPE + (i['role'] == 'tank_trim'), i['role'], i['material']]).encode()).hexdigest() for n, i in info.items()}
    have = {p.split('/')[-1].split('.')[0] for p in EAL.list_assets(MESH)} if EAL.does_directory_exist(MESH) else set()
    todo = {n for n in new if old.get(n) != new[n] or n not in have}
    for gone in have - set(new): EAL.delete_asset(f'{MESH}/{gone}')
    if todo: say('importing', len(todo), 'of', len(new), 'pieces')
    for name, mesh in (import_meshes(os.path.basename(MAP_CACHE), MESH, todo) if todo else {}).items():
        role = info[name]['role']
        solid = role in ('ground', 'solid', 'tank', 'gate')
        slots = mesh.get_editor_property('static_materials') if info[name]['painted'] and role != 'pool' else []
        for i, s in enumerate(slots):
            label = str(s.get_editor_property('imported_material_slot_name')) or str(s.get_editor_property('material_slot_name'))
            mi = EAL.load_asset(f'{PAINT}/MI_{clean(label)}') or EAL.load_asset(f'{PAINT}/MI_{clean(info[name]["material"])}')
            if not mi: raise RuntimeError(f'no material for {name}: {label}')
            if re.search(CLOTH, name, re.I): mi = both_sides(mi)
            mesh.set_material(i, mi)
        if role in ('pool', 'falls'):
            for i in range(len(mesh.get_editor_property('static_materials'))): mesh.set_material(i, EAL.load_asset(MATS + ('/MI_Pool' if role == 'pool' else '/M_Falls')))
        nanite(mesh, role not in ('pool', 'falls', 'tank', 'tank_trim'), solid)  # Nanite can't draw the tank's glass, and share_tank puts paint on it that isn't made for Nanite
        body = mesh.get_editor_property('body_setup')
        if solid:
            body.set_editor_property('collision_trace_flag', ue.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        else:
            SM.remove_collisions(mesh)
            if role == 'knock': SM.add_simple_collisions(mesh, ue.ScriptCollisionShapeType.NDOP18)
    share_tank(MESH)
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


def make_light(m, spawn, place, paint=None):
    """Sun, sky, haze and colours, shared by every level. The sun keeps the angle it has in Blender. paint: the folder for a sky of its own."""
    paint = paint or (PAINT if MAP != 'Coast' else None)
    look = SETTINGS['look']
    d = ue.Vector(-m[0][2], m[1][2], -m[2][2])
    sun = spawn(ue.DirectionalLight, 'Sun', ue.Vector(0, 0, 5000), ue.MathLibrary.make_rot_from_x(d))
    c = sun.light_component; c.set_mobility(ue.ComponentMobility.MOVABLE)
    c.set_intensity(look['sun']); c.set_light_color(ue.LinearColor(*look['sun_color'], 1), True)
    c.set_editor_property('light_source_angle', 1.2)
    sky = place(EAL.load_asset('/Engine/EngineSky/SM_SkySphere'), ue.Transform(scale=ue.Vector(400, 400, 400)), 'Sky', 'NoCollision', shadow=False)
    sky.static_mesh_component.set_material(0, EAL.load_asset(MATS + '/M_Sky'))
    if paint:
        own = fresh('MI_Sky', paint, ue.MaterialInstanceConstant, ue.MaterialInstanceConstantFactoryNew()); MEL.set_material_instance_parent(own, EAL.load_asset(MATS + '/M_Sky'))
        middle = look.get('sky_middle') or [(a + b) / 2 for a, b in zip(look['sky_horizon'], look['sky_top'])]
        for k, c in (('Horizon', look['sky_horizon']), ('Middle', middle), ('Top', look['sky_top'])): MEL.set_material_instance_vector_parameter_value(own, k, ue.LinearColor(*c, 1))
        for k, c in (('Power', look['sky_power']), ('MiddleAt', look.get('sky_middle_at', .5))): MEL.set_material_instance_scalar_parameter_value(own, k, c)
        MEL.update_material_instance(own); sky.static_mesh_component.set_material(0, own)
    amb = spawn(ue.SkyLight, 'Sky light', ue.Vector(0, 0, 3000)); c = amb.light_component
    c.set_mobility(ue.ComponentMobility.MOVABLE); c.set_intensity(look['sky_light']); c.set_light_color(ue.LinearColor(*look['sky_light_color'], 1)); c.set_editor_property('lower_hemisphere_is_black', False)
    c.set_editor_property('lower_hemisphere_color', ue.LinearColor(*look['ground_bounce'], 1))
    fog = spawn(ue.ExponentialHeightFog, 'Sea haze', ue.Vector(0, 0, 0)); c = fog.component
    c.set_editor_property('fog_density', look['haze']); c.set_editor_property('fog_height_falloff', .02)
    c.set_editor_property('fog_inscattering_luminance', ue.LinearColor(*look['haze_color'], 1)); c.set_editor_property('start_distance', 9000)
    c.set_editor_property('fog_max_opacity', .8)
    if look.get('haze_spares_sky'):  # otherwise it paints the whole sky in its own colour
        far = sky.get_actor_bounds(False)[1].z * .8; c.set_editor_property('fog_cutoff_distance', far); say('the haze ends at', round(far / 100), 'm, before the sky')
    pp = spawn(ue.PostProcessVolume, 'Look'); pp.set_editor_property('unbound', True)
    s = pp.get_editor_property('settings')
    for k, v in dict(auto_exposure_method=ue.AutoExposureMethod.AEM_MANUAL, auto_exposure_apply_physical_camera_exposure=False, auto_exposure_bias=look['exposure'],
                     bloom_intensity=.35, vignette_intensity=.18, ambient_occlusion_intensity=.6, ambient_occlusion_radius=120., motion_blur_amount=0.,
                     color_saturation=ue.Vector4(1, 1, 1, look['saturation']), color_contrast=ue.Vector4(1, 1, 1, look['contrast']),
                     film_slope=look['film_slope'], expand_gamut=0., white_temp=look['warmth'], white_tint=look['tint'], blue_correction=.6, film_toe=look['film_toe']).items():
        s.set_editor_property('override_' + k, True); s.set_editor_property(k, v)
    pp.set_editor_property('settings', s)


def place_falls(f, mesh, place, dark=None):
    """Two sheets: one with gaps in front, a darker one just behind it."""
    if not dark:
        dark = EAL.load_asset(MATS + '/MI_Falls_Back'); MEL.set_material_instance_scalar_parameter_value(dark, 'Width', f['width'])
    place(mesh, ue.Transform(), f['mesh'], 'NoCollision', shadow=False)
    back = ue.Transform(location=ue.Vector(-f['face'][0] * 38, f['face'][1] * 38, -6))
    place(mesh, back, f['mesh'] + ' back', 'NoCollision', shadow=False).static_mesh_component.set_material(0, dark)


def place_sea(falls, pools, low, high, spawn):
    """The sea around everything between low and high, in cm. Pools flow towards the nearest waterfall."""
    sheet = '/Game/Art/Water/Sea'
    if not EAL.does_asset_exist(sheet):
        mesh = import_meshes('water', '/Game/Art/Water')['Sea']; nanite(mesh, False, True); SM.remove_collisions(mesh); mesh.set_material(0, EAL.load_asset(MATS + '/M_Sea'))
    sea = spawn(ue.Sea, 'Sea', ue.Vector(0, 0, SETTINGS['water_level_m'] * 100))
    sea.get_editor_property('sheet').set_static_mesh(EAL.load_asset(sheet))
    sea.set_editor_property('area_min', low); sea.set_editor_property('area_max', high)
    flip = lambda v, k=1: ue.Vector(v[0] * k, -v[1] * k, v[2] * k)
    def fall(f):
        s = ue.SeaFall()
        for k, v in dict(foot=flip(f['foot'], 100), across=flip(f['across']), face=flip(f['face']), width=f['width'] * 100, height=(f['top'][2] - f['foot'][2]) * 100).items(): s.set_editor_property(k, v)
        return s
    sea.set_editor_property('falls', [fall(f) for f in falls])
    for p in pools:
        lo, hi = p.get_actor_bounds(False); near = min(falls, key=lambda f: (flip(f['top'], 100) - lo).length(), default=None)
        if not near: continue
        way = flip(near['top'], 100) - lo; way.z = 0; way = way / max(way.length(), 1)
        look = '/Game/Art/Materials/MI_Pool'
        MEL.set_material_instance_vector_parameter_value(EAL.load_asset(look), 'Stream', ue.LinearColor(way.x * .9, way.y * .9, 0, 0))
    say('sea with', len(falls), 'waterfalls and', len(pools), 'pools')


def make_map():
    layout = json.load(open(os.path.join(MAP_CACHE, 'layout.json'), encoding='utf8'))
    info = {m['file']: m for m in layout['meshes'].values()}
    look = SETTINGS['look']
    levels = ue.get_editor_subsystem(ue.LevelEditorSubsystem)
    actors = ue.get_editor_subsystem(ue.EditorActorSubsystem)
    path = f'/Game/Maps/{MAP}'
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

    # A map can use the finished tank of another one. That tank is stored where it stands there, so it moves by the difference.
    lent = SETTINGS.get('tank_from')
    if lent:
        share_tank('/Game/Art/Map' if lent == 'Coast' else f'/Game/Art/Maps/{lent}/Meshes')
        there = json.load(open(os.path.join(CACHE, 'map' if lent == 'Coast' else f'map-{lent}', 'layout.json'), encoding='utf8'))
        a, b = (l['markers']['Tank']['matrix'] for l in (layout, there)); move = ue.Transform(location=ue.Vector((a[0][3] - b[0][3]) * 100, -(a[1][3] - b[1][3]) * 100, (a[2][3] - b[2][3]) * 100))
        for p in there['places']:
            if p['role'] in ('tank', 'tank_trim'): place(EAL.load_asset(f"{'/Game/Art/Map' if lent == 'Coast' else f'/Game/Art/Maps/{lent}/Meshes'}/{p['mesh']}"), move, p['mesh'], 'BlockAll' if p['role'] == 'tank' else 'NoCollision', shadow=p['role'] == 'tank')

    batches, geyser, pools = {}, None, []
    trunks = []
    tank = [r[3] for r in layout['markers']['Tank']['matrix'][:2]]
    turned = layout['markers']['Tank']['matrix']; ahead = math.atan2(turned[1][0], turned[0][0])
    def in_garage(x, y):
        """On the garage's floor, or on one of the two ramps in front of it."""
        x, y = x - tank[0], y - tank[1]; across, along = x * math.cos(ahead) + y * math.sin(ahead), y * math.cos(ahead) - x * math.sin(ahead)
        return math.hypot(x, y) < 12.5 or abs(across) < 4.6 and abs(along) < 17.5
    for p in layout['places']:
        if lent and p['role'] in ('tank', 'tank_trim'): continue
        # Nothing grows through the floor of the garage or its ramps.
        if p['role'] in ('plant', 'foliage') and in_garage(p['matrix'][0][3], p['matrix'][1][3]): continue
        mesh = EAL.load_asset(f'{MESH}/{p["mesh"]}') if p['mesh'] and p['role'] != 'plant' else None; role = p['role']; t = transform(p['matrix'])
        if role == 'pool': pools.append(place(mesh, t, p['mesh'], 'NoCollision', shadow=False))
        elif role == 'falls': place_falls(next(f for f in layout['falls'] if f['mesh'] == p['mesh']), mesh, place)
        elif role in ('ground', 'skin', 'effect', 'tank', 'tank_trim', 'gate'):
            place(mesh, t, p['mesh'], 'BlockAll' if role in ('ground', 'tank', 'gate') else 'NoCollision', move=role == 'gate', shadow=role not in ('effect', 'skin', 'tank_trim'))
        elif role == 'geyser':
            geyser = (t, p['trigger_radius_m'])
        elif role == 'knock':
            a = place(mesh, t, p['mesh'], 'PhysicsActor', move=True, shadow=SETTINGS.get('knock_shadow', True)); c = a.static_mesh_component
            c.set_simulate_physics(True); c.set_mass_override_in_kg('None', 35, True)
        elif role == 'solid' and p['mesh'].endswith('_Solid'):
            # The simple shape that stops the car inside a detailed piece, like 'Boat House Solid'. Never drawn, like the palm trunks below.
            c = place(mesh, t, p['mesh'], 'BlockAll', shadow=False); c.static_mesh_component.set_visibility(False); c.set_actor_hidden_in_game(True)
        elif role == 'solid' and re.search(SETTINGS['camera_sees_through'], p['mesh']):
            # One by one, so a single house can turn see-through while it's between the camera and the car.
            place(mesh, t, p['mesh'], 'BlockAll').static_mesh_component.set_editor_property('component_tags', ['Fades'])
        else:
            batches.setdefault((p['mesh'], role), []).append(t)
            if role == 'palm':
                k = info[p['mesh']]['trunk']
                a, b = (t.transform_location(ue.Vector(v[0] * 100, -v[1] * 100, v[2] * 100)) for v in (k['a'], k['b']))
                trunks.append((a, b, k['r'] * 100 * t.scale3d.z))
    held = spawn(ue.ArtInstances, 'Plants, rocks and props')
    place_plants({n: ts for (n, r), ts in batches.items() if r == 'plant'}, held, spawn)
    for (name, role), ts in sorted(batches.items()):
        if role == 'plant': continue
        cull = look['small_plant_distance'] * 100 if role == 'foliage' else 0
        held.add_batch(EAL.load_asset(f'{MESH}/{name}'), ts, 'BlockAll' if role == 'solid' else 'NoCollision', cull,
                       (role != 'backdrop' or 'Tuff' in name) and not (role == 'foliage' and re.search('oats|Shingle', name)) and not re.search(SETTINGS.get('no_shadow', '^$'), name))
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
    dm.set_editor_property('map_name', MAP); dm.set_editor_property('desert', SETTINGS.get('ground') == 'desert_ground')
    dm.set_editor_property('play_min', ue.Vector(box.min.x + edge, box.min.y + edge, min(-1500, box.min.z - 1500)))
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
        g.set_editor_property('radius', geyser[1] * 100)
        if gun := SETTINGS.get('cannon'):  # one that aims at a spot
            at = geyser[0].translation - ue.Vector(0, 0, 130); m = gun['muzzle']; t = gun['target']
            g.set_editor_property('target', ue.Vector(t[0] * 100, -t[1] * 100, t[2] * 100)); g.set_editor_property('seconds', gun['seconds']); g.set_editor_property('muzzle', at + ue.Vector(m[0] * 100, -m[1] * 100, m[2] * 100))

    more = ue.Vector(9000, 9000, 0)  # rocks stand in the sea beyond the ground too
    if SETTINGS.get('sea', True): place_sea(layout['falls'], pools, box.min - more, box.max + more, spawn)
    if SETTINGS['gulls']: place_birds(SETTINGS['gulls'], spawn)

    make_light(layout['suns'][0]['matrix'], spawn, place)
    levels.save_current_level()
    say('map', len(layout['places']), 'placements,', len(batches), 'batches,', len(trunks), 'palm trunks')


exec(compile(open(os.path.join(ROOT, 'Tools', 'build_round.py'), encoding='utf8').read(), 'build_round.py', 'exec'))
exec(compile(open(os.path.join(ROOT, 'Tools', 'build_effects.py'), encoding='utf8').read(), 'build_effects.py', 'exec'))
for stage, fn in (('materials', make_materials), ('thin', lambda: make_painted(['M_Thin'])), ('paint', make_paint), ('plants', make_plants), ('car', make_car), ('cars', make_cars), ('driver', make_driver), ('drivers', make_drivers), ('meshes', make_meshes), *ROUND_STAGES, *EFFECT_STAGES, ('map', make_map)):
    if stage not in STAGES: continue
    if MAP != 'Coast' and stage not in ('paint', 'plants', 'meshes', 'map'): say('skipped', stage, 'because all maps share it. Run it without -Map'); continue
    try:
        fn()
        EAL.save_directory('/Game/Art', only_if_is_dirty=True, recursive=True)
        settle()
        say('OK', stage)
    except Exception:
        ue.log_error('WB: FAILED ' + stage + '\n' + traceback.format_exc())
        if stage not in dict((*ROUND_STAGES, *EFFECT_STAGES)): break  # these stand on their own, so the others still run
_earlier = instanced_paints.allow()  # the models that were imported before the import did this by itself
if _earlier: settle(); say(len(_earlier), 'paints of models imported earlier got a parent of ours, so they may be drawn instanced')
