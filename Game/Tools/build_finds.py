"""The invisible shapes of the finds, from export_finds.py. Part of build_content.py, run by build_round.py with its helpers."""


def make_finds():
    src, dest = os.path.join(CACHE, 'finds'), '/Game/Art/Finds'
    files = sorted(glob.glob(os.path.join(src, '*.glb')))
    new = [f for f in files if changed(f'{dest}/{clean_file(f)}', f, 'finds 1')]
    if new:
        for name, mesh in import_meshes('finds', dest, [clean_file(f) for f in new]).items():
            # You drive on the real surface, so its triangles count and not a box around them.
            nanite(mesh, False, True); SM.remove_collisions(mesh)
            mesh.get_editor_property('body_setup').set_editor_property('collision_trace_flag', ue.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    for f in new: done(f'{dest}/{clean_file(f)}', f, 'finds 1')
    say('finds', len(files), 'shapes,', len(new), 'new')


ROUND_STAGES += (('finds', make_finds),)
