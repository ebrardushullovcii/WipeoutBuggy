"""The Road Trip's own materials: ground, ice and water. build_blank.py runs this with build_content.py's names in scope.

The ground uses the same recipes in Tools/shaders as the maps' own grounds, so nothing here has to be kept in step with them."""


def recipe(file):
    """A map's ground, as a block inside a bigger one: what it returned goes into Look."""
    text = open(os.path.join(SHADERS, file), encoding='utf8').read()
    if file == 'ski_ground.hlsl': text = re.sub(r'\bPiste\b', 'Slope', text)  # the trip has a Piste of its own
    head, tail = text.rsplit('\nreturn ', 1)  # the last line only, because the functions above it return things too
    return '{\n' + head + '\nLook = ' + tail + '\n}'


def trip_ground():
    m = fresh('M_TripGround', MATS, ue.Material, ue.MaterialFactoryNew()); g = Graph(m)
    m.set_editor_property('tangent_space_normal', False)
    text = open(os.path.join(SHADERS, 'trip_ground.hlsl'), encoding='utf8').read()
    text = re.sub(r'^\t//recipe (\S+)$', lambda f: recipe(f.group(1)), text, flags=re.M)
    paint = g.node('VertexColor'); uv = lambda i: g.node('TextureCoordinate', coordinate_index=i)
    inputs = dict(Pos=g.op('TruncateLWC', g.node('WorldPosition')), Eye=g.op('TruncateLWC', g.node('CameraPositionWS')), N=g.node('VertexNormalWS'), Dye=dye(g), Own=(paint, 'A'), PixelZ=g.node('PixelDepth'), T=g.node('Time'),
                  Piste=uv(0), Share=uv(1), More=uv(2), Air=uv(3), Belts=g.scalar('Belts', 9), Detail=g.scalar('Detail', 1), Roads=g.scalar('Roads', 1),
                  Noise=g.node('TextureObjectParameter', parameter_name='Noise', texture=EAL.load_asset(MATS + '/T_Noise'), sampler_type=ue.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR))
    n = code(g, ('trip_ground.hlsl',), inputs, 3, (('Normal', 3), ('Rough', 1), ('Glint', 3)))
    n.set_editor_property('code', text)
    g.out((n, 'return'), 'BASE_COLOR'); g.out((n, 'Normal'), 'NORMAL'); g.out((n, 'Rough'), 'ROUGHNESS'); g.out((n, 'Glint'), 'EMISSIVE_COLOR')
    # Only wet ground shines. On dry ground the sky's light lay like a pale veil over every colour, most of all far away.
    g.out(g.op('Saturate', g.op('Subtract', g.num(.33), g.mul((n, 'Rough'), g.num(.5)))), 'SPECULAR')
    MEL.recompile_material(m)
    EAL.save_loaded_asset(m)


def own_ground(name, file, **numbers):
    """The ground of a land that no map has. It never lies on a tile with another one, so it is a material by itself."""
    m = fresh(name, MATS, ue.Material, ue.MaterialFactoryNew()); g = Graph(m)
    m.set_editor_property('tangent_space_normal', False)
    paint = g.node('VertexColor'); uv = lambda i: g.node('TextureCoordinate', coordinate_index=i)
    inputs = dict(Pos=g.op('TruncateLWC', g.node('WorldPosition')), Eye=g.op('TruncateLWC', g.node('CameraPositionWS')), N=g.node('VertexNormalWS'), Dye=dye(g), Own=(paint, 'A'), PixelZ=g.node('PixelDepth'), T=g.node('Time'),
                  Piste=uv(0), More=uv(1), Detail=g.scalar('Detail', 1), Roads=g.scalar('Roads', 1), Lamps=g.scalar('Lamps', 1), **{k: g.scalar(k, v) for k, v in numbers.items()},
                  Noise=g.node('TextureObjectParameter', parameter_name='Noise', texture=EAL.load_asset(MATS + '/T_Noise'), sampler_type=ue.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR))
    n = code(g, (file,), inputs, 3, (('Normal', 3), ('Rough', 1), ('Glint', 3)))
    g.out((n, 'return'), 'BASE_COLOR'); g.out((n, 'Normal'), 'NORMAL'); g.out((n, 'Rough'), 'ROUGHNESS'); g.out((n, 'Glint'), 'EMISSIVE_COLOR'); g.out(g.num(.3), 'SPECULAR')
    MEL.recompile_material(m)
    EAL.save_loaded_asset(m)


def like(name, parent, **values):
    """An instance with a few numbers of its own."""
    mi = fresh(name, MATS, ue.MaterialInstanceConstant, ue.MaterialInstanceConstantFactoryNew())
    MEL.set_material_instance_parent(mi, EAL.load_asset(f'{MATS}/{parent}'))
    for k, v in values.items(): MEL.set_material_instance_scalar_parameter_value(mi, k, v)
    MEL.update_material_instance(mi); EAL.save_loaded_asset(mi)


trip_ground()
own_ground('M_TripPark', 'trip_park.hlsl')
own_ground('M_TripCity', 'trip_city.hlsl')
own_ground('M_TripNap', 'trip_nap.hlsl')
like('MI_TripSkin', 'M_Painted', Freq=.72, Rough=.5, Bump=.15, Mottle=.45)
like('MI_TripIce', 'M_Painted', Freq=.3, Rough=.12, Bump=.03, Mottle=.35)
like('MI_TripWater', 'M_Sea', Open=0, Murk=1)
say('trip', 'ground, skins, ice and water')
