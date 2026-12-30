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


ROUND_STAGES += (('tide', make_tide),)
