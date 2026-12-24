"""The ground of the cruise ship: planks, tiles, a rope net and the wedding cake. build_content.py runs this for maps with "ground": "deck_ground" in Tools/maps, with its own names in scope."""


def make_ground_material():
    make_deck('M_Deck_Paint', True)
    return make_deck('M_Deck', False)


def make_deck(name, on_top):
    """on_top: for the lines and words that lie a few centimetres above the deck. From far away they'd sink into it, so they come a little towards the camera."""
    m = fresh(name, MATS, ue.Material, ue.MaterialFactoryNew()); g = Graph(m)
    m.set_editor_property('used_with_nanite', True)
    m.set_editor_property('used_with_instanced_static_meshes', on_top)
    m.set_editor_property('tangent_space_normal', False)
    look = SETTINGS['deck']; paint = g.node('VertexColor'); cake = look['cake']; four = lambda name, v: rgba(g, name, [float(c) for c in v] + [0.] * (4 - len(v)))
    n = code(g, ('deck_ground.hlsl',), dict(
        Pos=g.op('TruncateLWC', g.node('WorldPosition')), N=g.node('VertexNormalWS'), Paint=dye(g), Kind=(paint, 'A'), PixelZ=g.node('PixelDepth'),
        Noise=g.node('TextureObjectParameter', parameter_name='Noise', texture=EAL.load_asset(MATS + '/T_Noise'), sampler_type=ue.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR),
        Planks=g.scalar('Planks', look['planks']), Tiles=g.scalar('Tiles', look['tiles']), Ropes=g.scalar('Ropes', look['ropes']), Slopes=g.scalar('Slopes', look['slopes']),
        Cake=four('Cake', cake['middle'] + cake['foot']), Half=four('Half', cake['half'] + [cake['deck']]), Top=four('Top', cake['top']), Sharp=g.scalar('Sharp', 0 if on_top else 1), Deep=g.scalar('DyeGamma', SETTINGS['look']['dye_gamma'])), 3, (('Normal', 3), ('Rough', 1)))
    g.out((n, 'return'), 'BASE_COLOR'); g.out((n, 'Normal'), 'NORMAL'); g.out((n, 'Rough'), 'ROUGHNESS'); g.out(g.num(.3), 'SPECULAR')
    if on_top:
        place = g.node('WorldPosition', world_position_shader_offset=ue.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS)
        to_eye = g.op('TruncateLWC', g.op('Subtract', g.node('CameraPositionWS'), place))
        g.out(g.mul(to_eye, g.scalar('TowardsEye', .003)), 'WORLD_POSITION_OFFSET')
    MEL.recompile_material(m)
    return m
