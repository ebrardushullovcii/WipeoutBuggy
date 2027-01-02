"""The stage trip_lands of build_content.py: the Road Trip's lands that no map of the game has. build_round.py runs this with its names in scope.

Every land is a folder of GLBs in art/road-trip/new-lands/glb. All their colors are painted on the corners, so five paints do for everything: matt, shine, metal, glow and neon."""
PAINTS = {'matt': dict(Rough=.66, Bump=.12, Mottle=.3, Glow=0), 'shine': dict(Rough=.24, Bump=.02, Mottle=.12, Glow=0), 'metal': dict(Rough=.3, Bump=.03, Mottle=.2, Glow=0),
          'glow': dict(Rough=.5, Bump=0, Mottle=0, Glow=5), 'neon': dict(Rough=.5, Bump=0, Mottle=0, Glow=.9)}  # neon is for letters, which have to stay easy to read


def make_trip_lands():
    home = '/Game/Art/Trip'; mats = {}
    for name, look in PAINTS.items():
        path = f'{home}/Paint/MI_Trip_{name}'
        mi = EAL.load_asset(path) if EAL.does_asset_exist(path) else fresh(f'MI_Trip_{name}', f'{home}/Paint', ue.MaterialInstanceConstant, ue.MaterialInstanceConstantFactoryNew())
        MEL.set_material_instance_parent(mi, EAL.load_asset(f'{MATS}/M_Painted'))
        for k, v in dict(DyeGamma=SETTINGS['look']['dye_gamma'], Freq=.5, WetHeight=0, **look).items(): MEL.set_material_instance_scalar_parameter_value(mi, k, v)
        MEL.update_material_instance(mi); EAL.save_loaded_asset(mi); mats[name] = mi
    for folder in sorted(glob.glob(os.path.join(ART, 'road-trip', 'new-lands', 'glb', '*', ''))):
        land = os.path.basename(folder[:-1]); new = {}; n = 0
        for path in sorted(glob.glob(os.path.join(folder, '*.glb'))):
            made = import_shape(path, f'{home}/{land}', mats)
            if not made: continue
            nanite(EAL.load_asset(made[0]), True, True)  # players come close to all of the signs
            new.update([made]); n += 1
            if len(new) == 25: let_go(new); remember(new); new = {}
        if new: let_go(new); remember(new)
        say('land', land, n, 'new models')
