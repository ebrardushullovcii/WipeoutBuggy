"""Rebuilds /Game/Art/Race and /Game/Maps/<track> from ArtCache. Run by Import-Race.ps1 inside the Unreal editor.

Stages (environment variable WB_RACE, comma separated): track, rivals, items, screens, map. boxes and people only paint the item boxes and the spectators again
Uses the helpers and master materials of build_content.py, so that has to have run once.
"""
import os
os.environ['WB_STAGES'] = 'none'
exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'build_content.py'), encoding='utf8').read(), 'build_content.py', 'exec'))

STAGES = os.environ.get('WB_RACE', 'track,rivals,items,screens,map').split(',')
RACE = '/Game/Art/Race'
TRACK = os.environ.get('WB_TRACK', 'SaltRush')  # a row of data/race_tracks.csv
LONG = os.environ.get('WB_LONG', '')  # 'Long' for the longer version that stretch_race.py made: a level and models of its own, next to the usual ones
FOLDER = 'race_' + TRACK + LONG
LAYOUT = lambda: json.load(open(os.path.join(CACHE, FOLDER, 'layout.json'), encoding='utf8'))
RECIPE = 6  # raise this when the import settings below change
# What this race needs beyond the coast's. A race without a file of its own is built with the coast's settings.
_own = os.path.join(ROOT, 'Tools', 'races', TRACK + '.json')
OWN = json.load(open(_own, encoding='utf8')) if os.path.exists(_own) else {}
for _k, _v in OWN.items(): SETTINGS[_k] = {**SETTINGS[_k], **_v} if isinstance(SETTINGS.get(_k), dict) else _v
if OWN.get('plants_from'): PLANT_CACHE, PLANTS = os.path.join(CACHE, 'plants-' + TRACK), f'{RACE}/Plants/{TRACK}'  # it brings its plants along, whichever maps are imported
NANITE = OWN.get('nanite', True)
# A race with a file of its own keeps its paints to itself: two races call theirs the same, but with other values.
# So does a longer version, whoever its track shares them with: its import changes nothing that another level uses.
LOOKS = RACE + '/Materials' + ('/' + TRACK + LONG if OWN or LONG else '')


def props(o, **kw):
    for k, v in kw.items(): o.set_editor_property(k, v)
    return o


if 'moving_water' in OWN: exec(compile(open(os.path.join(ROOT, 'Tools', 'flood_water.py'), encoding='utf8').read(), 'flood_water.py', 'exec'), globals())
if 'floor' in OWN: exec(compile(open(os.path.join(ROOT, 'Tools', 'ship_floor.py'), encoding='utf8').read(), 'ship_floor.py', 'exec'), globals())


def race_materials(layout):
    if 'moving_water' in OWN: make_moving_water()
    if 'floor' in OWN: make_ship_floor()
    for name, s in layout['shaders'].items():
        low = name.lower()
        parent = 'M_Leaf' if 'canopy' in low else 'M_Painted'
        surf = name.split('_')[1].split('.')[0] if name.startswith('Ground_') else 'Wood' if 'cedar' in low else 'Dirt'
        mi = fresh('MI_' + clean(name), LOOKS, ue.MaterialInstanceConstant, ue.MaterialInstanceConstantFactoryNew())
        MEL.set_material_instance_parent(mi, EAL.load_asset(f'{LOOKS}/M_Flood' if 'moving water' in low else f'{LOOKS}/M_ShipFloor' if 'ship floor' in low else f'{MATS}/{parent}'))
        for k, v in dict(DyeGamma=SETTINGS['look']['dye_gamma'], Freq=s['freq'] or 1, Mottle=1 if s['freq'] else 0, Rough=s['rough'], Glow=s['glow'] * SETTINGS['look']['glow_scale'], Bump=min(s['bump'] * 14, .8)).items():
            MEL.set_material_instance_scalar_parameter_value(mi, k, v)
        mi.set_editor_property('phys_material', EAL.load_asset(f'{MATS}/PM_{surf}'))
        if 'enamel' in low:  # the arrows on one of the bend signs are built inside out
            o = mi.get_editor_property('base_property_overrides'); o.set_editor_property('override_two_sided', True); o.set_editor_property('two_sided', True); mi.set_editor_property('base_property_overrides', o)
        MEL.update_material_instance(mi)
    # The invisible driving surface only needs to know what it is made of.
    for surf in ('Dirt', 'Wood', 'Grass'):
        mi = fresh('MI_Solid_' + surf, LOOKS, ue.MaterialInstanceConstant, ue.MaterialInstanceConstantFactoryNew())
        MEL.set_material_instance_parent(mi, EAL.load_asset(f'{MATS}/M_Painted'))
        mi.set_editor_property('phys_material', EAL.load_asset(f'{MATS}/PM_{surf}'))
        MEL.update_material_instance(mi)


SOLID = ('ground', 'solid', 'track_solid')


def river(name, way):
    """Still water that runs one way, in Blender's directions."""
    mi = fresh('MI_River_' + name, LOOKS, ue.MaterialInstanceConstant, ue.MaterialInstanceConstantFactoryNew())
    MEL.set_material_instance_parent(mi, EAL.load_asset(MATS + '/M_Sea'))
    MEL.set_material_instance_vector_parameter_value(mi, 'Stream', ue.LinearColor(way[0] * .9, -way[1] * .9, 0, 0)); MEL.update_material_instance(mi)
    return mi


def falls_back(f):
    """The dark sheet of a waterfall, as wide as this one. The maps share one, and it only fits the last fall that was imported."""
    mi = fresh(f'MI_Falls_Back_{TRACK}{LONG}_{clean(f["mesh"])}', LOOKS, ue.MaterialInstanceConstant, ue.MaterialInstanceConstantFactoryNew())
    MEL.set_material_instance_parent(mi, EAL.load_asset(MATS + '/M_Falls'))
    for k, v in dict(Back=1, Width=f['width']).items(): MEL.set_material_instance_scalar_parameter_value(mi, k, v)
    MEL.update_material_instance(mi)
    return mi


def make_track():
    layout = LAYOUT(); race_materials(layout)
    info = {m['file']: m for m in layout['meshes'].values()}
    memo = os.path.join(CACHE, FOLDER + '_imported.json')
    old = json.load(open(memo)) if os.path.exists(memo) else {}
    dest = RACE + '/Tracks/' + TRACK + LONG
    # Lighter versions only come in when Unreal isn't told to thin the pieces out by itself.
    lods = lambda i: [] if NANITE else i.get('lods', [])
    versions = lambda i: [hashlib.sha1(open(os.path.join(CACHE, FOLDER, l + '.glb'), 'rb').read()).hexdigest() for l in lods(i)]
    new = {n: hashlib.sha1(open(os.path.join(CACHE, FOLDER, n + '.glb'), 'rb').read() + json.dumps([RECIPE, i['role'], i['material']] + ['by order'] * n.startswith(('Kip', 'Riptide')) + versions(i) + [LOOKS] * bool(OWN)).encode()).hexdigest() for n, i in info.items()}
    have = {p.split('/')[-1].split('.')[0] for p in EAL.list_assets(dest)} if EAL.does_directory_exist(dest) else set()
    todo = {n for n in new if old.get(n) != new[n] or n not in have}
    for gone in have - set(new): EAL.delete_asset(f'{dest}/{gone}')
    if todo: say('importing', len(todo), 'of', len(new), 'pieces')
    # A few at a time and saved in between, so the import stays small. The memo grows along, so a stopped import carries on.
    size = lambda n: os.path.getsize(os.path.join(CACHE, FOLDER, n + '.glb'))
    groups, room, crowd = [], 0, {}
    for n in sorted(todo, key=lambda n: (not n.endswith('_001'), -size(n))):
        if room < size(n) or len(groups[-1]) >= 16: groups.append(set()); room = 8e6
        groups[-1].add(n); room -= size(n)
    for group in groups:
        got = import_meshes(FOLDER, dest, group | {l for n in group for l in lods(info[n])})
        far = {l: got.pop(l) for n in group for l in lods(info[n])}
        for name, mesh in got.items():
            role = info[name]['role']; more = lods(info[name])
            if more:
                nanite(mesh, False, True)
                for k, l in enumerate(more, 1):
                    if SM.set_lod_from_static_mesh(mesh, k, far[l], 0, True) < 0: raise RuntimeError('no distance version for ' + l)
                SM.set_lod_screen_sizes(mesh, [1., .3, .12, .045][:len(more) + 1])
            if role == 'falls':  # a stream you can look at from all sides has no second sheet behind it
                fall = next(f for f in layout['falls'] if f['mesh'] == name)
                mesh.set_material(0, falls_back(fall) if fall.get('round') else EAL.load_asset(MATS + '/M_Falls'))
            if role == 'pool': mesh.set_material(0, river(name, info[name]['stream']))
            for i, s in enumerate([] if role in ('falls', 'pool') else mesh.get_editor_property('static_materials')):
                label = str(s.get_editor_property('imported_material_slot_name')) or str(s.get_editor_property('material_slot_name'))
                mi = EAL.load_asset(f'{LOOKS}/MI_{clean(label)}') or EAL.load_asset(f'{LOOKS}/MI_{clean(info[name]["material"])}')
                if not mi and name.startswith(('Kip', 'Riptide')):  # spectators keep the skin and hair they came with, and the others share them
                    if name.endswith('_001'): crowd[name[:-1], i] = mesh.get_material(i)
                    elif (name[:-1], i) in crowd: mesh.set_material(i, crowd[name[:-1], i])  # the same parts in the same order, without names
                    else: raise RuntimeError(f'{name} has a part more than {name[:-1]}1')
                    continue
                if not mi: raise RuntimeError(f'no material for {name}: {label}')
                mesh.set_material(i, mi)
            if not more: nanite(mesh, role not in ('falls', 'pool', 'track_solid', 'plate') and not name.endswith('_Solid'), role in SOLID or 'Ship floor' in info[name]['material'])
            if 'moving water' in info[name]['material']: moving_water(mesh)
            if 'Ship floor' in info[name]['material']: full_digits(mesh)
            body = mesh.get_editor_property('body_setup')
            if role in SOLID: body.set_editor_property('collision_trace_flag', ue.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
            else:
                SM.remove_collisions(mesh)
                if role == 'knock': SM.add_simple_collisions(mesh, ue.ScriptCollisionShapeType.NDOP18)
        for l in far: EAL.delete_asset(f'{dest}/{l}')
        got = far = mesh = body = None
        EAL.save_directory(RACE, only_if_is_dirty=True, recursive=True); EAL.save_directory('/Game/Art/Parts/' + FOLDER, only_if_is_dirty=True, recursive=True)
        old.update({n: new[n] for n in group}); json.dump(old, open(memo, 'w'))
        ue.SystemLibrary.collect_garbage()
    EAL.save_directory('/Game/Art', only_if_is_dirty=True, recursive=True)
    json.dump(new, open(memo, 'w'))
    if os.path.exists(os.path.join(CACHE, FOLDER, 'Kip_001.glb')): paint_people()
    say('track pieces', len(info))
    if OWN.get('plants_from') and not LONG: make_plants()  # the longer version has the same ones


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


def paints(mesh):
    """Slot name -> material of an imported piece."""
    return {str(m.get_editor_property('imported_material_slot_name')): m.get_editor_property('material_interface') for m in mesh.get_editor_property('static_materials')}


def share(mesh, look, name, plain=None):
    """Gives a piece that came without textures the paint of the piece that brought them."""
    skinned = isinstance(mesh, ue.SkeletalMesh); slots = mesh.get_editor_property('materials' if skinned else 'static_materials'); out = []
    for i, m in enumerate(slots):
        label = str(m.get_editor_property('imported_material_slot_name') if not skinned else m.get_editor_property('material_slot_name'))
        mat = look.get(label) or look.get(plain) or (next(iter(look.values())) if len(look) == 1 else None)  # Blender drops the names along with the textures
        if not mat: raise RuntimeError(f'{name} needs the paint {label}, but there is only {sorted(look)}')
        if skinned: m.set_editor_property('material_interface', mat); out.append(m)
        else: mesh.set_material(i, mat)
    if skinned: mesh.set_editor_property('materials', out)


def make_rivals():
    folder = os.path.join(CACHE, 'race_rivals')
    if EAL.does_directory_exist('/Game/Art/Parts/race_rivals'): EAL.delete_directory('/Game/Art/Parts/race_rivals')  # made by this script, with a copy of the paint for every wheel
    riders = [f[:-4] for f in sorted(os.listdir(folder)) if f.endswith('_Rider.glb')]
    rest = {f[:-4] for f in os.listdir(folder) if f.endswith('.glb') and not f.endswith('_Rider.glb')}
    got = import_meshes('race_rivals', RACE + '/Rivals', rest)
    look = {n[:-5]: paints(m) for n, m in got.items() if n.endswith('_Body')}
    for name, mesh in got.items():
        nanite(mesh, False, True); SM.remove_collisions(mesh)
        if not name.endswith('_Body'): share(mesh, look[name.split('_')[0]], name)
        lighten_models.lighten_car(mesh)
    for r in riders:
        import_skinned('race_rivals', r, f'{RACE}/Riders/{r[:-6]}', 'Rider', ('Ride', 'Wipeout'))
        share(EAL.load_asset(f'{RACE}/Riders/{r[:-6]}/Rider'), look[r[:-6]], r)
        lighten_models.lighten_person(f'{RACE}/Riders/{r[:-6]}')
    say('rivals', len(riders), 'riders', len(rest), 'vehicle parts', {k: list(v) for k, v in look.items()})


def paint_people():
    """The spectators and their boards are copies as well, so they get the shared paint too, with the colours and pictures from their file."""
    import struct
    for kind in ('Kip', 'Riptide_6_ft'):
        raw = open(os.path.join(CACHE, FOLDER, kind + '_001.glb'), 'rb').read(); doc = json.loads(raw[20:20 + struct.unpack('<I', raw[12:16])[0]])
        look = []
        for m in doc['materials']:
            pbr = m.get('pbrMetallicRoughness', {}); mi = fresh(f'MI_{kind}_{clean(m["name"])}', LOOKS if LONG else RACE + '/Materials', ue.MaterialInstanceConstant, ue.MaterialInstanceConstantFactoryNew())
            MEL.set_material_instance_parent(mi, EAL.load_asset(MATS + '/M_Atlas'))
            if 'baseColorTexture' in pbr:
                name = doc['images'][doc['textures'][pbr['baseColorTexture']['index']]['source']]['name']; pic = EAL.load_asset(f'/Game/Art/Parts/{FOLDER}/{kind}_001/{kind}_001/Textures/{name}')
                if not pic: raise RuntimeError(f'{kind} has no picture {name}')
                MEL.set_material_instance_texture_parameter_value(mi, 'Base', pic)
            MEL.set_material_instance_vector_parameter_value(mi, 'Tint', ue.LinearColor(*pbr.get('baseColorFactor', (1, 1, 1, 1))))
            for k, v in dict(Rough=pbr.get('roughnessFactor', 1), Metal=pbr.get('metallicFactor', 1), Glow=.06).items(): MEL.set_material_instance_scalar_parameter_value(mi, k, v)
            MEL.update_material_instance(mi); look.append(mi)
        for i in '123':
            mesh = EAL.load_asset(f'{RACE}/Tracks/{TRACK}{LONG}/{kind}_00{i}'); n = len(mesh.get_editor_property('static_materials'))
            if n != len(look): raise RuntimeError(f'{kind}_00{i} has {n} parts, but there are {len(look)} paints')
            for k, mi in enumerate(look): mesh.set_material(k, mi)
            nanite(mesh, False, False)  # the shared paint can't do Nanite, and these are simple figures
        say(kind, 'painted with', len(look))


def paint_boxes():
    """All item boxes are drawn in one go, as copies. The paint from the Blender file isn't allowed for copies, and the game then shows them gray.
    So they get the same shared paint as the towers, with their own pictures."""
    pics = '/Game/Art/Parts/race_items/ItemBox_Frame/ItemBox_Frame/Textures/'
    base, orm = EAL.load_asset(pics + 'Arsenal_Paint'), EAL.load_asset(pics + 'Arsenal_ORM')
    if not base or not orm: raise RuntimeError('the item boxes have no pictures, import the items first')
    props(orm, srgb=False, compression_settings=ue.TextureCompressionSettings.TC_DEFAULT)
    look = {}
    for kind, parent, numbers in (('Paint', 'M_Atlas', dict(Rough=1)), ('Glass', 'M_AtlasGlass', dict(Rough=.6, Alpha=.22, Glow=.12)), ('Glow', 'M_Atlas', dict(Rough=1, Glow=.6))):
        mi = fresh('MI_Box_' + kind, RACE + '/Materials', ue.MaterialInstanceConstant, ue.MaterialInstanceConstantFactoryNew())
        MEL.set_material_instance_parent(mi, EAL.load_asset(f'{MATS}/{parent}'))
        for k, v in dict(Base=base, ORM=orm).items(): MEL.set_material_instance_texture_parameter_value(mi, k, v)
        for k, v in numbers.items(): MEL.set_material_instance_scalar_parameter_value(mi, k, v)
        o = mi.get_editor_property('base_property_overrides'); o.set_editor_property('override_two_sided', True); o.set_editor_property('two_sided', True); mi.set_editor_property('base_property_overrides', o)
        MEL.update_material_instance(mi); look['M_Arsenal_' + kind] = mi
    for n in ('Frame', 'Panels', 'Question', 'Corner'): share(EAL.load_asset(f'{RACE}/Items/ItemBox_{n}'), look, 'ItemBox_' + n, 'M_Arsenal_Paint')
    say('item boxes painted', {n: [m.get_name() for m in paints(EAL.load_asset(f'{RACE}/Items/ItemBox_{n}')).values()] for n in ('Frame', 'Panels', 'Question')})


def make_items():
    folder = os.path.join(CACHE, 'race_items')
    if EAL.does_directory_exist('/Game/Art/Parts/race_items'): EAL.delete_directory('/Game/Art/Parts/race_items')
    rest = {f[:-4] for f in os.listdir(folder) if f.endswith('.glb') and f != 'Seagull.glb'}
    got = import_meshes('race_items', RACE + '/Items', rest); look = {}
    for n in ('ItemBox_Frame', 'ItemBox_Panels', 'ItemBox_Question', 'MiniWave'): look = {**paints(got[n]), **look}  # paint, glass, glow and water
    for name, mesh in got.items():
        nanite(mesh, False, True); SM.remove_collisions(mesh)
        share(mesh, look, name, 'M_Arsenal_Paint')
    import_skinned('race_items', 'Seagull', RACE + '/Seagull', 'Gull', ('Gull_Fly', 'Gull_Grab'))
    share(EAL.load_asset(RACE + '/Seagull/Gull'), look, 'Seagull', 'M_Arsenal_Paint')
    paint_boxes()


def make_screens_and_sounds():
    """The seven rivals' faces and the race's sounds. Item pictures, signs and the other sounds come with the round."""
    folder = os.path.join(CACHE, 'race_screens'); faces = [os.path.join(folder, f) for f in sorted(os.listdir(folder)) if f.endswith('.png')] + [os.path.join(os.environ['WB_ART'], 'screens', 'unreal', 'controls-sign.png')]
    fonts = os.path.join(ROOT, 'Content', 'UI', 'Fonts'); os.makedirs(fonts, exist_ok=True)
    for f in os.listdir(os.path.join(os.environ['WB_ART'], 'screens', 'fonts')): open(os.path.join(fonts, f), 'wb').write(open(os.path.join(os.environ['WB_ART'], 'screens', 'fonts', f), 'rb').read())
    for f in faces: texture(f, '/Game/Art/Screens', 'ui')
    # Only what the race plays: every sound named in RaceSound.cpp, in all its versions.
    src = os.path.join(os.environ['WB_ART'], 'sound'); dest = '/Game/Art/Sound'
    used = set(re.findall(r'"([a-z]+(?:_[a-z0-9]+)+)"', open(os.path.join(ROOT, 'Source', 'WipeoutBuggy', 'RaceSound.cpp'), encoding='utf8').read()))
    files = [os.path.join(src, d, f) for d in ('effects', 'music') for f in sorted(os.listdir(os.path.join(src, d))) if f.endswith('.wav') and re.sub(r'(_\d\d)?\.wav$', '', f) in used]
    todo = [f for f in files if not EAL.does_asset_exist(f'{dest}/{os.path.basename(f)[:-4]}')]
    if todo: import_files(todo, dest)
    table = open(os.path.join(src, 'sounds.csv'), encoding='utf8').read()
    loops = {l.split(',')[0] for l in table.splitlines() if l.split(',')[3:4] == ['True']}
    for f in todo:
        n = os.path.basename(f)[:-4]
        if n in loops: EAL.load_asset(f'{dest}/{n}').set_editor_property('looping', True)
    data = os.path.join(ROOT, 'Content', 'Data'); os.makedirs(data, exist_ok=True); open(os.path.join(data, 'sounds.csv'), 'w', encoding='utf8').write(table)
    say('faces', len(faces), 'sounds', len(files), 'of which new', len(todo))


def make_race_map():
    layout = LAYOUT(); info = {m['file']: m for m in layout['meshes'].values()}; look = SETTINGS['look']
    levels = ue.get_editor_subsystem(ue.LevelEditorSubsystem); actors = ue.get_editor_subsystem(ue.EditorActorSubsystem)
    path = '/Game/Maps/' + TRACK + LONG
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

    mesh_of = {n: EAL.load_asset(f'{RACE}/Tracks/{TRACK}{LONG}/{n}') for n in info}
    if not LONG:
        import original_scenery
        original_scenery.place(TRACK, layout['places'])
    batches, plants, spans, corners = {}, {}, [], []
    for p in layout['places']:
        role, mesh, t = p['role'], mesh_of.get(p['mesh']), transform(p['matrix'])
        if role in ('ground', 'road', 'track_solid'):
            a = place(mesh, t, p['name'], 'NoCollision' if role == 'road' else 'BlockAll', shadow=role != 'track_solid')
            if role == 'track_solid': a.set_actor_hidden_in_game(True)
            if p['mesh'].startswith('Headlands'):
                c, e = a.get_actor_bounds(False); corners += [c - e, c + e]
        elif role == 'falls':
            f = next(f for f in layout['falls'] if f['mesh'] == p['mesh'])
            if f.get('round'): place(mesh, t, p['name'], 'NoCollision', shadow=False)
            else: place_falls(f, mesh, place, falls_back(f))
        elif role == 'pool': place(mesh, t, p['name'], 'NoCollision', shadow=False)
        elif role == 'solid' and p['mesh'].endswith('_Solid'):  # the simple shape of something you see: it only stops cars
            a = place(mesh, t, p['name'], 'BlockAll', shadow=False); a.static_mesh_component.set_visibility(False); a.set_actor_hidden_in_game(True); a.set_editor_property('tags', [OWN.get('solid_tag', 'RockStop')])  # RockStop: the F1 menu's page "Beside the road" can let you drive through these
        elif role == 'plant': plants.setdefault(p['mesh'], []).append(t)
        elif role == 'drop':
            spans.append((p['name'], place(mesh, t, p['name'], 'NoCollision', move=True, shadow=not re.search(OWN.get('no_shadow') or '$^', p['name']))))
        elif role == 'knock':
            a = place(mesh, t, p['name'], 'PhysicsActor', move=True); c = a.static_mesh_component
            c.set_simulate_physics(True); c.set_mass_override_in_kg('None', 5 if 'Cone' in p['mesh'] else 14, True); a.set_editor_property('tags', ['Drum'])
        elif lap := re.match(r'Lap (\d+) ', p['name']):  # only there while the player is in this lap
            place(mesh, t, p['name'], 'NoCollision', move=True).set_editor_property('tags', ['Lap' + lap[1]])
        else: batches.setdefault((p['mesh'], role), []).append(t)
    parking = os.path.join(CACHE, FOLDER, 'car_deck.json')
    if TRACK == 'AbandonShip' and LONG and abs(layout['route']['length'] - 4200) <= 1 and os.path.isfile(parking):
        with open(parking, encoding='utf8') as f:
            scenes = json.load(f)
        # Keep the old layout available on F1. Neither version has collision.
        old = spawn(ue.ArtInstances, 'Original parking')
        for key in list(batches):
            name, role = key
            if name.startswith('Parked_car_') and role == 'prop':
                old.add_batch(mesh_of[name], batches.pop(key), 'NoCollision', 0, info[name].get('shadow', True))
        old.set_actor_hidden_in_game(True)
        deck = spawn(ue.CarDeck, 'Abandon ship')
        still, bays = {}, []
        for item in scenes:
            name = item['mesh']
            poses = [transform(mat) for mat in item['poses']]
            if len(poses) == 1:
                still.setdefault(name, []).append(poses[0])
            else:
                car = place(mesh_of[name], poses[0], 'Loose car ' + str(item['station']), 'NoCollision', move=True, shadow=False)
                car.static_mesh_component.set_cull_distance(16000.)
                bay = ue.ParkingBay()
                props(bay, car=car, station=item['station'], path=poses)
                bays.append(bay)
        for name, ts in still.items():
            deck.add_batch(mesh_of[name], ts, 'NoCollision', 22000., False)
        props(deck, old_parking=old, bays=bays)
        say('car deck', len(scenes), 'props,', len(bays), 'sliding cars')
    held = spawn(ue.ArtInstances, 'Rocks and props')
    for (name, role), ts in sorted(batches.items()):
        cull = look['small_plant_distance'] * 100 if role in ('foliage', 'pebble') else info[name].get('seen_m', 0) * 100
        held.add_batch(mesh_of[name], ts, 'BlockAll' if role == 'solid' else 'NoCollision', cull, info[name].get('shadow', True))
    place_plants(plants, held, spawn)
    low, high = (ue.Vector(*(f(getattr(v, k) for v in corners) for k in 'xyz')) for f in (min, max))
    more = ue.Vector(9000, 9000, 0)  # rocks stand in the sea beyond the ground too
    if SETTINGS.get('sea', True): place_sea(layout['falls'], [], low - more, high + more, spawn)
    if SETTINGS['gulls']: place_birds(SETTINGS['gulls'], spawn)

    # ---- What the race needs to know about the track
    r, marks = layout['route'], layout['markers']
    vec = lambda p: ue.Vector(p[0] * 100, -p[1] * 100, p[2] * 100)
    track = spawn(ue.RaceTrack, 'Race track')
    cuts = [props(ue.RaceCut(), start=c['start'], end=c['end'], length=c['length'], points=[vec(p) for p in c['points']], half=c['half']) for c in r['cuts']]
    props(track, track_name=TRACK, step=r['step'], first=r['first'], length=r['length'], lap=r.get('lap', 0), lap_from=r.get('lap_from', 0), points=[vec(p) for p in r['points']], half=r['half'], bank=r['bank'], shoulder=r['shoulder'], cuts=cuts,
          lips=[j['lip'] for j in r['jumps']], gaps=[j['gap'] for j in r['jumps']], bridges=r['bridges'], spans=[a for _, a in sorted(spans, key=lambda s: s[0])],
          grid=[heading(m['matrix']) for n, m in sorted(marks.items()) if n.startswith('Grid')],
          boxes=[vec([m['matrix'][i][3] for i in range(3)]) for n, m in sorted(marks.items()) if n.startswith('Item')], plate=mesh_of['Release_plate'])
    if 'longer' in r:
        w = r['longer']
        props(track, built_length=w['length'], built_stations=w['stations'], built_points=[vec(p) for p in w['points']], moved={k: vec(p) for k, p in w['moved'].items()})
    xs, ys = [p[0] for p in r['points']], [-p[1] for p in r['points']]
    resets = [heading(m['matrix']) for n, m in sorted(marks.items()) if n.startswith('Reset')]
    dm = spawn(ue.DriveMap, 'Drive map')
    props(dm, play_min=ue.Vector((min(xs) - 150) * 100, (min(ys) - 150) * 100, -1500), play_max=ue.Vector((max(xs) + 150) * 100, (max(ys) + 150) * 100, 20000),
          water_level=SETTINGS['water_level_m'] * 100, start=heading(marks['Grid 08']['matrix']), recovery=resets)
    # A race whose look names the colours of a sky gets one of its own. The others share the coast's.
    make_light(layout['suns'][0]['matrix'], spawn, place, LOOKS if 'sky_top' in OWN.get('look', {}) else None)
    ue.get_editor_subsystem(ue.UnrealEditorSubsystem).get_editor_world().get_world_settings().set_editor_property('default_game_mode', ue.RaceGameMode)
    levels.save_current_level()
    say('race map', len(layout['places']), 'placements,', len(batches), 'batches,', sum(map(len, plants.values())), 'plants,', len(spans), 'bridges,', len(resets), 'resets')


for stage, fn in (('rivals', make_rivals), ('items', make_items), ('boxes', paint_boxes), ('people', paint_people), ('screens', make_screens_and_sounds), ('track', make_track), ('map', make_race_map)):
    if stage not in STAGES: continue
    try:
        fn()
        EAL.save_directory('/Game/Art', only_if_is_dirty=True, recursive=True)
        if stage == 'screens': settle()
        say('OK', stage)
    except Exception:
        ue.log_error('WB: FAILED ' + stage + '\n' + traceback.format_exc())
        break
