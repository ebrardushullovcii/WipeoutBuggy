"""The ground of the moon: its paint, with sharp edges. build_content.py runs this for maps with "ground": "moon_ground" in Tools/maps, with its own names in scope.

The paint has one colour per metre, so an edge in it fades over a metre. The material works the edges out instead, from how far away things are: art/map-moon/look/build.py writes that into the ground's UV layers."""


def make_ground_material():
    m = fresh('M_Moon', MATS, ue.Material, ue.MaterialFactoryNew()); g = Graph(m)
    m.set_editor_property('used_with_nanite', True)
    m.set_editor_property('tangent_space_normal', False)
    look = SETTINGS['moon']; paint = g.node('VertexColor'); four = lambda name, v: rgba(g, name, [float(c) for c in v] + [0.] * (4 - len(v)))
    n = code(g, ('moon_ground.hlsl',), dict(
        Pos=g.op('TruncateLWC', g.node('WorldPosition')), N=g.node('VertexNormalWS'), Paint=dye(g), Holey=(paint, 'A'), PixelZ=g.node('PixelDepth'),
        Lines=g.node('TextureCoordinate', coordinate_index=0), Spots=g.node('TextureCoordinate', coordinate_index=1),
        Noise=g.node('TextureObjectParameter', parameter_name='Noise', texture=EAL.load_asset(MATS + '/T_Noise'), sampler_type=ue.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR),
        EyeA=four('EyeA', look['eyes'][0]), EyeB=four('EyeB', look['eyes'][1]), Ramp=four('Ramp', look['ramp']), Grin=four('Grin', look['grin']),
        ToothA=four('ToothA', look['teeth'][0]), ToothB=four('ToothB', look['teeth'][1]), ToothC=four('ToothC', look['teeth'][2]),
        Bump=g.scalar('Bump', .42), Sharp=g.scalar('Sharp', 1)), 3, (('Normal', 3),))
    g.out((n, 'return'), 'BASE_COLOR'); g.out((n, 'Normal'), 'NORMAL'); g.out(g.scalar('Rough', .62), 'ROUGHNESS'); g.out(g.num(.3), 'SPECULAR')
    MEL.recompile_material(m)
    return m
