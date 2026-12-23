"""Rebuilds /Game/Art/Race and /Game/Maps/SaltRush from ArtCache. Run by Import-Race.ps1 inside the Unreal editor.

Stages (environment variable WB_RACE, comma separated): track, rivals, items, map, hud
Uses the helpers and master materials of build_content.py, so that has to have run once.
"""
import os
os.environ['WB_STAGES'] = 'none'
exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'build_content.py'), encoding='utf8').read(), 'build_content.py', 'exec'))

STAGES = os.environ.get('WB_RACE', 'track,rivals,items,map').split(',')
RACE = '/Game/Art/Race'
LAYOUT = lambda: json.load(open(os.path.join(CACHE, 'race_track', 'layout.json'), encoding='utf8'))
RECIPE = 3  # raise this when the import settings below change


def props(o, **kw):
    for k, v in kw.items(): o.set_editor_property(k, v)
    return o


def race_materials(layout):
    for name, s in layout['shaders'].items():
        low = name.lower()
        parent = 'M_Water' if 'ripples' in low else 'M_Falls' if 'ice' in low else 'M_Leaf' if 'canopy' in low else 'M_Painted'
        surf = name.split('_')[1].split('.')[0] if name.startswith('Ground_') else 'Wood' if 'cedar' in low else 'Dirt'
        mi = fresh('MI_' + clean(name), RACE + '/Materials', ue.MaterialInstanceConstant, ue.MaterialInstanceConstantFactoryNew())
        MEL.set_material_instance_parent(mi, EAL.load_asset(f'{MATS}/{parent}'))
        for k, v in dict(Freq=s['freq'] or 1, Mottle=1 if s['freq'] else 0, Rough=s['rough'], Glow=s['glow'] * SETTINGS['look']['glow_scale'], Bump=min(s['bump'] * 14, .8)).items():
            MEL.set_material_instance_scalar_parameter_value(mi, k, v)
        mi.set_editor_property('phys_material', EAL.load_asset(f'{MATS}/PM_{surf}'))
        MEL.update_material_instance(mi)
    # The invisible driving surface only needs to know what it is made of.
    for surf in ('Dirt', 'Wood'):
        mi = fresh('MI_Solid_' + surf, RACE + '/Materials', ue.MaterialInstanceConstant, ue.MaterialInstanceConstantFactoryNew())
        MEL.set_material_instance_parent(mi, EAL.load_asset(f'{MATS}/M_Painted'))
        mi.set_editor_property('phys_material', EAL.load_asset(f'{MATS}/PM_{surf}'))
        MEL.update_material_instance(mi)


SOLID = ('ground', 'solid', 'track_solid')


def make_track():
    layout = LAYOUT(); race_materials(layout)
    info = {m['file']: m for m in layout['meshes'].values()}
    memo = os.path.join(CACHE, 'race_imported.json')
    old = json.load(open(memo)) if os.path.exists(memo) else {}
    dest = RACE + '/Track'
    new = {n: hashlib.sha1(open(os.path.join(CACHE, 'race_track', n + '.glb'), 'rb').read() + json.dumps([RECIPE, i['role'], i['material']]).encode()).hexdigest() for n, i in info.items()}
    have = {p.split('/')[-1].split('.')[0] for p in EAL.list_assets(dest)} if EAL.does_directory_exist(dest) else set()
    todo = {n for n in new if old.get(n) != new[n] or n not in have}
    for gone in have - set(new): EAL.delete_asset(f'{dest}/{gone}')
    if todo: say('importing', len(todo), 'of', len(new), 'pieces')
    for name, mesh in (import_meshes('race_track', dest, todo) if todo else {}).items():
        role = info[name]['role']
        for i, s in enumerate(mesh.get_editor_property('static_materials')):
            label = str(s.get_editor_property('imported_material_slot_name')) or str(s.get_editor_property('material_slot_name'))
            mi = EAL.load_asset(f'{RACE}/Materials/MI_{clean(label)}') or EAL.load_asset(f'{RACE}/Materials/MI_{clean(info[name]["material"])}')
            if not mi: raise RuntimeError(f'no material for {name}: {label}')
            mesh.set_material(i, mi)
        nanite(mesh, role not in ('water', 'track_solid', 'plate'), role in SOLID)
        body = mesh.get_editor_property('body_setup')
        if role in SOLID: body.set_editor_property('collision_trace_flag', ue.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        else:
            SM.remove_collisions(mesh)
            if role == 'knock': SM.add_simple_collisions(mesh, ue.ScriptCollisionShapeType.NDOP18)
    EAL.save_directory('/Game/Art', only_if_is_dirty=True, recursive=True)
    json.dump(new, open(memo, 'w'))
    say('track pieces', len(info))


def import_skinned(folder, file, dest, name, clips):
    """Skeleton, mesh and clips refer to each other, so they are imported in place and only renamed."""
    if EAL.does_directory_exist(dest): EAL.delete_directory(dest)
    import_files([os.path.join(CACHE, folder, file + '.glb')], dest)
    found = {}
    for p in EAL.list_assets(dest, recursive=True):
        found.setdefault(str(EAL.find_asset_data(p).asset_class_path.asset_name), []).append(p.split('.')[0])
    say(name, found.get('SkeletalMesh'), found.get('AnimSequence'))
    if found['SkeletalMesh'][0] != f'{dest}/{name}': EAL.rename_asset(found['SkeletalMesh'][0], f'{dest}/{name}')
    for clip in clips:
        src = next(p for p in found['AnimSequence'] if clip.lower() in p.split('/')[-1].lower())
        if src != f'{dest}/{clip}': EAL.rename_asset(src, f'{dest}/{clip}')
    if not EAL.load_asset(f'{dest}/{name}').get_editor_property('skeleton'): raise RuntimeError(name + ' has no skeleton')


def make_rivals():
    folder = os.path.join(CACHE, 'race_rivals')
    riders = [f[:-4] for f in sorted(os.listdir(folder)) if f.endswith('_Rider.glb')]
    rest = {f[:-4] for f in os.listdir(folder) if f.endswith('.glb') and not f.endswith('_Rider.glb')}
    for mesh in import_meshes('race_rivals', RACE + '/Rivals', rest).values():
        nanite(mesh, False, True); SM.remove_collisions(mesh)
    for r in riders: import_skinned('race_rivals', r, f'{RACE}/Riders/{r[:-6]}', 'Rider', ('Ride', 'Wipeout'))
    say('rivals', len(riders), 'riders', len(rest), 'vehicle parts')


def make_items():
    folder = os.path.join(CACHE, 'race_items')
    rest = {f[:-4] for f in os.listdir(folder) if f.endswith('.glb') and f != 'Seagull.glb'}
    for mesh in import_meshes('race_items', RACE + '/Items', rest).values():
        nanite(mesh, False, True); SM.remove_collisions(mesh)
    import_skinned('race_items', 'Seagull', RACE + '/Seagull', 'Gull', ('Gull_Fly', 'Gull_Grab'))


def make_hud():
    """The approved race HUD pieces, made by race_hud_art.py."""
    folder = os.path.join(CACHE, 'race_hud')
    files = [os.path.join(folder, f) for f in sorted(os.listdir(folder)) if f.endswith('.png')]
    import_files(files, RACE + '/Hud')
    for f in files:
        t = EAL.load_asset(f'{RACE}/Hud/{os.path.basename(f)[:-4]}')
        props(t, compression_settings=ue.TextureCompressionSettings.TC_EDITOR_ICON, mip_gen_settings=ue.TextureMipGenSettings.TMGS_NO_MIPMAPS, lod_group=ue.TextureGroup.TEXTUREGROUP_UI, never_stream=True, srgb=True)
    say('hud', len(files), 'pictures')


def make_race_map():
    layout = LAYOUT(); info = {m['file']: m for m in layout['meshes'].values()}; look = SETTINGS['look']
    levels = ue.get_editor_subsystem(ue.LevelEditorSubsystem); actors = ue.get_editor_subsystem(ue.EditorActorSubsystem)
    path = '/Game/Maps/SaltRush'
    if EAL.does_asset_exist(path):
        levels.load_level(path)
        actors.destroy_actors([a for a in actors.get_all_level_actors() if not isinstance(a, ue.WorldSettings)])
    else: levels.new_level(path)

    def spawn(cls, label, loc=ue.Vector(), rot=ue.Rotator()):
        a = actors.spawn_actor_from_class(cls, loc, rot); a.set_actor_label(label); return a

    def place(mesh, t, label, collide, move=False, shadow=True):
        a = spawn(ue.StaticMeshActor, label, t.translation, t.rotation.rotator()); a.set_actor_scale3d(t.scale3d)
        c = a.static_mesh_component
        c.set_mobility(ue.ComponentMobility.MOVABLE if move else ue.ComponentMobility.STATIC)
        c.set_static_mesh(mesh); c.set_collision_profile_name(collide); c.set_editor_property('cast_shadow', shadow)
        return a

    mesh_of = {n: EAL.load_asset(f'{RACE}/Track/{n}') for n in info}
    batches, trunks, spans = {}, [], []
    for p in layout['places']:
        role, mesh, t = p['role'], mesh_of[p['mesh']], transform(p['matrix'])
        if role in ('ground', 'apron', 'road', 'water', 'effect', 'track_solid'):
            a = place(mesh, t, p['name'], 'BlockAll' if role in ('ground', 'track_solid') else 'NoCollision', shadow=role in ('ground', 'road'))
            if role == 'track_solid': a.set_actor_hidden_in_game(True)
        elif role == 'drop':
            spans.append((p['name'], place(mesh, t, p['name'], 'NoCollision', move=True)))
        elif role == 'knock':
            a = place(mesh, t, p['name'], 'PhysicsActor', move=True); c = a.static_mesh_component
            c.set_simulate_physics(True); c.set_mass_override_in_kg('None', 35, True); a.set_editor_property('tags', ['Drum'])
        else:
            batches.setdefault((p['mesh'], role), []).append(t)
            if role == 'palm':
                k = info[p['mesh']]['trunk']
                a, b = (t.transform_location(ue.Vector(v[0] * 100, -v[1] * 100, v[2] * 100)) for v in (k['a'], k['b']))
                r = k['r'] * 100 * t.scale3d.z
                trunks.append(ue.Transform((a + b) * .5, ue.MathLibrary.make_rot_from_z(b - a), ue.Vector(r / 50, r / 50, max((b - a).length(), 150) / 100)))
    held = spawn(ue.ArtInstances, 'Plants, rocks and props')
    for (name, role), ts in sorted(batches.items()):
        cull = look['small_plant_distance'] * 100 if role in ('foliage', 'pebble') and 'myrtle' not in name.lower() else 0
        held.add_batch(mesh_of[name], ts, 'BlockAll' if role == 'solid' else 'NoCollision', cull, role != 'sky' and not re.search('oats|Shingle', name))
    posts = spawn(ue.ArtInstances, 'Trunks'); posts.set_actor_hidden_in_game(True)
    posts.add_batch(EAL.load_asset('/Engine/BasicShapes/Cylinder'), trunks, 'InvisibleWallDynamic', 0, False)

    # ---- What the race needs to know about the track
    r, marks = layout['route'], layout['markers']
    vec = lambda p: ue.Vector(p[0] * 100, -p[1] * 100, p[2] * 100)
    track = spawn(ue.RaceTrack, 'Race track')
    cuts = [props(ue.RaceCut(), start=c['start'], end=c['end'], length=c['length'], points=[vec(p) for p in c['points']], half=c['half']) for c in r['cuts']]
    props(track, step=r['step'], first=r['first'], length=r['length'], points=[vec(p) for p in r['points']], half=r['half'], bank=r['bank'], cuts=cuts,
          lips=[j['lip'] for j in r['jumps']], gaps=[j['gap'] for j in r['jumps']], bridges=r['bridges'], spans=[a for _, a in sorted(spans, key=lambda s: s[0])],
          grid=[heading(m['matrix']) for n, m in sorted(marks.items()) if n.startswith('Grid')],
          boxes=[vec([m['matrix'][i][3] for i in range(3)]) for n, m in sorted(marks.items()) if n.startswith('Item')], plate=mesh_of['Release_plate'])
    xs, ys = [p[0] for p in r['points']], [-p[1] for p in r['points']]
    resets = [heading(m['matrix']) for n, m in sorted(marks.items()) if n.startswith('Reset')]
    dm = spawn(ue.DriveMap, 'Drive map')
    props(dm, play_min=ue.Vector((min(xs) - 150) * 100, (min(ys) - 150) * 100, -1500), play_max=ue.Vector((max(xs) + 150) * 100, (max(ys) + 150) * 100, 20000),
          water_level=SETTINGS['water_level_m'] * 100, start=heading(marks['Grid 08']['matrix']), recovery=resets)
    make_light(layout['suns'][0]['matrix'], spawn, place)
    ue.get_editor_subsystem(ue.UnrealEditorSubsystem).get_editor_world().get_world_settings().set_editor_property('default_game_mode', ue.RaceGameMode)
    levels.save_current_level()
    say('race map', len(layout['places']), 'placements,', len(batches), 'batches,', len(trunks), 'trunks,', len(spans), 'bridges,', len(resets), 'resets')


for stage, fn in (('track', make_track), ('rivals', make_rivals), ('items', make_items), ('hud', make_hud), ('map', make_race_map)):
    if stage not in STAGES: continue
    try:
        fn()
        EAL.save_directory('/Game/Art', only_if_is_dirty=True, recursive=True)
        say('OK', stage)
    except Exception:
        ue.log_error('WB: FAILED ' + stage + '\n' + traceback.format_exc())
        break
