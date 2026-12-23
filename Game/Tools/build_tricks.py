"""The giant scoop from export_tricks.py. Part of build_content.py, run by build_round.py with its helpers."""


def make_tricks():
    src, dest = os.path.join(CACHE, 'tricks'), '/Game/Art/Tricks'
    # Painted in the points, a little shiny like ice cream, and drawn as instances.
    m = fresh('M_Scoop', MATS, ue.Material, ue.MaterialFactoryNew()); g = Graph(m)
    m.set_editor_property('used_with_instanced_static_meshes', True)
    col = dye(g); g.out(col, 'BASE_COLOR'); g.out(g.num(.4), 'ROUGHNESS'); g.out(g.num(.4), 'SPECULAR'); g.out(g.mul(col, g.num(.12)), 'EMISSIVE_COLOR')
    MEL.recompile_material(m)
    files = sorted(glob.glob(os.path.join(src, '*.glb')))
    new = [f for f in files if changed(f'{dest}/{clean_file(f)}', f, 'tricks 1')]
    if new:
        for mesh in import_meshes('tricks', dest, [clean_file(f) for f in new]).values(): nanite(mesh, False, False); SM.remove_collisions(mesh)
    for f in files:
        mesh = EAL.load_asset(f'{dest}/{clean_file(f)}')
        for i in range(len(mesh.get_editor_property('static_materials'))): mesh.set_material(i, m)
    for f in new: done(f'{dest}/{clean_file(f)}', f, 'tricks 1')
    say('tricks', len(files), 'pieces,', len(new), 'new')


ROUND_STAGES += (('tricks', make_tricks),)
