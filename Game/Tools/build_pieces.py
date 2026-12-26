"""The maps' own models, baked by bake_pieces.py. Part of build_content.py, run by build_round.py with its helpers. WB_PIECES=Airport,Moon imports only these maps' sets. See docs/map-pieces.md."""


def make_pieces():
    only = [n for n in os.environ.get('WB_PIECES', '').split(',') if n]; counts = []
    os.makedirs(DATA, exist_ok=True)
    for src in sorted(glob.glob(os.path.join(CACHE, 'pieces', '*', '*', 'materials.json'))):
        src = os.path.dirname(src); set_ = os.path.basename(src); home = os.path.basename(os.path.dirname(src))
        if only and home not in only: continue
        dest = '/Game/Art/Pieces/' + set_; looks = json.load(open(os.path.join(src, 'materials.json')))
        # Only the looks that this set wears, because each one is a shader that every graphics card has to prepare.
        kinds = prop_materials(texture(os.path.join(src, f'Moves_{set_}.exr'), dest, 'data'), 'M_Pieces' + set_, kinds=('M_Prop',) + (('M_PropGlass',) if any(s['see'] for s in looks.values()) else ())); mats = {}
        for name, s in looks.items():
            file = lambda k: next(p for p in (os.path.join(src, 'pictures', s[k] + e) for e in ('.png', '.jpg')) if os.path.exists(p))
            pictures = {to: texture(file(k), dest, kind) for k, to, kind in (('base', 'Base', 'color'), ('orm', 'ORM', 'orm')) if s.get(k)}
            numbers = dict(Rough=s['rough'], Metal=s['metal'], Glow=s['glow']); numbers.update(dict(Alpha=s['color'][3], AlphaPainted=1 if s.get('base') else 0) if s['see'] else {})
            mats[clean(name)] = paint_from('MI_P_' + clean(name), dest, kinds['M_PropGlass' if s['see'] else 'M_Prop'], pictures, numbers, ue.LinearColor(*s['color'][:3], 1))
        files = sorted(glob.glob(os.path.join(src, 'pieces', '*.glb'))); new = plain_meshes(files, dest, mats, True)
        for f in glob.glob(os.path.join(src, '*.json')):
            if not f.endswith('materials.json'): shutil.copy(f, DATA)
        for f in glob.glob(os.path.join(src, 'icons', '*.png')): texture(f, '/Game/Art/Screens', 'ui')  # what the garage shows for a hat
        counts.append(f'{set_} {len(files)} pieces, {new} new, {len(mats)} paints.')
    say('pieces', *counts or ['none baked'])


ROUND_STAGES += (('pieces', make_pieces),)
