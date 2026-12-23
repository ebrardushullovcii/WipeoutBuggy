"""The ground of a desert map. build_content.py runs this for maps with "ground": "desert_ground" in Tools/maps, with its own names in scope."""


def make_ground_material():
    m = fresh('M_Desert', MATS, ue.Material, ue.MaterialFactoryNew()); g = Graph(m)
    m.set_editor_property('used_with_nanite', True)
    m.set_editor_property('tangent_space_normal', False)
    look = SETTINGS['desert']; paint = g.node('VertexColor')
    n = code(g, ('desert_ground.hlsl',), dict(
        Pos=g.op('TruncateLWC', g.node('WorldPosition')), N=g.node('VertexNormalWS'), Paint=dye(g), Sandy=(paint, 'A'), PixelZ=g.node('PixelDepth'),
        Noise=g.node('TextureObjectParameter', parameter_name='Noise', texture=EAL.load_asset(MATS + '/T_Noise'), sampler_type=ue.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR),
        Ripples=g.scalar('Ripples', look['ripples']), Cracks=g.scalar('Cracks', look['cracks']), Layers=g.scalar('Layers', look['layers'])), 3, (('Normal', 3),))
    g.out((n, 'return'), 'BASE_COLOR'); g.out((n, 'Normal'), 'NORMAL')
    g.out(g.num(.86), 'ROUGHNESS'); g.out(g.num(.25), 'SPECULAR')
    MEL.recompile_material(m)
    return m
