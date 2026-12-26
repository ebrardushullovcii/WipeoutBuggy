"""The bosses who come back halfway in new clothes, baked by bake_boss_clothes.py. Part of build_content.py, run by build_round.py with its helpers. The bosses themselves have to be in the crowd already: their paints and moves are used as they are."""


def make_boss_clothes():
    src = os.path.join(CACHE, 'boss-clothes'); dest = '/Game/Art/Crowd'; new, glass = 0, None
    for kind in sorted(k for k in (os.listdir(src) if os.path.isdir(src) else ()) if os.path.exists(os.path.join(src, k, 'wears.json'))):
        at = os.path.join(src, kind); bones = EAL.load_asset(f'{dest}/bones_{kind}')
        if not bones: raise RuntimeError(f'no movements for {kind} yet')
        for look in json.load(open(os.path.join(at, 'wears.json'))):
            for name, old in look.get('like', {}).items():      # the same paint with another picture in it
                tex = texture(os.path.join(at, f'T_{name}_Base.png'), dest, 'crowd')
                for end in ('', '_Far'):
                    if not EAL.does_asset_exist(f'{dest}/MI_{old}{end}'): continue
                    mi = EAL.load_asset(f'{dest}/MI_{name}{end}') if EAL.does_asset_exist(f'{dest}/MI_{name}{end}') else EAL.duplicate_asset(f'{dest}/MI_{old}{end}', f'{dest}/MI_{name}{end}')
                    MEL.set_material_instance_texture_parameter_value(mi, 'Base', tex); MEL.update_material_instance(mi); EAL.save_loaded_asset(mi, False)
            files = sorted(glob.glob(os.path.join(at, look['name'] + '_[0-3].glb')))
            for far in (False, True):
                those = [p for p in files if (p[-5] in '23') == far]
                if not those: continue
                mats = {}
                for slot, picture in look['paints'].items():
                    paint = next((m for m in ([f'{dest}/MI_{picture}_Far'] if far else []) + [f'{dest}/MI_{picture}'] if EAL.does_asset_exist(m)), None)
                    if not paint: raise RuntimeError(f'{kind} has no paint MI_{picture} yet')
                    mats[slot] = EAL.load_asset(paint)
                if not any(b'Crowd_glass' in open(p, 'rb').read() for p in those): new += plain_meshes(those, dest, mats); continue
                # One glass for all of them, and an instance for each boss, because every boss has his own bones
                if not glass: glass = EAL.load_asset(f'{MATS}/M_CrowdGlass') if EAL.does_asset_exist(f'{MATS}/M_CrowdGlass') and not ANEW else crowd_material(bones, glass=True)
                mi = mats['Crowd_glass'] = fresh('MI_Glass_' + kind, dest, ue.MaterialInstanceConstant, ue.MaterialInstanceConstantFactoryNew())
                MEL.set_material_instance_parent(mi, glass); MEL.set_material_instance_texture_parameter_value(mi, 'Bones', bones); MEL.update_material_instance(mi)
                new += plain_meshes(those, dest, mats)
    if glass: EAL.save_loaded_asset(glass, False)
    say('boss clothes', new, 'new meshes')


ROUND_STAGES += (('boss_clothes', make_boss_clothes),)
