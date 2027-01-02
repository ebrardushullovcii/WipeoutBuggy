"""Build Road Trip's empty, lit level after the Coast content import. No Blender input."""
import os
os.environ['WB_STAGES'] = 'none'
os.environ['WB_MAP'] = 'Coast'
exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'build_content.py'), encoding='utf8').read(), 'build_content.py', 'exec'))

exec(compile(open(os.path.join(ROOT, 'Tools', 'build_trip.py'), encoding='utf8').read(), 'build_trip.py', 'exec'))

levels = ue.get_editor_subsystem(ue.LevelEditorSubsystem)
actors = ue.get_editor_subsystem(ue.EditorActorSubsystem)
path = '/Game/Maps/Blank'
if EAL.does_asset_exist(path):
    if not levels.load_level(path):
        raise RuntimeError('Cannot open Blank')
    actors.destroy_actors([a for a in actors.get_all_level_actors() if not isinstance(a, ue.WorldSettings)])
elif not levels.new_level(path):
    raise RuntimeError('Cannot make Blank')


def props(o, **values):
    for k, v in values.items():
        o.set_editor_property(k, v)


def spawn(cls, label, loc=ue.Vector(), rot=ue.Rotator()):
    a = actors.spawn_actor_from_class(cls, loc, rot)
    a.set_actor_label(label)
    return a


def sky(mesh, t, label, collide, shadow=False):
    a = spawn(ue.StaticMeshActor, label)
    c = a.static_mesh_component
    c.set_mobility(ue.ComponentMobility.MOVABLE)
    c.set_static_mesh(mesh)
    c.set_collision_profile_name(collide)
    c.set_editor_property('cast_shadow', shadow)
    a.set_actor_scale3d(ue.Vector(400, 400, 400))
    a.set_editor_property('tags', ['TripSky'])
    return a


props(spawn(ue.DriveMap, 'Drive map'), play_min=ue.Vector(-1e12, -1e12, -10000),
      play_max=ue.Vector(1e12, 1e12, 1e6), water_level=-100000,
      start=ue.Transform(location=ue.Vector(0, 0, 1750)))
SETTINGS['look'].update(haze=.016, haze_spares_sky=True)
make_light([[0, 0, .5], [0, 0, .45], [0, 0, .76]], spawn, sky)
world = ue.get_editor_subsystem(ue.UnrealEditorSubsystem).get_editor_world()
world.get_world_settings().set_editor_property('default_game_mode', ue.TripGameMode)
world.get_world_settings().set_editor_property('enable_world_bounds_checks', False)
if not levels.save_current_level():
    raise RuntimeError('Cannot save Blank')
say('map', 'Blank')
