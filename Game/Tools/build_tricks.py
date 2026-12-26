"""The giant scoop and the belly flop's crater from export_tricks.py. Part of build_content.py, run by build_round.py with its helpers."""


def crater_paint(name, first=None):
    """Painted in the points and drawn as instances, like the scoop, but dull like earth. With first, the grey paint is multiplied by a colour the game sends with each crater: three of its numbers, from this one on."""
    m = fresh(name, MATS, ue.Material, ue.MaterialFactoryNew()); g = Graph(m)
    m.set_editor_property('used_with_instanced_static_meshes', True)
    col = dye(g)
    if first is not None:
        two = g.node('AppendVector'); g.link(g.node('PerInstanceCustomData', data_index=first), two, 'A'); g.link(g.node('PerInstanceCustomData', data_index=first + 1), two, 'B')
        three = g.node('AppendVector'); g.link(two, three, 'A'); g.link(g.node('PerInstanceCustomData', data_index=first + 2), three, 'B')
        col = g.mul(col, three)
    g.out(col, 'BASE_COLOR'); g.out(g.num(.9), 'ROUGHNESS'); g.out(g.num(.2), 'SPECULAR')
    MEL.recompile_material(m)
    return m


def make_tricks():
    src, dest = os.path.join(CACHE, 'tricks'), '/Game/Art/Tricks'
    # Painted in the points, a little shiny like ice cream, and drawn as instances.
    m = fresh('M_Scoop', MATS, ue.Material, ue.MaterialFactoryNew()); g = Graph(m)
    m.set_editor_property('used_with_instanced_static_meshes', True)
    col = dye(g); g.out(col, 'BASE_COLOR'); g.out(g.num(.4), 'ROUGHNESS'); g.out(g.num(.4), 'SPECULAR'); g.out(g.mul(col, g.num(.12)), 'EMISSIVE_COLOR')
    MEL.recompile_material(m)
    # The crater: the ground it lies on, the soil under it, and the judges with the letters, who keep their own colours. FlopCrater.cpp sends the two colours.
    crater = dict(top=crater_paint('M_CraterGround', 0), earth=crater_paint('M_CraterSoil', 3), judges=crater_paint('M_CraterJudges'))
    files = sorted(glob.glob(os.path.join(src, '*.glb')))
    new = [f for f in files if changed(f'{dest}/{clean_file(f)}', f, 'tricks 1')]
    if new:
        for mesh in import_meshes('tricks', dest, [clean_file(f) for f in new]).values(): nanite(mesh, False, False); SM.remove_collisions(mesh)
    for f in files:
        mesh = EAL.load_asset(f'{dest}/{clean_file(f)}')
        for i, slot in enumerate(mesh.get_editor_property('static_materials')):
            name = str(slot.get_editor_property('imported_material_slot_name')).lower()
            mesh.set_material(i, next((look for word, look in crater.items() if clean_file(f).startswith('Crater') and word in name), m))
    for f in new: done(f'{dest}/{clean_file(f)}', f, 'tricks 1')
    say('tricks', len(files), 'pieces,', len(new), 'new')


ROUND_STAGES += (('tricks', make_tricks),)
