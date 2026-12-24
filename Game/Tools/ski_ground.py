"""The snow of the ski valley. build_content.py runs this for maps with "ground": "ski_ground" in Tools/maps, with its own names in scope.

A race or another map can use it too. Its ground needs the paint in Dye with "groomed" in its alpha, and the UV layers Piste and Jumps, see art/map-ski/look/ground.py."""


def make_ground_material():
    m = fresh('M_Snow', MATS, ue.Material, ue.MaterialFactoryNew()); g = Graph(m)
    m.set_editor_property('used_with_nanite', True)
    m.set_editor_property('tangent_space_normal', False)
    look = SETTINGS['snow']; paint = g.node('VertexColor')
    n = code(g, ('ski_ground.hlsl',), dict(
        Pos=g.op('TruncateLWC', g.node('WorldPosition')), Eye=g.op('TruncateLWC', g.node('CameraPositionWS')), N=g.node('VertexNormalWS'), Paint=dye(g), Groomed=(paint, 'A'), PixelZ=g.node('PixelDepth'),
        Piste=g.node('TextureCoordinate', coordinate_index=0), Jumps=g.node('TextureCoordinate', coordinate_index=1),
        Noise=g.node('TextureObjectParameter', parameter_name='Noise', texture=EAL.load_asset(MATS + '/T_Noise'), sampler_type=ue.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR),
        Grooves=g.scalar('Grooves', look['grooves']), Drifts=g.scalar('Drifts', look['drifts']), Marks=g.scalar('Marks', look['marks']), Sparkle=g.scalar('Sparkle', look['sparkle']), Blueness=g.scalar('Blue', look['blue'])), 3, (('Normal', 3), ('Glint', 3)))
    g.out((n, 'return'), 'BASE_COLOR'); g.out((n, 'Normal'), 'NORMAL'); g.out((n, 'Glint'), 'EMISSIVE_COLOR')
    g.out(g.num(.72), 'ROUGHNESS'); g.out(g.num(.3), 'SPECULAR')
    MEL.recompile_material(m)
    return m
