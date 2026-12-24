"""Gives the races' spectators and their boards lighter versions for far away.

Unreal makes them from the models that are already imported, so this needs no Blender and no ArtCache.
Run it inside the Unreal editor, by Lighten-People.ps1 or with -ExecutePythonScript, after build_race.py has placed the level.
Not before: a model that has lighter versions when the level is placed gets the kind of group that plants use, which costs the processor more.
After a fresh import of the spectators, run it again.

The game shows the spectators at full detail as before, unless the switch "Race: far spectators in their lighter versions" is on. See docs/race-speed.md.

WB_TRACK=SaltRush does one race only. Without it, every race under /Game/Art/Race/Tracks is done.
WB_PEOPLE_STEPS="100:100,35:30,12:12,4:4.5" changes the steps: share of the triangles in percent, and the share of the
screen's height below which that version shows.
"""
import os
import re
import unreal as ue

EAL = ue.EditorAssetLibrary
SM = ue.get_editor_subsystem(ue.StaticMeshEditorSubsystem)
TRACKS = '/Game/Art/Race/Tracks'
# Spectators and the boards they hold. Everything else on a course is Nanite and needs none of this.
WHO = re.compile(r'^(Kip|Riptide)')
STEPS = [tuple(float(v) / 100 for v in s.split(':')) for s in os.environ.get('WB_PEOPLE_STEPS', '100:100,35:30,12:12,4:4.5').split(',')]


def triangles(mesh, lod):
    return mesh.get_num_triangles(lod)


def lighten(mesh):
    """Returns the triangles of every version, the full one first."""
    options = ue.EditorScriptingMeshReductionOptions()
    options.set_editor_property('auto_compute_lod_screen_size', False)
    options.set_editor_property('reduction_settings', [ue.EditorScriptingMeshReductionSettings(percent_triangles=p, screen_size=s) for p, s in STEPS])
    made = SM.set_lods_with_notification(mesh, options, True)
    if made != len(STEPS): raise RuntimeError(f'{mesh.get_name()} got {made} versions instead of {len(STEPS)}')
    return [triangles(mesh, k) for k in range(made)]


def lighten_people(track=None):
    folders = [f'{TRACKS}/{track}'] if track else sorted({p.rsplit('/', 1)[0] for p in EAL.list_assets(TRACKS, recursive=True)})
    done = 0
    for folder in folders:
        for path in sorted(EAL.list_assets(folder, recursive=False)):
            name = path.split('/')[-1].split('.')[0]
            if not WHO.match(name): continue
            mesh = EAL.load_asset(path)
            if not isinstance(mesh, ue.StaticMesh): continue
            counts = lighten(mesh)
            EAL.save_loaded_asset(mesh, False)
            ue.log(f'WB: lighter versions of {folder.split("/")[-1]}/{name}: {counts} triangles, {len(mesh.get_editor_property("static_materials"))} paints')
            done += 1
    ue.log(f'WB: OK people, {done} models')
    return done


if __name__ == '__main__':
    lighten_people(os.environ.get('WB_TRACK') or None)
