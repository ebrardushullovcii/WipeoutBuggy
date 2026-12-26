"""The crowd's clothes for the desert and the dam, baked by bake_clothes.py. Part of build_content.py, run by build_round.py with its helpers. The 'crowd' and 'enemies' stages have to have run once before."""


def make_clothes():
    src = os.path.join(CACHE, 'clothes'); dest = '/Game/Art/Crowd'; near, far = (EAL.load_asset(f'{MATS}/{n}') for n in ('M_Crowd', 'M_CrowdFar'))
    if not near: raise RuntimeError('no M_Crowd yet, run the crowd stage first')
    if not far: raise RuntimeError(f'Build {MATS}/M_CrowdFar before importing clothes')
    new = 0
    for kind in sorted(k for k in os.listdir(src) if os.path.exists(os.path.join(src, k, 'wears.json'))):
        # The movements are the coast's, so whoever changes clothes keeps every move.
        at = os.path.join(src, kind); bones = EAL.load_asset(f"{dest}/bones_{'Surfer' if kind == 'Gear' else kind}"); worn = {}
        if not bones: raise RuntimeError(f'no movements for {kind} yet')
        for look in json.load(open(os.path.join(at, 'wears.json'))):
            if look['picture'] not in worn:
                tex = texture(os.path.join(at, f"T_{look['picture']}_Base.png"), dest, 'crowd'); worn[look['picture']] = []
                for end, parent in (('', near), ('_Far', far)):
                    mi = fresh('MI_' + look['picture'] + end, dest, ue.MaterialInstanceConstant, ue.MaterialInstanceConstantFactoryNew()); MEL.set_material_instance_parent(mi, parent)
                    MEL.set_material_instance_texture_parameter_value(mi, 'Base', tex); MEL.set_material_instance_texture_parameter_value(mi, 'Bones', bones)
                    if kind == 'Surfer' and not end: MEL.set_material_instance_scalar_parameter_value(mi, 'Faces', 1.0)  # their faces are where the coast's are, see art/surfers/faces
                    MEL.update_material_instance(mi); worn[look['picture']].append(mi)
            files = sorted(glob.glob(os.path.join(at, look['name'] + '_[0-3].glb')))
            for mi, those in zip(worn[look['picture']], ([p for p in files if p[-5] in '01'], [p for p in files if p[-5] in '23'])): new += plain_meshes(those, dest, dict(Crowd=mi))
    say('clothes', new, 'new meshes')


ROUND_STAGES += (('clothes', make_clothes),)
