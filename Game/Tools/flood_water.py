"""Opaque water that really runs along its sheets, for races with "moving_water" in Tools/races. build_race.py runs this with its own names in scope.

Every sheet with the paint 'Flood • moving water' needs two UV layers: UVMap in metres across and along, and Foam with how white it is and how fast it drifts sideways, see art/race-drain/look/water.py.
Its speed, foam and waves are in MPC_Flood, one for all sheets, so the F1 menu can change them while you play."""


def make_moving_water():
    look = SETTINGS['moving_water']
    c = fresh('MPC_Flood', LOOKS, ue.MaterialParameterCollection, ue.MaterialParameterCollectionFactoryNew())
    if not c.get_editor_property('scalar_parameters'):
        def number(name, v): p = ue.CollectionScalarParameter(); p.set_editor_property('parameter_name', name); p.set_editor_property('default_value', v); return p
        c.set_editor_property('scalar_parameters', [number('Speed', look['speed']), number('Whites', 1), number('Ripple', 1)])
    m = fresh('M_Flood', LOOKS, ue.Material, ue.MaterialFactoryNew()); g = Graph(m)
    for k in ('used_with_nanite', 'used_with_instanced_static_meshes'): m.set_editor_property(k, True)
    n = code(g, ('flood.hlsl',), dict(
        Uv=g.node('TextureCoordinate', coordinate_index=0), Cover=g.node('TextureCoordinate', coordinate_index=1), T=g.node('Time'), Paint=dye(g), PixelZ=g.node('PixelDepth'),
        Waves=g.node('TextureObjectParameter', parameter_name='Waves', texture=EAL.load_asset(MATS + '/water'), sampler_type=ue.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR), Bright=g.vector('Bright', look['white'] + [1]),
        **{k: g.node('CollectionParameter', collection=c, parameter_name=k) for k in ('Speed', 'Whites', 'Ripple')}), 3, (('Normal', 3), ('Glow', 3), ('Rough', 1)))
    g.out((n, 'return'), 'BASE_COLOR'); g.out((n, 'Normal'), 'NORMAL'); g.out((n, 'Glow'), 'EMISSIVE_COLOR'); g.out((n, 'Rough'), 'ROUGHNESS'); g.out(g.num(look['shine']), 'SPECULAR')
    MEL.recompile_material(m)


def moving_water(mesh):
    """These sheets count metres from the start, so their coordinates need all their digits."""
    b = SM.get_lod_build_settings(mesh, 0); b.set_editor_property('use_full_precision_u_vs', True); SM.set_lod_build_settings(mesh, 0, b)
