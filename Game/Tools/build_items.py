"""What the car throws, baked by bake_items.py. Part of build_content.py, run by build_round.py with its helpers."""


def loose_pieces(folder, sheet, look, *near):
    """Pieces that bake_items.bake_all baked into a sheet of their own. Returns what there is to say about them. near: how close to the camera they start to dissolve and are gone, in cm."""
    src = os.path.join(CACHE, folder, 'baked'); dest = '/Game/Art/Props'; parts = '/Game/Art/Parts/' + folder; mats = {}
    kinds = prop_materials(texture(os.path.join(src, sheet + '.exr'), dest, 'data'), look, *near)
    for name, s in json.load(open(os.path.join(src, 'materials.json'))).items():
        mi = fresh('MI_T_' + clean(name), dest, ue.MaterialInstanceConstant, ue.MaterialInstanceConstantFactoryNew()); MEL.set_material_instance_parent(mi, kinds['M_PropGlass' if s['see'] else 'M_Prop'])
        file = lambda k: next(p for p in (os.path.join(src, 'pictures', s[k] + e) for e in ('.png', '.jpg')) if os.path.exists(p))
        MEL.set_material_instance_texture_parameter_value(mi, 'Base', texture(file('base'), parts))
        if s.get('orm'): MEL.set_material_instance_texture_parameter_value(mi, 'ORM', texture(file('orm'), parts, 'orm'))
        # The column of light brings its own transparency in its picture.
        for k, v in dict(Rough=s['rough'], Metal=s['metal'], Glow=s['glow'], Alpha=.92, AlphaPainted=1 if s['see'] else 0).items(): MEL.set_material_instance_scalar_parameter_value(mi, k, float(v))
        MEL.set_material_instance_vector_parameter_value(mi, 'Tint', ue.LinearColor(*s['color'][:3], 1)); MEL.update_material_instance(mi); mats[clean(name)] = mi
    files = sorted(glob.glob(os.path.join(src, 'pieces', '*.glb')))
    new = plain_meshes(files, dest, mats, True)
    os.makedirs(DATA, exist_ok=True); shutil.copy(os.path.join(src, sheet + '.json'), DATA)
    return len(files), 'pieces,', new, 'new,', len(mats), 'materials'


def make_items():
    done = loose_pieces('items', 'items', 'M_Item', (40, 60))  # the springboard sits behind the car, close to the camera, and must not dissolve there
    # The springboard's places come straight from the art every time. An older bake doesn't know the newest cars.
    f = os.path.join(DATA, 'items.json'); d = json.load(open(f, encoding='utf8')); d['cars'] = json.load(open(os.path.join(ART, 'springboard', 'places.json'), encoding='utf8'))['cars']; json.dump(d, open(f, 'w', encoding='utf8'), separators=(',', ':'))
    # The two round pictures at the bottom of the screen
    for name, f in (('item-grandpa', 'road-items/icons/grandpas-nap.png'), ('item-goat', 'angry-goat/icons/angry-goat.png')):
        to = os.path.join(CACHE, 'items', name + '.png'); shutil.copy2(os.path.join(ART, f), to); texture(to, '/Game/Art/Screens', 'ui')
    say('items', *done)


ROUND_STAGES += (('items', make_items),)
