"""The hot air around the mirage. Part of build_content.py, run by build_round.py with its helpers. SmallRedwater.cpp puts it on a cylinder around the lake."""


def make_haze():
    # A see-through shell with no colour of its own. It only bends what's behind it.
    m = fresh('M_Haze', MATS, ue.Material, ue.MaterialFactoryNew()); g = Graph(m)
    for k, v in dict(shading_model=ue.MaterialShadingModel.MSM_UNLIT, blend_mode=ue.BlendMode.BLEND_TRANSLUCENT, refraction_method=ue.RefractionMode.RM_2D_OFFSET).items(): m.set_editor_property(k, v)
    here = g.op('TruncateLWC', g.node('WorldPosition', world_position_shader_offset=ue.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS))
    push = code(g, ('haze.hlsl',), dict(Pos=here, Normal=g.node('VertexNormalWS'), PixelZ=g.node('PixelDepth'), T=g.node('Time'), Floor=g.scalar('Floor', 0), High=g.scalar('High', 900), Strength=g.scalar('Strength', 0)), 2)
    g.out(g.node('Constant3Vector', constant=ue.LinearColor(0, 0, 0)), 'EMISSIVE_COLOR'); g.out(g.num(0), 'OPACITY'); g.out(push, 'REFRACTION')
    MEL.recompile_material(m)
    say('haze ready')


ROUND_STAGES += (('haze', make_haze),)
