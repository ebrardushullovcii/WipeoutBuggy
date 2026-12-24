"""The newer enemies, baked by bake_enemies.py. Part of build_content.py, run by build_round.py with its helpers. The 'crowd' stage has to have run once before."""


def make_enemies():
    src = os.path.join(CACHE, 'crowd'); dest = '/Game/Art/Crowd'; about = json.load(open(os.path.join(src, 'crowd.json'))); parent = EAL.load_asset(MATS + '/M_Crowd'); far_parent = EAL.load_asset(MATS + '/M_CrowdFar') or parent
    if not parent: raise RuntimeError('no M_Crowd yet, run the crowd stage first')

    def worn(name, picture, bones, p=parent):
        mi = fresh('MI_' + name, dest, ue.MaterialInstanceConstant, ue.MaterialInstanceConstantFactoryNew()); MEL.set_material_instance_parent(mi, p)
        MEL.set_material_instance_texture_parameter_value(mi, 'Base', texture(picture, dest, 'crowd')); MEL.set_material_instance_texture_parameter_value(mi, 'Bones', bones); MEL.update_material_instance(mi)
        return mi

    new = 0
    # Whoever has a model by now. JOBS in bake_enemies.py lists those with a job of their own.
    for kind in [k for k in about['kinds'] if k in ('RubberSurfer', 'SurferLeader') or 'worn' in about['kinds'][k]]:
        at = os.path.join(src, kind); bones = texture(os.path.join(at, f'bones_{kind}.exr'), dest, 'data')
        made, far_made = {}, {}
        for look in about['kinds'][kind]['looks'] + about['kinds'][kind].get('worn', []):
            pic = os.path.join(at, f"T_{look['picture']}_Base.png")
            mi = made.get(look['picture']) or worn(look['picture'], pic, bones); made[look['picture']] = mi
            fi = far_made.get(look['picture']) or worn(look['picture'] + '_Far', pic, bones, far_parent); far_made[look['picture']] = fi
            all_glbs = sorted(glob.glob(os.path.join(at, look['name'] + '_[0-3].glb')))
            new += plain_meshes([p for p in all_glbs if not p.endswith(('_2.glb', '_3.glb'))], dest, dict(Crowd=mi))
            new += plain_meshes([p for p in all_glbs if p.endswith(('_2.glb', '_3.glb'))], dest, dict(Crowd=fi))
    # The gear moves with the surfers' own picture, which now has the chain's movements too.
    gear_bones = texture(os.path.join(src, 'Surfer', 'bones_Surfer.exr'), dest, 'data')
    gear_pic = os.path.join(src, 'Gear', 'T_Gear_Base.png')
    mi = worn('Gear', gear_pic, gear_bones); fi = worn('Gear_Far', gear_pic, gear_bones, far_parent); files = sorted(glob.glob(os.path.join(src, 'Gear', '*.glb')))
    new += plain_meshes([p for p in files if not p.endswith(('_2.glb', '_3.glb'))], dest, dict(Crowd=mi))
    new += plain_meshes([p for p in files if p.endswith(('_2.glb', '_3.glb'))], dest, dict(Crowd=fi))
    os.makedirs(DATA, exist_ok=True); shutil.copy(os.path.join(src, 'crowd.json'), DATA)
    places = os.path.join(ART, 'hitchhiker', 'places.json')
    if os.path.exists(places): shutil.copy(places, os.path.join(DATA, 'hitch_places.json'))
    say('enemies', len(files), 'pieces of gear,', new, 'new meshes')


ROUND_STAGES += (('enemies', make_enemies),)
