"""Makes /Game/Maps/Tide, the level of Tower Defense: the coast's sun, sky, haze and picture settings, and nothing else.
The island is built by the game when somebody picks it (ATideLand), so all twelve share this one level. Stage: tide.
"""


def make_tide():
    layout = json.load(open(os.path.join(CACHE, 'map', 'layout.json'), encoding='utf8'))
    levels, actors = ue.get_editor_subsystem(ue.LevelEditorSubsystem), ue.get_editor_subsystem(ue.EditorActorSubsystem)
    path = '/Game/Maps/Tide'
    if EAL.does_asset_exist(path):
        levels.load_level(path)
        actors.destroy_actors([a for a in actors.get_all_level_actors() if not isinstance(a, ue.WorldSettings)])
    else: levels.new_level(path)

    def spawn(cls, label, loc=ue.Vector(), rot=ue.Rotator()):
        a = actors.spawn_actor_from_class(cls, loc, rot); a.set_actor_label(label); return a

    def place(mesh, t, label, collide, move=False, shadow=True):
        a = spawn(ue.StaticMeshActor, label, t.translation, t.rotation.rotator()); a.set_actor_scale3d(t.scale3d); c = a.static_mesh_component
        c.set_mobility(ue.ComponentMobility.STATIC); c.set_static_mesh(mesh); c.set_collision_profile_name(collide); c.set_editor_property('cast_shadow', shadow)
        return a

    make_light(layout['suns'][0]['matrix'], spawn, place)
    # The camera stands far above the island, and the coast's haze begins at 90 m.
    for a in actors.get_all_level_actors():
        if isinstance(a, ue.ExponentialHeightFog): a.component.set_editor_property('start_distance', 90000)
    dm = spawn(ue.DriveMap, 'Drive map'); dm.set_editor_property('map_name', 'Tide'); dm.set_editor_property('water_level', -150)
    dm.set_editor_property('play_min', ue.Vector(-20000, -20000, -3000)); dm.set_editor_property('play_max', ue.Vector(20000, 20000, 60000))
    world = ue.get_editor_subsystem(ue.UnrealEditorSubsystem).get_editor_world()
    world.get_world_settings().set_editor_property('default_game_mode', ue.TideGameMode)
    levels.save_current_level()
    say('the level of tower defense')


def make_tide_merged():
    """Merged towers stand close together here, so each shows only the big thing in its middle and leaves out the two towers beside it. The rounds keep their own paints: these are copies.
    Only is what stays, in the model's own cm: from and to across, then the height from which everything stays. Without the copies the game draws the whole model."""
    for kind in ('M_Merged', 'M_MergedFar', 'M_MergedGlass', 'M_MergedOne', 'M_MergedOneFar'):
        if not EAL.does_asset_exist(f'{MATS}/{kind}'): say('tide merged: no', kind); continue
        mine = f'{MATS}/M_Tide{kind[2:]}'
        if EAL.does_asset_exist(mine): EAL.delete_asset(mine)
        m = EAL.duplicate_asset(f'{MATS}/{kind}', mine); g = Graph(m); g.y = 4000
        pos = g.node('TransformPosition', transform_source_type=ue.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_WORLD, transform_type=ue.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_INSTANCE)
        g.link(g.node('WorldPosition', world_position_shader_offset=ue.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS), pos)
        flat = g.node('VertexInterpolator'); g.link(pos, flat)
        only = g.vector('Only', (-1e6, 1e6, 1e6, 0))
        keep = custom(g, 'return (P.x > O.x && P.x < O.y) || P.z > O.z ? 1 : 0;', [('P', flat), ('O', (only, 'RGBA'))], 1, 'Only')
        prop = 'OPACITY' if 'Glass' in kind else 'OPACITY_MASK'; slot = getattr(ue.MaterialProperty, 'MP_' + prop)
        was, pin = MEL.get_material_property_input_node(m, slot), MEL.get_material_property_input_node_output_name(m, slot)
        if 'Glass' not in kind: m.set_editor_property('blend_mode', ue.BlendMode.BLEND_MASKED)
        g.out(g.mul((was, pin), keep) if was else keep, prop)
        MEL.recompile_material(m); EAL.save_loaded_asset(m)
    say('the paints of merged towers in tower defense')


def make_tide_marks():
    """One paint for everything FTideMarks puts together from plain shapes. Colour and glow come with each shape, so all drums are one draw, and not one for each colour."""
    m = fresh('M_TideMarks', MATS, ue.Material, ue.MaterialFactoryNew()); g = Graph(m)
    m.set_editor_property('used_with_instanced_static_meshes', True)
    color = g.node('PerInstanceCustomData3Vector', data_index=0)
    g.out(color, 'BASE_COLOR'); g.out(g.num(.55), 'ROUGHNESS'); g.out(g.num(0), 'METALLIC'); g.out(g.num(.4), 'SPECULAR')
    g.out(g.mul(color, g.node('PerInstanceCustomData', data_index=3)), 'EMISSIVE_COLOR')
    MEL.recompile_material(m); EAL.save_loaded_asset(m)
    say('the paint of stages, flags and crowns in tower defense')


ROUND_STAGES += (('tide', make_tide), ('tidemerged', make_tide_merged), ('tidemarks', make_tide_marks))
